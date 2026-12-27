"""Publishing a staged session, as the application role (slice 180 D4, D6)."""

from __future__ import annotations

import threading
import time
from collections.abc import Iterator
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from typing import Any

import psycopg
import pytest
from alpaca_minutes_support import (
    SESSION,
    WINDOW,
    FakeTradesClient,
    add_instrument,
    add_minute_bar,
    compress_minutes,
    fixture_trades,
    staged_bar_counts,
    staged_results,
)

from manta_trading.data import locking
from manta_trading.data.acquisition.alpaca_minutes.ledger import LoaderSymbol
from manta_trading.data.acquisition.alpaca_minutes.publish import (
    PublishOutcome,
    publish_session,
)
from manta_trading.data.acquisition.alpaca_minutes.pull import pull_session
from manta_trading.data.locking import minute_writer_lock
from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    read_session_windows,
)
from manta_trading.data.universe.eodhd_classification import EodhdType

SYMBOLS = ("SIF", "TC", "UG", "UUU", "AB1C")
"""``UUU`` has no trades in the fixtures, and ``AB1C`` cannot be asked for."""

FIRST_BAR = WINDOW.start
LAST_BAR = WINDOW.end - timedelta(minutes=1)
_TABLES = (
    "minute_ohlcv",
    "data_gaps",
    "acquisition_state",
    "minute_session_loads",
    "minute_stage_bars",
    "minute_stage_symbols",
    "pass_runs",
    "instruments",
)


@pytest.fixture
def admin(provisioned_roles: tuple[str, str]) -> Iterator[psycopg.Connection[Any]]:
    """The owner's connection to the shared test database. Empties what is used."""

    def clean(conn: psycopg.Connection[Any]) -> None:
        for table in _TABLES:
            conn.execute(f"DELETE FROM {table}")  # noqa: S608

    with psycopg.connect(provisioned_roles[0], autocommit=True) as conn:
        clean(conn)
        yield conn
        clean(conn)


@pytest.fixture
def scope(admin: psycopg.Connection[Any]) -> list[LoaderSymbol]:
    """The session's symbols with their old bars, compressed, and open gap rows."""
    symbols = [add_instrument(admin, symbol) for symbol in SYMBOLS]
    for symbol in SYMBOLS:
        for when in (FIRST_BAR - timedelta(minutes=1), FIRST_BAR, LAST_BAR, WINDOW.end):
            add_minute_bar(admin, symbol, when)
        admin.execute(
            "INSERT INTO data_gaps VALUES (%s, 'minute', %s, %s, 'UNKNOWN', NULL, 0)",
            (symbol, WINDOW.open, WINDOW.close),
        )
    compress_minutes(admin)
    return symbols


@pytest.fixture
def client() -> FakeTradesClient:
    return FakeTradesClient(fixture_trades())


def pull(
    conn: psycopg.Connection[Any],
    client: FakeTradesClient,
    scope: list[LoaderSymbol],
    window: SessionWindow = WINDOW,
) -> None:
    pull_session(conn, client, window, scope, lambda: True)


def stored(conn: psycopg.Connection[Any], symbol: str) -> list[tuple[Any, ...]]:
    return conn.execute(
        "SELECT time, open, high, low, close, volume, instrument_id, off_tape,"
        " provider FROM minute_ohlcv WHERE symbol = %s ORDER BY time",
        (symbol,),
    ).fetchall()


def ledger(conn: psycopg.Connection[Any]) -> list[tuple[Any, ...]]:
    return conn.execute(
        "SELECT session_date, status, provider, span_start, span_end, symbols,"
        " symbols_kept, bars, out_of_band_before, rollups_refreshed_at"
        " FROM minute_session_loads"
    ).fetchall()


