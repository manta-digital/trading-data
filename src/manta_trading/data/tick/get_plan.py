"""What ``mt data tick get`` reads: the session windows, in order (slice 230).

LLD 230 TD2, TD3, Data Flow. A :class:`GetPlan` is built before the first
row is read, so every output key but the rows is known up front (TD5).

- **Contract:** ``raw_symbol`` → one ``instrument_id`` from ``tick_definition``
  (an exchange symbol repeats every decade; two candidates refuse rather than
  guess). Its held sessions by default, or the calendar sessions of the range
  inside its validity window. No schedule, so nothing is unresolved.
- **Product:** 229's ``build_schedule`` under the rule, session by session.
  Unresolved sessions are listed, never filled from another rule or contract.

Either way, a planned session whose 225 verdict is not ``complete`` is still
read and is listed in ``incomplete``. No CLI import: 231 builds on this.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, timedelta

from manta_trading.data.base.session_index import Session
from manta_trading.data.tick.active_contract import build_schedule
from manta_trading.data.tick.ingest_records import utc_ns
from manta_trading.data.tick.manifest_reads import COVERAGE_PREDICATE, Conn
from manta_trading.data.tick.plan_sessions import Bounds, sessions_dated, span_reached
from manta_trading.data.tick.roll_inputs import held_session_bounds
from manta_trading.data.tick.roll_rules import RollRule
from manta_trading.data.tick.roll_types import ActiveContract, Unresolved
from manta_trading.data.tick.schema_families import FAMILY_LEDGER, SchemaFamily
from manta_trading.data.tick.session_days import utc_midnight
from manta_trading.data.tick.status_reads import shape_of
from manta_trading.data.tick.store_context import TickPreflightError
from manta_trading.data.tick.tick_format import ts_text
from manta_trading.data.tick.tick_reads import TickWindow
from manta_trading.data.tick.tick_status import TickSessionStatus
from manta_trading.data.tick.tick_status_scope import verdicts_for
from manta_trading.data.tick.universe import TICK_UNIVERSE, TickUniverseEntry

_DAY = timedelta(days=1)

#: The families a time-bar request's default range spans (309): everything held
#: in ticks or provider bars. Raw ticks and tick bars default over the tick tier.
TIME_BAR_RANGE: tuple[SchemaFamily, ...] = (SchemaFamily.TICK_TIER, SchemaFamily.BAR_1M)


class ContractNotFound(TickPreflightError):
    """No definition carries the raw symbol (in the range, when one is given)."""


class ContractAmbiguous(TickPreflightError):
    """More than one instrument carries the raw symbol in the range."""


@dataclass(frozen=True)
class ContractTarget:
    contract: str
    instrument_id: int
    #: The universe product the contract belongs to, so a reader can find the
    #: product's request shape (308 D5 admission).
    product: str


@dataclass(frozen=True)
class ProductTarget:
    product: str
    rule: RollRule


@dataclass(frozen=True)
class Incomplete:
    session_date: date
    status: TickSessionStatus


@dataclass(frozen=True)
class DisplaySegment:
    """A run of consecutive planned sessions served by one contract."""

    first_session: date
    last_session: date
    raw_symbol: str
    instrument_id: int
    #: The family a roll rule decided this run from (303 D10); ``None`` for one
    #: named contract, which no rule chose.
    basis: SchemaFamily | None


@dataclass(frozen=True)
class GetPlan:
    target: ContractTarget | ProductTarget
    start: date | None  # None only when nothing is held and no range was given
    end: date | None  # exclusive
    segments: tuple[TickWindow, ...]
    display: tuple[DisplaySegment, ...]
    unresolved: tuple[Unresolved, ...]
    incomplete: tuple[Incomplete, ...]
    definitions_as_of: date | None


@dataclass(frozen=True)
class _Candidate:
    instrument_id: int
    asset: str | None
    activation_ns: int
    expiration_ns: int


async def _incomplete(
    conn: Conn,
    entry: TickUniverseEntry,
    sessions: Sequence[Session],
    family: SchemaFamily,
) -> tuple[Incomplete, ...]:
    """Planned sessions whose ``family`` verdict is not ``complete`` (306 D3)."""
    verdicts = await verdicts_for(family)(conn, entry, sessions, family)
    return tuple(
        Incomplete(v.session_date, v.status)
        for v in verdicts
        if v.status is not TickSessionStatus.COMPLETE
    )


def _window(session: Session, instrument_id: int, raw_symbol: str) -> TickWindow:
    return TickWindow(
        session.session_date,
        instrument_id,
        raw_symbol,
        utc_ns(session.open_utc),
        utc_ns(session.close_utc),
    )


def _span(found: Sequence[tuple[date, date] | None]) -> tuple[date, date] | None:
    """The earliest first and latest last session over ``found``; ``None``
    when every family holds nothing."""
    held = [bounds for bounds in found if bounds is not None]
    if not held:
        return None
    return min(b[0] for b in held), max(b[1] for b in held)


def _check_range(start: date, end: date) -> None:
    if end <= start:
        raise TickPreflightError(
            f"the range {start} → {end} is empty (end is exclusive)"
        )


async def resolve_range(
    conn: Conn,
    entry: TickUniverseEntry,
    start: date | None,
    end: date | None,
    family: SchemaFamily,
    range_over: Sequence[SchemaFamily] | None = None,
) -> tuple[date, date] | None:
    """``start``/``end`` with a missing side defaulted to the sessions held in
    ``range_over`` (``family`` alone unless given; TD2; ``end`` exclusive, so
    the last held session plus a day). ``None`` when a side is missing and
    nothing is held. Raises ``TickPreflightError`` on an empty range. The
    product plan and 231's schedule route share it."""
    if start is None or end is None:
        shape = shape_of(entry)
        held = _span(
            [
                await held_session_bounds(conn, shape, held_family)
                for held_family in range_over or (family,)
            ]
        )
        if held is None:
            return None
        start = start or held[0]
        end = end or held[1] + _DAY
    _check_range(start, end)
    return start, end


