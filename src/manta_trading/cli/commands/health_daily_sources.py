"""The rows of ``mt data health`` about the sources of daily data (slice 195).

``stock bars``: did the daily pass get the last session from Polygon, and whole? A
session Polygon refuses keeps the row failing until it is read; the pass asks again
every night.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

import psycopg

from manta_trading.api.polygon import HISTORY
from manta_trading.cli.commands.health import HealthCheck
from manta_trading.constants import (
    POLYGON_PUBLISH_DELAY,
    STOCK_BARS_MIN_SHARE,
    US_EQUITY_CALENDAR_ID,
)
from manta_trading.data.quality.fetch_status import FetchStatus
from manta_trading.data.universe.eodhd_classification import EodhdType

STOCK_BARS_CHECK = "stock bars"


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


__all__ = [
    "STOCK_BARS_CHECK",
    "AnsweredSession",
    "check_stock_bars",
    "gather_stock_bars",
]