def test_the_staged_bars_take_the_place_of_the_old(
    app_conn: psycopg.Connection[Any],
    scope: list[LoaderSymbol],
    client: FakeTradesClient,
) -> None:
    pull(app_conn, client, scope)
    staged = app_conn.execute(
        "SELECT time, open, high, low, close, volume, instrument_id, off_tape,"
        " provider FROM minute_stage_bars WHERE symbol = 'UG' ORDER BY time"
    ).fetchall()
    counts = staged_bar_counts(app_conn, SESSION)
    outside = [stored(app_conn, "UG")[i] for i in (0, -1)]

    result = publish_session(app_conn, WINDOW)

    assert result.outcome is PublishOutcome.PUBLISHED
    assert staged
    assert stored(app_conn, "UG") == [outside[0], *staged, outside[1]]
    # A pulled symbol without trades loses its old bars in the span, no others.
    assert [row[0] for row in stored(app_conn, "UUU")] == [
        FIRST_BAR - timedelta(minutes=1),
        WINDOW.end,
    ]
    assert staged_results(app_conn, SESSION) == {}
    assert staged_bar_counts(app_conn, SESSION) == {}
    bars = sum(counts.values())
    assert ledger(app_conn) == [
        (SESSION, "loaded", "alpaca", WINDOW.start, WINDOW.end)
        + (len(SYMBOLS), 0, bars, None, None)
    ]
    limit = app_conn.execute(
        "SHOW timescaledb.max_tuples_decompressed_per_dml_transaction"
    ).fetchone()
    assert limit != ("0",)


def test_symbols_without_bars_have_a_final_answer(
    app_conn: psycopg.Connection[Any],
    admin: psycopg.Connection[Any],
    scope: list[LoaderSymbol],
    client: FakeTradesClient,
) -> None:
    client.refused = frozenset({"TC"})
    admin.execute(
        "INSERT INTO pass_runs (run_id, pass, hostname, pid, walk_anchor_at,"
        " started_at) VALUES (gen_random_uuid(), 'minute', 'h', 1, now(), now())"
    )
    pull(app_conn, client, scope)
    publish_session(app_conn, WINDOW)

    hole = (WINDOW.open, WINDOW.close, "PROVIDER_HOLE")
    rows = app_conn.execute(
        "SELECT symbol, gap_start, gap_end, fetch_status FROM data_gaps ORDER BY symbol"
    ).fetchall()
    assert rows == [("AB1C", *hole), ("TC", *hole), ("UUU", *hole)]
    states = app_conn.execute(
        "SELECT symbol, provider, last_attempt_outcome FROM acquisition_state"
        " WHERE granularity = 'minute'"
    ).fetchall()
    assert set(states) == {
        ("AB1C", "alpaca", "empty"),
        ("TC", "alpaca", "empty"),
        ("UUU", "alpaca", "empty"),
        ("SIF", "alpaca", "success"),
        ("UG", "alpaca", "success"),
    }
    status = app_conn.execute(
        "SELECT DISTINCT gap_count, health = 'STALE' FROM data_status"
        " WHERE granularity = 'minute'"
    ).fetchall()
    assert status == [(0, False)]


