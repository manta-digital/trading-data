"""Alpaca's consolidated trades (slice 178 D7, slice 180 D1).

:class:`AlpacaTradesClient` fetches one symbol's trades over a span, or hands over
those of many symbols page by page. :func:`counts_toward_volume` says which of them
a daily volume counts, and :func:`volume_by_minute` sums those by minute.
Read-only: nothing here stores anything.
"""

from __future__ import annotations

import asyncio
import re
import time
from collections.abc import Awaitable, Callable, Iterable, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime
from decimal import Decimal
from operator import attrgetter
from typing import Any

import httpx

from manta_trading.api.http_retry import RetryPolicy, request_with_retry
from manta_trading.constants import (
    ALPACA_MAX_PAGES_PER_BATCH,
    ALPACA_MAX_PAGES_PER_SYMBOL,
    ALPACA_MAX_RATE_LIMIT_ANSWERS,
    ALPACA_RATE_LIMIT_WAIT_S,
    ALPACA_TRADES_PAGE_LIMIT,
)
from manta_trading.data.historical_minute.data_structures import MinuteVolumeBar
from manta_trading.logging import get_logger

_logger = get_logger(__name__)

_TRADES_URL = "https://data.alpaca.markets/v2/stocks/{symbol}/trades"
_BATCH_URL = "https://data.alpaca.markets/v2/stocks/trades"
_CONSOLIDATED_FEED = "sip"

_RESET_HEADER = "x-ratelimit-reset"
"""When the allowance comes back, in epoch seconds."""

_LIMIT_HEADER = "x-ratelimit-limit"
"""The requests a minute that the key's plan allows."""

_LIMIT_PROBE_SYMBOL = "AAPL"
_LIMIT_PROBE_START = datetime(2024, 6, 12, 15, tzinfo=UTC)
"""A past moment to ask about, only to read the answer's headers."""

_MIN_RATE_LIMIT_WAIT_S = 1.0
"""The allowance comes back bit by bit, so the reset time is often now. Without a
least wait, ten 429 answers in a row could pass in an instant."""

_STOP_POLL_S = 1.0
"""How often a wait asks whether to go on."""

_REFUSED_SYMBOL = re.compile(r"invalid symbol:\s*([^\s\"]+)", re.IGNORECASE)

_OFFICIAL_CLOSE = "M"
_OFFICIAL_OPEN = "Q"
_CORRECTED_CLOSE = "9"
_UNCOUNTED_CONDITIONS = frozenset({_OFFICIAL_CLOSE, _OFFICIAL_OPEN, _CORRECTED_CLOSE})
"""Reports that repeat the volume of an auction already in the trades."""

_CLOSING_PRINT = "6"
"""The closing auction's own trade."""

_NASDAQ = frozenset({"Q", "T"})
"""Nasdaq's two letters: for stocks listed there, and for all others."""

_OFF_EXCHANGE = "D"
"""Where trades made off the exchanges are reported (FINRA)."""

_UNCOUNTED_UPDATES = frozenset({"canceled", "incorrect"})
"""Update flags of a trade that did not stand."""


class AlpacaTradesError(RuntimeError):
    """Alpaca's answer cannot be used."""


class AlpacaKeyRefusedError(RuntimeError):
    """Alpaca refuses the key (HTTP 401 or 403). No later request can succeed."""


class AlpacaPullStoppedError(RuntimeError):
    """The caller asked a batch to stop. Not a failure of Alpaca's."""


@dataclass(frozen=True, slots=True)
class BatchResult:
    """What a finished batch leaves besides its pages."""

    refused: tuple[str, ...]
    """Tickers Alpaca calls malformed. They were left out of the batch."""
    requests: int
    """Requests sent, repeated ones included."""


@dataclass(frozen=True, slots=True)
class AlpacaTrade:
    """The fields of a trade that volume depends on."""

    time: datetime
    price: Decimal
    size: int
    conditions: tuple[str, ...]
    update: str | None
    """Alpaca's update flag; ``None`` for a trade that was never revised."""
    exchange: str
    """Alpaca's letter for where it was reported."""


