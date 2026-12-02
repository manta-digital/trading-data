"""``cron_weekly_backup.sh``: one verified base per cluster (slice 925).

``backup_prod.sh``, ``offsite_sync.sh``, ``rclone`` and ``logger`` are stubbed
on ``PATH``. The ``rclone`` stub acts on a local directory standing in for the
bucket, so a test asserts what is left in both places after a run.
"""

from __future__ import annotations

import fcntl
import os
import shlex
import subprocess
from datetime import date
from pathlib import Path

import pytest
from backup_support.stubs import Call, StubBin

_SCRIPT = Path(__file__).parents[2] / "scripts" / "cron_weekly_backup.sh"
_OLD = "20250101"
_MARKER = "OFFSITE-VERIFIED"
_STAMP = "weekly-ok.stamp"
_URL_KEY = "MT_TICK" + "_MAINTENANCE_URL"

# Takes the --dest directory if it does not exist, as the real script does, and
# records what the base directory held when it was called.
_BACKUP_PROD = """while [ $# -gt 0 ]; do [ "$1" = --dest ] && dest="$2"; shift; done
ls -1 "$(dirname "$dest")" > {seen}
mkdir -p "$dest"
echo new > "$dest/base.tar.gz\""""

_OFFSITE_SYNC = """while [ $# -gt 0 ]; do
  case "$1" in --source) source="$2" ;; --remote) remote="$2" ;; esac
  shift
done
mkdir -p "$remote"
cp "$source"/* "$remote"/"""

_RCLONE = """case "$1" in
  lsf) ls -1p "$3" ;;
  # B2 refuses CreateBucket to a bucket-scoped key; touch must skip that check.
  touch) [ "$3" = --s3-no-check-bucket ] || { echo "403 not entitled" >&2; exit 1; }
         : > "$2" ;;
  purge) rm -rf "$2" ;;
  *) echo "unexpected rclone $1" >&2; exit 9 ;;
esac"""


class _WeeklyHost:
    def __init__(self, root: Path) -> None:
        self.root = root / "backup"
        self.base = self.root / "base"
        self.remote = root / "bucket" / "base"
        self.seen = root / "base-seen-by-backup-prod"
        for parent in (self.base, self.remote):
            _make_base(parent / _OLD)
        (self.remote / _OLD / _MARKER).touch()
        self.stubs = StubBin(root)
        self.stubs.add(
            "backup_prod.sh", _BACKUP_PROD.format(seen=shlex.quote(str(self.seen)))
        )
        self.stubs.add("offsite_sync.sh", _OFFSITE_SYNC)
        self.stubs.add("rclone", _RCLONE)
        self.stubs.add("logger")

    def argv(self) -> list[str]:
        return [
            str(_SCRIPT),
            "--env-file", "/nonexistent/env",
            "--url-key", _URL_KEY,
            "--backup-root", str(self.root),
            "--base-dir", str(self.base),
            "--remote-base", str(self.remote),
        ]  # fmt: skip

    def run(self, *extra: str) -> subprocess.CompletedProcess[str]:
        env = dict(os.environ, PATH=self.stubs.path(os.environ["PATH"]))
        return subprocess.run(
            [*self.argv(), *extra],
            capture_output=True,
            text=True,
            timeout=60,
            env=env,
        )

    def new_name(self) -> str:
        """The date the run used, read from the ``--dest`` it passed."""
        (call,) = self.stubs.calls("backup_prod.sh")
        return Path(_value(call, "--dest")).name

    def steps(self) -> list[str]:
        """Every tool run, in order, ``logger`` left out."""
        return [
            f"rclone {c.argv[0]}" if c.tool == "rclone" else c.tool
            for c in self.stubs.calls()
            if c.tool != "logger"
        ]

    def journal(self) -> str:
        return "\n".join(" ".join(c.argv) for c in self.stubs.calls("logger"))

    def assert_old_base_kept(self) -> None:
        assert (self.base / _OLD / "base.tar.gz").exists()
        assert (self.remote / _OLD / "base.tar.gz").exists()
        assert not (self.root / _STAMP).exists()


def _make_base(path: Path) -> None:
    path.mkdir(parents=True)
    (path / "base.tar.gz").write_text("old")


def _value(call: Call, option: str) -> str:
    return call.argv[call.argv.index(option) + 1]


def _names(directory: Path) -> list[str]:
    return sorted(p.name for p in directory.iterdir())


@pytest.fixture
def host(tmp_path: Path) -> _WeeklyHost:
    return _WeeklyHost(tmp_path)


