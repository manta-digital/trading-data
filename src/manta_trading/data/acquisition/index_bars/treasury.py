"""The US Treasury's par yields, one file per year (slice 195 D5)."""

from __future__ import annotations

from collections.abc import Collection, Iterable
from datetime import date
from typing import Final

import httpx

from manta_trading.api.http_retry import RetryPolicy
from manta_trading.api.polygon import DailyBar
from manta_trading.data.acquisition.index_bars.answers import (
    THREE_TRIES,
    IndexAnswer,
    IndexSourceError,
    close_only_bar,
    download,
    read_number,
    read_table,
)
from manta_trading.data.acquisition.index_bars.sources import IndexSource
from manta_trading.logging import get_logger

_logger = get_logger(__name__)

_FILE: Final = (
    "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
    "daily-treasury-rates.csv/{year}/all?type=daily_treasury_yield_curve"
)


async def read_treasury_yields(
    sources: Collection[IndexSource],
    sessions: Iterable[date],
    *,
    policy: RetryPolicy = THREE_TRIES,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, IndexAnswer]:
    """The yields by our symbol, from the files of the years ``sessions`` lie in.

    A bond holiday has no line. A new year has no file until its first yields are out;
    that is no error if the file of the year before is there.
    """
    bars: dict[str, dict[date, DailyBar]] = {one.symbol: {} for one in sources}
    async with httpx.AsyncClient(follow_redirects=True, transport=transport) as client:
        years = sorted({day.year for day in sessions})
        for year in years:
            try:
                text = await download(client, _FILE.format(year=year), policy)
            except IndexSourceError as exc:
                if exc.status != httpx.codes.NOT_FOUND or year == years[0]:
                    raise
                _logger.info("the Treasury has no yields of %d yet: %s", year, exc)
                break
            _read_year(text, sources, bars)
    return {symbol: IndexAnswer(days, close_only=True) for symbol, days in bars.items()}


def _read_year(
    text: str,
    sources: Iterable[IndexSource],
    bars: dict[str, dict[date, DailyBar]],
) -> None:
    columns, rows = read_table(text)
    for source in sources:
        column = source.code.lower()
        if column not in columns:
            raise IndexSourceError(f"the Treasury's file has no column {source.code}")
        for day, row in rows.items():
            value = read_number(row[column])
            if value is not None:
                bars[source.symbol][day] = close_only_bar(value * source.scale)


__all__ = ["read_treasury_yields"]
