"""Every index source as a stand-in, for the index step and the daily pass (195 D5)."""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import Any

import httpx
import psycopg
from alpaca_minutes_support import add_daily_bar, add_instrument
from index_support import add_index, index_bar
from market_day_support import WEEK, stored_days

from manta_trading.api.polygon import DailyBar, PolygonError
from manta_trading.data.acquisition.daemon.session_work import mark_answered
from manta_trading.data.acquisition.index_bars.sources import (
    IndexSource,
    IndexSources,
)
from manta_trading.providers.types import ProviderType

FRIDAY_BEFORE = date(2026, 12, 11)
RATES = "EURUSD USDJPY GBPUSD USDCAD USDSEK USDCHF".split()
KEPT = IndexSources(
    {
        symbol: IndexSource(symbol, provider, code, scale=Decimal(scale))
        for symbol, provider, code, scale in (
            ("NDX.INDX", ProviderType.POLYGON, "NDX", 1),
            ("SOX.INDX", ProviderType.POLYGON, "SOX", 1),
            ("DXY.INDX", ProviderType.CALCULATED, "DXY", 1),
            ("VIX.INDX", ProviderType.CBOE, "VIX", 1),
            ("DJX.INDX", ProviderType.CBOE, "DJX", 1),
            ("DJI.INDX", ProviderType.CBOE, "DJX", 100),
            ("US10Y.INDX", ProviderType.TREASURY, "10 Yr", 1),
            ("ADVN.CALC", ProviderType.CALCULATED, "ADVN", 1),
            ("DECN.CALC", ProviderType.CALCULATED, "DECN", 1),
            ("TRIN.CALC", ProviderType.CALCULATED, "TRIN", 1),
        )
    }
)
OLD = {FRIDAY_BEFORE: 20}
STOCKS_FROM = (FRIDAY_BEFORE, *WEEK)

type Web = Mapping[str, str | httpx.Response | Exception]


def cboe_text(code: str, days: Collection[date], close: int = 21) -> str:
    lines = [f"{day:%m/%d/%Y},{close}" for day in days]
    return "\n".join([f"DATE,{code}", *lines])


def yields_text(days: Sequence[date]) -> str:
    return "\n".join(["Date,10 Yr", *(f"{day:%m/%d/%Y},5.1" for day in reversed(days))])


@dataclass
class FakeIndexes:
    """Answers with 21 for both indexes and 1 for every currency."""

    missing: Mapping[date, Collection[str]] = field(default_factory=dict)
    refused: Collection[date] = ()
    unpublished: Collection[date] = ()
    asked: list[tuple[str, date]] = field(default_factory=list)

    async def read_indexes(
        self, session: date, closed_at: datetime
    ) -> dict[str, DailyBar] | None:
        return self._answer("indexes", session, ["NDX", "SOX"], 21)

    async def read_currencies(
        self, session: date, closed_at: datetime
    ) -> dict[str, DailyBar] | None:
        return self._answer("currencies", session, RATES, 1)

    def _answer(
        self, what: str, session: date, codes: Collection[str], close: int
    ) -> dict[str, DailyBar] | None:
        self.asked.append((what, session))
        if session in self.refused:
            raise PolygonError(f"Polygon answered 403 for {session}", 403)
        if session in self.unpublished:
            return None
        absent = self.missing.get(session, ())
        return {code: index_bar(close, 1) for code in codes if code not in absent}


def add_kept_indexes(conn: psycopg.Connection[Any]) -> None:
    """All indexes with a bar of the Friday before, and two stocks: one rises every
    day, the other one falls."""
    for symbol, source in KEPT.items():
        has_bars = not symbol.endswith(".CALC")
        add_index(conn, symbol, source.provider, OLD if has_bars else None)
    for symbol, step in (("UPP", 1), ("DWN", -1)):
        add_instrument(conn, symbol)
        for place, day in enumerate(STOCKS_FROM):
            price = 50 + step * place
            add_daily_bar(conn, symbol, day, high=price, low=price)
    mark_answered(conn, list(STOCKS_FROM))


def pages(**changed: str | httpx.Response | Exception) -> Web:
    return {
        "VIX_": cboe_text("VIX", STOCKS_FROM),
        "DJX_": cboe_text("DJX", STOCKS_FROM),
        "csv/2026/": yields_text(STOCKS_FROM),
    } | {
        {"VIX": "VIX_", "DJX": "DJX_", "yields": "csv/2026/"}[name]: page
        for name, page in changed.items()
    }


def complete(conn: psycopg.Connection[Any]) -> set[str]:
    """The indexes with a bar of every session of the week."""
    return {symbol for symbol in KEPT if set(WEEK) <= set(stored_days(conn, symbol))}
