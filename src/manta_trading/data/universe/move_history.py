"""Move one reused ticker's stored data to its ``_old`` symbol (slice 176 D3).

``move_history`` renames the symbol in place, in one transaction per ticker,
on the application connection. A *rename* (no cutoff) moves everything stored
under ``X``; a *split* moves what the old company stored through the cutoff day
``C`` and leaves the current holder's later rows under ``X``.

The caller owns the connection: it must be idle (no open transaction) and hold
no advisory lock, so the sorted multi-lock path below is the only lock path.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from enum import StrEnum
from typing import Any

import psycopg
from psycopg import sql

from manta_trading.constants import (
    DAILY_OHLCV_TABLE,
    MINUTE_OHLCV_TABLE,
    SYMBOL_KEYED_ROLLUP_VIEWS,
    SYMBOL_MOVE_STATEMENT_TIMEOUT,
    SYMBOL_MOVED_TABLES,
    CycleGranularity,
)
from manta_trading.data.base.instrument_registry import insert_instrument_rows
from manta_trading.data.eodhd_ticker import with_exchange
from manta_trading.data.locking import try_advisory_lock
from manta_trading.data.universe.rebuild import build_upsert_rows
from manta_trading.data.universe.rollup_pending import (
    PendingBucket,
    record_pending_bucket,
)

_INSTRUMENTS = "instruments"
_ACQUISITION_STATE = "acquisition_state"


class MoveKind(StrEnum):
    """What a move takes from the old symbol."""

    RENAME = "rename"
    """Everything moves and the instrument row is renamed."""

    SPLIT = "split"
    """Data through the cutoff day moves; the symbol keeps its row."""


@dataclass(frozen=True)
class TickerMove:
    """One decided move of ``old_symbol``'s stored data to ``new_symbol``."""

    old_symbol: str
    new_symbol: str
    cutoff_day: date | None
    """The twin's last bar date; None for a rename."""
    kind: MoveKind
    twin_row: dict[str, Any]
    """The twin's filtered EODHD list row; a split inserts the twin's
    instrument row from it."""

    def __post_init__(self) -> None:
        if (self.kind is MoveKind.RENAME) != (self.cutoff_day is None):
            raise ValueError(f"{self.kind} move has cutoff_day {self.cutoff_day!r}")


class MoveLockUnavailableError(Exception):
    """A ``(symbol, granularity)`` lock was held elsewhere; the ticker is pending."""


@dataclass
class MoveReport:
    """What one move changed, for the run report."""

    table_rows: dict[str, int] = field(default_factory=dict)
    view_rows: dict[str, int] = field(default_factory=dict)
    pending: list[PendingBucket] = field(default_factory=list)


#: Which rows of each moved table a split takes. ``%(cutoff_day)s`` is the
#: cutoff date and ``%(cutoff_instant)s`` the midnight ending that day in the
#: instrument's calendar time zone. Daily bars sit at 00:00 UTC, so dates are
#: compared in UTC whatever the session's time zone.
_SPLIT_PREDICATES: dict[str, str] = {
    DAILY_OHLCV_TABLE: "(time AT TIME ZONE 'UTC')::date <= %(cutoff_day)s",
    MINUTE_OHLCV_TABLE: "time < %(cutoff_instant)s",
    "splits": "ex_date <= %(cutoff_day)s",
    "dividends": "ex_date <= %(cutoff_day)s",
    "universe_members": "added_date <= %(cutoff_day)s",
    "data_gaps": (
        "CASE WHEN granularity = %(daily)s "
        "THEN (gap_end AT TIME ZONE 'UTC')::date <= %(cutoff_day)s "
        "ELSE gap_end <= %(cutoff_instant)s END"
    ),
}

_TABLES_WITH_PREDICATE = set(_SPLIT_PREDICATES) | {_ACQUISITION_STATE, _INSTRUMENTS}
if _TABLES_WITH_PREDICATE != set(SYMBOL_MOVED_TABLES):
    raise RuntimeError(
        "move_history has no rule for "
        f"{sorted(set(SYMBOL_MOVED_TABLES) ^ _TABLES_WITH_PREDICATE)}"
    )

#: The raw table a rollup view is built from, for "did rows move into this
#: bucket". The minute coverage view reads the minute 4h rollup of minute bars.
_VIEW_SOURCE: dict[str, str] = {
    view: MINUTE_OHLCV_TABLE if view.startswith("minute_") else DAILY_OHLCV_TABLE
    for view in SYMBOL_KEYED_ROLLUP_VIEWS
}


