"""Pydantic response models for the Data Serving API."""

from __future__ import annotations

from collections.abc import Hashable
from datetime import date, datetime
from typing import TYPE_CHECKING, Any, Literal, cast

import pandas as pd
from pydantic import BaseModel, ConfigDict
from starlette import status as http_status

from manta_trading.api_server.admission import RefusalReason
from manta_trading.api_server.models.futures import TickBlock
from manta_trading.api_server.models.instruments import MarketId
from manta_trading.constants import BarStamp, Granularity, PrintMode, SessionMode
from manta_trading.data.tick.line_state import TickLineState

if TYPE_CHECKING:
    from manta_trading.cli.rendering.status_table import StatusRow
    from manta_trading.data.maintenance.status_coverage import CoverageFreshness
    from manta_trading.market.maintenance.cagg_freshness import FreshnessVerdict


class HealthResponse(BaseModel):
    """Response body for ``GET /api/v1/health``.

    HTTP status is always 200 — callers distinguish a healthy DB from a
    failing one via the ``db`` field, not the HTTP status code.
    """

    model_config = ConfigDict()

    status: Literal["ok"]
    db: Literal["ok", "error"]
    coverage: Literal["ok", "stale"] | None = None
    """Freshness of the two ``data_status`` coverage caggs (slice 185 D6).

    Populated only when ``db == "ok"`` — on a DB outage "stale" would be
    meaningless noise on top of a real failure. ``exclude_none=True``
    serialization keeps the key absent in that case, so no existing client
    contract changes.
    """

    detail: str | None = None
    tick_db: TickLineState
    """The tick database's state (231 TD7): one of the five ``TickLineState``
    values, not ``ok``/``error``, so "not configured" is never read as "down".
    """
    tick_detail: str | None = None
    """Why ``tick_db`` is not ``ok``; absent when it is (``exclude_none``)."""


class BarRecord(BaseModel):
    """A single OHLCV bar.

    ``timestamp`` is the bar's start, and the bar covers one granularity from
    it. ``closing_print`` is ``true`` for the bar stamped at a session's
    extended close, which holds no minute of trading and is a single instant;
    ``false`` for every other bar the calendar covers; ``null`` when the
    calendar cannot say (before or after the held sessions, or a symbol with no
    calendar).
    """

    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    closing_print: bool | None


def bar_values(stamp: Hashable, row: pd.Series) -> dict[str, Any]:
    """One frame row as the fields of a :class:`BarRecord`. A frame without
    ``closing_print`` raises; it is never filled in."""
    timestamp = cast(pd.Timestamp, stamp).to_pydatetime()
    return {
        "timestamp": timestamp,
        "open": float(row["open"]),
        "high": float(row["high"]),
        "low": float(row["low"]),
        "close": float(row["close"]),
        "volume": int(row["volume"]),
        "closing_print": row["closing_print"],
    }


class AppliedEquityBarParams(BaseModel):
    """Every query parameter ``/api/v1/bars`` used, defaults included (issue
    #77). A test pins these keys to the route's parameters, so a parameter
    added to the route cannot go unechoed."""

    granularity: Granularity
    start: date | None
    """The first day read: the request's own, or where a ``limit`` read began.
    Null only when ``limit`` found nothing held."""
    end: date | None
    """The last day read: the request's own, or a ``limit`` read's anchor (the
    latest held at or before ``end``)."""
    limit: int | None
    adjusted: bool
    prints: PrintMode
    session: SessionMode
    """``utc`` (the default), ``regular`` or ``extended`` (slice 174)."""
    format: str


class BarsResponse(BaseModel):
    """Response body for ``GET /api/v1/bars/{symbol}``."""

    symbol: str
    granularity: Granularity
    adjusted: bool
    prints: PrintMode
    """Which prints were served: ``all`` (raw) or ``eligible`` (slice 171)."""
    is_stale: bool
    stamp: BarStamp = BarStamp.PERIOD_START
    """``timestamp`` is each bar's start."""
    applied: AppliedEquityBarParams
    count: int
    bars: list[BarRecord]

    @classmethod
    def from_dataframe(
        cls,
        symbol: str,
        df: pd.DataFrame,
        *,
        applied: AppliedEquityBarParams,
        is_stale: bool,
    ) -> BarsResponse:
        """Build a ``BarsResponse`` from a DB result DataFrame.

        The DataFrame index must be a ``DatetimeIndex``; columns must
        include ``open``, ``high``, ``low``, ``close``, ``volume`` and
        ``closing_print``.

        ``is_stale`` is keyword-only and has no default: staleness is a fact
        about the serving cagg that the caller must establish (slice 185 D7),
        never something that silently defaults to "fresh".
        """
        bars = [BarRecord(**bar_values(idx, row)) for idx, row in df.iterrows()]
        return cls(
            symbol=symbol,
            granularity=applied.granularity,
            adjusted=applied.adjusted,
            prints=applied.prints,
            is_stale=is_stale,
            applied=applied,
            count=len(bars),
            bars=bars,
        )


