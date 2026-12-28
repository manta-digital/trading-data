"""The minute pass: the sessions that are due, then the history (slice 180 D10).

One call of :meth:`MinutePass.run` is one cycle of the daemon's runner. Only the
due sessions are recorded in ``pass_runs``: the row says how the night's work went,
and the history can go on for hours after it.
"""

from __future__ import annotations

from collections.abc import Callable
from contextlib import AbstractContextManager
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Final
from uuid import UUID

import psycopg

from manta_trading.data.acquisition.alpaca_minutes.ledger import SessionLoad
from manta_trading.data.acquisition.alpaca_minutes.loader import (
    LoadResult,
    LoadRun,
    load_deadline,
    run_due_sessions,
    run_history,
)
from manta_trading.data.acquisition.alpaca_minutes.plan import read_due_sessions
from manta_trading.data.acquisition.alpaca_minutes.pull import TradesClient
from manta_trading.data.acquisition.daemon.minute_exit import (
    MINUTE_EXIT_BY_OUTCOME,
    MINUTE_EXIT_PASS_INCOMPLETE,
    PASS_RUN_BY_OUTCOME,
)
from manta_trading.data.acquisition.daemon.pass_run_recorder import PassRunRecorder
from manta_trading.data.acquisition.daemon.stop_request import StopRequest
from manta_trading.data.acquisition.pass_runs import PassKind, PassRunOutcome
from manta_trading.data.acquisition.state import MinuteLoadOutcome
from manta_trading.logging import get_logger

_logger = get_logger(__name__)

_PROGRESS_PHASE: Final = "sessions"
"""What ``mt data overview`` prints before the progress of a running pass."""


@dataclass(frozen=True)
class MinutePass:
    """Everything a cycle works with but the request to stop."""

    connect: Callable[[], AbstractContextManager[psycopg.Connection[Any]]]
    """Opens a connection as :func:`loader.connect_loader` does."""
    client: TradesClient
    recorder: PassRunRecorder | None = None
    """``None``: the pass is not recorded."""
    clock: Callable[[], datetime] = lambda: datetime.now(UTC)
    on_load: Callable[[SessionLoad], None] | None = None
    """Told of each finished session."""
    workers: Callable[[StopRequest], int] = lambda _: 1
    """How many batches the pass pulls at once."""

    def run(self, stop: StopRequest) -> int:
        """Run one cycle and return the exit code it asks for."""
        stop.deadline = load_deadline(self.clock())
        try:
            with self.connect() as conn:
                due = self._run_due(conn, stop)
                if due.outcome is not MinuteLoadOutcome.COMPLETE:
                    return MINUTE_EXIT_BY_OUTCOME[due.outcome]
                history = run_history(self._load_run(conn, stop))
        except Exception:
            # The runner's cycle boundary: the daily pass of the same process must
            # still run, and the exit code tells systemd.
            _logger.exception("the minute pass crashed")
            return MINUTE_EXIT_PASS_INCOMPLETE
        _logger.info("minute history %s: %s", history.outcome, _detail(history))
        return MINUTE_EXIT_BY_OUTCOME[history.outcome]

    def _run_due(self, conn: psycopg.Connection[Any], stop: StopRequest) -> LoadResult:
        """Load the due sessions under a ``pass_runs`` row of their own.

        The row carries a walk anchor only if a session is due. ``data_status``
        calls a symbol stale when it was not attempted since the newest anchor, and
        a pass over a weekend attempts none.
        """
        now = self.clock()
        run_id: UUID | None = None
        try:
            anchor = now if read_due_sessions(conn, now) else None
            run_id = self._open(anchor)
            result = run_due_sessions(
                self._load_run(conn, stop),
                lambda done, total: self._progress(run_id, done, total),
            )
        except Exception as exc:
            # Recorded here, logged with its traceback in run().
            self._close(
                run_id or self._open(None),
                PassRunOutcome.FAILED,
                MINUTE_EXIT_PASS_INCOMPLETE,
                type(exc).__name__,
            )
            raise
        self._close(
            run_id,
            PASS_RUN_BY_OUTCOME[result.outcome],
            MINUTE_EXIT_BY_OUTCOME[result.outcome],
            _detail(result),
        )
        return result

    def _load_run(self, conn: psycopg.Connection[Any], stop: StopRequest) -> LoadRun:
        return LoadRun(
            conn,
            self.client,
            stop,
            clock=self.clock,
            on_load=self.on_load,
            workers=lambda: self.workers(stop),
        )

    def _open(self, anchor: datetime | None) -> UUID | None:
        if self.recorder is None:
            return None
        return self.recorder.open(PassKind.MINUTE, walk_anchor_at=anchor)

    def _progress(self, run_id: UUID | None, done: int, total: int) -> None:
        if self.recorder is not None:
            self.recorder.progress(
                run_id, phase=_PROGRESS_PHASE, done=done, total=total
            )

    def _close(
        self, run_id: UUID | None, outcome: PassRunOutcome, exit_code: int, detail: str
    ) -> None:
        if self.recorder is not None:
            self.recorder.close(
                run_id, outcome=outcome, exit_code=exit_code, detail=detail
            )


def _detail(result: LoadResult) -> str:
    return (
        f"{len(result.loads)} sessions finished · {result.left} left"
        f" · {result.requests} requests"
    )


__all__ = ["MinutePass"]