def _lock_order(move: TickerMove) -> list[tuple[str, str]]:
    """Both symbols at both granularities, in sorted ``(symbol, granularity)``
    order. ``T`` is included because rows are written under it. The daemon
    takes these locks at ``str(CycleGranularity)`` values, never at the
    ``Granularity`` request tokens."""
    return sorted(
        (symbol, str(granularity))
        for symbol in (move.old_symbol, move.new_symbol)
        for granularity in (CycleGranularity.DAILY, CycleGranularity.MINUTE)
    )


def _take_locks(conn: psycopg.Connection[Any], move: TickerMove) -> None:
    """Try-lock every ``(symbol, granularity)``; any miss aborts the move.

    ``try_advisory_lock`` never asserts a single held lock, which the daemon's
    ``advisory_lock`` does. The locks are transaction-level and end with it.
    """
    for symbol, granularity in _lock_order(move):
        with try_advisory_lock(conn, symbol, granularity) as acquired:
            if not acquired:
                raise MoveLockUnavailableError(
                    f"lock for ({symbol!r}, {granularity!r}) is held elsewhere"
                )


def _set_transaction_limits(
    conn: psycopg.Connection[Any], statement_timeout: timedelta
) -> None:
    """Both bar tables are compressed and segmented by symbol; one symbol's
    minute history exceeds the default decompression limit of 100,000 rows."""
    conn.execute(
        "SELECT set_config('statement_timeout', %s, true), "
        "set_config('timescaledb.max_tuples_decompressed_per_dml_transaction', "
        "'0', true)",
        (f"{int(statement_timeout.total_seconds() * 1000)}ms",),
    )


def _instrument_of(conn: psycopg.Connection[Any], symbol: str) -> dict[str, Any]:
    """The one ``instruments`` row for ``symbol`` with its calendar time zone."""
    rows = conn.execute(
        "SELECT i.instrument_id, i.venue, tc.timezone "
        "FROM instruments i "
        "LEFT JOIN trading_calendars tc ON tc.calendar_id = i.trading_calendar_id "
        "WHERE i.symbol = %s",
        (symbol,),
    ).fetchall()
    if len(rows) != 1:
        raise ValueError(
            f"expected one instruments row for {symbol!r}, got {len(rows)}"
        )
    instrument_id, venue, timezone = rows[0]
    return {"instrument_id": instrument_id, "venue": venue, "timezone": timezone}


def _cutoff_instant(
    conn: psycopg.Connection[Any], cutoff_day: date, timezone: str | None
) -> datetime:
    """The midnight that ends ``cutoff_day`` in the instrument's calendar zone.

    The old company's last post-market session runs past 00:00 UTC, so a UTC
    boundary would leave its evening bars behind.
    """
    if timezone is None:
        raise ValueError("instrument has no trading calendar time zone")
    row = conn.execute(
        "SELECT ((%s::date + 1)::timestamp AT TIME ZONE %s)", (cutoff_day, timezone)
    ).fetchone()
    assert row is not None
    instant: datetime = row[0]
    return instant


def _move_tables(
    conn: psycopg.Connection[Any],
    move: TickerMove,
    cutoff_instant: datetime | None,
) -> dict[str, int]:
    """Rename the symbol in each moved table except ``instruments``."""
    params: dict[str, Any] = {
        "new": move.new_symbol,
        "old": move.old_symbol,
        "cutoff_day": move.cutoff_day,
        "cutoff_instant": cutoff_instant,
        "daily": str(CycleGranularity.DAILY),
    }
    counts: dict[str, int] = {}
    for table in SYMBOL_MOVED_TABLES:
        if table == _INSTRUMENTS:
            continue
        if move.kind is MoveKind.SPLIT and table == _ACQUISITION_STATE:
            continue  # T's state is written when the daily pass fetches T
        where: sql.Composable = sql.SQL("symbol = %(old)s")
        if move.kind is MoveKind.SPLIT:
            where = sql.SQL("{} AND ({})").format(
                where, sql.SQL(_SPLIT_PREDICATES[table])
            )
        cur = conn.execute(
            sql.SQL("UPDATE {table} SET symbol = %(new)s WHERE {where}").format(
                table=sql.Identifier(table), where=where
            ),
            params,
        )
        counts[table] = cur.rowcount
    return counts


