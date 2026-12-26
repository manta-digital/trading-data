"""FastAPI application factory for the Manta Trading Data Serving API."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from functools import partial
from typing import Any

import psycopg
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from psycopg_pool import ConnectionPool
from starlette import status as http_status

from manta_trading.api_server.admission import Refusal, RefusalReason
from manta_trading.api_server.models.responses import ErrorResponse
from manta_trading.api_server.queries import UniverseEdgeCache
from manta_trading.api_server.routes.bars import router as bars_router
from manta_trading.api_server.routes.calendars import router as calendars_router
from manta_trading.api_server.routes.futures_catalog import (
    router as futures_catalog_router,
)
from manta_trading.api_server.routes.futures_series import (
    router as futures_series_router,
)
from manta_trading.api_server.routes.futures_tick_bars import (
    router as futures_tick_bars_router,
)
from manta_trading.api_server.routes.futures_time_bars import (
    router as futures_time_bars_router,
)
from manta_trading.api_server.routes.gaps import router as gaps_router
from manta_trading.api_server.routes.health import router as health_router
from manta_trading.api_server.routes.instruments import router as instruments_router
from manta_trading.api_server.routes.kalshi_catalog import (
    router as kalshi_catalog_router,
)
from manta_trading.api_server.routes.kalshi_search import (
    router as kalshi_search_router,
)
from manta_trading.api_server.routes.kalshi_timeseries import (
    router as kalshi_timeseries_router,
)
from manta_trading.api_server.routes.operations import make_credit_executor
from manta_trading.api_server.routes.operations import (
    router as operations_router,
)
from manta_trading.api_server.routes.quotes import router as quotes_router
from manta_trading.api_server.routes.status import router as status_router
from manta_trading.api_server.routes.symbols import router as symbols_router
from manta_trading.api_server.tick_access import (
    TickServiceUnavailable,
    close_tick_pool,
    open_tick_pool,
    tick_unavailable_body,
)
from manta_trading.config import Settings
from manta_trading.constants import (
    API_GZIP_LEVEL,
    API_SERVING_SESSION,
    DbSessionSettings,
)
from manta_trading.data.base.symbol_calendar import UnknownSymbolError
from manta_trading.logging import get_logger
from manta_trading.market.db_session import make_configure_connection
from manta_trading.market.session_bars import SessionHorizonError
from manta_trading.market.timescale_daily_db import TimescaleDailyDataDB
from manta_trading.market.timescale_minute_db import TimescaleMinuteDataDB
from manta_trading.version import package_version

_logger = get_logger(__name__)

__all__ = ["create_app", "lifespan", "make_configure_connection"]


@asynccontextmanager
async def lifespan(
    app: FastAPI, db_url: str | None = None, tick_db_url: str | None = None
) -> AsyncIterator[None]:
    """Open and close the shared ``ConnectionPool`` over the app lifetime.

    Reads ``Settings().timescale_db_url`` at startup. Raises
    ``RuntimeError`` if the URL is not set — no silent fallback.

    ``db_url`` overrides that lookup when supplied (187 D9). It exists for the
    load tier, which must point the API at an ephemeral database and cannot do
    so through the environment: ``test_load_tier_never_references_prod_db_url``
    fails any load-test line that reads ``MT_TIMESCALE_DB_URL``. An explicit
    parameter is the seam; an environment side channel would defeat that rule
    rather than satisfy it. ``None`` means "read ``Settings()``", which is every
    production path, unchanged.

    ``tick_db_url`` is the same seam for the tick database (231 TD2). Unlike the
    primary, an unset tick URL is not fatal: the futures routes answer ``503``.
    """
    settings = Settings()
    resolved_url = db_url or settings.timescale_db_url
    if not resolved_url:
        raise RuntimeError("MT_TIMESCALE_DB_URL is required for the API server")

    # D9: both policy ceilings are resolved once, here, and held on app.state.
    # Changing an override requires a restart — the same contract as
    # MT_TIMESCALE_DB_URL — so no request pays for re-reading the environment.
    app.state.max_bars_per_request = settings.api_max_bars_per_request
    app.state.max_session_minutes = settings.api_max_session_minutes
    app.state.max_tick_bar_trades = settings.api_max_tick_bar_trades
    app.state.max_time_bar_trades = settings.api_max_time_bar_trades
    app.state.statement_timeout = settings.api_statement_timeout
    # The operations routes read `minute_firing_days` and `eodhd_api_key` from
    # here rather than re-instantiating Settings per request — the same
    # contract as the two ceilings above: resolved once, changed by a restart.
    app.state.settings = settings
    # D5, same 186 D9 pattern: the trades-tape category exclusion is a serving
    # policy, resolved once here rather than per request. Routes report it as a
    # per-response fact so a filtered tape is never mistaken for a short one.
    app.state.kalshi_trades_excluded = settings.kalshi_trades_excluded_categories
    session = DbSessionSettings(
        work_mem=API_SERVING_SESSION.work_mem,
        statement_timeout=settings.api_statement_timeout,
    )

    loop = asyncio.get_running_loop()
    pool = await loop.run_in_executor(
        None,
        lambda: ConnectionPool(
            str(resolved_url),
            min_size=2,
            max_size=8,
            max_lifetime=3600.0,
            configure=make_configure_connection(session),
        ),
    )
    app.state.db_pool = pool
    # D3: the universe-wide coverage edges bound the symbol-detail head probe.
    # Identical for every symbol and ~32 ms to read, so they are cached here
    # rather than paid per request. One instance per app, so a test app and the
    # production app never share a cached edge.
    app.state.universe_edges = UniverseEdgeCache()
    # D8: the credit route's own threads, so a provider that will not answer
    # cannot hold threads the DB routes need. Owned here rather than created at
    # import (189 code review F001) so its lifetime matches the pool's and a
    # test app never shares threads with the production app.
    app.state.credit_executor = make_credit_executor()
    _logger.info("API server connection pool opened")
    conninfo = str(resolved_url)
    # All three pools get the same session budget (186 D1): the bars path runs
    # on the two class-owned pools, not on app.state.db_pool.
    app.state.minute_db = TimescaleMinuteDataDB(conninfo, session=session)
    app.state.daily_db = TimescaleDailyDataDB(conninfo, session=session)
    _logger.info(
        "Minute and daily DB instances initialized "
        "(work_mem=%s, statement_timeout=%s, max_bars=%d)",
        session.work_mem,
        session.statement_timeout,
        app.state.max_bars_per_request,
    )
    try:
        # Inside the try, so a tick startup failure still closes the primary
        # pool and the credit executor below (231 code review F002).
        await open_tick_pool(app, tick_db_url, settings, conninfo, session)
        yield
    finally:
        await close_tick_pool(app)
        pool.close()
        # wait=False: a credit fetch can legitimately be blocked for the full
        # EODHD_ACCOUNT_TIMEOUT_SECONDS, and shutdown must not add that to the
        # service's stop time. Queued-but-unstarted calls are cancelled; a
        # thread already inside the HTTPS call still runs to its own timeout,
        # because Python cannot interrupt it (189 code review F001 — the
        # interpreter joins non-daemon worker threads at exit regardless of
        # this argument, so this bounds what we control, not what we cannot).
        app.state.credit_executor.shutdown(wait=False, cancel_futures=True)
        _logger.info("API server connection pool closed")


def create_app(db_url: str | None = None, tick_db_url: str | None = None) -> FastAPI:
    """Build a configured FastAPI application.

    Args:
        db_url: Database URL for the connection pool. ``None`` — every
            production path — reads ``Settings().timescale_db_url`` exactly as
            before. The load tier passes an ephemeral database explicitly
            (187 D9); see ``lifespan`` for why this is a parameter and not an
            environment variable.
        tick_db_url: The tick database URL, the same seam (231 TD2). ``None``
            reads ``MT_TICK_DB_URL``; unset leaves the futures routes ``503``.
    """
    app = FastAPI(
        title="Manta Trading API",
        description=(
            "Data serving API for OHLCV bars, symbol metadata, gap status, "
            "the Kalshi prediction-market catalog and time series, and "
            "operations coverage: pass state, source freshness and provider "
            "credits."
        ),
        version=package_version(),
        # Bound rather than passed through app.state: the pool must be opened
        # before the first request, and app.state is not populated until
        # lifespan itself runs.
        lifespan=partial(lifespan, db_url=db_url, tick_db_url=tick_db_url),
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(GZipMiddleware, compresslevel=API_GZIP_LEVEL)
    app.include_router(health_router)
    app.include_router(bars_router)
    app.include_router(symbols_router)
    app.include_router(instruments_router)
    app.include_router(quotes_router)
    app.include_router(calendars_router)
    app.include_router(gaps_router)
    app.include_router(status_router)
    app.include_router(operations_router)
    app.include_router(kalshi_catalog_router)
    app.include_router(kalshi_search_router)
    app.include_router(kalshi_timeseries_router)
    app.include_router(futures_catalog_router)
    app.include_router(futures_series_router)
    app.include_router(futures_tick_bars_router)
    app.include_router(futures_time_bars_router)

    @app.exception_handler(HTTPException)
    async def _custom_http_exception_handler(
        _request: Request, exc: HTTPException
    ) -> JSONResponse:
        """Emit one error shape for every error this codebase raises (186 D6).

        Widened from 404-only: the status route's 422s and the bars route's
        range rejections inherit it without constructing bodies of their own.
        FastAPI's ``RequestValidationError`` is handled separately and keeps its
        native ``detail`` list — it carries per-field ``loc``/``msg`` a
        flattened string would lose. That exception is documented in the README
        and asserted in the test suite so it cannot be unified by accident.
        """
        fields = exc.fields if isinstance(exc, Refusal) else {}
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": str(exc.detail), **fields},
            headers=exc.headers,
        )

    @app.exception_handler(psycopg.errors.QueryCanceled)
    async def _query_canceled_handler(
        request: Request, exc: psycopg.errors.QueryCanceled
    ) -> JSONResponse:
        """Map a statement-timeout cancellation to ``504`` (186 D10).

        A process-boundary handler by design: every route issues a DB query and
        every one can be cancelled, so a per-route ``try/except`` would be the
        same clause four times and would omit whichever route is added next.
        It is strictly narrower than the ``Exception`` handler below and takes
        precedence, so every non-cancellation fault still returns a sanitized
        ``500``.

        Freshness probes cannot reach here — ``cagg_freshness`` catches
        ``psycopg.Error`` internally and converts a timeout into a stale
        verdict (168 D3, 185 D9) — so a ``504`` always means a *data* query was
        cancelled, which is what makes "narrow the range" actionable advice.

        Logged at WARNING, not ERROR: this is a handled, operator-actionable
        signal that the bar ceiling and the timeout are out of step, and it
        must be visible without masquerading as a crash.
        """
        budget = request.app.state.statement_timeout
        _logger.warning(
            "Query cancelled at the %s statement_timeout on %s %s%s: %s",
            budget,
            request.method,
            request.url.path,
            f"?{request.url.query}" if request.url.query else "",
            exc,
        )
        return JSONResponse(
            status_code=504,
            content={
                "error": (
                    f"query exceeded the server's {budget} budget; narrow the "
                    "requested range or use a coarser granularity"
                )
            },
        )

    @app.exception_handler(TickServiceUnavailable)
    async def _tick_unavailable_handler(
        request: Request, exc: TickServiceUnavailable
    ) -> JSONResponse:
        """Map a tick outage, a missing setting or a pending migration to
        ``503`` (231 TD2). Logged at WARNING: the process is healthy and keeps
        serving equities and Kalshi; the tick tier is what is down."""
        _logger.warning(
            "Tick database unavailable on %s %s: %s",
            request.method,
            request.url.path,
            exc,
        )
        return JSONResponse(
            status_code=http_status.HTTP_503_SERVICE_UNAVAILABLE,
            content=tick_unavailable_body(exc),
        )

    @app.exception_handler(UnknownSymbolError)
    async def _unknown_symbol_handler(
        _request: Request, exc: UnknownSymbolError
    ) -> JSONResponse:
        """A read that needs the symbol's instrument (its calendar, slice 174)
        found none: "unknown symbol", the same 404 as an empty unknown read."""
        return JSONResponse(status_code=404, content={"error": str(exc)})

    @app.exception_handler(SessionHorizonError)
    async def _session_horizon_handler(
        _request: Request, exc: SessionHorizonError
    ) -> JSONResponse:
        """A session read past the calendar's holiday bound is a ``422``, from
        admission or from a ``limit`` read that anchors past it (174 D6), so
        "beyond the calendar" is never mistaken for "market closed"."""
        return JSONResponse(
            status_code=http_status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={
                "error": f"{exc.calendar_id} sessions are known through "
                f"{exc.horizon_end.isoformat()}; end {exc.date.isoformat()} "
                "is past them",
                "reason": RefusalReason.CALENDAR_HORIZON,
                "holidays_seeded_through": exc.horizon_end.isoformat(),
            },
        )

    @app.exception_handler(Exception)
    async def _unhandled_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        _logger.exception(
            "Unhandled exception on %s %s", request.method, request.url.path
        )
        return JSONResponse(status_code=500, content={"error": "internal server error"})

    app.openapi = partial(_openapi_with_both_422_shapes, app)  # type: ignore[method-assign]
    return app


_VALIDATION_SCHEMA = "HTTPValidationError"
_ERROR_SCHEMA = ErrorResponse.__name__


def _openapi_with_both_422_shapes(app: FastAPI) -> dict[str, Any]:
    """FastAPI's schema, with every ``422`` declaring both bodies it can carry.

    FastAPI publishes only its own validation body (``HTTPValidationError``),
    but every refusal this codebase raises — the ceilings, reversed ranges and
    bad filters — sends :class:`ErrorResponse` (issue #51, 180 future work 5).
    Documentation only: nothing sent changes. FastAPI's own ``openapi()``
    builds and caches the schema; the patch runs once, on that first build.
    """
    if app.openapi_schema is not None:
        return app.openapi_schema
    schema = FastAPI.openapi(app)
    either = {
        "anyOf": [
            {"$ref": f"#/components/schemas/{_ERROR_SCHEMA}"},
            {"$ref": f"#/components/schemas/{_VALIDATION_SCHEMA}"},
        ]
    }
    for operations in schema["paths"].values():
        for operation in operations.values():
            refused = operation.get("responses", {}).get("422")
            if refused is not None:
                refused["description"] = (
                    "A refused request (ErrorResponse: a ceiling, a reversed"
                    " range, a range a calendar cannot answer, a bad filter)"
                    " or an unparseable parameter"
                    " (HTTPValidationError)."
                )
                refused["content"] = {"application/json": {"schema": either}}
    app.openapi_schema = schema
    return schema
