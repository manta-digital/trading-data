"""The job that refreshes the rollups of loaded sessions (slice 180 D9).

The tests run it with ``run_job`` on a connection of their own. The scheduler's
first run is ten minutes after the migration, long after these are done.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from typing import Any

import psycopg
import pytest
from alpaca_minutes_support import add_minute_bar, compress_minutes

from manta_trading.constants import (
    GRANULARITY_SOURCE,
    MINUTE_CAGG_BUCKET_WIDTH,
    MINUTE_COVERAGE_VIEW,
    MINUTE_OHLCV_TABLE,
    OffTape,
)
from manta_trading.market.maintenance.coverage_jobs import coverage_repair_lock
from manta_trading.market.schema.minute_rollup_refresh_sql import (
    REFRESH_JOB_INTERVAL,
    REFRESH_PROCEDURE,
    minute_rollup_refresh_sql,
)

OLD = date(2026, 10, 6)
"""A Tuesday no refresh policy looks back to."""


@pytest.fixture
def conn(migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    with psycopg.connect(migrated_db, autocommit=True) as connection:
        yield connection


def job_id(conn: psycopg.Connection[Any]) -> int:
    [(found,)] = conn.execute(
        "SELECT job_id FROM timescaledb_information.jobs WHERE proc_name = %s",
        (REFRESH_PROCEDURE,),
    ).fetchall()
    return int(found)


def run_refresh(conn: psycopg.Connection[Any]) -> None:
    conn.execute(f"CALL run_job({job_id(conn)})")  # type: ignore[call-overload]


def publish(
    conn: psycopg.Connection[Any],
    session: date,
    *,
    status: str = "loaded",
    symbol: str = "ABC",
) -> list[datetime]:
    """Two bars and an off-tape one, and the session's ledger row; their times."""
    start = datetime(session.year, session.month, session.day, 14, 30, tzinfo=UTC)
    times = [start, start + timedelta(minutes=1), start + timedelta(minutes=2)]
    for when, mask in zip(times, (0, 0, OffTape.ALL), strict=True):
        add_minute_bar(conn, symbol, when, provider="alpaca", off_tape=int(mask))
    conn.execute(
        "INSERT INTO minute_session_loads (session_date, status, provider,"
        " span_start, span_end, symbols, symbols_kept, bars, published_at)"
        " VALUES (%s, %s, 'alpaca', %s, %s, 1, 0, 3, clock_timestamp())",
        (
            session,
            status,
            start.replace(hour=1, minute=0),
            start.replace(hour=1, minute=0) + timedelta(days=1),
        ),
    )
    return times


def stamped(conn: psycopg.Connection[Any]) -> dict[date, bool]:
    return dict(
        conn.execute(
            "SELECT session_date, rollups_refreshed_at IS NOT NULL"
            " FROM minute_session_loads"
        ).fetchall()
    )


def coverage(conn: psycopg.Connection[Any]) -> int:
    row = conn.execute(
        f"SELECT coalesce(sum(bars), 0)::int FROM {MINUTE_COVERAGE_VIEW}"  # noqa: S608
    ).fetchone()
    assert row is not None
    return int(row[0])


def test_an_old_session_reaches_every_view(conn: psycopg.Connection[Any]) -> None:
    times = publish(conn, OLD, status="replaced")
    # As in production, where a session this old lies in a compressed chunk.
    compress_minutes(conn)
    run_refresh(conn)

    for granularity, width in MINUTE_CAGG_BUCKET_WIDTH.items():
        view = GRANULARITY_SOURCE[granularity]
        assert view != MINUTE_OHLCV_TABLE
        rows = conn.execute(
            f"SELECT time_bucket, volume, minute_count FROM {view}"  # noqa: S608
        ).fetchall()
        epoch = datetime(2000, 1, 3, tzinfo=UTC)
        bucket = times[0] - (times[0] - epoch) % width
        # The minute without a real price counts as a minute, not in the volume.
        assert rows == [(bucket, 200, 3)], view
    assert coverage(conn) == 3
    assert stamped(conn) == {OLD: True}


