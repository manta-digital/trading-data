"""CLI-side wiring of the symbol-list update (slice 176).

Command bodies live here, not in ``data.py`` (which is already ~4,250 lines);
``data.py`` keeps only the thin registrations.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from functools import partial

import typer
from psycopg_pool import ConnectionPool

from manta_trading.cli.output import print_error
from manta_trading.config import Settings
from manta_trading.constants import SYMBOL_LIST_UPDATE_DAEMON_BUDGET
from manta_trading.data.acquisition.daemon.pass_run_recorder import PassRunRecorder
from manta_trading.data.acquisition.pass_runs import PassRunRepository
from manta_trading.data.universe.rollup_pending import PendingBucket
from manta_trading.logging import get_logger

_logger = get_logger(__name__)


def symbol_list_hook(
    settings: Settings,
    recorder: PassRunRecorder | None,
    pool: ConnectionPool | None,  # type: ignore[type-arg]
    *,
    all_active: bool,
) -> Callable[[], None] | None:
    """The runner's symbol-list update, for an all-active run only (D1).

    A run scoped by ``--symbols`` or ``--list`` returns None: it does not update
    the list. The update needs the pass-run pool for its first-run gate; without
    one (recording is off) the daily cycle runs alone.
    """
    if not all_active:
        return None
    if recorder is None or pool is None:
        _logger.warning(
            "symbol-list update: pass_runs is unavailable; "
            "the daily pass will not update the list"
        )
        return None
    if not settings.timescale_db_url or not settings.eodhd_api_key:
        _logger.warning(
            "symbol-list update: the database URL or EODHD key is unset; skipping"
        )
        return None
    from manta_trading.data.universe.symbol_list_daily import run_for_daily_pass

    return partial(
        run_for_daily_pass,
        database_url=str(settings.timescale_db_url),
        api_key=settings.eodhd_api_key,
        repository=PassRunRepository.from_pool(pool),
        recorder=recorder,
        budget=SYMBOL_LIST_UPDATE_DAEMON_BUDGET,
    )


# --- mt data instruments update (D7) ----------------------------------------------

#: Exit codes of ``instruments update``: 0 COMPLETE, 1 any other outcome, 2 the
#: run lock is held (decided in 12.1; the design names only exit 2).
EXIT_COMPLETE = 0
EXIT_NOT_COMPLETE = 1
EXIT_LOCK_HELD = 2

_COMPARISON_CALL_TIMEOUT_SECONDS = 30.0


def run_instruments_update(settings: Settings, api_key: str, *, dry_run: bool) -> int:
    """Run the update by hand and print its report; returns the exit code.

    The run sets its own quota bucket, for both modes: the comparison calls go
    through ``eodhd_get``, which needs one in ``QUOTA_BUCKET_VAR``. Apply mode
    records a ``symbols`` run, so the first run opens the daily pass's gate.
    """
    import httpx

    from manta_trading.cli.commands._pass_run import pass_run_recorder
    from manta_trading.data.acquisition.daemon.runner import QUOTA_BUCKET_VAR
    from manta_trading.data.acquisition.pass_runs import PassRunOutcome
    from manta_trading.data.acquisition.quota import QuotaBucket
    from manta_trading.data.universe.eodhd_symbol_list_client import (
        EodhdSymbolListClient,
    )
    from manta_trading.data.universe.symbol_list_report import render_report
    from manta_trading.data.universe.symbol_list_update import (
        SymbolListLockHeldError,
        run_symbol_list_update,
    )

    database_url = str(settings.timescale_db_url)
    token = QUOTA_BUCKET_VAR.set(QuotaBucket())
    try:
        with (
            pass_run_recorder(settings) as recorder,
            httpx.Client(timeout=_COMPARISON_CALL_TIMEOUT_SECONDS) as http,
        ):
            try:
                report = run_symbol_list_update(
                    database_url,
                    EodhdSymbolListClient(api_key),
                    http,
                    api_key,
                    dry_run=dry_run,
                    recorder=None if dry_run else recorder,
                )
            except SymbolListLockHeldError:
                print_error("another symbol-list update is running", json_mode=False)
                return EXIT_LOCK_HELD
    finally:
        QUOTA_BUCKET_VAR.reset(token)
    typer.echo(render_report(report))
    return (
        EXIT_COMPLETE
        if report.outcome is PassRunOutcome.COMPLETE
        else EXIT_NOT_COMPLETE
    )


# --- mt data caggs refresh --pending (D4) -----------------------------------------


@dataclass
class PendingRefresh:
    """What ``caggs refresh --pending`` did with each pending bucket."""

    refreshed: list[PendingBucket] = field(default_factory=list)
    waiting: list[PendingBucket] = field(default_factory=list)
    """Buckets that have not closed: no refresh materializes an open bucket."""
    failed: list[PendingBucket] = field(default_factory=list)
    remaining: list[PendingBucket] = field(default_factory=list)
    """Rows still in the table after the 4.2 rule ran."""


def refresh_pending_buckets(maintenance_url: str, now: datetime) -> PendingRefresh:
    """Refresh each ``rollup_refresh_pending`` bucket whose time has passed, then
    delete the rows whose bucket now holds a row for the moved symbol.

    Runs as the maintenance role (a refresh writes the aggregate). Views are
    refreshed in ``SYMBOL_KEYED_ROLLUP_VIEWS`` order, so a coverage view reads
    the rollup it is built on after that one is current.
    """
    import psycopg

    from manta_trading.constants import SYMBOL_KEYED_ROLLUP_VIEWS
    from manta_trading.data.universe.rollup_pending import (
        clear_refreshed_pending,
        list_pending,
    )

    result = PendingRefresh()
    with psycopg.connect(maintenance_url, autocommit=True) as conn:
        order = {view: index for index, view in enumerate(SYMBOL_KEYED_ROLLUP_VIEWS)}
        pending = sorted(
            list_pending(conn),
            key=lambda row: (order.get(row.view_name, len(order)), row.bucket_start),
        )
        for bucket in pending:
            if bucket.bucket_end > now:
                result.waiting.append(bucket)
                continue
            try:
                conn.execute(
                    "CALL refresh_continuous_aggregate("
                    "%s, %s::timestamptz, %s::timestamptz)",
                    (bucket.view_name, bucket.bucket_start, bucket.bucket_end),
                )
            except psycopg.Error:
                # Swallowed on purpose: the bucket stays in rollup_refresh_pending
                # and is listed as failed (exit 1), and the others still refresh.
                _logger.exception(
                    "caggs refresh --pending: %s %s failed",
                    bucket.view_name,
                    bucket.bucket_start,
                )
                result.failed.append(bucket)
                continue
            result.refreshed.append(bucket)
        result.remaining = clear_refreshed_pending(conn)
    return result


def render_pending_refresh(result: PendingRefresh) -> str:
    def _line(bucket: PendingBucket) -> str:
        start = bucket.bucket_start.astimezone(UTC).date()
        end = bucket.bucket_end.astimezone(UTC).date()
        return f"    {bucket.new_symbol}  {bucket.view_name}  {start}..{end}"

    lines = [f"Refreshed {len(result.refreshed)} bucket(s)"]
    lines += [_line(b) for b in result.refreshed]
    lines.append(f"Waiting for the bucket to close: {len(result.waiting)}")
    lines += [_line(b) for b in result.waiting]
    if result.failed:
        lines.append(f"Refresh failed: {len(result.failed)}")
        lines += [_line(b) for b in result.failed]
    lines.append(f"Still pending: {len(result.remaining)}")
    return "\n".join(lines)


def run_caggs_refresh_pending(maintenance_url: str, json_output: bool) -> int:
    """``caggs refresh --pending``: print the outcome; exit 1 if a refresh failed."""
    from manta_trading.cli.output import print_result

    result = refresh_pending_buckets(maintenance_url, datetime.now(UTC))
    if json_output:
        print_result(
            {
                name: [b.view_name + " " + b.bucket_start.isoformat() for b in rows]
                for name, rows in vars(result).items()
            },
            json_mode=True,
        )
    else:
        typer.echo(render_pending_refresh(result))
    return 1 if result.failed else 0
