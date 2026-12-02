"""Load test for ``GET /api/v1/quotes`` (slice 191 D9, latency target).

The 180 plan's bound is "a 100-symbol request returns well under a second on
production". This is its regression signal on the dedicated test-database
machine (slice 917; slower than production and reached over the LAN, see
``conftest.py``): the median of ten sequential 100-symbol requests is under
500 ms. Requests are sequential, so pool saturation is not exercised (D9 names
that gap).

The fixture seeds 100 equities, each with two daily bars on the two latest
stored sessions of the migrated calendar and a split between them, so every
request runs all three statements and the split arithmetic. The app is built
with ``create_app(db_url=...)`` on that throwaway database, never the
production URL, and driven in-process through ``httpx.ASGITransport``.

Run::

    MT_RUN_LOAD_TESTS=1 uv run python scripts/run_tests.py load -- \
        test/load/test_191_quotes_nfr.py
"""

from __future__ import annotations

import os
import statistics
import time
from datetime import UTC, datetime
from decimal import Decimal

import httpx
import psycopg
import pytest
from quote_support.seed import (
    PREFIX,
    seed_bars,
    seed_instrument,
    seed_split,
    stored_sessions,
)

from manta_trading.api_server.app import create_app
from manta_trading.constants import API_MAX_QUOTE_SYMBOLS

pytestmark = [
    pytest.mark.skipif(
        os.environ.get("MT_RUN_LOAD_TESTS") != "1",
        reason="MT_RUN_LOAD_TESTS=1 required",
    ),
    pytest.mark.timeout(300),
]

_MEDIAN_BOUND_S = 0.5
"""D9: under 500 ms median on the test-database machine. Measured 2026-12-02 on
that machine: 8.3 ms median over 10 runs."""

_TIMED_RUNS = 10

_SYMBOLS = [f"{PREFIX}L{i:03d}" for i in range(API_MAX_QUOTE_SYMBOLS)]


@pytest.fixture
def quotes_db(migrated_db: str) -> str:
    with psycopg.connect(migrated_db) as conn:
        latest, previous = stored_sessions(conn, datetime.now(UTC), 2)
        for i, symbol in enumerate(_SYMBOLS):
            seed_instrument(conn, symbol)
            price = Decimal(100 + i)
            seed_bars(
                conn, symbol, [(latest, price, 1000 + i), (previous, price * 2, 900)]
            )
            seed_split(conn, symbol, latest, Decimal("2"), Decimal("1"))
    return migrated_db


async def test_100_symbol_quotes_median_under_bound(quotes_db: str) -> None:
    url = "/api/v1/quotes?symbols=" + ",".join(_SYMBOLS)
    app = create_app(db_url=quotes_db)
    samples: list[float] = []
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://load-test"
        ) as client:
            for run in range(_TIMED_RUNS + 1):
                started = time.perf_counter()
                response = await client.get(url)
                elapsed = time.perf_counter() - started
                assert response.status_code == 200, response.text
                quotes = response.json()["quotes"]
                assert [q["status"] for q in quotes] == ["ok"] * API_MAX_QUOTE_SYMBOLS
                assert all(q["change"] == 0.0 for q in quotes)  # split applied
                if run:  # the first request warms the pool and is discarded
                    samples.append(elapsed)
    median = statistics.median(samples)
    print(f"191 quotes: median {median * 1000:.1f} ms over {_TIMED_RUNS} runs")
    assert median < _MEDIAN_BOUND_S
