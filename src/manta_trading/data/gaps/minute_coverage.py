"""The trading sessions of a symbol that have no minute bars (slice 162).

Diffs a set of covered days against the trading-session calendar, so that gap rows are
written only for sessions that are missing and not for a whole span of history.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import cast

import psycopg

from manta_trading.data.quality.fetch_status import FetchStatus
from manta_trading.data.gaps.compute_missing_ranges import (
    GapRange,
    clamp_to_lifecycle,
    fetch_session_bounds,
    fetch_sessions,
    group_sessions_into_ranges,
)
from manta_trading.logging import get_logger

_logger = get_logger(__name__)


def compute_missing_minute_sessions(
    conn: psycopg.Connection[object],
    symbol: str,
    coverage_index: dict[str, set[date]],
    from_ts: datetime,
    to_ts: datetime,
) -> list[GapRange]:
    """Return GapRanges for trading sessions missing from the coverage index.

    Diffs at day granularity: a session is "covered" if its day appears in
    ``coverage_index[symbol]``, regardless of per-minute bar presence.

    Args:
        conn:           Open psycopg connection.
        symbol:         Instrument ticker.
        coverage_index: The days that have bars, by symbol.
        from_ts:        Window start (UTC, inclusive) — typically history_start.
        to_ts:          Window end (UTC, inclusive) — typically today.

    Returns:
        Ordered list of GapRange objects (earliest first). Empty list if the
        symbol is fully covered or has no lifecycle dates.
    """
    clamped_from, clamped_to = clamp_to_lifecycle(conn, symbol, from_ts, to_ts)
    if clamped_from is None or clamped_to is None:
        return []

    sessions = fetch_sessions(conn, symbol, clamped_from, clamped_to)
    if not sessions:
        return []

    covered_days = coverage_index.get(symbol, set())
    session_closes = fetch_session_bounds(conn, symbol, clamped_from, clamped_to)
    # A session a terminal row already covers has been judged: the provider
    # had nothing for it, so it is not a gap to fill (#22).
    terminal = fetch_terminal_rows(conn, symbol, clamped_from, clamped_to)
    missing = [
        s
        for s in sessions
        if s.date() not in covered_days
        and not _covered_by_terminal_row(s, session_closes.get(s), terminal)
    ]
    if not missing:
        return []

    ranges = group_sessions_into_ranges(symbol, "minute", missing, sessions)
    return _end_ranges_at_session_close(ranges, session_closes)


def fetch_terminal_rows(
    conn: psycopg.Connection[object],
    symbol: str,
    from_ts: datetime,
    to_ts: datetime,
) -> list[tuple[datetime, datetime]]:
    """``(gap_start, gap_end)`` of the symbol's PROVIDER_HOLE / RETRY_EXHAUSTED
    minute rows that intersect ``[from_ts, to_ts]``."""
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT gap_start, gap_end
              FROM data_gaps
             WHERE symbol = %s
               AND granularity = 'minute'
               AND fetch_status IN (%s, %s)
               AND gap_end   >= %s
               AND gap_start <= %s
            """,
            (
                symbol,
                str(FetchStatus.PROVIDER_HOLE),
                str(FetchStatus.RETRY_EXHAUSTED),
                from_ts,
                to_ts,
            ),
        )
        return cast("list[tuple[datetime, datetime]]", cur.fetchall())


def _covered_by_terminal_row(
    session_open: datetime,
    session_close: datetime | None,
    terminal: list[tuple[datetime, datetime]],
) -> bool:
    if session_close is None:
        return False
    return any(
        start <= session_open and end >= session_close for start, end in terminal
    )


def _end_ranges_at_session_close(
    ranges: list[GapRange],
    session_closes: dict[datetime, datetime],
) -> list[GapRange]:
    """Rewrite each range's end from the last missing session's open to its close.

    Slice 921 / initiative 140 gap-function step 6: a minute range spans
    ``[session_open_utc(first missing), session_close_utc(last missing)]``.
    ``group_sessions_into_ranges`` (shared with the daily path, unchanged)
    ends every range at the last missing session's OPEN, so the minute fetch
    asked the provider for a one-minute window and stored one bar per session.

    A session with no close in the mapping (a NULL ``session_close_utc``, or a
    calendar row that disappeared between the two queries) drops its range and
    logs at ERROR. Keeping the open as a fallback would silently reintroduce
    the defect this exists to fix.
    """
    ended: list[GapRange] = []
    for gap_range in ranges:
        close = session_closes.get(gap_range.gap_end_utc)
        if close is None:
            _logger.error(
                "compute_missing_minute_sessions: %s has no session_close_utc "
                "for session %s — dropping range [%s, %s]; the range end must "
                "be the session close (140 step 6), never the open",
                gap_range.symbol,
                gap_range.gap_end_utc,
                gap_range.gap_start_utc,
                gap_range.gap_end_utc,
            )
            continue
        ended.append(
            GapRange(
                symbol=gap_range.symbol,
                granularity=gap_range.granularity,
                gap_start_utc=gap_range.gap_start_utc,
                gap_end_utc=close,
            )
        )
    return ended
