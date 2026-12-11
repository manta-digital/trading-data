"""``mt data off-tape``: mark minute history with off-tape masks (slice 171).

``sweep`` rewrites every chunk that still holds an unevaluated (``NULL``)
mark; see ``market/maintenance/off_tape_sweep.py``. The caller names the
variable that holds the maintenance URL (``--maintenance-url-env``); the tool
reads only that one variable and never takes the URL itself as an argument,
since argv is readable by every user on the host for the whole sweep (#35).

Exit codes: 0 every pending chunk swept (the newest may be deferred while a
minute pass runs); 1 a chunk stayed locked after its retry, or the sweep
stopped on a checksum mismatch; 2 the named variable is invalid, unset or empty.
"""

from __future__ import annotations

import os
import re
from typing import Any

import psycopg
import typer

from manta_trading.constants import (
    OFF_TAPE_SWEEP_KEEPALIVE_COUNT,
    OFF_TAPE_SWEEP_KEEPALIVE_IDLE_SECONDS,
    OFF_TAPE_SWEEP_KEEPALIVE_INTERVAL_SECONDS,
)
from manta_trading.market.maintenance.off_tape_sweep import (
    ChecksumMismatch,
    list_chunks,
    plan,
    run_sweep,
)

off_tape_app = typer.Typer(
    name="off-tape",
    help="Off-tape print marks on minute bars (slice 171).",
    no_args_is_help=True,
)


# An environment variable name. Anything else (a pasted URL, most likely) is
# refused without being echoed, so the secret never reaches a log line.
_ENV_NAME_RE = re.compile(r"[A-Z_][A-Z0-9_]*")


def _url_from_env(name: str) -> str:
    """Read the maintenance URL from the one variable the caller named."""
    if not _ENV_NAME_RE.fullmatch(name):
        typer.echo(
            "--maintenance-url-env takes a variable NAME (e.g. the name of the "
            "variable holding the URL), not the URL; value not shown",
            err=True,
        )
        raise typer.Exit(2)
    # The caller named this variable explicitly, so this is the explicit
    # argument the maintenance-tooling rule asks for, not an ambient read.
    url = os.environ.get(name, "").strip()
    if not url:
        typer.echo(
            f"{name} is unset or empty in this process's environment "
            "(export it in the shell that runs mt-run; sudo drops it)",
            err=True,
        )
        raise typer.Exit(2)
    return url


def _connect(url: str) -> psycopg.Connection[Any]:
    # Keepalives: a chunk statement runs for minutes with no traffic, so a
    # dead server or network would otherwise hang the client forever (#36).
    conn = psycopg.connect(
        url,
        autocommit=True,
        keepalives=1,
        keepalives_idle=OFF_TAPE_SWEEP_KEEPALIVE_IDLE_SECONDS,
        keepalives_interval=OFF_TAPE_SWEEP_KEEPALIVE_INTERVAL_SECONDS,
        keepalives_count=OFF_TAPE_SWEEP_KEEPALIVE_COUNT,
    )
    conn.execute("SET timezone = 'UTC'")
    # One chunk rewrite can outlast a role's statement_timeout; each chunk
    # transaction sets its own lock and statement limits.
    conn.execute("SET statement_timeout = 0")
    return conn


def _dry_run(conn: psycopg.Connection[Any]) -> None:
    chunks = list_chunks(conn)
    swept = plan(conn)
    compressed = sum(chunk.compressed for chunk in swept.pending)
    typer.echo(
        f"chunks: {len(chunks)} total, {len(swept.pending)} to sweep "
        f"({compressed} compressed, {len(swept.pending) - compressed} uncompressed)"
    )
    if swept.deferred:
        names = ", ".join(chunk.name for chunk in swept.deferred)
        typer.echo(f"deferred while a minute pass runs: {names}")


@off_tape_app.command("sweep")
def sweep(
    maintenance_url_env: str = typer.Option(
        ...,
        "--maintenance-url-env",
        help="Name of the environment variable holding the maintenance (DDL) URL.",
    ),
    dry_run: bool = typer.Option(
        False, "--dry-run", help="Report chunks remaining; write nothing."
    ),
) -> None:
    """Mark every minute chunk that still holds unevaluated bars, oldest first."""
    with _connect(_url_from_env(maintenance_url_env)) as conn:
        if dry_run:
            _dry_run(conn)
            return
        try:
            report = run_sweep(conn)
        except ChecksumMismatch as exc:
            typer.echo(f"stopped: {exc}; chunk rolled back", err=True)
            raise typer.Exit(1) from exc
    typer.echo(f"swept {len(report.done)} chunk(s)")
    if report.deferred:
        typer.echo(f"deferred while a minute pass runs: {', '.join(report.deferred)}")
    if report.unlocked:
        typer.echo(f"still locked after retry: {', '.join(report.unlocked)}", err=True)
        raise typer.Exit(1)
