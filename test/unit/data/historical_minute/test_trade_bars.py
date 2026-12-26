"""Trades to bars (slice 180 D2), on Alpaca's stored answers."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from alpaca_trades_support import BATCH_PAGES, load_page

from manta_trading.constants import OffTape
from manta_trading.data.historical_minute.alpaca_trades import AlpacaTrade, parse_trade
from manta_trading.data.historical_minute.trade_bars import TradeBar, TradeBarBuilder

CLEAN = OffTape(0)


def _batch() -> dict[str, list[AlpacaTrade]]:
    """The two batch pages as one."""
    whole: dict[str, list[AlpacaTrade]] = {}
    for name in BATCH_PAGES:
        for symbol, trades in load_page(name).items():
            whole.setdefault(symbol, []).extend(trades)
    return whole


def _bars(symbol: str, trades: list[AlpacaTrade]) -> list[TradeBar]:
    builder = TradeBarBuilder()
    builder.add({symbol: trades})
    return builder.bars(symbol)


def _minute(hour: int, minute: int) -> datetime:
    return datetime(2026, 12, 8, hour, minute, tzinfo=UTC)


def _sif_bar(hour: int, minute: int) -> TradeBar:
    bars = {bar.time: bar for bar in _bars("SIF", _batch()["SIF"])}
    return bars[_minute(hour, minute)]


def _prices(bar: TradeBar) -> tuple[Decimal, ...]:
    return (bar.open, bar.high, bar.low, bar.close)


def _trade(second: float, price: str, size: int, *conditions: str) -> AlpacaTrade:
    when = _minute(15, 0) + timedelta(seconds=second)
    return AlpacaTrade(when, Decimal(price), size, conditions, None)


class TestWhichTradesSetPrices:
    def test_a_round_lot_beats_an_average_price_trade_outside_its_range(self) -> None:
        bar = _sif_bar(15, 6)
        assert _prices(bar) == (Decimal("17.49"),) * 4
        assert bar.volume == 1 + 100 + 10 + 117 + 73 + 6 + 5
        assert bar.off_tape == CLEAN

    def test_odd_lots_only(self) -> None:
        bar = _sif_bar(15, 25)
        assert _prices(bar) == tuple(map(Decimal, ("17.24", "17.49", "17.24", "17.24")))
        assert (bar.volume, bar.off_tape) == (70, CLEAN)

    def test_average_price_trades_only_are_stored_and_marked(self) -> None:
        bar = _sif_bar(15, 32)
        assert _prices(bar) == (Decimal("17.3886"),) * 4
        assert (bar.volume, bar.off_tape) == (100, OffTape.ALL)

    def test_an_odd_lot_beats_an_average_price_trade(self) -> None:
        trades = [_trade(1, "9", 100, "B"), _trade(2, "10", 5, "I")]
        (bar,) = _bars("X", trades)
        assert (_prices(bar), bar.volume) == ((Decimal(10),) * 4, 105)
        assert bar.off_tape == CLEAN

    def test_an_odd_lot_with_a_barred_condition_sets_no_price(self) -> None:
        trades = [_trade(1, "9", 5, " ", "4", "I"), _trade(2, "10", 5, "I")]
        assert _prices(_bars("X", trades)[0]) == (Decimal(10),) * 4

    @pytest.mark.parametrize("condition", list("BW47CHLNPRUVZG"))
    def test_each_barred_condition(self, condition: str) -> None:
        (bar,) = _bars("X", [_trade(1, "9", 100, "@", condition)])
        assert bar.off_tape == OffTape.ALL

    def test_an_extended_hours_trade_sets_prices(self) -> None:
        (bar,) = _bars("X", [_trade(1, "9", 100, "@", "T")])
        assert (_prices(bar), bar.off_tape) == ((Decimal(9),) * 4, CLEAN)


class TestWhichTradesCount:
    def test_only_official_close_reports_give_no_bar(self) -> None:
        page = load_page("minute_official_close_only")
        assert page["ACU"]
        assert _bars("ACU", page["ACU"]) == []

    @pytest.mark.parametrize("update", ["canceled", "incorrect"])
    def test_a_trade_that_did_not_stand(self, update: str) -> None:
        trades = load_page("minute_canceled_trade")["MKL"]
        (canceled,) = (trade for trade in trades if trade.update == "canceled")
        others = [trade for trade in trades if trade is not canceled]
        flagged = [*others, replace(canceled, update=update)]
        assert _bars("MKL", flagged) == _bars("MKL", others)

    def test_a_corrected_trade_counts(self) -> None:
        trades = load_page("minute_canceled_trade")["MKL"]
        (canceled,) = (trade for trade in trades if trade.update == "canceled")
        (bar,) = _bars("MKL", [replace(canceled, update="corrected")])
        assert (bar.volume, bar.close) == (1, Decimal("1906.18"))


class TestMinutes:
    def test_a_trade_in_the_last_nanoseconds_stays_in_its_minute(self) -> None:
        raw = {"p": 5, "s": 1, "c": ["@"], "t": "2026-12-08T15:00:59.999999999Z"}
        (bar,) = _bars("X", [parse_trade(raw)])
        assert bar.time == _minute(15, 0)

    def test_open_and_close_follow_the_time_not_the_arrival(self) -> None:
        early, middle, late = (_trade(n, str(n), 1) for n in (1, 2, 3))
        (bar,) = _bars("X", [middle, late, early])
        assert (bar.open, bar.close) == (Decimal(1), Decimal(3))

    @pytest.mark.parametrize("cut", [1, 17, 54, 100, 153])
    def test_pages_can_split_anywhere(self, cut: int) -> None:
        trades = _batch()["SIF"]
        builder = TradeBarBuilder()
        builder.add({"SIF": trades[:cut]})
        builder.add({"SIF": trades[cut:]})
        assert builder.bars("SIF") == _bars("SIF", trades)

    def test_the_stored_batch(self) -> None:
        builder = TradeBarBuilder()
        for name in BATCH_PAGES:
            builder.add(load_page(name))
        volumes = {
            s: sum(b.volume for b in builder.bars(s)) for s in ("SIF", "TC", "UG")
        }
        counted = {
            s: sum(t.size for t in trades if not {"M", "Q", "9"} & set(t.conditions))
            for s, trades in _batch().items()
        }
        assert volumes == counted
        assert builder.bars("UUU") == []
