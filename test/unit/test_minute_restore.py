"""The restore's wait for a base backup (slice 179, D2), without a database."""

from __future__ import annotations

from typing import Any

import pytest
from script_loader import load_script

restore: Any = load_script("minute_restore")
Refused = load_script("minute_restore_map").MinuteRestoreRefused


class Production:
    """Shows a running base backup for the first ``polls`` queries."""

    def __init__(self, polls: float) -> None:
        self.polls = polls
        self.asked = 0

    def execute(self, query: str) -> Production:
        assert "pg_stat_progress_basebackup" in query
        self.asked += 1
        return self

    def fetchone(self) -> tuple[int] | None:
        return (4242,) if self.asked <= self.polls else None


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0
        self.slept: list[float] = []

    def time(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.slept.append(seconds)
        self.now += seconds


def _wait(polls: float, clock: Clock, **options: Any) -> None:
    restore.wait_for_base_backup(
        Production(polls), clock=clock.time, sleep=clock.sleep, **options
    )


def test_no_base_backup_does_not_wait() -> None:
    clock = Clock()
    _wait(0, clock)
    assert clock.slept == []


def test_waits_until_the_base_backup_is_gone() -> None:
    clock = Clock()
    _wait(3, clock)
    assert clock.slept == [30.0, 30.0, 30.0]


def test_a_base_backup_that_does_not_end_is_refused_after_six_hours() -> None:
    clock = Clock()
    with pytest.raises(Refused, match="still running after 6:00:00"):
        _wait(float("inf"), clock)
    assert sum(clock.slept) == 6 * 3600


def test_a_stopped_run_does_not_keep_waiting() -> None:
    clock = Clock()
    _wait(float("inf"), clock, stopped=lambda: len(clock.slept) == 2)
    assert clock.slept == [30.0, 30.0]
