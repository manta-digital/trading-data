"""The final daily fetch ends a delisted row at its last stored bar (slice 176 D5).

Both call sites of ``_update_delisted_date_if_needed`` in ``daemon/daily.py``,
against a real database with EODHD mocked at the HTTP boundary.
"""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime
from types import SimpleNamespace
from typing import Any

import httpx
import psycopg
import pytest
from psycopg_pool import ConnectionPool
from pytest import MonkeyPatch

from manta_trading.constants import FetchEntryPoint
from manta_trading.data.acquisition.daemon import daily
from manta_trading.data.acquisition.daemon.runner import QUOTA_BUCKET_VAR
from manta_trading.data.acquisition.outcomes import LastAttemptOutcome
from manta_trading.data.acquisition.quota import QuotaBucket

LAST_BAR = date(2024, 1, 5)
SESSION_END = datetime(2024, 1, 12, 14, 30, tzinfo=UTC)


@pytest.fixture
def pool(migrated_db: str) -> Iterator[ConnectionPool]:
    with ConnectionPool(
        migrated_db, min_size=1, max_size=2, open=True
    ) as connection_pool:
        yield connection_pool


@pytest.fixture(autouse=True)
def _env(monkeypatch: MonkeyPatch) -> Iterator[None]:
    monkeypatch.setattr(
        daily, "_last_completed_session", lambda _conn, _sym: SESSION_END
    )
    token = QUOTA_BUCKET_VAR.set(QuotaBucket())
    yield
    QUOTA_BUCKET_VAR.reset(token)


@pytest.fixture
def delisted(migrated_db: str, symbol_prefix: str) -> Iterator[str]:
    """A delisted row holding daily bars through ``LAST_BAR``."""
    symbol = f"{symbol_prefix}D"
    with psycopg.connect(migrated_db, autocommit=True) as conn:
        conn.execute(
            "INSERT INTO instruments (canonical_id, symbol, asset_class, venue, "
            "trading_calendar_id, eodhd_type, eodhd_exchange, delisted_at_eodhd, "
            "first_listing_date) VALUES (%s, %s, 'equity', 'US', 'NYSE', "
            "'Common Stock', 'NYSE', true, '2000-01-03')",
            (f"{symbol}.US", symbol),
        )
        for day in (2, 3, 4, 5):
            conn.execute(
                "INSERT INTO daily_ohlcv "
                "(time, symbol, open, high, low, close, volume) "
                "VALUES (%s, %s, 1, 1, 1, 1, 1)",
                (datetime(2024, 1, day, tzinfo=UTC), symbol),
            )
    yield symbol


def _client(status: int, body: Any) -> httpx.Client:
    content = body if isinstance(body, bytes) else None
    handler = lambda _request: httpx.Response(  # noqa: E731
        status, content=content, json=None if content else body
    )
    return httpx.Client(transport=httpx.MockTransport(handler))


def _delisted_date(db: str, symbol: str) -> date | None:
    with psycopg.connect(db, autocommit=True) as conn:
        row = conn.execute(
            "SELECT delisted_date FROM instruments WHERE symbol = %s", (symbol,)
        ).fetchone()
    assert row is not None
    return row[0]


def _gaps_after_the_last_bar(db: str, symbol: str) -> int:
    with psycopg.connect(db, autocommit=True) as conn:
        row = conn.execute(
            "SELECT count(*) FROM data_gaps WHERE symbol = %s "
            "AND granularity = 'daily' "
            "AND gap_end > %s",
            (symbol, datetime(LAST_BAR.year, LAST_BAR.month, LAST_BAR.day, tzinfo=UTC)),
        ).fetchone()
    assert row is not None
    return int(row[0])


def _per_symbol(
    pool: ConnectionPool, http: httpx.Client, symbol: str
) -> LastAttemptOutcome:
    return daily._do_daily_symbol(
        symbol,
        pool=pool,
        http=http,
        settings=SimpleNamespace(eodhd_api_key="k"),  # type: ignore[arg-type]
        via=FetchEntryPoint.CYCLE,
    )


def _bulk(pool: ConnectionPool, http: httpx.Client, symbol: str) -> None:
    daily._run_steady_state_cycle(
        report=daily.CycleReport(),
        symbol_list=[symbol],
        pool=pool,
        http=http,
        settings=SimpleNamespace(eodhd_api_key="k"),  # type: ignore[arg-type]
        should_continue=None,
        t0=SESSION_END,
    )


def test_per_symbol_fetch_with_no_bars_ends_the_row_at_its_last_bar(
    pool: ConnectionPool, migrated_db: str, delisted: str
) -> None:
    outcome = _per_symbol(pool, _client(200, []), delisted)
    assert outcome == LastAttemptOutcome.EMPTY
    assert _delisted_date(migrated_db, delisted) == LAST_BAR
    assert _gaps_after_the_last_bar(migrated_db, delisted) == 0


def test_every_pass_stamps_the_one_row_of_the_stock(
    pool: ConnectionPool, migrated_db: str, delisted: str
) -> None:
    _per_symbol(pool, _client(200, []), delisted)
    _bulk(pool, _client(200, []), delisted)
    with psycopg.connect(migrated_db) as conn:
        rows = conn.execute(
            "SELECT granularity, provider FROM acquisition_state WHERE symbol = %s",
            (delisted,),
        ).fetchall()
    assert rows == [("daily", "polygon")]


def test_per_symbol_404_is_an_answer_too(
    pool: ConnectionPool, migrated_db: str, delisted: str
) -> None:
    _per_symbol(pool, _client(404, []), delisted)
    assert _delisted_date(migrated_db, delisted) == LAST_BAR


def test_per_symbol_failed_call_leaves_the_date_null(
    pool: ConnectionPool, migrated_db: str, delisted: str
) -> None:
    outcome = _per_symbol(pool, _client(500, []), delisted)
    assert outcome == LastAttemptOutcome.TRANSIENT_FAILURE
    assert _delisted_date(migrated_db, delisted) is None


def test_bulk_fetch_with_no_bars_ends_the_row_at_its_last_bar(
    pool: ConnectionPool, migrated_db: str, delisted: str
) -> None:
    _bulk(pool, _client(200, []), delisted)
    assert _delisted_date(migrated_db, delisted) == LAST_BAR
    assert _gaps_after_the_last_bar(migrated_db, delisted) == 0


def test_bulk_response_that_fails_to_parse_changes_no_date(
    pool: ConnectionPool, migrated_db: str, delisted: str
) -> None:
    _bulk(pool, _client(200, b"<html>not json</html>"), delisted)
    assert _delisted_date(migrated_db, delisted) is None
