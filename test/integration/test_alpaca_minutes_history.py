"""Replacing the history a week at a time, as the application role (180 D4, D7)."""

from __future__ import annotations

from collections.abc import Collection, Iterator
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any

import psycopg
import pytest
from alpaca_minutes_support import (
    FakeTradesClient,
    add_daily_bar,
    add_instrument,
    add_minute_bar,
    compress_minutes,
    emptied_database,
    fixture_trades,
    staged_results,
)

from manta_trading.constants import OffTape
from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    LoaderSymbol,
    PulledSymbol,
    StageResult,
    stage_symbols,
)
from manta_trading.data.acquisition.alpaca_minutes.plan import (
    HistoryWeek,
    read_history_weeks,
)
from manta_trading.data.acquisition.alpaca_minutes.publish import (
    PublishOutcome,
    publish_session,
    publish_week,
)
from manta_trading.data.acquisition.alpaca_minutes.pull import pull_session
from manta_trading.data.historical_minute.trade_bars import TradeBar
from manta_trading.data.quality import minute_volume
from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    read_session_windows,
)

TODAY = date(2026, 12, 14)
MINUTE = timedelta(minutes=1)
WEEK = date(2026, 11, 12)
"""A Thursday. The sessions are the 12th, 13th, 16th, 17th and 18th."""

SATURDAY = datetime(2026, 11, 14, 15, tzinfo=UTC)
DAILY_VOLUME = 1_000_000

TAKEN = ("AAA", "BBB", "CCC", "DDD")
STRANGER = "X_old"
"""Alpaca answers with another company's bars."""

NO_DAILY = "NODAILY"
"""Has stored minutes but no daily bar, so it is not pulled."""


@pytest.fixture
def admin(provisioned_roles: tuple[str, str]) -> Iterator[psycopg.Connection[Any]]:
    yield from emptied_database(provisioned_roles[0])


