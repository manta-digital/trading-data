"""The nightly price check and dividend refresh on a migrated database (#109)."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from datetime import UTC, date, datetime, timedelta
from typing import Any

import httpx
import numpy as np
import pandas as pd
import psycopg
import pytest
from alpaca_minutes_support import add_daily_bar, add_instrument, emptied_database
from test_split_refresh import unhurried_bucket

from manta_trading.data.acquisition.daemon.runner import QUOTA_BUCKET_VAR
from manta_trading.data.adjustment import price_check
from manta_trading.data.adjustment.dividend_refresh import refresh_dividends
from manta_trading.data.adjustment.price_check import check_daily_prices
from manta_trading.data.adjustment.refresh_queue import DAILY_PRICES, read_due_symbols
from manta_trading.data.adjustment.traded_bars import TradedBarsError

TODAY = date(2026, 12, 29)
DAYS = 30


@pytest.fixture
def conn(provisioned_roles: tuple[str, str]) -> Iterator[psycopg.Connection[Any]]:
    for one in emptied_database(provisioned_roles[0]):
        one.execute("DELETE FROM splits")
        one.execute("DELETE FROM dividends")
        yield one
        one.execute("DELETE FROM dividends")


def traded_bars(seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    close = (100 * np.exp(np.cumsum(rng.normal(0, 0.01, DAYS)))).round(4)
    open_ = (close * np.exp(rng.normal(0, 0.005, DAYS))).round(4)
    days = pd.Index(
        [TODAY - timedelta(days=DAYS - i) for i in range(DAYS)], dtype=object
    )
    return pd.DataFrame(
        {
            "open": open_,
            "high": (np.maximum(open_, close) * 1.006).round(4),
            "low": (np.minimum(open_, close) * 0.994).round(4),
            "close": close,
            "volume": [600_000.0] * DAYS,
        },
        index=days,
    )


class Alpaca:
    def __init__(self, bars: dict[str, pd.DataFrame], broken: str = "") -> None:
        self.bars = bars
        self.broken = broken

    async def fetch(
        self, symbols: Iterable[str], first: date, last: date
    ) -> dict[str, pd.DataFrame]:
        if self.broken in symbols:
            raise TradedBarsError("Alpaca answered 500")
        return {one: self.bars[one] for one in symbols if one in self.bars}


def store(conn: psycopg.Connection[Any], symbol: str, bars: pd.DataFrame) -> None:
    add_instrument(conn, symbol)
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume)"
            " VALUES (%s, %s, %s, %s, %s, %s, %s)",
            [
                (datetime(d.year, d.month, d.day, tzinfo=UTC), symbol, *row)
                for d, row in zip(bars.index, bars.to_numpy().tolist(), strict=True)
            ],
        )


def closes(conn: psycopg.Connection[Any], symbol: str) -> list[float]:
    rows = conn.execute(
        "SELECT close::float8 FROM daily_ohlcv WHERE symbol = %s ORDER BY time",
        (symbol,),
    ).fetchall()
    return [row[0] for row in rows]


def test_wrong_bars_are_corrected_and_the_turn_is_recorded(
    conn: psycopg.Connection[Any],
) -> None:
    right, wrong = traded_bars(1), traded_bars(2)
    store(conn, "AAA", right)
    store(conn, "IP", wrong.assign(**{c: wrong[c] * 1.118 for c in wrong.columns[:4]}))
    client = Alpaca({"AAA": right, "IP": wrong})
    report = check_daily_prices(conn, client, today=TODAY)
    assert report.corrected == {"IP": DAYS}
    assert closes(conn, "IP") == wrong["close"].tolist()
    assert closes(conn, "AAA") == right["close"].tolist()
    assert check_daily_prices(conn, client, today=TODAY).corrected == {}


def test_a_symbol_that_is_not_due_is_still_checked_for_the_last_days(
    conn: psycopg.Connection[Any],
) -> None:
    bars = traded_bars(3)
    store(conn, "AAA", bars)
    client = Alpaca({"AAA": bars})
    check_daily_prices(conn, client, today=TODAY)
    conn.execute(
        "UPDATE daily_ohlcv SET close = close * 1.118, high = high * 1.118,"
        " low = low * 1.118, open = open * 1.118"
    )
    assert check_daily_prices(conn, client, today=TODAY, limit=0).corrected == {
        "AAA": DAYS
    }


def test_symbols_alpaca_did_not_answer_for_stay_due(
    conn: psycopg.Connection[Any],
) -> None:
    store(conn, "AAA", traded_bars(4))
    report = check_daily_prices(conn, Alpaca({}, broken="AAA"), today=TODAY, limit=1)
    assert report.failed == 1
    assert report.symbols == 0
    check_daily_prices(conn, Alpaca({}), today=TODAY, limit=1)
    add_instrument(conn, "NEW")
    assert read_due_symbols(conn, DAILY_PRICES, 1) == ["NEW"]


def test_a_symbol_that_cannot_be_written_does_not_stop_the_others(
    conn: psycopg.Connection[Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    client = Alpaca({})
    for seed, symbol in ((5, "BAD"), (6, "GOOD")):
        bars = traded_bars(seed)
        client.bars[symbol] = bars
        raised = bars.assign(**{c: bars[c] * 1.118 for c in bars.columns[:4]})
        store(conn, symbol, raised)
    write = price_check._write_bars

    def refuse_bad(c: psycopg.Connection[Any], symbol: str, bars: Any) -> None:
        if symbol == "BAD":
            raise psycopg.errors.LockNotAvailable("busy")
        write(c, symbol, bars)

    monkeypatch.setattr(price_check, "_write_bars", refuse_bad)
    report = check_daily_prices(conn, client, today=TODAY)
    assert (list(report.corrected), report.failed) == (["GOOD"], 1)
    assert read_due_symbols(conn, DAILY_PRICES, 1) == ["BAD"]


def refresh(conn: psycopg.Connection[Any], listed: list[tuple[str, float]]) -> Any:
    def answer(_: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, json=[{"date": d, "unadjustedValue": a} for d, a in listed]
        )

    token = QUOTA_BUCKET_VAR.set(unhurried_bucket())
    try:
        with httpx.Client(transport=httpx.MockTransport(answer)) as client:
            return refresh_dividends(conn, client, api_key="k", today=TODAY)
    finally:
        QUOTA_BUCKET_VAR.reset(token)


def dividends(conn: psycopg.Connection[Any]) -> list[tuple[str, float]]:
    rows = conn.execute("SELECT ex_date, amount FROM dividends ORDER BY 1").fetchall()
    return [(str(day), float(amount)) for day, amount in rows]


@pytest.fixture
def spy(conn: psycopg.Connection[Any]) -> psycopg.Connection[Any]:
    """Prices of 100 from 2026-12-07 to 12-21; 10 on 12-22 and after."""
    add_instrument(conn, "SPY")
    for day in range(7, 29):
        price = "100" if day < 22 else "10"
        add_daily_bar(conn, "SPY", date(2026, 12, day), high=price, low=price)
    return conn


def test_a_history_is_filled_but_not_with_announced_or_impossible_payouts(
    spy: psycopg.Connection[Any],
) -> None:
    listed = [
        ("2026-12-01", 1.0),  # before our first price: no factor to compute
        ("2026-12-09", 1.5),
        ("2026-12-14", 60.0),  # the price did not move
        ("2026-12-22", 90.0),  # it did here
        ("2027-03-20", 1.5),
    ]
    report = refresh(spy, listed)
    assert dividends(spy) == [("2026-12-09", 1.5), ("2026-12-22", 90.0)]
    assert (report.stored, report.refused) == (2, 2)


def test_a_moved_dividend_is_stored_once_and_a_corrected_one_is_kept(
    spy: psycopg.Connection[Any],
) -> None:
    spy.execute(
        "INSERT INTO dividends (symbol, ex_date, amount, source) VALUES"
        " ('SPY', '2026-12-10', 1.5, 'eodhd'), ('SPY', '2026-12-16', 0.46, 'alpaca')"
    )
    refresh(spy, [("2026-12-09", 1.5), ("2026-12-16", 0.33)])
    assert dividends(spy) == [("2026-12-09", 1.5), ("2026-12-16", 0.46)]


def test_a_dividend_is_not_removed_for_a_refused_or_a_weekly_one(
    spy: psycopg.Connection[Any],
) -> None:
    spy.execute(
        "INSERT INTO dividends (symbol, ex_date, amount, source) VALUES"
        " ('SPY', '2026-12-10', 60, 'eodhd'), ('SPY', '2026-12-17', 1.5, 'eodhd'),"
        " ('SPY', '2026-12-28', 0.1, 'alpaca')"
    )
    # 60 is refused on the 11th, 1.5 is a week away, and the last is a correction.
    listed = [("2026-12-11", 60.0), ("2026-12-24", 1.5), ("2026-12-25", 0.1)]
    report = refresh(spy, listed)
    assert dividends(spy) == [
        ("2026-12-10", 60.0),
        ("2026-12-17", 1.5),
        ("2026-12-24", 1.5),
        ("2026-12-28", 0.1),
    ]
    assert (report.stored, report.removed, report.refused) == (1, 0, 1)
