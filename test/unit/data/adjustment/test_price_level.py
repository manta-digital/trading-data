"""Which stored daily bars are at the wrong level, on shapes met in production."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import numpy as np
import pandas as pd

from manta_trading.data.adjustment.k_factor import Split
from manta_trading.data.adjustment.price_level import PRICES, correct_daily_bars

FIRST = date(2026, 3, 2)
DAYS = 60
SPLIT_DAY = 40


def bars(seed: int = 1, start: float = 100.0) -> pd.DataFrame:
    """Sixty days of ordinary trading."""
    rng = np.random.default_rng(seed)
    close = start * np.exp(np.cumsum(rng.normal(0, 0.01, DAYS)))
    open_ = close * np.exp(rng.normal(0, 0.005, DAYS))
    high = np.maximum(open_, close) * (1 + rng.uniform(0.001, 0.01, DAYS))
    low = np.minimum(open_, close) * (1 - rng.uniform(0.001, 0.01, DAYS))
    days = pd.Index([FIRST + timedelta(days=i) for i in range(DAYS)], dtype=object)
    volume = rng.integers(500_000, 900_000, DAYS).astype(float)
    return pd.DataFrame(
        {"open": open_, "high": high, "low": low, "close": close, "volume": volume},
        index=days,
    )


def split(to: int, by: int = 1) -> Split:
    day = FIRST + timedelta(days=SPLIT_DAY)
    return Split("CVNA", day, Decimal(to), Decimal(by))


def traded_with_split(to: float) -> pd.DataFrame:
    """Prices fall to a ``to``-th on the split day; volume is as traded."""
    traded = bars()
    traded.iloc[:SPLIT_DAY, :4] *= to
    traded.iloc[:SPLIT_DAY, 4] = (traded.iloc[:SPLIT_DAY, 4] / to).round()
    return traded


def in_todays_shares(traded: pd.DataFrame, to: float) -> pd.DataFrame:
    """What is stored when all is right."""
    stored = traded.copy()
    stored.iloc[:SPLIT_DAY, 4] *= to
    return stored


def test_right_bars_are_left_alone() -> None:
    traded = traded_with_split(5)
    assert correct_daily_bars(in_todays_shares(traded, 5), traded, [split(5)]).empty


def test_bars_stored_already_adjusted_before_a_split_are_corrected() -> None:
    # CVNA, May 2026: four bars before the split came divided by five.
    traded = traded_with_split(5)
    stored = in_todays_shares(traded, 5)
    stored.iloc[SPLIT_DAY - 4 : SPLIT_DAY, :4] /= 5
    fixed = correct_daily_bars(stored, traded, [split(5)])
    assert list(fixed.index) == list(stored.index[SPLIT_DAY - 4 : SPLIT_DAY])
    pd.testing.assert_frame_equal(fixed[PRICES], traded.loc[fixed.index, PRICES])


def test_prices_raised_by_a_split_that_never_showed_are_corrected() -> None:
    # IP, December 2026: old prices times 1.118.
    traded = bars()
    stored = traded.copy()
    stored.iloc[:SPLIT_DAY, :4] *= 1.118
    assert len(correct_daily_bars(stored, traded, [])) == SPLIT_DAY


def test_volume_that_missed_a_split_is_restated() -> None:
    # MNST: split 2:1 in August 2026, volumes stored in May.
    traded = traded_with_split(2)
    fixed = correct_daily_bars(traded.copy(), traded, [split(2)])
    assert len(fixed) == SPLIT_DAY
    assert (fixed["volume"] == 2 * traded["volume"][:SPLIT_DAY]).all()


def test_a_missed_split_is_seen_through_an_incomplete_volume() -> None:
    # AVB: EODHD's older volumes were 15% below the traded ones as well.
    traded = traded_with_split(2)
    stored = traded.copy()
    stored["volume"] *= 0.85
    fixed = correct_daily_bars(stored, traded, [split(2)])
    assert list(fixed.index) == list(stored.index[:SPLIT_DAY])
    assert (fixed["volume"] == 2 * traded["volume"][:SPLIT_DAY]).all()


def test_volume_that_differs_for_other_reasons_is_left_alone() -> None:
    # Two sources count odd trades differently.
    traded = bars()
    stored = traded.copy()
    stored["volume"] *= 1.6
    assert correct_daily_bars(stored, traded, []).empty


def test_another_companys_bars_change_nothing() -> None:
    assert correct_daily_bars(bars(1, 100.0), bars(2, 3.0), []).empty


def test_a_change_that_adds_a_jump_is_refused() -> None:
    # The real price did split, but no split is stored: correcting the prices
    # alone would put a false crash into the adjusted series.
    traded = traded_with_split(5)
    stored = traded.copy()
    stored.iloc[:SPLIT_DAY, :4] /= 5
    assert correct_daily_bars(stored, traded, []).empty


def test_days_without_a_traded_bar_are_left_alone() -> None:
    traded = traded_with_split(5)
    stored = in_todays_shares(traded, 5)
    stored.iloc[SPLIT_DAY - 4 : SPLIT_DAY, :4] /= 5
    fixed = correct_daily_bars(stored, traded.drop(traded.index[10]), [split(5)])
    assert len(fixed) == 4
