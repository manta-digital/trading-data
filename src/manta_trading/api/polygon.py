"""The one client for Polygon's REST API (slice 195 D1).

One request returns a session's bars of every US stock, as traded. Two others return
those of every index and of every currency rate. Measured 2026-12-30 on stocks above a
million shares: from the second day on, no volume was more than 5% from the sum of the
trades, where EODHD's was for up to 3% of them, and EODHD rounds prices below $1 to the
cent.

The free plan is enough. It allows five calls a minute for the account, so the client
spaces its calls, and one process at a time uses it (``data/polygon_session.py``).
"""

from __future__ import annotations

import asyncio
import json
import time
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any, Final, Protocol

import httpx

from manta_trading.api.http_retry import RetryPolicy, request_with_retry
from manta_trading.constants import POLYGON_CALL_INTERVAL, POLYGON_PUBLISH_DELAY
from manta_trading.logging import get_logger

_logger = get_logger(__name__)

_BASE: Final = "https://api.polygon.io"
_GROUPED: Final = "/v2/aggs/grouped/locale/"
_STOCKS: Final = _GROUPED + "us/market/stocks/{session}"
_INDEXES: Final = _GROUPED + "us/market/indices/{session}"
_CURRENCIES: Final = _GROUPED + "global/market/fx/{session}"

_INDEX_PREFIX: Final = "I:"
_CURRENCY_PREFIX: Final = "C:"

_UNREADABLE_SHARE: Final = 0.01
"""Of an answer's records, how many may lack a field."""

HISTORY: Final = timedelta(days=729)
"""How far back the free plan answers, a day short of its two years."""


class PolygonError(RuntimeError):
    """Polygon refused a call, or its answer cannot be used.

    ``status`` is ``None`` if no answer came at all.
    """

    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


@dataclass(frozen=True, slots=True)
class DailyBar:
    """One symbol's day as traded; the volume is in that day's shares."""

    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal


class MarketDays(Protocol):
    """Where a session's daily bars come from."""

    async def read(
        self, session: date, closed_at: datetime
    ) -> dict[str, DailyBar] | None:
        """The bars by our ticker, or ``None`` while they are not published yet."""
        ...


class IndexDays(Protocol):
    """Where a session's index values and currency rates come from."""

    async def read_indexes(
        self, session: date, closed_at: datetime
    ) -> dict[str, DailyBar] | None:
        """The indexes by their code, or ``None`` while not published yet."""
        ...

    async def read_currencies(
        self, session: date, closed_at: datetime
    ) -> dict[str, DailyBar] | None:
        """The rates by pair (``EURUSD``), or ``None`` while not published yet."""
        ...


