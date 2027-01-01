"""Migration 082: ``close_only_from`` and the breadth series (slice 195 D5, D6)."""

from __future__ import annotations

from datetime import date
from typing import Any

import psycopg

from manta_trading.market.schema.index_sources_sql import (
    BREADTH_SYMBOLS,
    INDEX_SOURCES_SQL,
)


def _rows(conn: psycopg.Connection[Any], what: str) -> list[tuple[Any, ...]]:
    return conn.execute(
        f"SELECT {what} FROM instruments WHERE venue = 'CALC' ORDER BY symbol"
    ).fetchall()


def test_run_twice(migrated_db: str) -> None:
    """The chain has run it once; an existing row is left as it is."""
    with psycopg.connect(migrated_db, autocommit=True) as conn:
        assert [row[0] for row in _rows(conn, "symbol")] == sorted(BREADTH_SYMBOLS)
        assert len(BREADTH_SYMBOLS) == 12
        assert _rows(
            conn,
            "canonical_id, symbol, name, asset_class, eodhd_type, eodhd_exchange,"
            " currency, trading_calendar_id, delisted_at_eodhd, delisted_date,"
            " close_only_from, first_data_date",
        )[0] == (
            "ADVN.CALC", "ADVN.CALC", "NYSE advancing stocks, calculated", "index",
            "INDEX", "CALC", "USD", "NYSE", False, None, None, None,
        )  # fmt: skip
        conn.execute(
            "UPDATE instruments SET delisted_at_eodhd = true, name = 'mine'"
            " WHERE symbol = 'TRINQ.CALC'"
        )
        before = _rows(conn, "*")
        conn.execute(INDEX_SOURCES_SQL.encode())
        assert _rows(conn, "*") == before


def test_the_application_role_reads_and_writes_the_column(
    app_conn: psycopg.Connection[Any],
) -> None:
    app_conn.execute("BEGIN")
    try:
        app_conn.execute(
            "INSERT INTO instruments (canonical_id, symbol, asset_class, venue,"
            " eodhd_type, eodhd_exchange, close_only_from)"
            " VALUES ('T082.INDX', 'T082.INDX', 'index', 'INDX', 'INDEX', 'INDX', %s)",
            (date(2026, 12, 30),),
        )
        found = app_conn.execute(
            "SELECT close_only_from FROM instruments WHERE symbol = 'T082.INDX'"
        ).fetchone()
        assert found == (date(2026, 12, 30),)
    finally:
        app_conn.execute("ROLLBACK")
