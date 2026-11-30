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
import subprocess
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
        self.env_file.write_text(f'MT_BACKUP_S3_BUCKET="{_BUCKET}"\n')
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
  lsf) if [ "$2" = --files-only ]; then cat {s}/marker; fi ;;
esac""",
        )
        add(
            "psql",
            f"""cluster="${{PGCLUSTER-}}"
case "$*" in
  *"SHOW archive_mode"*) cat {s}/mode-"${{cluster/\\//-}}" ;;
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
        touched = [c.argv[1] for c in host.calls("rclone", "touch")]
        assert touched == [f"{check[1]}/{_MARKER}" for check in checks]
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
