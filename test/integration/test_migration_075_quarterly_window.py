"""Migration 075 on a database whose quarterly policy has the old window (#103)."""

from __future__ import annotations

from datetime import timedelta

import psycopg
from psycopg_pool import ConnectionPool

from manta_trading.constants import DAILY_QUARTERLY_REFRESH_START_OFFSET
from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS
from manta_trading.market.schema.runner import apply_migrations

_ID = "075_daily_quarterly_refresh_window"
_INDEX = next(i for i, m in enumerate(MINUTE_MIGRATIONS) if m["id"] == _ID)
_POLICY = (
    " FROM timescaledb_information.jobs WHERE hypertable_name = 'daily_quarterly_ohlcv'"
    " AND proc_name = 'policy_refresh_continuous_aggregate'"
)


def _policy(conn: psycopg.Connection) -> tuple[int, timedelta, timedelta]:
    row = conn.execute(
        "SELECT job_id, (config->>'start_offset')::interval,"
        f" (config->>'end_offset')::interval{_POLICY}"
    ).fetchone()
    assert row is not None
    return row


def test_the_old_window_is_widened_in_place(ephemeral_db: str) -> None:
    with ConnectionPool(ephemeral_db, min_size=1, max_size=2) as pool:
        apply_migrations(pool, MINUTE_MIGRATIONS[:_INDEX])
        with pool.connection() as conn:
            conn.execute(
                "SELECT alter_job(job_id, config =>"
                " jsonb_set(config, '{start_offset}', '\"270 days\"'))" + _POLICY
            )
            job, start, end = _policy(conn)
        assert (start, end) == (timedelta(days=270), timedelta(days=90))

        apply_migrations(pool, MINUTE_MIGRATIONS)

        with pool.connection() as conn:
            assert _policy(conn) == (job, DAILY_QUARTERLY_REFRESH_START_OFFSET, end)
