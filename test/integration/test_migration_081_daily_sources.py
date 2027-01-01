"""Migration 081: the sessions read, and the provider of each daily state row
(slice 195 D2).

The chain stops at 080 and is then finished, as on a production database.
"""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime, time

import psycopg
import pytest
from psycopg_pool import ConnectionPool

from manta_trading.constants import (
    CA_UPDATE_SENTINEL_SYMBOL,
    DAILY_REFRESH_TRAILING_SESSIONS,
)
from manta_trading.data.acquisition.state import LastAttemptOutcome
from manta_trading.data.gaps.daily_provider import daily_provider
from manta_trading.data.gaps.update_data_gaps import update_data_gaps
from manta_trading.data.universe.eodhd_classification import EodhdType
from manta_trading.market.schema.migrations.minute import MINUTE_MIGRATIONS
from manta_trading.market.schema.runner import apply_migrations

_INDEX = next(
    i for i, m in enumerate(MINUTE_MIGRATIONS) if m["id"] == "081_daily_sources"
)
_SESSIONS = [date(2026, 12, day) for day in (14, 15, 16, 17, 18, 21)]
"""Six sessions in a row; 2026-12-21 is the newest with stock bars."""


def _instrument(
    conn: psycopg.Connection,
    symbol: str,
    kind: EodhdType = EodhdType.COMMON_STOCK,
    *,
    delisted: bool = False,
) -> None:
    conn.execute(
        "INSERT INTO instruments (canonical_id, symbol, asset_class, venue,"
        " trading_calendar_id, eodhd_type, eodhd_exchange, delisted_at_eodhd)"
        " VALUES (%s, %s, 'equity', 'US', 'NYSE', %s, 'US', %s)",
        (f"{symbol}.US", symbol, kind.value, delisted),
    )


def _state(
    conn: psycopg.Connection,
    symbol: str,
    provider: str = "eodhd",
    granularity: str = "daily",
) -> None:
    conn.execute(
        "INSERT INTO acquisition_state (symbol, granularity, provider,"
        " last_attempt_ts, last_attempt_outcome) VALUES (%s, %s, %s, now(), 'success')",
        (symbol, granularity, provider),
    )


def _bar(conn: psycopg.Connection, symbol: str, day: date) -> None:
    conn.execute(
        "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume)"
        " VALUES (%s, %s, 1, 1, 1, 1, 1)",
        (datetime.combine(day, time(0), tzinfo=UTC), symbol),
    )


@pytest.fixture()
def before(ephemeral_db: str) -> Iterator[ConnectionPool]:
    """A database migrated to 080."""
    with ConnectionPool(ephemeral_db, min_size=1, max_size=2) as pool:
        apply_migrations(pool, MINUTE_MIGRATIONS[:_INDEX])
        yield pool


def _seed(conn: psycopg.Connection) -> None:
    _instrument(conn, "LIVE")
    _instrument(conn, "GONE", EodhdType.ETF, delisted=True)
    _instrument(conn, "VIX.INDX", EodhdType.INDEX)
    for symbol in ("LIVE", "GONE", "VIX.INDX", "ORPHAN", CA_UPDATE_SENTINEL_SYMBOL):
        _state(conn, symbol)
    _state(conn, "LIVE", "test_provider")
    _state(conn, "LIVE", granularity="minute")
    for day in _SESSIONS:
        _bar(conn, "LIVE", day)
        _bar(conn, "VIX.INDX", day)
    _bar(conn, "GONE", _SESSIONS[-1])
    # An index bar on a later session does not make that session answered.
    _bar(conn, "VIX.INDX", date(2026, 12, 22))


def _states(conn: psycopg.Connection) -> set[tuple[str, str, str]]:
    return set(
        conn.execute(
            "SELECT symbol, granularity, provider FROM acquisition_state"
        ).fetchall()
    )


def _reads(conn: psycopg.Connection) -> dict[date, int | None]:
    return dict(
        conn.execute("SELECT session_date, bars FROM daily_session_reads").fetchall()
    )


def test_a_filled_database_twice(before: ConnectionPool) -> None:
    with before.connection() as conn:
        _seed(conn)
    apply_migrations(before, MINUTE_MIGRATIONS)

    with before.connection() as conn:
        states, reads = _states(conn), _reads(conn)
        assert states == {
            ("LIVE", "daily", "polygon"),
            ("GONE", "daily", "polygon"),
            ("VIX.INDX", "daily", "eodhd"),
            (CA_UPDATE_SENTINEL_SYMBOL, "daily", "eodhd"),
            ("LIVE", "minute", "eodhd"),
        }
        assert max(reads) == _SESSIONS[-1]
        assert min(reads) == date(2020, 1, 2)
        assert reads[_SESSIONS[-1]] == 2  # LIVE and GONE, not the index
        counted = {day for day, bars in reads.items() if bars is not None}
        assert counted == set(_SESSIONS[-DAILY_REFRESH_TRAILING_SESSIONS:])

        conn.execute(MINUTE_MIGRATIONS[_INDEX]["sql"].encode())
        assert _states(conn) == states
        assert _reads(conn) == reads


def test_an_empty_database_has_no_session_read(before: ConnectionPool) -> None:
    apply_migrations(before, MINUTE_MIGRATIONS)
    with before.connection() as conn:
        assert _reads(conn) == {}


def test_a_second_daily_row_is_refused(migrated_db: str, symbol_prefix: str) -> None:
    symbol = f"{symbol_prefix}A"
    with psycopg.connect(migrated_db) as conn:
        _instrument(conn, symbol)
        _state(conn, symbol, "polygon")
        _state(conn, symbol, "eodhd", "minute")
        with pytest.raises(psycopg.errors.UniqueViolation):
            _state(conn, symbol, "eodhd")


def test_the_writer_stamps_the_one_daily_row(
    migrated_db: str, symbol_prefix: str
) -> None:
    stock, index = f"{symbol_prefix}S", "VIX.INDX"
    long_ago = datetime(2026, 1, 1, tzinfo=UTC)
    with psycopg.connect(migrated_db) as conn:
        _instrument(conn, stock)
        _instrument(conn, index, EodhdType.INDEX)
        for symbol, provider in ((stock, "polygon"), (index, "cboe")):
            _state(conn, symbol, provider)
            conn.execute(
                "UPDATE acquisition_state SET last_attempt_ts = %s WHERE symbol = %s",
                (long_ago, symbol),
            )
            assert daily_provider(conn, symbol) == provider
            update_data_gaps(
                conn,
                symbol,
                "daily",
                long_ago,
                long_ago,
                None,
                outcome=LastAttemptOutcome.SUCCESS,
                provider=daily_provider(conn, symbol),
            )
            rows = conn.execute(
                "SELECT provider, last_attempt_ts > %s FROM acquisition_state"
                " WHERE symbol = %s",
                (long_ago, symbol),
            ).fetchall()
            assert rows == [(provider, True)]


def test_an_index_without_a_source_has_no_provider(
    migrated_db: str, symbol_prefix: str
) -> None:
    index = f"{symbol_prefix}I.INDX"
    with psycopg.connect(migrated_db) as conn:
        _instrument(conn, index, EodhdType.INDEX)
        with pytest.raises(LookupError, match=index):
            daily_provider(conn, index)


def test_a_symbol_without_an_instrument_has_no_provider(migrated_db: str) -> None:
    with (
        psycopg.connect(migrated_db) as conn,
        pytest.raises(LookupError, match="NOSUCH"),
    ):
        daily_provider(conn, "NOSUCH")
