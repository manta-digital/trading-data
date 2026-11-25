"""Integration tests: the coverage CLI commands' exit codes (slice 175).

``rebuild-coverage --verify`` (Task 6) and ``repair-coverage`` (Task 7), driven
through ``CliRunner`` against a throwaway database. Job state and lock
behaviour are covered by ``test_coverage_jobs.py`` and
``test_coverage_repair.py``; these check only the exit-code mapping.
"""

from __future__ import annotations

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

from manta_trading.market.maintenance.coverage_parity import SOURCE_EMPTY
from manta_trading.market.maintenance.coverage_rebuild import CoverageFamily

_FAMILIES = [CoverageFamily.DAILY, CoverageFamily.MINUTE]


@pytest.fixture
def refreshed_db(ephemeral_db: str) -> str:
    apply_minute_migrations(ephemeral_db)
    seed_coverage_history(ephemeral_db)
    refresh_coverage(ephemeral_db)
    return ephemeral_db


def _verify(url: str | None, family: CoverageFamily, *extra: str):
    return run_caggs_cli(
        url, "rebuild-coverage", "--family", family.value, "--verify", *extra
    )


class TestVerify:
    @pytest.mark.parametrize("family", _FAMILIES)
    def test_stranded_exits_1_naming_the_window(
        self, refreshed_db: str, family: CoverageFamily
    ) -> None:
        strand_one_window(refreshed_db, family)
        result = _verify(refreshed_db, family)
        assert result.exit_code == 1, result.output
        # The stranded bucket lies in the first planned window, which starts
        # at the seeded span's first bucket.
        assert "2015-03-02" in result.output
        assert "PENDING" in result.output

    @pytest.mark.parametrize("family", _FAMILIES)
    def test_matching_exits_0(self, refreshed_db: str, family: CoverageFamily) -> None:
        result = _verify(refreshed_db, family)
        assert result.exit_code == 0, result.output

    def test_empty_source_exits_0_with_the_reason(self, ephemeral_db: str) -> None:
        apply_minute_migrations(ephemeral_db)
        result = _verify(ephemeral_db, CoverageFamily.DAILY)
        assert result.exit_code == 0, result.output
        assert SOURCE_EMPTY in result.output

    def test_json_is_one_parity_object(self, refreshed_db: str) -> None:
        import json

        strand_one_window(refreshed_db, CoverageFamily.DAILY)
        result = _verify(refreshed_db, CoverageFamily.DAILY, "--json")
        assert result.exit_code == 1
        payload = json.loads(result.stdout)
        assert payload["ok"] is False
        assert payload["pending"] == 1

    def test_connection_failure_exits_5(self, refreshed_db: str) -> None:
        with patch("psycopg.connect", side_effect=psycopg.OperationalError("down")):
            result = _verify(refreshed_db, CoverageFamily.DAILY)
        assert result.exit_code == 5, result.output

    def test_missing_url_exits_5(self) -> None:
        result = _verify(None, CoverageFamily.DAILY)
        assert result.exit_code == 5, result.output
