"""Many symbols' trades from Alpaca in one paged request (slice 180, D1)."""

from __future__ import annotations

import asyncio
import json
import logging
from collections.abc import Callable
from datetime import UTC, date, datetime

import httpx
import pytest
from alpaca_trades_support import BATCH_PAGES, BATCH_SYMBOLS, FIXTURES, load_page

from manta_trading.api.http_retry import RetryPolicy
from manta_trading.constants import (
    ALPACA_MAX_RATE_LIMIT_ANSWERS,
    ALPACA_RATE_LIMIT_WAIT_S,
)
from manta_trading.data.historical_minute import alpaca_trades as mod
from manta_trading.data.historical_minute.alpaca_trades import (
    AlpacaKeyRefusedError,
    AlpacaPullStoppedError,
    AlpacaTradesClient,
    AlpacaTradesError,
    BatchResult,
    TradesBySymbol,
)

KEY = "key-hunter2"
SECRET = "secret-hunter2"
START = datetime(2026, 12, 8, 1, tzinfo=UTC)
END = datetime(2026, 12, 9, 1, tzinfo=UTC)
PAGES = [(FIXTURES / f"{name}.json").read_bytes() for name in BATCH_PAGES]
MALFORMED = (FIXTURES / "malformed_ticker.json").read_bytes()
LIMIT_HEADERS: dict[str, str] = json.loads(
    (FIXTURES / "rate_limit_headers.json").read_text()
)
RESET = int(LIMIT_HEADERS["x-ratelimit-reset"])
EMPTY: dict[str, object] = {"trades": {}, "next_page_token": None}

Answer = httpx.Response | Exception


class FakeTime:
    """A clock that only a sleep moves on."""

    def __init__(self, now: float) -> None:
        self.start = self.now = now
        self.longest_sleep = 0.0

    @property
    def waited(self) -> float:
        return self.now - self.start

    async def sleep(self, seconds: float) -> None:
        self.longest_sleep = max(self.longest_sleep, seconds)
        self.now += seconds


