"""The verdict of the ``minute session loads`` row (slice 180, D10)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import pytest

from manta_trading.cli.commands.health_minute_loads import (
    MinuteLoads,
    check_minute_loads,
)

NOW = datetime(2027, 1, 15, 12, 0, tzinfo=UTC)
MOMENT = timedelta(seconds=1)
ROLLUP_LIMIT = timedelta(hours=24)
QUIET_LIMIT = timedelta(days=3)


def _loads(
    *,
    left: int = 700,
    newest: timedelta | None = timedelta(hours=1),
    first: timedelta | None = timedelta(days=20),
    unrefreshed: tuple[tuple[date, timedelta], ...] = (),
) -> MinuteLoads:
    """A ledger whose times are given as ages at :data:`NOW`."""
    return MinuteLoads(
        replaced=160,
        kept=10,
        left=left,
        first_load=None if first is None else NOW - first,
        newest_history=None if newest is None else NOW - newest,
        unrefreshed=tuple((session, NOW - age) for session, age in unrefreshed),
    )


def test_a_running_history_passes_with_its_counts() -> None:
    check = check_minute_loads(_loads(), now=NOW)
    assert check.ok
    assert check.detail == "history: 160 sessions replaced, 10 kept, 700 left"


def test_an_empty_ledger_passes_and_says_so() -> None:
    empty = MinuteLoads(0, 0, 870, None, None, ())
    check = check_minute_loads(empty, now=NOW)
    assert (check.ok, check.detail) == (True, "no session is loaded yet")


@pytest.mark.parametrize(
    ("age", "ok"), [(ROLLUP_LIMIT, True), (ROLLUP_LIMIT + MOMENT, False)]
)
def test_rollups_not_refreshed_for_a_day_fail(age: timedelta, ok: bool) -> None:
    waiting = ((date(2027, 1, 13), age), (date(2027, 1, 14), timedelta(hours=1)))
    check = check_minute_loads(_loads(unrefreshed=waiting), now=NOW)
    assert check.ok is ok
    if not ok:
        assert "the rollups of 1 published sessions are not refreshed" in check.detail
        assert "24 hours (first 2027-01-13)" in check.detail
        assert "160 sessions replaced" in check.detail


@pytest.mark.parametrize(
    ("age", "ok"), [(QUIET_LIMIT, True), (QUIET_LIMIT + MOMENT, False)]
)
def test_a_history_quiet_for_three_days_fails(age: timedelta, ok: bool) -> None:
    check = check_minute_loads(_loads(newest=age), now=NOW)
    assert check.ok is ok
    if not ok:
        assert "none finished since 2027-01-12 11:59 UTC" in check.detail


@pytest.mark.parametrize(
    ("age", "ok"), [(QUIET_LIMIT, True), (QUIET_LIMIT + MOMENT, False)]
)
def test_a_history_that_never_started_counts_from_the_first_load(
    age: timedelta, ok: bool
) -> None:
    assert check_minute_loads(_loads(newest=None, first=age), now=NOW).ok is ok


def test_a_finished_history_passes_however_old_it_is() -> None:
    check = check_minute_loads(_loads(left=0, newest=timedelta(days=400)), now=NOW)
    assert check.ok


def test_both_failures_are_named() -> None:
    waiting = ((date(2027, 1, 10), timedelta(days=5)),)
    check = check_minute_loads(
        _loads(newest=timedelta(days=5), unrefreshed=waiting), now=NOW
    )
    assert not check.ok
    assert "not refreshed" in check.detail and "none finished" in check.detail
