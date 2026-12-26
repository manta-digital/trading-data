"""Seed what the instrument metadata route reads (slice 194).

One shared data set per database: equities, an index and Kalshi markets in the
primary, futures definitions and ledgers in the tick database. Synchronous
psycopg, and only ever into a database the caller's fixture created. The
continuous aggregates are the fixture's to refresh.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any

import pandas as pd
import psycopg
from kalshi_support.samples import MARKET_SAMPLE
from psycopg import sql
from psycopg.types.json import Jsonb
from quote_support.seed import seed_bars, seed_instrument
from tick_support.api import definition_unit
from tick_support.roll_bars import seed_bar_sessions
from tick_support.roll_seed import ESZ4, seed_september_roll
from tick_support.rows import insert_definition

from manta_trading.constants import AssetClass
from manta_trading.data.historical_minute.provider import MinuteProviderName
from manta_trading.data.kalshi.constants import (
    COLLECTED_CANDLE_PERIOD,
    MarketStatus,
    Surface,
)
from manta_trading.data.tick.constants import (
    OUTRIGHT_CLASS,
    SPREAD_CLASS,
    TICK_PRICE_SCALE,
)
from manta_trading.data.tick.ingest_records import utc_ns
from manta_trading.market.timescale_minute_db import TimescaleMinuteDataDB

# -- equities and the index ----------------------------------------------------

LISTED = "X194LISTED"
"""Daily bars and a stored first listing date."""
INTRADAY = "X194INTRA"
"""Daily bars, and minute bars that start later."""
EMPTY = "X194EMPTY"
"""No bars at all."""
DELISTED_DATED = "GC"
"""Delisted with a date; the symbol is also a futures product."""
DELISTED_UNDATED = "X194GONE"
COLLIDING = "ES"
"""Active, with daily bars; the symbol is also a futures product."""
CONTRACT_SHAPED = "ESA1"
"""An equity whose symbol has the form of a futures contract."""
NO_CALENDAR = "X194NOCAL"
TWICE = "X194TWICE"
"""Two equity rows with one symbol."""
INDEX = "^TNX"

LISTING_DATE = date(2024, 8, 1)
DELISTED_DATE = date(2024, 9, 11)
DAILY_START = date(2024, 9, 3)
DAILY_DAYS = [date(2024, 9, 3), date(2024, 9, 4), date(2024, 9, 5)]
MINUTE_START = datetime(2024, 9, 5, 14, 0, tzinfo=UTC)
MINUTE_BARS = 30


def set_columns(conn: psycopg.Connection[Any], symbol: str, **columns: Any) -> None:
    """Set ``instruments`` columns that ``seed_instrument`` does not take."""
    assignments = sql.SQL(", ").join(
        sql.SQL("{} = {}").format(sql.Identifier(name), sql.Placeholder())
        for name in columns
    )
    conn.execute(
        sql.SQL("UPDATE instruments SET {} WHERE symbol = %s").format(assignments),
        (*columns.values(), symbol),
    )


def seed_daily(conn: psycopg.Connection[Any], symbol: str) -> None:
    seed_bars(conn, symbol, [(day, Decimal("10"), 100) for day in DAILY_DAYS])


def seed_minutes(url: str, symbol: str) -> None:
    """``MINUTE_BARS`` one-minute bars from ``MINUTE_START``."""
    times = pd.date_range(MINUTE_START, periods=MINUTE_BARS, freq="1min")
    frame = pd.DataFrame(
        {"open": 10.0, "high": 10.0, "low": 10.0, "close": 10.0, "volume": 100},
        index=pd.DatetimeIndex(times, name="time"),
    )
    writer = TimescaleMinuteDataDB(url)
    try:
        assert writer.write_minute_data_bulk(
            symbol, frame, provider=MinuteProviderName.EODHD
        )
    finally:
        writer.close()


def seed_equities(url: str) -> None:
    with psycopg.connect(url, autocommit=True) as conn:
        for symbol in (
            LISTED,
            INTRADAY,
            EMPTY,
            DELISTED_DATED,
            DELISTED_UNDATED,
            COLLIDING,
            CONTRACT_SHAPED,
            NO_CALENDAR,
        ):
            seed_instrument(conn, symbol)
        for venue in ("A", "B"):
            seed_instrument(conn, TWICE, canonical_id=f"{TWICE}.{venue}")
        seed_instrument(conn, INDEX, asset_class=AssetClass.INDEX)
        for symbol in (LISTED, INTRADAY, COLLIDING, CONTRACT_SHAPED, INDEX):
            seed_daily(conn, symbol)
        set_columns(
            conn,
            LISTED,
            first_listing_date=LISTING_DATE,
            tick_size=Decimal("0.01"),
            lot_size=Decimal(100),
            currency="USD",
        )
        set_columns(
            conn, DELISTED_DATED, delisted_at_eodhd=True, delisted_date=DELISTED_DATE
        )
        set_columns(conn, DELISTED_UNDATED, delisted_at_eodhd=True)
        set_columns(conn, NO_CALENDAR, trading_calendar_id=None)
    seed_minutes(url, INTRADAY)


# -- Kalshi --------------------------------------------------------------------

CATEGORY = "Economics"
OWN_CATEGORY = "X194 Category"
"""The category of ``KALSHI_OTHER_CATEGORY`` alone, for the exclusion test."""
KALSHI_ACTIVE = "KXA194-26SEP-ACTIVE"
"""Active, with candle state."""
KALSHI_DETERMINED = "KXA194-26SEP-DETERMINED"
"""Determined, not settled, and with no candle state."""
KALSHI_SETTLED = "KXA194-26SEP-SETTLED"
KALSHI_TWO_STEPS = "KXA194-26SEP-STEPS"
KALSHI_OTHER_CATEGORY = "KXB194-26SEP-OTHER"

OPEN_TIME = datetime(2026, 9, 1, 12, tzinfo=UTC)
CLOSE_TIME = datetime(2026, 9, 20, 12, tzinfo=UTC)
SETTLED_AT = datetime(2026, 9, 21, 15, 30, 1, 929017, tzinfo=UTC)
CANDLES_FROM = datetime(2026, 9, 2, 3, 59, tzinfo=UTC)
CANDLES_THROUGH = datetime(2026, 9, 10, tzinfo=UTC)
TAPE_FROM = datetime(2026, 1, 1, tzinfo=UTC)
TAPE_THROUGH = datetime(2026, 9, 22, tzinfo=UTC)

ONE_STEP: Sequence[Mapping[str, str]] = MARKET_SAMPLE["price_ranges"]
TWO_STEPS: Sequence[Mapping[str, str]] = [
    {"start": "0.0000", "end": "0.1000", "step": "0.0010"},
    {"start": "0.1000", "end": "1.0000", "step": "0.0100"},
]


@dataclass(frozen=True)
class KalshiSeed:
    """One market to seed; its series and event are named by its ticker."""

    ticker: str
    status: MarketStatus
    category: str = CATEGORY
    price_ranges: Sequence[Mapping[str, str]] = tuple(ONE_STEP)
    open_time: datetime | None = OPEN_TIME
    settled: tuple[datetime, Decimal] | None = None
    candles: bool = False


KALSHI_SEEDS = (
    KalshiSeed(KALSHI_ACTIVE, MarketStatus.ACTIVE, candles=True),
    KalshiSeed(KALSHI_DETERMINED, MarketStatus.DETERMINED),
    KalshiSeed(
        KALSHI_SETTLED,
        MarketStatus.FINALIZED,
        settled=(SETTLED_AT, Decimal("0.0000")),
        candles=True,
    ),
    KalshiSeed(KALSHI_TWO_STEPS, MarketStatus.ACTIVE, price_ranges=TWO_STEPS),
    KalshiSeed(KALSHI_OTHER_CATEGORY, MarketStatus.ACTIVE, category=OWN_CATEGORY),
)


def seed_market(conn: psycopg.Connection[Any], seed: KalshiSeed) -> None:
    series, _, _ = seed.ticker.partition("-")
    event, _, _ = seed.ticker.rpartition("-")
    settled_at, value = seed.settled or (None, None)
    conn.execute(
        "INSERT INTO kalshi.series (ticker, category, raw) VALUES (%s, %s, %s)"
        " ON CONFLICT DO NOTHING",
        (series, seed.category, Jsonb({})),
    )
    conn.execute(
        "INSERT INTO kalshi.events (event_ticker, series_ticker, raw)"
        " VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
        (event, series, Jsonb({})),
    )
    conn.execute(
        "INSERT INTO kalshi.markets (ticker, event_ticker, status, open_time,"
        " close_time, settlement_ts, settlement_value_dollars, raw)"
        " VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        (
            seed.ticker,
            event,
            seed.status,
            seed.open_time,
            CLOSE_TIME,
            settled_at,
            value,
            Jsonb({"price_ranges": list(seed.price_ranges)}),
        ),
    )
    if seed.candles:
        conn.execute(
            "INSERT INTO kalshi.market_candle_state"
            " (market_ticker, period, watermark_ts, coverage_from_ts)"
            " VALUES (%s, %s, %s, %s)",
            (
                seed.ticker,
                int(COLLECTED_CANDLE_PERIOD),
                CANDLES_THROUGH,
                CANDLES_FROM,
            ),
        )


def seed_kalshi(url: str) -> None:
    with psycopg.connect(url, autocommit=True) as conn:
        for seed in KALSHI_SEEDS:
            seed_market(conn, seed)
        conn.execute(
            "INSERT INTO kalshi.sync_state (surface, watermark_ts, coverage_from_ts)"
            " VALUES (%s, %s, %s)",
            (Surface.TRADES.value, TAPE_THROUGH, TAPE_FROM),
        )


# -- futures -------------------------------------------------------------------

SPREAD = "ESU4-ESZ4"
FIRST_TICK_SESSION = date(2024, 9, 3)
FIRST_BAR_SESSION = date(2024, 8, 30)
"""ESZ4's provider bars start one session before its ticks."""
GC_CONTRACT = "GCZ4"
"""Defined, with nothing held."""
REPEATED = "ESM5"
"""One symbol on two instruments, a decade apart."""
REPEATED_EXPIRATIONS = (
    datetime(2015, 6, 19, 13, 30, tzinfo=UTC),
    datetime(2025, 6, 20, 13, 30, tzinfo=UTC),
)


