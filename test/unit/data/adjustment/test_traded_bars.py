"""Alpaca's daily bars, on answers of the shape it sends (issue #109)."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from datetime import date

import httpx
import pytest

from manta_trading.data.adjustment.traded_bars import (
    TradedBarsClient,
    TradedBarsError,
)


def bar(day: str, close: float) -> dict[str, object]:
    return {
        "t": f"{day}T05:00:00Z",
        "o": 1,
        "h": 3,
        "l": 0.5,
        "c": close,
        "v": 700,
        "n": 9,
        "vw": 2.1,
    }


def fetch(answer: Callable[[httpx.Request], httpx.Response], *symbols: str) -> dict:
    client = TradedBarsClient("k", "s", transport=httpx.MockTransport(answer))
    return asyncio.run(client.fetch(symbols, date(2026, 1, 2), date(2026, 1, 6)))


def test_pages_are_joined_under_our_spelling() -> None:
    asked: list[httpx.QueryParams] = []

    def answer(request: httpx.Request) -> httpx.Response:
        asked.append(request.url.params)
        if "page_token" in request.url.params:
            page = {"BRK.B": [bar("2026-01-05", 2.5)]}
            return httpx.Response(200, json={"bars": page, "next_page_token": None})
        page = {"AAPL": [bar("2026-01-02", 2)], "BRK.B": [bar("2026-01-02", 2)]}
        return httpx.Response(200, json={"bars": page, "next_page_token": "x"})

    found = fetch(answer, "AAPL", "BRK-B", "AAPL_old")
    assert asked[0]["symbols"] == "AAPL,BRK.B"
    assert asked[0]["adjustment"] == "raw"
    assert list(found) == ["AAPL", "BRK-B"]
    assert list(found["BRK-B"].index) == [date(2026, 1, 2), date(2026, 1, 5)]
    assert found["BRK-B"]["close"].tolist() == [2.0, 2.5]


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(403, json={"message": "forbidden"}),
        httpx.Response(200, text="oops"),
        httpx.Response(200, json={"bars": {"AAPL": [{"t": "x"}]}}),
        httpx.Response(
            200, json={"bars": {"AAPL": [{"t": "x"}]}, "next_page_token": None}
        ),
    ],
)
def test_an_unusable_answer_is_an_error(response: httpx.Response) -> None:
    with pytest.raises(TradedBarsError):
        fetch(lambda _: response, "AAPL")
