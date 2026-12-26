"""Alpaca's consolidated trades, as a source to compare with (slice 178, D7).

:class:`AlpacaTradesClient` fetches one symbol's trades over a span,
:func:`counts_toward_volume` says which of them a daily volume counts, and
:func:`volume_by_minute` sums those by minute. Read-only: nothing here stores
anything, and Alpaca is not a registered provider.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from operator import attrgetter
from typing import Any

import httpx

from manta_trading.api.http_retry import RetryPolicy, request_with_retry
from manta_trading.constants import (
    ALPACA_MAX_PAGES_PER_SYMBOL,
    ALPACA_TRADES_PAGE_LIMIT,
)
from manta_trading.data.historical_minute.data_structures import MinuteVolumeBar

_TRADES_URL = "https://data.alpaca.markets/v2/stocks/{symbol}/trades"
_CONSOLIDATED_FEED = "sip"

_OFFICIAL_CLOSE = "M"
_OFFICIAL_OPEN = "Q"
_CORRECTED_CLOSE = "9"
_UNCOUNTED_CONDITIONS = frozenset({_OFFICIAL_CLOSE, _OFFICIAL_OPEN, _CORRECTED_CLOSE})
"""Reports that repeat the volume of an auction already in the trades."""

_UNCOUNTED_UPDATES = frozenset({"canceled", "incorrect"})
"""Update flags of a trade that did not stand."""


class AlpacaTradesError(RuntimeError):
    """Alpaca's answer cannot be used, so there is no volume to compare."""


@dataclass(frozen=True, slots=True)
class AlpacaTrade:
    """The fields of a trade that volume depends on."""

    time: datetime
    price: Decimal
    size: int
    conditions: tuple[str, ...]
    update: str | None
    """Alpaca's update flag; ``None`` for a trade that was never revised."""


def counts_toward_volume(trade: AlpacaTrade) -> bool:
    """Whether a daily volume includes this trade."""
    return (
        _UNCOUNTED_CONDITIONS.isdisjoint(trade.conditions)
        and trade.update not in _UNCOUNTED_UPDATES
    )


def volume_by_minute(trades: Iterable[AlpacaTrade]) -> list[MinuteVolumeBar]:
    """The counted trades summed by minute, oldest first."""
    volumes: dict[datetime, int] = {}
    first_prices: dict[datetime, Decimal] = {}
    for trade in sorted(filter(counts_toward_volume, trades), key=attrgetter("time")):
        minute = trade.time.replace(second=0, microsecond=0)
        first_prices.setdefault(minute, trade.price)
        volumes[minute] = volumes.get(minute, 0) + trade.size
    return [
        MinuteVolumeBar(minute, volume, first_prices[minute])
        for minute, volume in volumes.items()
    ]


def parse_trade(raw: dict[str, Any]) -> AlpacaTrade:
    """One trade of a response body. The nanoseconds are cut to microseconds."""
    size = raw["s"]
    if not isinstance(size, int):
        raise ValueError(f"size {size!r} is not a whole number")
    return AlpacaTrade(
        time=datetime.fromisoformat(raw["t"]).astimezone(UTC),
        price=Decimal(raw["p"]),
        size=size,
        conditions=tuple(raw["c"]),
        update=raw.get("u"),
    )


def _parse_page(response: httpx.Response) -> tuple[list[AlpacaTrade], str | None]:
    """One page's trades and the token of the next page, if there is one."""
    try:
        body = response.json(parse_float=Decimal)
    except ValueError as exc:
        raise AlpacaTradesError("Alpaca's response is not JSON") from exc
    # Without its token key a page could be taken for the last one.
    if not isinstance(body, dict) or not {"trades", "next_page_token"} <= body.keys():
        raise AlpacaTradesError("Alpaca's response has no trades or no page token key")
    try:
        # null is how Alpaca says that the span holds no trades.
        trades = [parse_trade(raw) for raw in body["trades"] or ()]
    except (KeyError, TypeError, ValueError, ArithmeticError) as exc:
        raise AlpacaTradesError(
            f"Alpaca's response holds a trade that cannot be read: {exc!r}"
        ) from exc
    return trades, body["next_page_token"]


def _require_sendable(credential: str) -> str:
    """Refuse a credential no header can carry: httpx would quote it in its error."""
    sendable = credential.isascii() and credential.isprintable()
    if not credential or not sendable or credential != credential.strip():
        raise AlpacaTradesError(
            "an Alpaca credential is empty or holds a character no header can carry"
        )
    return credential


class AlpacaTradesClient:
    """Fetches trades, one request at a time.

    There is no rate limiter. The free plan allows a burst of 200 requests and
    gives back 200 a minute; one at a time is at most about that fast, and a 429
    is over within the first retry's wait.
    """

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        *,
        policy: RetryPolicy | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._headers = {
            "APCA-API-KEY-ID": _require_sendable(api_key),
            "APCA-API-SECRET-KEY": _require_sendable(api_secret),
        }
        self._policy = policy or RetryPolicy()
        self._transport = transport

    async def fetch(
        self,
        symbol: str,
        start: datetime,
        end: datetime,
        *,
        on_page: Callable[[int], None] | None = None,
    ) -> list[AlpacaTrade]:
        """Every trade of ``symbol`` with ``start <= time < end``.

        ``on_page`` is told the number of trades so far after each page. Raises
        ``httpx.HTTPError`` or :class:`AlpacaTradesError`; never returns a part.
        """
        url = _TRADES_URL.format(symbol=symbol)
        params: dict[str, str | int] = {
            "start": start.astimezone(UTC).isoformat(),
            "end": end.astimezone(UTC).isoformat(),
            "feed": _CONSOLIDATED_FEED,
            "limit": ALPACA_TRADES_PAGE_LIMIT,
        }
        trades: list[AlpacaTrade] = []
        # A client per fetch: a pooled one cannot move between event loops.
        async with httpx.AsyncClient(
            headers=self._headers, transport=self._transport
        ) as client:
            for _ in range(ALPACA_MAX_PAGES_PER_SYMBOL):
                response = await request_with_retry(
                    client, "GET", url, self._policy, params=params
                )
                response.raise_for_status()
                page, token = _parse_page(response)
                # Alpaca's end is inclusive; a span's is not.
                trades += [trade for trade in page if start <= trade.time < end]
                if on_page is not None:
                    on_page(len(trades))
                if not token:
                    return trades
                params["page_token"] = token
        raise AlpacaTradesError(
            f"Alpaca still has more after {ALPACA_MAX_PAGES_PER_SYMBOL} pages"
        )


__all__ = [
    "AlpacaTrade",
    "AlpacaTradesClient",
    "AlpacaTradesError",
    "counts_toward_volume",
    "parse_trade",
    "volume_by_minute",
]
