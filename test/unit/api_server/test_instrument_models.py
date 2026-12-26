"""The instrument metadata response: its exact JSON, with every key required."""

from __future__ import annotations

import json
from datetime import UTC, date, datetime
from typing import Any

import pytest
from pydantic import BaseModel, ValidationError

from manta_trading.api_server.models import instruments as models
from manta_trading.api_server.models.instruments import (
    AdjustmentBasis,
    Continuity,
    EventKind,
    InstrumentCalendar,
    InstrumentEvent,
    InstrumentField,
    InstrumentLifecycle,
    InstrumentMarket,
    InstrumentResponse,
    InstrumentTerms,
    MarketId,
    ValueType,
)
from manta_trading.constants import BarStamp

SPY_JSON: dict[str, Any] = {
    "instrument_id": "SPY",
    "market": {
        "market_id": "us_equity",
        "timezone": "America/New_York",
        "calendar": {
            "calendar_id": "NYSE",
            "has_extended_hours": True,
            "held_from": "2020-01-02",
            "held_through": "2028-12-29",
        },
        "bar_stamping": "period_start",
        "adjustment_bases": ["raw", "split_dividend"],
        "continuity": "adjusted",
    },
    "terms": {
        "tick_size": None,
        "lot_size": None,
        "multiplier": None,
        "currency": "USD",
    },
    "lifecycle": {
        "end_of_life": None,
        "events": [{"kind": "listing", "time": None}],
    },
    "continuous": False,
    "fields": [
        {"name": "open", "value_type": "float64", "is_price": True},
        {"name": "high", "value_type": "float64", "is_price": True},
        {"name": "low", "value_type": "float64", "is_price": True},
        {"name": "close", "value_type": "float64", "is_price": True},
        {"name": "volume", "value_type": "float64", "is_price": False},
    ],
    "served_from": {
        "1m": None,
        "5m": None,
        "15m": None,
        "1h": None,
        "4h": None,
        "1d": "1993-01-29T00:00:00Z",
    },
}


def _spy() -> InstrumentResponse:
    return InstrumentResponse(
        instrument_id="SPY",
        market=InstrumentMarket(
            market_id=MarketId.US_EQUITY,
            timezone="America/New_York",
            calendar=InstrumentCalendar(
                calendar_id="NYSE",
                has_extended_hours=True,
                held_from=date(2020, 1, 2),
                held_through=date(2028, 12, 29),
            ),
            bar_stamping=BarStamp.PERIOD_START,
            adjustment_bases=[AdjustmentBasis.RAW, AdjustmentBasis.SPLIT_DIVIDEND],
            continuity=Continuity.ADJUSTED,
        ),
        terms=InstrumentTerms(
            tick_size=None, lot_size=None, multiplier=None, currency="USD"
        ),
        lifecycle=InstrumentLifecycle(
            end_of_life=None,
            events=[InstrumentEvent(kind=EventKind.LISTING, time=None)],
        ),
        continuous=False,
        fields=[
            InstrumentField(name=name, value_type=ValueType.FLOAT64, is_price=price)
            for name, price in (
                ("open", True),
                ("high", True),
                ("low", True),
                ("close", True),
                ("volume", False),
            )
        ],
        served_from={
            **dict.fromkeys(("1m", "5m", "15m", "1h", "4h")),
            "1d": datetime(1993, 1, 29, tzinfo=UTC),
        },
    )


def test_a_response_serializes_to_the_published_example() -> None:
    body = _spy().model_dump_json()
    assert json.loads(body) == SPY_JSON
    assert list(json.loads(body)) == list(SPY_JSON)


def _models() -> list[type[BaseModel]]:
    return [
        item
        for name in models.__all__
        if isinstance(item := getattr(models, name), type)
        and issubclass(item, BaseModel)
    ]


@pytest.mark.parametrize("model", _models(), ids=lambda model: model.__name__)
def test_every_field_is_required_and_says_what_null_means(
    model: type[BaseModel],
) -> None:
    for name, field in model.model_fields.items():
        assert field.is_required(), f"{model.__name__}.{name} has a default"
        assert field.description, f"{model.__name__}.{name} has no description"
        assert "null" in field.description.lower(), f"{model.__name__}.{name}"


@pytest.mark.parametrize("key", list(SPY_JSON))
def test_leaving_out_a_key_is_refused(key: str) -> None:
    without = {name: value for name, value in SPY_JSON.items() if name != key}
    InstrumentResponse.model_validate(SPY_JSON)
    with pytest.raises(ValidationError, match=key):
        InstrumentResponse.model_validate(without)


def test_markets_are_declared_in_the_order_a_refusal_lists_them() -> None:
    assert [str(market) for market in MarketId] == [
        "us_equity",
        "index",
        "cme_futures",
        "kalshi",
    ]
