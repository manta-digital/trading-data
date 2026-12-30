"""Polygon's daily bars of a whole session."""

from __future__ import annotations

import asyncio
from datetime import date
from decimal import Decimal

import httpx
import pytest

from manta_trading.api.http_retry import RetryPolicy
from manta_trading.data.quality.polygon_daily import (
    DailyBar,
    MarketDayError,
    PolygonDays,
    from_polygon_symbol,
)

# Two results of the answer for 2026-12-22, as Polygon sent them.
ANSWER = """{"queryCount":12614,"resultsCount":12614,"adjusted":false,"results":[
{"T":"A","v":1.318409772534e+06,"vw":184.7481,"o":186.49,"c":184.28,"h":186.72,\
"l":183.93,"t":1797987600000,"n":23301},
{"T":"AAA","v":5667.404205,"vw":24.9217,"o":24.84,"c":24.92,"h":24.9418,"l":24.84,\
"t":1797987600000,"n":41}]}""".replace("\\\n", "")
DAY = date(2026, 12, 22)


def _read(status: int, text: str) -> tuple[dict[str, DailyBar], httpx.Request]:
    asked: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        asked.append(request)
        return httpx.Response(status, text=text)

    days = PolygonDays(
        "a-key",
        policy=RetryPolicy(retries=0, backoff_seconds=[0.0]),
        transport=httpx.MockTransport(answer),
    )
    return asyncio.run(days.read(DAY)), asked[0]


def test_a_session_is_read_as_traded_and_exactly() -> None:
    bars, request = _read(200, ANSWER)
    assert bars["A"] == DailyBar(
        high=Decimal("186.72"),
        low=Decimal("183.93"),
        close=Decimal("184.28"),
        volume=Decimal("1318409.772534"),
    )
    assert set(bars) == {"A", "AAA"}
    assert request.url.path.endswith("/2026-12-22")
    assert request.url.params["adjusted"] == "false"
    assert request.headers["Authorization"] == "Bearer a-key"
    assert "a-key" not in str(request.url)


def test_a_day_without_bars_or_outside_the_plan_is_empty(
    caplog: pytest.LogCaptureFixture,
) -> None:
    assert _read(200, '{"queryCount":0,"resultsCount":0,"status":"OK"}')[0] == {}
    assert _read(403, '{"status":"NOT_AUTHORIZED"}')[0] == {}
    assert "NOT_AUTHORIZED" in caplog.text


@pytest.mark.parametrize(
    ("status", "text", "says"),
    [
        (401, "Unknown API Key", "Polygon answered 401"),
        (200, "<html>", "cannot be read"),
        (200, '{"results":[{"T":"A"}]}', "cannot be read"),
    ],
)
def test_an_unusable_answer_is_an_error(status: int, text: str, says: str) -> None:
    with pytest.raises(MarketDayError, match=says):
        _read(status, text)


@pytest.mark.parametrize(
    ("theirs", "ours"), [("AAPL", "AAPL"), ("BRK.B", "BRK-B"), ("BACpK", "BAC-PK")]
)
def test_our_spelling(theirs: str, ours: str) -> None:
    assert from_polygon_symbol(theirs) == ours
