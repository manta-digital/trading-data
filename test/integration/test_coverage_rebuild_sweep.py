"""Integration tests: the coverage-cagg rebuild sweep (slice 169 Task G).

The unit tier covers window planning and the pre-flight refusals in isolation.
This covers the part that actually touches a database — and that must be right
before the sweep is pointed at production:

- a rebuild from empty materializes the full seeded span, not just the head;
- it is **resumable**: a second run skips what the first materialized;
- ``--force`` re-materializes anyway;
- the pre-flight refusals fire against a real job catalog, not a stub;
- ``verify_coverage`` reports content parity against the source, and detects a
  deliberately half-materialized cagg (catalog presence proves nothing — the
  2026-08-04 incident's lesson, and what slice 170's exit refresh found about
  the daily rollups).

Runs against a throwaway database created by ``ephemeral_db``. Requires
``MT_TIMESCALE_TEST_URL``. Never touches production or a shared database.
"""

from __future__ import annotations

from typing import cast

import psycopg
import pytest
from coverage_fixtures import (
    START,
    SUBWINDOW,
    apply_minute_migrations,
    connect,
    pause_coverage_jobs,
    row_count,
    seed_coverage_history,
)

from manta_trading.constants import (
    COVERAGE_BUCKET_INTERVAL,
    DAILY_COVERAGE_VIEW,
    GRANULARITY_SOURCE,
    MINUTE_COVERAGE_VIEW,
    Granularity,
)
from manta_trading.market.maintenance.coverage_rebuild import (
    CoverageFamily,
    rebuild_coverage,
    verify_coverage,
)
from manta_trading.market.maintenance.rechunk import PreflightError


def _swept(url: str, *, through: str | None = None) -> str:
    apply_minute_migrations(url, through=through)
    seed_coverage_history(url)
    with psycopg.connect(url, autocommit=True) as conn:
        for view in (MINUTE_COVERAGE_VIEW, DAILY_COVERAGE_VIEW):
            pause_coverage_jobs(conn, view)
    return url


@pytest.fixture
def swept_db(ephemeral_db: str) -> str:
    return _swept(ephemeral_db)


@pytest.fixture
def swept_pre_swap_db(ephemeral_db: str) -> str:
    """:func:`swept_db` stopped at 063, before 064 swaps the ``_next`` caggs
    in (slice 173)."""
    return _swept(ephemeral_db, through="063_minute_eligible_rollups_next")


class TestRebuildFromEmpty:
    """The production case: 051 leaves the cagg empty, the sweep fills it."""

    @pytest.mark.parametrize("family", [CoverageFamily.DAILY, CoverageFamily.MINUTE])
    def test_materializes_the_full_span(
        self, swept_db: str, family: CoverageFamily
    ) -> None:
        with connect(swept_db) as conn:
            assert row_count(conn, _view(family)) == 0
            result = rebuild_coverage(conn, family, subwindow=SUBWINDOW)

        assert result.windows > 1, (
            "the span must need more than one sub-window, or this proves "
            "nothing about the loop"
        )
        assert result.refreshed > 0
        assert result.rows_after > result.rows_before

        with connect(swept_db) as conn:
            report = verify_coverage(conn, family)

        # The floor is what a head-only refresh would miss entirely.
        cov_lo = report["coverage_span"][0]
        src_lo = report["source_span"][0]
        assert cov_lo is not None
        assert cov_lo <= src_lo + COVERAGE_BUCKET_INTERVAL, (
            f"{family}: coverage starts at {cov_lo} but source starts at "
            f"{src_lo} — history was stranded"
        )

    def test_daily_covers_every_seeded_bucket(self, swept_db: str) -> None:
        """Row-level, not just span: a sweep that materialized only the first
        and last windows would still pass a span check."""
        with connect(swept_db) as conn:
            rebuild_coverage(conn, CoverageFamily.DAILY, subwindow=SUBWINDOW)
            row = conn.execute(
                f"SELECT count(*) AS n FROM {DAILY_COVERAGE_VIEW}"  # noqa: S608
            ).fetchone()

        assert row is not None
        # 12 seeded bars, one per bucket, one symbol => 12 coverage rows.
        assert int(cast(int, row["n"])) == 12


