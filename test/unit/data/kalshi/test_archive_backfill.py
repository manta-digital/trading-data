"""Unit tests for ``ArchiveBackfill``: fake source and repositories."""

from __future__ import annotations

from datetime import timedelta
from uuid import uuid4

import pytest
from kalshi_support.fake_historical_source import FakeHistoricalSource
from kalshi_support.fake_repository import FakeCatalogRepository
from kalshi_support.fake_source import make_event, make_market, make_series
from kalshi_support.fake_trade_repository import FakeTradeRepository
from kalshi_support.fake_trade_source import make_trade

from manta_trading.data.kalshi.archive_backfill import ArchiveBackfill
from manta_trading.data.kalshi.constants import HISTORICAL_TRADES_FLOOR as FLOOR
from manta_trading.data.kalshi.constants import MarketStatus
from manta_trading.providers.errors import ProviderPermanentError

IN_RANGE = FLOOR + timedelta(days=60)
TOO_OLD = FLOOR - timedelta(days=5)


class Harness:
    def __init__(self, *, page_size: int | None = None) -> None:
        self.source = FakeHistoricalSource(page_size=page_size)
        self.source.catalog.add_series(make_series("S"))
        self.source.catalog.add_events(make_event("S-E", "S"))
        self.trades = FakeTradeRepository()
        self.catalog = FakeCatalogRepository(now=IN_RANGE)
        self.saved: list[str] = []

    def page(self, **settled) -> None:
        self.source.add_archive_page(
            *(
                make_market(
                    ticker,
                    "S-E",
                    status=MarketStatus.FINALIZED.value,
                    result="yes",
                    close_time=when,
                    settlement_ts=when,
                )
                for ticker, when in settled.items()
            )
        )

    def tape(self, ticker: str, count: int, *, before: timedelta = timedelta()) -> None:
        self.source.add_trades(
            *(
                make_trade(ticker, IN_RANGE - before - timedelta(minutes=i + 1))
                for i in range(count)
            )
        )

    def job(self) -> ArchiveBackfill:
        return ArchiveBackfill(self.source, self.trades, self.catalog, run_id=uuid4())

    def stored(self) -> dict[str, int]:
        tickers = [ticker for ticker, _, _ in self.trades.stored]
        return {ticker: tickers.count(ticker) for ticker in set(tickers)}


async def test_stores_markets_in_range_and_their_whole_tape():
    h = Harness(page_size=2)
    h.page(OLD=TOO_OLD)
    h.page(A=IN_RANGE, B=IN_RANGE, OLD2=TOO_OLD)
    h.tape("A", 5)
    h.tape("B", 1)
    h.tape("OLD2", 3)
    result = await h.job().run(save_cursor=h.saved.append)
    assert set(h.catalog.markets) == {"A", "B"}
    assert h.stored() == {"A": 5, "B": 1}
    assert (result.pages, result.markets_fetched, result.markets_in_range) == (2, 4, 2)
    assert (result.tapes_read, result.trades_written) == (2, 6)
    assert h.saved == ["archive-1"]


async def test_trades_before_the_floor_are_not_fetched():
    h = Harness()
    h.page(A=IN_RANGE)
    h.tape("A", 1)
    h.tape("A", 1, before=timedelta(days=90))
    await h.job().run()
    assert h.stored() == {"A": 1}


async def test_excluded_markets_cost_no_trade_request():
    h = Harness()
    h.page(A=IN_RANGE, X=IN_RANGE)
    h.trades.excluded_tickers.add("X")
    await h.job().run()
    assert [q["ticker"] for q in h.source.trade_queries] == ["A"]


async def test_a_failed_page_is_not_saved_and_a_repeat_completes_it():
    h = Harness()
    h.page(A=IN_RANGE)
    h.page(B=IN_RANGE)
    h.page(C=IN_RANGE)
    for ticker in "ABC":
        h.tape(ticker, 2)
    h.source.raise_on("get_historical_trades", ProviderPermanentError("500"), at=2)
    with pytest.raises(ExceptionGroup):
        await h.job().run(save_cursor=h.saved.append)
    assert h.saved == ["archive-1"]
    await h.job().run(cursor=h.saved[-1])
    assert h.stored() == {"A": 2, "B": 2, "C": 2}


async def test_a_market_without_its_event_is_reported_and_the_rest_stored():
    h = Harness()
    lost = make_market(
        "LOST",
        "GONE-E",
        status=MarketStatus.FINALIZED.value,
        result="yes",
        close_time=IN_RANGE,
        settlement_ts=IN_RANGE,
    )
    h.page(A=IN_RANGE)
    h.source.archive_pages[0].append(lost)
    result = await h.job().run()
    assert result.skipped == ["LOST"]
    assert set(h.catalog.markets) == {"A"}


async def test_a_series_run_asks_for_that_series_only():
    h = Harness()
    h.page(A=IN_RANGE)
    await h.job().run(series="S")
    assert h.source.archive_queries[0]["series_ticker"] == "S"
