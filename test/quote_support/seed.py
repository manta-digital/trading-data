"""Seed instruments, daily bars and splits for the quotes tests (slice 191).

Shared by the integration and load tiers. Writes only into a database the
caller's fixture created (``migrated_db``), and never inserts
``trading_sessions`` rows: the migrated database already holds NYSE and NASDAQ
sessions through 2028.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any

import psycopg

from manta_trading.constants import (
    DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS,
    US_EQUITY_CALENDAR_ID,
    AssetClass,
)
from manta_trading.data.eodhd_ticker import EODHD_INDEX_EXCHANGE
from manta_trading.data.universe.eodhd_classification import EodhdType

PREFIX = "Q191"
"""Every seeded symbol starts with this, so none can be a real ticker."""


def seed_instrument(
    conn: psycopg.Connection[Any],
    symbol: str,
    *,
    asset_class: AssetClass = AssetClass.EQUITY,
    canonical_id: str | None = None,
) -> None:
    """Insert one ``instruments`` row the way the universe rebuild writes it."""
    is_index = asset_class == AssetClass.INDEX
    conn.execute(
        "INSERT INTO instruments (canonical_id, symbol, asset_class, venue, "
        "trading_calendar_id, eodhd_type, eodhd_exchange, first_data_date) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, '2020-01-02')",
        (
            canonical_id or (symbol if is_index else f"{symbol}.US"),
            symbol,
            asset_class,
            EODHD_INDEX_EXCHANGE if is_index else "US",
            US_EQUITY_CALENDAR_ID,
            EodhdType.INDEX if is_index else EodhdType.COMMON_STOCK,
            EODHD_INDEX_EXCHANGE if is_index else "NYSE",
        ),
    )


def seed_bars(
    conn: psycopg.Connection[Any],
    symbol: str,
    bars: Sequence[tuple[date, Decimal, int]],
) -> None:
    """Insert daily bars as ``(session_date, close, volume)``, at 00:00 UTC."""
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume) "
            "VALUES (%s::date::timestamp AT TIME ZONE 'UTC', %s, %s, %s, %s, %s, %s)",
            [
                (day, symbol, close, close, close, close, volume)
                for day, close, volume in bars
            ],
        )


def seed_split(
    conn: psycopg.Connection[Any],
    symbol: str,
    ex_date: date,
    ratio_to: Decimal,
    ratio_from: Decimal,
) -> None:
    conn.execute(
        "INSERT INTO splits (symbol, ex_date, ratio_to, ratio_from) "
        "VALUES (%s, %s, %s, %s)",
        (symbol, ex_date, ratio_to, ratio_from),
    )


def stored_sessions(
    conn: psycopg.Connection[Any], now: datetime, count: int
) -> list[date]:
    """The newest ``count`` NYSE sessions whose close is stored by ``now``
    (allowance applied), newest first."""
    cutoff = now - timedelta(hours=DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS)
    rows = conn.execute(
        "SELECT session_date FROM trading_sessions "
        "WHERE calendar_id = %s AND session_close_utc <= %s "
        "ORDER BY session_date DESC LIMIT %s",
        (US_EQUITY_CALENDAR_ID, cutoff, count),
    ).fetchall()
    return [row[0] for row in rows]
