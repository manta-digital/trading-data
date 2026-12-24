"""``mt data minute-volume`` — minute volume against daily volume (slice 178).

The health row's rule on any session or range of sessions, in any database.
The command only reads: its connection comes from ``open_read_only``.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, date, datetime
from typing import Annotated, Any

import psycopg
import typer
from psycopg.conninfo import conninfo_to_dict

from manta_trading.cli.commands.health import (
    EXIT_HEALTHY,
    EXIT_UNAVAILABLE,
    EXIT_UNHEALTHY,
)
from manta_trading.cli.commands.health_minute_volume import describe_verdict
from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    SessionWindowError,
    VolumeStatus,
    judge_session_volume,
    open_read_only,
    read_session_windows,
    read_symbol_volumes,
)

_MALFORMED_URL = "the database URL cannot be parsed"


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
    db_url: Annotated[
        str | None,
        typer.Option(
            "--db-url", help="Database to read.", show_default="MT_TIMESCALE_DB_URL"
        ),
    ] = None,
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


__all__ = ["data_minute_volume"]
