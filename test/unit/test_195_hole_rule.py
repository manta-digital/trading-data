"""Whose a missing daily bar is (slice 195 D12), on histories as Alpaca has them."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import pandas as pd
import pytest
from holes_195_support import company
from script_loader import load_script

rule: Any = load_script("cutover_195_hole_rule")

DAYS = [date(2026, 1, 1) + timedelta(days=number) for number in range(300)]


def missing(
    stored: pd.DataFrame | None, traded: pd.DataFrame, end: date = DAYS[-1]
) -> dict[int, bool]:
    """The verdict by the number of the day."""
    found = rule.find_missing_days(
        stored, traded, [], is_session=lambda day: day != DAYS[40], end=end
    )
    return {DAYS.index(day): same for day, same in found}


def test_a_day_without_a_trade_or_a_session_is_not_missing() -> None:
    traded = company(DAYS[:60], 1)
    stored = traded.drop([DAYS[20], DAYS[30], DAYS[40]])
    traded.loc[DAYS[20], "volume"] = 0
    assert missing(stored, traded) == {30: True}
    assert missing(stored, traded, end=DAYS[25]) == {}


@pytest.mark.parametrize(("pause", "same"), [(90, True), (91, False)])
def test_a_long_pause_at_either_end_means_another_holder(
    pause: int, same: bool
) -> None:
    """As ``GOGL`` and ``ADT``: bars of a shipping company, none for months, then ours.
    Alpaca fills the pause with bars without volume."""
    first, last = 10 + pause, 50 + pause
    traded = company(DAYS, 1)
    quiet = [*DAYS[11:first], *DAYS[last + 1 : last + pause]]
    traded.loc[quiet, "volume"] = 0
    traded = traded.iloc[1 : last + pause + 6]
    found = missing(traded.iloc[first - 1 : last], traded)
    before = dict.fromkeys(range(1, 11), same)
    after = dict.fromkeys(range(last + pause, last + pause + 6), same)
    assert found == before | after


@pytest.mark.parametrize(("sessions", "same"), [(10, True), (11, False)])
def test_a_long_run_at_either_end_may_be_an_earlier_company(
    sessions: int, same: bool
) -> None:
    """As ``BAM``, which passed to another company from one day to the next."""
    traded = company(DAYS[50:120], 1)
    found = missing(traded.iloc[sessions:-sessions], traded)
    assert set(found.values()) == {same} and len(found) == 2 * sessions


def test_a_pause_between_two_stored_days_does_not_matter() -> None:
    """There both sides have said whose the ticker is."""
    traded = company(DAYS, 1)
    traded.loc[DAYS[50:149], "volume"] = 0
    stored = traded.drop([*DAYS[50:149], DAYS[149]])
    assert missing(stored, traded) == {149: True}


def test_nothing_stored_tells_nothing() -> None:
    assert missing(None, company(DAYS[:3], 1)) == {0: False, 1: False, 2: False}
