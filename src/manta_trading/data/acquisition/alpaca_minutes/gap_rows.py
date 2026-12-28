"""Gap rows and ``acquisition_state`` of a published session (slice 180 D6).

``update_data_gaps`` cannot do this: it spares terminal rows and rows that reach
beyond its window. Here every minute row that touches a published span is cut back
to the parts outside it, whatever its status. Everything runs in the publishing
transaction, with statements over all symbols at once.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections.abc import Collection, Iterable, Sequence
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from typing import Any

import psycopg

from manta_trading.constants import HEALTH_MINUTE_SESSION_CALENDAR, CycleGranularity
from manta_trading.data.acquisition.state import LastAttemptOutcome
from manta_trading.data.historical_minute.provider import MinuteProviderName
from manta_trading.data.quality.fetch_status import FetchStatus
from manta_trading.data.quality.minute_volume import SessionWindow

type Span = tuple[datetime, datetime]
"""Start and end, the end excluded."""


@dataclass(frozen=True, slots=True)
class GapRow:
    """A row of ``data_gaps``, without its granularity."""

    symbol: str
    start: datetime
    end: datetime
    """The close of the last missing session; still part of the gap."""
    fetch_status: str
    last_attempt_ts: datetime | None
    attempt_count: int


def cut_row(
    row: GapRow, spans: Sequence[Span], sessions: Sequence[Span]
) -> list[GapRow]:
    """The parts of ``row`` outside ``spans``, oldest first.

    ``sessions`` are the open and close of every session the row reaches, oldest
    first. A part is narrowed to the sessions it holds, so that it starts at an open
    and ends at a close as every seeded row does, and is dropped if it holds none.
    """
    opens = [opened for opened, _ in sessions]
    closes = [closed for _, closed in sessions]
    parts: list[GapRow] = []

    def keep(start: datetime, end: datetime) -> None:
        first = bisect_left(closes, start)
        last = bisect_right(opens, end) - 1
        if first <= last:
            parts.append(
                replace(row, start=max(start, opens[first]), end=min(end, closes[last]))
            )

    start = row.start
    for span_start, span_end in sorted(spans):
        if span_end <= start:
            continue
        if span_start > row.end:
            break
        if start < span_start:
            keep(start, span_start)
        start = span_end
    if start <= row.end:
        keep(start, row.end)
    return parts


_TAKE_TOUCHING = """
DELETE FROM data_gaps AS gap
WHERE gap.granularity = %(granularity)s
  AND gap.symbol = ANY(%(symbols)s)
  AND EXISTS (
      SELECT 1
      FROM unnest(%(starts)s::timestamptz[], %(ends)s::timestamptz[])
           AS span (span_start, span_end)
      WHERE gap.gap_start < span.span_end AND gap.gap_end >= span.span_start
  )
RETURNING gap.symbol
        , gap.gap_start
        , gap.gap_end
        , gap.fetch_status
        , gap.last_attempt_ts
        , gap.attempt_count
"""

# Rows of one symbol may overlap, and then two can be cut to the same part. One
# row is enough to say that the part is missing.
_INSERT = """
INSERT INTO data_gaps (symbol, granularity, gap_start, gap_end, fetch_status,
                       last_attempt_ts, attempt_count)
SELECT part.symbol, %s, part.gap_start, part.gap_end, part.fetch_status,
       part.last_attempt_ts, part.attempt_count
FROM unnest(%s::text[], %s::timestamptz[], %s::timestamptz[], %s::text[],
            %s::timestamptz[], %s::int[])
     AS part (symbol, gap_start, gap_end, fetch_status, last_attempt_ts,
              attempt_count)
ON CONFLICT DO NOTHING
"""

_HOLES = """
INSERT INTO data_gaps (symbol, granularity, gap_start, gap_end, fetch_status,
                       last_attempt_ts, attempt_count)
SELECT hole.symbol, %(granularity)s, %(open)s, %(close)s, %(status)s, now(), 1
FROM unnest(%(symbols)s::text[]) AS hole (symbol)
"""


def rewrite_gap_rows(
    conn: psycopg.Connection[Any],
    windows: Sequence[SessionWindow],
    symbols: Collection[str],
    without_bars: Collection[str] = (),
) -> None:
    """Cut the minute gap rows of ``symbols`` around the sessions of ``windows``.

    ``without_bars`` are those of ``symbols`` that got no bars. Each gets one
    ``PROVIDER_HOLE`` row per session: the provider has answered, and no gap of
    the session stays open.
    """
    spans = [(window.start, window.end) for window in windows]
    rows = [
        GapRow(*row)
        for row in conn.execute(
            _TAKE_TOUCHING,
            {
                "granularity": CycleGranularity.MINUTE,
                "symbols": list(symbols),
                "starts": [start for start, _ in spans],
                "ends": [end for _, end in spans],
            },
        )
    ]
    if rows:
        sessions = _read_sessions(conn, rows)
        _insert(conn, [part for row in rows for part in cut_row(row, spans, sessions)])
    for window in windows:
        conn.execute(
            _HOLES,
            {
                "granularity": CycleGranularity.MINUTE,
                "open": window.open,
                "close": window.close,
                "status": FetchStatus.PROVIDER_HOLE,
                "symbols": list(without_bars),
            },
        )


def _read_sessions(conn: psycopg.Connection[Any], rows: Iterable[GapRow]) -> list[Span]:
    """Open and close of every session that any of the rows can reach."""
    bounds = [(row.start, row.end) for row in rows]
    margin = timedelta(days=1)
    return conn.execute(
        """
        SELECT session_open_utc, session_close_utc
        FROM trading_sessions
        WHERE calendar_id = %s AND session_open_utc BETWEEN %s AND %s
        ORDER BY session_open_utc
        """,
        (
            HEALTH_MINUTE_SESSION_CALENDAR,
            min(start for start, _ in bounds) - margin,
            max(end for _, end in bounds) + margin,
        ),
    ).fetchall()


def _insert(conn: psycopg.Connection[Any], rows: Sequence[GapRow]) -> None:
    conn.execute(
        _INSERT,
        (
            CycleGranularity.MINUTE,
            [row.symbol for row in rows],
            [row.start for row in rows],
            [row.end for row in rows],
            [row.fetch_status for row in rows],
            [row.last_attempt_ts for row in rows],
            [row.attempt_count for row in rows],
        ),
    )


def replace_minute_states(
    conn: psycopg.Connection[Any],
    with_bars: Collection[str],
    without_bars: Collection[str],
) -> None:
    """Leave each symbol one minute row in ``acquisition_state``, from Alpaca.

    One row, because readers join on symbol and granularity alone.
    """
    symbols = [*with_bars, *without_bars]
    outcomes = [LastAttemptOutcome.SUCCESS.value] * len(with_bars)
    outcomes += [LastAttemptOutcome.EMPTY.value] * len(without_bars)
    conn.execute(
        "DELETE FROM acquisition_state WHERE granularity = %s AND symbol = ANY(%s)",
        (CycleGranularity.MINUTE, symbols),
    )
    conn.execute(
        """
        INSERT INTO acquisition_state
            (symbol, granularity, provider, last_attempt_ts, last_attempt_outcome)
        SELECT state.symbol, %s, %s, now(), state.outcome
        FROM unnest(%s::text[], %s::text[]) AS state (symbol, outcome)
        """,
        (CycleGranularity.MINUTE, MinuteProviderName.ALPACA, symbols, outcomes),
    )


__all__ = [
    "GapRow",
    "Span",
    "cut_row",
    "replace_minute_states",
    "rewrite_gap_rows",
]
