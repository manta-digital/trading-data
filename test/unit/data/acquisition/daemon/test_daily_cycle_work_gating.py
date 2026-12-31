"""Cycle-level tests for the slice 912 D1/D6 work gating in run_daily_cycle.

``test_pending_daily_symbols.py`` covers the derivation in isolation. These
tests cover what the cycle *does* with it: that an empty work list short-circuits
before any provider call, that a partial list narrows the scope handed downstream,
and that unactionable symbols are reported once rather than per symbol.
"""

from __future__ import annotations

import logging
from datetime import UTC, datetime, time
from unittest.mock import MagicMock, patch

import pytest
from market_day_support import WEEK, FakeDays

from manta_trading.data.acquisition.daemon.daily import (
    CycleReport,
    DailyWorkList,
    run_daily_cycle,
)
from manta_trading.data.acquisition.daemon.market_days import WalkReport
from manta_trading.data.acquisition.daemon.session_work import SessionToRead
from manta_trading.data.acquisition.quota import QuotaBucket

_UTC = UTC
_MOD = "manta_trading.data.acquisition.daemon.daily"
_WALK = "manta_trading.data.acquisition.daemon.market_days"
_OWED = SessionToRead(
    WEEK[-1], datetime.combine(WEEK[-1], time(21), UTC), owed=True
)


@pytest.fixture(autouse=True)
def _quota_bucket_in_context():
    from manta_trading.data.acquisition.daemon.runner import QUOTA_BUCKET_VAR

    bucket = QuotaBucket(now=lambda: 0.0, sleep=lambda _s: None)
    token = QUOTA_BUCKET_VAR.set(bucket)
    yield bucket
    QUOTA_BUCKET_VAR.reset(token)


class _FakeSettings:
    timescale_db_url = "postgresql://localhost/test"
    eodhd_api_key = "test-key"
    market_db_url = None


class _ExplodingHTTPClient:
    """Any attribute access is a test failure.

    A provider call on a drained scope is the specific waste this slice exists
    to prevent, so the assertion is "the client was never touched", not
    "get() was not called" — the latter would miss post/stream/request.
    """

    def __init__(self, *_args, **_kwargs):
        # Constructing the client is fine — the cycle opens it before deciding
        # whether it has work. Using it is what must not happen.
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def __getattr__(self, name):
        raise AssertionError(
            f"run_daily_cycle touched the HTTP client (.{name}) despite having "
            "no actionable work — this is the billable call D1 exists to avoid"
        )


def _pool_mock() -> MagicMock:
    pool = MagicMock()
    pool.__enter__ = MagicMock(return_value=pool)
    pool.__exit__ = MagicMock(return_value=False)
    conn_ctx = MagicMock()
    conn_ctx.__enter__ = MagicMock(return_value=MagicMock())
    conn_ctx.__exit__ = MagicMock(return_value=False)
    pool.connection.return_value = conn_ctx
    return pool


def _work(
    pending: list[str],
    unactionable: list[str] | None = None,
    unknown: list[str] | None = None,
):
    return lambda *_a, **_k: DailyWorkList(
        pending=list(pending),
        unactionable_no_calendar=list(unactionable or []),
        unknown_symbols=list(unknown or []),
    )


def _cycle(
    work,
    *,
    symbols: list[str] | None,
    owed: list[SessionToRead],
    days: FakeDays,
) -> CycleReport:
    """One cycle with the given work list and owed sessions, and no use of EODHD."""
    with (
        patch(f"{_MOD}.Settings", return_value=_FakeSettings()),
        patch(f"{_MOD}.ConnectionPool", return_value=_pool_mock()),
        patch(f"{_MOD}.httpx.Client", _ExplodingHTTPClient),
        patch(f"{_MOD}.pending_daily_symbols", work),
        patch(f"{_WALK}.sessions_to_read", return_value=owed),
        patch(f"{_WALK}.stocks_to_do", return_value=[]),
    ):
        return run_daily_cycle(symbols=symbols, polygon=days)


def test_drained_scope_makes_no_provider_call():
    """Every symbol already attempted this pass → return without touching HTTP."""
    days = FakeDays()
    with patch(f"{_MOD}._process_daily_symbol") as per_sym:
        report = _cycle(_work([]), symbols=["AAPL", "MSFT"], owed=[], days=days)

    assert report.nothing_actionable is True
    assert report.daily_pass_completed is True
    assert days.asked == []
    per_sym.assert_not_called()


def test_an_owed_session_is_work_for_a_drained_scope():
    """Slice 195 D2: a session Polygon has not answered for is still to do."""
    days = FakeDays()
    report = _cycle(_work([]), symbols=None, owed=[_OWED], days=days)

    assert report.nothing_actionable is False
    assert days.asked == [_OWED.day]