# -- contract ------------------------------------------------------------------


async def _candidates(
    conn: Conn, symbol: str, start: date | None, end: date | None
) -> list[_Candidate]:
    """Instruments carrying ``symbol`` whose validity meets the range (a
    session dated ``start`` opens the day before)."""
    lo = utc_ns(utc_midnight(start) - _DAY) if start is not None else None
    hi = utc_ns(utc_midnight(end)) if end is not None else None
    cursor = await conn.execute(
        "SELECT instrument_id, max(asset), min(activation_ns), max(expiration_ns)"
        " FROM tick_definition WHERE raw_symbol = %(symbol)s"
        " AND (%(hi)s::bigint IS NULL OR activation_ns <= %(hi)s)"
        " AND (%(lo)s::bigint IS NULL OR expiration_ns >= %(lo)s)"
        " GROUP BY instrument_id ORDER BY 4, 1",
        {"symbol": symbol, "lo": lo, "hi": hi},
    )
    return [_Candidate(*row) for row in await cursor.fetchall()]


def _one(symbol: str, found: list[_Candidate]) -> _Candidate:
    if not found:
        raise ContractNotFound(f"no definition held for contract {symbol}")
    if len(found) > 1:
        listed = ", ".join(
            f"{c.instrument_id} (expires {ts_text(c.expiration_ns)})" for c in found
        )
        raise ContractAmbiguous(
            f"contract {symbol} names {len(found)} instruments: {listed}; give "
            "--start/--end that separate them"
        )
    return found[0]


def _entry_for(candidate: _Candidate, symbol: str) -> TickUniverseEntry:
    for entry in TICK_UNIVERSE:
        if entry.product == candidate.asset:
            return entry
    raise TickPreflightError(
        f"contract {symbol} belongs to {candidate.asset}, which is not in the "
        "tick universe"
    )


async def resolve_contract(conn: Conn, symbol: str) -> ContractTarget:
    """The one instrument ``symbol`` names, over every definition held.

    Raises:
        ContractNotFound: no definition carries the symbol.
        ContractAmbiguous: more than one instrument does.
    """
    candidate = _one(symbol, await _candidates(conn, symbol, None, None))
    entry = _entry_for(candidate, symbol)
    return ContractTarget(symbol, candidate.instrument_id, entry.product)


async def held_sessions(
    conn: Conn, instrument_id: int, family: SchemaFamily
) -> tuple[date, date] | None:
    """First and last session holding records of the instrument in ``family``'s
    ledger, under current units."""
    cursor = await conn.execute(
        "SELECT min(l.session_date), max(l.session_date)"
        f" FROM {FAMILY_LEDGER[family]} l"
        " JOIN tick_archive_unit u USING (unit_id)"
        f" WHERE l.instrument_id = %s AND l.record_count > 0 AND {COVERAGE_PREDICATE}",
        (instrument_id,),
    )
    row = await cursor.fetchone()
    return None if row is None or row[0] is None else (row[0], row[1])


