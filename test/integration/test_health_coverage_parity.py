"""Integration tests: the coverage parity rows in ``mt data health`` (slice 175).

``gather`` runs on a connection opened exactly as ``data_health`` opens it
(``psycopg.connect(url)``, tuple rows, not autocommit), against a throwaway
database created by ``ephemeral_db``.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import patch

import psycopg
import pytest
from coverage_fixtures import (
    apply_minute_migrations,
    refresh_coverage,
    run_caggs_cli,
    seed_coverage_history,
    strand_one_window,
)

from manta_trading.cli.commands import health_coverage
from manta_trading.cli.commands.health import HealthCheck, gather
from manta_trading.cli.commands.health_coverage import COVERAGE_PARITY_CHECKS
from manta_trading.config import Settings
from manta_trading.market.maintenance.coverage_rebuild import CoverageFamily


@pytest.fixture
def refreshed_db(ephemeral_db: str) -> str:
    from kalshi_support.schema import apply_kalshi_track

    apply_minute_migrations(ephemeral_db)
    apply_kalshi_track(ephemeral_db)  # mt data health reads the kalshi schema
    seed_coverage_history(ephemeral_db)
    refresh_coverage(ephemeral_db)
    return ephemeral_db


def _gather(url: str) -> list[HealthCheck]:
    with psycopg.connect(url) as conn:
        return gather(conn, Settings(_env_file=None))


def _row(checks: list[HealthCheck], family: CoverageFamily) -> HealthCheck:
    name = COVERAGE_PARITY_CHECKS[family]
    rows = [c for c in checks if c.name == name]
    assert len(rows) == 1, f"expected one {name!r} row, got {rows}"
    return rows[0]


@pytest.mark.parametrize("family", [CoverageFamily.DAILY, CoverageFamily.MINUTE])
def test_stranded_fails_then_passes_after_repair(
    refreshed_db: str, family: CoverageFamily
) -> None:
    strand_one_window(refreshed_db, family)
    # refresh_coverage left both coverage families' jobs paused, which the
    # job-state case would also fail on; repair the other family first so
    # only the stranded one is judged.
    other = next(f for f in CoverageFamily if f is not family)
    resumed = run_caggs_cli(refreshed_db, "repair-coverage", "--family", other.value)
    assert resumed.exit_code == 0, resumed.output
    before = _row(_gather(refreshed_db), family)
    assert not before.ok
    assert "2015-03-02" in before.detail
    assert f"repair-coverage --family {family.value}" in before.detail

    result = run_caggs_cli(refreshed_db, "repair-coverage", "--family", family.value)
    assert result.exit_code == 0, result.output
    checks = _gather(refreshed_db)
    assert _row(checks, family).ok, _row(checks, family).detail
    assert _row(checks, other).ok, _row(checks, other).detail


def test_timeout_fails_both_rows_and_gather_continues(refreshed_db: str) -> None:
    def slow(conn: psycopg.Connection[Any], *args: Any, **kwargs: Any) -> None:
        conn.execute("SELECT pg_sleep(2)")

    with (
        patch.object(health_coverage, "COVERAGE_PARITY_STATEMENT_TIMEOUT", "100ms"),
        patch.object(health_coverage, "compute_coverage_parity", slow),
    ):
        checks = _gather(refreshed_db)

    for family in CoverageFamily:
        row = _row(checks, family)
        assert not row.ok
        assert "100ms" in row.detail and "timeout" in row.detail
    names = [c.name for c in checks]
    last_parity = max(names.index(n) for n in COVERAGE_PARITY_CHECKS.values())
    assert "minute session mass" in names[last_parity + 1 :]
