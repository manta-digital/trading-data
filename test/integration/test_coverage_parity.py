"""Integration tests: coverage cagg parity against a real database (slice 175).

Uses the real source shapes: ``daily_ohlcv`` rows for daily, and
``minute_4hour_ohlcv`` (with ``minute_count``) for minute. The seeded span is in
2015, older than any real ``now - 365 d``, so no clock seam is needed.

Runs against a throwaway database created by ``ephemeral_db``.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from coverage_fixtures import (
    STRANDED_BARS,
    apply_minute_migrations,
    connect,
    insert_source_rows,
    refresh_coverage,
    seed_coverage_history,
    strand_one_window,
)

from manta_trading.constants import COVERAGE_BUCKET_INTERVAL
from manta_trading.market.maintenance.coverage_parity import (
    NO_HISTORY,
    SOURCE_EMPTY,
    compute_coverage_parity,
)
from manta_trading.market.maintenance.coverage_rebuild import CoverageFamily

_FAMILIES = [CoverageFamily.DAILY, CoverageFamily.MINUTE]


def _other(family: CoverageFamily) -> CoverageFamily:
    return next(f for f in CoverageFamily if f is not family)


@pytest.fixture
def refreshed_db(ephemeral_db: str) -> str:
    apply_minute_migrations(ephemeral_db)
    seed_coverage_history(ephemeral_db)
    refresh_coverage(ephemeral_db)
    return ephemeral_db


@pytest.mark.parametrize("family", _FAMILIES)
def test_fully_refreshed_is_ok(refreshed_db: str, family: CoverageFamily) -> None:
    with connect(refreshed_db) as conn:
        parity = compute_coverage_parity(conn, family)
    assert parity.ok
    assert parity.empty_reason is None
    assert parity.windows, "the seeded 2015 span must be judged"
    assert parity.pending == []


@pytest.mark.parametrize("family", _FAMILIES)
def test_one_stranded_window_is_pending(
    refreshed_db: str, family: CoverageFamily
) -> None:
    bucket = strand_one_window(refreshed_db, family)
    with connect(refreshed_db) as conn:
        parity = compute_coverage_parity(conn, family)
        other = compute_coverage_parity(conn, _other(family))

    assert len(parity.pending) == 1
    window = parity.pending[0]
    assert window.start <= bucket < window.end
    assert window.shortfall == STRANDED_BARS
    assert other.ok, "stranding one family must not touch the other"


@pytest.mark.parametrize("family", _FAMILIES)
def test_rows_inside_the_policy_window_are_not_judged(
    refreshed_db: str, family: CoverageFamily
) -> None:
    recent = datetime.now(tz=UTC) - timedelta(days=7)
    insert_source_rows(refreshed_db, family, [recent])
    with connect(refreshed_db) as conn:
        parity = compute_coverage_parity(conn, family)

    assert parity.ok
    assert parity.empty_reason is None
    assert parity.windows
    recent_bucket_end = recent + COVERAGE_BUCKET_INTERVAL
    assert recent_bucket_end > parity.boundary
    assert all(w.start < parity.boundary for w in parity.windows)
    assert recent >= parity.boundary


@pytest.mark.parametrize("family", _FAMILIES)
def test_empty_source(ephemeral_db: str, family: CoverageFamily) -> None:
    apply_minute_migrations(ephemeral_db)
    with connect(ephemeral_db) as conn:
        parity = compute_coverage_parity(conn, family)
    assert parity.ok
    assert parity.empty_reason == SOURCE_EMPTY
    assert parity.windows == []


@pytest.mark.parametrize("family", _FAMILIES)
def test_only_recent_history(ephemeral_db: str, family: CoverageFamily) -> None:
    apply_minute_migrations(ephemeral_db)
    insert_source_rows(ephemeral_db, family, [datetime.now(tz=UTC) - timedelta(days=7)])
    with connect(ephemeral_db) as conn:
        parity = compute_coverage_parity(conn, family)
    assert parity.ok
    assert parity.empty_reason == NO_HISTORY
