"""Trades to bars (slice 180 D2), on Alpaca's stored answers."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from alpaca_trades_support import BATCH_PAGES, load_page

from manta_trading.constants import OffTape
from manta_trading.data.historical_minute.alpaca_trades import AlpacaTrade, parse_trade
from manta_trading.data.historical_minute.trade_bars import (
    TradeBar,
    TradeBarBuilder,
    TradingHours,
)

CLEAN = OffTape(0)
CLOSE = datetime(2026, 12, 8, 21, 0, tzinfo=UTC)
HOURS = TradingHours(
    datetime(2026, 12, 8, 9, 0, tzinfo=UTC),
    datetime(2026, 12, 8, 14, 30, tzinfo=UTC),
    CLOSE,
)


def _batch() -> dict[str, list[AlpacaTrade]]:
    """The two batch pages as one."""
    whole: dict[str, list[AlpacaTrade]] = {}
    for name in BATCH_PAGES:
        for symbol, trades in load_page(name).items():
            whole.setdefault(symbol, []).extend(trades)
    return whole


def _bars(symbol: str, trades: list[AlpacaTrade]) -> list[TradeBar]:
    builder = TradeBarBuilder(HOURS)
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
    return AlpacaTrade(when, Decimal(price), size, conditions, None, "N")


class TestWhichTradesSetPrices:
    def test_a_round_lot_beats_an_average_price_trade_outside_its_range(self) -> None:
        bar = _sif_bar(15, 6)
        assert _prices(bar) == (Decimal("17.49"),) * 4
        assert bar.volume == 1 + 100 + 10 + 117 + 73 + 6 + 5
        assert bar.off_tape == CLEAN

    def test_odd_lots_only(self) -> None:
        trades = [
            _trade(second, price, 5, "I")
            for second, price in ((37, "17.24"), (41, "17.49"), (59, "17.24"))
        ]
        (bar,) = _bars("X", trades)
        assert _prices(bar) == tuple(map(Decimal, ("17.24", "17.49", "17.24", "17.24")))
        assert (bar.volume, bar.off_tape) == (15, CLEAN)

    def test_off_exchange_odd_lots_only(self) -> None:
        """SIF, bid 17.18 and ask 17.49: only the prices near the last trade count."""
        bar = _sif_bar(15, 25)
        assert _prices(bar) == (Decimal("17.49"),) * 4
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

    def test_one_stamped_with_the_second_of_the_open_sets_no_price(self) -> None:
        """NWL: a trade made before the open is reported at exactly 9:30:00."""
        early = replace(_trade(0, "9", 100, "@", "T"), time=HOURS.open)
        trade = replace(_trade(0, "10", 100, "@"), time=HOURS.open)
        (bar,) = _bars("X", [early, trade])
        assert (_prices(bar), bar.volume) == ((Decimal(10),) * 4, 200)

    def test_one_a_second_after_the_open_sets_prices(self) -> None:
        later = HOURS.open + timedelta(seconds=1)
        (bar,) = _bars("X", [replace(_trade(0, "9", 100, "@", "T"), time=later)])
        assert (_prices(bar), bar.off_tape) == ((Decimal(9),) * 4, CLEAN)

    def test_one_made_at_the_close_sets_prices(self) -> None:
        (bar,) = _bars("X", [replace(_trade(0, "9", 100, "@", "T"), time=CLOSE)])
        assert (_prices(bar), bar.off_tape) == ((Decimal(9),) * 4, CLEAN)


class TestNasdaqsClosingPrintTwice:
    """ADBE on 2023-07-31: 358,125 shares under ``Q`` and again under ``T``."""

    def _prints(self, *printed: tuple[str, str, int]) -> int:
        trades = [
            AlpacaTrade(CLOSE, Decimal(price), size, ("@", "6"), None, exchange)
            for exchange, price, size in printed
        ]
        (bar,) = _bars("ADBE", trades)
        return bar.volume

    def test_counts_once(self) -> None:
        assert self._prints(("Q", "546.17", 358_125), ("T", "546.17", 358_125)) == (
            358_125
        )

    @pytest.mark.parametrize(
        "second",
        [("T", "546.17", 100), ("T", "546.18", 358_125), ("N", "546.17", 358_125)],
    )
    def test_another_auction_counts_too(self, second: tuple[str, str, int]) -> None:
        both = self._prints(("Q", "546.17", 358_125), second)
        assert both == 358_125 + second[2]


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
        raw = {"p": 5, "s": 1, "c": ["@"], "x": "N"}
        raw["t"] = "2026-12-08T15:00:59.999999999Z"
        (bar,) = _bars("X", [parse_trade(raw)])
        assert bar.time == _minute(15, 0)

    def test_open_and_close_follow_the_time_not_the_arrival(self) -> None:
        early, middle, late = (_trade(n, str(n), 1) for n in (1, 2, 3))
        (bar,) = _bars("X", [middle, late, early])
        assert (bar.open, bar.close) == (Decimal(1), Decimal(3))

    @pytest.mark.parametrize("cut", [1, 17, 54, 100, 153])
    def test_pages_can_split_anywhere(self, cut: int) -> None:
        trades = _batch()["SIF"]
        builder = TradeBarBuilder(HOURS)
        builder.add({"SIF": trades[:cut]})
        builder.add({"SIF": trades[cut:]})
        assert builder.bars("SIF") == _bars("SIF", trades)

    def test_the_stored_batch(self) -> None:
        builder = TradeBarBuilder(HOURS)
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


def _late(
    seconds: float, size: int, exchange: str, *conditions: str, price: str = "10"
) -> AlpacaTrade:
    """A trade ``seconds`` after the close."""
    when = CLOSE + timedelta(seconds=seconds)
    return AlpacaTrade(when, Decimal(price), size, conditions, None, exchange)


class TestMissingClosingAuction:
    """Issue #88: the auction's trade is absent, the exchange's report is there."""

    def test_the_stored_day_adds_up_to_its_daily_volume(self) -> None:
        """IDT on 2026-12-17: the report is the only trace of the auction."""
        page = load_page("missing_closing_auction")
        close = datetime(2026, 12, 17, 21, 0, tzinfo=UTC)
        builder = TradeBarBuilder(
            TradingHours(
                close - timedelta(hours=12), close - timedelta(hours=6.5), close
            )
        )
        builder.add(page)
        bars = {bar.time: bar for bar in builder.bars("IDT")}
        counted = sum(
            trade.size
            for trade in page["IDT"]
            if not {"M", "Q", "9"} & set(trade.conditions)
        )
        assert sum(bar.volume for bar in bars.values()) == counted + 61_492
        assert bars[close].volume >= 61_492
        assert bars[close].low <= Decimal("78.87") <= bars[close].high

    def test_a_repeated_report_counts_once(self) -> None:
        reports = [_late(600, 5000, "N", "M"), _late(9000, 5000, "N", "M")]
        (_, bar) = _bars("X", [_trade(1, "9", 100, "@"), *reports])
        assert (bar.time, bar.volume) == (CLOSE, 5000)
        assert (_prices(bar), bar.off_tape) == ((Decimal(10),) * 4, CLEAN)

    def test_nothing_is_added_next_to_the_auction(self) -> None:
        trades = [_late(1, 5000, "N", "6"), _late(2, 5000, "N", "M")]
        (bar,) = _bars("X", trades)
        assert bar.volume == 5000

    def test_a_corrected_report_next_to_the_auction_is_ignored(self) -> None:
        trades = [_late(1, 5000, "N", "6"), _late(600, 5200, "N", "M")]
        assert [bar.volume for bar in _bars("X", trades)] == [5000]

    def test_another_exchanges_small_print_does_not_hide_it(self) -> None:
        """KHC on 2026-12-17: a print of 2,034 on T, none on N."""
        trades = [_late(1, 20, "T", "6"), _late(600, 5000, "N", "M")]
        assert [bar.volume for bar in _bars("X", trades)] == [5020]

    def test_a_report_of_the_last_ordinary_trade_is_ignored(self) -> None:
        """A fund without an auction: the exchange reports its last trade."""
        trades = [_trade(1, "9", 50_000, "@"), _late(0, 50_000, "P", "M")]
        assert [bar.volume for bar in _bars("X", trades)] == [50_000]

    def test_only_the_largest_report_counts(self) -> None:
        trades = [
            _late(0, 7, "Q", "@"),
            _late(0, 101, "P", "M"),
            _late(2, 5000, "N", "M"),
        ]
        assert [bar.volume for bar in _bars("X", trades)] == [5007]

    def test_a_canceled_or_early_report_is_ignored(self) -> None:
        canceled = replace(_late(600, 5000, "N", "M"), update="canceled")
        early = _trade(5, "9", 5000, "M")
        assert [
            bar.volume for bar in _bars("X", [_trade(1, "9", 7, "@"), canceled, early])
        ] == [7]

    def test_it_widens_the_closing_minute_and_keeps_its_open_and_close(self) -> None:
        trades = [
            _late(0, 100, "Q", "@", price="11"),
            _late(5, 100, "Q", "@", price="12"),
            _late(600, 5000, "N", "M", price="10"),
        ]
        (bar,) = _bars("X", trades)
        assert _prices(bar) == tuple(map(Decimal, (11, 12, 10, 12)))
        assert bar.volume == 5200


