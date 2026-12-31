"""The builders of instrument metadata: every rule, without a database."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import fields, replace
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from manta_trading.api_server.instrument_build import (
    CalendarFacts,
    FuturesHeld,
    KalshiFacts,
    contract_instrument,
    equity_instrument,
    kalshi_instrument,
    product_instrument,
)
from manta_trading.api_server.models.instruments import InstrumentResponse
from manta_trading.constants import AssetClass, CycleGranularity
from manta_trading.data.kalshi.serve_catalog import MarketRow
from manta_trading.data.kalshi.serve_timeseries import MarketContext, TapeFacts
from manta_trading.data.tick.catalog_reads import CatalogContract
from manta_trading.data.tick.constants import (
    OUTRIGHT_CLASS,
    SPREAD_CLASS,
    TICK_PRICE_SCALE,
)
from manta_trading.data.tick.ingest_records import utc_ns
from manta_trading.market.instrument_facts import InstrumentFacts

DENVER = ZoneInfo("America/Denver")
"""The database sessions' zone: instants arrive in it, never in UTC."""


def _json(response: InstrumentResponse) -> dict[str, Any]:
    return response.model_dump(mode="json")


# -- equities and indexes ------------------------------------------------------

NYSE = CalendarFacts(
    calendar_id="NYSE",
    zone=ZoneInfo("America/New_York"),
    has_extended_hours=True,
    first_session=date(2020, 1, 2),
    last_session=date(2028, 12, 29),
    holidays_seeded_through=date(2028, 12, 31),
)
STOCK = InstrumentFacts(
    symbol="SPY",
    asset_class=AssetClass.EQUITY,
    currency="USD",
    tick_size=None,
    lot_size=None,
    calendar_id="NYSE",
    first_listing_date=None,
    delisted=False,
    delisted_date=None,
)
DAILY_ONLY = {CycleGranularity.DAILY: (date(1993, 1, 29), date(2026, 12, 24))}
INTRADAY = ["1m", "5m", "15m", "1h", "4h"]


def _equity(
    facts: InstrumentFacts = STOCK,
    calendar: CalendarFacts = NYSE,
    ranges: Mapping[CycleGranularity, tuple[date, date]] = DAILY_ONLY,
) -> dict[str, Any]:
    return _json(equity_instrument(facts, calendar, ranges))


def test_an_equity_states_its_market_and_calendar() -> None:
    body = _equity()
    assert body["instrument_id"] == "SPY"
    assert body["market"] == {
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
    }
    assert body["continuous"] is False


def test_an_index_differs_from_an_equity_in_its_market_id_and_multiplier() -> None:
    index = _equity(replace(STOCK, asset_class=AssetClass.INDEX))
    assert index["market"].pop("market_id") == "index"
    equity = _equity()
    equity["market"].pop("market_id")
    assert index["terms"].pop("multiplier") is None
    assert equity["terms"].pop("multiplier") == "1"
    assert index == equity


@pytest.mark.parametrize(
    ("bound", "through"),
    [(date(2027, 12, 31), "2027-12-31"), (date(2030, 12, 31), "2028-12-29")],
    ids=["holidays-end-first", "sessions-end-first"],
)
def test_the_calendar_is_held_through_the_earlier_bound(
    bound: date, through: str
) -> None:
    body = _equity(calendar=replace(NYSE, holidays_seeded_through=bound))
    assert body["market"]["calendar"]["held_through"] == through


@pytest.mark.parametrize(
    ("listed", "time"), [(date(2024, 8, 1), "2024-08-01T00:00:00Z"), (None, None)]
)
def test_the_listing_is_always_an_event(listed: date | None, time: str | None) -> None:
    body = _equity(replace(STOCK, first_listing_date=listed))
    assert body["lifecycle"]["events"] == [{"kind": "listing", "time": time}]


