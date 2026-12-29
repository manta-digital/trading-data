"""The Alpaca trades client on stored response pages (slice 178, D7)."""

from __future__ import annotations

import asyncio
import json
import logging
from collections.abc import Callable
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

import httpx
import pytest
from minute_volume_support import FIXTURES

from manta_trading.api.http_retry import RetryPolicy
from manta_trading.data.historical_minute import alpaca_trades as mod
from manta_trading.data.historical_minute.alpaca_trades import (
    AlpacaTrade,
    AlpacaTradesClient,
    AlpacaTradesError,
    counts_toward_volume,
    volume_by_minute,
)
from manta_trading.data.historical_minute.data_structures import MinuteVolumeBar

KEY = "key-hunter2"
SECRET = "secret-hunter2"
NO_WAIT = RetryPolicy(retries=2, backoff_seconds=[0.0, 0.0])
#: 2026-12-08's span: from the previous extended close, 20:00 ET, to its own.
START = datetime(2026, 12, 8, 1, tzinfo=UTC)
END = datetime(2026, 12, 9, 1, tzinfo=UTC)
TC_PAGES = [
    (FIXTURES / f"alpaca_TC_2026-12-08_page{n}.json").read_bytes() for n in (1, 2)
]

Handler = Callable[[httpx.Request], httpx.Response]


async def _fetch(handler: Handler, **kwargs: Any) -> list[AlpacaTrade]:
    client = AlpacaTradesClient(
        KEY, SECRET, policy=NO_WAIT, transport=httpx.MockTransport(handler)
    )
    return await client.fetch("TC", START, END, **kwargs)


def _serve(*bodies: object) -> tuple[Handler, list[httpx.Request]]:
    """A handler that sends these bodies in turn, and the requests it got."""
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        body = bodies[len(seen) - 1]
        if isinstance(body, bytes):
            return httpx.Response(200, content=body)
        return httpx.Response(200, json=body)

    return handler, seen


def _raw(
    when: str, size: int = 100, price: float = 1.5, **extra: Any
) -> dict[str, Any]:
    return {"t": when, "p": price, "s": size, "c": ["@"], "x": "N", **extra}


def _page(*trades: dict[str, Any], token: str | None = None) -> dict[str, Any]:
    return {"symbol": "TC", "trades": list(trades), "next_page_token": token}


class TestFetch:
    async def test_the_stored_pages(self) -> None:
        handler, seen = _serve(*TC_PAGES)
        progress: list[int] = []
        trades = await _fetch(handler, on_page=progress.append)

        assert len(trades) == 166
        assert progress == [100, 166]
        assert len(seen) == 2
        first, second = (request.url.params for request in seen)
        assert "page_token" not in first
        assert second["page_token"] == json.loads(TC_PAGES[0])["next_page_token"]
        assert (first["feed"], first["limit"]) == ("sip", "10000")
        assert seen[0].url.path == "/v2/stocks/TC/trades"
        assert seen[0].headers["APCA-API-KEY-ID"] == KEY
        assert seen[0].headers["APCA-API-SECRET-KEY"] == SECRET

        bars = volume_by_minute(trades)
        assert sum(bar.volume for bar in bars) == 21_636
        extended_open = datetime(2026, 12, 8, 9, tzinfo=UTC)
        assert bars[0].minute == datetime(2026, 12, 8, 2, 19, tzinfo=UTC)
        assert bars[0].first_price == Decimal("0.8337")
        assert sum(bar.minute < extended_open for bar in bars) > 1

    async def test_a_minute_split_over_two_pages(self) -> None:
        handler, _ = _serve(
            _page(_raw("2026-12-08T15:00:01.5Z", 10, 1.25), token="next"),
            _page(_raw("2026-12-08T15:00:59.999999999Z", 20, 1.75)),
        )
        bars = volume_by_minute(await _fetch(handler))
        minute = datetime(2026, 12, 8, 15, tzinfo=UTC)
        assert bars == [MinuteVolumeBar(minute, 30, Decimal("1.25"))]

    async def test_the_spans_end_is_left_out(self) -> None:
        handler, _ = _serve(
            _page(
                _raw("2026-12-08T01:00:00Z", 1),
                _raw("2026-12-09T00:59:59.999Z", 2),
                _raw("2026-12-09T01:00:00Z", 4),
            )
        )
        assert [trade.size for trade in await _fetch(handler)] == [1, 2]

    async def test_null_trades_are_an_empty_list(self) -> None:
        handler, _ = _serve({"trades": None, "next_page_token": None})
        assert await _fetch(handler) == []

    def test_each_fetch_can_have_its_own_event_loop(self) -> None:
        handler, seen = _serve(_page(), _page())
        client = AlpacaTradesClient(
            KEY, SECRET, policy=NO_WAIT, transport=httpx.MockTransport(handler)
        )
        for _ in range(2):
            assert asyncio.run(client.fetch("TC", START, END)) == []
        assert len(seen) == 2


