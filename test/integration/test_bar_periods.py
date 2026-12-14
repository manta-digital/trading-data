"""``with_periods`` against the real NYSE calendar (slice 193 D5).

The frames are hand made: the rule reads only the instrument and the calendar,
so no minute bar is seeded.
"""

from __future__ import annotations

from collections.abc import Iterator
from datetime import date, timedelta
from typing import Any

import pandas as pd
import psycopg
import pytest

from manta_trading.constants import GRANULARITY_BAR_MINUTES, Granularity
from manta_trading.market.bar_periods import with_periods
from manta_trading.market.session_bars import MissingExtendedBoundsError

#: The extended close (20:00 New York, 17:00 on an early close) in UTC.
WINTER_CLOSE = "2026-01-15 01:00"
SUMMER_CLOSE = "2026-07-10 00:00"
EARLY_CLOSE = "2025-11-28 22:00"


def _instrument(
    conn: psycopg.Connection[Any], symbol: str, venue: str, calendar: str | None
) -> None:
    conn.execute(
        "INSERT INTO instruments (canonical_id, symbol, asset_class, venue, "
        "trading_calendar_id, eodhd_type, eodhd_exchange) "
        "VALUES (%s, %s, 'equity', %s, %s, 'Common Stock', 'NYSE')",
        (f"{symbol}.{venue}", symbol, venue, calendar),
    )


