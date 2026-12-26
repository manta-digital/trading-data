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
    "equity_reads",
    "futures_facts",
    "futures_reads",
    "kalshi_reads",
    "open_instant",
]

type Pool = ConnectionPool[psycopg.Connection[Any]]


@dataclass(frozen=True)
class FuturesFacts:
    """A futures match, its definitions, and the first session held in each
    ledger family."""

    match: ContractMatch | ProductMatch
    contracts: Sequence[CatalogContract]
    first_sessions: Mapping[SchemaFamily, date | None]


# -- the tick database ---------------------------------------------------------


async def futures_facts(
    conn: Conn, match: ContractMatch | ProductMatch
) -> FuturesFacts:
    """What the tick database holds for a contract (its own definition row and
    ledger sessions) or a product (every contract's)."""
    contracts = await contracts_for(conn, match.product)
    if isinstance(match, ContractMatch):
        own = match.target.instrument_id
        contracts = [row for row in contracts if row.instrument_id == own]
    return FuturesFacts(
        match=match,
        contracts=contracts,
        first_sessions={
            family: await _first_session(conn, match, family)
            for family in TIME_BAR_RANGE
        },
    )


async def _first_session(
    conn: Conn, match: ContractMatch | ProductMatch, family: SchemaFamily
) -> date | None:
    if isinstance(match, ContractMatch):
        held = await held_sessions(conn, match.target.instrument_id, family)
    else:
        held = await held_session_bounds(conn, shape_of(match.entry), family)
    return None if held is None else held[0]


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
    product = facts.match.product
    calendar_id = calendar_for_product(product)
    with pool.connection() as conn:
        calendar = calendar_facts(conn, product, calendar_id)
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
