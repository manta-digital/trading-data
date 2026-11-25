"""Integration tests: the coverage CLI commands' exit codes (slice 175).

``rebuild-coverage --verify`` (Task 6) and ``repair-coverage`` (Task 7), driven
through ``CliRunner`` against a throwaway database. Job state and lock
behaviour are covered by ``test_coverage_jobs.py`` and
``test_coverage_repair.py``; these check only the exit-code mapping.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import patch

import psycopg
import pytest
from coverage_fixtures import (
    apply_minute_migrations,
    connect,
    hold_repair_lock,
    job_states,
    pause_coverage_jobs,
    refresh_coverage,
    run_caggs_cli,
    seed_coverage_history,
    strand_one_window,
)

from manta_trading.constants import CaggTarget
from manta_trading.market.maintenance import coverage_jobs, coverage_rebuild
from manta_trading.market.maintenance.cagg_repair import PROC_REFRESH
from manta_trading.market.maintenance.coverage_parity import SOURCE_EMPTY
from manta_trading.market.maintenance.coverage_rebuild import (
    CoverageFamily,
    CoverageRebuildError,
    family_view,
)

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


def _repair(url: str | None, family: CoverageFamily, *extra: str, **kwargs: str):
    return run_caggs_cli(
        url, "repair-coverage", "--family", family.value, *extra, **kwargs
    )


def _family_scheduled(url: str, family: CoverageFamily) -> bool:
    with connect(url) as conn:
        states = job_states(conn, family_view(family, CaggTarget.CURRENT))
    return bool(states) and all(states.values())


class TestRepair:
    @pytest.mark.parametrize("family", _FAMILIES)
    def test_stranded_repairs_then_verifies(
        self, refreshed_db: str, family: CoverageFamily
    ) -> None:
        strand_one_window(refreshed_db, family)
        assert _verify(refreshed_db, family).exit_code == 1

        result = _repair(refreshed_db, family)
        assert result.exit_code == 0, result.output

        # repair-coverage resumes the jobs by contract; re-pause them so no
        # scheduler can touch the state the next check reads.
        with connect(refreshed_db) as conn:
            pause_coverage_jobs(conn, family_view(family, CaggTarget.CURRENT))
        verified = _verify(refreshed_db, family)
        assert verified.exit_code == 0, verified.output

    def test_refresh_failure_exits_3(self, refreshed_db: str) -> None:
        strand_one_window(refreshed_db, CoverageFamily.DAILY)
        with patch.object(
            coverage_rebuild,
            "_refresh_windows",
            side_effect=CoverageRebuildError("injected refresh failure"),
        ):
            result = _repair(refreshed_db, CoverageFamily.DAILY)
        assert result.exit_code == 3, result.output

    def test_held_lock_exits_2_for_repair_and_rebuild(self, refreshed_db: str) -> None:
        strand_one_window(refreshed_db, CoverageFamily.DAILY)
        holder = hold_repair_lock(
            refreshed_db, family_view(CoverageFamily.DAILY, CaggTarget.CURRENT)
        )
        try:
            repair = _repair(refreshed_db, CoverageFamily.DAILY)
            rebuild = run_caggs_cli(
                refreshed_db, "rebuild-coverage", "--family", "daily"
            )
        finally:
            holder.close()
        assert repair.exit_code == 2, repair.output
        assert rebuild.exit_code == 2, rebuild.output
        assert rebuild.exception is None or isinstance(rebuild.exception, SystemExit)

    def test_rebuild_exits_1_when_its_parity_stays_pending(
        self, refreshed_db: str
    ) -> None:
        # The stranded window already holds rows, so a plain rebuild skips it
        # and the window stays PENDING: exit 1, not "fixed".
        family = CoverageFamily.DAILY
        strand_one_window(refreshed_db, family)
        with connect(refreshed_db) as conn:
            pause_coverage_jobs(conn, family_view(family, CaggTarget.CURRENT))
        result = run_caggs_cli(
            refreshed_db, "rebuild-coverage", "--family", family.value
        )
        assert result.exit_code == 1, result.output
        assert "PENDING" in result.output

    def test_dry_run_lists_pending_windows(self, refreshed_db: str) -> None:
        strand_one_window(refreshed_db, CoverageFamily.MINUTE)
        result = _repair(refreshed_db, CoverageFamily.MINUTE, "--dry-run")
        assert result.exit_code == 0, result.output
        assert "1 window(s) would be refreshed" in result.output
        assert "2015-03-02" in result.output

    def test_unconfirmed_resume_exits_4_then_rerun_recovers(
        self, refreshed_db: str
    ) -> None:
        family = CoverageFamily.DAILY
        strand_one_window(refreshed_db, family)
        real = coverage_jobs._set_scheduled

        def no_resume(conn: Any, job: Any, *, scheduled: bool) -> None:
            if not scheduled:
                real(conn, job, scheduled=scheduled)

        with patch.object(coverage_jobs, "_set_scheduled", no_resume):
            failed = _repair(refreshed_db, family)
        assert failed.exit_code == 4, failed.output
        # Rich wraps stderr at the terminal width; compare unwrapped text.
        message = " ".join(failed.output.split())
        view = family_view(family, CaggTarget.CURRENT)
        assert f"({PROC_REFRESH}) of {view}: not scheduled after resume" in message

        rerun = _repair(refreshed_db, family)
        assert rerun.exit_code == 0, rerun.output
        assert "Nothing pending" in rerun.output
        assert _family_scheduled(refreshed_db, family)

    def test_missing_maintenance_url_exits_5(self, refreshed_db: str) -> None:
        result = _repair(refreshed_db, CoverageFamily.DAILY, maintenance_url="")
        assert result.exit_code == 5, result.output

    def test_other_maintenance_commands_still_exit_1(self, refreshed_db: str) -> None:
        result = run_caggs_cli(
            refreshed_db, "repair", "--granularity", "4h", maintenance_url=""
        )
        assert result.exit_code == 1, result.output
