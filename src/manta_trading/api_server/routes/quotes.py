"""Route handler for ``GET /api/v1/quotes`` (slice 191).

Parse and refuse before any database work, then one executor call that runs the
three statements of ``read_latest_quotes`` on one pooled connection, then the
pure row rules back on the loop. No ``try/except`` (D9): a statement timeout
is a ``504`` and anything else a sanitized ``500``, at the app-level handlers.
"""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from typing import Annotated, Any

import psycopg
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi import status as http_status
from psycopg_pool import ConnectionPool

from manta_trading.api_server.deps import get_db_pool
from manta_trading.api_server.models.quotes import QuotesResponse
from manta_trading.api_server.models.responses import GATEWAY_TIMEOUT_RESPONSE
from manta_trading.api_server.quote_rows import build_quotes
from manta_trading.constants import API_MAX_QUOTE_SYMBOLS
from manta_trading.market.latest_quotes import LatestQuotesRead, read_latest_quotes

router = APIRouter()

QUOTES_TIMEOUT_RESPONSE: dict[int | str, dict[str, Any]] = {
    status: {**body, "description": "The database did not answer in time; retry later."}
    for status, body in GATEWAY_TIMEOUT_RESPONSE.items()
}
"""The shared ``504`` declaration with advice that fits quotes (D6): narrowing
a range or granularity does not apply to a quote request."""


def parse_symbols(raw: str) -> list[str]:
    """Split on commas, trim, drop empties and repeats; keep order and case (D5)."""
    return list(dict.fromkeys(p for p in (s.strip() for s in raw.split(",")) if p))


def _refuse(message: str) -> HTTPException:
    return HTTPException(
        status_code=http_status.HTTP_422_UNPROCESSABLE_CONTENT, detail=message
    )


@router.get(
    "/api/v1/quotes",
    response_model=QuotesResponse,
    responses=QUOTES_TIMEOUT_RESPONSE,
)
async def get_quotes(
    request: Request,
    pool: Annotated[ConnectionPool[psycopg.Connection[Any]], Depends(get_db_pool)],
    symbols: Annotated[
        str,
        Query(
            description=(
                "Comma-separated symbols, case-sensitive, at most "
                f"{API_MAX_QUOTE_SYMBOLS} distinct. Whitespace is trimmed and "
                "repeats are dropped; rows come back in request order."
            )
        ),
    ],
    realtime: Annotated[
        bool,
        Query(
            description=(
                "Ask for realtime prices. None are held: rows that have a close "
                "say realtime_unavailable and carry the latest daily close."
            )
        ),
    ] = False,
) -> QuotesResponse:
    """The last daily close, the split-adjusted previous close and the change
    for each requested stock or ETF, plus the latest NYSE session whose close
    should be stored by now. Every valid request is a ``200``: an unknown symbol
    or a symbol with no recent close is a row status, never a failed call."""
    if len(request.query_params.getlist("symbols")) > 1:
        raise _refuse("give symbols once, as a comma-separated list")
    wanted = parse_symbols(symbols)
    if not wanted:
        raise _refuse("symbols is empty")
    if len(wanted) > API_MAX_QUOTE_SYMBOLS:
        raise _refuse(
            f"at most {API_MAX_QUOTE_SYMBOLS} distinct symbols per request; "
            f"got {len(wanted)}"
        )
    now = datetime.now(UTC)
    loop = asyncio.get_running_loop()

    def _read() -> LatestQuotesRead:
        with pool.connection() as conn:
            return read_latest_quotes(conn, wanted, now)

    read = await loop.run_in_executor(None, _read)
    quotes = build_quotes(read, realtime)
    return QuotesResponse(
        expected_session_date=read.expected_session_date,
        count=len(quotes),
        quotes=quotes,
    )
