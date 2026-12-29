"""Migration 076: a changed old daily bar reaches the longer bars (issue #109)."""

from __future__ import annotations

import psycopg
import pytest
from psycopg_pool import ConnectionPool

from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS
from manta_trading.market.schema.runner import apply_migrations

VIEWS = ("daily_weekly_ohlcv", "daily_monthly_ohlcv", "daily_quarterly_ohlcv")


@pytest.mark.parametrize("view", VIEWS)
def test_an_old_correction_is_refreshed(ephemeral_db: str, view: str) -> None:
    with ConnectionPool(ephemeral_db, min_size=1, max_size=2) as pool:
        apply_migrations(pool, MINUTE_MIGRATIONS)
        apply_migrations(pool, MINUTE_MIGRATIONS)
    with psycopg.connect(ephemeral_db, autocommit=True) as conn:
        windows = conn.execute(
            "SELECT job_id, config->>'start_offset',"
            " (config->>'end_offset')::interval,"
            " (config->>'start_offset')::interval FROM timescaledb_information.jobs"
            " WHERE hypertable_name = %s"
            " AND proc_name = 'policy_refresh_continuous_aggregate'"
            " ORDER BY config->>'start_offset' NULLS FIRST",
            (view,),
        ).fetchall()
        assert len(windows) == 2
        (history, start, end, _), (_, _, _, recent_start) = windows
        assert start is None
        assert end == recent_start

        conn.execute(
            "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume)"
            " VALUES ('2020-02-05+00', 'IP', 45, 46, 44, 45, 100)"
        )
        conn.execute("CALL run_job(%s)", (history,))
        conn.execute("UPDATE daily_ohlcv SET close = 40.96")
        conn.execute("CALL run_job(%s)", (history,))
        row = conn.execute(f"SELECT close::float8 FROM {view}").fetchone()  # noqa: S608
        assert row == (40.96,)
