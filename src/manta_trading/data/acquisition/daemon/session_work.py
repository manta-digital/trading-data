"""What the read of stock bars by session still has to do (slice 195 D2).

Which sessions to ask Polygon for, which stocks have no history yet, and which of the
others still lack a session's bars. All of it is derived from what is stored, so a
killed pass resumes with the rest.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime
from typing import TYPE_CHECKING, Any, Final

from manta_trading.api.polygon import HISTORY
from manta_trading.constants import (
    DAILY_OWED_SESSIONS_PER_PASS,
    DAILY_REFRESH_TRAILING_SESSIONS,
    US_EQUITY_CALENDAR_ID,
)
from manta_trading.data.acquisition.state import LastAttemptOutcome
from manta_trading.data.quality.fetch_status import FetchStatus
from manta_trading.market.schema.daily_sources_sql import has_stock_sql, stock_bars_sql

if TYPE_CHECKING:
    import psycopg


@dataclass(frozen=True, slots=True)
class SessionToRead:
    """A completed session to ask Polygon for."""

    day: date
    closed_at: datetime
    owed: bool
    """Polygon has not answered for it yet."""


_COMPLETED: Final = """
    SELECT session.session_date AS day, session.session_close_utc AS closed_at,
           read.session_date IS NULL AS owed
    FROM trading_sessions AS session
    LEFT JOIN daily_session_reads AS read USING (session_date)
    WHERE session.calendar_id = %(calendar)s
      AND session.session_close_utc <= %(now)s
      AND session.session_date >= %(oldest)s
