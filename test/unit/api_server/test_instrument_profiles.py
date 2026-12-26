"""The per-market constants, against the published contract and the bar routes."""

from __future__ import annotations

import pytest
from pydantic import BaseModel

from manta_trading.api_server.instrument_profiles import (
    ASSET_CLASS_MARKET,
    PROFILES,
    TICKS_TOKEN,
)
from manta_trading.api_server.models.futures import FuturesBarsResponse
from manta_trading.api_server.models.instruments import MarketId
from manta_trading.api_server.models.kalshi_timeseries import CandlesResponse
from manta_trading.api_server.models.responses import BarsResponse
from manta_trading.constants import AssetClass
from manta_trading.data.kalshi.candle_repository import CANDLE_COLUMNS

INTERVALS = ["1m", "5m", "15m", "1h", "4h", "1d"]
TOKENS = {
    MarketId.US_EQUITY: INTERVALS,
    MarketId.INDEX: INTERVALS,
    MarketId.CME_FUTURES: [*INTERVALS, "ticks"],
    MarketId.KALSHI: ["1m", "1h", "1d", "ticks"],
}

BAR_PRICES = {"open", "high", "low", "close"}
QUOTE_PRICES = {
    f"yes_{side}_{name}"
    for side in ("bid", "ask")
    for name in ("open", "high", "low", "close")
}
#: Each market's price fields, then its other ones.
FIELDS: dict[MarketId, tuple[set[str], set[str]]] = {
    MarketId.US_EQUITY: (BAR_PRICES, {"volume"}),
    MarketId.INDEX: (BAR_PRICES, {"volume"}),
    MarketId.CME_FUTURES: (
        BAR_PRICES | {"price", "bid_price", "ask_price"},
        {"volume", "size", "bid_size", "ask_size"},
    ),
    MarketId.KALSHI: (
        BAR_PRICES | QUOTE_PRICES | {"price"},
        {"volume", "open_interest", "size"},
    ),
}


def test_every_market_has_a_profile_and_every_asset_class_a_market() -> None:
    assert set(PROFILES) == set(MarketId)
    assert set(ASSET_CLASS_MARKET) == set(AssetClass)


@pytest.mark.parametrize(
    ("market", "response"),
    [
        (MarketId.US_EQUITY, BarsResponse),
        (MarketId.INDEX, BarsResponse),
        (MarketId.CME_FUTURES, FuturesBarsResponse),
        (MarketId.KALSHI, CandlesResponse),
    ],
)
def test_the_stamp_is_the_one_the_bar_response_states(
    market: MarketId, response: type[BaseModel]
) -> None:
    assert PROFILES[market].bar_stamping is response.model_fields["stamp"].default


@pytest.mark.parametrize("market", list(MarketId))
def test_the_tokens_and_fields_are_the_published_ones(market: MarketId) -> None:
    profile = PROFILES[market]
    tokens = [str(token) for token in profile.bar_tokens]
    assert tokens + ([TICKS_TOKEN] if profile.has_ticks else []) == TOKENS[market]

    names = [field.name for field in profile.fields]
    assert len(names) == len(set(names))
    prices, others = FIELDS[market]
    assert {field.name for field in profile.fields if field.is_price} == prices
    assert {field.name for field in profile.fields if not field.is_price} == others


def test_kalshi_quote_fields_are_stored_columns() -> None:
    stored = {column for column, _ in CANDLE_COLUMNS}
    quotes = [
        field.name
        for field in PROFILES[MarketId.KALSHI].fields
        if field.name.startswith(("yes_bid_", "yes_ask_"))
    ]
    assert len(quotes) == 8
    assert {f"{name}_dollars" for name in quotes} <= stored
