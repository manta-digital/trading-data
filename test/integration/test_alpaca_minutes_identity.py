"""Judging a staged history session on a migrated database (slice 180 D7)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from typing import Any

import psycopg
import pytest
from minute_volume_support import MarketRow, load_market, seed_market

from manta_trading.constants import OffTape
from manta_trading.data.acquisition.alpaca_minutes.identity import (
    is_same_company,
    judge_staged_session,
    read_staged_symbols,
)
from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    LoaderSymbol,
    PulledSymbol,
    StageResult,
    stage_symbols,
)
from manta_trading.data.adjustment.k_factor import Split
from manta_trading.data.historical_minute.trade_bars import TradeBar
from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    read_session_windows,
)

SESSION = date(2026, 12, 4)
TODAY = date(2026, 12, 14)


@pytest.fixture
def conn(migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    with psycopg.connect(migrated_db, autocommit=True) as connection:
        yield connection


@pytest.fixture
def window(conn: psycopg.Connection[Any]) -> SessionWindow:
    (only,) = read_session_windows(conn, SESSION, SESSION)
    return only


def bar(
    when: datetime,
    volume: int,
    *,
    high: str = "1",
    low: str = "1",
    off_tape: OffTape = OffTape(0),  # noqa: B008
) -> TradeBar:
    top, bottom = Decimal(high), Decimal(low)
    return TradeBar(when, bottom, top, bottom, top, volume, off_tape)


def stage(conn: psycopg.Connection[Any], bars: dict[str, list[TradeBar]]) -> None:
    with conn.transaction():
        stage_symbols(
            conn,
            SESSION,
            "alpaca",
            [
                PulledSymbol(LoaderSymbol(i, symbol), StageResult.BARS, its_bars)
                for i, (symbol, its_bars) in enumerate(bars.items())
            ],
        )


def add_daily_bar(
    conn: psycopg.Connection[Any], symbol: str, high: str, low: str
) -> None:
    conn.execute(
        "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume)"
        " VALUES (%s, %s, %s, %s, %s, %s, 1000)",
        (datetime.combine(SESSION, time(0), UTC), symbol, low, high, low, high),
    )


def test_the_range_is_of_unmarked_regular_bars_and_the_volume_of_all(
    conn: psycopg.Connection[Any], window: SessionWindow
) -> None:
    minute = timedelta(minutes=1)
    add_daily_bar(conn, "AAA", "12", "8")
    stage(
        conn,
        {
            "AAA": [
                bar(window.open - minute, 1, high="50"),
                bar(window.open, 2, high="11", low="9"),
                bar(window.open + minute, 4, high="70", off_tape=OffTape.ALL),
                bar(window.close - minute, 8, high="12", low="8"),
                bar(window.close, 16, high="60"),
            ],
            "NODAILY": [bar(window.open, 1)],
            "ONLYMARKED": [bar(window.open, 1, off_tape=OffTape.ALL)],
        },
    )

    first, no_daily, only_marked = read_staged_symbols(conn, window)

    assert (first.symbol, first.volume) == ("AAA", 31)
    assert first.regular == first.daily
    assert is_same_company(first)
    assert no_daily.daily is None
    assert only_marked.regular is None
    assert [one.symbol for one in read_staged_symbols(conn, window, ["AAA"])] == ["AAA"]


def test_a_reused_ticker_fails(
    conn: psycopg.Connection[Any], window: SessionWindow
) -> None:
    """All three are asked for as ``X``; the bars are today's holder's."""
    for symbol, price in (("X", "30"), ("X_old", "4"), ("X_old1", "55")):
        add_daily_bar(conn, symbol, price, price)
    todays = [bar(window.open, 100, high="30", low="30")]
    stage(conn, dict.fromkeys(("X", "X_old", "X_old1"), todays))

    assert [
        staged.symbol
        for staged in read_staged_symbols(conn, window)
        if is_same_company(staged)
    ] == ["X"]


def seed(conn: psycopg.Connection[Any], extra: list[MarketRow]) -> list[MarketRow]:
    rows = [*load_market(SESSION), *extra]
    with conn.transaction():
        seed_market(conn, SESSION, rows)
    return rows


def test_a_real_session_is_replaced_when_its_wrong_symbols_are_corrected(
    conn: psycopg.Connection[Any], window: SessionWindow
) -> None:
    rows = seed(conn, [])
    wrong = [
        row
        for row in rows
        if row.minute_volume and row.minute_volume > row.daily_volume * 1.05
    ]
    # Fits its volume but not its price, so it is not taken.
    stranger = wrong.pop()
    stage(
        conn,
        {row.symbol: [bar(window.open, row.daily_volume)] for row in wrong}
        | {stranger.symbol: [bar(window.open, stranger.daily_volume, high="1.4")]},
    )

    judgement = judge_staged_session(conn, window, today=TODAY)

    assert judgement.replaced
    assert judgement.taken == tuple(sorted(row.symbol for row in wrong))
    assert judgement.share_before == Decimal(152 + 29) / 2247
    assert judgement.share_after == Decimal(152 + 29 - len(wrong)) / 2247


def test_a_later_split_does_not_change_the_result(
    conn: psycopg.Connection[Any], window: SessionWindow
) -> None:
    """The stored daily volume is in shares after the 4-for-1 split."""
    split = Split("ZZSPLIT", date(2026, 12, 9), Decimal(4), Decimal(1))
    seed(conn, [MarketRow("ZZSPLIT", 1_000_000, 8_000_000, (split,))])
    stage(conn, {"ZZSPLIT": [bar(window.open, 2_000_000)]})

    judgement = judge_staged_session(conn, window, today=TODAY)

    assert judgement.replaced
    assert judgement.share_before == Decimal(152 + 29 + 1) / 2248
    assert judgement.share_after == Decimal(152 + 29) / 2248
