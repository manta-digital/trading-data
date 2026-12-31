"""Unit tests: the runner writes pass_runs rows (slice 922, Task 2.4/2.5).

The runner writes the daily cycle's row; the minute pass writes its own. Three
rules decide what the runner writes:

- **Decision 3** — only an all-active cycle records. A ``--symbols``
  invocation is the operator poking at a few tickers, not the universe walk
  the overview reports on, so the CLI passes no recorder and nothing is
  written.
- **The walk anchor** — a daily pass carries the boundary of the pass it is
  walking, so both of a day's firings share one anchor.
- **Decision 5** — the daily exit code stays 0 whatever the row says.

A cycle that raises must still close its row, or the next pass would sweep it
as abandoned and the operator would see a failure with no cause attached.
"""

from __future__ import annotations

from contextlib import nullcontext
from datetime import UTC, datetime
from typing import Any
from unittest.mock import MagicMock

from manta_trading.data.acquisition.daemon.cadence import daily_pass_boundary
from manta_trading.data.acquisition.daemon.daily import CycleReport
from manta_trading.data.acquisition.daemon.minute_exit import MINUTE_EXIT_OK
from manta_trading.data.acquisition.daemon.runner import (
    DAILY_EXIT_OK,
    SCOPE_ALL_ACTIVE,
    Runner,
    RunnerConfig,
)
from manta_trading.data.acquisition.pass_runs import PassKind, PassRunOutcome
from manta_trading.data.acquisition.quota import QuotaBucket
from manta_trading.data.polygon_session import PolygonLockHeldError

from ._harness import FakeRecorder

_SATURDAY = datetime(2026, 9, 12, 13, 5, tzinfo=UTC)


def _conn_factory() -> MagicMock:
    """A connection whose ca_update check reports 'already ran today'."""
    cur = MagicMock()
    cur.fetchone.return_value = (datetime.now(UTC),)
    cur.__enter__ = MagicMock(return_value=cur)
    cur.__exit__ = MagicMock(return_value=False)
    conn = MagicMock()
    conn.cursor.return_value = cur
    cm = MagicMock()
    cm.__enter__ = MagicMock(return_value=conn)
    cm.__exit__ = MagicMock(return_value=False)
    return MagicMock(return_value=cm)


def _runner(
    *,
    recorder: FakeRecorder | None,
    now: datetime,
    granularities: frozenset[str],
    daily_func: Any = None,
    scope: Any = SCOPE_ALL_ACTIVE,
    **kwargs: Any,
) -> Runner:
    return Runner(
        config=RunnerConfig(
            scope=scope,
            granularities=granularities,
            terminate_when_drained=True,
        ),
        bucket=QuotaBucket(now=lambda: 0.0, sleep=lambda _s: None),
        conn_factory=_conn_factory(),
        run_daily_cycle=daily_func or MagicMock(return_value=CycleReport()),
        run_minute_cycle=MagicMock(return_value=MINUTE_EXIT_OK),
        run_ca_update=MagicMock(),
        clock=lambda: now,
        pass_run_recorder=recorder,  # type: ignore[arg-type]
        **kwargs,
    )


class TestDailyWriter:
    def test_it_opens_a_row_anchored_on_the_pass_boundary(self) -> None:
        rec = FakeRecorder()
        now = _SATURDAY
        runner = _runner(
            recorder=rec,
            now=now,
            granularities=frozenset({"daily"}),
            daily_func=MagicMock(return_value=CycleReport(daily_pass_completed=True)),
        )
        runner.start()
        assert rec.opened_kinds() == [PassKind.DAILY]
        assert rec.opened[0][1] == daily_pass_boundary(now)

    def test_a_completed_walk_closes_complete_at_exit_zero(self) -> None:
        rec = FakeRecorder()
        runner = _runner(
            recorder=rec,
            now=_SATURDAY,
            granularities=frozenset({"daily"}),
            daily_func=MagicMock(
                return_value=CycleReport(daily_pass_completed=True, success_count=1200)
            ),
        )
        runner.start()
        _, outcome, exit_code, detail = rec.closed[0]
        assert outcome is PassRunOutcome.COMPLETE
        assert exit_code == DAILY_EXIT_OK == 0
        assert detail == "1200 symbols attempted"

    def test_a_pass_that_stopped_early_closes_incomplete(self) -> None:
        rec = FakeRecorder()
        runner = _runner(
            recorder=rec,
            now=_SATURDAY,
            granularities=frozenset({"daily"}),
            daily_func=MagicMock(return_value=CycleReport(daily_pass_completed=False)),
        )
        runner.start()
        assert rec.closed_outcomes() == [PassRunOutcome.INCOMPLETE]

    def test_nothing_actionable_says_so_in_the_detail(self) -> None:
        rec = FakeRecorder()
        runner = _runner(
            recorder=rec,
            now=_SATURDAY,
            granularities=frozenset({"daily"}),
            daily_func=MagicMock(
                return_value=CycleReport(
                    nothing_actionable=True, daily_pass_completed=True
                )
            ),
        )
        runner.start()
        assert rec.closed[0][3] == "no actionable work"

    def test_a_raising_cycle_closes_failed_without_changing_the_exit_code(
        self,
    ) -> None:
        rec = FakeRecorder()
        runner = _runner(
            recorder=rec,
            now=_SATURDAY,
            granularities=frozenset({"daily"}),
            daily_func=MagicMock(side_effect=RuntimeError("boom")),
        )
        code = runner.start()
        _, outcome, exit_code, detail = rec.closed[0]
        assert outcome is PassRunOutcome.FAILED
        assert detail == "daily cycle: RuntimeError"
        # Decision 5: a daily failure does not colour the process exit code.
        assert exit_code is None
        assert code == 0