class AvailableRange(BaseModel):
    """Date range over which data is available for a granularity group."""

    start: date
    end: date


class SymbolSummary(BaseModel):
    """Condensed instrument metadata for list responses."""

    symbol: str
    exchange: str | None
    type: str | None
    asset_class: str | None
    active: bool
    name: str | None  # company or index name from EODHD; null when not known


class SymbolsResponse(BaseModel):
    """Response body for ``GET /api/v1/symbols``."""

    symbols: list[SymbolSummary]
    count: int


class SymbolDetail(BaseModel):
    """Full instrument metadata plus available data ranges."""

    symbol: str
    exchange: str | None
    type: str | None
    asset_class: str | None
    active: bool
    name: str | None  # company or index name from EODHD; null when not known
    calendar: str | None  # trading calendar id; null when the instrument has none
    available: dict[str, AvailableRange]
    close_only_from: date | None = None
    # first session whose open, high and low are only the close; null if none


class GapRecord(BaseModel):
    """A single row from the ``data_gaps`` table."""

    gap_start: datetime
    gap_end: datetime
    granularity: str  # DB family: 'daily' or 'minute'
    fetch_status: str
    attempt_count: int
    last_attempt_ts: datetime | None


class GapsResponse(BaseModel):
    """Response body for ``GET /api/v1/gaps/{symbol}``."""

    symbol: str
    count: int
    gaps: list[GapRecord]


class CoverageVerdict(BaseModel):
    """One coverage cagg's freshness verdict, serialized (slice 185 D2).

    The wire form of ``cagg_freshness.FreshnessVerdict``: ``timedelta`` fields
    become float seconds and ``StalenessSignal`` members become their string
    values. Nothing is recomputed here — this is a projection.
    """

    view_name: str
    is_fresh: bool
    signals: list[str]
    lag_seconds: float | None
    threshold_seconds: float | None
    detail: str

    @classmethod
    def from_verdict(cls, verdict: FreshnessVerdict) -> CoverageVerdict:
        """Project a domain verdict onto the response model.

        ``lag``/``threshold`` are ``timedelta | None``; ``None`` is preserved
        rather than collapsed to ``0.0`` — "could not be measured" and "no lag"
        are different facts, and a client must be able to tell them apart.
        """
        return cls(
            view_name=verdict.view_name,
            is_fresh=verdict.is_fresh,
            signals=[signal.value for signal in verdict.signals],
            lag_seconds=None if verdict.lag is None else verdict.lag.total_seconds(),
            threshold_seconds=(
                None if verdict.threshold is None else verdict.threshold.total_seconds()
            ),
            detail=verdict.detail,
        )


class CoverageStatus(BaseModel):
    """Freshness of the caggs behind ``data_status``, one per ``COVERAGE_VIEWS``."""

    is_stale: bool
    verdicts: list[CoverageVerdict]

    @classmethod
    def from_freshness(cls, freshness: CoverageFreshness) -> CoverageStatus:
        """Project ``CoverageFreshness``, preserving ``COVERAGE_VIEWS`` order."""
        return cls(
            is_stale=freshness.is_stale,
            verdicts=[
                CoverageVerdict.from_verdict(verdict) for verdict in freshness.verdicts
            ],
        )


