"""Batched read behind ``GET /api/v1/quotes`` (slice 191).

Three statements on one connection: the latest two daily bars of every requested
symbol with its known-equity flag (D1), the splits between those bars (D2, only
when some symbol has two), and the expected NYSE session (D8). Raw rows only:
status, basis and arithmetic are ``api_server/quote_rows.py``'s job. No
``try/except``: a failure decides the HTTP status at the app-level handlers.

Measured on production, read-only, 2026-12-02 (``SET timezone = 'UTC'``,
``EXPLAIN (ANALYZE, BUFFERS)``, warm): 100 equities with a bar in the last 31
days. D1 executed in 1.7 ms (0.5 ms planning), and chunk pruning held: one index
scan on the newest ``daily_ohlcv`` chunk. D8 executed in 0.4 ms. The whole read
(three statements; the splits one ran for 100 two-bar symbols) took 7 ms wall.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any

import psycopg

from manta_trading.constants import (
    DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS,
    EXPECTED_SESSION_SEARCH_DAYS,
    QUOTE_LOOKBACK_DAYS,
    US_EQUITY_CALENDAR_ID,
    AssetClass,
)
from manta_trading.data.adjustment.k_factor import Split
from manta_trading.logging import get_logger

_BARS_SQL = """
    WITH req AS (
        SELECT symbol, ord
        FROM unnest(%(symbols)s::text[]) WITH ORDINALITY AS r(symbol, ord)
    ),
    bars AS (
        SELECT symbol, time, close, volume,
               row_number() OVER (PARTITION BY symbol ORDER BY time DESC) AS rn
        FROM daily_ohlcv
        WHERE symbol = ANY(%(symbols)s) AND time > %(since)s
    )
    SELECT req.symbol,
           EXISTS (SELECT 1 FROM instruments i
                   WHERE i.symbol = req.symbol
                     AND i.asset_class = %(asset_class)s) AS known,
           (b.time AT TIME ZONE 'UTC')::date AS session_date,
           b.close, b.volume
    FROM req
    LEFT JOIN bars b ON b.symbol = req.symbol AND b.rn <= 2
    ORDER BY req.ord, b.time DESC
"""
"""D1: ``known`` is an ``EXISTS`` because ``instruments.symbol`` is not unique."""

_SPLITS_SQL = """
    SELECT symbol, ex_date, ratio_to, ratio_from
    FROM splits
    WHERE symbol = ANY(%(two_bar_symbols)s)
      AND ex_date >  %(earliest_previous)s
      AND ex_date <= %(latest)s
"""
"""D2: one window over every two-bar symbol; ``quote_rows`` narrows it per symbol."""

_EXPECTED_SESSION_SQL = """
    SELECT max(session_date)
    FROM trading_sessions
    WHERE calendar_id = %(calendar)s
      AND session_close_utc <= %(cutoff)s
      AND session_close_utc >  %(floor)s
"""
"""D8: the latest session whose close should be stored by ``now``."""

_logger = get_logger(__name__)


@dataclass(frozen=True)
class RawBar:
    session_date: date
    close: Decimal
    volume: int


@dataclass(frozen=True)
class SymbolRead:
    symbol: str
    known: bool
    bars: tuple[RawBar, ...]
    """At most two, newest first."""


@dataclass(frozen=True)
class LatestQuotesRead:
    symbols: tuple[SymbolRead, ...]
    """In request order."""
    splits: tuple[Split, ...]
    expected_session_date: date | None


def read_latest_quotes(
    conn: psycopg.Connection[Any], symbols: Sequence[str], now: datetime
) -> LatestQuotesRead:
    """Read the raw quote inputs for ``symbols`` (request order; repeats are
    read once) at ``now`` (aware UTC)."""
    reads = _read_bars(conn, list(dict.fromkeys(symbols)), now)
    return LatestQuotesRead(
        symbols=reads,
        splits=_read_splits(conn, reads),
        expected_session_date=_read_expected_session(conn, now),
    )


def _read_bars(
    conn: psycopg.Connection[Any], symbols: Sequence[str], now: datetime
) -> tuple[SymbolRead, ...]:
    rows = conn.execute(
        _BARS_SQL,
        {
            "symbols": list(symbols),
            "since": now - timedelta(days=QUOTE_LOOKBACK_DAYS),
            "asset_class": AssetClass.EQUITY,
        },
    ).fetchall()
    known: dict[str, bool] = {}
    bars: dict[str, list[RawBar]] = {}
    for symbol, is_known, session_date, close, volume in rows:
        known[symbol] = is_known
        found = bars.setdefault(symbol, [])
        if session_date is not None:
            found.append(RawBar(session_date, close, volume))
    return tuple(
        SymbolRead(symbol=s, known=known[s], bars=tuple(bars[s])) for s in known
    )


def _read_splits(
    conn: psycopg.Connection[Any], reads: tuple[SymbolRead, ...]
) -> tuple[Split, ...]:
    paired = [r for r in reads if len(r.bars) == 2]
    if not paired:
        return ()
    rows = conn.execute(
        _SPLITS_SQL,
        {
            "two_bar_symbols": [r.symbol for r in paired],
            "earliest_previous": min(r.bars[1].session_date for r in paired),
            "latest": max(r.bars[0].session_date for r in paired),
        },
    ).fetchall()
    return tuple(Split(*row) for row in rows)


def _read_expected_session(conn: psycopg.Connection[Any], now: datetime) -> date | None:
    """``None`` when the calendar holds no session in the window: its past rows
    are missing (D8). Served as ``null``, and logged so an operator sees it."""
    params = {
        "calendar": US_EQUITY_CALENDAR_ID,
        "cutoff": now - timedelta(hours=DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS),
        "floor": now - timedelta(days=EXPECTED_SESSION_SEARCH_DAYS),
    }
    # An aggregate without GROUP BY always returns exactly one row.
    (expected,) = conn.execute(_EXPECTED_SESSION_SQL, params).fetchone()  # type: ignore[misc]
    if expected is None:
        _logger.warning(
            "trading calendar %s holds no session closing in (%s, %s]; "
            "expected_session_date is null until its past rows are regenerated",
            params["calendar"],
            params["floor"],
            params["cutoff"],
        )
    return expected  # type: ignore[no-any-return]
