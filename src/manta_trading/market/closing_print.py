"""The closing print among equity ``utc`` bars (slice 193 D5).

A ``utc`` bar covers its UTC grid bucket, ``[timestamp, timestamp + width)``.
The one exception is the bar stamped at a session's extended close: no minute
of trading carries that stamp, so it is the closing print, a single instant.
A session whose bars were built from trades has no such bar: there the minute
holds ordinary overnight trades (slice 180 D5).

``closing_print`` is three-valued. It is ``None`` when the calendar cannot say
(the bar is outside the held sessions or past the holiday bound, or the symbol
has no calendar), and is an object column so ``None`` stays ``None``.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import psycopg

from manta_trading.constants import (
    GRANULARITY_BAR_MINUTES,
    Granularity,
    SessionMode,
)
from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    PUBLISHED_STATUSES,
    read_session_statuses,
)
from manta_trading.data.base.symbol_calendar import symbol_calendar_or_none
from manta_trading.market.calendar_days import has_extended_hours, session_span
from manta_trading.market.session_bars import (
    MissingExtendedBoundsError,
    session_bounds,
)


def closing_print_marks(
    stamps: pd.DatetimeIndex,
    covered: tuple[date, date],
    zone: ZoneInfo,
    extended_closes: Sequence[datetime],
) -> np.ndarray:
    """``True``, ``False`` or ``None`` for each stamp.

    A stamp is covered when its date in ``zone`` is in ``covered`` (inclusive);
    a covered stamp is the closing print when it is one of ``extended_closes``.
    """
    local_days = stamps.tz_convert(zone).tz_localize(None).normalize()
    first, last = (pd.Timestamp(day) for day in covered)
    is_covered = np.asarray((local_days >= first) & (local_days <= last))
    is_print = np.asarray(stamps.isin(pd.to_datetime(list(extended_closes), utc=True)))
    marks = np.full(len(stamps), None, dtype=object)
    marks[is_covered] = False
    marks[is_covered & is_print] = True
    return marks


def without_closing_print(frame: pd.DataFrame) -> pd.DataFrame:
    """``frame`` with ``closing_print`` ``False``: the whole answer for the
    daily family."""
    return frame.assign(closing_print=np.full(len(frame), False, dtype=object))


def with_closing_print(
    conn: psycopg.Connection[Any],
    symbol: str,
    granularity: Granularity,
    frame: pd.DataFrame,
) -> pd.DataFrame:
    """``frame`` (``utc`` bars indexed by stamp) with ``closing_print``; an
    empty frame is returned as it is.

    Only an intraday, non-empty frame is queried for.

    Raises:
        ValueError: the symbol's instruments name different calendars.
        MissingExtendedBoundsError: a session in range has no extended close on
            a calendar with extended hours.
    """
    if frame.empty:
        return frame
    if granularity not in GRANULARITY_BAR_MINUTES:
        return without_closing_print(frame)
    marks = _marks_from_calendar(conn, symbol, pd.DatetimeIndex(frame.index))
    return frame.assign(closing_print=marks)


def _marks_from_calendar(
    conn: psycopg.Connection[Any], symbol: str, stamps: pd.DatetimeIndex
) -> np.ndarray:
    calendar = symbol_calendar_or_none(conn, symbol)
    span = None if calendar is None else session_span(conn, calendar.calendar_id)
    if calendar is None or span is None:
        return np.full(len(stamps), None, dtype=object)
    covered = (span[0], min(span[1], calendar.holidays_seeded_through))
    closes: list[datetime] = []
    if has_extended_hours(conn, calendar.calendar_id):
        closes = _extended_closes(conn, symbol, calendar.calendar_id, stamps)
    return closing_print_marks(stamps, covered, calendar.zone, closes)


def _extended_closes(
    conn: psycopg.Connection[Any],
    symbol: str,
    calendar_id: str,
    stamps: pd.DatetimeIndex,
) -> list[datetime]:
    """The extended closes a closing print could sit on. A session's print is
    stamped on the same or the next UTC date, so the read starts a day before the
    first stamp. Sessions built from trades have none."""
    first, last = stamps.min().date() - timedelta(days=1), stamps.max().date()
    sessions = session_bounds(conn, calendar_id, first, last, SessionMode.EXTENDED)
    loads = read_session_statuses(conn, first, last)
    closes: list[datetime] = []
    for session in sessions:
        if loads.get(session.session_date) in PUBLISHED_STATUSES:
            continue
        if session.extended_close is None:
            raise MissingExtendedBoundsError(
                f"{symbol}: no extended close for session {session.session_date}"
            )
        closes.append(session.extended_close)
    return closes
