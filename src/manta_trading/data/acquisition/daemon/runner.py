"""Long-running daemon runner (slice 146 Decisions B, F, G).

Wraps the slice 145 cycle functions in a single-thread loop with
token-bucket throttling, cycle-due gating, SIGTERM handling, and a
once-per-UTC-day CA-update step.

Public API:
  - :class:`RunnerConfig` — frozen scope/policy DTO.
  - :class:`RunnerState` — mutable cycle-timing accounting.
  - :class:`Runner` — owns the QuotaBucket, signal handlers, and
    main loop.
  - Predicate helpers (:func:`daily_cycle_due`, :func:`minute_cycle_due`,
    :func:`ca_update_due`, :func:`sleep_until_next_due_event`) — pure
    functions of ``(state, clock, conn)`` so they unit-test without a
    real loop.

The QuotaBucket itself is published via ``QUOTA_BUCKET_VAR`` (a
``contextvars.ContextVar``) so EODHD HTTP wrappers can call
``QUOTA_BUCKET_VAR.get().consume(call_type)`` without explicit
plumbing through the cycle functions (T16).
"""

from __future__ import annotations

import contextvars
import signal
import time
from collections.abc import Callable
from contextlib import AbstractContextManager, nullcontext
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from enum import StrEnum
from typing import TYPE_CHECKING, Any

from manta_trading.constants import (
    CA_UPDATE_SENTINEL_SYMBOL,
    DAILY_CYCLE_RETRY_INTERVAL,
    RUNNER_WAIT_PROGRESS_INTERVAL,
    CycleGranularity,
)
from manta_trading.data.acquisition.daemon.cadence import daily_pass_boundary
from manta_trading.data.acquisition.daemon.daily_steps import DailySteps
from manta_trading.data.acquisition.daemon.minute_exit import (
    MINUTE_EXIT_OK,
    MINUTE_EXIT_PASS_INCOMPLETE,
)
from manta_trading.data.acquisition.daemon.stop_request import StopRequest
from manta_trading.data.acquisition.pass_runs import PassKind, PassRunOutcome
from manta_trading.data.acquisition.quota import CallType, QuotaBucket
from manta_trading.data.polygon_session import PolygonLockHeldError
from manta_trading.logging import get_logger

if TYPE_CHECKING:
    from uuid import UUID

    import psycopg

    from manta_trading.api.polygon import PolygonClient
    from manta_trading.config import Settings
    from manta_trading.data.acquisition.daemon.pass_run_recorder import (
        PassRunRecorder,
    )

_logger = get_logger(__name__)

_UTC = timezone.utc

CA_UPDATE_SENTINEL_GRANULARITY: str = str(CycleGranularity.DAILY)
"""Derived from the enum, not re-typed (912 review F005): this value is a SQL
parameter, and a token that drifts from what the sentinel row was written with
silently matches nothing — which reads as "CA update never ran"."""

QUOTA_BUCKET_VAR: contextvars.ContextVar[QuotaBucket | None] = contextvars.ContextVar(
    "manta_quota_bucket", default=None
)
"""ContextVar holding the QuotaBucket for the current daemon process.

EODHD HTTP wrappers consume the bucket via ``QUOTA_BUCKET_VAR.get()``.
Set by :meth:`Runner.start` (and by one-shot CLI commands that need
throttled outbound calls). Defaults to ``None`` so unit tests that don't
exercise the HTTP path don't need to provide a bucket — the wrapper
raises if it's missing.
"""


# ---------------------------------------------------------------------------
# Config / state
# ---------------------------------------------------------------------------


SCOPE_ALL_ACTIVE: str = "ALL_ACTIVE"
"""Sentinel scope value meaning "iter_active_instruments at cycle entry"."""


@dataclass(frozen=True)
class RunnerConfig:
    """Runner policy.

    ``scope``: either :data:`SCOPE_ALL_ACTIVE` or an explicit list of
    tickers. The cycle functions accept ``symbols=None`` for the active
    universe and ``symbols=[...]`` otherwise.

    ``granularities``: subset of :class:`CycleGranularity`.

    ``max_credits``: hard ceiling on rolling-24h spend; the runner exits
    when ``bucket.spent_today() >= max_credits``. ``None`` = unlimited.

    ``terminate_when_drained``: when True, the runner exits after one
    iteration in which no cycle was due. Default for ``--symbols`` /
    ``--list NAME`` invocations; the operator opts back into
    --forever for steady-state.

    ``daily_retry_interval``: how soon after a daily cycle ends the next may
    start. Operator-tunable via ``MT_DAILY_CYCLE_RETRY_MINUTES`` because the
    right value is an empirical trade — short enough that an interrupted pass
    resumes promptly, long enough that a provider outage does not repeat
    its calls on every tick for the rest of the day (912
    review F002).
    """

    scope: str | tuple[str, ...] = SCOPE_ALL_ACTIVE
    granularities: frozenset[CycleGranularity] = field(
        default_factory=lambda: frozenset(CycleGranularity)
    )
    max_credits: int | None = None
    terminate_when_drained: bool = False
    daily_retry_interval: timedelta = DAILY_CYCLE_RETRY_INTERVAL

    def is_explicit_scope(self) -> bool:
        return self.scope != SCOPE_ALL_ACTIVE

    def explicit_symbols(self) -> list[str] | None:
        if self.scope == SCOPE_ALL_ACTIVE:
            return None
        if isinstance(self.scope, tuple):
            return list(self.scope)
        raise TypeError(f"Unexpected scope type: {type(self.scope).__name__}")