@pytest.mark.parametrize(
    ("last", "time"),
    [
        (date(2024, 9, 11), "2024-09-12T04:00:00Z"),
        (date(2024, 12, 11), "2024-12-12T05:00:00Z"),
        (None, None),
    ],
    ids=["summer", "winter", "no-date"],
)
def test_a_delisting_is_the_start_of_the_next_local_day(
    last: date | None, time: str | None
) -> None:
    body = _equity(replace(STOCK, delisted=True, delisted_date=last))
    assert body["lifecycle"]["end_of_life"] == {
        "kind": "delisting",
        "time": time,
        "price": None,
    }


def test_an_active_equity_has_no_end() -> None:
    assert _equity()["lifecycle"]["end_of_life"] is None


def test_an_equity_with_no_bars_has_every_token_null() -> None:
    assert _equity(ranges={})["served_from"] == dict.fromkeys([*INTRADAY, "1d"])


def test_minute_tokens_share_the_minute_start_and_daily_keeps_its_own() -> None:
    minute = {CycleGranularity.MINUTE: (date(2020, 1, 2), date(2026, 12, 4))}
    assert _equity(ranges=DAILY_ONLY | minute)["served_from"] == {
        **dict.fromkeys(INTRADAY, "2020-01-02T00:00:00Z"),
        "1d": "1993-01-29T00:00:00Z",
    }


def test_equity_terms_are_plain_decimal_text() -> None:
    terms = _equity(
        replace(STOCK, tick_size=Decimal("0.01000000"), lot_size=Decimal("0E-8"))
    )["terms"]
    assert terms == {
        "tick_size": "0.01000000",
        "lot_size": "0.00000000",
        "multiplier": "1",
        "currency": "USD",
    }


# -- futures -------------------------------------------------------------------

CME = replace(NYSE, calendar_id="CME_EQUITY", zone=ZoneInfo("America/Chicago"))
ACTIVATION = datetime(2021, 6, 4, 21, 30, tzinfo=UTC)
EXPIRATION = datetime(2024, 12, 20, 14, 30, tzinfo=UTC)
TICKS_OPEN = datetime(2024, 9, 2, 22, tzinfo=UTC)
BARS_OPEN = datetime(2024, 8, 29, 22, tzinfo=UTC)
NOTHING_HELD = FuturesHeld(ticks=None, provider_bars=None)


def _scaled(value: str) -> int:
    return int(Decimal(value) * TICK_PRICE_SCALE)


ES = CatalogContract(
    instrument_id=1,
    raw_symbol="ESZ4",
    instrument_class=OUTRIGHT_CLASS,
    activation_ns=utc_ns(ACTIVATION),
    expiration_ns=utc_ns(EXPIRATION),
    exchange="XCME",
    currency="USD",
    min_price_increment=_scaled("0.25"),
    contract_multiplier=None,
    unit_of_measure="IPNT",
    unit_of_measure_qty=_scaled("50"),
    held=None,
)
GC = replace(
    ES,
    raw_symbol="GCZ4",
    min_price_increment=_scaled("0.1"),
    unit_of_measure="TRYOZ",
    unit_of_measure_qty=_scaled("100"),
)
SPREAD = replace(
    ES,
    raw_symbol="ESU4-ESZ4",
    instrument_class=SPREAD_CLASS,
    min_price_increment=_scaled("0.05"),
    unit_of_measure="CTRCT",
    unit_of_measure_qty=None,
)


def _contract(
    contract: CatalogContract = ES, held: FuturesHeld = NOTHING_HELD
) -> dict[str, Any]:
    symbol = contract.raw_symbol
    assert symbol is not None
    return _json(contract_instrument(symbol, contract, CME, held))


def _product(
    *contracts: CatalogContract, held: FuturesHeld = NOTHING_HELD
) -> dict[str, Any]:
    return _json(product_instrument("ES", contracts, CME, held))


def _terms(tick: str | None, multiplier: str | None, currency: str | None = "USD"):
    return {
        "tick_size": tick,
        "lot_size": None,
        "multiplier": multiplier,
        "currency": currency,
    }


