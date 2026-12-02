"""``scripts/cutover_925_no_wal_archive.sh`` on a copy of the checkout.

The script runs from a temporary tree holding its libraries and a cluster table
whose backup roots are temporary directories, so nothing it removes is real.
Every tool that reaches the host (``id``, ``runuser``, ``systemctl``, ``rclone``,
``psql``, ``setup-backup.sh``, ...) is a recording stub on ``PATH``.
"""

from __future__ import annotations

import os
import shlex
import shutil
import signal
import subprocess
import time
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from backup_support.stubs import Call, StubBin

_REPO_ROOT = Path(__file__).parents[2]
_SCRIPT_NAME = "cutover_925_no_wal_archive.sh"
_CLUSTERS = ("17/main", "17/tick")
_BASE = "20261129"
_BUCKET = "bucket-x"
_MARKER = "OFFSITE-VERIFIED"
_TIMERS = ("mt-minute-pass.timer", "mt-kalshi-pass.timer")
_KEYS = {
    "17/main": "MT_TIMESCALE_MAINTENANCE_URL",
    "17/tick": "MT_TICK_MAINTENANCE_URL",
}
_ROLES = {"17/main": "trading_migrate", "17/tick": "tick_migrate"}
_OLD_PASSWORDS = {"17/main": "old-main-pw", "17/tick": "old-tick-pw"}
_URLS = {
    "17/main": "postgresql://trading_migrate:old-main-pw@10.0.0.1:5432/trading",
    "17/tick": "postgresql://tick_migrate:old-tick-pw@10.0.0.1:5433/trading_tick"
    "?sslmode=require",
}
_HELD = "wal-offsite.HELD-BY-925"
_LOCK = "wal-offsite.lock"
_RETIRED = ("RECONCILE-ARMED", "ARCHIVE-BROKEN", "wal-offsite.stamp")


def _replace(path: Path, old: str, new: str) -> None:
    text = path.read_text()
    assert text.count(old) == 1, (path, old)
    path.write_text(text.replace(old, new))


