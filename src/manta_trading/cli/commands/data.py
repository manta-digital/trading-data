"""data subcommand — data acquisition and management."""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import date as _date_t
from pathlib import Path
from typing import TYPE_CHECKING

import click
import typer

# ``RechunkTarget``, ``Database`` and the track registry are imported at module
# scope, unlike most of this module's imports, because Typer resolves an
# option's choices at decoration time (``--table`` and ``--database`` from their
# enums, ``--track`` from ``TRACK_REGISTRY``) to build the choice list and
# reject anything else.
from manta_trading.cli.commands._pass_run import make_pass_run_recorder
from manta_trading.cli.commands.symbol_list import symbol_list_hook
from manta_trading.cli.help_layout import DataHelpGroup
from manta_trading.cli.output import make_table, print_error, print_result
from manta_trading.constants import (
    DEFAULT_PRINT_MODE,
    PRINTS_ALL_1M_ONLY_MESSAGE,
    CaggTarget,
    Granularity,
    PrintMode,
    RepairOrder,
)
from manta_trading.data.base.symbol_calendar import UnknownSymbolError
from manta_trading.logging import get_logger
from manta_trading.market.maintenance.rechunk import RechunkTarget
from manta_trading.market.schema.databases import (
    Credential,
    Database,
    DatabaseNotConfiguredError,
    LedgerMisrouteError,
    env_var_for,
    resolve_database_url,
)
from manta_trading.market.schema.migrations import (
    DEFAULT_TRACK,
    DEFAULT_TRACK_FOR,
    TRACK_REGISTRY,
    TRACKS,
)
from manta_trading.providers.auth import resolve_auth
from manta_trading.providers.profiles import get_profile

if TYPE_CHECKING:
    from manta_trading.market.maintenance.coverage_parity import CoverageParity
    from manta_trading.market.timescale_minute_db import TimescaleMinuteDataDB

logger = get_logger(__name__)

data_app = typer.Typer(
    name="data",
    cls=DataHelpGroup,
    help="Data acquisition and management.",
    no_args_is_help=True,
)

instruments_app = typer.Typer(
    name="instruments",
    help="Manage instrument registry.",
    no_args_is_help=True,
)

calendars_app = typer.Typer(
    name="calendars",
    help="Trading calendar information.",
    no_args_is_help=True,
)

restore_app = typer.Typer(
    name="restore",
    help="Recover metadata truncated by the 2026-08-04 incident.",
    no_args_is_help=True,
)

migrate_app = typer.Typer(
    name="migrate",
    help="Schema migration commands.",
    no_args_is_help=True,
)

daemon_app = typer.Typer(
    name="daemon",
    help="Long-running data acquisition daemon.",
    no_args_is_help=True,
)

lists_app = typer.Typer(
    name="lists",
    help="Named symbol lists (config/symbol-lists.yaml).",
    no_args_is_help=True,
)

ca_app = typer.Typer(
    name="ca",
    help="Corporate-actions commands (splits + dividends).",
    no_args_is_help=True,
)

caggs_app = typer.Typer(
    name="caggs",
    help="Continuous aggregate management (refresh, status, verify, repair).",
    no_args_is_help=True,
)

from manta_trading.cli.commands.kalshi import kalshi_app
from manta_trading.cli.commands.tick import tick_app  # noqa: E402
from manta_trading.cli.commands.universes import universes_app

data_app.add_typer(daemon_app, name="daemon")
data_app.add_typer(instruments_app, name="instruments")
data_app.add_typer(calendars_app, name="calendars")
data_app.add_typer(migrate_app, name="migrate")
data_app.add_typer(lists_app, name="lists")
data_app.add_typer(ca_app, name="ca")
data_app.add_typer(caggs_app, name="caggs")

# `mt data health` lives in its own module (slice 919); registered here so it
# sits beside status/caggs under `mt data`.
from manta_trading.cli.commands.health import data_health  # noqa: E402

data_app.command("health")(data_health)
# Slice 178: the minute volume row's rule on any session, and a closer look.
from manta_trading.cli.commands.minute_volume import (  # noqa: E402
    data_minute_scorecard,
    data_minute_volume,
)

data_app.command("minute-volume")(data_minute_volume)
data_app.command("minute-scorecard")(data_minute_scorecard)
from manta_trading.cli.commands.accounting import data_accounting  # noqa: E402

data_app.command("accounting")(data_accounting)
# `mt data overview` (slice 922): the first command an operator runs.
from manta_trading.cli.commands.overview import data_overview  # noqa: E402

data_app.command("overview")(data_overview)
# `mt data calendars sessions` (slice 221 D9) lives in its own module.
from manta_trading.cli.commands.calendar_sessions import data_calendar_sessions  # noqa: E402, I001

calendars_app.command("sessions")(data_calendar_sessions)
data_app.add_typer(universes_app, name="universes")
data_app.add_typer(restore_app, name="restore")
data_app.add_typer(kalshi_app, name="kalshi")
data_app.add_typer(tick_app, name="tick")
# `mt data off-tape` (slice 171) lives in its own module.
from manta_trading.cli.commands.off_tape import off_tape_app  # noqa: E402

data_app.add_typer(off_tape_app, name="off-tape")
# `mt data daily` (slice 195): whole sessions of daily bars by hand.
from manta_trading.cli.commands.market_day import daily_app  # noqa: E402

data_app.add_typer(daily_app, name="daily")
# `mt data indexes` (slice 195): the source of each index against what is stored.
from manta_trading.cli.commands.indexes import indexes_app  # noqa: E402

data_app.add_typer(indexes_app, name="indexes")


_DEFAULT_LISTS_CONFIG: Path = Path("config/symbol-lists.yaml")
"""Project-relative path to symbol-lists config; resolved against cwd."""


# ---------------------------------------------------------------------------
# Top-level data commands
# ---------------------------------------------------------------------------

_EXIT_PREFLIGHT_FAILED: int = 1


@data_app.command("init")
def data_init(
    ctx: typer.Context,
    validate_only: bool = typer.Option(
        False,
        "--validate-only",
        help="Show migration state without applying anything.",
    ),
    yes: bool = typer.Option(  # noqa: ARG001 - reserved for future destructive ops
        False,
        "--yes",
        "-y",
        help="Reserved for future destructive operations; currently a no-op.",
    ),
    database: Database = typer.Option(
        Database.PRIMARY,
        "--database",
        help="Database to initialize; each applies its own default track.",
    ),
    json_output: bool = typer.Option(False, "--json", help="Output as JSON"),
) -> None:
    """Initialize a TimescaleDB database for cold-start (slice 156).

    Applies all pending schema migrations to bring an empty database up to
    the current schema. Idempotent: safe to re-run on a healthy DB. Replaces
    the deleted ``python -m manta_trading.market.timescale_init`` invocation.
    ``--database`` picks the database and so its track (slice 923 D7).
    """
    from rich.console import Console
    from rich.table import Table

    track = DEFAULT_TRACK_FOR[database]
    # Credential follows the work: --validate-only only reads migration state,
    # so it stays on the application URL. The default path applies DDL and
    # requires the migration role (913 D4).
    credential = Credential.APPLICATION if validate_only else Credential.MAINTENANCE

    with _routed_db(ctx, database, credential) as (db, env_var):
        if validate_only:
            state = db.list_migration_state(TRACKS[track])
        else:
            applied = _apply_track(db, database, track, env_var)
            state = db.list_migration_state(TRACKS[track])

    if validate_only:
        applied_ids: list[str] = [e["id"] for e in state.get("applied", [])]
        pending_ids: list[str] = [e["id"] for e in state.get("pending", [])]
        if json_output:
            print_result(
                {
                    "validate_only": True,
                    "applied": applied_ids,
                    "pending": pending_ids,
                },
                json_mode=True,
            )
            return
        console = Console()
        table = Table(title="data init — validate only")
        table.add_column("Metric", style="bold")
        table.add_column("Count")
        table.add_row("Applied", str(len(applied_ids)))
        table.add_row("Pending", str(len(pending_ids)))
        console.print(table)
        return

    if json_output:
        print_result(
            {
                "applied_now": applied,
                "applied_total": len(state.get("applied", [])),
                "pending_remaining": len(state.get("pending", [])),
            },
            json_mode=True,
        )
        return

    console = Console()
    table = Table(title="data init")
    table.add_column("Metric", style="bold")
    table.add_column("Count")
    table.add_row("Applied this run", str(len(applied)))
    table.add_row("Total applied", str(len(state.get("applied", []))))
    table.add_row("Pending remaining", str(len(state.get("pending", []))))
    console.print(table)


# ``--track`` choices come from the track registry itself — no track name is
# spelled out here. Each track routes to its own database (``TrackSpec``), so
# the command resolves that database's URL rather than assuming the primary.
_TRACK_OPTION = typer.Option(
    DEFAULT_TRACK,
    "--track",
    help="Migration track to act on.",
    click_type=click.Choice(list(TRACK_REGISTRY)),
)


@migrate_app.command("apply")
def migrate_apply(
    ctx: typer.Context,
    track: str = _TRACK_OPTION,
    json_output: bool = typer.Option(False, "--json", help="Output as JSON"),
) -> None:
    """Apply pending schema migrations.

    Runs as the migration role of the track's database: this issues DDL, so
    it resolves that database's maintenance URL and fails loudly when the key
    is unset rather than falling back to any other credential (913 D4, 923 D2).
    """
    database = TRACK_REGISTRY[track].database
    with _routed_db(ctx, database, Credential.MAINTENANCE) as (db, env_var):
        applied = _apply_track(db, database, track, env_var)

    if json_output:
        print_result({"applied": applied}, json_mode=True)
        return

    for mid in applied:
        print_result(f"Applied: {mid}", json_mode=False)
    print_result(f"{len(applied)} migration(s) applied", json_mode=False)


@migrate_app.command("status")
def migrate_status(
    ctx: typer.Context,
    track: str = _TRACK_OPTION,
    json_output: bool = typer.Option(False, "--json", help="Output as JSON"),
) -> None:
    """Show applied and pending migrations for a track."""
    from rich.console import Console
    from rich.table import Table

    database = TRACK_REGISTRY[track].database
    try:
        url = resolve_database_url(
            ctx.obj["settings"], database, Credential.APPLICATION
        )
    except DatabaseNotConfiguredError as exc:
        # Handled: a configuration error, reported in this command's shapes.
        # The primary keeps its pre-923 JSON text byte for byte.
        if json_output:
            error = (
                "URL not configured"
                if database is Database.PRIMARY
                else f"{exc.env_var} not configured"
            )
            print_result(
                {"connected": False, "error": error, "applied": [], "pending": []},
                json_mode=True,
            )
        else:
            print_error(f"{exc.env_var} not configured.", json_mode=False)
        raise typer.Exit(1) from None

    try:
        db = _create_timescale_db(ctx, conninfo=url)
        try:
            state = db.list_migration_state(TRACKS[track])
        finally:
            db.close()
    except Exception as exc:
        if json_output:
            print_result({"connected": False, "error": str(exc), "applied": [], "pending": []}, json_mode=True)
        else:
            print_error(f"Could not connect: {exc}", json_mode=False)
        raise typer.Exit(1)

    if json_output:
        print_result({"connected": True, **state}, json_mode=True)
        return

    console = Console()
    table = Table(title="migrations")
    table.add_column("ID", style="bold")
    table.add_column("Status")
    table.add_column("Description")
    table.add_column("Applied At")

    for entry in state.get("applied", []):
        table.add_row(
            entry["id"],
            "[green]applied[/green]",
            entry.get("description", ""),
            entry.get("applied_at") or "—",
        )
    for entry in state.get("pending", []):
        table.add_row(
            entry["id"],
            "[yellow]pending[/yellow]",
            entry.get("description", ""),
            "—",
        )
    console.print(table)

    applied_n = len(state.get("applied", []))
    pending_n = len(state.get("pending", []))
    console.print(f"{applied_n} applied, {pending_n} pending")


def _validate_credentials(ctx: typer.Context, json_output: bool) -> str | None:
    """Validate EODHD credentials (sole provider after slice 152)."""
    settings = ctx.obj["settings"]
    if not settings.eodhd_api_key:
        print_error(
            "MT_EODHD_API_KEY not configured.",
            json_mode=json_output,
        )
        raise typer.Exit(1)
    return settings.eodhd_api_key


def _create_timescale_db(ctx: typer.Context, conninfo: str | None = None):
    """Create TimescaleMinuteDataDB, defaulting to settings timescale_db_url.

    ``conninfo`` lets a DDL command pass the maintenance URL explicitly
    (slice 913 D4) without changing the default for the many read paths.
    """
    from manta_trading.market.timescale_minute_db import TimescaleMinuteDataDB

    if conninfo:
        return TimescaleMinuteDataDB(conninfo=conninfo)

    settings = ctx.obj["settings"]
    if not settings.timescale_db_url:
        print_error(
            "MT_TIMESCALE_DB_URL not configured. "
            "Set the environment variable or add it to your .env file.",
            json_mode=False,
        )
        raise typer.Exit(1)

    return TimescaleMinuteDataDB(conninfo=settings.timescale_db_url)


def _resolve_url_or_exit(
    ctx: typer.Context,
    database: Database,
    credential: Credential,
    *,
    exit_code: int = 1,
) -> str:
    """Resolve one database URL, or print the missing variable and exit
    ``exit_code`` (1 unless the command's exit table says otherwise)."""
    try:
        return resolve_database_url(ctx.obj["settings"], database, credential)
    except DatabaseNotConfiguredError as exc:
        # Handled: a configuration error, reported as one line (923 D2).
        print_error(str(exc), json_mode=False)
        raise typer.Exit(exit_code) from None


@contextmanager
def _routed_db(
    ctx: typer.Context, database: Database, credential: Credential
) -> Iterator[tuple[TimescaleMinuteDataDB, str]]:
    """Open the DB wrapper on ``database`` as ``credential``; yield it and its variable.

    Always passes ``conninfo``, so a track-routed command never reaches the
    factory's primary default (923 "Factory contract"). Process-boundary
    handler: a connection failure or a misroute refusal becomes one line and
    exit 1 instead of a traceback. Both surface before any DDL runs, because
    the pool opens lazily and the guard's SELECT is the first statement.
    """
    from psycopg import OperationalError
    from psycopg_pool import PoolTimeout

    url = _resolve_url_or_exit(ctx, database, credential)
    env_var = env_var_for(database, credential)
    try:
        db = _create_timescale_db(ctx, conninfo=url)
        try:
            yield db, env_var
        finally:
            db.close()
    except (PoolTimeout, OperationalError) as exc:
        print_error(
            f"could not connect to the {database} database ({env_var}): {exc}",
            json_mode=False,
        )
        raise typer.Exit(1) from None
    except LedgerMisrouteError as exc:
        print_error(str(exc), json_mode=False)
        raise typer.Exit(1) from None


def _apply_track(
    db: TimescaleMinuteDataDB, database: Database, track: str, env_var: str
) -> list[str]:
    """Run the misroute guard (923 D5), then apply the track's migrations."""
    db.check_ledger_belongs(database, track, env_var)
    return db.apply_schema_migrations(TRACKS[track])


# ---------------------------------------------------------------------------
# Instrument registry commands
# ---------------------------------------------------------------------------


def _create_instrument_registry(ctx: typer.Context):
    """Create InstrumentRegistry from settings timescale_db_url."""
    from manta_trading.data.base.instrument_registry import InstrumentRegistry

    settings = ctx.obj["settings"]
    if not settings.timescale_db_url:
        print_error(
            "MT_TIMESCALE_DB_URL not configured. "
            "Set the environment variable or add it to your .env file.",
            json_mode=False,
        )
        raise typer.Exit(1)

    return InstrumentRegistry(conninfo=settings.timescale_db_url)


@instruments_app.command("list")
def instruments_list(
    ctx: typer.Context,
    venue: str | None = typer.Option(None, "--venue", help="Filter by venue"),
    asset_class: str | None = typer.Option(
        None, "--asset-class", help="Filter by asset class"
    ),
    inactive: bool = typer.Option(
        False, "--inactive", help="Include inactive instruments"
    ),
    json_output: bool = typer.Option(False, "--json", help="Output as JSON"),
) -> None:
    """List registered instruments."""
    registry = _create_instrument_registry(ctx)
    try:
        instruments = registry.list_instruments(
            venue=venue,
            asset_class=asset_class,
            active_only=not inactive,
        )

        if json_output:
            data = [
                {
                    "instrument_id": i.instrument_id,
                    "symbol": i.symbol,
                    "canonical_id": i.canonical_id,
                    "venue": i.venue,
                    "asset_class": i.asset_class,
                    "listed": not i.delisted_at_eodhd and i.delisted_date is None,
                }
                for i in instruments
            ]
            print_result(data, json_mode=True)
            return

        table = make_table(
            "Instruments",
            [
                ("Symbol", "bold"),
                ("Canonical ID", ""),
                ("Venue", ""),
                ("Asset Class", ""),
                ("Listed", ""),
            ],
        )
        for inst in instruments:
            table.add_row(
                inst.symbol,
                inst.canonical_id,
                inst.venue,
                inst.asset_class,
                "yes" if (not inst.delisted_at_eodhd and inst.delisted_date is None) else "no",
            )
        print_result(table, json_mode=False)
        print_result(f"\n{len(instruments)} instrument(s)", json_mode=False)

    finally:
        registry.close()


# ---------------------------------------------------------------------------
# Calendar commands
# ---------------------------------------------------------------------------


def _get_timescale_url(ctx: typer.Context) -> str:
    """Return timescale_db_url from settings, failing explicitly if missing."""
    settings = ctx.obj["settings"]
    if not settings.timescale_db_url:
        print_error(
            "MT_TIMESCALE_DB_URL not configured. "
            "Set the environment variable or add it to your .env file.",
            json_mode=False,
        )
        raise typer.Exit(1)
    return settings.timescale_db_url


def _get_maintenance_url(ctx: typer.Context, *, exit_code: int = 1) -> str:
    """Return the maintenance (DDL) URL, failing explicitly if missing.

    Slice 913 D4. Schema and maintenance commands run as the migration role;
    the daemon, API, and read paths run as the DML-only application role.

    **There is deliberately no fallback to** ``timescale_db_url``. Falling back
    would mean a machine configured only with the application credential
    silently attempts DDL as the application role — restoring the
    single-credential coupling this slice exists to remove, and turning a
    clear configuration error into a confusing privilege error at a random
    point mid-migration. Fail loudly, naming the variable to set.
    """
    return _resolve_url_or_exit(
        ctx, Database.PRIMARY, Credential.MAINTENANCE, exit_code=exit_code
    )


