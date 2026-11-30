"""``deploy/lib/pg_env.sh``: a database URL reaches libpq through PG* variables."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

LIB = Path(__file__).resolve().parents[2] / "deploy" / "lib" / "pg_env.sh"
PG_VARS = ("PGHOST", "PGPORT", "PGUSER", "PGPASSWORD", "PGDATABASE", "PGSSLMODE")

#: Every PG variable starts out set, as a caller's environment might have it.
_INHERITED = {name: "inherited" for name in PG_VARS}

_SCRIPT = 'set -euo pipefail; . "$1"; pg_env_export "$2"; env -0'


def _export(url: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", "-c", _SCRIPT, "bash", str(LIB), url],
        capture_output=True,
        text=True,
        env={"PATH": "/usr/bin:/bin", **_INHERITED},
        timeout=10,
    )


def _pg(url: str) -> dict[str, str]:
    result = _export(url)
    assert result.returncode == 0, result.stderr
    pairs = (entry.partition("=") for entry in result.stdout.split("\0") if entry)
    return {name: value for name, _, value in pairs if name in PG_VARS}


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        # The shape of MT_TIMESCALE_MAINTENANCE_URL (values replaced).
        (
            "postgresql://trading_migrate:0a1b2c@127.0.0.1:5432/trading",
            {
                "PGHOST": "127.0.0.1",
                "PGPORT": "5432",
                "PGUSER": "trading_migrate",
                "PGPASSWORD": "0a1b2c",
                "PGDATABASE": "trading",
            },
        ),
        # The shape of MT_TICK_MAINTENANCE_URL (values replaced).
        (
            "postgresql://tick_migrate:0a1b2c@dbhost:5433/trading_tick",
            {
                "PGHOST": "dbhost",
                "PGPORT": "5433",
                "PGUSER": "tick_migrate",
                "PGPASSWORD": "0a1b2c",
                "PGDATABASE": "trading_tick",
            },
        ),
        (
            "postgres://us%40er:p%40ss%3Aw%24rd@dbhost/db",
            {
                "PGHOST": "dbhost",
                "PGUSER": "us@er",
                "PGPASSWORD": "p@ss:w$rd",
                "PGDATABASE": "db",
            },
        ),
        (
            "postgresql://someone@[::1]/db",
            {"PGHOST": "::1", "PGUSER": "someone", "PGDATABASE": "db"},
        ),
        (
            "postgresql://u:p@dbhost:5432/db?sslmode=require",
            {
                "PGHOST": "dbhost",
                "PGPORT": "5432",
                "PGUSER": "u",
                "PGPASSWORD": "p",
                "PGDATABASE": "db",
                "PGSSLMODE": "require",
            },
        ),
    ],
)
def test_url_parts_become_pg_variables(url: str, expected: dict[str, str]) -> None:
    # Equality also proves that an absent part drops the inherited value.
    assert _pg(url) == expected


@pytest.mark.parametrize(
    "url",
    [
        "mysql://u:sekretpw@dbhost/db",
        "postgresql://u:sekretpw@dbhost/db?connect_timeout=5",
        "postgresql://u:sekretpw@dbhost",
        "postgresql://dbhost/sekretpw",
        "postgresql://u:sekretpw@dbhost:port/db",
        "postgresql://u:sekretpw%zz@dbhost/db",
        "postgresql://u:sekretpw/x@dbhost/db",
        "",
    ],
)
def test_an_unusable_url_is_refused_without_echoing_it(url: str) -> None:
    result = _export(url)
    assert result.returncode != 0
    assert result.stdout == ""
    assert "database URL not usable" in result.stderr
    assert "sekretpw" not in result.stderr
    assert "dbhost" not in result.stderr
