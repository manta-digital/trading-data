"""The instrument metadata route with the tick database unreachable.

Only an id that can be futures needs it (slice 194, D2).
"""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from instrument_support import seed
from tick_support.api import CLOSED_PORT_SECRET, client_for, closed_port_url

from manta_trading.api_server.models.instruments import MarketId


@pytest.fixture
def client(instruments_db: str) -> Iterator[TestClient]:
    yield from client_for(instruments_db, closed_port_url())


@pytest.mark.parametrize(
    ("instrument_id", "market", "status"),
    [
        (seed.LISTED, None, 200),
        (seed.KALSHI_ACTIVE, None, 200),
        ("NOPE", None, 404),
        ("ES", None, 422),
        ("ES", MarketId.US_EQUITY, 200),
        ("ES", MarketId.CME_FUTURES, 503),
        ("ESZ4", None, 503),
        (seed.CONTRACT_SHAPED, None, 503),
        (seed.CONTRACT_SHAPED, MarketId.US_EQUITY, 200),
    ],
)
def test_only_an_id_that_can_be_futures_needs_the_tick_database(
    client: TestClient, instrument_id: str, market: MarketId | None, status: int
) -> None:
    params = {} if market is None else {"market": market}
    response = client.get(f"/api/v1/instruments/{instrument_id}", params=params)
    assert response.status_code == status, response.text
    if status == 503:
        assert set(response.json()) == {"error"}
        assert CLOSED_PORT_SECRET not in response.text