@instruments_app.command("update")
def instruments_update(
    ctx: typer.Context,
    dry_run: bool = typer.Option(
        False,
        "--dry-run",
        help="Decide everything, print the report, write nothing (no pass_runs row).",
    ),
) -> None:
    """Update instruments from EODHD's symbol lists (slice 176).

    Separates tickers EODHD has handed to a new company, adds new listings,
    marks delistings and relistings, and refreshes names. The daily pass runs
    the same update first, once a run has completed. Exit 0 when the run is
    COMPLETE, 1 for any other outcome, 2 when another update holds the run lock.
    """
    from manta_trading.cli.commands.symbol_list import run_instruments_update

    settings = ctx.obj["settings"]
    if not settings.timescale_db_url:
        print_error("MT_TIMESCALE_DB_URL not configured", json_mode=False)
        raise typer.Exit(1)
    api_key = _validate_credentials(ctx, False)
    assert api_key is not None
    raise typer.Exit(run_instruments_update(settings, api_key, dry_run=dry_run))


@instruments_app.command("rebuild")
def instruments_rebuild(
    ctx: typer.Context,
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Fetch and count without DB mutation"
    ),
    only_finnhub: bool = typer.Option(
        False, "--only-finnhub", help="Run the Finnhub IPO-date enrichment"
    ),
    json_output: bool = typer.Option(False, "--json", help="Emit JSON summary"),
) -> None:
    """Enrich instruments from Finnhub (the EODHD rebuild is gone, slice 176).

    Only ``--only-finnhub`` does anything. Inserts, delistings and names come
    from ``mt data instruments update``. No row is ever deleted.
    """
    from manta_trading.data.universe.rebuild import run_rebuild

    if not only_finnhub:
        print_error(
            "`instruments rebuild` no longer rebuilds from EODHD and changed "
            "nothing; run `mt data instruments update`. For the Finnhub "
            "enrichment pass --only-finnhub.",
            json_mode=json_output,
        )
        raise typer.Exit(2)

    settings = ctx.obj["settings"]
    if not settings.timescale_db_url:
        print_error("MT_TIMESCALE_DB_URL not configured", json_mode=json_output)
        raise typer.Exit(1)
    finnhub_key = settings.finnhub_api_key or ""
    if not finnhub_key:
        print_error("MT_FINNHUB_API_KEY not configured", json_mode=json_output)
        raise typer.Exit(1)

    summary = asyncio.run(
        run_rebuild(
            db_url=settings.timescale_db_url,
            dry_run=dry_run,
            finnhub_api_key=finnhub_key,
        )
    )

    if json_output:
        print_result(summary, json_mode=True)
        return

    table = make_table(
        "Finnhub Enrichment Summary",
        [("Metric", ""), ("Count", "")],
    )
    for key in (
        "finnhub_populated", "finnhub_not_found", "finnhub_errors", "non_us_left",
    ):
        table.add_row(key, str(summary.get(key, 0)))
    print_result(table, json_mode=False)


@restore_app.command("assess")
def restore_assess(
    ctx: typer.Context,
    json_output: bool = typer.Option(False, "--json", help="Emit JSON summary"),
) -> None:
    """Report metadata damage from the 2026-08-04 truncation. Read-only.

    Issues no writes. Run this before ``mt data restore run`` and after, to
    confirm what changed.
    """
    import psycopg

    from manta_trading.data.quality.restore_metadata import assess

    settings = ctx.obj["settings"]
    if not settings.timescale_db_url:
        print_error("MT_TIMESCALE_DB_URL not configured", json_mode=json_output)
        raise typer.Exit(1)

    with psycopg.connect(
        str(settings.timescale_db_url), autocommit=True, connect_timeout=15
    ) as conn:
        conn.execute("SET statement_timeout = '120s'")
        state = assess(conn)

    if json_output:
        print_result(
            {
                "bars_intact": state.bars_intact,
                "needs_restore": state.needs_restore,
                "missing_migrations": state.missing_migrations,
                "missing_caggs": state.missing_caggs,
                "tables": {s.name: s.rows for s in state.preserved + state.truncated},
            },
            json_mode=True,
        )
        return

    print_result(state.describe(), json_mode=False)
    if not state.bars_intact:
        print_error(
            "preserved tables are EMPTY — this is not the damaged database",
            json_mode=False,
        )
        raise typer.Exit(1)
    print_result(
        f"\nbars_intact={state.bars_intact}  needs_restore={state.needs_restore}",
        json_mode=False,
    )


@restore_app.command("run")
def restore_run(
    ctx: typer.Context,
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Assess and report without writing"
    ),
    json_output: bool = typer.Option(False, "--json", help="Emit JSON summary"),
) -> None:
    """Replay the migrations the incident removed, recreating missing caggs.

    Never deletes: every step is an upsert or an ``IF NOT EXISTS`` DDL replay,
    so this is safe to re-run and safe to interrupt. Refuses outright if the
    preserved tables are empty, which would mean the URL points somewhere other
    than the damaged database.

    Data steps that follow this one are ordinary commands, run in this order:

      1. ``mt data instruments update``    (repopulates instruments)
      2. ``mt data ca update``             (splits + dividends)
      3. ``mt data universes refresh``     (index membership)

    ``data_gaps`` needs no step — the daemon reseeds it on its next cycle.
    """
    from psycopg_pool import ConnectionPool

    from manta_trading.data.quality.restore_metadata import (
        RestoreRefused,
        restore,
    )

    # A dry run assesses and returns before writing, so it stays on the
    # application URL; a real restore replays migrations and needs the
    # migration role (913 D4).
    conninfo = _get_timescale_url(ctx) if dry_run else _get_maintenance_url(ctx)

    try:
        with ConnectionPool(str(conninfo), min_size=1, max_size=2) as pool:
            summary = restore(pool, dry_run=dry_run)
    except RestoreRefused as exc:
        print_error(str(exc), json_mode=json_output)
        raise typer.Exit(1) from exc

    if json_output:
        print_result(summary, json_mode=True)
        return

    print_result(str(summary["assessment"]), json_mode=False)
    if dry_run:
        print_result("\n[dry-run] no writes issued", json_mode=False)
        return
    print_result(f"\nsteps: {summary['steps']}", json_mode=False)
    print_result(f"\n--- after ---\n{summary['after']}", json_mode=False)
    print_result(
        "\nNext, in order:\n"
        "  mt data instruments update\n"
        "  mt data ca update\n"
        "  mt data universes refresh",
        json_mode=False,
    )


@instruments_app.command("populate-delisted-dates")
def instruments_populate_delisted_dates(
    ctx: typer.Context,
    dry_run: bool = typer.Option(False, "--dry-run", help="Fetch and parse but skip DB writes."),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Print per-symbol progress."),
) -> None:
    """Populate delisted_date for all delisted instruments via EODHD last-bar fetch.

    Fetches 1 EOD bar per symbol (1 credit each) for every instrument where
    delisted_at_eodhd=true and delisted_date IS NULL.
    """
    import httpx
    import psycopg

    from manta_trading.data.acquisition.daemon.runner import QUOTA_BUCKET_VAR
    from manta_trading.data.acquisition.quota import QuotaBucket
    from manta_trading.data.universe.populate_delisted_dates import populate_delisted_dates

    settings = ctx.obj["settings"]

    if not settings.timescale_db_url:
        print_error("MT_TIMESCALE_DB_URL not configured.", json_mode=False)
        raise typer.Exit(1)

    api_key = _validate_credentials(ctx, False)
    if api_key is None:
        raise typer.Exit(1)

    bucket = QuotaBucket()
    token = QUOTA_BUCKET_VAR.set(bucket)

    def _on_progress(processed: int, total: int, sym: str, last_bar_date) -> None:
        if not verbose:
            return
        if last_bar_date is None:
            typer.echo(f"{sym}: EMPTY")
        else:
            typer.echo(f"{sym}: {last_bar_date}")

    try:
        with (
            psycopg.connect(str(settings.timescale_db_url)) as conn,
            httpx.Client(timeout=30.0) as http,
        ):
            report = populate_delisted_dates(
                conn,
                http,
                api_key=api_key,
                dry_run=dry_run,
                on_progress=_on_progress,
            )
    finally:
        QUOTA_BUCKET_VAR.reset(token)

    if dry_run:
        typer.echo(
            f"DRY RUN — would update={report.total - report.skipped_empty - report.error_count} "
            f"skipped_empty={report.skipped_empty} errors={report.error_count}"
        )
    else:
        typer.echo(
            f"Done. updated={report.updated} skipped_empty={report.skipped_empty} "
            f"errors={report.error_count}"
        )

    if report.error_count > 0:
        raise typer.Exit(code=1)


@calendars_app.command("list")
def calendars_list(
    ctx: typer.Context,
    json_output: bool = typer.Option(False, "--json", help="Output as JSON"),
) -> None:
    """Show registered trading calendars."""
    import psycopg
    from psycopg.rows import dict_row as psycopg_dict_row

    from manta_trading.market.calendar_days import CALENDARS_LIST_SQL

    conninfo = _get_timescale_url(ctx)

    with psycopg.connect(conninfo) as conn:
        with conn.cursor(row_factory=psycopg_dict_row) as cur:
            cur.execute(CALENDARS_LIST_SQL)
            rows = cur.fetchall()

    if json_output:
        data = [
            {
                "calendar_id": r["calendar_id"],
                "calendar_name": r["calendar_name"],
                "timezone": r["timezone"],
                "market_open": str(r["market_open_time"]),
                "market_close": str(r["market_close_time"]),
                "has_extended_hours": r["has_extended_hours"],
                "extended_open": str(r["extended_open_time"]) if r["extended_open_time"] else None,
                "extended_close": str(r["extended_close_time"]) if r["extended_close_time"] else None,
                "holidays_seeded_through": r["holidays_seeded_through"].isoformat(),
            }
            for r in rows
        ]
        print_result(data, json_mode=True)
        return

    table = make_table(
        "Trading Calendars",
        [
            ("Calendar ID", "bold"),
            ("Name", ""),
            ("Timezone", ""),
            ("Market Hours", ""),
            ("ETH Hours", ""),
            ("ETH", ""),
            ("Holidays Through", ""),
        ],
    )
    for r in rows:
        market_hours = f"{r['market_open_time']}-{r['market_close_time']}"
        eth_hours = (
            f"{r['extended_open_time']}-{r['extended_close_time']}"
            if r["has_extended_hours"]
            else "N/A"
        )
        table.add_row(
            r["calendar_id"],
            r["calendar_name"],
            r["timezone"],
            market_hours,
            eth_hours,
            "yes" if r["has_extended_hours"] else "no",
            r["holidays_seeded_through"].isoformat(),
        )
    print_result(table, json_mode=False)
    print_result(f"\n{len(rows)} calendar(s)", json_mode=False)


@calendars_app.command("holidays")
def calendars_holidays(
    ctx: typer.Context,
    calendar: str = typer.Option(..., "--calendar", help="Calendar ID (e.g. NYSE)"),
    year: int = typer.Option(
        None, "--year", help="Year (default: current year)"
    ),
    json_output: bool = typer.Option(False, "--json", help="Output as JSON"),
) -> None:
    """Show holidays for a trading calendar."""
    from datetime import date as date_cls

    from manta_trading.data.base.trading_calendar import TradingCalendar

    if year is None:
        year = date_cls.today().year

    conninfo = _get_timescale_url(ctx)
    cal = TradingCalendar(calendar, conninfo)
    try:
        holidays = cal.get_holidays(year)

        if json_output:
            data = [
                {
                    "date": str(h.holiday_date),
                    "name": h.holiday_name,
                    "market_status": h.market_status.value,
                    "early_close_time": str(h.early_close_time) if h.early_close_time else None,
                    "late_open_time": str(h.late_open_time) if h.late_open_time else None,
                }
                for h in holidays
            ]
            print_result(data, json_mode=True)
            return

        table = make_table(
            f"{calendar} Holidays ({year})",
            [
                ("Date", "bold"),
                ("Holiday", ""),
                ("Status", ""),
                ("Early Close", ""),
                ("Late Open", ""),
            ],
        )
        for h in holidays:
            table.add_row(
                str(h.holiday_date),
                h.holiday_name,
                h.market_status.value,
                str(h.early_close_time) if h.early_close_time else "-",
                str(h.late_open_time) if h.late_open_time else "-",
            )
        print_result(table, json_mode=False)
        print_result(f"\n{len(holidays)} holiday(s)", json_mode=False)

    finally:
        cal.close()


# ---------------------------------------------------------------------------
# mt data status — slice 147
# ---------------------------------------------------------------------------

_VALID_HEALTH_VALUES = {"OK", "GAPS", "STALE", "FAILED"}

_DEFAULT_HEALTH_FILTER = "GAPS,STALE,FAILED"
"""What --detail shows when --health is not given: everything but OK.

Named rather than repeated as a literal in the option default and the help
text, which is how the two drift apart."""


@data_app.command("status")
def data_status(
    ctx: typer.Context,
    symbol: str | None = typer.Option(
        None, "--symbol", help="Show detail view for a single symbol."
    ),
    json_output: bool = typer.Option(
        False, "--json", help="Emit JSON instead of Rich table."
    ),
    health_opt: str | None = typer.Option(
        None,
        "--health",
        help=(
            "Comma-separated health values to show (OK,GAPS,STALE,FAILED). "
            f"Implies --detail; defaults to {_DEFAULT_HEALTH_FILTER}."
        ),
    ),
    daily: bool = typer.Option(False, "--daily", help="Show daily rows only."),
    minute: bool = typer.Option(False, "--minute", help="Show minute rows only."),
    all_rows: bool = typer.Option(
        False, "--all", help="Show all rows including OK (overrides --health)."
    ),
    detail: bool = typer.Option(
        False, "--detail", help="Show the per-symbol table (the default until 922)."
    ),
) -> None:
    """Summarise data health, or show the per-symbol table with --detail.

    With no options this prints the source freshness block and the health
    footer — the question "is the data current" answered without scrolling
    past 12,000 rows to find out. Slice 922 made that the default because the
    table was what an operator got for asking the simplest question.

    Any of --symbol, --health, --daily, --minute, --all, --json or --detail
    prints the table: asking for a filter is asking for rows.

    Results are grouped into separate tables: daily first, then minute.
    Use --symbol for detail + gap listing. Use --json for machine-readable
    output.
    """
    from datetime import UTC, datetime

    from rich.console import Console

    from manta_trading.cli.commands.overview import read_source_freshness
    from manta_trading.cli.rendering.overview import render_status_sources
    from manta_trading.cli.rendering.status_table import (
        HealthStatus,
        StatusReport,
        render_auto_extend_notice,
        render_coverage_notice,
        render_status_detail,
        render_status_footer,
        render_status_summary,
        status_report_to_json,
    )
    from manta_trading.data.maintenance.auto_extend import maybe_extend_trading_sessions
    from manta_trading.data.maintenance.status_queries import (
        fetch_all_health_counts_with_freshness,
        fetch_gap_status_counts,
        fetch_status_rows,
        fetch_status_rows_with_freshness,
        fetch_symbol_gaps,
    )

    settings = ctx.obj["settings"]
    if not settings.timescale_db_url:
        print_error("MT_TIMESCALE_DB_URL not configured.", json_mode=json_output)
        raise typer.Exit(_EXIT_PREFLIGHT_FAILED)

    # Resolve health filter.
    if all_rows:
        health_filter: list[str] | None = None
    else:
        requested = health_opt if health_opt is not None else _DEFAULT_HEALTH_FILTER
        raw_health = [h.strip().upper() for h in requested.split(",") if h.strip()]
        invalid = [h for h in raw_health if h not in _VALID_HEALTH_VALUES]
        if invalid:
            print_error(
                f"Invalid health values: {', '.join(invalid)}. "
                f"Valid: {', '.join(sorted(_VALID_HEALTH_VALUES))}",
                json_mode=json_output,
            )
            raise typer.BadParameter(f"Invalid health: {invalid}")
        health_filter = raw_health

    # Slice 922: asking for a filter is asking for rows. With none given,
    # the default is the summary.
    wants_table = bool(
        detail
        or symbol
        or json_output
        or all_rows
        or daily
        or minute
        or health_opt is not None
    )

    # Resolve granularity filter from --daily / --minute flags.
    if daily and minute:
        granularity_filter: str | None = None  # both → no filter
    elif daily:
        granularity_filter = "daily"
    elif minute:
        granularity_filter = "minute"
    else:
        granularity_filter = None  # default: both

    import psycopg as _psycopg

    def _conn_factory():
        return _psycopg.connect(settings.timescale_db_url)

    # Auto-extend fires on every status invocation (bypass_gate — cheap MAX query).
    auto_result = maybe_extend_trading_sessions(_conn_factory, bypass_gate=True)

    with _conn_factory() as conn:
        # The summary needs no rows: it prints counts and freshness, and the
        # non-OK filter would materialise thousands of 11-column rows only to
        # discard them. Freshness then comes from the health-count fetch,
        # which reads through the same guarded accessor (922 review F002).
        if wants_table:
            # Freshness comes from the row fetch; the health-count fetch
            # re-asserts against slice 168's TTL verdict cache, so one guard
            # result describes both and the second probe stays cheap.
            status_rows, coverage = fetch_status_rows_with_freshness(
                conn,
                symbol=symbol,
                health_filter=health_filter,
                granularity=granularity_filter,
            )
            health_counts, _ = fetch_all_health_counts_with_freshness(conn)
        else:
            status_rows = []
            health_counts, coverage = fetch_all_health_counts_with_freshness(conn)
        # Slice 922: gap_count now reports OPEN gaps only, so the footer
        # shows what the rest of the gap table holds — a backlog still being
        # worked reads nothing like one the provider has already closed.
        gap_status_counts = fetch_gap_status_counts(conn)
        gaps = fetch_symbol_gaps(conn, symbol) if symbol else []
        # The summary's SOURCES block, read from the same connection as the
        # counts so the two describe one instant.
        sources = read_source_freshness(conn) if not wants_table else []


    # A no-row result is exactly when a stale-coverage verdict matters most: it
    # may be *why* the rows look absent. Both empty paths carry it rather than
    # reporting "no data" as though it were established fact.
    def _emit_empty(msg: str, **extra: object) -> None:
        if json_output:
            import json as _json

            payload: dict[str, object] = {"message": msg, **extra}
            if coverage is not None:
                # Nested, matching status_report_to_json's shape: a consumer
                # reads coverage.is_stale on both the empty and populated
                # paths rather than two spellings of one signal (review F003).
                payload["coverage"] = {"is_stale": coverage.is_stale}
            print(_json.dumps(payload))
            return
        notice = render_coverage_notice(coverage)
        if notice:
            Console().print(notice)
        print_result(msg, json_mode=False)

    # Empty-universe path. Gated on the unfiltered health counts, not on the
    # fetched rows: the default summary filters to GAPS,STALE,FAILED, so a
    # fully healthy registry has no rows and used to be reported as no
    # registry at all — and exited before printing the summary it was asked
    # for (922 review F002).
    if sum(health_counts.values()) == 0 and symbol is None:
        _emit_empty(
            "No instruments found. Run `mt data instruments update` to populate the registry."
        )
        raise typer.Exit(0)

    # Unknown symbol / no-match path.
    if not status_rows and symbol is not None:
        # Check whether the symbol exists at all (unfiltered) to give a precise message.
        with _conn_factory() as conn:
            unfiltered = fetch_status_rows(conn, symbol=symbol, health_filter=None, granularity=None)
        if unfiltered:
            # Symbol exists but no rows match the current health/granularity filter.
            applied = []
            if health_filter:
                applied.append(f"health={','.join(health_filter)}")
            if granularity_filter:
                applied.append(f"granularity={granularity_filter}")
            filter_desc = " and ".join(applied) or "current filters"
            msg = f"No rows for {symbol} matching {filter_desc}."
        else:
            msg = (
                f"No data_status row for {symbol}. "
                "Is the symbol in the instruments registry?"
            )
        _emit_empty(msg, symbol=symbol)
        raise typer.Exit(0)

    report = StatusReport(
        scope="symbol" if symbol else "all",
        symbol=symbol,
        rows=status_rows,
        gaps=gaps,
        auto_extend=auto_result,
        summary=health_counts,
        coverage=coverage,
        gap_status_counts=gap_status_counts,
    )

    if json_output:
        print(status_report_to_json(report))
        return

    console = Console()

    # Above the tables, not in the footer: stale coverage understates the very
    # numbers below it, so it has to be read before them. Reports, never
    # refuses (slice 167 D3a) — exit code stays 0.
    coverage_notice = render_coverage_notice(coverage)
    if coverage_notice:
        console.print(coverage_notice)

    if not wants_table:
        # Slice 922: the default. Source freshness plus the footer answers
        # "is the data current" without scrolling past 12,000 rows.
        console.print(render_status_sources(sources, now=datetime.now(UTC)))
        console.print(render_status_footer(report, all_rows=all_rows))
        notice = render_auto_extend_notice(auto_result)
        if notice:
            console.print(notice)
        return

    if symbol:
        for renderable in render_status_detail(report):
            console.print(renderable)
    else:
        for tbl in render_status_summary(report):
            console.print(tbl)

    console.print(render_status_footer(report, all_rows=all_rows))

    notice = render_auto_extend_notice(auto_result)
    if notice:
        console.print(notice)


