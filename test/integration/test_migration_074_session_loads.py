"""Migration 074: the minute session ledger, the staging tables and what
``data_status`` calls stale (slice 180 D4, D10).

The chain stops at 073 and is then finished, as on a production database.
"""

from __future__ import annotations

import uuid
from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta

import psycopg
import pytest
from psycopg_pool import ConnectionPool

from manta_trading.data.universe.eodhd_classification import EodhdType
from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS
from manta_trading.market.schema.runner import apply_migrations

_ID = "074_minute_session_loads"
_INDEX = next(i for i, m in enumerate(MINUTE_MIGRATIONS) if m["id"] == _ID)
_WALK = datetime(2026, 12, 9, 1, 25, tzinfo=UTC)
_SPAN = (datetime(2026, 12, 8, 1, tzinfo=UTC), datetime(2026, 12, 9, 1, tzinfo=UTC))
_LOAD = (
    "INSERT INTO minute_session_loads (session_date, status, provider, span_start,"
    " span_end, symbols, symbols_kept, bars, published_at)"
    " VALUES ('2026-12-08', %s, 'alpaca', %s, %s, 1, 0, 1, now())"
)


@pytest.fixture()
def conn(ephemeral_db: str) -> Iterator[psycopg.Connection]:
    """A database migrated in two steps, with 074 alone in the second."""
    with ConnectionPool(ephemeral_db, min_size=1, max_size=2) as pool:
        apply_migrations(pool, MINUTE_MIGRATIONS[:_INDEX])
        with pool.connection() as before:
            row = before.execute(
                "SELECT to_regclass('minute_session_loads')"
            ).fetchone()
            assert row == (None,)
        apply_migrations(pool, MINUTE_MIGRATIONS)
    with psycopg.connect(ephemeral_db, autocommit=True) as connection:
        yield connection


def _add_symbol(
    conn: psycopg.Connection,
    symbol: str,
    *,
    kind: EodhdType = EodhdType.COMMON_STOCK,
    delisted: bool = False,
    attempt: datetime | None = None,
) -> None:
    conn.execute(
        "INSERT INTO instruments (canonical_id, symbol, asset_class, venue,"
        " eodhd_type, eodhd_exchange, delisted_at_eodhd)"
        " VALUES (%s, %s, 'equity', 'NASDAQ', %s, 'US', %s)",
        (f"eq:{symbol}", symbol, kind.value, delisted),
    )
    if attempt is not None:
        conn.execute(
            "INSERT INTO acquisition_state (symbol, granularity, provider,"
            " last_attempt_ts, last_attempt_outcome)"
            " VALUES (%s, 'minute', 'eodhd', %s, 'success')",
            (symbol, attempt),
        )


def test_the_tables_and_their_checks(conn: psycopg.Connection) -> None:
    persistence: dict[str, str] = dict(
        conn.execute(
            "SELECT relname, relpersistence::text FROM pg_class"
            " WHERE relname = ANY(%s)",
            (["minute_session_loads", "minute_stage_bars", "minute_stage_symbols"],),
        ).fetchall()
    )
    assert persistence == {
        "minute_session_loads": "p",
        "minute_stage_bars": "u",
        "minute_stage_symbols": "u",
    }
    conn.execute(_LOAD, ("loaded", *_SPAN))
    with pytest.raises(psycopg.errors.CheckViolation):
        conn.execute(_LOAD, ("done", *_SPAN))
    staged = "INSERT INTO minute_stage_symbols VALUES (%s, 1, 'SPY', %s)"
    session = date(2026, 12, 8)
    with pytest.raises(psycopg.errors.CheckViolation):
        conn.execute(staged, (session, "perhaps"))
    conn.execute(staged, (session, "bars"))
    with pytest.raises(psycopg.errors.UniqueViolation):
        conn.execute(staged, (session, "no_trades"))


def test_what_is_stale(conn: psycopg.Connection) -> None:
    before = _WALK - timedelta(days=1)
    _add_symbol(conn, "REACHED", attempt=_WALK + timedelta(minutes=30))
    _add_symbol(conn, "MISSED", attempt=before)
    _add_symbol(conn, "NEVER")
    _add_symbol(conn, "INDX", kind=EodhdType.INDEX)
    _add_symbol(conn, "INDX2", kind=EodhdType.INDEX, attempt=before)
    _add_symbol(conn, "GONE", delisted=True, attempt=before)
    _add_symbol(conn, "GONE2", delisted=True)
    conn.execute(
        "INSERT INTO pass_runs (run_id, pass, hostname, pid, walk_anchor_at,"
        " started_at, ended_at, outcome)"
        " VALUES (%s, 'minute', 'testhost', 1, %s, %s, %s, 'COMPLETE')",
        (uuid.uuid4(), _WALK, _WALK, _WALK + timedelta(hours=1)),
    )

    def stale(granularity: str) -> set[str]:
        rows = conn.execute(
            "SELECT symbol FROM data_status"
            " WHERE health = 'STALE' AND granularity = %s",
            (granularity,),
        )
        return {symbol for (symbol,) in rows}

    assert stale("minute") == {"MISSED", "NEVER"}
    # Never attempted, and the daily pass does ask for them.
    assert {"INDX", "GONE"} <= stale("daily")
