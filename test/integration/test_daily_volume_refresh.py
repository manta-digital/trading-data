"""A daily bar stored before the provider finalized it is corrected later.

The nightly pass runs a few hours after the close, when EODHD's volume is
still short of the final figure (JPM 2026-12-01: 5,293,775 stored the next
morning, 5,735,172 final). The bar used to be stored once and never touched
again. These tests drive the real insert and the real walk over the sessions
against a real database, with a stand-in for Polygon.
"""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta

import psycopg
import pytest
from market_day_support import FakeDays, answer_all_before, bar, read_before
from psycopg_pool import ConnectionPool

from manta_trading.constants import DAILY_REFRESH_TRAILING_SESSIONS
from manta_trading.data.acquisition.daemon import daily
from manta_trading.data.acquisition.daemon.market_days import walk_owed_sessions

SESSIONS = [date(2024, 1, day) for day in (8, 9, 10, 11, 12)]
LATEST = SESSIONS[-1]
LONG_AGO = date(2023, 6, 1)
PASS_TIME = datetime(2024, 1, 13, 0, 35, tzinfo=UTC)
EARLY_VOLUME = 100
FINAL_VOLUME = 500


@pytest.fixture
def pool(migrated_db: str) -> Iterator[ConnectionPool]:
    with ConnectionPool(
        migrated_db, min_size=1, max_size=2, open=True
    ) as connection_pool:
        yield connection_pool


@pytest.fixture
def stored_early(migrated_db: str, symbol_prefix: str) -> Iterator[str]:
    """A listed stock whose five latest bars hold the early, short volume."""
    symbol = f"{symbol_prefix}V"
    with psycopg.connect(migrated_db, autocommit=True) as conn:
        conn.execute(
            "INSERT INTO instruments (canonical_id, symbol, asset_class, venue, "
            "trading_calendar_id, eodhd_type, eodhd_exchange, first_listing_date) "
            "VALUES (%s, %s, 'equity', 'US', 'NYSE', 'Common Stock', 'NYSE', "
            "'2000-01-03')",
            (f"{symbol}.US", symbol),
        )
        for day in SESSIONS:
            opened = datetime(day.year, day.month, day.day, 14, 30, tzinfo=UTC)
            conn.execute(
                "INSERT INTO trading_sessions (calendar_id, session_date, "
                "session_open_utc, session_close_utc, extended_open_utc, "
                "extended_close_utc) VALUES ('NYSE', %s, %s, %s, %s, %s) "
                "ON CONFLICT DO NOTHING",
                (
                    day,
                    opened,
                    opened + timedelta(hours=6, minutes=30),
                    opened - timedelta(hours=5, minutes=30),
                    opened + timedelta(hours=10, minutes=30),
                ),
            )
            conn.execute(
                "INSERT INTO daily_ohlcv "
                "(time, symbol, open, high, low, close, volume) "
                "VALUES (%s, %s, 10, 11, 9, 10, %s)",
                (
                    datetime(day.year, day.month, day.day, tzinfo=UTC),
                    symbol,
                    EARLY_VOLUME,
                ),
            )
        conn.execute(
            "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume) "
            "VALUES (%s, %s, 10, 11, 9, 10, %s)",
            (
                datetime(LONG_AGO.year, LONG_AGO.month, LONG_AGO.day, tzinfo=UTC),
                symbol,
                EARLY_VOLUME,
            ),
        )
    yield symbol


def _bar(symbol: str, day: date, volume: int) -> dict[str, object]:
    return {
        "code": symbol,
        "date": day.isoformat(),
        "open": 10,
        "high": 11,
        "low": 9,
        "close": 10,
        "volume": volume,
    }


def _volumes(db: str, symbol: str) -> dict[date, int]:
    with psycopg.connect(db, autocommit=True) as conn:
        rows = conn.execute(
            "SELECT (time AT TIME ZONE 'UTC')::date, volume FROM daily_ohlcv "
            "WHERE symbol = %s ORDER BY time",
            (symbol,),
        ).fetchall()
    return {row[0]: int(row[1]) for row in rows}


def test_a_later_answer_overwrites_the_stored_bar(
    pool: ConnectionPool, migrated_db: str, stored_early: str
) -> None:
    with pool.connection() as conn, conn.transaction():
        daily.insert_daily_bars(
            conn, stored_early, [_bar(stored_early, LATEST, FINAL_VOLUME)]
        )
    volumes = _volumes(migrated_db, stored_early)
    assert volumes[LATEST] == FINAL_VOLUME
    assert volumes[SESSIONS[0]] == EARLY_VOLUME


def test_an_old_bar_keeps_its_stored_values(
    pool: ConnectionPool, migrated_db: str, stored_early: str
) -> None:
    """A full-history fetch restates old bars; only the recent ones are taken."""
    with pool.connection() as conn, conn.transaction():
        daily.insert_daily_bars(
            conn,
            stored_early,
            [
                _bar(stored_early, LONG_AGO, FINAL_VOLUME),
                _bar(stored_early, LATEST, FINAL_VOLUME),
            ],
        )
    volumes = _volumes(migrated_db, stored_early)
    assert volumes[LONG_AGO] == EARLY_VOLUME
    assert volumes[LATEST] == FINAL_VOLUME


def test_the_nightly_pass_rereads_the_trailing_sessions(
    pool: ConnectionPool, migrated_db: str, stored_early: str
) -> None:
    with psycopg.connect(migrated_db, autocommit=True) as conn:
        read_before(conn, stored_early)
        answer_all_before(conn, SESSIONS[0])
    final = {stored_early: bar(FINAL_VOLUME)}
    days = FakeDays(bars=dict.fromkeys(SESSIONS, final))

    walk_owed_sessions(
        pool,
        days,
        [stored_early],
        pass_start=PASS_TIME,
        now=PASS_TIME,
        covers_all=False,
    )

    assert DAILY_REFRESH_TRAILING_SESSIONS == len(SESSIONS)
    assert days.asked == SESSIONS[::-1]
    volumes = _volumes(migrated_db, stored_early)
    assert {day: volumes[day] for day in SESSIONS} == {
        day: FINAL_VOLUME for day in SESSIONS
    }
