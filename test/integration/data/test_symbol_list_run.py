"""The symbol-list update: run lock, deadline, restart, dry run (task 10.6)."""

from __future__ import annotations

import logging
import time
from collections.abc import Iterator
from types import SimpleNamespace
from typing import Any

import psycopg
import pytest
from eodhd_support import FakeEodhd
from symbol_list_support import (
    OLD_BARS,
    FakeSource,
    bar_count,
    instrument,
    listed,
    pass_run_rows,
    recorder_for,
    rows,
    run,
    seed_bystanders,
    seed_row,
    serve_twin,
    snapshot,
)

from manta_trading.data.acquisition.pass_runs import PassKind, PassRunOutcome
from manta_trading.data.universe import reused_tickers, symbol_list_update
from manta_trading.data.universe.symbol_list_daily import run_for_daily_pass
from manta_trading.data.universe.symbol_list_update import (
    SymbolListLockHeldError,
    symbol_list_run_lock,
)


@pytest.fixture
def conn(migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    with psycopg.connect(migrated_db, autocommit=True) as connection:
        yield connection


@pytest.fixture
def eodhd() -> FakeEodhd:
    return FakeEodhd()


def _two_tickers(conn: psycopg.Connection[Any], eodhd: FakeEodhd) -> FakeSource:
    """ANT and BBB, each with a matching twin; plus a new listing for step 2."""
    for ticker in ("ANT", "BBB"):
        seed_row(conn, ticker, bars=OLD_BARS)
        serve_twin(eodhd, f"{ticker}_old", OLD_BARS)
    source = FakeSource(
        [listed("ANT"), listed("BBB"), listed("NEWONE")],
        [listed("ANT_old"), listed("BBB_old")],
    )
    seed_bystanders(conn, source)
    return source


def test_the_move_connection_holds_no_advisory_lock_before_its_first_lock(
    migrated_db: str,
    conn: psycopg.Connection[Any],
    eodhd: FakeEodhd,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    source = _two_tickers(conn, eodhd)
    held: list[int] = []
    real_move = symbol_list_update.move_history

    def watching(move_conn: psycopg.Connection[Any], move: Any, **kwargs: Any) -> Any:
        found = move_conn.execute(
            "SELECT count(*) FROM pg_locks "
            "WHERE pid = pg_backend_pid() AND locktype = 'advisory'"
        ).fetchone()
        assert found is not None
        held.append(found[0])
        return real_move(move_conn, move, **kwargs)

    monkeypatch.setattr(symbol_list_update, "move_history", watching)

    run(migrated_db, source, eodhd)

    assert held == [0, 0]


def test_a_second_run_while_the_run_lock_is_held_raises(
    migrated_db: str, eodhd: FakeEodhd
) -> None:
    with symbol_list_run_lock(migrated_db):
        with pytest.raises(SymbolListLockHeldError):
            run(migrated_db, FakeSource([listed("AAA")]), eodhd)
    # Released with the connection: the next run proceeds.
    assert run(migrated_db, FakeSource([listed("AAA")]), eodhd).added_active == 1


def _complete_symbols_run(migrated_db: str) -> Any:
    recorder, repository = recorder_for(migrated_db)
    run_id = recorder.open(PassKind.SYMBOLS)
    recorder.close(run_id, outcome=PassRunOutcome.COMPLETE, exit_code=0, detail="x")
    return recorder, repository


def test_run_for_daily_pass_with_the_lock_held_logs_and_returns(
    migrated_db: str, conn: psycopg.Connection[Any], caplog: pytest.LogCaptureFixture
) -> None:
    recorder, repository = _complete_symbols_run(migrated_db)
    caplog.set_level(logging.INFO)

    with symbol_list_run_lock(migrated_db):
        run_for_daily_pass(
            database_url=migrated_db,
            api_key="KEY",
            repository=repository,
            recorder=recorder,
            budget=SimpleNamespace(total_seconds=lambda: 60.0),  # type: ignore[arg-type]
        )

    assert "holds the lock" in caplog.text
    assert len(pass_run_rows(conn)) == 1  # no new run was opened


def test_run_for_daily_pass_does_nothing_before_a_complete_run(
    migrated_db: str, conn: psycopg.Connection[Any]
) -> None:
    recorder, repository = recorder_for(migrated_db)

    run_for_daily_pass(
        database_url=migrated_db,
        api_key="KEY",
        repository=repository,
        recorder=recorder,
        budget=SimpleNamespace(total_seconds=lambda: 60.0),  # type: ignore[arg-type]
    )

    assert pass_run_rows(conn) == []
    stocks = "SELECT count(*) FROM instruments WHERE eodhd_type <> 'INDEX'"
    assert rows(conn, stocks) == [(0,)]


def test_a_deadline_passed_during_the_checks_leaves_tickers_pending(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    source = _two_tickers(conn, eodhd)

    report = run(migrated_db, source, eodhd, deadline=time.monotonic() - 1)

    assert [p.ticker for p in report.pending] == ["ANT", "BBB"]
    assert {p.error_type for p in report.pending} == {"DeadlineExceeded"}
    assert report.outcome is PassRunOutcome.INCOMPLETE
    assert instrument(conn, "NEWONE") is not None  # step 2 still ran
    assert eodhd.calls == []


def test_a_deadline_passing_between_two_moves_leaves_the_second_pending(
    migrated_db: str,
    conn: psycopg.Connection[Any],
    eodhd: FakeEodhd,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    source = _two_tickers(conn, eodhd)
    # The checks read a clock before the deadline; the move checks then read one
    # that is before it for the first move and past it for the second.
    monkeypatch.setattr(reused_tickers, "time", SimpleNamespace(monotonic=lambda: 0.0))
    reads = iter([0.0, 2.0])
    monkeypatch.setattr(
        symbol_list_update, "time", SimpleNamespace(monotonic=lambda: next(reads))
    )

    report = run(migrated_db, source, eodhd, deadline=1.0)

    assert [m.ticker for m in report.moves] == ["ANT"]
    assert [(p.ticker, p.error_type) for p in report.pending] == [
        ("BBB", "DeadlineExceeded")
    ]
    assert bar_count(conn, "BBB") == len(OLD_BARS)
    assert instrument(conn, "NEWONE") is not None


def test_a_run_killed_right_after_a_split_commits_leaves_nothing_to_redo(
    migrated_db: str,
    conn: psycopg.Connection[Any],
    eodhd: FakeEodhd,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from symbol_list_support import NEW_BARS

    seed_row(conn, "ANT", bars={**OLD_BARS, **NEW_BARS})
    serve_twin(eodhd, "ANT_old", OLD_BARS)
    source = FakeSource([listed("ANT")], [listed("ANT_old")])
    seed_bystanders(conn, source)
    real_move = symbol_list_update.move_history

    def killed_after(move_conn: Any, move: Any, **kwargs: Any) -> Any:
        real_move(move_conn, move, **kwargs)
        raise KeyboardInterrupt

    monkeypatch.setattr(symbol_list_update, "move_history", killed_after)
    with pytest.raises(KeyboardInterrupt):
        run(migrated_db, source, eodhd)
    monkeypatch.undo()
    eodhd.calls.clear()

    report = run(migrated_db, source, eodhd)

    assert report.moves == []  # ANT_old has its row: no longer a candidate
    assert eodhd.calls == []
    assert bar_count(conn, "ANT_old") == len(OLD_BARS)
    assert bar_count(conn, "ANT") == len(NEW_BARS)


def test_a_dry_run_changes_no_row_and_records_no_run(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    source = _two_tickers(conn, eodhd)
    before = snapshot(conn)
    recorder, _ = recorder_for(migrated_db)

    report = run(migrated_db, source, eodhd, dry_run=True, recorder=recorder)

    assert [m.ticker for m in report.moves] == ["ANT", "BBB"]
    assert snapshot(conn) == before
    assert pass_run_rows(conn) == []
    assert rows(conn, "SELECT count(*) FROM rollup_refresh_pending") == [(0,)]
    assert bar_count(conn, "ANT") == len(OLD_BARS)


def test_an_apply_run_records_a_symbols_run_with_the_counts_line(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    source = _two_tickers(conn, eodhd)
    recorder, _ = recorder_for(migrated_db)

    report = run(migrated_db, source, eodhd, recorder=recorder)

    [(kind, outcome, detail)] = pass_run_rows(conn)
    assert (kind, outcome) == ("symbols", "COMPLETE")
    assert detail == report.detail
    assert detail.splitlines()[-1].startswith("added=")
