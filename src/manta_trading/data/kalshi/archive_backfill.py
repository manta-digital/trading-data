"""One-time backfill of archived markets that the first archive walk missed.

Until 2026-12 the walk (``historical_archive``) stopped at the first page of
markets settled before the trades floor. The archive is in order of creation,
so every market created before that page and settled after the floor was left
out, and the tape drain then dropped its trades as unknown. This walks the
rest of the archive — from a cursor, or one series at a time — and, page by
page, stores the markets and then their whole tape since the floor.

Every write is an upsert or conflict-ignore, and the resume point is saved
only after a page's trades are stored, so a run that stops can be repeated.
Candles need nothing here: a stored market behind the cutoff with no candle
state is in the hourly pass's own set (``pending_behind_cutoff``).
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from uuid import UUID

from manta_trading.data.kalshi.constants import (
    ARCHIVE_BACKFILL_CONCURRENCY,
    HISTORICAL_TRADES_FLOOR,
    KALSHI_MVE_FILTER,
    MARKETS_PAGE_LIMIT,
    TRADE_PAGE_LIMIT,
    WINDOW_OVERLAP,
)
from manta_trading.data.kalshi.events import NullSyncEventSink
from manta_trading.data.kalshi.historical_archive import settled_in_range
from manta_trading.data.kalshi.historical_types import (
    ArchiveSource,
    HistoricalCatalogSource,
)
from manta_trading.data.kalshi.repository import CatalogRepository
from manta_trading.data.kalshi.sync import CatalogSync
from manta_trading.data.kalshi.sync_types import SyncPhase, epoch
from manta_trading.data.kalshi.trade_repository import TradeRepository

logger = logging.getLogger(__name__)


@dataclass
class BackfillResult:
    """What one run stored."""

    pages: int = 0
    markets_fetched: int = 0
    markets_in_range: int = 0
    markets_written: int = 0
    tapes_read: int = 0
    trades_fetched: int = 0
    trades_written: int = 0
    #: Markets left out because Kalshi would not serve their event or series.
    #: The walk goes on past them; a ``series`` run retries them.
    skipped: list[str] = field(default_factory=list)


class ArchiveBackfill:
    """See the module docstring. One instance per run."""

    def __init__(
        self,
        source: ArchiveSource,
        trades: TradeRepository,
        catalog: CatalogRepository,
        *,
        run_id: UUID,
    ) -> None:
        self._source = source
        self._trades = trades
        self._sync = CatalogSync(
            HistoricalCatalogSource(source),
            catalog,
            sink=NullSyncEventSink(),
            run_id=run_id,
        )
        #: The run has one connection: fetches overlap, writes take turns.
        self._write_lock = asyncio.Lock()
        self._slots = asyncio.Semaphore(ARCHIVE_BACKFILL_CONCURRENCY)
        self.result = BackfillResult()

    async def run(
        self,
        *,
        cursor: str | None = None,
        series: str | None = None,
        save_cursor: Callable[[str], object] | None = None,
    ) -> BackfillResult:
        """Walk to the end of the archive, or of one series. ``save_cursor``
        gets the next page's cursor once a page is stored whole."""
        result = self.result
        await self._trades.assert_trades_filter_known()
        while True:
            page = await self._source.get_historical_markets(
                cursor=cursor,
                limit=MARKETS_PAGE_LIMIT,
                # The endpoint takes one filter or the other, never both.
                mve_filter=KALSHI_MVE_FILTER if series is None else None,
                series_ticker=series,
            )
            markets = settled_in_range(page.markets)
            result.pages += 1
            result.markets_fetched += len(page.markets)
            result.markets_in_range += len(markets)
            if markets:
                result.markets_written += await self._sync.ingest_markets(
                    SyncPhase.MARKETS, markets
                )
                self._note_skipped()
                await self._store_tapes([m.ticker for m in markets])
            logger.info(
                "kalshi archive backfill page %d: in range %d of %d; so far "
                "markets written %d, trades written %d",
                result.pages,
                len(markets),
                len(page.markets),
                result.markets_written,
                result.trades_written,
            )
            if not page.cursor:
                break
            cursor = page.cursor
            if save_cursor is not None:
                save_cursor(cursor)
        return result

    def _note_skipped(self) -> None:
        for error in self._sync.result.item_errors[len(self.result.skipped) :]:
            logger.error(
                "kalshi archive backfill skipped %s: %s", error.ticker, error.reason
            )
            self.result.skipped.append(error.ticker)

    async def _store_tapes(self, tickers: list[str]) -> None:
        async with asyncio.TaskGroup() as tasks:
            for ticker in await self._trades.tape_tickers(tickers):
                tasks.create_task(self._store_tape(ticker))

    async def _store_tape(self, ticker: str) -> None:
        """One market's trades since the floor, a transaction per page."""
        async with self._slots:
            cursor: str | None = None
            while True:
                page = await self._source.get_historical_trades(
                    ticker=ticker,
                    cursor=cursor,
                    min_ts=epoch(HISTORICAL_TRADES_FLOOR - WINDOW_OVERLAP),
                    limit=TRADE_PAGE_LIMIT,
                )
                async with self._write_lock, self._trades.transaction():
                    counts = await self._trades.write_page(page.trades)
                self.result.trades_fetched += counts.fetched
                self.result.trades_written += counts.written
                if not page.cursor:
                    break
                cursor = page.cursor
            self.result.tapes_read += 1
