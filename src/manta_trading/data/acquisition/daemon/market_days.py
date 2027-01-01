"""Stock bars by whole sessions (slice 195 D2).

One request to Polygon answers a session for every stock. The sessions a pass has to
read are read first, then each stock is written in one transaction: its bars of all
these sessions, its gap rows and its state row. A session counts as answered once the
walk over the stocks has ended.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta
from fractions import Fraction
from typing import TYPE_CHECKING, Any, Final

import psycopg

from manta_trading.api.polygon import DailyBar, MarketDays, PolygonError
from manta_trading.constants import DAEMON_LOCK_TIMEOUT, CycleGranularity
from manta_trading.data.acquisition.daemon.daily_bars import (
    former_holder_end,
    insert_daily_bars,
    update_delisted_date_if_needed,
    update_first_data_date,
)
from manta_trading.data.acquisition.daemon.session_work import (
    SessionToRead,
    mark_answered,
    new_stocks,
    sessions_to_read,
    stocks_to_do,
)
from manta_trading.data.acquisition.outcomes import outcome_to_fetch_status
from manta_trading.data.acquisition.state import LastAttemptOutcome
from manta_trading.data.adjustment.split_store import read_splits, volume_factor
from manta_trading.data.gaps import update_data_gaps
from manta_trading.data.gaps.daily_gap_reconcile import release_sessions
from manta_trading.data.gaps.daily_provider import daily_provider
from manta_trading.data.locking import advisory_lock
from manta_trading.data.quality.fetch_status import FetchStatus
from manta_trading.logging import get_logger

if TYPE_CHECKING:
    from psycopg_pool import ConnectionPool

_logger = get_logger(__name__)

_DAILY: Final = str(CycleGranularity.DAILY)


class SessionsFailedError(RuntimeError):
    """Polygon gave no usable answer for a session it should have."""


@dataclass(frozen=True)
class SessionsRead:
    """What Polygon said about the sessions of one walk."""

    answers: Mapping[date, Mapping[str, DailyBar]]
    failed: Sequence[date] = ()
    """Owed sessions without an answer: each stock gets a gap to retry."""
    failed_again: Sequence[date] = ()
    """Sessions answered before whose repeated read failed. What was stored for them
    then still holds."""

    def after(self, day: date) -> SessionsRead:
        """Only the sessions after ``day``."""
        return SessionsRead(
            {one: bars for one, bars in self.answers.items() if one > day},
            [one for one in self.failed if one > day],
            [one for one in self.failed_again if one > day],
        )


@dataclass
class WalkReport:
    """What one walk did."""

    outcomes: dict[str, LastAttemptOutcome] = field(default_factory=dict)
    """By stock, how its newest session ended."""
    not_stored: list[str] = field(default_factory=list)
    """Stocks whose transaction failed; they are still to do."""
    new_stocks: int = 0
    """Left out: their history is read one by one first."""
    unpublished: date | None = None
    """The newest session, if Polygon does not have it yet. Nothing was written."""
    had_work: bool = True
    completed: bool = False
    """The walk went through every stock."""
    failed: list[date] = field(default_factory=list)
    """Sessions without a usable answer."""

    def raise_if_failed(self) -> None:
        if self.failed:
            days = ", ".join(str(day) for day in sorted(self.failed))
            raise SessionsFailedError(f"no usable answer from Polygon for {days}")


def walk_owed_sessions(
    pool: ConnectionPool,
    polygon: MarketDays,
    symbols: Sequence[str],
    *,
    pass_start: datetime,
    now: datetime,
    covers_all: bool,
    should_continue: Callable[[], bool] = lambda: True,
) -> WalkReport:
    """Read the sessions this pass has to and store them for the stocks still to do.

    ``covers_all`` says that ``symbols`` are all active stocks, so that the sessions
    count as answered afterwards. The caller raises for the failed sessions of the
    report, once its own work is done.
    """
    with pool.connection() as conn:
        sessions = sessions_to_read(conn, now)
        new = set(new_stocks(conn, symbols))
        known = [symbol for symbol in symbols if symbol not in new]
        stocks = stocks_to_do(conn, known, sessions, pass_start)
    owed = any(session.owed for session in sessions)
    if not sessions or not (stocks or (owed and covers_all)):
        return WalkReport(new_stocks=len(new), had_work=False, completed=True)
    report = store_sessions(
        pool,
        polygon,
        sessions,
        stocks,
        covers_all=covers_all,
        should_continue=should_continue,
    )
    report.new_stocks = len(new)
    return report


def store_sessions(
    pool: ConnectionPool,
    polygon: MarketDays,
    sessions: Sequence[SessionToRead],
    stocks: Sequence[str],
    *,
    covers_all: bool,
    should_continue: Callable[[], bool] = lambda: True,
) -> WalkReport:
    """Read ``sessions``, newest first, then store them for each of ``stocks``."""
    report = WalkReport()
    read = asyncio.run(_read_sessions(polygon, sessions, should_continue))
    if read is None:
        return report
    if not (read.answers or read.failed or read.failed_again):
        report.unpublished = sessions[0].day
        return report
    if not (read.answers or read.failed):
        # Only sessions that were answered before, and Polygon is down: there is
        # nothing to store, and what is stored stays.
        report.failed = list(read.failed_again)
        report.completed = True
        return report
    return store_answers(
        pool, read, stocks, covers_all=covers_all, should_continue=should_continue
    )


def store_answers(
    pool: ConnectionPool,
    read: SessionsRead,
    stocks: Sequence[str],
    *,
    covers_all: bool,
    should_continue: Callable[[], bool] = lambda: True,
) -> WalkReport:
    """Store what Polygon said for each of ``stocks``. With ``covers_all`` the
    answered sessions count as answered once every stock has them."""
    report = WalkReport(failed=[*read.failed, *read.failed_again])
    for symbol in stocks:
        if not should_continue():
            return report
        outcome = _try_to_store(pool, symbol, read)
        if outcome is None:
            report.not_stored.append(symbol)
        report.outcomes[symbol] = outcome or LastAttemptOutcome.TRANSIENT_FAILURE
    report.completed = True
    if covers_all and not report.not_stored:
        with pool.connection() as conn:
            mark_answered(conn, list(read.answers))
    return report


async def _read_sessions(
    polygon: MarketDays,
    sessions: Sequence[SessionToRead],
    should_continue: Callable[[], bool],
) -> SessionsRead | None:
    """Every session's answer; nothing at all if the newest is not published yet.

    ``None`` when asked to stop in between.
    """
    answers: dict[date, Mapping[str, DailyBar]] = {}
    failed: dict[bool, list[date]] = {True: [], False: []}
    for session in sessions:
        if not should_continue():
            return None
        try:
            bars = await polygon.read(session.day, session.closed_at)
        except PolygonError as exc:
            _logger.error("the bars of %s could not be read: %s", session.day, exc)
            failed[session.owed].append(session.day)
            continue
        if bars is not None:
            answers[session.day] = bars
        elif session is sessions[0]:
            break
    return SessionsRead(answers, failed[True], failed[False])


def _try_to_store(
    pool: ConnectionPool, symbol: str, read: SessionsRead
) -> LastAttemptOutcome | None:
    """``None`` when nothing was stored; the other stocks go on."""
    try:
        with pool.connection() as conn:
            return store_stock(conn, symbol, read)
    except psycopg.errors.LockNotAvailable:
        _logger.warning("%s is locked by another writer; left for later", symbol)
    except Exception:
        # One stock's error must not cost the others their bars. The sessions stay
        # owed, so the health row shows it and the next firing tries again.
        _logger.exception("the bars of %s could not be stored", symbol)
    return None


def store_stock(
    conn: psycopg.Connection[Any], symbol: str, read: SessionsRead
) -> LastAttemptOutcome:
    """Store what ``read`` has for one stock, in one transaction under its lock.

    Returns how its newest answered session ended, which its state row also says; a
    failure only if none was answered.
    """
    if not (read.answers or read.failed):
        raise ValueError("no session was read")
    held_until = former_holder_end(conn, symbol)
    if held_until is not None:
        # Polygon files a day under the tickers of that day.
        read = read.after(held_until)
    newest = max(read.answers, default=max(read.failed, default=None))
    if newest is None:
        return LastAttemptOutcome.EMPTY
    with (
        conn.transaction(),
        advisory_lock(conn, symbol, _DAILY, timeout=DAEMON_LOCK_TIMEOUT),
    ):
        provider = daily_provider(conn, symbol)
        bars = _bars_in_todays_shares(conn, symbol, read.answers)
        stored: set[date] = set()
        if bars:
            stored = insert_daily_bars(conn, symbol, bars)
            update_first_data_date(conn, symbol, bars)
        if not (read.failed or read.failed_again):
            # It ends at its last stored bar, which now includes these. After a
            # failure the last one may be missing.
            update_delisted_date_if_needed(conn, symbol, [])
        release_sessions(conn, symbol, [*read.answers, *read.failed])

        def record(day: date, outcome: LastAttemptOutcome) -> None:
            # A session whose bar is stored gets no row, whatever the status.
            unfilled = outcome_to_fetch_status(outcome) or FetchStatus.PROVIDER_HOLE
            start = datetime.combine(day, time(), UTC)
            update_data_gaps(
                conn,
                symbol,
                _DAILY,
                start,
                start + timedelta(days=1, microseconds=-1),
                unfilled,
                outcome=outcome,
                provider=provider,
                counts_attempt=False,
            )

        # The newest answered session comes last: it is what the state row says.
        for day in sorted(read.failed):
            record(day, LastAttemptOutcome.TRANSIENT_FAILURE)
        for day in sorted(read.answers):
            if day != newest and day not in stored:
                record(day, LastAttemptOutcome.EMPTY)
        if newest not in read.answers:
            return LastAttemptOutcome.TRANSIENT_FAILURE
        outcome = (
            LastAttemptOutcome.SUCCESS if newest in stored else LastAttemptOutcome.EMPTY
        )
        record(newest, outcome)
        return outcome


def _bars_in_todays_shares(
    conn: psycopg.Connection[Any],
    symbol: str,
    answers: Mapping[date, Mapping[str, DailyBar]],
) -> list[dict[str, Any]]:
    """The stock's bars as ``insert_daily_bars`` takes them, the volume in whole
    shares of today (D3)."""
    splits = read_splits(conn, symbol).values()
    return [
        {
            "date": day.isoformat(),
            "open": bar.open,
            "high": bar.high,
            "low": bar.low,
            "close": bar.close,
            "volume": round(Fraction(bar.volume) * volume_factor(splits, day)),
        }
        for day, by_symbol in answers.items()
        if (bar := by_symbol.get(symbol)) is not None
    ]


__all__ = [
    "SessionsFailedError",
    "SessionsRead",
    "WalkReport",
    "store_answers",
    "store_sessions",
    "store_stock",
    "walk_owed_sessions",
]
