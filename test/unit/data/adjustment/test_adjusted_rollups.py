"""Weekly to quarterly bars whose period holds an ex-date (issue #28)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

from manta_trading.constants import Granularity
from manta_trading.data.adjustment import adjusted
from manta_trading.data.adjustment._rollups import adjusted_rollup, periods_with_ex_date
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


def test_month_with_a_split_is_built_from_adjusted_days() -> None:
    raw = _raw_rollup(_AAPL_AUGUST, Granularity.MO1)
    bars = adjusted_rollup(
        raw,
        _AAPL_AUGUST,
        "AAPL",
        Granularity.MO1,
        _snapshot(_split(date(2020, 8, 31))),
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
        adjusted(daily, "AAPL", None, ca_snapshot=snapshot, dates_in=_UTC),  # type: ignore[arg-type]
        granularity,
    )
    got = adjusted_rollup(
        _raw_rollup(daily, granularity), daily, "AAPL", granularity, snapshot
    )
    pd.testing.assert_frame_equal(got[_PRICES], want[_PRICES], check_freq=False)


def test_only_periods_with_an_ex_date_after_their_first_day_are_rebuilt() -> None:
    weeks = pd.DatetimeIndex(["2024-05-06", "2024-05-13", "2024-05-20"], tz="UTC")
    monday = _snapshot(_split(date(2024, 5, 13)))
    assert len(periods_with_ex_date(weeks, Granularity.W1, monday)) == 0
    wednesday = _snapshot(_split(date(2024, 5, 15)))
    assert list(periods_with_ex_date(weeks, Granularity.W1, wednesday)) == [weeks[1]]


def test_a_period_without_daily_bars_is_an_error() -> None:
    raw = _raw_rollup(_AAPL_AUGUST, Granularity.MO1)
    with pytest.raises(ValueError, match="no daily bars"):
        adjusted_rollup(
            raw,
            _AAPL_AUGUST.iloc[:0],
            "AAPL",
            Granularity.MO1,
            _snapshot(_split(date(2020, 8, 31))),
        )
