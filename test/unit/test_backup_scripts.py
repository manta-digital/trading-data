"""Refusal behavior of the slice-915 backup scripts (no database required).

Success criterion 8: the tools take their target from explicit arguments and
never from the environment. Each missing-argument case must fail loudly and
name the missing argument; a static check asserts the scripts contain no read
of the production URL variables so a later edge toward ambient configuration
is caught mechanically.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest
from backup_support.stubs import StubBin

_REPO_ROOT = Path(__file__).parents[2]
_SCRIPTS = {
    "backup_metadata": _REPO_ROOT / "scripts" / "backup_metadata.sh",
    "backup_prod": _REPO_ROOT / "scripts" / "backup_prod.sh",
    "check_archive_health": _REPO_ROOT / "scripts" / "check_archive_health.sh",
    "check_backup_health": _REPO_ROOT / "scripts" / "check_backup_health.sh",
}
# Scripts taking --env-file, --url-key and --dest (check_archive_health has no
# destination, so its refusal cases are separate below).
_DUMP_SCRIPTS = ("backup_metadata", "backup_prod")


def _run(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(script), *args], capture_output=True, text=True, timeout=30
    )


@pytest.mark.parametrize("script_key", _DUMP_SCRIPTS)
class TestArgumentRefusal:
    def test_no_arguments_refused(self, script_key: str) -> None:
        result = _run(_SCRIPTS[script_key])
        assert result.returncode != 0
        assert "--env-file is required" in result.stderr

    def test_dest_alone_refused(self, script_key: str) -> None:
        result = _run(_SCRIPTS[script_key], "--dest", "/nonexistent/dest")
        assert result.returncode != 0
        assert "--env-file is required" in result.stderr

    def test_url_source_alone_refused(self, script_key: str) -> None:
        result = _run(
            _SCRIPTS[script_key],
            "--env-file", "/nonexistent/env",
            "--url-key", "MT_SOME_URL",
        )  # fmt: skip
        assert result.returncode != 0
        assert "--dest is required" in result.stderr

    def test_unknown_argument_refused(self, script_key: str) -> None:
        result = _run(_SCRIPTS[script_key], "--frobnicate")
        assert result.returncode != 0
        assert "unknown argument" in result.stderr


_PASSWORD = "s3cr3t-pw"
_URL = f"postgresql://trading_migrate:{_PASSWORD}@dbhost:5432/trading"
_URL_KEY = "MT_TIMESCALE" + "_MAINTENANCE_URL"
_ARCHIVES = ("base.tar.gz", "pg_wal.tar.gz", "backup_manifest")

# Writes the three files a -Ft base backup holds into the -D directory.
_FAKE_BASEBACKUP = f"""while [ $# -gt 0 ]; do
  if [ "$1" = -D ]; then
    mkdir "$2"
    for f in {" ".join(_ARCHIVES)}; do : > "$2/$f"; done
  fi
  shift
done"""


class _BackupHost:
    """``backup_prod.sh`` with every tool that touches the cluster stubbed."""

    def __init__(self, root: Path) -> None:
        self.stubs = StubBin(root)
        self.stubs.add("psql", "echo 1000")
        self.stubs.add("pg_basebackup", _FAKE_BASEBACKUP)
        self.stubs.add("tar")
        self.stubs.add("df", "printf 'Avail\\n999999999999999\\n'")
        self.stubs.add("pg_verifybackup")
        self.env_file = root / "env"
        self.env_file.write_text(f'{_URL_KEY}="{_URL}"\n')
        self.dest = root / "base" / "20260101"
        self.dest.parent.mkdir()

    def make_dest(self) -> None:
        self.dest.mkdir()
        for name in _ARCHIVES:
            (self.dest / name).touch()

    def run(self, *extra: str) -> subprocess.CompletedProcess[str]:
        args = [
            "--env-file", str(self.env_file),
            "--url-key", _URL_KEY,
            "--dest", str(self.dest),
            *extra,
        ]  # fmt: skip
        env = dict(os.environ, PATH=self.stubs.path(os.environ["PATH"]))
        return subprocess.run(
            [str(_SCRIPTS["backup_prod"]), *args],
            capture_output=True,
            text=True,
            timeout=30,
            env=env,
        )

    def left_beside_dest(self) -> list[str]:
        return sorted(p.name for p in self.dest.parent.iterdir())


@pytest.fixture
def backup_host(tmp_path: Path) -> _BackupHost:
    return _BackupHost(tmp_path)


class TestBackupProdConnection:
    def test_url_reaches_libpq_through_variables_only(
        self, backup_host: _BackupHost
    ) -> None:
        result = backup_host.run()
        assert result.returncode == 0, result.stderr
        assert backup_host.left_beside_dest() == [backup_host.dest.name]
        for call in backup_host.stubs.calls():
            assert not any(_PASSWORD in a or "postgresql://" in a for a in call.argv)
        for tool in ("psql", "pg_basebackup"):
            (call,) = backup_host.stubs.calls(tool)
            assert call.pg_env["PGPASSWORD"] == _PASSWORD
            assert call.pg_env["PGHOST"] == "dbhost"

    def test_replication_host_replaces_pghost(self, backup_host: _BackupHost) -> None:
        result = backup_host.run("--replication-host", "127.0.0.1")
        assert result.returncode == 0, result.stderr
        for tool in ("psql", "pg_basebackup"):
            (call,) = backup_host.stubs.calls(tool)
            assert call.pg_env["PGHOST"] == "127.0.0.1"

    def test_missing_key_is_named(self, backup_host: _BackupHost) -> None:
        result = backup_host.run("--url-key", "MT_NOT_THERE_URL")
        assert result.returncode != 0
        assert "MT_NOT_THERE_URL not in" in result.stderr
        assert backup_host.stubs.calls("pg_basebackup") == []


class TestBackupProdVerification:
    def test_failed_new_backup_is_removed(self, backup_host: _BackupHost) -> None:
        backup_host.stubs.add("pg_verifybackup", "exit 1")
        result = backup_host.run()
        assert result.returncode != 0
        assert backup_host.left_beside_dest() == []

    def test_existing_dest_is_verified_without_a_new_backup(
        self, backup_host: _BackupHost
    ) -> None:
        backup_host.make_dest()
        result = backup_host.run()
        assert result.returncode == 0, result.stderr
        assert f"existing base verified: {backup_host.dest}" in result.stdout
        assert backup_host.stubs.calls("pg_basebackup") == []
        assert len(backup_host.stubs.calls("pg_verifybackup")) == 1
        assert backup_host.left_beside_dest() == [backup_host.dest.name]

    def test_existing_dest_that_fails_verification_stays(
        self, backup_host: _BackupHost
    ) -> None:
        backup_host.make_dest()
        backup_host.stubs.add("pg_verifybackup", "exit 1")
        result = backup_host.run()
        assert result.returncode != 0
        assert "existing base verified" not in result.stdout
        assert backup_host.stubs.calls("pg_basebackup") == []
        assert backup_host.left_beside_dest() == [backup_host.dest.name]
        assert sorted(p.name for p in backup_host.dest.iterdir()) == sorted(_ARCHIVES)


class TestArchiveHealthRefusal:
    def test_no_arguments_refused(self) -> None:
        result = _run(_SCRIPTS["check_archive_health"])
        assert result.returncode != 0
        assert "--db-url" in result.stderr

    def test_unknown_argument_refused(self) -> None:
        result = _run(_SCRIPTS["check_archive_health"], "--frobnicate")
        assert result.returncode != 0
        assert "unknown argument" in result.stderr


@pytest.mark.parametrize("script_key", sorted(_SCRIPTS))
def test_no_ambient_database_url(script_key: str) -> None:
    """The scripts must not name any MT_* URL variable at all.

    Stronger than the Python-tier ratchet (which matches env-read syntax): a
    shell script has too many read spellings (``$VAR``, ``${VAR}``,
    ``printenv``), so the absence of the variable *names* is the property that
    holds them all off.
    """
    text = _SCRIPTS[script_key].read_text(encoding="utf-8")
    for needle in (
        "MT_TIMESCALE" + "_DB_URL",
        "MT_TIMESCALE" + "_MAINTENANCE_URL",
        "MT_TIMESCALE" + "_TEST_URL",
    ):
        assert needle not in text, f"{script_key} references {needle}"


@pytest.mark.parametrize("script_key", sorted(_SCRIPTS))
def test_script_is_executable(script_key: str) -> None:
    script = _SCRIPTS[script_key]
    assert script.exists()
    assert script.stat().st_mode & 0o111, f"{script.name} is not executable"
