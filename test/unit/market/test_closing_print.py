"""The equity closing print, the parts that need no database (slice 193)."""

from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

from manta_trading.constants import GRANULARITY_BAR_MINUTES, Granularity
from manta_trading.market.closing_print import (
    closing_print_marks,
    with_closing_print,
    without_closing_print,
)

ET = ZoneInfo("America/New_York")


def _stamps(*texts: str) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(pd.to_datetime(list(texts), utc=True))


def _frame(*texts: str) -> pd.DataFrame:
    return pd.DataFrame({"close": [1.0] * len(texts)}, index=_stamps(*texts))


def test_without_closing_print_marks_nothing_and_leaves_the_input() -> None:
    frame = _frame("2026-01-05", "2026-01-12")
    before = frame.copy()

    got = without_closing_print(frame)

    assert got["closing_print"].tolist() == [False, False]
    assert got["closing_print"].dtype == object
    assert list(got.columns) == [*before.columns, "closing_print"]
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
    assert with_closing_print(conn, "AAA", Granularity.M1, frame) is frame


@pytest.mark.parametrize(
    "granularity", [g for g in Granularity if g not in GRANULARITY_BAR_MINUTES]
)
def test_the_daily_family_is_answered_without_a_query(
    granularity: Granularity,
) -> None:
    conn: Any = _UnusableConnection()
    got = with_closing_print(conn, "AAA", granularity, _frame("2026-01-01"))
    assert got["closing_print"].tolist() == [False]