@dataclass(frozen=True)
class Terms:
    """A definition's terms as production stores them."""

    increment: Decimal
    unit: str
    quantity: Decimal | None

    def columns(self) -> dict[str, Any]:
        return {
            "min_price_increment": int(self.increment * TICK_PRICE_SCALE),
            "unit_of_measure": self.unit,
            "unit_of_measure_qty": None
            if self.quantity is None
            else int(self.quantity * TICK_PRICE_SCALE),
            "currency": "USD",
        }


ES_TERMS = Terms(Decimal("0.25"), "IPNT", Decimal(50))
SPREAD_TERMS = Terms(Decimal("0.05"), "CTRCT", None)
GC_TERMS = Terms(Decimal("0.1"), "TRYOZ", Decimal(100))


def seed_futures(url: str) -> None:
    """The September roll with its terms, one earlier provider-bar session, an
    unheld GC contract and a repeated symbol."""
    seed_september_roll(url)
    seed_bar_sessions(url, {(FIRST_BAR_SESSION, ESZ4.instrument_id): 10})
    with psycopg.connect(url, autocommit=True) as conn:
        for klass, terms in ((OUTRIGHT_CLASS, ES_TERMS), (SPREAD_CLASS, SPREAD_TERMS)):
            columns = terms.columns()
            conn.execute(
                "UPDATE tick_definition SET min_price_increment = %s,"
                " unit_of_measure = %s, unit_of_measure_qty = %s, currency = %s"
                " WHERE instrument_class = %s",
                (*columns.values(), klass),
            )
    unit = definition_unit(url)
    with psycopg.connect(url, autocommit=True) as conn:
        insert_definition(
            conn,
            unit,
            instrument_id=6001,
            raw_symbol=GC_CONTRACT,
            asset="GC",
            instrument_class=OUTRIGHT_CLASS,
            **GC_TERMS.columns(),
        )
        for instrument_id, expiration in zip(
            (6002, 6003), REPEATED_EXPIRATIONS, strict=True
        ):
            insert_definition(
                conn,
                unit,
                instrument_id=instrument_id,
                raw_symbol=REPEATED,
                activation_ns=utc_ns(expiration - timedelta(days=365)),
                expiration_ns=utc_ns(expiration),
                instrument_class=OUTRIGHT_CLASS,
                **ES_TERMS.columns(),
            )
