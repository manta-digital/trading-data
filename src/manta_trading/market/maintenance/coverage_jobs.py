"""Coverage repair lock and job pause control (slice 175, D4).

**Why this module pauses.** ``cagg_repair.preflight`` and ``rebuild_coverage``
refuse to run unless the operator paused the policies, because a pause buried
in a tool is easy to leave behind after a crash. ``repair_coverage`` pauses the
coverage jobs itself instead (D4: repair pauses the policies itself): an opt-in
pause would let a plain repair pass the pre-flight under someone else's pause
and outlive their resume. Three things bound the crash risk:

- :data:`COVERAGE_REPAIR_LOCK_KEYS`: a repair and a rebuild of one family hold
  the same advisory lock, so neither can run under the other's pause;
- the resume is unconditional, in a ``finally``, and reads the catalog back, so
  rerunning ``repair-coverage`` is the recovery after a kill;
- ``mt data health``'s hourly ``coverage parity`` lines fail on any coverage job
  left unscheduled while no session holds the lock (:func:`coverage_job_state`).

This module imports nothing from ``coverage_rebuild`` (which imports it). Its
functions take a view name; callers resolve it with ``family_view``.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any, cast

import psycopg
from psycopg.rows import dict_row

from manta_trading.constants import DAILY_COVERAGE_VIEW, MINUTE_COVERAGE_VIEW
from manta_trading.logging import get_logger
from manta_trading.market.maintenance.cagg_repair import (
    PROC_COLUMNSTORE,
    PROC_REFRESH,
    CaggJob,
    resolve_cagg_jobs,
)
from manta_trading.market.maintenance.rechunk import PreflightError

logger = get_logger(__name__)

# Clear of the other advisory keys in this database: 220_000_001 and
# 220_000_002 (tick acquisition, initiative 220) and 262_000_001 (Kalshi sync).
COVERAGE_REPAIR_LOCK_KEYS: dict[str, int] = {
    MINUTE_COVERAGE_VIEW: 175_000_001,
    DAILY_COVERAGE_VIEW: 175_000_002,
}
"""Advisory lock per family's current coverage view, held for a whole
``repair-coverage`` or ``rebuild-coverage`` of that family. One key per family,
so health's "repair in progress" pass covers only the family being repaired."""


def coverage_repair_lock_key(view_name: str) -> int:
    """The lock key for ``view_name``, or ``ValueError`` for any other view."""
    if view_name not in COVERAGE_REPAIR_LOCK_KEYS:
        raise ValueError(f"no coverage repair lock for view {view_name!r}")
    return COVERAGE_REPAIR_LOCK_KEYS[view_name]


class CoverageLockHeld(PreflightError):
    """Another session holds the family's coverage repair lock."""


class CoverageResumeError(RuntimeError):
    """A coverage job could not be resumed, or is not scheduled afterwards."""


@dataclass(frozen=True)
class CoverageJobState:
    """What health reads: unscheduled jobs, and whether a repair holds the lock."""

    unscheduled: list[CaggJob]
    lock_held: bool


def _execute(
    conn: psycopg.Connection[Any],
    sql: str,
    params: Sequence[Any] | Mapping[str, Any] | None = None,
) -> list[dict[str, Any]]:
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(sql, params)
        return cur.fetchall() if cur.description else []


@contextmanager
def coverage_repair_lock(
    conn: psycopg.Connection[Any], view_name: str
) -> Iterator[None]:
    """Hold ``view_name``'s repair lock, or raise :class:`CoverageLockHeld`."""
    key = coverage_repair_lock_key(view_name)
    rows = _execute(conn, "SELECT pg_try_advisory_lock(%s) AS acquired", (key,))
    if not rows or not rows[0]["acquired"]:
        raise CoverageLockHeld(
            f"advisory lock {key} is held by another session: a coverage repair "
            f"or rebuild of {view_name} is running. Wait for it to finish."
        )
    try:
        yield
    finally:
        _execute(conn, "SELECT pg_advisory_unlock(%s)", (key,))


def _set_scheduled(
    conn: psycopg.Connection[Any], job: CaggJob, *, scheduled: bool
) -> None:
    _execute(
        conn,
        "SELECT alter_job(%s, scheduled => %s)",
        (job.job_id, scheduled),
    )


def _describe(job: CaggJob) -> str:
    return f"job {job.job_id} ({job.proc_name}) of {job.view_name}"


