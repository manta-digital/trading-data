"""One daily cycle with stand-ins for EODHD and Polygon (slice 195 D2)."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time
from functools import partial
from typing import Any, Self
from unittest.mock import MagicMock

import httpx
import pytest
from market_day_support import NIGHT, WEEK, FakeDays

from manta_trading.data.acquisition.daemon import daily
from manta_trading.data.acquisition.daemon.daily import CycleReport, run_daily_cycle
from manta_trading.data.acquisition.daemon.runner import QUOTA_BUCKET_VAR
from manta_trading.data.acquisition.quota import QuotaBucket


class Killed(BaseException):
    """The process ends here."""


class Night(datetime):
    """The clock of the pass."""

    @classmethod
    def now(cls, tz: Any = None) -> Self:
        return cls.fromtimestamp(NIGHT.timestamp(), tz)


@dataclass
class Eodhd:
    """EODHD's answers by ticker. An unknown one is a 404."""

    bars: Mapping[str, list[dict[str, Any]]] = field(default_factory=dict)
    splits: Mapping[str, list[dict[str, str]]] = field(default_factory=dict)
    killed_at: str | None = None
    status: int = 200
    asked: list[str] = field(default_factory=list)

    def answer(self, request: httpx.Request) -> httpx.Response:
        _, _api, kind, ticker = request.url.path.split("/")
        self.asked.append(f"{kind} {ticker}")
        if kind == self.killed_at:
            raise Killed
        body = (self.splits if kind == "splits" else self.bars).get(ticker)
        if self.status != httpx.codes.OK:
            return httpx.Response(self.status)
        return httpx.Response(404) if body is None else httpx.Response(200, json=body)


def eod(day: date, volume: int, price: int = 10) -> dict[str, Any]:
    prices = dict.fromkeys(("open", "high", "low", "close"), price)
    return {"date": day.isoformat(), "volume": volume, **prices}


type Cycle = Callable[..., CycleReport]


def open_cycle(database_url: str, monkeypatch: pytest.MonkeyPatch) -> Iterator[Cycle]:
    """One cycle over all active symbols with the given sources."""
    settings = MagicMock(timescale_db_url=database_url, eodhd_api_key="k")
    monkeypatch.setattr(daily, "Settings", lambda: settings)
    monkeypatch.setattr(daily, "datetime", Night)
    monkeypatch.setattr(
        daily,
        "_last_completed_session",
        lambda _conn, _symbol: datetime.combine(WEEK[-1], time(14, 30), UTC),
    )
    client = httpx.Client

    def run(eodhd: Eodhd, days: FakeDays, **kwargs: Any) -> CycleReport:
        transport = httpx.MockTransport(eodhd.answer)
        monkeypatch.setattr(httpx, "Client", partial(client, transport=transport))
        return run_daily_cycle(**{"polygon": days, **kwargs})

    token = QUOTA_BUCKET_VAR.set(QuotaBucket(now=lambda: 0.0, sleep=lambda _s: None))
    yield run
    QUOTA_BUCKET_VAR.reset(token)
