"""The ``symbol list`` row of ``mt data health`` (slice 176 D9).

Fails when the list has not been updated for ``HEALTH_SYMBOL_LIST_STALE_AFTER``
(or never), when the newest ended run left a ticker pending, or when a rollup
bucket has waited for its refresh longer than ``HEALTH_ROLLUP_REFRESH_PENDING_AFTER``.
A refused ticker is named but does not fail the check; it has no end state in
this slice (issue #89). The verdict is pure; ``gather_symbol_list`` does the read.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime
from typing import Any

import psycopg

from manta_trading.cli.commands.health import HealthCheck, ago
from manta_trading.constants import (
    HEALTH_ROLLUP_REFRESH_PENDING_AFTER,
    HEALTH_SYMBOL_LIST_STALE_AFTER,
)
from manta_trading.data.acquisition.pass_runs import (
    PassKind,
    PassRun,
    PassRunOutcome,
    PassRunRepository,
)
from manta_trading.data.universe.rollup_pending import PendingBucket, list_pending
from manta_trading.data.universe.symbol_list_report import parse_detail

SYMBOL_LIST_CHECK = "symbol list"
_REFRESH_COMMAND = "mt data caggs refresh --pending"


def check_symbol_list(
    *,
    now: datetime,
    last_complete: PassRun | None,
    newest_ended: PassRun | None,
    pending: list[PendingBucket],
) -> HealthCheck:
    """The verdict from the newest ``COMPLETE`` run, the newest ended run and
    the pending rollup buckets."""
    problems: list[str] = []
    if last_complete is None or last_complete.ended_at is None:
        problems.append("no complete run")
    elif now - last_complete.ended_at > HEALTH_SYMBOL_LIST_STALE_AFTER:
        hours = HEALTH_SYMBOL_LIST_STALE_AFTER.total_seconds() / 3600
        problems.append(
            f"last complete run {ago(now, last_complete.ended_at)}; limit {hours:.0f} h"
        )
    latest = parse_detail(newest_ended.detail if newest_ended else None)
    if newest_ended is not None and newest_ended.outcome is PassRunOutcome.INCOMPLETE:
        named = ", ".join(latest.pending) or "unnamed tickers"
        problems.append(f"newest run INCOMPLETE; pending: {named}")
    # An open bucket cannot be refreshed until it closes, so its wait starts then.
    waited = [
        bucket
        for bucket in pending
        if now - max(bucket.recorded_at, bucket.bucket_end)
        > HEALTH_ROLLUP_REFRESH_PENDING_AFTER
    ]
    if waited:
        problems.append(
            f"{len(waited)} rollup bucket(s) awaiting refresh; run {_REFRESH_COMMAND}"
        )
    refused = f"; refused: {', '.join(latest.refused)}" if latest.refused else ""
    if problems:
        return HealthCheck(SYMBOL_LIST_CHECK, False, "; ".join(problems) + refused)
    assert last_complete is not None and last_complete.ended_at is not None
    counts = parse_detail(last_complete.detail).counts_line
    return HealthCheck(
        SYMBOL_LIST_CHECK,
        True,
        f"last complete run {ago(now, last_complete.ended_at)}"
        + (f" ({counts})" if counts else "")
        + refused,
    )


def gather_symbol_list(conn: psycopg.Connection[Any], now: datetime) -> HealthCheck:
    """Read the runs and pending buckets through ``conn`` and judge them."""

    @contextmanager
    def connect() -> Iterator[psycopg.Connection[Any]]:
        yield conn

    repository = PassRunRepository(connect)
    return check_symbol_list(
        now=now,
        last_complete=repository.latest_with_outcome(
            PassKind.SYMBOLS, PassRunOutcome.COMPLETE
        ),
        newest_ended=repository.latest_ended(PassKind.SYMBOLS),
        pending=list_pending(conn),
    )
