"""The loader's plan on a migrated database, as the application role (180 D6, D7)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime, time, timedelta
from typing import Any

import psycopg
import pytest
from alpaca_minutes_support import SESSION, add_instrument, add_minute_bar

from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    LoaderSymbol,
    SessionLoad,
    SessionLoadStatus,
    write_session_load,
)
from manta_trading.data.acquisition.alpaca_minutes.plan import (
    read_due_sessions,
    read_history_weeks,
    read_scope,
)
from manta_trading.data.universe.eodhd_classification import EodhdType

HISTORY_SESSION = date(2026, 12, 4)
_TABLES = ("minute_ohlcv", "daily_ohlcv", "minute_session_loads", "instruments")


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


def at(day: str, clock: str) -> datetime:
    return datetime.combine(date.fromisoformat(day), time.fromisoformat(clock), UTC)


def due(conn: psycopg.Connection[Any], now: datetime) -> list[str]:
    return [str(window.session) for window in read_due_sessions(conn, now)]


def list_session(
    conn: psycopg.Connection[Any], session: date, status: SessionLoadStatus
) -> None:
    day = datetime.combine(session, time(0), UTC)
    write_session_load(
        conn, SessionLoad(session, status, "alpaca", day, day + timedelta(1), 1, 0, 1)
    )


def add_daily_bar(conn: psycopg.Connection[Any], symbol: str, session: date) -> None:
    conn.execute(
        "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume)"
        " VALUES (%s, %s, 10, 10, 10, 10, 100)",
        (datetime.combine(session, time(0), UTC), symbol),
    )


def test_weekends_and_holidays_add_no_session(
    admin: psycopg.Connection[Any], app_conn: psycopg.Connection[Any]
) -> None:
    # A Sunday night, and the night of Christmas Day.
    assert due(app_conn, at("2026-12-14", "01:25")) == [
        "2026-12-11",
        "2026-12-10",
        "2026-12-09",
        "2026-12-08",
        "2026-12-07",
    ]
    assert due(app_conn, at("2026-12-26", "01:25"))[0] == "2026-12-24"


def test_an_early_close_is_due_earlier(
    admin: psycopg.Connection[Any], app_conn: psycopg.Connection[Any]
) -> None:
    """2026-12-24 has its extended close at 17:00 ET."""
    assert due(app_conn, at("2026-12-24", "22:14"))[0] == "2026-12-23"
    assert due(app_conn, at("2026-12-24", "22:15"))[0] == "2026-12-24"


def test_a_listed_session_is_not_due(
    admin: psycopg.Connection[Any], app_conn: psycopg.Connection[Any]
) -> None:
    list_session(app_conn, date(2026, 12, 8), SessionLoadStatus.LOADED)

    assert due(app_conn, at("2026-12-10", "01:25")) == ["2026-12-09", "2026-12-07"]


def test_the_history_runs_from_2026_12_04_back_to_2023_06_20(
    admin: psycopg.Connection[Any], app_conn: psycopg.Connection[Any]
) -> None:
    weeks = read_history_weeks(app_conn)
    first, last = weeks[0], weeks[-1]

    assert [str(window.session) for window in first.windows] == [
        "2026-12-04",
        "2026-12-03",
    ]
    assert not first.whole
    assert weeks[1].whole
    assert [str(window.session) for window in last.windows] == [
        "2023-06-21",
        "2023-06-20",
    ]
    assert not last.whole
    assert sum(len(week.windows) for week in weeks) == 870


def test_a_listed_session_leaves_the_history(
    admin: psycopg.Connection[Any], app_conn: psycopg.Connection[Any]
) -> None:
    list_session(app_conn, date(2026, 11, 30), SessionLoadStatus.KEPT)
    list_session(app_conn, date(2026, 12, 1), SessionLoadStatus.REPLACED)

    week = read_history_weeks(app_conn)[1]

    # 2026-11-27 is a session with an early close.
    assert [str(window.session) for window in week.windows] == [
        "2026-12-02",
        "2026-11-27",
    ]
    assert not week.whole


def test_a_week_is_a_chunk(
    admin: psycopg.Connection[Any], app_conn: psycopg.Connection[Any]
) -> None:
    week = read_history_weeks(app_conn)[1]
    add_minute_bar(admin, "AAA", week.windows[0].open)

    chunk = admin.execute(
        "SELECT range_start, range_end FROM timescaledb_information.chunks"
        " WHERE hypertable_name = 'minute_ohlcv'"
        " AND range_start <= %(when)s AND range_end > %(when)s",
        {"when": week.windows[0].open},
    ).fetchone()

    start = datetime.combine(week.start, time(0), UTC)
    assert chunk == (start, start + timedelta(days=7))


def test_a_due_session_takes_every_active_symbol_but_indexes(
    admin: psycopg.Connection[Any], app_conn: psycopg.Connection[Any]
) -> None:
    stock = add_instrument(admin, "AAA")
    fund = add_instrument(admin, "BBB", kind=EodhdType.ETF)
    add_instrument(admin, "GONE", delisted=date(2026, 12, 9))
    add_instrument(admin, "INDX", kind=EodhdType.INDEX)

    assert read_scope(app_conn, SESSION) == [stock, fund]


def test_the_history_takes_the_symbols_with_a_daily_bar(
    admin: psycopg.Connection[Any], app_conn: psycopg.Connection[Any]
) -> None:
    active = add_instrument(admin, "AAA")
    delisted = add_instrument(admin, "GONE", delisted=date(2026, 12, 9))
    add_instrument(admin, "NOBAR")
    add_instrument(admin, "INDX", kind=EodhdType.INDEX)
    for symbol in ("AAA", "GONE", "INDX"):
        add_daily_bar(admin, symbol, HISTORY_SESSION)
    add_daily_bar(admin, "NOBAR", date(2026, 12, 3))

    assert read_scope(app_conn, HISTORY_SESSION) == [active, delisted]


def test_a_ticker_with_two_instruments_is_in_scope_once(
    admin: psycopg.Connection[Any], app_conn: psycopg.Connection[Any]
) -> None:
    listed = add_instrument(admin, "AAA")
    row = admin.execute(
        "INSERT INTO instruments (canonical_id, symbol, asset_class, venue,"
        " trading_calendar_id, eodhd_type, eodhd_exchange, delisted_at_eodhd)"
        " VALUES ('AAA.OLD', 'AAA', 'equity', 'US', 'NYSE', 'Common Stock', 'NYSE',"
        " true) RETURNING symbol"
    ).fetchone()
    assert row == ("AAA",)
    add_daily_bar(admin, "AAA", HISTORY_SESSION)

    assert read_scope(app_conn, HISTORY_SESSION) == [listed]
    assert read_scope(app_conn, SESSION) == [LoaderSymbol(listed.instrument_id, "AAA")]
