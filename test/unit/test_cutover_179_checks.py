"""The checks of the minute restore's verify step (slice 179), without a host or
a database."""

from __future__ import annotations

from typing import Any

import pytest
from script_loader import load_script

checks: Any = load_script("cutover_179_checks")
CheckFailed = checks.CheckFailed


def test_every_check_runs_and_all_that_failed_are_named() -> None:
    def passes() -> str:
        return "equal"

    def fails(error: Exception) -> Any:
        def check() -> str:
            raise error

        return check

    notes: list[str] = []
    with pytest.raises(CheckFailed, match="2 check.s. failed: bars, health"):
        checks.run_checks(
            [
                ("bars", fails(CheckFailed("one is missing"))),
                ("gap rows", passes),
                ("health", fails(OSError("no output"))),
                ("times", passes),
            ],
            notes.append,
        )
    assert notes == [
        "bars: FAIL: one is missing",
        "gap rows: equal",
        "health: FAIL: no output",
        "times: equal",
    ]


def test_checks_that_all_pass_raise_nothing() -> None:
    checks.run_checks([("bars", lambda: "equal")], lambda _note: None)
