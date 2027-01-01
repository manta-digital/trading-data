"""Which session is loaded next, and for which symbols (slice 180 D6, D7, D10).

Sessions from :data:`ALPACA_LIVE_FIRST_SESSION` on are loaded one at a time as
they become due. The ones before it are the history, which is replaced a database
week at a time. The ledger says which are done.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Collection, Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from typing import Any

import psycopg

from manta_trading.constants import (
    ALPACA_LIVE_FIRST_SESSION,
    ALPACA_MINUTE_FIRST_SESSION,
    ALPACA_TRADES_DELAY,
    MINUTE_OHLCV_CHUNK_INTERVAL,
)
from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    LoaderSymbol,
    read_session_statuses,
)
from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    read_session_windows,
)
from manta_trading.data.universe.eodhd_classification import EodhdType
from manta_trading.market.maintenance.rechunk import window_start


@dataclass(frozen=True, slots=True)
class HistoryWeek:
    """The sessions of one chunk of ``minute_ohlcv`` that are still to be replaced."""

    start: date
    """The Thursday the chunk starts on."""
    windows: tuple[SessionWindow, ...]
    """The sessions to do, newest first."""
    whole: bool
    """No other session lies in the week, so it may be replaced in one piece."""


def week_start(session: date) -> date:
    """The first day of the ``minute_ohlcv`` chunk that ``session`` lies in."""
    midnight = datetime.combine(session, time(0), tzinfo=UTC)
    return window_start(midnight, MINUTE_OHLCV_CHUNK_INTERVAL).date()


def choose_due_sessions(
    windows: Iterable[SessionWindow], listed: Collection[date], now: datetime
) -> list[SessionWindow]:
    """The sessions to load now, newest first.

    A session is due once Alpaca's free plan serves its last trades.
    """
    due = [
        window
        for window in windows
        if window.session >= ALPACA_LIVE_FIRST_SESSION
        and window.extended_close + ALPACA_TRADES_DELAY <= now
        and window.session not in listed
    ]
    return sorted(due, key=lambda window: window.session, reverse=True)


def choose_history_weeks(
    windows: Iterable[SessionWindow], listed: Collection[date]
) -> list[HistoryWeek]:
    """The weeks with history left to replace, newest first.

    ``windows`` must hold every session of each week it touches, those outside the
    history too: they decide whether a week is whole.
    """
    weeks: defaultdict[date, list[SessionWindow]] = defaultdict(list)
    for window in windows:
        weeks[week_start(window.session)].append(window)
    chosen = []
    for start in sorted(weeks, reverse=True):
        left = [
            window
            for window in weeks[start]
            if ALPACA_MINUTE_FIRST_SESSION <= window.session < ALPACA_LIVE_FIRST_SESSION
            and window.session not in listed
        ]
        if left:
            left.sort(key=lambda window: window.session, reverse=True)
            whole = len(left) == len(weeks[start])
            chosen.append(HistoryWeek(start, tuple(left), whole))
    return chosen


def read_due_sessions(
    conn: psycopg.Connection[Any], now: datetime
) -> list[SessionWindow]:
    """The sessions to load at ``now``, newest first."""
    first, last = ALPACA_LIVE_FIRST_SESSION, now.astimezone(UTC).date()
    windows = read_session_windows(conn, first, last)
    return choose_due_sessions(windows, read_session_statuses(conn, first, last), now)


def read_history_weeks(conn: psycopg.Connection[Any]) -> list[HistoryWeek]:
    """The weeks with history left to replace, newest first."""
    first = week_start(ALPACA_MINUTE_FIRST_SESSION)
    newest = ALPACA_LIVE_FIRST_SESSION - timedelta(days=1)
    last = week_start(newest) + MINUTE_OHLCV_CHUNK_INTERVAL - timedelta(days=1)
    windows = read_session_windows(conn, first, last)
    return choose_history_weeks(windows, read_session_statuses(conn, first, last))


# DISTINCT ON: a ticker may stand for several instruments, but the stored minutes
# have one row per ticker and minute. The listed one has it, else the newest.
_LIVE_SCOPE = """
SELECT DISTINCT ON (symbol) instrument_id, symbol
FROM instruments
WHERE NOT delisted_at_eodhd AND eodhd_type <> %(index_type)s
ORDER BY symbol, instrument_id DESC
"""

_HELD_UNTIL = (
    "CASE WHEN instruments.delisted_at_eodhd THEN instruments.delisted_date END"
)

_HISTORY_SCOPE = f"""
SELECT DISTINCT ON (instruments.symbol) instruments.instrument_id, instruments.symbol
     , {_HELD_UNTIL}
FROM instruments
JOIN daily_ohlcv AS daily ON daily.symbol = instruments.symbol
WHERE daily.time = %(daily_time)s AND instruments.eodhd_type <> %(index_type)s
ORDER BY instruments.symbol
       , instruments.delisted_at_eodhd
       , instruments.instrument_id DESC
"""


def read_scope(conn: psycopg.Connection[Any], session: date) -> list[LoaderSymbol]:
    """The symbols to pull for a session, one instrument per ticker.

    A due session takes every active symbol: its daily bars may not be in yet, and
    ``data_status`` expects a minute row of exactly these. The history takes the
    symbols with a daily bar, active or delisted, because the bar decides whether
    the new minutes are taken. Indexes have no trades.
    """
    query = _LIVE_SCOPE if session >= ALPACA_LIVE_FIRST_SESSION else _HISTORY_SCOPE
    params = {
        "index_type": EodhdType.INDEX,
        "daily_time": datetime.combine(session, time(0), tzinfo=UTC),
    }
    return [LoaderSymbol(*row) for row in conn.execute(query, params)]


def read_instrument(conn: psycopg.Connection[Any], ticker: str) -> LoaderSymbol | None:
    """The instrument that :func:`read_scope` would choose for ``ticker``.

    A delisted one counts for every session: it may have been listed then. ``None``
    for an unknown ticker and for an index.
    """
    row = conn.execute(
        f"SELECT instrument_id, symbol, {_HELD_UNTIL} FROM instruments"
        " WHERE symbol = %s AND eodhd_type <> %s"
        " ORDER BY delisted_at_eodhd, instrument_id DESC LIMIT 1",
        (ticker, EodhdType.INDEX),
    ).fetchone()
    return None if row is None else LoaderSymbol(*row)


__all__ = [
    "HistoryWeek",
    "choose_due_sessions",
    "choose_history_weeks",
    "read_due_sessions",
    "read_history_weeks",
    "read_instrument",
    "read_scope",
    "week_start",
]