# ---------------------------------------------------------------------------
# Horizon maintenance command (slice 144)
# ---------------------------------------------------------------------------

_EXIT_HORIZON_WARN: int = 4


@data_app.command("extend")
def data_extend(
    ctx: typer.Context,
    calendar: str | None = typer.Option(
        None,
        "--calendar",
        help=(
            "Calendar ID to extend (e.g. NYSE). "
            "Defaults to all calendars in trading_calendars."
        ),
    ),
    strict: bool = typer.Option(
        False,
        "--strict",
        help=(
            "Exit non-zero if any calendar's MAX(session_date) is within "
            "TRADING_SESSIONS_HORIZON_WARN_DAYS days of today after extension."
        ),
    ),
) -> None:
    """Extend the trading_sessions horizon for one or all calendars.

    Populates trading_sessions rows from MAX(session_date)+1 through
    current_year + TRADING_SESSIONS_EXTENSION_YEARS, clamped to each
    calendar's holidays_seeded_through (slice 221 D6); a clamped calendar's
    line says to seed the next year's schedule. Idempotent: re-running
    a fully extended calendar reports 0 inserted / 0 updated.

    Exit codes:
      0   success (horizon healthy, or strict not requested)
      1   MT_TIMESCALE_URL not configured
      4   --strict: one or more calendars has horizon < today + 90 days
    """
    from datetime import date, datetime, timedelta

    from psycopg_pool import ConnectionPool

    from manta_trading.constants import (
        TRADING_SESSIONS_EXTENSION_YEARS,
        TRADING_SESSIONS_HORIZON_WARN_DAYS,
    )
    from manta_trading.data.base.session_extension import (
        extend_calendar_sessions,
        holiday_bound_message,
        session_horizon,
    )

    settings = ctx.obj["settings"]
    if not settings.timescale_db_url:
        print_error("MT_TIMESCALE_URL not configured.", json_mode=False)
        raise typer.Exit(_EXIT_PREFLIGHT_FAILED)

    current_year = datetime.now().year
    end_date = date(current_year + TRADING_SESSIONS_EXTENSION_YEARS, 12, 31)
    today = date.today()
    warn_cutoff = today + timedelta(days=TRADING_SESSIONS_HORIZON_WARN_DAYS)

    total_inserted = 0
    horizon_warnings: list[str] = []

    with ConnectionPool(settings.timescale_db_url, min_size=1, max_size=2, open=True) as pool:
        with pool.connection() as conn:
            with conn.cursor() as cur:
                if calendar:
                    cur.execute(
                        "SELECT calendar_id FROM trading_calendars "
                        "WHERE calendar_id = %s",
                        (calendar,),
                    )
                else:
                    cur.execute("SELECT calendar_id FROM trading_calendars")
                calendar_ids: list[str] = [row[0] for row in cur.fetchall()]

        if not calendar_ids:
            label = f"'{calendar}'" if calendar else "any"
            print_error(f"No calendar found matching {label}.", json_mode=False)
            raise typer.Exit(_EXIT_PREFLIGHT_FAILED)

        for cal_id in calendar_ids:
            with pool.connection() as conn:
                max_date = session_horizon(conn, cal_id)
                start_date = (
                    max_date + timedelta(days=1)
                    if max_date
                    else date(current_year, 1, 1)
                )
                extension = extend_calendar_sessions(
                    conn, cal_id, start=start_date, end=end_date
                )
                conn.commit()
            total_inserted += extension.rows_upserted

            new_max = extension.horizon_after
            bound = extension.holidays_seeded_through
            if extension.clamped_by_holiday_bound:
                line = holiday_bound_message(cal_id, new_max, bound)
            else:
                line = (
                    f"{cal_id}: horizon {new_max} — holidays seeded through {bound}"
                )
            print_result(line, json_mode=False)

            if new_max is None or new_max < warn_cutoff:
                days_remaining = (new_max - today).days if new_max else 0
                horizon_warnings.append(
                    f"{cal_id}: horizon ends {new_max} ({days_remaining} days remaining)"
                )

    print_result(
        f"{total_inserted} sessions inserted, 0 updated.",
        json_mode=False,
    )

    if horizon_warnings and strict:
        for warning in horizon_warnings:
            print_error(f"Horizon warning: {warning}", json_mode=False)
        raise typer.Exit(_EXIT_HORIZON_WARN)


# ---------------------------------------------------------------------------
# mt data rechunk — slice 166 one-shot hypertable re-chunk maintenance
# ---------------------------------------------------------------------------

_EXIT_RECHUNK_FAILED: int = 2


@data_app.command("rechunk")
def data_rechunk(
    ctx: typer.Context,
    dry_run: bool = typer.Option(
        False,
        "--dry-run",
        help="Report the window plan and counts; mutate nothing.",
    ),
    table: RechunkTarget = typer.Option(
        RechunkTarget.MINUTE,
        "--table",
        help="Which hypertable to rewrite.",
    ),
) -> None:
    """Rewrite a hypertable's small chunks into its configured chunk interval.

    Two targets, both using the same driver (slices 166, 170):

      --table minute  minute_ohlcv, 4-hour chunks -> 7 days, ~1,175 windows
      --table daily   daily_ohlcv, 7-day chunks -> 70 days, ~118 windows

    One window per transaction; resumable and idempotent (window state is
    re-derived from the Timescale catalog each run). Pre-flight refuses to
    run unless the target's chunk-interval migration is applied (043 for
    minute, 050 for daily) and that family's background jobs are paused.

    OPERATOR: stop the data daemon and any `mt data pull` / gap-seeding
    processes before a real run. Each window transaction takes an EXCLUSIVE
    lock on the target table (writers block for that window's duration,
    readers are unaffected), so concurrent writers cannot lose rows — but
    they would stall repeatedly across every window.

    Pause only the target family's jobs. The minute jobs must keep running
    during a daily rewrite, or recent sessions read as missing.

    Exit codes:
      0   success (or dry run)
      1   MT_TIMESCALE_DB_URL not configured, or pre-flight refused
      2   a window cycle failed (failing window identified on stderr)
    """
    import psycopg as _psycopg

    from manta_trading.market.maintenance.rechunk import (
        PreflightError,
        RechunkError,
        run_rechunk,
    )

    # A dry run only reads chunk metadata; a real run takes an EXCLUSIVE lock
    # and calls drop_chunks/compress_chunk, so it needs the migration role
    # (913 D4).
    conninfo = _get_timescale_url(ctx) if dry_run else _get_maintenance_url(ctx)

    try:
        result = run_rechunk(conninfo, dry_run=dry_run, target=table)
    except PreflightError as exc:
        print_error(f"Pre-flight refused: {exc}", json_mode=False)
        raise typer.Exit(_EXIT_PREFLIGHT_FAILED) from exc
    except RechunkError as exc:
        print_error(f"Rechunk failed: {exc}", json_mode=False)
        raise typer.Exit(_EXIT_RECHUNK_FAILED) from exc
    except _psycopg.OperationalError as exc:
        print_error(f"Database unreachable: {exc}", json_mode=False)
        raise typer.Exit(_EXIT_PREFLIGHT_FAILED) from exc

    mode = "DRY RUN — no changes made" if result.dry_run else "complete"
    print_result(
        f"Rechunk {mode}: {result.total_windows} windows "
        f"({result.rewritten} rewritten, {result.compressed_only} compressed-only, "
        f"{result.skipped_uncompressed} skipped uncompressed, "
        f"{result.already_done} already done).",
        json_mode=False,
    )


# ---------------------------------------------------------------------------
# mt data daemon — slice 146 long-running daemon (T27)
# ---------------------------------------------------------------------------


MINUTE_SCOPE_REFUSED = (
    "The minute pass loads each session for all symbols, so it takes no "
    "--symbols or --list. Add --daily (without --minute) to run only the daily "
    "pass for these symbols."
)

MINUTE_RESET_REFUSED = (
    "--reset is for 1d only: a 1m pull rebuilds every session asked for, whatever "
    "its gaps are marked as."
)


@daemon_app.command("run")
def daemon_run(
    ctx: typer.Context,
    symbols_opt: str | None = typer.Option(
        None,
        "--symbols",
        help=(
            "Comma-separated symbols to process (implies --stop-when-done by "
            "default). Needs --daily alone: the minute pass loads whole sessions."
        ),
    ),
    list_name: str | None = typer.Option(
        None,
        "--list",
        help=(
            "Named list from symbol-lists.yaml (implies --stop-when-done by "
            "default). Needs --daily alone: the minute pass loads whole sessions."
        ),
    ),
    minute: bool = typer.Option(False, "--minute", help="Run minute cycles. (Default: both run if neither flag given.)"),
    daily: bool = typer.Option(False, "--daily", help="Run daily cycles. (Default: both run if neither flag given.)"),
    max_credits: int | None = typer.Option(
        None, "--max-credits", help="Exit after spending this many credits."
    ),
    daily_retry_minutes: int | None = typer.Option(
        None,
        "--daily-retry-minutes",
        help=(
            "How soon after a daily cycle ends the next may start. Lower "
            "resumes an interrupted pass sooner; higher costs fewer credits "
            "when the provider is failing, since each retry re-issues the bulk "
            "EOD call. Default: MT_DAILY_CYCLE_RETRY_MINUTES."
        ),
    ),
    stop_when_done: bool | None = typer.Option(
        None,
        "--stop-when-done/--forever",
        help=(
            "Exit when the scope has no actionable work. Default: True when "
            "--symbols/--list given, False otherwise. If a cycle is not due yet "
            "(e.g. daily before 00:30 UTC) and that granularity has not run "
            "this process, the command waits for it rather than exiting — "
            "'done' means no work remains, not that no cycle is due. "
            "Interrupt latency during that wait is up to 60s."
        ),
    ),
    config: Path | None = typer.Option(
        None,
        "--config",
        help="Path to symbol-lists.yaml (default: config/symbol-lists.yaml).",
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        "-v",
        help=(
            "Print one line per symbol of the daily pass and per session of the "
            "minute pass as it completes."
        ),
    ),
) -> None:
    """Run the long-running acquisition daemon.

    Loops indefinitely (or until scope is drained) running daily and minute
    cycles, plus a once-per-UTC-day bulk CA update.

    Use Ctrl-C or SIGTERM to exit cleanly.
    """
    import sys
    from datetime import timedelta
    from functools import partial

    from manta_trading.cli.commands._minute_pass import build_minute_pass
    from manta_trading.constants import CycleGranularity
    from manta_trading.data.acquisition.daemon.index_pass import (
        make_index_step_fn,
    )
    from manta_trading.data.acquisition.daemon.runner import (
        SCOPE_ALL_ACTIVE,
        Runner,
        RunnerConfig,
        make_ca_update_fn,
        make_price_check_fn,
    )
    from manta_trading.data.acquisition.quota import QuotaBucket
    from manta_trading.data.historical_minute.alpaca_trades import (
        AlpacaTradesError,
        build_trades_client,
    )
    from manta_trading.data.polygon_session import polygon_session

    settings = ctx.obj["settings"]

    scoped = symbols_opt is not None or list_name is not None
    if scoped and (minute or not daily):
        # Slice 180 D10: a session is loaded and published for all its symbols.
        print_error(MINUTE_SCOPE_REFUSED, json_mode=False)
        raise typer.Exit(1)

    # Resolve scope.
    symbols_list: list[str] | None = None
    if symbols_opt is not None:
        symbols_list = [s.strip() for s in symbols_opt.split(",") if s.strip()]
    elif list_name is not None:
        from manta_trading.data.lists import ListNotFoundError, resolve_list_merged

        cfg = _resolve_lists_config_path(config)
        try:
            symbols_list = resolve_list_merged(list_name, cfg)
        except ListNotFoundError as exc:
            print_error(str(exc), json_mode=False)
            raise typer.Exit(1)

    # Termination default: scoped → drain, global → run forever.
    if stop_when_done is None:
        terminate_when_drained = symbols_list is not None
    else:
        terminate_when_drained = stop_when_done

    # If neither --daily nor --minute given, run both. If one is given, run only that.
    if not daily and not minute:
        granularities: set[CycleGranularity] = set(CycleGranularity)
    else:
        granularities = set()
        if daily:
            granularities.add(CycleGranularity.DAILY)
        if minute:
            granularities.add(CycleGranularity.MINUTE)

    if daily_retry_minutes is not None and not 0 < daily_retry_minutes <= 24 * 60:
        print_error(
            "--daily-retry-minutes must be between 1 and 1440.", json_mode=False
        )
        raise typer.Exit(1)
    retry_interval = (
        timedelta(minutes=daily_retry_minutes)
        if daily_retry_minutes is not None
        else settings.daily_cycle_retry_interval
    )

    config_obj = RunnerConfig(
        scope=tuple(symbols_list) if symbols_list is not None else SCOPE_ALL_ACTIVE,
        granularities=frozenset(granularities),
        max_credits=max_credits,
        terminate_when_drained=terminate_when_drained,
        daily_retry_interval=retry_interval,
    )

    if not settings.timescale_db_url:
        print_error("MT_TIMESCALE_DB_URL is not set.", json_mode=False)
        raise typer.Exit(1)

    if CycleGranularity.DAILY in granularities and not settings.polygon_api_key:
        print_error("MT_POLYGON_API_KEY is not set.", json_mode=False)
        raise typer.Exit(1)

    trades_client = None
    if CycleGranularity.MINUTE in granularities:
        try:
            trades_client = build_trades_client(
                settings.alpaca_api_key, settings.alpaca_api_secret
            )
        except AlpacaTradesError as exc:
            print_error(str(exc), json_mode=False)
            raise typer.Exit(1) from None

    import psycopg

    def _conn_factory() -> psycopg.Connection:
        return psycopg.connect(settings.timescale_db_url)

    def on_symbol_cb(sym: str, outcome: str, recent_end: "datetime | None", oldest_end: "datetime | None", n: int) -> None:
        from datetime import datetime as _dt
        ts = _dt.now().strftime("%Y%m%d-%H:%M:%S")
        if recent_end is not None and oldest_end is not None:
            window = f"  {oldest_end.strftime('%Y%m%d')} - {recent_end.strftime('%Y%m%d')}  ({n} chunk{'s' if n != 1 else ''})"
        elif n == 0:
            window = "  (current)"
        else:
            window = ""
        print(f"{sym:<12} {outcome:<17} {ts}{window}")

    on_symbol_cb = on_symbol_cb if verbose else None

    from manta_trading.data.acquisition.daemon.daily import run_daily_cycle as _rdc

    def _daily_cycle(**kwargs):  # type: ignore[no-untyped-def]
        return _rdc(**kwargs, on_symbol=on_symbol_cb)

    # Slice 922, Decision 3: only an all-active cycle writes a pass_runs row.
    # A --symbols invocation is the operator poking at a few tickers, not the
    # universe walk `mt data overview` reports on, so it records nothing.
    pass_run_recorder, pass_run_pool = (
        (None, None)
        if config_obj.is_explicit_scope()
        else make_pass_run_recorder(settings)
    )

    minute_pass = trades_client and build_minute_pass(
        settings, trades_client, pass_run_recorder, verbose=verbose
    )

    bucket = QuotaBucket()
    runner = Runner(
        config_obj,
        bucket,
        _conn_factory,
        run_ca_update=make_ca_update_fn(settings),
        # Every index and every symbol in turn, so only in a pass over all of them.
        run_index_step=(
            None
            if config_obj.is_explicit_scope()
            else make_index_step_fn(str(settings.timescale_db_url))
        ),
        run_price_check=(
            None if config_obj.is_explicit_scope() else make_price_check_fn(settings)
        ),
        run_daily_cycle=_daily_cycle if verbose else None,
        run_minute_cycle=minute_pass.run if minute_pass else None,
        pass_run_recorder=pass_run_recorder,
        run_symbol_list_update=symbol_list_hook(
            settings,
            pass_run_recorder,
            pass_run_pool,
            all_active=not config_obj.is_explicit_scope(),
        ),
        open_polygon=partial(
            polygon_session, str(settings.timescale_db_url), settings.polygon_api_key
        ),
    )

    from manta_trading.data.maintenance.auto_extend import maybe_extend_trading_sessions
    runner.register_idle_hook(
        lambda: maybe_extend_trading_sessions(_conn_factory)
    )

    try:
        exit_code = runner.start()
    finally:
        # The --forever shape never gets here, but --stop-when-done does, and
        # leaving the pool's background workers to interpreter exit made that
        # path's shutdown nondeterministic (922 review F009).
        if pass_run_pool is not None:
            pass_run_pool.close()
    sys.exit(exit_code)




