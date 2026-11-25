"""The slice 175 cutover script's control flow (Task 9).

``scripts/`` is not a package: the module loads by path with the directory on
``sys.path``, as ``test_cutover_172.py`` does. Every host, subprocess, HTTP and
database seam is patched; what is pinned is the order of the steps and where
each failure stops the run.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"


def _load(name: str) -> Any:
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def cutover() -> Any:
    return _load("cutover_175_coverage_parity")


def _parity(ok: bool) -> str:
    windows = [
        {
            "start": "2025-01-06T00:00:00+00:00",
            "end": "2026-01-05T00:00:00+00:00",
            "coverage": 10,
            "source": 10 if ok else 15,
            "shortfall": 0 if ok else 5,
            "status": "DONE" if ok else "PENDING",
        }
    ]
    payload = {"ok": ok, "summary": "1 of 1" if ok else "0 of 1", "windows": windows}
    return "log line {not json}\n" + json.dumps(payload)


class Harness:
    """Records every seam call, in order, as a readable event."""

    def __init__(self, cutover: Any) -> None:
        self.cutover = cutover
        self.events: list[str] = []
        self.codes: dict[str, int] = {}
        self.jobs = [
            ("daily_coverage", "policy_refresh_continuous_aggregate", True),
            ("minute_4hour_ohlcv", "policy_refresh_continuous_aggregate", True),
            ("minute_coverage", "policy_refresh_continuous_aggregate", True),
        ]
        self.vix_start = "1990-01-02"
        self.vix_bars = 5
        self.rollup_output = "[]"

    def mt(self, *args: str, as_owner: bool = False) -> tuple[int, str]:
        assert not as_owner, "repair-coverage reads the maintenance URL itself"
        if args[0] == "verify":
            name = "rollup"
            output = self.rollup_output
        elif args[0] == "rebuild-coverage":
            seen_repair = any(e.startswith("repair") for e in self.events)
            stage = "after" if seen_repair else "before"
            name = f"{stage} {args[2]}"
            output = _parity(self.codes.get(name, 0) == 0)
        else:
            name = f"repair {args[2]}" + (" dry" if "--dry-run" in args else "")
            output = ""
        self.events.append(name)
        return self.codes.get(name, 0), output

    def guards(self, *_args: str) -> str:
        self.events.append("guards")
        return "prod"

    def job_states(self) -> list[tuple[str, str, bool]]:
        self.events.append("jobs")
        return self.jobs

    def http(self, path: str) -> Any:
        self.events.append(f"api {path.split('/')[3].split('?')[0]}")
        if "/symbols/" in path:
            return {"available": {"1d": {"start": self.vix_start}}}
        return {"bars": [{}] * self.vix_bars}

    def run(self, tmp_path: Path, *argv: str) -> int:
        env = tmp_path / "env"
        env.write_text("x")
        cut = self.cutover
        with (
            patch.object(cut, "_mt", self.mt),
            patch.object(cut, "_job_states", self.job_states),
            patch.object(cut, "_http_json", self.http),
            patch.object(cut, "CHECKOUT_ENV", env),
            patch.object(cut.cutover_common, "ENV_FILE", env),
            patch.object(
                cut,
                "verify_migrate_target",
                side_effect=self.guards,
            ),
            patch.object(cut, "verify_same_database", return_value="prod"),
            patch.object(cut, "NOTES_DIR", tmp_path),
            patch.object(cut, "start_log"),
            patch.object(cut, "out", return_value="abc123"),
        ):
            return int(cut.main(list(argv)))

    def report(self, tmp_path: Path) -> str:
        return next(tmp_path.glob("*-175-cutover.md")).read_text()


@pytest.fixture
def harness(cutover: Any) -> Harness:
    return Harness(cutover)


_FULL = [
    "guards",
    "rollup",
    "before minute",
    "before daily",
    "repair minute",
    "repair daily",
    "after minute",
    "after daily",
    "jobs",
    "api symbols",
    "api bars",
]


def test_order(harness: Harness, tmp_path: Path) -> None:
    assert harness.run(tmp_path) == 0
    assert harness.events == _FULL
    assert "PASS" in harness.report(tmp_path)


def test_rollup_out_of_parity_stops_before_any_repair(
    harness: Harness, tmp_path: Path
) -> None:
    harness.codes["rollup"] = 2
    harness.rollup_output = json.dumps(
        [
            {
                "view": "minute_4hour_ohlcv",
                "in_parity": False,
                "rows": [{"start": "2025-03-01T00:00:00+00:00", "parity": "PENDING"}],
            }
        ]
    )
    assert harness.run(tmp_path) == 1
    assert harness.events == ["guards", "rollup"]
    report = harness.report(tmp_path)
    assert "2025-03-01" in report and "caggs repair" in report


def test_before_pending_continues(harness: Harness, tmp_path: Path) -> None:
    harness.codes["before minute"] = 1
    assert harness.run(tmp_path) == 0
    assert harness.events == _FULL
    assert "shortfall 5" in harness.report(tmp_path)


def test_before_cannot_run_stops(harness: Harness, tmp_path: Path) -> None:
    harness.codes["before minute"] = 5
    assert harness.run(tmp_path) == 1
    assert harness.events == ["guards", "rollup", "before minute"]


@pytest.mark.parametrize("code", [1, 2, 3, 4, 5])
def test_each_repair_exit_stops_naming_its_meaning(
    harness: Harness, tmp_path: Path, code: int
) -> None:
    harness.codes["repair minute"] = code
    assert harness.run(tmp_path) == 1
    assert harness.events[-1] == "repair minute"
    report = harness.report(tmp_path)
    assert f"exited {code}: {harness.cutover.EXIT_MEANINGS[code]}" in report


def test_after_failure_stops_before_api(harness: Harness, tmp_path: Path) -> None:
    harness.codes["after daily"] = 1
    assert harness.run(tmp_path) == 1
    assert harness.events[-1] == "after daily"


def test_unscheduled_job_stops_naming_it(harness: Harness, tmp_path: Path) -> None:
    harness.jobs[0] = ("daily_coverage", "policy_refresh_continuous_aggregate", False)
    assert harness.run(tmp_path) == 1
    assert harness.events[-1] == "jobs"
    report = harness.report(tmp_path)
    assert "not scheduled: daily_coverage" in report
    assert "PAUSED" in report


@pytest.mark.parametrize(("start", "bars"), [("1990-01-02", 4), ("2000-01-03", 5)])
def test_api_checks_stop(
    harness: Harness, tmp_path: Path, start: str, bars: int
) -> None:
    harness.vix_start = start
    harness.vix_bars = bars
    assert harness.run(tmp_path) == 1
    assert harness.events[-1].startswith("api")


def test_dry_run_passes_the_flag_and_skips_after_and_api(
    harness: Harness, tmp_path: Path
) -> None:
    assert harness.run(tmp_path, "--dry-run") == 0
    assert harness.events == [
        "guards",
        "rollup",
        "before minute",
        "before daily",
        "repair minute dry",
        "repair daily dry",
    ]


def test_unreadable_env_file_fails_guards_naming_it(cutover: Any) -> None:
    with patch.object(Path, "read_text", side_effect=PermissionError("denied")):
        with pytest.raises(
            cutover.StepFailed, match=str(cutover.cutover_common.ENV_FILE)
        ):
            cutover.step_guards(
                cutover.CoverageContext(ref="x"), cutover.Step("guards")
            )


def test_parity_object_skips_log_braces(cutover: Any) -> None:
    assert cutover.parity_object('noise {bad} {"ok": true}') == {"ok": True}
    assert cutover.parity_object("no json here") is None