DAILY_EXIT_OK = 0
"""The daily pass's process exit code, unchanged by pass_runs (Decision 5).

Named here rather than written as a bare 0 at the close site, so the
recorded exit code and the process's own convention cannot drift apart
silently.
"""


def _daily_detail(report: Any) -> str:
    """One line describing what a daily pass did."""
    if getattr(report, "nothing_actionable", False):
        return "no actionable work"
    total = getattr(report, "total", None)
    if total is None:
        total = (
            getattr(report, "success_count", 0)
            + getattr(report, "partial_count", 0)
            + getattr(report, "empty_count", 0)
            + getattr(report, "transient_failure_count", 0)
        )
    return f"{total} symbols attempted"


class RunnerIdleReason(StrEnum):
    """Why an iteration of the main loop did no work (912 D4).

    The loop previously tracked this as a bare ``did_anything`` boolean, which
    conflated two states the operator needs told apart: a cadence gate that has
    not opened yet, and a scope with genuinely nothing left to do. Only the
    second deserves to be reported as drained.
    """

    NOTHING_DUE = "nothing_due"
    """No cadence gate was open. Transient — work may well remain."""

    NO_ACTIONABLE_WORK = "no_actionable_work"
    """A cycle ran and derived an empty work list.

    Reachable only for daily-only scopes: the minute pass returns an exit code
    and gives no such signal.
    """


@dataclass
class RunnerState:
    """Mutable cycle-timing accounting; cleared at process start.

    Every field records a cycle *end*, deliberately (912 D2). The daily field
    previously recorded a start and was stamped before the cycle ran, so a pass
    that died partway had already marked the UTC day complete and was never
    retried. Nothing here may record a start again: this state is a busy-loop
    guard, and correctness — whether work remains — is derived from
    ``acquisition_state`` inside the cycle, never from these timestamps.
    """

    last_daily_cycle_end_utc: datetime | None = None
    last_minute_cycle_start_utc: datetime | None = None
    last_minute_cycle_end_utc: datetime | None = None


# ---------------------------------------------------------------------------
# Predicates (T17 — pure functions)
# ---------------------------------------------------------------------------


def _utc_today(now: datetime) -> date:
    return now.astimezone(_UTC).date()


def daily_cycle_due(
    state: RunnerState,
    now: datetime,
    *,
    retry_interval: timedelta = DAILY_CYCLE_RETRY_INTERVAL,
) -> bool:
    """True iff the daily pass has started for the day and cadence permits a run.

    A pure cadence predicate (912 D2). Whether any scope member has actionable
    daily work is determined inside ``run_daily_cycle`` itself, derived from
    ``acquisition_state``; the runner just gates on cadence so it doesn't
    busy-loop. This mirrors ``minute_cycle_due`` exactly, and is the division of
    responsibility the minute path has always had.

    Two gates, both cadence:

    1. Nothing runs before :func:`daily_pass_boundary`, giving the
       provider time to publish the completed session's late bars.
    2. After a cycle ends, the next may not start for ``retry_interval``. This
       is what lets an interrupted pass resume within the same UTC day — the
       defect that motivated the slice — without the loop spinning when nothing
       is actionable.

    Deliberately contains no UTC-day comparison. "Has today's pass already
    happened" is not a question this predicate answers, or should: an
    interrupted pass *has* happened and still has work left.

    ``retry_interval`` is a parameter rather than a module constant read so the
    operator can tune the cadence without the predicate losing its purity; the
    default preserves the shipped behavior.
    """
    if now < daily_pass_boundary(now):
        return False
    if state.last_daily_cycle_end_utc is None:
        return True
    return now - state.last_daily_cycle_end_utc >= retry_interval


def minute_cycle_due(state: RunnerState, now: datetime) -> bool:
    """True iff at least one minute has passed since the previous minute
    cycle's end (or no minute cycle has run yet).

    Whether a session is left to load is determined inside the minute pass
    itself; the runner just gates on cadence so it doesn't busy-loop.
    """
    if state.last_minute_cycle_end_utc is None:
        return True
    return now - state.last_minute_cycle_end_utc >= timedelta(minutes=1)


