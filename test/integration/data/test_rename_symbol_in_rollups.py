"""``rename_symbol_in_rollups`` on compressed rollups, as the application role.

Slice 176 D4 / risk-first task 3. This is the first code that writes a rollup's
stored table, four of them compressed, from inside a ``SECURITY DEFINER``
function. If TimescaleDB refuses any of these writes, D4 is wrong.

The migration grants ``EXECUTE`` to ``trading_app``; the fixture grants it to
the throwaway role ``provisioned_roles`` made, because roles are cluster-wide
and the suite never uses ``trading_app``.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from typing import Any

import psycopg
import pytest
from rollup_move_support import (
    CUTOFF_DAY,
    CUTOFF_INSTANT,
    DAILY_END,
    DAILY_START,
    compress_everything,
    compressed_views,
    minute_times,
    refresh_all_views,
    seed_bars,
    view_rows,
    weekdays,
)

from manta_trading.constants import SYMBOL_KEYED_ROLLUP_VIEWS
from manta_trading.market.schema.rename_symbol_rollups_sql import (
    BucketKind,
    view_specs,
)

FUNCTION = "rename_symbol_in_rollups"
CALL = f"SELECT * FROM {FUNCTION}(%s, %s, %s, %s)"
MINUTE_VIEWS = [v for v, kind, _ in view_specs() if kind is BucketKind.MINUTE]


@pytest.fixture
def executable(provisioned_roles: tuple[str, str]) -> None:
    """Grant the throwaway app role what the migration grants ``trading_app``."""
    db_url, app_role = provisioned_roles
    with psycopg.connect(db_url, autocommit=True) as admin:
        admin.execute(
            f"GRANT EXECUTE ON FUNCTION {FUNCTION}(text, text, date, timestamptz) "
            f'TO "{app_role}"'
        )


@pytest.fixture
def seeded(
    provisioned_roles: tuple[str, str], symbol_prefix: str, executable: None
) -> Iterator[tuple[str, str]]:
    """``(X, T)``: X has bars in both tables, every view refreshed, all compressed."""
    db_url, _ = provisioned_roles
    old, new = f"{symbol_prefix}X", f"{symbol_prefix}T"
    with psycopg.connect(db_url, autocommit=True) as admin:
        seed_bars(admin, old, weekdays(DAILY_START, DAILY_END), minute_times())
        refresh_all_views(admin)
        compress_everything(admin)
        assert set(MINUTE_VIEWS) <= compressed_views(admin), "rollups not compressed"
    yield old, new


def _all_rows(conn: psycopg.Connection[Any], symbol: str) -> dict[str, list[Any]]:
    return {view: view_rows(conn, view, symbol) for view in SYMBOL_KEYED_ROLLUP_VIEWS}


def test_rename_without_cutoff_moves_every_view(
    app_conn: psycopg.Connection[Any], seeded: tuple[str, str]
) -> None:
    old, new = seeded
    before = _all_rows(app_conn, old)
    assert all(before[view] for view in SYMBOL_KEYED_ROLLUP_VIEWS), before

    result = app_conn.execute(CALL, (old, new, None, None)).fetchall()

    assert [row[0] for row in result] == list(SYMBOL_KEYED_ROLLUP_VIEWS)
    assert {row[0]: row[1] for row in result} == {
        view: len(rows) for view, rows in before.items()
    }
    assert all(row[2] is None and row[3] is None for row in result)
    assert _all_rows(app_conn, new) == before
    assert _all_rows(app_conn, old) == {view: [] for view in SYMBOL_KEYED_ROLLUP_VIEWS}


def test_application_role_cannot_update_a_stored_table(
    app_conn: psycopg.Connection[Any], seeded: tuple[str, str]
) -> None:
    stored = app_conn.execute(
        "SELECT materialization_hypertable_schema, materialization_hypertable_name "
        "FROM timescaledb_information.continuous_aggregates "
        "WHERE view_name = 'minute_5min_ohlcv'"
    ).fetchone()
    assert stored is not None
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        app_conn.execute(f'UPDATE "{stored[0]}"."{stored[1]}" SET symbol = symbol')


def test_function_lists_exactly_the_symbol_keyed_views(
    app_conn: psycopg.Connection[Any], executable: None
) -> None:
    """A later edit of the constant fails here until a migration re-creates it."""
    row = app_conn.execute(
        f"SELECT pg_get_functiondef('{FUNCTION}(text, text, date, timestamptz)'"
        "::regprocedure)"
    ).fetchone()
    assert row is not None
    listed = re.findall(r"\('(\w+)', '(?:minute|daily)'", row[0])
    # The names appear in both passes of the function body.
    assert listed == list(SYMBOL_KEYED_ROLLUP_VIEWS) * 2


def test_new_symbol_with_rollup_rows_raises_and_changes_nothing(
    app_conn: psycopg.Connection[Any],
    provisioned_roles: tuple[str, str],
    seeded: tuple[str, str],
) -> None:
    old, new = seeded
    with psycopg.connect(provisioned_roles[0], autocommit=True) as admin:
        seed_bars(admin, new, [DAILY_START], [])
        refresh_all_views(admin)
    before = _all_rows(app_conn, old)

    with pytest.raises(psycopg.errors.RaiseException, match="already has rows"):
        app_conn.execute(CALL, (old, new, None, None))

    assert _all_rows(app_conn, old) == before


def _utc_date(moment: datetime) -> date:
    """The connection's time zone is America/Denver; buckets are UTC."""
    return moment.astimezone(UTC).date()


