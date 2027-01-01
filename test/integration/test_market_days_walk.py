"""The walk over the sessions Polygon owes (slice 195 D2)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from typing import Any

import httpx
import psycopg
import pytest
from alpaca_minutes_support import add_instrument, emptied_database
from market_day_support import (
    NIGHT,
    WEEK,
    FakeDays,
    add_gap,
    answer_all_before,
    answered,
    gaps,
    let_a_day_pass,
    read_before,
    stored_days,
    walk,
)
from polygon_support import client_for, saved, serve
from psycopg_pool import ConnectionPool

from manta_trading.api.polygon import HISTORY
from manta_trading.constants import (
    DAILY_OWED_SESSIONS_PER_PASS,
    DAILY_REFRESH_TRAILING_SESSIONS,
)
from manta_trading.data.acquisition.daemon.market_days import SessionsFailedError
from manta_trading.data.universe.eodhd_classification import EodhdType

STOCKS = ["AAPL", "MSFT", "ZZZZ"]
"""The first two are in Polygon's saved answers."""
MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY = WEEK


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    for one in emptied_database(session_migrated_db):
        for symbol in STOCKS:
            add_instrument(one, symbol)
        read_before(one, *STOCKS)
        answer_all_before(one, FRIDAY)
        yield one


@pytest.fixture
def pool(
    session_migrated_db: str, conn: psycopg.Connection[Any]
) -> Iterator[ConnectionPool]:
    with ConnectionPool(session_migrated_db, min_size=1, max_size=2) as one:
        yield one


def owe(conn: psycopg.Connection[Any], *days: date) -> None:
    conn.execute(
        "DELETE FROM daily_session_reads WHERE session_date = ANY(%s)", (list(days),)
    )


def stamped(conn: psycopg.Connection[Any]) -> list[str]:
    rows = conn.execute(
        "SELECT symbol FROM acquisition_state WHERE granularity = 'daily'"
        " AND last_attempt_ts > now() - interval '1 day' ORDER BY symbol"
    ).fetchall()
    return [row[0] for row in rows]


def test_the_trailing_sessions_are_read_newest_first_and_stored(
    conn: psycopg.Connection[Any], pool: ConnectionPool
) -> None:
    days = FakeDays(STOCKS)
    report = walk(pool, days, STOCKS)
    assert report.completed and report.failed == []
    assert days.asked == WEEK[::-1]
    assert len(WEEK) == DAILY_REFRESH_TRAILING_SESSIONS
    assert all(stored_days(conn, symbol) == WEEK for symbol in STOCKS)
    assert answered(conn)[FRIDAY] == len(STOCKS)
    assert not walk(pool, days, STOCKS).had_work


@pytest.mark.parametrize(
    "answer", [httpx.Response(403, text=saved("stocks_refused")), "{}"]
)
def test_an_unpublished_newest_session_leaves_everything_for_the_next_firing(
    conn: psycopg.Connection[Any],
    pool: ConnectionPool,
    answer: httpx.Response | str,
) -> None:
    client = client_for(serve({FRIDAY.isoformat(): answer}), now=NIGHT)
    report = walk(pool, client, STOCKS)
    assert report.unpublished == FRIDAY and not report.completed
    report.raise_if_failed()
    assert stamped(conn) == [] and FRIDAY not in answered(conn)

    noon = NIGHT + timedelta(hours=12)
    texts = {day.isoformat(): saved(f"stocks_{THURSDAY}") for day in WEEK}
    published = client_for(serve(texts), now=noon)
    assert walk(pool, published, STOCKS, now=noon).completed
    assert stamped(conn) == STOCKS
    assert stored_days(conn, "AAPL") == WEEK
    assert stored_days(conn, "ZZZZ") == []
    assert answered(conn)[FRIDAY] == 2


@pytest.mark.parametrize(
    "answer", [httpx.Response(403, text=saved("stocks_refused")), "{}"]
)
def test_an_older_session_without_bars_fails_and_is_asked_for_again(
    conn: psycopg.Connection[Any],
    pool: ConnectionPool,
    answer: httpx.Response | str,
) -> None:
    owe(conn, WEDNESDAY)
    texts: dict[str, httpx.Response | str] = {
        day.isoformat(): saved(f"stocks_{THURSDAY}") for day in WEEK
    }
    broken = client_for(serve(texts | {WEDNESDAY.isoformat(): answer}), now=NIGHT)
    report = walk(pool, broken, STOCKS)
    assert report.completed and report.failed == [WEDNESDAY]
    with pytest.raises(SessionsFailedError, match="2026-12-16"):
        report.raise_if_failed()
    assert gaps(conn, "AAPL") == [(16, 16, "FAILED_RETRYABLE", 0)]
    assert stored_days(conn, "AAPL") == [MONDAY, TUESDAY, THURSDAY, FRIDAY]
    assert FRIDAY in answered(conn) and WEDNESDAY not in answered(conn)

    assert walk(pool, client_for(serve(texts), now=NIGHT), STOCKS).failed == []
    assert gaps(conn, "AAPL") == []
    assert stored_days(conn, "AAPL") == WEEK
    assert WEDNESDAY in answered(conn)


