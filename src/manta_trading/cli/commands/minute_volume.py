"""``mt data minute-volume`` and ``mt data minute-scorecard`` (slice 178).

The first is the health row's rule on any session or range of sessions, in any
database. The second is a close look at a few symbols, from stored bars or from
another provider. Both only read: their connection comes from ``open_read_only``.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Sequence
from contextlib import contextmanager
from datetime import UTC, date, datetime
from typing import Annotated, Any

import httpx
import psycopg
import typer
from psycopg.conninfo import conninfo_to_dict

from manta_trading.cli.commands.health import (
    EXIT_HEALTHY,
    EXIT_UNAVAILABLE,
    EXIT_UNHEALTHY,
)
from manta_trading.cli.commands.health_minute_volume import describe_verdict
from manta_trading.config import Settings
from manta_trading.constants import (
    ALPACA_TRADES_DELAY,
    OFF_TAPE_DAY_TZ,
    SCORECARD_SESSIONS,
    SCORECARD_SYMBOLS,
)
from manta_trading.data.historical_minute.alpaca_trades import (
    AlpacaTradesClient,
    AlpacaTradesError,
)
from manta_trading.data.historical_minute.data_structures import MinuteVolumeBar
from manta_trading.data.quality.minute_scorecard import (
    MinuteReader,
    MinuteSource,
    ScorecardRow,
    alpaca_reader,
    build_scorecard,
    stored_reader,
)
from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    SessionWindowError,
    VolumeStatus,
    judge_session_volume,
    open_read_only,
    read_daily_volume,
    read_session_windows,
    read_symbol_volumes,
)

_MALFORMED_URL = "the database URL cannot be parsed"

_DbUrlOption = Annotated[
    str | None,
    typer.Option(
        "--db-url", help="Database to read.", show_default="MT_TIMESCALE_DB_URL"
    ),
]


class _CannotRunError(Exception):
    """The command cannot answer; its text is what the operator reads."""


def _utc_now() -> datetime:
    return datetime.now(UTC)


def _require_parsable(db_url: str) -> None:
    """Refuse a malformed URL without repeating any of it.

    libpq quotes the string it cannot parse. A password holding a raw ``@`` or
    ``/`` does parse, with the rest of the password as host or port, and the
    connection error would then quote that; so those two are checked as well.
    """
    try:
        params = conninfo_to_dict(db_url)
    except psycopg.ProgrammingError:
        # The driver's text may hold the password, so it is not passed on.
        raise _CannotRunError(_MALFORMED_URL) from None
    host, port = str(params.get("host", "")), str(params.get("port", ""))
    # A leading "@" is an abstract socket; several hosts have several ports.
    if "@" in host[1:] or port.replace(",", "").strip("0123456789"):
        raise _CannotRunError(_MALFORMED_URL)


@contextmanager
def _reading(
    ctx: typer.Context, db_url: str | None
) -> Iterator[psycopg.Connection[Any]]:
    """A read-only connection; whatever stops the command becomes exit 2.

    ``--db-url`` given as an empty string is an error, not the default: a run
    meant for another database must not read the configured one instead.
    """
    configured = ctx.obj["settings"].timescale_db_url
    url = db_url if db_url is not None else str(configured or "")
    try:
        if not url:
            raise _CannotRunError(
                "no database URL: MT_TIMESCALE_DB_URL is not configured"
                if db_url is None
                else "--db-url is empty"
            )
        _require_parsable(url)
        with open_read_only(url) as conn:
            yield conn
    except (_CannotRunError, SessionWindowError, psycopg.Error) as exc:
        typer.echo(f"Error: {str(exc).strip()}", err=True)
        raise typer.Exit(EXIT_UNAVAILABLE) from exc


def _ended_windows(
    conn: psycopg.Connection[Any], first: date, last: date, now: datetime
) -> list[SessionWindow]:
    """Every session in the range, once it is known that all of them ended."""
    if last < first:
        raise _CannotRunError(f"--to {last} is before --from {first}")
    windows = read_session_windows(conn, first, last)
    if not windows:
        raise _CannotRunError(f"no trading session from {first} to {last}")
    for window in windows:
        if window.end > now:
            raise _CannotRunError(
                f"session {window.session} has not ended: "
                f"its volume is counted until {window.end:%Y-%m-%d %H:%M} UTC"
            )
    return windows


def data_minute_volume(
    ctx: typer.Context,
    from_date: Annotated[
        datetime,
        typer.Option("--from", formats=["%Y-%m-%d"], help="First session to judge."),
    ],
    to_date: Annotated[
        datetime | None,
        typer.Option(
            "--to",
            formats=["%Y-%m-%d"],
            help="Last session to judge.",
            show_default="--from",
        ),
    ] = None,
    db_url: _DbUrlOption = None,
) -> None:
    """Judge minute volume against daily volume, one line per session.

    Exit 0 when every session passes, 1 when any fails, 2 when it could not run.
    A session with no minute bars fails.
    """
    first = from_date.date()
    last = to_date.date() if to_date is not None else first
    now = _utc_now()
    healthy = True
    with _reading(ctx, db_url) as conn:
        for window in _ended_windows(conn, first, last, now):
            verdict = judge_session_volume(
                read_symbol_volumes(conn, window, today=now.date())
            )
            passed = verdict.status is VolumeStatus.IN_BAND
            healthy = healthy and passed
            label = "OK  " if passed else "FAIL"
            typer.echo(f"{label} {describe_verdict(window.session, verdict)}")
    raise typer.Exit(EXIT_HEALTHY if healthy else EXIT_UNHEALTHY)


def _parse_sessions(text: str | None) -> Sequence[date]:
    """The dates of ``--sessions``, or the default sessions when it is not given."""
    if text is None:
        return SCORECARD_SESSIONS
    sessions: list[date] = []
    for part in text.split(","):
        try:
            sessions.append(date.fromisoformat(part.strip()))
        except ValueError:
            # Bad input, reported by name; the parser's own text adds nothing.
            raise _CannotRunError(f"--sessions: {part!r} is not a date") from None
    return sessions


def _windows_of(
    conn: psycopg.Connection[Any], sessions: Iterable[date]
) -> list[SessionWindow]:
    windows: list[SessionWindow] = []
    for session in sessions:
        found = read_session_windows(conn, session, session)
        if not found:
            raise _CannotRunError(f"{session} is not a trading session")
        windows += found
    return windows


def _clock(when: datetime, session: date) -> str:
    """ET clock time, with the date when it is not the session's."""
    local = when.astimezone(OFF_TAPE_DAY_TZ)
    return f"{local:%H:%M}" if local.date() == session else f"{local:%Y-%m-%d %H:%M}"


