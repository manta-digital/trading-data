"""Waiting for the first Alpaca loads (slice 180): what is left, and when to give up.

The pass runs on its own. This only reads, so it can be stopped and started again.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any

import psycopg
from cutover_172_eligible_rollups import StepFailed

from manta_trading.constants import ALPACA_LIVE_FIRST_SESSION
from manta_trading.data.acquisition.alpaca_minutes.ledger import PUBLISHED_STATUSES
from manta_trading.data.acquisition.alpaca_minutes.plan import (
    read_due_sessions,
    week_start,
)
from manta_trading.data.acquisition.pass_runs import PassKind, PassRunOutcome
from manta_trading.data.quality.minute_volume import read_session_windows

POLL_INTERVAL = timedelta(minutes=1)
QUIET_LIMIT = timedelta(hours=1)
"""Without a finished batch, session or refresh for this long, the wait ends."""


@dataclass(frozen=True)
class Progress:
    """What the first loads look like at one moment."""

    due: int
    """Sessions from 2026-12-07 on that are due and not loaded."""
    week: int
    """Sessions of the first history week that are not in the ledger."""
    unrefreshed: int
    """Published sessions of both whose rollups are not refreshed."""
    listed: int
    staged: int
    """Symbols whose batch is finished, of the sessions being pulled."""
    refreshed: int
    failed_at: datetime | None = None
    """When the newest recorded pass ended, if it failed."""
    failure: str = ""

    @property
    def done(self) -> bool:
        return not (self.due or self.week or self.unrefreshed)

    @property
    def mark(self) -> tuple[int, int, int]:
        """Changes whenever a batch, a session or a refresh is finished."""
        return self.listed, self.staged, self.refreshed

    def line(self) -> str:
        return (
            f"{self.due} due sessions and {self.week} of the first history week left,"
            f" {self.unrefreshed} waiting for their rollups;"
            f" {self.staged:,} symbols staged"
        )


def first_history_week(conn: psycopg.Connection[Any]) -> list[date]:
    """The sessions of the week the pass replaces first, oldest first."""
    newest = ALPACA_LIVE_FIRST_SESSION - timedelta(days=1)
    windows = read_session_windows(conn, week_start(newest), newest)
    return sorted(window.session for window in windows)


_LEDGER = """
SELECT count(*)
     , count(*) FILTER (WHERE rollups_refreshed_at IS NOT NULL)
     , count(*) FILTER (WHERE session_date = ANY(%(week)s))
     , count(*) FILTER (WHERE rollups_refreshed_at IS NULL
                          AND status = ANY(%(published)s)
                          AND (session_date >= %(live)s
                               OR session_date = ANY(%(week)s)))
FROM minute_session_loads
"""

_NEWEST_PASS = """
SELECT outcome, ended_at, detail
FROM pass_runs
WHERE pass = %s
ORDER BY started_at DESC
LIMIT 1
"""


def read_progress(conn: psycopg.Connection[Any], now: datetime) -> Progress:
    week = first_history_week(conn)
    ledger = conn.execute(
        _LEDGER,
        {
            "week": week,
            "live": ALPACA_LIVE_FIRST_SESSION,
            "published": list(PUBLISHED_STATUSES),
        },
    ).fetchone()
    staged = conn.execute("SELECT count(*) FROM minute_stage_symbols").fetchone()
    assert ledger is not None and staged is not None  # an aggregate has a row
    listed, refreshed, week_listed, unrefreshed = ledger
    outcome, ended_at, detail = conn.execute(
        _NEWEST_PASS, (PassKind.MINUTE,)
    ).fetchone() or (None, None, None)
    failed = outcome == PassRunOutcome.FAILED
    return Progress(
        due=len(read_due_sessions(conn, now)),
        week=len(week) - week_listed,
        unrefreshed=unrefreshed,
        listed=listed,
        staged=staged[0],
        refreshed=refreshed,
        failed_at=ended_at if failed else None,
        failure=(detail or "") if failed else "",
    )


def wait_for_loads(
    read: Callable[[], Progress],
    pass_started: datetime,
    *,
    say: Callable[[str], None],
    clock: Callable[[], datetime],
    sleep: Callable[[float], None],
) -> Progress:
    """Read once a minute until everything is loaded and refreshed.

    Raises :class:`StepFailed` when the newest pass failed after ``pass_started``,
    or when nothing was finished for :data:`QUIET_LIMIT`. There is no other limit.
    """
    mark: tuple[int, int, int] | None = None
    changed = clock()
    while True:
        progress = read()
        say(progress.line())
        if progress.done:
            return progress
        if progress.failed_at is not None and progress.failed_at > pass_started:
            raise StepFailed(
                f"the minute pass failed at {progress.failed_at:%Y-%m-%d %H:%M %Z}:"
                f" {progress.failure}; see the journal of mt-minute-pass.service"
            )
        if progress.mark != mark:
            mark, changed = progress.mark, clock()
        elif clock() - changed >= QUIET_LIMIT:
            raise StepFailed(
                "no batch was finished for an hour; see the journal of"
                f" mt-minute-pass.service ({progress.line()})"
            )
        sleep(POLL_INTERVAL.total_seconds())
