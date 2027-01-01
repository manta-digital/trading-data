"""The rows of ``mt data health`` about the sources of daily data (slice 195).

``stock bars``: did the daily pass get the last session from Polygon, and whole? A
session Polygon refuses keeps the row failing until it is read; the pass asks again
every night.

``indexes``: does every index of ``sources.yaml`` have the session before last? One
session late is usual, because some sources publish the next day. A session counts once
the daily pass has had time to read it.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

import psycopg

from manta_trading.api.polygon import HISTORY
from manta_trading.cli.commands.health import HealthCheck
from manta_trading.constants import (
    INDEX_PASS_ALLOWANCE,
    POLYGON_PUBLISH_DELAY,
    STOCK_BARS_MIN_SHARE,
    US_EQUITY_CALENDAR_ID,
)
from manta_trading.data.acquisition.index_bars.sources import (
    IndexSources,
    index_sources,
)
from manta_trading.data.acquisition.index_bars.store import last_bars
from manta_trading.data.quality.fetch_status import FetchStatus
from manta_trading.data.universe.eodhd_classification import EodhdType

STOCK_BARS_CHECK = "stock bars"
INDEXES_CHECK = "indexes"


@dataclass(frozen=True, slots=True)
class AnsweredSession:
    day: date
    bars: int | None
    """Stock bars stored when it was answered; ``None`` if nobody counted."""


def check_stock_bars(
    answered: Sequence[AnsweredSession], overdue: Sequence[date], absent: int
) -> HealthCheck:
    """``answered``: the newest sessions, newest first. ``overdue``: sessions that are
    still owed although Polygon has had time to publish them. ``absent``: active stocks
    without a bar in the newest session."""
    problems: list[str] = []
    if overdue:
        more = f" and {len(overdue) - 1} more" if len(overdue) > 1 else ""
        problems.append(
            f"no answer from Polygon for {max(overdue)}{more};"
            " see the journal of mt-daily-pass.service"
        )
    if not answered:
        return HealthCheck(
            STOCK_BARS_CHECK, False, "; ".join([*problems, "no session is answered"])
        )
    newest = answered[0]
    text = f"{newest.day}: {_count(newest.bars)} bars, {absent:,} active stocks without"
    if len(answered) > 1 and newest.bars is not None and answered[1].bars:
        before = answered[1]
        share = Decimal(newest.bars) / answered[1].bars
        text += f", {share:.1%} of {before.day}"
        if share < STOCK_BARS_MIN_SHARE:
            problems.append(f"under {STOCK_BARS_MIN_SHARE:.0%} of the day before")
    return HealthCheck(STOCK_BARS_CHECK, not problems, "; ".join([text, *problems]))


def _count(bars: int | None) -> str:
    return "uncounted" if bars is None else f"{bars:,}"


_OVERDUE = """
SELECT session.session_date
FROM trading_sessions AS session
LEFT JOIN daily_session_reads AS read USING (session_date)
WHERE session.calendar_id = %s
  AND session.session_close_utc < %s
  AND session.session_date >= %s
  AND read.session_date IS NULL
"""

_ABSENT = """
SELECT count(DISTINCT stock.symbol)
FROM trading_sessions AS session
JOIN data_gaps AS gap
  ON session.session_open_utc BETWEEN gap.gap_start AND gap.gap_end
JOIN instruments AS stock ON stock.symbol = gap.symbol
WHERE session.calendar_id = %s
  AND session.session_date = %s
  AND gap.granularity = 'daily'
  AND gap.fetch_status = %s
  AND stock.eodhd_type <> %s
  AND NOT stock.delisted_at_eodhd
  AND stock.delisted_date IS NULL
"""


def gather_stock_bars(conn: psycopg.Connection[Any], *, now: datetime) -> HealthCheck:
    """Read what the daily pass recorded and judge it."""
    rows = conn.execute(
        "SELECT session_date, bars FROM daily_session_reads"
        " ORDER BY session_date DESC LIMIT 2"
    ).fetchall()
    answered = [AnsweredSession(*row) for row in rows]
    at = now.astimezone(UTC)
    overdue = conn.execute(
        _OVERDUE,
        (US_EQUITY_CALENDAR_ID, at - POLYGON_PUBLISH_DELAY, at.date() - HISTORY),
    ).fetchall()
    absent = 0
    if answered:
        found = conn.execute(
            _ABSENT,
            (
                US_EQUITY_CALENDAR_ID,
                answered[0].day,
                str(FetchStatus.PROVIDER_HOLE),
                str(EodhdType.INDEX),
            ),
        ).fetchone()
        absent = found[0] if found else 0
    return check_stock_bars(answered, [row[0] for row in overdue], absent)


def check_indexes(
    kept: IndexSources, newest_bars: Mapping[str, date | None], due: date | None
) -> HealthCheck:
    """``due``: the session before last, which every kept index must have by now."""
    if due is None:
        return HealthCheck(INDEXES_CHECK, False, "the calendar has no session to judge")
    late: dict[str, list[str]] = defaultdict(list)
    for symbol, source in kept.items():
        newest = newest_bars.get(symbol)
        if newest is None or newest < due:
            late[str(source.provider)].append(f"{symbol} ({newest or 'no bar'})")
    if not late:
        return HealthCheck(INDEXES_CHECK, True, f"all {len(kept)} have {due}")
    count = sum(map(len, late.values()))
    named = "; ".join(f"{source}: {', '.join(them)}" for source, them in late.items())
    return HealthCheck(
        INDEXES_CHECK,
        False,
        f"{count} of {len(kept)} lack {due}, with their last bar: {named};"
        " see the journal of mt-daily-pass.service",
    )


def gather_indexes(
    conn: psycopg.Connection[Any], *, now: datetime, kept: IndexSources | None = None
) -> HealthCheck:
    """Judge the indexes of ``kept``, by default those of ``sources.yaml``."""
    kept = index_sources() if kept is None else kept
    row = conn.execute(
        "SELECT session_date FROM trading_sessions"
        " WHERE calendar_id = %s AND session_close_utc <= %s"
        " ORDER BY session_date DESC OFFSET 1 LIMIT 1",
        (US_EQUITY_CALENDAR_ID, now - INDEX_PASS_ALLOWANCE),
    ).fetchone()
    return check_indexes(kept, last_bars(conn, list(kept)), row[0] if row else None)


__all__ = [
    "INDEXES_CHECK",
    "STOCK_BARS_CHECK",
    "AnsweredSession",
    "check_indexes",
    "check_stock_bars",
    "gather_indexes",
    "gather_stock_bars",
]
