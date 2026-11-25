"""Integration tests: the coverage repair lock and job pause control (slice 175).

The minute ``paused_coverage_jobs`` case is also the R2b check: ``alter_job``
pauses ``minute_coverage``'s refresh policy on the test cluster's TimescaleDB.

Runs against throwaway databases created by the conftest fixtures.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import patch

import psycopg
import pytest
from coverage_fixtures import connect, hold_repair_lock, job_states

from manta_trading.constants import DAILY_COVERAGE_VIEW, MINUTE_COVERAGE_VIEW
from manta_trading.market.maintenance import coverage_jobs
from manta_trading.market.maintenance.cagg_repair import CaggJob
from manta_trading.market.maintenance.coverage_jobs import (
    CoverageLockHeld,
    CoverageResumeError,
    coverage_job_state,
    coverage_repair_lock,
    coverage_repair_lock_key,
    paused_coverage_jobs,
)

_VIEWS = [MINUTE_COVERAGE_VIEW, DAILY_COVERAGE_VIEW]


class _BodyFailed(Exception):
    pass


@pytest.mark.parametrize("view", _VIEWS)
def test_lock_excludes_a_second_session(migrated_db: str, view: str) -> None:
    key = str(coverage_repair_lock_key(view))
    with connect(migrated_db) as first, connect(migrated_db) as second:
        with coverage_repair_lock(first, view):
            with pytest.raises(CoverageLockHeld, match=key):
                with coverage_repair_lock(second, view):
                    pass
        with coverage_repair_lock(second, view):
            pass


def test_families_lock_independently(migrated_db: str) -> None:
    with connect(migrated_db) as first, connect(migrated_db) as second:
        with coverage_repair_lock(first, DAILY_COVERAGE_VIEW):
            with coverage_repair_lock(second, MINUTE_COVERAGE_VIEW):
                pass


def test_unknown_view_has_no_lock() -> None:
    with pytest.raises(ValueError, match="no_such_view"):
        coverage_repair_lock_key("no_such_view")


@pytest.mark.parametrize("view", _VIEWS)
def test_pause_and_resume(migrated_db: str, view: str) -> None:
    with connect(migrated_db) as conn:
        assert job_states(conn, view), f"{view} has no jobs"
        with paused_coverage_jobs(conn, view) as jobs:
            assert jobs
            assert not any(job_states(conn, view).values())
        assert all(job_states(conn, view).values())


@pytest.mark.parametrize("view", _VIEWS)
def test_resumes_after_the_body_raises(migrated_db: str, view: str) -> None:
    with connect(migrated_db) as conn:
        with pytest.raises(_BodyFailed):
            with paused_coverage_jobs(conn, view):
                raise _BodyFailed
        assert all(job_states(conn, view).values())


def test_resume_is_unconditional(migrated_db: str) -> None:
    with connect(migrated_db) as conn:
        conn.execute(
            "SELECT alter_job(job_id, scheduled => false) "
            "FROM timescaledb_information.jobs WHERE hypertable_name = %s",
            (DAILY_COVERAGE_VIEW,),
        )
        with paused_coverage_jobs(conn, DAILY_COVERAGE_VIEW):
            pass
        assert all(job_states(conn, DAILY_COVERAGE_VIEW).values())


def test_a_failed_resume_still_resumes_the_rest(migrated_db: str) -> None:
    """Each coverage view has one job (its refresh policy), so the job list is
    widened to both views' real jobs: two real ``alter_job`` resumes, the first
    of which is made to fail."""
    real_set = coverage_jobs._set_scheduled
    real_resolve = coverage_jobs.resolve_cagg_jobs
    failed: list[CaggJob] = []

    def flaky(conn: Any, job: CaggJob, *, scheduled: bool) -> None:
        if scheduled and not failed:
            failed.append(job)
            raise psycopg.errors.InternalError("injected resume failure")
        real_set(conn, job, scheduled=scheduled)

    def both_views(conn: Any, view_name: str) -> list[CaggJob]:
        return [job for view in _VIEWS for job in real_resolve(conn, view)]

    with connect(migrated_db) as conn:
        with (
            patch.object(coverage_jobs, "_set_scheduled", flaky),
            patch.object(coverage_jobs, "resolve_cagg_jobs", both_views),
        ):
            with pytest.raises(CoverageResumeError) as excinfo:
                with paused_coverage_jobs(conn, MINUTE_COVERAGE_VIEW) as jobs:
                    assert len(jobs) >= 2, "needs two jobs to prove the rest resume"
        rest = [j for j in jobs if j.job_id != failed[0].job_id]
        rest_states = [job_states(conn, j.view_name)[j.proc_name] for j in rest]

    first = failed[0]
    message = str(excinfo.value)
    assert f"job {first.job_id}" in message
    assert first.proc_name in message
    assert first.view_name in message
    assert rest and all(rest_states)
    assert all(f"job {j.job_id}" not in message for j in rest)


def test_resume_failure_keeps_the_body_error(migrated_db: str) -> None:
    def broken(conn: Any, job: CaggJob, *, scheduled: bool) -> None:
        if scheduled:
            raise psycopg.errors.InternalError("injected resume failure")

    with connect(migrated_db) as conn:
        with patch.object(coverage_jobs, "_set_scheduled", broken):
            with pytest.raises(CoverageResumeError) as excinfo:
                with paused_coverage_jobs(conn, DAILY_COVERAGE_VIEW):
                    raise _BodyFailed("the refresh broke")
        # The patched pause is a no-op, so the jobs were never paused and
        # need no restore here.

    assert isinstance(excinfo.value.__cause__, _BodyFailed)
    assert "the refresh broke" in str(excinfo.value)


def test_failed_read_back_raises_naming_the_jobs(migrated_db: str) -> None:
    real_execute = coverage_jobs._execute

    def broken_read_back(conn: Any, sql: str, params: Any = None) -> Any:
        if "WHERE job_id = ANY" in sql:
            raise psycopg.errors.InternalError("injected read-back failure")
        return real_execute(conn, sql, params)

    with connect(migrated_db) as conn:
        with patch.object(coverage_jobs, "_execute", broken_read_back):
            with pytest.raises(CoverageResumeError) as excinfo:
                with paused_coverage_jobs(conn, DAILY_COVERAGE_VIEW) as jobs:
                    pass
        resumed = all(job_states(conn, DAILY_COVERAGE_VIEW).values())

    message = str(excinfo.value)
    assert jobs and all(f"job {j.job_id}" in message for j in jobs)
    assert "unconfirmed" in message
    assert resumed, "the resumes ran; only their confirmation failed"


class TestCoverageJobState:
    def test_paused_job_without_the_lock(self, migrated_db: str) -> None:
        with connect(migrated_db) as conn:
            conn.execute(
                "SELECT alter_job(job_id, scheduled => false) "
                "FROM timescaledb_information.jobs WHERE hypertable_name = %s",
                (DAILY_COVERAGE_VIEW,),
            )
            state = coverage_job_state(conn, DAILY_COVERAGE_VIEW)
            expected = set(job_states(conn, DAILY_COVERAGE_VIEW))
        assert state.lock_held is False
        assert {j.proc_name for j in state.unscheduled} == expected
        assert all(j.view_name == DAILY_COVERAGE_VIEW for j in state.unscheduled)

    def test_all_scheduled_reports_nothing(self, migrated_db: str) -> None:
        with connect(migrated_db) as conn:
            state = coverage_job_state(conn, MINUTE_COVERAGE_VIEW)
        assert state.unscheduled == []
        assert state.lock_held is False

    def test_lock_held_by_another_session(self, migrated_db: str) -> None:
        holder = hold_repair_lock(migrated_db, MINUTE_COVERAGE_VIEW)
        try:
            with connect(migrated_db) as conn:
                state = coverage_job_state(conn, MINUTE_COVERAGE_VIEW)
        finally:
            holder.close()
        assert state.lock_held is True

    def test_lock_in_another_database_is_not_reported(
        self, migrated_db: str, session_ephemeral_db: str
    ) -> None:
        holder = hold_repair_lock(session_ephemeral_db, MINUTE_COVERAGE_VIEW)
        try:
            with connect(migrated_db) as conn:
                state = coverage_job_state(conn, MINUTE_COVERAGE_VIEW)
        finally:
            holder.close()
        assert state.lock_held is False

    def test_other_familys_lock_is_not_reported(self, migrated_db: str) -> None:
        # A daily repair must not turn the minute row into "repair in progress".
        holder = hold_repair_lock(migrated_db, DAILY_COVERAGE_VIEW)
        try:
            with connect(migrated_db) as conn:
                minute = coverage_job_state(conn, MINUTE_COVERAGE_VIEW)
                daily = coverage_job_state(conn, DAILY_COVERAGE_VIEW)
        finally:
            holder.close()
        assert minute.lock_held is False
        assert daily.lock_held is True