# ---------------------------------------------------------------------------
# mt data lists — slice 146 named-symbol-list CLI
# ---------------------------------------------------------------------------


def _resolve_lists_config_path(override: Path | None) -> Path:
    """Return the symbol-lists config path, defaulting to project relative."""
    return override if override is not None else _DEFAULT_LISTS_CONFIG


@lists_app.command("ls")
def lists_ls(
    ctx: typer.Context,
    config: Path = typer.Option(
        None,
        "--config",
        help="Path to symbol-lists.yaml (default: config/symbol-lists.yaml).",
    ),
) -> None:
    """List defined symbol lists with member counts."""
    from manta_trading.data.lists import ListsConfigError, load_lists_merged

    json_output = ctx.obj.get("json_output", False) if ctx.obj else False
    cfg = _resolve_lists_config_path(config)
    try:
        lists = load_lists_merged(cfg)
    except ListsConfigError as exc:
        print_error(str(exc), json_mode=json_output)
        raise typer.Exit(1)

    if json_output:
        print_result(
            {name: {"count": len(symbols)} for name, symbols in lists.items()},
            json_mode=True,
        )
        return

    table = make_table(
        f"Symbol lists ({cfg})",
        [("Name", "cyan"), ("Count", "green")],
    )
    for name, symbols in sorted(lists.items()):
        table.add_row(name, str(len(symbols)))
    from rich import print as rprint

    rprint(table)


@lists_app.command("show")
def lists_show(
    ctx: typer.Context,
    name: str = typer.Argument(..., help="List name as defined in symbol-lists.yaml."),
    config: Path = typer.Option(
        None,
        "--config",
        help="Path to symbol-lists.yaml (default: config/symbol-lists.yaml).",
    ),
) -> None:
    """Print resolved symbols for ``name``, one per line."""
    from manta_trading.data.lists import (
        ListNotFoundError,
        ListsConfigError,
        resolve_list_merged,
    )

    json_output = ctx.obj.get("json_output", False) if ctx.obj else False
    cfg = _resolve_lists_config_path(config)
    try:
        symbols = resolve_list_merged(name, cfg)
    except ListNotFoundError as exc:
        print_error(str(exc), json_mode=json_output)
        raise typer.Exit(1)
    except ListsConfigError as exc:
        print_error(str(exc), json_mode=json_output)
        raise typer.Exit(1)

    if json_output:
        print_result({"name": name, "symbols": symbols}, json_mode=True)
        return

    for sym in symbols:
        typer.echo(sym)


@lists_app.command("refresh-sp500")
def lists_refresh_sp500(
    ctx: typer.Context,
    snapshot: Path = typer.Option(
        Path("config/lists/sp500-snapshot.txt"),
        "--snapshot",
        help="Path to write the refreshed S&P 500 snapshot.",
    ),
) -> None:
    """Refresh the S&P 500 snapshot from EODHD ``/fundamentals/GSPC.INDX``."""
    import httpx

    from manta_trading.data.lists import ListsConfigError, refresh_sp500

    json_output = ctx.obj.get("json_output", False) if ctx.obj else False
    api_key = _validate_credentials(ctx, json_output)
    if api_key is None:
        raise typer.Exit(1)

    url = "https://eodhd.com/api/fundamentals/GSPC.INDX"
    params = {"api_token": api_key, "fmt": "json"}

    def _fetch() -> dict:
        with httpx.Client(timeout=30.0) as client:
            resp = client.get(url, params=params)
            if resp.status_code == 403:
                print_error(
                    "EODHD returned 403 Forbidden for /fundamentals/GSPC.INDX. "
                    "This endpoint requires a higher-tier EODHD subscription.",
                    json_mode=json_output,
                )
                raise typer.Exit(1)
            resp.raise_for_status()
            return resp.json()

    try:
        n = refresh_sp500(snapshot, _fetch)
    except typer.Exit:
        raise
    except ListsConfigError as exc:
        print_error(str(exc), json_mode=json_output)
        raise typer.Exit(1)
    except httpx.HTTPStatusError as exc:
        print_error(
            f"EODHD request failed: {exc.response.status_code} {exc.response.reason_phrase}",
            json_mode=json_output,
        )
        raise typer.Exit(1)

    if json_output:
        print_result({"path": str(snapshot), "count": n}, json_mode=True)
    else:
        typer.echo(f"refreshed {snapshot}: {n} symbols")


# ---------------------------------------------------------------------------
# mt data ca — slice 146 corporate-actions CLI (T21, T22)
# ---------------------------------------------------------------------------

_CA_BULK_ROW_LIMIT = 1000
"""Maximum rows returned by ``mt data ca list`` before the pagination footer."""

_CA_DATE_FORMAT = "%Y-%m-%d"


def _parse_since_arg(since: str | None) -> tuple[int | None, object]:
    """Parse ``--since`` into ``(days: int | None, since_date: date | None)``.

    Returns a 2-tuple.  Exactly one of the two return values will be non-None
    when ``since`` is not None; both are None when ``since`` is None.
    """
    import re
    from datetime import date as _date

    if since is None:
        return None, None
    if re.fullmatch(r"\d+", since):
        return int(since), None
    try:
        return None, _date.fromisoformat(since)
    except ValueError as exc:
        raise typer.BadParameter(
            f"--since must be an integer (days) or YYYY-MM-DD date: {since!r}"
        ) from exc


def _yesterday_utc() -> object:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).date() - __import__("datetime").timedelta(days=1)


@ca_app.command("update")
def ca_update(
    ctx: typer.Context,
    since: str | None = typer.Option(
        None,
        "--since",
        help=(
            "Trailing window: integer = last N days (per-day bulk fetch); "
            "YYYY-MM-DD = from that date through yesterday (per-day bulk). "
            "Omit for yesterday-only bulk fetch (200 credits)."
        ),
    ),
    symbol: str | None = typer.Option(
        None,
        "--symbol",
        help="Per-symbol full-history backfill via /splits + /div (2 credits).",
    ),
    list_name: str | None = typer.Option(
        None,
        "--list",
        help="Per-symbol backfill across each member of a named list.",
    ),
    config: Path | None = typer.Option(
        None,
        "--config",
        help="Path to symbol-lists.yaml (default: config/symbol-lists.yaml).",
    ),
) -> None:
    """Fetch and upsert splits + dividends.

    No flags: bulk-fetch yesterday's splits + dividends (200 credits).
    --since N / --since YYYY-MM-DD: bulk-fetch a trailing window, per day.
    --symbol X: per-symbol full-history backfill (2 credits).
    --list NAME: per-symbol backfill for each member of a named list.
    --symbol and --list are mutually exclusive.
    """
    import asyncio
    from datetime import date as _date, timedelta

    from manta_trading.data.acquisition.quota import CallType, QuotaBucket

    if symbol is not None and list_name is not None:
        print_error("--symbol and --list are mutually exclusive.", json_mode=False)
        raise typer.Exit(1)

    settings = ctx.obj["settings"]

    api_key = _validate_credentials(ctx, False)
    if api_key is None:
        raise typer.Exit(1)

    bucket = QuotaBucket()

    if symbol is not None or list_name is not None:
        # Per-symbol path (--symbol or --list).
        from manta_trading.data.adjustment import ingest_corporate_actions

        symbols: list[str] = []
        if symbol is not None:
            symbols = [symbol]
        else:
            from manta_trading.data.lists import ListNotFoundError, resolve_list_merged

            cfg = _resolve_lists_config_path(config)
            try:
                symbols = resolve_list_merged(list_name, cfg)
            except ListNotFoundError as exc:
                print_error(str(exc), json_mode=False)
                raise typer.Exit(1)

        total_added = total_updated = 0
        for sym in symbols:
            try:
                result = asyncio.run(ingest_corporate_actions(sym, settings=settings))
                total_added += result.splits_added + result.dividends_added
                total_updated += result.splits_updated + result.dividends_updated
                typer.echo(
                    f"{sym}: splits +{result.splits_added}/~{result.splits_updated} "
                    f"div +{result.dividends_added}/~{result.dividends_updated}"
                )
            except Exception:
                logger.exception("ca update --symbol %s failed", sym)
                typer.echo(f"{sym}: ERROR (see logs)", err=True)
        typer.echo(f"done: {total_added} added, {total_updated} updated")
        return

    # Bulk path (no --symbol / --list).
    import httpx

    from manta_trading.data.adjustment.ingest import upsert_dividends, upsert_splits
    from manta_trading.data.adjustment.providers.bulk_ca import (
        fetch_bulk_dividends,
        fetch_bulk_splits,
    )

    days_arg, since_date_arg = _parse_since_arg(since)

    today = _date.today()
    yesterday = today - timedelta(days=1)

    if days_arg is not None:
        dates = [yesterday - timedelta(days=i) for i in range(days_arg - 1, -1, -1)]
    elif since_date_arg is not None:
        since_d: _date = since_date_arg  # type: ignore[assignment]
        n_days = (yesterday - since_d).days + 1
        if n_days <= 0:
            print_error("--since date must be before yesterday.", json_mode=False)
            raise typer.Exit(1)
        dates = [since_d + timedelta(days=i) for i in range(n_days)]
    else:
        dates = [yesterday]

    total_s_add = total_s_upd = total_d_add = total_d_upd = 0
    from manta_trading.data.acquisition.daemon.runner import QUOTA_BUCKET_VAR

    with httpx.Client(timeout=30.0) as client:
        token = QUOTA_BUCKET_VAR.set(bucket)
        try:
            for d in dates:
                splits = fetch_bulk_splits(client, d, api_key=api_key)
                divs = fetch_bulk_dividends(client, d, api_key=api_key)
                if not settings.timescale_db_url:
                    print_error("MT_TIMESCALE_DB_URL is not set.", json_mode=False)
                    raise typer.Exit(1)
                s_add, s_upd = upsert_splits(str(settings.timescale_db_url), splits)
                d_add, d_upd = upsert_dividends(str(settings.timescale_db_url), divs)
                total_s_add += s_add
                total_s_upd += s_upd
                total_d_add += d_add
                total_d_upd += d_upd
                typer.echo(
                    f"{d}: splits +{s_add}/~{s_upd}  dividends +{d_add}/~{d_upd} "
                    f"[credits used: {bucket.spent_today()}]"
                )
        finally:
            QUOTA_BUCKET_VAR.reset(token)

    typer.echo(
        f"done: splits {total_s_add} added / {total_s_upd} updated; "
        f"dividends {total_d_add} added / {total_d_upd} updated"
    )


@ca_app.command("show")
def ca_show(
    ctx: typer.Context,
    symbol: str = typer.Option(..., "--symbol", help="Symbol to inspect (e.g. AAPL)."),
    from_date: str | None = typer.Option(
        None, "--from", help="Inclusive lower bound (YYYY-MM-DD)."
    ),
    to_date: str | None = typer.Option(
        None, "--to", help="Inclusive upper bound (YYYY-MM-DD)."
    ),
) -> None:
    """Show splits and dividends for a symbol in a date window."""
    from datetime import date as _date

    import psycopg
    from rich.console import Console
    from rich.table import Table

    settings = ctx.obj["settings"]
    if not settings.timescale_db_url:
        print_error("MT_TIMESCALE_DB_URL is not set.", json_mode=False)
        raise typer.Exit(1)

    def _parse_date_opt(raw: str | None, label: str) -> _date | None:
        if raw is None:
            return None
        try:
            return _date.fromisoformat(raw)
        except ValueError as exc:
            print_error(f"{label} must be YYYY-MM-DD: {raw!r}", json_mode=False)
            raise typer.Exit(1) from exc

    from_d = _parse_date_opt(from_date, "--from")
    to_d = _parse_date_opt(to_date, "--to")

    with psycopg.connect(str(settings.timescale_db_url)) as conn:
        splits = _query_splits(conn, symbol, from_d, to_d)
        dividends = _query_dividends(conn, symbol, from_d, to_d)

    console = Console()
    if splits:
        t = Table(title=f"Splits — {symbol}", show_lines=False)
        t.add_column("ex_date")
        t.add_column("ratio_to", justify="right")
        t.add_column("ratio_from", justify="right")
        t.add_column("source")
        for row in splits:
            t.add_row(str(row["ex_date"]), str(row["ratio_to"]), str(row["ratio_from"]), row["source"])
        console.print(t)
    else:
        console.print(f"[dim]No splits for {symbol}[/dim]")

    if dividends:
        t2 = Table(title=f"Dividends — {symbol}", show_lines=False)
        t2.add_column("ex_date")
        t2.add_column("amount", justify="right")
        t2.add_column("currency")
        t2.add_column("source")
        for row in dividends:
            t2.add_row(str(row["ex_date"]), str(row["amount"]), row["currency"], row["source"])
        console.print(t2)
    else:
        console.print(f"[dim]No dividends for {symbol}[/dim]")


@ca_app.command("list")
def ca_list(
    ctx: typer.Context,
    from_date: str | None = typer.Option(
        None, "--from", help="Inclusive lower bound (YYYY-MM-DD)."
    ),
    to_date: str | None = typer.Option(
        None, "--to", help="Inclusive upper bound (YYYY-MM-DD)."
    ),
) -> None:
    """List all corporate actions in a date window (capped at 1000 rows).

    Use --symbol with ``mt data ca show`` to scope to a single symbol.
    """
    from datetime import date as _date

    import psycopg
    from rich.console import Console
    from rich.table import Table

    settings = ctx.obj["settings"]
    if not settings.timescale_db_url:
        print_error("MT_TIMESCALE_DB_URL is not set.", json_mode=False)
        raise typer.Exit(1)

    def _parse_date_opt(raw: str | None, label: str) -> _date | None:
        if raw is None:
            return None
        try:
            return _date.fromisoformat(raw)
        except ValueError as exc:
            print_error(f"{label} must be YYYY-MM-DD: {raw!r}", json_mode=False)
            raise typer.Exit(1) from exc

    from_d = _parse_date_opt(from_date, "--from")
    to_d = _parse_date_opt(to_date, "--to")

    limit = _CA_BULK_ROW_LIMIT + 1  # fetch one extra to detect overflow

    with psycopg.connect(str(settings.timescale_db_url)) as conn:
        splits = _query_splits(conn, None, from_d, to_d, limit=limit)
        dividends = _query_dividends(conn, None, from_d, to_d, limit=limit)

    console = Console()

    overflow = False
    if len(splits) > _CA_BULK_ROW_LIMIT:
        splits = splits[:_CA_BULK_ROW_LIMIT]
        overflow = True
    if len(dividends) > _CA_BULK_ROW_LIMIT:
        dividends = dividends[:_CA_BULK_ROW_LIMIT]
        overflow = True

    t = Table(title="Splits", show_lines=False)
    t.add_column("symbol")
    t.add_column("ex_date")
    t.add_column("ratio_to", justify="right")
    t.add_column("ratio_from", justify="right")
    for row in splits:
        t.add_row(row["symbol"], str(row["ex_date"]), str(row["ratio_to"]), str(row["ratio_from"]))
    console.print(t)

    t2 = Table(title="Dividends", show_lines=False)
    t2.add_column("symbol")
    t2.add_column("ex_date")
    t2.add_column("amount", justify="right")
    t2.add_column("currency")
    for row in dividends:
        t2.add_row(row["symbol"], str(row["ex_date"]), str(row["amount"]), row["currency"])
    console.print(t2)

    if overflow:
        console.print(
            f"[yellow]Results capped at {_CA_BULK_ROW_LIMIT} rows per table. "
            "Use --symbol with `mt data ca show` to scope.[/yellow]"
        )


# ---------------------------------------------------------------------------
# CA query helpers (used by ca_show and ca_list)
# ---------------------------------------------------------------------------


def _query_splits(
    conn: object,
    symbol: str | None,
    from_d: object,
    to_d: object,
    limit: int | None = None,
) -> list[dict]:
    """Query splits table; symbol=None means all symbols."""
    params: list[object] = []
    where: list[str] = []
    if symbol is not None:
        where.append("symbol = %s")
        params.append(symbol)
    if from_d is not None:
        where.append("ex_date >= %s")
        params.append(from_d)
    if to_d is not None:
        where.append("ex_date <= %s")
        params.append(to_d)

    sql = "SELECT symbol, ex_date, ratio_to, ratio_from, source FROM splits"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY ex_date, symbol"
    if limit is not None:
        sql += f" LIMIT {limit}"

    with _ca_cursor(conn) as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def _query_dividends(
    conn: object,
    symbol: str | None,
    from_d: object,
    to_d: object,
    limit: int | None = None,
) -> list[dict]:
    """Query dividends table; symbol=None means all symbols."""
    params: list[object] = []
    where: list[str] = []
    if symbol is not None:
        where.append("symbol = %s")
        params.append(symbol)
    if from_d is not None:
        where.append("ex_date >= %s")
        params.append(from_d)
    if to_d is not None:
        where.append("ex_date <= %s")
        params.append(to_d)

    sql = "SELECT symbol, ex_date, amount, currency, source FROM dividends"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY ex_date, symbol"
    if limit is not None:
        sql += f" LIMIT {limit}"

    with _ca_cursor(conn) as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def _ca_cursor(conn: object) -> object:
    """Open a psycopg cursor that returns rows as dicts."""
    from psycopg.rows import dict_row

    return conn.cursor(row_factory=dict_row)  # type: ignore[union-attr]


