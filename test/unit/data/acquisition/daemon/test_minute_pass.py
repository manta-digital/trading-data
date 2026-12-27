"""One cycle of the minute pass: its row, its order and its exit code (180 D10).

The loader itself is replaced here. ``test_minute_pass_runs.py`` in the integration
tier runs the pass with the real one.
"""

from __future__ import annotations

import uuid
from collections.abc import Callable
from contextlib import nullcontext
from datetime import UTC, date, datetime
from typing import Any, cast
from unittest.mock import MagicMock

import psycopg
import pytest

from manta_trading.data.acquisition.alpaca_minutes.loader import (
    LoadResult,
    LoadRun,
    load_deadline,
)
from manta_trading.data.acquisition.daemon import minute_pass
from manta_trading.data.acquisition.daemon.minute_exit import (
    MINUTE_EXIT_OK,
    MINUTE_EXIT_PASS_INCOMPLETE,
)
from manta_trading.data.acquisition.daemon.minute_pass import MinutePass
from manta_trading.data.acquisition.daemon.stop_request import StopRequest
from manta_trading.data.acquisition.pass_runs import PassKind, PassRunOutcome
from manta_trading.data.acquisition.state import MinuteLoadOutcome

from ._harness import FakeRecorder

NOW = datetime(2026, 12, 10, 1, 25, tzinfo=UTC)


def result(outcome: MinuteLoadOutcome, left: int = 0) -> LoadResult:
    return LoadResult(outcome, loads=(), left=left, requests=12)


COMPLETE = result(MinuteLoadOutcome.COMPLETE)


class Loader:
    """The loader's functions, with answers a test sets."""

    def __init__(self) -> None:
        self.due_sessions = [date(2026, 12, 9)]
        self.due: LoadResult | Exception = COMPLETE
        self.history: LoadResult | Exception = COMPLETE
        self.calls: list[str] = []

    def read_due_sessions(self, _conn: Any, now: datetime) -> list[date]:
        assert now == NOW
        return self.due_sessions

    def run_due_sessions(
        self, _run: LoadRun, on_progress: Callable[[int, int], None]
    ) -> LoadResult:
        self.calls.append("due")
        on_progress(0, len(self.due_sessions))
        return self._answer(self.due)

    def run_history(self, _run: LoadRun) -> LoadResult:
        self.calls.append("history")
        return self._answer(self.history)

    @staticmethod
    def _answer(answer: LoadResult | Exception) -> LoadResult:
        if isinstance(answer, Exception):
            raise answer
        return answer


@pytest.fixture
def loader(monkeypatch: pytest.MonkeyPatch) -> Loader:
    fake = Loader()
    for name in ("read_due_sessions", "run_due_sessions", "run_history"):
        monkeypatch.setattr(minute_pass, name, getattr(fake, name))
    return fake


def run(recorder: FakeRecorder | None = None, stop: StopRequest | None = None) -> int:
    return MinutePass(
        connect=lambda: nullcontext(cast("psycopg.Connection[Any]", MagicMock())),
        client=MagicMock(),
        recorder=cast(Any, recorder),
        clock=lambda: NOW,
    ).run(stop or StopRequest())


def test_a_due_session_is_recorded_with_an_anchor(loader: Loader) -> None:
    recorder = FakeRecorder()

    assert run(recorder) == MINUTE_EXIT_OK

    run_id = uuid.UUID(int=1)
    assert loader.calls == ["due", "history"]
    assert recorder.opened == [(PassKind.MINUTE, NOW)]
    assert recorder.progressed == [(run_id, "sessions", 0, 1)]
    detail = "0 sessions finished · 0 left · 12 requests"
    assert recorder.closed == [
        (run_id, PassRunOutcome.COMPLETE, MINUTE_EXIT_OK, detail)
    ]


def test_without_a_due_session_there_is_no_anchor(loader: Loader) -> None:
    """A weekend's pass attempts no symbol, so it must not make any stale."""
    loader.due_sessions = []
    recorder = FakeRecorder()

    assert run(recorder) == MINUTE_EXIT_OK

    assert recorder.opened == [(PassKind.MINUTE, None)]
    assert loader.calls == ["due", "history"]


@pytest.mark.parametrize(
    ("outcome", "recorded", "exit_code"),
    [
        (MinuteLoadOutcome.STOPPED, PassRunOutcome.INCOMPLETE, 0),
        (
            MinuteLoadOutcome.PROVIDER_UNAVAILABLE,
            PassRunOutcome.PROVIDER_UNAVAILABLE,
            3,
        ),
        (MinuteLoadOutcome.LOCK_BUSY, PassRunOutcome.INCOMPLETE, 3),
        (MinuteLoadOutcome.KEY_REFUSED, PassRunOutcome.FAILED, 3),
    ],
)
def test_the_history_waits_for_the_due_sessions(
    loader: Loader, outcome: MinuteLoadOutcome, recorded: PassRunOutcome, exit_code: int
) -> None:
    loader.due = result(outcome, left=1)
    recorder = FakeRecorder()

    assert run(recorder) == exit_code

    assert loader.calls == ["due"]
    assert recorder.closed_outcomes() == [recorded]
    assert recorder.closed[0][2] == exit_code


@pytest.mark.parametrize("where", ["due", "read_due_sessions"])
def test_a_crash_of_the_due_part(
    loader: Loader, monkeypatch: pytest.MonkeyPatch, where: str
) -> None:
    if where == "due":
        loader.due = RuntimeError("boom")
    else:
        monkeypatch.setattr(
            minute_pass, where, MagicMock(side_effect=RuntimeError("boom"))
        )
    recorder = FakeRecorder()

    assert run(recorder) == MINUTE_EXIT_PASS_INCOMPLETE

    assert "history" not in loader.calls
    assert [closed[1:] for closed in recorder.closed] == [
        (PassRunOutcome.FAILED, MINUTE_EXIT_PASS_INCOMPLETE, "RuntimeError")
    ]


@pytest.mark.parametrize(
    ("history", "exit_code"),
    [
        (result(MinuteLoadOutcome.STOPPED, left=5), MINUTE_EXIT_OK),
        (
            result(MinuteLoadOutcome.PROVIDER_UNAVAILABLE, left=5),
            MINUTE_EXIT_PASS_INCOMPLETE,
        ),
        (RuntimeError("boom"), MINUTE_EXIT_PASS_INCOMPLETE),
    ],
)
def test_the_history_sets_only_the_exit_code(
    loader: Loader, history: LoadResult | Exception, exit_code: int
) -> None:
    loader.history = history
    recorder = FakeRecorder()

    assert run(recorder) == exit_code

    assert recorder.closed_outcomes() == [PassRunOutcome.COMPLETE]


def test_a_pass_without_a_recorder(loader: Loader) -> None:
    assert run() == MINUTE_EXIT_OK
    assert loader.calls == ["due", "history"]


def test_each_cycle_gets_the_next_firings_deadline(loader: Loader) -> None:
    """A deadline set once would stop a --forever run for good."""
    stop = StopRequest()
    stop.deadline = datetime(2026, 12, 9, 0, 55, tzinfo=UTC)

    run(stop=stop)

    assert stop.deadline == load_deadline(NOW)