def _connection_error(request: httpx.Request) -> httpx.Response:
    raise httpx.ConnectError("no route to host", request=request)


def _no_credential(exc: BaseException, caplog: pytest.LogCaptureFixture) -> None:
    logged = caplog.text + "".join(str(record.__dict__) for record in caplog.records)
    assert "hunter2" not in f"{exc} {exc!r}"
    assert "hunter2" not in logged


class TestFailures:
    @pytest.mark.parametrize(("status", "requests"), [(429, 3), (401, 1), (403, 1)])
    async def test_an_http_error(
        self, status: int, requests: int, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        seen: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            seen.append(request)
            return httpx.Response(status)

        with pytest.raises(httpx.HTTPStatusError, match=str(status)) as failure:
            await _fetch(handler)
        assert len(seen) == requests
        _no_credential(failure.value, caplog)

    async def test_a_server_error(self) -> None:
        with pytest.raises(httpx.HTTPStatusError, match="500"):
            await _fetch(lambda _: httpx.Response(500))

    async def test_a_connection_error(self, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        with pytest.raises(httpx.HTTPError, match="no route") as failure:
            await _fetch(_connection_error)
        _no_credential(failure.value, caplog)

    @pytest.mark.parametrize(
        ("body", "reason"),
        [
            (b"<html>busy</html>", "not JSON"),
            ({"message": "nope"}, "no trades"),
            ({"trades": []}, "no page token"),
            (["trades"], "no trades"),
            (_page({"t": "2026-12-08T15:00:00Z", "p": 1, "c": []}), "cannot be read"),
            (_page(_raw("yesterday")), "cannot be read"),
            (_page(_raw("2026-12-08T15:00:00Z") | {"s": 1.5}), "whole number"),
        ],
    )
    async def test_an_unusable_body(
        self, body: object, reason: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        handler, _ = _serve(body)
        with pytest.raises(AlpacaTradesError, match=reason) as failure:
            await _fetch(handler)
        _no_credential(failure.value, caplog)

    async def test_pages_that_never_end(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(mod, "ALPACA_MAX_PAGES_PER_SYMBOL", 3)
        handler, seen = _serve(*[_page(token="again")] * 4)
        with pytest.raises(AlpacaTradesError, match="after 3 pages"):
            await _fetch(handler)
        assert len(seen) == 3

    @pytest.mark.parametrize(
        "credential", ["hunter2\n", " hunter2", "", "hunter2\u00e9"]
    )
    def test_a_credential_no_header_can_carry(self, credential: str) -> None:
        for pair in ((credential, SECRET), (KEY, credential)):
            with pytest.raises(AlpacaTradesError) as failure:
                AlpacaTradesClient(*pair)
            assert "hunter2" not in str(failure.value)


@pytest.mark.parametrize(
    ("conditions", "update", "counted"),
    [
        (("@",), None, True),
        (("@", "F", "I"), "corrected", True),
        ((), None, True),
        (("@", "M"), None, False),
        (("Q",), None, False),
        (("@", "9"), None, False),
        (("@",), "canceled", False),
        (("@",), "incorrect", False),
    ],
)
def test_counts_toward_volume(
    conditions: tuple[str, ...], update: str | None, counted: bool
) -> None:
    trade = AlpacaTrade(START, Decimal(1), 100, conditions, update, "N")
    assert counts_toward_volume(trade) is counted


def test_the_first_price_is_the_earliest_counted_trades() -> None:
    def trade(second: int, price: int, *conditions: str) -> AlpacaTrade:
        when = START.replace(second=second)
        return AlpacaTrade(when, Decimal(price), 10, conditions, None, "N")

    bars = volume_by_minute([trade(30, 3), trade(20, 2), trade(10, 1, "M")])
    assert bars == [MinuteVolumeBar(START, 20, Decimal(2))]
