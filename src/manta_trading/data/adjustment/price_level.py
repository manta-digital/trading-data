"""Find stored daily bars at the wrong price level (issue #109).

EODHD rebuilds its "raw" prices from an adjusted series, so a split or spin-off
that it books late, twice or wrongly moves old raw prices. The bars keep their
shape and sit at the wrong level. Here they are held against the bars of the
trades themselves (Alpaca). Nothing in this module does I/O.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Final

import numpy as np
import pandas as pd

from manta_trading.data.adjustment.k_factor import Split

PRICES: Final = ["open", "high", "low", "close"]

_WRONG: Final = 0.02
"""Log distance of the typical nearby close above which a level is wrong."""

_WRONG_ONE_DAY: Final = 0.1
"""The same for a single bar, whose close may differ for other reasons."""

_VISIBLE_SPLIT: Final = 0.3
_STALE_VOLUME: Final = 0.12
_JUMP: Final = 0.35
_NEAR: Final = 9
"""Bars, half on each side, that make up the typical value near a bar."""

_SHAPE: Final = 21
_ROUNDING: Final = 1.2e-4
"""Prices are stored with four decimals: a cent-size price carries little shape."""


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
    real = traded.reindex(stored.index)
    usable = (real[PRICES] > 0).all(axis=1) & (stored[PRICES] > 0).all(axis=1)
    level = _log(stored["close"], real["close"]).where(usable)
    factor = _later_splits(stored.index, splits)
    ours = _same_company(stored, real, level, factor)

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
    telling = level.notna() & (real["high"] > real["low"]) & (real["volume"] > 2000)
    alike = telling & (
        (
            _log(stored["open"], stored["close"]) - _log(real["open"], real["close"])
        ).abs()
        < 0.004
    )
    alike &= (
        _log(stored["high"], stored["low"]) - _log(real["high"], real["low"])
    ).abs() < 0.008
    window = {"window": _SHAPE, "center": True, "min_periods": 1}
    told = telling.astype(float).rolling(**window).sum()
    shape = alike.astype(float).rolling(**window).sum() / told.where(told >= 5) >= 0.6
    week = level.rolling(7, center=True, min_periods=5)
    steady = (week.max() - week.min()) < 0.004 + rounding
    adjusted = (factor.abs() > _VISIBLE_SPLIT) & (
        (level - factor).abs() < 0.03 + rounding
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
            missed |= (typical - one).abs().lt(_STALE_VOLUME) & (
                factor.abs() >= abs(one) - 1e-6
            )
    return missed & (off.abs() > 0.2)


def _jumps(bars: pd.DataFrame, factor: pd.Series) -> int:
    """Overnight moves too large for a normal day that no split explains."""
    move = _log(bars["open"], bars["close"].shift()) + factor.diff()
    return int((move.abs() > _JUMP).sum())


__all__ = ["PRICES", "correct_daily_bars"]
