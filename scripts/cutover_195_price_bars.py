"""Finding and setting the prices the cutover of stage 1 repairs (slice 195 D4).

Polygon's prices come from the saved answers in ``SNAPSHOT``, and by a call for the
sessions after them. Alpaca is asked only about symbols with a price that is off.
"""

from __future__ import annotations

import asyncio
import gzip
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, time
from decimal import Decimal
from itertools import batched
from pathlib import Path
from typing import Any, Final, Protocol

import pandas as pd
import psycopg
from cutover_195_price_rule import (
    FIRST_DAY,
    Prices,
    as_stored,
    is_confirmed,
    needs_repair,
)
from cutover_common import say

from manta_trading.api.polygon import MarketDays, read_market_day
from manta_trading.constants import (
    ALPACA_SYMBOLS_PER_REQUEST,
    US_EQUITY_CALENDAR_ID,
)

SNAPSHOT = Path("/data/polygon-daily-snapshot")
"""One grouped answer of Polygon per session, saved 2026-12-21."""

_SESSIONS_AT_ONCE: Final = 50


class TradedBars(Protocol):
    async def fetch(
        self, symbols: Iterable[str], first: date, last: date
    ) -> dict[str, pd.DataFrame]: ...


@dataclass(frozen=True, slots=True)
class Repair:
    symbol: str
    day: date
    old: Prices
    new: Prices


# --- which bars ---------------------------------------------------------------


def find_repairs(
    conn: psycopg.Connection[Any],
    polygon: MarketDays,
    alpaca: TradedBars,
    *,
    now: datetime,
) -> list[Repair]:
    """Every bar with a rounded price, from :data:`FIRST_DAY` on."""
    sessions = conn.execute(
        "SELECT session_date, session_close_utc FROM trading_sessions"
        " WHERE calendar_id = %s AND session_date >= %s AND session_close_utc <= %s"
        " ORDER BY session_date",
        (US_EQUITY_CALENDAR_ID, FIRST_DAY, now),
    ).fetchall()
    suspects: list[Repair] = []
    for some in batched(sessions, _SESSIONS_AT_ONCE):
        stored = _read_low_prices(conn, some[0][0], some[-1][0])
        for day, closed_at in some:
            right = _read_polygon(polygon, day, closed_at)
            if right is None:
                say(f"  {day} is not published yet and is left out")
                continue
            suspects += [
                Repair(symbol, day, old, as_stored(right[symbol]))
                for symbol, old in stored.get(day, {}).items()
                if symbol in right and needs_repair(old, right[symbol])
            ]
        say(f"  compared up to {some[-1][0]}: {len(suspects):,} bars are off")
    return _confirm(alpaca, suspects)


def _read_low_prices(
    conn: psycopg.Connection[Any], first: date, last: date
) -> Mapping[date, dict[str, Prices]]:
    """The stored bars from ``first`` to ``last`` with a price below $1."""
    found: defaultdict[date, dict[str, Prices]] = defaultdict(dict)
    for symbol, day, *prices in conn.execute(
        "SELECT symbol, (time AT TIME ZONE 'UTC')::date, open, high, low, close"
        " FROM daily_ohlcv WHERE time >= %s AND time <= %s"
        " AND least(open, high, low, close) < 1",
        (_midnight(first), _midnight(last)),
    ).fetchall():
        found[day][symbol] = Prices(*prices)
    return found


def _read_polygon(
    polygon: MarketDays, day: date, closed_at: datetime
) -> dict[str, Prices] | None:
    """Polygon's prices from the saved answer, or by a call if none was saved."""
    path = SNAPSHOT / f"{day}.json.gz"
    if path.exists():
        with gzip.open(path, "rt", encoding="utf-8") as file:
            bars = read_market_day(file.read())
    else:
        answer = asyncio.run(polygon.read(day, closed_at))
        if answer is None:
            return None
        bars = answer
    return {
        symbol: Prices(bar.open, bar.high, bar.low, bar.close)
        for symbol, bar in bars.items()
    }


def _confirm(alpaca: TradedBars, suspects: Sequence[Repair]) -> list[Repair]:
    """Those of ``suspects`` whose prices Alpaca has too."""
    by_symbol: defaultdict[str, list[Repair]] = defaultdict(list)
    for one in suspects:
        by_symbol[one.symbol].append(one)
    confirmed: list[Repair] = []
    for symbols in batched(sorted(by_symbol), ALPACA_SYMBOLS_PER_REQUEST):
        days = [one.day for symbol in symbols for one in by_symbol[symbol]]
        frames = asyncio.run(alpaca.fetch(symbols, min(days), max(days)))
        for symbol in symbols:
            third = _by_day(frames.get(symbol))
            confirmed += [
                one
                for one in by_symbol[symbol]
                if is_confirmed(one.old, one.new, third.get(one.day))
            ]
    return confirmed


def _by_day(bars: pd.DataFrame | None) -> dict[date, Prices]:
    if bars is None:
        return {}
    rows = bars[list(Prices._fields)].itertuples(name=None)
    return {
        day: Prices(*(Decimal(repr(float(price))) for price in prices))
        for day, *prices in rows
    }


def count_by_year(repairs: Iterable[Repair]) -> list[str]:
    years = Counter(one.day.year for one in repairs)
    lines = [f"{year}: {count:,} bars" for year, count in sorted(years.items())]
    return [*lines, f"in all {years.total():,} bars to repair"]


# --- writing ------------------------------------------------------------------

type PriceRow = tuple[str, date, Prices]


def set_prices(conn: psycopg.Connection[Any], rows: Iterable[PriceRow]) -> int:
    """Set the prices of stored bars, one transaction per session. Volume stays."""
    by_day: defaultdict[date, list[tuple[str, Prices]]] = defaultdict(list)
    for symbol, day, prices in rows:
        by_day[day].append((symbol, prices))
    changed = 0
    for day, bars in sorted(by_day.items()):
        symbols = [symbol for symbol, _ in bars]
        with conn.transaction():
            # Old bars are compressed; a session's may need unpacking.
            conn.execute(
                "SET LOCAL timescaledb.max_tuples_decompressed_per_dml_transaction = 0"
            )
            changed += conn.execute(
                """
                UPDATE daily_ohlcv AS bar
                SET open = right_.open, high = right_.high, low = right_.low,
                    close = right_.close
                FROM unnest(%s::text[], %s::numeric[], %s::numeric[], %s::numeric[],
                            %s::numeric[]) AS right_(symbol, open, high, low, close)
                WHERE bar.symbol = right_.symbol
                  AND bar.symbol = ANY(%s) AND bar.time = %s
                """,
                (
                    symbols,
                    *(
                        list(column)
                        for column in zip(*(p for _, p in bars), strict=True)
                    ),
                    symbols,
                    _midnight(day),
                ),
            ).rowcount
    return changed


def _midnight(day: date) -> datetime:
    """The timestamp a day's bar is stored under."""
    return datetime.combine(day, time(), UTC)


__all__ = [
    "SNAPSHOT",
    "PriceRow",
    "Repair",
    "TradedBars",
    "count_by_year",
    "find_repairs",
    "set_prices",
]
