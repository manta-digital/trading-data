"""Helpers for the symbol-list update tests (slice 176): EODHD's lists, seeded
instruments and bars, and a run against a throwaway database."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

import psycopg
from eodhd_support import FakeEodhd

from manta_trading.data.acquisition.daemon.pass_run_recorder import PassRunRecorder
from manta_trading.data.acquisition.daemon.runner import QUOTA_BUCKET_VAR
from manta_trading.data.acquisition.pass_runs import PassRunRepository
from manta_trading.data.acquisition.quota import QuotaBucket
from manta_trading.data.universe.symbol_list_report import SymbolListReport
from manta_trading.data.universe.symbol_list_update import run_symbol_list_update

LAST = date(2006, 6, 8)
"""The old company's last bar."""
OLD_BARS = {
    date(2006, 6, 6): Decimal("11"),
    date(2006, 6, 7): Decimal("11.5"),
    LAST: Decimal("12.34"),
}
NEW_BARS = {date(2026, 12, 1): Decimal("500"), date(2026, 12, 2): Decimal("510")}


def listed(
    code: str, name: str | None = None, exchange: str = "NASDAQ"
) -> dict[str, Any]:
    """One row of EODHD's symbol list."""
    return {
        "Code": code,
        "Name": name or f"{code} Corp",
        "Country": "USA",
        "Exchange": exchange,
        "Currency": "USD",
        "Type": "Common Stock",
        "Isin": None,
    }


class FakeSource:
    """The three list calls, with an optional error to raise on each."""

    def __init__(
        self,
        active: list[dict[str, Any]],
        delisted: list[dict[str, Any]] | None = None,
        *,
        error: Exception | None = None,
    ) -> None:
        self.active = active
        self.delisted = delisted or []
        self.error = error

    async def fetch_active_us(self) -> list[dict[str, Any]]:
        if self.error:
            raise self.error
        return [dict(row) for row in self.active]

    async def fetch_delisted_us(self) -> list[dict[str, Any]]:
        return [dict(row) for row in self.delisted]

    async def fetch_indx(self) -> list[dict[str, Any]]:
        return []


def seed_row(
    conn: psycopg.Connection[Any],
    symbol: str,
    *,
    delisted: bool = False,
    bars: dict[date, Decimal] | None = None,
    name: str | None = None,
) -> None:
    """An NYSE common stock row with daily bars at the given closes."""
    first = min(bars) if bars else None
    conn.execute(
        "INSERT INTO instruments (canonical_id, symbol, asset_class, venue, "
        "trading_calendar_id, eodhd_type, eodhd_exchange, delisted_at_eodhd, "
        "name, first_data_date) "
        "VALUES (%s, %s, 'equity', 'US', 'NYSE', 'Common Stock', 'NASDAQ', %s, %s, %s)",
        (f"{symbol}.US", symbol, delisted, name or f"{symbol} Corp", first),
    )
    for day, close in (bars or {}).items():
        conn.execute(
            "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume) "
            "VALUES (%s, %s, %s, %s, %s, %s, 1)",
            (
                datetime(day.year, day.month, day.day, tzinfo=UTC),
                symbol,
                close,
                close,
                close,
                close,
            ),
        )


def seed_bystanders(
    conn: psycopg.Connection[Any], source: FakeSource, count: int = 20
) -> None:
    """``count`` active rows EODHD still lists, so the delisting guard (D6) sees
    a realistic share of rows marked rather than all of them."""
    for index in range(count):
        symbol = f"BYS{index:02d}"
        seed_row(conn, symbol)
        source.active.append(listed(symbol))


def serve_twin(eodhd: FakeEodhd, twin: str, bars: dict[date, Decimal]) -> None:
    """EODHD serves ``bars`` under ``twin`` (and nothing under the ticker)."""
    eodhd.history[f"{twin}.US"] = dict(bars)


def run(
    db: str,
    source: FakeSource,
    eodhd: FakeEodhd,
    *,
    dry_run: bool = False,
    recorder: Any = None,
    deadline: float | None = None,
    bucket: Any = None,
) -> SymbolListReport:
    token = QUOTA_BUCKET_VAR.set(bucket or QuotaBucket())
    try:
        with eodhd.client() as http:
            return run_symbol_list_update(
                db,
                source,
                http,
                "KEY",
                dry_run=dry_run,
                recorder=recorder,
                deadline=deadline,
            )
    finally:
        QUOTA_BUCKET_VAR.reset(token)


def recorder_for(db: str) -> tuple[PassRunRecorder, PassRunRepository]:
    """A recorder and repository that connect per write, as the CLI's do."""

    @contextmanager
    def connect() -> Iterator[psycopg.Connection[Any]]:
        with psycopg.connect(db) as conn:
            yield conn

    repository = PassRunRepository(connect)
    return PassRunRecorder(repository, lambda: datetime.now(UTC)), repository


def pass_run_rows(conn: psycopg.Connection[Any]) -> list[tuple[Any, ...]]:
    return rows(conn, "SELECT pass, outcome, detail FROM pass_runs ORDER BY started_at")


def rows(
    conn: psycopg.Connection[Any], sql: str, *params: Any
) -> list[tuple[Any, ...]]:
    return conn.execute(sql, params).fetchall()


def instrument(conn: psycopg.Connection[Any], symbol: str) -> tuple[Any, ...] | None:
    """``(delisted_at_eodhd, delisted_date, name)`` or None when there is no row."""
    found = rows(
        conn,
        "SELECT delisted_at_eodhd, delisted_date, name FROM instruments "
        "WHERE symbol = %s",
        symbol,
    )
    return found[0] if found else None


def bar_count(conn: psycopg.Connection[Any], symbol: str) -> int:
    return int(
        rows(conn, "SELECT count(*) FROM daily_ohlcv WHERE symbol = %s", symbol)[0][0]
    )


def snapshot(conn: psycopg.Connection[Any]) -> list[tuple[Any, ...]]:
    return rows(
        conn, "SELECT instrument_id, symbol, updated_at FROM instruments ORDER BY 1"
    )


def connect(db: str) -> Iterator[psycopg.Connection[Any]]:
    with psycopg.connect(db, autocommit=True) as conn:
        yield conn
