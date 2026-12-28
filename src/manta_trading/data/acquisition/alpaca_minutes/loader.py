"""Load minute bars from Alpaca's trades until nothing is left (slice 180 D10).

:func:`run_due_sessions` loads the sessions from 2026-12-07 on that are due,
newest first. :func:`run_history` replaces the ones before, a week at a time. Both
can be stopped at any point: finished batches stay staged, the ledger says which
sessions are done, and the next run goes on from there.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any

import httpx
import psycopg

from manta_trading.constants import (
    MINUTE_LOAD_MAX_PUBLISH_TRIES,
    MINUTE_LOAD_STATEMENT_TIMEOUT,
    MINUTE_LOAD_STOP_BEFORE_FIRING,
)
from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    LoaderSymbol,
    SessionLoad,
    clear_staging,
    read_staged_instruments,
)
from manta_trading.data.acquisition.alpaca_minutes.plan import (
    read_due_sessions,
    read_history_weeks,
    read_scope,
)
from manta_trading.data.acquisition.alpaca_minutes.publish import (
    PublishOutcome,
    PublishResult,
    publish_session,
    publish_week,
)
from manta_trading.data.acquisition.alpaca_minutes.pull import (
    PulledBatch,
    TradesClient,
    pull_sessions,
)
from manta_trading.data.acquisition.daemon.stop_request import StopRequest
from manta_trading.data.acquisition.pass_runs import PassKind
from manta_trading.data.acquisition.state import MinuteLoadOutcome
from manta_trading.data.historical_minute.alpaca_trades import (
    AlpacaKeyRefusedError,
    AlpacaPullStoppedError,
    AlpacaTradesError,
)
from manta_trading.data.quality.minute_volume import SessionWindow
from manta_trading.firing_schedule import next_firing_at, schedule_for
from manta_trading.logging import get_logger

_logger = get_logger(__name__)


@dataclass(frozen=True, slots=True)
class LoadResult:
    """How a run ended and what it did."""

    outcome: MinuteLoadOutcome
    loads: tuple[SessionLoad, ...]
    """The sessions finished, in the order they were."""
    left: int
    """Sessions still to load."""
    requests: int
    """Requests of the batches that were finished."""


@dataclass
class LoadRun:
    """What a run works with, and what it has done so far."""

    conn: psycopg.Connection[Any]
    """In autocommit mode and idle. The run has it to itself."""
    client: TradesClient
    stop: StopRequest
    clock: Callable[[], datetime] = lambda: datetime.now(UTC)
    on_load: Callable[[SessionLoad], None] | None = None
    """Told of each finished session."""
    workers: Callable[[], int] = lambda: 1
    """How many batches to pull at once, asked before each pull: the plan behind
    the key can change while the history runs."""
    loads: list[SessionLoad] = field(default_factory=list)
    left: int = 0
    requests: int = 0

    def result(self, outcome: MinuteLoadOutcome) -> LoadResult:
        return LoadResult(outcome, tuple(self.loads), self.left, self.requests)


def connect_loader(db_url: str) -> psycopg.Connection[Any]:
    """A connection for a :class:`LoadRun`."""
    limit_ms = int(MINUTE_LOAD_STATEMENT_TIMEOUT.total_seconds() * 1000)
    options = f"-c timezone=UTC -c statement_timeout={limit_ms}"
    return psycopg.connect(db_url, autocommit=True, options=options)


def load_deadline(now: datetime) -> datetime:
    """When a run started at ``now`` stops, so that the next firing can start.

    Started exactly at a firing, it is that firing's run, and the next one counts.
    """
    firing = next_firing_at(now + timedelta.resolution, schedule_for(PassKind.MINUTE))
    return firing - MINUTE_LOAD_STOP_BEFORE_FIRING


def run_due_sessions(
    run: LoadRun, on_progress: Callable[[int, int], None] | None = None
) -> LoadResult:
    """Load every session that is due, those that fall due meanwhile too.

    ``on_progress`` is told the sessions done and the sessions in scope.
    """

    def step() -> bool:
        due = read_due_sessions(run.conn, run.clock())
        run.left = len(due)
        if on_progress is not None:
            on_progress(len(run.loads), len(run.loads) + len(due))
        if not due:
            return False
        _load(run, due[:1], lambda: publish_session(run.conn, due[0]))
        return True

    return _run(run, step)


def run_history(run: LoadRun) -> LoadResult:
    """Replace the history, newest week first."""

    def step() -> bool:
        weeks = read_history_weeks(run.conn)
        run.left = sum(len(week.windows) for week in weeks)
        if not weeks:
            return False
        today = run.clock().astimezone(UTC).date()
        _load(
            run,
            weeks[0].windows,
            lambda: publish_week(run.conn, weeks[0], today=today),
        )
        return True

    return _run(run, step)


def _run(run: LoadRun, step: Callable[[], bool]) -> LoadResult:
    """Repeat ``step`` until it finds nothing to do, and name what ended it.

    Any error that is not listed here is a fault of ours, and is raised.
    """
    try:
        while step():
            pass
    except AlpacaPullStoppedError:
        return _ended(run, MinuteLoadOutcome.STOPPED)
    except psycopg.errors.QueryCanceled:
        if not run.stop.requested:
            raise  # a statement ran into its time limit
        return _ended(run, MinuteLoadOutcome.STOPPED)
    except AlpacaKeyRefusedError as exc:
        return _ended(run, MinuteLoadOutcome.KEY_REFUSED, exc)
    except (AlpacaTradesError, httpx.HTTPError) as exc:
        return _ended(run, MinuteLoadOutcome.PROVIDER_UNAVAILABLE, exc)
    except psycopg.errors.LockNotAvailable as exc:
        return _ended(run, MinuteLoadOutcome.LOCK_BUSY, exc)
    return run.result(MinuteLoadOutcome.COMPLETE)


def _ended(
    run: LoadRun, outcome: MinuteLoadOutcome, cause: Exception | None = None
) -> LoadResult:
    if cause is None:
        _logger.info("minute load %s: %d sessions left", outcome, run.left)
    else:
        _logger.error(
            "minute load ended, %s: %s: %s", outcome, type(cause).__name__, cause
        )
    return run.result(outcome)


def _load(
    run: LoadRun,
    windows: Sequence[SessionWindow],
    publish: Callable[[], PublishResult],
) -> None:
    """Pull the sessions and publish them together.

    A publish does nothing if a ticker changed since its bars were staged; the pull
    then fetches what is missing. One that finds a session listed already does
    nothing either; the caller plans again.
    """
    for _ in range(MINUTE_LOAD_MAX_PUBLISH_TRIES):
        _pull(run, windows)
        if not run.stop.should_continue():
            raise AlpacaPullStoppedError("asked to stop before publishing")
        with run.stop.cancels(run.conn):
            result = publish()
        if result.outcome is not PublishOutcome.SYMBOLS_MOVED:
            break
    else:
        raise RuntimeError(
            f"tickers changed before each of {MINUTE_LOAD_MAX_PUBLISH_TRIES}"
            f" publishes of {windows[0].session}"
        )
    for load in result.loads:
        run.loads.append(load)
        run.left -= 1
        if run.on_load is not None:
            run.on_load(load)


def _pull(run: LoadRun, windows: Sequence[SessionWindow]) -> None:
    """Stage the sessions' symbols as they are now, and only those."""

    def count(batch: PulledBatch) -> None:
        run.requests += batch.requests

    pull_sessions(
        run.conn,
        run.client,
        [(window, _scope(run, window)) for window in windows],
        run.stop.should_continue,
        workers=run.workers(),
        on_batch=count,
    )


def _scope(run: LoadRun, window: SessionWindow) -> list[LoaderSymbol]:
    """The session's symbols. Clears what is staged for others."""
    scope = read_scope(run.conn, window.session)
    # One that left the scope since it was staged may have given its ticker to
    # another instrument, and a ticker has room for one set of bars.
    left_over = read_staged_instruments(run.conn, window.session)
    left_over -= {symbol.instrument_id for symbol in scope}
    if left_over:
        with run.conn.transaction():
            clear_staging(run.conn, window.session, left_over)
    return scope


__all__ = [
    "LoadResult",
    "LoadRun",
    "connect_loader",
    "load_deadline",
    "run_due_sessions",
    "run_history",
]
