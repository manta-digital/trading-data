"""``period_start``, ``period_end`` and ``closing_print`` on ``utc`` bars, over a
real calendar (slice 193 D2, D5).

One module database: SPY's minutes around the 2026-01-14 extended close (20:00
New York, 01:00 UTC on the 15th), one 2019 minute, and ORPH, bars with no
instrument row. The rollups and coverage are refreshed for ``limit`` reads.
"""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from typing import Any

import psycopg
import pytest
from fastapi.testclient import TestClient
from tick_support.api import client_for

from manta_trading.constants import (
    GRANULARITY_SOURCE,
    MINUTE_COVERAGE_VIEW,
    Granularity,
)

PRINT = datetime(2026, 1, 15, 1, tzinfo=UTC)
MINUTES = [PRINT + timedelta(minutes=n) for n in (-90, -2, -1, 0)]
OLD = datetime(2019, 6, 3, 15, tzinfo=UTC)
VIEWS = [
    GRANULARITY_SOURCE[g]
    for g in (Granularity.M5, Granularity.M15, Granularity.H1, Granularity.H4)
] + [MINUTE_COVERAGE_VIEW]
BARS = "/api/v1/bars/{symbol}?granularity={g}&{window}"


@pytest.fixture(scope="module")
def client(module_migrated_db: str) -> Iterator[TestClient]:
    url = module_migrated_db
    with psycopg.connect(url) as conn:
        conn.execute(
            "INSERT INTO instruments (canonical_id, symbol, asset_class, venue, "
            "trading_calendar_id, eodhd_type, eodhd_exchange) VALUES "
            "('SPY.US', 'SPY', 'etf', 'US', 'NYSE', 'ETF', 'NYSE ARCA')"
        )
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO minute_ohlcv (time, symbol, open, high, low, close, "
                "volume, off_tape) VALUES (%s, %s, 100, 101, 99, 100.5, 10, 0)",
                [(t, "SPY") for t in [OLD, *MINUTES]] + [(t, "ORPH") for t in MINUTES],
            )
    with psycopg.connect(url, autocommit=True) as conn:
        for view in VIEWS:
            conn.execute(f"CALL refresh_continuous_aggregate('{view}', NULL, NULL)")
    yield from client_for(url, None)


def _bars(
    client: TestClient, g: str, window: str, symbol: str = "SPY"
) -> list[dict[str, Any]]:
    response = client.get(BARS.format(symbol=symbol, g=g, window=window))
    assert response.status_code == 200, response.text
    return response.json()["bars"]


def test_the_bar_at_the_extended_close_is_the_closing_print(
    client: TestClient,
) -> None:
    bars = _bars(client, "1m", "start=2026-01-15&end=2026-01-15")

    assert [
        (b["period_start"][11:16], b["period_end"][11:16], b["closing_print"])
        for b in bars
    ] == [
        ("00:58", "00:59", False),
        ("00:59", "01:00", False),
        ("01:00", "01:00", True),
    ]
    assert all(b["period_start"] == b["timestamp"] for b in bars)


def test_the_hour_stamped_at_the_close_is_the_print(client: TestClient) -> None:
    bars = _bars(client, "1h", "start=2026-01-15&end=2026-01-15")

    assert bars[-1]["timestamp"] == "2026-01-15T01:00:00Z"
    assert bars[-1]["period_end"] == bars[-1]["timestamp"]
    assert [b["closing_print"] for b in bars] == [False, True]


def test_before_the_calendar_the_mark_is_null(client: TestClient) -> None:
    [bar] = _bars(client, "1m", "start=2019-06-03&end=2019-06-03")

    assert bar["closing_print"] is None
    assert bar["period_end"] == "2019-06-03T15:01:00Z"


@pytest.mark.parametrize("g", ["1m", "1h"])
def test_a_limit_read_returns_the_same_rows_as_the_range(
    client: TestClient, g: str
) -> None:
    ranged = _bars(client, g, "start=2026-01-14&end=2026-01-15&adjusted=false")

    latest = _bars(client, g, "limit=2&adjusted=false")

    assert latest == ranged[-2:]
    assert len(latest[0]) == 9


def test_a_symbol_without_an_instrument_row_is_served_with_null(
    client: TestClient,
) -> None:
    window = "start=2026-01-15&end=2026-01-15&adjusted=false"
    bars = _bars(client, "1m", window, symbol="ORPH")

    assert [b["closing_print"] for b in bars] == [None, None, None]
    adjusted = client.get(
        BARS.format(symbol="ORPH", g="1m", window="start=2026-01-15&end=2026-01-15")
    )
    assert adjusted.status_code == 404
