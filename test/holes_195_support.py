"""Stored and traded daily bars for the hole report of slice 195 (D12)."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time
from typing import Any

import numpy as np
import pandas as pd
import psycopg
from alpaca_minutes_support import add_instrument

from manta_trading.data.adjustment.traded_bars import TradedBarsError

COLUMNS = ("open", "high", "low", "close", "volume")
LAST = date(2026, 12, 18)
"""The newest session read from Polygon."""


def sessions(conn: psycopg.Connection[Any]) -> list[date]:
    """The 60 sessions up to :data:`LAST`."""
    rows = conn.execute(
        "SELECT session_date FROM trading_sessions WHERE calendar_id = 'NYSE'"
        " AND session_date <= %s ORDER BY session_date DESC LIMIT 60",
        (LAST,),
    ).fetchall()
    return sorted(row[0] for row in rows)


def company(days: Sequence[date], seed: int) -> pd.DataFrame:
    """A stock's traded bars, each day with a shape of its own."""
    rng = np.random.default_rng(seed)
    close = 50 * np.exp(np.cumsum(rng.normal(0, 0.02, len(days))))
    opened = close * np.exp(rng.normal(0, 0.02, len(days)))
    high = np.maximum(opened, close) * np.exp(rng.uniform(0.005, 0.03, len(days)))
    low = np.minimum(opened, close) * np.exp(-rng.uniform(0.005, 0.03, len(days)))
    volume = rng.integers(10_000, 90_000, len(days)).astype(float)
    data = [column.round(2) for column in (opened, high, low, close)] + [volume]
    frame = pd.DataFrame(dict(zip(COLUMNS, data, strict=True)))
    return frame.set_index(pd.Index(list(days), dtype=object))


@dataclass
class FakeAlpaca:
    """Answers with the frames it is given. One of ``refused`` ends the call."""

    frames: dict[str, pd.DataFrame]
    refused: set[str] = field(default_factory=set)
    asked: list[tuple[str, ...]] = field(default_factory=list)

    async def fetch(
        self, symbols: Iterable[str], first: date, last: date
    ) -> dict[str, pd.DataFrame]:
        self.asked.append(tuple(symbols))
        if self.refused.intersection(self.asked[-1]):
            raise TradedBarsError("Alpaca answered 403: forbidden")
        found = {one: self.frames[one] for one in symbols if one in self.frames}
        return {
            one: bars[(bars.index >= first) & (bars.index <= last)]
            for one, bars in found.items()
        }


def add_stock(
    conn: psycopg.Connection[Any],
    symbol: str,
    bars: pd.DataFrame | None = None,
    *,
    without: Sequence[date] = (),
    delisted: date | None = None,
) -> None:
    """A stock with the stored bars ``bars`` except those of the days ``without``."""
    add_instrument(conn, symbol, delisted=delisted)
    if bars is not None:
        store(conn, symbol, bars.drop(list(without)))


def store(conn: psycopg.Connection[Any], symbol: str, bars: pd.DataFrame) -> None:
    rows = [
        (datetime.combine(day, time(), UTC), symbol, *map(float, prices), int(volume))
        for day, *prices, volume in bars.itertuples(name=None)
    ]
    with conn.cursor() as cursor:
        cursor.executemany(
            "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume)"
            " VALUES (%s, %s, %s, %s, %s, %s, %s)",
            rows,
        )
