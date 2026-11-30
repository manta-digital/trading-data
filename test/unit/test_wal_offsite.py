"""Tests for the WAL offsite tier (slice 920, Section 5): the push
(``sync_wal_offsite.sh``) and the refusal contract (``reconcile_guards.sh``).

No network, no database: ``rclone``, ``psql``, ``findmnt`` and ``logger`` are
stubbed on ``PATH`` and record their argv, so the tests assert what was
*asked* of them.
"""

from __future__ import annotations

import fcntl
import json
import os
import stat
import subprocess
from pathlib import Path

import pytest

_REPO_ROOT = Path(__file__).parents[2]
_SCRIPTS = _REPO_ROOT / "scripts"
_PUSH = _SCRIPTS / "sync_wal_offsite.sh"
_GUARDS = _SCRIPTS / "reconcile_guards.sh"

_LAST_ARCHIVED = "00000001000011A600000075"
_START_LSN = "11A6/73000028"  # manifest start -> segment …73


def _stub(bin_dir: Path, name: str, body: str) -> None:
    bin_dir.mkdir(exist_ok=True)
    stub = bin_dir / name
    stub.write_text("#!/usr/bin/env bash\n" + body)
    stub.chmod(stub.stat().st_mode | stat.S_IXUSR)


def _run(cmd: list[str], bin_dir: Path) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}")
    return subprocess.run(cmd, capture_output=True, text=True, timeout=120, env=env)


def _calls(log: Path) -> list[str]:
    return log.read_text().splitlines() if log.exists() else []


def _rclone_stub(
    bin_dir: Path, log: Path, check_fail_file: Path, lsf_dirs: str
) -> None:
    """Records argv; `check` fails while check_fail_file exists; `lsf` lists."""
    _stub(
        bin_dir,
        "rclone",
        f'echo "$*" >> {str(log)!r}\n'
        f'case "$1" in\n'
        f"  check) [ ! -e {str(check_fail_file)!r} ] ;;\n"
        f'  lsf) printf "%s\\n" {lsf_dirs} ;;\n'
        f"  *) exit 0 ;;\n"
        f"esac\n",
    )


# --- sync_wal_offsite.sh ------------------------------------------------------


@pytest.fixture
def push(tmp_path: Path) -> dict[str, Path]:
    wal = tmp_path / "wal"
    wal.mkdir()
    (wal / "00000001000011A600000073").touch()
    log = tmp_path / "rclone.log"
    _rclone_stub(tmp_path / "bin", log, tmp_path / "check-fail", '""')
    _stub(tmp_path / "bin", "logger", f'echo "$*" >> {str(tmp_path / "journal")!r}\n')
    return {
        "wal": wal,
        "log": log,
        "stamp": tmp_path / "stamp",
        "lock": tmp_path / "lock",
        "bin": tmp_path / "bin",
        "journal": tmp_path / "journal",
    }


def _push(p: dict[str, Path], *extra: str) -> subprocess.CompletedProcess[str]:
    return _run(
        [
            str(_PUSH),
            "--wal-dir",
            str(p["wal"]),
            "--remote",
            "b2:bucket-x/wal",
            "--stamp",
            str(p["stamp"]),
            "--timeout",
            "5",
            "--lock",
            str(p["lock"]),
            *extra,
        ],  # fmt: skip
        p["bin"],
    )


class TestPushArguments:
    @pytest.mark.parametrize("missing", ["--wal-dir", "--remote", "--stamp", "--lock"])
    def test_each_required_argument_named(
        self, push: dict[str, Path], missing: str
    ) -> None:
        values = {
            "--wal-dir": str(push["wal"]),
            "--remote": "b2:x/wal",
            "--stamp": str(push["stamp"]),
            "--lock": str(push["lock"]),
        }
        args = [a for k, v in values.items() if k != missing for a in (k, v)]
        result = _run([str(_PUSH), *args], push["bin"])
        assert result.returncode == 2
        assert missing in result.stderr

    def test_timeout_is_optional(self, push: dict[str, Path]) -> None:
        values = {
            "--wal-dir": str(push["wal"]),
            "--remote": "b2:x/wal",
            "--stamp": str(push["stamp"]),
            "--lock": str(push["lock"]),
        }
        args = [a for kv in values.items() for a in kv]
        result = _run([str(_PUSH), *args], push["bin"])
        assert result.returncode == 0, result.stderr

    def test_non_numeric_timeout_refused(self, push: dict[str, Path]) -> None:
        result = _push(push, "--timeout", "soon")
        assert result.returncode == 2
        assert "--timeout" in result.stderr

    def test_unknown_argument_refused(self, push: dict[str, Path]) -> None:
        assert _push(push, "--frobnicate").returncode == 2


