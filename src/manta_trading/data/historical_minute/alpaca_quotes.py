"""The bid and ask of all US exchanges, from Alpaca: the referee for stored prices."""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any, Final

import httpx

from manta_trading.api.http_retry import RetryPolicy, request_with_retry
from manta_trading.data.historical_minute.alpaca_symbols import to_alpaca_symbol

_URL: Final = "https://data.alpaca.markets/v2/stocks/{symbol}/quotes"
_LIMIT_HEADER: Final = "x-ratelimit-limit"
_PAGE: Final = 1_000
_MAX_PAGES: Final = 20
"""A busy symbol's minute can hold many thousand quotes; these cover the most of it."""
_PACE: Final = 0.8
"""Share of the plan's requests a minute to use."""

LEAD: Final = timedelta(seconds=15)
"""Trades are reported a little late, so quotes this long before a minute count."""
LOOK_BACK: Final = timedelta(minutes=30)
"""How old the quote in force at the minute's start may be."""


class QuotesError(RuntimeError):
    """Alpaca's answer cannot be used."""


@dataclass(frozen=True, slots=True)
class QuoteRange:
    """The lowest bid and highest ask in force during one minute."""

    bid: Decimal
    ask: Decimal


class QuotesClient:
    """Reads one minute's quotes at a time, within the plan's request limit."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        *,
        policy: RetryPolicy | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._headers = {"APCA-API-KEY-ID": api_key, "APCA-API-SECRET-KEY": api_secret}
        # The allowance is back within a minute: a refusal must be sat out.
        self._policy = policy or RetryPolicy(
            retries=4, backoff_seconds=[5.0, 15.0, 30.0, 60.0]
        )
        self._transport = transport
        self._interval = 0.0
        self._next = 0.0

    def open(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(headers=self._headers, transport=self._transport)

    async def minute_range(
        self, client: httpx.AsyncClient, symbol: str, minute: datetime
    ) -> QuoteRange | None:
        """The range of ``symbol``'s quotes in the minute; ``None`` without any."""
        name = to_alpaca_symbol(symbol)
        if name is None:
            return None
        since = minute - LEAD
        params: dict[str, str | int] = {
            "start": (minute - LOOK_BACK).isoformat(),
            "end": (minute + timedelta(minutes=1)).isoformat(),
            "sort": "desc",
            "limit": _PAGE,
            "feed": "sip",
        }
        bids: list[Decimal] = []
        asks: list[Decimal] = []
        for _ in range(_MAX_PAGES):
            quotes, token = await self._page(client, name, params)
            for quote in quotes:
                bid, ask, when = quote
                if not 0 < bid <= ask:
                    continue
                bids.append(bid)
                asks.append(ask)
                if when < since:
                    # Newest first: this one was in force when the span began.
                    return QuoteRange(min(bids), max(asks))
            if not token:
                break
            params["page_token"] = token
        return QuoteRange(min(bids), max(asks)) if bids else None

    async def _page(
        self, client: httpx.AsyncClient, name: str, params: dict[str, str | int]
    ) -> tuple[list[tuple[Decimal, Decimal, datetime]], str | None]:
        await self._wait_for_turn()
        response = await request_with_retry(
            client, "GET", _URL.format(symbol=name), self._policy, params=params
        )
        if response.status_code != httpx.codes.OK:
            raise QuotesError(
                f"Alpaca answered {response.status_code} for {name}: "
                f"{response.text[:200]}"
            )
        self._learn_pace(response)
        return _read_page(response)

    async def _wait_for_turn(self) -> None:
        now = time.monotonic()
        turn = max(now, self._next)
        self._next = turn + self._interval
        await asyncio.sleep(turn - now)

    def _learn_pace(self, response: httpx.Response) -> None:
        """Spread the requests over the minute, by the limit Alpaca names."""
        limit = response.headers.get(_LIMIT_HEADER, "")
        if limit.isdigit() and int(limit):
            self._interval = 60 / (int(limit) * _PACE)


def _read_page(
    response: httpx.Response,
) -> tuple[list[tuple[Decimal, Decimal, datetime]], str | None]:
    try:
        body: dict[str, Any] = response.json()
        quotes = [
            (
                Decimal(str(one["bp"])),
                Decimal(str(one["ap"])),
                datetime.fromisoformat(one["t"]),
            )
            for one in body["quotes"] or []
        ]
        return quotes, body["next_page_token"]
    except (ValueError, KeyError, TypeError, ArithmeticError) as exc:
        raise QuotesError(f"Alpaca's quotes cannot be read: {exc!r}") from exc


__all__ = ["LEAD", "LOOK_BACK", "QuoteRange", "QuotesClient", "QuotesError"]
