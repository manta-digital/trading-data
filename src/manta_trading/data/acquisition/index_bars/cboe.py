"""Indexes that Cboe publishes, one file each with the whole history (slice 195 D5)."""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Collection, Mapping
from decimal import Decimal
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
    index_bar,
    read_number,
    read_table,
)
from manta_trading.data.acquisition.index_bars.sources import IndexSource

_FILE: Final = (
    "https://cdn.cboe.com/api/global/us_indices/daily_prices/{code}_History.csv"
)
_FILES_AT_ONCE: Final = 8
"""So that 41 files that all time out take minutes, not half an hour."""

_PRICES: Final = ("open", "high", "low", "close")


async def read_cboe_files(
    codes: Collection[str],
    *,
    policy: RetryPolicy = THREE_TRIES,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, str | IndexSourceError]:
    """The file of each code, or why there is none. One that fails stops only itself."""
    turn = asyncio.Semaphore(_FILES_AT_ONCE)

    async def read(client: httpx.AsyncClient, code: str) -> str | IndexSourceError:
        async with turn:
            try:
                return await download(client, _FILE.format(code=code), policy)
            except IndexSourceError as exc:
                # Handed to the caller, who names it with the index.
                return exc

    # Cboe answers with a redirect, which httpx does not follow by itself.
    async with httpx.AsyncClient(follow_redirects=True, transport=transport) as client:
        files = await asyncio.gather(*(read(client, code) for code in codes))
    return dict(zip(codes, files, strict=True))


async def read_cboe_indexes(
    sources: Collection[IndexSource],
    *,
    policy: RetryPolicy = THREE_TRIES,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, IndexAnswer | IndexSourceError]:
    """The values by our symbol, or why there are none. Two indexes can share a file."""
    codes = list(dict.fromkeys(one.code for one in sources))
    files = await read_cboe_files(codes, policy=policy, transport=transport)
    answers: dict[str, IndexAnswer | IndexSourceError] = {}
    for one in sources:
        file = files[one.code]
        try:
            answers[one.symbol] = (
                file
                if isinstance(file, IndexSourceError)
                else read_cboe_index(file, one)
            )
        except IndexSourceError as exc:
            # Handed to the caller like a file that did not come.
            answers[one.symbol] = exc
    return answers


def read_cboe_index(text: str, source: IndexSource) -> IndexAnswer:
    """The values of ``source`` in its file.

    A file has either open, high, low and close, or one column with the close, which
    carries the code's name.
    """
    columns, rows = read_table(text)
    code = source.code.lower()
    close_only = columns.isdisjoint(_PRICES) and code in columns
    if not (close_only or columns.issuperset(_PRICES)):
        raise IndexSourceError(
            f"{source.code}: no usable prices in the columns {sorted(columns)}"
        )
    read = _close_of(code) if close_only else _four_prices
    bars = {
        day: index_bar(bar, source.scale)
        for day, row in rows.items()
        if (bar := read(row)) is not None
    }
    return IndexAnswer(bars, close_only=close_only)


def _close_of(column: str) -> Callable[[Mapping[str, str]], DailyBar | None]:
    def read(row: Mapping[str, str]) -> DailyBar | None:
        close = read_number(row[column])
        return None if close is None else close_only_bar(close)

    return read


def _four_prices(row: Mapping[str, str]) -> DailyBar | None:
    """The bar of a line; ``None`` if a price is missing."""
    prices = [read_number(row[column]) for column in _PRICES]
    known = [price for price in prices if price is not None]
    if len(known) < len(prices):
        return None
    open_, high, low, close = known
    return DailyBar(open_, high, low, close, volume=Decimal(0))


__all__ = ["read_cboe_files", "read_cboe_index", "read_cboe_indexes"]
