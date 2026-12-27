"""Integration tests for the data_status view (slice 142).

Each test seeds a throwaway database with the full migration chain.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import psycopg
import pytest
from psycopg.rows import dict_row

_TEST_SYMBOL = "ZZZSTAT"
_TEST_CALENDAR = "ZZZSTAT_CAL"
_TEST_PROVIDER = "test_provider_142"


def _seed(conn) -> None:
    """Seed instruments + trading_calendar + acquisition_state for the test symbol."""
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO trading_calendars "
            "(calendar_id, exchange_name, timezone, market_open, market_close, "
            " holidays_seeded_through) "
            "VALUES (%s, 'TEST', 'UTC', '09:30', '16:00', '2099-12-31') "
            "ON CONFLICT (calendar_id) DO NOTHING",
            (_TEST_CALENDAR,),
        )
        cur.execute(
            "INSERT INTO instruments "
            "(canonical_id, symbol, asset_class, venue, "
            "trading_calendar_id, eodhd_type, eodhd_exchange, delisted_at_eodhd) "
            "VALUES (%s, %s, 'equity', 'TEST', %s, 'Common Stock', 'TEST', FALSE) "
            "ON CONFLICT (canonical_id) DO NOTHING",
            (f"{_TEST_SYMBOL}.TEST", _TEST_SYMBOL, _TEST_CALENDAR),
        )


def _query_health(conn, granularity: str) -> str | None:
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            "SELECT health FROM data_status WHERE symbol = %s AND granularity = %s",
            (_TEST_SYMBOL, granularity),
        )
        row = cur.fetchone()
    return row["health"] if row else None


@pytest.fixture
def conn(migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    with psycopg.connect(migrated_db) as connection:
        _seed(connection)
        connection.commit()
        yield connection


class TestDataStatusHealthRules:
    def test_no_acquisition_state_yields_stale(
        self, conn: psycopg.Connection[Any]
    ) -> None:
        health_daily = _query_health(conn, "daily")
        health_minute = _query_health(conn, "minute")
        assert health_daily == "STALE"
        assert health_minute == "STALE"

    def test_recent_attempt_no_gaps_yields_ok(
        self, conn: psycopg.Connection[Any]
    ) -> None:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO acquisition_state "
                "(symbol, granularity, provider, last_attempt_ts, "
                "last_attempt_outcome) "
                "VALUES (%s, 'daily', %s, NOW(), 'success')",
                (_TEST_SYMBOL, _TEST_PROVIDER),
            )
        conn.commit()
        health = _query_health(conn, "daily")
        assert health == "OK"

    def test_unknown_gap_yields_gaps(self, conn: psycopg.Connection[Any]) -> None:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO acquisition_state "
                "(symbol, granularity, provider, last_attempt_ts, "
                "last_attempt_outcome) "
                "VALUES (%s, 'daily', %s, NOW(), 'success')",
                (_TEST_SYMBOL, _TEST_PROVIDER),
            )
            cur.execute(
                "INSERT INTO data_gaps "
                "(symbol, granularity, gap_start, gap_end, fetch_status, "
                "attempt_count) "
                "VALUES (%s, 'daily', "
                "NOW() - INTERVAL '1 day', NOW(), 'UNKNOWN', 0)",
                (_TEST_SYMBOL,),
            )
        conn.commit()
        health = _query_health(conn, "daily")
        assert health == "GAPS"

    def test_retry_exhausted_yields_failed(self, conn: psycopg.Connection[Any]) -> None:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO acquisition_state "
                "(symbol, granularity, provider, last_attempt_ts, "
                "last_attempt_outcome) "
                "VALUES (%s, 'daily', %s, NOW(), 'success')",
                (_TEST_SYMBOL, _TEST_PROVIDER),
            )
            cur.execute(
                "INSERT INTO data_gaps "
                "(symbol, granularity, gap_start, gap_end, fetch_status, "
                "attempt_count) "
                "VALUES (%s, 'daily', "
                "NOW() - INTERVAL '1 day', NOW(), 'RETRY_EXHAUSTED', 5)",
                (_TEST_SYMBOL,),
            )
        conn.commit()
        health = _query_health(conn, "daily")
        assert health == "FAILED"

    def test_attempt_before_the_last_walk_yields_stale(
        self, conn: psycopg.Connection[Any]
    ) -> None:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO acquisition_state "
                "(symbol, granularity, provider, last_attempt_ts, "
                "last_attempt_outcome) "
                "VALUES (%s, 'daily', %s, "
                "NOW() - INTERVAL '7 days', 'success')",
                (_TEST_SYMBOL, _TEST_PROVIDER),
            )
            cur.execute(
                "INSERT INTO pass_runs (run_id, pass, hostname, pid, "
                "walk_anchor_at, started_at, ended_at, outcome) "
                "VALUES (gen_random_uuid(), 'daily', 'testhost', 1, "
                "NOW() - INTERVAL '1 day', NOW() - INTERVAL '1 day', NOW(), "
                "'COMPLETE')"
            )
        conn.commit()
        health = _query_health(conn, "daily")
        assert health == "STALE"