type TradesBySymbol = dict[str, list[AlpacaTrade]]


def counts_toward_volume(trade: AlpacaTrade) -> bool:
    """Whether a daily volume includes this trade."""
    return (
        _UNCOUNTED_CONDITIONS.isdisjoint(trade.conditions)
        and trade.update not in _UNCOUNTED_UPDATES
    )


def is_closing_print(trade: AlpacaTrade) -> bool:
    """Whether this is a closing auction's trade."""
    return _CLOSING_PRINT in trade.conditions


def is_nasdaq(trade: AlpacaTrade) -> bool:
    """Whether the trade was reported by Nasdaq, under either of its letters."""
    return trade.exchange in _NASDAQ


def is_off_exchange(trade: AlpacaTrade) -> bool:
    """Whether the trade was made off the exchanges."""
    return trade.exchange == _OFF_EXCHANGE


def is_official_close(trade: AlpacaTrade) -> bool:
    """Whether an exchange reports its closing price and size here."""
    return (
        _OFFICIAL_CLOSE in trade.conditions and trade.update not in _UNCOUNTED_UPDATES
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
        exchange=raw["x"],
    )


def _read_body(response: httpx.Response) -> tuple[Any, str | None]:
    """A page's trades as sent, and the token of the next page, if there is one."""
    try:
        body = response.json(parse_float=Decimal)
    except ValueError as exc:
        raise AlpacaTradesError("Alpaca's response is not JSON") from exc
    # Without its token key a page could be taken for the last one.
    if not isinstance(body, dict) or not {"trades", "next_page_token"} <= body.keys():
        raise AlpacaTradesError("Alpaca's response has no trades or no page token key")
    return body["trades"], body["next_page_token"]


def _parse_trades(raws: Any, start: datetime, end: datetime) -> list[AlpacaTrade]:
    """One symbol's trades with ``start <= time < end``: Alpaca's end is inclusive."""
    try:
        # null is how Alpaca says that the span holds no trades.
        trades = [parse_trade(raw) for raw in raws or ()]
    except (KeyError, TypeError, ValueError, ArithmeticError) as exc:
        raise AlpacaTradesError(
            f"Alpaca's response holds a trade that cannot be read: {exc!r}"
        ) from exc
    return [trade for trade in trades if start <= trade.time < end]


def _parse_batch(raws: Any, start: datetime, end: datetime) -> TradesBySymbol:
    """A many-symbol page's trades by symbol, without symbols that have none."""
    if not isinstance(raws, dict | None):
        raise AlpacaTradesError("Alpaca's response does not hold trades by symbol")
    parsed = {
        symbol: _parse_trades(trades, start, end)
        for symbol, trades in (raws or {}).items()
    }
    return {symbol: trades for symbol, trades in parsed.items() if trades}


def _span_params(start: datetime, end: datetime) -> dict[str, str | int]:
    return {
        "start": start.astimezone(UTC).isoformat(),
        "end": end.astimezone(UTC).isoformat(),
        "feed": _CONSOLIDATED_FEED,
        "limit": ALPACA_TRADES_PAGE_LIMIT,
    }


def _refused_symbol(response: httpx.Response, symbols: Sequence[str]) -> str:
    """The ticker of the batch that an HTTP 400 names; an error if it names none."""
    named = _REFUSED_SYMBOL.search(response.text)
    if named is None or named[1] not in symbols:
        raise AlpacaTradesError(
            f"Alpaca refuses the batch (HTTP 400): {response.text[:200]}"
        )
    return named[1]


def _require_sendable(credential: str) -> str:
    """Refuse a credential no header can carry: httpx would quote it in its error."""
    sendable = credential.isascii() and credential.isprintable()
    if not credential or not sendable or credential != credential.strip():
        raise AlpacaTradesError(
            "an Alpaca credential is empty or holds a character no header can carry"
        )
    return credential


