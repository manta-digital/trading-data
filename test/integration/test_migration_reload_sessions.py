"""Migrations 077 (issue #88), 078 and 079 (#114): loaded sessions become due."""

from __future__ import annotations

from datetime import date

import psycopg
import pytest
from psycopg_pool import ConnectionPool

from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS
from manta_trading.market.schema.runner import apply_migrations

OTHER = date(2026, 12, 16)


SESSIONS = (date(2025, 9, 5), date(2026, 12, 17), OTHER)


def _left_after(url: str, migration: str) -> list[date]:
    """The sessions still in the ledger once ``migration`` has run on it."""
    at = [one["id"] for one in MINUTE_MIGRATIONS].index(migration)
    with ConnectionPool(url, min_size=1, max_size=2) as pool:
        apply_migrations(pool, MINUTE_MIGRATIONS[:at])
        with pool.connection() as conn:
            for session in SESSIONS:
                conn.execute(
                    "INSERT INTO minute_session_loads (session_date, status, provider,"
                    " span_start, span_end, symbols, symbols_kept, bars, published_at)"
                    " VALUES (%s, 'loaded', 'alpaca', '2025-01-01+00', '2025-01-02+00',"
                    " 1, 0, 1, now())",
                    (session,),
                )
        apply_migrations(pool, MINUTE_MIGRATIONS[: at + 1])
    with psycopg.connect(url) as conn:
        rows = conn.execute("SELECT session_date FROM minute_session_loads").fetchall()
    return [session for (session,) in rows]


def test_only_the_named_sessions_leave_the_ledger(ephemeral_db: str) -> None:
    left = _left_after(ephemeral_db, "077_reload_sessions_missing_auctions")
    assert left == [OTHER]


@pytest.mark.parametrize(
    "migration",
    ["078_reload_trade_built_sessions", "079_reload_regular_hours_odd_lots"],
)
def test_every_session_leaves_the_ledger(ephemeral_db: str, migration: str) -> None:
    assert _left_after(ephemeral_db, migration) == []