# ---------------------------------------------------------------------------
# mt data get — read OHLCV bars (slice 154)
# ---------------------------------------------------------------------------


@data_app.command("get")
def data_get(
    ctx: typer.Context,
    symbol: str = typer.Argument(..., help="Ticker symbol (e.g. AAPL)."),
    granularity: str = typer.Argument(
        ..., help="Granularity token: 1m 5m 15m 1h 4h 1d 1w 1mo 1q"
    ),
    start: str | None = typer.Option(None, "--start", help="Start date (YYYY-MM-DD)."),
    end: str | None = typer.Option(None, "--end", help="End date (YYYY-MM-DD)."),
    raw: bool = typer.Option(False, "--raw", help="Return unadjusted bars."),
    prints: PrintMode = typer.Option(
        DEFAULT_PRINT_MODE,
        "--prints",
        help="eligible (tape-eligible) or all (raw prints; 1m only).",
    ),
    json_output: bool = typer.Option(False, "--json", help="Emit JSON."),
    csv_output: bool = typer.Option(False, "--csv", help="Emit CSV."),
) -> None:
    """Read OHLCV bars for a symbol.

    Routes to TimescaleDailyDataDB for daily/coarser granularities (1d, 1w,
    1mo, 1q) and to TimescaleMinuteDataDB for sub-daily tokens (1m, 5m, 15m,
    1h, 4h). Adjusted by default; use --raw for unadjusted bars.

    Exit codes:
      0  success
      1  configuration error, invalid granularity, or missing data
    """
    import json as _json
    from datetime import date as _date, datetime as _datetime, timezone as _tz

    from manta_trading.constants import Granularity

    symbol = symbol.upper()

    # Validate granularity.
    try:
        gran = Granularity(granularity)
    except ValueError:
        valid = ", ".join(g.value for g in Granularity)
        print_error(
            f"Unknown granularity '{granularity}'. Valid tokens: {valid}",
            json_mode=json_output,
        )
        raise typer.Exit(1)

    if prints is PrintMode.ALL and gran != Granularity.M1:
        print_error(PRINTS_ALL_1M_ONLY_MESSAGE, json_mode=json_output)
        raise typer.Exit(1)

    settings = ctx.obj["settings"]
    if not settings.timescale_db_url:
        print_error("MT_TIMESCALE_DB_URL not configured.", json_mode=json_output)
        raise typer.Exit(1)

    # Parse date args.
    default_start = _date(1970, 1, 1)
    default_end = _date.today()

    parsed_start: _date = default_start
    parsed_end: _date = default_end

    if start is not None:
        try:
            parsed_start = _date.fromisoformat(start)
        except ValueError:
            print_error(
                f"--start '{start}' is not a valid date (YYYY-MM-DD).",
                json_mode=json_output,
            )
            raise typer.Exit(1)

    if end is not None:
        try:
            parsed_end = _date.fromisoformat(end)
        except ValueError:
            print_error(
                f"--end '{end}' is not a valid date (YYYY-MM-DD).",
                json_mode=json_output,
            )
            raise typer.Exit(1)

    _DAILY_GRAINS = {
        Granularity.D1, Granularity.W1, Granularity.MO1, Granularity.Q1
    }

    try:
        if gran in _DAILY_GRAINS:
            from manta_trading.market.timescale_daily_db import TimescaleDailyDataDB

            db = TimescaleDailyDataDB(conninfo=settings.timescale_db_url)
            try:
                df = db.get_daily_data(
                    symbol, parsed_start, parsed_end, gran, adjusted=not raw
                )
            finally:
                db.close()
        else:
            # Minute-grain: convert dates to datetimes.
            start_dt = _datetime(
                parsed_start.year, parsed_start.month, parsed_start.day,
                tzinfo=_tz.utc,
            )
            end_dt = _datetime(
                parsed_end.year, parsed_end.month, parsed_end.day,
                23, 59, 59, tzinfo=_tz.utc,
            )

            from manta_trading.market.timescale_minute_db import TimescaleMinuteDataDB

            db_m = TimescaleMinuteDataDB(conninfo=settings.timescale_db_url)
            try:
                agg = gran.value if gran != Granularity.M1 else None
                df = db_m.get_minute_data(
                    symbol, start_dt, end_dt,
                    aggregation=agg,
                    adjusted=not raw,
                    prints=prints,
                )
            finally:
                db_m.close()
    except UnknownSymbolError as exc:
        # An adjusted read dates its bars by the symbol's calendar; a symbol
        # with bars but no instrument row has none (174). --raw still serves it.
        print_error(f"{exc}. Use --raw for unadjusted bars.", json_mode=json_output)
        raise typer.Exit(1) from None
    except KeyError as exc:
        # missing prev_close in adjusted() surfaces as KeyError
        print_error(
            f"Adjustment data missing for {symbol} near date {exc} — "
            "run `mt data ca update --symbol {symbol}` to populate corporate actions.",
            json_mode=json_output,
        )
        raise typer.Exit(1)

    if df.empty:
        msg = f"No data for {symbol} {granularity} in range {parsed_start} – {parsed_end}"
        if json_output:
            print_result({"symbol": symbol, "granularity": granularity, "rows": []}, json_mode=True)
        else:
            print_result(msg, json_mode=False)
        return

    # Output modes.
    if csv_output:
        import sys
        df.index.name = "trade_date"
        sys.stdout.write(df.to_csv())
        return

    if json_output:
        df.index.name = "trade_date"
        records = df.reset_index().to_dict(orient="records")
        # Convert date/datetime to ISO strings for serialisation.
        for rec in records:
            for k, v in rec.items():
                if hasattr(v, "isoformat"):
                    rec[k] = v.isoformat()
        print_result(
            {"symbol": symbol, "granularity": granularity, "rows": records},
            json_mode=True,
        )
        return

    # Rich table.
    from rich.console import Console
    from rich.table import Table as RichTable

    table = RichTable(title=f"{symbol} {granularity} ({'raw' if raw else 'adjusted'})")
    table.add_column("Date")
    table.add_column("Open", justify="right")
    table.add_column("High", justify="right")
    table.add_column("Low", justify="right")
    table.add_column("Close", justify="right")
    table.add_column("Volume", justify="right")

    for trade_date, row in df.iterrows():
        date_str = (
            trade_date.strftime("%Y-%m-%d")
            if hasattr(trade_date, "strftime")
            else str(trade_date)
        )
        table.add_row(
            date_str,
            f"{row['open']:.4f}",
            f"{row['high']:.4f}",
            f"{row['low']:.4f}",
            f"{row['close']:.4f}",
            f"{int(row['volume']):,}",
        )
    Console().print(table)
    print_result(f"\n{len(df)} row(s)", json_mode=False)


# ---------------------------------------------------------------------------
# mt data pull — fetch / verify / reset gaps (slice 154)
# ---------------------------------------------------------------------------

# Terminal gap statuses that --reset clears.
_TERMINAL_GAP_STATUSES: frozenset[str] = frozenset(
    {"PROVIDER_HOLE", "RETRY_EXHAUSTED"}
)

# Granularities accepted by pull (raw sources only).
_PULL_DAILY = Granularity.D1.value
_PULL_MINUTES = Granularity.M1.value
_PULL_GRANULARITIES: frozenset[str] = frozenset({_PULL_DAILY, _PULL_MINUTES})


def _resolve_symbols_for_pull(
    *,
    symbol: str | None,
    symbols_opt: str | None,
    list_name: str | None,
    universe: bool,
    include_delisted: bool,
    settings,
    config_path: "Path",
    json_output: bool,
) -> list[str]:
    """Resolve the symbol list for pull/verify/reset operations.

    Exactly one of symbol/symbols_opt/list_name/universe must be provided.
    Raises typer.Exit(1) with a clear error if none or more than one are set.

    include_delisted: only consulted when universe=True. When False (default),
    restricts the universe query to active-only stocks
    (delisted_at_eodhd = FALSE AND delisted_date IS NULL). When True, returns
    all stocks. Never an index. Passing include_delisted=True without universe=True
    is an error (exit 1).
    """
    import psycopg

    from manta_trading.data.universe.eodhd_classification import EodhdType

    if include_delisted and not universe:
        print_error(
            "--include-delisted requires --universe.",
            json_mode=json_output,
        )
        raise typer.Exit(1)

    provided = sum([
        symbol is not None,
        symbols_opt is not None,
        list_name is not None,
        universe,
    ])
    if provided == 0:
        print_error(
            "Symbol selection required. Use one of: "
            "--symbol, --symbols, --list, --universe",
            json_mode=json_output,
        )
        raise typer.Exit(1)
    if provided > 1:
        print_error(
            "--symbol, --symbols, --list, and --universe are mutually exclusive.",
            json_mode=json_output,
        )
        raise typer.Exit(1)

    if symbol is not None:
        return [symbol.upper()]

    if symbols_opt is not None:
        return [s.strip().upper() for s in symbols_opt.split(",") if s.strip()]

    if list_name is not None:
        from manta_trading.data.lists import ListNotFoundError, resolve_list_merged

        try:
            return resolve_list_merged(list_name, config_path)
        except ListNotFoundError as exc:
            print_error(str(exc), json_mode=json_output)
            raise typer.Exit(1)

    # universe: query instruments table directly to avoid daemon-path semantics
    # in iter_active_instruments (its "one final pass" for newly-delisted symbols
    # is correct for the daemon but wrong for an explicit pull operation).
    if not settings.timescale_db_url:
        print_error("MT_TIMESCALE_DB_URL not configured.", json_mode=json_output)
        raise typer.Exit(1)
    # The indexes are read by the daily pass, each source whole (slice 195 D5).
    sql = "SELECT symbol FROM instruments WHERE eodhd_type <> %s"
    if not include_delisted:
        sql += " AND delisted_at_eodhd = FALSE AND delisted_date IS NULL"
    with psycopg.connect(settings.timescale_db_url) as conn:
        with conn.cursor() as cur:
            cur.execute(f"{sql} ORDER BY symbol ASC", (str(EodhdType.INDEX),))
            return [row[0] for row in cur.fetchall()]


@data_app.command("pull")
def data_pull(
    ctx: typer.Context,
    granularity: str = typer.Argument(
        ..., help="Granularity to pull: 1d or 1m only."
    ),
    symbol: str | None = typer.Option(
        None, "--symbol", help="Single symbol."
    ),
    symbols_opt: str | None = typer.Option(
        None, "--symbols", help="Comma-separated symbols."
    ),
    list_name: str | None = typer.Option(
        None, "--list", help="Named list from symbol-lists.yaml."
    ),
    universe: bool = typer.Option(
        False, "--universe", help="All active instruments."
    ),
    include_delisted: bool = typer.Option(
        False,
        "--include-delisted",
        help="Include delisted instruments. Only valid with --universe.",
    ),
    start: str | None = typer.Option(None, "--start", help="Start date (YYYY-MM-DD)."),
    end: str | None = typer.Option(None, "--end", help="End date (YYYY-MM-DD)."),
    verify: bool = typer.Option(
        False, "--verify", help="Report gaps; fetch nothing."
    ),
    reset: bool = typer.Option(
        False,
        "--reset",
        help="Reset terminal gap markers to UNKNOWN before fetching. 1d only.",
    ),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Preview actions without making changes."
    ),
    yes: bool = typer.Option(
        False, "--yes", "-y", help="Skip confirmation prompt for --reset."
    ),
    verbose: bool = typer.Option(
        False, "--verbose", "-v", help="Print one line per symbol as it completes."
    ),
    json_output: bool = typer.Option(False, "--json", help="Emit JSON."),
    config: "Path | None" = typer.Option(
        None,
        "--config",
        help="Path to symbol-lists.yaml (default: config/symbol-lists.yaml).",
    ),
) -> None:
    """Fetch, verify, or reset data gaps for a symbol set.

    Granularity must be 1d (daily) or 1m (minute). Cagg tokens error clearly.
    Exactly one symbol selector is required: --symbol, --symbols, --list, or --universe.

    1d: fetch gaps in window, skip terminal gaps (PROVIDER_HOLE, RETRY_EXHAUSTED).
    Stocks only: a run that names an index is refused, --universe leaves them out.
    1m: rebuild each symbol's sessions in the window from Alpaca's trades, whether
    they have gaps or not; without a window, every session loaded from Alpaca. A
    window with a session that was not loaded from Alpaca is an error: the minute
    pass loads whole sessions.
    --verify: report gaps without fetching.
    --reset: 1d only; reset terminal markers before fetching (confirmation required
    unless --yes or --json).
    --dry-run: preview what would change without making changes.
    --verify and --dry-run are mutually exclusive.
    --include-delisted: expand --universe to include delisted instruments; requires --universe.

    Exit codes:
      0  success or dry-run/verify
      1  configuration error, invalid granularity, no symbol selector, or a 1m
         session that cannot be rebuilt
      2  operator declined confirmation
    """
    import json as _json
    from datetime import date as _date

    import psycopg as _psycopg

    _EXIT_DECLINED = 2

    # Validate granularity.
    if granularity not in _PULL_GRANULARITIES:
        try:
            Granularity(granularity)
            # It's a valid Granularity but not 1d/1m — cagg token.
            print_error(
                f"'{granularity}' is a derived/cagg granularity; "
                "pull only accepts raw source granularities: "
                + ", ".join(sorted(_PULL_GRANULARITIES)),
                json_mode=json_output,
            )
        except ValueError:
            print_error(
                f"Unknown granularity '{granularity}'. "
                "pull accepts: " + ", ".join(sorted(_PULL_GRANULARITIES)),
                json_mode=json_output,
            )
        raise typer.Exit(1)

    # Mutual exclusivity check.
    if verify and dry_run:
        print_error(
            "--verify and --dry-run are mutually exclusive.",
            json_mode=json_output,
        )
        raise typer.Exit(1)

    minutes = granularity == _PULL_MINUTES
    if minutes and reset:
        print_error(MINUTE_RESET_REFUSED, json_mode=json_output)
        raise typer.Exit(1)

    settings = ctx.obj["settings"]
    if not settings.timescale_db_url:
        print_error("MT_TIMESCALE_DB_URL not configured.", json_mode=json_output)
        raise typer.Exit(1)

    cfg_path = _resolve_lists_config_path(config)
    symbols = _resolve_symbols_for_pull(
        symbol=symbol,
        symbols_opt=symbols_opt,
        list_name=list_name,
        universe=universe,
        include_delisted=include_delisted,
        settings=settings,
        config_path=cfg_path,
        json_output=json_output,
    )
    if not minutes and not universe:
        from manta_trading.cli.commands._pull_indexes import index_refusal

        refusal = index_refusal(str(settings.timescale_db_url), symbols)
        if refusal is not None:
            print_error(refusal, json_mode=json_output)
            raise typer.Exit(1)

    # Parse date window.
    parsed_start: _date | None = None
    parsed_end: _date | None = None
    if start is not None:
        try:
            parsed_start = _date.fromisoformat(start)
        except ValueError:
            print_error(
                f"--start '{start}' is not a valid date (YYYY-MM-DD).",
                json_mode=json_output,
            )
            raise typer.Exit(1)
    if end is not None:
        try:
            parsed_end = _date.fromisoformat(end)
        except ValueError:
            print_error(
                f"--end '{end}' is not a valid date (YYYY-MM-DD).",
                json_mode=json_output,
            )
            raise typer.Exit(1)

    # --verify: report gaps without fetching.
    if verify:
        _pull_verify(
            symbols=symbols,
            granularity=granularity,
            start=parsed_start,
            end=parsed_end,
            settings=settings,
            json_output=json_output,
        )
        return

    # --reset: preview terminal gaps and prompt for confirmation.
    if reset:
        terminal_gaps = _pull_fetch_terminal_gaps(
            symbols=symbols,
            start=parsed_start,
            end=parsed_end,
            settings=settings,
        )

        if dry_run:
            msg = (
                f"[dry-run] Would reset {len(terminal_gaps)} terminal gap(s) "
                f"for {len(symbols)} symbol(s), then fetch."
            )
            if json_output:
                print_result({"dry_run": True, "terminal_gaps": len(terminal_gaps), "symbols": len(symbols)}, json_mode=True)
            else:
                print_result(msg, json_mode=False)
            return

        if not yes and not json_output:
            print_result(
                f"About to reset {len(terminal_gaps)} terminal gap(s) to UNKNOWN "
                f"for {len(symbols)} symbol(s) and re-fetch.",
                json_mode=False,
            )
            confirm = typer.prompt("Type 'reset' to proceed", default="")
            if confirm.strip().lower() != "reset":
                print_error("Operator declined.", json_mode=json_output)
                raise typer.Exit(_EXIT_DECLINED)

        _pull_reset_and_fetch(
            symbols=symbols,
            start=parsed_start,
            end=parsed_end,
            settings=settings,
            json_output=json_output,
            verbose=verbose,
        )
        return

    if dry_run and minutes:
        from manta_trading.cli.commands._minute_pull import preview_minute_pull

        preview_minute_pull(
            settings,
            symbols,
            first=parsed_start,
            last=parsed_end,
            json_output=json_output,
        )
        return

    if dry_run:
        from manta_trading.constants import DAILY_HISTORY_FLOOR

        # dry-run without --reset: show what gaps would be fetched.
        gaps = _pull_query_unknown_gaps(
            symbols=symbols,
            granularity=granularity,
            start=parsed_start,
            end=parsed_end,
            settings=settings,
        )
        cold = _pull_query_cold_symbols(symbols=symbols, settings=settings)
        if json_output:
            print_result(
                {
                    "dry_run": True,
                    "gaps_to_fetch": len(gaps),
                    "cold_symbols": len(cold),
                    "symbols": len(symbols),
                },
                json_mode=True,
            )
        else:
            msg = f"[dry-run] Would fetch {len(gaps)} gap(s) for {len(symbols)} symbol(s)."
            if cold:
                msg += (
                    f" {len(cold)} cold symbol(s) have no bars yet and will fetch"
                    f" from {DAILY_HISTORY_FLOOR}: {', '.join(cold[:10])}"
                    + (" ..." if len(cold) > 10 else ".")
                )
            print_result(msg, json_mode=False)
        return

    # Default: fetch the gaps (1d) or rebuild the sessions (1m).
    _pull_fetch(
        symbols=symbols,
        granularity=granularity,
        start=parsed_start,
        end=parsed_end,
        settings=settings,
        json_output=json_output,
        verbose=verbose,
    )


