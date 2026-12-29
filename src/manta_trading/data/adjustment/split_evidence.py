"""Do the stored daily prices contradict a split? (issue #107)

Sources list splits that were cancelled, or belong to another company that had
the ticker, and they lose real ones. The raw daily bars settle most of it: a
split shows as an overnight jump by its ratio.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Final

from manta_trading.data.adjustment.k_factor import Split

EVIDENCE_WINDOW: Final = timedelta(days=10)
"""How far from the ex-date a jump still belongs to the split: sources and our
bars can disagree by some days."""

_SMALLEST_VISIBLE: Final = 0.09
"""Splits below this log ratio (about 11:10) drown in ordinary price moves."""

_TOLERANCE: Final = 0.35
"""Share of the split's log ratio a jump may miss it by. The same share is the
most an overnight move may be for the prices to say that nothing happened."""

_SAME_RATIO: Final = 0.02


@dataclass(frozen=True, slots=True)
class DailyPrice:
    """The raw open and close of one day."""

    day: date
    open: float
    close: float


def is_contradicted(split: Split, prices: Sequence[DailyPrice]) -> bool:
    """Whether ``prices``, in date order, show that ``split`` did not happen.

    False when they cannot tell: a small ratio, no bars on both sides of the
    ex-date, or a move that is neither the split nor nothing.
    """
    expected = _log_ratio(split)
    if abs(expected) < _SMALLEST_VISIBLE:
        return False
    slack = _TOLERANCE * abs(expected)
    near = [
        one
        for one in prices
        if abs(one.day - split.ex_date) <= EVIDENCE_WINDOW
        and one.open > 0
        and one.close > 0
    ]
    if not near or not near[0].day < split.ex_date <= near[-1].day:
        return False
    jumps = [
        (after.day, math.log(before.close / after.open))
        for before, after in zip(near, near[1:], strict=False)
    ]
    if any(abs(jump - expected) < slack for _, jump in jumps):
        return False
    on_ex_date = next(jump for day, jump in jumps if day >= split.ex_date)
    return abs(on_ex_date) < slack


def is_moved(old: Split, history: Sequence[Split]) -> bool:
    """Whether ``history`` has ``old`` under a neighbouring date.

    Its ratio may be the other way round there: EODHD corrects those too.
    """
    return any(
        one.ex_date != old.ex_date
        and abs(one.ex_date - old.ex_date) <= EVIDENCE_WINDOW
        and abs(abs(_log_ratio(one)) - abs(_log_ratio(old))) < _SAME_RATIO
        for one in history
    )


def _log_ratio(split: Split) -> float:
    return math.log(split.ratio_to / split.ratio_from)


__all__ = ["EVIDENCE_WINDOW", "DailyPrice", "is_contradicted", "is_moved"]
