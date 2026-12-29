"""Alpaca's raw daily bars: prices as traded on all US exchanges (issue #109)."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime
from typing import Any, Final

import httpx
import pandas as pd

from manta_trading.api.http_retry import RetryPolicy, request_with_retry
from manta_trading.data.adjustment.price_level import PRICES
from manta_trading.data.historical_minute.alpaca_symbols import to_alpaca_symbol

_URL: Final = "https://data.alpaca.markets/v2/stocks/bars"
_PAGE: Final = 10_000
_MAX_PAGES: Final = 1_000
_FIELDS: Final = dict(zip([*PRICES, "volume"], ("o", "h", "l", "c", "v"), strict=True))

FIRST_TRADED_DAY: Final = date(2016, 1, 4)
"""Alpaca's history starts here."""


class TradedBarsError(RuntimeError):
    """Alpaca's answer cannot be used."""


class TradedBarsClient:
    """Fetches the daily bars of many symbols. The free plan is enough."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        *,
        policy: RetryPolicy | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._headers = {"APCA-API-KEY-ID": api_key, "APCA-API-SECRET-KEY": api_secret}
        # The free plan allows 200 requests a minute: a refusal must be sat out.
        self._policy = policy or RetryPolicy(
            retries=4, backoff_seconds=[5.0, 15.0, 30.0, 60.0]
        )
        self._transport = transport

    async def fetch(
        self, symbols: Iterable[str], first: date, last: date
    ) -> dict[str, pd.DataFrame]:
        """Bars from ``first`` to ``last`` by stored symbol, dated by session.

        A symbol Alpaca cannot name, or has no bars for, is missing.
        """
        # A ticker's former holder shares its spelling, and Alpaca means today's.
        names = {to_alpaca_symbol(one): one for one in symbols if "_old" not in one}
        names.pop(None, None)
        rows: dict[str, list[dict[str, Any]]] = {}
        if not names:
            return {}
        params: dict[str, str | int] = {
            "symbols": ",".join(str(name) for name in names),
            "timeframe": "1Day",
            "start": first.isoformat(),
            "end": last.isoformat(),
            "adjustment": "raw",
            "feed": "sip",
            "limit": _PAGE,
        }
        async with httpx.AsyncClient(
            headers=self._headers, transport=self._transport
        ) as client:
            for _ in range(_MAX_PAGES):
                response = await request_with_retry(
                    client, "GET", _URL, self._policy, params=params
                )
                if response.status_code != httpx.codes.OK:
                    raise TradedBarsError(
                        f"Alpaca answered {response.status_code}: {response.text[:200]}"
                    )
                token = _read_page(response, rows)
                if not token:
                    return {names[name]: _to_frame(bars) for name, bars in rows.items()}
                params["page_token"] = token
        raise TradedBarsError(f"Alpaca still has more after {_MAX_PAGES} pages")


def _read_page(
    response: httpx.Response, rows: dict[str, list[dict[str, Any]]]
) -> str | None:
    """Add a page's bars to ``rows``; the token of the next page, if any."""
    try:
        body = response.json()
        for name, bars in (body["bars"] or {}).items():
            rows.setdefault(name, []).extend(bars)
        return body["next_page_token"]
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise TradedBarsError(f"Alpaca's bars cannot be read: {exc!r}") from exc


def _to_frame(bars: list[dict[str, Any]]) -> pd.DataFrame:
    try:
        # Stamped at midnight New York time, 04:00 or 05:00 UTC of the same day.
        days = [datetime.fromisoformat(bar["t"]).date() for bar in bars]
        data = {
            name: [float(bar[key]) for bar in bars] for name, key in _FIELDS.items()
        }
    except (KeyError, TypeError, ValueError) as exc:
        raise TradedBarsError(f"Alpaca's bars cannot be read: {exc!r}") from exc
    return pd.DataFrame(data, index=pd.Index(days, dtype=object)).sort_index()


__all__ = ["FIRST_TRADED_DAY", "TradedBarsClient", "TradedBarsError"]
