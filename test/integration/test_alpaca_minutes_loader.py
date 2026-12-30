"""Whole runs of the loader, as the application role (slice 180 D10)."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable, Iterator
from dataclasses import replace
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
    emptied_database,
    filler_symbols,
    fixture_trades,
    staged_results,
)

from manta_trading.constants import ALPACA_SYMBOLS_PER_REQUEST
from manta_trading.data import locking
from manta_trading.data.acquisition.alpaca_minutes.loader import (
    LoadRun,
    run_due_sessions,
    run_history,
)
from manta_trading.data.acquisition.daemon.stop_request import StopRequest
from manta_trading.data.acquisition.state import MinuteLoadOutcome
from manta_trading.data.historical_minute.alpaca_trades import AlpacaTrade
from manta_trading.data.locking import minute_writer_lock
from manta_trading.data.quality import minute_volume
from manta_trading.data.quality.minute_volume import read_session_windows

NOW = datetime(2026, 12, 10, 1, 25, tzinfo=UTC)
"""2026-12-07, 12-08 and 12-09 are due."""

SYMBOLS = ("AAA", "BBB", "CCC")


@pytest.fixture
def admin(provisioned_roles: tuple[str, str]) -> Iterator[psycopg.Connection[Any]]:
    yield from emptied_database(provisioned_roles[0])


@pytest.fixture(autouse=True)
def few_symbols_suffice(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(minute_volume, "MINUTE_VOLUME_MIN_SYMBOLS", 3)


@pytest.fixture
def client(app_conn: psycopg.Connection[Any]) -> FakeTradesClient:
    """One trade a symbol at each session's open, of the whole daily volume."""
    template = replace(fixture_trades()["UG"][0], exchange="N")
    windows = read_session_windows(app_conn, date(2026, 12, 3), date(2026, 12, 9))
    trades: list[AlpacaTrade] = [
        replace(template, time=window.open, price=Decimal(10), size=1_000_000)
        for window in windows
    ]
    return FakeTradesClient(dict.fromkeys(SYMBOLS, trades))


@pytest.fixture
def make_run(
    app_conn: psycopg.Connection[Any], client: FakeTradesClient
) -> Callable[[], LoadRun]:
    def make() -> LoadRun:
        return LoadRun(app_conn, client, StopRequest(), clock=lambda: NOW)

    return make


def ledger(conn: psycopg.Connection[Any]) -> dict[str, str]:
    return {
        str(session): status
        for session, status in conn.execute(
            "SELECT session_date, status FROM minute_session_loads"
        )
    }


def finish_older_history(admin: psycopg.Connection[Any]) -> None:
    """List every history session but those of the newest week."""
    admin.execute(
        "INSERT INTO minute_session_loads (session_date, status, provider, span_start,"
        " span_end, symbols, symbols_kept, bars, published_at)"
        " SELECT session_date, 'kept', 'alpaca', session_open_utc, session_close_utc,"
        " 1, 1, 0, now() FROM trading_sessions WHERE calendar_id = 'NYSE'"
        " AND session_date >= '2023-06-20' AND session_date < '2026-12-03'"
    )


def test_due_sessions_and_then_a_week_of_history(
    admin: psycopg.Connection[Any],
    app_conn: psycopg.Connection[Any],
    client: FakeTradesClient,
    make_run: Callable[[], LoadRun],
) -> None:
    finish_older_history(admin)
    for symbol in SYMBOLS:
        add_instrument(admin, symbol)
        for window in read_session_windows(admin, date(2026, 12, 3), date(2026, 12, 4)):
            add_daily_bar(admin, symbol, window.session, volume=1_000_000)
            add_minute_bar(admin, symbol, window.open, volume=2_000_000)
    progress: list[tuple[int, int]] = []

    due = run_due_sessions(make_run(), lambda *counts: progress.append(counts))

    assert (due.outcome, due.left, due.requests) == (MinuteLoadOutcome.COMPLETE, 0, 3)
    assert [str(load.session) for load in due.loads] == [
        "2026-12-09",
        "2026-12-08",
        "2026-12-07",
    ]
    assert progress == [(0, 3), (1, 3), (2, 3), (3, 3)]

    finished: list[date] = []
    run = replace(make_run(), on_load=lambda load: finished.append(load.session))
    history = run_history(run)

    assert history.outcome is MinuteLoadOutcome.COMPLETE
    assert finished == [date(2026, 12, 4), date(2026, 12, 3)]
    assert [load.status for load in history.loads] == ["replaced", "replaced"]

    requests = client.requests
    for again in (run_due_sessions(make_run()), run_history(make_run())):
        assert (again.outcome, again.loads) == (MinuteLoadOutcome.COMPLETE, ())
    assert client.requests == requests


