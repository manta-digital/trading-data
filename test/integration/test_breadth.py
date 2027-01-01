"""Breadth out of stored daily bars: who counts, and on which days (slice 195 D6)."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from datetime import date
from decimal import Decimal
from typing import Any

import psycopg
import pytest
from alpaca_minutes_support import add_daily_bar, add_instrument, emptied_database

from manta_trading.data.acquisition.daemon.session_work import mark_answered
from manta_trading.data.acquisition.index_bars.breadth import (
    BREADTH_CODES,
    BreadthDay,
    count_breadth,
    read_breadth,
)
from manta_trading.data.acquisition.index_bars.sources import index_sources
from manta_trading.data.adjustment.k_factor import Split
from manta_trading.data.adjustment.split_store import store_splits
from manta_trading.providers.types import ProviderType

WEDNESDAY, THURSDAY, FRIDAY = (date(2026, 12, day) for day in (16, 17, 18))
MONDAY = date(2026, 12, 21)

Conn = psycopg.Connection[Any]


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[Conn]:
    for one in emptied_database(session_migrated_db):
        one.execute("DELETE FROM splits")
        mark_answered(one, [WEDNESDAY, THURSDAY, FRIDAY, MONDAY])
        yield one
        one.execute("DELETE FROM splits")


def add_stock(
    conn: Conn,
    symbol: str,
    closes: Mapping[date, int | str],
    *,
    exchange: str = "NYSE",
    kind: str = "Common Stock",
    volume: int = 1_000_000,
) -> None:
    add_instrument(conn, symbol)
    conn.execute(
        "UPDATE instruments SET eodhd_exchange = %s, eodhd_type = %s WHERE symbol = %s",
        (exchange, kind, symbol),
    )
    for day, close in closes.items():
        add_daily_bar(conn, symbol, day, high=close, low=close, volume=volume)


def two_days(before: int | str, after: int | str) -> dict[date, int | str]:
    return {THURSDAY: before, FRIDAY: after}


def test_up_down_and_unchanged_are_counted_for_both_exchanges(conn: Conn) -> None:
    add_stock(conn, "UP1", two_days(10, 11))
    add_stock(conn, "UP2", two_days(10, "10.01"), volume=3_000_000)
    add_stock(conn, "DOWN", two_days(10, 9), volume=2_000_000)
    add_stock(conn, "SAME", two_days(10, 10))
    add_stock(conn, "QUP", two_days(10, 11), exchange="NASDAQ", volume=500_000)
    add_stock(conn, "QDN", two_days(10, 9), exchange="NASDAQ")
    counts = count_breadth(conn, [FRIDAY])
    assert counts == {
        ("NYSE", FRIDAY): BreadthDay(2, 1, 1, Decimal(4), Decimal(2)),
        ("NASDAQ", FRIDAY): BreadthDay(1, 1, 0, Decimal("0.5"), Decimal(1)),
    }
    assert counts["NYSE", FRIDAY].trin() == Decimal(1)
    assert counts["NASDAQ", FRIDAY].trin() == Decimal(2)


def test_a_split_on_the_day_is_no_fall_and_volume_is_as_traded(conn: Conn) -> None:
    add_stock(conn, "SPLT", two_days(100, 51))
    add_stock(conn, "LATE", two_days(100, 99))
    store_splits(
        conn, "SPLT", [(Split("SPLT", FRIDAY, Decimal(2), Decimal(1)), "polygon")]
    )
    # A split after the day has doubled the stored volume of the day.
    store_splits(
        conn, "LATE", [(Split("LATE", MONDAY, Decimal(2), Decimal(1)), "polygon")]
    )
    assert count_breadth(conn, [FRIDAY]) == {
        ("NYSE", FRIDAY): BreadthDay(1, 1, 0, Decimal(1), Decimal(1))
    }


def test_a_stock_counts_on_the_days_it_traded(conn: Conn) -> None:
    add_stock(conn, "GONE", {THURSDAY: 10, FRIDAY: 9})
    conn.execute(
        "UPDATE instruments SET delisted_at_eodhd = true, delisted_date = %s", (FRIDAY,)
    )
    add_stock(conn, "NEW", {FRIDAY: 10, MONDAY: 11})
    add_stock(conn, "RARE", {WEDNESDAY: 10, FRIDAY: 11})
    assert count_breadth(conn, [FRIDAY, MONDAY]) == {
        ("NYSE", FRIDAY): BreadthDay(0, 1, 0, Decimal(0), Decimal(1)),
        ("NYSE", MONDAY): BreadthDay(1, 0, 0, Decimal(1), Decimal(0)),
    }


def test_only_common_stocks_of_the_two_exchanges_count(conn: Conn) -> None:
    add_stock(conn, "ETF", two_days(10, 11), kind="ETF")
    add_stock(conn, "IDX.INDX", two_days(10, 11), kind="INDEX")
    for symbol, exchange in (
        ("ARC", "NYSE ARCA"),
        ("MKT", "NYSE MKT"),
        ("AMX", "AMEX"),
        ("BAT", "BATS"),
    ):
        add_stock(conn, symbol, two_days(10, 11), exchange=exchange)
    assert count_breadth(conn, [FRIDAY]) == {}


def test_without_a_falling_stock_there_is_no_trin(conn: Conn) -> None:
    add_stock(conn, "UP", two_days(10, 11))
    sources = index_sources().of(ProviderType.CALCULATED)
    answers = read_breadth(conn, sources, [FRIDAY])
    assert set(answers) == {f"{code}.CALC" for code in BREADTH_CODES}
    closes = {
        symbol: answer.bars[FRIDAY].close
        for symbol, answer in answers.items()
        if answer.bars
    }
    assert closes == {
        "ADVN.CALC": 1,
        "DECN.CALC": 0,
        "UNCN.CALC": 0,
        "AVVN.CALC": 1,
        "DVCN.CALC": 0,
    }
    assert all(answer.close_only for answer in answers.values())


def test_a_session_counts_once_it_and_the_one_before_are_answered(conn: Conn) -> None:
    add_stock(conn, "UP", {THURSDAY: 10, FRIDAY: 11, MONDAY: 12})
    conn.execute("DELETE FROM daily_session_reads WHERE session_date = %s", (FRIDAY,))
    assert count_breadth(conn, [FRIDAY, MONDAY]) == {}
    mark_answered(conn, [FRIDAY])
    assert set(count_breadth(conn, [FRIDAY, MONDAY])) == {
        ("NYSE", FRIDAY),
        ("NYSE", MONDAY),
    }


def test_nothing_is_calculated_before_the_first_session(conn: Conn) -> None:
    last_year, first = date(2024, 12, 31), date(2025, 1, 2)
    earlier = date(2024, 12, 30)
    add_stock(conn, "UP", {earlier: 9, last_year: 10, first: 11})
    mark_answered(conn, [earlier, last_year, first])
    assert set(count_breadth(conn, [last_year, first])) == {("NYSE", first)}
