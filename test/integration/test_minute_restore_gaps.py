"""The gap rows for the sessions after the restored history (slice 179, D5)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime
from typing import Any

import psycopg
import pytest
from minute_restore_support import Bar, add_bars, add_instrument, pause_jobs
from script_loader import load_script

restore: Any = load_script("minute_restore")
gaps: Any = load_script("minute_restore_gaps")
Refused = load_script("minute_restore_map").MinuteRestoreRefused

NOW = datetime(2026, 12, 19, 12, tzinfo=UTC)
"""A Saturday: Friday the 18th is the last completed session."""
MONDAY_7_OPEN = datetime(2026, 12, 7, 14, 30, tzinfo=UTC)
FRIDAY_11_CLOSE = datetime(2026, 12, 11, 21, tzinfo=UTC)
MONDAY_14_OPEN = datetime(2026, 12, 14, 14, 30, tzinfo=UTC)
FRIDAY_18_CLOSE = datetime(2026, 12, 18, 21, tzinfo=UTC)
MONDAY_21_CLOSE = datetime(2026, 12, 21, 21, tzinfo=UTC)
EARLY_2020 = datetime(2020, 1, 2, 14, 30, tzinfo=UTC)
ATTEMPTED = datetime(2026, 12, 12, 19, tzinfo=UTC)

GapRow = tuple[datetime, datetime, str, int]
NEW_ROW: GapRow = (MONDAY_7_OPEN, FRIDAY_18_CLOSE, "UNKNOWN", 0)


@pytest.fixture
def conn(migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    pause_jobs(migrated_db)
    with restore.connect(migrated_db, read_only=False) as connection:
        yield connection


def add_symbol(
    conn: psycopg.Connection[Any],
    symbol: str,
    *,
    outcome: str | None = "success",
    delisted: date | None = None,
    eodhd_type: str = "Common Stock",
    row: GapRow | None = None,
) -> None:
    """An instrument with its minute state and at most one gap row."""
    url = conn.info.dsn + f" password={conn.info.password}"
    count = conn.execute("SELECT count(*) FROM instruments").fetchone()
    assert count is not None
    add_instrument(
        url, count[0] + 1, symbol, date(2010, 1, 4), delisted, eodhd_type=eodhd_type
    )
    conn.execute(
        "INSERT INTO acquisition_state (symbol, granularity, provider,"
        " last_attempt_ts, last_attempt_outcome)"
        " VALUES (%s, 'minute', 'eodhd', %s, %s)",
        (symbol, ATTEMPTED, outcome),
    )
    if row is not None:
        conn.execute(
            "INSERT INTO data_gaps (symbol, granularity, gap_start, gap_end,"
            " fetch_status, attempt_count) VALUES (%s, 'minute', %s, %s, %s, %s)",
            (symbol, *row),
        )


def gap_rows(conn: psycopg.Connection[Any], symbol: str) -> list[GapRow]:
    rows: list[GapRow] = conn.execute(
        "SELECT gap_start, gap_end, fetch_status, attempt_count FROM data_gaps"
        " WHERE symbol = %s AND granularity = 'minute' ORDER BY gap_start",
        (symbol,),
    ).fetchall()
    return rows


def record(conn: psycopg.Connection[Any], now: datetime = NOW) -> Any:
    return gaps.record_later_sessions(conn, now=now, say=print)


@pytest.mark.parametrize("outcome", ["success", "partial"])
def test_a_plain_symbol_gets_one_row(
    conn: psycopg.Connection[Any], outcome: str
) -> None:
    add_symbol(conn, "IBM", outcome=outcome)
    report = record(conn)
    assert (report.symbols, report.rows, report.through) == (1, 1, FRIDAY_18_CLOSE)
    assert gap_rows(conn, "IBM") == [NEW_ROW]
    state = conn.execute(
        "SELECT last_attempt_ts, last_attempt_outcome FROM acquisition_state"
    ).fetchall()
    assert state == [(ATTEMPTED, outcome)]


@pytest.mark.parametrize(
    "row",
    [
        (MONDAY_7_OPEN, FRIDAY_11_CLOSE, "PROVIDER_HOLE", 3),
        (EARLY_2020, FRIDAY_11_CLOSE, "UNKNOWN", 1),
        (EARLY_2020, FRIDAY_11_CLOSE, "FAILED_RETRYABLE", 2),
    ],
)
def test_sessions_under_a_row_are_not_recorded_again(
    conn: psycopg.Connection[Any], row: GapRow
) -> None:
    add_symbol(conn, "TRVN", row=row)
    record(conn)
    assert gap_rows(conn, "TRVN") == [
        row,
        (MONDAY_14_OPEN, FRIDAY_18_CLOSE, "UNKNOWN", 0),
    ]


def test_symbols_that_are_not_acquired_get_nothing(
    conn: psycopg.Connection[Any],
) -> None:
    add_symbol(conn, "GONE", delisted=date(2026, 12, 9))
    add_symbol(conn, "SPX.INDX", eodhd_type="INDEX")
    add_symbol(conn, "NEVER", outcome=None)
    assert record(conn).symbols == 0
    assert conn.execute("SELECT count(*) FROM data_gaps").fetchone() == (0,)


def test_a_rerun_writes_the_same_rows_and_follows_the_calendar(
    conn: psycopg.Connection[Any],
) -> None:
    add_symbol(conn, "IBM")
    record(conn)
    record(conn)
    assert gap_rows(conn, "IBM") == [NEW_ROW]
    # The grace period for late bars has not passed, then it has.
    record(conn, datetime(2026, 12, 21, 21, 29, tzinfo=UTC))
    assert gap_rows(conn, "IBM") == [NEW_ROW]
    record(conn, datetime(2026, 12, 21, 21, 30, tzinfo=UTC))
    assert gap_rows(conn, "IBM") == [(MONDAY_7_OPEN, MONDAY_21_CLOSE, "UNKNOWN", 0)]


def test_a_bar_after_the_cutoff_is_refused(
    conn: psycopg.Connection[Any], migrated_db: str
) -> None:
    add_symbol(conn, "IBM")
    add_bars(migrated_db, [Bar(MONDAY_7_OPEN, "IBM")], provider="eodhd")
    with pytest.raises(Refused, match="a minute bar is stored at 2026-12-07"):
        record(conn)
    assert gap_rows(conn, "IBM") == []


def test_the_check_finds_a_row_that_is_missing(conn: psycopg.Connection[Any]) -> None:
    add_symbol(conn, "IBM")
    add_symbol(conn, "TRVN", row=(MONDAY_7_OPEN, FRIDAY_11_CLOSE, "PROVIDER_HOLE", 3))
    record(conn)
    conn.execute("DELETE FROM data_gaps WHERE symbol = 'TRVN' AND attempt_count = 0")
    with pytest.raises(Refused, match=r"5 session\(s\) of 1 symbol\(s\).*: TRVN"):
        gaps.require_covered(conn, ["IBM", "TRVN"], FRIDAY_18_CLOSE)
