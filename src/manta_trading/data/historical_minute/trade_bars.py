"""Turn trades into one-minute bars (slice 180 D2). Pure: no network, no database.

Volume is the sum of every counted trade. Prices come from the best kind of trade
a minute has (:class:`PriceKind`), because an odd lot or an average-price trade
can lie far from the market. A minute without a trade that may set a price still
gets a bar, so that volume adds up, with all four prices marked off-tape.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import IntEnum
from functools import cache
from typing import Final

from manta_trading.constants import OffTape
from manta_trading.data.historical_minute.alpaca_trades import (
    AlpacaTrade,
    counts_toward_volume,
)

_NO_PRICE_CONDITIONS: Final = frozenset("BW47CHLNPRUVZG")
"""Sale conditions whose price is not the market's at that moment: average price
(B, W), derived or contingent (4, 7, V), special settlement (C, N, R), price
variation (H), and reported late or out of sequence (G, L, P, U, Z)."""

_ODD_LOT: Final = "I"


class PriceKind(IntEnum):
    """How good a trade is for a minute's prices, best first."""

    ROUND_LOT = 0
    ODD_LOT = 1
    OTHER = 2


@dataclass(frozen=True, slots=True)
class TradeBar:
    """One minute built from trades. ``off_tape`` is as ``minute_ohlcv`` stores it."""

    time: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: int
    off_tape: OffTape


@cache
def _price_kind(conditions: tuple[str, ...]) -> PriceKind:
    if not _NO_PRICE_CONDITIONS.isdisjoint(conditions):
        return PriceKind.OTHER
    return PriceKind.ODD_LOT if _ODD_LOT in conditions else PriceKind.ROUND_LOT


class _Prices:
    """Open, high, low and close of one kind of trade within one minute."""

    __slots__ = ("close", "first", "high", "last", "low", "open")

    def __init__(self, when: datetime, price: Decimal) -> None:
        self.first = self.last = when
        self.open = self.high = self.low = self.close = price

    def add(self, when: datetime, price: Decimal) -> None:
        if when < self.first:
            self.first, self.open = when, price
        if when >= self.last:
            self.last, self.close = when, price
        if price > self.high:
            self.high = price
        elif price < self.low:
            self.low = price


class _Minute:
    """A minute being built. The kinds stay apart: a better one can come later."""

    __slots__ = ("prices", "volume")

    def __init__(self) -> None:
        self.volume = 0
        self.prices: dict[PriceKind, _Prices] = {}

    def bar(self, when: datetime) -> TradeBar:
        kind = min(self.prices)
        best = self.prices[kind]
        return TradeBar(
            time=when,
            open=best.open,
            high=best.high,
            low=best.low,
            close=best.close,
            volume=self.volume,
            off_tape=OffTape.ALL if kind is PriceKind.OTHER else OffTape(0),
        )


class TradeBarBuilder:
    """Collects trades page by page and keeps only per-minute state."""

    def __init__(self) -> None:
        self._minutes: dict[str, dict[datetime, _Minute]] = {}

    def add(self, page: Mapping[str, Iterable[AlpacaTrade]]) -> None:
        """Take one page: trades by symbol."""
        for symbol, trades in page.items():
            minutes = self._minutes.setdefault(symbol, {})
            for trade in trades:
                if counts_toward_volume(trade):
                    _add_trade(minutes, trade)

    def bars(self, symbol: str) -> list[TradeBar]:
        """The symbol's bars, oldest first; empty without a counted trade."""
        minutes = self._minutes.get(symbol, {})
        return [minutes[when].bar(when) for when in sorted(minutes)]


def _add_trade(minutes: dict[datetime, _Minute], trade: AlpacaTrade) -> None:
    # Cut, never rounded: a trade in a minute's last nanosecond belongs to it.
    when = trade.time.replace(second=0, microsecond=0)
    minute = minutes.get(when)
    if minute is None:
        minute = minutes[when] = _Minute()
    minute.volume += trade.size
    kind = _price_kind(trade.conditions)
    prices = minute.prices.get(kind)
    if prices is None:
        minute.prices[kind] = _Prices(trade.time, trade.price)
    else:
        prices.add(trade.time, trade.price)


__all__ = ["PriceKind", "TradeBar", "TradeBarBuilder"]
