"""Polygon's daily bars of the whole market: the referee for minute bars.

One request returns a session's bars of every US stock, as traded. Measured
2026-12-30 on stocks above a million shares: from the second day on, no volume was
more than 5% from the sum of the trades, where EODHD's was for up to 3% of them,
and EODHD rounds prices below $1 to the cent.

The free plan is enough. It allows five requests a minute and reaches back two years
(:data:`HISTORY`).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from typing import Any, Final, Protocol

import httpx

from manta_trading.api.http_retry import RetryPolicy, request_with_retry
from manta_trading.logging import get_logger

_logger = get_logger(__name__)

_URL: Final = "https://api.polygon.io/v2/aggs/grouped/locale/us/market/stocks/{session}"

HISTORY: Final = timedelta(days=729)
"""How far back the free plan answers, a day short of its two years."""


class MarketDayError(RuntimeError):
    """Polygon's answer cannot be used."""


@dataclass(frozen=True, slots=True)
class DailyBar:
    """One symbol's day as traded; the volume is in that day's shares."""

    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal


class MarketDays(Protocol):
    """Where a session's daily bars come from."""

    async def read(self, session: date) -> dict[str, DailyBar]:
        """The bars by our ticker; empty while the source has none."""
        ...


class PolygonDays:
    """Reads a session's daily bars from Polygon."""

    def __init__(
        self,
        api_key: str,
        *,
        policy: RetryPolicy | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._headers = {"Authorization": f"Bearer {api_key}"}
        # The allowance is back within a minute: a refusal must be sat out.
        self._policy = policy or RetryPolicy(
            retries=4, backoff_seconds=[15.0, 30.0, 60.0, 60.0]
        )
        self._transport = transport

    async def read(self, session: date) -> dict[str, DailyBar]:
        async with httpx.AsyncClient(
            headers=self._headers, transport=self._transport, timeout=60
        ) as client:
            response = await request_with_retry(
                client,
                "GET",
                _URL.format(session=session),
                self._policy,
                params={"adjusted": "false"},
            )
        if response.status_code == httpx.codes.FORBIDDEN:
            # Too old for the plan, or not over yet. A refused key looks the same, so
            # say it; the ``accuracy check`` row fails if it goes on.
            _logger.warning(
                "Polygon does not serve %s: %s", session, response.text[:200]
            )
            return {}
        if response.status_code != httpx.codes.OK:
            raise MarketDayError(
                f"Polygon answered {response.status_code} for {session}: "
                f"{response.text[:200]}"
            )
        return read_market_day(response.text)


def read_market_day(text: str) -> dict[str, DailyBar]:
    """The bars in one of Polygon's grouped daily answers, by our ticker."""
    try:
        body: dict[str, Any] = json.loads(text, parse_float=Decimal, parse_int=Decimal)
        return {
            from_polygon_symbol(one["T"]): DailyBar(
                one["h"], one["l"], one["c"], one["v"]
            )
            for one in body.get("results") or []
        }
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise MarketDayError(f"Polygon's bars cannot be read: {exc!r}") from exc


def from_polygon_symbol(ticker: str) -> str:
    """Our spelling: ``BRK.B`` is ``BRK-B``, and the preferred ``BACpK`` ``BAC-PK``."""
    return ticker.replace(".", "-").replace("p", "-P", 1)


__all__ = [
    "HISTORY",
    "DailyBar",
    "MarketDayError",
    "MarketDays",
    "PolygonDays",
    "from_polygon_symbol",
    "read_market_day",
]