class AlpacaTradesClient:
    """Fetches trades, one request at a time. A paid plan allows more than one
    client can ask for, so there several processes each use their own copy.

    There is no rate limiter. The free plan allows a burst of 200 requests and
    gives back 200 a minute. One symbol's pages are at most about that fast, and a
    429 is over within the first retry's wait. A batch is faster, meets the limit
    all the time and waits until the allowance is back.
    """

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        *,
        policy: RetryPolicy | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
        clock: Callable[[], float] = time.time,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self._headers = {
            "APCA-API-KEY-ID": _require_sendable(api_key),
            "APCA-API-SECRET-KEY": _require_sendable(api_secret),
        }
        self._policy = policy or RetryPolicy()
        # A batch waits out a 429 itself, for as long as Alpaca says.
        self._batch_policy = replace(
            self._policy,
            retryable_status_codes=self._policy.retryable_status_codes
            - {httpx.codes.TOO_MANY_REQUESTS},
        )
        self._transport = transport
        self._clock = clock
        self._sleep = sleep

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
        params = _span_params(start, end)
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
                raws, token = _read_body(response)
                trades += _parse_trades(raws, start, end)
                if on_page is not None:
                    on_page(len(trades))
                if not token:
                    return trades
                params["page_token"] = token
        raise AlpacaTradesError(
            f"Alpaca still has more after {ALPACA_MAX_PAGES_PER_SYMBOL} pages"
        )

    async def fetch_batch(
        self,
        symbols: Sequence[str],
        start: datetime,
        end: datetime,
        *,
        on_page: Callable[[TradesBySymbol], None],
        should_continue: Callable[[], bool],
        asof: date | None = None,
    ) -> BatchResult:
        """Hand every trade of ``symbols`` with ``start <= time < end`` to ``on_page``.

        ``symbols`` are at most ``ALPACA_SYMBOLS_PER_REQUEST`` tickers in Alpaca's
        spelling. Each means the company that held it on ``asof``, or today's holder
        without one. What ``on_page`` got is complete only if this returns. It raises
        :class:`AlpacaPullStoppedError` once ``should_continue`` says no,
        :class:`AlpacaKeyRefusedError`, and otherwise ``httpx.HTTPError`` or
        :class:`AlpacaTradesError`.
        """
        asked = list(symbols)
        refused: list[str] = []
        sent = 0

        async def count(_: httpx.Request) -> None:
            nonlocal sent
            sent += 1

        async with httpx.AsyncClient(
            headers=self._headers,
            transport=self._transport,
            event_hooks={"request": [count]},
        ) as client:
            while asked:
                params = _span_params(start, end) | {"symbols": ",".join(asked)}
                if asof is not None:
                    params["asof"] = asof.isoformat()
                first = await self._request_page(client, params, should_continue)
                if first.status_code != httpx.codes.BAD_REQUEST:
                    await self._read_pages(
                        client, params, first, start, end, on_page, should_continue
                    )
                    break
                # Only a first page may leave a ticker out: the batch starts again,
                # and pages handed over before that would count twice.
                refused.append(_refused_symbol(first, asked))
                asked.remove(refused[-1])
                _logger.warning("Alpaca refuses the ticker %s", refused[-1])
        return BatchResult(tuple(refused), sent)

    async def read_request_limit(self, should_continue: Callable[[], bool]) -> int:
        """The requests a minute that the key's plan allows, asked of Alpaca.

        Raises as :meth:`fetch_batch` does, and :class:`AlpacaTradesError` if the
        answer does not say.
        """
        params = _span_params(_LIMIT_PROBE_START, _LIMIT_PROBE_START) | {
            "symbols": _LIMIT_PROBE_SYMBOL,
            "limit": 1,
        }
        async with httpx.AsyncClient(
            headers=self._headers, transport=self._transport
        ) as client:
            response = await self._request_page(client, params, should_continue)
        named = response.headers.get(_LIMIT_HEADER, "")
        if not named.isdecimal() or int(named) == 0:
            raise AlpacaTradesError(
                f"Alpaca does not say how many requests it allows ({named!r})"
            )
        return int(named)

    async def _read_pages(
        self,
        client: httpx.AsyncClient,
        params: dict[str, str | int],
        response: httpx.Response,
        start: datetime,
        end: datetime,
        on_page: Callable[[TradesBySymbol], None],
        should_continue: Callable[[], bool],
    ) -> None:
        """Hand over ``response`` and every page after it."""
        tokens: set[str] = set()
        for _ in range(ALPACA_MAX_PAGES_PER_BATCH):
            if response.status_code == httpx.codes.BAD_REQUEST:
                raise AlpacaTradesError(
                    f"Alpaca refuses a later page (HTTP 400): {response.text[:200]}"
                )
            raws, token = _read_body(response)
            on_page(_parse_batch(raws, start, end))
            if not token:
                return
            if token in tokens:
                raise AlpacaTradesError("Alpaca repeats a page token")
            tokens.add(token)
            response = await self._request_page(
                client, params | {"page_token": token}, should_continue
            )
        raise AlpacaTradesError(
            f"Alpaca still has more after {ALPACA_MAX_PAGES_PER_BATCH} pages"
        )

    async def _request_page(
        self,
        client: httpx.AsyncClient,
        params: dict[str, str | int],
        should_continue: Callable[[], bool],
    ) -> httpx.Response:
        """One page's answer, which is a success or an HTTP 400."""
        for answer in range(1, ALPACA_MAX_RATE_LIMIT_ANSWERS + 1):
            _require_continue(should_continue)
            response = await request_with_retry(
                client, "GET", _BATCH_URL, self._batch_policy, params=params
            )
            match response.status_code:
                case httpx.codes.TOO_MANY_REQUESTS:
                    if answer < ALPACA_MAX_RATE_LIMIT_ANSWERS:
                        await self._wait_for_allowance(response, should_continue)
                case httpx.codes.UNAUTHORIZED | httpx.codes.FORBIDDEN as status:
                    raise AlpacaKeyRefusedError(
                        f"Alpaca refuses the key (HTTP {status})"
                    )
                case httpx.codes.BAD_REQUEST:
                    return response
                case _:
                    return response.raise_for_status()
        raise AlpacaTradesError(
            f"Alpaca answers HTTP 429 {ALPACA_MAX_RATE_LIMIT_ANSWERS} times in a row"
        )

    async def _wait_for_allowance(
        self, response: httpx.Response, should_continue: Callable[[], bool]
    ) -> None:
        now = self._clock()
        try:
            until = float(int(response.headers[_RESET_HEADER]))
        except (KeyError, ValueError):
            # Absent or unreadable: the allowance is back within a minute.
            until = now + ALPACA_RATE_LIMIT_WAIT_S
        until = max(until, now + _MIN_RATE_LIMIT_WAIT_S)
        while (left := until - self._clock()) > 0:
            _require_continue(should_continue)
            await self._sleep(min(left, _STOP_POLL_S))


def build_trades_client(
    api_key: str | None, api_secret: str | None
) -> AlpacaTradesClient:
    """The client for the configured credentials.

    Raises :class:`AlpacaTradesError`, which names the setting that is missing.
    """
    if not api_key:
        raise AlpacaTradesError("MT_ALPACA_API_KEY is not set")
    if not api_secret:
        raise AlpacaTradesError("MT_ALPACA_API_SECRET is not set")
    return AlpacaTradesClient(api_key, api_secret)


def _require_continue(should_continue: Callable[[], bool]) -> None:
    if not should_continue():
        raise AlpacaPullStoppedError("the pull was asked to stop")


__all__ = [
    "AlpacaKeyRefusedError",
    "AlpacaPullStoppedError",
    "AlpacaTrade",
    "AlpacaTradesClient",
    "AlpacaTradesError",
    "BatchResult",
    "TradesBySymbol",
    "build_trades_client",
    "counts_toward_volume",
    "is_closing_print",
    "is_off_exchange",
    "is_nasdaq",
    "is_official_close",
    "parse_trade",
    "volume_by_minute",
]
