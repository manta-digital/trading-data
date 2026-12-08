"""Migration 069: old daily bars reach ``daily_coverage`` without a repair.

The daily pass inserts whatever old bars the provider newly publishes. The
hourly policy looks back 365 days, so before 069 those bars stranded coverage
until someone ran ``repair-coverage``. Runs against throwaway databases.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import psycopg
import pytest
from coverage_fixtures import (
    STRANDED_SYMBOL,
    connect,
    insert_source_rows,
    refresh_coverage,
    seed_coverage_history,
    strand_one_window,
)

from manta_trading.constants import COVERAGE_BUCKET_INTERVAL, DAILY_COVERAGE_VIEW
from manta_trading.market.maintenance.cagg_freshness import _read_refresh_job
from manta_trading.market.maintenance.cagg_repair import PROC_REFRESH
from manta_trading.market.maintenance.coverage_parity import (
    compute_coverage_parity,
    coverage_boundary,
)
from manta_trading.market.maintenance.coverage_rebuild import CoverageFamily

_DAILY = CoverageFamily.DAILY


def _history_jobs(conn: psycopg.Connection[Any]) -> list[int]:
    rows = conn.execute(
        "SELECT job_id FROM timescaledb_information.jobs "
        "WHERE hypertable_name = %s AND proc_name = %s "
        "AND config->>'start_offset' IS NULL",
        (DAILY_COVERAGE_VIEW, PROC_REFRESH),
    ).fetchall()
    return [int(r["job_id"]) for r in rows]


@pytest.mark.parametrize("where", ["deep history", "bucket at the 365-day line"])
def test_history_policy_heals_old_bars(migrated_db: str, where: str) -> None:
    seed_coverage_history(migrated_db)
    edge = coverage_boundary(_DAILY, datetime.now(UTC)) - COVERAGE_BUCKET_INTERVAL
    # A bar past the edge bucket, so coverage is materialized through it.
    insert_source_rows(migrated_db, _DAILY, [edge + timedelta(days=9)])
    refresh_coverage(migrated_db)
    if where == "deep history":
        strand_one_window(migrated_db, _DAILY)
    else:
        insert_source_rows(
            migrated_db, _DAILY, [edge + timedelta(hours=12)], STRANDED_SYMBOL
        )

    with connect(migrated_db) as conn:
        assert not compute_coverage_parity(conn, _DAILY).ok
        (job_id,) = _history_jobs(conn)
        conn.execute("CALL run_job(%s)", (job_id,))
        assert compute_coverage_parity(conn, _DAILY).ok


def test_reapply_adds_no_second_history_policy(migrated_db: str) -> None:
    from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS

    (migration,) = [m for m in MINUTE_MIGRATIONS if m["id"].startswith("069_")]
    with connect(migrated_db) as conn:
        conn.execute(migration["sql"])
        assert len(_history_jobs(conn)) == 1


def test_freshness_reads_the_recent_policy(migrated_db: str) -> None:
    with psycopg.connect(migrated_db, autocommit=True) as conn:
        job = _read_refresh_job(conn, DAILY_COVERAGE_VIEW)
    assert job is not None
    assert job.start_offset is not None