async def contract_plan(
    conn: Conn,
    calendar_url: str,
    symbol: str,
    start: date | None,
    end: date | None,
    family: SchemaFamily,
    range_over: Sequence[SchemaFamily] | None = None,
    *,
    bounds: Bounds = (None, None),
) -> GetPlan:
    """The plan for ``--contract``; a missing ``start``/``end`` comes from the
    sessions ``bounds`` reach (#81), else its sessions held in ``range_over``
    (``family`` alone unless given; TD2)."""
    candidate = _one(symbol, await _candidates(conn, symbol, start, end))
    entry = _entry_for(candidate, symbol)
    target = ContractTarget(symbol, candidate.instrument_id, entry.product)
    reached = await span_reached(calendar_url, entry.product, (start, end), bounds)
    if reached is None:
        return GetPlan(target, start, end, (), (), (), (), None)
    start, end = reached
    if start is None or end is None:
        held = _span(
            [
                await held_sessions(conn, candidate.instrument_id, held_family)
                for held_family in range_over or (family,)
            ]
        )
        if held is None:
            return GetPlan(target, start, end, (), (), (), (), None)
        start = start or held[0]
        end = end or held[1] + _DAY
    _check_range(start, end)
    sessions = [
        s
        for s in await sessions_dated(calendar_url, entry.product, start, end)
        if utc_ns(s.open_utc) <= candidate.expiration_ns
        and utc_ns(s.close_utc) >= candidate.activation_ns
    ]
    windows = tuple(_window(s, candidate.instrument_id, symbol) for s in sessions)
    display = (
        (
            DisplaySegment(
                sessions[0].session_date,
                sessions[-1].session_date,
                symbol,
                candidate.instrument_id,
                None,
            ),
        )
        if sessions
        else ()
    )
    incomplete = await _incomplete(conn, entry, sessions, family)
    return GetPlan(target, start, end, windows, display, (), incomplete, None)


# -- product -------------------------------------------------------------------


async def product_plan(
    conn: Conn,
    urls: tuple[str, str],
    entry: TickUniverseEntry,
    rule: RollRule,
    start: date | None,
    end: date | None,
    family: SchemaFamily,
    range_over: Sequence[SchemaFamily] | None = None,
    *,
    bounds: Bounds = (None, None),
) -> GetPlan:
    """The plan for ``--product`` under ``rule``; a missing ``start``/``end``
    comes from the sessions ``bounds`` reach (#81), else the sessions held in
    ``range_over`` (``family`` alone unless given; TD2).
    ``urls`` is ``(tick_url, calendar_url)``: ``build_schedule`` opens its own
    connections (229 TD9). Its failures
    (``RollRangeTooLong``, a calendar refusal, an outage) propagate."""
    tick_url, calendar_url = urls
    target = ProductTarget(entry.product, rule)
    reached = await span_reached(calendar_url, entry.product, (start, end), bounds)
    if reached is None:
        return GetPlan(target, start, end, (), (), (), (), None)
    start, end = reached
    span = await resolve_range(conn, entry, start, end, family, range_over)
    if span is None:
        return GetPlan(target, start, end, (), (), (), (), None)
    start, end = span
    schedule = await build_schedule(tick_url, calendar_url, entry, rule, start, end)
    answers = {
        a.session_date: a for a in schedule.answers if isinstance(a, ActiveContract)
    }
    sessions = [
        s
        for s in await sessions_dated(calendar_url, entry.product, start, end)
        if s.session_date in answers
    ]
    windows = tuple(
        _window(
            s, answers[s.session_date].instrument_id, answers[s.session_date].raw_symbol
        )
        for s in sessions
    )
    display = tuple(
        DisplaySegment(
            seg.first_session,
            seg.last_session,
            seg.contract.raw_symbol,
            seg.contract.instrument_id,
            seg.contract.basis_family,
        )
        for seg in schedule.segments()
    )
    as_of = next(iter(answers.values())).definitions_as_of if answers else None
    incomplete = await _incomplete(conn, entry, sessions, family)
    return GetPlan(
        target, start, end, windows, display, schedule.unresolved, incomplete, as_of
    )
