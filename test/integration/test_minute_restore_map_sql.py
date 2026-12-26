"""The minute restore's symbol map as SQL, and its readers (slice 179, D3)."""

from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any

import psycopg
import pytest
from minute_restore_support import Bar, add_bars, add_instrument, pause_jobs
from psycopg import sql
from script_loader import load_script

restore_map: Any = load_script("minute_restore_map")

CUTOFF_DAY = date(2024, 4, 2)
LAST_OLD_MINUTE = datetime(2024, 4, 2, 23, 59, tzinfo=UTC)  # 19:59 ET
FIRST_NEW_MINUTE = datetime(2024, 4, 3, 8, 0, tzinfo=UTC)  # 04:00 ET
ANT_BARS = [
    datetime(2006, 6, 7, 14, tzinfo=UTC),
    datetime(2026, 11, 19, 15, tzinfo=UTC),  # later than the new holder's start
]


@pytest.fixture
def databases(restore_source_db: str, migrated_db: str) -> tuple[str, str]:
    """ANT was renamed and its ticker given away; APAC was split."""
    backup, production = restore_source_db, migrated_db
    for url in (backup, production):
        pause_jobs(url)
    add_instrument(backup, 1, "ANT", date(2002, 3, 12), date(2006, 6, 8))
    add_instrument(backup, 585, "APAC", date(2021, 9, 14))
    add_instrument(production, 1, "ANT_old", date(2002, 3, 12), date(2006, 6, 8))
    add_instrument(production, 4, "ANT", date(2026, 11, 18))
    add_instrument(production, 585, "APAC", date(2024, 4, 3))
    add_instrument(production, 90, "APAC_old2", date(2021, 9, 14), CUTOFF_DAY)
    add_bars(
        backup,
        [Bar(at, "ANT") for at in ANT_BARS]
        + [Bar(LAST_OLD_MINUTE, "APAC"), Bar(FIRST_NEW_MINUTE, "APAC")]
        + [Bar(ANT_BARS[0], "WARR")],
    )
    return backup, production


def test_mapped_bars(databases: tuple[str, str]) -> None:
    with psycopg.connect(databases[0]) as src, psycopg.connect(databases[1]) as dst:
        symbols = restore_map.read_map(src, dst)
        mapped = restore_map.mapped_symbol(symbols, "b", "time")
        query = sql.SQL("SELECT {}, b.time FROM minute_ohlcv b {} ORDER BY 1, 2")
        rows = src.execute(query.format(mapped.symbol, mapped.join)).fetchall()
    assert rows == [
        ("ANT_old", ANT_BARS[0]),
        ("ANT_old", ANT_BARS[1]),
        ("APAC", FIRST_NEW_MINUTE),
        ("APAC_old2", LAST_OLD_MINUTE),
        ("WARR", ANT_BARS[0]),
    ]


def test_an_empty_map_changes_nothing(databases: tuple[str, str]) -> None:
    mapped = restore_map.mapped_symbol(restore_map.SymbolMap((), ()), "b", "time")
    query = sql.SQL("SELECT DISTINCT {} FROM minute_ohlcv b {} ORDER BY 1")
    with psycopg.connect(databases[0]) as src:
        rows = src.execute(query.format(mapped.symbol, mapped.join)).fetchall()
    assert rows == [("ANT",), ("APAC",), ("WARR",)]


def test_unlisted_symbols_come_from_the_coverage_view(
    databases: tuple[str, str],
) -> None:
    with psycopg.connect(databases[0], autocommit=True) as src:
        for view in ("minute_4hour_ohlcv", "minute_coverage"):
            src.execute(f"CALL refresh_continuous_aggregate('{view}', NULL, NULL)")
        assert restore_map.read_unlisted(src) == [
            restore_map.BarDates("WARR", date(2006, 6, 7), date(2006, 6, 7))
        ]
