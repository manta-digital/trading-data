"""The reads behind ``GET /api/v1/instruments/{instrument_id}`` (slice 194).

The route itself is tested in ``test_instruments_route.py``.
"""

from __future__ import annotations

from fastapi.testclient import TestClient
from instrument_support import seed


def test_the_seeds_are_what_the_existing_routes_serve(
    instruments_client: TestClient,
) -> None:
    detail = instruments_client.get(f"/api/v1/symbols/{seed.INTRADAY}").json()
    assert detail["available"]["1d"]["start"] == seed.DAILY_START.isoformat()
    assert detail["available"]["1m"]["start"] == (seed.MINUTE_START.date().isoformat())

    market = instruments_client.get(f"/api/v1/kalshi/markets/{seed.KALSHI_SETTLED}")
    assert market.status_code == 200
    assert market.json()["settlement"]["settlement_ts"] is not None

    body = instruments_client.get("/api/v1/futures/products/ES/contracts").json()
    terms = {
        c["raw_symbol"]: (
            c["min_price_increment"],
            c["unit_of_measure"],
            c["unit_of_measure_qty"],
            c["currency"],
        )
        for c in body["contracts"]
    }
    assert terms["ESZ4"] == ("0.25", "IPNT", "50", "USD")
    assert terms[seed.SPREAD] == ("0.05", "CTRCT", None, "USD")
