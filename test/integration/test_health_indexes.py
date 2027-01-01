"""The health row ``indexes`` (slice 195 D5)."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from datetime import date, datetime, timedelta
from typing import Any

import psycopg
import pytest
from alpaca_minutes_support import emptied_database
from index_step_support import FRIDAY_BEFORE
from index_support import add_index
from market_day_support import NIGHT, WEEK

from manta_trading.cli.commands.health import HealthCheck
from manta_trading.cli.commands.health_daily_sources import (
    INDEXES_CHECK,
    gather_indexes,
)
from manta_trading.data.acquisition.index_bars.sources import (
    IndexSource,
    IndexSources,
)
from manta_trading.providers.types import ProviderType

_, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY = WEEK
MORNING = NIGHT + timedelta(hours=12)

KEPT = IndexSources(
    {
        symbol: IndexSource(symbol, provider, code)
        for symbol, provider, code in (
            ("NDX.INDX", ProviderType.POLYGON, "NDX"),
            ("DXY.INDX", ProviderType.CALCULATED, "DXY"),
            ("US10Y.INDX", ProviderType.TREASURY, "10 Yr"),
        )
    }
)


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    yield from emptied_database(session_migrated_db)


def store(
    conn: psycopg.Connection[Any],
    *,
    ndx: Sequence[date] = WEEK,
    dxy: Sequence[date] = WEEK,
    us10y: Sequence[date] = WEEK,
) -> None:
    for symbol, days in (("NDX", ndx), ("DXY", dxy), ("US10Y", us10y)):
        source = KEPT[f"{symbol}.INDX"]
        add_index(conn, source.symbol, str(source.provider), dict.fromkeys(days, 21))


def row(conn: psycopg.Connection[Any], now: datetime = MORNING) -> HealthCheck:
    check = gather_indexes(conn, now=now, kept=KEPT)
    assert check.name == INDEXES_CHECK
    return check


def test_one_session_late_passes(conn: psycopg.Connection[Any]) -> None:
    store(conn, ndx=WEEK[:4], us10y=WEEK[:4])
    check = row(conn)
    assert check.ok, check.detail
    assert f"all 3 have {THURSDAY}" in check.detail


def test_an_index_missing_for_three_sessions_is_named(
    conn: psycopg.Connection[Any],
) -> None:
    store(conn, ndx=WEEK[:2])
    check = row(conn)
    assert not check.ok
    assert f"polygon: NDX.INDX ({TUESDAY})" in check.detail
    assert "1 of 3" in check.detail
    assert "DXY.INDX" not in check.detail


def test_the_dollar_index_without_two_sessions_is_named(
    conn: psycopg.Connection[Any],
) -> None:
    store(conn, dxy=WEEK[:3])
    check = row(conn)
    assert not check.ok
    assert f"calculated: DXY.INDX ({WEDNESDAY})" in check.detail


def test_an_index_without_any_bar_is_named(conn: psycopg.Connection[Any]) -> None:
    store(conn, us10y=())
    assert "treasury: US10Y.INDX (no bar)" in row(conn).detail


def test_a_bond_holiday_and_an_ended_index_leave_it_green(
    conn: psycopg.Connection[Any],
) -> None:
    """No yield for Thursday, a trading day; Friday's is stored."""
    store(conn, us10y=[*WEEK[:3], FRIDAY])
    a_year_ago = FRIDAY_BEFORE - timedelta(days=365)
    add_index(conn, "MOVE.INDX", "eodhd", {a_year_ago: 80})
    check = row(conn)
    assert check.ok, check.detail


def test_the_evening_after_a_bond_holiday_is_green(
    conn: psycopg.Connection[Any],
) -> None:
    """Friday has closed, but the pass has not run yet."""
    store(conn, us10y=WEEK[:3])
    assert row(conn, NIGHT).ok
    assert not row(conn).ok
