"""``daily_pass_completed`` means the walk reached the end (922 review F004).

The flag decides whether ``mt data overview`` reports the daily pass as
COMPLETE or INCOMPLETE, so a pass that stopped early must not claim to have
finished. A walk over the sessions returns normally in each of these cases, so
the flag has to come from the walk and not from its return.

These tests drive the real walk through ``run_daily_cycle``, with the provider
and the storage stubbed.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import ExitStack
from datetime import UTC, datetime, time
from unittest.mock import MagicMock, patch

import pytest
from market_day_support import WEEK, FakeDays

from manta_trading.data.acquisition.daemon.daily import (
    CycleReport,
    DailyWorkList,
    run_daily_cycle,
)
from manta_trading.data.acquisition.daemon.market_days import SessionsFailedError
from manta_trading.data.acquisition.daemon.session_work import SessionToRead
from manta_trading.data.acquisition.state import LastAttemptOutcome

_DAILY = "manta_trading.data.acquisition.daemon.daily"
_WALK = "manta_trading.data.acquisition.daemon.market_days"
_SYMBOLS = ["AAPL", "MSFT"]
_FRIDAY = WEEK[-1]


@pytest.fixture(autouse=True)
def _one_owed_session() -> Iterator[None]:
    """One session is owed, for the two stocks; everything stored is a stub."""
    settings = MagicMock(timescale_db_url="postgresql://ts/db", eodhd_api_key="testkey")
    owed = SessionToRead(_FRIDAY, datetime.combine(_FRIDAY, time(21), UTC), True)
    work = DailyWorkList(
        pending=_SYMBOLS, unactionable_no_calendar=[], unknown_symbols=[]
    )
    with ExitStack() as stack:
        for target, value in {
            f"{_DAILY}.Settings": MagicMock(return_value=settings),
            f"{_DAILY}.ConnectionPool": MagicMock(),
            f"{_DAILY}.pending_daily_symbols": MagicMock(return_value=work),
            f"{_DAILY}.new_stocks": MagicMock(return_value=[]),
            f"{_WALK}.sessions_to_read": MagicMock(return_value=[owed]),
            f"{_WALK}.new_stocks": MagicMock(return_value=[]),
            f"{_WALK}.stocks_to_do": MagicMock(return_value=_SYMBOLS),
            f"{_WALK}.store_stock": MagicMock(return_value=LastAttemptOutcome.SUCCESS),
            f"{_WALK}.mark_answered": MagicMock(),
        }.items():
            stack.enter_context(patch(target, value))
        yield


def _run(
    days: FakeDays | None = None,
    *,
    should_continue: Callable[[], bool] | None = None,
) -> CycleReport:
    return run_daily_cycle(
        polygon=days or FakeDays(_SYMBOLS), should_continue=should_continue
    )


def _after(checks: int) -> Callable[[], bool]:
    """A stop request that comes after so many checks."""
    answers = iter([True] * checks)
    return lambda: next(answers, False)


def test_every_symbol_attempted_sets_the_flag() -> None:
    report = _run()
    assert report.daily_pass_completed is True
    assert report.nothing_actionable is False
    assert list(report.symbol_outcomes) == _SYMBOLS


class TestAnInterruptedWalkIsNot:
    """Each of these returns normally, for a pass that stopped early."""

    def test_shutdown_before_the_provider_call(self) -> None:
        days = FakeDays(_SYMBOLS)
        report = _run(days, should_continue=_after(0))
        assert days.asked == []
        assert report.daily_pass_completed is False
        assert report.symbol_outcomes == {}

    def test_shutdown_between_symbols(self) -> None:
        """One check before the session and one before each stock."""
        report = _run(should_continue=_after(2))
        assert report.daily_pass_completed is False
        assert len(report.symbol_outcomes) == 1

    def test_the_newest_session_is_not_published_yet(self) -> None:
        report = _run(FakeDays(_SYMBOLS, unpublished=[_FRIDAY]))
        assert report.daily_pass_completed is False
        assert report.nothing_actionable is False
        assert report.symbol_outcomes == {}


def test_a_failed_read_raises_after_the_walk() -> None:
    """The runner records the pass as FAILED, so no report says COMPLETE."""
    with pytest.raises(SessionsFailedError, match=str(_FRIDAY)):
        _run(FakeDays(_SYMBOLS, refused=[_FRIDAY]))