class Host:
    """The temporary checkout, its backup roots, and the stubbed host's state."""

    def __init__(self, tmp: Path) -> None:
        self.tmp = tmp
        self.state = tmp / "state"
        self.root = tmp / "data" / "backup"
        self.roots = (self.root, self.root / "17-tick")
        self.checkout = tmp / "checkout"
        self.env_file = tmp / "env"
        self.cron_file = tmp / "cron.d"
        self.log = self.root / "cutover-925.log"
        self.stubs = StubBin(tmp)
        self._copy_checkout()
        self.state.mkdir()
        for root in self.roots:
            (root / "base" / _BASE).mkdir(parents=True)
        self.env_file.write_text(
            "# checkout settings\n"
            f'MT_BACKUP_S3_BUCKET="{_BUCKET}"\n'
            f'{_KEYS["17/main"]}="{_URLS["17/main"]}"\n'
            "MT_OTHER=keep $this & that\n"
            f"{_KEYS['17/tick']}={_URLS['17/tick']}\n"
        )
        self._write_wal_chain()
        self._render_cron()
        self._write_health_job()
        self.set_modes("on", "on")
        self.put("timers", "".join(f"{t} loaded active waiting x\n" for t in _TIMERS))
        self.put("marker", "")
        self.put("setup-apply", "SUMMARY applied=0 not-ok=0 mode=apply\n")
        self.put("setup-check", "SUMMARY applied=0 not-ok=0 mode=check\n")
        self._add_stubs()

    def _copy_checkout(self) -> None:
        scripts = self.checkout / "scripts"
        scripts.mkdir(parents=True)
        shutil.copy2(_REPO_ROOT / "scripts" / _SCRIPT_NAME, scripts)
        deploy = self.checkout / "deploy"
        shutil.copytree(_REPO_ROOT / "deploy" / "lib", deploy / "lib")
        shutil.copytree(_REPO_ROOT / "deploy" / "cron.d", deploy / "cron.d")
        table = deploy / "backup-clusters.conf"
        shutil.copy2(_REPO_ROOT / "deploy" / "backup-clusters.conf", table)
        real, moved = "/data/backup", str(self.root)
        rows = [
            line if line.startswith("#") else line.replace(real, moved)
            for line in table.read_text().splitlines()
        ]
        table.write_text("\n".join(rows) + "\n")
        assert not [r for r in rows if not r.startswith("#") and f" {real}" in r]
        library = deploy / "lib" / "backup_clusters.sh"
        _replace(library, "BC_ROOT_PREFIX=/data/", f"BC_ROOT_PREFIX={self.tmp}/")
        _replace(
            library,
            "BC_CRON_FILE=/etc/cron.d/manta-trading-backup",
            f"BC_CRON_FILE={self.cron_file}",
        )

    def _write_wal_chain(self) -> None:
        for root in self.roots:
            (root / "wal").mkdir()
            (root / "wal" / "000000010000000000000001.zst").touch()
            for name in (*_RETIRED, _LOCK):
                (root / name).touch()

    def _render_cron(self) -> None:
        deploy = self.checkout / "deploy"
        subprocess.run(
            [
                str(deploy / "lib" / "render_cron.sh"),
                "--template", str(deploy / "cron.d" / "manta-trading-backup"),
                "--cluster-template",
                str(deploy / "cron.d" / "manta-trading-backup.cluster"),
                "--clusters", str(deploy / "backup-clusters.conf"),
                "--checkout", str(self.checkout),
                "--env-file", str(self.env_file),
                "--host-root", str(self.root),
                "--cron-user", "manta",
                "--pgdata", "17/main=/x/main", "--pgdata", "17/tick=/x/tick",
                "--remote-prefix", f"b2:{_BUCKET}",
                "--restic-prefix", "system",
                "--out", str(self.cron_file),
            ],
            check=True, capture_output=True, timeout=30,
        )  # fmt: skip

    def _write_health_job(self) -> None:
        """A stand-in health job: records its arguments and writes its log line,
        raising the stale flag as the real one does for a missing weekly stamp."""
        job = self.checkout / "scripts" / "backup_health_cron.sh"
        argv = shlex.quote(str(self.tmp / "health-argv"))
        job.write_text(
            "#!/usr/bin/env bash\n"
            f'echo "$*" >> {argv}\n'
            'while [ $# -gt 0 ]; do case "$1" in\n'
            '  --log) log="$2" ;; --stale-flag) stale="$2" ;; esac; shift; done\n'
            'echo "checked" >> "$log"\n'
            'echo "FAIL weekly_run_failed: not yet" > "$stale"\n'
            "exit 1\n"
        )
        job.chmod(0o755)

    def put(self, name: str, text: str) -> None:
        (self.state / name).write_text(text)

    def set_modes(self, main: str, tick: str) -> None:
        for cluster, mode in zip(_CLUSTERS, (main, tick), strict=True):
            self.put(f"mode-{cluster.replace('/', '-')}", f"{mode}\n")

    def _add_stubs(self) -> None:
        s = shlex.quote(str(self.state))
        add = self.stubs.add
        add("id", "echo 0")
        add("runuser", 'shift 3\nexec "$@"')
        add("sleep", "exec /bin/sleep 0.01")
        add("pgrep", f"[ -e {s}/push-running ]")
        add("pg_isready")
        add(
            "systemctl",
            f"""case "$1 $2" in
  "list-units --type=timer") cat {s}/timers ;;
  "list-units --type=service") cat {s}/pass 2>/dev/null || true ;;
  restart\\ postgresql@*) echo off > {s}/mode-"${{2#postgresql@}}" ;;
esac""",
        )
        add(
            "rclone",
            f"""case "$1" in
  check) exit "$(cat {s}/check-rc 2>/dev/null || echo 0)" ;;
  lsf) case "$2" in
      --files-only) cat {s}/marker ;;
      --dirs-only) printf 'base/\\nwal/\\n' ;;
    esac ;;
esac""",
        )
        add(
            "psql",
            f"""cluster="${{PGCLUSTER-}}"
case "$*" in
  *"SHOW archive_mode"*) cat {s}/mode-"${{cluster/\\//-}}" ;;
  *"SELECT 1"*) exit "$(cat {s}/connect-rc 2>/dev/null || echo 0)" ;;
  *" -d postgres") cat >> {s}/sql-"${{cluster/\\//-}}" ;;
esac""",
        )
        add(
            "setup-backup.sh",
            f"""case " $* " in
  *" --check "*) cat {s}/setup-check
    exit "$(cat {s}/check-exit 2>/dev/null || echo 0)" ;;
  *) cat {s}/setup-apply ;;
esac""",
        )

    def args(self, step: int) -> list[str]:
        return [
            str(self.checkout / "scripts" / _SCRIPT_NAME),
            "--checkout", str(self.checkout),
            "--env-file", str(self.env_file),
            "--backup-root", str(self.root),
            "--from", str(step),
        ]  # fmt: skip

    def run(self, step: int) -> subprocess.CompletedProcess[str]:
        env = dict(os.environ, PATH=self.stubs.path(os.environ["PATH"]))
        return subprocess.run(
            self.args(step), capture_output=True, text=True, timeout=120, env=env
        )

    def calls(self, tool: str, *prefix: str) -> list[Call]:
        found = self.stubs.calls(tool)
        return [c for c in found if c.argv[: len(prefix)] == prefix]

    def unit_calls(self) -> list[str]:
        """``systemctl`` actions in order, without the listings."""
        return [
            " ".join(c.argv)
            for c in self.stubs.calls("systemctl")
            if c.argv[0] != "list-units"
        ]