@pytest.fixture(autouse=True)
def few_symbols_suffice(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(minute_volume, "MINUTE_VOLUME_MIN_SYMBOLS", 3)


@dataclass
class Market:
    """The stored history, and the staging of its trade-built bars."""

    admin: psycopg.Connection[Any]
    app: psycopg.Connection[Any]
    symbols: dict[str, LoaderSymbol]

    def store(self, windows: Collection[SessionWindow], *, sound: bool = False) -> None:
        """EODHD's sessions. Half as much volume again as traded, unless ``sound``.

        Each has a bar at the open and one in its last extended minute.
        """
        for window in windows:
            for symbol in self.symbols:
                if symbol != NO_DAILY:
                    add_daily_bar(
                        self.admin, symbol, window.session, volume=DAILY_VOLUME
                    )
                for when, volume in (
                    (window.open, DAILY_VOLUME),
                    (window.extended_close - MINUTE, 0 if sound else 500_000),
                ):
                    add_minute_bar(self.admin, symbol, when, volume=volume, off_tape=1)

    def stage(
        self,
        window: SessionWindow,
        *,
        untaken: Collection[str] = (),
        last_volume: int = 600_000,
    ) -> None:
        """Every pulled symbol, with prices off for the stranger and ``untaken``.

        With the default ``last_volume`` each adds up to its daily volume.
        """
        pulled = []
        for symbol in (*TAKEN, STRANGER):
            fits = symbol != STRANGER and symbol not in untaken
            price = Decimal(10) if fits else Decimal(14)
            bars = [
                TradeBar(when, price, price, price, price, volume, OffTape(0))
                for when, volume in (
                    (window.open, 400_000),
                    (window.extended_close - MINUTE, last_volume),
                )
            ]
            pulled.append(PulledSymbol(self.symbols[symbol], StageResult.BARS, bars))
        with self.app.transaction():
            stage_symbols(self.app, window.session, "alpaca", pulled)

    def bars(
        self, symbols: Collection[str], window: SessionWindow | None = None
    ) -> list[tuple[Any, ...]]:
        start = datetime.min.replace(tzinfo=UTC) if window is None else window.start
        end = datetime.max.replace(tzinfo=UTC) if window is None else window.end
        return self.admin.execute(
            "SELECT symbol, time, open, volume, off_tape, provider FROM minute_ohlcv"
            " WHERE symbol = ANY(%s) AND time >= %s AND time < %s"
            " ORDER BY symbol, time",
            (list(symbols), start, end),
        ).fetchall()

    def ledger(self) -> list[tuple[Any, ...]]:
        return self.admin.execute(
            "SELECT session_date, status, symbols, symbols_kept, bars,"
            " out_of_band_before, out_of_band_after FROM minute_session_loads"
            " ORDER BY session_date"
        ).fetchall()


@pytest.fixture
def market(admin: psycopg.Connection[Any], app_conn: psycopg.Connection[Any]) -> Market:
    symbols = {
        symbol: add_instrument(admin, symbol) for symbol in (*TAKEN, STRANGER, NO_DAILY)
    }
    return Market(admin, app_conn, symbols)


def history_week(conn: psycopg.Connection[Any], start: date) -> HistoryWeek:
    return next(week for week in read_history_weeks(conn) if week.start == start)


def new_bars(symbols: Collection[str], window: SessionWindow) -> list[tuple[Any, ...]]:
    """What ``Market.stage`` puts in place of the stored bars."""
    return [
        (symbol, when, Decimal(10), volume, 0, "alpaca")
        for symbol in sorted(symbols)
        for when, volume in (
            (window.open, 400_000),
            (window.extended_close - MINUTE, 600_000),
        )
    ]


def test_a_whole_week_is_replaced(market: Market) -> None:
    week = history_week(market.app, WEEK)
    assert week.whole
    assert len(week.windows) == 5
    market.store(week.windows)
    add_minute_bar(market.admin, "AAA", SATURDAY)
    span = (week.windows[-1].open, week.windows[0].close)
    for symbol in market.symbols:
        market.admin.execute(
            "INSERT INTO data_gaps VALUES (%s, 'minute', %s, %s, 'UNKNOWN', NULL, 0)",
            (symbol, *span),
        )
    compress_minutes(market.admin)
    for window in week.windows:
        # BBB is taken in all sessions but the Tuesday's.
        tuesday = window.session == date(2026, 11, 17)
        market.stage(window, untaken=["BBB"] if tuesday else [])
    untouched = market.bars([STRANGER, NO_DAILY])
    wednesday, tuesday_window = week.windows[0], week.windows[1]
    kept = market.bars(["BBB"], tuesday_window)

    result = publish_week(market.app, week, today=TODAY)

    assert result.outcome is PublishOutcome.PUBLISHED
    assert market.bars([STRANGER, NO_DAILY]) == untouched
    assert len(untouched) == 20
    for window in week.windows:
        if window is not tuesday_window:
            assert market.bars(TAKEN, window) == new_bars(TAKEN, window)
    assert market.bars(["BBB"], tuesday_window) == kept
    others = set(TAKEN) - {"BBB"}
    assert market.bars(others, tuesday_window) == new_bars(others, tuesday_window)
    # The Wednesday's last hour lies in the next chunk.
    assert wednesday.end > datetime(2026, 11, 19, tzinfo=UTC)
    # One statement took the whole week, the weekend included.
    assert [row for row in market.bars(["AAA"]) if row[1] == SATURDAY] == []

    assert market.ledger() == [
        (date(2026, 11, 12), "replaced", 5, 1, 8, 1.0, 0.2),
        (date(2026, 11, 13), "replaced", 5, 1, 8, 1.0, 0.2),
        (date(2026, 11, 16), "replaced", 5, 1, 8, 1.0, 0.2),
        (date(2026, 11, 17), "replaced", 5, 2, 6, 1.0, 0.4),
        (date(2026, 11, 18), "replaced", 5, 1, 8, 1.0, 0.2),
    ]
    times = market.admin.execute(
        "SELECT count(DISTINCT published_at) FROM minute_session_loads"
    ).fetchone()
    assert times == (1,)
    assert all(
        staged_results(market.app, window.session) == {} for window in week.windows
    )
    gaps = market.admin.execute(
        "SELECT symbol, gap_start, gap_end, fetch_status FROM data_gaps ORDER BY symbol"
    ).fetchall()
    assert gaps == [
        ("BBB", tuesday_window.open, tuesday_window.close, "UNKNOWN"),
        (NO_DAILY, *span, "UNKNOWN"),
        (STRANGER, *span, "UNKNOWN"),
    ]
    states = market.admin.execute("SELECT count(*) FROM acquisition_state").fetchone()
    assert states == (0,)


def test_a_kept_session_in_a_replaced_week(market: Market) -> None:
    week = history_week(market.app, WEEK)
    kept = next(w for w in week.windows if w.session == date(2026, 11, 13))
    replaced = [window for window in week.windows if window is not kept]
    market.store(replaced)
    market.store([kept], sound=True)
    add_minute_bar(market.admin, "AAA", SATURDAY)
    compress_minutes(market.admin)
    for window in replaced:
        market.stage(window)
    market.stage(kept, last_volume=0)
    before = market.bars(market.symbols, kept)
    assert len(before) == 12

    publish_week(market.app, week, today=TODAY)

    assert market.bars(market.symbols, kept) == before
    for window in replaced:
        assert market.bars(TAKEN, window) == new_bars(TAKEN, window)
    # Session by session, so what lies between them stays.
    assert SATURDAY in [row[1] for row in market.bars(["AAA"])]
    assert staged_results(market.app, kept.session) == {}
    assert market.ledger()[1] == (kept.session, "kept", 5, 5, 0, 0.0, 0.8)
    assert [row[1] for row in market.ledger()].count("replaced") == 4


def test_a_session_loaded_again_with_the_same_volume(market: Market) -> None:
    """Issue #114: only the prices differ, and they are the reason."""
    week = history_week(market.app, WEEK)
    market.store(week.windows, sound=True)
    for window in week.windows:
        market.stage(window)

    publish_week(market.app, week, today=TODAY)

    assert market.bars(TAKEN, week.windows[0]) == new_bars(TAKEN, week.windows[0])
    assert {row[1:] for row in market.ledger()} == {("replaced", 5, 1, 8, 0.0, 0.0)}


def test_a_week_with_a_listed_session(market: Market) -> None:
    whole = history_week(market.app, WEEK)
    first = whole.windows[-1]
    market.store(whole.windows)
    market.admin.execute(
        "INSERT INTO minute_session_loads VALUES (%s, 'kept', 'alpaca', %s, %s, 5, 5,"
        " 0, 0.5, 0.5, now(), NULL)",
        (first.session, first.start, first.end),
    )
    week = history_week(market.app, WEEK)
    assert not week.whole
    before = market.bars(market.symbols, first)
    for window in week.windows:
        market.stage(window)

    # A plan from before the session was listed is refused.
    market.stage(first)
    refused = publish_week(market.app, whole, today=TODAY)
    assert refused.outcome is PublishOutcome.ALREADY_LISTED
    assert staged_results(market.app, first.session) == {}
    assert len(staged_results(market.app, week.windows[0].session)) == 5

    publish_week(market.app, week, today=TODAY)
    assert market.bars(market.symbols, first) == before
    assert len(market.ledger()) == 5


def test_a_session_that_is_not_staged_is_an_error(market: Market) -> None:
    week = history_week(market.app, WEEK)
    market.store(week.windows)
    for window in week.windows[1:]:
        market.stage(window)
    before = market.bars(market.symbols)

    with pytest.raises(ValueError, match="2026-11-18 has no staged symbols"):
        publish_week(market.app, week, today=TODAY)

    assert (market.bars(market.symbols), market.ledger()) == (before, [])


def test_the_week_of_2023_06_20(market: Market) -> None:
    week = history_week(market.app, date(2023, 6, 15))
    earlier = read_session_windows(market.app, date(2023, 6, 15), date(2023, 6, 16))
    market.store([*earlier, *week.windows])
    compress_minutes(market.admin)
    before = [market.bars(market.symbols, window) for window in earlier]
    for window in week.windows:
        market.stage(window)

    publish_week(market.app, week, today=TODAY)

    assert [market.bars(market.symbols, window) for window in earlier] == before
    assert [row[:2] for row in market.ledger()] == [
        (date(2023, 6, 20), "replaced"),
        (date(2023, 6, 21), "replaced"),
    ]


def test_2026_12_04_after_the_next_session(market: Market) -> None:
    """Its evening is the next session's, and stays that session's."""
    week = history_week(market.app, date(2026, 12, 3))
    friday, thursday = week.windows
    [monday] = read_session_windows(market.app, date(2026, 12, 7), date(2026, 12, 7))
    market.store(week.windows)
    compress_minutes(market.admin)
    template = replace(fixture_trades()["UG"][0], exchange="N")
    trades = {
        symbol: [
            replace(template, time=when, price=Decimal(10), size=size)
            for when, size in (
                (friday.open, DAILY_VOLUME),
                (friday.extended_close + timedelta(minutes=5), 7),
            )
        ]
        for symbol in TAKEN
    }
    client = FakeTradesClient(trades)
    scope = [market.symbols[symbol] for symbol in (*TAKEN, STRANGER)]
    pull_session(market.app, client, monday, scope, lambda: True)
    publish_session(market.app, monday)
    evening = market.bars(TAKEN, monday)
    assert [row[3] for row in evening] == [7] * len(TAKEN)

    pull_session(market.app, client, friday, scope, lambda: True)
    staged = market.app.execute("SELECT DISTINCT time FROM minute_stage_bars")
    assert staged.fetchall() == [(friday.open,)]
    market.stage(thursday)
    publish_week(market.app, week, today=TODAY)

    assert market.bars(TAKEN, monday) == evening
    assert [row[3] for row in market.bars(TAKEN, friday)] == [DAILY_VOLUME] * 4
