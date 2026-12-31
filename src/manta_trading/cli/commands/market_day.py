"""``mt data daily market-day``: one session's stock bars by hand (slice 195 D2).

``--dry-run`` compares what Polygon has for a session with what is stored. Without it
the session is stored as the daily pass stores it. Polygon is asked once either way.
"""

from __future__ import annotations

import asyncio
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime
from typing import Annotated, Any

import psycopg
import typer
from psycopg_pool import ConnectionPool

from manta_trading.api.polygon import HISTORY, DailyBar, PolygonError
from manta_trading.cli.output import print_error
from manta_trading.constants import (
    DB_BULK_SESSION,
    US_EQUITY_CALENDAR_ID,
    CycleGranularity,
)
from manta_trading.data.acquisition.daemon.daily import pending_daily_symbols
from manta_trading.data.acquisition.daemon.market_days import (
    SessionsRead,
    WalkReport,
    store_answers,
)
from manta_trading.data.acquisition.daemon.session_work import one_by_one
from manta_trading.data.acquisition.state import LastAttemptOutcome
from manta_trading.data.acquisition.symbols import iter_active_instruments
from manta_trading.data.polygon_session import PolygonLockHeldError, polygon_session
from manta_trading.market.db_session import make_configure_connection

daily_app = typer.Typer(
    name="daily", help="Daily bars of whole sessions.", no_args_is_help=True
)


def _utc_now() -> datetime:
    return datetime.now(UTC)


class _RefusedError(Exception):
    """The command cannot answer; its text is what the operator reads."""


@dataclass(frozen=True)
class DayComparison:
    """One session at Polygon and in the database."""

    read: int
    matching: frozenset[str]
    """Active stocks Polygon has a bar of."""
    not_stored: frozenset[str]
    """Those of ``matching`` without a stored bar."""
    absent: frozenset[str]
    """Active stocks Polygon has no bar of. Usually they did not trade."""


@dataclass(frozen=True)
class ActiveStocks:
    known: list[str]
    new: list[str]
    """Their history is read first, by the daily pass; no session is stored before."""


def data_market_day(
    ctx: typer.Context,
    day: Annotated[
        datetime,
        typer.Argument(metavar="DATE", formats=["%Y-%m-%d"], help="The session."),
    ],
    dry_run: Annotated[
        bool, typer.Option("--dry-run", help="Compare only; write nothing.")
    ] = False,
) -> None:
    """Read one session's stock bars from Polygon and store them.

    Exit 0 when that was done, 1 when it was not.
    """
    settings = ctx.obj["settings"]
    session = day.date()
    try:
        if not settings.timescale_db_url:
            raise _RefusedError("MT_TIMESCALE_DB_URL is not set.")
        if not settings.polygon_api_key:
            raise _RefusedError("MT_POLYGON_API_KEY is not set.")
        _run(
            str(settings.timescale_db_url),
            str(settings.polygon_api_key),
            session,
            dry_run=dry_run,
        )
    except (_RefusedError, PolygonLockHeldError, PolygonError) as exc:
        print_error(str(exc), json_mode=False)
        raise typer.Exit(1) from None


def _run(database_url: str, api_key: str, session: date, *, dry_run: bool) -> None:
    with ConnectionPool(
        database_url,
        min_size=1,
        max_size=2,
        configure=make_configure_connection(DB_BULK_SESSION),
    ) as pool:
        with pool.connection() as conn:
            closed_at = _closed_at(conn, session, _utc_now())
        with polygon_session(database_url, api_key) as polygon:
            answer = asyncio.run(polygon.read(session, closed_at))
            if answer is None:
                raise _RefusedError(f"Polygon has no bars of {session} yet.")
            with pool.connection() as conn:
                stocks = active_stocks(conn)
                found = compare(conn, session, answer, [*stocks.known, *stocks.new])
            for line in describe(found):
                typer.echo(line)
            if dry_run:
                typer.echo("0 written")
                return
            report = store_answers(
                pool, SessionsRead({session: answer}), stocks.known, covers_all=True
            )
    typer.echo(f"{_written(report):,} written")
    if stocks.new:
        typer.echo(
            f"{len(stocks.new):,} new stocks left out: the daily pass reads their"
            " history first"
        )
    if report.not_stored:
        raise _RefusedError(
            f"{len(report.not_stored):,} stocks could not be stored, such as"
            f" {', '.join(report.not_stored[:5])}; the log says why."
        )


def _closed_at(conn: psycopg.Connection[Any], session: date, now: datetime) -> datetime:
    """When ``session`` closed. Refuses a day Polygon has no answer for."""
    oldest = now.date() - HISTORY
    if session < oldest:
        raise _RefusedError(f"Polygon answers from {oldest} on, not for {session}.")
    row = conn.execute(
        "SELECT session_close_utc FROM trading_sessions"
        " WHERE calendar_id = %s AND session_date = %s AND session_close_utc <= %s",
        (US_EQUITY_CALENDAR_ID, session, now),
    ).fetchone()
    if row is None:
        raise _RefusedError(f"{session} is not a trading session that has ended.")
    closed: datetime = row[0]
    return closed


def active_stocks(conn: psycopg.Connection[Any]) -> ActiveStocks:
    """The stocks the daily pass reads by session, and those it does not yet."""
    active = [
        row.symbol
        for row in iter_active_instruments(
            conn, ordering="alphabetical", granularity=str(CycleGranularity.DAILY)
        )
    ]
    # Any boundary does: only what no pass can act on is asked for.
    work = pending_daily_symbols(conn, active, _utc_now())
    unactionable = set(work.unactionable)
    actionable = [symbol for symbol in active if symbol not in unactionable]
    single = one_by_one(conn, actionable)
    return ActiveStocks(
        known=[symbol for symbol in actionable if symbol not in single],
        new=[symbol for symbol, is_new in single.items() if is_new],
    )


def compare(
    conn: psycopg.Connection[Any],
    session: date,
    answer: Mapping[str, DailyBar],
    stocks: list[str],
) -> DayComparison:
    active = frozenset(stocks)
    matching = active & answer.keys()
    stored = conn.execute(
        "SELECT symbol FROM daily_ohlcv WHERE time = %s::timestamp AT TIME ZONE 'UTC'",
        (session,),
    ).fetchall()
    return DayComparison(
        read=len(answer),
        matching=matching,
        not_stored=matching - {row[0] for row in stored},
        absent=active - matching,
    )


def describe(found: DayComparison) -> list[str]:
    return [
        f"{found.read:,} bars read",
        f"{len(found.matching):,} match an active stock",
        f"{len(found.not_stored):,} of them not stored{_named(found.not_stored)}",
        f"{len(found.absent):,} active stocks absent",
    ]


def _named(symbols: frozenset[str]) -> str:
    return f", such as {', '.join(sorted(symbols)[:5])}" if symbols else ""


def _written(report: WalkReport) -> int:
    return sum(
        outcome is LastAttemptOutcome.SUCCESS for outcome in report.outcomes.values()
    )


daily_app.command("market-day")(data_market_day)


@daily_app.callback()
def _group() -> None:
    """Keep ``market-day`` a named command while it is the only one."""


__all__ = [
    "ActiveStocks",
    "DayComparison",
    "active_stocks",
    "compare",
    "daily_app",
    "data_market_day",
    "describe",
]
