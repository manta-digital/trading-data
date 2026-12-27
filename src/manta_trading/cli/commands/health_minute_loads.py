"""The ``minute session loads`` row of ``mt data health`` (slice 180, D10).

How far the history's minutes have been rebuilt from Alpaca's trades, and whether
what was published reaches the rollups. Whether the newest session is there is
``minute session mass``'s question.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime
from typing import Any

import psycopg

from manta_trading.cli.commands.health import HealthCheck
from manta_trading.constants import (
    ALPACA_LIVE_FIRST_SESSION,
    HEALTH_MINUTE_HISTORY_QUIET_AFTER,
    HEALTH_MINUTE_LOAD_ROLLUPS_AFTER,
)
from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    PUBLISHED_STATUSES,
    SessionLoadStatus,
)
from manta_trading.data.acquisition.alpaca_minutes.plan import read_history_weeks

MINUTE_LOADS_CHECK = "minute session loads"


@dataclass(frozen=True, slots=True)
class MinuteLoads:
    """What the ledger says about the loads."""

    replaced: int
    kept: int
    left: int
    """History sessions the ledger does not list."""
    first_load: datetime | None
    """When the oldest load of any session was published; ``None`` without one."""
    newest_history: datetime | None
    """When the newest history session was finished."""
    unrefreshed: tuple[tuple[date, datetime], ...]
    """Published sessions whose rollups are not refreshed yet, with the time they
    were published, the longest waiting first."""


_LEDGER = """
SELECT count(*) FILTER (WHERE status = %(replaced)s)
     , count(*) FILTER (WHERE status = %(kept)s)
     , min(published_at)
     , max(published_at) FILTER (WHERE session_date < %(live)s)
FROM minute_session_loads
"""

_UNREFRESHED = """
SELECT session_date, published_at
FROM minute_session_loads
WHERE status = ANY(%s) AND rollups_refreshed_at IS NULL
ORDER BY published_at, session_date
"""


def read_minute_loads(conn: psycopg.Connection[Any]) -> MinuteLoads:
    """Read the ledger, and what is left from the calendar."""
    row = conn.execute(
        _LEDGER,
        {
            "replaced": SessionLoadStatus.REPLACED,
            "kept": SessionLoadStatus.KEPT,
            "live": ALPACA_LIVE_FIRST_SESSION,
        },
    ).fetchone()
    assert row is not None  # an aggregate always has a row
    replaced, kept, first_load, newest_history = row
    left = sum(len(week.windows) for week in read_history_weeks(conn))
    unrefreshed = conn.execute(_UNREFRESHED, (list(PUBLISHED_STATUSES),)).fetchall()
    return MinuteLoads(
        replaced, kept, left, first_load, newest_history, tuple(unrefreshed)
    )


def check_minute_loads(loads: MinuteLoads, *, now: datetime) -> HealthCheck:
    """The row for what :func:`read_minute_loads` found."""
    if loads.first_load is None:
        return HealthCheck(MINUTE_LOADS_CHECK, True, "no session is loaded yet")
    detail = (
        f"history: {loads.replaced:,} sessions replaced, {loads.kept:,} kept,"
        f" {loads.left:,} left"
    )
    problems: list[str] = []
    hours = int(HEALTH_MINUTE_LOAD_ROLLUPS_AFTER.total_seconds() // 3600)
    late = [
        session
        for session, published_at in loads.unrefreshed
        if now - published_at > HEALTH_MINUTE_LOAD_ROLLUPS_AFTER
    ]
    if late:
        problems.append(
            f"the rollups of {len(late):,} published sessions are not refreshed after"
            f" {hours} hours (first {late[0]}); see the job"
            " refresh_loaded_minute_sessions"
        )
    # Before the first history session is finished, the wait counts from the first
    # load of all.
    last = loads.newest_history or loads.first_load
    if loads.left and now - last > HEALTH_MINUTE_HISTORY_QUIET_AFTER:
        problems.append(
            f"none finished since {last.astimezone(UTC):%Y-%m-%d %H:%M} UTC; see the"
            " journal of mt-minute-pass.service"
        )
    return HealthCheck(MINUTE_LOADS_CHECK, not problems, "; ".join([detail, *problems]))


def gather_minute_loads(conn: psycopg.Connection[Any], *, now: datetime) -> HealthCheck:
    """Read and judge on ``gather``'s connection."""
    return check_minute_loads(read_minute_loads(conn), now=now)


__all__ = [
    "MINUTE_LOADS_CHECK",
    "MinuteLoads",
    "check_minute_loads",
    "gather_minute_loads",
    "read_minute_loads",
]