def test_drained_scope_reports_zero_outcomes():
    """A no-op cycle must not fabricate outcome counts."""
    with (
        patch(f"{_MOD}.Settings", return_value=_FakeSettings()),
        patch(f"{_MOD}.ConnectionPool", return_value=_pool_mock()),
        patch(f"{_MOD}.httpx.Client", _ExplodingHTTPClient),
        patch(f"{_MOD}.pending_daily_symbols", _work([])),
    ):
        report = run_daily_cycle(symbols=["AAPL"], polygon=FakeDays())

    assert report.total == 0
    assert report.symbol_outcomes == {}


def test_partial_scope_narrows_to_pending_only():
    """A resumed pass reads only the unreached symbols one by one."""
    with (
        patch(f"{_MOD}.Settings", return_value=_FakeSettings()),
        patch(f"{_MOD}.ConnectionPool", return_value=_pool_mock()),
        patch(f"{_MOD}.httpx.Client"),
        patch(
            f"{_MOD}.pending_daily_symbols",
            _work(["DE", "EOG"], ["NOCAL"], ["GHOST"]),
        ),
        patch(f"{_MOD}.one_by_one", return_value={}) as singles,
        patch(f"{_MOD}.walk_owed_sessions", return_value=WalkReport()) as walk,
    ):
        run_daily_cycle(
            symbols=["AAPL", "BAC", "CAT", "DE", "EOG", "NOCAL", "GHOST"],
            polygon=FakeDays(),
        )

    assert singles.call_args.args[1] == ["DE", "EOG"]
    # The walk derives by itself which stocks still lack a session.
    assert walk.call_args.args[2] == ["AAPL", "BAC", "CAT", "DE", "EOG"]
    assert walk.call_args.kwargs["covers_all"] is False


def test_unactionable_symbols_warn_once_not_per_symbol(caplog):
    """906 per-symbol warnings is how this condition stayed invisible (D6)."""
    unactionable = [f"NOCAL{i}" for i in range(50)]
    with (
        patch(f"{_MOD}.Settings", return_value=_FakeSettings()),
        patch(f"{_MOD}.ConnectionPool", return_value=_pool_mock()),
        patch(f"{_MOD}.httpx.Client", _ExplodingHTTPClient),
        patch(
            f"{_MOD}.pending_daily_symbols",
            _work([], unactionable),
        ),
        caplog.at_level(logging.WARNING, logger=_MOD),
    ):
        report = run_daily_cycle(symbols=unactionable, polygon=FakeDays())

    warnings = [r for r in caplog.records if r.levelno == logging.WARNING]
    assert len(warnings) == 1, f"expected one aggregate warning, got {len(warnings)}"
    assert "50" in warnings[0].getMessage()
    assert report.unactionable_no_calendar == 50


def test_all_unactionable_scope_terminates_without_provider_call():
    """The non-termination D6 prevents: these must not stay pending forever."""
    unactionable = ["NOCAL1", "NOCAL2"]
    days = FakeDays()
    report = _cycle(_work([], unactionable), symbols=unactionable, owed=[], days=days)

    assert report.nothing_actionable is True
    assert report.unactionable_no_calendar == 2
    assert days.asked == []


def test_an_owed_session_is_work_beside_unactionable_symbols():
    report = _cycle(
        _work([], ["NOCAL1", "NOCAL2"]), symbols=None, owed=[_OWED], days=FakeDays()
    )
    assert report.nothing_actionable is False
    assert report.unactionable_no_calendar == 2


def test_pass_boundary_is_derived_from_cycle_start():
    """The boundary handed to the derivation is today's midnight + offset."""
    captured = {}

    def _capture(_conn, symbol_list, boundary):
        captured["boundary"] = boundary
        return DailyWorkList(
            pending=[], unactionable_no_calendar=[], unknown_symbols=[]
        )

    with (
        patch(f"{_MOD}.Settings", return_value=_FakeSettings()),
        patch(f"{_MOD}.ConnectionPool", return_value=_pool_mock()),
        patch(f"{_MOD}.httpx.Client", _ExplodingHTTPClient),
        patch(f"{_MOD}.pending_daily_symbols", _capture),
    ):
        run_daily_cycle(symbols=["AAPL"], polygon=FakeDays())

    boundary = captured["boundary"]
    today = datetime.now(UTC).date()
    assert boundary.tzinfo is not None
    assert boundary.astimezone(_UTC).date() == today
    assert (boundary.hour, boundary.minute) == (0, 30)
