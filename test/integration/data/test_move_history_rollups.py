"""``move_history``: rollups, pending buckets, ``instruments`` and gaps (176 D3, D4)."""

from __future__ import annotations

from datetime import date
from typing import Any

import psycopg
import pytest
from rollup_move_support import (
    CUTOFF_DAY,
    MovedTicker,
    daily_time,
    refresh_all_views,
    seed_bars,
    twin_row,
    view_rows,
)

from manta_trading.constants import SYMBOL_KEYED_ROLLUP_VIEWS
from manta_trading.data.universe.move_history import (
    MoveKind,
    TickerMove,
    move_history,
)
from manta_trading.data.universe.rollup_pending import clear_refreshed_pending


def rename_move(ticker: MovedTicker) -> TickerMove:
    return TickerMove(
        ticker.old, ticker.new, None, MoveKind.RENAME, twin_row(ticker.new)
    )


def split_move(ticker: MovedTicker) -> TickerMove:
    return TickerMove(
        ticker.old, ticker.new, CUTOFF_DAY, MoveKind.SPLIT, twin_row(ticker.new)
    )


def all_rows(conn: psycopg.Connection[Any], symbol: str) -> dict[str, list[Any]]:
    return {v: view_rows(conn, v, symbol) for v in SYMBOL_KEYED_ROLLUP_VIEWS}


def gaps(conn: psycopg.Connection[Any], symbol: str) -> list[tuple[str, date, date]]:
    rows = conn.execute(
        "SELECT granularity, (gap_start AT TIME ZONE 'UTC')::date, "
        "(gap_end AT TIME ZONE 'UTC')::date FROM data_gaps "
        "WHERE symbol = %s ORDER BY granularity, gap_start",
        (symbol,),
    ).fetchall()
    return [(g, s, e) for g, s, e in rows]


def instrument(conn: psycopg.Connection[Any], symbol: str) -> dict[str, Any] | None:
    cur = conn.execute(
        "SELECT instrument_id, canonical_id, delisted_at_eodhd, delisted_date, "
        "first_listing_date, first_data_date, name FROM instruments "
        "WHERE symbol = %s",
        (symbol,),
    )
    row = cur.fetchone()
    assert cur.description is not None
    if row is None:
        return None
    return dict(zip([c.name for c in cur.description], row, strict=True))


def test_rename_moves_all_nine_views_and_the_instrument_row(
    app_conn: psycopg.Connection[Any], moved_ticker: MovedTicker
) -> None:
    old, new = moved_ticker.old, moved_ticker.new
    before = all_rows(app_conn, old)
    row_before = instrument(app_conn, old)
    assert row_before is not None and not row_before["delisted_at_eodhd"]

    report = move_history(app_conn, rename_move(moved_ticker))

    assert all_rows(app_conn, new) == before
    assert all_rows(app_conn, old) == {v: [] for v in SYMBOL_KEYED_ROLLUP_VIEWS}
    assert report.view_rows == {v: len(r) for v, r in before.items()}
    assert report.pending == []
    renamed = instrument(app_conn, new)
    assert renamed is not None
    assert renamed["instrument_id"] == row_before["instrument_id"]
    assert renamed["canonical_id"] == f"{new}.US"
    assert renamed["delisted_at_eodhd"] is True
    assert renamed["delisted_date"] is None
    assert instrument(app_conn, old) is None
    states = app_conn.execute(
        "SELECT granularity FROM acquisition_state WHERE symbol = %s ORDER BY 1",
        (new,),
    ).fetchall()
    assert states == [("daily",), ("minute",)]


