"""Indexes that Polygon publishes (slice 195 D5)."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime

from manta_trading.api.polygon import DailyBar, IndexDays
from manta_trading.data.acquisition.index_bars.answers import index_bar
from manta_trading.data.acquisition.index_bars.sources import IndexSource


async def read_polygon_indexes(
    polygon: IndexDays,
    sources: Iterable[IndexSource],
    session: date,
    closed_at: datetime,
) -> dict[str, DailyBar] | None:
    """The bars of ``session`` by our symbol; ``None`` while not published yet.

    An index that is not in Polygon's answer is not in the result either.
    """
    found = await polygon.read_indexes(session, closed_at)
    if found is None:
        return None
    return {
        one.symbol: index_bar(found[one.code], one.scale)
        for one in sources
        if one.code in found
    }


__all__ = ["read_polygon_indexes"]