def test_a_lock_that_cannot_be_had(
    app_conn: psycopg.Connection[Any],
    admin: psycopg.Connection[Any],
    scope: list[LoaderSymbol],
    client: FakeTradesClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(locking, "DAEMON_LOCK_TIMEOUT", "200ms")
    pull(app_conn, client, scope)
    before = stored(app_conn, "UG")
    with admin.transaction():
        minute_writer_lock(admin)
        with pytest.raises(psycopg.errors.LockNotAvailable):
            publish_session(app_conn, WINDOW)
    assert ledger(app_conn) == []
    assert stored(app_conn, "UG") == before

    assert publish_session(app_conn, WINDOW).outcome is PublishOutcome.PUBLISHED
    assert stored(app_conn, "UG") != before


def test_cancelled_from_another_thread(
    app_conn: psycopg.Connection[Any],
    admin: psycopg.Connection[Any],
    scope: list[LoaderSymbol],
    client: FakeTradesClient,
) -> None:
    pull(app_conn, client, scope)
    before = stored(app_conn, "UG")
    marks = staged_results(app_conn, SESSION)
    app_pid = app_conn.info.backend_pid

    def cancel_once_blocked() -> None:
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            row = admin.execute(
                "SELECT wait_event_type = 'Lock' FROM pg_stat_activity WHERE pid = %s",
                (app_pid,),
            ).fetchone()
            if row == (True,):
                app_conn.cancel_safe()
                return
            time.sleep(0.05)

    # The gap rows come after the delete and the insert, so the publish blocks
    # with both done.
    with admin.transaction():
        admin.execute("LOCK TABLE data_gaps IN ACCESS EXCLUSIVE MODE")
        canceller = threading.Thread(target=cancel_once_blocked)
        canceller.start()
        with pytest.raises(psycopg.errors.QueryCanceled):
            publish_session(app_conn, WINDOW)
        canceller.join()

    assert ledger(app_conn) == []
    assert stored(app_conn, "UG") == before
    assert staged_results(app_conn, SESSION) == marks
    assert publish_session(app_conn, WINDOW).outcome is PublishOutcome.PUBLISHED


def test_a_symbol_renamed_after_staging(
    app_conn: psycopg.Connection[Any],
    admin: psycopg.Connection[Any],
    scope: list[LoaderSymbol],
) -> None:
    trades = fixture_trades()
    client = FakeTradesClient(trades | {"UGN": trades["UG"]})
    pull(app_conn, client, scope)
    before = stored(app_conn, "SIF")
    admin.execute("UPDATE instruments SET symbol = 'UGN' WHERE symbol = 'UG'")

    result = publish_session(app_conn, WINDOW)

    old = next(one for one in scope if one.symbol == "UG")
    renamed = replace(old, symbol="UGN")
    assert result.outcome is PublishOutcome.SYMBOLS_MOVED
    assert result.missing == (renamed,)
    assert ledger(app_conn) == []
    assert stored(app_conn, "SIF") == before
    assert set(staged_results(app_conn, SESSION)) == set(SYMBOLS) - {"UG"}
    assert set(staged_bar_counts(app_conn, SESSION)) == {"SIF", "TC"}

    client.asked.clear()
    pull(app_conn, client, [renamed if one == old else one for one in scope])
    assert client.asked == [("UGN",)]
    assert publish_session(app_conn, WINDOW).outcome is PublishOutcome.PUBLISHED
    assert len(stored(app_conn, "UGN")) > 0


def test_a_listed_session_is_not_published_again(
    app_conn: psycopg.Connection[Any],
    scope: list[LoaderSymbol],
    client: FakeTradesClient,
) -> None:
    pull(app_conn, client, scope)
    publish_session(app_conn, WINDOW)
    published, rows = stored(app_conn, "UG"), ledger(app_conn)
    pull(app_conn, client, scope[:1])

    result = publish_session(app_conn, WINDOW)

    assert result.outcome is PublishOutcome.ALREADY_LISTED
    assert (stored(app_conn, "UG"), ledger(app_conn)) == (published, rows)
    assert staged_results(app_conn, SESSION) == {}


def test_an_empty_staging_is_an_error(
    app_conn: psycopg.Connection[Any], scope: list[LoaderSymbol]
) -> None:
    with pytest.raises(ValueError, match="no staged symbols"):
        publish_session(app_conn, WINDOW)
    assert ledger(app_conn) == []


def test_friday_evening_belongs_to_the_monday(
    app_conn: psycopg.Connection[Any],
    admin: psycopg.Connection[Any],
) -> None:
    """EODHD stamped a bar at 20:00 ET on 2026-12-04, the start of 2026-12-07."""
    monday = date(2026, 12, 7)
    [window] = read_session_windows(app_conn, monday, monday)
    assert window.start == datetime(2026, 12, 5, 1, tzinfo=UTC)
    trade = fixture_trades()["UG"][0]
    client = FakeTradesClient(
        {"UG": [replace(trade, time=window.start + timedelta(minutes=5))]}
    )
    stock = add_instrument(admin, "UG")
    add_instrument(admin, "INDX", kind=EodhdType.INDEX)
    for symbol in ("UG", "INDX"):
        for when in (window.start - timedelta(minutes=1), window.start):
            add_minute_bar(admin, symbol, when)
    index_bars = stored(app_conn, "INDX")

    pull(app_conn, client, [stock], window)
    publish_session(app_conn, window)

    assert [(row[0], row[-1]) for row in stored(app_conn, "UG")] == [
        (window.start - timedelta(minutes=1), "eodhd"),
        (window.start + timedelta(minutes=5), "alpaca"),
    ]
    assert stored(app_conn, "INDX") == index_bars