def _pull_verify(
    *,
    symbols: list[str],
    granularity: str,
    start: _date_t | None,
    end: _date_t | None,
    settings,
    json_output: bool,
) -> None:
    """Report open gaps for the symbol set without fetching."""
    from datetime import date as _date

    gaps = _pull_query_unknown_gaps(
        symbols=symbols,
        granularity=granularity,
        start=start,
        end=end,
        settings=settings,
    )

    if json_output:
        print_result(
            {
                "mode": "verify",
                "granularity": granularity,
                "symbols": len(symbols),
                "open_gaps": len(gaps),
                "gaps": gaps,
            },
            json_mode=True,
        )
        return

    if not gaps:
        print_result(
            f"No open gaps for {len(symbols)} symbol(s) at {granularity}.",
            json_mode=False,
        )
        return

    from rich.console import Console
    from rich.table import Table

    console = Console()
    table = Table(title=f"Open gaps — {granularity} ({len(gaps)} gap(s))")
    for col in ("Symbol", "Gap Start", "Gap End", "Status", "Attempts"):
        table.add_column(col)
    for g in gaps:
        table.add_row(
            g["symbol"],
            str(g["gap_start"]),
            str(g["gap_end"]),
            g["fetch_status"],
            str(g["attempt_count"]),
        )
    console.print(table)


def _pull_query_unknown_gaps(
    *,
    symbols: list[str],
    granularity: str,
    start: _date_t | None,
    end: _date_t | None,
    settings,
) -> list[dict]:
    """Query non-terminal (UNKNOWN / IN_PROGRESS) gaps for the symbol set."""
    import psycopg

    from datetime import date as _date

    db_granularity = "daily" if granularity == "1d" else "minute"

    conditions = ["granularity = %s", "symbol = ANY(%s)", "fetch_status NOT IN ('PROVIDER_HOLE', 'RETRY_EXHAUSTED')"]
    params: list[object] = [db_granularity, symbols]

    if start is not None:
        conditions.append("gap_start >= %s")
        params.append(start)
    if end is not None:
        conditions.append("gap_end <= %s")
        params.append(end)

    sql = (
        "SELECT symbol, gap_start, gap_end, fetch_status, attempt_count "
        "FROM data_gaps WHERE " + " AND ".join(conditions) +
        " ORDER BY symbol, gap_start"
    )

    with psycopg.connect(settings.timescale_db_url) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()

    return [
        {
            "symbol": r[0],
            "gap_start": str(r[1]),
            "gap_end": str(r[2]),
            "fetch_status": r[3],
            "attempt_count": r[4],
        }
        for r in rows
    ]


def _pull_query_cold_symbols(
    *,
    symbols: list[str],
    settings,
) -> list[str]:
    """Return symbols that have no daily bars.

    These are cold symbols: the fetch will run from DAILY_HISTORY_FLOOR even
    though data_gaps shows no open gaps for them yet.
    """
    import psycopg

    sql = (
        "SELECT s.sym FROM unnest(%s::text[]) AS s(sym) "
        "WHERE NOT EXISTS ("
        "  SELECT 1 FROM daily_ohlcv WHERE symbol = s.sym LIMIT 1"
        ")"
    )
    with psycopg.connect(settings.timescale_db_url) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (symbols,))
            return [row[0] for row in cur.fetchall()]


def _pull_fetch_terminal_gaps(
    *,
    symbols: list[str],
    start: _date_t | None,
    end: _date_t | None,
    settings,
) -> list[dict]:
    """Query terminal daily gaps (PROVIDER_HOLE / RETRY_EXHAUSTED) of the symbols."""
    import psycopg

    conditions = ["granularity = %s", "symbol = ANY(%s)", "fetch_status = ANY(%s)"]
    params: list[object] = ["daily", symbols, list(_TERMINAL_GAP_STATUSES)]

    if start is not None:
        conditions.append("gap_start >= %s")
        params.append(start)
    if end is not None:
        conditions.append("gap_end <= %s")
        params.append(end)

    sql = (
        "SELECT symbol, gap_start, gap_end, fetch_status, attempt_count "
        "FROM data_gaps WHERE " + " AND ".join(conditions) +
        " ORDER BY symbol, gap_start"
    )

    with psycopg.connect(settings.timescale_db_url) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()

    return [
        {
            "symbol": r[0],
            "gap_start": str(r[1]),
            "gap_end": str(r[2]),
            "fetch_status": r[3],
            "attempt_count": r[4],
        }
        for r in rows
    ]


def _pull_reset_and_fetch(
    *,
    symbols: list[str],
    start: _date_t | None,
    end: _date_t | None,
    settings,
    json_output: bool,
    verbose: bool = False,
) -> None:
    """Reset terminal daily gaps then dispatch per-symbol fetch."""
    import psycopg

    # Reset terminal gaps to UNKNOWN.
    conditions = ["granularity = %s", "symbol = ANY(%s)", "fetch_status = ANY(%s)"]
    params: list[object] = ["daily", symbols, list(_TERMINAL_GAP_STATUSES)]
    if start is not None:
        conditions.append("gap_start >= %s")
        params.append(start)
    if end is not None:
        conditions.append("gap_end <= %s")
        params.append(end)

    reset_sql = (
        "UPDATE data_gaps SET fetch_status = 'UNKNOWN', attempt_count = 0 "
        "WHERE " + " AND ".join(conditions)
    )
    with psycopg.connect(settings.timescale_db_url) as conn:
        with conn.transaction():
            conn.execute(reset_sql, params)

    _pull_fetch(
        symbols=symbols,
        granularity=_PULL_DAILY,
        start=start,
        end=end,
        settings=settings,
        json_output=json_output,
        verbose=verbose,
    )


def _pull_fetch(
    *,
    symbols: list[str],
    granularity: str,
    start: _date_t | None,
    end: _date_t | None,
    settings,
    json_output: bool,
    verbose: bool = False,
) -> None:
    """Run the fetch cycle for the given symbols and granularity.

    Sets QUOTA_BUCKET_VAR so eodhd_get can consume credits (same as the
    daemon runner does). A fresh QuotaBucket is created per invocation;
    CLI callers are not subject to the daemon's rolling-24h accounting.
    """
    from manta_trading.data.acquisition.quota import QuotaBucket
    from manta_trading.data.acquisition.daemon.runner import QUOTA_BUCKET_VAR

    bucket = QuotaBucket()
    token = QUOTA_BUCKET_VAR.set(bucket)
    try:
        _pull_fetch_inner(
            symbols=symbols,
            granularity=granularity,
            start=start,
            end=end,
            settings=settings,
            json_output=json_output,
            verbose=verbose,
        )
    finally:
        QUOTA_BUCKET_VAR.reset(token)


def _is_current(conn: "psycopg.Connection", symbol: str) -> bool:
    """Return True if the symbol's last daily bar is recent enough to skip it.

    That is within 5 calendar days, which covers weekends and holidays.

    Used by _pull_fetch_inner to skip symbols that are already up to date.
    Only consulted when no explicit --start/--end window is given.
    """
    from datetime import datetime, timedelta, timezone

    max_age = timedelta(days=5)
    with conn.cursor() as cur:
        cur.execute("SELECT MAX(time) FROM daily_ohlcv WHERE symbol = %s", (symbol,))
        row = cur.fetchone()
    if row is None or row[0] is None:
        return False
    last_bar: datetime = row[0]
    return (datetime.now(tz=timezone.utc) - last_bar) <= max_age


def _pull_fetch_inner(
    *,
    symbols: list[str],
    granularity: str,
    start: _date_t | None,
    end: _date_t | None,
    settings,
    json_output: bool,
    verbose: bool = False,
) -> None:
    """Inner fetch loop — assumes QUOTA_BUCKET_VAR is already set.

    One symbol's non-retriable provider response (``ProviderResponseError``)
    is counted as a failure and the loop continues — the same per-symbol
    posture as the daemon cycles. A streak of
    ``PULL_MAX_CONSECUTIVE_PROVIDER_ERRORS`` aborts the run: that is the
    signature of an account-wide condition (HTTP 402, quota exhausted), where
    every further request is wasted (2026-08-31 the universe pull died with a
    traceback on the first 402 instead).
    """
    import psycopg

    from manta_trading.cli.commands._minute_pull import (
        PullReport,
        build_minute_refetch,
    )
    from manta_trading.constants import PULL_MAX_CONSECUTIVE_PROVIDER_ERRORS
    from manta_trading.data.acquisition.alpaca_minutes.rebuild import (
        NoMinuteSymbolError,
        RebuildRefusedError,
    )
    from manta_trading.data.acquisition.outcomes import ProviderResponseError
    from manta_trading.data.historical_minute.alpaca_trades import (
        AlpacaKeyRefusedError,
        AlpacaTradesError,
    )

    refetch: Callable[..., PullReport]
    if granularity == _PULL_DAILY:
        from manta_trading.data.acquisition.daemon.daily import run_daily_refetch

        refetch = run_daily_refetch
    else:
        try:
            refetch = build_minute_refetch(settings)
        except AlpacaTradesError as exc:
            print_error(str(exc), json_mode=json_output)
            raise typer.Exit(1) from None

    # When no explicit window is given, skip symbols already within the
    # staleness threshold — avoids re-downloading full history on every run.
    # A 1m pull rebuilds bars that are there, so it skips none.
    check_current = granularity == _PULL_DAILY and start is None and end is None
    success = 0
    fetched = 0
    skipped = 0
    failed: list[str] = []
    provider_error_streak = 0
    aborted: str | None = None
    with psycopg.connect(settings.timescale_db_url) as conn:
        for sym in symbols:
            if check_current and _is_current(conn, sym):
                skipped += 1
                if verbose:
                    print(f"{sym:<12} {'current':<17}")
                success += 1
                continue
            try:
                report = refetch(sym, from_date=start, to_date=end)
            except ProviderResponseError as exc:
                # Non-retriable provider answer for this symbol: record it and
                # move on, as the daily cycle does.
                failed.append(sym)
                provider_error_streak += 1
                if verbose:
                    print(f"{sym:<12} {'provider-error':<17} {exc}")
                if provider_error_streak >= PULL_MAX_CONSECUTIVE_PROVIDER_ERRORS:
                    aborted = (
                        f"{provider_error_streak} consecutive provider errors "
                        f"— aborting; last: {exc}"
                    )
                    break
                continue
            except NoMinuteSymbolError as exc:
                # No request was made, so it says nothing about the provider.
                failed.append(sym)
                if verbose:
                    print(f"{sym:<12} {'no-minutes':<17} {exc}")
                continue
            except (RebuildRefusedError, AlpacaKeyRefusedError) as exc:
                # The same answer awaits every other symbol.
                print_error(str(exc), json_mode=json_output)
                raise typer.Exit(1) from None
            provider_error_streak = 0
            fetched += report.success_count + report.partial_count + report.empty_count
            if report.success_count > 0 or report.partial_count > 0:
                outcome = "ok"
                success += 1
            elif report.empty_count > 0:
                # No actionable gaps in window — not a failure.
                outcome = "empty"
                success += 1
            else:
                outcome = "failed"
                failed.append(sym)
            if verbose:
                print(f"{sym:<12} {outcome:<17}")

    if aborted is not None:
        print_error(aborted, json_mode=json_output)

    if json_output:
        print_result(
            {
                "granularity": granularity,
                "success": success,
                "skipped": skipped,
                "failed": len(failed),
                "failed_symbols": failed,
            },
            json_mode=True,
        )
        return

    parts = [f"{success} fetched"]
    if skipped:
        parts.append(f"{skipped} already current")
    if failed:
        parts.append(f"{len(failed)} failed")
    print_result("Pull complete: " + ", ".join(parts) + ".", json_mode=False)
    if failed:
        print_result(
            "Failed: " + ", ".join(failed[:20])
            + (" ..." if len(failed) > 20 else ""),
            json_mode=False,
        )


# ---------------------------------------------------------------------------
# mt data caggs — continuous aggregate management (slice 154)
# ---------------------------------------------------------------------------

# All 7 cagg views managed by this project.
_ALL_CAGG_VIEWS: list[tuple[str, str]] = [
    ("5m",  "minute_5min_ohlcv"),
    ("15m", "minute_15min_ohlcv"),
    ("1h",  "minute_hourly_ohlcv"),
    ("4h",  "minute_4hour_ohlcv"),
    ("1w",  "daily_weekly_ohlcv"),
    ("1mo", "daily_monthly_ohlcv"),
    ("1q",  "daily_quarterly_ohlcv"),
]


@caggs_app.command("refresh")
def caggs_refresh(
    ctx: typer.Context,
    granularity_opt: str | None = typer.Option(
        None,
        "--granularity",
        help="Comma-separated granularity tokens to refresh (default: all 7).",
    ),
    start: str | None = typer.Option(None, "--start", help="Refresh window start (YYYY-MM-DD)."),
    end: str | None = typer.Option(None, "--end", help="Refresh window end (YYYY-MM-DD)."),
    json_output: bool = typer.Option(False, "--json", help="Emit JSON."),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Print one line per cagg as it completes."),
    pending: bool = typer.Option(
        False,
        "--pending",
        help="Refresh the rollup buckets a reused-ticker move left pending (slice 176).",
    ),
) -> None:
    """Manually refresh continuous aggregates.

    Calls CALL refresh_continuous_aggregate(...) for each matching cagg over
    the given window (or the full history if no window is specified).
    """
    import psycopg

    from manta_trading.constants import Granularity

    # Materializing a cagg requires rights on the aggregate itself, so this
    # runs as the migration role (913 D4).
    maintenance_url = _get_maintenance_url(ctx)

    if pending:
        if granularity_opt is not None or start is not None or end is not None:
            print_error(
                "--pending cannot be combined with --granularity, --start or --end.",
                json_mode=json_output,
            )
            raise typer.Exit(1)
        from manta_trading.cli.commands.symbol_list import run_caggs_refresh_pending

        raise typer.Exit(run_caggs_refresh_pending(maintenance_url, json_output))

    # Resolve cagg subset.
    if granularity_opt is not None:
        requested = [t.strip() for t in granularity_opt.split(",") if t.strip()]
        # Validate each token.
        for token in requested:
            try:
                Granularity(token)
            except ValueError:
                valid = ", ".join(g.value for g in Granularity)
                print_error(
                    f"Unknown granularity token '{token}'. Valid: {valid}",
                    json_mode=json_output,
                )
                raise typer.Exit(1)
        cagg_subset = [(g, v) for g, v in _ALL_CAGG_VIEWS if g in requested]
        if not cagg_subset:
            print_error(
                f"None of the requested tokens ({', '.join(requested)}) "
                "map to a continuous aggregate.",
                json_mode=json_output,
            )
            raise typer.Exit(1)
    else:
        cagg_subset = _ALL_CAGG_VIEWS

    # Parse start/end strings to dates so psycopg can bind them as
    # timestamptz. When None we explicitly cast NULL in SQL — psycopg
    # cannot infer the type of a parameterised NULL against a procedure
    # argument, which the server reports as IndeterminateDatatype.
    from datetime import date as _date

    start_d: _date | None = None
    end_d: _date | None = None
    if start is not None:
        try:
            start_d = _date.fromisoformat(start)
        except ValueError:
            print_error(
                f"--start must be ISO date (YYYY-MM-DD); got '{start}'",
                json_mode=json_output,
            )
            raise typer.Exit(1)
    if end is not None:
        try:
            end_d = _date.fromisoformat(end)
        except ValueError:
            print_error(
                f"--end must be ISO date (YYYY-MM-DD); got '{end}'",
                json_mode=json_output,
            )
            raise typer.Exit(1)

    results: list[dict] = []
    with psycopg.connect(maintenance_url, autocommit=True) as conn:
        for gran_token, view_name in cagg_subset:
            if verbose:
                print(f"{gran_token:<6} {view_name} ...", flush=True)
            try:
                conn.execute(
                    "CALL refresh_continuous_aggregate("
                    "%s, %s::timestamptz, %s::timestamptz)",
                    (view_name, start_d, end_d),
                )
                results.append({"granularity": gran_token, "view": view_name, "status": "ok"})
                if verbose:
                    print(f"{gran_token:<6} {view_name} ok")
                logger.info("caggs refresh: %s (%s) done", gran_token, view_name)
            except Exception:
                logger.exception("caggs refresh: %s (%s) failed", gran_token, view_name)
                results.append({"granularity": gran_token, "view": view_name, "status": "error"})
                if verbose:
                    print(f"{gran_token:<6} {view_name} error")

    if json_output:
        print_result(results, json_mode=True)
        return

    table = make_table(
        "Cagg Refresh Results",
        [("Granularity", ""), ("View", ""), ("Status", "")],
    )
    for r in results:
        table.add_row(r["granularity"], r["view"], r["status"])
    print_result(table, json_mode=False)


# Maps each cagg granularity token to its source hypertable. Used by
# `caggs status` to compute the staleness signal (source MAX(time) vs
# cagg MAX(time_bucket)).
_CAGG_SOURCE_TABLE: dict[str, str] = {
    "5m": "minute_ohlcv",
    "15m": "minute_ohlcv",
    "1h": "minute_ohlcv",
    "4h": "minute_ohlcv",
    "1w": "daily_ohlcv",
    "1mo": "daily_ohlcv",
    "1q": "daily_ohlcv",
}

# _timescaledb_functions.cagg_watermark() returns microseconds since
# epoch as a bigint, with a negative sentinel for never-materialized
# caggs. Observed sentinels include MIN_INT64 (-9223372036854775808)
# and -210866803200000000 (microsecond rep of '4714-11-24 BC').
# psycopg's TimestamptzLoader cannot decode any pre-AD-1 timestamptz,
# so any watermark below 0001-01-01 UTC is treated as the sentinel.
# Bound = microseconds from epoch to 0001-01-01 00:00:00 UTC.
_CAGG_WATERMARK_MIN_VALID_US: int = -62135596800000000


