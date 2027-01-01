"""Slice 180: a stand-in for Alpaca and helpers for the minute loader's tests."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta
from itertools import batched
from typing import Any

import psycopg
from alpaca_trades_support import BATCH_PAGES, load_page

from manta_trading.data.acquisition.alpaca_minutes.ledger import LoaderSymbol
from manta_trading.data.historical_minute.alpaca_trades import (
    AlpacaPullStoppedError,
    AlpacaTrade,
    BatchResult,
    TradesBySymbol,
)
from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    build_session_window,
)
from manta_trading.data.universe.eodhd_classification import EodhdType

SESSION = date(2026, 12, 8)
"""The session of the trade fixtures."""

_TRADES_PER_PAGE = 20


def winter_window(session: date, previous: date) -> SessionWindow:
    """The window of a full winter session, without a calendar in the database."""

    def at(day: date, hour: int, minute: int = 0) -> datetime:
        return datetime(day.year, day.month, day.day, hour, minute, tzinfo=UTC)

    return build_session_window(
        session,
        open=at(session, 14, 30),
        close=at(session, 21),
        extended_open=at(session, 9),
        extended_close=at(session + timedelta(days=1), 1),
        previous_extended_close=at(previous + timedelta(days=1), 1),
    )


WINDOW = winter_window(SESSION, date(2026, 12, 7))


def fixture_trades() -> dict[str, list[AlpacaTrade]]:
    """Every trade of the batch fixtures, by Alpaca's symbol."""
    trades: dict[str, list[AlpacaTrade]] = {}
    for name in BATCH_PAGES:
        for symbol, more in load_page(name).items():
            trades.setdefault(symbol, []).extend(more)
    return trades


def _ignore(_: int) -> None:
    """A named function, so that the client can be sent to another process."""


@dataclass
class FakeTradesClient:
    """Answers from ``trades``, in pages; keeps what it was asked for."""

    trades: Mapping[str, Sequence[AlpacaTrade]]
    refused: frozenset[str] = frozenset()
    on_request: Callable[[int], None] = _ignore
    """Called with the number of requests so far, before each answer."""
    asked: list[tuple[str, ...]] = field(default_factory=list)
    """The symbols of each batch."""
    asked_asof: list[date | None] = field(default_factory=list)
    """The day each batch was asked as of."""
    requests: int = 0

    async def fetch_batch(
        self,
        symbols: Sequence[str],
        start: datetime,
        end: datetime,
        *,
        on_page: Callable[[TradesBySymbol], None],
        should_continue: Callable[[], bool],
        asof: date | None = None,
    ) -> BatchResult:
        self.asked.append(tuple(symbols))
        self.asked_asof.append(asof)
        before = self.requests
        rows = [
            (symbol, trade)
            for symbol in symbols
            if symbol not in self.refused
            for trade in self.trades.get(symbol, ())
            if start <= trade.time < end
        ]
        for page in list(batched(rows, _TRADES_PER_PAGE)) or [()]:
            if not should_continue():
                raise AlpacaPullStoppedError("the pull was asked to stop")
            self.requests += 1
            self.on_request(self.requests)
            by_symbol: TradesBySymbol = {}
            for symbol, trade in page:
                by_symbol.setdefault(symbol, []).append(trade)
            on_page(by_symbol)
        refused = tuple(symbol for symbol in symbols if symbol in self.refused)
        return BatchResult(refused, self.requests - before)


_USED_TABLES = (
    "minute_ohlcv",
    "daily_ohlcv",
    "daily_session_reads",
    "data_gaps",
    "acquisition_state",
    "session_accuracy",
    "minute_session_loads",
    "minute_stage_bars",
    "minute_stage_symbols",
    "pass_runs",
    "instruments",
)


def emptied_database(db_url: str) -> Iterator[psycopg.Connection[Any]]:
    """The owner's connection to the shared test database, for an ``admin`` fixture.

    The loader's tests commit, so what they use is emptied before and after.
    """

    def clean(conn: psycopg.Connection[Any]) -> None:
        for table in _USED_TABLES:
            conn.execute(f"DELETE FROM {table}")  # noqa: S608

    with psycopg.connect(db_url, autocommit=True) as conn:
        clean(conn)
        yield conn
        clean(conn)


def filler_symbols(count: int, first_id: int) -> list[LoaderSymbol]:
    """Symbols without trades: ``QAA``, ``QAB`` and so on."""
    return [
        LoaderSymbol(first_id + i, f"Q{chr(65 + i // 26)}{chr(65 + i % 26)}")
        for i in range(count)
    ]


def add_instrument(
    conn: psycopg.Connection,
    symbol: str,
    *,
    kind: EodhdType = EodhdType.COMMON_STOCK,
    delisted: date | None = None,
) -> LoaderSymbol:
    """Add a US listing and return it as the loader sees it."""
    row = conn.execute(
        "INSERT INTO instruments (canonical_id, symbol, asset_class, venue,"
        " trading_calendar_id, eodhd_type, eodhd_exchange, delisted_at_eodhd,"
        " delisted_date, first_data_date)"
        " VALUES (%s, %s, 'equity', 'US', 'NYSE', %s, 'NYSE', %s, %s, '2020-01-02')"
        " RETURNING instrument_id",
        (f"{symbol}.US", symbol, kind, delisted is not None, delisted),
    ).fetchone()
    assert row is not None
    return LoaderSymbol(row[0], symbol, delisted)


def add_minute_bar(
    conn: psycopg.Connection,
    symbol: str,
    when: datetime,
    *,
    price: int = 10,
    volume: int = 100,
    provider: str = "eodhd",
    off_tape: int | None = None,
) -> None:
    """Store one flat minute bar, by default as the EODHD fetch did."""
    conn.execute(
        "INSERT INTO minute_ohlcv (time, symbol, open, high, low, close, volume,"
        " off_tape, provider) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
        (when, symbol, price, price, price, price, volume, off_tape, provider),
    )


def add_daily_bar(
    conn: psycopg.Connection,
    symbol: str,
    session: date,
    *,
    high: int | str = 10,
    low: int | str = 10,
    volume: int = 100,
) -> None:
    """Store a daily bar, by default one that fits :func:`add_minute_bar`'s."""
    conn.execute(
        "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume)"
        " VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (datetime.combine(session, time(0), UTC), symbol, low, high, low, high, volume),
    )


def compress_minutes(conn: psycopg.Connection) -> None:
    """Compress every chunk of ``minute_ohlcv``."""
    conn.execute(
        "SELECT compress_chunk(chunk, if_not_compressed => true)"
        " FROM show_chunks('minute_ohlcv') AS chunk"
    )


def staged_results(conn: psycopg.Connection, session: date) -> dict[str, str]:
    """The mark of each staged symbol."""
    return dict(
        conn.execute(
            "SELECT symbol, result FROM minute_stage_symbols WHERE session_date = %s",
            (session,),
        ).fetchall()
    )


def staged_bar_counts(conn: psycopg.Connection, session: date) -> dict[str, int]:
    """The number of staged bars of each symbol that has any."""
    return dict(
        conn.execute(
            "SELECT symbol, count(*) FROM minute_stage_bars"
            " WHERE session_date = %s GROUP BY symbol",
            (session,),
        ).fetchall()
    )