@pytest.fixture
def host(tmp_path: Path) -> Host:
    return Host(tmp_path)


def _assert_passed(result: subprocess.CompletedProcess[str], *steps: int) -> None:
    for step in steps:
        assert f"PASS step {step}\n" in result.stdout, result.stdout + result.stderr


class TestFrame:
    def test_refuses_when_not_root(self, host: Host) -> None:
        host.stubs.add("id", "echo 1000")
        result = host.run(1)
        assert result.returncode == 1
        assert "must run as root" in result.stderr
        assert host.stubs.calls("rclone") == []
        assert not host.log.exists()

    @pytest.mark.parametrize("bad", ["0", "9", "x"])
    def test_refuses_a_step_that_does_not_exist(self, host: Host, bad: str) -> None:
        env = dict(os.environ, PATH=host.stubs.path(os.environ["PATH"]))
        result = subprocess.run(
            [*host.args(1)[:-1], bad],
            capture_output=True,
            text=True,
            timeout=30,
            env=env,
        )
        assert result.returncode == 2
        assert "--from" in result.stderr

    def test_everything_printed_is_also_logged(self, host: Host) -> None:
        host.set_modes("off", "off")
        result = host.run(4)
        assert result.returncode == 0, result.stdout + result.stderr
        assert host.log.read_text() == result.stdout


class TestStepOne:
    def test_verifies_each_newest_base_then_marks_it(self, host: Host) -> None:
        (host.root / "base" / "20261115").mkdir()
        host.set_modes("off", "off")
        result = host.run(1)
        _assert_passed(result, 1)
        checks = [c.argv[1:3] for c in host.calls("rclone", "check")]
        assert checks == [
            (f"{host.root}/base/{_BASE}", f"b2:{_BUCKET}/base/{_BASE}"),
            (f"{host.roots[1]}/base/{_BASE}", f"b2:{_BUCKET}/17-tick/base/{_BASE}"),
        ]
        touched = [c.argv[1:] for c in host.calls("rclone", "touch")]
        # B2 refuses CreateBucket to a bucket-scoped key; touch must skip that check.
        assert touched == [
            (f"{check[1]}/{_MARKER}", "--s3-no-check-bucket") for check in checks
        ]
        assert {c.argv[1] for c in host.stubs.calls("runuser")} >= {"manta"}

    def test_a_marker_already_there_is_not_uploaded_again(self, host: Host) -> None:
        host.put("marker", f"base.tar.gz\n{_MARKER}\n")
        host.set_modes("off", "off")
        _assert_passed(host.run(1), 1)
        assert host.calls("rclone", "touch") == []

    def test_a_failed_check_stops_everything(self, host: Host) -> None:
        host.put("check-rc", "1")
        result = host.run(1)
        assert result.returncode == 1
        assert "FAILED step 1" in result.stdout
        for verb in ("touch", "purge", "delete", "deletefile"):
            assert host.calls("rclone", verb) == []
        assert host.stubs.calls("setup-backup.sh") == []
        assert (host.root / "base" / _BASE).is_dir()

    def test_no_local_base_is_a_failure(self, host: Host) -> None:
        shutil.rmtree(host.root / "base" / _BASE)
        result = host.run(1)
        assert result.returncode == 1
        assert "no base backup under" in result.stdout


