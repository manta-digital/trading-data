"""An adjusted monthly bar over a split, read from the database (issue #28)."""

from __future__ import annotations

from datetime import UTC, date, datetime

import psycopg
import pytest

from manta_trading.constants import Granularity
from manta_trading.market.timescale_daily_db import TimescaleDailyDataDB

SYMBOL = "SPLT"
_DAYS = [
    # day, open, high, low, close: a 4-for-1 split on Wednesday the 14th
    (date(2026, 1, 5), 400.0, 440.0, 396.0, 404.0),
    (date(2026, 1, 13), 404.0, 408.0, 400.0, 404.0),
    (date(2026, 1, 14), 101.0, 104.0, 100.0, 103.0),
]


def _midnight(day: date) -> datetime:
    return datetime(day.year, day.month, day.day, tzinfo=UTC)


@pytest.mark.parametrize(
    ("granularity", "view", "want"),
    [
        (Granularity.W1, "daily_weekly_ohlcv", (101.0, 104.0, 100.0, 103.0)),
        (Granularity.MO1, "daily_monthly_ohlcv", (100.0, 110.0, 99.0, 103.0)),
        (Granularity.Q1, "daily_quarterly_ohlcv", (100.0, 110.0, 99.0, 103.0)),
    ],
)
def test_adjusted_bar_over_a_split(
    migrated_db: str,
    granularity: Granularity,
    view: str,
    want: tuple[float, float, float, float],
) -> None:
    with psycopg.connect(migrated_db, autocommit=True) as conn:
        conn.execute(
            "INSERT INTO splits (symbol, ex_date, ratio_to, ratio_from)"
            " VALUES (%s, '2026-01-14', 4, 1)",
            (SYMBOL,),
        )
        for day, *prices in _DAYS:
            conn.execute(
                "INSERT INTO daily_ohlcv"
                " (time, symbol, open, high, low, close, volume)"
                " VALUES (%s, %s, %s, %s, %s, %s, 10)",
                (_midnight(day), SYMBOL, *prices),
            )
        conn.execute(
            f"CALL refresh_continuous_aggregate('{view}', %s, %s)",
            (_midnight(date(2025, 10, 1)), _midnight(date(2026, 7, 1))),
        )
    db = TimescaleDailyDataDB(migrated_db)
    try:
        bars = db.get_daily_data(
            SYMBOL, date(2026, 1, 1), date(2026, 1, 31), granularity
        )
    finally:
        db.close()
    assert tuple(bars.iloc[-1][["open", "high", "low", "close"]]) == want