def _resume_all(conn: psycopg.Connection[Any], jobs: list[CaggJob]) -> list[str]:
    """Resume every job, then read the catalog back. Returns the failures."""
    failures: list[str] = []
    for job in jobs:
        try:
            _set_scheduled(conn, job, scheduled=True)
        except psycopg.Error as exc:
            # Collected, not swallowed: every job is attempted, then all
            # failures are raised together as CoverageResumeError.
            logger.exception("coverage jobs: resume of %s failed", _describe(job))
            failures.append(f"{_describe(job)}: resume failed ({exc})")
    if not jobs:
        return failures

    try:
        rows = _execute(
            conn,
            "SELECT job_id, scheduled FROM timescaledb_information.jobs "
            "WHERE job_id = ANY(%s)",
            ([j.job_id for j in jobs],),
        )
    except psycopg.Error as exc:
        # Collected, not swallowed: an unconfirmed resume is raised as
        # CoverageResumeError naming every job, like a failed resume.
        logger.exception("coverage jobs: resume read-back failed")
        return [*failures, *(f"{_describe(j)}: unconfirmed ({exc})" for j in jobs)]
    scheduled = {int(r["job_id"]): bool(r["scheduled"]) for r in rows}
    for job in jobs:
        if not scheduled.get(job.job_id, False):
            failures.append(f"{_describe(job)}: not scheduled after resume")
    return failures


@contextmanager
def paused_coverage_jobs(
    conn: psycopg.Connection[Any], view_name: str
) -> Iterator[list[CaggJob]]:
    """Pause ``view_name``'s refresh and columnstore jobs for the block.

    Resume is unconditional: every job is resumed on exit, including one that
    was already paused on entry, and the catalog is read back.

    Raises:
        CoverageResumeError: a job could not be resumed or is not scheduled.
            When the block also failed, that exception is chained as the cause
            and its message kept.
    """
    jobs = resolve_cagg_jobs(conn, view_name)
    body_error: BaseException | None = None
    # The try opens before the first pause, so a failed second pause still
    # resumes the first.
    try:
        for job in jobs:
            _set_scheduled(conn, job, scheduled=False)
        yield jobs
    except BaseException as exc:
        body_error = exc
        raise
    finally:
        failures = _resume_all(conn, jobs)
        if failures:
            message = "could not resume coverage jobs: " + "; ".join(failures)
            if body_error is not None:
                message += f". The run had already failed: {body_error}"
            raise CoverageResumeError(message) from body_error


_JOB_STATE_SQL = """
SELECT lock.held AS lock_held, jobs.job_id, jobs.proc_name
FROM (
    SELECT EXISTS (
        SELECT 1 FROM pg_locks
        WHERE locktype = 'advisory'
          AND granted
          AND database = (
              SELECT oid FROM pg_database WHERE datname = current_database()
          )
          AND classid = 0
          AND objid = %(key)s::oid
          AND objsubid = 1
    ) AS held
) AS lock
LEFT JOIN timescaledb_information.jobs AS jobs
  ON jobs.hypertable_name = %(view)s
 AND jobs.proc_name = ANY(%(procs)s)
 AND NOT jobs.scheduled
ORDER BY jobs.job_id
"""


def coverage_job_state(
    conn: psycopg.Connection[Any], view_name: str
) -> CoverageJobState:
    """One statement: ``view_name``'s unscheduled jobs and whether the repair
    lock for that view is held, so a repair starting or ending between two
    reads cannot produce a false failure. The jobs are LEFT JOINed to the lock
    test, so a view with no jobs still returns the lock state."""
    rows = _execute(
        conn,
        _JOB_STATE_SQL,
        {
            "key": coverage_repair_lock_key(view_name),
            "view": view_name,
            "procs": [PROC_REFRESH, PROC_COLUMNSTORE],
        },
    )
    unscheduled = [
        CaggJob(
            job_id=int(cast("int", r["job_id"])),
            proc_name=str(r["proc_name"]),
            view_name=view_name,
            scheduled=False,
        )
        for r in rows
        if r["job_id"] is not None
    ]
    return CoverageJobState(
        unscheduled=unscheduled, lock_held=bool(rows[0]["lock_held"])
    )


__all__ = [
    "COVERAGE_REPAIR_LOCK_KEYS",
    "CoverageJobState",
    "CoverageLockHeld",
    "CoverageResumeError",
    "coverage_job_state",
    "coverage_repair_lock",
    "coverage_repair_lock_key",
    "paused_coverage_jobs",
]
