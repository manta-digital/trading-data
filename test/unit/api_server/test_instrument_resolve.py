"""Which market an instrument id belongs to: the rules, without a database."""

from __future__ import annotations

from dataclasses import fields
from typing import Any

import pytest
from fastapi import HTTPException

from manta_trading.api_server.admission import Refusal
from manta_trading.api_server.instrument_reads import calendar_facts
from manta_trading.api_server.instrument_resolve import (
    ContractMatch,
    EquityMatch,
    KalshiMatch,
    Match,
    ProductMatch,
    can_be_contract,
    pick,
    product_matches,
)
from manta_trading.api_server.models.instruments import MarketId
from manta_trading.constants import AssetClass
from manta_trading.data.kalshi.serve_catalog import MarketRow
from manta_trading.data.tick.get_plan import ContractTarget
from manta_trading.data.tick.universe import TICK_UNIVERSE
from manta_trading.market.calendar_days import CalendarDataError
from manta_trading.market.instrument_facts import InstrumentDataError, InstrumentFacts


def _row(asset_class: AssetClass = AssetClass.EQUITY) -> EquityMatch:
    return EquityMatch(
        InstrumentFacts(
            symbol="ES",
            asset_class=asset_class,
            currency="USD",
            tick_size=None,
            lot_size=None,
            calendar_id="NYSE",
            first_listing_date=None,
            delisted=False,
            delisted_date=None,
        )
    )


def _kalshi() -> KalshiMatch:
    empty: dict[str, Any] = {field.name: None for field in fields(MarketRow)}
    return KalshiMatch(MarketRow(**empty | {"ticker": "KXCPI-26SEP"}))


PRODUCT = ProductMatch(next(e for e in TICK_UNIVERSE if e.product == "ES"))
CONTRACT = ContractMatch(ContractTarget("ESZ4", 5002, "ES"))


@pytest.mark.parametrize(
    ("match", "market"),
    [
        (_row(), MarketId.US_EQUITY),
        (_row(AssetClass.INDEX), MarketId.INDEX),
        (PRODUCT, MarketId.CME_FUTURES),
        (CONTRACT, MarketId.CME_FUTURES),
        (_kalshi(), MarketId.KALSHI),
    ],
)
def test_one_match_is_the_answer_and_states_its_market(
    match: Match, market: MarketId
) -> None:
    assert pick("X", [match]) is match
    assert match.market_id is market


def test_no_match_is_a_404() -> None:
    with pytest.raises(HTTPException) as refused:
        pick("NOPE", [])
    assert (refused.value.status_code, refused.value.detail) == (
        404,
        "Instrument 'NOPE' not found",
    )


@pytest.mark.parametrize(
    ("matches", "markets"),
    [
        ([PRODUCT, _row()], [MarketId.US_EQUITY, MarketId.CME_FUTURES]),
        (
            [_row(AssetClass.INDEX), _row()],
            [MarketId.US_EQUITY, MarketId.INDEX],
        ),
    ],
)
def test_matches_in_two_markets_are_refused_in_market_order(
    matches: list[Match], markets: list[MarketId]
) -> None:
    with pytest.raises(Refusal) as refused:
        pick("ES", matches)
    assert refused.value.status_code == 422
    assert refused.value.fields["markets"] == markets


def test_two_rows_in_one_market_are_damaged_data() -> None:
    with pytest.raises(InstrumentDataError, match="'ES' .* us_equity;"):
        pick("ES", [_row(), _row(), PRODUCT])


@pytest.mark.parametrize("instrument_id", ["ESZ4", "ESU4-ESZ4", "ESA1", "GCZ4"])
@pytest.mark.parametrize("market", [None, MarketId.CME_FUTURES])
def test_an_id_with_a_contract_s_form_can_be_one(
    instrument_id: str, market: MarketId | None
) -> None:
    assert can_be_contract(instrument_id, market)


@pytest.mark.parametrize("instrument_id", ["ES", "SPY", "NOPE", "KXCPI-26SEP", ""])
def test_other_ids_cannot_be_contracts(instrument_id: str) -> None:
    assert not can_be_contract(instrument_id, None)


def test_a_futures_product_is_found_without_a_query() -> None:
    assert product_matches("ES", None) == [PRODUCT]
    assert product_matches("ES", MarketId.CME_FUTURES) == [PRODUCT]
    assert product_matches("SPY", None) == []


def test_another_market_never_reaches_the_futures_lookups() -> None:
    assert not can_be_contract("ESA1", MarketId.US_EQUITY)
    assert product_matches("ES", MarketId.US_EQUITY) == []


def test_an_instrument_without_a_calendar_is_damaged_data() -> None:
    # No connection: the check comes before any query.
    with pytest.raises(CalendarDataError, match="SPY has no trading_calendar_id"):
        calendar_facts(None, "SPY", None)  # type: ignore[arg-type]
