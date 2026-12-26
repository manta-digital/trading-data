"""Read the facts an instrument's metadata is built from (slice 194).

The futures facts come from the tick database, asynchronously, on the caller's
checkout. Everything else comes from the primary database, synchronously, on
one pooled connection per call: the route runs those in the executor, after the
tick checkout is given back. Each value comes from the read the instrument's
existing route uses, so the two cannot disagree.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from typing import Any

import psycopg
from psycopg_pool import ConnectionPool

from manta_trading.api_server.instrument_build import (
    CalendarFacts,
    FuturesHeld,
    KalshiFacts,
)
from manta_trading.api_server.instrument_resolve import (
    ContractMatch,
    ProductMatch,
    instrument_not_found,
)
from manta_trading.api_server.latest_bars import available_ranges
from manta_trading.api_server.queries import UniverseEdgeCache
from manta_trading.constants import CycleGranularity, SessionMode
from manta_trading.data.kalshi.constants import COLLECTED_CANDLE_PERIOD
from manta_trading.data.kalshi.serve_catalog import price_steps
from manta_trading.data.kalshi.serve_timeseries import (
    market_context,
    tape_facts,
    tape_filtered,
)
from manta_trading.data.tick.catalog_reads import CatalogContract, contracts_for
from manta_trading.data.tick.constants import calendar_for_product
from manta_trading.data.tick.get_plan import TIME_BAR_RANGE, held_sessions
from manta_trading.data.tick.manifest_reads import Conn
from manta_trading.data.tick.roll_inputs import held_session_bounds
from manta_trading.data.tick.schema_families import SchemaFamily
from manta_trading.data.tick.status_reads import shape_of
from manta_trading.market.calendar_days import (
    CalendarDataError,
    calendar_by_id,
    has_extended_hours,
    session_span,
)
from manta_trading.market.instrument_facts import InstrumentFacts
from manta_trading.market.session_bars import session_bounds

__all__ = [
    "FuturesFacts",
    "calendar_facts",
    "contract_facts",
    "equity_reads",
    "futures_reads",
    "kalshi_reads",
    "open_instant",
    "product_facts",
]

type Pool = ConnectionPool[psycopg.Connection[Any]]


@dataclass(frozen=True)
class FuturesFacts:
    """A contract's or product's definitions, and the first session held in
    each ledger family."""

    product: str
    contracts: Sequence[CatalogContract]
    first_sessions: Mapping[SchemaFamily, date | None]


# -- the tick database ---------------------------------------------------------


async def contract_facts(conn: Conn, match: ContractMatch) -> FuturesFacts:
    """One contract: its own definition row, and its own ledger sessions."""
    target = match.target
    rows = await contracts_for(conn, target.product)
    held = {
        family: await held_sessions(conn, target.instrument_id, family)
        for family in TIME_BAR_RANGE
    }
    return FuturesFacts(
        product=target.product,
        contracts=[row for row in rows if row.instrument_id == target.instrument_id],
        first_sessions=_first(held),
    )


async def product_facts(conn: Conn, match: ProductMatch) -> FuturesFacts:
    """Every contract of the product, and the product's ledger sessions."""
    entry = match.entry
    shape = shape_of(entry)
    held = {
        family: await held_session_bounds(conn, shape, family)
        for family in TIME_BAR_RANGE
    }
    return FuturesFacts(
        product=entry.product,
        contracts=await contracts_for(conn, entry.product),
        first_sessions=_first(held),
    )


def _first(
    held: Mapping[SchemaFamily, tuple[date, date] | None],
) -> dict[SchemaFamily, date | None]:
    return {
        family: None if bounds is None else bounds[0] for family, bounds in held.items()
    }


# -- the primary database ------------------------------------------------------


def calendar_facts(
    conn: psycopg.Connection[Any], instrument_id: str, calendar_id: str | None
) -> CalendarFacts:
    """The instrument's calendar and the sessions it holds.

    Raises:
        CalendarDataError: the instrument has no calendar, or the calendar has
            no sessions. Answering without one would say "always open".
    """
    if calendar_id is None:
        raise CalendarDataError(f"{instrument_id} has no trading_calendar_id")
    calendar = calendar_by_id(conn, calendar_id)
    span = session_span(conn, calendar_id)
    if span is None:
        raise CalendarDataError(f"{calendar_id} holds no trading_sessions rows")
    return CalendarFacts(
        calendar_id=calendar.calendar_id,
        zone=calendar.zone,
        has_extended_hours=has_extended_hours(conn, calendar_id),
        first_session=span[0],
        last_session=span[1],
        holidays_seeded_through=calendar.holidays_seeded_through,
    )


def open_instant(
    conn: psycopg.Connection[Any], calendar_id: str, day: date
) -> datetime:
    """The UTC instant the session dated ``day`` opens.

    Raises:
        CalendarDataError: the calendar has no session on that date, though the
            tick ledger holds one.
    """
    rows = session_bounds(conn, calendar_id, day, day, SessionMode.REGULAR)
    if not rows:
        raise CalendarDataError(
            f"{calendar_id} has no trading_sessions row for {day}, a session "
            "the tick ledger holds"
        )
    return rows[0].open.astimezone(UTC)


def equity_reads(
    pool: Pool, edges: UniverseEdgeCache, facts: InstrumentFacts
) -> tuple[CalendarFacts, dict[CycleGranularity, tuple[date, date]]]:
    """An equity's or index's calendar, and its first and last data date per
    bar family."""
    with pool.connection() as conn:
        calendar = calendar_facts(conn, facts.symbol, facts.calendar_id)
    # After the block: it checks out a connection of its own.
    return calendar, available_ranges(pool, edges, facts.symbol)


def futures_reads(pool: Pool, facts: FuturesFacts) -> tuple[CalendarFacts, FuturesHeld]:
    """The product's calendar, and the open instant of each first session."""
    calendar_id = calendar_for_product(facts.product)
    with pool.connection() as conn:
        calendar = calendar_facts(conn, facts.product, calendar_id)
        opens = {
            family: None if day is None else open_instant(conn, calendar_id, day)
            for family, day in facts.first_sessions.items()
        }
    return calendar, FuturesHeld(
        ticks=opens[SchemaFamily.TICK_TIER],
        provider_bars=opens[SchemaFamily.BAR_1M],
    )


def kalshi_reads(pool: Pool, excluded: frozenset[str], ticker: str) -> KalshiFacts:
    """A Kalshi market's price steps and what is collected for it."""
    with pool.connection() as conn:
        context = market_context(conn, ticker, period=int(COLLECTED_CANDLE_PERIOD))
        if context is None:
            # The row was there a moment ago: it was removed between the reads.
            raise instrument_not_found(ticker)
        return KalshiFacts(
            price_steps=price_steps(conn, ticker),
            context=context,
            tape=tape_facts(conn),
            tape_excluded=tape_filtered(context.series_category, excluded),
        )
