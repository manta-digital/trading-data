"""Rollup buckets still holding a moved ticker's old and new company (176 D4).

``rename_symbol_in_rollups`` cannot split the bucket that holds both companies;
only a refresh of that bucket can. ``move_history`` records such a bucket in
``rollup_refresh_pending``, and :func:`clear_refreshed_pending` is the one rule
that decides a row is done: the view has a row for ``new_symbol`` at
``bucket_start``. The update run and ``caggs refresh --pending`` both call it.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

import psycopg
from psycopg import sql

from manta_trading.constants import SYMBOL_KEYED_ROLLUP_VIEWS


@dataclass(frozen=True)
class PendingBucket:
    """One ``rollup_refresh_pending`` row."""

    view_name: str
    bucket_start: datetime
    bucket_end: datetime
    old_symbol: str
    new_symbol: str
    recorded_at: datetime


_COLUMNS = "view_name, bucket_start, bucket_end, old_symbol, new_symbol, recorded_at"


def record_pending_bucket(
    conn: psycopg.Connection[Any],
    *,
    view_name: str,
    bucket_start: datetime,
    bucket_end: datetime,
    old_symbol: str,
    new_symbol: str,
) -> PendingBucket:
    """Record a bucket awaiting refresh; recording it twice changes nothing."""
    row = conn.execute(
        "INSERT INTO rollup_refresh_pending "
        "(view_name, bucket_start, bucket_end, old_symbol, new_symbol) "
        "VALUES (%s, %s, %s, %s, %s) "
        "ON CONFLICT (view_name, bucket_start, new_symbol) DO UPDATE "
        "SET recorded_at = rollup_refresh_pending.recorded_at "
        f"RETURNING {_COLUMNS}",
        (view_name, bucket_start, bucket_end, old_symbol, new_symbol),
    ).fetchone()
    assert row is not None
    return PendingBucket(*row)


def list_pending(conn: psycopg.Connection[Any]) -> list[PendingBucket]:
    """Every pending row, oldest recorded first."""
    rows = conn.execute(
        f"SELECT {_COLUMNS} FROM rollup_refresh_pending "  # noqa: S608
        "ORDER BY recorded_at, view_name, bucket_start"
    ).fetchall()
    return [PendingBucket(*row) for row in rows]


def clear_refreshed_pending(conn: psycopg.Connection[Any]) -> list[PendingBucket]:
    """Delete each pending row whose bucket has been refreshed; return the rest.

    A bucket is refreshed exactly when its view has a row for ``new_symbol`` at
    ``bucket_start``: the rename left no such row, and the refresh writes one
    from the moved bars. Runs in the caller's transaction.
    """
    remaining: list[PendingBucket] = []
    for pending in list_pending(conn):
        if pending.view_name not in SYMBOL_KEYED_ROLLUP_VIEWS:
            raise ValueError(
                f"rollup_refresh_pending names unknown view {pending.view_name!r}"
            )
        refreshed = conn.execute(
            sql.SQL(
                "SELECT EXISTS (SELECT 1 FROM {view} "
                "WHERE symbol = %s AND time_bucket = %s)"
            ).format(view=sql.Identifier(pending.view_name)),
            (pending.new_symbol, pending.bucket_start),
        ).fetchone()
        if refreshed is not None and refreshed[0]:
            conn.execute(
                "DELETE FROM rollup_refresh_pending "
                "WHERE view_name = %s AND bucket_start = %s AND new_symbol = %s",
                (pending.view_name, pending.bucket_start, pending.new_symbol),
            )
        else:
            remaining.append(pending)
    return remaining
