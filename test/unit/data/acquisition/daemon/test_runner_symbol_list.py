"""The runner calls the symbol-list update before each daily cycle (slice 176 D1)."""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock

from manta_trading.constants import CycleGranularity
from manta_trading.data.acquisition.daemon.daily import CycleReport
from manta_trading.data.acquisition.daemon.minute_exit import MINUTE_EXIT_OK
from manta_trading.data.acquisition.daemon.runner import (
    SCOPE_ALL_ACTIVE,
    Runner,
    RunnerConfig,
)
from manta_trading.data.acquisition.pass_runs import PassKind
from manta_trading.data.acquisition.quota import QuotaBucket

from ._harness import FakeRecorder
from .test_runner_pass_runs import _SATURDAY, _conn_factory


def _runner(
    *,
    granularities: frozenset[CycleGranularity],
    update: Any,
    calls: list[str],
    recorder: FakeRecorder | None = None,
    scope: Any = SCOPE_ALL_ACTIVE,
) -> Runner:
    def daily(**_kwargs: Any) -> CycleReport:
        calls.append("daily")
        return CycleReport()

    return Runner(
        config=RunnerConfig(
            scope=scope, granularities=granularities, terminate_when_drained=True
        ),
        bucket=QuotaBucket(now=lambda: 0.0, sleep=lambda _s: None),
        conn_factory=_conn_factory(),
        run_daily_cycle=daily,
        run_minute_cycle=MagicMock(return_value=MINUTE_EXIT_OK),
        run_ca_update=MagicMock(),
        clock=lambda: _SATURDAY,
        pass_run_recorder=recorder,  # type: ignore[arg-type]
        run_symbol_list_update=update,
    )


def test_the_update_runs_before_the_daily_run_opens() -> None:
    calls: list[str] = []
    recorder = FakeRecorder()
    original_open = recorder.open

    def open_(kind: PassKind, **kwargs: Any) -> Any:
        calls.append(f"open {kind}")
        return original_open(kind, **kwargs)

    recorder.open = open_  # type: ignore[method-assign]
    runner = _runner(
        granularities=frozenset({CycleGranularity.DAILY}),
        update=lambda: calls.append("update"),
        calls=calls,
        recorder=recorder,
    )

    runner.start()

    assert calls == ["update", "open daily", "daily"]


def test_a_failing_update_does_not_stop_the_daily_cycle() -> None:
    calls: list[str] = []

    def boom() -> None:
        raise RuntimeError("update failed")

    runner = _runner(
        granularities=frozenset({CycleGranularity.DAILY}), update=boom, calls=calls
    )
    runner.start()
    assert calls == ["daily"]


def test_an_update_that_returns_early_lets_the_cycle_start() -> None:
    """A spent budget or a held run lock makes the update return; the cycle runs."""
    calls: list[str] = []
    runner = _runner(
        granularities=frozenset({CycleGranularity.DAILY}),
        update=lambda: None,
        calls=calls,
    )
    runner.start()
    assert calls == ["daily"]


def test_a_minute_only_run_does_not_call_the_update() -> None:
    calls: list[str] = []
    runner = _runner(
        granularities=frozenset({CycleGranularity.MINUTE}),
        update=lambda: calls.append("update"),
        calls=calls,
    )
    runner.start()
    assert "update" not in calls


def test_without_the_argument_nothing_is_called() -> None:
    calls: list[str] = []
    runner = _runner(
        granularities=frozenset({CycleGranularity.DAILY}), update=None, calls=calls
    )
    runner.start()
    assert calls == ["daily"]
