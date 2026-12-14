"""Read the trading calendars and their sessions, one row per calendar date."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from enum import StrEnum
from typing import Any, NamedTuple
from zoneinfo import ZoneInfo

import psycopg
from psycopg.rows import dict_row

from manta_trading.constants import SessionMode
from manta_trading.data.base.session_population import is_weekend
from manta_trading.data.base.symbol_calendar import SymbolCalendar
from manta_trading.data.base.trading_calendar import (
    CalendarNotFoundError,
    MarketStatus,
)
from manta_trading.market.session_bars import check_horizon, session_bounds
from manta_trading.market.session_phases import SessionBounds

# Schema columns (migrations 004 and 057), aliased to the names the output
# uses — the same aliases TradingCalendar._ensure_loaded uses.
CALENDARS_LIST_SQL = (
    "SELECT calendar_id,"
    "  exchange_name AS calendar_name,"
    "  timezone,"
    "  market_open AS market_open_time,"
    "  market_close AS market_close_time,"
    "  has_extended_hours,"
    "  extended_open AS extended_open_time,"
    "  extended_close AS extended_close_time,"
    "  holidays_seeded_through "
    "FROM trading_calendars ORDER BY calendar_id"
)


class SessionStatus(StrEnum):
    """What a calendar date is: a normal session, a closure or an altered one."""

    OPEN = "open"
    CLOSED = MarketStatus.CLOSED.value
    EARLY_CLOSE = MarketStatus.EARLY_CLOSE.value
    LATE_OPEN = MarketStatus.LATE_OPEN.value


class Holiday(NamedTuple):
    """The stored facts of one ``trading_holidays`` row."""

    name: str
    status: MarketStatus


@dataclass(frozen=True)
class CalendarDay:
    """One calendar date; the instants are UTC and ``None`` when not held."""

    session_date: date
    status: SessionStatus
    open_time: datetime | None
    close_time: datetime | None
    extended_open_time: datetime | None
    extended_close_time: datetime | None
    holiday_name: str | None


class CalendarSpanError(ValueError):
    """The requested range leaves the sessions the calendar holds, so a missing
    row would not mean "closed". The API answers it with a ``422``."""


class CalendarDataError(RuntimeError):
    """A date's session and holiday rows contradict each other, a weekday has
    neither, or a session lacks an extended bound its calendar holds. This is
    damaged calendar data: the API answers it with a logged ``500``."""


def _utc(instant: datetime | None) -> datetime | None:
    return None if instant is None else instant.astimezone(UTC)


def project_day(
    day: date, session: SessionBounds | None, holiday: Holiday | None
) -> CalendarDay:
    """``day``'s row from its session and holiday rows.

    Raises:
        CalendarDataError: a session on a ``closed`` holiday, an early close
            or late open with no session, or a weekday with neither row.
    """
    name = None if holiday is None else holiday.name
    closure = holiday is not None and holiday.status is MarketStatus.CLOSED
    if session is None:
        if holiday is None and not is_weekend(day):
            raise CalendarDataError(
                f"{day}: a weekday with no trading_sessions row and no "
                "trading_holidays row"
            )
        if holiday is not None and not closure:
            raise CalendarDataError(
                f"{day}: no trading_sessions row, but trading_holidays says "
                f"{holiday.status.value} ({holiday.name})"
            )
        return CalendarDay(day, SessionStatus.CLOSED, None, None, None, None, name)
    if closure:
        raise CalendarDataError(
            f"{day}: a trading_sessions row ({session.open} to {session.close}), "
            f"but trading_holidays says closed ({name})"
        )
    status = (
        SessionStatus.OPEN if holiday is None else SessionStatus(holiday.status.value)
    )
    return CalendarDay(
        session_date=day,
        status=status,
        open_time=_utc(session.open),
        close_time=_utc(session.close),
        extended_open_time=_utc(session.extended_open),
        extended_close_time=_utc(session.extended_close),
        holiday_name=name,
    )


def list_calendars(conn: psycopg.Connection[Any]) -> list[dict[str, Any]]:
    """Every calendar row, ordered by id, under the aliases of the statement."""
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(CALENDARS_LIST_SQL)
        return cur.fetchall()


def calendar_by_id(conn: psycopg.Connection[Any], calendar_id: str) -> SymbolCalendar:
    """The calendar ``calendar_id``.

    Raises:
        CalendarNotFoundError: no ``trading_calendars`` row has this id.
    """
    row = conn.execute(
        "SELECT calendar_id, timezone, holidays_seeded_through "
        "FROM trading_calendars WHERE calendar_id = %s",
        (calendar_id,),
    ).fetchone()
    if row is None:
        raise CalendarNotFoundError(calendar_id)
    return SymbolCalendar(row[0], ZoneInfo(row[1]), row[2])


def session_span(
    conn: psycopg.Connection[Any], calendar_id: str
) -> tuple[date, date] | None:
    """The first and last ``session_date`` held, or ``None`` with no sessions."""
    row = conn.execute(
        "SELECT min(session_date), max(session_date) FROM trading_sessions "
        "WHERE calendar_id = %s",
        (calendar_id,),
    ).fetchone()
    if row is None or row[0] is None:
        return None
    return row[0], row[1]


def _holiday_rows(
    conn: psycopg.Connection[Any], calendar_id: str, start: date, end: date
) -> list[tuple[Any, ...]]:
    return conn.execute(
        "SELECT holiday_date, holiday_name, market_status FROM trading_holidays "
        "WHERE calendar_id = %s AND holiday_date BETWEEN %s AND %s",
        (calendar_id, start, end),
    ).fetchall()


def _has_extended_hours(conn: psycopg.Connection[Any], calendar_id: str) -> bool:
    row = conn.execute(
        "SELECT has_extended_hours FROM trading_calendars WHERE calendar_id = %s",
        (calendar_id,),
    ).fetchone()
    if row is None:
        raise CalendarNotFoundError(calendar_id)
    return row[0]


def calendar_days(
    conn: psycopg.Connection[Any],
    calendar: SymbolCalendar,
    start: date,
    end: date,
) -> list[CalendarDay]:
    """One row per date from ``start`` to ``end`` inclusive, in order.

    Raises:
        SessionHorizonError: ``end`` is past the calendar's holiday bound.
        CalendarSpanError: the range leaves the held sessions.
        CalendarDataError: a date's stored rows are contradictory or missing.
    """
    check_horizon(calendar, end)
    calendar_id = calendar.calendar_id
    span = session_span(conn, calendar_id)
    if span is None:
        raise CalendarSpanError(f"{calendar_id} holds no sessions")
    first, last = span
    if start < first or end > last:
        raise CalendarSpanError(
            f"{calendar_id} sessions are held from {first} through {last}; "
            f"the requested range {start}..{end} is outside them"
        )
    sessions = {
        s.session_date: s
        for s in session_bounds(conn, calendar_id, start, end, SessionMode.EXTENDED)
    }
    if _has_extended_hours(conn, calendar_id):
        for session in sessions.values():
            if session.extended_open is None or session.extended_close is None:
                raise CalendarDataError(
                    f"{session.session_date}: {calendar_id} holds extended hours, "
                    "but its trading_sessions row lacks an extended bound"
                )
    holidays = {
        day: Holiday(name, MarketStatus(status))
        for day, name, status in _holiday_rows(conn, calendar_id, start, end)
    }
    dates = (start + timedelta(days=n) for n in range((end - start).days + 1))
    return [project_day(day, sessions.get(day), holidays.get(day)) for day in dates]
