"""The step that stores every index from its own source (slice 195 D5, D6)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any

import httpx
import psycopg
import pytest
from alpaca_minutes_support import add_daily_bar, emptied_database
from index_step_support import (
    FRIDAY_BEFORE,
    KEPT,
    OLD,
    FakeIndexes,
    Web,
    add_kept_indexes,
    cboe_text,
    complete,
    pages,
)
from index_support import NO_PAUSE, add_index, closes, web
from market_day_support import NIGHT, WEEK, answered, gaps, stored_days
from psycopg_pool import ConnectionPool

from manta_trading.data.acquisition.daemon.session_work import mark_answered
from manta_trading.data.acquisition.index_bars.index_step import (
    CUTOVER_SCRIPT,
    IndexesNotCutOverError,
    IndexStepError,
    run_index_step,
)

MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY = WEEK
HOLE = "PROVIDER_HOLE"

Conn = psycopg.Connection[Any]


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[Conn]:
    for one in emptied_database(session_migrated_db):
        add_kept_indexes(one)
        yield one


@pytest.fixture
def pool(session_migrated_db: str) -> Iterator[ConnectionPool]:
    with ConnectionPool(session_migrated_db, min_size=1, max_size=2) as opened:
        yield opened


def run(
    pool: ConnectionPool,
    polygon: FakeIndexes | None = None,
    web_pages: Web | None = None,
    *,
    now: datetime = NIGHT,
    stop_after: int | None = None,
) -> None:
    calls = 0

    def should_continue() -> bool:
        nonlocal calls
        calls += 1
        return stop_after is None or calls <= stop_after

    run_index_step(
        pool,
        polygon or FakeIndexes(),
        now=now,
        sources=KEPT,
        should_continue=should_continue,
        transport=httpx.MockTransport(web(web_pages or pages())),
        policy=NO_PAUSE,
    )


def test_every_source_is_stored(conn: Conn, pool: ConnectionPool) -> None:
    polygon = FakeIndexes()
    run(pool, polygon)
    assert complete(conn) == set(KEPT)
    assert closes(conn, "NDX.INDX")[FRIDAY] == 21
    assert closes(conn, "DJI.INDX")[FRIDAY] == 2100
    assert closes(conn, "DXY.INDX")[FRIDAY] == Decimal("50.1435")
    assert closes(conn, "ADVN.CALC") == dict.fromkeys(WEEK, 1)
    providers = conn.execute(
        "SELECT symbol, provider FROM acquisition_state WHERE symbol = ANY(%s)",
        (list(KEPT),),
    ).fetchall()
    assert dict(providers) == {one: str(KEPT[one].provider) for one in KEPT}
    assert sorted(polygon.asked) == sorted(
        (what, day) for what in ("indexes", "currencies") for day in WEEK
    )


def test_a_broken_file_costs_only_its_index(conn: Conn, pool: ConnectionPool) -> None:
    conn.execute(
        "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume)"
        " SELECT day, 'VIX.INDX', 22, 22, 22, 22, 0"
        " FROM generate_series('2026-12-14Z'::timestamptz, '2026-12-18Z', '1 day') day"
    )
    file = cboe_text("VIX", [FRIDAY_BEFORE, *WEEK[:-2]])
    with pytest.raises(IndexStepError, match="VIX.INDX: VIX ends on 2026-12-16"):
        run(pool, web_pages=pages(VIX=file))
    assert closes(conn, "VIX.INDX") == OLD | dict.fromkeys(WEEK, 22)
    assert complete(conn) == set(KEPT)


@pytest.mark.parametrize(
    "page", ["<html></html>", "DATE,OPEN\n12/18/2026,1", httpx.Response(403)]
)
def test_an_unusable_file_costs_only_its_indexes(
    conn: Conn, pool: ConnectionPool, page: str | httpx.Response
) -> None:
    with pytest.raises(IndexStepError) as caught:
        run(pool, web_pages=pages(DJX=page))
    assert "DJI.INDX" in str(caught.value) and "DJX.INDX" in str(caught.value)
    assert complete(conn) == set(KEPT) - {"DJI.INDX", "DJX.INDX"}


def test_a_file_one_session_behind_is_late_and_no_error(
    conn: Conn, pool: ConnectionPool
) -> None:
    run(pool, web_pages=pages(VIX=cboe_text("VIX", WEEK[:-1])))
    assert stored_days(conn, "VIX.INDX")[-1] == THURSDAY
    assert gaps(conn, "VIX.INDX") == []


@pytest.mark.parametrize(
    ("down", "without"),
    [
        (("VIX", "DJX"), {"VIX.INDX", "DJX.INDX", "DJI.INDX"}),
        (("yields",), {"US10Y.INDX"}),
    ],
)
def test_a_source_that_does_not_answer_costs_only_its_own(
    conn: Conn, pool: ConnectionPool, down: tuple[str, ...], without: set[str]
) -> None:
    dead = dict.fromkeys(down, httpx.ConnectError("refused"))
    with pytest.raises(IndexStepError, match="no answer from https"):
        run(pool, web_pages=pages(**dead))
    assert complete(conn) == set(KEPT) - without


def test_after_a_refused_session_no_later_one_is_stored(
    conn: Conn, pool: ConnectionPool
) -> None:
    with pytest.raises(IndexStepError, match="Polygon: Polygon answered 403"):
        run(pool, FakeIndexes(refused=[WEDNESDAY]))
    assert stored_days(conn, "NDX.INDX") == [FRIDAY_BEFORE, MONDAY, TUESDAY]
    assert gaps(conn, "NDX.INDX") == []
    assert complete(conn) == set(KEPT) - {"NDX.INDX", "SOX.INDX", "DXY.INDX"}
    run(pool)
    assert complete(conn) == set(KEPT)


def test_a_session_polygon_never_answers_is_given_up(
    conn: Conn, pool: ConnectionPool
) -> None:
    """Otherwise it would keep out every later one."""
    later = NIGHT + timedelta(days=5)  # Wednesday's session is a week old by then
    with pytest.raises(IndexStepError, match="Polygon: Polygon answered 403"):
        run(pool, FakeIndexes(refused=[WEDNESDAY]), now=later)
    assert {THURSDAY, FRIDAY} <= set(stored_days(conn, "NDX.INDX"))
    assert gaps(conn, "NDX.INDX") == [(16, 16, HOLE, 0)]
    assert gaps(conn, "DXY.INDX") == [(16, 16, HOLE, 0)]


def test_an_index_added_later_has_no_holes_for_sessions_nobody_read(
    conn: Conn, pool: ConnectionPool
) -> None:
    conn.execute("DELETE FROM daily_ohlcv WHERE symbol = 'SOX.INDX'")
    run(pool)
    assert stored_days(conn, "SOX.INDX") == WEEK
    assert gaps(conn, "SOX.INDX") == []


def test_a_refused_correction_does_not_stop_the_newest_session(
    conn: Conn, pool: ConnectionPool
) -> None:
    run(pool, now=NIGHT - timedelta(days=1))
    with pytest.raises(IndexStepError):
        run(pool, FakeIndexes(refused=[TUESDAY]))
    assert complete(conn) == set(KEPT)
    assert gaps(conn, "NDX.INDX") == []


def test_what_polygon_leaves_out_is_a_hole_once_it_is_back(
    conn: Conn, pool: ConnectionPool
) -> None:
    missing = {WEDNESDAY: ["SOX", "USDSEK"], FRIDAY: ["SOX"]}
    run(pool, FakeIndexes(missing=missing))
    assert gaps(conn, "SOX.INDX") == [(16, 16, HOLE, 0)]
    assert stored_days(conn, "SOX.INDX")[-1] == THURSDAY
    assert gaps(conn, "DXY.INDX") == [(16, 16, HOLE, 0)]
    assert gaps(conn, "NDX.INDX") == []


def test_an_unpublished_session_is_late(conn: Conn, pool: ConnectionPool) -> None:
    run(pool, FakeIndexes(unpublished=[FRIDAY]))
    assert stored_days(conn, "NDX.INDX")[-1] == THURSDAY
    assert "US10Y.INDX" in complete(conn)


def test_an_index_gone_from_its_source_does_not_cost_calls(
    conn: Conn, pool: ConnectionPool
) -> None:
    conn.execute("DELETE FROM daily_ohlcv WHERE symbol = 'SOX.INDX'")
    add_daily_bar(conn, "SOX.INDX", date(2026, 3, 2))
    polygon = FakeIndexes(missing=dict.fromkeys(WEEK, ["SOX"]))
    run(pool, polygon)
    assert [day for what, day in polygon.asked if what == "indexes"] == WEEK
    assert complete(conn) == set(KEPT) - {"SOX.INDX"}


def test_a_corrected_stock_bar_changes_the_breadth_of_its_day(
    conn: Conn, pool: ConnectionPool
) -> None:
    run(pool)
    assert closes(conn, "DECN.CALC")[THURSDAY] == 1
    conn.execute(
        "UPDATE daily_ohlcv SET close = 40 WHERE symbol = 'UPP'"
        " AND time = '2026-12-17Z'"
    )
    run(pool)
    assert closes(conn, "ADVN.CALC")[THURSDAY] == 0
    assert closes(conn, "DECN.CALC")[THURSDAY] == 2
    assert closes(conn, "ADVN.CALC")[WEDNESDAY] == 1


def test_breadth_of_a_day_whose_stocks_come_late(
    conn: Conn, pool: ConnectionPool
) -> None:
    conn.execute("DELETE FROM daily_session_reads WHERE session_date = %s", (TUESDAY,))
    run(pool)
    assert stored_days(conn, "ADVN.CALC") == [MONDAY, THURSDAY, FRIDAY]
    assert gaps(conn, "ADVN.CALC") == []
    mark_answered(conn, [TUESDAY])
    # By then the day is not among the sessions read again.
    run(pool, now=NIGHT + timedelta(days=11))
    assert set(WEEK) <= set(stored_days(conn, "ADVN.CALC"))
    assert TUESDAY in answered(conn)


def test_killed_between_two_indexes_and_run_again(
    conn: Conn, pool: ConnectionPool
) -> None:
    run(pool, stop_after=8)
    done = complete(conn)
    assert set() < done < set(KEPT)
    run(pool)
    assert complete(conn) == set(KEPT)
    twice = conn.execute(
        "SELECT symbol FROM daily_ohlcv GROUP BY symbol, time HAVING count(*) > 1"
    ).fetchall()
    assert twice == []


def test_an_index_without_an_instrument_is_named(
    conn: Conn, pool: ConnectionPool
) -> None:
    for table in ("instruments", "acquisition_state", "daily_ohlcv"):
        conn.execute(f"DELETE FROM {table} WHERE symbol = 'VIX.INDX'")
    with pytest.raises(IndexStepError, match="no instrument has the symbol VIX.INDX"):
        run(pool)
    assert complete(conn) == set(KEPT) - {"VIX.INDX"}


def test_before_the_cutover_nothing_is_read_or_written(
    conn: Conn, pool: ConnectionPool
) -> None:
    conn.execute(
        "UPDATE acquisition_state SET provider = 'eodhd' WHERE symbol = 'VIX.INDX'"
    )
    polygon = FakeIndexes()
    with pytest.raises(IndexesNotCutOverError, match=CUTOVER_SCRIPT):
        run(pool, polygon, {})
    assert polygon.asked == []
    assert complete(conn) == set()


def test_an_ended_index_may_stay_with_eodhd(conn: Conn, pool: ConnectionPool) -> None:
    add_index(conn, "MOVE.INDX", "eodhd", OLD)
    run(pool)
    assert complete(conn) == set(KEPT)
    assert stored_days(conn, "MOVE.INDX") == [FRIDAY_BEFORE]


def test_without_a_calendar_there_is_nothing_to_do(
    conn: Conn, pool: ConnectionPool
) -> None:
    polygon = FakeIndexes()
    run(pool, polygon, now=datetime(2024, 1, 1, tzinfo=UTC))
    assert polygon.asked == []
