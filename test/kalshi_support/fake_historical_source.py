"""``FakeHistoricalSource`` — an in-memory ``HistoricalSource`` (slice 267).

Composes the existing fakes rather than copying them: the archived tape is
a ``FakeTradeSource`` (its window semantics and paging), the parents
``ingest_markets`` resolves come from a ``FakeCatalogSource`` (its
event/series answers), and this class adds the two archive surfaces —
``candles_by_ticker`` served by range, and ``archive_pages`` served newest
page first behind an opaque cursor (``archive-<n>``; the last page carries
``""`` as the live API does). Every query is recorded; ``raise_on`` injects
any exception on any of the three archive methods.
"""

from __future__ import annotations

from typing import Unpack

from kalshi_support.failure_injection import FailureInjection
from kalshi_support.fake_source import FakeCatalogSource
from kalshi_support.fake_trade_source import FakeTradeSource
from manta_trading.data.kalshi.client import EventsQuery
from manta_trading.data.kalshi.constants import CandlePeriod
from manta_trading.data.kalshi.models import (
    Candlestick,
    Event,
    EventsPage,
    Market,
    MarketsPage,
    Series,
    Trade,
    TradesPage,
)
from manta_trading.data.kalshi.sync_types import epoch
from manta_trading.providers.errors import ProviderPermanentError

_CURSOR_PREFIX = "archive-"


def _archive_index(cursor: str | None) -> int:
    return int(cursor.removeprefix(_CURSOR_PREFIX)) if cursor else 0


class FakeHistoricalSource(FailureInjection):
    """See the module docstring."""

    def __init__(
        self, *, page_size: int | None = None, catalog: FakeCatalogSource | None = None
    ) -> None:
        super().__init__()
        self.trades = FakeTradeSource(page_size=page_size)
        # ``FakeCatalogSource`` composes this fake for its historical surfaces
        # and passes itself, so one object stands in for the whole client.
        self.catalog = catalog or FakeCatalogSource(load_fixtures=False)
        self.candles_by_ticker: dict[str, list[Candlestick]] = {}
        self.archive_pages: list[list[Market]] = []
        #: Every archive query: ``{"cursor", "limit", "mve_filter"}``, plus
        #: ``"series_ticker"`` when asked for one series.
        self.archive_queries: list[dict[str, object]] = []
        #: Every candles query: ``{"ticker", "start_ts", "end_ts", "period"}``.
        self.candle_queries: list[dict[str, object]] = []

    # ------------------------------------------------------------------
    # Test-side setup
    # ------------------------------------------------------------------

    @property
    def trade_queries(self) -> list[dict[str, object]]:
        return self.trades.trade_queries

    def add_trades(self, *rows: Trade) -> None:
        self.trades.add_trades(*rows)

    def add_candles(self, ticker: str, *rows: Candlestick) -> None:
        self.candles_by_ticker.setdefault(ticker, []).extend(rows)

    def add_archive_page(self, *rows: Market) -> None:
        """Append one page; pages are served in the order added (newest
        first is the caller's responsibility, as it is the API's)."""
        self.archive_pages.append(list(rows))

    # ------------------------------------------------------------------
    # HistoricalSource
    # ------------------------------------------------------------------

    async def get_historical_markets(
        self,
        *,
        cursor: str | None = None,
        limit: int | None = None,
        mve_filter: str | None = None,
        series_ticker: str | None = None,
    ) -> MarketsPage:
        query: dict[str, object] = {
            "cursor": cursor,
            "limit": limit,
            "mve_filter": mve_filter,
        }
        if series_ticker is not None:
            if mve_filter is not None:
                raise ProviderPermanentError("HTTP 400: filters are exclusive")
            query["series_ticker"] = series_ticker
        self.archive_queries.append(query)
        self._record("get_historical_markets", query)
        index = _archive_index(cursor)
        if index >= len(self.archive_pages):
            return MarketsPage(markets=[], cursor="")
        last = index + 1 >= len(self.archive_pages)
        return MarketsPage(
            markets=list(self.archive_pages[index]),
            cursor="" if last else f"{_CURSOR_PREFIX}{index + 1}",
        )

    async def get_historical_trades(
        self,
        *,
        cursor: str | None = None,
        min_ts: int,
        max_ts: int | None = None,
        limit: int,
        ticker: str | None = None,
    ) -> TradesPage:
        query: dict[str, object] = {
            "cursor": cursor,
            "min_ts": min_ts,
            "max_ts": max_ts,
            "limit": limit,
        }
        if ticker is not None:
            query["ticker"] = ticker
        self._record("get_historical_trades", query)
        return await self.trades.get_trades(
            cursor=cursor, min_ts=min_ts, max_ts=max_ts, limit=limit, ticker=ticker
        )

    async def get_historical_market_candlesticks(
        self,
        ticker: str,
        *,
        start_ts: int,
        end_ts: int,
        period_interval: CandlePeriod,
    ) -> list[Candlestick]:
        query: dict[str, object] = {
            "ticker": ticker,
            "start_ts": start_ts,
            "end_ts": end_ts,
            "period": int(period_interval),
        }
        self.candle_queries.append(query)
        self._record("get_historical_market_candlesticks", query)
        return [
            candle
            for candle in self.candles_by_ticker.get(ticker, [])
            if start_ts < epoch(candle.end_period_ts) <= end_ts
        ]

    # Parents — delegated to the catalog fake, which records them.

    async def get_events(
        self, *, cursor: str | None = None, **query: Unpack[EventsQuery]
    ) -> EventsPage:
        return await self.catalog.get_events(cursor=cursor, **query)

    async def get_event(self, event_ticker: str) -> Event:
        return await self.catalog.get_event(event_ticker)

    async def get_series(self, series_ticker: str) -> Series:
        return await self.catalog.get_series(series_ticker)
