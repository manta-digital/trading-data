"""Smoke test of the shared coverage fixtures (slice 175 Task 2).

Tasks 3 to 8 build on ``refresh_coverage`` and ``strand_one_window``. If either
silently built the wrong state, every test above it would prove nothing, so
this checks the two states directly.

Runs against a throwaway database created by ``ephemeral_db``.
"""

from __future__ import annotations

from datetime import datetime
from typing import cast

import pytest
from coverage_fixtures import (
    STRANDED_BARS,
    apply_minute_migrations,
    connect,
    job_states,
    refresh_coverage,
    seed_coverage_history,
    strand_one_window,
)

from manta_trading.constants import (
    COVERAGE_BUCKET_INTERVAL,
    DAILY_COVERAGE_VIEW,
    GRANULARITY_SOURCE,
    MINUTE_COVERAGE_VIEW,
    Granularity,
)
from manta_trading.market.maintenance.coverage_rebuild import CoverageFamily

# Coverage total vs source total, per family, for one bucket.
_TOTALS_SQL = {
    CoverageFamily.DAILY: (
        f"SELECT (SELECT COALESCE(SUM(bars), 0) FROM {DAILY_COVERAGE_VIEW} "  # noqa: S608
        " WHERE time_bucket = %(lo)s) AS coverage, "
        " (SELECT COUNT(*) FROM daily_ohlcv "
        "  WHERE time >= %(lo)s AND time < %(hi)s) AS source"
    ),
    CoverageFamily.MINUTE: (
        f"SELECT (SELECT COALESCE(SUM(bars), 0) FROM {MINUTE_COVERAGE_VIEW} "  # noqa: S608
        " WHERE time_bucket = %(lo)s) AS coverage, "
        " (SELECT COALESCE(SUM(minute_count), 0) "
        f"  FROM {GRANULARITY_SOURCE[Granularity.H4]} "
        "  WHERE time_bucket >= %(lo)s AND time_bucket < %(hi)s) AS source"
    ),
}


def _totals(url: str, family: CoverageFamily, bucket: datetime) -> tuple[int, int]:
    with connect(url) as conn:
        row = conn.execute(
            _TOTALS_SQL[family],
            {"lo": bucket, "hi": bucket + COVERAGE_BUCKET_INTERVAL},
        ).fetchone()
    assert row is not None
    return int(cast(int, row["coverage"])), int(cast(int, row["source"]))


@pytest.mark.parametrize("family", [CoverageFamily.DAILY, CoverageFamily.MINUTE])
def test_refresh_pauses_jobs_and_strand_leaves_a_shortfall(
    ephemeral_db: str, family: CoverageFamily
) -> None:
    apply_minute_migrations(ephemeral_db)
    seed_coverage_history(ephemeral_db)
    refresh_coverage(ephemeral_db)

    with connect(ephemeral_db) as conn:
        for view in (MINUTE_COVERAGE_VIEW, DAILY_COVERAGE_VIEW):
            states = job_states(conn, view)
            assert states, f"{view} has no jobs; the fixture proves nothing"
            assert not any(states.values()), f"{view} jobs still scheduled: {states}"

    bucket = strand_one_window(ephemeral_db, family)
    coverage, source = _totals(ephemeral_db, family, bucket)

    assert coverage > 0, "the bucket must already be counted, or it is not stranding"
    assert source - coverage == STRANDED_BARS
