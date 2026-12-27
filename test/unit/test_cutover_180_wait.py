"""The cutover's wait for the first Alpaca loads (slice 180)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from script_loader import load_script

wait: Any = load_script("cutover_180_wait")

START = datetime(2027, 1, 4, 18, 0, tzinfo=UTC)
MINUTE = timedelta(minutes=1)
BUSY = wait.Progress(due=3, week=2, unrefreshed=0, listed=0, staged=0, refreshed=0)
DONE = wait.Progress(due=0, week=0, unrefreshed=0, listed=5, staged=0, refreshed=5)


class Pass:
    """A clock that ``sleep`` moves, and what is seen at each minute."""

    def __init__(self, at: Callable[[int], Any]) -> None:
        self.at = at
        self.now = START
        self.lines: list[str] = []

    def sleep(self, seconds: float) -> None:
        self.now += timedelta(seconds=seconds)
        assert self.now < START + timedelta(days=2), "the wait does not end"

    def wait(self) -> int:
        """The minutes waited."""
        wait.wait_for_loads(
            lambda: self.at((self.now - START) // MINUTE),
            START,
            say=self.lines.append,
            clock=lambda: self.now,
            sleep=self.sleep,
        )
        return (self.now - START) // MINUTE


def test_it_ends_when_all_is_loaded_and_prints_the_progress() -> None:
    running = Pass(lambda m: DONE if m == 600 else replace(BUSY, staged=m // 50))
    assert running.wait() == 600
    assert len(running.lines) == 601
    assert running.lines[0].startswith("3 due sessions and 2 of the first history")


def test_a_rerun_with_everything_loaded_returns_at_once() -> None:
    assert Pass(lambda _: DONE).wait() == 0


@pytest.mark.parametrize("left", ["due", "week", "unrefreshed"])
def test_anything_left_keeps_it_waiting(left: str) -> None:
    almost = replace(DONE, **{left: 1})
    assert Pass(lambda m: DONE if m >= 5 else almost).wait() == 5


def test_a_pass_that_failed_after_the_start_ends_it() -> None:
    failed = replace(
        BUSY, failed_at=START + 3 * MINUTE, failure="LockNotAvailable, 2 left"
    )
    running = Pass(lambda m: failed if m >= 4 else BUSY)
    with pytest.raises(wait.StepFailed, match="LockNotAvailable, 2 left"):
        running.wait()
    assert running.now == START + 4 * MINUTE


def test_a_pass_that_failed_before_the_start_is_ignored() -> None:
    old = replace(BUSY, failed_at=START - MINUTE, failure="old")
    assert Pass(lambda m: DONE if m == 10 else old).wait() == 10


def test_an_hour_without_a_batch_ends_it() -> None:
    running = Pass(lambda m: replace(BUSY, staged=min(m, 30)))
    with pytest.raises(wait.StepFailed, match="no batch was finished for an hour"):
        running.wait()
    assert running.now == START + 90 * MINUTE


@pytest.mark.parametrize("what", ["staged", "listed", "refreshed"])
def test_any_finished_piece_of_work_starts_the_hour_again(what: str) -> None:
    def at(minute: int) -> Any:
        return DONE if minute == 200 else replace(BUSY, **{what: minute // 59})

    assert Pass(at).wait() == 200
