"""Same company, and is the session better (slice 180 D7)."""

from __future__ import annotations

from collections.abc import Sequence
from decimal import Decimal

import pytest

from manta_trading.data.acquisition.alpaca_minutes.identity import (
    PriceRange,
    StagedSymbol,
    is_same_company,
    judge_replacement,
)
from manta_trading.data.quality.minute_volume import SymbolVolume

DAILY = 1_000_000


def staged(
    high: str, low: str, daily: tuple[str, str] | None = ("100", "80")
) -> StagedSymbol:
    return StagedSymbol(
        "AAA",
        100,
        PriceRange(Decimal(high), Decimal(low)),
        None if daily is None else PriceRange(Decimal(daily[0]), Decimal(daily[1])),
    )


@pytest.mark.parametrize(
    ("high", "low", "same"),
    [
        ("100", "80", True),
        ("101", "79.2", True),
        ("99", "80.8", True),
        ("110", "80", True),
        ("99", "72", True),
        ("110.0001", "80", False),
        ("100", "71.9999", False),
        ("101.0001", "79.1999", False),
        ("98.9999", "80.8001", False),
        ("140", "80", False),
    ],
)
def test_one_end_within_1_percent_and_the_other_within_10(
    high: str, low: str, same: bool
) -> None:
    assert is_same_company(staged(high, low)) is same


def test_a_symbol_without_a_range_on_either_side_fails() -> None:
    no_regular_bar = StagedSymbol("AAA", 100, None, PriceRange(Decimal(1), Decimal(1)))

    assert not is_same_company(no_regular_bar)
    assert not is_same_company(staged("100", "80", daily=None))
    assert not is_same_company(staged("0", "0", daily=("0", "0")))


def stored(*ratios: str | None) -> list[SymbolVolume]:
    """One symbol per ratio of minute to daily volume: ``S0``, ``S1`` and so on."""
    return [
        SymbolVolume(
            f"S{i}",
            None if ratio is None else int(Decimal(ratio) * DAILY),
            Decimal(DAILY),
        )
        for i, ratio in enumerate(ratios)
    ]


def taken(ratios: Sequence[str]) -> dict[str, int]:
    return {f"S{i}": int(Decimal(ratio) * DAILY) for i, ratio in enumerate(ratios)}


HALF_WRONG = stored(*["1.5"] * 250, *["1"] * 250)


def test_a_lower_share_replaces() -> None:
    judgement = judge_replacement(HALF_WRONG, taken(["1"]))

    assert judgement.replaced
    assert judgement.taken == ("S0",)
    assert judgement.share_before == Decimal("0.5")
    assert judgement.share_after == Decimal("0.498")


def test_an_equal_share_replaces() -> None:
    """A session loaded again for its prices has the volume it had (issue #114)."""
    judgement = judge_replacement(HALF_WRONG, taken(["2"]))

    assert judgement.replaced
    assert judgement.share_after == judgement.share_before


def test_a_higher_share_keeps() -> None:
    judgement = judge_replacement(HALF_WRONG, taken(["1.5"] * 251))

    assert not judgement.replaced
    assert judgement.share_after == Decimal("0.502")


def test_nothing_taken_keeps() -> None:
    assert not judge_replacement(HALF_WRONG, {}).replaced


def test_too_few_symbols_to_judge_keeps() -> None:
    few = stored(*["1.5"] * 499)

    judgement = judge_replacement(few, taken(["1"] * 499))

    assert not judgement.replaced
    assert judgement.share_before is None
    assert judgement.share_after is None
    # Enough only once the taken bars are in: there is nothing to compare with.
    thin = stored(*["1"] * 499, None)
    assert not judge_replacement(thin, taken(["1"] * 500)).replaced


def test_a_session_without_any_stored_minutes_is_filled() -> None:
    empty = stored(*[None] * 600)

    assert judge_replacement(empty, taken(["1"] * 500)).replaced
    assert not judge_replacement(empty, taken(["1"] * 499)).replaced
