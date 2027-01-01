"""Hold the stored daily bars against the traded prices (issue #109).

After each nightly pull:

- the last ``PRICE_CHECK_RECENT_DAYS`` days of every symbol that still trades, so
  that a bar EODHD sends at the wrong level is right again the same night;
- the whole history since 2016 of the symbols that are due, and of those that had
  a split stored lately: its volumes must be rescaled.

``price_level`` decides what is wrong. The traded value then replaces the stored
one. Weekly to quarterly bars follow through their refresh policies.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta
from itertools import batched
from typing import Any

import httpx
import pandas as pd
import psycopg

from manta_trading.constants import (
    ALPACA_SYMBOLS_PER_REQUEST,
    PRICE_CHECK_RECENT_DAYS,
    PRICE_CHECK_SYMBOLS_PER_DAY,
)
from manta_trading.data.adjustment.k_factor import Split
from manta_trading.data.adjustment.price_level import PRICES, correct_daily_bars
from manta_trading.data.adjustment.refresh_queue import (
    DAILY_PRICES,
    read_due_symbols,
    stamp_turn,
)
from manta_trading.data.adjustment.traded_bars import (
    FIRST_TRADED_DAY,
    TradedBarsClient,
    TradedBarsError,
)
from manta_trading.logging import get_logger

_logger = get_logger(__name__)

_COLUMNS = [*PRICES, "volume"]


@dataclass
class PriceCheckReport:
    """What one check did."""

    symbols: int = 0
    corrected: dict[str, int] = field(default_factory=dict)
    """Bars changed, by symbol."""
    failed: int = 0
    """Symbols whose bars could not be read or written; they stay due."""


def check_daily_prices(
    conn: psycopg.Connection[Any],
    client: TradedBarsClient,
    *,
    today: date,
    limit: int = PRICE_CHECK_SYMBOLS_PER_DAY,
    should_continue: Callable[[], bool] = lambda: True,
) -> PriceCheckReport:
    """Correct daily bars that contradict the traded prices.

    ``conn`` must be in autocommit: each symbol is written on its own.
    """
    report = PriceCheckReport()
    recent = today - timedelta(days=PRICE_CHECK_RECENT_DAYS)
    split = _read_symbols_split_since(conn, today - timedelta(days=2))
    whole = list(dict.fromkeys([*split, *read_due_symbols(conn, DAILY_PRICES, limit)]))
    done = set(whole)
    trading = [one for one in _read_trading_symbols(conn, today) if one not in done]
    for symbols, first in ((whole, FIRST_TRADED_DAY), (trading, recent)):
        for batch in batched(symbols, ALPACA_SYMBOLS_PER_REQUEST):
            if not should_continue():
                return report
            _check_batch(conn, client, batch, first, today, report)
    _logger.info(
        "price check: %d symbols, %d bars corrected in %d of them, %d symbols failed",
        report.symbols,
        sum(report.corrected.values()),
        len(report.corrected),
        report.failed,
    )
    return report


def _check_batch(
    conn: psycopg.Connection[Any],
    client: TradedBarsClient,
    symbols: Sequence[str],
    first: date,
    today: date,
    report: PriceCheckReport,
) -> None:
    # The free plan holds back the last 15 minutes; the day before is settled.
    last = today - timedelta(days=1)
    try:
        traded = asyncio.run(client.fetch(symbols, first, last))
    except (httpx.HTTPError, TradedBarsError):
        # The next batch may be answered; these symbols stay due.
        _logger.exception("price check: no traded bars for %s ...", symbols[0])
        report.failed += len(symbols)
        return
    stored = read_daily_bars(conn, list(traded), first, last)
    splits = read_recent_splits(conn, list(traded), first, today)
    checked = list(symbols)
    for symbol, bars in stored.items():
        fixed = correct_daily_bars(bars, traded[symbol], splits.get(symbol, []))
        if not fixed.empty:
            try:
                _write_bars(conn, symbol, fixed)
            except psycopg.errors.Error:
                # One symbol's bars must not stop the others'. It stays due. A lost
                # connection fails the next statement, which ends the check.
                _logger.exception("price check: %s was not corrected", symbol)
                checked.remove(symbol)
                report.failed += 1
                continue
            report.corrected[symbol] = len(fixed)
            _logger.info(
                "price check: %s: %d bars from %s to %s corrected",
                symbol,
                len(fixed),
                fixed.index[0],
                fixed.index[-1],
            )
    if first == FIRST_TRADED_DAY:
        stamp_turn(conn, DAILY_PRICES, checked)
    report.symbols += len(checked)


def _midnight(day: date) -> datetime:
    """The timestamp a day's bar is stored under."""
    return datetime.combine(day, time(), UTC)


