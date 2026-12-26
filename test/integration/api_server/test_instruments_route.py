"""``GET /api/v1/instruments/{instrument_id}`` for every kind of instrument.

Values are compared with the routes that already serve them, so the two cannot
come to disagree.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from instrument_support import seed

from manta_trading.api_server.app import create_app
from manta_trading.api_server.models.instruments import MarketId

API = "/api/v1"
BAR_TOKENS = ["1m", "5m", "15m", "1h", "4h", "1d"]
FUTURES_TOKENS = [*BAR_TOKENS, "ticks"]
KALSHI_TOKENS = ["1m", "1h", "1d", "ticks"]


def _get(client: TestClient, path: str, **params: Any) -> Any:
    """The body of a ``200``."""
    response = client.get(f"{API}{path}", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def _instrument(
    client: TestClient, instrument_id: str, market: MarketId | None = None
) -> dict[str, Any]:
    params = {} if market is None else {"market": market}
    body = _get(client, f"/instruments/{instrument_id}", **params)
    assert isinstance(body, dict)
    return body


def _instant(text: str) -> datetime:
    parsed = datetime.fromisoformat(text)
    assert parsed.tzinfo is not None
    return parsed


def _midnight(day: str) -> datetime:
    return datetime.fromisoformat(day).replace(tzinfo=UTC)


# -- the shape -----------------------------------------------------------------


@pytest.mark.parametrize(
    ("instrument_id", "asked", "market", "tokens", "continuous"),
    [
        (seed.LISTED, None, MarketId.US_EQUITY, BAR_TOKENS, False),
        ("%5ETNX", None, MarketId.INDEX, BAR_TOKENS, False),
        ("ESZ4", None, MarketId.CME_FUTURES, FUTURES_TOKENS, False),
        (seed.SPREAD, None, MarketId.CME_FUTURES, FUTURES_TOKENS, False),
        (seed.GC_CONTRACT, None, MarketId.CME_FUTURES, FUTURES_TOKENS, False),
        (
            "ES",
            MarketId.CME_FUTURES,
            MarketId.CME_FUTURES,
            FUTURES_TOKENS,
            True,
        ),
        (seed.KALSHI_ACTIVE, None, MarketId.KALSHI, KALSHI_TOKENS, False),
        (seed.KALSHI_SETTLED, None, MarketId.KALSHI, KALSHI_TOKENS, False),
    ],
)
def test_every_kind_has_every_key(
    instruments_client: TestClient,
    instrument_id: str,
    asked: MarketId | None,
    market: MarketId,
    tokens: list[str],
    continuous: bool,
) -> None:
    body = _instrument(instruments_client, instrument_id, asked)
    assert set(body) == {
        "instrument_id",
        "market",
        "terms",
        "lifecycle",
        "continuous",
        "fields",
        "served_from",
    }
    assert set(body["market"]) == {
        "market_id",
        "timezone",
        "calendar",
        "bar_stamping",
        "adjustment_bases",
        "continuity",
    }
    assert body["market"]["market_id"] == market
    if market is MarketId.KALSHI:
        assert body["market"]["calendar"] is None
    else:
        assert set(body["market"]["calendar"]) == {
            "calendar_id",
            "has_extended_hours",
            "held_from",
            "held_through",
        }
    assert set(body["terms"]) == {"tick_size", "lot_size", "multiplier", "currency"}
    assert set(body["lifecycle"]) == {"end_of_life", "events"}
    if body["lifecycle"]["end_of_life"] is not None:
        assert set(body["lifecycle"]["end_of_life"]) == {"kind", "time", "price"}
    assert all(set(event) == {"kind", "time"} for event in body["lifecycle"]["events"])
    assert body["fields"]
    assert all(set(f) == {"name", "value_type", "is_price"} for f in body["fields"])
    assert list(body["served_from"]) == tokens
    assert body["continuous"] is continuous


# -- the values the existing routes serve ----------------------------------------


@pytest.mark.parametrize("symbol", [seed.LISTED, seed.INTRADAY, "%5ETNX"])
def test_a_symbol_s_calendar_and_ranges_are_its_symbol_route_s(
    instruments_client: TestClient, symbol: str
) -> None:
    body = _instrument(instruments_client, symbol)
    detail = _get(instruments_client, f"/symbols/{symbol}")
    assert body["market"]["calendar"]["calendar_id"] == detail["calendar"]
    for token, start in body["served_from"].items():
        held = detail["available"].get(token)
        assert (start is None) == (held is None)
        if held is not None:
            assert _instant(start) == _midnight(held["start"])


def test_minute_tokens_start_at_the_minutes_and_the_day_at_the_days(
    instruments_client: TestClient,
) -> None:
    served = _instrument(instruments_client, seed.INTRADAY)["served_from"]
    assert served.pop("1d") == "2024-09-03T00:00:00Z"
    assert set(served.values()) == {"2024-09-05T00:00:00Z"}
    empty = _instrument(instruments_client, seed.EMPTY)["served_from"]
    assert set(empty.values()) == {None}


@pytest.mark.parametrize(
    ("symbol", "product"),
    [("ESZ4", "ES"), (seed.SPREAD, "ES"), (seed.GC_CONTRACT, "GC")],
)
def test_a_contract_is_what_the_futures_catalog_says(
    instruments_client: TestClient, symbol: str, product: str
) -> None:
    body = _instrument(instruments_client, symbol)
    catalog = _get(instruments_client, f"/futures/products/{product}/contracts")
    (row,) = [c for c in catalog["contracts"] if c["raw_symbol"] == symbol]
    assert body["terms"]["tick_size"] == row["min_price_increment"]
    assert body["terms"]["currency"] == row["currency"]
    end = body["lifecycle"]["end_of_life"]
    assert (end["kind"], end["price"]) == ("settlement", None)
    assert _instant(end["time"]) == _instant(row["expiration"])
    ticks = body["served_from"]["ticks"]
    if row["held"] is None:
        assert set(body["served_from"].values()) == {None}
        return
    first = row["held"]["first_session"]
    calendar_id = body["market"]["calendar"]["calendar_id"]
    sessions = _get(
        instruments_client,
        f"/calendars/{calendar_id}/sessions",
        start=first,
        end=first,
    )
    assert _instant(ticks) == _instant(sessions["sessions"][0]["open_time"])


def test_a_contract_s_terms(instruments_client: TestClient) -> None:
    assert _instrument(instruments_client, "ESZ4")["terms"] == {
        "tick_size": "0.25",
        "lot_size": None,
        "multiplier": "50",
        "currency": "USD",
    }
    spread = _instrument(instruments_client, seed.SPREAD)["terms"]
    assert (spread["tick_size"], spread["multiplier"]) == ("0.05", None)


@pytest.mark.parametrize(
    ("instrument_id", "market"), [("ESZ4", None), ("ES", MarketId.CME_FUTURES)]
)
def test_futures_bars_start_with_the_earlier_ledger(
    instruments_client: TestClient, instrument_id: str, market: MarketId | None
) -> None:
    served = _instrument(instruments_client, instrument_id, market)["served_from"]
    # A session opens at 17:00 in Chicago the evening before its date.
    assert served.pop("ticks") == "2024-09-02T22:00:00Z"
    assert set(served.values()) == {"2024-08-29T22:00:00Z"}


def test_a_kalshi_market_is_what_its_routes_say(
    instruments_client: TestClient,
) -> None:
    ticker = seed.KALSHI_SETTLED
    body = _instrument(instruments_client, ticker)
    market = _get(instruments_client, f"/kalshi/markets/{ticker}")
    end = body["lifecycle"]["end_of_life"]
    assert end["kind"] == "result"
    assert _instant(end["time"]) == _instant(market["settlement"]["settlement_ts"])
    assert end["price"] == market["settlement"]["settlement_value_dollars"]
    times = {e["kind"]: _instant(e["time"]) for e in body["lifecycle"]["events"]}
    assert times == {
        "trading_open": _instant(market["lifecycle"]["open_time"]),
        "trading_close": _instant(market["lifecycle"]["close_time"]),
    }
    candles = _get(
        instruments_client,
        f"/kalshi/markets/{ticker}/candlesticks",
        period_minutes=1440,
    )
    trades = _get(instruments_client, f"/kalshi/markets/{ticker}/trades")
    served = {k: _instant(v) for k, v in body["served_from"].items()}
    assert served.pop("ticks") == _instant(trades["coverage_from"])
    assert set(served.values()) == {_instant(candles["coverage_from"])}


def test_an_open_kalshi_market_has_no_end(instruments_client: TestClient) -> None:
    for ticker in (seed.KALSHI_ACTIVE, seed.KALSHI_DETERMINED):
        body = _instrument(instruments_client, ticker)
        assert body["lifecycle"]["end_of_life"] is None
    assert body["served_from"]["1m"] is None  # determined, with no candle state
    assert body["terms"]["tick_size"] == seed.ONE_STEP[0]["step"]
    two_steps = _instrument(instruments_client, seed.KALSHI_TWO_STEPS)
    assert two_steps["terms"]["tick_size"] is None


def test_an_excluded_category_has_no_ticks(
    instruments_db: str, instruments_tick_db: str
) -> None:
    app = create_app(db_url=instruments_db, tick_db_url=instruments_tick_db)
    with TestClient(app) as client:
        # After entry: the lifespan sets it from the settings.
        app.state.kalshi_trades_excluded = frozenset({seed.OWN_CATEGORY})
        excluded = _instrument(client, seed.KALSHI_OTHER_CATEGORY)
        kept = _instrument(client, seed.KALSHI_ACTIVE)
    assert excluded["served_from"]["ticks"] is None
    assert _instant(kept["served_from"]["ticks"]) == seed.TAPE_FROM


@pytest.mark.parametrize("instrument_id", [seed.LISTED, "ESZ4"])
def test_the_held_span_is_the_widest_the_sessions_route_answers(
    instruments_client: TestClient, instrument_id: str
) -> None:
    calendar = _instrument(instruments_client, instrument_id)["market"]["calendar"]
    first = date.fromisoformat(calendar["held_from"])
    last = date.fromisoformat(calendar["held_through"])
    day = timedelta(days=1)
    statuses = [
        instruments_client.get(
            f"{API}/calendars/{calendar['calendar_id']}/sessions",
            params={"start": str(start), "end": str(end)},
        ).status_code
        for start, end in (
            (first, last),
            (first - day, first),
            (last, last + day),
        )
    ]
    assert statuses == [200, 422, 422]


# -- which market ----------------------------------------------------------------


@pytest.mark.parametrize("instrument_id", ["ES", "GC"])
def test_an_id_in_two_markets_needs_one_named(
    instruments_client: TestClient, instrument_id: str
) -> None:
    refused = instruments_client.get(f"{API}/instruments/{instrument_id}")
    assert refused.status_code == 422
    body = refused.json()
    assert body == {
        "error": f"'{instrument_id}' names an instrument in more than one market "
        "(us_equity, cme_futures); pass market",
        "reason": "ambiguous_instrument",
        "markets": ["us_equity", "cme_futures"],
    }
    for market in body["markets"]:
        found = _instrument(instruments_client, instrument_id, MarketId(market))
        assert found["market"]["market_id"] == market
        assert found["instrument_id"] == instrument_id


def test_a_delisted_equity_states_its_end(instruments_client: TestClient) -> None:
    body = _instrument(instruments_client, seed.DELISTED_DATED, MarketId.US_EQUITY)
    assert body["lifecycle"]["end_of_life"] == {
        "kind": "delisting",
        "time": "2024-09-12T04:00:00Z",
        "price": None,
    }
    undated = _instrument(instruments_client, seed.DELISTED_UNDATED)
    assert undated["lifecycle"]["end_of_life"]["time"] is None


@pytest.mark.parametrize(
    ("instrument_id", "market"),
    [
        ("NOPE", None),
        ("ESX9", None),
        (seed.LISTED, MarketId.KALSHI),
        (seed.LISTED, MarketId.INDEX),
        (seed.LISTED, MarketId.CME_FUTURES),
        ("ESZ4", MarketId.US_EQUITY),
        (seed.KALSHI_ACTIVE, MarketId.US_EQUITY),
    ],
)
def test_an_id_the_market_does_not_hold_is_a_404(
    instruments_client: TestClient, instrument_id: str, market: MarketId | None
) -> None:
    params = {} if market is None else {"market": market}
    response = instruments_client.get(
        f"{API}/instruments/{instrument_id}", params=params
    )
    assert response.status_code == 404
    assert response.json() == {"error": f"Instrument '{instrument_id}' not found"}


def test_an_equity_shaped_like_a_contract_is_the_equity(
    instruments_client: TestClient,
) -> None:
    body = _instrument(instruments_client, seed.CONTRACT_SHAPED)
    assert body["market"]["market_id"] == MarketId.US_EQUITY


def test_a_repeated_contract_symbol_names_both_expirations(
    instruments_client: TestClient,
) -> None:
    response = instruments_client.get(f"{API}/instruments/{seed.REPEATED}")
    assert response.status_code == 422
    body = response.json()
    assert set(body) == {"error"}
    for expiration in seed.REPEATED_EXPIRATIONS:
        assert f"{expiration:%Y-%m-%dT%H:%M:%S}" in body["error"]


def test_an_unknown_market_is_a_validation_error(
    instruments_client: TestClient,
) -> None:
    response = instruments_client.get(
        f"{API}/instruments/{seed.LISTED}", params={"market": "nyse"}
    )
    assert response.status_code == 422
    (detail,) = response.json()["detail"]
    assert detail["loc"] == ["query", "market"]


# -- from an id to its bars --------------------------------------------------------


def _bars_request(body: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """The daily bars a client that knows only this response asks for, from the
    first instant served."""
    instrument_id = body["instrument_id"]
    start = _instant(body["served_from"]["1d"])
    by_market: dict[str, tuple[str, dict[str, Any]]] = {
        "us_equity": (
            f"/bars/{instrument_id}",
            {
                "granularity": "1d",
                "start": str(start.date()),
                "end": str(seed.DAILY_DAYS[-1]),
            },
        ),
        "cme_futures": (
            f"/futures/contracts/{instrument_id}/bars",
            {"granularity": "1d", "from": start.isoformat()},
        ),
        "kalshi": (
            f"/kalshi/markets/{instrument_id}/candlesticks",
            {"period_minutes": 1440, "start": start.isoformat()},
        ),
    }
    return by_market[body["market"]["market_id"]]


@pytest.mark.parametrize("instrument_id", [seed.LISTED, "ESZ4", seed.KALSHI_ACTIVE])
def test_the_response_alone_leads_to_the_bars(
    instruments_client: TestClient, instrument_id: str
) -> None:
    body = _instrument(instruments_client, instrument_id)
    path, params = _bars_request(body)
    calendar = body["market"]["calendar"]
    if calendar is not None:
        # The session that holds, or follows, the first instant served.
        start = _instant(body["served_from"]["1d"]).date()
        sessions = _get(
            instruments_client,
            f"/calendars/{calendar['calendar_id']}/sessions",
            start=str(start),
            end=str(start + timedelta(days=1)),
        )
        assert any(day["status"] == "open" for day in sessions["sessions"])
    bars = _get(instruments_client, path, **params)
    if body["market"]["market_id"] == MarketId.US_EQUITY:
        assert bars["count"] == len(seed.DAILY_DAYS)