@caggs_app.command("status")
def caggs_status(
    ctx: typer.Context,
    json_output: bool = typer.Option(False, "--json", help="Emit JSON."),
) -> None:
    """Show status of all continuous aggregates.

    Surfaces per-cagg refresh-policy installation, last successful policy
    run, next scheduled run, schedule interval, and a staleness signal
    (source MAX(time) − materialized MAX(time_bucket)).
    """
    import psycopg

    settings = ctx.obj["settings"]
    if not settings.timescale_db_url:
        print_error("MT_TIMESCALE_DB_URL not configured.", json_mode=json_output)
        raise typer.Exit(1)

    # timescaledb_information.jobs.hypertable_name carries the *view*
    # name for cagg refresh policies (not the materialization
    # hypertable name). last_successful_finish + last_run_status live
    # in job_stats, joined by job_id.
    meta_sql = """
        SELECT
            ca.view_name,
            j.job_id,
            js.last_successful_finish,
            j.next_start,
            j.schedule_interval,
            js.last_run_status
        FROM timescaledb_information.continuous_aggregates ca
        -- One row per view: the policy that keeps the leading edge current.
        -- daily_coverage has a second one for old history (migration 069).
        LEFT JOIN LATERAL (
            SELECT job_id, next_start, schedule_interval
            FROM timescaledb_information.jobs
            WHERE hypertable_name = ca.view_name
              AND proc_name = 'policy_refresh_continuous_aggregate'
            ORDER BY (config ->> 'end_offset')::interval NULLS FIRST
            LIMIT 1
        ) j ON true
        LEFT JOIN timescaledb_information.job_stats js
            ON js.job_id = j.job_id
        ORDER BY ca.view_name
    """

    # `mat_hypertable_id` is needed to call cagg_watermark(); the
    # watermark is the upper-exclusive bound of materialized data, in
    # microseconds since epoch.
    mat_id_sql = """
        SELECT user_view_name, mat_hypertable_id
        FROM _timescaledb_catalog.continuous_agg
    """

    rows: list[dict[str, object]] = []
    with psycopg.connect(settings.timescale_db_url) as conn:
        with conn.cursor() as cur:
            cur.execute(meta_sql)
            meta = cur.fetchall()

            cur.execute(mat_id_sql)
            mat_id_by_view: dict[str, int] = {v: i for v, i in cur.fetchall()}

            # MAX("time") on a hypertable with thousands of chunks needs
            # a literal time bound for chunk exclusion; without it the
            # planner scans every chunk. Two-step: latest chunk's
            # range_start (cheap), then bounded MAX.
            source_max: dict[str, object] = {}
            for source in set(_CAGG_SOURCE_TABLE.values()):
                cur.execute(
                    "SELECT MAX(range_start) FROM timescaledb_information.chunks "
                    "WHERE hypertable_name = %s",
                    (source,),
                )
                cutoff = cur.fetchone()[0]
                if cutoff is None:
                    source_max[source] = None
                    continue
                cur.execute(
                    f'SELECT MAX("time") FROM {source} WHERE "time" >= %s',  # noqa: S608 — table name is from a closed enum
                    (cutoff,),
                )
                source_max[source] = cur.fetchone()[0]

            view_to_token = {v: g for g, v in _ALL_CAGG_VIEWS}
            for (
                view_name,
                job_id,
                last_success,
                next_start,
                schedule,
                last_run_status,
            ) in meta:
                token = view_to_token.get(view_name)
                source_table = _CAGG_SOURCE_TABLE.get(token) if token else None
                src_latest = source_max.get(source_table) if source_table else None

                mat_id = mat_id_by_view.get(view_name)
                if mat_id is None:
                    mat_latest = None
                else:
                    # cagg_watermark returns microseconds since epoch as
                    # bigint, or MIN_INT64 (== '-infinity'::timestamptz)
                    # for a never-materialized cagg. Decoding the latter
                    # via to_timestamp() returns '4714-11-23 BC' which
                    # psycopg's TimestamptzLoader cannot represent —
                    # branch on the raw value before converting.
                    cur.execute(
                        "SELECT _timescaledb_functions.cagg_watermark(%s)",
                        (mat_id,),
                    )
                    raw_us = cur.fetchone()[0]
                    if raw_us is None or raw_us < _CAGG_WATERMARK_MIN_VALID_US:
                        mat_latest = None
                    else:
                        cur.execute(
                            "SELECT to_timestamp(%s / 1000000.0)",
                            (raw_us,),
                        )
                        mat_latest = cur.fetchone()[0]

                # cagg_watermark is the upper-exclusive bucket boundary
                # of materialized data. For a fully-current cagg it can
                # exceed the source's latest bar (the next bucket
                # boundary is in the future relative to the latest bar).
                # Clamp negative lag to zero — caller cares about
                # "behind by N", not bucket arithmetic.
                if src_latest is None or mat_latest is None:
                    lag: object = None
                else:
                    raw = src_latest - mat_latest
                    lag = raw if raw.total_seconds() > 0 else "current"

                rows.append({
                    "view": view_name,
                    "granularity": token,
                    "policy_installed": job_id is not None,
                    "last_success": last_success,
                    "last_run_status": last_run_status,
                    "next_start": next_start,
                    "schedule": schedule,
                    "source_latest": src_latest,
                    "mat_latest": mat_latest,
                    "lag": lag,
                })

    if json_output:
        data = [
            {
                "view": r["view"],
                "granularity": r["granularity"],
                "policy_installed": r["policy_installed"],
                "last_success": str(r["last_success"]) if r["last_success"] else None,
                "last_run_status": r["last_run_status"],
                "next_start": str(r["next_start"]) if r["next_start"] else None,
                "schedule": str(r["schedule"]) if r["schedule"] else None,
                "source_latest": str(r["source_latest"]) if r["source_latest"] else None,
                "mat_latest": str(r["mat_latest"]) if r["mat_latest"] else None,
                "lag": str(r["lag"]) if r["lag"] is not None else None,
            }
            for r in rows
        ]
        print_result(data, json_mode=True)
        return

    table = make_table(
        "Continuous Aggregate Status",
        [
            ("View", "bold"),
            ("Gran", ""),
            ("Policy", ""),
            ("Status", ""),
            ("Last Success", ""),
            ("Next Start", ""),
            ("Mat Latest", ""),
            ("Lag", ""),
        ],
    )
    for r in rows:
        table.add_row(
            str(r["view"]),
            str(r["granularity"]) if r["granularity"] else "—",
            "yes" if r["policy_installed"] else "NO",
            str(r["last_run_status"]) if r["last_run_status"] else "—",
            str(r["last_success"])[:19] if r["last_success"] else "—",
            str(r["next_start"])[:19] if r["next_start"] else "—",
            str(r["mat_latest"])[:19] if r["mat_latest"] else "—",
            str(r["lag"]) if r["lag"] is not None else "—",
        )
    print_result(table, json_mode=False)
    print_result(f"\n{len(rows)} aggregate(s)", json_mode=False)


# ---------------------------------------------------------------------------
# caggs verify / repair (slice 163) — minute-cagg parity + restructuring sweep
# ---------------------------------------------------------------------------

# The standing operational rule surfaced in both verify's and repair's help so
# an operator reading either learns it (design D5). Single source of truth.
_CAGG_MAINTENANCE_STANDING_RULE: str = (
    "STANDING RULE: after ANY raw minute_ohlcv chunk restructuring "
    "(e.g. `mt data rechunk`), run `mt data caggs verify`; if parity fails, "
    "run `mt data caggs repair` (rebuilds only the invalidated windows). "
    "After a backfill or restatement older than the 365-day coverage refresh "
    "window, or after a rollup repair, run `mt data caggs rebuild-coverage "
    "--family F --verify`; if a window is PENDING, run `mt data caggs "
    "repair-coverage --family F` (slice 175)."
)

EXIT_PARITY_FAILURE: int = 2
"""caggs verify exit code when any cagg is out of parity (script detector)."""

_TARGET_HELP: str = (
    "Which caggs to act on: current (the live ones, default) or next (the "
    "eligible _next caggs built beside them, slice 172)."
)


def _resolve_minute_granularities(
    granularity_opt: str, *, json_output: bool
) -> tuple[Granularity, ...]:
    """Resolve a --granularity option to minute-cagg Granularity values.

    Accepts ``all`` (the four minute caggs) or a comma-separated subset of
    ``5m,15m,1h,4h``. Daily caggs are out of scope for parity/repair. Exits
    non-zero (via typer) on an unknown or non-minute token.
    """
    from manta_trading.constants import (
        MINUTE_CAGG_GRANULARITIES,
        Granularity,
    )

    if granularity_opt.strip().lower() == "all":
        return MINUTE_CAGG_GRANULARITIES

    valid_minute = ", ".join(g.value for g in MINUTE_CAGG_GRANULARITIES)
    requested = [t.strip() for t in granularity_opt.split(",") if t.strip()]
    resolved: list[Granularity] = []
    for token in requested:
        try:
            gran = Granularity(token)
        except ValueError:
            print_error(
                f"Unknown granularity token '{token}'. Valid: all, {valid_minute}",
                json_mode=json_output,
            )
            raise typer.Exit(1) from None
        if gran not in MINUTE_CAGG_GRANULARITIES:
            print_error(
                f"Granularity '{token}' is not a minute cagg. "
                f"Valid: all, {valid_minute}",
                json_mode=json_output,
            )
            raise typer.Exit(1)
        resolved.append(gran)
    if not resolved:
        print_error(
            f"No granularity selected. Valid: all, {valid_minute}",
            json_mode=json_output,
        )
        raise typer.Exit(1)
    # Preserve the canonical smallest-first order regardless of input order.
    return tuple(g for g in MINUTE_CAGG_GRANULARITIES if g in resolved)


@caggs_app.command("verify")
def caggs_verify(
    ctx: typer.Context,
    granularity_opt: str = typer.Option(
        "all",
        "--granularity",
        help="Minute cagg(s) to verify: all | 5m,15m,1h,4h (default all).",
    ),
    detail: bool = typer.Option(
        False,
        "--detail",
        help="Report per 70-day window instead of the per-year rollup.",
    ),
    target: CaggTarget = typer.Option(
        CaggTarget.CURRENT,
        "--target",
        help=_TARGET_HELP,
    ),
    json_output: bool = typer.Option(False, "--json", help="Emit JSON."),
) -> None:
    """Verify minute-cagg parity against the raw table (read-only).

    Compares each cagg's SUM(minute_count) to the raw COUNT(*) over 70-day
    epoch-grid windows and reports per-year (or per-window with --detail)
    coverage and parity, plus each cagg's chunk count and interval. Exits with
    a non-zero code if ANY cagg is out of parity, so it doubles as a scriptable
    detector for the self-hiding under-materialization corruption class.

    Every query runs under an explicit statement_timeout and cancels its
    server-side backend on interrupt. See the standing rule below.
    """
    from manta_trading.market.maintenance.cagg_parity import (
        WindowParity,
        compute_parity,
    )

    settings = ctx.obj["settings"]
    if not settings.timescale_db_url:
        print_error("MT_TIMESCALE_DB_URL not configured.", json_mode=json_output)
        raise typer.Exit(1)

    granularities = _resolve_minute_granularities(
        granularity_opt, json_output=json_output
    )

    reports = compute_parity(settings.timescale_db_url, granularities, target=target)
    any_failure = any(not r.in_parity for r in reports)

    if json_output:
        payload = []
        for r in reports:
            if detail:
                report_rows: list[dict] = [
                    {
                        "start": w.start.isoformat(),
                        "end": w.end.isoformat(),
                        "raw": w.raw_count,
                        "cagg": w.cagg_count,
                        "coverage": round(w.coverage, 4),
                        "parity": w.parity.value,
                    }
                    for w in r.windows
                ]
            else:
                report_rows = [
                    {
                        "year": y.year,
                        "raw": y.raw_count,
                        "cagg": y.cagg_count,
                        "coverage": round(y.coverage, 4),
                        "parity": y.parity.value,
                    }
                    for y in r.years
                ]
            payload.append({
                "granularity": r.granularity.value,
                "view": r.view_name,
                "raw_total": r.raw_total,
                "cagg_total": r.cagg_total,
                "in_parity": r.in_parity,
                "chunk_count": r.chunk_summary.chunk_count,
                "chunk_interval": (
                    str(r.chunk_summary.chunk_interval)
                    if r.chunk_summary.chunk_interval is not None
                    else None
                ),
                "rows": report_rows,
            })
        print_result(payload, json_mode=True)
        raise typer.Exit(EXIT_PARITY_FAILURE if any_failure else 0)

    for r in reports:
        interval = (
            str(r.chunk_summary.chunk_interval)
            if r.chunk_summary.chunk_interval is not None
            else "—"
        )
        overall = r.cagg_total / r.raw_total if r.raw_total else 0.0
        header = (
            f"{r.granularity.value} ({r.view_name}) — "
            f"{r.chunk_summary.chunk_count} chunks @ {interval} — "
            f"overall coverage {overall * 100:.1f}% — "
            f"{'PARITY' if r.in_parity else 'PARITY FAILURE'}"
        )
        print_result(header, json_mode=False)

        if detail:
            table = make_table(
                "",
                [("Window start", ""), ("Raw", ""), ("Cagg", ""),
                 ("Coverage", ""), ("Parity", "")],
            )
            for w in r.windows:
                table.add_row(
                    str(w.start)[:10],
                    f"{w.raw_count:,}",
                    f"{w.cagg_count:,}",
                    f"{w.coverage * 100:.1f}%",
                    "ok" if w.parity is WindowParity.DONE else "FAIL",
                )
        else:
            table = make_table(
                "",
                [("Year", ""), ("Raw", ""), ("Cagg", ""),
                 ("Coverage", ""), ("Parity", "")],
            )
            for y in r.years:
                table.add_row(
                    str(y.year),
                    f"{y.raw_count:,}",
                    f"{y.cagg_count:,}",
                    f"{y.coverage * 100:.1f}%",
                    "ok" if y.parity is WindowParity.DONE else "FAIL",
                )
        print_result(table, json_mode=False)

    print_result(f"\n{_CAGG_MAINTENANCE_STANDING_RULE}", json_mode=False)
    if any_failure:
        print_error(
            "Parity failure detected — run `mt data caggs repair`.",
            json_mode=False,
        )
    raise typer.Exit(EXIT_PARITY_FAILURE if any_failure else 0)


_EXIT_REPAIR_PREFLIGHT: int = 1
"""caggs repair exit code when pre-flight refuses (jobs unpaused, wrong
interval, headroom not attested) or the DB URL is missing."""

_EXIT_REPAIR_FAILED: int = 2
"""caggs repair exit code when a window rebuild fails mid-sweep."""

_EXIT_REPAIR_INTERRUPTED: int = 130
"""caggs repair exit code on Ctrl-C (128 + SIGINT); resume by re-running."""


@caggs_app.command("repair")
def caggs_repair(
    ctx: typer.Context,
    granularity_opt: str = typer.Option(
        "all",
        "--granularity",
        help="Minute cagg to repair: 5m | 15m | 1h | 4h. A real run repairs "
        "exactly ONE cagg per invocation ('all' and comma lists are refused "
        "with the recommended run order); all/multi are allowed with "
        "--dry-run, which is read-only.",
    ),
    dry_run: bool = typer.Option(
        False,
        "--dry-run",
        help="Print planned windows and per-window parity states; mutate nothing.",
    ),
    assume_headroom_gb: float | None = typer.Option(
        None,
        "--assume-headroom-gb",
        help="Attested free GB on the DB volume (pre-flight cannot read disk "
        "from SQL; required for a real run).",
    ),
    target: CaggTarget = typer.Option(
        CaggTarget.CURRENT,
        "--target",
        help=_TARGET_HELP,
    ),
    repair_order: RepairOrder = typer.Option(
        RepairOrder.OLDEST_FIRST,
        "--order",
        help="Window order of the sweep. newest-first builds the most recent "
        "history first (the eligible rollup build, slice 172).",
    ),
) -> None:
    """Re-materialize under-materialized / re-chunked minute caggs (slice 163).

    For the selected cagg, over 70-day epoch-grid windows oldest→newest: skip
    windows already at parity, else drop_chunks → refresh_continuous_aggregate
    (force) → compress. Rebuilds ONLY the windows a restructuring invalidated,
    so the same command is the standing heal after any raw rechunk.

    ONE CAGG PER RUN: a real repair targets exactly one granularity. The 4h
    cagg is both a repair target and the daemon coverage-index source, so
    pre-flight cannot be satisfied for all four caggs at once — repair 4h
    first (own policies paused), resume its refresh policy and run the
    catch-up refresh (runbook R2), then repair 1h, 15m, 5m with the 4h cagg
    back in service. `--dry-run` may still take all/multi (read-only).

    PRE-FLIGHT (refuses, does not warn): the target cagg's refresh policy AND
    columnstore policy must be paused (job IDs printed if not); the 4h
    coverage cagg's refresh policy must be RUNNING when the target is any
    other cagg; migration 044 must be applied (70-day mat interval); disk
    headroom must be attested via --assume-headroom-gb. Raw-table jobs are
    never touched; the daemon may keep running.

    AVAILABILITY: during each window's drop→refresh interval, consumers of that
    cagg see zero coverage for that one 70-day window (seconds-to-minutes).
    Already-repaired and trailing windows stay served. Run outside market hours
    for zero serving impact.

    RESUMABILITY: safe to Ctrl-C mid-window — the server-side backend is
    cancelled and the next run resumes via each window's parity check (state is
    parity-derived, not transactional).

    STANDING RULE: after ANY raw minute_ohlcv restructuring, run
    `mt data caggs verify`; if parity fails, run this command.

    \b
    Exit codes:
      0    success (or dry run)
      1    DB URL missing, or pre-flight refused
      2    a window rebuild failed
      130  interrupted (Ctrl-C) — re-run to resume
    """
    import psycopg as _psycopg

    from manta_trading.market.maintenance.cagg_repair import (
        REPAIR_RUN_ORDER,
        RepairError,
        run_repair,
    )
    from manta_trading.market.maintenance.rechunk import PreflightError

    # A dry run reports what would change; a real repair calls drop_chunks and
    # refresh_continuous_aggregate, so it needs the migration role (913 D4).
    conninfo = _get_timescale_url(ctx) if dry_run else _get_maintenance_url(ctx)

    granularities = _resolve_minute_granularities(granularity_opt, json_output=False)

    if not dry_run and len(granularities) != 1:
        # An all-cagg (or multi-cagg) real sweep cannot satisfy pre-flight:
        # the 4h cagg must be paused to repair it but running while any other
        # cagg repairs (it feeds the daemon coverage index). One cagg per run,
        # sequenced by the operator.
        order = " -> ".join(g.value for g in REPAIR_RUN_ORDER)
        print_error(
            "A real repair run targets exactly ONE granularity "
            "(--granularity 5m|15m|1h|4h). Recommended sequence: "
            f"{order} — repair 4h first, resume its refresh policy and run "
            "the catch-up refresh (runbook R2), then repair the rest. "
            "Use --dry-run to inspect the all-cagg plan read-only. "
            "See user/runbooks/300-cagg-maintenance-pausing.md",
            json_mode=False,
        )
        raise typer.Exit(_EXIT_REPAIR_PREFLIGHT)

    try:
        result = run_repair(
            conninfo,
            granularities,
            dry_run=dry_run,
            assume_headroom_gb=assume_headroom_gb,
            progress=lambda msg: print(msg, flush=True),
            target=target,
            order=repair_order,
        )
    except PreflightError as exc:
        print_error(f"Pre-flight refused: {exc}", json_mode=False)
        raise typer.Exit(_EXIT_REPAIR_PREFLIGHT) from exc
    except RepairError as exc:
        print_error(f"Repair failed: {exc}", json_mode=False)
        raise typer.Exit(_EXIT_REPAIR_FAILED) from exc
    except KeyboardInterrupt:
        print_error(
            "Interrupted — backend cancelled. Re-run `mt data caggs repair` "
            "to resume (completed windows are skipped via parity).",
            json_mode=False,
        )
        raise typer.Exit(_EXIT_REPAIR_INTERRUPTED) from None
    except _psycopg.OperationalError as exc:
        print_error(f"Database error: {exc}", json_mode=False)
        raise typer.Exit(_EXIT_REPAIR_FAILED) from exc

    mode = "DRY RUN — no changes made" if result.dry_run else "complete"
    print_result(f"\nCagg repair {mode}.", json_mode=False)
    if not result.dry_run:
        # The pre-flight required the target's refresh + columnstore policies
        # paused; nothing resumes them automatically, and an unresumed
        # columnstore policy leaves late-sweep chunks uncompressed while an
        # unresumed refresh policy strands the trailing edge (review F008).
        print_result(
            "\nNEXT: resume this cagg's paused refresh and columnstore "
            "policies (alter_job(<id>, scheduled => true)); if the refresh "
            "policy was paused longer than its start_offset, run the catch-up "
            "refresh_continuous_aggregate over the paused span. "
            "See user/runbooks/300-cagg-maintenance-pausing.md (R2, R4).",
            json_mode=False,
        )
        print_result(f"\n{_CAGG_MAINTENANCE_STANDING_RULE}", json_mode=False)