def _read_symbols_split_since(conn: psycopg.Connection[Any], day: date) -> list[str]:
    rows = conn.execute(
        "SELECT DISTINCT symbol FROM splits JOIN instruments USING (symbol)"
        " WHERE fetched_at >= %s ORDER BY symbol",
        (_midnight(day),),
    ).fetchall()
    return [row[0] for row in rows]


def _read_trading_symbols(conn: psycopg.Connection[Any], today: date) -> list[str]:
    rows = conn.execute(
        "SELECT DISTINCT symbol FROM daily_ohlcv WHERE time >= %s ORDER BY symbol",
        (_midnight(today - timedelta(days=PRICE_CHECK_RECENT_DAYS)),),
    ).fetchall()
    return [row[0] for row in rows]


def read_daily_bars(
    conn: psycopg.Connection[Any], symbols: list[str], first: date, last: date
) -> dict[str, pd.DataFrame]:
    """The stored bars of each symbol that has any, by day."""
    rows = conn.execute(
        "SELECT symbol, (time AT TIME ZONE 'UTC')::date, open::float8, high::float8,"
        " low::float8, close::float8, volume::float8 FROM daily_ohlcv"
        " WHERE symbol = ANY(%s) AND time >= %s AND time <= %s ORDER BY symbol, time",
        (symbols, _midnight(first), _midnight(last)),
    ).fetchall()
    frame = pd.DataFrame(rows, columns=["symbol", "day", *_COLUMNS])
    return {
        str(symbol): bars.set_index("day")[_COLUMNS]
        for symbol, bars in frame.groupby("symbol")
    }


def read_recent_splits(
    conn: psycopg.Connection[Any], symbols: list[str], first: date, today: date
) -> dict[str, list[Split]]:
    """The splits after ``first`` up to ``today``, by symbol."""
    splits: dict[str, list[Split]] = {}
    for row in conn.execute(
        "SELECT symbol, ex_date, ratio_to, ratio_from FROM splits"
        " WHERE symbol = ANY(%s) AND ex_date > %s AND ex_date <= %s",
        (symbols, first, today),
    ).fetchall():
        splits.setdefault(row[0], []).append(Split(*row))
    return splits


def _write_bars(conn: psycopg.Connection[Any], symbol: str, bars: pd.DataFrame) -> None:
    times = [_midnight(day) for day in bars.index]
    with conn.transaction():
        # Old bars are compressed; a symbol's whole history may need unpacking.
        conn.execute(
            "SET LOCAL timescaledb.max_tuples_decompressed_per_dml_transaction = 0"
        )
        conn.execute(
            """
            UPDATE daily_ohlcv AS d
               SET open = n.open, high = n.high, low = n.low, close = n.close,
                   volume = n.volume
              FROM unnest(%s::timestamptz[], %s::numeric[], %s::numeric[],
                          %s::numeric[], %s::numeric[], %s::bigint[])
                   AS n(time, open, high, low, close, volume)
             WHERE d.symbol = %s AND d.time = n.time
               AND d.time >= %s AND d.time <= %s
            """,
            (
                times,
                *(bars[name].tolist() for name in PRICES),
                [int(volume) for volume in bars["volume"]],
                symbol,
                times[0],
                times[-1],
            ),
        )


__all__ = [
    "PriceCheckReport",
    "check_daily_prices",
    "read_daily_bars",
    "read_recent_splits",
]
