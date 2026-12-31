"""A stand-in for Polygon's days and helpers for the read by session (slice 195 D2)."""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time
from decimal import Decimal
from typing import Any

import psycopg
from psycopg_pool import ConnectionPool

from manta_trading.api.polygon import DailyBar, MarketDays, PolygonError
from manta_trading.data.acquisition.daemon.cadence import daily_pass_boundary
from manta_trading.data.acquisition.daemon.market_days import (
    WalkReport,
    walk_owed_sessions,
)
from manta_trading.data.acquisition.daemon.session_work import mark_answered

WEEK = [date(2026, 12, day) for day in (14, 15, 16, 17, 18)]
"""Monday to Friday, the last five sessions at :data:`NIGHT`."""
NIGHT = datetime(2026, 12, 19, 0, 35, tzinfo=UTC)


def bar(volume: int | str = 100, close: int | str = 10) -> DailyBar:
    price = Decimal(close)
    return DailyBar(price, price, price, price, Decimal(volume))


@dataclass
class FakeDays:
    """Answers with a bar of each of ``symbols``, unless ``bars`` has the session."""

    symbols: Collection[str] = ()
    bars: Mapping[date, Mapping[str, DailyBar]] = field(default_factory=dict)
    refused: Collection[date] = ()
    unpublished: Collection[date] = ()
    asked: list[date] = field(default_factory=list)

    async def read(
        self, session: date, closed_at: datetime
    ) -> dict[str, DailyBar] | None:
        assert closed_at.date() == session
        self.asked.append(session)
        if session in self.refused:
            raise PolygonError(f"Polygon answered 403 for {session}", 403)
        if session in self.unpublished:
            return None
        return dict(self.bars.get(session, {one: bar() for one in self.symbols}))


def answered(conn: psycopg.Connection[Any]) -> dict[date, int]:
    """The rows of ``daily_session_reads`` with their number of bars."""
    return dict(
        conn.execute("SELECT session_date, bars FROM daily_session_reads").fetchall()
    )


def answer_all_before(conn: psycopg.Connection[Any], day: date) -> None:
    """Mark every session before ``day`` as answered, long before the pass."""
    rows = conn.execute(
        "SELECT session_date FROM trading_sessions"
        " WHERE calendar_id = 'NYSE' AND session_date < %s"
        " AND session_date > %s::date - 800",
        (day, day),
    ).fetchall()
    mark_answered(conn, [row[0] for row in rows])
    conn.execute("UPDATE daily_session_reads SET answered_at = '2020-01-01'")


def read_before(conn: psycopg.Connection[Any], *symbols: str) -> None:
    """Give each symbol the state row of a history read before this pass."""
    for symbol in symbols:
        conn.execute(
            "INSERT INTO acquisition_state"
            " (symbol, granularity, provider, last_attempt_ts, last_attempt_outcome)"
            " VALUES (%s, 'daily', 'polygon', '2020-01-01', 'success')",
            (symbol,),
        )


def add_gap(
    conn: psycopg.Connection[Any],
    symbol: str,
    first: date,
    last: date,
    status: str,
    attempts: int,
) -> None:
    """A daily gap row over the sessions from ``first`` to ``last``."""
    conn.execute(
        "INSERT INTO data_gaps (symbol, granularity, gap_start, gap_end,"
        " fetch_status, last_attempt_ts, attempt_count)"
        " VALUES (%s, 'daily', %s, %s, %s, '2026-11-01', %s)",
        (symbol, *(datetime.combine(d, time(14, 30), UTC) for d in (first, last)))
        + (status, attempts),
    )


def gaps(conn: psycopg.Connection[Any], symbol: str) -> list[tuple[int, int, str, int]]:
    """First day of the month, last one, status and count of each daily gap row."""
    rows = conn.execute(
        "SELECT gap_start, gap_end, fetch_status, attempt_count FROM data_gaps"
        " WHERE symbol = %s AND granularity = 'daily' ORDER BY gap_start",
        (symbol,),
    ).fetchall()
    return [
        (start.astimezone(UTC).day, end.astimezone(UTC).day, status, count)
        for start, end, status, count in rows
    ]


def stored_days(conn: psycopg.Connection[Any], symbol: str) -> list[date]:
    rows = conn.execute(
        "SELECT (time AT TIME ZONE 'UTC')::date FROM daily_ohlcv"
        " WHERE symbol = %s ORDER BY time",
        (symbol,),
    ).fetchall()
    return [row[0] for row in rows]


def let_a_day_pass(conn: psycopg.Connection[Any]) -> None:
    """Move every stamp back, as the next pass finds them."""
    conn.execute(
        "UPDATE acquisition_state SET last_attempt_ts = last_attempt_ts - interval"
        " '60 days'"
    )
    conn.execute(
        "UPDATE daily_session_reads SET answered_at = answered_at - interval '60 days'"
    )


def walk(
    pool: ConnectionPool,
    days: MarketDays,
    symbols: Sequence[str],
    *,
    now: datetime = NIGHT,
    covers_all: bool = True,
    stop_after: int | None = None,
) -> WalkReport:
    """One pass over ``symbols``, killed after ``stop_after`` stocks."""
    calls = 0

    def should_continue() -> bool:
        nonlocal calls
        if stop_after is None:
            return True
        assert isinstance(days, FakeDays)
        calls += 1  # once before each session, then once before each stock
        return calls - len(days.asked) <= stop_after

    return walk_owed_sessions(
        pool,
        days,
        symbols,
        pass_start=daily_pass_boundary(now),
        now=now,
        covers_all=covers_all,
        should_continue=should_continue,
    )
