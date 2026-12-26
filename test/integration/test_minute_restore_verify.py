"""The verify step's comparison of production with the backup (slice 179)."""

from __future__ import annotations

import time
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from typing import Any

import psycopg
import pytest
from minute_restore_support import Bar, add_bars, add_instrument, pause_jobs
from script_loader import load_script

restore: Any = load_script("minute_restore")
checks: Any = load_script("cutover_179_checks")

BEGAN, LAST_OLD, FIRST_NEW = date(2024, 4, 4), date(2024, 4, 10), date(2024, 4, 12)
CUT = datetime(2024, 4, 11, 4, tzinfo=UTC)
"""The midnight ET that ends the split ticker's old company."""
WEEKS = [restore.Week(datetime(2024, 4, day, tzinfo=UTC)) for day in (4, 11)]
EARLY, LATE = WEEKS[0].start + timedelta(hours=15), CUT + timedelta(days=1, hours=11)
GAP = (datetime(2021, 3, 1, 14, 30, tzinfo=UTC), datetime(2021, 3, 5, 21, tzinfo=UTC))


def add_gap(
    url: str, symbol: str, status: str = "PROVIDER_HOLE", tries: int = 2
) -> None:
    with psycopg.connect(url) as conn:
        conn.execute(
            "INSERT INTO data_gaps (symbol, granularity, gap_start, gap_end,"
            " fetch_status, attempt_count) VALUES (%s, 'minute', %s, %s, %s, %s)",
            (symbol, *GAP, status, tries),
        )


@pytest.fixture
def urls(restore_source_db: str, migrated_db: str) -> tuple[str, str]:
    """IBM is plain; GONE was renamed and REUSED split after the backup."""
    for url in (restore_source_db, migrated_db):
        pause_jobs(url)
    for number, symbol in enumerate(("IBM", "GONE", "REUSED"), start=9001):
        add_instrument(restore_source_db, number, symbol, BEGAN)
    add_instrument(migrated_db, 9001, "IBM", BEGAN)
    add_instrument(migrated_db, 9002, "GONE_old", BEGAN, FIRST_NEW)
    add_instrument(migrated_db, 9003, "REUSED", FIRST_NEW)
    add_instrument(migrated_db, 9004, "REUSED_old", BEGAN, LAST_OLD)
    symbols = ("IBM", "GONE", "REUSED")
    add_bars(restore_source_db, [Bar(t, s) for t in (EARLY, LATE) for s in symbols])
    # After the restored history: no part of the comparison.
    add_bars(restore_source_db, [Bar(datetime(2026, 12, 7, 15, tzinfo=UTC), "IBM")])
    for symbol in symbols:
        add_gap(restore_source_db, symbol)
    for symbol in ("IBM", "GONE_old", "REUSED_old"):
        add_gap(migrated_db, symbol)
    with (
        restore.connect(restore_source_db, read_only=True) as backup,
        restore.connect(migrated_db, read_only=False) as production,
    ):
        moves = checks.read_map(backup, production)
        assert len(moves.renames) == len(moves.splits) == 1
        for week in WEEKS:
            restore.load_week(backup, production, moves, week)
    return restore_source_db, migrated_db


def compare(urls: tuple[str, str], what: Callable[[Any, Any], str]) -> str:
    with (
        restore.connect(urls[0], read_only=True) as backup,
        restore.connect(urls[1], read_only=True) as production,
    ):
        return what(backup, production)


def change(url: str, statement: str) -> None:
    with psycopg.connect(url) as conn:
        assert conn.execute(statement).rowcount == 1


def test_a_complete_restore_passes(urls: tuple[str, str]) -> None:
    assert "6 bars of 4 symbols" in compare(urls, checks.compare_bars)
    assert "2 rows" in compare(urls, checks.compare_gap_rows)


@pytest.mark.parametrize(
    ("statement", "message"),
    [
        (
            f"DELETE FROM minute_ohlcv WHERE symbol = 'IBM' AND time = '{EARLY}'",
            "IBM 1 instead of 2; 5 bars instead of 6",
        ),
        (
            "UPDATE minute_ohlcv SET symbol = 'REUSED' WHERE symbol = 'REUSED_old'",
            "REUSED 2 instead of 1, REUSED_old 0 instead of 1",
        ),
        (
            "UPDATE minute_ohlcv SET provider = 'other' WHERE symbol = 'REUSED'",
            "bars of another provider: other",
        ),
        (
            "INSERT INTO minute_ohlcv (time, symbol, open, high, low, close, volume,"
            " provider) VALUES ('2026-12-07 15:00Z', 'REUSED', 1, 1, 1, 1, 1, 'eodhd')",
            "bars after the restored history: REUSED",
        ),
    ],
    ids=["missing", "wrong-symbol", "provider", "later"],
)
def test_a_wrong_bar_is_named(
    urls: tuple[str, str], statement: str, message: str
) -> None:
    change(urls[1], statement)
    with pytest.raises(checks.CheckFailed) as failed:
        compare(urls, checks.compare_bars)
    assert message in str(failed.value)


@pytest.mark.parametrize("symbol", ["IBM", "GONE_old"])
def test_a_changed_gap_row_is_named(urls: tuple[str, str], symbol: str) -> None:
    change(urls[1], f"UPDATE data_gaps SET attempt_count = 3 WHERE symbol = '{symbol}'")
    with pytest.raises(checks.CheckFailed, match=f"symbols: {symbol}$"):
        compare(urls, checks.compare_gap_rows)


def test_a_changed_gap_row_of_a_split_ticker_passes(urls: tuple[str, str]) -> None:
    change(
        urls[1], "UPDATE data_gaps SET attempt_count = 3 WHERE symbol = 'REUSED_old'"
    )
    compare(urls, checks.compare_gap_rows)


def test_the_timed_reads_and_the_last_day_read_the_database(
    urls: tuple[str, str],
) -> None:
    with restore.connect(urls[1], read_only=True) as production:
        reads = checks.status_reads(production, ["GAPS", "STALE", "FAILED"])
        said = checks.check_times(reads, time.monotonic)
        assert checks.last_bar_day(production, "REUSED") == FIRST_NEW
    assert "max(last_bucket) of minute_coverage" in said
    assert "max(time) of minute_ohlcv" in said
