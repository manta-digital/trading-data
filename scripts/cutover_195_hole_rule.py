"""Which traded days a stock's stored history lacks, and whether they are its own
(slice 195 D12). Nothing in this module does I/O.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections.abc import Callable, Sequence
from datetime import date, timedelta
from itertools import pairwise
from typing import Final

import pandas as pd

from manta_trading.data.adjustment.k_factor import Split
from manta_trading.data.adjustment.price_level import compare_bars

LONGEST_PAUSE: Final = timedelta(days=90)
"""A ticker without a trade for longer has changed hands.

Alpaca joins all that ever traded under a ticker. Measured 2026-12-31 on the history
before our first bar of 200 stocks: in those of one company the longest pause was 62
days, while the 79 with a former holder had pauses from 136 days on."""


LONGEST_EDGE: Final = 10
"""Before our first bar or after our last one, more sessions than this are not ours.

A company can take a ticker over from one day to the next: `BAM` in December 2022,
`LAC`, `XPER` and `RNA`. Alpaca then shows one history, whatever day it is asked about,
and the prices only speak for the day beside ours. Of the 414 stocks with such a run on
2027-01-01, 281 had a longer one, among them all the ticker's earlier companies that
were looked up. What is ours there are the first days of a new listing."""


def find_missing_days(
    stored: pd.DataFrame | None,
    traded: pd.DataFrame,
    splits: Sequence[Split],
    *,
    is_session: Callable[[date], bool],
    end: date,
) -> list[tuple[date, bool]]:
    """The sessions up to ``end`` with trades and without a stored bar, each with
    whether the trades are the same company's.

    They are when the price check says so of the nearest stored day on each side.
    Before the first stored day and after the last one only one side speaks, so there
    the trades must also go on without a pause longer than :data:`LONGEST_PAUSE`, and
    for no more than :data:`LONGEST_EDGE` sessions.
    Where nothing is stored, nothing tells whose they are.
    """
    # On a day without a trade Alpaca repeats the last price with no volume.
    with_trades: list[date] = list(traded.index[traded["volume"] > 0])
    if stored is None or stored.empty:
        return [(day, False) for day in with_trades if day <= end and is_session(day)]
    days: list[date] = list(stored.index)
    ours: list[bool] = compare_bars(stored, traded, splits).ours.tolist()
    first, last = _unbroken(with_trades, days[0], days[-1])
    held = set(days)
    found = []
    for day in with_trades:
        if day > end or day in held or not is_session(day):
            continue
        after = bisect_left(days, day)
        beside = ours[max(after - 1, 0) : after + 1]
        found.append((day, all(beside) and first <= day <= last))
    return found


def _unbroken(traded: list[date], first: date, last: date) -> tuple[date, date]:
    """How far the days of ``traded`` go on before ``first`` and after ``last``; not
    at all where that is longer than :data:`LONGEST_EDGE`."""
    earlier = [*traded[: bisect_left(traded, first)], first]
    later = [last, *traded[bisect_right(traded, last) :]]
    before = _run(earlier[::-1])
    after = _run(later)
    return (
        before[-1] if len(before) <= LONGEST_EDGE + 1 else first,
        after[-1] if len(after) <= LONGEST_EDGE + 1 else last,
    )


def _run(days: list[date]) -> list[date]:
    """The first of ``days`` and those after it up to a pause."""
    for place, (day, next_day) in enumerate(pairwise(days), 1):
        if abs(next_day - day) > LONGEST_PAUSE:
            return days[:place]
    return days


__all__ = ["LONGEST_EDGE", "LONGEST_PAUSE", "find_missing_days"]
