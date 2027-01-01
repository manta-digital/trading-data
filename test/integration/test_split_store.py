"""``split_store``: a change of splits rescales the stored volume (195 D3)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any

import psycopg
import pytest
from alpaca_minutes_support import add_daily_bar, add_instrument, emptied_database

from manta_trading.data.adjustment import split_store
from manta_trading.data.adjustment.ingest import upsert_splits
from manta_trading.data.adjustment.k_factor import Split
from manta_trading.data.adjustment.split_store import (
    SplitChanges,
    new_york_today,
    store_splits,
)
from manta_trading.data.quality.minute_volume import read_daily_volume

SYMBOL = "AAA"
EX_DATE = date(2024, 6, 10)
DAYS = {
    date(2009, 3, 2): 4_000,  # before 2016, where the price check does not reach
    date(2024, 6, 7): 1_237,
    EX_DATE: 5_000,
    date(2024, 6, 11): 6_001,
}


@pytest.fixture
def conn(provisioned_roles: tuple[str, str]) -> Iterator[psycopg.Connection[Any]]:
    for one in emptied_database(provisioned_roles[0]):
        one.execute("DELETE FROM splits")
        add_instrument(one, SYMBOL)
        for day, volume in DAYS.items():
            add_daily_bar(one, SYMBOL, day, volume=volume)
        yield one
        one.execute("DELETE FROM splits")


def split(to: int, from_: int = 1, day: date = EX_DATE) -> Split:
    return Split(SYMBOL, day, Decimal(to), Decimal(from_))


def store(
    conn: psycopg.Connection[Any], *splits: Split, removed: tuple[date, ...] = ()
) -> SplitChanges:
    return store_splits(conn, SYMBOL, [(one, "eodhd") for one in splits], removed)


def volumes(conn: psycopg.Connection[Any]) -> list[int]:
    rows = conn.execute(
        "SELECT volume FROM daily_ohlcv WHERE symbol = %s ORDER BY time", (SYMBOL,)
    ).fetchall()
    return [row[0] for row in rows]


def ratios(conn: psycopg.Connection[Any]) -> list[tuple[int, int, str]]:
    rows = conn.execute(
        "SELECT ratio_to::int, ratio_from::int, source FROM splits ORDER BY ex_date"
    ).fetchall()
    return list(rows)


def test_a_split_added_repeated_corrected_and_removed(
    conn: psycopg.Connection[Any],
) -> None:
    assert store(conn, split(4)) == SplitChanges(added=1)
    assert volumes(conn) == [16_000, 4_948, 5_000, 6_001]
    assert store(conn, split(4)) == SplitChanges(rewritten=1)
    assert volumes(conn) == [16_000, 4_948, 5_000, 6_001]
    assert store(conn, split(2)) == SplitChanges(rewritten=1)
    assert volumes(conn) == [8_000, 2_474, 5_000, 6_001]
    assert ratios(conn) == [(2, 1, "eodhd")]
    assert store(conn, removed=(EX_DATE,)) == SplitChanges(removed=1)
    assert volumes(conn) == list(DAYS.values())
    assert ratios(conn) == []


def test_a_reverse_split_added_and_removed_is_off_by_the_rounding_only(
    conn: psycopg.Connection[Any],
) -> None:
    store(conn, split(1, 20))
    assert volumes(conn) == [200, 62, 5_000, 6_001]  # 1,237 / 20 = 61.85
    store(conn, removed=(EX_DATE,))
    after = volumes(conn)
    assert abs(after[1] - 1_237) <= 20 / 2
    assert [after[0], *after[2:]] == [4_000, 5_000, 6_001]


def test_compressed_bars_are_rescaled(conn: psycopg.Connection[Any]) -> None:
    conn.execute(
        "SELECT compress_chunk(chunk, if_not_compressed => true)"
        " FROM show_chunks('daily_ohlcv') AS chunk"
    )
    store(conn, split(4))
    assert volumes(conn) == [16_000, 4_948, 5_000, 6_001]


def test_an_error_after_the_split_is_written_leaves_everything(
    conn: psycopg.Connection[Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    write = split_store._upsert

    def write_and_fail(*args: Any) -> None:
        write(*args)
        raise RuntimeError("the connection broke")

    monkeypatch.setattr(split_store, "_upsert", write_and_fail)
    with pytest.raises(RuntimeError, match="broke"):
        store(conn, split(4))
    assert volumes(conn) == list(DAYS.values())
    assert ratios(conn) == []


def test_an_announced_split_is_refused_and_left_out_by_the_writer_of_lists(
    conn: psycopg.Connection[Any], provisioned_roles: tuple[str, str]
) -> None:
    announced = split(2, day=new_york_today() + timedelta(days=1))
    with pytest.raises(ValueError, match="ex-date has not come"):
        store(conn, split(4), announced)
    assert ratios(conn) == []
    assert upsert_splits(provisioned_roles[0], [announced, split(4)]) == (1, 0)
    assert ratios(conn) == [(4, 1, "eodhd")]
    assert volumes(conn) == [16_000, 4_948, 5_000, 6_001]


def test_a_split_of_another_symbol_is_refused(conn: psycopg.Connection[Any]) -> None:
    with pytest.raises(ValueError, match="not a split of BBB"):
        store_splits(conn, "BBB", [(split(4), "eodhd")])


def test_a_later_split_does_not_change_what_a_session_traded(
    conn: psycopg.Connection[Any],
) -> None:
    """The minute volume rule compares minutes with the volume as traded."""
    session, today = date(2024, 6, 7), datetime.now(UTC).date()
    before = read_daily_volume(conn, SYMBOL, session, today=today)
    store(conn, split(4))
    assert read_daily_volume(conn, SYMBOL, session, today=today) == before == 1_237
