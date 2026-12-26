"""Route handler for ``GET /api/v1/instruments/{instrument_id}`` (slice 194).

One shape for every market. The primary database is read in the executor; the
tick database only for an id that can be futures (D2), on a checkout that is
given back before the next primary read.
"""

from __future__ import annotations

import asyncio
from typing import Annotated, Any

import psycopg
from fastapi import APIRouter, Depends, FastAPI, Query, Request
from psycopg_pool import ConnectionPool
from starlette import status as http_status

from manta_trading.api_server.deps import (
    get_db_pool,
    get_kalshi_trades_excluded,
    get_universe_edges,
)
from manta_trading.api_server.instrument_build import (
    contract_instrument,
    equity_instrument,
    kalshi_instrument,
    product_instrument,
)
from manta_trading.api_server.instrument_reads import (
    FuturesFacts,
    equity_reads,
    futures_facts,
    futures_reads,
    kalshi_reads,
)
from manta_trading.api_server.instrument_resolve import (
    ContractMatch,
    EquityMatch,
    KalshiMatch,
    Match,
    can_be_contract,
    contract_matches,
    pick,
    primary_matches,
    product_matches,
)
from manta_trading.api_server.models.instruments import InstrumentResponse, MarketId
from manta_trading.api_server.models.responses import (
    GATEWAY_TIMEOUT_RESPONSE,
    TICK_UNAVAILABLE_RESPONSE,
    ErrorResponse,
)
from manta_trading.api_server.queries import UniverseEdgeCache
from manta_trading.api_server.tick_access import tick_checkout, tick_errors
from manta_trading.data.tick.manifest_reads import Conn

router = APIRouter()

type Pool = ConnectionPool[psycopg.Connection[Any]]

_NOT_FOUND: dict[int | str, dict[str, Any]] = {
    http_status.HTTP_404_NOT_FOUND: {
        "model": ErrorResponse,
        "description": "No instrument has this id, or none in the `market` asked for.",
    }
}

_MARKET_DESCRIPTION = (
    "The market to look in. Required for an id that names instruments in more"
    " than one market, such as `ES`; omitting it there is a `422` that lists the"
    " markets to choose from."
)


@router.get(
    "/api/v1/instruments/{instrument_id}",
    responses=_NOT_FOUND | TICK_UNAVAILABLE_RESPONSE | GATEWAY_TIMEOUT_RESPONSE,
)
async def get_instrument(
    request: Request,
    instrument_id: str,
    pool: Annotated[ConnectionPool[psycopg.Connection[Any]], Depends(get_db_pool)],
    edges: Annotated[UniverseEdgeCache, Depends(get_universe_edges)],
    excluded: Annotated[frozenset[str], Depends(get_kalshi_trades_excluded)],
    market: Annotated[MarketId | None, Query(description=_MARKET_DESCRIPTION)] = None,
) -> InstrumentResponse:
    """What one instrument is and what is held for it, in one shape for every
    market: an equity or index symbol, a futures contract, a futures product or
    a Kalshi market, by the id its data routes take."""
    loop = asyncio.get_running_loop()

    def _lookup() -> list[Match]:
        with pool.connection() as conn:
            return primary_matches(conn, instrument_id, market)

    matches = await loop.run_in_executor(None, _lookup)
    matches += product_matches(instrument_id, market)
    found = await _resolve(request.app, instrument_id, market, matches)
    return await loop.run_in_executor(None, _describe, found, pool, edges, excluded)


type _Found = EquityMatch | KalshiMatch | FuturesFacts


async def _resolve(
    app: FastAPI, instrument_id: str, market: MarketId | None, matches: list[Match]
) -> _Found:
    """The one match, after asking the tick database when the id can be a
    contract. A product is picked before the checkout, so an ambiguous one is
    refused with the tick database down."""
    if can_be_contract(instrument_id, market):
        async with tick_checkout(app) as conn:
            with tick_errors(app):
                matches += await contract_matches(conn, instrument_id)
            return await _with_futures(app, conn, pick(instrument_id, matches))
    found = pick(instrument_id, matches)
    if isinstance(found, EquityMatch | KalshiMatch):
        return found
    async with tick_checkout(app) as conn:
        return await _with_futures(app, conn, found)


async def _with_futures(app: FastAPI, conn: Conn, found: Match) -> _Found:
    """A futures match with its facts; any other match as it is."""
    if isinstance(found, EquityMatch | KalshiMatch):
        return found
    with tick_errors(app):
        return await futures_facts(conn, found)


def _describe(
    found: _Found, pool: Pool, edges: UniverseEdgeCache, excluded: frozenset[str]
) -> InstrumentResponse:
    """Blocking: read the primary facts of ``found`` and build its response."""
    if isinstance(found, EquityMatch):
        calendar, ranges = equity_reads(pool, edges, found.facts)
        return equity_instrument(found.facts, calendar, ranges)
    if isinstance(found, KalshiMatch):
        return kalshi_instrument(
            found.row, kalshi_reads(pool, excluded, found.row.ticker)
        )
    calendar, held = futures_reads(pool, found)
    if isinstance(found.match, ContractMatch):
        # A contract's facts hold its one definition row.
        (contract,) = found.contracts
        return contract_instrument(
            found.match.target.contract, contract, calendar, held
        )
    return product_instrument(found.match.product, found.contracts, calendar, held)
