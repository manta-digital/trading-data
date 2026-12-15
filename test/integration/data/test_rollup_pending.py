"""The pending-bucket delete rule, as the application role (slice 176 D4)."""

from __future__ import annotations

from datetime import date
from typing import Any

import psycopg
from rollup_move_support import (
    daily_time,
    refresh_all_views,
    seed_bars,
    view_rows,
)

from manta_trading.data.universe.rollup_pending import (
    clear_refreshed_pending,
    list_pending,
    record_pending_bucket,
)

VIEW = "daily_weekly_ohlcv"


def test_pending_rows_are_deleted_only_once_the_bucket_is_refreshed(
    app_conn: psycopg.Connection[Any],
    provisioned_roles: tuple[str, str],
    symbol_prefix: str,
) -> None:
    old, new = f"{symbol_prefix}X", f"{symbol_prefix}T"
    refreshed_day, unrefreshed_day = date(2015, 1, 6), date(2015, 3, 3)
    with psycopg.connect(provisioned_roles[0], autocommit=True) as admin:
        seed_bars(admin, new, [refreshed_day], [])
        refresh_all_views(admin)
    (bucket,) = [row[0] for row in view_rows(app_conn, VIEW, new)]
    stale_start = daily_time(unrefreshed_day)

    record_pending_bucket(
        app_conn,
        view_name=VIEW,
        bucket_start=bucket,
        bucket_end=bucket.replace(day=bucket.day + 7),
        old_symbol=old,
        new_symbol=new,
    )
    record_pending_bucket(
        app_conn,
        view_name=VIEW,
        bucket_start=stale_start,
        bucket_end=stale_start.replace(day=10),
        old_symbol=old,
        new_symbol=new,
    )

    remaining = clear_refreshed_pending(app_conn)

    assert [p.bucket_start for p in remaining] == [stale_start]
    assert [p.bucket_start for p in list_pending(app_conn) if p.new_symbol == new] == [
        stale_start
    ]
    # Recording the same bucket again changes nothing.
    record_pending_bucket(
        app_conn,
        view_name=VIEW,
        bucket_start=stale_start,
        bucket_end=stale_start.replace(day=10),
        old_symbol=old,
        new_symbol=new,
    )
    assert len([p for p in list_pending(app_conn) if p.new_symbol == new]) == 1
    app_conn.execute("DELETE FROM rollup_refresh_pending WHERE new_symbol = %s", (new,))
