"""One run of the daily symbol-list update (slice 176 D1, D2, D5, D6).

Fetch the two EODHD lists, diff them against the stocks in ``instruments``, apply the
guard, separate reused tickers (move each old company's stored data to its
``_old`` twin), then recompute the diff and apply it. The same function serves
the daily pass and ``mt data instruments update``; ``dry_run`` makes every
decision the apply run would and writes nothing.

The run lock is a session advisory lock on a connection of its own, held for
the whole run. Moves and every other statement use a second connection, which
therefore holds no advisory lock when a move starts (D3).
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any, Protocol

import httpx
import psycopg
from psycopg.rows import dict_row

from manta_trading.api.eodhd_sync import redact_token
from manta_trading.constants import (
    DAILY_OHLCV_TABLE,
    MINUTE_OHLCV_TABLE,
    SYMBOL_LIST_UPDATE_LOCK_KEY,
)
from manta_trading.data.acquisition.daemon.pass_run_recorder import PassRunRecorder
from manta_trading.data.acquisition.pass_runs import PassKind, PassRunOutcome
from manta_trading.data.base.instrument_registry import InstrumentRegistry
from manta_trading.data.universe.eodhd_classification import EodhdType
from manta_trading.data.universe.move_history import (
    MoveLockUnavailableError,
    TickerMove,
    move_history,
)
from manta_trading.data.universe.rebuild import fetch_v1_universe
from manta_trading.data.universe.reused_tickers import (
    DEADLINE_ERROR_TYPE,
    MoveSearch,
    PendingTicker,
    find_moves,
)
from manta_trading.data.universe.rollup_pending import (
    clear_refreshed_pending,
    list_pending,
)
from manta_trading.data.universe.symbol_list_diff import (
    SymbolListDiff,
    diff_symbol_list,
    project_moves,
)
from manta_trading.data.universe.symbol_list_outcome import (
    PROVIDER_ERRORS,
    delist_guard_refusal,
    outcome_for,
)
from manta_trading.data.universe.symbol_list_report import MoveLine, SymbolListReport
from manta_trading.logging import get_logger

_logger = get_logger(__name__)

_INSTRUMENT_COLUMNS = (
    "instrument_id, symbol, name, eodhd_type, eodhd_exchange, delisted_at_eodhd"
)


class SymbolListLockHeldError(Exception):
    """Another symbol-list update holds the run lock."""


class SymbolListSource(Protocol):
    """The two EODHD list calls (``EodhdSymbolListClient`` serves them)."""

    async def fetch_active_us(self) -> list[dict]: ...

    async def fetch_delisted_us(self) -> list[dict]: ...


@contextmanager
def symbol_list_run_lock(database_url: str) -> Iterator[None]:
    """Hold the run lock for the block, or raise ``SymbolListLockHeldError``.

    The lock is a session lock on its own connection; closing the connection
    in the ``finally`` releases it, even if the run dies.
    """
    conn = psycopg.connect(database_url, autocommit=True)
    try:
        row = conn.execute(
            "SELECT pg_try_advisory_lock(%s)", (SYMBOL_LIST_UPDATE_LOCK_KEY,)
        ).fetchone()
        if row is None or not row[0]:
            raise SymbolListLockHeldError("another symbol-list update is running")
        yield
    finally:
        conn.close()


def run_symbol_list_update(
    database_url: str,
    source: SymbolListSource,
    http: httpx.Client,
    api_key: str,
    *,
    dry_run: bool,
    recorder: PassRunRecorder | None = None,
    deadline: float | None = None,
) -> SymbolListReport:
    """Run the update and return its report.

    Args:
        database_url: The application role's URL.
        source: The EODHD symbol-list client.
        http: The client for the comparison calls (needs a quota bucket in
            ``QUOTA_BUCKET_VAR``).
        api_key: EODHD API token.
        dry_run: Decide everything, write nothing, take no lock, record no run.
        recorder: Writes the ``symbols`` ``pass_runs`` row (apply mode only).
        deadline: A ``time.monotonic()`` instant after which no ticker is
            checked or moved; None for no limit.

    Raises:
        SymbolListLockHeldError: Another run holds the lock (apply mode).
        Exception: Anything unexpected, after the run is closed ``FAILED``.
    """
    if dry_run:
        return _execute(database_url, source, http, api_key, True, deadline)
    with symbol_list_run_lock(database_url):
        run_id = recorder.open(PassKind.SYMBOLS) if recorder else None
        try:
            report = _execute(database_url, source, http, api_key, False, deadline)
        except Exception as exc:
            _logger.exception("symbol-list update failed")
            if recorder:
                recorder.close(
                    run_id,
                    outcome=PassRunOutcome.FAILED,
                    exit_code=1,
                    detail=redact_token(f"{type(exc).__name__}: {exc}"),
                )
            raise
        if recorder:
            recorder.close(
                run_id,
                outcome=report.outcome,
                exit_code=0 if report.outcome is PassRunOutcome.COMPLETE else 1,
                detail=report.detail,
            )
        return report


def _execute(
    database_url: str,
    source: SymbolListSource,
    http: httpx.Client,
    api_key: str,
    dry_run: bool,
    deadline: float | None,
) -> SymbolListReport:
    report = SymbolListReport(dry_run=dry_run)
    with psycopg.connect(database_url, autocommit=True) as conn:
        try:
            eodhd_rows = asyncio.run(fetch_v1_universe(source))  # type: ignore[arg-type]
        except PROVIDER_ERRORS as exc:
            # Swallowed on purpose: an unreachable provider is a named run
            # outcome (PROVIDER_UNAVAILABLE), not a failure of this run.
            # An httpx error's text can carry the request URL, and with it the
            # api_token: redact before it reaches the log, pass_runs or a report.
            reason = redact_token(f"{type(exc).__name__}: {exc}")
            _logger.error("symbol-list update: the list fetch failed: %s", reason)
            report.outcome = PassRunOutcome.PROVIDER_UNAVAILABLE
            report.message = reason
            return report
        report.eodhd_delisted = sum(1 for r in eodhd_rows if r["delisted_at_eodhd"])
        report.eodhd_active = len(eodhd_rows) - report.eodhd_delisted

        existing = _load_instruments(conn)
        first = diff_symbol_list(eodhd_rows, existing)
        active_rows = sum(1 for row in existing if not row["delisted_at_eodhd"])
        refusal = delist_guard_refusal(len(first.delisted), active_rows)
        if refusal:
            report.outcome = PassRunOutcome.FAILED
            report.message = refusal
            return report

        search = find_moves(
            conn,
            http,
            api_key,
            first.new_twins,
            {row["symbol"]: row for row in existing},
            deadline=deadline,
        )
        made = _make_moves(conn, search, report, dry_run, deadline)
        if not dry_run:
            clear_refreshed_pending(conn)
        report.waiting_buckets = list_pending(conn)

        untouched = frozenset(
            [item.ticker for item in report.refused]
            + [item.ticker for item in report.pending]
        )
        final = diff_symbol_list(eodhd_rows, project_moves(existing, made), untouched)
        _count(report, final)
        if not dry_run:
            _write(database_url, final)
        report.outcome = outcome_for(report.pending)
    return report


def _load_instruments(conn: psycopg.Connection[Any]) -> list[dict[str, Any]]:
    """The stocks. The list names no index, so one here would count as delisted."""
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            f"SELECT {_INSTRUMENT_COLUMNS} FROM instruments"  # noqa: S608
            " WHERE eodhd_type <> %s",
            (str(EodhdType.INDEX),),
        )
        return list(cur.fetchall())


def _make_moves(
    conn: psycopg.Connection[Any],
    search: MoveSearch,
    report: SymbolListReport,
    dry_run: bool,
    deadline: float | None,
) -> list[TickerMove]:
    """Make each move (apply) or accept it (dry run); a move that cannot be made
    leaves its ticker pending and the others still move."""
    report.refused = list(search.refused)
    report.pending = list(search.pending)
    report.twins_not_holder = search.twins_not_holder
    made: list[TickerMove] = []
    for move in search.moves:
        if not dry_run and deadline is not None and time.monotonic() > deadline:
            report.pending.append(PendingTicker(move.old_symbol, DEADLINE_ERROR_TYPE))
            continue
        line = _describe(conn, move)
        if not dry_run:
            try:
                move_history(conn, move)
            except (MoveLockUnavailableError, psycopg.Error) as exc:
                # Swallowed on purpose (D2): move_history rolled the move back,
                # so the ticker is pending and retried by the next run, and the
                # other tickers still move.
                _logger.exception(
                    "symbol-list update: move of %s to %s failed",
                    move.old_symbol,
                    move.new_symbol,
                )
                report.pending.append(
                    PendingTicker(move.old_symbol, type(exc).__name__)
                )
                continue
        made.append(move)
        report.moves.append(line)
    return made


def _describe(conn: psycopg.Connection[Any], move: TickerMove) -> MoveLine:
    """What the move takes, for the report. The minute count stops at UTC
    midnight ending the cutoff day; the move itself stops at midnight in the
    instrument's calendar zone, so a split's count may differ by a few rows."""
    cutoff = move.cutoff_day
    daily = conn.execute(
        f"SELECT min(day), max(day), count(*) FROM ("  # noqa: S608
        f"SELECT (time AT TIME ZONE 'UTC')::date AS day FROM {DAILY_OHLCV_TABLE} "
        "WHERE symbol = %s) AS bars WHERE %s::date IS NULL OR day <= %s::date",
        (move.old_symbol, cutoff, cutoff),
    ).fetchone()
    minute = conn.execute(
        f"SELECT count(*) FROM {MINUTE_OHLCV_TABLE} "  # noqa: S608
        "WHERE symbol = %s AND (%s::date IS NULL "
        "OR time < (%s::date + 1)::timestamp AT TIME ZONE 'UTC')",
        (move.old_symbol, cutoff, cutoff),
    ).fetchone()
    assert daily is not None and minute is not None
    return MoveLine(
        ticker=move.old_symbol,
        twin=move.new_symbol,
        kind=move.kind,
        first_bar=daily[0],
        last_bar=daily[1],
        daily_bars=daily[2],
        minute_bars=minute[0],
    )


def _count(report: SymbolListReport, diff: SymbolListDiff) -> None:
    report.added_delisted = sum(1 for row in diff.inserts if row["delisted_at_eodhd"])
    report.added_active = len(diff.inserts) - report.added_delisted
    report.marked_delisted = len(diff.delisted)
    report.marked_active = len(diff.relisted)
    report.refreshed = len(diff.refreshed)


def _write(database_url: str, diff: SymbolListDiff) -> None:
    registry = InstrumentRegistry(conninfo=database_url)
    try:
        registry.apply_symbol_list_changes(
            diff.inserts, diff.delisted, diff.relisted, diff.refreshed
        )
    finally:
        registry.close()
