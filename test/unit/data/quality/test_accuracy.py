"""How far a stored price is from its reference (issue #1)."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal

import pytest

from manta_trading.data.historical_minute.alpaca_quotes import QuoteRange
from manta_trading.data.quality.accuracy import ExtendedBar, PricePair


def _pair(high: str, low: str, close: str = "100") -> PricePair:
    """Minutes from ``low`` to ``high`` on a day from 98 to 102."""
    prices = (Decimal(one) for one in (high, low, "102", "98", close))
    return PricePair("X", *prices)


def test_equal_ranges_are_not_off() -> None:
    assert _pair("102", "98").distance == 0


def test_a_false_low_and_a_missing_high_are_off() -> None:
    assert _pair("102", "49").distance == Decimal("0.5")
    assert _pair("51", "98", close="51").distance == Decimal("0.5")


def test_the_closing_auction_may_set_the_low() -> None:
    """AREC on 2026-12-11: the minutes end at 1.21, the auction traded at 1.18."""
    assert _pair("102", "99", close="98").distance == 0


@pytest.mark.parametrize(
    ("high", "low", "distance"),
    [("101", "100", "0"), ("202", "100", "1"), ("101", "50", "0.5")],
)
def test_only_what_lies_outside_the_bid_and_ask_is_off(
    high: str, low: str, distance: str
) -> None:
    when = datetime(2026, 12, 28, 22, 6, tzinfo=UTC)
    bar = ExtendedBar("X", when, Decimal(high), Decimal(low))
    quotes = QuoteRange(Decimal(100), Decimal(101))
    assert bar.distance(quotes) == Decimal(distance)
