"""The ``coverage parity minute`` and ``coverage parity daily`` rows of
``mt data health`` (slice 175, D5).

Each row judges two things about one coverage family:

- **parity**: every window older than the refresh policy window matches its
  source (``coverage_parity``). The first PENDING window fails the row.
- **job state**: a refresh or columnstore job of the coverage cagg that is
  unscheduled while no session holds the repair lock fails the row. That is
  what a ``repair-coverage`` killed mid-run leaves behind.

While the repair lock is held the row passes with :data:`REPAIR_IN_PROGRESS`:
a repair is fixing the windows, and the recommended command would exit 2.

The verdict (:func:`judge_coverage`) is pure; :func:`check_coverage_parity`
does the I/O, inside a savepoint with its own statement timeout.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import Any

import psycopg

from manta_trading.cli.commands.health import HealthCheck
from manta_trading.constants import COVERAGE_PARITY_STATEMENT_TIMEOUT, CaggTarget
from manta_trading.market.maintenance.cagg_freshness import (
    _read_statement_timeout,
    _restore_probe_timeout,
)
from manta_trading.market.maintenance.coverage_jobs import (
    CoverageJobState,
    coverage_job_state,
)
from manta_trading.market.maintenance.coverage_parity import (
    CoverageParity,
    compute_coverage_parity,
)
from manta_trading.market.maintenance.coverage_rebuild import (
    CoverageFamily,
    family_view,
)

COVERAGE_PARITY_CHECKS: dict[CoverageFamily, str] = {
    CoverageFamily.MINUTE: "coverage parity minute",
    CoverageFamily.DAILY: "coverage parity daily",
}
"""Health row name per family."""

REPAIR_IN_PROGRESS = "repair in progress"
"""Pass reason while a session holds the coverage repair lock."""


def _fix(family: CoverageFamily) -> str:
    return (
        "run from the trading-data checkout: "
        f"uv run mt data caggs repair-coverage --family {family.value}"
    )


def _gap(shortfall: int) -> str:
    """A positive shortfall is coverage below source; negative is above it."""
    return "is short of" if shortfall > 0 else "exceeds"


def judge_coverage(
    family: CoverageFamily, parity: CoverageParity, job_state: CoverageJobState
) -> HealthCheck:
    """The row's verdict from the parity result and the job state."""
    name = COVERAGE_PARITY_CHECKS[family]
    if job_state.lock_held:
        return HealthCheck(name, True, REPAIR_IN_PROGRESS)
    if parity.pending:
        window = parity.pending[0]
        return HealthCheck(
            name,
            False,
            f"{family.value}: {parity.view_name} window "
            f"{window.start:%Y-%m-%d} .. {window.end:%Y-%m-%d} "
            f"{_gap(window.shortfall)} {parity.source} by "
            f"{abs(window.shortfall):,} bars "
            f"({len(parity.pending)} window(s) pending); {_fix(family)}",
        )
    if job_state.unscheduled:
        jobs = ", ".join(
            f"job {j.job_id} ({j.proc_name})" for j in job_state.unscheduled
        )
        return HealthCheck(
            name,
            False,
            f"{family.value}: {jobs} of {parity.view_name} not scheduled and no "
            f"repair holds the lock; {_fix(family)}",
        )
    if parity.empty_reason is not None:
        return HealthCheck(name, True, parity.empty_reason)
    return HealthCheck(
        name,
        True,
        f"{len(parity.windows)} window(s) before "
        f"{parity.boundary:%Y-%m-%d} match {parity.source}",
    )


def check_coverage_parity(
    conn: psycopg.Connection[Any],
    family: CoverageFamily,
    *,
    now: Callable[[], datetime] | None = None,
) -> HealthCheck:
    """Judge one family on ``gather``'s connection.

    Runs inside a savepoint with ``SET LOCAL statement_timeout``. The ``try``
    wraps the savepoint, so on a timeout the savepoint has already rolled back
    (restoring the setting) before the ``except`` runs; a catch inside the
    block would release a savepoint on an aborted transaction and fail the
    whole health run.
    """
    try:
        with conn.transaction():
            prior = _read_statement_timeout(conn)
            conn.execute(
                f"SET LOCAL statement_timeout = '{COVERAGE_PARITY_STATEMENT_TIMEOUT}'"
            )
            parity = compute_coverage_parity(conn, family, now=now)
            job_state = coverage_job_state(
                conn, family_view(family, CaggTarget.CURRENT)
            )
            _restore_probe_timeout(conn, prior)
    except psycopg.errors.QueryCanceled:
        # A timeout is a failing row, never a pass; the rest of gather runs.
        return HealthCheck(
            COVERAGE_PARITY_CHECKS[family],
            False,
            f"{family.value}: the parity check exceeded its "
            f"{COVERAGE_PARITY_STATEMENT_TIMEOUT} statement timeout",
        )
    return judge_coverage(family, parity, job_state)


__all__ = [
    "COVERAGE_PARITY_CHECKS",
    "REPAIR_IN_PROGRESS",
    "check_coverage_parity",
    "judge_coverage",
]
