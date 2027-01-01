"""What is stored of a source's answer about one index (slice 195 D5)."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

import psycopg
import pytest
from alpaca_minutes_support import emptied_database
from index_support import add_index, closes, index_bar, yields_file
from market_day_support import WEEK, add_gap, gaps, stored_days

from manta_trading.api.polygon import DailyBar
from manta_trading.constants import BREADTH_FIRST_SESSION
from manta_trading.data.acquisition.daemon.session_work import completed_sessions
from manta_trading.data.acquisition.index_bars.answers import (
    IndexAnswer,
    IndexSourceError,
    close_only_bar,
    read_number,
    read_table,
)
from manta_trading.data.acquisition.index_bars.sources import (
    IndexSource,
    index_sources,
)
from manta_trading.data.acquisition.index_bars.store import IndexCalendar, store_index
from manta_trading.data.acquisition.state import LastAttemptOutcome

MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY = WEEK
WEEK_BEFORE = [date(2026, 12, day) for day in (7, 8, 9, 10, 11)]
VIX, TEN_YEARS, DXY, ADVN = (
    index_sources()[symbol]
    for symbol in ("VIX.INDX", "US10Y.INDX", "DXY.INDX", "ADVN.CALC")
)
HOLE = "PROVIDER_HOLE"

Conn = psycopg.Connection[Any]


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[Conn]:
    yield from emptied_database(session_migrated_db)


def calendar(conn: Conn, newest: date) -> IndexCalendar:
    night = datetime(newest.year, newest.month, newest.day, 23, tzinfo=UTC)
    sessions = completed_sessions(conn, night, BREADTH_FIRST_SESSION)
    return IndexCalendar([session.day for session in sessions])


def store(
    conn: Conn,
    source: IndexSource,
    bars: Mapping[date, DailyBar],
    newest: date = FRIDAY,
    *,
    close_only: bool = False,
    **days: tuple[date, ...],
) -> LastAttemptOutcome:
    answer = IndexAnswer(bars, close_only=close_only)
    return store_index(conn, source, answer, calendar(conn, newest), **days)


def state(conn: Conn, symbol: str) -> tuple[Any, ...] | None:
    return conn.execute(
        "SELECT provider, last_attempt_outcome FROM acquisition_state"
        " WHERE symbol = %s AND granularity = 'daily'",
        (symbol,),
    ).fetchone()


def versions(conn: Conn, symbol: str) -> dict[date, str]:
    """The transaction that last wrote each bar."""
    return dict(
        conn.execute(
            "SELECT (time AT TIME ZONE 'UTC')::date, xmin::text FROM daily_ohlcv"
            " WHERE symbol = %s",
            (symbol,),
        ).fetchall()
    )


def test_the_calendar_ends_with_the_last_completed_session(conn: Conn) -> None:
    found = calendar(conn, FRIDAY)
    assert (found.sessions[0], found.newest) == (date(2025, 1, 2), FRIDAY)
    assert found.reread == WEEK
    before_the_close = datetime(2026, 12, 18, 20, 59, tzinfo=UTC)
    sessions = completed_sessions(conn, before_the_close, MONDAY)
    assert [one.day for one in sessions] == WEEK[:-1]


def test_new_and_corrected_sessions_are_written_but_no_older_one(conn: Conn) -> None:
    before = dict.fromkeys([date(2025, 12, 17), *WEEK_BEFORE, MONDAY, TUESDAY], 20)
    add_index(conn, "VIX.INDX", "cboe", before)
    # The file has another value for every day, also for a session of last year.
    everything = {day: index_bar(21) for day in (*before, *WEEK)}
    assert store(conn, VIX, everything) is LastAttemptOutcome.SUCCESS
    stored = closes(conn, "VIX.INDX")
    assert [day for day, close in stored.items() if close == 21] == WEEK
    assert set(stored) == set(everything)
    assert state(conn, "VIX.INDX") == ("cboe", "success")
    assert gaps(conn, "VIX.INDX") == []


def test_the_same_answer_twice_writes_nothing_the_second_time(conn: Conn) -> None:
    # A test before this one may have compressed them, and then a row has no xmin.
    conn.execute("SELECT decompress_chunk(c, true) FROM show_chunks('daily_ohlcv') c")
    add_index(conn, "VIX.INDX", "cboe", {WEEK_BEFORE[-1]: 20})
    bars = {day: index_bar("20.5", day_range=1) for day in WEEK}
    store(conn, VIX, bars)
    first = versions(conn, "VIX.INDX")
    store(conn, VIX, bars)
    assert versions(conn, "VIX.INDX") == first
    store(conn, VIX, bars | {TUESDAY: index_bar(30)})
    changed = versions(conn, "VIX.INDX")
    assert [day for day in WEEK if changed[day] != first[day]] == [TUESDAY]


def test_a_bond_holiday_is_a_hole_after_the_next_yields(conn: Conn) -> None:
    _columns, rows = read_table(yields_file(2026))
    yields = {
        day: close_only_bar(value)
        for day, row in rows.items()
        if (value := read_number(row["10 yr"])) is not None
    }
    tuesday, holiday, thursday = (date(2026, 11, day) for day in (10, 11, 12))
    add_index(conn, "US10Y.INDX", "treasury", {date(2026, 11, 9): 5})
    until_then = {day: bar for day, bar in yields.items() if day <= tuesday}
    outcome = store(conn, TEN_YEARS, until_then, holiday, close_only=True)
    assert outcome is LastAttemptOutcome.EMPTY
    assert stored_days(conn, "US10Y.INDX")[-1] == tuesday
    assert gaps(conn, "US10Y.INDX") == []
    assert state(conn, "US10Y.INDX") == ("treasury", "empty")

    outcome = store(conn, TEN_YEARS, yields, thursday, close_only=True)
    assert outcome is LastAttemptOutcome.SUCCESS
    assert holiday not in stored_days(conn, "US10Y.INDX")
    assert gaps(conn, "US10Y.INDX") == [(11, 11, HOLE, 0)]
    store(conn, TEN_YEARS, yields, thursday, close_only=True)
    assert gaps(conn, "US10Y.INDX") == [(11, 11, HOLE, 0)]


def test_a_day_without_a_currency_is_a_hole_after_the_next_value(conn: Conn) -> None:
    add_index(conn, "DXY.INDX", "calculated", {WEDNESDAY: 106})
    store(conn, DXY, {}, THURSDAY, close_only=True)
    assert gaps(conn, "DXY.INDX") == []
    store(conn, DXY, {FRIDAY: index_bar(107)}, FRIDAY, close_only=True)
    assert stored_days(conn, "DXY.INDX") == [WEDNESDAY, FRIDAY]
    # Monday and Tuesday are before the index's first bar here.
    assert gaps(conn, "DXY.INDX") == [(17, 17, HOLE, 0)]


def test_a_value_that_comes_late_fills_the_hole(conn: Conn) -> None:
    add_index(conn, "DXY.INDX", "calculated", {WEDNESDAY: 106, FRIDAY: 107})
    add_gap(conn, "DXY.INDX", THURSDAY, THURSDAY, HOLE, 0)
    store(conn, DXY, {THURSDAY: index_bar(105)}, close_only=True)
    assert gaps(conn, "DXY.INDX") == []
    assert closes(conn, "DXY.INDX")[THURSDAY] == 105


def test_a_session_the_source_did_not_answer_for_is_no_hole(conn: Conn) -> None:
    add_index(conn, "ADVN.CALC", "calculated", {WEDNESDAY: 900})
    bars = {FRIDAY: index_bar(800)}
    store(conn, ADVN, bars, close_only=True, unanswered=(THURSDAY,))
    assert gaps(conn, "ADVN.CALC") == []
    # Weeks later the stock bars of that day are there.
    later = date(2026, 12, 30)
    days = {THURSDAY: index_bar(850), later: index_bar(700)}
    store(conn, ADVN, days, later, close_only=True, also=(THURSDAY,))
    assert closes(conn, "ADVN.CALC")[THURSDAY] == 850


def test_the_failed_rows_of_the_provider_before_go(conn: Conn) -> None:
    add_index(conn, "VIX.INDX", "cboe", dict.fromkeys(WEEK_BEFORE, 20))
    add_gap(conn, "VIX.INDX", MONDAY, FRIDAY, "FAILED_RETRYABLE", 3)
    store(conn, VIX, {day: index_bar(21) for day in WEEK[:3]})
    # Thursday and Friday are late, not missing.
    assert gaps(conn, "VIX.INDX") == []


def test_close_only_from_is_the_first_such_session_and_stays(conn: Conn) -> None:
    def close_only_from(symbol: str) -> date | None:
        row = conn.execute(
            "SELECT close_only_from FROM instruments WHERE symbol = %s", (symbol,)
        ).fetchone()
        assert row is not None
        return row[0]

    for symbol in ("VIX.INDX", "US10Y.INDX"):
        add_index(conn, symbol, None, dict.fromkeys(WEEK_BEFORE, 20))
    store(conn, VIX, {day: index_bar(21) for day in WEEK})
    assert close_only_from("VIX.INDX") is None
    yields = {day: index_bar(5) for day in (*WEEK_BEFORE, *WEEK)}
    store(conn, TEN_YEARS, yields, THURSDAY, close_only=True)
    # The five sessions read again reach back to the Friday before.
    assert close_only_from("US10Y.INDX") == WEEK_BEFORE[-1]
    store(conn, TEN_YEARS, yields, FRIDAY, close_only=True)
    assert close_only_from("US10Y.INDX") == WEEK_BEFORE[-1]


def test_a_new_series_starts_with_2025_and_keeps_its_zeros(conn: Conn) -> None:
    add_index(conn, "ADVN.CALC", None)
    days = calendar(conn, FRIDAY).sessions
    bars = {day: close_only_bar(Decimal(place)) for place, day in enumerate(days)}
    before = {date(2024, 12, 31): index_bar(1)}
    assert store(conn, ADVN, bars | before, close_only=True).value == "success"
    stored = closes(conn, "ADVN.CALC")
    assert list(stored) == list(days)
    assert stored[date(2025, 1, 2)] == 0
    assert state(conn, "ADVN.CALC") == ("calculated", "success")
    row = conn.execute(
        "SELECT first_data_date, close_only_from FROM instruments"
    ).fetchone()
    assert row == (date(2025, 1, 2), date(2025, 1, 2))


def test_a_zero_is_no_value_of_an_index(conn: Conn) -> None:
    add_index(conn, "VIX.INDX", "cboe", {WEDNESDAY: 20, THURSDAY: 20})
    broken = DailyBar(Decimal(0), Decimal(0), Decimal(0), Decimal(21), Decimal(0))
    store(conn, VIX, {THURSDAY: broken, FRIDAY: index_bar(21)})
    assert closes(conn, "VIX.INDX") == {WEDNESDAY: 20, THURSDAY: 20, FRIDAY: 21}


def test_an_answer_in_another_scale_is_refused(conn: Conn) -> None:
    add_index(conn, "VIX.INDX", "cboe", {WEDNESDAY: 20, THURSDAY: 20})
    a_tenth = {day: index_bar("2.1") for day in (WEDNESDAY, THURSDAY, FRIDAY)}
    with pytest.raises(IndexSourceError, match="did its scale change"):
        store(conn, VIX, a_tenth)
    assert closes(conn, "VIX.INDX") == {WEDNESDAY: 20, THURSDAY: 20}
    # One day alone is a correction.
    store(conn, VIX, {**a_tenth, THURSDAY: index_bar(20), FRIDAY: index_bar(21)})
    assert closes(conn, "VIX.INDX")[WEDNESDAY] == Decimal("2.1")


def test_an_index_that_changed_its_source_gets_the_new_name(conn: Conn) -> None:
    add_index(conn, "VIX.INDX", "polygon", {THURSDAY: 20})
    store(conn, VIX, {FRIDAY: index_bar(21)})
    assert state(conn, "VIX.INDX") == ("cboe", "success")
