"""Record the sessions after the restored history as gaps (slice 179, D5).

The restore ends with one session; every later one is missing. The rows are
written through the acquisition code's own functions, under its locks, and say
``UNKNOWN``: nobody has asked a provider for them. Slice 180 loads them.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

import psycopg
from minute_restore import CUTOFF
from minute_restore_map import MinuteRestoreRefused
from psycopg import sql
from psycopg.rows import class_row

from manta_trading.constants import (
    DAEMON_LOCK_TIMEOUT,
    LATE_BAR_GRACE_PERIOD,
    MINUTE_OHLCV_TABLE,
    CycleGranularity,
)
from manta_trading.data.acquisition.state import LastAttemptOutcome
from manta_trading.data.gaps.minute_coverage import compute_missing_minute_sessions
from manta_trading.data.gaps.update_data_gaps import update_data_gaps
from manta_trading.data.locking import advisory_lock
from manta_trading.data.quality.fetch_status import FetchStatus
from manta_trading.data.universe.eodhd_classification import EodhdType
from manta_trading.market.schema.nyse_calendar_history import US_EQUITY_CALENDAR_IDS
from manta_trading.providers.types import ProviderType

_MINUTE = str(CycleGranularity.MINUTE)
_PROVIDER = str(ProviderType.EODHD)
#: Statuses that still ask for a fetch. A row of one is replaced only when it
#: lies inside the window, so one that crosses the cutoff keeps its sessions.
_OPEN_STATUSES = [str(FetchStatus.UNKNOWN), str(FetchStatus.FAILED_RETRYABLE)]
_PROGRESS_EVERY = 1_000
_NAMES_SHOWN = 10


@dataclass(frozen=True)
class Candidate:
    """A symbol the later sessions are recorded for, and its state as found."""

    symbol: str
    outcome: str
    last_attempt_ts: datetime | None


@dataclass(frozen=True)
class GapReport:
    symbols: int
    rows: int
    through: datetime
    """The close of the last completed session."""


def record_later_sessions(
    conn: psycopg.Connection[Any], *, now: datetime, say: Callable[[str], None]
) -> GapReport:
    """Write an ``UNKNOWN`` row over every session after the cutoff that has
    completed, for every symbol still acquired, and check that all are covered.

    ``conn`` returns tuples and is not inside a transaction. A second call
    writes the same rows again.
    """
    _require_nothing_later(conn)
    through = last_completed_close(conn, now)
    candidates = _candidates(conn)
    rows = 0
    for done, candidate in enumerate(candidates, start=1):
        rows += _record(conn, candidate, through)
        if done % _PROGRESS_EVERY == 0:
            say(f"{done:,} of {len(candidates):,} symbols, {rows:,} gap rows")
    require_covered(conn, [c.symbol for c in candidates], through)
    return GapReport(len(candidates), rows, through)


def _require_nothing_later(conn: psycopg.Connection[Any]) -> None:
    query = sql.SQL("SELECT min(time) FROM {} WHERE time >= %s").format(
        sql.Identifier(MINUTE_OHLCV_TABLE)
    )
    row = conn.execute(query, (CUTOFF,)).fetchone()
    if row is not None and row[0] is not None:
        raise MinuteRestoreRefused(
            f"a minute bar is stored at {row[0]}, after the restored history; "
            "the sessions after it cannot all be recorded as missing"
        )


def last_completed_close(conn: psycopg.Connection[Any], now: datetime) -> datetime:
    """The close of the newest session that is over, late bars included."""
    row = conn.execute(
        "SELECT max(session_close_utc) FROM trading_sessions"
        " WHERE calendar_id = ANY(%s) AND session_close_utc <= %s",
        (list(US_EQUITY_CALENDAR_IDS), now - LATE_BAR_GRACE_PERIOD),
    ).fetchone()
    if row is None or row[0] is None:
        raise MinuteRestoreRefused(f"no session was completed by {now}")
    close: datetime = row[0]
    return close


def _candidates(conn: psycopg.Connection[Any]) -> list[Candidate]:
    with conn.cursor(row_factory=class_row(Candidate)) as cur:
        return cur.execute(
            "SELECT i.symbol, a.last_attempt_outcome AS outcome, a.last_attempt_ts"
            " FROM instruments i JOIN acquisition_state a ON a.symbol = i.symbol"
            " WHERE a.granularity = %s AND a.provider = %s"
            " AND a.last_attempt_outcome IS NOT NULL"
            " AND i.eodhd_type <> %s AND i.delisted_date IS NULL"
            " ORDER BY i.symbol",
            (_MINUTE, _PROVIDER, str(EodhdType.INDEX)),
        ).fetchall()


def _record(
    conn: psycopg.Connection[Any], candidate: Candidate, through: datetime
) -> int:
    """One symbol's rows, in one transaction under the daemons' lock.

    The writer stamps ``last_attempt_ts`` with now. It is put back, because no
    fetch was made; the outcome is passed through unchanged.
    """
    symbol = candidate.symbol
    with conn.transaction():
        with advisory_lock(conn, symbol, _MINUTE, timeout=DAEMON_LOCK_TIMEOUT):
            start = _window_start(conn, symbol)
            # No bar is stored after the cutoff, so the coverage index is empty.
            ranges = compute_missing_minute_sessions(conn, symbol, {}, start, through)
            if not ranges:
                return 0
            update_data_gaps(
                conn,
                symbol,
                _MINUTE,
                start,
                through,
                FetchStatus.UNKNOWN,
                outcome=LastAttemptOutcome(candidate.outcome),
                precomputed_ranges=ranges,
                provider=_PROVIDER,
            )
            conn.execute(
                "UPDATE acquisition_state SET last_attempt_ts = %s"
                " WHERE symbol = %s AND granularity = %s AND provider = %s",
                (candidate.last_attempt_ts, symbol, _MINUTE, _PROVIDER),
            )
    return len(ranges)


def _window_start(conn: psycopg.Connection[Any], symbol: str) -> datetime:
    """The cutoff, or the end of an open row that crosses it."""
    row = conn.execute(
        "SELECT max(gap_end) FROM data_gaps WHERE symbol = %s AND granularity = %s"
        " AND fetch_status = ANY(%s) AND gap_start < %s AND gap_end > %s",
        (symbol, _MINUTE, _OPEN_STATUSES, CUTOFF, CUTOFF),
    ).fetchone()
    return CUTOFF if row is None or row[0] is None else row[0]


def require_covered(
    conn: psycopg.Connection[Any], symbols: list[str], through: datetime
) -> None:
    """Refuse unless each symbol has a gap row, of any status, over every
    session from the cutoff to ``through`` in its lifecycle.

    The lifecycle rule is ``clamp_to_lifecycle``'s, written again as a query so
    that the check does not share the code it checks.
    """
    rows = conn.execute(
        "SELECT i.symbol, count(*) FROM instruments i"
        " JOIN trading_sessions s ON s.calendar_id = i.trading_calendar_id"
        " WHERE i.symbol = ANY(%s)"
        " AND s.session_open_utc >= %s AND s.session_close_utc <= %s"
        " AND s.session_open_utc >="
        "  coalesce(i.first_listing_date, i.first_data_date)::timestamp"
        "   AT TIME ZONE 'UTC'"
        " AND NOT EXISTS (SELECT 1 FROM data_gaps g"
        "  WHERE g.symbol = i.symbol AND g.granularity = %s"
        "  AND g.gap_start <= s.session_open_utc"
        "  AND g.gap_end >= s.session_close_utc)"
        " GROUP BY i.symbol ORDER BY i.symbol",
        (symbols, CUTOFF, through, _MINUTE),
    ).fetchall()
    if rows:
        shown = ", ".join(symbol for symbol, _ in rows[:_NAMES_SHOWN])
        raise MinuteRestoreRefused(
            f"{sum(n for _, n in rows):,} session(s) of {len(rows):,} symbol(s) "
            f"are under no gap row: {shown}"
        )
