"""``move_history`` on the bar and link tables, as the application role (176 D3)."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, date, datetime, timedelta
from typing import Any

import psycopg
import pytest
from rollup_move_support import (
    CUTOFF_DAY,
    CUTOFF_INSTANT,
    MovedTicker,
    bar_rows,
    daily_time,
    seed_bars,
    twin_row,
)

from manta_trading.constants import CycleGranularity
from manta_trading.data.locking import advisory_lock, minute_publish_lock
from manta_trading.data.universe.move_history import (
    MoveKind,
    MoveLockUnavailableError,
    TickerMove,
    move_history,
)

DAILY, MINUTE = "daily_ohlcv", "minute_ohlcv"


def rename_move(ticker: MovedTicker) -> TickerMove:
    return TickerMove(
        ticker.old, ticker.new, None, MoveKind.RENAME, twin_row(ticker.new)
    )


def split_move(ticker: MovedTicker) -> TickerMove:
    return TickerMove(
        ticker.old, ticker.new, CUTOFF_DAY, MoveKind.SPLIT, twin_row(ticker.new)
    )


def count(conn: psycopg.Connection[Any], table: str, symbol: str) -> int:
    row = conn.execute(
        f"SELECT count(*) FROM {table} WHERE symbol = %s",  # noqa: S608
        (symbol,),
    ).fetchone()
    assert row is not None
    return int(row[0])


def test_rename_moves_every_bar_and_the_link_rows(
    app_conn: psycopg.Connection[Any], moved_ticker: MovedTicker
) -> None:
    old, new = moved_ticker.old, moved_ticker.new
    before = {t: bar_rows(app_conn, t, old) for t in (DAILY, MINUTE)}
    assert all(before.values())

    report = move_history(app_conn, rename_move(moved_ticker))

    for table, rows in before.items():
        assert bar_rows(app_conn, table, new) == rows
        assert bar_rows(app_conn, table, old) == []
        assert report.table_rows[table] == len(rows)
    for table in ("acquisition_state", "data_gaps"):
        assert count(app_conn, table, new) > 0
        assert count(app_conn, table, old) == 0


def test_split_moves_bars_through_the_cutoff_and_keeps_the_rest(
    app_conn: psycopg.Connection[Any],
    provisioned_roles: tuple[str, str],
    moved_ticker: MovedTicker,
) -> None:
    """Daily at 00:00 UTC on the cutoff date moves (session zone America/Denver)
    and the next weekday's stays; minute bars through the cutoff day and the
    winter post-market bar at 00:30 UTC the next day move, 05:30 UTC does not."""
    old, new = moved_ticker.old, moved_ticker.new
    with psycopg.connect(provisioned_roles[0], autocommit=True) as admin:
        seed_bars(
            admin,
            old,
            [],
            [
                datetime(2015, 2, 13, 16, 0, tzinfo=UTC),
                datetime(2015, 2, 14, 5, 30, tzinfo=UTC),
            ],
        )
    assert app_conn.execute("SHOW timezone").fetchone() == ("America/Denver",)
    daily_before = bar_rows(app_conn, DAILY, old)
    minute_before = bar_rows(app_conn, MINUTE, old)

    move_history(app_conn, split_move(moved_ticker))

    assert bar_rows(app_conn, DAILY, new) == [
        r for r in daily_before if r[0] <= daily_time(CUTOFF_DAY)
    ]
    assert daily_time(CUTOFF_DAY) in [r[0] for r in bar_rows(app_conn, DAILY, new)]
    assert [r[0] for r in bar_rows(app_conn, DAILY, old)][0] == daily_time(
        date(2015, 2, 16)
    )
    moved_minutes = [r[0] for r in bar_rows(app_conn, MINUTE, new)]
    assert moved_minutes == [r[0] for r in minute_before if r[0] < CUTOFF_INSTANT]
    assert datetime(2015, 2, 14, 0, 30, tzinfo=UTC) in moved_minutes
    assert datetime(2015, 2, 13, 16, 0, tzinfo=UTC) in moved_minutes
    assert datetime(2015, 2, 14, 5, 30, tzinfo=UTC) in [
        r[0] for r in bar_rows(app_conn, MINUTE, old)
    ]


@contextmanager
def lock_held_elsewhere(url: str, symbol: str, granularity: str) -> Iterator[None]:
    """Another connection holding the daemon's own ``advisory_lock``."""
    with psycopg.connect(url) as other:
        with other.transaction():
            with advisory_lock(other, symbol, granularity):
                yield


