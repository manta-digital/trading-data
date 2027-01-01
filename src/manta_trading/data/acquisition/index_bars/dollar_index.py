"""The US dollar index, calculated from six currency rates (slice 195 D5).

Constant and weights are those of ICE, who publishes the formula in "U.S. Dollar Index
Contracts FAQ", June 2015:
https://www.ice.com/publicdocs/futures_us/ICE_Dollar_Index_FAQ.pdf
ICE uses the middle of bid and ask at its own close; ours are Polygon's closes at
midnight UTC.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from decimal import Decimal
from typing import Final

from manta_trading.api.polygon import DailyBar
from manta_trading.data.acquisition.index_bars.answers import close_only_bar
from manta_trading.logging import get_logger

_logger = get_logger(__name__)

CONSTANT: Final = Decimal("50.14348112")
"""Makes the index 100 in March 1973."""

WEIGHTS: Final[Mapping[tuple[str, str], Decimal]] = {
    ("EUR", "USD"): Decimal("-0.576"),
    ("USD", "JPY"): Decimal("0.136"),
    ("GBP", "USD"): Decimal("-0.119"),
    ("USD", "CAD"): Decimal("0.091"),
    ("USD", "SEK"): Decimal("0.042"),
    ("USD", "CHF"): Decimal("0.036"),
}
"""The exponent of each rate. It is negative where the rate is dollars per unit."""


def dollar_index(rates: Mapping[str, DailyBar]) -> DailyBar | None:
    """The index at the closes of ``rates``; ``None`` if a currency has none."""
    index = CONSTANT
    for (base, quote), weight in WEIGHTS.items():
        rate = _rate(rates, base, quote)
        if rate is None:
            return None
        index *= rate**weight
    return close_only_bar(index)


def dollar_bars(days: Mapping[date, Mapping[str, DailyBar]]) -> dict[date, DailyBar]:
    """The index of each day whose rates are complete."""
    bars: dict[date, DailyBar] = {}
    for day, rates in days.items():
        bar = dollar_index(rates)
        if bar is None:
            _logger.warning("no dollar index on %s: a currency has no usable rate", day)
        else:
            bars[day] = bar
    return bars


def _rate(rates: Mapping[str, DailyBar], base: str, quote: str) -> Decimal | None:
    """The close of the pair, from the pair quoted the other way round if need be."""
    if (bar := rates.get(base + quote)) is not None and bar.close > 0:
        return bar.close
    if (bar := rates.get(quote + base)) is not None and bar.close > 0:
        return 1 / bar.close
    return None


__all__ = ["CONSTANT", "WEIGHTS", "dollar_bars", "dollar_index"]