def ca_update_due(
    conn: "psycopg.Connection[Any]",
    now: datetime,
) -> bool:
    """Once-per-UTC-day gate for ``mt data ca update`` (Decision G).

    Reads the sentinel row from ``acquisition_state`` keyed by
    ``(CA_UPDATE_SENTINEL_SYMBOL, CA_UPDATE_SENTINEL_GRANULARITY)``.

    Treats missing-row and ``last_attempt_ts IS NULL`` identically as
    "never updated" → returns True (subject to the same grace gate as
    daily). NEVER calls ``.date()`` on None.
    """
    today = _utc_today(now)
    if now < daily_pass_boundary(now):
        return False

    with conn.cursor() as cur:
        cur.execute(
            "SELECT last_attempt_ts FROM acquisition_state "
            "WHERE symbol = %s AND granularity = %s AND provider = 'eodhd'",
            (CA_UPDATE_SENTINEL_SYMBOL, CA_UPDATE_SENTINEL_GRANULARITY),
        )
        row = cur.fetchone()

    if row is None or row[0] is None:
        return True
    last_ts: datetime = row[0]
    return last_ts.astimezone(_UTC).date() < today


def sleep_until_next_due_event(
    state: RunnerState,
    now: datetime,
    sleep: Callable[[float], None] = time.sleep,
    *,
    cap_seconds: float = 60.0,
    retry_interval: timedelta = DAILY_CYCLE_RETRY_INTERVAL,
) -> None:
    """Sleep until the soonest-due event, capped at ``cap_seconds``.

    The cap exists so SIGTERM has bounded latency: at worst a SIGTERM
    arriving immediately after a sleep starts must wait ``cap_seconds``
    before the loop checks ``should_exit`` again.

    The daily candidate must agree with ``daily_cycle_due`` (912 D2), which now
    gates on a retry interval rather than once per UTC day. Sleeping to
    tomorrow's start offset when a retry is due in fifteen minutes would
    reintroduce the very defect this slice removes — an interrupted pass
    stranded until the next day.
    """
    todays_start = daily_pass_boundary(now)

    if now < todays_start:
        # Today's pass has not opened yet.
        next_daily_start = todays_start
    elif state.last_daily_cycle_end_utc is None:
        # Past the offset with no cycle yet — due now; don't sleep past it.
        next_daily_start = now
    else:
        # A cycle ran; the next is due one retry interval after it ended, or
        # at tomorrow's offset if that interval already elapsed today.
        next_daily_start = max(state.last_daily_cycle_end_utc + retry_interval, now)

    candidates: list[float] = []
    if state.last_minute_cycle_end_utc is not None:
        next_minute = state.last_minute_cycle_end_utc + timedelta(minutes=1)
        candidates.append((next_minute - now).total_seconds())
    candidates.append((next_daily_start - now).total_seconds())

    # Only future events are worth waiting for. Previously the daily candidate
    # was always tomorrow's offset and so always positive; under D2 it can be
    # `now`, which would leave nothing to take a min over. An empty set means
    # everything is already due, so the correct wait is zero — never
    # cap_seconds, which would sleep straight past a due cycle.
    upcoming = [c for c in candidates if c > 0]
    wait = min(upcoming) if upcoming else 0.0
    sleep(min(max(wait, 0.0), cap_seconds))


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------