def _early(
    seconds: float, price: str, exchange: str, *conditions: str, size: int = 100
) -> AlpacaTrade:
    """A trade ``seconds`` after 08:00 ET, before the open."""
    when = _minute(13, 0) + timedelta(seconds=seconds)
    return AlpacaTrade(when, Decimal(price), size, conditions, None, exchange)


class TestOffExchangePrices:
    """Issue #114: off the exchanges, old prices are reported as if they were new."""

    def test_the_reported_spike(self) -> None:
        """SPY on 2026-12-28 at 16:52 ET, 33 shares at 699.79."""
        trades = [
            _late(3121, 1, "D", " ", "T", "I", price="738.8462"),
            _late(3129, 33, "D", " ", "T", "I", price="699.792"),
            _late(3150, 1, "D", " ", "T", "I", price="738.8207"),
            _late(3200, 5, "P", " ", "T", "I", price="738.82"),
        ]
        (bar, _) = _bars("SPY", trades)
        assert (bar.low, bar.high) == (Decimal("738.8207"), Decimal("738.8462"))
        assert (bar.volume, bar.off_tape) == (35, CLEAN)

    def test_a_round_lot_is_compared_too(self) -> None:
        trades = [_early(1, "55.2", "P", "@"), _early(2, "56", "D", "@")]
        (bar,) = _bars("X", trades)
        assert _prices(bar) == (Decimal("55.2"),) * 4
        assert bar.volume == 200

    @pytest.mark.parametrize(
        ("price", "fits"),
        [("100.5", True), ("100.51", False), ("99.5", True), ("99.49", False)],
    )
    def test_the_band(self, price: str, fits: bool) -> None:
        trades = [_early(1, "100", "P", "@"), _early(2, price, "D", "@")]
        (bar,) = _bars("X", trades)
        assert bar.close == Decimal(price if fits else "100")

    @pytest.mark.parametrize("neighbour", [-60, 60])
    def test_a_minute_of_its_own_is_compared_with_its_neighbours(
        self, neighbour: int
    ) -> None:
        near, far = _early(0, "100.2", "D", "@"), _early(0, "105", "D", "@")
        exchange = _early(neighbour, "100", "P", "@")
        marks = [
            {bar.time: bar.off_tape for bar in _bars("X", [exchange, trade])}[
                _minute(13, 0)
            ]
            for trade in (near, far)
        ]
        assert marks == [CLEAN, OffTape.ALL]

    def test_a_real_move_between_its_neighbours_is_kept(self) -> None:
        trades = [
            _early(-60, "100", "P", "@"),
            _early(0, "105", "D", "@"),
            _early(60, "110", "P", "@"),
        ]
        assert [bar.off_tape for bar in _bars("X", trades)] == [CLEAN] * 3

    def test_without_any_exchange_price_it_is_marked(self) -> None:
        (bar,) = _bars("X", [_early(0, "100", "D", "@")])
        assert (bar.volume, bar.off_tape) == (100, OffTape.ALL)

    def test_an_exchange_trade_is_never_held_back(self) -> None:
        trades = [_early(1, "100", "P", "@"), _early(2, "120", "Q", "@")]
        assert _bars("X", trades)[0].high == Decimal(120)

    def test_a_regular_round_lot_is_left_alone(self) -> None:
        trades = [_trade(1, "100", 100), replace(_trade(2, "120", 100), exchange="D")]
        assert _bars("X", trades)[0].high == Decimal(120)

    def test_the_false_low_in_regular_hours(self) -> None:
        """DASH on 2026-12-29 at 09:41 ET: 10 shares at 161.35, the day's low 173.88."""
        trades = [
            replace(_trade(second, price, size, "@", "I"), exchange=exchange)
            for second, price, size, exchange in (
                (1, "174.945", 29, "D"),
                (4, "161.35", 10, "D"),
                (5, "174.945", 1, "Q"),
                (24, "174.65", 1, "D"),
            )
        ]
        (bar,) = _bars("DASH", trades)
        assert (bar.low, bar.high) == (Decimal("174.65"), Decimal("174.945"))
        assert (bar.volume, bar.off_tape) == (41, CLEAN)

    @pytest.mark.parametrize("conditions", [("@",), ("@", "I")])
    def test_overnight_is_left_alone_and_compares_nothing(
        self, conditions: tuple[str, ...]
    ) -> None:
        overnight = replace(_early(0, "50", "D", *conditions), time=_minute(8, 59))
        first = replace(_early(0, "50", "D", "@"), time=_minute(9, 0))
        exchange = replace(_early(0, "100", "P", "@"), time=_minute(9, 1))
        bars = _bars("X", [overnight, first, exchange])
        assert [bar.off_tape for bar in bars] == [CLEAN, OffTape.ALL, CLEAN]

    def test_the_answer_can_be_asked_for_twice(self) -> None:
        builder = TradeBarBuilder(HOURS)
        builder.add({"X": [_early(1, "100", "P", "@"), _early(2, "120", "D", "@")]})
        assert builder.bars("X") == builder.bars("X")
