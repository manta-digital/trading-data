"""Integration tests: ``repair_coverage`` and the rebuild lock (slice 175 Task 5).

These are the only tests of post-repair job state, the dry-run guarantees and
the lock; the CLI tests check only the exit-code mapping.

Runs against a throwaway database created by ``ephemeral_db``.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import patch

import pytest
from coverage_fixtures import (
    SUBWINDOW,
    apply_minute_migrations,
    connect,
    empty_coverage,
    hold_repair_lock,
    job_states,
    pause_coverage_jobs,
    refresh_coverage,
    seed_coverage_history,
    strand_one_window,
)

from manta_trading.constants import GRANULARITY_SOURCE, CaggTarget, Granularity
from manta_trading.market.maintenance import coverage_rebuild
from manta_trading.market.maintenance.cagg_repair import PROC_REFRESH
from manta_trading.market.maintenance.coverage_jobs import (
    CoverageLockHeld,
)
from manta_trading.market.maintenance.coverage_parity import compute_coverage_parity
from manta_trading.market.maintenance.coverage_rebuild import (
    CoverageFamily,
    CoverageRebuildError,
    RebuildProgress,
    SubWindow,
    family_view,
    rebuild_coverage,
    repair_coverage,
)
from manta_trading.market.maintenance.rechunk import PreflightError

_FAMILIES = [CoverageFamily.DAILY, CoverageFamily.MINUTE]
_PARENT = GRANULARITY_SOURCE[Granularity.H4]


def _view(family: CoverageFamily) -> str:
    return family_view(family, CaggTarget.CURRENT)


def _pending_windows(conn: Any, family: CoverageFamily) -> list[SubWindow]:
    parity = compute_coverage_parity(conn, family)
    return [SubWindow(w.start, w.end) for w in parity.pending]


def _all_scheduled(conn: Any, view: str) -> bool:
    states = job_states(conn, view)
    assert states, f"{view} has no jobs"
    return all(states.values())


def _parent_refresh_scheduled(conn: Any) -> bool:
    return job_states(conn, _PARENT)[PROC_REFRESH]


@pytest.fixture
def refreshed_db(ephemeral_db: str) -> str:
    apply_minute_migrations(ephemeral_db)
    seed_coverage_history(ephemeral_db)
    refresh_coverage(ephemeral_db)
    return ephemeral_db


@pytest.mark.parametrize("family", _FAMILIES)
def test_repair_restores_parity_and_resumes_jobs(
    refreshed_db: str, family: CoverageFamily
) -> None:
    strand_one_window(refreshed_db, family)
    parent_during: list[bool] = []

    with connect(refreshed_db) as conn:
        windows = _pending_windows(conn, family)
        assert len(windows) == 1
        parent_before = _parent_refresh_scheduled(conn)

        def watch(progress: RebuildProgress, window: SubWindow) -> None:
            with connect(refreshed_db) as other:
                parent_during.append(_parent_refresh_scheduled(other))
                assert not any(job_states(other, _view(family)).values())

        result = repair_coverage(conn, family, windows, on_progress=watch)
        after = compute_coverage_parity(conn, family)
        assert _all_scheduled(conn, _view(family))
        parent_after = _parent_refresh_scheduled(conn)

    assert after.ok
    assert result.refreshed == result.windows == 1
    assert result.span_start == windows[0].start
    assert result.span_end == windows[-1].end
    assert parent_during, "on_progress must fire once per window"
    if family is CoverageFamily.MINUTE:
        assert parent_before and all(parent_during) and parent_after


@pytest.mark.parametrize("family", _FAMILIES)
def test_repair_fills_rows_timescaledb_has_no_change_record_of(
    refreshed_db: str, family: CoverageFamily
) -> None:
    """Issue #95: a refresh without ``force`` writes only the buckets that have
    an invalidation entry. Rows that went missing after the entries were used up
    have none, and the repair left them missing while reporting a refresh."""
    empty_coverage(refreshed_db)

    with connect(refreshed_db) as conn:
        windows = _pending_windows(conn, family)
        assert windows, "the emptied cagg must be judged short of its source"
        repair_coverage(conn, family, windows)
        after = compute_coverage_parity(conn, family)

    assert after.ok, after.pending


def test_refresh_failure_still_resumes(refreshed_db: str) -> None:
    family = CoverageFamily.DAILY
    strand_one_window(refreshed_db, family)
    with connect(refreshed_db) as conn:
        windows = _pending_windows(conn, family)
        with (
            patch.object(
                coverage_rebuild,
                "_refresh_windows",
                side_effect=CoverageRebuildError("injected refresh failure"),
            ),
            pytest.raises(CoverageRebuildError, match="injected"),
        ):
            repair_coverage(conn, family, windows)
        assert _all_scheduled(conn, _view(family))


def test_paused_parent_refuses_and_resumes(refreshed_db: str) -> None:
    strand_one_window(refreshed_db, CoverageFamily.MINUTE)
    with connect(refreshed_db) as conn:
        windows = _pending_windows(conn, CoverageFamily.MINUTE)
        pause_coverage_jobs(conn, _PARENT)
        with pytest.raises(PreflightError, match=_PARENT):
            repair_coverage(conn, CoverageFamily.MINUTE, windows)
        assert _all_scheduled(conn, _view(CoverageFamily.MINUTE))
        assert not compute_coverage_parity(conn, CoverageFamily.MINUTE).ok


def test_dry_run_touches_no_job_and_takes_no_lock(refreshed_db: str) -> None:
    family = CoverageFamily.DAILY
    strand_one_window(refreshed_db, family)
    holder = hold_repair_lock(refreshed_db, _view(family))
    try:
        with connect(refreshed_db) as conn:
            windows = _pending_windows(conn, family)
            before = {v: job_states(conn, v) for v in map(_view, _FAMILIES)}
            result = repair_coverage(conn, family, windows, dry_run=True)
            after = {v: job_states(conn, v) for v in map(_view, _FAMILIES)}
            still_pending = not compute_coverage_parity(conn, family).ok
    finally:
        holder.close()

    assert after == before
    assert result.windows == 1
    assert still_pending


def test_empty_windows_resume_a_job_left_paused(refreshed_db: str) -> None:
    family = CoverageFamily.MINUTE
    with connect(refreshed_db) as conn:
        assert not any(job_states(conn, _view(family)).values())
        result = repair_coverage(conn, family, [])
        assert _all_scheduled(conn, _view(family))
    assert result.windows == result.refreshed == 0
    assert result.span_start is None and result.span_end is None


def test_rebuild_refuses_while_the_lock_is_held(refreshed_db: str) -> None:
    holder = hold_repair_lock(refreshed_db, _view(CoverageFamily.DAILY))
    try:
        with connect(refreshed_db) as conn, pytest.raises(CoverageLockHeld):
            rebuild_coverage(conn, CoverageFamily.DAILY, subwindow=SUBWINDOW)
    finally:
        holder.close()
