"""EODHD at the HTTP boundary for tests: ``/eod/{ticker}`` served from memory."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import httpx

_OHLC = ("open", "high", "low", "close")


class FakeEodhd:
    """EODHD at the HTTP boundary: ``/eod/{ticker}`` by path, optionally by date."""

    def __init__(self) -> None:
        self.history: dict[str, dict[date, Decimal]] = {}
        self.status: dict[str, int] = {}
        self.network_error: set[str] = set()
        self.unusable: set[str] = set()  # tickers whose bars come back with no close
        self.calls: list[tuple[str, str | None]] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        ticker = request.url.path.rsplit("/", 1)[1]
        day = request.url.params.get("from")
        self.calls.append((ticker, day))
        if ticker in self.network_error:
            raise httpx.ConnectError("boom", request=request)
        if ticker in self.status:
            return httpx.Response(self.status[ticker])
        bars = [
            {"date": d.isoformat(), **dict.fromkeys(_OHLC, float(c)), "volume": 1}
            for d, c in sorted(self.history.get(ticker, {}).items())
            if day is None or d.isoformat() == day
        ]
        if ticker in self.unusable:
            bars = [{**bar, "close": None} for bar in bars]
        return httpx.Response(200, json=bars)

    def client(self) -> httpx.Client:
        return httpx.Client(transport=httpx.MockTransport(self))
