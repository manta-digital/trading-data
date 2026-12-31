"""What is constant about each market the instrument metadata route describes
(194 D3 to D6). Constants only: nothing here reads a database."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from manta_trading.api_server.models.instruments import (
    AdjustmentBasis,
    Continuity,
    MarketId,
)
from manta_trading.constants import AssetClass, BarStamp, Granularity

__all__ = [
    "ASSET_CLASS_MARKET",
    "KALSHI_CURRENCY",
    "KALSHI_TIMEZONE",
    "MARKET_MULTIPLIER",
    "MONEY_MULTIPLIER_UNITS",
    "PROFILES",
    "TICKS_TOKEN",
    "UNIT_MULTIPLIER",
    "FieldSpec",
    "MarketProfile",
]

TICKS_TOKEN = "ticks"
"""The ``served_from`` key for single trades, beside the granularity tokens."""

KALSHI_TIMEZONE = "UTC"
"""Kalshi has no calendar; the API cuts its hour and day candles in UTC."""

KALSHI_CURRENCY = "USD"
"""No Kalshi column stores the currency: every value is ``*_dollars``."""

MONEY_MULTIPLIER_UNITS = frozenset({"IPNT", "TRYOZ"})
"""Units of measure whose quantity is money per point: index points and troy
ounces are quoted in the contract's currency per unit. Grains, quoted in cents
per bushel, would be wrong by 100, so any other unit gives no multiplier."""

UNIT_MULTIPLIER = "1"
"""Money per point where a price is already money for one unit: one share, or
one Kalshi contract, both priced in dollars."""

MARKET_MULTIPLIER: Mapping[MarketId, str | None] = MappingProxyType(
    {
        MarketId.US_EQUITY: UNIT_MULTIPLIER,
        MarketId.INDEX: None,
        MarketId.KALSHI: UNIT_MULTIPLIER,
    }
)
"""The multiplier of a market that has one for all its instruments. An index is
not traded, so it has none; a futures contract carries its own."""


@dataclass(frozen=True)
class FieldSpec:
    """A served field's canonical name, and whether it is a price."""

    name: str
    is_price: bool


@dataclass(frozen=True)
class MarketProfile:
    """Everything about a market that no instrument changes."""

    bar_stamping: BarStamp
    adjustment_bases: tuple[AdjustmentBasis, ...]
    continuity: Continuity
    bar_tokens: tuple[Granularity, ...]
    has_ticks: bool
    fields: tuple[FieldSpec, ...]


def _prices(*names: str) -> tuple[FieldSpec, ...]:
    return tuple(FieldSpec(name, is_price=True) for name in names)


def _counts(*names: str) -> tuple[FieldSpec, ...]:
    return tuple(FieldSpec(name, is_price=False) for name in names)


_OHLC = ("open", "high", "low", "close")
_BAR_FIELDS = (*_prices(*_OHLC), *_counts("volume"))

#: The tokens stamped at or after the first held day. The week, month and
#: quarter tokens start before it, so one shared bound would be false for them.
_INTERVAL_TOKENS = (
    Granularity.M1,
    Granularity.M5,
    Granularity.M15,
    Granularity.H1,
    Granularity.H4,
    Granularity.D1,
)

_EQUITY = MarketProfile(
    bar_stamping=BarStamp.PERIOD_START,
    adjustment_bases=(AdjustmentBasis.RAW, AdjustmentBasis.SPLIT_DIVIDEND),
    continuity=Continuity.ADJUSTED,
    bar_tokens=_INTERVAL_TOKENS,
    has_ticks=False,
    fields=_BAR_FIELDS,
)

PROFILES: Mapping[MarketId, MarketProfile] = MappingProxyType(
    {
        MarketId.US_EQUITY: _EQUITY,
        MarketId.INDEX: _EQUITY,
        MarketId.CME_FUTURES: MarketProfile(
            bar_stamping=BarStamp.PERIOD_START,
            adjustment_bases=(AdjustmentBasis.RAW,),
            continuity=Continuity.ROLLING,
            bar_tokens=_INTERVAL_TOKENS,
            has_ticks=True,
            fields=(
                *_BAR_FIELDS,
                *_prices("price"),
                *_counts("size"),
                *_prices("bid_price", "ask_price"),
                *_counts("bid_size", "ask_size"),
            ),
        ),
        MarketId.KALSHI: MarketProfile(
            bar_stamping=BarStamp.PERIOD_END,
            adjustment_bases=(AdjustmentBasis.RAW,),
            continuity=Continuity.EXPIRING,
            bar_tokens=(Granularity.M1, Granularity.H1, Granularity.D1),
            has_ticks=True,
            fields=(
                *_BAR_FIELDS,
                *_counts("open_interest"),
                *_prices(*(f"yes_bid_{name}" for name in _OHLC)),
                *_prices(*(f"yes_ask_{name}" for name in _OHLC)),
                *_prices("price"),
                *_counts("size"),
            ),
        ),
    }
)

ASSET_CLASS_MARKET: Mapping[AssetClass, MarketId] = MappingProxyType(
    {
        AssetClass.EQUITY: MarketId.US_EQUITY,
        AssetClass.INDEX: MarketId.INDEX,
    }
)
"""The market of an ``instruments`` row."""
