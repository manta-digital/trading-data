"""Response models for the trading calendar routes."""

from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict

from manta_trading.market.calendar_days import SessionStatus


class CalendarSummary(BaseModel):
    """One trading calendar."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    calendar_id: str
    """The id the sessions route accepts."""
    name: str
    timezone: str
    """IANA time zone of the exchange."""
    has_extended_hours: bool
    holidays_seeded_through: date
    """The last date whose holidays are known."""


class CalendarsResponse(BaseModel):
    """Response body for ``GET /api/v1/calendars``."""

    calendars: list[CalendarSummary]
    count: int


class SessionDay(BaseModel):
    """One calendar date. The instants are UTC and are the authority on when
    the session opens and closes."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    session_date: date
    """The calendar's own date for the session, not a UTC date."""
    status: SessionStatus
    open_time: datetime | None
    """Null on a closed date."""
    close_time: datetime | None
    """Null on a closed date."""
    extended_open_time: datetime | None
    """Null on a closed date and on a calendar without extended hours."""
    extended_close_time: datetime | None
    """Null on a closed date and on a calendar without extended hours."""
    holiday_name: str | None
    """Set on any date that is a holiday or has altered hours."""


class CalendarSessionsResponse(BaseModel):
    """Response body for ``GET /api/v1/calendars/{calendar_id}/sessions``."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    calendar_id: str
    timezone: str
    start: date
    end: date
    count: int
    """The number of dates from ``start`` to ``end``, both included."""
    sessions: list[SessionDay]
    """One row per date, in date order, closed dates included."""
