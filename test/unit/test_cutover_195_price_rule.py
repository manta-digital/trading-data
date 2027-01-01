"""Which rounded prices become Polygon's (slice 195 D4)."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
from script_loader import load_script

rule: Any = load_script("cutover_195_price_rule")

TRUTH = ("0.4899", "0.63", "0.4807", "0.59")


def prices(*values: str) -> Any:
    return rule.Prices(*map(Decimal, values))


def repaired(
    stored: tuple[str, ...],
    polygon: tuple[str, ...] = TRUTH,
    alpaca: tuple[str, ...] | None = TRUTH,
) -> bool:
    right = prices(*polygon)
    third = None if alpaca is None else prices(*alpaca)
    return bool(
        rule.needs_repair(prices(*stored), right)
        and rule.is_confirmed(prices(*stored), right, third)
    )


OPEN_OFF = ("0.50", "0.63", "0.4807", "0.59")
OPEN_AND_LOW_OFF = ("0.50", "0.63", "0.49", "0.59")


@pytest.mark.parametrize(
    ("alpaca", "expected"),
    [
        (TRUTH, True),
        (("0.4895", "0.64", "0.48", "0.60"), True),
        (("0.4893", *TRUTH[1:]), False),
        (("0.50", *TRUTH[1:]), False),
        (None, False),
    ],
    ids=[
        "the same",
        "0.08% off, and other prices do not count",
        "0.12% off",
        "agrees with the stored one",
        "no bar",
    ],
)
def test_alpaca_has_to_confirm_the_price_that_is_off(
    alpaca: tuple[str, ...] | None, expected: bool
) -> None:
    assert repaired(OPEN_OFF, alpaca=alpaca) is expected


def test_every_price_that_is_off_has_to_be_confirmed() -> None:
    assert repaired(OPEN_AND_LOW_OFF)
    assert not repaired(OPEN_AND_LOW_OFF, alpaca=("0.4899", "0.63", "0.49", "0.59"))


@pytest.mark.parametrize(
    ("stored", "polygon"),
    [
        (("1.05", "1.20", "1.00", "1.10"), ("1.0499", "1.25", "1.0201", "1.10")),
        (("0.4918", "0.6325", "0.4826", "0.5923"), TRUTH),
        (("0.0002", "0.0002", "0.0002", "0.0002"), ("0.00016",) * 4),
        (("0.0001", "0.0001", "0.0001", "0.0001"), ("0.00004",) * 4),
    ],
    ids=["$1 or more", "within 0.4%", "as near as is stored", "too small to store"],
)
def test_other_bars_stay(stored: tuple[str, ...], polygon: tuple[str, ...]) -> None:
    assert not repaired(stored, polygon, polygon)


def test_a_bar_across_one_dollar_is_repaired() -> None:
    """Its close is above $1 and off as well."""
    polygon = ("0.985", "1.02", "0.985", "1.01")
    stored = ("0.98", "1.02", "0.98", "1.02")
    assert repaired(stored, polygon, polygon)
    assert not repaired(stored, polygon, ("0.985", "1.02", "0.985", "1.02"))


def test_more_than_rounding_explains_is_left_alone() -> None:
    truth = ("0.50", "0.62", "0.48", "0.59")
    assert repaired(("0.50", "0.62", "0.48", "0.60"), truth, truth)
    assert not repaired(("0.50", "0.62", "0.48", "0.63"), truth, truth)
