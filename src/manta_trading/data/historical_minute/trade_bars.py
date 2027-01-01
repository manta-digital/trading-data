"""Turn trades into one-minute bars (slice 180 D2). Pure: no network, no database.

Volume is the sum of every counted trade. Prices come from the best kind of trade
a minute has (:class:`PriceKind`), because an odd lot or an average-price trade
can lie far from the market. A minute without a trade that may set a price still
gets a bar, so that volume adds up, with all four prices marked off-tape.

Off-exchange trades are often reported at a price the market has left, and no sale
condition says so. Before the open and after the close such a trade may set a price
only near those of the exchanges, and in regular hours the same goes for odd lots
(issue #114; see ``_Symbol.settled``).

On some days Alpaca lacks the closing auction's trade for hundreds of symbols, but
has the exchange's official close report, which gives the auction's price and size.
Then the report stands in for the trade (issue #88; see ``_Symbol.missing_auction``).
On others it has Nasdaq's closing auction twice, once under each of Nasdaq's letters.
Only one of them counts (issue #124).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from copy import copy
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from decimal import Decimal
from enum import IntEnum
from functools import cache
from typing import Final

from manta_trading.constants import OFF_EXCHANGE_PRICE_BAND, OffTape
from manta_trading.data.historical_minute.alpaca_trades import (
    AlpacaTrade,
    counts_toward_volume,
    is_closing_print,
    is_nasdaq,
    is_off_exchange,
    is_official_close,
)

_NO_PRICE_CONDITIONS: Final = frozenset("BW47CHLNPRUVZG")
"""Sale conditions whose price is not the market's at that moment: average price
(B, W), derived or contingent (4, 7, V), special settlement (C, N, R), price
variation (H), and reported late or out of sequence (G, L, P, U, Z)."""

_ODD_LOT: Final = "I"

_EXTENDED_HOURS: Final = "T"
"""A trade made before the open or after the close. Some made before it are stamped
with the very second of the open, and set no price of the regular session."""


_ONE_SECOND: Final = timedelta(seconds=1)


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


@dataclass(frozen=True, slots=True)
class TradingHours:
    """When a session's exchanges trade. Before ``extended_open`` it is overnight."""

    extended_open: datetime
    open: datetime
    close: datetime

    def just_opened(self, when: datetime) -> bool:
        """Whether ``when`` is within the very second of the open."""
        return self.open <= when < self.open + _ONE_SECOND

    def doubts(self, kind: PriceKind, when: datetime) -> bool:
        """Whether an off-exchange price at ``when`` needs the exchanges' to agree.

        Overnight never: the exchanges are closed. In regular hours only an odd lot:
        a round lot there counts for the official high and low.
        """
        if kind is PriceKind.OTHER or when < self.extended_open:
            return False
        return kind is PriceKind.ODD_LOT or not self.open <= when < self.close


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

    __slots__ = ("held", "prices", "volume")

    def __init__(self) -> None:
        self.volume = 0
        self.prices: dict[PriceKind, _Prices] = {}
        self.held: list[tuple[PriceKind, datetime, Decimal]] = []
        """Off-exchange prices still to be compared with the exchanges'."""

    def add(self, kind: PriceKind, when: datetime, price: Decimal) -> None:
        known = self.prices.get(kind)
        if known is None:
            self.prices[kind] = _Prices(when, price)
        else:
            known.add(when, price)

    def market(self) -> _Prices | None:
        """The prices that others may be compared with, if the minute has any."""
        kind = min(self.prices, default=PriceKind.OTHER)
        return None if kind is PriceKind.OTHER else self.prices[kind]

    def settled(self, near: Iterable[Decimal]) -> _Minute:
        """This minute with each held price let in, or put with those that set none.

        ``near`` are the exchanges' prices just before and after the minute.
        """
        minute = _Minute()
        minute.volume = self.volume
        minute.prices = {kind: copy(prices) for kind, prices in self.prices.items()}
        own = self.market()
        known = [*near, *((own.low, own.high) if own else ())]
        for kind, when, price in self.held:
            fits = bool(known) and (
                min(known) * (1 - OFF_EXCHANGE_PRICE_BAND)
                <= price
                <= max(known) * (1 + OFF_EXCHANGE_PRICE_BAND)
            )
            minute.add(kind if fits else PriceKind.OTHER, when, price)
        return minute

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

    __slots__ = ("auctions", "hours", "minutes", "printed", "reports", "sizes")

    def __init__(self, hours: TradingHours) -> None:
        self.hours = hours
        self.minutes: dict[datetime, _Minute] = {}
        self.sizes: set[int] = set()
        """Every size a counted trade has."""
        self.printed: set[str] = set()
        """The exchanges with a closing print."""
        self.auctions: dict[tuple[int, Decimal], str] = {}
        """The letter under which Nasdaq's closing print came, by size and price."""
        self.reports: dict[str, AlpacaTrade] = {}
        """Each exchange's largest official close report."""

    def add(self, trade: AlpacaTrade) -> None:
        if counts_toward_volume(trade):
            if self._is_second_copy(trade):
                return
            self._add_counted(trade)
            self.sizes.add(trade.size)
            if is_closing_print(trade):
                self.printed.add(trade.exchange)
        elif is_official_close(trade) and trade.time >= self.hours.close:
            known = self.reports.get(trade.exchange)
            if known is None or trade.size > known.size:
                self.reports[trade.exchange] = trade

    def _is_second_copy(self, trade: AlpacaTrade) -> bool:
        """Whether Nasdaq's closing print is here already, under its other letter."""
        if not (is_closing_print(trade) and is_nasdaq(trade)):
            return False
        letter = self.auctions.setdefault((trade.size, trade.price), trade.exchange)
        return letter != trade.exchange

    def _add_counted(self, trade: AlpacaTrade) -> None:
        # Cut, never rounded: a trade in a minute's last nanosecond belongs to it.
        when = trade.time.replace(second=0, microsecond=0)
        minute = self.minutes.get(when)
        if minute is None:
            minute = self.minutes[when] = _Minute()
        minute.volume += trade.size
        kind = _price_kind(trade.conditions)
        if _EXTENDED_HOURS in trade.conditions and self.hours.just_opened(trade.time):
            kind = PriceKind.OTHER
        if is_off_exchange(trade) and self.hours.doubts(kind, when):
            minute.held.append((kind, trade.time, trade.price))
        else:
            minute.add(kind, trade.time, trade.price)

    def settled(self) -> dict[datetime, _Minute]:
        """The minutes, oldest first, with every held price compared.

        An off-exchange price is compared with the exchanges' prices in its own
        minute, their last one before it and their first one after it. Overnight
        minutes are left alone and compared with nothing: the exchanges are closed.
        """
        times = sorted(self.minutes)
        before = self._nearest(times)
        after = self._nearest(times[::-1])
        return {
            when: self.minutes[when].settled(
                [
                    *((before[when].close,) if when in before else ()),
                    *((after[when].open,) if when in after else ()),
                ]
            )
            for when in times
        }

    def _nearest(self, times: Iterable[datetime]) -> dict[datetime, _Prices]:
        """For each minute, the prices of the last one in ``times`` that has any."""
        nearest: dict[datetime, _Prices] = {}
        last = None
        for when in times:
            if last is not None:
                nearest[when] = last
            if when >= self.hours.extended_open:
                last = self.minutes[when].market() or last
        return nearest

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

    def __init__(self, hours: TradingHours) -> None:
        self._hours = hours
        self._symbols: dict[str, _Symbol] = {}

    def add(self, page: Mapping[str, Iterable[AlpacaTrade]]) -> None:
        """Take one page: trades by symbol."""
        for symbol, trades in page.items():
            state = self._symbols.setdefault(symbol, _Symbol(self._hours))
            for trade in trades:
                state.add(trade)

    def bars(self, symbol: str) -> list[TradeBar]:
        """The symbol's bars, oldest first; empty without a counted trade."""
        state = self._symbols.get(symbol)
        if state is None:
            return []
        bars = {when: minute.bar(when) for when, minute in state.settled().items()}
        auction = state.missing_auction()
        if auction is not None:
            close = self._hours.close
            bars[close] = _with_auction(bars.get(close), close, auction)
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


__all__ = ["PriceKind", "TradeBar", "TradeBarBuilder", "TradingHours"]
