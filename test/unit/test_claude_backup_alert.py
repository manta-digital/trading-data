"""``scripts/claude_backup_alert.sh``: the hook that raises a backup flag."""

from __future__ import annotations

import json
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


def _run(hook: Path) -> str:
    result = subprocess.run(
        [str(hook)],
        input=_HOOK_INPUT,
        capture_output=True,
        text=True,
        timeout=30,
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