def _real_shape(host: Host, tmp: Path) -> str:
    """``setup-backup.sh``'s apply output on archiving clusters: the real
    ``pg_settings.sh`` against a stubbed ``psql``, prefixed as ``run_lib`` does."""
    auto = "/x/postgresql.auto.conf"
    before = (
        f"archive_command|test ! -f /w/%f.zst && zstd %p -o '/w/%f'|{auto}|f\n"
        f"archive_mode|on|{auto}|f\nwal_compression|zstd|{auto}|f\n"
    )
    after = (
        f"archive_command||{auto}|f\n"
        f"archive_mode|on|{auto}|t\nwal_compression|zstd|{auto}|f\n"
    )
    tmp.mkdir()
    (tmp / "before").write_text(before)
    (tmp / "after").write_text(after)
    lines = []
    for cluster in _CLUSTERS:
        stubs = StubBin(tmp / cluster.replace("/", "-"))
        altered = shlex.quote(str(stubs.dir / "altered"))
        stubs.add(
            "psql",
            f"""case "$*" in
  *"ALTER SYSTEM"*) touch {altered} ;;
  *) if [ -e {altered} ]; then cat {tmp}/after; else cat {tmp}/before; fi ;;
esac""",
        )
        result = subprocess.run(
            [
                str(host.checkout / "deploy" / "lib" / "pg_settings.sh"),
                "--conf", str(tmp / "postgresql.conf"),
                "--set", "archive_mode=off",
                "--set", "archive_command=",
                "--set", "wal_compression=zstd",
            ],
            capture_output=True, text=True, timeout=30,
            env=dict(os.environ, PATH=stubs.path(os.environ["PATH"])),
        )  # fmt: skip
        for line in result.stdout.splitlines():
            for status in ("OK", "DRIFT", "MISSING", "APPLIED", "PENDING RESTART"):
                if line.startswith(f"{status} "):
                    line = f"{status} {cluster} {line[len(status) + 1 :]}"
                    break
            lines.append(line)
    lines.insert(0, "OK 17/main dir-base")
    lines.append("MISSING 17/tick lifecycle 17-tick/base/ (add in the B2 console: x)")
    lines += ["APPLIED cron.d", "OK cron.d", "SUMMARY applied=5 not-ok=4 mode=apply"]
    return "\n".join(lines) + "\n"


