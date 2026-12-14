"""Calendar day projection and range refusals (no database)."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, date, datetime, time, timedelta
from unittest.mock import MagicMock, patch
from zoneinfo import ZoneInfo

import pytest

from manta_trading.data.base.symbol_calendar import SymbolCalendar
from manta_trading.data.base.trading_calendar import MarketStatus
from manta_trading.market import calendar_days as module
from manta_trading.market.calendar_days import (
    CalendarDataError,
    CalendarSpanError,
    Holiday,
    SessionStatus,
    calendar_days,
    project_day,
)
from manta_trading.market.session_bars import SessionHorizonError
from manta_trading.market.session_phases import SessionBounds

DENVER = ZoneInfo("America/Denver")
DAY = date(2025, 7, 3)


def _at(day: date, hour: int, minute: int = 0) -> datetime:
    """``day`` at ``hour`` UTC, expressed in the test cluster's session zone."""
    instant = datetime.combine(day, time(hour, minute), tzinfo=UTC)
    return instant.astimezone(DENVER)


def _session(day: date = DAY, *, extended: bool = True) -> SessionBounds:
    return SessionBounds(
        session_date=day,
        open=_at(day, 13, 30),
        close=_at(day, 17),
        extended_open=_at(day, 8) if extended else None,
        extended_close=_at(day, 21) if extended else None,
    )


def test_session_status_wire_values() -> None:
    assert [s.value for s in SessionStatus] == [
        "open",
        "closed",
        "early_close",
        "late_open",
    ]


def test_open_weekday() -> None:
    row = project_day(DAY, _session(), None)
    assert row.session_date == DAY
    assert row.status is SessionStatus.OPEN
    assert row.open_time == _at(DAY, 13, 30)
    assert row.close_time == _at(DAY, 17)
    assert row.extended_open_time == _at(DAY, 8)
    assert row.extended_close_time == _at(DAY, 21)
    assert row.holiday_name is None


def _assert_closed(row: module.CalendarDay) -> None:
    assert row.status is SessionStatus.CLOSED
    assert row.open_time is None
    assert row.close_time is None
    assert row.extended_open_time is None
    assert row.extended_close_time is None


def test_weekend() -> None:
    row = project_day(date(2025, 7, 5), None, None)
    _assert_closed(row)
    assert row.holiday_name is None


def test_weekday_with_neither_row_is_damaged_data() -> None:
    with pytest.raises(CalendarDataError, match=r"2025-07-03.*no trading_sessions"):
        project_day(DAY, None, None)


def test_closed_holiday() -> None:
    holiday = Holiday("Independence Day", MarketStatus.CLOSED)
    row = project_day(date(2025, 7, 4), None, holiday)
    _assert_closed(row)
    assert row.holiday_name == "Independence Day"


@pytest.mark.parametrize(
    ("stored", "expected"),
    [
        (MarketStatus.EARLY_CLOSE, SessionStatus.EARLY_CLOSE),
        (MarketStatus.LATE_OPEN, SessionStatus.LATE_OPEN),
    ],
)
def test_altered_session(stored: MarketStatus, expected: SessionStatus) -> None:
    session = _session()
    row = project_day(DAY, session, Holiday("Altered", stored))
    assert row.status is expected
    assert row.open_time == session.open
    assert row.close_time == session.close
    assert row.holiday_name == "Altered"


def test_late_open_that_also_closes_early() -> None:
    session = SessionBounds(DAY, _at(DAY, 15), _at(DAY, 17), None, None)
    row = project_day(DAY, session, Holiday("Sandy", MarketStatus.LATE_OPEN))
    assert row.status is SessionStatus.LATE_OPEN
    assert row.close_time == _at(DAY, 17)


def test_calendar_without_extended_hours() -> None:
    row = project_day(DAY, _session(extended=False), None)
    assert row.open_time is not None
    assert row.extended_open_time is None
    assert row.extended_close_time is None


def test_instants_are_converted_to_utc() -> None:
    session = _session()
    row = project_day(DAY, session, None)
    pairs = [
        (row.open_time, session.open),
        (row.close_time, session.close),
        (row.extended_open_time, session.extended_open),
        (row.extended_close_time, session.extended_close),
    ]
    for converted, stored in pairs:
        assert converted is not None
        assert converted == stored
        assert converted.utcoffset() == timedelta(0)


