"""Adjusted weekly, monthly and quarterly bars (issue #28). Pure.

The stored rollups hold prices as traded. One factor adjusts such a bar only while
no split or dividend takes effect inside its period. Where one does, the bar is
built again from the period's adjusted daily bars.
"""

from __future__ import annotations

from typing import Final
from zoneinfo import ZoneInfo

import pandas as pd

from manta_trading.constants import Granularity
from manta_trading.data.adjustment._adjusted import adjusted
from manta_trading.data.adjustment.k_factor import CaSnapshot

_UTC: Final = ZoneInfo("UTC")

_PERIODS: Final = {
    Granularity.W1: pd.DateOffset(weeks=1),
    Granularity.MO1: pd.DateOffset(months=1),
    Granularity.Q1: pd.DateOffset(months=3),
}

_PRICES: Final = ["open", "high", "low", "close"]


def period_end(start: pd.Timestamp, granularity: Granularity) -> pd.Timestamp:
    """The first moment after the period that starts at ``start``."""
    return start + _PERIODS[granularity]


def periods_with_ex_date(
    starts: pd.DatetimeIndex, granularity: Granularity, snapshot: CaSnapshot
) -> pd.DatetimeIndex:
    """The periods whose days do not all have the same factor.

    An ex-date on the first day changes nothing: it applies to the days before it.
    """
    days = [split.ex_date for split in snapshot.splits]
    days += [dividend.ex_date for dividend in snapshot.dividends]
    ex_dates = pd.DatetimeIndex(days).tz_localize("UTC")
    # A rollup's bars are in order, so an ex-date's period is the last to start
    # before it.
    found = {
        starts[place - 1]
        for ex_date, place in zip(ex_dates, starts.searchsorted(ex_dates), strict=True)
        if place > 0 and ex_date < period_end(starts[place - 1], granularity)
    }
    return pd.DatetimeIndex(sorted(found), tz="UTC")


def adjusted_rollup(
    bars: pd.DataFrame,
    daily: pd.DataFrame,
    symbol: str,
    granularity: Granularity,
    snapshot: CaSnapshot,
) -> pd.DataFrame:
    """``bars``, a rollup as stored, with adjusted prices. Volume is unchanged.

    ``daily`` must hold the daily bars, as traded, of every period that
    :func:`periods_with_ex_date` names; others in it are ignored.

    Raises:
        ValueError: such a period has no daily bars.
    """
    result = adjusted(bars, symbol, None, ca_snapshot=snapshot, dates_in=_UTC)
    starts = periods_with_ex_date(pd.DatetimeIndex(bars.index), granularity, snapshot)
    if starts.empty:
        return result
    days = adjusted(daily, symbol, None, ca_snapshot=snapshot, dates_in=_UTC)
    for start in starts:
        inside = days[
            (days.index >= start) & (days.index < period_end(start, granularity))
        ]
        if inside.empty:
            raise ValueError(
                f"{symbol} has a {granularity} bar at {start:%Y-%m-%d}"
                " but no daily bars in that period"
            )
        result.loc[start, _PRICES] = [
            inside["open"].iloc[0],
            inside["high"].max(),
            inside["low"].min(),
            inside["close"].iloc[-1],
        ]
    return result
