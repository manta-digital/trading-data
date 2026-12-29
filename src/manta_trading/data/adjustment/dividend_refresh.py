"""Keep the stored dividends in line with EODHD's full history (issue #109).

The nightly bulk call returns one day's dividends, so on its own it never fills
the history of a symbol added later: SPY held 3 dividends until December 2026.
Each nightly pass also re-reads the whole history of the symbols that have waited
longest, and

- stores what EODHD lists, except a payout the daily prices contradict;
- removes a stored dividend that EODHD now lists under a neighbouring date;
- keeps any other stored one: EODHD's history also loses real dividends.
"""

from __future__ import annotations

import json
import math
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta
from typing import Any, Final

import httpx
import psycopg

from manta_trading.api.eodhd_sync import eodhd_get
from manta_trading.constants import DIVIDEND_REFRESH_SYMBOLS_PER_DAY
from manta_trading.data.acquisition.quota import CallType
from manta_trading.data.adjustment.k_factor import Dividend
from manta_trading.data.adjustment.providers.eodhd import (
    dividends_url,
    parse_dividends,
)
from manta_trading.data.adjustment.refresh_queue import (
    DIVIDENDS,
    read_due_symbols,
    stamp_turn,
)
from manta_trading.logging import get_logger
from manta_trading.providers.errors import ProviderPermanentError

_logger = get_logger(__name__)

_SOURCE: Final = DIVIDENDS.provider
_PRICE_WINDOW: Final = timedelta(days=10)
"""How far from the ex-date the prices before and after it may lie."""

_MOVED_BY: Final = timedelta(days=5)
"""How far EODHD moves an ex-date. Less than a week: some funds pay the same
amount every week."""

_LARGE_SHARE: Final = 0.2
"""A payout above this share of the price must show as a drop on the ex-date. A
liquidation is that large, and so is an amount in the wrong unit."""

_TOLERANCE: Final = 0.35
"""Share of the expected drop, in logarithms, that the real one may miss it by."""


@dataclass
class DividendRefreshReport:
    """What one refresh did."""

    symbols: int = 0
    stored: int = 0
    removed: int = 0
    refused: int = 0
    failed: list[str] = field(default_factory=list)


def refresh_dividends(
    conn: psycopg.Connection[Any],
    client: httpx.Client,
    *,
    api_key: str,
    today: date,
    limit: int = DIVIDEND_REFRESH_SYMBOLS_PER_DAY,
) -> DividendRefreshReport:
    """Re-read the dividend history of the symbols that are due.

    ``conn`` must be in autocommit: each symbol is stored on its own.
    """
    report = DividendRefreshReport()
    for symbol in read_due_symbols(conn, DIVIDENDS, limit):
        try:
            history = _fetch_history(client, symbol, api_key)
        except ProviderPermanentError as exc:
            # One unreadable answer must not stop the others; it stays due.
            _logger.error("dividend refresh: %s: %s", symbol, exc)
            report.failed.append(symbol)
            continue
        # An announced dividend is stored by the daily call on its ex-date.
        past = [one for one in history if one.ex_date <= today]
        store_dividend_history(conn, symbol, past, report)
    _logger.info(
        "dividend refresh: %d symbols; %d dividends stored, %d removed, "
        "%d refused, %d symbols failed",
        report.symbols,
        report.stored,
        report.removed,
        report.refused,
        len(report.failed),
    )
    return report


