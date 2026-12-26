"""The reads behind ``GET /api/v1/instruments/{instrument_id}`` (slice 194).

The route itself is tested in ``test_instruments_route.py``.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Iterator
from datetime import date
from decimal import Decimal
from typing import Any

import psycopg
import pytest
from fastapi.testclient import TestClient
from instrument_support import seed
from tick_support.roll_seed import ESZ4

from manta_trading.api_server.instrument_reads import calendar_facts, open_instant
from manta_trading.api_server.instrument_resolve import (
    contract_matches,
    primary_matches,
)
from manta_trading.api_server.models.instruments import MarketId
from manta_trading.constants import US_EQUITY_CALENDAR_ID, AssetClass
from manta_trading.data.tick.constants import CME_EQUITY_CALENDAR_ID
from manta_trading.data.tick.get_plan import (
    ContractAmbiguous,
    ContractNotFound,
    ContractTarget,
    held_sessions,
    resolve_contract,
)
from manta_trading.data.tick.manifest_reads import Conn
from manta_trading.data.tick.schema_families import SchemaFamily
from manta_trading.market.calendar_days import CalendarDataError
from manta_trading.market.instrument_facts import InstrumentFacts, instrument_facts


@pytest.fixture
def primary(instruments_db: str) -> Iterator[psycopg.Connection[Any]]:
    with psycopg.connect(instruments_db) as conn:
        yield conn


@pytest.fixture
async def tick(instruments_tick_db: str) -> AsyncIterator[Conn]:
    async with await psycopg.AsyncConnection.connect(instruments_tick_db) as conn:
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


# -- the primary lookup --------------------------------------------------------


@pytest.mark.parametrize(
    ("instrument_id", "market"),
    [
        (seed.LISTED, MarketId.US_EQUITY),
        (seed.INDEX, MarketId.INDEX),
        (seed.KALSHI_ACTIVE, MarketId.KALSHI),
    ],
)
def test_an_id_is_found_in_its_market_only(
    primary: psycopg.Connection[Any], instrument_id: str, market: MarketId
) -> None:
    for asked in (None, *MarketId):
        found = [m.market_id for m in primary_matches(primary, instrument_id, asked)]
        assert found == ([market] if asked in (None, market) else [])


def test_an_unknown_id_is_in_no_market(primary: psycopg.Connection[Any]) -> None:
    assert primary_matches(primary, "NOPE", None) == []


# -- the calendar reads --------------------------------------------------------


def test_a_calendar_without_sessions_is_damaged_data(
    primary: psycopg.Connection[Any],
) -> None:
    with primary.transaction(force_rollback=True):
        primary.execute(
            "INSERT INTO trading_calendars SELECT (jsonb_populate_record(c, "
            '\'{"calendar_id": "X194BARE", "calendar_name": "X194BARE"}\')).* '
            "FROM trading_calendars c WHERE calendar_id = %s",
            (US_EQUITY_CALENDAR_ID,),
        )
        with pytest.raises(CalendarDataError, match="X194BARE holds no"):
            calendar_facts(primary, "X", "X194BARE")


def test_a_held_session_the_calendar_lacks_is_damaged_data(
    primary: psycopg.Connection[Any],
) -> None:
    saturday = date(2024, 9, 7)
    with pytest.raises(CalendarDataError, match="2024-09-07"):
        open_instant(primary, CME_EQUITY_CALENDAR_ID, saturday)


# -- the contract reads --------------------------------------------------------


@pytest.mark.parametrize("symbol", ["ESZ4", seed.SPREAD])
async def test_a_contract_resolves_with_its_product(tick: Conn, symbol: str) -> None:
    target = await resolve_contract(tick, symbol)
    assert (target.contract, target.product) == (symbol, "ES")


async def test_a_contract_resolves_to_its_instrument(tick: Conn) -> None:
    assert await resolve_contract(tick, seed.GC_CONTRACT) == ContractTarget(
        seed.GC_CONTRACT, 6001, "GC"
    )


async def test_an_unknown_contract_is_not_found(tick: Conn) -> None:
    with pytest.raises(ContractNotFound, match="ESX9"):
        await resolve_contract(tick, "ESX9")


async def test_an_unknown_contract_is_no_match(tick: Conn) -> None:
    assert await contract_matches(tick, "ESX9") == []
    (match,) = await contract_matches(tick, "ESZ4")
    assert match.market_id is MarketId.CME_FUTURES


async def test_a_repeated_symbol_names_both_expirations(tick: Conn) -> None:
    with pytest.raises(ContractAmbiguous) as refused:
        await resolve_contract(tick, seed.REPEATED)
    for expiration in seed.REPEATED_EXPIRATIONS:
        assert f"{expiration:%Y-%m-%dT%H:%M:%S}" in str(refused.value)


async def test_held_sessions_are_read_per_family(tick: Conn) -> None:
    ticks = await held_sessions(tick, ESZ4.instrument_id, SchemaFamily.TICK_TIER)
    bars = await held_sessions(tick, ESZ4.instrument_id, SchemaFamily.BAR_1M)
    assert ticks is not None
    assert ticks[0] == seed.FIRST_TICK_SESSION
    assert ticks[1] > ticks[0]
    assert bars == (seed.FIRST_BAR_SESSION, seed.FIRST_BAR_SESSION)
    assert await held_sessions(tick, 6001, SchemaFamily.TICK_TIER) is None
