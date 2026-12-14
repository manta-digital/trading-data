"""Response models for the futures bars, the shared plan envelope and the
status tick block (231).

TD5: every bar price is exact text from ``price_text`` (``None`` when
undefined) and every bar time is text from ``ts_text``; no field carries epoch
nanoseconds, which exceed 2^53. Bar field names are ``BAR_COLUMNS`` in order
(pinned by a test). Rows are validated: measured on 75,000 ticks (2026-10-13),
validating and dumping took 1.19 s against 1.45 s for ``model_construct``,
whose dump path is slower. The columnar ticks live in ``futures_ticks.py``
(308), tick bars in ``futures_tick_bars.py``, catalog models in
``futures_catalog.py``.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from manta_trading.constants import BarStamp
from manta_trading.data.tick.get_plan import ContractTarget, GetPlan
from manta_trading.data.tick.line_state import TickLineState, TickUnavailable
from manta_trading.data.tick.roll_payload import basis_text
from manta_trading.data.tick.roll_rules import DEFAULT_ROLL_RULE
from manta_trading.data.tick.tick_accounting import (
    TickAccountingLine,
    lines_by_product,
    tier_line,
)
from manta_trading.data.tick.tick_format import cell_value, ts_text
from manta_trading.data.tick.tick_reads import BAR_COLUMNS, Row
from manta_trading.data.tick.tick_status import TickSessionStatus
from manta_trading.data.tick.time_bar_size import parse_bar_size
from manta_trading.data.tick.time_bar_source import SourceRun


class FuturesTarget(BaseModel):
    """What a futures time-series response read: one contract, or a product
    under a roll rule (``rule`` and ``is_default`` null for a contract)."""

    kind: Literal["contract", "product"]
    product: str | None
    contract: str | None
    instrument_id: int | None
    rule: str | None
    is_default: bool | None

    @classmethod
    def from_plan(cls, plan: GetPlan) -> FuturesTarget:
        target = plan.target
        if isinstance(target, ContractTarget):
            return cls(
                kind="contract",
                product=None,
                contract=target.contract,
                instrument_id=target.instrument_id,
                rule=None,
                is_default=None,
            )
        return cls(
            kind="product",
            product=target.product,
            contract=None,
            instrument_id=None,
            rule=str(target.rule),
            is_default=target.rule == DEFAULT_ROLL_RULE,
        )


class SegmentRecord(BaseModel):
    """A run of consecutive served sessions from one contract (time series)."""

    first_session: date
    last_session: date
    raw_symbol: str
    instrument_id: int
    #: The tier the roll rule decided this run from: ``tick_tier``, ``bar_1m`` or
    #: ``statistics``; null for one named contract (no rule chose it).
    basis: str | None


class UnresolvedRecord(BaseModel):
    """A session the roll rule could not answer; it has no rows."""

    session_date: date
    reason: str


class IncompleteRecord(BaseModel):
    """A served session whose data is not complete (its 225 verdict)."""

    session_date: date
    status: TickSessionStatus


class FuturesBarRecord(BaseModel):
    """One session-bounded bar (``/futures/.../bars``): ``BAR_COLUMNS`` and the
    bar's period. ``time`` is the bucket start; ``1d`` is the whole session.

    The bar covers ``[time, period_end)``, where ``period_end`` is cut at the
    session close; a session's last bar includes the close instant. A bar
    stamped at the session close has a zero-length period."""

    time: str
    session_date: date
    raw_symbol: str
    instrument_id: int
    open: str | None
    high: str | None
    low: str | None
    close: str | None
    volume: int
    period_end: str


def plan_envelope(plan: GetPlan) -> dict[str, Any]:
    """The plan's facts, shared by every futures time-series response."""
    return {
        "target": FuturesTarget.from_plan(plan),
        "start": plan.start,
        "end": plan.end,
        "definitions_as_of": plan.definitions_as_of,
        "segments": [
            SegmentRecord(
                first_session=s.first_session,
                last_session=s.last_session,
                raw_symbol=s.raw_symbol,
                instrument_id=s.instrument_id,
                basis=basis_text(s.basis),
            )
            for s in plan.display
        ],
        "unresolved": [
            UnresolvedRecord(session_date=u.session_date, reason=u.reason)
            for u in plan.unresolved
        ],
        "incomplete": [
            IncompleteRecord(session_date=i.session_date, status=i.status)
            for i in plan.incomplete
        ],
    }


def _bar_records(
    plan: GetPlan, granularity: str, rows: Sequence[Row]
) -> list[FuturesBarRecord]:
    """``rows`` with each bar's end: its stamp plus its width, cut at its own
    session's close (slice 193 D4)."""
    closes = {(w.session_date, w.instrument_id): w.close_ns for w in plan.segments}
    width_ns = parse_bar_size(granularity).width_ns  # None: the whole session
    records = []
    for row in rows:
        raw = dict(zip(BAR_COLUMNS, row, strict=True))
        close_ns = closes[raw["session_date"], raw["instrument_id"]]
        end_ns = close_ns if width_ns is None else min(raw["time"] + width_ns, close_ns)
        cells = {name: cell_value(name, value) for name, value in raw.items()}
        cells["period_end"] = ts_text(end_ns)
        records.append(FuturesBarRecord.model_validate(cells))
    return records


class SourceRunRecord(BaseModel):
    """Consecutive sessions whose bars came from one source (309): ``ticks``,
    or the provider schema (``ohlcv-1m``)."""

    first_session: date
    last_session: date
    source: str


