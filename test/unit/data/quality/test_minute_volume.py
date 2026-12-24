"""Unit tests for the minute volume rule and its session window (slice 178)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    SessionWindowError,
    build_session_window,
)

ET = ZoneInfo("America/New_York")


def et(day: date, hour: int, minute: int = 0) -> datetime:
    return datetime(day.year, day.month, day.day, hour, minute, tzinfo=ET)


def window(
    session: date, previous: date | None = None, previous_close_hour: int = 20
) -> SessionWindow:
    """A regular session's window; ``previous`` is the session before it."""
    return build_session_window(
        session,
        close=et(session, 16),
        extended_open=et(session, 4),
        extended_close=et(session, 20),
        previous_extended_close=(
            et(previous, previous_close_hour) if previous else None
        ),
    )


class TestSessionWindow:
    def test_calendar_day_before_overnight_trading(self) -> None:
        friday = date(2026, 12, 4)
        w = window(friday, previous=date(2026, 12, 3))
        assert (w.start, w.end) == (et(friday, 0), et(date(2026, 12, 5), 0))
        assert w.contains(et(friday, 20))
        assert not w.contains(et(date(2026, 12, 3), 23, 59))

    def test_first_overnight_session_starts_at_fridays_extended_close(self) -> None:
        monday, friday = date(2026, 12, 7), date(2026, 12, 4)
        w = window(monday, previous=friday)
        assert (w.start, w.end) == (et(friday, 20), et(monday, 20))

    def test_monday_takes_in_sunday_evening(self) -> None:
        w = window(date(2026, 12, 14), previous=date(2026, 12, 11))
        assert w.contains(et(date(2026, 12, 13), 21))

    def test_session_after_an_early_close(self) -> None:
        friday = date(2027, 11, 26)
        w = window(date(2027, 11, 29), previous=friday, previous_close_hour=17)
        assert w.start == et(friday, 17)

    def test_a_bar_at_the_end_is_outside(self) -> None:
        w = window(date(2026, 12, 8), previous=date(2026, 12, 7))
        assert w.contains(w.start)
        assert w.contains(w.end - timedelta(minutes=1))
        assert not w.contains(w.end)

    def test_bounds_are_utc(self) -> None:
        w = window(date(2026, 12, 8), previous=date(2026, 12, 7))
        assert w.close == datetime(2026, 12, 8, 21, tzinfo=UTC)
        assert w.close.tzinfo is UTC

    @pytest.mark.parametrize(
        "missing", ["close", "extended_open", "extended_close", "previous"]
    )
    def test_a_missing_bound_raises_naming_the_session(self, missing: str) -> None:
        session = date(2026, 12, 8)
        bounds: dict[str, datetime | None] = {
            "close": et(session, 16),
            "extended_open": et(session, 4),
            "extended_close": et(session, 20),
            "previous_extended_close": et(date(2026, 12, 7), 20),
        }
        name = "previous_extended_close" if missing == "previous" else missing
        bounds[name] = None
        with pytest.raises(SessionWindowError, match="2026-12-08"):
            build_session_window(session, **bounds)

    def test_no_previous_session_is_fine_before_overnight_trading(self) -> None:
        session = date(2020, 1, 2)
        assert window(session).start == et(session, 0)
