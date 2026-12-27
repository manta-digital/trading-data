"""``FakeTradeSource`` — an in-memory ``TradeSource`` for trades-core tests.

Serves a scripted tape through ``GET /markets/trades`` with the live
endpoint's window semantics as the core relies on them (Decision 1):
``min_ts`` is a strict "after" and ``max_ts`` an inclusive "through", both at
second granularity; newest first; ``limit`` rows per page with an opaque
cursor that is empty on the last page. Records every query — the recorded
``min_ts`` / ``max_ts`` are what proves, at the unit level, which windows
the core asked for. ``page_size`` overrides the requested ``limit`` so a
test can script several pages per window with a handful of rows.
"""

from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from kalshi_support.failure_injection import FailureInjection
from kalshi_support.fake_source import load_fixture
from kalshi_support.samples import TRADE_SAMPLE
from manta_trading.data.kalshi.models import HistoricalCutoff, Trade, TradesPage
from manta_trading.data.kalshi.sync_types import epoch


def make_trade(ticker: str, created: datetime, **overrides: object) -> Trade:
    """A live-shaped trade (``TRADE_SAMPLE`` with a fresh id and overrides)."""
    return Trade.model_validate(
        {
            **TRADE_SAMPLE,
            "ticker": ticker,
            "trade_id": str(uuid4()),
            "created_time": created.isoformat(),
            **overrides,
        }
    )


class FakeTradeSource(FailureInjection):
    """See the module docstring."""

    def __init__(self, *, page_size: int | None = None) -> None:
        super().__init__()
        self.tape: list[Trade] = []
        self.page_size = page_size
        self.cutoff = HistoricalCutoff.model_validate(load_fixture("historical_cutoff"))
        #: Every trades query: ``{"cursor", "min_ts", "max_ts", "limit"}``.
        self.trade_queries: list[dict[str, object]] = []

    # ------------------------------------------------------------------
    # Test-side setup
    # ------------------------------------------------------------------

    def add_trades(self, *rows: Trade) -> None:
        self.tape.extend(rows)

    def set_cutoff(self, trades_created_ts: datetime) -> None:
        self.cutoff = self.cutoff.model_copy(
            update={"trades_created_ts": trades_created_ts}
        )

    # ------------------------------------------------------------------
    # TradeSource
    # ------------------------------------------------------------------

    async def get_trades(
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
        self.trade_queries.append(query)
        self._record("get_trades", query)
        rows = sorted(
            (
                t
                for t in self.tape
                if min_ts < epoch(t.created_time)
                and (max_ts is None or epoch(t.created_time) <= max_ts)
                and ticker in (None, t.ticker)
            ),
            key=lambda t: t.created_time,
            reverse=True,
        )
        size = self.page_size or limit
        offset = int(cursor) if cursor else 0
        page = rows[offset : offset + size]
        next_offset = offset + size
        return TradesPage(
            trades=page, cursor=str(next_offset) if next_offset < len(rows) else ""
        )

    async def get_historical_cutoff(self) -> HistoricalCutoff:
        self._record("get_historical_cutoff", {})
        return self.cutoff