@pytest.mark.parametrize(
    ("contract", "tick", "multiplier"),
    [
        (ES, "0.25", "50"),
        (GC, "0.1", "100"),
        (SPREAD, "0.05", None),
        (replace(ES, unit_of_measure="BU"), "0.25", None),
    ],
    ids=["index-points", "troy-ounces", "spread", "other-unit"],
)
def test_a_contract_s_terms(
    contract: CatalogContract, tick: str, multiplier: str | None
) -> None:
    assert _contract(contract)["terms"] == _terms(tick, multiplier)


@pytest.mark.parametrize(
    "expiration", [EXPIRATION, datetime(2031, 12, 19, 14, 30, tzinfo=UTC)]
)
def test_a_contract_always_settles_at_its_expiration(expiration: datetime) -> None:
    expiry = f"{expiration:%Y-%m-%dT%H:%M:%SZ}"
    body = _contract(replace(ES, expiration_ns=utc_ns(expiration)))
    assert body["lifecycle"] == {
        "end_of_life": {"kind": "settlement", "time": expiry, "price": None},
        "events": [
            {"kind": "activation", "time": "2021-06-04T21:30:00Z"},
            {"kind": "expiry", "time": expiry},
        ],
    }
    assert body["continuous"] is False
    assert body["market"]["continuity"] == "rolling"


def test_a_contract_never_held_keeps_its_terms_and_lifecycle() -> None:
    body = _contract()
    assert body["served_from"] == dict.fromkeys([*INTRADAY, "1d", "ticks"])
    assert body["terms"]["tick_size"] == "0.25"
    assert body["lifecycle"]["end_of_life"] is not None


@pytest.mark.parametrize(
    ("held", "bars", "ticks"),
    [
        (
            FuturesHeld(TICKS_OPEN, BARS_OPEN),
            "2024-08-29T22:00:00Z",
            "2024-09-02T22:00:00Z",
        ),
        (
            FuturesHeld(BARS_OPEN, TICKS_OPEN),
            "2024-08-29T22:00:00Z",
            "2024-08-29T22:00:00Z",
        ),
        (FuturesHeld(None, BARS_OPEN), "2024-08-29T22:00:00Z", None),
    ],
    ids=["bars-first", "ticks-first", "bars-only"],
)
def test_futures_bars_start_at_the_earlier_ledger(
    held: FuturesHeld, bars: str, ticks: str | None
) -> None:
    expected = {**dict.fromkeys([*INTRADAY, "1d"], bars), "ticks": ticks}
    assert _contract(held=held)["served_from"] == expected
    assert _product(ES, held=held)["served_from"] == expected


def test_a_product_is_continuous_and_has_no_end() -> None:
    body = _product(ES)
    assert body["continuous"] is True
    assert body["lifecycle"] == {"end_of_life": None, "events": []}


def test_a_product_has_the_terms_its_outrights_share() -> None:
    assert _product(ES, ES, SPREAD)["terms"] == _terms("0.25", "50")


@pytest.mark.parametrize(
    ("odd", "expected"),
    [
        (
            replace(ES, min_price_increment=_scaled("0.5")),
            _terms(None, "50"),
        ),
        (replace(ES, unit_of_measure="BU"), _terms("0.25", None)),
        (replace(ES, currency=None), _terms("0.25", "50", None)),
    ],
    ids=["tick-size", "multiplier", "currency"],
)
def test_a_term_the_outrights_disagree_on_is_null(
    odd: CatalogContract, expected: dict[str, Any]
) -> None:
    assert _product(ES, odd)["terms"] == expected


def test_a_product_with_no_outrights_has_no_terms() -> None:
    assert _product(SPREAD)["terms"] == _terms(None, None, None)


# -- Kalshi --------------------------------------------------------------------