class AppliedBarParams(BaseModel):
    """Every parameter the server used, defaults included (issue #77). ``rule``
    appears only for a product; ``start``/``end`` are the resolved range (null
    only when nothing is held and none was given)."""

    granularity: str
    rule: str | None = Field(default=None, exclude_if=lambda rule: rule is None)
    start: date | None
    end: date | None
    from_: datetime | None = Field(serialization_alias="from")
    until: datetime | None
    format: str

    model_config = ConfigDict(serialize_by_alias=True)

    @classmethod
    def from_plan(
        cls,
        plan: GetPlan,
        granularity: str,
        instants: tuple[datetime | None, datetime | None],
        fmt: str,
    ) -> AppliedBarParams:
        target = plan.target
        rule = None if isinstance(target, ContractTarget) else str(target.rule)
        return cls(
            granularity=granularity,
            rule=rule,
            start=plan.start,
            end=plan.end,
            from_=instants[0],
            until=instants[1],
            format=fmt,
        )


class FuturesBarsResponse(BaseModel):
    """``GET /api/v1/futures/{contracts/{symbol} | products/{product}}/bars``.

    ``end`` is exclusive (session dates); a bar never crosses a session.
    ``sources`` names where each run of sessions' bars came from (309): held
    provider bars that can make the size, else ticks.
    """

    target: FuturesTarget
    granularity: str
    stamp: BarStamp = BarStamp.PERIOD_START
    """``time`` is each bar's start."""
    sources: list[SourceRunRecord]
    applied: AppliedBarParams
    start: date | None
    end: date | None
    definitions_as_of: date | None
    segments: list[SegmentRecord]
    unresolved: list[UnresolvedRecord]
    incomplete: list[IncompleteRecord]
    count: int
    bars: list[FuturesBarRecord]

    @classmethod
    def from_plan(
        cls,
        plan: GetPlan,
        runs: Sequence[SourceRun],
        applied: AppliedBarParams,
        rows: Sequence[Row],
    ) -> FuturesBarsResponse:
        """``plan`` is the served plan (``time_bar_source.served_plan``)."""
        return cls(
            **plan_envelope(plan),
            granularity=applied.granularity,
            sources=[
                SourceRunRecord(
                    first_session=r.first_session,
                    last_session=r.last_session,
                    source=r.source,
                )
                for r in runs
            ],
            applied=applied,
            count=len(rows),
            bars=_bar_records(plan, applied.granularity, rows),
        )


class FamilyAccountingRecord(BaseModel):
    """One wanted family of a product in ``/api/v1/status``'s ``tick`` block
    (305 D8): the figures of ``mt data accounting --json``'s ``families``,
    without the cross-tier counts (those stay in the CLI, health and status)."""

    family: str
    schema_name: str = Field(alias="schema")
    sessions_in_scope: int
    sessions_complete: int
    buckets: dict[str, int]
    records: int
    caught_up: bool | None = Field(
        description=(
            "Every session judged up to ``source_edge`` is complete, or a hole the"
            " provider declared. ``null`` means no dataset edge is known or no"
            " range is wanted: never read it as caught up."
        )
    )
    source_edge: datetime | None = Field(
        description="The last instant the provider can have published this family."
    )
    load_complete_only: bool = Field(
        description=(
            "True when nothing checks this family's traded volume against CME's"
            " cleared volume: it is judged on units loaded only."
        )
    )

    model_config = ConfigDict(populate_by_name=True)


class TickAccountingRecord(BaseModel):
    """One product's tick accounting in ``/api/v1/status``'s ``tick`` block:
    the keys of ``mt data accounting --json``'s ``tick.products``. The top-level
    figures are the tick tier's (231); ``families`` lists every wanted family."""

    product: str
    sessions_in_scope: int
    sessions_complete: int
    buckets: dict[str, int]
    records: int
    families: list[FamilyAccountingRecord] = Field(default_factory=list)


class TickBlock(BaseModel):
    """``/api/v1/status``'s ``tick`` block (231 TD7): always present; when the
    tick tier cannot be read, ``state`` says why and ``products`` is empty."""

    state: TickLineState
    detail: str | None
    products: list[TickAccountingRecord]

    @classmethod
    def from_result(
        cls, result: Sequence[TickAccountingLine] | TickUnavailable
    ) -> TickBlock:
        if isinstance(result, TickUnavailable):
            return cls(state=result.state, detail=result.detail, products=[])
        return cls(
            state=TickLineState.OK,
            detail=None,
            products=[
                _product_record(product, lines)
                for product, lines in lines_by_product(result)
            ],
        )


def _product_record(
    product: str, lines: list[TickAccountingLine]
) -> TickAccountingRecord:
    tier = tier_line(product, lines)
    return TickAccountingRecord(
        product=product,
        sessions_in_scope=tier.sessions_in_scope,
        sessions_complete=tier.sessions_complete,
        buckets=tier.buckets,
        records=tier.records,
        families=[
            FamilyAccountingRecord.model_validate(_family_fields(line))
            for line in lines
            if line.schema is not None  # a tick tier nothing wants is no family
        ],
    )


def _family_fields(line: TickAccountingLine) -> dict[str, Any]:
    return {
        "family": line.family,
        "schema": line.schema,
        "sessions_in_scope": line.sessions_in_scope,
        "sessions_complete": line.sessions_complete,
        "buckets": line.buckets,
        "records": line.records,
        "caught_up": line.caught_up,
        "source_edge": line.source_edge,
        "load_complete_only": line.load_complete_only,
    }
