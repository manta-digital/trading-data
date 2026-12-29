"""Adjusted weekly, monthly and quarterly bars (issue #28).

The stored rollups hold prices as traded. One factor adjusts such a bar only while
no split or dividend takes effect inside its period. Where one does, the bar is
built again from the period's adjusted daily bars.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import date, timedelta
from typing import Final
from zoneinfo import ZoneInfo

import pandas as pd
import psycopg

from manta_trading.constants import Granularity
from manta_trading.data.adjustment._adjusted import (
    PRICE_COLUMNS,
    adjusted,
    load_snapshot,
)
from manta_trading.data.adjustment.k_factor import CaSnapshot

_UTC: Final = ZoneInfo("UTC")

_PERIODS: Final = {
    Granularity.W1: pd.DateOffset(weeks=1),
    Granularity.MO1: pd.DateOffset(months=1),
    Granularity.Q1: pd.DateOffset(months=3),
}

type ReadDaily = Callable[[date, date], pd.DataFrame]
"""Reads the symbol's daily bars, as traded, from one date through another."""


def adjusted_rollup(
    bars: pd.DataFrame,
    symbol: str,
    granularity: Granularity,
    conn: psycopg.Connection | None,
    *,
    read_daily: ReadDaily,
    ca_snapshot: CaSnapshot | None = None,
) -> pd.DataFrame:
    """``bars``, a rollup as stored, with adjusted prices. Volume is unchanged.

    ``read_daily`` is called once, and only if a period holds an ex-date after its
    first day. ``conn`` may be ``None`` when ``ca_snapshot`` is given.

    Raises:
        ValueError: such a period has no daily bars, or there is neither a
            connection nor a snapshot.
    """
    if bars.empty:
        return bars
    if ca_snapshot is None:
        if conn is None:
            raise ValueError("adjusted_rollup() needs a connection or a snapshot")
        ca_snapshot = load_snapshot(symbol, bars.index[0].date(), conn)
    result = adjusted(bars, symbol, None, ca_snapshot=ca_snapshot, dates_in=_UTC)
    periods = _periods_with_ex_date(
        pd.DatetimeIndex(bars.index), granularity, ca_snapshot
    )
    if not periods:
        return result
    last_day = periods[-1][1] - timedelta(days=1)
    days = adjusted(
        read_daily(periods[0][0].date(), last_day.date()),
        symbol,
        None,
        ca_snapshot=ca_snapshot,
        dates_in=_UTC,
    )
    for start, end in periods:
        inside = days[(days.index >= start) & (days.index < end)]
        if inside.empty:
            raise ValueError(
                f"{symbol} has a {granularity} bar at {start:%Y-%m-%d}"
                " but no daily bars in that period"
            )
        result.loc[start, list(PRICE_COLUMNS)] = [
            inside["open"].iloc[0],
            inside["high"].max(),
            inside["low"].min(),
            inside["close"].iloc[-1],
        ]
    return result


def _periods_with_ex_date(
    starts: pd.DatetimeIndex, granularity: Granularity, snapshot: CaSnapshot
) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """Start and end of the periods whose days do not all have the same factor.

    An ex-date on the first day changes nothing: it applies to the days before it.
    ``starts`` must be in order.
    """
    days = [split.ex_date for split in snapshot.splits]
    days += [dividend.ex_date for dividend in snapshot.dividends]
    ex_dates = pd.DatetimeIndex(days).tz_localize("UTC")
    found: set[tuple[pd.Timestamp, pd.Timestamp]] = set()
    # An ex-date's period is the last one to start before it.
    for ex_date, place in zip(ex_dates, starts.searchsorted(ex_dates), strict=True):
        if place > 0:
            start = starts[place - 1]
            end = start + _PERIODS[granularity]
            if ex_date < end:
                found.add((start, end))
    return sorted(found)