def _bucket_width(view: str) -> timedelta | None:
    return {
        "daily_weekly_ohlcv": timedelta(days=7),
        "minute_coverage": timedelta(days=7),
        "daily_coverage": timedelta(days=7),
    }.get(view)


def test_cutoff_moves_whole_buckets_and_reports_the_straddling_one(
    app_conn: psycopg.Connection[Any], seeded: tuple[str, str]
) -> None:
    """Split: minute buckets before E move whole; a daily bucket moves only if
    every day of it is on or before the cutoff; the bucket holding the cutoff
    day stays under X and is returned."""
    old, new = seeded
    before = _all_rows(app_conn, old)
    cutoff_end = datetime.combine(CUTOFF_DAY, datetime.min.time()).replace(
        tzinfo=CUTOFF_INSTANT.tzinfo
    ) + timedelta(days=1)

    result = {
        row[0]: row
        for row in app_conn.execute(
            CALL, (old, new, CUTOFF_DAY, CUTOFF_INSTANT)
        ).fetchall()
    }

    # Minute rollups, including the 4-hour bucket on the cutoff day.
    for view in MINUTE_VIEWS:
        moved = [r for r in before[view] if r[0] < CUTOFF_INSTANT]
        assert moved, view
        assert view_rows(app_conn, view, new) == moved
        assert view_rows(app_conn, view, old) == [
            r for r in before[view] if r[0] >= CUTOFF_INSTANT
        ]
        assert result[view][1] == len(moved)
        assert result[view][2] is None and result[view][3] is None

    # Quarterly: the whole quarter holds both the cutoff day and later days.
    quarterly = result["daily_quarterly_ohlcv"]
    assert quarterly[1] == 0
    assert _utc_date(quarterly[2]) == date(2015, 1, 1)
    assert _utc_date(quarterly[3]) == date(2015, 4, 1)
    assert (
        view_rows(app_conn, "daily_quarterly_ohlcv", old)
        == before["daily_quarterly_ohlcv"]
    )

    # Monthly: January ends before the cutoff and moves; February holds it.
    monthly = result["daily_monthly_ohlcv"]
    assert monthly[1] == 1
    assert _utc_date(monthly[2]) == date(2015, 2, 1)
    assert _utc_date(monthly[3]) == date(2015, 3, 1)
    assert [
        _utc_date(r[0]) for r in view_rows(app_conn, "daily_monthly_ohlcv", new)
    ] == [date(2015, 1, 1)]

    # Every daily-kind view: moved buckets end on or before the cutoff day's end.
    for view, kind, _ in view_specs():
        if kind is not BucketKind.DAILY:
            continue
        for row in view_rows(app_conn, view, new):
            start = row[0]
            width = _bucket_width(view)
            if width is not None:
                assert start + width <= cutoff_end
    assert _utc_date(result["daily_weekly_ohlcv"][2]) == date(2015, 2, 9)
    assert result["daily_coverage"][2] is not None
    assert result["minute_coverage"][2] is not None
    assert result["daily_coverage"][3] - result["daily_coverage"][2] == timedelta(
        days=7
    )


def test_view_recreated_before_the_call_is_found_by_name(migrated_db: str) -> None:
    """Stored tables are replaced when a view is recreated; the function looks
    the table up at call time (so a grant on the old table would lapse)."""
    stored = (
        "SELECT materialization_hypertable_name FROM "
        "timescaledb_information.continuous_aggregates "
        "WHERE view_name = 'daily_weekly_ohlcv'"
    )
    with psycopg.connect(migrated_db, autocommit=True) as conn:
        seed_bars(conn, "RECX", weekdays(DAILY_START, DAILY_END), [])
        conn.execute(
            "CALL refresh_continuous_aggregate('daily_weekly_ohlcv', NULL, NULL)"
        )
        first_table = conn.execute(stored).fetchone()
        conn.execute("DROP MATERIALIZED VIEW daily_weekly_ohlcv")
        conn.execute(
            "CREATE MATERIALIZED VIEW daily_weekly_ohlcv "
            "WITH (timescaledb.continuous) AS "
            "SELECT time_bucket('1 week', time) AS time_bucket, symbol, "
            "FIRST(open, time) AS open, MAX(high) AS high, MIN(low) AS low, "
            "LAST(close, time) AS close, SUM(volume) AS volume, "
            "COUNT(*) AS day_count FROM daily_ohlcv "
            "GROUP BY time_bucket, symbol WITH NO DATA"
        )
        refresh_all_views(conn)
        assert conn.execute(stored).fetchone() != first_table
        before = view_rows(conn, "daily_weekly_ohlcv", "RECX")
        assert before

        conn.execute(CALL, ("RECX", "RECT", None, None))

        assert view_rows(conn, "daily_weekly_ohlcv", "RECT") == before
        assert view_rows(conn, "daily_weekly_ohlcv", "RECX") == []
