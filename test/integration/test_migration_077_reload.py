"""Migration 077: sessions loaded without their auctions become due (issue #88)."""

from __future__ import annotations

from datetime import date

import psycopg
from psycopg_pool import ConnectionPool

from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS
from manta_trading.market.schema.runner import apply_migrations

OTHER = date(2026, 12, 16)


def test_only_the_named_sessions_leave_the_ledger(ephemeral_db: str) -> None:
    with ConnectionPool(ephemeral_db, min_size=1, max_size=2) as pool:
        apply_migrations(pool, MINUTE_MIGRATIONS[:-1])
        with pool.connection() as conn:
            for session in (date(2025, 9, 5), date(2026, 12, 17), OTHER):
                conn.execute(
                    "INSERT INTO minute_session_loads (session_date, status, provider,"
                    " span_start, span_end, symbols, symbols_kept, bars, published_at)"
                    " VALUES (%s, 'loaded', 'alpaca', '2025-01-01+00', '2025-01-02+00',"
                    " 1, 0, 1, now())",
                    (session,),
                )
        apply_migrations(pool, MINUTE_MIGRATIONS)
    with psycopg.connect(ephemeral_db) as conn:
        rows = conn.execute("SELECT session_date FROM minute_session_loads").fetchall()
    assert rows == [(OTHER,)]
