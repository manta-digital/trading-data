"""The health row ``stock bars`` (slice 195 D2)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import date, timedelta
from typing import Any

import psycopg
import pytest
from alpaca_minutes_support import add_instrument, emptied_database
from market_day_support import NIGHT, WEEK, add_gap, answer_all_before

from manta_trading.cli.commands.health import HealthCheck
from manta_trading.cli.commands.health_daily_sources import (
    STOCK_BARS_CHECK,
    gather_stock_bars,
)
from manta_trading.data.universe.eodhd_classification import EodhdType

MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY = WEEK


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    for one in emptied_database(session_migrated_db):
        answer_all_before(one, FRIDAY)
        count(one, THURSDAY, 100)
        yield one


def count(conn: psycopg.Connection[Any], day: date, bars: int) -> None:
    conn.execute(
        "INSERT INTO daily_session_reads VALUES (%s, now(), %s)"
        " ON CONFLICT (session_date) DO UPDATE SET bars = excluded.bars",
        (day, bars),
    )


def row(conn: psycopg.Connection[Any]) -> HealthCheck:
    check = gather_stock_bars(conn, now=NIGHT)
    assert check.name == STOCK_BARS_CHECK
    return check


@pytest.mark.parametrize(("bars", "ok"), [(89, False), (90, True)])
def test_a_session_short_of_the_one_before_fails(
    conn: psycopg.Connection[Any], bars: int, ok: bool
) -> None:
    count(conn, FRIDAY, bars)
    check = row(conn)
    assert check.ok is ok, check.detail
    assert f"{FRIDAY}: {bars} bars" in check.detail
    assert f"{bars}.0% of {THURSDAY}" in check.detail


def test_the_stocks_without_a_bar_are_counted(conn: psycopg.Connection[Any]) -> None:
    count(conn, FRIDAY, 98)
    for symbol in ("AAA", "BBB", "CCC", "GONE"):
        add_instrument(conn, symbol, delisted=MONDAY if symbol == "GONE" else None)
    add_instrument(conn, "GSPC.INDX", kind=EodhdType.INDEX)
    add_gap(conn, "AAA", FRIDAY, FRIDAY, "PROVIDER_HOLE", 0)
    add_gap(conn, "BBB", MONDAY, FRIDAY, "PROVIDER_HOLE", 0)
    add_gap(conn, "CCC", THURSDAY, THURSDAY, "PROVIDER_HOLE", 0)
    add_gap(conn, "GONE", FRIDAY, FRIDAY, "PROVIDER_HOLE", 0)
    add_gap(conn, "GSPC.INDX", FRIDAY, FRIDAY, "PROVIDER_HOLE", 0)
    check = row(conn)
    assert check.ok
    assert "2 active stocks without" in check.detail


def test_only_a_session_owed_for_longer_than_polygon_needs_fails(
    conn: psycopg.Connection[Any],
) -> None:
    """Friday closed 3.5 hours ago and is not answered."""
    assert row(conn).ok
    conn.execute(
        "DELETE FROM daily_session_reads WHERE session_date = %s", (WEDNESDAY,)
    )
    check = row(conn)
    assert not check.ok
    assert f"no answer from Polygon for {WEDNESDAY}" in check.detail


def test_two_owed_sessions_name_the_newer_one(conn: psycopg.Connection[Any]) -> None:
    conn.execute(
        "DELETE FROM daily_session_reads WHERE session_date = ANY(%s)",
        ([TUESDAY, WEDNESDAY],),
    )
    assert f"{WEDNESDAY} and 1 more" in row(conn).detail


def test_sessions_before_polygon_s_history_are_not_owed(
    conn: psycopg.Connection[Any],
) -> None:
    conn.execute(
        "DELETE FROM daily_session_reads WHERE session_date < %s",
        ((NIGHT - timedelta(days=729)).date(),),
    )
    assert row(conn).ok


def test_an_empty_table_fails(conn: psycopg.Connection[Any]) -> None:
    conn.execute("DELETE FROM daily_session_reads")
    check = row(conn)
    assert not check.ok
    assert "no session is answered" in check.detail
