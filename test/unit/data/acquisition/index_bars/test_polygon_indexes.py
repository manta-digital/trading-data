"""Indexes and currency rates out of Polygon's answers, and the dollar index."""

from __future__ import annotations

import asyncio
import json
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal

import httpx
import pytest
from polygon_support import FRIDAY, THURSDAY, client_for, closed_at, saved, serve

from manta_trading.api.polygon import (
    DailyBar,
    PolygonClient,
    PolygonError,
    read_market_day,
)
from manta_trading.data.acquisition.index_bars.dollar_index import (
    dollar_bars,
    dollar_index,
)
from manta_trading.data.acquisition.index_bars.polygon_indexes import (
    read_polygon_indexes,
)
from manta_trading.data.acquisition.index_bars.sources import (
    IndexSource,
    index_sources,
)
from manta_trading.providers.types import ProviderType

LATE = closed_at(FRIDAY) + timedelta(days=3)
SOON = closed_at(FRIDAY) + timedelta(hours=3)


def _client(name: str = "indexes") -> PolygonClient:
    answers = {str(day): saved(f"{name}_{day}") for day in (THURSDAY, FRIDAY)}
    return client_for(serve(answers), now=LATE)


def _rates() -> dict[str, DailyBar]:
    rates = asyncio.run(
        _client("currencies").read_currencies(THURSDAY, closed_at(THURSDAY))
    )
    assert rates is not None
    return rates


def test_the_kept_indexes_are_read_under_our_symbols_without_volume() -> None:
    sources = index_sources().of(ProviderType.POLYGON)
    bars = asyncio.run(
        read_polygon_indexes(_client(), sources, THURSDAY, closed_at(THURSDAY))
    )
    assert bars is not None
    assert bars["IXIC.INDX"] == DailyBar(
        open=Decimal("23881.12369218362"),
        high=Decimal("24424.71265850395"),
        low=Decimal("23860.51233440766"),
        close=Decimal("24420.17524818515"),
        volume=Decimal(0),
    )
    assert "NDX.INDX" in bars
    assert len(bars) == 21, "the rest is missing from the answer, which is no error"


def test_the_scale_of_an_index_is_applied() -> None:
    source = IndexSource("X.INDX", ProviderType.POLYGON, "NCI", scale=Decimal("0.1"))
    bars = asyncio.run(
        read_polygon_indexes(_client(), [source], THURSDAY, closed_at(THURSDAY))
    )
    assert bars is not None and bars["X.INDX"].close == Decimal("218.015")


@pytest.mark.parametrize(
    "answer", [httpx.Response(403), httpx.Response(200, text='{"resultsCount":0}')]
)
def test_a_session_is_not_published_yet_only_for_a_day(answer: httpx.Response) -> None:
    def always(_request: httpx.Request) -> httpx.Response:
        return answer

    sources = index_sources().of(ProviderType.POLYGON)
    soon = client_for(always, now=SOON)
    closed = closed_at(FRIDAY)
    assert asyncio.run(read_polygon_indexes(soon, sources, FRIDAY, closed)) is None
    assert asyncio.run(soon.read_currencies(FRIDAY, closed)) is None
    with pytest.raises(PolygonError, match="market/indices/2026-12-18"):
        asyncio.run(client_for(always, now=LATE).read_indexes(FRIDAY, closed))
    with pytest.raises(PolygonError, match="market/fx/2026-12-18"):
        asyncio.run(client_for(always, now=LATE).read_currencies(FRIDAY, closed))


def test_the_dollar_index_follows_the_published_formula() -> None:
    rates = _rates()
    # 50.14348112 * 1.07291^-0.576 * 161.473^0.136 * 1.27903^-0.119
    #   * 1.44385^0.091 * 10.54108^0.042 * 0.8668^0.036
    expected = (
        50.14348112
        * 0.9602748246
        * 1.9966483717
        * 0.9711385476
        * 1.0339904058
        * 1.1039799210
        * 0.9948671261
    )
    bar = dollar_index(rates)
    assert bar is not None
    assert float(bar.close) == pytest.approx(expected, rel=1e-8)
    assert bar.open == bar.high == bar.low == bar.close
    assert bar.volume == 0


def test_a_rate_quoted_the_other_way_round_is_inverted() -> None:
    rates = _rates()
    straight = dollar_index(rates)
    for pair in ("EURUSD", "GBPUSD"):
        del rates[pair]
    inverted = dollar_index(rates)
    assert straight is not None and inverted is not None
    assert float(inverted.close) == pytest.approx(float(straight.close), rel=1e-4)


def test_no_dollar_index_without_one_of_its_six_currencies() -> None:
    rates = _rates()
    del rates["USDSEK"]
    assert dollar_index(rates) is None


def test_a_record_without_a_field_costs_only_its_own_ticker() -> None:
    answer = json.loads(saved(f"indexes_{THURSDAY}"))
    sound = answer["results"][0]
    answer["results"] = [dict(sound, T=f"I:X{place}") for place in range(200)]
    del answer["results"][7]["o"]
    found = read_market_day(json.dumps(answer))
    assert len(found) == 199 and "I:X7" not in found
    for one in answer["results"][:3]:
        one.pop("v", None)
    with pytest.raises(PolygonError, match="4 of 200 records lack a field"):
        read_market_day(json.dumps(answer))


@pytest.mark.parametrize("close", [0, -1])
@pytest.mark.parametrize(("pair", "other_way"), [("EURUSD", "USDEUR"), ("USDJPY", "")])
def test_a_rate_that_is_not_above_zero_costs_only_its_day(
    pair: str, other_way: str, close: int
) -> None:
    good, bad = _rates(), _rates()
    bad.pop(other_way, None)
    bad[pair] = replace(bad[pair], close=Decimal(close))
    assert set(dollar_bars({THURSDAY: bad, FRIDAY: good})) == {FRIDAY}


def test_a_zero_rate_quoted_the_other_way_round_is_missing_too() -> None:
    rates = _rates()
    rates["USDEUR"] = replace(rates.pop("EURUSD"), close=Decimal(0))
    assert dollar_index(rates) is None