class Alpaca:
    """Sends these answers in turn, and keeps the requests and the pages."""

    def __init__(self, *answers: Answer, now: float = RESET - 30.0) -> None:
        self.answers = answers
        self.time = FakeTime(now)
        self.seen: list[httpx.QueryParams] = []
        self.pages: list[TradesBySymbol] = []

    def _handle(self, request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v2/stocks/trades"
        answer = self.answers[len(self.seen)]
        self.seen.append(request.url.params)
        if isinstance(answer, Exception):
            raise answer
        return answer

    async def fetch(
        self,
        symbols: tuple[str, ...] = BATCH_SYMBOLS,
        should_continue: Callable[[], bool] = lambda: True,
        asof: date | None = None,
    ) -> BatchResult:
        client = AlpacaTradesClient(
            KEY,
            SECRET,
            policy=RetryPolicy(backoff_seconds=[0.0, 0.0, 0.0]),
            transport=httpx.MockTransport(self._handle),
            clock=lambda: self.time.now,
            sleep=self.time.sleep,
        )
        return await client.fetch_batch(
            symbols,
            START,
            END,
            on_page=self.pages.append,
            should_continue=should_continue,
            asof=asof,
        )


def _ok(body: object) -> httpx.Response:
    if isinstance(body, bytes):
        return httpx.Response(200, content=body)
    return httpx.Response(200, json=body)


def _limited(**headers: str) -> httpx.Response:
    return httpx.Response(429, headers=headers)


def _limited_until_reset() -> httpx.Response:
    return httpx.Response(429, headers=LIMIT_HEADERS)


def _more(token: str) -> httpx.Response:
    return _ok({"trades": {}, "next_page_token": token})


class TestPages:
    async def test_every_page_is_asked_as_of_the_day(self) -> None:
        alpaca = Alpaca(*map(_ok, PAGES))
        await alpaca.fetch(asof=date(2024, 7, 5))

        assert [one["asof"] for one in alpaca.seen] == ["2024-07-05"] * 2

    async def test_followed_to_the_end(self) -> None:
        alpaca = Alpaca(*map(_ok, PAGES))
        result = await alpaca.fetch()

        assert result == BatchResult(refused=(), requests=2)
        assert alpaca.pages == [load_page(name) for name in BATCH_PAGES]
        assert not any("UUU" in page for page in alpaca.pages)
        first, second = alpaca.seen
        assert first["symbols"] == second["symbols"] == "SIF,TC,UG,UUU"
        assert (first["feed"], first["limit"]) == ("sip", "10000")
        assert "page_token" not in first
        assert "asof" not in first
        assert second["page_token"] == json.loads(PAGES[0])["next_page_token"]

    async def test_the_spans_end_is_left_out(self) -> None:
        times = ("2026-12-08T01:00:00Z", "2026-12-09T01:00:00Z")
        raws = [{"t": time, "p": 1.5, "s": 100, "c": ["@"], "x": "N"} for time in times]
        body = {"trades": {"TC": raws, "UG": raws[1:]}, "next_page_token": None}
        alpaca = Alpaca(_ok(body))
        await alpaca.fetch()
        [page] = alpaca.pages
        assert list(page) == ["TC"]
        assert [trade.time for trade in page["TC"]] == [START]

    async def test_no_symbols_need_no_request(self) -> None:
        assert await Alpaca().fetch(()) == BatchResult(refused=(), requests=0)


class TestRefusedTicker:
    async def test_the_other_99_are_loaded(self) -> None:
        good = tuple(f"T{number}" for number in range(99))
        alpaca = Alpaca(httpx.Response(400, content=MALFORMED), _ok(PAGES[1]))
        result = await alpaca.fetch((*good[:50], "BAD123X", *good[50:]))
        assert result == BatchResult(refused=("BAD123X",), requests=2)
        assert alpaca.seen[1]["symbols"] == ",".join(good)
        assert alpaca.pages == [load_page(BATCH_PAGES[1])]

    async def test_a_batch_of_nothing_else(self) -> None:
        alpaca = Alpaca(httpx.Response(400, content=MALFORMED))
        result = await alpaca.fetch(("BAD123X",))
        assert result == BatchResult(refused=("BAD123X",), requests=1)

    @pytest.mark.parametrize(
        "message", ["end should not be before start", "invalid symbol: OTHER"]
    )
    async def test_a_400_that_names_none_of_the_batch(self, message: str) -> None:
        alpaca = Alpaca(httpx.Response(400, json={"message": message}))
        with pytest.raises(AlpacaTradesError, match=message):
            await alpaca.fetch()

    async def test_on_a_later_page_nothing_is_counted_twice(self) -> None:
        refusal = httpx.Response(400, json={"message": "invalid symbol: SIF"})
        alpaca = Alpaca(_ok(PAGES[0]), refusal)
        with pytest.raises(AlpacaTradesError, match="later page"):
            await alpaca.fetch()


class TestRateLimit:
    async def test_the_same_page_after_the_reset(self) -> None:
        alpaca = Alpaca(_ok(PAGES[0]), _limited_until_reset(), _ok(PAGES[1]))
        result = await alpaca.fetch()
        assert result.requests == 3
        assert alpaca.seen[1] == alpaca.seen[2]
        assert alpaca.pages == [load_page(name) for name in BATCH_PAGES]
        assert alpaca.time.waited == 30.0
        assert alpaca.time.longest_sleep <= 1.0

    @pytest.mark.parametrize("headers", [{}, {"x-ratelimit-reset": "soon"}])
    async def test_without_a_reset_time(self, headers: dict[str, str]) -> None:
        alpaca = Alpaca(_limited(**headers), _ok(EMPTY))
        await alpaca.fetch()
        assert alpaca.time.waited == ALPACA_RATE_LIMIT_WAIT_S

    async def test_a_reset_time_that_has_passed(self) -> None:
        alpaca = Alpaca(_limited_until_reset(), _ok(EMPTY), now=RESET + 5.0)
        await alpaca.fetch()
        assert alpaca.time.waited == 1.0

    async def test_ten_in_a_row(self) -> None:
        answers = [_limited() for _ in range(ALPACA_MAX_RATE_LIMIT_ANSWERS)]
        alpaca = Alpaca(*answers)
        with pytest.raises(AlpacaTradesError, match="429 10 times"):
            await alpaca.fetch()
        assert len(alpaca.seen) == 10
        assert alpaca.time.waited == 9 * ALPACA_RATE_LIMIT_WAIT_S

    async def test_another_page_starts_the_count_again(self) -> None:
        nine = [_limited() for _ in range(ALPACA_MAX_RATE_LIMIT_ANSWERS - 1)]
        more = [_limited() for _ in range(ALPACA_MAX_RATE_LIMIT_ANSWERS - 1)]
        alpaca = Alpaca(*nine, _more("next"), *more, _ok(EMPTY))
        assert (await alpaca.fetch()).requests == 20


class TestStop:
    async def test_before_the_next_page(self) -> None:
        alpaca = Alpaca(_ok(PAGES[0]))
        with pytest.raises(AlpacaPullStoppedError):
            await alpaca.fetch(should_continue=lambda: not alpaca.pages)
        assert len(alpaca.seen) == 1

    async def test_during_a_wait(self) -> None:
        alpaca = Alpaca(_limited())
        with pytest.raises(AlpacaPullStoppedError):
            await alpaca.fetch(should_continue=lambda: alpaca.time.waited < 10.5)
        assert 10.5 <= alpaca.time.waited <= 11.5


def _no_credential(exc: BaseException, caplog: pytest.LogCaptureFixture) -> None:
    logged = caplog.text + "".join(str(record.__dict__) for record in caplog.records)
    assert "hunter2" not in f"{exc} {exc!r}"
    assert "hunter2" not in logged


class TestFailures:
    @pytest.mark.parametrize("status", [401, 403])
    async def test_a_refused_key(
        self, status: int, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        alpaca = Alpaca(httpx.Response(status))
        with pytest.raises(AlpacaKeyRefusedError, match=str(status)) as failure:
            await alpaca.fetch()
        assert len(alpaca.seen) == 1
        _no_credential(failure.value, caplog)

    @pytest.mark.parametrize(
        ("answer", "requests"),
        [
            (httpx.Response(500), 1),
            (httpx.Response(502), 4),
            (httpx.Response(503), 4),
            (httpx.Response(504), 4),
            (httpx.ReadTimeout("slow"), 4),
            (httpx.ConnectTimeout("slow"), 4),
            (httpx.ConnectError("no route"), 1),
        ],
    )
    async def test_an_http_error(
        self, answer: Answer, requests: int, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        alpaca = Alpaca(*[answer] * 5)
        with pytest.raises(httpx.HTTPError) as failure:
            await alpaca.fetch()
        assert len(alpaca.seen) == requests
        _no_credential(failure.value, caplog)

    async def test_a_retry_that_succeeds_is_counted(self) -> None:
        alpaca = Alpaca(httpx.Response(502), _ok(EMPTY))
        assert (await alpaca.fetch()).requests == 2

    @pytest.mark.parametrize(
        ("body", "reason"),
        [
            (b"<html>busy</html>", "not JSON"),
            ({"trades": {}}, "no page token"),
            ({"trades": [], "next_page_token": None}, "by symbol"),
            ({"trades": {"TC": [{"t": "x"}]}, "next_page_token": None}, "be read"),
        ],
    )
    async def test_an_unusable_body(self, body: object, reason: str) -> None:
        alpaca = Alpaca(_ok(body))
        with pytest.raises(AlpacaTradesError, match=reason):
            await alpaca.fetch()
        assert alpaca.pages == []

    async def test_a_repeated_token(self) -> None:
        alpaca = Alpaca(_more("a"), _more("b"), _more("a"))
        with pytest.raises(AlpacaTradesError, match="repeats"):
            await alpaca.fetch()

    async def test_the_page_limit(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(mod, "ALPACA_MAX_PAGES_PER_BATCH", 3)
        alpaca = Alpaca(*[_more(f"token{number}") for number in range(5)])
        with pytest.raises(AlpacaTradesError, match="after 3 pages"):
            await alpaca.fetch()
        assert len(alpaca.pages) == 3


def _read_limit(answer: httpx.Response) -> int:
    client = AlpacaTradesClient(
        KEY, SECRET, transport=httpx.MockTransport(lambda _: answer)
    )
    return asyncio.run(client.read_request_limit(lambda: True))


def test_the_plans_allowance_is_read_from_the_answer() -> None:
    assert _read_limit(httpx.Response(200, json=EMPTY, headers=LIMIT_HEADERS)) == 200


@pytest.mark.parametrize("headers", [{}, {"x-ratelimit-limit": "many"}])
def test_an_answer_without_the_allowance_is_an_error(headers: dict[str, str]) -> None:
    with pytest.raises(AlpacaTradesError, match="how many requests"):
        _read_limit(httpx.Response(200, json=EMPTY, headers=headers))
