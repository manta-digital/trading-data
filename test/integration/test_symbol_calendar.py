"""``symbol_calendar`` and ``symbol_calendar_or_none`` (slice 193 D5)."""

from __future__ import annotations

from datetime import date
from typing import Any
from zoneinfo import ZoneInfo

import psycopg
import pytest

from manta_trading.data.base.symbol_calendar import (
    UnknownSymbolError,
    symbol_calendar,
    symbol_calendar_or_none,
)


def _instrument(
    conn: psycopg.Connection[Any], symbol: str, venue: str, calendar: str | None
) -> None:
    conn.execute(
        "INSERT INTO instruments (canonical_id, symbol, asset_class, venue, "
        "trading_calendar_id, eodhd_type, eodhd_exchange) "
        "VALUES (%s, %s, 'equity', %s, %s, 'Common Stock', 'NYSE')",
        (f"{symbol}.{venue}", symbol, venue, calendar),
    )


def test_one_calendar(migrated_db: str) -> None:
    with psycopg.connect(migrated_db) as conn:
        _instrument(conn, "ONE", "US", "NYSE")

        got = symbol_calendar_or_none(conn, "ONE")

        assert got == symbol_calendar(conn, "ONE")
        assert got is not None
        assert (got.calendar_id, got.zone) == ("NYSE", ZoneInfo("America/New_York"))
        assert isinstance(got.holidays_seeded_through, date)


def test_no_instrument_row(migrated_db: str) -> None:
    with psycopg.connect(migrated_db) as conn:
        assert symbol_calendar_or_none(conn, "ORPH") is None
        with pytest.raises(UnknownSymbolError):
            symbol_calendar(conn, "ORPH")


def test_an_instrument_with_no_calendar(migrated_db: str) -> None:
    with psycopg.connect(migrated_db) as conn:
        _instrument(conn, "NOCAL", "US", None)

        assert symbol_calendar_or_none(conn, "NOCAL") is None
        with pytest.raises(ValueError, match="NOCAL: expected one"):
            symbol_calendar(conn, "NOCAL")


@pytest.mark.parametrize("second", ["NASDAQ", None])
def test_instruments_that_disagree(migrated_db: str, second: str | None) -> None:
    with psycopg.connect(migrated_db) as conn:
        _instrument(conn, "DUP", "US", "NYSE")
        _instrument(conn, "DUP", "OTHER", second)

        for read in (symbol_calendar_or_none, symbol_calendar):
            with pytest.raises(ValueError, match="DUP: expected one"):
                read(conn, "DUP")