def test_the_open_week_gets_each_session(conn: psycopg.Connection[Any]) -> None:
    today = datetime.now(UTC).date()
    monday = today - timedelta(days=today.weekday())
    publish(conn, monday)
    run_refresh(conn)
    assert coverage(conn) == 3

    publish(conn, monday + timedelta(days=1))
    run_refresh(conn)
    assert coverage(conn) == 6
    assert all(stamped(conn).values())


def test_a_repair_goes_first(conn: psycopg.Connection[Any], migrated_db: str) -> None:
    publish(conn, OLD)
    with psycopg.connect(migrated_db, autocommit=True) as repair:
        with coverage_repair_lock(repair, MINUTE_COVERAGE_VIEW):
            run_refresh(conn)
            assert (stamped(conn), coverage(conn)) == ({OLD: False}, 0)
        run_refresh(conn)
        assert (stamped(conn), coverage(conn)) == ({OLD: True}, 3)
        # The job released it.
        with coverage_repair_lock(repair, MINUTE_COVERAGE_VIEW):
            pass


@pytest.mark.parametrize("view", ["minute_hourly_ohlcv", MINUTE_COVERAGE_VIEW])
def test_a_paused_policy(
    conn: psycopg.Connection[Any], migrated_db: str, view: str
) -> None:
    publish(conn, OLD)
    schedule = (
        "SELECT alter_job(job_id, scheduled => %s)"
        " FROM timescaledb_information.jobs WHERE hypertable_name = %s"
        " AND proc_name = 'policy_refresh_continuous_aggregate'"
    )
    conn.execute(schedule, (False, view))
    run_refresh(conn)
    assert (stamped(conn), coverage(conn)) == ({OLD: False}, 0)

    conn.execute(schedule, (True, view))
    with psycopg.connect(migrated_db, autocommit=True) as other:
        run_refresh(other)  # works only if the first run released its lock
    assert stamped(conn) == {OLD: True}


def test_published_again_during_the_refresh(
    conn: psycopg.Connection[Any], migrated_db: str
) -> None:
    publish(conn, OLD)
    failures: list[BaseException] = []

    def run() -> None:
        try:
            with psycopg.connect(migrated_db, autocommit=True) as job:
                run_refresh(job)
        except psycopg.Error as exc:
            failures.append(exc)  # reported by the assertion below

    thread = threading.Thread(target=run)
    with psycopg.connect(migrated_db) as again:
        # The row's lock stops the job at its stamp, after all five views.
        again.execute("SELECT 1 FROM minute_session_loads FOR UPDATE")
        thread.start()
        deadline = time.monotonic() + 30
        while coverage(conn) != 3 and time.monotonic() < deadline:
            time.sleep(0.05)
        again.execute("UPDATE minute_session_loads SET published_at = now()")
    thread.join()
    assert failures == []
    assert (stamped(conn), coverage(conn)) == ({OLD: False}, 3)

    run_refresh(conn)
    assert stamped(conn) == {OLD: True}


def test_a_kept_session_is_ignored(conn: psycopg.Connection[Any]) -> None:
    publish(conn, OLD, status="kept")
    run_refresh(conn)
    assert (stamped(conn), coverage(conn)) == ({OLD: False}, 0)


def test_the_migration_adds_one_job(conn: psycopg.Connection[Any]) -> None:
    conn.execute(minute_rollup_refresh_sql())  # type: ignore[call-overload]
    [(interval, wait)] = conn.execute(
        "SELECT schedule_interval, next_start - now()"
        " FROM timescaledb_information.jobs WHERE proc_name = %s",
        (REFRESH_PROCEDURE,),
    ).fetchall()
    assert interval == REFRESH_JOB_INTERVAL
    assert timedelta(minutes=5) < wait <= REFRESH_JOB_INTERVAL


def test_the_application_role_has_no_part_in_it(
    app_conn: psycopg.Connection[Any],
) -> None:
    job = job_id(app_conn)
    for statement in (
        f"SELECT alter_job({job}, scheduled => false)",
        f"CALL {REFRESH_PROCEDURE}({job}, NULL)",
    ):
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            app_conn.execute(statement)  # type: ignore[call-overload]
