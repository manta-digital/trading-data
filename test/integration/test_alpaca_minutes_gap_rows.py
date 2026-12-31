"""Gap rows and ``acquisition_state`` of a published session (slice 180 D6)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime
from typing import Any

import psycopg
import pytest

from manta_trading.data.acquisition.alpaca_minutes.gap_rows import (
    replace_minute_states,
    rewrite_gap_rows,
)
from manta_trading.data.gaps.calendar_reconcile import reconcile_calendar_gaps
from manta_trading.data.gaps.minute_coverage import compute_missing_minute_sessions
from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    read_session_windows,
)

SESSION = date(2026, 12, 15)
ATTEMPT = datetime(2026, 12, 6, 13, tzinfo=UTC)


@pytest.fixture
def conn(migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    with psycopg.connect(migrated_db, autocommit=True) as connection:
        yield connection


@pytest.fixture
def window(conn: psycopg.Connection[Any]) -> SessionWindow:
    return read_session_windows(conn, SESSION, SESSION)[0]


def bounds(conn: psycopg.Connection[Any], day: int) -> tuple[datetime, datetime]:
    when = date(2026, 12, day)
    [window] = read_session_windows(conn, when, when)
    return window.open, window.close


def add_gap(
    conn: psycopg.Connection[Any],
    symbol: str,
    start: datetime,
    end: datetime,
    status: str = "UNKNOWN",
    granularity: str = "minute",
) -> None:
    conn.execute(
        "INSERT INTO data_gaps VALUES (%s, %s, %s, %s, %s, %s, 2)",
        (symbol, granularity, start, end, status, ATTEMPT),
    )


def add_instrument(conn: psycopg.Connection[Any], symbol: str) -> None:
    conn.execute(
        "INSERT INTO instruments (canonical_id, symbol, asset_class, venue,"
        " trading_calendar_id, eodhd_type, eodhd_exchange, first_data_date)"
        " VALUES (%s, %s, 'equity', 'US', 'NYSE', 'Common Stock', 'NYSE',"
        " '2020-01-02')",
        (f"{symbol}.US", symbol),
    )


def gaps(conn: psycopg.Connection[Any], symbol: str) -> list[tuple[Any, ...]]:
    return conn.execute(
        "SELECT granularity, gap_start, gap_end, fetch_status, attempt_count"
        " FROM data_gaps WHERE symbol = %s ORDER BY granularity, gap_start",
        (symbol,),
    ).fetchall()


def test_rows_are_cut_whatever_their_status(
    conn: psycopg.Connection[Any], window: SessionWindow
) -> None:
    first, last = bounds(conn, 7)[0], bounds(conn, 24)[1]
    for symbol in ("ABC", "OTHER"):
        add_gap(conn, symbol, first, last)
        add_gap(conn, symbol, first, last, granularity="daily")
    add_gap(conn, "HOLE", window.open, window.close, "PROVIDER_HOLE")
    add_gap(conn, "RETRY", window.open, window.close, "FAILED_RETRYABLE")

    with conn.transaction():
        rewrite_gap_rows(conn, [window], ["ABC", "HOLE", "RETRY"])

    assert gaps(conn, "ABC") == [
        ("daily", first, last, "UNKNOWN", 2),
        ("minute", first, bounds(conn, 14)[1], "UNKNOWN", 2),
        ("minute", bounds(conn, 16)[0], last, "UNKNOWN", 2),
    ]
    attempts = conn.execute(
        "SELECT DISTINCT last_attempt_ts FROM data_gaps WHERE symbol = 'ABC'"
    ).fetchall()
    assert attempts == [(ATTEMPT,)]
    assert gaps(conn, "HOLE") == gaps(conn, "RETRY") == []
    assert gaps(conn, "OTHER") == [
        ("daily", first, last, "UNKNOWN", 2),
        ("minute", first, last, "UNKNOWN", 2),
    ]


def test_a_symbol_without_bars_gets_one_hole(
    conn: psycopg.Connection[Any], window: SessionWindow
) -> None:
    add_instrument(conn, "QUIET")
    first, last = bounds(conn, 7)[0], bounds(conn, 24)[1]
    add_gap(conn, "QUIET", first, last)
    # Before the hole is written: a session with a final answer is not missing.
    [seeded] = compute_missing_minute_sessions(
        conn, "QUIET", {}, window.start, window.end
    )

    with conn.transaction():
        rewrite_gap_rows(conn, [window], ["QUIET", "NEW"], ["QUIET", "NEW"])

    hole = (
        "minute",
        seeded.gap_start_utc,
        seeded.gap_end_utc,
        "PROVIDER_HOLE",
        1,
    )
    assert gaps(conn, "NEW") == [hole]
    assert gaps(conn, "QUIET") == [
        ("minute", first, bounds(conn, 14)[1], "UNKNOWN", 2),
        hole,
        ("minute", bounds(conn, 16)[0], last, "UNKNOWN", 2),
    ]


def test_two_rows_cut_to_the_same_part(
    conn: psycopg.Connection[Any], window: SessionWindow
) -> None:
    first, last = bounds(conn, 14)
    add_gap(conn, "ABC", first, window.close)
    add_gap(conn, "ABC", first, last, "FAILED_RETRYABLE")
    with conn.transaction():
        rewrite_gap_rows(conn, [window], ["ABC"])
    assert [row[1:3] for row in gaps(conn, "ABC")] == [(first, last)]


def test_one_minute_state_per_symbol(
    conn: psycopg.Connection[Any], window: SessionWindow
) -> None:
    for symbol in ("BARS", "EMPTY", "KEPT"):
        add_instrument(conn, symbol)
        for granularity in ("minute", "daily"):
            conn.execute(
                "INSERT INTO acquisition_state (symbol, granularity, provider,"
                " last_attempt_ts, last_attempt_outcome)"
                " VALUES (%s, %s, 'eodhd', %s, 'partial')",
                (symbol, granularity, ATTEMPT),
            )

    with conn.transaction():
        replace_minute_states(conn, ["BARS"], ["EMPTY"])

    states = conn.execute(
        "SELECT symbol, granularity, provider, last_attempt_outcome,"
        " last_attempt_ts > %s FROM acquisition_state ORDER BY 1, 2",
        (ATTEMPT,),
    ).fetchall()
    assert states == [
        ("BARS", "daily", "eodhd", "partial", False),
        ("BARS", "minute", "alpaca", "success", True),
        ("EMPTY", "daily", "eodhd", "partial", False),
        ("EMPTY", "minute", "alpaca", "empty", True),
        ("KEPT", "daily", "eodhd", "partial", False),
        ("KEPT", "minute", "eodhd", "partial", False),
    ]
    shown = conn.execute(
        "SELECT symbol, count(*) FROM data_status"
        " WHERE granularity = 'minute' AND symbol NOT LIKE '%.CALC'"
        " GROUP BY symbol ORDER BY symbol"
    ).fetchall()
    assert shown == [("BARS", 1), ("EMPTY", 1), ("KEPT", 1)]

    # The day is a session without bars, so each symbol gets one gap row, and
    # no state row is added, changed or passed over.
    reconcile_calendar_gaps(conn, {SESSION})
    assert (
        states
        == conn.execute(
            "SELECT symbol, granularity, provider, last_attempt_outcome,"
            " last_attempt_ts > %s FROM acquisition_state ORDER BY 1, 2",
            (ATTEMPT,),
        ).fetchall()
    )
    for symbol in ("BARS", "EMPTY", "KEPT"):
        minute = [row for row in gaps(conn, symbol) if row[0] == "minute"]
        assert minute == [("minute", window.open, window.close, "UNKNOWN", 0)]