def _move_rollups(
    conn: psycopg.Connection[Any],
    move: TickerMove,
    cutoff_instant: datetime | None,
) -> tuple[dict[str, int], list[PendingBucket]]:
    """Rename in the rollups; record each straddling bucket that now holds
    moved rows (only a refresh of that bucket separates the two companies)."""
    rows = conn.execute(
        "SELECT view_name, rows_renamed, cutoff_bucket_start, cutoff_bucket_end "
        "FROM rename_symbol_in_rollups(%s, %s, %s, %s)",
        (move.old_symbol, move.new_symbol, move.cutoff_day, cutoff_instant),
    ).fetchall()
    counts: dict[str, int] = {}
    pending: list[PendingBucket] = []
    for view, renamed, bucket_start, bucket_end in rows:
        counts[view] = renamed
        if bucket_start is None:
            continue
        moved_into = conn.execute(
            sql.SQL(
                "SELECT EXISTS (SELECT 1 FROM {source} "
                "WHERE symbol = %s AND time >= %s AND time < %s)"
            ).format(source=sql.Identifier(_VIEW_SOURCE[view])),
            (move.new_symbol, bucket_start, bucket_end),
        ).fetchone()
        if moved_into is None or not moved_into[0]:
            continue
        pending.append(
            record_pending_bucket(
                conn,
                view_name=view,
                bucket_start=bucket_start,
                bucket_end=bucket_end,
                old_symbol=move.old_symbol,
                new_symbol=move.new_symbol,
            )
        )
    return counts, pending


def _move_instrument(
    conn: psycopg.Connection[Any], move: TickerMove, old: dict[str, Any]
) -> int:
    """Write ``instruments`` (and, for a split, clamp ``X``'s gaps to its new
    start). Returns the number of ``instruments`` rows written."""
    if move.kind is MoveKind.RENAME:
        conn.execute(
            "UPDATE instruments SET symbol = %s, canonical_id = %s, "
            "delisted_at_eodhd = TRUE, updated_at = NOW() WHERE instrument_id = %s",
            (
                move.new_symbol,
                with_exchange(move.new_symbol, old["venue"]),
                old["instrument_id"],
            ),
        )
        return 1

    twin_rows = build_upsert_rows([move.twin_row], {})
    if not twin_rows[0]["delisted_at_eodhd"]:
        raise ValueError(f"twin {move.new_symbol!r} is not in EODHD's delisted list")
    with conn.cursor() as cur:
        insert_instrument_rows(cur, twin_rows)
    # X's remaining history starts where the current holder's does; the
    # architecture stores no gap range before a symbol's start.
    conn.execute(
        "UPDATE instruments SET first_listing_date = NULL, updated_at = NOW(), "
        "first_data_date = (SELECT min((time AT TIME ZONE 'UTC')::date) "
        "FROM daily_ohlcv WHERE symbol = %(old)s) "
        "WHERE instrument_id = %(id)s",
        {"old": move.old_symbol, "id": old["instrument_id"]},
    )
    start = (
        "(SELECT first_data_date::timestamp AT TIME ZONE 'UTC' "
        "FROM instruments WHERE instrument_id = %(id)s)"
    )
    params = {"old": move.old_symbol, "id": old["instrument_id"]}
    conn.execute(
        f"DELETE FROM data_gaps WHERE symbol = %(old)s AND gap_end < {start}",  # noqa: S608
        params,
    )
    conn.execute(
        f"UPDATE data_gaps SET gap_start = {start} "  # noqa: S608
        f"WHERE symbol = %(old)s AND gap_start < {start}",
        params,
    )
    return 2


def move_history(
    conn: psycopg.Connection[Any],
    move: TickerMove,
    *,
    statement_timeout: timedelta = SYMBOL_MOVE_STATEMENT_TIMEOUT,
) -> MoveReport:
    """Apply ``move`` in one transaction on ``conn``.

    Raises ``MoveLockUnavailableError`` when a lock is held elsewhere, and
    lets any ``psycopg.Error`` (a unique violation, the statement timeout)
    propagate; either way nothing is changed. The caller makes the ticker
    pending.
    """
    if conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:
        raise RuntimeError("move_history needs a connection with no open transaction")
    report = MoveReport()
    with conn.transaction():
        _take_locks(conn, move)
        _set_transaction_limits(conn, statement_timeout)
        old = _instrument_of(conn, move.old_symbol)
        instant = (
            None
            if move.cutoff_day is None
            else _cutoff_instant(conn, move.cutoff_day, old["timezone"])
        )
        report.table_rows = _move_tables(conn, move, instant)
        report.view_rows, report.pending = _move_rollups(conn, move, instant)
        report.table_rows[_INSTRUMENTS] = _move_instrument(conn, move, old)
    return report
