"""The index sources' saved answers for the tests of slice 195."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import UTC, date, datetime, time
from decimal import Decimal
from pathlib import Path
from typing import Any

import httpx
import psycopg

from manta_trading.api.http_retry import RetryPolicy
from manta_trading.api.polygon import DailyBar
from manta_trading.data.acquisition.index_bars.answers import THREE_TRIES

FIXTURES = Path(__file__).parent / "fixtures"

NO_PAUSE = RetryPolicy(
    retries=THREE_TRIES.retries,
    backoff_seconds=[0.0] * THREE_TRIES.retries,
    retryable_status_codes=THREE_TRIES.retryable_status_codes,
    retryable_errors=THREE_TRIES.retryable_errors,
)
"""The downloads' three tries without the pauses."""


def cboe_file(code: str) -> str:
    return (FIXTURES / "cboe" / f"{code}_History.csv").read_text(encoding="utf-8")


def yields_file(year: int) -> str:
    return (FIXTURES / "treasury" / f"yields_{year}.csv").read_text(encoding="utf-8")


def web(
    answers: Mapping[str, str | httpx.Response | Exception],
    asked: list[str] | None = None,
) -> Callable[[httpx.Request], httpx.Response]:
    """Answers by a part of the URL; a text is sent with status 200."""

    def answer(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        if asked is not None:
            asked.append(url)
        found = next(found for part, found in answers.items() if part in url)
        if isinstance(found, Exception):
            raise found
        return httpx.Response(200, text=found) if isinstance(found, str) else found

    return answer


def index_bar(close: int | str, day_range: int = 0) -> DailyBar:
    """A bar of an index; without ``day_range`` all four prices are the close."""
    price = Decimal(close)
    return DailyBar(price, price + day_range, price - day_range, price, Decimal(0))


def add_index(
    conn: psycopg.Connection[Any],
    symbol: str,
    provider: str | None,
    closes: Mapping[date, int | str] | None = None,
) -> None:
    """An active index whose stored bars have a range, with the state row of
    ``provider``, if it names one."""
    conn.execute(
        "INSERT INTO instruments (canonical_id, symbol, asset_class, venue,"
        " trading_calendar_id, eodhd_type, eodhd_exchange, first_data_date)"
        " VALUES (%s, %s, 'index', 'INDX', 'NYSE', 'INDEX', 'INDX', %s)",
        (symbol, symbol, min(closes) if closes else None),
    )
    for day, close in (closes or {}).items():
        bar = index_bar(close, day_range=1)
        conn.execute(
            "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume)"
            " VALUES (%s, %s, %s, %s, %s, %s, 0)",
            (
                datetime.combine(day, time(), UTC),
                symbol,
                bar.open,
                bar.high,
                bar.low,
                bar.close,
            ),
        )
    if provider is not None:
        conn.execute(
            "INSERT INTO acquisition_state"
            " (symbol, granularity, provider, last_attempt_ts, last_attempt_outcome)"
            " VALUES (%s, 'daily', %s, '2020-01-01', 'success')",
            (symbol, provider),
        )


def closes(conn: psycopg.Connection[Any], symbol: str) -> dict[date, Decimal]:
    """The stored closes of ``symbol`` by day."""
    return dict(
        conn.execute(
            "SELECT (time AT TIME ZONE 'UTC')::date, close FROM daily_ohlcv"
            " WHERE symbol = %s ORDER BY time",
            (symbol,),
        ).fetchall()
    )