OPENED = datetime(2026, 9, 1, 6, tzinfo=DENVER)
CLOSES = datetime(2026, 9, 20, 6, tzinfo=DENVER)
MARKET = MarketRow(
    **dict.fromkeys((field.name for field in fields(MarketRow)), None)  # type: ignore[arg-type]
    | {
        "ticker": "KXA-1-T",
        "event_ticker": "KXA-1",
        "status": "active",
        "open_time": OPENED,
        "close_time": CLOSES,
    }
)
CONTEXT = MarketContext(
    ticker="KXA-1-T",
    series_category="Economics",
    candle_collected=True,
    candle_coverage_from=datetime(2026, 9, 1, 21, 59, tzinfo=DENVER),
    candle_complete_through=CLOSES,
)
KALSHI = KalshiFacts(
    price_steps=["0.0100"],
    context=CONTEXT,
    tape=TapeFacts(
        coverage_from=datetime(2025, 12, 31, 17, tzinfo=DENVER),
        tape_complete_through=CLOSES,
    ),
    tape_excluded=False,
)


def _kalshi(market: MarketRow = MARKET, facts: KalshiFacts = KALSHI) -> dict[str, Any]:
    return _json(kalshi_instrument(market, facts))


def test_a_kalshi_market_is_always_open_in_utc() -> None:
    assert _kalshi()["market"] == {
        "market_id": "kalshi",
        "timezone": "UTC",
        "calendar": None,
        "bar_stamping": "period_end",
        "adjustment_bases": ["raw"],
        "continuity": "expiring",
    }


@pytest.mark.parametrize(
    ("steps", "tick"),
    [(["0.0100"], "0.0100"), (["0.0010", "0.0100"], None), ([], None)],
    ids=["one", "several", "none"],
)
def test_the_tick_size_is_the_only_price_step(
    steps: list[str], tick: str | None
) -> None:
    assert _kalshi(facts=replace(KALSHI, price_steps=steps))["terms"] == _terms(
        tick, "1"
    )


def test_a_determined_market_has_no_end_until_it_settles() -> None:
    determined = replace(MARKET, status="determined", result="yes")
    assert _kalshi(determined)["lifecycle"]["end_of_life"] is None


def test_a_settled_market_ends_with_its_value() -> None:
    settled = replace(
        MARKET,
        settlement_ts=datetime(2026, 9, 21, 9, 30, 1, 929017, tzinfo=DENVER),
        settlement_value_dollars=Decimal("0.0000"),
    )
    assert _kalshi(settled)["lifecycle"]["end_of_life"] == {
        "kind": "result",
        "time": "2026-09-21T15:30:01.929017Z",
        "price": "0.0000",
    }


@pytest.mark.parametrize(
    ("opened", "time"), [(OPENED, "2026-09-01T12:00:00Z"), (None, None)]
)
def test_the_trading_events_are_utc(opened: datetime | None, time: str | None) -> None:
    assert _kalshi(replace(MARKET, open_time=opened))["lifecycle"]["events"] == [
        {"kind": "trading_open", "time": time},
        {"kind": "trading_close", "time": "2026-09-20T12:00:00Z"},
    ]


CANDLES = dict.fromkeys(["1m", "1h", "1d"], "2026-09-02T03:59:00Z")
TICKS = {"ticks": "2026-01-01T00:00:00Z"}


@pytest.mark.parametrize(
    ("facts", "expected"),
    [
        (KALSHI, CANDLES | TICKS),
        (
            replace(
                KALSHI,
                context=replace(
                    CONTEXT, candle_collected=False, candle_coverage_from=None
                ),
            ),
            dict.fromkeys(CANDLES) | TICKS,
        ),
        (replace(KALSHI, tape_excluded=True), CANDLES | {"ticks": None}),
        (replace(KALSHI, tape=None), CANDLES | {"ticks": None}),
    ],
    ids=["both", "not-collected", "category-excluded", "tape-never-ran"],
)
def test_what_kalshi_serves_from(
    facts: KalshiFacts, expected: dict[str, str | None]
) -> None:
    assert _kalshi(facts=facts)["served_from"] == expected