def test_a_session_that_fails_ten_times_is_still_read(
    conn: psycopg.Connection[Any], pool: ConnectionPool
) -> None:
    owe(conn, TUESDAY)
    for _ in range(10):
        report = walk(pool, FakeDays(STOCKS, refused=[TUESDAY]), STOCKS)
        assert report.failed == [TUESDAY]
        assert gaps(conn, "AAPL") == [(15, 15, "FAILED_RETRYABLE", 0)]
        let_a_day_pass(conn)
    assert walk(pool, FakeDays(STOCKS), STOCKS).failed == []
    assert gaps(conn, "AAPL") == []
    assert stored_days(conn, "AAPL") == WEEK


def test_a_failed_repeat_leaves_what_the_first_answer_said(
    conn: psycopg.Connection[Any], pool: ConnectionPool
) -> None:
    add_gap(conn, "ZZZZ", MONDAY, MONDAY, "PROVIDER_HOLE", 0)
    report = walk(pool, FakeDays(STOCKS, refused=[MONDAY]), STOCKS)
    assert report.failed == [MONDAY]
    assert gaps(conn, "ZZZZ") == [(14, 14, "PROVIDER_HOLE", 0)]
    assert gaps(conn, "AAPL") == []
    assert not walk(pool, FakeDays(STOCKS), STOCKS).had_work


def test_only_answered_sessions_that_fail_leave_every_stock_alone(
    conn: psycopg.Connection[Any], pool: ConnectionPool
) -> None:
    """A quiet night with nothing owed, and Polygon is down."""
    assert walk(pool, FakeDays(STOCKS), STOCKS).completed
    let_a_day_pass(conn)
    report = walk(pool, FakeDays(STOCKS, refused=WEEK), STOCKS)
    assert report.completed and sorted(report.failed) == WEEK
    assert not report.not_stored and not report.outcomes
    assert all(stored_days(conn, symbol) == WEEK for symbol in STOCKS)


@pytest.mark.parametrize("refused", [[], [TUESDAY]])
def test_a_killed_walk_goes_on_with_the_stocks_left(
    conn: psycopg.Connection[Any], pool: ConnectionPool, refused: list[date]
) -> None:
    owe(conn, *refused)
    killed = walk(pool, FakeDays(STOCKS, refused=refused), STOCKS, stop_after=1)
    assert not killed.completed and stamped(conn) == ["AAPL"]
    assert FRIDAY not in answered(conn)

    resumed = walk(pool, FakeDays(STOCKS), STOCKS)
    # The failed session is asked for again, so the first stock is still to do.
    assert list(resumed.outcomes) == (STOCKS if refused else STOCKS[1:])
    assert answered(conn).keys() >= {TUESDAY, FRIDAY}
    assert all(stored_days(conn, symbol) == WEEK for symbol in STOCKS)
    assert gaps(conn, "AAPL") == []


def test_a_walk_killed_while_it_reads_writes_nothing(
    conn: psycopg.Connection[Any], pool: ConnectionPool
) -> None:
    killed = walk(pool, FakeDays(STOCKS), STOCKS, stop_after=0)
    assert not killed.completed and killed.unpublished is None
    assert stamped(conn) == []


def test_some_symbols_alone_leave_the_session_owed(
    conn: psycopg.Connection[Any], pool: ConnectionPool
) -> None:
    report = walk(pool, FakeDays(STOCKS), STOCKS[:2], covers_all=False)
    assert report.completed
    assert stored_days(conn, "MSFT") == WEEK
    assert FRIDAY not in answered(conn)
    assert list(walk(pool, FakeDays(STOCKS), STOCKS).outcomes) == ["ZZZZ"]
    assert FRIDAY in answered(conn)


