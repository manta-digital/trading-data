"""Helpers for the minute restore tests (slice 179): instruments and minute bars
in the stand-ins for the backup (``restore_source_db``) and for production
(``migrated_db``)."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

import psycopg

CREATED_AT = datetime(2026, 11, 3, 4, 5, 6, tzinfo=UTC)
"""A ``created_at`` no default would give."""

BAR_COLUMNS = (
    "time, symbol, open, high, low, close, volume, created_at, instrument_id, off_tape"
)
"""The columns both databases have."""


@dataclass(frozen=True)
class Bar:
    """One minute bar. The four prices differ, so a swapped column shows."""

    time: datetime
    symbol: str
    volume: int = 700
    instrument_id: int | None = None
    off_tape: int | None = 0
    close: Decimal = Decimal("10.2500")
    created_at: datetime | None = CREATED_AT

    def row(self) -> tuple[Any, ...]:
        """The values of :data:`BAR_COLUMNS`."""
        return (
            self.time,
            self.symbol,
            self.close - 1,
            self.close + 2,
            self.close - 3,
            self.close,
            self.volume,
            self.created_at,
            self.instrument_id,
            self.off_tape,
        )


def pause_jobs(url: str) -> None:
    """Pause every job, so none compresses or refreshes under a test."""
    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute(
            "SELECT alter_job(job_id, scheduled => false) "
            "FROM timescaledb_information.jobs WHERE hypertable_name IS NOT NULL"
        )


def add_instrument(
    url: str,
    instrument_id: int,
    symbol: str,
    first_data_date: date | None = None,
    delisted_date: date | None = None,
    *,
    eodhd_type: str = "Common Stock",
) -> None:
    with psycopg.connect(url, autocommit=True) as conn:
        # Migration 082's breadth series have the first ids.
        conn.execute("DELETE FROM instruments WHERE venue = 'CALC'")
        conn.execute(
            "INSERT INTO instruments (instrument_id, canonical_id, symbol, "
            " asset_class, venue, trading_calendar_id, first_data_date, "
            " delisted_date, delisted_at_eodhd, eodhd_type, eodhd_exchange) "
            "VALUES (%s, %s, %s, 'equity', 'US', 'NYSE', %s, %s, %s, %s, 'US')",
            (
                instrument_id,
                f"EQ:{symbol}",
                symbol,
                first_data_date,
                delisted_date,
                delisted_date is not None,
                eodhd_type,
            ),
        )


def add_bars(url: str, bars: Iterable[Bar], *, provider: str | None = None) -> None:
    """Store bars. ``provider`` is for a database that has the column."""
    column = "" if provider is None else ", provider"
    placeholders = ", ".join(["%s"] * (10 if provider is None else 11))
    extra = () if provider is None else (provider,)
    with psycopg.connect(url, autocommit=True) as conn, conn.cursor() as cur:
        cur.executemany(
            f"INSERT INTO minute_ohlcv ({BAR_COLUMNS}{column}) "  # noqa: S608
            f"VALUES ({placeholders})",
            [bar.row() + extra for bar in bars],
        )


def read_bars(url: str, *, provider: bool = False) -> list[tuple[Any, ...]]:
    """Every stored bar as :data:`BAR_COLUMNS`, by symbol and time."""
    column = ", provider" if provider else ""
    with psycopg.connect(url) as conn:
        conn.execute("SET TIME ZONE 'UTC'")
        return conn.execute(
            f"SELECT {BAR_COLUMNS}{column} FROM minute_ohlcv "  # noqa: S608
            "ORDER BY symbol, time"
        ).fetchall()
