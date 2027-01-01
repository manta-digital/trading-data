"""Which stored prices the cutover of stage 1 repairs (slice 195 D4).

EODHD rounded prices below $1 to the cent. A stored bar becomes Polygon's when one of
its prices is below $1 and off, and Alpaca, the third source, agrees with Polygon on
every price of the bar that is off.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import Final, NamedTuple

FIRST_DAY: Final = date(2021, 12, 22)
"""The first session of the saved Polygon answers."""

ROUNDED_PRICE_OFF: Final = Decimal("0.005")
"""A stored price further than this share from Polygon's is off. Half a cent is that
much of $1."""

PRICE_SOURCES_AGREE: Final = Decimal("0.001")
"""Alpaca within this share of Polygon confirms its price."""

_ROUNDED_BELOW: Final = Decimal(1)

_ROUNDING_TAKES: Final = Decimal("0.02")
"""EODHD rounds to the cent, in some series twice. A price further off than this is
wrong for another reason, or another company's, and not this script's to repair."""

_STORED_UNIT: Final = Decimal("0.0001")
"""``daily_ohlcv`` keeps four decimals, so nothing is compared more finely."""


class Prices(NamedTuple):
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal


type DayPrices = Mapping[date, Mapping[str, Prices]]


def as_stored(prices: Prices) -> Prices:
    """``prices`` as the database would keep them."""
    return Prices(*(one.quantize(_STORED_UNIT, ROUND_HALF_UP) for one in prices))


def needs_repair(stored: Prices, polygon: Prices) -> bool:
    """One of the stored prices is below $1 and off. Alpaca has yet to confirm."""
    right = as_stored(polygon)
    if min(right) <= 0:
        return False  # too small to be stored
    pairs = list(zip(stored, right, strict=True))
    if any(
        _is_off(price, truth) and abs(price - truth) > _ROUNDING_TAKES
        for price, truth in pairs
    ):
        return False
    return any(
        price < _ROUNDED_BELOW and _is_off(price, truth) for price, truth in pairs
    )


def is_confirmed(stored: Prices, polygon: Prices, alpaca: Prices | None) -> bool:
    """Alpaca agrees with Polygon on every price of the bar that is off."""
    if alpaca is None:
        return False
    return all(
        abs(third - truth) <= PRICE_SOURCES_AGREE * truth
        for price, truth, third in zip(
            stored, as_stored(polygon), as_stored(alpaca), strict=True
        )
        if _is_off(price, truth)
    )


def _is_off(price: Decimal, truth: Decimal) -> bool:
    return abs(price - truth) > ROUNDED_PRICE_OFF * truth


__all__ = [
    "FIRST_DAY",
    "DayPrices",
    "Prices",
    "as_stored",
    "is_confirmed",
    "needs_repair",
]
