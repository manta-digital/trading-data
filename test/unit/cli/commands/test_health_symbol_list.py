"""The ``symbol list`` health check (slice 176 D9)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from manta_trading.cli.commands.health import HealthCheck
from manta_trading.cli.commands.health_symbol_list import (
    SYMBOL_LIST_CHECK,
    check_symbol_list,
)
from manta_trading.data.acquisition.pass_runs import PassKind, PassRun, PassRunOutcome
from manta_trading.data.universe.rollup_pending import PendingBucket
from manta_trading.data.universe.symbol_list_report import parse_detail

NOW = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)
COUNTS = "added=10 delisted=3 relisted=1 moved=2 refused=0 pending=0"


def _run(
    outcome: PassRunOutcome, *, ended_ago: timedelta, detail: str | None = COUNTS
) -> PassRun:
    ended = NOW - ended_ago
    return PassRun(
        run_id=uuid.uuid4(),
        pass_kind=PassKind.SYMBOLS,
        hostname="h",
        pid=1,
        started_at=ended - timedelta(minutes=5),
        ended_at=ended,
        outcome=outcome,
        exit_code=0,
        detail=detail,
    )


def _bucket(*, recorded_ago: timedelta, closed_ago: timedelta) -> PendingBucket:
    return PendingBucket(
        "daily_quarterly_ohlcv",
        NOW - closed_ago - timedelta(days=90),
        NOW - closed_ago,
        "NINE",
        "NINE_old3",
        NOW - recorded_ago,
    )


def _check(**kwargs: Any) -> HealthCheck:
    defaults: dict[str, Any] = {
        "last_complete": None,
        "newest_ended": None,
        "pending": [],
    }
    return check_symbol_list(now=NOW, **{**defaults, **kwargs})


def test_no_complete_run_fails() -> None:
    check = _check()
    assert (check.name, check.ok) == (SYMBOL_LIST_CHECK, False)
    assert "no complete run" in check.detail


def test_a_recent_complete_run_is_ok_and_shows_its_counts() -> None:
    complete = _run(PassRunOutcome.COMPLETE, ended_ago=timedelta(hours=5))
    check = _check(last_complete=complete, newest_ended=complete)
    assert check.ok
    assert COUNTS in check.detail and "5.0 h ago" in check.detail


def test_a_complete_run_two_days_old_fails() -> None:
    complete = _run(PassRunOutcome.COMPLETE, ended_ago=timedelta(days=2))
    check = _check(last_complete=complete, newest_ended=complete)
    assert not check.ok and "limit 36 h" in check.detail


def test_a_provider_failure_after_a_two_day_old_complete_run_fails() -> None:
    complete = _run(PassRunOutcome.COMPLETE, ended_ago=timedelta(days=2))
    failed = _run(
        PassRunOutcome.PROVIDER_UNAVAILABLE, ended_ago=timedelta(hours=1), detail="x"
    )
    assert not _check(last_complete=complete, newest_ended=failed).ok


def test_an_incomplete_newest_run_fails_naming_its_pending_tickers() -> None:
    complete = _run(PassRunOutcome.COMPLETE, ended_ago=timedelta(hours=30))
    detail = (
        "added=0 delisted=0 relisted=0 moved=0 refused=0 pending=2\n"
        "ANT  pending: HTTP 500\nBBB  pending: ConnectError"
    )
    incomplete = _run(
        PassRunOutcome.INCOMPLETE, ended_ago=timedelta(hours=1), detail=detail
    )
    check = _check(last_complete=complete, newest_ended=incomplete)
    assert not check.ok
    assert "pending: ANT, BBB" in check.detail


def test_a_pending_bucket_two_days_old_fails_naming_the_command() -> None:
    complete = _run(PassRunOutcome.COMPLETE, ended_ago=timedelta(hours=2))
    stale = _bucket(recorded_ago=timedelta(days=2), closed_ago=timedelta(days=3))
    check = _check(last_complete=complete, newest_ended=complete, pending=[stale])
    assert not check.ok
    assert "mt data caggs refresh --pending" in check.detail


def test_a_pending_bucket_recorded_two_days_ago_but_still_open_is_ok() -> None:
    complete = _run(PassRunOutcome.COMPLETE, ended_ago=timedelta(hours=2))
    still_open = _bucket(recorded_ago=timedelta(days=2), closed_ago=-timedelta(days=30))
    check = _check(last_complete=complete, newest_ended=complete, pending=[still_open])
    assert check.ok


def test_refused_tickers_are_named_in_an_ok_line() -> None:
    detail = (
        "added=0 delisted=0 relisted=0 moved=0 refused=2 pending=0\n"
        "CTX  2 candidates: CTX_old1, CTX_old2\n"
        "DCM  delisted here, bars after DCM_old's last bar"
    )
    complete = _run(
        PassRunOutcome.COMPLETE, ended_ago=timedelta(hours=2), detail=detail
    )
    check = _check(last_complete=complete, newest_ended=complete)
    assert check.ok
    assert "refused: CTX, DCM" in check.detail


def test_parse_detail_skips_a_leading_message_and_unknown_lines() -> None:
    parsed = parse_detail(
        "refused: 4 of 12\n\n"
        + COUNTS
        + "\nCTX  2 candidates: a, b\nX  pending: HTTP 500"
    )
    assert parsed.counts_line == COUNTS
    assert (parsed.refused, parsed.pending) == (("CTX",), ("X",))
    assert parse_detail(None).counts_line is None