class TestStepTwo:
    def test_passes_on_the_real_shape(self, host: Host, tmp_path: Path) -> None:
        shape = _real_shape(host, tmp_path / "pg")
        for expected in (
            "DRIFT 17/main archive_mode 'off' 'on'",
            "DRIFT 17/tick archive_command '' 'test ! -f",
            "APPLIED 17/main archive_command",
            "PENDING RESTART 17/tick archive_mode",
        ):
            assert expected in shape
        host.put("setup-apply", shape)
        result = host.run(2)
        _assert_passed(result, 2, 3, 4)
        first = host.stubs.calls("setup-backup.sh")[0]
        assert first.argv == (
            "--checkout", str(host.checkout),
            "--env-file", str(host.env_file),
            "--backup-root", str(host.root),
        )  # fmt: skip

    @pytest.mark.parametrize(
        "extra",
        [
            "DRIFT 17/main wal_compression 'zstd' 'off'",
            "MISSING 17/tick dir-base /x",
            "PENDING RESTART 17/main wal_level",
            "DRIFT 17/main archive_mode source postgresql.auto.conf '/x'",
            "MISSING 17/main lifecycle-read denied",
            "DRIFT user-crontab still runs: cron_weekly_base.sh",
            "DRIFT 17/main archive_command '' 'still set after apply'",
        ],
    )
    def test_stops_on_any_other_complaint(
        self, host: Host, tmp_path: Path, extra: str
    ) -> None:
        shape = _real_shape(host, tmp_path / "pg")
        host.put("setup-apply", shape.replace("SUMMARY", f"{extra}\nSUMMARY"))
        result = host.run(2)
        assert result.returncode == 1, result.stdout
        assert f"not accepted: {extra}" in result.stdout
        assert host.unit_calls() == []

    def test_stops_when_setup_did_not_finish(self, host: Host) -> None:
        host.put("setup-apply", "ERROR: cluster table rejected\n")
        result = host.run(2)
        assert result.returncode == 1
        assert "did not finish" in result.stdout
        assert host.unit_calls() == []


class TestStepThree:
    def test_holds_the_timers_around_the_restarts(self, host: Host) -> None:
        result = host.run(3)
        _assert_passed(result, 3, 4)
        stops = [f"stop {t}" for t in _TIMERS]
        starts = [f"start {t}" for t in _TIMERS]
        assert host.unit_calls() == [
            *stops,
            "restart postgresql@17-main",
            "restart postgresql@17-tick",
            "try-restart mt-serve.service",
            *starts,
        ]
        assert len(host.stubs.calls("pg_isready")) == 2

    def test_a_cluster_already_off_is_not_restarted(self, host: Host) -> None:
        host.set_modes("off", "on")
        _assert_passed(host.run(3), 3)
        restarts = [c for c in host.unit_calls() if c.startswith("restart ")]
        assert restarts == ["restart postgresql@17-tick"]

    def test_only_the_timers_that_were_active_are_touched(self, host: Host) -> None:
        host.put("timers", f"{_TIMERS[1]} loaded active waiting x\n")
        _assert_passed(host.run(3), 3)
        timer_calls = [c for c in host.unit_calls() if c.endswith(".timer")]
        assert timer_calls == [f"stop {_TIMERS[1]}", f"start {_TIMERS[1]}"]

    def test_a_running_pass_blocks_the_restart_and_timers_come_back(
        self, host: Host
    ) -> None:
        host.put("pass", "mt-minute-pass.service loaded activating start x\n")
        result = host.run(3)
        assert result.returncode == 1
        assert "a pass is still running" in result.stdout
        assert "--from 3" in result.stdout
        assert host.unit_calls() == [
            *(f"stop {t}" for t in _TIMERS),
            *(f"start {t}" for t in _TIMERS),
        ]

    def test_timers_come_back_when_a_restart_fails(self, host: Host) -> None:
        host.stubs.add(
            "systemctl",
            f"""case "$1 $2" in
  "list-units --type=timer") cat {host.state}/timers ;;
  restart\\ postgresql@*) exit 1 ;;
esac""",
        )
        result = host.run(3)
        assert result.returncode == 1
        assert host.unit_calls()[-2:] == [f"start {t}" for t in _TIMERS]


class TestStepFour:
    def test_a_cluster_still_archiving_fails(self, host: Host) -> None:
        host.set_modes("off", "on")
        result = host.run(4)
        assert result.returncode == 1
        assert "17/tick archive_mode is 'on'" in result.stdout

    def test_a_check_that_exits_1_fails(self, host: Host) -> None:
        host.set_modes("off", "off")
        host.put("check-exit", "1")
        result = host.run(4)
        assert result.returncode == 1
        assert "setup-backup.sh --check exited 1" in result.stdout
        (call,) = host.stubs.calls("setup-backup.sh")
        assert call.argv[-1] == "--check"


