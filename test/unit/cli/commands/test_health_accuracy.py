"""The verdicts of the accuracy rows (issue #1)."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest

from manta_trading.cli.commands.health_accuracy import (
    check_extended,
    check_regular,
    check_run,
    check_volume,
)
from manta_trading.data.quality.accuracy import SessionAccuracy

NOW = datetime(2027, 1, 15, 12, 0, tzinfo=UTC)
DAY = date(2027, 1, 14)
GOOD = SessionAccuracy(
    session=DAY,
    checked_at=NOW,
    volume_symbols=2_000,
    volume_off=30,
    price_symbols=2_000,
    price_off=30,
    extended_bars=2_800,
    extended_off=5,
    extended_far_off=1,
    examples="regular: DASH 7.2%; extended: none",
)
OLDER = replace(GOOD, session=date(2027, 1, 13))


def test_sound_sessions_pass_with_the_worst_of_them() -> None:
    check = check_regular([GOOD, replace(OLDER, price_off=60)])
    assert check.ok
    assert check.detail == (
        "worst of the last 2 sessions, 2027-01-13: 3.00% of 2,000 liquid symbols off"
        " the daily high or low by more than 0.5% (limit 4.00%)"
    )


@pytest.mark.parametrize(("off", "ok"), [(80, True), (81, False)])
def test_the_limit_of_regular_prices(off: int, ok: bool) -> None:
    check = check_regular([GOOD, replace(OLDER, price_off=off)])
    assert check.ok is ok
    assert ("DASH 7.2%" in check.detail) is not ok


@pytest.mark.parametrize(("off", "ok"), [(60, True), (61, False)])
def test_the_limit_of_volume(off: int, ok: bool) -> None:
    check = check_volume([GOOD, replace(OLDER, volume_off=off)])
    assert check.ok is ok
    assert (
        "of 2,000 liquid symbols off the daily volume by more than 5%" in check.detail
    )


@pytest.mark.parametrize(("off", "ok"), [(14, True), (15, False)])
def test_the_limit_of_extended_prices(off: int, ok: bool) -> None:
    check = check_extended([replace(GOOD, extended_off=off)])
    assert check.ok is ok
    assert "1 more than 2%" in check.detail


def test_a_session_without_quotes_fails() -> None:
    check = check_extended([GOOD, replace(OLDER, extended_bars=0, extended_off=0)])
    assert (check.ok, check.detail) == (False, "2027-01-13: nothing to judge by")


def test_before_the_first_check_both_pass() -> None:
    assert check_volume([]).ok
    assert check_regular([]).ok
    assert check_extended([]).ok


@pytest.mark.parametrize(
    ("age", "ok"),
    [(timedelta(days=3), True), (timedelta(days=3, seconds=1), False)],
)
def test_a_session_left_unchecked_fails(age: timedelta, ok: bool) -> None:
    check = check_run([(DAY, NOW - age)], NOW)
    assert check.ok is ok
    assert (str(DAY) in check.detail) is not ok
