"""The bid and ask of one minute (issue #1)."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

import httpx
import pytest

from manta_trading.api.http_retry import RetryPolicy
from manta_trading.data.historical_minute.alpaca_quotes import (
    QuoteRange,
    QuotesClient,
    QuotesError,
)

MINUTE = datetime(2026, 12, 28, 22, 6, tzinfo=UTC)


def _quote(clock: str, bid: float, ask: float) -> dict[str, Any]:
    return {"t": f"2026-12-28T{clock}.123456789Z", "bp": bid, "ap": ask}


def _range(
    *pages: list[dict[str, Any]] | None, status: int = 200
) -> tuple[QuoteRange | None, list[httpx.Request]]:
    """The answer when Alpaca serves ``pages``, and the requests it got."""
    requests: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        at = len(requests)
        body = {
            "quotes": pages[at - 1],
            "next_page_token": f"p{at}" if at < len(pages) else None,
        }
        return httpx.Response(status, json=body, headers={"x-ratelimit-limit": "10000"})

    client = QuotesClient(
        "key",
        "secret",
        policy=RetryPolicy(retries=0),
        transport=httpx.MockTransport(answer),
    )

    async def ask() -> QuoteRange | None:
        async with client.open() as http:
            return await client.minute_range(http, "BRK-B", MINUTE)

    return asyncio.run(ask()), requests


def test_the_quote_in_force_before_the_minute_counts_and_older_ones_do_not() -> None:
    found, (request,) = _range(
        [
            _quote("22:06:30", 100, 101),
            _quote("22:05:50", 99, 100.5),
            _quote("22:01:00", 98, 102),
            _quote("22:00:00", 50, 150),
        ]
    )
    assert found == QuoteRange(Decimal(98), Decimal(102))
    assert request.url.path == "/v2/stocks/BRK.B/quotes"
    assert request.url.params["sort"] == "desc"


def test_a_busy_minute_is_read_page_by_page() -> None:
    pages = [[_quote("22:06:30", 100, 101)], [_quote("22:06:10", 97, 101)]]
    found, requests = _range(*pages, [_quote("22:05:00", 100, 103)])
    assert found == QuoteRange(Decimal(97), Decimal(103))
    assert [r.url.params.get("page_token") for r in requests] == [None, "p1", "p2"]


def test_a_one_sided_or_crossed_quote_says_nothing() -> None:
    empty, _ = _range([_quote("22:06:01", 0, 101), _quote("22:06:02", 102, 101)])
    assert empty is None
    assert _range(None)[0] is None


def test_a_refusal_is_an_error() -> None:
    with pytest.raises(QuotesError, match="403 for BRK.B"):
        _range([], status=403)