def test_a_new_stock_is_left_out_and_does_not_hold_the_session_back(
    conn: psycopg.Connection[Any], pool: ConnectionPool
) -> None:
    add_instrument(conn, "NEWW")
    add_instrument(conn, "DEAD")
    read_before(conn, "DEAD")
    conn.execute(
        "UPDATE acquisition_state SET last_attempt_outcome = 'transient_failure'"
        " WHERE symbol = 'DEAD'"
    )
    everyone = [*STOCKS, "NEWW", "DEAD"]
    report = walk(pool, FakeDays(everyone), everyone)
    assert report.new_stocks == 2
    assert stored_days(conn, "NEWW") == stored_days(conn, "DEAD") == []
    assert FRIDAY in answered(conn)


def test_only_stored_stock_bars_are_counted(
    conn: psycopg.Connection[Any], pool: ConnectionPool
) -> None:
    add_instrument(conn, "GSPC.INDX", kind=EodhdType.INDEX)
    conn.execute(
        "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume)"
        " VALUES (%s, 'GSPC.INDX', 1, 1, 1, 1, 0)",
        (datetime(2026, 12, 18, tzinfo=UTC),),
    )
    walk(pool, FakeDays([*STOCKS, "GSPC.INDX", "UNKNOWN"]), [*STOCKS, "GSPC.INDX"])
    assert answered(conn)[FRIDAY] == len(STOCKS)
    assert stored_days(conn, "GSPC.INDX") == [FRIDAY]
    assert stored_days(conn, "UNKNOWN") == []


def test_many_owed_sessions_take_more_than_one_pass(
    conn: psycopg.Connection[Any], pool: ConnectionPool
) -> None:
    rows = conn.execute(
        "SELECT session_date FROM trading_sessions WHERE calendar_id = 'NYSE'"
        " AND session_date < %s ORDER BY session_date DESC LIMIT 25",
        (MONDAY,),
    ).fetchall()
    owed = [row[0] for row in rows]
    before_history = NIGHT.date() - HISTORY - timedelta(days=5)
    owe(conn, *owed)
    conn.execute(
        "DELETE FROM daily_session_reads WHERE session_date < %s",
        (before_history + timedelta(days=5),),
    )

    first = FakeDays(STOCKS)
    walk(pool, first, STOCKS)
    older = WEEK[::-1] + owed[:DAILY_OWED_SESSIONS_PER_PASS]
    assert first.asked == older
    # Every stock is stamped, yet none has the sessions that are still owed.
    second = FakeDays(STOCKS)
    walk(pool, second, STOCKS)
    assert second.asked == WEEK[::-1] + owed[DAILY_OWED_SESSIONS_PER_PASS:]
    assert stored_days(conn, "ZZZZ") == sorted([*WEEK, *owed])
    assert not walk(pool, second, STOCKS).had_work


def test_a_clock_ahead_of_the_servers_loses_no_session(
    conn: psycopg.Connection[Any],
    pool: ConnectionPool,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The stamps come from this host's clock, ``answered_at`` from the server's. A
    stamp that looks later than the walk's end must not pass for the next walk's."""
    from manta_trading.data.acquisition.daemon import market_days

    real = market_days.mark_answered

    def ahead(db: Any, days: list[date]) -> None:
        db.execute(
            "UPDATE acquisition_state SET last_attempt_ts = clock_timestamp()"
            " + interval '1 second' WHERE granularity = 'daily'"
        )
        real(db, days)

    monkeypatch.setattr(market_days, "mark_answered", ahead)
    walk(pool, FakeDays(STOCKS), STOCKS)
    owe(conn, MONDAY)
    assert list(walk(pool, FakeDays(STOCKS), STOCKS).outcomes) == STOCKS


def test_a_stock_that_cannot_be_stored_keeps_the_session_owed(
    conn: psycopg.Connection[Any],
    pool: ConnectionPool,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from manta_trading.data.acquisition.daemon import market_days

    real = market_days.insert_daily_bars

    def broken(db: Any, symbol: str, bars: list[dict[str, Any]]) -> set[date]:
        if symbol == "MSFT":
            raise RuntimeError("disk full")
        return real(db, symbol, bars)

    monkeypatch.setattr(market_days, "insert_daily_bars", broken)
    report = walk(pool, FakeDays(STOCKS), STOCKS)
    assert report.not_stored == ["MSFT"] and FRIDAY not in answered(conn)
    monkeypatch.undo()
    assert list(walk(pool, FakeDays(STOCKS), STOCKS).outcomes) == ["MSFT"]
    assert FRIDAY in answered(conn)