class StatusRowRecord(BaseModel):
    """One ``data_status`` row — the wire form of ``StatusRow``.

    Two fields changed meaning in slice 922, without changing type or name:

    - ``gap_count`` counts **open** gaps only — those with ``fetch_status``
      ``UNKNOWN`` or ``FAILED_RETRYABLE``, the ones still being asked about.
      ``PROVIDER_HOLE`` is a terminal answer from the provider and
      ``RETRY_EXHAUSTED`` a terminal failure (reflected in ``health``
      ``FAILED``); counting either made this a number that could never reach
      zero.
    - ``health`` ``STALE`` now means "not attempted in the last recorded
      universe walk" rather than "not attempted within a fixed interval".
    """

    symbol: str
    granularity: str
    health: str
    bars_stored: int | None
    first_bar_ts: datetime | None
    last_bar_ts: datetime | None
    gap_count: int | None
    last_attempt_ts: datetime | None
    last_attempt_outcome: str | None
    target_end_ts: datetime | None
    effective_start: date | None

    @classmethod
    def from_status_row(cls, row: StatusRow) -> StatusRowRecord:
        """Project a ``StatusRow`` field-for-field by name."""
        return cls(
            symbol=row.symbol,
            granularity=row.granularity,
            health=row.health,
            bars_stored=row.bars_stored,
            first_bar_ts=row.first_bar_ts,
            last_bar_ts=row.last_bar_ts,
            gap_count=row.gap_count,
            last_attempt_ts=row.last_attempt_ts,
            last_attempt_outcome=row.last_attempt_outcome,
            target_end_ts=row.target_end_ts,
            effective_start=row.effective_start,
        )


class StatusResponse(BaseModel):
    """Response body for ``GET /api/v1/status`` (slice 185 D2).

    ``summary`` is always the full-universe health-count breakdown, unfiltered
    by ``symbol``/``health`` — it answers "how healthy is the whole registry",
    independent of what ``rows`` happens to show.
    """

    scope: Literal["symbol", "all"]
    symbol: str | None
    count: int
    rows: list[StatusRowRecord]
    summary: dict[str, int]
    coverage: CoverageStatus
    tick: TickBlock
    """The futures tick tier (231 TD7): always present, independent of the
    ``symbol``/``health``/``granularity`` filters, which select equities rows."""


class ErrorResponse(BaseModel):
    """The uniform error body for every error this codebase raises (186 D6).

    FastAPI's own ``RequestValidationError`` is the one documented exception:
    it keeps its native ``detail`` list, which carries per-field ``loc``/``msg``
    that a flattened string would lose (published as ``HTTPValidationError``).

    A structured ``422`` (issue #23) adds fields beside ``error``; each is
    absent, not null, when it does not apply.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    error: str
    reason: RefusalReason | None = None
    """What was refused, for a refusal a client can act on: a ceiling, a
    reversed range, a range the calendar cannot answer, an id that several
    markets hold. Absent on every other error."""
    limit: int | None = None
    """The enforced ceiling, rows or trades (``row_ceiling``, ``trade_ceiling``)."""
    estimate: int | None = None
    """The rows or trades the request would have read, when known."""
    granularity: str | None = None
    """The granularity the estimate is for (equity bars only)."""
    max_span_days: int | None = None
    """The longest inclusive window this granularity admits (equity bars only)."""
    markets: list[MarketId] | None = None
    """The markets that hold the id, to choose from (``ambiguous_instrument``)."""


NOT_FOUND_RESPONSE: dict[int | str, dict[str, Any]] = {
    http_status.HTTP_404_NOT_FOUND: {
        "model": ErrorResponse,
        "description": "The symbol, product, contract, calendar, series, event or"
        " market named in the path does not exist.",
    }
}
"""Declared on every route that can answer ``404``, as
``GATEWAY_TIMEOUT_RESPONSE`` is for ``504``."""


GATEWAY_TIMEOUT_RESPONSE: dict[int | str, dict[str, Any]] = {
    504: {
        "model": ErrorResponse,
        "description": (
            "The database cancelled the query at the server's statement "
            "timeout. Narrow the requested range or use a coarser granularity."
        ),
    }
}
"""Declared on every data route so ``504`` (186 D10) appears in the committed
schema. Defined once — a per-route literal would drift the moment a route is
added."""

TICK_UNAVAILABLE_RESPONSE: dict[int | str, dict[str, Any]] = {
    http_status.HTTP_503_SERVICE_UNAVAILABLE: {
        "model": ErrorResponse,
        "description": (
            "The tick database is not configured, unreachable, or has "
            "migrations pending. Retry later; equities and Kalshi routes are "
            "unaffected."
        ),
    }
}
"""Declared on every ``/api/v1/futures`` route (231 TD2), as
``GATEWAY_TIMEOUT_RESPONSE`` is for ``504``."""