@pytest.fixture(scope="module")
def conn(module_migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    with psycopg.connect(module_migrated_db) as setup:
        _instrument(setup, "AAA", "US", "NYSE")
        _instrument(setup, "NOCAL", "US", None)
        _instrument(setup, "DUP", "US", "NYSE")
        _instrument(setup, "DUP", "OTHER", "NASDAQ")
        for calendar_id, bound in (("DAY", "2026-12-31"), ("BOUND", "2026-01-14")):
            _regular_only_calendar(setup, calendar_id, bound)
    with psycopg.connect(module_migrated_db, autocommit=True) as reader:
        yield reader


def _regular_only_calendar(
    conn: psycopg.Connection[Any], calendar_id: str, bound: str
) -> None:
    """A calendar without extended hours, sessions 2026-01-12 to 16, and one
    instrument on it named after it. Its rows have no extended bounds."""
    conn.execute(
        "INSERT INTO trading_calendars (calendar_id, exchange_name, timezone, "
        "market_open, market_close, has_extended_hours, holidays_seeded_through) "
        "VALUES (%s, %s, 'America/New_York', '09:30', '16:00', false, %s)",
        (calendar_id, calendar_id, bound),
    )
    for day in range(12, 17):
        conn.execute(
            "INSERT INTO trading_sessions (calendar_id, session_date, "
            "session_open_utc, session_close_utc) VALUES (%s, %s, %s, %s)",
            (
                calendar_id,
                date(2026, 1, day),
                f"2026-01-{day} 14:30+00",
                f"2026-01-{day} 21:00+00",
            ),
        )
    _instrument(conn, calendar_id, "US", calendar_id)


def _frame(*texts: str) -> pd.DataFrame:
    stamps = pd.DatetimeIndex(pd.to_datetime(list(texts), utc=True))
    return pd.DataFrame({"close": [1.0] * len(texts)}, index=stamps)


def _marked(
    conn: psycopg.Connection[Any],
    granularity: Granularity,
    *texts: str,
    symbol: str = "AAA",
) -> list[tuple[timedelta, bool | None]]:
    """Each bar's period length and mark."""
    got = with_periods(conn, symbol, granularity, _frame(*texts))
    assert got["closing_print"].dtype == object
    lengths = got["period_end"] - got.index
    return list(zip(lengths, got["closing_print"], strict=True))


MINUTE, ZERO = timedelta(minutes=1), timedelta(0)


def test_a_minute_inside_a_session_is_one_minute(
    conn: psycopg.Connection[Any],
) -> None:
    assert _marked(conn, Granularity.M1, "2026-01-14 15:00") == [(MINUTE, False)]


@pytest.mark.parametrize("stamp", [WINTER_CLOSE, SUMMER_CLOSE, EARLY_CLOSE])
def test_the_bar_at_the_extended_close_is_the_print(
    conn: psycopg.Connection[Any], stamp: str
) -> None:
    assert _marked(conn, Granularity.M1, stamp) == [(ZERO, True)]


@pytest.mark.parametrize(
    "granularity", [Granularity.M5, Granularity.M15, Granularity.H1]
)
def test_the_print_is_marked_at_the_other_small_sizes(
    conn: psycopg.Connection[Any], granularity: Granularity
) -> None:
    assert _marked(conn, granularity, WINTER_CLOSE) == [(ZERO, True)]


def test_a_print_whose_session_is_the_day_before_the_frame(
    conn: psycopg.Connection[Any],
) -> None:
    got = _marked(conn, Granularity.M1, WINTER_CLOSE, "2026-01-15 01:01")
    assert got == [(ZERO, True), (MINUTE, False)]


@pytest.mark.parametrize(
    ("stamp", "length", "mark"),
    [
        (SUMMER_CLOSE, ZERO, True),
        ("2026-01-15 00:00", timedelta(hours=4), False),  # the print is inside
        ("2025-11-28 20:00", timedelta(hours=4), False),  # likewise
    ],
)
def test_a_four_hour_bar_that_only_contains_the_print_is_not_it(
    conn: psycopg.Connection[Any], stamp: str, length: timedelta, mark: bool
) -> None:
    assert _marked(conn, Granularity.H4, stamp) == [(length, mark)]


@pytest.mark.parametrize(
    "stamp",
    [
        "2019-06-03 15:00",  # before the first held session
        "2028-12-30 15:00",  # after the last
        "2029-01-02 15:00",  # past the holiday bound
    ],
)
def test_outside_the_calendar_the_mark_is_null(
    conn: psycopg.Connection[Any], stamp: str
) -> None:
    assert _marked(conn, Granularity.M1, stamp) == [(MINUTE, None)]


def test_a_frame_across_the_first_session_holds_both(
    conn: psycopg.Connection[Any],
) -> None:
    got = _marked(conn, Granularity.M1, "2019-12-31 15:00", "2020-01-02 15:00")
    assert got == [(MINUTE, None), (MINUTE, False)]


def test_a_day_with_no_session_is_covered(conn: psycopg.Connection[Any]) -> None:
    assert _marked(conn, Granularity.M1, "2026-01-17 15:00") == [(MINUTE, False)]


def test_a_calendar_without_extended_hours_has_no_print(
    conn: psycopg.Connection[Any],
) -> None:
    got = _marked(
        conn,
        Granularity.M1,
        "2026-01-09 15:00",
        "2026-01-14 21:00",  # the regular close
        "2026-01-15 01:00",
        "2026-01-20 15:00",
        symbol="DAY",
    )
    assert [mark for _, mark in got] == [None, False, False, None]


def test_the_holiday_bound_ends_the_covered_dates(
    conn: psycopg.Connection[Any],
) -> None:
    got = _marked(
        conn, Granularity.M1, "2026-01-14 15:00", "2026-01-15 15:00", symbol="BOUND"
    )
    assert [mark for _, mark in got] == [False, None]


@pytest.mark.parametrize("symbol", ["ORPH", "NOCAL"])
def test_a_symbol_without_a_calendar_is_null(
    conn: psycopg.Connection[Any], symbol: str
) -> None:
    got = _marked(conn, Granularity.M1, WINTER_CLOSE, "2026-01-14 15:00", symbol=symbol)
    assert got == [(MINUTE, None), (MINUTE, None)]


def test_instruments_on_two_calendars_are_an_error(
    conn: psycopg.Connection[Any],
) -> None:
    with pytest.raises(ValueError, match="DUP: expected one"):
        _marked(conn, Granularity.M1, WINTER_CLOSE, symbol="DUP")


def test_a_missing_extended_close_in_range_is_an_error(migrated_db: str) -> None:
    with psycopg.connect(migrated_db) as conn:
        _instrument(conn, "AAA", "US", "NYSE")
        conn.execute(
            "UPDATE trading_sessions SET extended_close_utc = NULL "
            "WHERE calendar_id = 'NYSE' AND session_date = '2026-01-14'"
        )
        with pytest.raises(MissingExtendedBoundsError, match="AAA.*2026-01-14"):
            _marked(conn, Granularity.M1, WINTER_CLOSE)
        # Out of the read's range: from the day before to the last stamp.
        assert _marked(conn, Granularity.M1, "2026-01-20 15:00") == [(MINUTE, False)]


@pytest.mark.parametrize("granularity", list(GRANULARITY_BAR_MINUTES))
def test_the_connection_timezone_does_not_change_the_answer(
    conn: psycopg.Connection[Any], module_migrated_db: str, granularity: Granularity
) -> None:
    stamps = ("2026-01-14 15:00", "2026-01-15 00:00", WINTER_CLOSE, SUMMER_CLOSE)
    frames = []
    for tz in ("UTC", "America/Denver"):
        with psycopg.connect(module_migrated_db) as other:
            other.execute(f"SET TIME ZONE '{tz}'")
            frames.append(with_periods(other, "AAA", granularity, _frame(*stamps)))
    pd.testing.assert_frame_equal(*frames)
    assert frames[0]["closing_print"].sum() >= 1