class Runner:
    """Long-running daemon (Decision B).

    Single-threaded loop; alternates between daily, minute, and the
    once-per-UTC-day CA-update step. Owns the :class:`QuotaBucket` and
    the SIGTERM/SIGINT handlers.

    The runner does NOT open its own connection pool; cycle functions
    open their own (slice 145 contract). The minute cycle also records itself
    in ``pass_runs``; the runner records the daily one. The ``conn_factory``
    callable is used only for runner-owned reads (``ca_update_due``)
    so tests can inject a mock conn.
    """

    def __init__(
        self,
        config: RunnerConfig,
        bucket: QuotaBucket,
        conn_factory: Callable[[], "psycopg.Connection[Any]"],
        *,
        run_daily_cycle: Callable[..., Any] | None = None,
        run_minute_cycle: Callable[[StopRequest], int] | None = None,
        run_ca_update: Callable[[QuotaBucket], None] | None = None,
        run_index_step: Callable[[Callable[[], bool], Any, datetime], None]
        | None = None,
        run_price_check: Callable[[Callable[[], bool], Any], None] | None = None,
        clock: Callable[[], datetime] | None = None,
        sleep: Callable[[float], None] = time.sleep,
        pass_run_recorder: "PassRunRecorder | None" = None,
        run_symbol_list_update: Callable[[], None] | None = None,
        open_polygon: Callable[[], AbstractContextManager[Any]] = nullcontext,
    ) -> None:
        self._config = config
        self._bucket = bucket
        self._conn_factory = conn_factory
        # Slice 922, Decision 3: only an all-active cycle writes a pass_runs
        # row. The caller decides — an explicit --symbols scope passes None —
        # so this class never has to re-derive whether its work was the
        # universe walk the overview reports on.
        self._pass_runs = pass_run_recorder
        self._idle_hooks: list[Callable[[], None]] = []
        # Late-bind cycle functions so tests can inject mocks.
        if run_daily_cycle is None:
            from manta_trading.data.acquisition.daemon.daily import (
                run_daily_cycle as _run_daily,
            )

            run_daily_cycle = _run_daily
        if CycleGranularity.MINUTE in config.granularities:
            if run_minute_cycle is None:
                raise ValueError("a run with minute cycles needs run_minute_cycle")
            if config.is_explicit_scope():
                raise ValueError("the minute pass loads whole sessions, not a scope")
        self._run_daily_cycle = run_daily_cycle
        self._run_minute_cycle = run_minute_cycle
        self._run_ca_update = run_ca_update or _ca_update_noop
        self._run_index_step = run_index_step or _index_step_noop
        self._run_price_check = run_price_check or _price_check_noop
        # Slice 176 D1: the symbol-list update runs ahead of each daily cycle,
        # so a reused ticker is separated before its new bars are fetched. The
        # caller passes it only for an all-active run; None calls nothing.
        self._run_symbol_list_update = run_symbol_list_update or _symbol_list_noop
        # Slice 195 D1: one client for the whole daily pass. The default opens nothing.
        self._open_polygon = open_polygon
        self._clock = clock or (lambda: datetime.now(_UTC))
        self._sleep = sleep
        self._state = RunnerState()
        # Set by a signal. The minute pass also reads its deadline, and cancels
        # a running publish through it (slice 180 D10).
        self.stop = StopRequest(clock=self._clock)
        # Slice 921: the worst minute-pass exit code seen this process.
        #
        # The --forever multi-cycle rule: WORST SEEN, not last seen. A
        # long-running process that failed to collect a session and then had a
        # clean cycle has still missed that session, and exiting 0 would erase
        # the only signal of it. "Last seen" would make the exit code depend on
        # when the operator happened to stop the process.
        #
        # Low stakes either way: mt-minute-pass.service's ExecStart runs
        # `mt data daemon run --minute --stop-when-done`, so --forever is a
        # hand-run/dev path and this never affects the unit's exit code in
        # production.
        self._minute_exit_code: int = MINUTE_EXIT_OK
        # A quota wait must observe shutdown: sleeps resume after signal
        # handlers (PEP 475), so without this a daily-window wait outlives
        # any number of Ctrl-Cs. Reads the flag at call time via closure.
        bucket.stop_requested = lambda: self.stop.requested
        # When the D5 wait was last reported. None until the wait begins; the
        # wait then repeats on a heartbeat rather than falling silent.
        self._wait_announced_at: datetime | None = None

    # T19 — SIGTERM/SIGINT handling
    def _install_signal_handlers(
        self,
    ) -> tuple[Any, Any]:
        def handler(signum: int, _frame: Any) -> None:
            _logger.info("runner: received signal %d — initiating clean exit", signum)
            self.stop.request()

        prev_term = signal.signal(signal.SIGTERM, handler)
        prev_int = signal.signal(signal.SIGINT, handler)
        return prev_term, prev_int

    def _restore_signal_handlers(self, prev_term: Any, prev_int: Any) -> None:
        signal.signal(signal.SIGTERM, prev_term)
        signal.signal(signal.SIGINT, prev_int)

    def register_idle_hook(self, fn: Callable[[], None]) -> None:
        """Register a callable to be invoked between cycles in the main loop.

        The hook is called synchronously; exceptions are caught and logged at
        ERROR level without stopping the loop. The hook itself is responsible
        for any internal gating (e.g., 24h rate-limiting).
        """
        self._idle_hooks.append(fn)

    def _run_idle_hooks(self) -> None:
        for hook in self._idle_hooks:
            try:
                hook()
            except Exception:
                _logger.exception("runner: idle hook %r raised — continuing", hook)

    def _should_continue(self) -> bool:
        return not self.stop.requested

    def _max_credits_exhausted(self) -> bool:
        if self._config.max_credits is None:
            return False
        return self._bucket.spent_today() >= self._config.max_credits

    def _check_should_exit(self) -> bool:
        if self.stop.requested:
            return True
        if self._max_credits_exhausted():
            _logger.info(
                "runner: max_credits=%d exhausted (spent_today=%d) — exiting",
                self._config.max_credits,
                self._bucket.spent_today(),
            )
            return True
        return False

    def start(self) -> int:
        """Run the main loop; returns process exit code (0 = normal)."""
        prev_term, prev_int = self._install_signal_handlers()
        token = QUOTA_BUCKET_VAR.set(self._bucket)
        try:
            return self._loop()
        finally:
            QUOTA_BUCKET_VAR.reset(token)
            self._restore_signal_handlers(prev_term, prev_int)

    def _awaiting_first_cycle(self, granularities: frozenset[CycleGranularity]) -> bool:
        """True while a configured granularity has not yet completed a cycle.

        Sleeping past a closed gate is only worthwhile while some granularity
        has never run — the one case where waiting produces a pass that has not
        happened. Once every configured granularity has run, a closed gate is a
        cadence limiter and waiting merely repeats work (912 D5).

        Without this qualifier ``mt data daemon run --minute --stop-when-done``
        never terminates: minute's gate closes one minute after its first pass,
        and minute can never report
        NO_ACTIONABLE_WORK — so the loop would sleep and re-run the same scope
        forever. Each stamp goes from None to set exactly once and never back,
        which bounds the wait to at most one per granularity per process without
        any counter to keep in sync.
        """
        return (
            CycleGranularity.DAILY in granularities
            and self._state.last_daily_cycle_end_utc is None
        ) or (
            CycleGranularity.MINUTE in granularities
            and self._state.last_minute_cycle_end_utc is None
        )

    # --- pass_runs bookkeeping (slice 922) ---------------------------------
    #
    # Every method here tolerates a None recorder (an explicit --symbols scope
    # writes no row, Decision 3) and a None run_id (the row could not be
    # opened). The recorder itself never raises, so none of this can abort a
    # cycle.

    def _update_symbol_list(self) -> None:
        """Run the symbol-list update; whatever it does, the daily cycle goes on."""
        try:
            self._run_symbol_list_update()
        except Exception:
            # Isolation boundary (slice 176 D1): the update has already closed its
            # own run FAILED and logged the cause; whatever it raised, the daily
            # cycle must still run, and the health check reports the list.
            _logger.exception("runner: the symbol-list update raised — continuing")

    def _open_daily_run(self, now: datetime) -> "UUID | None":
        """Open the daily row, anchored on the pass boundary it is walking.

        Both of a day's firings carry the same boundary, so a symbol attempted
        by the first is not STALE when the second one ends.
        """
        if self._pass_runs is None:
            return None
        return self._pass_runs.open(
            PassKind.DAILY, walk_anchor_at=daily_pass_boundary(now)
        )

    def _close_run(
        self,
        run_id: "UUID | None",
        *,
        outcome: PassRunOutcome,
        exit_code: int | None,
        detail: str | None,
    ) -> None:
        if self._pass_runs is None or run_id is None:
            return
        self._pass_runs.close(
            run_id, outcome=outcome, exit_code=exit_code, detail=detail
        )

    def _daily_pass(self, now: datetime, symbols: list[str] | None) -> bool:
        """Run the steps of one daily pass; True if the cycle had nothing to do.

        The one Polygon client serves every step (slice 195 D1). While another process
        has it, no step runs and the next firing tries again.
        """
        run_id = self._open_daily_run(now)
        steps = DailySteps()
        report: Any = None
        try:
            with self._open_polygon() as polygon:
                report = steps.run(
                    "daily cycle",
                    lambda: self._run_daily_cycle(
                        symbols=symbols,
                        should_continue=self._should_continue,
                        polygon=polygon,
                    ),
                )
                # Also when no stock was left to do: a source may have been late.
                steps.run(
                    "indexes",
                    lambda: self._run_index_step(self._should_continue, polygon, now),
                )
                steps.run(
                    "price check",
                    lambda: self._run_price_check(self._should_continue, polygon),
                )
        except PolygonLockHeldError as exc:
            _logger.error("runner: no daily pass: %s", exc)
            self._close_failed_daily_run(run_id, str(exc))
            return False
        except Exception as exc:
            # Isolation boundary: the session could not be opened. The minute cycle of
            # this process goes on, and the row names the cause.
            _logger.exception("runner: the Polygon session failed")
            steps.failures.append(f"Polygon session: {type(exc).__name__}")
        if steps.failures:
            self._close_failed_daily_run(run_id, steps.detail)
        else:
            self._close_daily_run(run_id, report)
        # Read straight off the contract: `run_daily_cycle` returns a CycleReport, and
        # defending against mocks that do not would mean a rename degrades to a
        # silently absent drained signal (912 review F003).
        return report is not None and report.nothing_actionable

    def _close_failed_daily_run(self, run_id: UUID | None, detail: str) -> None:
        """Decision 5: the row records the failure, the process exits as always."""
        self._close_run(
            run_id, outcome=PassRunOutcome.FAILED, exit_code=None, detail=detail
        )

    def _close_daily_run(self, run_id: "UUID | None", report: Any) -> None:
        """Close the daily row. Exit code 0 always (Decision 5)."""
        if self._pass_runs is None or run_id is None:
            return
        completed = bool(getattr(report, "daily_pass_completed", False))
        self._close_run(
            run_id,
            outcome=PassRunOutcome.COMPLETE if completed else PassRunOutcome.INCOMPLETE,
            exit_code=DAILY_EXIT_OK,
            detail=_daily_detail(report),
        )

    def _minute_cycle_exit_code(self) -> int:
        """Run one minute cycle, which records itself, and return its exit code."""
        assert self._run_minute_cycle is not None  # checked in __init__
        try:
            code = self._run_minute_cycle(self.stop)
        except Exception:
            # Isolation boundary: the daily cycle of this process goes on. A pass
            # that crashed did not load its session, so it must not exit 0
            # (#22 review F004).
            _logger.exception("runner: run_minute_cycle raised")
            code = MINUTE_EXIT_PASS_INCOMPLETE
        if code != MINUTE_EXIT_OK:
            _logger.warning(
                "runner: the minute pass failed — process will exit %d", code
            )
        return code

    def _exit_or_wait(
        self,
        reason: RunnerIdleReason,
        granularities: frozenset[CycleGranularity],
    ) -> bool:
        """Report an idle iteration; return True if the loop should exit.

        Splits the two states the old ``did_anything`` boolean conflated, and
        reports which one actually held (912 D4).
        """
        if not self._config.terminate_when_drained:
            return False

        if reason is RunnerIdleReason.NO_ACTIONABLE_WORK:
            _logger.info(
                "runner: no actionable work in scope — exiting because --stop-when-done"
            )
            return True

        # NOTHING_DUE: a gate that has not opened is not a drained scope.
        if self._awaiting_first_cycle(granularities):
            self._log_wait_progress(granularities)
            return False

        _logger.info(
            "runner: no cycle due and every configured granularity has run — "
            "exiting because --stop-when-done"
        )
        return True

    def _log_wait_progress(self, granularities: frozenset[CycleGranularity]) -> None:
        """Say the runner is waiting, then keep saying so while it waits.

        The first line explains *why* it is not exiting, since that is the
        surprising part. After that, silence is the problem: a wait for the
        daily gate can last half an hour, and an operator watching a terminal
        cannot tell a deliberate wait from a hung process. Subsequent lines
        restate the remaining time at ``RUNNER_WAIT_PROGRESS_INTERVAL``, which
        is far longer than the 60s sleep cap so this is a heartbeat, not spam.
        """
        now = self._clock()
        if self._wait_announced_at is None:
            _logger.info(
                "runner: no cycle due yet (next due %s) — waiting rather "
                "than exiting, because --stop-when-done means no work "
                "remains, not no cycle is due. Interrupt latency during "
                "this wait is up to 60s.",
                self._next_due_description(granularities),
            )
            self._wait_announced_at = now
            return

        if now - self._wait_announced_at < RUNNER_WAIT_PROGRESS_INTERVAL:
            return

        due_at = self._next_due_at(granularities)
        if due_at is None:
            _logger.info(
                "runner: still waiting — next cycle due %s",
                self._next_due_description(granularities),
            )
        else:
            remaining_minutes = max(0, int((due_at - now).total_seconds() // 60))
            _logger.info(
                "runner: still waiting for %s — about %dm remaining",
                self._next_due_description(granularities),
                remaining_minutes,
            )
        self._wait_announced_at = now

    def _next_due_at(
        self, granularities: frozenset[CycleGranularity]
    ) -> datetime | None:
        """The instant the awaited gate opens, when that is knowable.

        Only the daily gate has a fixed opening time; the minute gate is
        relative to the previous cycle, so there is nothing useful to count
        down to and this returns None.
        """
        if (
            CycleGranularity.DAILY in granularities
            and self._state.last_daily_cycle_end_utc is None
        ):
            return daily_pass_boundary(self._clock())
        return None

    def _next_due_description(self, granularities: frozenset[CycleGranularity]) -> str:
        """Human-readable next due time, for the wait message."""
        if (
            CycleGranularity.DAILY in granularities
            and self._state.last_daily_cycle_end_utc is None
        ):
            due = daily_pass_boundary(self._clock())
            return f"daily at {due:%H:%M} UTC"
        return "minute within 1m"

    def _loop(self) -> int:
        symbols_arg = self._config.explicit_symbols()
        granularities = self._config.granularities

        while True:
            if self._check_should_exit():
                return self._minute_exit_code

            now = self._clock()
            did_anything = False
            # Set when a cycle ran but derived no work; distinguishes a drained
            # scope from a gate that simply has not opened (912 D4).
            drained = False

            # CA update (once per UTC day)
            try:
                with self._conn_factory() as conn:
                    if ca_update_due(conn, now):
                        self._run_ca_update(self._bucket)
                        did_anything = True
            except Exception:
                _logger.exception("runner: ca_update_due check failed — continuing")

            if self._check_should_exit():
                return self._minute_exit_code

            # Daily cycle
            if CycleGranularity.DAILY in granularities and daily_cycle_due(
                self._state, now, retry_interval=self._config.daily_retry_interval
            ):
                _logger.info("runner: starting daily cycle")
                self._update_symbol_list()
                # A cycle that derived no work reports it, so the runner never has
                # to re-derive the work list to classify its idle reason.
                drained = self._daily_pass(now, symbols_arg)
                # Stamp the END, never the start (912 D2), and stamp it also
                # after a failed step: a cycle that raised still consumed its
                # cadence slot, and retrying instantly would busy-loop against
                # a persistent failure. Remaining work is not lost by this —
                # it is re-derived from acquisition_state on the next tick.
                self._state.last_daily_cycle_end_utc = self._clock()
                did_anything = True

            if self._check_should_exit():
                return self._minute_exit_code

            # Minute cycle
            if CycleGranularity.MINUTE in granularities and minute_cycle_due(
                self._state, now
            ):
                _logger.info("runner: starting minute cycle")
                self._state.last_minute_cycle_start_utc = now
                self._minute_exit_code = max(
                    self._minute_exit_code, self._minute_cycle_exit_code()
                )
                # Slice 921: an ABORTED pass stamps the cycle end exactly as a
                # completed one does. This stamp is an in-process busy-loop
                # guard only — the ledger says what is left to load — so
                # withholding it would spin the loop rather than preserve any
                # information.
                self._state.last_minute_cycle_end_utc = self._clock()
                did_anything = True
                # Minute never reports drained (912 D4): a session may fall due
                # while the pass runs, so its end does not mean that nothing is
                # left. --stop-when-done ends the process all the same, because
                # every granularity has then run.
                drained = False

            # Idle hooks (e.g., auto-extend trading_sessions horizon).
            self._run_idle_hooks()

            if not did_anything or drained:
                reason = (
                    RunnerIdleReason.NO_ACTIONABLE_WORK
                    if drained
                    else RunnerIdleReason.NOTHING_DUE
                )
                if self._exit_or_wait(reason, granularities):
                    return self._minute_exit_code
                sleep_until_next_due_event(
                    self._state,
                    self._clock(),
                    self._sleep,
                    retry_interval=self._config.daily_retry_interval,
                )


def _ca_update_noop(_bucket: QuotaBucket) -> None:
    """Injected default when no real CA-update function is provided (tests)."""
    _logger.debug("runner: ca_update noop (no real function wired)")


def _index_step_noop(
    _should_continue: Callable[[], bool], _polygon: Any, _now: datetime
) -> None:
    """Default when the caller wires no index step (a scoped run, tests)."""


def _price_check_noop(_should_continue: Callable[[], bool], _polygon: Any) -> None:
    """Default when the caller wires no price check (a scoped run, tests)."""


def _symbol_list_noop() -> None:
    """Default when the caller wires no symbol-list update (a scoped run, tests)."""
    _logger.debug("runner: symbol-list update noop (not wired)")


def make_ca_update_fn(
    settings: "Settings",
) -> "Callable[[QuotaBucket], None]":
    """Return a ``run_ca_update`` function closed over ``settings`` (T25).

    The returned callable fetches yesterday's bulk splits + dividends via
    EODHD, upserts them, and advances the sentinel row's
    ``last_attempt_ts`` on success.  On failure it logs at WARNING and
    leaves the sentinel row un-advanced so the next iteration retries.

    Args:
        settings: Application settings (needs ``timescale_db_url``,
            ``eodhd_api_key``).

    Returns:
        Callable matching ``(bucket: QuotaBucket) -> None``.
    """

    def _run_ca_update(bucket: QuotaBucket) -> None:
        from datetime import date, timedelta

        import httpx

        from manta_trading.data.adjustment.ingest import (
            upsert_dividends,
            upsert_splits,
        )
        from manta_trading.data.adjustment.providers.bulk_ca import (
            fetch_bulk_dividends,
            fetch_bulk_splits,
        )
        from manta_trading.data.adjustment.split_store import new_york_today

        yesterday = date.today() - timedelta(days=1)
        api_key = settings.eodhd_api_key
        if not api_key:
            _logger.warning("run_ca_update: MT_EODHD_API_KEY not set — skipping")
            return
        if not settings.timescale_db_url:
            _logger.warning("run_ca_update: MT_TIMESCALE_DB_URL not set — skipping")
            return

        try:
            with httpx.Client(timeout=30.0) as client:
                splits = fetch_bulk_splits(client, yesterday, api_key=api_key)
                divs = fetch_bulk_dividends(client, yesterday, api_key=api_key)
            upsert_splits(str(settings.timescale_db_url), splits)
            upsert_dividends(str(settings.timescale_db_url), divs)
        except Exception:
            _logger.warning(
                "run_ca_update: bulk CA fetch/upsert failed for %s — "
                "sentinel not advanced; will retry next iteration",
                yesterday,
                exc_info=True,
            )
            return

        # Advance the sentinel so this UTC day is not retried.
        _advance_ca_sentinel(settings.timescale_db_url, yesterday)
        _logger.info(
            "run_ca_update: bulk CA complete for %s (%d splits, %d dividends)",
            yesterday,
            len(splits),
            len(divs),
        )
        # An ex-date begins with the day in New York, whatever this host's zone is.
        _refresh_histories(str(settings.timescale_db_url), api_key, new_york_today())

    return _run_ca_update


def _refresh_histories(timescale_db_url: str, api_key: str, today: date) -> None:
    """Re-read the split and dividend histories that are due (issues #107, #109).

    A failure is logged and does not stop the pass: the symbols stay first in
    line, and the health checks report them once they wait too long.
    """
    import httpx
    import psycopg

    from manta_trading.data.adjustment.dividend_refresh import refresh_dividends
    from manta_trading.data.adjustment.split_refresh import refresh_splits

    for refresh in (refresh_splits, refresh_dividends):
        try:
            with (
                httpx.Client(timeout=30.0) as client,
                psycopg.connect(timescale_db_url, autocommit=True) as conn,
            ):
                refresh(conn, client, api_key=api_key, today=today)
        except (httpx.HTTPError, psycopg.Error, RuntimeError):
            _logger.exception("runner: %s stopped early", refresh.__name__)


def make_price_check_fn(
    settings: "Settings",
) -> Callable[[Callable[[], bool], PolygonClient], None]:
    """The checks of the daily (issue #109) and then the minute bars (issue #1).

    An error in the first does not stop the second, and reaches the caller after it.
    """

    def _run_price_check(
        should_continue: Callable[[], bool], polygon: PolygonClient
    ) -> None:
        import psycopg

        from manta_trading.api.polygon import HISTORY
        from manta_trading.constants import ACCURACY_BUDGET
        from manta_trading.data.adjustment.price_check import check_daily_prices
        from manta_trading.data.adjustment.traded_bars import TradedBarsClient
        from manta_trading.data.historical_minute.alpaca_quotes import QuotesClient
        from manta_trading.data.quality.accuracy import check_accuracy

        key, secret = settings.alpaca_api_key, settings.alpaca_api_secret
        if not (settings.timescale_db_url and key and secret):
            # The ``daily prices`` health check fails once symbols wait too long.
            _logger.error(
                "runner: no price check: the database URL, MT_ALPACA_API_KEY or "
                "MT_ALPACA_API_SECRET is not set"
            )
            return
        today = datetime.now(timezone.utc).date()
        with psycopg.connect(str(settings.timescale_db_url), autocommit=True) as conn:
            try:
                check_daily_prices(
                    conn,
                    TradedBarsClient(key, secret),
                    today=today,
                    should_continue=should_continue,
                )
            finally:
                check_accuracy(
                    conn,
                    QuotesClient(key, secret),
                    polygon,
                    since=today - HISTORY,
                    budget=ACCURACY_BUDGET,
                    should_continue=should_continue,
                )

    return _run_price_check


def _advance_ca_sentinel(timescale_db_url: str, for_date: object) -> None:
    """Upsert the CA-update sentinel row to stamp today's UTC timestamp.

    Uses a raw psycopg connection (not the pool) so this function has no
    dependency on the runner's conn_factory.
    """
    import psycopg

    sql = """
        INSERT INTO acquisition_state
            (symbol, granularity, provider, last_attempt_ts, updated_at)
        VALUES (%s, %s, 'eodhd', NOW(), NOW())
        ON CONFLICT (symbol, granularity, provider) DO UPDATE SET
            last_attempt_ts = NOW(),
            updated_at      = NOW()
    """
    with psycopg.connect(timescale_db_url, autocommit=True) as conn:
        conn.execute(sql, (CA_UPDATE_SENTINEL_SYMBOL, CA_UPDATE_SENTINEL_GRANULARITY))
