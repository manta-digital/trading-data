"""``scripts/claude_backup_alert.sh``: the hook that raises a backup flag."""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

import pytest

from manta_trading.constants import BACKUP_GROWTH_FLAG, BACKUP_STALE_FLAG

_SCRIPT = Path(__file__).parents[2] / "scripts" / "claude_backup_alert.sh"
_FLAGS_ARRAY = re.compile(r"^FLAGS=\((.*?)^\)", re.MULTILINE | re.DOTALL)
_ROOTS = ("/data/backup", "/data/backup/17-tick")
_HOOK_INPUT = json.dumps({"hook_event_name": "SessionStart"})


def _flag_paths() -> list[str]:
    found = _FLAGS_ARRAY.search(_SCRIPT.read_text(encoding="utf-8"))
    assert found is not None, "no FLAGS=( ... ) array in the hook"
    return found.group(1).split()


def test_watches_exactly_both_flags_of_both_roots() -> None:
    expected = {
        f"{root}/{flag}"
        for root in _ROOTS
        for flag in (BACKUP_STALE_FLAG, BACKUP_GROWTH_FLAG)
    }
    paths = _flag_paths()
    assert len(paths) == len(expected)
    assert set(paths) == expected


@pytest.fixture
def hook(tmp_path: Path) -> Path:
    """A copy of the hook that watches the same file names under ``tmp_path``."""
    source = _SCRIPT.read_text(encoding="utf-8")
    moved = "".join(f"  {tmp_path}{path}\n" for path in _flag_paths())
    copy = tmp_path / "hook.sh"
    copy.write_text(_FLAGS_ARRAY.sub(lambda _: f"FLAGS=(\n{moved})", source))
    copy.chmod(0o755)
    for root in _ROOTS:
        Path(f"{tmp_path}{root}").mkdir(parents=True, exist_ok=True)
    return copy


def _run(hook: Path, journal: str = "Starting x\nhealthy\n") -> str:
    """Run the hook with ``journal`` as the health unit's log."""
    (hook.parent / "journal").write_text(journal)
    commands = hook.parent / "bin"
    commands.mkdir(exist_ok=True)
    for name, body in (
        ("systemctl", "exit 0"),
        ("journalctl", f"cat {hook.parent}/journal"),
    ):
        command = commands / name
        command.write_text(f"#!/bin/sh\n{body}\n")
        command.chmod(0o755)
    result = subprocess.run(
        [str(hook)],
        input=_HOOK_INPUT,
        capture_output=True,
        text=True,
        timeout=30,
        env={**os.environ, "PATH": f"{commands}:{os.environ['PATH']}"},
        check=True,
    )
    return result.stdout


def test_a_growth_flag_is_reported(hook: Path) -> None:
    flag = Path(f"{hook.parent}/data/backup/{BACKUP_GROWTH_FLAG}")
    flag.write_text("ABNORMAL GROWTH\nFAIL growth_wal: 24h 80.0 GiB\n")
    output = json.loads(_run(hook))
    context = output["hookSpecificOutput"]["additionalContext"]
    assert str(flag) in context
    assert "growth_wal: 24h 80.0 GiB" in context
    assert output["hookSpecificOutput"]["hookEventName"] == "SessionStart"


def test_no_flags_no_output(hook: Path) -> None:
    assert _run(hook) == ""


_ROW = "OK   minute data   newest bar\nlimit 10 d\n"
_BAD_ROWS = (
    "FAIL extended-hours prices   worst of the last 5\nsessions, 2026-12-29: 0.71%\n"
    "FAIL backup /data/backup     GROWTH-ANOMALY since\n2026-12-30\n"
    "FAIL splits   3 listed symbols never checked\n"
)
_END = "UNHEALTHY: 3 of 31 checks failing\nmt-health.service: Failed with result\n"


def _context(output: str) -> str:
    return json.loads(output)["hookSpecificOutput"]["additionalContext"]


def test_failing_checks_are_reported_without_the_backup_rows(hook: Path) -> None:
    context = _context(_run(hook, f"Starting x\n{_ROW}{_BAD_ROWS}{_ROW}{_END}"))
    assert "DATA HEALTH FAILING" in context
    assert "BACKUP HEALTH FAILING" not in context
    assert context.splitlines()[1:] == [
        "FAIL extended-hours prices   worst of the last 5 sessions, 2026-12-29: 0.71%",
        "FAIL splits   3 listed symbols never checked",
    ]


@pytest.mark.parametrize("newer", ["", f"Starting x\n{_BAD_ROWS}"])
def test_only_the_last_finished_run_counts(hook: Path, newer: str) -> None:
    older = f"Starting x\n{_BAD_ROWS}{_END}"
    assert _run(hook, f"{older}Starting x\n{_ROW}healthy\n{newer}") == ""


def test_a_health_check_that_stopped_running_is_reported(hook: Path) -> None:
    assert "no health check has finished" in _context(_run(hook, ""))