"""


def sessions_to_read(
    conn: psycopg.Connection[Any], now: datetime
) -> list[SessionToRead]:
    """The last ``DAILY_REFRESH_TRAILING_SESSIONS`` completed sessions and up to
    ``DAILY_OWED_SESSIONS_PER_PASS`` older ones that are owed, newest first.

    None older than Polygon answers for.
    """
    rows = conn.execute(
        f"""
        WITH completed AS ({_COMPLETED}),
        latest AS (SELECT * FROM completed ORDER BY day DESC LIMIT %(latest)s),
        older AS (
            SELECT * FROM completed
            WHERE owed AND day < (SELECT min(day) FROM latest)
            ORDER BY day DESC LIMIT %(older)s
        )
        SELECT day, closed_at, owed
        FROM (SELECT * FROM latest UNION ALL SELECT * FROM older) AS chosen
        ORDER BY day DESC
        """,
        {
            "calendar": US_EQUITY_CALENDAR_ID,
            "now": now,
            "oldest": now.date() - HISTORY,
            "latest": DAILY_REFRESH_TRAILING_SESSIONS,
            "older": DAILY_OWED_SESSIONS_PER_PASS,
        },
    ).fetchall()
    return [SessionToRead(*row) for row in rows]


def completed_sessions(
    conn: psycopg.Connection[Any], now: datetime, since: date
) -> list[SessionToRead]:
    """Every session from ``since`` on that has closed, oldest first."""
    rows = conn.execute(
        f"{_COMPLETED} ORDER BY day",
        {"calendar": US_EQUITY_CALENDAR_ID, "now": now, "oldest": since},
    ).fetchall()
    return [SessionToRead(*row) for row in rows]


def new_stocks(conn: psycopg.Connection[Any], symbols: Sequence[str]) -> list[str]:
    """Those of ``symbols`` that are stocks whose history was never answered.

    They have no ``daily`` state row, or no bar and no attempt that got an answer. An
    empty answer counts as one.
    """
    rows = conn.execute(
        f"""
        SELECT scope.symbol
        FROM unnest(%s::text[]) WITH ORDINALITY AS scope(symbol, place)
        LEFT JOIN acquisition_state AS state
          ON state.symbol = scope.symbol AND state.granularity = 'daily'
        WHERE {has_stock_sql("scope.symbol")}
          AND (state.symbol IS NULL
               OR (coalesce(state.last_attempt_outcome, %s) = %s
                   AND NOT EXISTS (SELECT 1 FROM daily_ohlcv AS bar
                                   WHERE bar.symbol = scope.symbol)))
        ORDER BY scope.place
        """,
        (list(symbols), *[str(LastAttemptOutcome.TRANSIENT_FAILURE)] * 2),
    ).fetchall()
    return [row[0] for row in rows]


def one_by_one(
    conn: psycopg.Connection[Any], symbols: Sequence[str]
) -> dict[str, bool]:
    """Those of ``symbols`` that cannot be read by session: the new stocks (true) and
    what is no stock, the indexes (false). In the order given."""
    rows = conn.execute(
        f"SELECT symbol FROM unnest(%s::text[]) AS scope(symbol)"
        f" WHERE NOT {has_stock_sql('scope.symbol')}",
        (list(symbols),),
    ).fetchall()
    indexes = {row[0] for row in rows}
    new = set(new_stocks(conn, symbols))
    return {symbol: symbol in new for symbol in symbols if symbol in new | indexes}


def stocks_to_do(
    conn: psycopg.Connection[Any],
    symbols: Sequence[str],
    sessions: Sequence[SessionToRead],
    pass_start: datetime,
) -> list[str]:
    """Those of ``symbols`` that are stocks and still lack ``sessions``.

    A stock is done once it is stamped in this pass, unless a session that is owed has
    a ``FAILED_RETRYABLE`` gap. A stamp from before the last completed walk says
    nothing about the sessions still owed after it: they were not part of that walk.
    """
    owed = [session.day for session in sessions if session.owed]
    rows = conn.execute(
        f"""
        WITH owed AS (
            SELECT session_open_utc AS opened FROM trading_sessions
            WHERE calendar_id = %(calendar)s AND session_date = ANY(%(owed)s)
        ), done AS (
            SELECT CASE WHEN EXISTS (SELECT 1 FROM owed)
                        THEN greatest(%(start)s, (SELECT max(answered_at)
                                                  FROM daily_session_reads))
                        ELSE %(start)s END AS since
        )
        SELECT scope.symbol
        FROM unnest(%(symbols)s::text[]) WITH ORDINALITY AS scope(symbol, place)
        LEFT JOIN acquisition_state AS state
          ON state.symbol = scope.symbol AND state.granularity = 'daily'
        WHERE {has_stock_sql("scope.symbol")}
          AND (state.last_attempt_ts IS NULL
               OR state.last_attempt_ts < (SELECT since FROM done)
               OR EXISTS (SELECT 1 FROM data_gaps AS gap JOIN owed
                            ON owed.opened BETWEEN gap.gap_start AND gap.gap_end
                          WHERE gap.symbol = scope.symbol
                            AND gap.granularity = 'daily'
                            AND gap.fetch_status = %(failed)s))
        ORDER BY scope.place
        """,
        {
            "calendar": US_EQUITY_CALENDAR_ID,
            "owed": owed,
            "start": pass_start,
            "symbols": list(symbols),
            "failed": str(FetchStatus.FAILED_RETRYABLE),
        },
    ).fetchall()
    return [row[0] for row in rows]


def mark_answered(conn: psycopg.Connection[Any], days: Sequence[date]) -> None:
    """Record that Polygon answered for ``days`` and every stock has what it got.

    The time is later than every stamp of the walk, as ``stocks_to_do`` relies on. The
    stamps come from the clock of this process, which can be ahead of the server's.
    """
    conn.execute(
        f"""
        INSERT INTO daily_session_reads (session_date, answered_at, bars)
        SELECT answered.day,
               greatest(clock_timestamp(),
                        (SELECT max(last_attempt_ts) + interval '1 microsecond'
                         FROM acquisition_state WHERE granularity = 'daily')),
               ({stock_bars_sql("answered.day")})
        FROM unnest(%s::date[]) AS answered(day)
        ON CONFLICT (session_date) DO UPDATE
        SET answered_at = excluded.answered_at, bars = excluded.bars
        """,
        (list(days),),
    )


__all__ = [
    "SessionToRead",
    "completed_sessions",
    "mark_answered",
    "new_stocks",
    "one_by_one",
    "sessions_to_read",
    "stocks_to_do",
]
