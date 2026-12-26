"""Read the stored facts of an ``instruments`` symbol (slice 194)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Any

import psycopg

from manta_trading.constants import AssetClass

_FACTS_SQL = (
    "SELECT symbol,"
    "  asset_class,"
    "  currency,"
    "  tick_size,"
    "  lot_size,"
    "  trading_calendar_id,"
    "  first_listing_date,"
    "  delisted_at_eodhd,"
    "  delisted_date "
    "FROM instruments WHERE symbol = %s ORDER BY instrument_id"
)


class InstrumentDataError(RuntimeError):
    """Two rows carry one symbol in one market. The bars are keyed by symbol
    alone, so neither row can be called the right one: damaged reference data,
    which the API answers with a logged ``500``."""


@dataclass(frozen=True)
class InstrumentFacts:
    """One ``instruments`` row's market, terms and listing columns."""

    symbol: str
    asset_class: AssetClass
    currency: str
    tick_size: Decimal | None
    lot_size: Decimal | None
    calendar_id: str | None
    first_listing_date: date | None
    delisted: bool
    delisted_date: date | None


def instrument_facts(
    conn: psycopg.Connection[Any], symbol: str
) -> list[InstrumentFacts]:
    """Every row carrying ``symbol``; the schema allows more than one.

    Raises:
        ValueError: a row's asset class is not an :class:`AssetClass`.
    """
    rows = conn.execute(_FACTS_SQL, (symbol,)).fetchall()
    return [InstrumentFacts(row[0], AssetClass(row[1]), *row[2:]) for row in rows]
