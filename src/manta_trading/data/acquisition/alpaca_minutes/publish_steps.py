"""The statements a publish is made of (slice 180 D4).

Each runs in the publishing transaction, which :func:`begin_publish` starts.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Collection, Sequence
from datetime import date, datetime
from typing import Any

import psycopg

from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    LoaderSymbol,
    clear_staging,
)
from manta_trading.data.locking import minute_publish_lock


def begin_publish(conn: psycopg.Connection[Any]) -> None:
    """Exclude every other minute writer, and allow large deletes.

    Raises ``psycopg.errors.LockNotAvailable`` when another writer keeps its lock.
    The time limit stays set, so any later statement can raise it too.
    """
    minute_publish_lock(conn)
    # The limit protects against a delete that unpacks a compressed chunk by
    # mistake. This one means to. For this transaction only.
    conn.execute(
        "SET LOCAL timescaledb.max_tuples_decompressed_per_dml_transaction = 0"
    )


def drop_moved_symbols(
    conn: psycopg.Connection[Any], sessions: Sequence[date]
) -> tuple[LoaderSymbol, ...] | None:
    """Unstage the symbols whose instrument has another ticker now.

    Their marks go too, or the next pull would pass them over. ``None`` if there
    are none; otherwise those that still exist, under their present ticker.
    """
    moved: defaultdict[date, list[int]] = defaultdict(list)
    for session, instrument_id in conn.execute(
        """
        SELECT staged.session_date, staged.instrument_id
        FROM minute_stage_symbols AS staged
        WHERE staged.session_date = ANY(%s)
          AND NOT EXISTS (
              SELECT 1
              FROM instruments
              WHERE instruments.instrument_id = staged.instrument_id
                AND instruments.symbol = staged.symbol
          )
        """,
        (list(sessions),),
    ):
        moved[session].append(instrument_id)
    if not moved:
        return None
    for session, instrument_ids in moved.items():
        clear_staging(conn, session, instrument_ids)
    rows = conn.execute(
        "SELECT instrument_id, symbol FROM instruments"
        " WHERE instrument_id = ANY(%s) ORDER BY symbol",
        (sorted({one for ids in moved.values() for one in ids}),),
    )
    return tuple(LoaderSymbol(*row) for row in rows)


def delete_bars(
    conn: psycopg.Connection[Any],
    start: datetime,
    end: datetime,
    symbols: Collection[str],
) -> None:
    """Delete the stored bars of ``symbols`` with ``start <= time < end``.

    The symbols go in as an array: on a compressed chunk, a subquery costs twice
    the database log.
    """
    conn.execute(
        "DELETE FROM minute_ohlcv WHERE time >= %s AND time < %s AND symbol = ANY(%s)",
        (start, end, list(symbols)),
    )


def insert_staged_bars(
    conn: psycopg.Connection[Any], session: date, symbols: Collection[str]
) -> int:
    """Copy the staged bars of ``symbols`` to ``minute_ohlcv``; returns their count."""
    return conn.execute(
        """
        INSERT INTO minute_ohlcv (time, symbol, open, high, low, close, volume,
                                  instrument_id, off_tape, provider)
        SELECT time, symbol, open, high, low, close, volume,
               instrument_id, off_tape, provider
        FROM minute_stage_bars
        WHERE session_date = %s AND symbol = ANY(%s)
        """,
        (session, list(symbols)),
    ).rowcount


__all__ = [
    "begin_publish",
    "delete_bars",
    "drop_moved_symbols",
    "insert_staged_bars",
]
