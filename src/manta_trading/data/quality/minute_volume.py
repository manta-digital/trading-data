"""Which minutes a session's daily volume counts (slice 178, D1)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from typing import Any

import psycopg

from manta_trading.constants import (
    HEALTH_MINUTE_SESSION_CALENDAR,
    OVERNIGHT_VOLUME_FIRST_SESSION,
)
from manta_trading.data.quality.off_tape_store import et_day_start

# ---------------------------------------------------------------------------
# Which minutes belong to a session
# ---------------------------------------------------------------------------


class SessionWindowError(ValueError):
    """A session's calendar row lacks a bound its window needs."""


@dataclass(frozen=True)
class SessionWindow:
    """One session's bounds in UTC, and the span its daily volume counts."""

    session: date
    start: datetime
    """Start of the span; a bar at this time is inside."""
    end: datetime
    """End of the span; a bar at this time belongs to the next session."""
    close: datetime
    extended_open: datetime
    extended_close: datetime

    def contains(self, when: datetime) -> bool:
        return self.start <= when < self.end


def _bound(session: date, name: str, value: datetime | None) -> datetime:
    if value is None:
        raise SessionWindowError(f"session {session}: {name} is missing")
    return value.astimezone(UTC)


def build_session_window(
    session: date,
    *,
    close: datetime | None,
    extended_open: datetime | None,
    extended_close: datetime | None,
    previous_extended_close: datetime | None,
) -> SessionWindow:
    """Apply the span rule (178 D1) to one session's bounds.

    Before ``OVERNIGHT_VOLUME_FIRST_SESSION`` the span is the ET calendar day;
    from it on, the previous session's extended close to this session's. The
    previous *session's*, so Monday takes in Sunday night's trades.
    """
    own_extended_close = _bound(session, "extended close", extended_close)
    if session < OVERNIGHT_VOLUME_FIRST_SESSION:
        start = et_day_start(session).astimezone(UTC)
        end = et_day_start(session + timedelta(days=1)).astimezone(UTC)
    else:
        start = _bound(
            session, "the previous session's extended close", previous_extended_close
        )
        end = own_extended_close
    return SessionWindow(
        session=session,
        start=start,
        end=end,
        close=_bound(session, "session close", close),
        extended_open=_bound(session, "extended open", extended_open),
        extended_close=own_extended_close,
    )


_SESSION_BOUNDS = """
SELECT session_date
     , session_close_utc
     , extended_open_utc
     , extended_close_utc
     , previous_extended_close_utc
FROM (
    SELECT session_date
         , session_close_utc
         , extended_open_utc
         , extended_close_utc
         , LAG(extended_close_utc) OVER (ORDER BY session_date)
               AS previous_extended_close_utc
    FROM trading_sessions
    WHERE calendar_id = %(calendar)s AND session_date <= %(last)s
) AS bounds
WHERE session_date >= %(first)s
ORDER BY session_date
"""


def read_session_windows(
    conn: psycopg.Connection[Any], first: date, last: date
) -> list[SessionWindow]:
    """Windows of every session dated ``first`` through ``last``, oldest first.

    Empty when the range holds no session. The previous session is found even
    when it lies before ``first``.
    """
    rows = conn.execute(
        _SESSION_BOUNDS,
        {"calendar": HEALTH_MINUTE_SESSION_CALENDAR, "first": first, "last": last},
    ).fetchall()
    return [
        build_session_window(
            session,
            close=close,
            extended_open=extended_open,
            extended_close=extended_close,
            previous_extended_close=previous_extended_close,
        )
        for session, close, extended_open, extended_close, previous_extended_close in (
            rows
        )
    ]