def _env_lines(host: Host) -> list[str]:
    return host.env_file.read_text().splitlines()


def _url(host: Host, cluster: str) -> str:
    (line,) = [x for x in _env_lines(host) if x.startswith(f"{_KEYS[cluster]}=")]
    return line.partition("=")[2].strip('"')


def _password(url: str) -> str:
    return url.split("//")[1].split("@")[0].split(":")[1]


def _wal_chain_intact(host: Host) -> bool:
    files = [
        root / name for root in host.roots for name in (*_RETIRED, _LOCK)
    ]  # fmt: skip
    segments = [list((root / "wal").iterdir()) for root in host.roots]
    return all(f.exists() for f in files) and all(segments)


def _wait_for(condition: Callable[[], bool]) -> None:
    deadline = time.monotonic() + 10
    while not condition():
        assert time.monotonic() < deadline
        time.sleep(0.02)


@pytest.fixture
def processes() -> Iterator[list[subprocess.Popen[bytes]]]:
    started: list[subprocess.Popen[bytes]] = []
    yield started
    for process in started:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass  # already ended, which is what the test wanted
        process.wait(timeout=10)


def _hold_like_production(host: Host, processes: list[subprocess.Popen[bytes]]) -> int:
    """The interim lock exactly as it was taken: flock runs a shell that records
    its PID and becomes ``sleep``. Returns that PID."""
    held, lock = host.root / _HELD, host.root / _LOCK
    command = f"echo $$ > {held}; exec sleep infinity"
    processes.append(
        subprocess.Popen(
            ["flock", "-n", str(lock), "-c", command], start_new_session=True
        )
    )
    _wait_for(lambda: held.exists() and held.read_text().endswith("\n"))
    return int(held.read_text())


def _alive(pid: int) -> bool:
    status = Path(f"/proc/{pid}/status")
    return status.exists() and "State:\tZ" not in status.read_text()


class TestStepFive:
    def test_deletes_the_wal_chain_local_and_offsite(self, host: Host) -> None:
        host.set_modes("off", "off")
        result = host.run(5)
        _assert_passed(result, 5, 6, 7)
        for root in host.roots:
            assert (root / "wal").is_dir() and not list((root / "wal").iterdir())
            assert not any((root / n).exists() for n in (*_RETIRED, _LOCK))
            assert (root / "base" / _BASE).is_dir()
        assert [c.argv[1] for c in host.calls("rclone", "purge")] == [
            f"b2:{_BUCKET}/wal",
            f"b2:{_BUCKET}/17-tick/wal",
        ]

    def test_archiving_still_on_deletes_nothing(self, host: Host) -> None:
        result = host.run(5)
        assert result.returncode == 1
        assert "archive_mode is 'on'" in result.stdout
        assert _wal_chain_intact(host)
        assert host.calls("rclone", "purge") == []

    def test_a_dirty_setup_check_deletes_nothing(self, host: Host) -> None:
        host.set_modes("off", "off")
        host.put("check-exit", "1")
        assert host.run(5).returncode == 1
        assert _wal_chain_intact(host)

    def test_a_running_push_deletes_nothing(self, host: Host) -> None:
        host.set_modes("off", "off")
        host.put("push-running", "")
        result = host.run(5)
        assert result.returncode == 1
        assert "--from 5" in result.stdout
        assert _wal_chain_intact(host)
        assert host.calls("rclone", "purge") == []
        (call,) = host.stubs.calls("pgrep")
        assert call.argv == ("-f", "sync_wal_offsite.sh")

    def test_releases_the_interim_lock_before_removing_its_files(
        self, host: Host, processes: list[subprocess.Popen[bytes]]
    ) -> None:
        host.set_modes("off", "off")
        pid = _hold_like_production(host, processes)
        result = host.run(5)
        _assert_passed(result, 5)
        assert not _alive(pid)
        assert processes[0].wait(timeout=10) is not None
        out = result.stdout
        held = out.index(f"removed {host.root / _HELD}")
        assert out.index(f"process {pid} has exited") < held
        assert held < out.index(f"removed {host.root / _LOCK}")

    def test_a_pid_that_is_not_the_holder_is_not_killed(
        self, host: Host, processes: list[subprocess.Popen[bytes]]
    ) -> None:
        host.set_modes("off", "off")
        other = subprocess.Popen(["sleep", "60"], start_new_session=True)
        processes.append(other)
        (host.root / _HELD).write_text(f"{other.pid}\n")
        result = host.run(5)
        _assert_passed(result, 5)  # the lock is free: the file was stale
        assert other.poll() is None
        assert f"process {other.pid} is not the flock holding" in result.stdout

    def test_a_flock_on_another_file_is_not_killed_and_a_held_lock_stops(
        self, host: Host, processes: list[subprocess.Popen[bytes]]
    ) -> None:
        host.set_modes("off", "off")
        holder = _hold_like_production(host, processes)
        other = subprocess.Popen(
            ["flock", "-n", str(host.tmp / "elsewhere.lock"), "sleep", "60"],
            start_new_session=True,
        )
        processes.append(other)
        (host.root / _HELD).write_text(f"{other.pid}\n")
        result = host.run(5)
        assert result.returncode == 1
        assert "is still held; nothing deleted" in result.stdout
        assert other.poll() is None and _alive(holder)
        assert _wal_chain_intact(host)

    def test_a_pid_already_gone_is_skipped(self, host: Host) -> None:
        host.set_modes("off", "off")
        gone = subprocess.Popen(["true"])
        gone.wait(timeout=10)
        (host.root / _HELD).write_text(f"{gone.pid}\n")
        result = host.run(5)
        _assert_passed(result, 5)
        assert f"process {gone.pid} is already gone" in result.stdout
        assert not (host.root / _HELD).exists()