class PolygonClient:
    """Calls Polygon, one call at a time and never faster than the plan allows.

    Each call opens its own connection: every synchronous caller has its own
    ``asyncio.run``, and a connection kept from an earlier one fails there.
    """

    def __init__(
        self,
        api_key: str,
        *,
        policy: RetryPolicy | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
        now: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        self._headers = {"Authorization": f"Bearer {api_key}"}
        # The allowance is back within a minute: a refusal must be sat out.
        self._policy = policy or RetryPolicy(
            read_timeout=60.0,
            retries=4,
            backoff_seconds=[15.0, 30.0, 60.0, 60.0],
            retryable_errors=(httpx.TransportError,),
        )
        self._transport = transport
        self._clock = clock
        self._sleep = sleep
        self._now = now
        self._last_call: float | None = None

    async def get(self, path: str, params: Mapping[str, str]) -> str:
        """The body Polygon answers ``path`` with; anything but 200 is an error."""
        await self._wait_for_turn()
        try:
            async with httpx.AsyncClient(
                base_url=_BASE, headers=self._headers, transport=self._transport
            ) as client:
                response = await request_with_retry(
                    client, "GET", path, self._policy, params=dict(params)
                )
        except httpx.HTTPStatusError as exc:
            # A refusal that outlasted the retries.
            raise _refused(path, exc.response) from exc
        except httpx.TransportError as exc:
            raise PolygonError(f"no answer from Polygon for {path}: {exc!r}") from exc
        finally:
            self._last_call = self._clock()
        if response.status_code != httpx.codes.OK:
            raise _refused(path, response)
        return response.text

    async def read(
        self, session: date, closed_at: datetime
    ) -> dict[str, DailyBar] | None:
        """Every stock's bar of ``session``, by our ticker.

        ``None`` means that Polygon may still publish it. From
        ``POLYGON_PUBLISH_DELAY`` after ``closed_at`` on, a refusal or an answer
        without bars is an error. A session that has not closed is not asked for:
        Polygon would answer with the bars so far.
        """
        return await self._read_group(_STOCKS, session, closed_at, from_polygon_symbol)

    async def read_indexes(
        self, session: date, closed_at: datetime
    ) -> dict[str, DailyBar] | None:
        """Every index of ``session`` by Polygon's code, without its ``I:``.

        ``None`` and errors as for :meth:`read`.
        """
        return await self._read_group(
            _INDEXES, session, closed_at, lambda code: code.removeprefix(_INDEX_PREFIX)
        )

    async def read_currencies(
        self, session: date, closed_at: datetime
    ) -> dict[str, DailyBar] | None:
        """Every currency pair of the day ``session``, without its ``C:``.

        ``None`` and errors as for :meth:`read`. The day ends at midnight UTC, and
        until then Polygon refuses it.
        """
        return await self._read_group(
            _CURRENCIES,
            session,
            closed_at,
            lambda pair: pair.removeprefix(_CURRENCY_PREFIX),
        )

    async def _read_group(
        self,
        path: str,
        session: date,
        closed_at: datetime,
        name: Callable[[str], str],
    ) -> dict[str, DailyBar] | None:
        age = self._now() - closed_at
        if age < timedelta(0):
            return None
        path = path.format(session=session)
        try:
            bars = read_market_day(await self.get(path, {"adjusted": "false"}), name)
        except PolygonError as exc:
            if exc.status != httpx.codes.FORBIDDEN or age >= POLYGON_PUBLISH_DELAY:
                raise
            _logger.info("Polygon has not published %s: %s", session, exc)
            return None
        if bars:
            return bars
        if age >= POLYGON_PUBLISH_DELAY:
            raise PolygonError(f"Polygon has no bars at {path}", httpx.codes.OK)
        _logger.info("Polygon has not published %s: nothing at %s", session, path)
        return None

    async def _wait_for_turn(self) -> None:
        if self._last_call is None:
            return
        spent = self._clock() - self._last_call
        wait = POLYGON_CALL_INTERVAL.total_seconds() - spent
        if wait > 0:
            await self._sleep(wait)


def _refused(path: str, response: httpx.Response) -> PolygonError:
    return PolygonError(
        f"Polygon answered {response.status_code} for {path}: {response.text[:200]}",
        response.status_code,
    )


def from_polygon_symbol(ticker: str) -> str:
    """Our spelling: ``BRK.B`` is ``BRK-B``, and the preferred ``BACpK`` ``BAC-PK``."""
    return ticker.replace(".", "-").replace("p", "-P", 1)


def read_market_day(
    text: str, name: Callable[[str], str] = from_polygon_symbol
) -> dict[str, DailyBar]:
    """The bars in one of Polygon's grouped daily answers, by ``name`` of the ticker.

    A record that lacks a field costs only its own ticker. More than
    ``_UNREADABLE_SHARE`` of them mean that Polygon changed its answer.
    """
    bars: dict[str, DailyBar] = {}
    unreadable: list[Any] = []
    try:
        body: dict[str, Any] = json.loads(text, parse_float=Decimal, parse_int=Decimal)
        records = body.get("results") or []
        for one in records:
            try:
                bars[name(one["T"])] = DailyBar(
                    one["o"], one["h"], one["l"], one["c"], one["v"]
                )
            except KeyError:
                # Named below; the other records are sound.
                unreadable.append(one)
    except (ValueError, TypeError, AttributeError) as exc:
        raise PolygonError(
            f"Polygon's bars cannot be read: {exc!r}", httpx.codes.OK
        ) from exc
    if len(unreadable) > _UNREADABLE_SHARE * len(records):
        raise PolygonError(
            f"Polygon's bars cannot be read: {len(unreadable)} of {len(records)}"
            f" records lack a field, such as {unreadable[0]}",
            httpx.codes.OK,
        )
    if unreadable:
        _logger.error("Polygon's records without a field: %s", unreadable[:10])
    return bars


__all__ = [
    "HISTORY",
    "DailyBar",
    "IndexDays",
    "MarketDays",
    "PolygonClient",
    "PolygonError",
    "from_polygon_symbol",
    "read_market_day",
]
