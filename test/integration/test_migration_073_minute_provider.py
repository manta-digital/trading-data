"""Migration 073 adds ``minute_ohlcv.provider`` (slice 179 D1).

The chain stops at 072, so the column is absent while bars land and a chunk is
compressed: the state a restored or a test database is in when 073 is applied.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import psycopg
import pytest
from psycopg_pool import ConnectionPool

from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS
from manta_trading.market.schema.runner import apply_migrations

_ID = "073_minute_ohlcv_provider"
_INDEX = next(i for i, m in enumerate(MINUTE_MIGRATIONS) if m["id"] == _ID)
_START = datetime(2026, 9, 8, 13, 30, tzinfo=UTC)
_BARS = 30
_ROWS = (
    "SELECT time, symbol, open, high, low, close, volume, created_at,"
    " instrument_id, off_tape FROM minute_ohlcv ORDER BY symbol, time"
)
_INSERT = (
    "INSERT INTO minute_ohlcv (time, symbol, open, high, low, close, volume{column})"
    " VALUES (%s, 'QQQ', 1, 1, 1, 1, 1{value})"
)


def _apply(url: str, migrations: list[dict[str, Any]]) -> None:
    with ConnectionPool(url, min_size=1, max_size=2) as pool:
        apply_migrations(pool, migrations)


@pytest.fixture()
def pre_073_db(ephemeral_db: str) -> str:
    """The chain through 072, with no bars."""
    _apply(ephemeral_db, MINUTE_MIGRATIONS[:_INDEX])
    return ephemeral_db


def _load_compressed_chunk(url: str) -> list[tuple[Any, ...]]:
    with psycopg.connect(url, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO minute_ohlcv (time, symbol, open, high, low, close,"
                " volume, off_tape) VALUES (%s, 'SPY', %s, %s, %s, %s, 100, 2)",
                [
                    (_START + timedelta(minutes=i), 100 + i, 101 + i, 99 + i, 100.5 + i)
                    for i in range(_BARS)
                ],
            )
        conn.execute("SELECT compress_chunk(c) FROM show_chunks('minute_ohlcv') c")
        return conn.execute(_ROWS).fetchall()


def _column(conn: psycopg.Connection[Any]) -> tuple[Any, ...] | None:
    return conn.execute(
        "SELECT data_type, is_nullable, column_default"
        " FROM information_schema.columns"
        " WHERE table_name = 'minute_ohlcv' AND column_name = 'provider'"
    ).fetchone()


def test_empty_table_gets_a_required_column_without_default(pre_073_db: str) -> None:
    with psycopg.connect(pre_073_db) as conn:
        assert _column(conn) is None
    _apply(pre_073_db, MINUTE_MIGRATIONS)
    with psycopg.connect(pre_073_db) as conn:
        assert _column(conn) == ("text", "NO", None)


def test_compressed_bars_read_eodhd_and_are_unchanged(pre_073_db: str) -> None:
    before = _load_compressed_chunk(pre_073_db)
    _apply(pre_073_db, MINUTE_MIGRATIONS)
    with psycopg.connect(pre_073_db) as conn:
        assert _column(conn) == ("text", "NO", None)
        assert conn.execute(
            "SELECT provider, count(*) FROM minute_ohlcv GROUP BY 1"
        ).fetchall() == [("eodhd", _BARS)]
        assert conn.execute(_ROWS).fetchall() == before


def test_insert_must_name_a_provider(pre_073_db: str) -> None:
    _apply(pre_073_db, MINUTE_MIGRATIONS)
    with psycopg.connect(pre_073_db, autocommit=True) as conn:
        with pytest.raises(psycopg.errors.NotNullViolation):
            conn.execute(_INSERT.format(column="", value=""), (_START,))
        conn.execute(_INSERT.format(column=", provider", value=", 'eodhd'"), (_START,))
        assert conn.execute("SELECT provider FROM minute_ohlcv").fetchall() == [
            ("eodhd",)
        ]


def test_running_the_sql_again_changes_nothing(pre_073_db: str) -> None:
    before = _load_compressed_chunk(pre_073_db)
    _apply(pre_073_db, MINUTE_MIGRATIONS)
    with psycopg.connect(pre_073_db, autocommit=True) as conn:
        conn.execute(MINUTE_MIGRATIONS[_INDEX]["sql"])
        assert _column(conn) == ("text", "NO", None)
        assert conn.execute(_ROWS).fetchall() == before
