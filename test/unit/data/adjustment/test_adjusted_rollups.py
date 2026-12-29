"""Weekly to quarterly bars whose period holds an ex-date (issue #28)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

from manta_trading.constants import Granularity
from manta_trading.data.adjustment import adjusted, adjusted_rollup
from manta_trading.data.adjustment.k_factor import (
    CaSnapshot,
    Dividend,
    Split,
    compute_snapshot_id,
)

_UTC = ZoneInfo("UTC")
_PRICES = ["open", "high", "low", "close"]
_RULES = {
    Granularity.W1: "W-MON",
    Granularity.MO1: "MS",
    Granularity.Q1: "QS",
}

# AAPL around its 4-for-1 split, as traded.
_AAPL_AUGUST = pd.DataFrame(
    {
        "open": [432.80, 504.05, 127.58],
        "high": [446.55, 505.77, 131.00],
        "low": [431.57, 498.31, 126.00],
        "close": [435.75, 499.23, 129.04],
        "volume": [308_000_000, 187_000_000, 225_000_000],
    },
    index=pd.DatetimeIndex(["2020-08-03", "2020-08-28", "2020-08-31"], tz="UTC"),
)


def _snapshot(*splits: Split, dividend: Dividend | None = None) -> CaSnapshot:
    dividends = () if dividend is None else (dividend,)
    return CaSnapshot(
        symbol="AAPL",
        splits=splits,
        dividends=dividends,
        prev_closes={d.ex_date: Decimal("100") for d in dividends},
        snapshot_id=compute_snapshot_id(splits, dividends),
    )


def _split(ex_date: date) -> Split:
    return Split("AAPL", ex_date, Decimal("4"), Decimal("1"))


def _raw_rollup(daily: pd.DataFrame, granularity: Granularity) -> pd.DataFrame:
    """What the stored rollup holds: the raw daily bars, aggregated."""
    return (
        daily.resample(_RULES[granularity], label="left", closed="left")
        .agg(
            {
                "open": "first",
                "high": "max",
                "low": "min",
                "close": "last",
                "volume": "sum",
            }
        )
        .dropna()
    )


class _Days:
    """Serves ``daily`` as the database does and records what was asked for."""

    def __init__(self, daily: pd.DataFrame) -> None:
        self.daily = daily
        self.asked: list[tuple[date, date]] = []

    def __call__(self, first: date, last: date) -> pd.DataFrame:
        self.asked.append((first, last))
        return self.daily.loc[str(first) : str(last)]


def test_month_with_a_split_is_built_from_adjusted_days() -> None:
    raw = _raw_rollup(_AAPL_AUGUST, Granularity.MO1)
    bars = adjusted_rollup(
        raw,
        "AAPL",
        Granularity.MO1,
        None,
        read_daily=_Days(_AAPL_AUGUST),
        ca_snapshot=_snapshot(_split(date(2020, 8, 31))),
    )
    bar = bars.iloc[0]
    assert bar["open"] == pytest.approx(432.80 / 4)
    assert bar["high"] == pytest.approx(131.00)
    assert bar["low"] == pytest.approx(431.57 / 4)
    assert bar["close"] == pytest.approx(129.04)
    assert bar["volume"] == 720_000_000


@pytest.mark.parametrize("granularity", list(_RULES))
@pytest.mark.parametrize("ex_date", [date(2024, 5, 15), date(2024, 5, 1)])
def test_every_bar_equals_its_adjusted_days(
    granularity: Granularity, ex_date: date
) -> None:
    """Splits and dividends, inside a period and on its first day."""
    days = pd.bdate_range("2024-01-01", "2024-12-31", tz="UTC")
    base = pd.Series(range(len(days)), index=days, dtype="float64") + 100.0
    daily = pd.DataFrame(
        {
            "open": base,
            "high": base + 3,
            "low": base - 3,
            "close": base + 1,
            "volume": 10,
        }
    )
    snapshot = _snapshot(
        _split(ex_date),
        dividend=Dividend("AAPL", date(2024, 9, 12), Decimal("5"), "USD"),
    )
    want = _raw_rollup(
        adjusted(daily, "AAPL", None, ca_snapshot=snapshot, dates_in=_UTC),
        granularity,
    )
    got = adjusted_rollup(
        _raw_rollup(daily, granularity),
        "AAPL",
        granularity,
        None,
        read_daily=_Days(daily),
        ca_snapshot=snapshot,
    )
    pd.testing.assert_frame_equal(got[_PRICES], want[_PRICES], check_freq=False)


@pytest.mark.parametrize(
    ("ex_date", "asked"),
    [
        (date(2024, 5, 13), []),  # a Monday: the whole week has one factor
        (date(2024, 5, 15), [(date(2024, 5, 13), date(2024, 5, 19))]),
        (date(2024, 6, 5), []),  # after the last bar
    ],
)
def test_daily_bars_are_read_only_for_a_period_that_holds_an_ex_date(
    ex_date: date, asked: list[tuple[date, date]]
) -> None:
    index = pd.bdate_range("2024-05-06", "2024-05-24", tz="UTC")
    daily = pd.DataFrame(dict.fromkeys(_PRICES, 100.0) | {"volume": 10}, index=index)
    days = _Days(daily)
    adjusted_rollup(
        _raw_rollup(daily, Granularity.W1),
        "AAPL",
        Granularity.W1,
        None,
        read_daily=days,
        ca_snapshot=_snapshot(_split(ex_date)),
    )
    assert days.asked == asked


def test_a_period_without_daily_bars_is_an_error() -> None:
    with pytest.raises(ValueError, match="no daily bars"):
        adjusted_rollup(
            _raw_rollup(_AAPL_AUGUST, Granularity.MO1),
            "AAPL",
            Granularity.MO1,
            None,
            read_daily=_Days(_AAPL_AUGUST.iloc[:0]),
            ca_snapshot=_snapshot(_split(date(2020, 8, 31))),
        )