class TestResume:
    """A kill costs one sub-window, not the run."""

    def test_second_run_skips_what_the_first_materialized(self, swept_db: str) -> None:
        with connect(swept_db) as conn:
            first = rebuild_coverage(conn, CoverageFamily.DAILY, subwindow=SUBWINDOW)
            second = rebuild_coverage(conn, CoverageFamily.DAILY, subwindow=SUBWINDOW)

        assert first.refreshed > 0
        assert second.refreshed == 0, "a completed sweep must be a no-op on re-run"
        assert second.skipped == second.windows
        assert second.rows_after == first.rows_after, "re-run must not change rows"

    def test_force_rematerializes_regardless(self, swept_db: str) -> None:
        """--force is the escape hatch for a window suspected partial, where
        the content-derived skip would wrongly consider it done."""
        with connect(swept_db) as conn:
            first = rebuild_coverage(conn, CoverageFamily.DAILY, subwindow=SUBWINDOW)
            forced = rebuild_coverage(
                conn, CoverageFamily.DAILY, subwindow=SUBWINDOW, force=True
            )

        assert forced.skipped == 0
        assert forced.refreshed == forced.windows
        # Idempotent: forcing changes nothing about the content.
        assert forced.rows_after == first.rows_after

    def test_partial_materialization_is_completed_by_a_re_run(
        self, swept_db: str
    ) -> None:
        """The interruption case, simulated: materialize part of the span, then
        let the sweep finish it."""
        with connect(swept_db) as conn:
            conn.execute(
                "CALL refresh_continuous_aggregate(%s, %s::timestamptz, "
                "%s::timestamptz)",
                (DAILY_COVERAGE_VIEW, START, START + COVERAGE_BUCKET_INTERVAL * 3),
            )
            partial = row_count(conn, DAILY_COVERAGE_VIEW)
            assert 0 < partial < 12, "fixture must leave a genuinely partial cagg"

            result = rebuild_coverage(conn, CoverageFamily.DAILY, subwindow=SUBWINDOW)
            final = row_count(conn, DAILY_COVERAGE_VIEW)

        assert result.skipped > 0, "the already-materialized windows must be skipped"
        assert result.refreshed > 0, "the remaining windows must be refreshed"
        assert final == 12


class TestDryRun:
    def test_plans_without_mutating(self, swept_db: str) -> None:
        with connect(swept_db) as conn:
            before = row_count(conn, DAILY_COVERAGE_VIEW)
            result = rebuild_coverage(
                conn, CoverageFamily.DAILY, subwindow=SUBWINDOW, dry_run=True
            )
            after = row_count(conn, DAILY_COVERAGE_VIEW)

        assert result.windows > 1
        assert after == before == 0

    def test_dry_run_skips_the_preflight(self, ephemeral_db: str) -> None:
        """--dry-run is read-only, so it must be safe to run at any time —
        including with the policies still live, which is when an operator
        actually wants to plan."""
        apply_minute_migrations(ephemeral_db)
        seed_coverage_history(ephemeral_db)
        # Deliberately do NOT pause anything.
        with connect(ephemeral_db) as conn:
            result = rebuild_coverage(
                conn, CoverageFamily.DAILY, subwindow=SUBWINDOW, dry_run=True
            )
        assert result.windows > 0


