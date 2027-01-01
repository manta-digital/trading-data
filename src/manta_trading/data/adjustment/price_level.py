"""Find stored daily bars at the wrong price level (issue #109).

EODHD rebuilds its "raw" prices from an adjusted series, so a split or spin-off
that it books late, twice or wrongly moves old raw prices. The bars keep their
shape and sit at the wrong level. Here they are held against the bars of the
trades themselves (Alpaca). Nothing in this module does I/O.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Final, NamedTuple

import numpy as np
import pandas as pd

from manta_trading.data.adjustment.k_factor import Split

PRICES: Final = ["open", "high", "low", "close"]

_WRONG: Final = 0.02
"""Log distance of the typical nearby close above which a level is wrong."""

_WRONG_ONE_DAY: Final = 0.1
"""The same for a single bar, whose close may differ for other reasons."""

_VISIBLE_SPLIT: Final = 0.3
"""Splits below this log ratio (about 4:3) drown in ordinary volume."""

_STALE_VOLUME: Final = 0.25
"""How close a volume must be to a missed split to be explained by it. EODHD's
older volumes are some 10% below the traded ones, more on single days."""

_JUMP: Final = 0.35
"""An overnight move, or a volume error, too large to be ordinary."""

_NEAR: Final = 9
"""Bars, half on each side, that make up the typical value near a bar."""

_SHAPE: Final = 21
_SAME_BODY: Final = 0.004
_SAME_RANGE: Final = 0.008
"""How close, in logarithms, close to open and high to low must be on both sides
for a day to have the same shape."""

_SAME_SHARE: Final = 0.6
"""Share of the telling days nearby that must have the same shape."""

_TELLING_DAYS: Final = 5
"""Fewest days nearby that say anything about the shape."""

_TELLING_VOLUME: Final = 2000
"""A day with less traded has no shape to speak of."""

_STEADY: Final = 0.004
"""The most a level may move within a week and still be one factor."""

_ADJUSTED: Final = 0.03
"""How close a level must be to the known splits to be explained by them."""

_ROUNDING: Final = 1.2e-4
"""Prices are stored with four decimals: a cent-size price carries little shape."""


class Comparison(NamedTuple):
    """What the stored days of one symbol are beside the traded ones."""

    real: pd.DataFrame
    """The traded bars of the stored days."""
    level: pd.Series
    """Logarithm of the stored close over the traded one; none without both bars."""
    factor: pd.Series
    """Log price factor of the splits after each day."""
    ours: pd.Series
    """Whether both bars are one company's. Never so without both bars."""


def compare_bars(
    stored: pd.DataFrame, traded: pd.DataFrame, splits: Sequence[Split]
) -> Comparison:
    """Hold one symbol's stored bars against the traded ones, day by stored day.

    The frames are those of :func:`correct_daily_bars`.
    """
    real = traded.reindex(stored.index)
    usable = (real[PRICES] > 0).all(axis=1) & (stored[PRICES] > 0).all(axis=1)
    level = _log(stored["close"], real["close"]).where(usable)
    factor = _later_splits(stored.index, splits)
    ours = _same_company(stored, real, level, factor)
    return Comparison(real, level, factor, ours)


def correct_daily_bars(
    stored: pd.DataFrame, traded: pd.DataFrame, splits: Sequence[Split]
) -> pd.DataFrame:
    """The rows of ``stored`` that are wrong, with their right values.

    Both frames hold one symbol's open, high, low, close and volume by date,
    ascending. ``traded`` is as traded; so must stored prices be, while a stored
    volume counts today's shares. Empty when nothing is wrong, when the traded
    bars may be another company's, or when the change would leave more
    unexplained jumps than there were.
    """
    real, level, factor, ours = compare_bars(stored, traded, splits)
    typical = _typical(level)
    wrong = ours & (
        ((typical.abs() > _WRONG) & (level.abs() > _WRONG / 2))
        | (level.abs() > _WRONG_ONE_DAY)
    )
    fixed = stored.astype("float64").copy()
    fixed.loc[wrong, PRICES] = real.loc[wrong, PRICES]
    if _jumps(fixed, factor) > _jumps(stored, factor):
        return stored.iloc[0:0]

    in_todays_shares = real["volume"] * np.exp(-factor)
    stale = ours & _misses_a_split(stored["volume"], in_todays_shares, factor)
    stale |= wrong & (_log(stored["volume"], in_todays_shares).abs() > _JUMP)
    fixed.loc[stale, "volume"] = in_todays_shares[stale].round()
    return fixed[wrong | stale]


def _log(a: pd.Series, b: pd.Series) -> pd.Series:
    return np.log(a.where(a > 0).astype("float64") / b.where(b > 0).astype("float64"))


def _typical(values: pd.Series) -> pd.Series:
    return values.rolling(_NEAR, center=True, min_periods=3).median()


def _later_splits(days: pd.Index, splits: Sequence[Split]) -> pd.Series:
    """Log price factor of all splits after each day."""
    total = pd.Series(0.0, index=days)
    for one in splits:
        total[days < one.ex_date] += np.log(float(one.ratio_from / one.ratio_to))
    return total


def _same_company(
    stored: pd.DataFrame, real: pd.DataFrame, level: pd.Series, factor: pd.Series
) -> pd.Series:
    """Whether both bars are one company's: tickers are reused.

    Any of: the days have the same shape; the level does not move from day to
    day; the stored price is the traded one adjusted by the known splits.
    """
    rounding = _ROUNDING / stored["close"].clip(lower=_ROUNDING)
    telling = (
        level.notna()
        & (real["high"] > real["low"])
        & (real["volume"] > _TELLING_VOLUME)
    )
    alike = telling & (
        (
            _log(stored["open"], stored["close"]) - _log(real["open"], real["close"])
        ).abs()
        < _SAME_BODY
    )
    alike &= (
        _log(stored["high"], stored["low"]) - _log(real["high"], real["low"])
    ).abs() < _SAME_RANGE
    window = {"window": _SHAPE, "center": True, "min_periods": 1}
    told = telling.astype(float).rolling(**window).sum()
    shape = (
        alike.astype(float).rolling(**window).sum() / told.where(told >= _TELLING_DAYS)
        >= _SAME_SHARE
    )
    week = level.rolling(7, center=True, min_periods=5)
    steady = (week.max() - week.min()) < _STEADY + rounding
    adjusted = (factor.abs() > _VISIBLE_SPLIT) & (
        (level - factor).abs() < _ADJUSTED + rounding
    )
    return level.notna() & (shape | steady | adjusted)


def _misses_a_split(
    volume: pd.Series, right: pd.Series, factor: pd.Series
) -> pd.Series:
    """Whether a volume is off by exactly the splits it was never rescaled for."""
    off = _log(volume, right)
    typical = _typical(off)
    missed = pd.Series(False, index=volume.index)
    for one in {round(float(value), 6) for value in factor.unique()}:
        if abs(one) > _VISIBLE_SPLIT:
            distance = (typical - one).abs()
            missed |= (
                distance.lt(_STALE_VOLUME)
                & distance.lt(typical.abs())
                & (factor.abs() >= abs(one) - 1e-6)
            )
    return missed & (off.abs() > _VISIBLE_SPLIT / 2)


def _jumps(bars: pd.DataFrame, factor: pd.Series) -> int:
    """Overnight moves too large for a normal day that no split explains."""
    move = _log(bars["open"], bars["close"].shift()) + factor.diff()
    return int((move.abs() > _JUMP).sum())


__all__ = ["PRICES", "Comparison", "compare_bars", "correct_daily_bars"]