def store_dividend_history(
    conn: psycopg.Connection[Any],
    symbol: str,
    history: Sequence[Dividend],
    report: DividendRefreshReport,
) -> None:
    """Bring ``symbol``'s stored dividends in line with ``history``."""
    with conn.transaction():
        stored: dict[date, tuple[Any, str]] = {
            row[0]: (row[1], row[2])
            for row in conn.execute(
                "SELECT ex_date, amount, source FROM dividends WHERE symbol = %s",
                (symbol,),
            ).fetchall()
        }
        # A row corrected from another source stands, whatever EODHD says.
        ours = {day for day, (_, source) in stored.items() if source != _SOURCE}
        news = [
            one
            for one in history
            if not any(
                day == one.ex_date
                or (
                    stored[day][0] == one.amount and abs(day - one.ex_date) <= _MOVED_BY
                )
                for day in ours
            )
            and (one.ex_date not in stored or stored[one.ex_date][0] != one.amount)
        ]
        taken = [one for one in news if _is_plausible(conn, one)]
        listed = {one.ex_date for one in history}
        kept = [one for one in history if one in taken or one not in news]
        moved = [
            day
            for day, (amount, _) in stored.items()
            if day not in listed | ours
            and any(
                one.amount == amount and abs(one.ex_date - day) <= _MOVED_BY
                for one in kept
            )
        ]
        conn.execute(
            "DELETE FROM dividends WHERE symbol = %s AND ex_date = ANY(%s)",
            (symbol, moved),
        )
        with conn.cursor() as cur:
            cur.executemany(
                """
                INSERT INTO dividends
                    (symbol, ex_date, amount, currency, source, fetched_at)
                VALUES (%s, %s, %s, %s, %s, NOW())
                ON CONFLICT (symbol, ex_date) DO UPDATE SET
                    amount     = EXCLUDED.amount,
                    currency   = EXCLUDED.currency,
                    fetched_at = NOW()
                """,
                [(d.symbol, d.ex_date, d.amount, d.currency, _SOURCE) for d in taken],
            )
        stamp_turn(conn, DIVIDENDS, [symbol])
    report.symbols += 1
    report.stored += len(taken)
    report.removed += len(moved)
    report.refused += len(news) - len(taken)


def _is_plausible(conn: psycopg.Connection[Any], one: Dividend) -> bool:
    """Whether the daily prices allow a payout of this size on its ex-date.

    False without an earlier close: such a dividend adjusts no bar we hold, and
    an adjusted read could not compute its factor.
    """
    midnight = datetime.combine(one.ex_date, time(), UTC)
    rows = conn.execute(
        "(SELECT 0, close FROM daily_ohlcv WHERE symbol = %(s)s"
        " AND time < %(t)s AND time > %(t)s - %(w)s ORDER BY time DESC LIMIT 1)"
        " UNION ALL"
        " (SELECT 1, open FROM daily_ohlcv WHERE symbol = %(s)s"
        " AND time >= %(t)s AND time < %(t)s + %(w)s ORDER BY time LIMIT 1)",
        {"s": one.symbol, "t": midnight, "w": _PRICE_WINDOW},
    ).fetchall()
    prices = {side: float(price) for side, price in rows}
    before, after = prices.get(0, 0.0), prices.get(1, 0.0)
    if before <= 0:
        return False
    share = float(one.amount) / before
    if share <= _LARGE_SHARE:
        return True
    if share >= 1 or after <= 0:
        return False
    expected = math.log(1 - share)
    return abs(math.log(after / before) - expected) < _TOLERANCE * abs(expected)


def _fetch_history(client: httpx.Client, symbol: str, api_key: str) -> list[Dividend]:
    """EODHD's dividends for ``symbol``; none for a ticker it does not know."""
    response = eodhd_get(client, dividends_url(symbol, api_key), CallType.EOD)
    if response.status_code == httpx.codes.NOT_FOUND:
        return []
    if response.status_code != httpx.codes.OK:
        # Quota spent, key refused, server down: every symbol would fail alike.
        raise RuntimeError(f"EODHD answered {response.status_code} for {symbol}")
    try:
        payload = response.json()
    except json.JSONDecodeError as exc:
        raise ProviderPermanentError(f"dividends of {symbol} are not JSON") from exc
    return parse_dividends(symbol, payload)


__all__ = ["DividendRefreshReport", "refresh_dividends", "store_dividend_history"]
