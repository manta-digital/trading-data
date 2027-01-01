"""The symbol-list update against a throwaway database, EODHD mocked at the HTTP
boundary: moves and step 2 (slice 176 task 10.4)."""

from __future__ import annotations

from collections.abc import Iterator
from decimal import Decimal
from typing import Any

import psycopg
import pytest
from eodhd_support import FakeEodhd
from symbol_list_support import (
    LAST,
    NEW_BARS,
    OLD_BARS,
    FakeSource,
    bar_count,
    instrument,
    listed,
    rows,
    run,
    seed_bystanders,
    seed_row,
    serve_twin,
    snapshot,
)

from manta_trading.data.acquisition.pass_runs import PassRunOutcome
from manta_trading.data.acquisition.symbols import iter_active_instruments
from manta_trading.data.universe.move_history import MoveKind


@pytest.fixture
def conn(migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    with psycopg.connect(migrated_db, autocommit=True) as connection:
        yield connection


@pytest.fixture
def eodhd() -> FakeEodhd:
    return FakeEodhd()


def _count(conn: psycopg.Connection[Any]) -> int:
    """The stocks; the breadth series are there from the start."""
    query = "SELECT count(*) FROM instruments WHERE eodhd_type <> 'INDEX'"
    return int(rows(conn, query)[0][0])


@pytest.mark.parametrize("delisted_here", [True, False])
def test_listed_ticker_with_a_matching_twin_is_renamed_and_a_new_row_added(
    migrated_db: str,
    conn: psycopg.Connection[Any],
    eodhd: FakeEodhd,
    delisted_here: bool,
) -> None:
    seed_row(conn, "ANT", delisted=delisted_here, bars=OLD_BARS, name="Anteon")
    serve_twin(eodhd, "ANT_old", OLD_BARS)
    source = FakeSource(
        [listed("ANT", "Anthropic")], [listed("ANT_old", "Anteon International Corp")]
    )
    before = _count(conn)

    report = run(migrated_db, source, eodhd)

    assert report.outcome is PassRunOutcome.COMPLETE
    assert [(m.ticker, m.twin, m.kind) for m in report.moves] == [
        ("ANT", "ANT_old", MoveKind.RENAME)
    ]
    assert instrument(conn, "ANT_old")[0] is True  # type: ignore[index]
    assert bar_count(conn, "ANT_old") == len(OLD_BARS)
    new = instrument(conn, "ANT")
    assert new == (False, None, "Anthropic")  # a new active row, no history yet
    assert bar_count(conn, "ANT") == 0
    assert _count(conn) >= before


def test_in_neither_list_with_a_matching_twin_is_renamed_without_a_new_row(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    seed_row(conn, "ANT", bars=OLD_BARS)
    serve_twin(eodhd, "ANT_old", OLD_BARS)
    source = FakeSource([listed("AAA")], [listed("ANT_old")])
    seed_bystanders(conn, source)

    run(migrated_db, source, eodhd)

    assert instrument(conn, "ANT") is None
    assert instrument(conn, "ANT_old") is not None
    assert bar_count(conn, "ANT_old") == len(OLD_BARS)


def test_company_renamed_at_eodhd_inserts_the_new_code_and_marks_the_old_row(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    seed_row(conn, "OLDCO", bars=OLD_BARS)
    source = FakeSource([listed("NEWCO")])
    seed_bystanders(conn, source)

    report = run(migrated_db, source, eodhd)

    assert report.moves == []
    assert instrument(conn, "NEWCO") is not None
    old = instrument(conn, "OLDCO")
    assert old is not None and old[0] is True and old[1] == LAST  # in neither list
    assert bar_count(conn, "OLDCO") == len(OLD_BARS)  # keeps its bars
    assert eodhd.calls == []


def test_twin_ending_before_our_newest_bars_is_a_split(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    seed_row(conn, "ANT", bars={**OLD_BARS, **NEW_BARS})
    serve_twin(eodhd, "ANT_old", OLD_BARS)
    source = FakeSource([listed("ANT", "Anthropic")], [listed("ANT_old", "Anteon")])

    report = run(migrated_db, source, eodhd)

    assert [m.kind for m in report.moves] == [MoveKind.SPLIT]
    assert bar_count(conn, "ANT_old") == len(OLD_BARS)
    assert bar_count(conn, "ANT") == len(NEW_BARS)
    twin = instrument(conn, "ANT_old")
    assert twin is not None and twin[0] is True
    assert instrument(conn, "ANT") is not None


def test_empty_instruments_takes_the_whole_universe_and_the_guard_is_silent(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    source = FakeSource([listed("AAA"), listed("BBB")], [listed("CCC")])

    report = run(migrated_db, source, eodhd)

    assert report.outcome is PassRunOutcome.COMPLETE
    assert (report.added_active, report.added_delisted) == (2, 1)
    assert _count(conn) == 3
    assert instrument(conn, "CCC")[0] is True  # type: ignore[index]


def test_the_run_leaves_the_indexes_alone(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    """``sources.yaml`` says which index is active (slice 195 D5). EODHD's US list
    has a few, such as ``^TNX``."""
    for symbol, exchange, ended in (
        ("VIX.INDX", "INDX", False),
        ("MOVE.INDX", "INDX", True),
        ("^TNX", "US", False),
        ("^W5000", "US", True),
    ):
        conn.execute(
            "INSERT INTO instruments (canonical_id, symbol, asset_class, venue,"
            " eodhd_type, eodhd_exchange, delisted_at_eodhd)"
            " VALUES (%s, %s, 'index', %s, 'INDEX', %s, %s)",
            (symbol, symbol, exchange, exchange, ended),
        )
    indexes = "SELECT * FROM instruments WHERE eodhd_type = 'INDEX' ORDER BY symbol"
    before = rows(conn, indexes)
    seed_row(conn, "GONE")
    listed_indexes = [
        listed(code, exchange="INDX") | {"Type": "INDEX"}
        for code in ("^TNX", "^W5000", "^NEW")
    ]
    source = FakeSource([listed("AAA"), *listed_indexes])

    # One stock of one is gone: were the 14 active indexes counted as stocks too, the
    # guard would see a small share and let the run through.
    refused = run(migrated_db, source, eodhd).message or ""
    assert "refused: 1 of 1 active rows" in refused
    seed_bystanders(conn, source)
    report = run(migrated_db, source, eodhd)

    assert (report.added_active, report.marked_delisted) == (1, 1)
    assert (report.marked_active, report.refreshed) == (0, 0)
    assert rows(conn, indexes) == before


def test_a_second_run_with_no_upstream_change_writes_nothing(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    seed_row(conn, "ANT", bars=OLD_BARS, name="Anteon")
    serve_twin(eodhd, "ANT_old", OLD_BARS)
    source = FakeSource(
        [listed("ANT", "Anthropic"), listed("AAA")], [listed("ANT_old")]
    )
    run(migrated_db, source, eodhd)
    before = snapshot(conn)
    eodhd.calls.clear()

    second = run(migrated_db, source, eodhd)

    assert snapshot(conn) == before  # no insert, no update (updated_at included)
    assert second.moves == []
    assert (second.added_active, second.marked_delisted, second.refreshed) == (0, 0, 0)
    assert eodhd.calls == []  # the twin has a row now, so it is not a candidate


def test_the_dry_run_counts_what_the_apply_run_does(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    seed_row(conn, "ANT", bars=OLD_BARS, name="Anteon")
    seed_row(conn, "GONE", bars=OLD_BARS)
    serve_twin(eodhd, "ANT_old", OLD_BARS)
    source = FakeSource(
        [listed("ANT", "Anthropic"), listed("AAA")], [listed("ANT_old")]
    )
    seed_bystanders(conn, source)

    before = snapshot(conn)

    dry = run(migrated_db, source, eodhd, dry_run=True)
    assert snapshot(conn) == before  # nothing written
    assert bar_count(conn, "ANT") == len(OLD_BARS)

    applied = run(migrated_db, source, eodhd)
    assert dry.counts_line == applied.counts_line
    assert (dry.refreshed, dry.added_active) == (
        applied.refreshed,
        applied.added_active,
    )


def test_the_daily_selector_follows_the_marks(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    seed_row(conn, "NOBARS")
    seed_row(conn, "HASBARS", bars=OLD_BARS)
    source = FakeSource([listed("NEWACTIVE")], [listed("NEWDELISTED")])
    seed_bystanders(conn, source)

    run(migrated_db, source, eodhd)

    selected = {
        item.symbol for item in iter_active_instruments(conn, ordering="alphabetical")
    }
    assert {"NEWACTIVE", "NEWDELISTED", "NOBARS"} <= selected
    assert "HASBARS" not in selected  # in neither list, last bar recorded
    assert instrument(conn, "HASBARS")[1] == LAST  # type: ignore[index]


def test_row_counts_never_decrease_in_a_run_with_marks_and_moves(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    seed_row(conn, "ANT", bars=OLD_BARS)
    seed_row(conn, "KEEP", bars={LAST: Decimal("1")})
    serve_twin(eodhd, "ANT_old", OLD_BARS)
    before = _count(conn)

    run(
        migrated_db,
        FakeSource([listed("ANT"), listed("KEEP")], [listed("ANT_old")]),
        eodhd,
    )

    assert _count(conn) > before