class TestDailySteps:
    """Slice 195: each step runs, and a failed one is recorded by name."""

    def _run(self, **kwargs: Any) -> FakeRecorder:
        rec = FakeRecorder()
        runner = _runner(
            recorder=rec, now=_SATURDAY, granularities=frozenset({"daily"}), **kwargs
        )
        assert runner.start() == DAILY_EXIT_OK
        assert len(rec.closed) == 1
        return rec

    def test_the_price_check_runs_after_a_failed_cycle(self) -> None:
        check = MagicMock()
        rec = self._run(
            daily_func=MagicMock(side_effect=RuntimeError("key=secret")),
            run_price_check=check,
        )
        check.assert_called_once()
        assert rec.closed[0][1:] == (
            PassRunOutcome.FAILED,
            None,
            "daily cycle: RuntimeError",
        )

    def test_a_failed_price_check_fails_the_pass(self) -> None:
        cycle = MagicMock(return_value=CycleReport(daily_pass_completed=True))
        rec = self._run(
            daily_func=cycle, run_price_check=MagicMock(side_effect=ValueError("x"))
        )
        cycle.assert_called_once()
        assert rec.closed[0][1:] == (
            PassRunOutcome.FAILED,
            None,
            "price check: ValueError",
        )

    def test_every_failed_step_is_named(self) -> None:
        rec = self._run(
            daily_func=MagicMock(side_effect=RuntimeError),
            run_price_check=MagicMock(side_effect=ValueError),
        )
        assert rec.closed[0][3] == "daily cycle: RuntimeError; price check: ValueError"

    def test_one_client_serves_the_pass(self) -> None:
        client, check = object(), MagicMock()
        open_polygon = MagicMock(return_value=nullcontext(client))
        self._run(open_polygon=open_polygon, run_price_check=check)
        open_polygon.assert_called_once_with()
        assert check.call_args.args[1] is client

    def test_a_taken_lock_runs_no_step_and_names_the_holder(self) -> None:
        cycle, check = MagicMock(), MagicMock()
        message = "another process is calling Polygon: mt data ca (database pid 7)"
        rec = self._run(
            daily_func=cycle,
            run_price_check=check,
            open_polygon=MagicMock(side_effect=PolygonLockHeldError(message)),
        )
        cycle.assert_not_called()
        check.assert_not_called()
        assert rec.closed[0][1:] == (PassRunOutcome.FAILED, None, message)

    def test_a_session_that_cannot_open_fails_the_pass(self) -> None:
        rec = self._run(open_polygon=MagicMock(side_effect=OSError("secret host")))
        assert rec.closed[0][1] is PassRunOutcome.FAILED
        assert rec.closed[0][3] == "Polygon session: OSError"


class TestExplicitScopeWritesNothing:
    """Decision 3: only an all-active cycle records."""

    def test_no_recorder_means_no_calls_and_no_crash(self) -> None:
        runner = _runner(
            recorder=None,
            now=_SATURDAY,
            granularities=frozenset({"daily"}),
            scope=("AAPL", "MSFT"),
            daily_func=MagicMock(return_value=CycleReport(daily_pass_completed=True)),
        )
        assert runner.start() == 0

    def test_the_cli_builds_no_recorder_for_an_explicit_scope(self) -> None:
        """The decision lives at the construction site, so assert it there."""
        explicit = RunnerConfig(scope=("AAPL",), granularities=frozenset({"minute"}))
        all_active = RunnerConfig(
            scope=SCOPE_ALL_ACTIVE, granularities=frozenset({"minute"})
        )
        assert explicit.is_explicit_scope() is True
        assert all_active.is_explicit_scope() is False


class TestOneRecorderForBothCycles:
    def test_the_runner_writes_no_minute_row(self) -> None:
        """The minute pass records itself; see ``test_minute_pass.py``."""
        rec = FakeRecorder()
        runner = _runner(
            recorder=rec,
            now=_SATURDAY,
            granularities=frozenset({"minute", "daily"}),
        )
        assert runner.start() == MINUTE_EXIT_OK
        assert rec.opened_kinds() == [PassKind.DAILY]
        assert len(rec.closed) == 1