class TestHappyPath:
    def test_one_base_remains_in_each_place(self, host: _WeeklyHost) -> None:
        result = host.run()
        assert result.returncode == 0, result.stdout + result.stderr
        new = host.new_name()
        assert _names(host.base) == [new]
        assert _names(host.remote) == [new]
        assert (host.remote / new / _MARKER).read_text() == ""
        assert (host.root / _STAMP).exists()

    def test_marker_follows_the_check_and_deletion_comes_last(
        self, host: _WeeklyHost
    ) -> None:
        assert host.run().returncode == 0
        assert host.steps() == [
            "backup_prod.sh",
            "offsite_sync.sh",
            "rclone touch",
            "rclone lsf",
            "rclone purge",
        ]
        new = host.new_name()
        (sync,) = host.stubs.calls("offsite_sync.sh")
        assert _value(sync, "--source") == str(host.base / new)
        assert _value(sync, "--remote") == str(host.remote / new)

    def test_every_deletion_is_logged_by_name(self, host: _WeeklyHost) -> None:
        assert host.run().returncode == 0
        journal = host.journal()
        assert (
            f"-t manta-backup weekly backup: removed offsite base {host.remote / _OLD}"
            in journal
        )
        assert (
            f"-t manta-backup weekly backup: removed local base {host.base / _OLD}"
            in journal
        )

    def test_names_that_are_not_dates_are_never_deleted(
        self, host: _WeeklyHost
    ) -> None:
        for parent in (host.base, host.remote):
            _make_base(parent / "foo")
            _make_base(parent / "2025010")
        assert host.run().returncode == 0
        new = host.new_name()
        assert _names(host.base) == ["2025010", new, "foo"]
        assert _names(host.remote) == ["2025010", new, "foo"]
        purged = [c.argv[1] for c in host.stubs.calls("rclone") if c.argv[0] == "purge"]
        assert purged == [str(host.remote / _OLD)]

    def test_url_arguments_pass_through_to_backup_prod(self, host: _WeeklyHost) -> None:
        assert host.run("--replication-host", "127.0.0.1").returncode == 0
        (call,) = host.stubs.calls("backup_prod.sh")
        assert _value(call, "--env-file") == "/nonexistent/env"
        assert _value(call, "--url-key") == _URL_KEY
        assert _value(call, "--replication-host") == "127.0.0.1"

    def test_no_replication_host_unless_given(self, host: _WeeklyHost) -> None:
        assert host.run().returncode == 0
        (call,) = host.stubs.calls("backup_prod.sh")
        assert "--replication-host" not in call.argv


class TestFailureKeepsThePreviousBase:
    @pytest.mark.parametrize("code", [1, 143])
    def test_killed_mid_upload(self, host: _WeeklyHost, code: int) -> None:
        host.stubs.add("offsite_sync.sh", f"exit {code}")
        result = host.run()
        assert result.returncode != 0
        assert host.stubs.calls("rclone") == []
        host.assert_old_base_kept()
        assert f"offsite_sync.sh exit {code}" in host.journal()

    @pytest.mark.parametrize("verb", ["touch", "lsf", "purge"])
    def test_failed_rclone_step_stops_before_local_removal(
        self, host: _WeeklyHost, verb: str
    ) -> None:
        host.stubs.add("rclone", f'[ "$1" != {verb} ] || exit 1\n{_RCLONE}')
        result = host.run()
        assert result.returncode != 0
        assert host.stubs.calls("rclone")[-1].argv[0] == verb
        host.assert_old_base_kept()
        assert "weekly backup:" in host.journal()


class TestSameDayRerun:
    def test_existing_base_goes_on_to_the_offsite_copy(self, host: _WeeklyHost) -> None:
        today = date.today().strftime("%Y%m%d")
        _make_base(host.base / today)
        result = host.run()
        assert result.returncode == 0, result.stdout + result.stderr
        assert host.steps()[:2] == ["backup_prod.sh", "offsite_sync.sh"]
        assert _names(host.remote) == [host.new_name()]

    def test_failed_verification_deletes_nothing(self, host: _WeeklyHost) -> None:
        today = date.today().strftime("%Y%m%d")
        _make_base(host.base / today)
        host.stubs.add("backup_prod.sh", "exit 1")
        result = host.run()
        assert result.returncode != 0
        assert host.steps() == ["backup_prod.sh"]
        assert (host.base / today).is_dir()
        host.assert_old_base_kept()
        assert "base backup failed" in host.journal()


class TestLockAndLeftovers:
    def test_leftovers_are_removed_before_the_backup(self, host: _WeeklyHost) -> None:
        today = date.today().strftime("%Y%m%d")
        leftovers = [f"{_OLD}.inprogress", f"{today}.inprogress", f"{_OLD}.verify"]
        for name in leftovers:
            _make_base(host.base / name)
        _make_base(host.base / "foo.inprogress")
        result = host.run()
        assert result.returncode == 0, result.stdout + result.stderr
        assert sorted(host.seen.read_text().split()) == [_OLD, "foo.inprogress"]
        for name in leftovers:
            assert f"removed leftover {host.base / name}" in host.journal()

    def test_held_lock_removes_nothing(self, host: _WeeklyHost) -> None:
        _make_base(host.base / f"{_OLD}.inprogress")
        with (host.root / "weekly.lock").open("w") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            result = host.run()
        assert result.returncode != 0
        assert "held by another run" in result.stderr
        assert "held by another run" in host.journal()
        assert host.steps() == []
        assert (host.base / f"{_OLD}.inprogress").is_dir()
        host.assert_old_base_kept()

    def test_missing_backup_root_is_refused(self, host: _WeeklyHost) -> None:
        result = host.run("--backup-root", str(host.root / "absent"))
        assert result.returncode != 0
        assert "cannot open" in result.stderr
        assert host.steps() == []


class TestArguments:
    @pytest.mark.parametrize(
        "missing",
        ["--env-file", "--url-key", "--backup-root", "--base-dir", "--remote-base"],
    )
    def test_each_required_argument_is_named(
        self, host: _WeeklyHost, missing: str
    ) -> None:
        argv = host.argv()
        at = argv.index(missing)
        result = subprocess.run(
            argv[:at] + argv[at + 2 :], capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 2
        assert f"{missing} is required" in result.stderr

    @pytest.mark.parametrize("key", ["mt_lower", "TIMESCALE_URL", "MT_A;rm"])
    def test_bad_key_exits_2(self, host: _WeeklyHost, key: str) -> None:
        result = host.run("--url-key", key)
        assert result.returncode == 2
        assert "--url-key" in result.stderr
        assert host.steps() == []

    @pytest.mark.parametrize("removed", ["--wal-dir", "--keep-days", "--armed"])
    def test_wal_arguments_are_gone(self, host: _WeeklyHost, removed: str) -> None:
        result = host.run(removed, "x")
        assert result.returncode == 2
        assert f"unknown argument: {removed}" in result.stderr
