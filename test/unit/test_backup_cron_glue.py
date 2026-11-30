"""Tests for the nightly metadata glue (no database)."""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pytest
from backup_support.stubs import StubBin

_REPO_ROOT = Path(__file__).parents[2]
_SCRIPTS = _REPO_ROOT / "scripts"


def _run(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(_SCRIPTS / script), *args], capture_output=True, text=True, timeout=60
    )


def test_nightly_glue_refuses_missing_arguments() -> None:
    result = _run("cron_nightly_metadata.sh")
    assert result.returncode != 0
    assert "--env-file" in result.stderr


_PASSWORD = "s3cr3t-pw"
_MAIN_URL = f"postgresql://main_role:{_PASSWORD}@mainhost/main_db"
_TICK_URL = f"postgresql://tick_role:{_PASSWORD}@tickhost/tick_db"


@dataclass(frozen=True)
class _MetadataHost:
    stubs: StubBin
    env: Path
    dest: Path


@pytest.fixture
def metadata_host(tmp_path: Path) -> _MetadataHost:
    """psql/pg_dump/rclone recording stubs; two URLs in the env file."""
    stubs = StubBin(tmp_path)
    stubs.add("psql", "echo some_table")
    stubs.add(
        "pg_dump",
        'while [ $# -gt 0 ]; do if [ "$1" = -f ]; then : > "$2"; fi; shift; done',
    )
    stubs.add("rclone")
    env = tmp_path / "env"
    env.write_text(
        f'MT_TIMESCALE_MAINTENANCE_URL="{_MAIN_URL}"\n'
        f'MT_TICK_MAINTENANCE_URL="{_TICK_URL}"\n'
        'MT_BACKUP_S3_BUCKET="bucket-x"\n'
    )
    return _MetadataHost(stubs, env, tmp_path / "meta")


def _metadata(h: _MetadataHost, *extra: str) -> subprocess.CompletedProcess[str]:
    args = ["--env-file", str(h.env), "--dest", str(h.dest)]
    args += ["--url-key", "MT_TIMESCALE_MAINTENANCE_URL", "--remote", "b2:bucket-x"]
    args += extra  # last, so a test's own values win
    env = dict(os.environ, PATH=h.stubs.path(os.environ["PATH"]))
    return subprocess.run(
        [str(_SCRIPTS / "cron_nightly_metadata.sh"), *args],
        capture_output=True,
        text=True,
        timeout=60,
        env=env,
    )


def _assert_connected_without_argv(h: _MetadataHost, host: str, db: str) -> None:
    """psql and pg_dump reach ``db`` through PG* variables, never through argv."""
    for tool in ("psql", "pg_dump"):
        (call,) = h.stubs.calls(tool)
        assert not any(_PASSWORD in a or "postgresql://" in a for a in call.argv)
        assert call.pg_env["PGHOST"] == host
        assert call.pg_env["PGDATABASE"] == db
        assert call.pg_env["PGPASSWORD"] == _PASSWORD


def _assert_pushed_to(h: _MetadataHost, remote: str) -> None:
    rclone = h.stubs.calls("rclone")
    assert rclone and all(remote in c.argv for c in rclone)


class TestNightlyMetadataArguments:
    def test_production_arguments(self, metadata_host: _MetadataHost) -> None:
        result = _metadata(metadata_host)
        assert result.returncode == 0, result.stderr
        _assert_connected_without_argv(metadata_host, "mainhost", "main_db")
        _assert_pushed_to(metadata_host, "b2:bucket-x/metadata")

    def test_url_key_and_remote_pick_the_tick_cluster(
        self, metadata_host: _MetadataHost
    ) -> None:
        result = _metadata(
            metadata_host,
            "--url-key", "MT_TICK_MAINTENANCE_URL",
            "--remote", "b2:x/17-tick",
        )  # fmt: skip
        assert result.returncode == 0, result.stderr
        _assert_connected_without_argv(metadata_host, "tickhost", "tick_db")
        _assert_pushed_to(metadata_host, "b2:x/17-tick/metadata")

    @pytest.mark.parametrize("missing", ["--url-key", "--remote"])
    def test_missing_required_argument_exits_2(
        self, metadata_host: _MetadataHost, missing: str
    ) -> None:
        """Task 8.3: no pre-227 fallback to production's key or bucket."""
        h = metadata_host
        args = {
            "--env-file": str(h.env),
            "--dest": str(h.dest),
            "--url-key": "MT_TIMESCALE_MAINTENANCE_URL",
            "--remote": "b2:x",
        }
        argv = [a for k, v in args.items() if k != missing for a in (k, v)]
        result = subprocess.run(
            [str(_SCRIPTS / "cron_nightly_metadata.sh"), *argv],
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert result.returncode == 2
        assert f"{missing} is required" in result.stderr
        assert "usage:" in result.stderr
        assert h.stubs.calls() == []

    @pytest.mark.parametrize("key", ["mt_lower", "TIMESCALE_URL", "MT_A;rm"])
    def test_bad_key_exits_2(self, metadata_host: _MetadataHost, key: str) -> None:
        result = _metadata(metadata_host, "--url-key", key)
        assert result.returncode == 2
        assert "--url-key" in result.stderr
        assert metadata_host.stubs.calls() == []

    def test_missing_key_is_named(self, metadata_host: _MetadataHost) -> None:
        result = _metadata(metadata_host, "--url-key", "MT_NOT_THERE_URL")
        assert result.returncode == 1
        assert "MT_NOT_THERE_URL not in" in result.stderr
        assert metadata_host.stubs.calls() == []
