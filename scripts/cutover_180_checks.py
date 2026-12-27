"""What the cutover to Alpaca's minutes verifies (slice 180).

A check returns the line for the report or raises :class:`CheckFailed`. The ones
that take a connection only read.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from datetime import UTC, date, datetime, timedelta
from typing import Any

import cutover_179_report as report_179
import psycopg
from cutover_176_checks import CheckFailed
from psycopg import sql

from manta_trading.cli.commands.health_minute_volume import verdict_line
from manta_trading.cli.commands.minute_session_mass import (
    TradingSessionBounds,
    collected_at,
)
from manta_trading.constants import (
    ALPACA_LIVE_FIRST_SESSION,
    GRANULARITY_SOURCE,
    MINUTE_OHLCV_TABLE,
    MINUTE_PASS_FIRING_TIMES_UTC,
    CycleGranularity,
    Granularity,
)
from manta_trading.data.acquisition.alpaca_minutes.ledger import SessionLoadStatus
from manta_trading.data.acquisition.alpaca_minutes.plan import read_due_sessions
from manta_trading.data.historical_minute.provider import MinuteProviderName
from manta_trading.data.quality.minute_volume import read_session_windows
from manta_trading.market.schema.eligible_sql import has_eligible_price

_NAMES_SHOWN = 10
_BARS = sql.Identifier(MINUTE_OHLCV_TABLE)

#: Session, start and end of what a loaded session covers.
Span = tuple[date, datetime, datetime]


def _shown(names: Iterable[object]) -> str:
    ordered = [str(name) for name in names]
    more = len(ordered) - _NAMES_SHOWN
    return ", ".join(ordered[:_NAMES_SHOWN]) + (
        f" and {more:,} more" if more > 0 else ""
    )


def _exists(conn: psycopg.Connection[Any], query: sql.Composed, *params: Any) -> bool:
    row = conn.execute(sql.SQL("SELECT EXISTS ({})").format(query), params).fetchone()
    assert row is not None  # SELECT EXISTS always has a row
    return bool(row[0])


def read_loaded(conn: psycopg.Connection[Any]) -> list[Span]:
    """The sessions listed as loaded, oldest first."""
    return conn.execute(
        "SELECT session_date, span_start, span_end FROM minute_session_loads"
        " WHERE status = %s ORDER BY session_date",
        (SessionLoadStatus.LOADED,),
    ).fetchall()


def check_loads(conn: psycopg.Connection[Any], now: datetime) -> str:
    """Every completed session from 2026-12-07 on is loaded, from Alpaca alone.

    A session's first minute may hold another provider's bar: the one of 20:00 ET
    on 2026-12-04 of a symbol delisted since.
    """
    problems = [
        f"{window.session} is not loaded" for window in read_due_sessions(conn, now)
    ]
    loaded = read_loaded(conn)
    if not loaded:
        problems.append("no session is loaded")
    bars = sql.SQL("SELECT 1 FROM {} WHERE time >= %s AND time < %s AND provider {} %s")
    provider = MinuteProviderName.ALPACA
    for session, start, end in loaded:
        own = bars.format(_BARS, sql.SQL("="))
        if not _exists(conn, own, start, end, provider):
            problems.append(f"{session} has no bar from {provider}")
        other = bars.format(_BARS, sql.SQL("<>"))
        if _exists(conn, other, start + timedelta(minutes=1), end, provider):
            problems.append(f"{session} has bars of another provider")
    if problems:
        raise CheckFailed("; ".join(problems))
    return f"{len(loaded)} sessions loaded, {loaded[0][0]} to {loaded[-1][0]}"


def check_gap_rows(conn: psycopg.Connection[Any]) -> str:
    """No symbol has both bars of a loaded session and a gap row over it."""
    problems = []
    loaded = read_loaded(conn)
    query = sql.SQL(
        "SELECT DISTINCT symbol FROM data_gaps AS gaps"
        " WHERE granularity = %(granularity)s"
        " AND gap_start < %(end)s AND gap_end >= %(start)s"
        " AND EXISTS (SELECT 1 FROM {} AS bars WHERE bars.symbol = gaps.symbol"
        " AND bars.time >= %(start)s AND bars.time < %(end)s"
        " AND bars.provider = %(provider)s) ORDER BY symbol"
    ).format(_BARS)
    for session, start, end in loaded:
        params = {
            "granularity": CycleGranularity.MINUTE,
            "start": start,
            "end": end,
            "provider": MinuteProviderName.ALPACA,
        }
        symbols = [symbol for (symbol,) in conn.execute(query, params)]
        if symbols:
            problems.append(f"{session}: {_shown(symbols)}")
    if problems:
        raise CheckFailed(f"gap rows over bars that are there: {'; '.join(problems)}")
    return f"none over the bars of {len(loaded)} loaded sessions"


def check_volume(conn: psycopg.Connection[Any], now: datetime) -> str:
    """The volume check of each loaded session whose daily volume is final."""
    loaded = {session for session, _, _ in read_loaded(conn)}
    windows = read_session_windows(conn, ALPACA_LIVE_FIRST_SESSION, now.date())
    final = [
        window.session
        for window in windows
        if window.session in loaded
        and collected_at(TradingSessionBounds(window.open, window.close)) <= now
    ]
    if not final:
        raise CheckFailed("no loaded session has its final daily volume yet")
    try:
        judged = report_179.judge_sessions(
            conn, today=now.date(), first=final[0], last=final[-1]
        )
    except report_179.ReportFailed as exc:
        raise CheckFailed(str(exc)) from exc
    failed = [verdict_line(j.session, j.verdict) for j in judged if not j.passed]
    if failed:
        raise CheckFailed(f"{len(failed)} of {len(judged)}: {'; '.join(failed)}")
    return f"{len(judged)} sessions in band, {final[0]} to {final[-1]}"


def check_hourly_volume(conn: psycopg.Connection[Any]) -> str:
    """The hourly rollup of the newest loaded session against its minutes.

    Only minutes with a price that counts are in a rollup's volume.
    """
    loaded = read_loaded(conn)
    if not loaded:
        raise CheckFailed("no session is loaded")
    session, start, end = loaded[-1]
    query = sql.SQL(
        "WITH minutes AS (SELECT symbol, sum(volume) AS volume FROM {bars}"
        "   WHERE time >= %(start)s AND time < %(end)s AND {counts} GROUP BY symbol)"
        ", hours AS (SELECT symbol, sum(volume) AS volume FROM {hourly}"
        "   WHERE time_bucket >= %(start)s AND time_bucket < %(end)s"
        "   GROUP BY symbol HAVING sum(volume) IS NOT NULL)"
        " SELECT coalesce(minutes.symbol, hours.symbol)"
        "      , minutes.volume IS DISTINCT FROM hours.volume"
        " FROM minutes FULL JOIN hours ON hours.symbol = minutes.symbol ORDER BY 1"
    ).format(
        bars=_BARS,
        counts=sql.SQL(has_eligible_price()),
        hourly=sql.Identifier(GRANULARITY_SOURCE[Granularity.H1]),
    )
    rows = conn.execute(query, {"start": start, "end": end}).fetchall()
    differ = [symbol for symbol, differs in rows if differs]
    if differ or not rows:
        raise CheckFailed(
            f"{session}: {len(differ):,} of {len(rows):,} symbols differ:"
            f" {_shown(differ)}"
        )
    return f"{session}: {len(rows):,} symbols have the volume of their minutes"


#: A session EODHD's bars had wrong, and one of the first history week.
API_READS = (
    "/api/v1/bars/AAPL?granularity=1m&end=2026-12-08&limit=5",
    "/api/v1/bars/AAPL?granularity=1h&start=2026-12-03&end=2026-12-03",
)


def check_api(get: Callable[[str], Any]) -> str:
    empty = [path for path in API_READS if not get(path)["bars"]]
    if empty:
        raise CheckFailed(f"no bars from {', '.join(empty)}")
    return "both reads of AAPL have bars"


def check_timer(enabled: bool, calendar: str) -> str:
    """``calendar`` is systemd's ``TimersCalendar`` of the minute timer."""
    if not enabled:
        raise CheckFailed("the minute timer is not enabled")
    firings = [f"{at:%H:%M:%S} {UTC}" for at in MINUTE_PASS_FIRING_TIMES_UTC]
    missing = [firing for firing in firings if firing not in calendar]
    if missing or calendar.count("OnCalendar=") != len(firings):
        raise CheckFailed(f"the minute timer fires at {calendar!r}, not at {firings}")
    return f"enabled, fires at {', '.join(firings)}"