@pytest.mark.parametrize("which", ["old", "new"])
@pytest.mark.parametrize("granularity", list(CycleGranularity))
def test_a_lock_held_elsewhere_rolls_back_and_a_later_call_moves(
    app_conn: psycopg.Connection[Any],
    moved_ticker: MovedTicker,
    which: str,
    granularity: CycleGranularity,
) -> None:
    symbol = getattr(moved_ticker, which)
    before = bar_rows(app_conn, DAILY, moved_ticker.old)
    with lock_held_elsewhere(moved_ticker.db_url, symbol, str(granularity)):
        with pytest.raises(MoveLockUnavailableError):
            move_history(app_conn, rename_move(moved_ticker))
    assert bar_rows(app_conn, DAILY, moved_ticker.old) == before
    assert bar_rows(app_conn, DAILY, moved_ticker.new) == []

    move_history(app_conn, rename_move(moved_ticker))

    assert bar_rows(app_conn, DAILY, moved_ticker.new) == before


def test_a_move_during_a_minute_publish_stays_pending(
    app_conn: psycopg.Connection[Any], moved_ticker: MovedTicker
) -> None:
    before = bar_rows(app_conn, MINUTE, moved_ticker.old)
    with psycopg.connect(moved_ticker.db_url) as publisher:
        minute_publish_lock(publisher)
        with pytest.raises(MoveLockUnavailableError):
            move_history(app_conn, rename_move(moved_ticker))
    assert bar_rows(app_conn, MINUTE, moved_ticker.old) == before

    move_history(app_conn, rename_move(moved_ticker))

    assert bar_rows(app_conn, MINUTE, moved_ticker.new) == before


def test_the_single_lock_assertion_does_not_fire(
    app_conn: psycopg.Connection[Any],
    moved_ticker: MovedTicker,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("manta_trading.data.locking._DAEMON_LOCK_ASSERTIONS", True)

    move_history(app_conn, rename_move(moved_ticker))  # no AssertionError


def test_a_unique_violation_rolls_the_whole_move_back(
    app_conn: psycopg.Connection[Any],
    provisioned_roles: tuple[str, str],
    moved_ticker: MovedTicker,
) -> None:
    old, new = moved_ticker.old, moved_ticker.new
    with psycopg.connect(provisioned_roles[0], autocommit=True) as admin:
        # The twin already has a minute bar at a time the old symbol has one.
        seed_bars(admin, new, [], [datetime(2015, 2, 17, 15, 0, tzinfo=UTC)])
    before = {t: count(app_conn, t, old) for t in (DAILY, MINUTE, "data_gaps")}

    with pytest.raises(psycopg.errors.UniqueViolation):
        move_history(app_conn, rename_move(moved_ticker))

    assert {t: count(app_conn, t, old) for t in before} == before
    assert count(app_conn, DAILY, new) == 0
    assert count(app_conn, "data_gaps", new) == 0


def test_a_statement_reaching_the_timeout_rolls_back(
    app_conn: psycopg.Connection[Any],
    provisioned_roles: tuple[str, str],
    moved_ticker: MovedTicker,
) -> None:
    old, new = moved_ticker.old, moved_ticker.new
    before = count(app_conn, DAILY, old)
    with psycopg.connect(provisioned_roles[0]) as admin:
        # The first table updates; the next statement waits on this lock.
        admin.execute("LOCK TABLE splits IN ACCESS EXCLUSIVE MODE")
        with pytest.raises(psycopg.errors.QueryCanceled):
            move_history(
                app_conn,
                rename_move(moved_ticker),
                statement_timeout=timedelta(milliseconds=300),
            )
        admin.rollback()

    assert count(app_conn, DAILY, old) == before
    assert count(app_conn, DAILY, new) == 0