def test_the_deadline_in_the_middle_of_a_session(
    admin: psycopg.Connection[Any],
    app_conn: psycopg.Connection[Any],
    client: FakeTradesClient,
    make_run: Callable[[], LoadRun],
) -> None:
    for symbol in SYMBOLS:
        add_instrument(admin, symbol)
    for filler in filler_symbols(ALPACA_SYMBOLS_PER_REQUEST, 1):
        add_instrument(admin, filler.symbol)
    run = make_run()
    now = NOW
    run.stop = StopRequest(clock=lambda: now)
    run.stop.deadline = NOW + timedelta(hours=1)

    def run_out_of_time(_: int) -> None:
        nonlocal now
        now = NOW + timedelta(hours=1)

    client.on_request = run_out_of_time
    stopped = run_due_sessions(run)

    assert (stopped.outcome, stopped.left) == (MinuteLoadOutcome.STOPPED, 3)
    assert ledger(app_conn) == {}
    assert len(staged_results(app_conn, date(2026, 12, 9))) == 100

    client.on_request = lambda _: None
    first_batch = client.asked.copy()
    client.asked.clear()
    assert run_due_sessions(make_run()).outcome is MinuteLoadOutcome.COMPLETE
    assert len(client.asked) == 1 + 2 * 2
    assert client.asked[0] != first_batch[0]
    assert len(client.asked[0]) == 3
    assert len(ledger(app_conn)) == 3


def test_a_stop_requested_during_a_publish(
    admin: psycopg.Connection[Any],
    app_conn: psycopg.Connection[Any],
    client: FakeTradesClient,
    make_run: Callable[[], LoadRun],
) -> None:
    for symbol in SYMBOLS:
        add_instrument(admin, symbol)
    run = make_run()
    app_pid = app_conn.info.backend_pid

    def stop_once_blocked() -> None:
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            row = admin.execute(
                "SELECT wait_event_type = 'Lock' FROM pg_stat_activity WHERE pid = %s",
                (app_pid,),
            ).fetchone()
            if row == (True,):
                run.stop.request()
                return
            time.sleep(0.05)

    with admin.transaction():
        admin.execute("LOCK TABLE data_gaps IN ACCESS EXCLUSIVE MODE")
        stopper = threading.Thread(target=stop_once_blocked)
        stopper.start()
        result = run_due_sessions(run)
        stopper.join()

    assert (result.outcome, result.left) == (MinuteLoadOutcome.STOPPED, 3)
    assert ledger(app_conn) == {}
    assert app_conn.execute("SELECT count(*) FROM minute_ohlcv").fetchone() == (0,)

    asked = len(client.asked)
    assert run_due_sessions(make_run()).outcome is MinuteLoadOutcome.COMPLETE
    # The first session was published from what was staged.
    assert len(client.asked) == asked + 2


def test_a_busy_lock_keeps_the_staged_bars(
    admin: psycopg.Connection[Any],
    app_conn: psycopg.Connection[Any],
    client: FakeTradesClient,
    make_run: Callable[[], LoadRun],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(locking, "DAEMON_LOCK_TIMEOUT", "200ms")
    for symbol in SYMBOLS:
        add_instrument(admin, symbol)
    with admin.transaction():
        minute_writer_lock(admin)
        result = run_due_sessions(make_run())

    assert (result.outcome, result.left) == (MinuteLoadOutcome.LOCK_BUSY, 3)
    assert len(staged_results(app_conn, date(2026, 12, 9))) == 3


def test_a_ticker_that_changes_during_the_pull(
    admin: psycopg.Connection[Any],
    app_conn: psycopg.Connection[Any],
    client: FakeTradesClient,
    make_run: Callable[[], LoadRun],
) -> None:
    """The loader notices at the publish and asks for the new ticker only."""
    for symbol in SYMBOLS:
        add_instrument(admin, symbol)
    client.trades = {**client.trades, "NEW": client.trades["AAA"]}

    def rename(request: int) -> None:
        if request == 1:
            admin.execute("UPDATE instruments SET symbol = 'NEW' WHERE symbol = 'AAA'")

    client.on_request = rename
    result = run_due_sessions(make_run())

    assert result.outcome is MinuteLoadOutcome.COMPLETE
    assert client.asked[:2] == [SYMBOLS, ("NEW",)]
    stored = app_conn.execute(
        "SELECT DISTINCT symbol FROM minute_ohlcv ORDER BY symbol"
    ).fetchall()
    assert stored == [("BBB",), ("CCC",), ("NEW",)]


def test_a_ticker_given_to_a_new_listing_after_staging(
    admin: psycopg.Connection[Any],
    app_conn: psycopg.Connection[Any],
    client: FakeTradesClient,
    make_run: Callable[[], LoadRun],
) -> None:
    for symbol in SYMBOLS:
        add_instrument(admin, symbol)
    run = make_run()
    client.on_request = lambda _: run.stop.request()
    assert run_due_sessions(run).outcome is MinuteLoadOutcome.STOPPED
    assert len(staged_results(app_conn, date(2026, 12, 9))) == 3

    admin.execute(
        "UPDATE instruments SET delisted_at_eodhd = true,"
        " canonical_id = 'OLD.' || symbol"
    )
    listed = add_instrument(admin, "AAA")
    client.on_request = lambda _: None
    assert run_due_sessions(make_run()).outcome is MinuteLoadOutcome.COMPLETE
    owners = app_conn.execute("SELECT DISTINCT instrument_id, symbol FROM minute_ohlcv")
    assert owners.fetchall() == [(listed.instrument_id, "AAA")]