def test_split_moves_the_instrument_row_state_and_gaps(
    app_conn: psycopg.Connection[Any],
    provisioned_roles: tuple[str, str],
    moved_ticker: MovedTicker,
) -> None:
    """The cutoff is 2015-02-13 and the current holder's first bar 2015-03-02:
    a gap before the cutoff moves, one between is deleted, one spanning the new
    start begins at it."""
    old, new = moved_ticker.old, moved_ticker.new
    with psycopg.connect(provisioned_roles[0], autocommit=True) as admin:
        admin.execute(
            "DELETE FROM daily_ohlcv WHERE symbol = %s AND time >= %s AND time < %s",
            (old, daily_time(date(2015, 2, 14)), daily_time(date(2015, 3, 2))),
        )

    move_history(app_conn, split_move(moved_ticker))

    twin = instrument(app_conn, new)
    assert twin is not None
    assert twin["canonical_id"] == f"{new}.US"
    assert twin["delisted_at_eodhd"] is True
    assert twin["name"] == f"{new} Old Co"
    current = instrument(app_conn, old)
    assert current is not None
    assert current["first_data_date"] == date(2015, 3, 2)
    assert current["first_listing_date"] is None
    assert not current["delisted_at_eodhd"]
    assert gaps(app_conn, new) == [
        ("daily", date(2015, 1, 12), date(2015, 1, 14)),
        ("minute", date(2015, 2, 10), date(2015, 2, 11)),
    ]
    assert gaps(app_conn, old) == [("daily", date(2015, 3, 2), date(2015, 3, 4))]
    # A split leaves the old company's fetch state where the current holder is.
    assert app_conn.execute(
        "SELECT count(*) FROM acquisition_state WHERE symbol = %s", (old,)
    ).fetchone() == (2,)
    assert app_conn.execute(
        "SELECT count(*) FROM acquisition_state WHERE symbol = %s", (new,)
    ).fetchone() == (0,)


def test_split_leaves_the_cutoff_buckets_until_they_are_refreshed(
    app_conn: psycopg.Connection[Any],
    provisioned_roles: tuple[str, str],
    moved_ticker: MovedTicker,
) -> None:
    """Cutoff and the current holder's first bar share a quarter: that row stays
    under the ticker, a pending row is written, and a refresh of the bucket plus
    the delete rule leaves each symbol's row holding only its own bars."""
    old, new = moved_ticker.old, moved_ticker.new
    report = move_history(app_conn, split_move(moved_ticker))

    pending = {p.view_name: p for p in report.pending}
    assert set(pending) == {
        "daily_weekly_ohlcv",
        "daily_monthly_ohlcv",
        "daily_quarterly_ohlcv",
        "daily_coverage",
        "minute_coverage",
    }
    quarterly = view_rows(app_conn, "daily_quarterly_ohlcv", old)
    assert (
        len(quarterly) == 1 and view_rows(app_conn, "daily_quarterly_ohlcv", new) == []
    )
    mine = [p for p in clear_refreshed_pending(app_conn) if p.new_symbol == new]
    assert {p.view_name for p in mine} == set(pending)

    with psycopg.connect(provisioned_roles[0], autocommit=True) as admin:
        for p in mine:
            admin.execute(
                f"CALL refresh_continuous_aggregate('{p.view_name}', %s, %s)",  # noqa: S608
                (p.bucket_start, p.bucket_end),
            )
    assert [p for p in clear_refreshed_pending(app_conn) if p.new_symbol == new] == []

    # day_count is the last column of the quarterly row.
    (old_row,) = view_rows(app_conn, "daily_quarterly_ohlcv", old)
    (new_row,) = view_rows(app_conn, "daily_quarterly_ohlcv", new)
    expected = {
        new: app_conn.execute(
            "SELECT count(*) FROM daily_ohlcv WHERE symbol = %s", (new,)
        ).fetchone(),
        old: app_conn.execute(
            "SELECT count(*) FROM daily_ohlcv WHERE symbol = %s", (old,)
        ).fetchone(),
    }
    assert (new_row[-1],) == expected[new]
    assert (old_row[-1],) == expected[old]


def test_a_raising_rollup_rename_rolls_the_whole_move_back(
    app_conn: psycopg.Connection[Any],
    provisioned_roles: tuple[str, str],
    moved_ticker: MovedTicker,
) -> None:
    old, new = moved_ticker.old, moved_ticker.new
    with psycopg.connect(provisioned_roles[0], autocommit=True) as admin:
        seed_bars(admin, new, [date(2015, 1, 10)], [])
        refresh_all_views(admin)
    before = all_rows(app_conn, old)

    with pytest.raises(psycopg.errors.RaiseException, match="already has rows"):
        move_history(app_conn, rename_move(moved_ticker))

    assert all_rows(app_conn, old) == before
    row = instrument(app_conn, old)
    assert row is not None and not row["delisted_at_eodhd"]
    assert gaps(app_conn, new) == []
    assert app_conn.execute(
        "SELECT count(*) FROM daily_ohlcv WHERE symbol = %s", (new,)
    ).fetchone() == (1,)
