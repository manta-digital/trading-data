"""The symbol-list update as the daily pass runs it (slice 176 D1).

``run_for_daily_pass`` is what the runner calls before each daily cycle. It
never makes the first run: until a ``COMPLETE`` ``symbols`` run exists, it
does nothing and opens no run. A held run lock, a provider error and a guard
refusal are logged and the daily cycle goes on; an unexpected exception
reaches the runner, which logs it and runs the cycle anyway.
"""

from __future__ import annotations

import time
from datetime import timedelta

import httpx
import psycopg

from manta_trading.data.acquisition.daemon.pass_run_recorder import PassRunRecorder
from manta_trading.data.acquisition.pass_runs import (
    PassKind,
    PassRunOutcome,
    PassRunRepository,
)
from manta_trading.data.universe.eodhd_symbol_list_client import EodhdSymbolListClient
from manta_trading.data.universe.symbol_list_update import (
    SymbolListLockHeldError,
    run_symbol_list_update,
)
from manta_trading.logging import get_logger

_logger = get_logger(__name__)

_COMPARISON_CALL_TIMEOUT_SECONDS = 30.0


def first_run_done(repository: PassRunRepository) -> bool:
    """True once a ``symbols`` run has ended ``COMPLETE`` (the D1 gate)."""
    done = repository.latest_with_outcome(PassKind.SYMBOLS, PassRunOutcome.COMPLETE)
    return done is not None


def run_for_daily_pass(
    *,
    database_url: str,
    api_key: str,
    repository: PassRunRepository,
    recorder: PassRunRecorder | None,
    budget: timedelta,
) -> None:
    """Update the symbol list ahead of a daily cycle, within ``budget``."""
    try:
        gate_open = first_run_done(repository)
    except psycopg.Error:
        # Without the gate's answer the safe course is the daily cycle alone.
        _logger.exception("symbol-list update: could not read pass_runs; skipping")
        return
    if not gate_open:
        _logger.info(
            "symbol-list update: no complete run yet; run 'mt data instruments update'"
        )
        return
    deadline = time.monotonic() + budget.total_seconds()
    with httpx.Client(timeout=_COMPARISON_CALL_TIMEOUT_SECONDS) as http:
        try:
            report = run_symbol_list_update(
                database_url,
                EodhdSymbolListClient(api_key),
                http,
                api_key,
                dry_run=False,
                recorder=recorder,
                deadline=deadline,
            )
        except SymbolListLockHeldError:
            _logger.info("symbol-list update: another run holds the lock; skipping")
            return
    if report.outcome is not PassRunOutcome.COMPLETE:
        _logger.warning(
            "symbol-list update ended %s: %s", report.outcome, report.detail
        )
