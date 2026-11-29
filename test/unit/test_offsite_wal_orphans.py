"""Tests for offsite_wal_orphans.sh (issue #84), with a stub rclone.

The load-bearing case: the count is the whole offsite debt, so a week whose
mirror sync never finished is caught up by the next one, and an offsite file
newer than the oldest local segment (one the local archive lost) refuses.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

_SCRIPT = Path(__file__).parents[2] / "scripts" / "offsite_wal_orphans.sh"
_OLD = "000000010000186400000001.zst"
_KEPT = "000000010000186500000004.zst"
_NEWER = "000000010000186500000005.zst"


def _run(tmp_path: Path, local: list[str], offsite: list[str]):
    wal = tmp_path / "wal"
    wal.mkdir()
    for name in local:
        (wal / name).write_text("x")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    stub = bin_dir / "rclone"
    stub.write_text("#!/usr/bin/env bash\nprintf '%s\\n' " + " ".join(offsite) + "\n")
    stub.chmod(0o755)
    env = {"PATH": f"{bin_dir}:{os.environ['PATH']}"}
    return subprocess.run(
        [str(_SCRIPT), "--wal-dir", str(wal), "--remote", "b2:x/wal"],
        capture_output=True,
        text=True,
        timeout=30,
        env=env,
    )


def test_counts_every_offsite_file_older_than_local(tmp_path: Path) -> None:
    old = [f"0000000100001860000000{i:02X}.zst" for i in range(60)]
    result = _run(tmp_path, [_KEPT, _NEWER], [*old, _OLD, _KEPT, _NEWER])
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "ORPHANS 61"


def test_old_labels_count_too(tmp_path: Path) -> None:
    label = "000000010000127200000074.00000028.backup.zst"
    result = _run(tmp_path, [_KEPT], [label, _KEPT])
    assert result.stdout.strip() == "ORPHANS 1"


def test_nothing_to_delete_is_zero(tmp_path: Path) -> None:
    result = _run(tmp_path, [_KEPT, _NEWER], [_KEPT, _NEWER])
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "ORPHANS 0"


def test_refuses_offsite_file_the_local_archive_lost(tmp_path: Path) -> None:
    result = _run(tmp_path, [_KEPT], [_KEPT, _NEWER])
    assert result.returncode == 1
    assert _NEWER in result.stderr


def test_refuses_an_empty_local_archive(tmp_path: Path) -> None:
    result = _run(tmp_path, [], [_KEPT])
    assert result.returncode == 1
    assert "no WAL segment" in result.stderr