class TestStepSix:
    @pytest.fixture(autouse=True)
    def off(self, host: Host) -> None:
        host.set_modes("off", "off")

    @pytest.mark.parametrize("group_kind", ["own-group", "another-group"])
    def test_rotates_both_passwords_and_changes_nothing_else(
        self, host: Host, group_kind: str
    ) -> None:
        # The owner's own group is the manta:manta 0640 starting point; another
        # group proves the group is put back, not just defaulted.
        spare = [g for g in os.getgroups() if g != os.getgid()]
        if group_kind == "another-group" and not spare:
            pytest.skip("the test user belongs to one group only")
        group = spare[0] if group_kind == "another-group" else os.getgid()
        os.chown(host.env_file, -1, group)
        host.env_file.chmod(0o640)
        before = _env_lines(host)
        result = host.run(6)
        _assert_passed(result, 6)
        info = host.env_file.stat()
        assert (info.st_uid, info.st_gid) == (os.getuid(), group)
        assert info.st_mode & 0o777 == 0o640
        new = {c: _password(_url(host, c)) for c in _CLUSTERS}
        assert new["17/main"] != new["17/tick"]
        expected = before
        for cluster in _CLUSTERS:
            assert new[cluster] != _OLD_PASSWORDS[cluster]
            expected = [
                x.replace(_OLD_PASSWORDS[cluster], new[cluster]) for x in expected
            ]
        assert _env_lines(host) == expected
        for cluster, password in new.items():
            sql = (host.state / f"sql-{cluster.replace('/', '-')}").read_text()
            assert f"ALTER ROLE \"{_ROLES[cluster]}\" PASSWORD '{password}';" in sql
            assert sql.index("SET log_statement = 'none'") < sql.index("ALTER ROLE")
            assert password not in result.stdout + result.stderr
            assert password not in host.log.read_text()
        secrets = [*new.values(), *_OLD_PASSWORDS.values()]
        for call in host.stubs.calls():
            for argument in call.argv:
                assert not any(s in argument for s in secrets), call.tool

    def test_the_new_password_is_what_connects(self, host: Host) -> None:
        _assert_passed(host.run(6), 6)
        connects = [c for c in host.calls("psql") if "SELECT 1" in c.argv]
        assert [c.pg_env["PGPASSWORD"] for c in connects] == [
            _password(_url(host, cluster)) for cluster in _CLUSTERS
        ]

    def test_a_rerun_changes_nothing(self, host: Host) -> None:
        _assert_passed(host.run(6), 6)
        env, sql = host.env_file.read_text(), (host.state / "sql-17-main").read_text()
        result = host.run(6)
        _assert_passed(result, 6)
        assert result.stdout.count("password already rotated") == 2
        assert host.env_file.read_text() == env
        assert (host.state / "sql-17-main").read_text() == sql

    def test_a_failed_connection_leaves_no_stamp_and_a_rerun_rotates_again(
        self, host: Host
    ) -> None:
        host.put("connect-rc", "2")
        result = host.run(6)
        assert result.returncode == 1
        assert "does not connect after the change" in result.stdout
        assert not list(host.root.glob("cutover-925-rotated-*"))
        first = _password(_url(host, "17/main"))
        host.put("connect-rc", "0")
        _assert_passed(host.run(6), 6)
        assert _password(_url(host, "17/main")) != first
        assert sorted(p.name for p in host.root.glob("cutover-925-rotated-*")) == [
            "cutover-925-rotated-17-main.stamp",
            "cutover-925-rotated-17-tick.stamp",
        ]

    def test_a_failed_alter_role_leaves_the_env_file(self, host: Host) -> None:
        host.stubs.add(
            "psql",
            """case "$*" in
  *"SHOW archive_mode"*) echo off ;;
  *) cat >/dev/null; exit 3 ;;
esac""",
        )
        before = host.env_file.read_text()
        result = host.run(6)
        assert result.returncode == 1
        assert "ALTER ROLE trading_migrate on 17/main failed" in result.stdout
        assert host.env_file.read_text() == before


