"""Turn trades into one-minute bars (slice 180 D2). Pure: no network, no database.

Volume is the sum of every counted trade. Prices come from the best kind of trade
a minute has (:class:`PriceKind`), because an odd lot or an average-price trade
can lie far from the market. A minute without a trade that may set a price still
gets a bar, so that volume adds up, with all four prices marked off-tape.

On some days Alpaca lacks the closing auction's trade for hundreds of symbols, but
has the exchange's official close report, which gives the auction's price and size.
Then the report stands in for the trade (issue #88; see ``_Symbol.missing_auction``).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from datetime import datetime
from decimal import Decimal
from enum import IntEnum
from functools import cache
from typing import Final

from manta_trading.constants import OffTape
from manta_trading.data.historical_minute.alpaca_trades import (
    AlpacaTrade,
    counts_toward_volume,
    is_closing_print,
    is_official_close,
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


class _Symbol:
    """One symbol's session so far."""

    __slots__ = ("minutes", "printed", "reports", "sizes")

    def __init__(self) -> None:
        self.minutes: dict[datetime, _Minute] = {}
        self.sizes: set[int] = set()
        """Every size a counted trade has."""
        self.printed: set[str] = set()
        """The exchanges with a closing print."""
        self.reports: dict[str, AlpacaTrade] = {}
        """Each exchange's largest official close report."""

    def add(self, trade: AlpacaTrade, close: datetime) -> None:
        if counts_toward_volume(trade):
            _add_trade(self.minutes, trade)
            self.sizes.add(trade.size)
            if is_closing_print(trade):
                self.printed.add(trade.exchange)
        elif is_official_close(trade) and trade.time >= close:
            known = self.reports.get(trade.exchange)
            if known is None or trade.size > known.size:
                self.reports[trade.exchange] = trade

    def missing_auction(self) -> AlpacaTrade | None:
        """The report of an auction whose trade is not here, if there is one.

        Without an auction an exchange reports its last ordinary trade, which is
        counted already, so a size that a counted trade has says nothing. Where an
        exchange has a closing print, its report may differ from it by later
        corrections, and is not used either.
        """
        if not self.sizes:
            return None
        unseen = [
            report
            for exchange, report in self.reports.items()
            if exchange not in self.printed and report.size not in self.sizes
        ]
        return max(unseen, key=lambda report: report.size, default=None)


class TradeBarBuilder:
    """Collects trades page by page and keeps only per-minute state."""

    def __init__(self, close: datetime) -> None:
        """``close`` is the end of the session's regular hours."""
        self._close = close
        self._symbols: dict[str, _Symbol] = {}

    def add(self, page: Mapping[str, Iterable[AlpacaTrade]]) -> None:
        """Take one page: trades by symbol."""
        for symbol, trades in page.items():
            state = self._symbols.setdefault(symbol, _Symbol())
            for trade in trades:
                state.add(trade, self._close)

    def bars(self, symbol: str) -> list[TradeBar]:
        """The symbol's bars, oldest first; empty without a counted trade."""
        state = self._symbols.get(symbol)
        if state is None:
            return []
        bars = {when: minute.bar(when) for when, minute in state.minutes.items()}
        auction = state.missing_auction()
        if auction is not None:
            bars[self._close] = _with_auction(
                bars.get(self._close), self._close, auction
            )
        return [bars[when] for when in sorted(bars)]


def _with_auction(
    bar: TradeBar | None, close: datetime, auction: AlpacaTrade
) -> TradeBar:
    """The closing minute with the auction's volume and price in it."""
    price, size = auction.price, auction.size
    if bar is None or bar.off_tape:
        volume = size if bar is None else bar.volume + size
        return TradeBar(close, price, price, price, price, volume, OffTape(0))
    return replace(
        bar,
        high=max(bar.high, price),
        low=min(bar.low, price),
        volume=bar.volume + size,
    )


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