def test_session_on_a_closed_holiday_is_damaged_data() -> None:
    holiday = Holiday("Independence Day", MarketStatus.CLOSED)
    with pytest.raises(CalendarDataError, match=r"2025-07-03.*closed"):
        project_day(DAY, _session(), holiday)


@pytest.mark.parametrize("stored", [MarketStatus.EARLY_CLOSE, MarketStatus.LATE_OPEN])
def test_altered_holiday_without_session_is_damaged_data(
    stored: MarketStatus,
) -> None:
    with pytest.raises(CalendarDataError, match=rf"2025-07-03.*{stored.value}"):
        project_day(DAY, None, Holiday("Altered", stored))


FIRST = date(2025, 1, 2)
LAST = date(2025, 1, 6)
BOUND = date(2025, 1, 8)
CALENDAR = SymbolCalendar("NYSE", ZoneInfo("America/New_York"), BOUND)


@contextmanager
def _reads(
    span: tuple[date, date] | None = (FIRST, LAST),
) -> Iterator[tuple[MagicMock, MagicMock]]:
    """Patch the module's reads; yields the session and holiday read mocks."""
    # The weekdays from FIRST to LAST; the 4th and 5th are a weekend.
    held = [_session(date(2025, 1, d)) for d in (2, 3, 6)]
    with (
        patch.object(module, "session_span", return_value=span),
        patch.object(module, "session_bounds", return_value=held) as bounds,
        patch.object(module, "_holiday_rows", return_value=[]) as holidays,
        patch.object(module, "_has_extended_hours", return_value=True),
    ):
        yield bounds, holidays


def _days(start: date, end: date) -> list[module.CalendarDay]:
    return calendar_days(MagicMock(), CALENDAR, start, end)


def test_single_date_gives_one_row() -> None:
    with _reads():
        rows = _days(FIRST, FIRST)
    assert [r.session_date for r in rows] == [FIRST]


def test_the_whole_held_span_is_served_in_order() -> None:
    with _reads():
        rows = _days(FIRST, LAST)
    assert [r.session_date for r in rows] == [date(2025, 1, d) for d in range(2, 7)]


@pytest.mark.parametrize(
    ("start", "end"),
    [(FIRST - timedelta(days=1), LAST), (FIRST, LAST + timedelta(days=1))],
)
def test_range_outside_the_held_sessions(start: date, end: date) -> None:
    with _reads() as (bounds, holidays), pytest.raises(CalendarSpanError) as raised:
        _days(start, end)
    assert str(raised.value) == (
        f"NYSE sessions are held from {FIRST} through {LAST}; "
        f"the requested range {start}..{end} is outside them"
    )
    bounds.assert_not_called()
    holidays.assert_not_called()


@pytest.mark.parametrize("span", [(FIRST, LAST), None])
def test_past_the_holiday_bound(span: tuple[date, date] | None) -> None:
    with _reads(span) as (bounds, holidays), pytest.raises(SessionHorizonError):
        _days(FIRST, BOUND + timedelta(days=1))
    bounds.assert_not_called()
    holidays.assert_not_called()


def test_calendar_with_no_sessions() -> None:
    with _reads(None) as (bounds, holidays), pytest.raises(CalendarSpanError) as raised:
        _days(FIRST, LAST)
    assert str(raised.value) == "NYSE holds no sessions"
    bounds.assert_not_called()
    holidays.assert_not_called()


@pytest.mark.parametrize(
    ("opens", "closes"), [(None, _at(FIRST, 21)), (_at(FIRST, 8), None)]
)
def test_extended_calendar_without_a_bound_is_damaged_data(
    opens: datetime | None, closes: datetime | None
) -> None:
    held = _session(FIRST)
    broken = SessionBounds(FIRST, held.open, held.close, opens, closes)
    with _reads() as (bounds, _), pytest.raises(CalendarDataError, match="2025-01-02"):
        bounds.return_value = [broken]
        _days(FIRST, FIRST)


def test_calendar_without_extended_hours_is_served_with_nulls() -> None:
    with _reads() as (bounds, _):
        bounds.return_value = [_session(FIRST, extended=False)]
        with patch.object(module, "_has_extended_hours", return_value=False):
            (row,) = _days(FIRST, FIRST)
    assert row.extended_open_time is None
    assert row.extended_close_time is None
