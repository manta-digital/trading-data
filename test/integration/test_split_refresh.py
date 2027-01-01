"""The nightly split refresh on a migrated database (issue #107)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from typing import Any

import httpx
import psycopg
import pytest
from alpaca_minutes_support import add_daily_bar, add_instrument, emptied_database

from manta_trading.cli.commands.health import HealthCheck
from manta_trading.cli.commands.health_rounds import gather_rounds
from manta_trading.data.acquisition.daemon.runner import QUOTA_BUCKET_VAR
from manta_trading.data.acquisition.quota import QuotaBucket
from manta_trading.data.adjustment.refresh_queue import (
    DAILY_PRICES,
    DIVIDENDS,
    SPLITS,
    read_due_symbols,
)
from manta_trading.data.adjustment.split_refresh import (
    SplitRefreshReport,
    refresh_splits,
)

TODAY = date(2026, 12, 29)


@pytest.fixture
def conn(provisioned_roles: tuple[str, str]) -> Iterator[psycopg.Connection[Any]]:
    for one in emptied_database(provisioned_roles[0]):
        one.execute("DELETE FROM splits")
        one.execute("DELETE FROM acquisition_state")
        yield one


def unhurried_bucket() -> QuotaBucket:
    """A quota bucket on its own clock: waiting for credits takes no time."""
    clock = [0.0]

    def sleep(seconds: float) -> None:
        clock[0] += seconds

    return QuotaBucket(now=lambda: clock[0], sleep=sleep)


class Eodhd:
    """EODHD's two split answers: a symbol's history and a day's list."""

    def __init__(self) -> None:
        self.history: dict[str, list[tuple[str, str]]] = {}
        self.status: dict[str, int] = {}
        self.daily_lists_break = False
        self.asked: list[str] = []

    def answer(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if "eod-bulk-last-day" in path:
            if self.daily_lists_break:
                return httpx.Response(200, json={"message": "try later"})
            day = request.url.params["date"]
            return httpx.Response(
                200,
                json=[
                    {"code": symbol, "date": day, "split": ratio}
                    for symbol, splits in self.history.items()
                    for ex_date, ratio in splits
                    if ex_date == day
                ],
            )
        symbol = path.rsplit("/", 1)[1].removesuffix(".US")
        self.asked.append(symbol)
        splits = self.history.get(symbol, [])
        return httpx.Response(
            self.status.get(symbol, 200),
            json=[{"date": day, "split": ratio} for day, ratio in splits],
        )

    def refresh(
        self, conn: psycopg.Connection[Any], limit: int = 100
    ) -> SplitRefreshReport:
        token = QUOTA_BUCKET_VAR.set(unhurried_bucket())
        try:
            with httpx.Client(transport=httpx.MockTransport(self.answer)) as client:
                return refresh_splits(
                    conn, client, api_key="k", today=TODAY, limit=limit
                )
        finally:
            QUOTA_BUCKET_VAR.reset(token)


@pytest.fixture
def eodhd() -> Eodhd:
    return Eodhd()


def splits_check(conn: psycopg.Connection[Any], now: datetime) -> HealthCheck:
    return next(one for one in gather_rounds(conn, now) if one.name == "splits")


def store(conn: psycopg.Connection[Any], symbol: str, day: str, to: int) -> None:
    conn.execute("INSERT INTO splits VALUES (%s, %s, %s, 1)", (symbol, day, to))


def stored(conn: psycopg.Connection[Any], symbol: str) -> list[tuple[str, float]]:
    rows = conn.execute(
        "SELECT ex_date, ratio_to / ratio_from FROM splits WHERE symbol = %s"
        " ORDER BY ex_date",
        (symbol,),
    ).fetchall()
    return [(str(day), float(ratio)) for day, ratio in rows]


def test_a_symbol_never_read_gets_its_whole_history(
    conn: psycopg.Connection[Any], eodhd: Eodhd
) -> None:
    add_instrument(conn, "XLE")
    eodhd.history["XLE"] = [("2025-12-05", "2.000000/1.000000")]
    report = eodhd.refresh(conn)
    assert stored(conn, "XLE") == [("2025-12-05", 2.0)]
    assert (report.symbols, report.added) == (1, 1)


def test_a_moved_ex_date_leaves_one_split(
    conn: psycopg.Connection[Any], eodhd: Eodhd
) -> None:
    add_instrument(conn, "CVNA")
    store(conn, "CVNA", "2026-05-07", 5)
    store(conn, "CVNA", "2026-05-08", 5)
    eodhd.history["CVNA"] = [("2026-05-08", "5.000000/1.000000")]
    report = eodhd.refresh(conn)
    assert stored(conn, "CVNA") == [("2026-05-08", 5.0)]
    assert report.removed == 1


def test_a_late_split_is_read_before_its_symbol_is_due(
    conn: psycopg.Connection[Any], eodhd: Eodhd
) -> None:
    for symbol in ("AAA", "ENLV", "ZZZ"):
        add_instrument(conn, symbol)
    eodhd.refresh(conn)
    eodhd.asked.clear()
    eodhd.history["ENLV"] = [("2026-12-10", "1.000000/5.000000")]
    eodhd.refresh(conn, limit=1)
    assert eodhd.asked == ["ENLV", "AAA"]
    assert stored(conn, "ENLV") == [("2026-12-10", 0.2)]


def add_prices(
    conn: psycopg.Connection[Any], symbol: str, before: str, after: str
) -> None:
    """Three days at ``before``, then three at ``after`` from 2026-12-10 on."""
    for day in range(7, 13):
        price = before if day < 10 else after
        add_daily_bar(conn, symbol, date(2026, 12, day), high=price, low=price)


def test_a_recent_split_eodhd_drops_goes_when_prices_did_not_move(
    conn: psycopg.Connection[Any], eodhd: Eodhd
) -> None:
    add_instrument(conn, "FGL")
    add_prices(conn, "FGL", "10", "10")
    store(conn, "FGL", "2020-01-02", 3)
    store(conn, "FGL", "2026-12-10", 10)
    eodhd.history["FGL"] = [("2020-01-02", "3.000000/1.000000")]
    eodhd.refresh(conn, limit=0)
    assert stored(conn, "FGL") == [("2020-01-02", 3.0)]


def test_a_split_eodhd_lost_stays(conn: psycopg.Connection[Any], eodhd: Eodhd) -> None:
    add_instrument(conn, "COST")
    add_prices(conn, "COST", "20", "10")
    store(conn, "COST", "2026-12-10", 2)
    store(conn, "COST", "1993-10-22", 2)  # no bars: nothing speaks against it
    assert eodhd.refresh(conn).removed == 0
    assert stored(conn, "COST") == [("1993-10-22", 2.0), ("2026-12-10", 2.0)]


def test_a_listed_split_the_prices_contradict_is_not_stored(
    conn: psycopg.Connection[Any], eodhd: Eodhd
) -> None:
    add_instrument(conn, "AXNX")
    add_prices(conn, "AXNX", "10", "10")
    eodhd.history["AXNX"] = [("2026-12-10", "1.000000/5.000000")]
    report = eodhd.refresh(conn)
    assert stored(conn, "AXNX") == []
    assert (report.added, report.refused) == (0, 1)


def test_a_split_does_not_move_to_a_date_that_is_refused(
    conn: psycopg.Connection[Any], eodhd: Eodhd
) -> None:
    add_instrument(conn, "CUBT")
    for day in range(9, 19):  # bars only around the listed date, and flat
        add_daily_bar(conn, "CUBT", date(2026, 12, day))
    store(conn, "CUBT", "2026-12-08", 5)
    eodhd.history["CUBT"] = [("2026-12-15", "5.000000/1.000000")]
    eodhd.refresh(conn)
    assert stored(conn, "CUBT") == [("2026-12-08", 5.0)]


def test_a_split_corrected_from_another_source_stands(
    conn: psycopg.Connection[Any], eodhd: Eodhd
) -> None:
    """GRN: EODHD lists its 5:1 split of 2021-06-04 as 1:5."""
    add_instrument(conn, "GRN")
    conn.execute("INSERT INTO splits VALUES ('GRN', '2021-06-04', 5, 1, 'alpaca')")
    eodhd.history["GRN"] = [("2021-06-04", "1.000000/5.000000")]
    report = eodhd.refresh(conn)
    assert stored(conn, "GRN") == [("2021-06-04", 5.0)]
    assert (report.changed, report.refused) == (0, 0)


def test_a_former_holder_of_a_ticker_has_no_turn(
    conn: psycopg.Connection[Any], eodhd: Eodhd
) -> None:
    """EODHD lists the splits of the later company under it."""
    for symbol in ("TEN", "TEN_old", "TEN_old1"):
        add_instrument(conn, symbol)
    assert read_due_symbols(conn, SPLITS, 10) == ["TEN"]
    assert read_due_symbols(conn, DIVIDENDS, 10) == ["TEN"]
    assert len(read_due_symbols(conn, DAILY_PRICES, 10)) == 3


def test_an_unreadable_answer_skips_only_its_symbol(
    conn: psycopg.Connection[Any], eodhd: Eodhd
) -> None:
    for symbol in ("AAA", "BBB"):
        add_instrument(conn, symbol)
    eodhd.history = {
        "AAA": [("2020-01-02", "nonsense")],
        "BBB": [("2020-01-02", "2.000000/1.000000")],
    }
    report = eodhd.refresh(conn)
    assert report.failed == ["AAA"]
    assert stored(conn, "BBB") == [("2020-01-02", 2.0)]
    assert read_due_symbols(conn, SPLITS, 1) == ["AAA"]


def test_an_unreadable_daily_list_leaves_the_due_symbols(
    conn: psycopg.Connection[Any], eodhd: Eodhd
) -> None:
    add_instrument(conn, "XLE")
    eodhd.history["XLE"] = [("2025-12-05", "2.000000/1.000000")]
    eodhd.daily_lists_break = True
    eodhd.refresh(conn)
    assert stored(conn, "XLE") == [("2025-12-05", 2.0)]


def test_a_changed_ratio_is_taken_and_a_split_without_a_jump_is_dropped(
    conn: psycopg.Connection[Any], eodhd: Eodhd
) -> None:
    for symbol, after in (("GOOD", "10"), ("BAD", "20")):
        add_instrument(conn, symbol)
        add_prices(conn, symbol, "20", after)
        store(conn, symbol, "2026-12-10", 3)
        eodhd.history[symbol] = [("2026-12-10", "2.000000/1.000000")]
    report = eodhd.refresh(conn)
    assert stored(conn, "GOOD") == [("2026-12-10", 2.0)]
    assert stored(conn, "BAD") == []
    assert (report.changed, report.refused) == (1, 1)


def test_a_spent_quota_stops_the_refresh(
    conn: psycopg.Connection[Any], eodhd: Eodhd
) -> None:
    add_instrument(conn, "AAA")
    eodhd.status["AAA"] = 402
    with pytest.raises(RuntimeError, match="402"):
        eodhd.refresh(conn)
    assert read_due_symbols(conn, SPLITS, 1) == ["AAA"]


def test_health_fails_until_every_listed_symbol_is_read(
    conn: psycopg.Connection[Any], eodhd: Eodhd
) -> None:
    add_instrument(conn, "AAA")
    now = datetime.now(UTC)
    assert splits_check(conn, now).ok  # added a moment ago
    assert not splits_check(conn, now + timedelta(days=4)).ok
    eodhd.refresh(conn)
    assert splits_check(conn, now + timedelta(days=4)).ok
    assert not splits_check(conn, now + timedelta(days=50)).ok


def test_the_stored_volume_follows_the_history(
    conn: psycopg.Connection[Any], eodhd: Eodhd
) -> None:
    """A split that comes, then goes again because the prices speak against it."""
    add_instrument(conn, "XLE")
    add_daily_bar(conn, "XLE", date(2025, 12, 4), volume=100)
    eodhd.history["XLE"] = [("2025-12-05", "2.000000/1.000000")]
    eodhd.refresh(conn)
    assert volumes(conn, "XLE") == [200]
    add_daily_bar(conn, "XLE", date(2025, 12, 5), volume=100)
    for day in (3, 8):
        add_daily_bar(conn, "XLE", date(2025, 12, day), volume=0)
    eodhd.refresh(conn)
    assert stored(conn, "XLE") == []
    assert volumes(conn, "XLE") == [0, 100, 100, 0]


def volumes(conn: psycopg.Connection[Any], symbol: str) -> list[int]:
    rows = conn.execute(
        "SELECT volume FROM daily_ohlcv WHERE symbol = %s ORDER BY time", (symbol,)
    ).fetchall()
    return [row[0] for row in rows]
