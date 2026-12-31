"""``mt data indexes check``: each index's source against the stored closes (195 D5)."""

from __future__ import annotations

import asyncio
from collections.abc import Iterator, Mapping
from datetime import UTC, datetime
from typing import Annotated

import psycopg
import typer

from manta_trading.cli.output import print_error
from manta_trading.constants import BREADTH_FIRST_SESSION, INDEX_CHECK_SESSIONS
from manta_trading.data.acquisition.daemon.session_work import completed_sessions
from manta_trading.data.acquisition.index_bars.check import (
    SourceReport,
    checked_sources,
    compare,
    ending_indexes,
    read_source_closes,
    stored_closes,
)
from manta_trading.data.acquisition.index_bars.sources import index_sources
from manta_trading.data.polygon_session import PolygonLockHeldError, polygon_session
from manta_trading.providers.types import ProviderType

indexes_app = typer.Typer(
    name="indexes", help="Where each index comes from.", no_args_is_help=True
)


def _utc_now() -> datetime:
    return datetime.now(UTC)


def data_indexes_check(
    ctx: typer.Context,
    sessions: Annotated[
        int, typer.Option("--sessions", min=1, help="How many sessions to compare.")
    ] = INDEX_CHECK_SESSIONS,
) -> None:
    """Compare each index's source with the stored closes. Writes nothing.

    Asks Polygon twice per session, 12.5 seconds apart. Exit 1 when a source failed or
    an index differs and its line in sources.yaml does not say why.
    """
    settings = ctx.obj["settings"]
    for name, value in (
        ("MT_TIMESCALE_DB_URL", settings.timescale_db_url),
        ("MT_POLYGON_API_KEY", settings.polygon_api_key),
    ):
        if not value:
            print_error(f"{name} is not set.", json_mode=False)
            raise typer.Exit(1)
    try:
        agreed = _check(
            str(settings.timescale_db_url), str(settings.polygon_api_key), sessions
        )
    except PolygonLockHeldError as exc:
        print_error(str(exc), json_mode=False)
        raise typer.Exit(1) from None
    if not agreed:
        raise typer.Exit(1)


def _check(database_url: str, api_key: str, count: int) -> bool:
    """Print the comparison; True if nothing differs without a reason."""
    kept = index_sources()
    sources = checked_sources(kept)
    with psycopg.connect(database_url, autocommit=True) as conn:
        conn.read_only = True
        newest = completed_sessions(conn, _utc_now(), BREADTH_FIRST_SESSION)[-count:]
        if not newest:
            print_error("The calendar has no session to compare.", json_mode=False)
            return False
        days = [session.day for session in newest]
        with polygon_session(database_url, api_key) as polygon:
            read = asyncio.run(read_source_closes(polygon, sources, newest))
        stored = stored_closes(conn, [one.symbol for one in sources], days[0])
        ending = ending_indexes(conn, kept)
    reports = compare(sources, read.closes, stored, days)
    typer.echo(f"{len(days)} sessions, {days[0]} to {days[-1]}")
    for line in describe(reports):
        typer.echo(line)
    if ending:
        typer.echo(
            f"{len(ending)} active indexes have no source and end at the cutover:"
        )
        typer.echo(f"  {' '.join(ending)}")
    for error in read.errors:
        print_error(error, json_mode=False)
    return not read.errors and not any(
        one.unexplained or one.not_offered for one in reports.values()
    )


def describe(reports: Mapping[ProviderType, SourceReport]) -> Iterator[str]:
    for provider, report in reports.items():
        yield (
            f"{provider}: {report.compared} compared, {len(report.differing)} differ,"
            f" {len(report.unexplained)} of them without a reason"
        )
        for one in report.differing:
            yield (
                f"  {one.source.symbol}: {one.size} on {one.day}"
                f" (stored {one.stored}, source {one.offered:.4f}):"
                f" {one.source.differs or 'NO REASON'}"
            )
        if report.not_offered:
            yield f"  not at the source: {' '.join(report.not_offered)}"
        if report.not_stored:
            yield f"  no stored close to compare: {' '.join(report.not_stored)}"


indexes_app.command("check")(data_indexes_check)


@indexes_app.callback()
def _group() -> None:
    """Keep ``check`` a named command while it is the only one."""


__all__ = ["data_indexes_check", "describe", "indexes_app"]