class TestPreflightAgainstARealCatalog:
    """The unit tier stubs the job catalog; this uses a real one."""

    def test_refuses_while_the_refresh_policy_is_live(self, ephemeral_db: str) -> None:
        apply_minute_migrations(ephemeral_db)
        seed_coverage_history(ephemeral_db)
        # Policies installed by 052 and left scheduled.
        with connect(ephemeral_db) as conn, pytest.raises(PreflightError) as excinfo:
            rebuild_coverage(conn, CoverageFamily.DAILY, subwindow=SUBWINDOW)

        message = str(excinfo.value)
        assert "alter_job" in message, "the refusal must print the fix"
        assert DAILY_COVERAGE_VIEW in message

    def test_minute_refuses_when_the_parent_refresh_is_paused(
        self, swept_db: str
    ) -> None:
        """minute_4hour_ohlcv is both this sweep's source and the daemon's
        coverage index. Pausing it makes the daemon re-seed every cycle."""
        parent = GRANULARITY_SOURCE[Granularity.H4]
        with connect(swept_db) as conn:
            pause_coverage_jobs(conn, parent)
            with pytest.raises(PreflightError, match=parent):
                rebuild_coverage(conn, CoverageFamily.MINUTE, subwindow=SUBWINDOW)


class TestVerifyCoverage:
    def test_reports_parity_after_a_full_rebuild(self, swept_db: str) -> None:
        with connect(swept_db) as conn:
            rebuild_coverage(conn, CoverageFamily.DAILY, subwindow=SUBWINDOW)
            report = verify_coverage(conn, CoverageFamily.DAILY)

        assert report["coverage_symbols"] == report["source_symbols"]
        assert report["coverage_rows"] == 12
        assert report["head_within_one_bucket"] is True

    def test_detects_a_half_materialized_cagg(self, swept_db: str) -> None:
        """Catalog presence proves nothing: a cagg can be present, non-empty,
        and still missing most of its history (the 2026-08-04 lesson, and what
        slice 170's exit refresh found about the daily rollups).

        Materialize only the OLD end, so the cagg has rows but its head is far
        behind the source.
        """
        with connect(swept_db) as conn:
            conn.execute(
                "CALL refresh_continuous_aggregate(%s, %s::timestamptz, "
                "%s::timestamptz)",
                (DAILY_COVERAGE_VIEW, START, START + COVERAGE_BUCKET_INTERVAL * 2),
            )
            report = verify_coverage(conn, CoverageFamily.DAILY)

        assert report["coverage_rows"] > 0, "cagg is present and non-empty..."
        assert report["head_within_one_bucket"] is False, (
            "...but its head is far behind the source, which is exactly what a "
            "presence check would miss"
        )


def _view(family: CoverageFamily) -> str:
    from manta_trading.market.maintenance.coverage_rebuild import FAMILY_VIEW

    return FAMILY_VIEW[family]


class TestNextTarget:
    """``--target next`` rebuilds minute_coverage_next from the eligible 4h
    rollup and leaves the current coverage cagg alone (slice 172)."""

    def test_rebuilds_next_from_the_next_parent(self, swept_pre_swap_db: str) -> None:
        from manta_trading.constants import CaggTarget, target_view_name

        parent = target_view_name(GRANULARITY_SOURCE[Granularity.H4], CaggTarget.NEXT)
        view = target_view_name(MINUTE_COVERAGE_VIEW, CaggTarget.NEXT)
        with connect(swept_pre_swap_db) as conn:
            conn.execute(f"CALL refresh_continuous_aggregate('{parent}', NULL, NULL)")
            pause_coverage_jobs(conn, view)
            current_before = row_count(conn, MINUTE_COVERAGE_VIEW)
            result = rebuild_coverage(
                conn,
                CoverageFamily.MINUTE,
                subwindow=SUBWINDOW,
                target=CaggTarget.NEXT,
            )
            report = verify_coverage(conn, CoverageFamily.MINUTE, CaggTarget.NEXT)
            current_after = row_count(conn, MINUTE_COVERAGE_VIEW)

        assert result.view_name == view
        assert result.rows_after == 12
        assert report["source"] == parent
        assert report["head_within_one_bucket"] is True
        assert current_after == current_before == 0