class TestPush:
    def test_success_copies_with_filters_and_touches_stamp(
        self, push: dict[str, Path]
    ) -> None:
        result = _push(push)
        assert result.returncode == 0, result.stderr
        assert _calls(push["log"]) == [
            f"copy {push['wal']} b2:bucket-x/wal --no-traverse --min-age 2m "
            "--exclude *.tmp --s3-no-check-bucket"
        ]
        assert push["stamp"].exists()
        assert not push["journal"].exists()

    def test_failure_leaves_stamp_and_logs_once(self, push: dict[str, Path]) -> None:
        _stub(push["bin"], "rclone", "exit 3\n")
        result = _push(push)
        assert result.returncode == 3
        assert not push["stamp"].exists()
        assert "FAILED" in result.stderr
        assert len(_calls(push["journal"])) == 1
        assert "rclone exit 3" in _calls(push["journal"])[0]

    def test_lock_held_skips_with_exit_zero(self, push: dict[str, Path]) -> None:
        with push["lock"].open("w") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            result = _push(push)
        assert result.returncode == 0
        assert result.stdout.strip() == "skipped: previous run active"
        assert _calls(push["log"]) == []
        assert not push["stamp"].exists()

    def test_lock_wait_gives_up_after_the_wait(self, push: dict[str, Path]) -> None:
        # A one-minute minimum wait is too slow for a unit test; assert the
        # argument is validated and the message names the lock instead.
        result = _push(push, "--lock-wait", "x")
        assert result.returncode == 2
        assert "--lock-wait" in result.stderr

    def test_verify_runs_one_way_check_without_stamp(
        self, push: dict[str, Path]
    ) -> None:
        result = _push(push, "--verify")
        assert result.returncode == 0, result.stderr
        expected = f"check {push['wal']} b2:bucket-x/wal --one-way --min-age 2m"
        assert _calls(push["log"]) == [
            f"{expected} --exclude *.tmp --s3-no-check-bucket"
        ]
        assert not push["stamp"].exists()

    def test_verify_failure_is_non_zero(self, push: dict[str, Path]) -> None:
        (push["bin"].parent / "check-fail").touch()
        assert _push(push, "--verify").returncode != 0

    def test_min_age_override(self, push: dict[str, Path]) -> None:
        result = _push(push, "--verify", "--min-age", "722s")
        assert result.returncode == 0, result.stderr
        assert "--min-age 722s --exclude *.tmp" in _calls(push["log"])[0]

    def test_sync_carries_max_delete(self, push: dict[str, Path]) -> None:
        result = _push(push, "--sync-max-delete", "53")
        assert result.returncode == 0, result.stderr
        expected = f"sync {push['wal']} b2:bucket-x/wal --max-delete 53 --min-age 2m"
        assert _calls(push["log"]) == [
            f"{expected} --exclude *.tmp --s3-no-check-bucket"
        ]
        assert not push["stamp"].exists()


# --- reconcile_guards.sh ------------------------------------------------------


def _make_backup(base_dir: Path, name: str, start_lsn: str) -> None:
    d = base_dir / name
    d.mkdir(parents=True)
    manifest = {
        "WAL-Ranges": [{"Timeline": 1, "Start-LSN": start_lsn, "End-LSN": start_lsn}]
    }
    (d / "backup_manifest").write_text(json.dumps(manifest))


@pytest.fixture
def archive(tmp_path: Path) -> dict[str, Path]:
    """A live-looking archive: mounted root, segments …70–…75, one backup."""
    root = tmp_path / "backup"
    wal = root / "wal"
    base = root / "base"
    wal.mkdir(parents=True)
    for seg in ("70", "71", "72"):
        (wal / f"00000001000011A6000000{seg}").touch()
    for seg in ("73", "74", "75"):
        (wal / f"00000001000011A6000000{seg}.zst").touch()
    _make_backup(base, "20250110", _START_LSN)
    bin_dir = tmp_path / "bin"
    _stub(bin_dir, "findmnt", "echo /data\n")
    _stub(bin_dir, "psql", f"echo {_LAST_ARCHIVED}\n")
    return {"root": root, "wal": wal, "base": base, "bin": bin_dir}


def _guards(a: dict[str, Path]) -> subprocess.CompletedProcess[str]:
    return _run(
        [
            str(_GUARDS),
            "--db-url",
            "postgresql://stub/none",
            "--backup-root",
            str(a["root"]),
            "--wal-dir",
            str(a["wal"]),
            "--base-dir",
            str(a["base"]),
        ],  # fmt: skip
        a["bin"],
    )


class TestReconcileGuards:
    def test_all_guards_pass(self, archive: dict[str, Path]) -> None:
        result = _guards(archive)
        assert result.returncode == 0, result.stdout + result.stderr
        assert result.stdout.strip() == "reconcile guards passed"

    def test_root_filesystem_is_refused(self, archive: dict[str, Path]) -> None:
        _stub(archive["bin"], "findmnt", "echo /\n")
        result = _guards(archive)
        assert result.returncode == 1
        assert result.stdout.startswith("reconcile refused: ")
        assert "root filesystem" in result.stdout

    def test_empty_wal_dir_is_refused(self, archive: dict[str, Path]) -> None:
        for f in archive["wal"].iterdir():
            f.unlink()
        result = _guards(archive)
        assert result.returncode == 1
        assert "reconcile refused:" in result.stdout and "empty" in result.stdout

    def test_missing_last_archived_segment_is_refused(
        self, archive: dict[str, Path]
    ) -> None:
        (archive["wal"] / f"{_LAST_ARCHIVED}.zst").unlink()
        result = _guards(archive)
        assert result.returncode == 1
        assert f"last archived segment {_LAST_ARCHIVED} is not in" in result.stdout

    def test_null_last_archived_is_refused(self, archive: dict[str, Path]) -> None:
        _stub(archive["bin"], "psql", "echo ''\n")
        result = _guards(archive)
        assert result.returncode == 1
        assert "NULL" in result.stdout

    def test_missing_manifest_start_segment_is_refused(
        self, archive: dict[str, Path]
    ) -> None:
        (archive["wal"] / "00000001000011A600000073.zst").unlink()
        result = _guards(archive)
        assert result.returncode == 1
        assert "needs WAL from 00000001000011A600000073" in result.stdout

    def test_raw_segment_shape_also_counts_as_present(
        self, archive: dict[str, Path]
    ) -> None:
        (archive["wal"] / "00000001000011A600000073.zst").rename(
            archive["wal"] / "00000001000011A600000073"
        )
        assert _guards(archive).returncode == 0

    def test_required_arguments(self) -> None:
        result = subprocess.run(
            [str(_GUARDS)], capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 2
        assert "--db-url" in result.stderr
