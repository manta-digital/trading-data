"""The nightly accuracy check on a migrated database (issue #1)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any

import httpx
import psycopg
import pytest
from alpaca_minutes_support import (
    add_instrument,
    add_minute_bar,
    emptied_database,
)

from manta_trading.api.polygon import DailyBar, PolygonError
from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    SessionLoad,
    SessionLoadStatus,
    write_session_load,
)
from manta_trading.data.historical_minute.alpaca_quotes import (
    QuoteRange,
    QuotesClient,
    QuotesError,
)
from manta_trading.data.quality import accuracy
from manta_trading.data.quality.accuracy import (
    check_accuracy,
    read_due_sessions,
    read_newest_results,
)

NEWER = date(2026, 12, 9)
OLDER = date(2026, 12, 8)
VOLUME = 1_000_000
HOUR = timedelta(hours=1)


class Quotes(QuotesClient):
    """Every minute has a bid of 9.99 and an ask of 10.01."""

    def __init__(self, broken: bool = False) -> None:
        super().__init__("key", "secret")
        self.broken = broken
        self.asked: list[tuple[str, datetime]] = []

    async def minute_range(
        self, client: httpx.AsyncClient, symbol: str, minute: datetime
    ) -> QuoteRange | None:
        self.asked.append((symbol, minute))
        if self.broken:
            raise QuotesError("Alpaca answered 500")
        return QuoteRange(Decimal("9.99"), Decimal("10.01"))


class Days:
    """Both symbols traded ``VOLUME`` shares at 10 on every day.

    ``unpublished`` has no bars yet, and ``refused`` is an error.
    """

    def __init__(
        self,
        unpublished: date | None = None,
        refused: date | None = None,
        volume: int = VOLUME,
    ) -> None:
        self.unpublished = unpublished
        self.refused = refused
        self.volume = Decimal(volume)
        self.closes: dict[date, datetime] = {}

    async def read(
        self, session: date, closed_at: datetime
    ) -> dict[str, DailyBar] | None:
        self.closes[session] = closed_at
        if session == self.unpublished:
            return None
        if session == self.refused:
            raise PolygonError(f"Polygon answered 403 for {session}", 403)
        ten = Decimal(10)
        bar = DailyBar(open=ten, high=ten, low=ten, close=ten, volume=self.volume)
        # The last one has no minute bars.
        return {"AAA": bar, "BBB": bar, "CCC": bar}


def _open(session: date) -> datetime:
    return datetime(session.year, session.month, session.day, 14, 30, tzinfo=UTC)


@pytest.fixture
def conn(
    provisioned_roles: tuple[str, str], monkeypatch: pytest.MonkeyPatch
) -> Iterator[psycopg.Connection[Any]]:
    """Two loaded sessions of two symbols, all at 10."""
    monkeypatch.setattr(accuracy, "MINUTE_VOLUME_MIN_SYMBOLS", 2)
    for one in emptied_database(provisioned_roles[0]):
        for symbol in ("AAA", "BBB"):
            add_instrument(one, symbol)
        for session in (OLDER, NEWER):
            opened = _open(session)
            for symbol in ("AAA", "BBB"):
                add_minute_bar(one, symbol, opened, volume=VOLUME - 100, off_tape=0)
                add_minute_bar(one, symbol, opened - HOUR, off_tape=0)
            _load(one, session)
        yield one


def _load(conn: psycopg.Connection[Any], session: date) -> None:
    opened = _open(session)
    write_session_load(
        conn,
        SessionLoad(
            session,
            SessionLoadStatus.LOADED,
            "alpaca",
            opened - 5 * HOUR,
            opened + 10 * HOUR,
            2,
            0,
            4,
        ),
    )


def test_sound_sessions_are_checked_once_newest_first(
    conn: psycopg.Connection[Any],
) -> None:
    client = Quotes()
    done = check_accuracy(conn, client, Days(), since=None, budget=None)
    assert [one.session for one in done] == [NEWER, OLDER]
    first = done[0]
    assert (first.volume_symbols, first.volume_off) == (2, 0)
    assert (first.price_symbols, first.price_off) == (2, 0)
    assert (first.extended_bars, first.extended_off) == (2, 0)
    assert first.examples == "volume: none; regular: none; extended: none"
    assert {symbol for symbol, _ in client.asked} == {"AAA", "BBB"}
    assert read_newest_results(conn, 5) == done
    assert read_due_sessions(conn) == []

    conn.execute(
        "UPDATE minute_session_loads SET published_at = now() WHERE session_date = %s",
        (OLDER,),
    )
    assert read_due_sessions(conn) == [OLDER]


def test_false_prices_are_counted_and_named(conn: psycopg.Connection[Any]) -> None:
    opened = _open(NEWER)
    add_minute_bar(conn, "AAA", opened + HOUR, price=9, off_tape=0)
    add_minute_bar(conn, "BBB", opened - 2 * HOUR, price=12, off_tape=0)
    # Marked, so that no reader gets its price.
    add_minute_bar(conn, "BBB", opened + HOUR, price=99, off_tape=15)
    result = check_accuracy(conn, Quotes(), Days(), since=None, budget=None)[0]
    assert (result.price_symbols, result.price_off) == (2, 1)
    assert (result.extended_bars, result.extended_off) == (3, 1)
    assert result.extended_far_off == 1
    assert result.examples == (
        "volume: none; regular: AAA 10.0%; extended: BBB 12:30 19.9%"
    )


def test_a_session_not_published_yet_stays_due(conn: psycopg.Connection[Any]) -> None:
    days = Days(unpublished=NEWER)
    done = check_accuracy(conn, Quotes(), days, since=None, budget=None)
    assert [one.session for one in done] == [OLDER]
    assert read_due_sessions(conn) == [NEWER]
    assert days.closes[NEWER] == datetime(2026, 12, 9, 21, tzinfo=UTC)


def test_a_refused_session_reaches_the_caller(conn: psycopg.Connection[Any]) -> None:
    with pytest.raises(PolygonError, match="403"):
        check_accuracy(conn, Quotes(), Days(refused=NEWER), since=None, budget=None)
    assert read_due_sessions(conn) == [NEWER, OLDER]


def test_a_used_up_budget_and_a_stop_begin_no_session(
    conn: psycopg.Connection[Any],
) -> None:
    assert check_accuracy(conn, Quotes(), Days(), since=None, budget=timedelta(0)) == []
    stopped = check_accuracy(
        conn, Quotes(), Days(), since=None, budget=None, should_continue=lambda: False
    )
    assert stopped == []


def test_without_quotes_nothing_is_stored(conn: psycopg.Connection[Any]) -> None:
    with pytest.raises(QuotesError, match="Alpaca answered 500"):
        check_accuracy(conn, Quotes(broken=True), Days(), since=None, budget=None)
    assert read_newest_results(conn, 5) == []


def test_volume_off_by_more_than_5_percent_is_counted_and_named(
    conn: psycopg.Connection[Any],
) -> None:
    days = Days(volume=2 * VOLUME)
    result = check_accuracy(conn, Quotes(), days, since=NEWER, budget=None)[0]
    assert (result.volume_symbols, result.volume_off) == (2, 2)
    assert result.examples.startswith("volume: AAA 50.0%, BBB 50.0%;")


def test_sessions_before_the_first_one_wanted_stay_due(
    conn: psycopg.Connection[Any],
) -> None:
    done = check_accuracy(conn, Quotes(), Days(), since=NEWER, budget=None)
    assert [one.session for one in done] == [NEWER]
    assert read_due_sessions(conn) == [OLDER]
