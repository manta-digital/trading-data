"""The reads behind ``GET /api/v1/instruments/{instrument_id}`` (slice 194).

The route itself is tested in ``test_instruments_route.py``.
"""

from __future__ import annotations

from collections.abc import Iterator
from decimal import Decimal
from typing import Any

import psycopg
import pytest
from fastapi.testclient import TestClient
from instrument_support import seed

from manta_trading.constants import US_EQUITY_CALENDAR_ID, AssetClass
from manta_trading.market.instrument_facts import InstrumentFacts, instrument_facts


@pytest.fixture
def primary(instruments_db: str) -> Iterator[psycopg.Connection[Any]]:
    with psycopg.connect(instruments_db) as conn:
        yield conn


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


# -- the equity read -----------------------------------------------------------


def test_an_unknown_symbol_has_no_facts(primary: psycopg.Connection[Any]) -> None:
    assert instrument_facts(primary, "NOPE") == []


def test_a_symbol_s_facts_are_its_stored_columns(
    primary: psycopg.Connection[Any],
) -> None:
    assert instrument_facts(primary, seed.LISTED) == [
        InstrumentFacts(
            symbol=seed.LISTED,
            asset_class=AssetClass.EQUITY,
            currency="USD",
            tick_size=Decimal("0.01000000"),
            lot_size=Decimal("100.00000000"),
            calendar_id=US_EQUITY_CALENDAR_ID,
            first_listing_date=seed.LISTING_DATE,
            delisted=False,
            delisted_date=None,
        )
    ]
    (gone,) = instrument_facts(primary, seed.DELISTED_DATED)
    assert (gone.delisted, gone.delisted_date) == (True, seed.DELISTED_DATE)


def test_every_row_of_a_symbol_is_returned(primary: psycopg.Connection[Any]) -> None:
    assert [f.symbol for f in instrument_facts(primary, seed.TWICE)] == [
        seed.TWICE,
        seed.TWICE,
    ]


def test_an_index_is_read_as_one(primary: psycopg.Connection[Any]) -> None:
    (index,) = instrument_facts(primary, seed.INDEX)
    assert index.asset_class is AssetClass.INDEX
