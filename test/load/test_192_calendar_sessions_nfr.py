"""Load test for ``GET /api/v1/calendars/{calendar_id}/sessions`` (slice 192).

The 180 plan's bound is "a year of sessions returns in well under a second".
This is its regression signal on the dedicated test-database machine: the
median of ten sequential requests for one NYSE year is under 500 ms. Nothing is
seeded — the migration chain holds the calendar — and the app is built with
``create_app(db_url=...)`` on a throwaway database, never the production URL.

Run::

    MT_RUN_LOAD_TESTS=1 uv run python scripts/run_tests.py load -- \
        test/load/test_192_calendar_sessions_nfr.py
"""

from __future__ import annotations

import os
import statistics
import time

import httpx
import pytest

from manta_trading.api_server.app import create_app

pytestmark = [
    pytest.mark.skipif(
        os.environ.get("MT_RUN_LOAD_TESTS") != "1",
        reason="MT_RUN_LOAD_TESTS=1 required",
    ),
    pytest.mark.timeout(300),
]

_MEDIAN_BOUND_S = 0.5
_TIMED_RUNS = 10
_URL = "/api/v1/calendars/NYSE/sessions?start=2025-01-01&end=2025-12-31"
_DAYS = 365


async def test_a_year_of_sessions_median_under_bound(migrated_db: str) -> None:
    app = create_app(db_url=migrated_db)
    samples: list[float] = []
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://load-test"
        ) as client:
            for run in range(_TIMED_RUNS + 1):
                started = time.perf_counter()
                response = await client.get(_URL)
                elapsed = time.perf_counter() - started
                assert response.status_code == 200, response.text
                assert response.json()["count"] == _DAYS
                if run:  # the first request warms the pool and is discarded
                    samples.append(elapsed)
    median = statistics.median(samples)
    print(f"192 sessions: median {median * 1000:.1f} ms over {_TIMED_RUNS} runs")
    assert median < _MEDIAN_BOUND_S
