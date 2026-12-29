"""What the daily prices say about a split; the cases are real ones (issue #107)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from manta_trading.data.adjustment.k_factor import Split
from manta_trading.data.adjustment.split_evidence import (
    DailyPrice,
    is_contradicted,
    is_moved,
)


def split(day: str, to: str, from_: str = "1") -> Split:
    return Split("X", date.fromisoformat(day), Decimal(to), Decimal(from_))


def bars(*rows: tuple[str, float, float]) -> list[DailyPrice]:
    return [DailyPrice(date.fromisoformat(day), o, c) for day, o, c in rows]


XLE = bars(("2025-12-03", 91.8, 92.2), ("2025-12-05", 46.0, 45.9))
CRIS = bars(
    ("2026-11-27", 0.343, 0.352),
    ("2026-11-30", 0.348, 0.335),
    ("2026-12-01", 3.76, 3.81),
)
FGL = bars(
    ("2026-11-27", 0.65, 0.68), ("2026-11-30", 0.678, 0.54), ("2026-12-01", 0.537, 0.55)
)


def test_a_jump_by_the_ratio_supports_the_split() -> None:
    assert not is_contradicted(split("2025-12-05", "2"), XLE)


def test_a_jump_some_days_away_still_supports_it() -> None:
    assert not is_contradicted(split("2026-11-30", "1", "12"), CRIS)


def test_prices_without_a_jump_contradict_a_cancelled_split() -> None:
    assert is_contradicted(split("2026-11-30", "1", "10"), FGL)


def test_a_split_the_wrong_way_round_is_not_the_jump() -> None:
    assert is_contradicted(split("2026-11-30", "12"), CRIS)


@pytest.mark.parametrize(
    ("one", "prices"),
    [
        (split("2025-12-05", "2"), []),
        (split("2025-12-05", "2"), XLE[:1]),
        (split("2025-12-05", "2"), XLE[1:]),
        (split("2025-12-05", "1.03"), XLE),
        # Neither nothing nor the split: a big move on the day.
        (
            split("2026-11-30", "10"),
            bars(("2026-11-27", 5, 5), ("2026-11-30", 1.5, 1.5)),
        ),
    ],
)
def test_prices_that_cannot_tell_do_not_contradict(
    one: Split, prices: list[DailyPrice]
) -> None:
    assert not is_contradicted(one, prices)


def test_the_same_ratio_on_a_neighbouring_date_is_the_split_moved() -> None:
    assert is_moved(split("2026-05-07", "5"), [split("2026-05-08", "5")])
    assert is_moved(split("2026-12-14", "30"), [split("2026-12-15", "1", "30")])


def test_another_split_is_not_the_split_moved() -> None:
    old = split("2026-10-27", "1", "10")
    assert not is_moved(old, [split("2026-11-02", "1", "100")])
    assert not is_moved(old, [split("2026-11-23", "1", "10")])
    assert not is_moved(old, [old])