class TestStepSeven:
    @pytest.fixture(autouse=True)
    def off(self, host: Host) -> None:
        host.set_modes("off", "off")

    def test_runs_each_installed_health_line_as_the_cron_user(self, host: Host) -> None:
        result = host.run(7)
        _assert_passed(result, 7)  # a raised flag is a verdict, not a failure
        main, tick = (host.tmp / "health-argv").read_text().splitlines()
        assert f"--env-file {host.env_file} " in main
        assert f"--growth-file {host.root}/growth.tsv --sample-filesystems " in main
        assert main.endswith(f"--log {host.root}/backup-health.log")
        assert "--url-key MT_TICK_MAINTENANCE_URL " in tick
        assert "--sample-filesystems" not in tick
        assert [c.argv[1] for c in host.stubs.calls("runuser")] == ["manta"] * 2
        assert f"flag raised: {host.root}/BACKUP-STALE" in result.stdout
        assert "FAIL weekly_run_failed: not yet" in result.stdout
        assert f"no {host.root}/GROWTH-ANOMALY" in result.stdout
        assert "17/tick last health log line: checked" in result.stdout

    def test_a_cluster_with_no_health_line_fails(self, host: Host) -> None:
        lines = host.cron_file.read_text().splitlines()
        kept = [x for x in lines if "17-tick/growth.tsv" not in x]
        assert len(kept) == len(lines) - 1
        host.cron_file.write_text("\n".join(kept) + "\n")
        result = host.run(7)
        assert result.returncode == 1
        assert "has no health job for 17/tick" in result.stdout

    def test_a_job_that_cannot_run_fails(self, host: Host) -> None:
        (host.checkout / "scripts" / "backup_health_cron.sh").write_text(
            "#!/usr/bin/env bash\nexit 2\n"
        )
        result = host.run(7)
        assert result.returncode == 1
        assert "the health check of 17/main exited 2" in result.stdout


def test_the_whole_cutover_runs_from_the_first_step(
    host: Host, processes: list[subprocess.Popen[bytes]]
) -> None:
    pid = _hold_like_production(host, processes)
    result = host.run(1)
    _assert_passed(result, 1, 2, 3, 4, 5, 6, 7)
    assert result.returncode == 0
    assert not _alive(pid)
    assert result.stdout.rstrip().endswith("cutover 925 complete")