# ---------------------------------------------------------------------------
# mt data caggs rebuild-coverage — slice 169 Task G
# ---------------------------------------------------------------------------


EXIT_COVERAGE_PENDING: int = 1
"""Coverage commands: at least one judged window is PENDING (slice 175)."""

_EXIT_COVERAGE_REFUSED: int = 2
"""Coverage commands: refused by a pre-flight or the held repair lock."""

_EXIT_COVERAGE_REFRESH_FAILED: int = 3
"""repair-coverage: a window's refresh failed; the jobs were still resumed."""

_EXIT_COVERAGE_RESUME_FAILED: int = 4
"""repair-coverage: a job could not be resumed or confirmed (beats 3)."""

_EXIT_COVERAGE_CANNOT_RUN: int = 5
"""Coverage commands: database error, statement timeout or missing config."""


@caggs_app.command("rebuild-coverage")
def caggs_rebuild_coverage(
    ctx: typer.Context,
    family: str = typer.Option(
        ...,
        "--family",
        help="Which coverage cagg to rebuild: daily | minute. ONE PER RUN. "
        "Run daily first: it is the larger side (64.6 yr vs 22.6) and the one "
        "with the operator-visible symptom.",
    ),
    dry_run: bool = typer.Option(
        False,
        "--dry-run",
        help="Plan and print the sub-windows; mutate nothing. Skips the "
        "policy-paused pre-flight, so it is safe to run at any time.",
    ),
    force: bool = typer.Option(
        False,
        "--force",
        help="Re-materialize sub-windows that already hold rows. Off by "
        "default so an interrupted run resumes cheaply; use when a window is "
        "suspected partially materialized.",
    ),
    subwindow_days: int = typer.Option(
        0,
        "--subwindow-days",
        help="Override the refresh sub-window span. 0 uses REBUILD_SUBWINDOW. "
        "Narrow it on a host with less memory headroom — a single refresh "
        "materializes its whole range as one in-memory tuplestore, outside "
        "work_mem's control.",
    ),
    verify_only: bool = typer.Option(
        False,
        "--verify",
        help="Skip the rebuild; only compare the coverage cagg per window "
        "against its source over the history older than the refresh policy "
        "window (exit 1 on any PENDING window). The head is judged by "
        "`mt data health`'s coverage freshness line, not here.",
    ),
    cagg_target: CaggTarget = typer.Option(
        CaggTarget.CURRENT,
        "--target",
        help=_TARGET_HELP + " next exists for --family minute only, and only on "
        "databases before migration 064 (test fixtures).",
    ),
    json_output: bool = typer.Option(False, "--json", help="Emit JSON."),
) -> None:
    """Rematerialize a coverage cagg over its full history (slice 169 Task G).

    Migrations 051/052 recreate both coverage caggs EMPTY at the narrowed
    bucket width; this is the sweep that fills them. Issued as bounded
    sub-windows, never one call: a refresh materializes its whole range as a
    single in-memory tuplestore outside work_mem's control, which OOM-killed
    the minute rollup rebuild twice on prod (2026-08-11).

    PRE-FLIGHT REFUSES (never warns) unless the target cagg's refresh and
    columnstore policies are paused, resolved from the catalog by job name —
    a refresh racing this sweep silently loses rows (slice 163). For the
    minute family it additionally refuses if minute_4hour_ohlcv's refresh is
    paused: that cagg is this sweep's source. It also
    refuses while a coverage repair holds the repair lock.

    Resumable: each sub-window commits independently, and a re-run skips
    windows that already hold rows. Recovery from any interruption is re-run,
    never rollback.

    Exit codes: 0 rebuilt, or --verify found every judged window DONE (or an
    empty source); 1 a PENDING window, from --verify or from the parity check
    after a rebuild; 2 refused (pre-flight,
    or the repair lock is held); 3 a window's refresh failed; 5 could not run
    (database error, statement timeout, missing configuration, bad --family
    or --target).
    """
    from datetime import timedelta

    import psycopg as _psycopg
    from psycopg.rows import dict_row as _dict_row

    from manta_trading.cli.commands.coverage_report import (
        parity_payload,
        print_parity,
    )
    from manta_trading.constants import COVERAGE_PARITY_STATEMENT_TIMEOUT
    from manta_trading.market.maintenance.cagg_parity import _TimeoutConnection
    from manta_trading.market.maintenance.coverage_parity import (
        compute_coverage_parity,
    )
    from manta_trading.market.maintenance.coverage_rebuild import (
        REBUILD_SUBWINDOW,
        CoverageFamily,
        CoverageRebuildError,
        RebuildProgress,
        SubWindow,
        family_view,
        rebuild_coverage,
    )
    from manta_trading.market.maintenance.rechunk import PreflightError

    settings = ctx.obj["settings"]
    if not settings.timescale_db_url:
        print_error("MT_TIMESCALE_DB_URL not configured.", json_mode=json_output)
        raise typer.Exit(_EXIT_COVERAGE_CANNOT_RUN)

    try:
        target = CoverageFamily(family.strip().lower())
    except ValueError:
        valid = ", ".join(f.value for f in CoverageFamily)
        print_error(
            f"Unknown --family {family!r}. Valid: {valid}", json_mode=json_output
        )
        raise typer.Exit(_EXIT_COVERAGE_CANNOT_RUN) from None

    try:
        view_name = family_view(target, cagg_target)
    except ValueError as exc:
        print_error(str(exc), json_mode=json_output)
        raise typer.Exit(_EXIT_COVERAGE_CANNOT_RUN) from None

    if verify_only:
        try:
            with _TimeoutConnection(
                settings.timescale_db_url,
                statement_timeout=COVERAGE_PARITY_STATEMENT_TIMEOUT,
            ) as conn:
                verified = compute_coverage_parity(conn, target, cagg_target)
        except _psycopg.Error as exc:
            # Process boundary: any database error, including a statement
            # timeout, means the check could not run (exit 5), never a pass.
            print_error(f"coverage parity could not run: {exc}", json_mode=json_output)
            raise typer.Exit(_EXIT_COVERAGE_CANNOT_RUN) from None
        print_parity(verified, json_output=json_output)
        raise typer.Exit(0 if verified.ok else EXIT_COVERAGE_PENDING)

    span = (
        timedelta(days=subwindow_days) if subwindow_days > 0 else REBUILD_SUBWINDOW
    )

    last_counts = {"refreshed": 0, "skipped": 0}

    def _emit_window(progress: RebuildProgress, window: SubWindow) -> None:
        # Which action this window took is derived from which counter moved,
        # so the line reports what actually happened rather than restating the
        # request (a skipped window under --force would otherwise read as
        # "refreshed").
        action = (
            "refreshed" if progress.refreshed > last_counts["refreshed"] else "skipped"
        )
        last_counts["refreshed"] = progress.refreshed
        last_counts["skipped"] = progress.skipped
        done = progress.refreshed + progress.skipped
        print_result(
            f"  [{done}/{progress.total_windows}] {window} {action}",
            json_mode=False,
        )

    try:
        with _psycopg.connect(
            settings.timescale_db_url, autocommit=True, row_factory=_dict_row
        ) as conn:
            result = rebuild_coverage(
                conn,
                target,
                subwindow=span,
                force=force,
                dry_run=dry_run,
                on_progress=_emit_window if not json_output else None,
                target=cagg_target,
            )
            parity = None
            if not dry_run:
                # The sweep left the session at REBUILD_STATEMENT_TIMEOUT.
                conn.execute(
                    f"SET statement_timeout = '{COVERAGE_PARITY_STATEMENT_TIMEOUT}'"
                )
                parity = compute_coverage_parity(conn, target, cagg_target)
    except PreflightError as exc:
        print_error(str(exc), json_mode=json_output)
        raise typer.Exit(_EXIT_COVERAGE_REFUSED) from None
    except CoverageRebuildError as exc:
        print_error(str(exc), json_mode=json_output)
        raise typer.Exit(_EXIT_COVERAGE_REFRESH_FAILED) from None
    except _psycopg.Error as exc:
        # Process boundary: a database error outside a window refresh.
        print_error(f"coverage rebuild could not run: {exc}", json_mode=json_output)
        raise typer.Exit(_EXIT_COVERAGE_CANNOT_RUN) from None

    if json_output:
        payload: dict[str, object] = {
            "family": result.family.value,
            "view": result.view_name,
            "dry_run": dry_run,
            "windows": result.windows,
            "refreshed": result.refreshed,
            "skipped": result.skipped,
            "rows_before": result.rows_before,
            "rows_after": result.rows_after,
            "rows_added": result.rows_added,
            "elapsed_seconds": round(result.elapsed_seconds, 1),
            "subwindow_days": span.days,
        }
        if parity is not None:
            payload["verification"] = parity_payload(parity)
        print_result(payload, json_mode=True)
        _exit_if_pending(parity)
        return

    verb = "Planned" if dry_run else "Rebuilt"
    print_result(
        f"\n{verb} {result.view_name}: {result.refreshed} window(s) refreshed, "
        f"{result.skipped} skipped, of {result.windows} total "
        f"(sub-window {span.days}d).",
        json_mode=False,
    )
    if not dry_run:
        print_result(
            f"Rows: {result.rows_before:,} -> {result.rows_after:,} "
            f"(+{result.rows_added:,}) in {result.elapsed_seconds:.1f}s.",
            json_mode=False,
        )
    if parity is not None:
        print_parity(parity, json_output=False)
        print_result(
            "\nRESUME THE PAUSED JOBS and verify from the catalog — this "
            "command does not resume them:\n"
            "  SELECT job_id, proc_name, hypertable_name, scheduled\n"
            "  FROM timescaledb_information.jobs\n"
            f"  WHERE hypertable_name = '{view_name}';\n"
            "See user/runbooks/300-cagg-maintenance-pausing.md (R4).",
            json_mode=False,
        )
    _exit_if_pending(parity)


def _exit_if_pending(parity: CoverageParity | None) -> None:
    """Exit 1 when a rebuild's own parity check left a window PENDING."""
    if parity is not None and not parity.ok:
        raise typer.Exit(EXIT_COVERAGE_PENDING)


# ---------------------------------------------------------------------------
# mt data caggs repair-coverage — slice 175
# ---------------------------------------------------------------------------


@caggs_app.command("repair-coverage")
def caggs_repair_coverage(
    ctx: typer.Context,
    family: str = typer.Option(
        ...,
        "--family",
        help="Which coverage cagg to repair: daily | minute.",
    ),
    dry_run: bool = typer.Option(
        False,
        "--dry-run",
        help="Print the PENDING windows and exit; take no lock, pause nothing, "
        "refresh nothing. Still resolves the maintenance URL, so it proves the "
        "credential the real run needs.",
    ),
) -> None:
    """Refresh the coverage windows that no longer match their source (slice 175).

    Compares the family's coverage cagg per window against its source over the
    history older than the refresh policy window, then refreshes only the
    PENDING windows and re-checks the whole range.

    THIS COMMAND PAUSES AND RESUMES THE FAMILY'S COVERAGE JOBS ITSELF, under the
    coverage repair lock (which rebuild-coverage also holds). The resume is
    unconditional, so a job a killed earlier run left paused is resumed by
    rerunning this command, even with nothing pending. Run it from the
    trading-data checkout: it needs MT_TIMESCALE_MAINTENANCE_URL (the job owner).

    Exit codes: 0 nothing pending (jobs resumed), or every window DONE after the
    refresh; 1 a window is still PENDING after the refresh; 2 refused (the
    minute parent's refresh is paused, or the repair lock is held); 3 a window's
    refresh failed (the jobs were still resumed); 4 a job could not be resumed
    or confirmed (named in the message; takes precedence over 3); 5 could not
    run (database error, statement timeout, missing configuration).
    """
    import psycopg as _psycopg

    from manta_trading.cli.commands.coverage_report import print_parity
    from manta_trading.constants import COVERAGE_PARITY_STATEMENT_TIMEOUT
    from manta_trading.market.maintenance.cagg_parity import _TimeoutConnection
    from manta_trading.market.maintenance.coverage_jobs import CoverageResumeError
    from manta_trading.market.maintenance.coverage_parity import (
        compute_coverage_parity,
    )
    from manta_trading.market.maintenance.coverage_rebuild import (
        CoverageFamily,
        CoverageRebuildError,
        RebuildProgress,
        SubWindow,
        repair_coverage,
    )
    from manta_trading.market.maintenance.rechunk import PreflightError

    try:
        target = CoverageFamily(family.strip().lower())
    except ValueError:
        valid = ", ".join(f.value for f in CoverageFamily)
        print_error(f"Unknown --family {family!r}. Valid: {valid}", json_mode=False)
        raise typer.Exit(_EXIT_COVERAGE_CANNOT_RUN) from None

    url = _get_maintenance_url(ctx, exit_code=_EXIT_COVERAGE_CANNOT_RUN)

    def _emit_window(progress: RebuildProgress, window: SubWindow) -> None:
        print_result(
            f"  [{progress.refreshed}/{progress.total_windows}] {window} refreshed",
            json_mode=False,
        )

    try:
        with _TimeoutConnection(
            url, autocommit=True, statement_timeout=COVERAGE_PARITY_STATEMENT_TIMEOUT
        ) as conn:
            parity = compute_coverage_parity(conn, target)
            print_parity(parity, json_output=False)
            windows = [SubWindow(w.start, w.end) for w in parity.pending]
            result = repair_coverage(
                conn, target, windows, dry_run=dry_run, on_progress=_emit_window
            )
            if dry_run:
                listed = "".join(f"\n  {w}" for w in windows) or " none"
                print_result(
                    f"\nDry run: {len(windows)} window(s) would be refreshed:{listed}",
                    json_mode=False,
                )
                raise typer.Exit(0)
            if not windows:
                print_result(
                    f"\nNothing pending; the coverage jobs of {result.view_name} "
                    "are resumed and confirmed scheduled.",
                    json_mode=False,
                )
                raise typer.Exit(0)
            # Each refresh window ran at REBUILD_STATEMENT_TIMEOUT.
            conn.execute(
                f"SET statement_timeout = '{COVERAGE_PARITY_STATEMENT_TIMEOUT}'"
            )
            after = compute_coverage_parity(conn, target)
    except PreflightError as exc:
        print_error(str(exc), json_mode=False)
        raise typer.Exit(_EXIT_COVERAGE_REFUSED) from None
    except CoverageResumeError as exc:
        print_error(str(exc), json_mode=False)
        raise typer.Exit(_EXIT_COVERAGE_RESUME_FAILED) from None
    except CoverageRebuildError as exc:
        print_error(f"{exc} The coverage jobs were resumed.", json_mode=False)
        raise typer.Exit(_EXIT_COVERAGE_REFRESH_FAILED) from None
    except _psycopg.Error as exc:
        # Process boundary: any database error, including a statement timeout.
        print_error(f"coverage repair could not run: {exc}", json_mode=False)
        raise typer.Exit(_EXIT_COVERAGE_CANNOT_RUN) from None

    print_result(
        f"\nRefreshed {result.refreshed} window(s) of {result.view_name} in "
        f"{result.elapsed_seconds:.1f}s; jobs resumed. Re-check:",
        json_mode=False,
    )
    print_parity(after, json_output=False)
    raise typer.Exit(0 if after.ok else EXIT_COVERAGE_PENDING)
