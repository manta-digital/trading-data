"""One stock's bars, gap rows and state row of the sessions read (slice 195 D2)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

import psycopg
import pytest
from alpaca_minutes_support import add_daily_bar, add_instrument, emptied_database
from market_day_support import WEEK, add_gap, bar, gaps, stored_days

from manta_trading.constants import MAX_RETRY_COUNT
from manta_trading.data.acquisition.daemon.market_days import SessionsRead, store_stock
from manta_trading.data.acquisition.state import LastAttemptOutcome
from manta_trading.data.adjustment.k_factor import Split
from manta_trading.data.adjustment.split_store import store_splits
from manta_trading.data.gaps import update_data_gaps
from manta_trading.data.quality.fetch_status import FetchStatus

STOCK = "AAA"
MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY = WEEK
EARLIER = datetime(2026, 11, 1, tzinfo=UTC)


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    for one in emptied_database(session_migrated_db):
        one.execute("DELETE FROM splits")
        add_instrument(one, STOCK)
        yield one
        one.execute("DELETE FROM splits")


def read(*with_bar: date, absent: tuple[date, ...] = ()) -> SessionsRead:
    """Sessions that were answered, with a bar of the stock or without."""
    return SessionsRead(
        {day: {STOCK: bar()} for day in with_bar} | {day: {} for day in absent}
    )


def state(conn: psycopg.Connection[Any]) -> tuple[Any, ...] | None:
    return conn.execute(
        "SELECT provider, last_attempt_outcome FROM acquisition_state"
        " WHERE symbol = %s AND granularity = 'daily'",
        (STOCK,),
    ).fetchone()


@pytest.mark.parametrize(
    ("counts", "expected"),
    [(False, ("FAILED_RETRYABLE", 2)), (True, ("RETRY_EXHAUSTED", MAX_RETRY_COUNT))],
)
def test_only_a_counted_attempt_exhausts_a_gap(
    conn: psycopg.Connection[Any], counts: bool, expected: tuple[str, int]
) -> None:
    add_gap(conn, STOCK, MONDAY, MONDAY, "FAILED_RETRYABLE", 2)
    opened = datetime(2026, 12, 14, 14, 30, tzinfo=UTC)
    calls = MAX_RETRY_COUNT - 2 if counts else 10
    for _ in range(calls):
        with conn.transaction():
            update_data_gaps(
                conn,
                STOCK,
                "daily",
                opened,
                opened,
                FetchStatus.FAILED_RETRYABLE,
                outcome=LastAttemptOutcome.TRANSIENT_FAILURE,
                provider="polygon",
                counts_attempt=counts,
            )
    assert gaps(conn, STOCK) == [(14, 14, *expected)]


def test_a_stock_with_every_bar_is_stamped_and_has_no_gap(
    conn: psycopg.Connection[Any],
) -> None:
    add_gap(conn, STOCK, MONDAY, FRIDAY, "UNKNOWN", 0)
    assert store_stock(conn, STOCK, read(*WEEK)) == LastAttemptOutcome.SUCCESS
    assert stored_days(conn, STOCK) == WEEK
    assert gaps(conn, STOCK) == []
    assert state(conn) == ("polygon", "success")


def test_an_absent_stock_has_a_hole_also_after_six_passes(
    conn: psycopg.Connection[Any],
) -> None:
    for _ in range(MAX_RETRY_COUNT + 1):
        outcome = store_stock(conn, STOCK, read(absent=tuple(WEEK)))
        assert outcome == LastAttemptOutcome.EMPTY
        assert gaps(conn, STOCK) == [
            (day.day, day.day, "PROVIDER_HOLE", 0) for day in WEEK
        ]


def test_the_state_row_says_how_the_newest_session_ended(
    conn: psycopg.Connection[Any],
) -> None:
    outcome = store_stock(conn, STOCK, read(FRIDAY, absent=(MONDAY,)))
    assert outcome == LastAttemptOutcome.SUCCESS
    assert state(conn) == ("polygon", "success")
    assert gaps(conn, STOCK) == [(14, 14, "PROVIDER_HOLE", 0)]


def test_an_absent_stock_whose_bar_is_stored_has_no_gap(
    conn: psycopg.Connection[Any],
) -> None:
    add_daily_bar(conn, STOCK, MONDAY)
    store_stock(conn, STOCK, read(FRIDAY, absent=(MONDAY,)))
    assert gaps(conn, STOCK) == []


@pytest.mark.parametrize("status", ["PROVIDER_HOLE", "RETRY_EXHAUSTED"])
def test_a_bar_takes_only_its_day_out_of_a_row(
    conn: psycopg.Connection[Any], status: str
) -> None:
    add_gap(conn, STOCK, MONDAY, FRIDAY, status, 3)
    store_stock(conn, STOCK, read(WEDNESDAY))
    assert gaps(conn, STOCK) == [(14, 15, status, 3), (17, 18, status, 3)]
    times = conn.execute("SELECT DISTINCT last_attempt_ts FROM data_gaps").fetchall()
    assert len(times) == 1
    assert times[0][0].astimezone(UTC).date() == EARLIER.date()


def test_an_answer_without_a_bar_takes_its_day_out_of_a_failed_row(
    conn: psycopg.Connection[Any],
) -> None:
    add_gap(conn, STOCK, MONDAY, WEDNESDAY, "FAILED_RETRYABLE", 3)
    store_stock(conn, STOCK, read(absent=(TUESDAY,)))
    assert gaps(conn, STOCK) == [
        (14, 14, "FAILED_RETRYABLE", 3),
        (15, 15, "PROVIDER_HOLE", 0),
        (16, 16, "FAILED_RETRYABLE", 3),
    ]


def test_an_owed_session_that_failed_is_a_gap_to_retry(
    conn: psycopg.Connection[Any],
) -> None:
    outcome = store_stock(
        conn, STOCK, SessionsRead({FRIDAY: {STOCK: bar()}}, failed=[THURSDAY])
    )
    assert outcome == LastAttemptOutcome.SUCCESS
    assert gaps(conn, STOCK) == [(17, 17, "FAILED_RETRYABLE", 0)]
    assert state(conn) == ("polygon", "success")


def test_a_bar_before_a_split_is_stored_in_todays_shares(
    conn: psycopg.Connection[Any],
) -> None:
    split = Split(STOCK, WEDNESDAY, Decimal(3), Decimal(2))
    store_splits(conn, STOCK, [(split, "eodhd")])
    answers = {day: {STOCK: bar(volume="101.4")} for day in (TUESDAY, WEDNESDAY)}
    store_stock(conn, STOCK, SessionsRead(answers))
    volumes = conn.execute("SELECT volume FROM daily_ohlcv ORDER BY time").fetchall()
    assert volumes == [(152,), (101,)]


def test_the_first_bar_dates_the_history_and_the_last_one_ends_it(
    conn: psycopg.Connection[Any],
) -> None:
    conn.execute(
        "UPDATE instruments SET first_data_date = NULL, delisted_at_eodhd = true"
    )
    store_stock(conn, STOCK, read(MONDAY, TUESDAY, absent=(WEDNESDAY, FRIDAY)))
    dates = conn.execute(
        "SELECT first_data_date, delisted_date FROM instruments"
    ).fetchone()
    assert dates == (MONDAY, TUESDAY)
    assert gaps(conn, STOCK) == []


def test_the_days_of_the_tickers_former_holder_are_left_out(
    conn: psycopg.Connection[Any],
) -> None:
    """Polygon files a day under the tickers of that day."""
    add_instrument(conn, f"{STOCK}_old", delisted=TUESDAY)
    store_stock(conn, STOCK, read(*WEEK))
    assert stored_days(conn, STOCK) == [WEDNESDAY, THURSDAY, FRIDAY]
    assert gaps(conn, STOCK) == []


def test_only_days_of_the_former_holder_change_nothing(
    conn: psycopg.Connection[Any],
) -> None:
    add_instrument(conn, f"{STOCK}_old1", delisted=FRIDAY)
    assert store_stock(conn, STOCK, read(*WEEK)) is LastAttemptOutcome.EMPTY
    assert stored_days(conn, STOCK) == [] and state(conn) is None


def test_a_delisted_stock_has_no_end_while_a_session_is_missing(
    conn: psycopg.Connection[Any],
) -> None:
    conn.execute(
        "UPDATE instruments SET delisted_at_eodhd = true, delisted_date = NULL"
    )
    answers = read(MONDAY, absent=(WEDNESDAY,)).answers
    store_stock(conn, STOCK, SessionsRead(answers, failed=[TUESDAY]))
    end = conn.execute("SELECT delisted_date FROM instruments").fetchone()
    assert end == (None,)
    store_stock(conn, STOCK, read(MONDAY, TUESDAY, absent=(WEDNESDAY,)))
    end = conn.execute("SELECT delisted_date FROM instruments").fetchone()
    assert end == (TUESDAY,)