def _render_scorecard(
    symbol: str, session: date, source: MinuteSource, row: ScorecardRow
) -> str:
    def shown(bar: MinuteVolumeBar) -> str:
        clock = _clock(bar.minute, session)
        return f"{clock} {bar.volume:,} @{bar.first_price:.2f}"

    after_close = " | ".join(map(shown, row.after_close)) or "none"
    block = "none"
    if row.repeated_block:
        largest = max(row.repeated_block, key=lambda bar: bar.volume)
        clocks = ", ".join(_clock(bar.minute, session) for bar in row.repeated_block)
        block = (
            f"{len(row.repeated_block)} of about {largest.volume:,} "
            f"@{largest.first_price:.2f} at {clocks}"
        )
    return "\n".join(
        (
            f"{symbol}  {session}  {source}",
            f"  minute sum {row.minute_volume:,}   daily {row.daily_volume:,.0f}   "
            f"ratio {row.ratio:.3f}",
            f"  {row.minutes:,} minutes, {_clock(row.first_minute, session)} to "
            f"{_clock(row.last_minute, session)} ET, "
            f"{row.outside_extended_hours:,} outside extended hours",
            f"  after close: {after_close}",
            f"  repeated block: {block}",
        )
    )


def _report_progress(symbol: str, session: date, trades: int) -> None:
    typer.echo(f"{symbol} {session}: {trades:,} trades", err=True)


def _alpaca_client(
    settings: Settings, windows: Iterable[SessionWindow], now: datetime
) -> AlpacaTradesClient:
    """The client, once it is known that Alpaca can answer for every session."""
    key, secret = settings.alpaca_api_key, settings.alpaca_api_secret
    if not key:
        raise _CannotRunError("MT_ALPACA_API_KEY is not set")
    if not secret:
        raise _CannotRunError("MT_ALPACA_API_SECRET is not set")
    for window in windows:
        available = window.end + ALPACA_TRADES_DELAY
        if now < available:
            raise _CannotRunError(
                f"session {window.session}: Alpaca serves all of its trades from "
                f"{available:%Y-%m-%d %H:%M} UTC"
            )
    try:
        return AlpacaTradesClient(key, secret)
    except AlpacaTradesError as exc:
        raise _CannotRunError(str(exc)) from exc


def _score(
    conn: psycopg.Connection[Any],
    read_minutes: MinuteReader,
    symbol: str,
    window: SessionWindow,
    today: date,
) -> ScorecardRow:
    """One scorecard. The daily volume is read first: a fetch is not free."""
    where = f"{symbol} {window.session}"
    daily_volume = read_daily_volume(conn, symbol, window.session, today=today)
    if daily_volume is None:
        raise _CannotRunError(f"{where}: no daily bar to compare with")
    if daily_volume <= 0:
        raise _CannotRunError(f"{where}: the daily volume is 0")
    try:
        bars = read_minutes(symbol, window)
    except (httpx.HTTPError, AlpacaTradesError) as exc:
        # Some httpx timeouts have no text of their own.
        raise _CannotRunError(f"{where}: {str(exc) or type(exc).__name__}") from exc
    if not any(bar.volume > 0 for bar in bars):
        raise _CannotRunError(f"{where}: no minutes with volume from the source")
    return build_scorecard(window, daily_volume, bars)


def data_minute_scorecard(
    ctx: typer.Context,
    source: Annotated[
        MinuteSource, typer.Option("--source", help="Where the minutes come from.")
    ],
    sessions: Annotated[
        str | None,
        typer.Option(
            "--sessions",
            help="Comma-separated session dates (YYYY-MM-DD).",
            show_default=", ".join(map(str, SCORECARD_SESSIONS)),
        ),
    ] = None,
    db_url: _DbUrlOption = None,
) -> None:
    """Show how five symbols' minutes compare with their daily volume.

    Exit 0 when it ran, 2 when it could not. It reports and does not judge.
    """
    now = _utc_now()
    with _reading(ctx, db_url) as conn:
        windows = _windows_of(conn, _parse_sessions(sessions))
        match source:
            case MinuteSource.STORED:
                read_minutes = stored_reader(conn)
            case MinuteSource.ALPACA:
                client = _alpaca_client(ctx.obj["settings"], windows, now)
                read_minutes = alpaca_reader(client, _report_progress)
        for symbol in SCORECARD_SYMBOLS:
            for window in windows:
                row = _score(conn, read_minutes, symbol, window, now.date())
                typer.echo(_render_scorecard(symbol, window.session, source, row))


__all__ = ["data_minute_scorecard", "data_minute_volume"]
