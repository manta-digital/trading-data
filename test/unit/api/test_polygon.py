"""The Polygon client: its pace, its retries and what its answers mean."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from datetime import timedelta
from decimal import Decimal

import httpx
import pytest
from polygon_support import FRIDAY, THURSDAY, client_for, closed_at, no_wait, saved

from manta_trading.api.http_retry import RetryPolicy, request_with_retry
from manta_trading.api.polygon import (
    DailyBar,
    PolygonClient,
    PolygonError,
    from_polygon_symbol,
)
from manta_trading.constants import POLYGON_CALL_INTERVAL, POLYGON_PUBLISH_DELAY

HOUR = timedelta(hours=1)
CLOSED = closed_at(FRIDAY)
SOON = CLOSED + POLYGON_PUBLISH_DELAY - HOUR
LATE = CLOSED + POLYGON_PUBLISH_DELAY + HOUR


def _always(status: int, text: str = "") -> Callable[[httpx.Request], httpx.Response]:
    return lambda _request: httpx.Response(status, text=text)


def _read(client: PolygonClient) -> dict[str, DailyBar] | None:
    return asyncio.run(client.read(FRIDAY, CLOSED))


def test_a_session_is_read_as_traded_and_exactly() -> None:
    asked: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        asked.append(request)
        return httpx.Response(200, text=saved("stocks_2026-12-17"))

    client = client_for(answer, now=LATE)
    bars = asyncio.run(client.read(THURSDAY, closed_at(THURSDAY)))
    assert bars is not None
    assert bars["AAA"] == DailyBar(
        open=Decimal("24.94"),
        high=Decimal("24.965"),
        low=Decimal("24.93"),
        close=Decimal("24.93"),
        volume=Decimal("3093.9126"),
    )
    assert bars["A"].volume == Decimal("1625220.481266")
    assert {"BRK-B", "ABR-PD"} < set(bars)
    (request,) = asked
    assert request.url.path.endswith("/market/stocks/2026-12-17")
    assert request.url.params["adjusted"] == "false"
    assert request.headers["Authorization"] == "Bearer a-key"
    assert "a-key" not in str(request.url)


def test_refusals_and_a_lost_connection_are_waited_out() -> None:
    script: list[httpx.Response | Exception] = [
        httpx.Response(429),
        httpx.ConnectError("refused"),
        httpx.Response(429),
        httpx.Response(200, text=saved("stocks_2026-12-18")),
    ]

    def answer(_request: httpx.Request) -> httpx.Response:
        step = script.pop(0)
        if isinstance(step, Exception):
            raise step
        return step

    bars = _read(client_for(answer, now=LATE))
    assert bars is not None and "AAPL" in bars
    assert script == []


def test_five_refusals_in_a_row_are_an_error_without_the_key() -> None:
    calls = 0

    def answer(_request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(429, text="slow down")

    with pytest.raises(PolygonError) as caught:
        _read(client_for(answer, now=LATE))
    assert calls == 5
    assert "/market/stocks/2026-12-18" in str(caught.value)
    assert caught.value.status == 429
    assert "429" in str(caught.value)
    error: BaseException | None = caught.value
    while error is not None:
        assert "a-key" not in repr(error)
        error = error.__cause__


def test_a_connection_that_stays_lost_is_an_error() -> None:
    def answer(_request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused")

    with pytest.raises(PolygonError, match="no answer from Polygon for /v2/aggs"):
        _read(client_for(answer, now=LATE))


@pytest.mark.parametrize(
    ("status", "body"), [(403, "stocks_refused"), (200, "stocks_no_session")]
)
def test_no_bars_means_not_published_only_for_a_day(status: int, body: str) -> None:
    answer = _always(status, saved(body))
    assert _read(client_for(answer, now=SOON)) is None
    with pytest.raises(PolygonError, match="2026-12-18"):
        _read(client_for(answer, now=LATE))


def test_a_session_that_still_trades_is_not_asked_for() -> None:
    def answer(_request: httpx.Request) -> httpx.Response:
        raise AssertionError("asked")

    assert _read(client_for(answer, now=CLOSED - HOUR)) is None


@pytest.mark.parametrize(
    ("status", "text", "says"),
    [
        (401, "Unknown API Key", "Polygon answered 401"),
        (200, "<html>", "cannot be read"),
        (200, '{"results":[{"T":"A"}]}', "cannot be read"),
    ],
)
def test_an_unusable_answer_is_always_an_error(
    status: int, text: str, says: str
) -> None:
    with pytest.raises(PolygonError, match=says):
        _read(client_for(_always(status, text), now=SOON))


def test_calls_are_spaced_also_across_event_loops() -> None:
    time = 100.0
    waits: list[float] = []

    async def sleep(seconds: float) -> None:
        nonlocal time
        waits.append(seconds)
        time += seconds

    client = PolygonClient(
        "a-key",
        policy=no_wait(),
        transport=httpx.MockTransport(_always(200, saved("stocks_2026-12-18"))),
        clock=lambda: time,
        sleep=sleep,
        now=lambda: LATE,
    )
    _read(client)
    time += 2
    _read(client)
    time += 60
    _read(client)
    assert waits == [POLYGON_CALL_INTERVAL.total_seconds() - 2]


def test_the_default_policy_does_not_retry_a_connection_error() -> None:
    calls = 0

    def answer(_request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        raise httpx.ConnectError("refused")

    async def ask() -> None:
        async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as http:
            await request_with_retry(http, "GET", "https://example.test", RetryPolicy())

    with pytest.raises(httpx.ConnectError):
        asyncio.run(ask())
    assert calls == 1


@pytest.mark.parametrize(
    ("theirs", "ours"), [("AAPL", "AAPL"), ("BRK.B", "BRK-B"), ("BACpK", "BAC-PK")]
)
def test_our_spelling(theirs: str, ours: str) -> None:
    assert from_polygon_symbol(theirs) == ours
