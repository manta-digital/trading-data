"""Equity ``utc`` bar periods, the parts that need no database (slice 193)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

from manta_trading.constants import (
    GRANULARITY_BAR_MINUTES,
    GRANULARITY_CALENDAR_WIDTH,
    Granularity,
)
from manta_trading.market.bar_periods import (
    closing_print_marks,
    grid_ends,
    with_grid_periods,
    with_periods,
)

ET = ZoneInfo("America/New_York")


def _stamps(*texts: str) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(pd.to_datetime(list(texts), utc=True))


def _frame(*texts: str) -> pd.DataFrame:
    return pd.DataFrame({"close": [1.0] * len(texts)}, index=_stamps(*texts))


@pytest.mark.parametrize(("granularity", "minutes"), GRANULARITY_BAR_MINUTES.items())
def test_intraday_grid_end_is_one_width_later(
    granularity: Granularity, minutes: int
) -> None:
    stamps = _stamps("2026-01-14 12:00")
    assert grid_ends(stamps, granularity)[0] - stamps[0] == timedelta(minutes=minutes)


@pytest.mark.parametrize(
    ("granularity", "stamp", "end"),
    [
        (Granularity.D1, "2024-12-31", "2025-01-01"),
        (Granularity.W1, "2026-01-12", "2026-01-19"),  # Monday to Monday
        (Granularity.MO1, "2024-02-01", "2024-03-01"),  # 29 days
        (Granularity.Q1, "2025-04-01", "2025-07-01"),
        (Granularity.Q1, "2025-10-01", "2026-01-01"),
    ],
)
def test_daily_family_grid_end_is_the_next_calendar_bucket(
    granularity: Granularity, stamp: str, end: str
) -> None:
    assert grid_ends(_stamps(stamp), granularity)[0] == _stamps(end)[0]


@pytest.mark.parametrize("granularity", list(Granularity))
def test_with_grid_periods_marks_nothing_and_leaves_the_input(
    granularity: Granularity,
) -> None:
    frame = _frame("2026-01-05", "2026-01-12")
    before = frame.copy()

    got = with_grid_periods(frame, granularity)

    assert got["closing_print"].tolist() == [False, False]
    assert got["closing_print"].dtype == object
    assert got["period_end"].tolist() == list(grid_ends(_stamps(
        "2026-01-05", "2026-01-12"), granularity))  # fmt: skip
    pd.testing.assert_frame_equal(frame, before)


def test_marks_are_true_false_or_none() -> None:
    close = datetime(2026, 1, 15, 1, tzinfo=UTC)  # 20:00 New York on the 14th
    stamps = _stamps(
        "2026-01-15 01:00",  # covered, at the close
        "2026-01-14 15:00",  # covered
        "2026-01-13 15:00",  # before the covered dates
        "2026-01-15 15:00",  # after them
    )
    day = date(2026, 1, 14)

    marks = closing_print_marks(stamps, (day, day), ET, [close])

    assert [type(m) for m in marks] == [bool, bool, type(None), type(None)]
    assert marks.tolist() == [True, False, None, None]


def test_a_close_outside_the_covered_dates_is_not_marked() -> None:
    close = datetime(2026, 1, 15, 1, tzinfo=UTC)
    day = date(2026, 1, 13)
    marks = closing_print_marks(_stamps("2026-01-15 01:00"), (day, day), ET, [close])
    assert marks.tolist() == [None]


class _UnusableConnection:
    def __getattr__(self, name: str) -> Any:
        raise AssertionError(f"the connection was used: {name}")


def test_an_empty_frame_is_returned_without_a_query() -> None:
    frame = pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
    conn: Any = _UnusableConnection()
    assert with_periods(conn, "AAA", Granularity.M1, frame) is frame


@pytest.mark.parametrize("granularity", list(GRANULARITY_CALENDAR_WIDTH))
def test_the_daily_family_is_answered_without_a_query(
    granularity: Granularity,
) -> None:
    conn: Any = _UnusableConnection()
    got = with_periods(conn, "AAA", granularity, _frame("2026-01-01"))
    assert got["closing_print"].tolist() == [False]
