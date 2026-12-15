"""The symbol-list update: refusals, pending tickers and run outcomes (task 10.5)."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import httpx
import psycopg
import pytest
from eodhd_support import FakeEodhd
from symbol_list_support import (
    NEW_BARS,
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

from manta_trading.data.acquisition.pass_runs import PassRunOutcome
from manta_trading.data.acquisition.quota import CallType, QuotaWaitAborted
from manta_trading.data.locking import advisory_lock
from manta_trading.data.universe.eodhd_symbol_list_client import EodhdAccessError
from manta_trading.data.universe.reused_tickers import RefusalReason


@pytest.fixture
def conn(migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    with psycopg.connect(migrated_db, autocommit=True) as connection:
        yield connection


@pytest.fixture
def eodhd() -> FakeEodhd:
    return FakeEodhd()


def test_delisted_here_with_later_bars_is_refused_and_not_marked_active(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    seed_row(conn, "DCM", delisted=True, bars={**OLD_BARS, **NEW_BARS})
    serve_twin(eodhd, "DCM_old", OLD_BARS)
    source = FakeSource([listed("DCM")], [listed("DCM_old")])
    seed_bystanders(conn, source)
    before = snapshot(conn)

    dry = run(migrated_db, source, eodhd, dry_run=True)
    report = run(migrated_db, source, eodhd)

    assert [(r.ticker, r.reason) for r in dry.refused] == [
        ("DCM", RefusalReason.DELISTED_WITH_LATER_BARS)
    ]
    assert report.outcome is PassRunOutcome.COMPLETE  # a refusal is not INCOMPLETE
    assert report.moves == []
    assert instrument(conn, "DCM")[0] is True  # type: ignore[index]  # not marked active
    assert instrument(conn, "DCM_old") is None
    assert bar_count(conn, "DCM") == len(OLD_BARS) + len(NEW_BARS)
    assert snapshot(conn) == before


def test_two_matching_twins_refuse_the_ticker_every_run(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    seed_row(conn, "CTX", bars=OLD_BARS)
    serve_twin(eodhd, "CTX_old1", OLD_BARS)
    serve_twin(eodhd, "CTX_old2", OLD_BARS)
    source = FakeSource([listed("CTX")], [listed("CTX_old1"), listed("CTX_old2")])
    seed_bystanders(conn, source)

    first = run(migrated_db, source, eodhd)
    second = run(migrated_db, source, eodhd)

    for report in (first, second):
        [refused] = report.refused
        assert refused.candidates == ("CTX_old1", "CTX_old2")
    assert instrument(conn, "CTX_old1") is None and instrument(conn, "CTX_old2") is None
    assert bar_count(conn, "CTX") == len(OLD_BARS)


def test_a_failed_comparison_call_leaves_the_ticker_and_its_twins_untouched(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    seed_row(conn, "ANT", bars=OLD_BARS)
    serve_twin(eodhd, "ANT_old", OLD_BARS)
    eodhd.status["ANT_old.US"] = 500
    source = FakeSource([listed("ANT"), listed("NEWONE")], [listed("ANT_old")])
    seed_bystanders(conn, source)

    report = run(migrated_db, source, eodhd)

    assert report.outcome is PassRunOutcome.INCOMPLETE
    assert [(p.ticker, p.error_type) for p in report.pending] == [("ANT", "HTTP 500")]
    assert instrument(conn, "ANT_old") is None  # the twin stays new
    assert bar_count(conn, "ANT") == len(OLD_BARS)
    assert instrument(conn, "NEWONE") is not None  # step 2 still ran for the rest

    del eodhd.status["ANT_old.US"]
    retry = run(migrated_db, source, eodhd)
    assert retry.outcome is PassRunOutcome.COMPLETE
    assert [m.ticker for m in retry.moves] == ["ANT"]


class _StubBucket:
    """Allows ``allowed`` calls, then the quota wait is aborted."""

    def __init__(self, allowed: int) -> None:
        self.allowed = allowed

    def consume(self, _call_type: CallType) -> None:
        if self.allowed == 0:
            raise QuotaWaitAborted
        self.allowed -= 1


def test_a_quota_error_leaves_undecided_tickers_pending_and_step_two_runs(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    for ticker in ("ANT", "BBB"):
        seed_row(conn, ticker, bars=OLD_BARS)
        serve_twin(eodhd, f"{ticker}_old", OLD_BARS)
    source = FakeSource(
        [listed("ANT"), listed("BBB"), listed("NEWONE")],
        [listed("ANT_old"), listed("BBB_old")],
    )
    seed_bystanders(conn, source)

    report = run(migrated_db, source, eodhd, bucket=_StubBucket(2))

    assert [m.ticker for m in report.moves] == ["ANT"]  # decided before quota ended
    assert [(p.ticker, p.error_type) for p in report.pending] == [
        ("BBB", "QuotaWaitAborted")
    ]
    assert report.outcome is PassRunOutcome.INCOMPLETE
    assert instrument(conn, "BBB_old") is None
    assert instrument(conn, "NEWONE") is not None


def test_a_held_lock_makes_one_ticker_pending_and_the_next_run_moves_it(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    seed_row(conn, "ANT", bars=OLD_BARS)
    serve_twin(eodhd, "ANT_old", OLD_BARS)
    source = FakeSource([listed("ANT")], [listed("ANT_old")])
    seed_bystanders(conn, source)

    with psycopg.connect(migrated_db) as holder, holder.transaction():
        # The daemon's own lock on the ticker's daily fetch.
        with advisory_lock(holder, "ANT", "daily"):
            held = run(migrated_db, source, eodhd)
    assert [(p.ticker, p.error_type) for p in held.pending] == [
        ("ANT", "MoveLockUnavailableError")
    ]
    assert held.outcome is PassRunOutcome.INCOMPLETE
    assert bar_count(conn, "ANT") == len(OLD_BARS)

    assert [m.ticker for m in run(migrated_db, source, eodhd).moves] == ["ANT"]


def test_a_unique_violation_leaves_that_ticker_pending_and_others_move(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    seed_row(conn, "ANT", bars=OLD_BARS)
    seed_row(conn, "BBB", bars=OLD_BARS)
    # Stray bars already stored under ANT's twin collide with the rename.
    seed_row(conn, "ANT_old", delisted=True, bars=OLD_BARS)
    conn.execute("DELETE FROM instruments WHERE symbol = 'ANT_old'")
    serve_twin(eodhd, "ANT_old", OLD_BARS)
    serve_twin(eodhd, "BBB_old", OLD_BARS)
    source = FakeSource(
        [listed("ANT"), listed("BBB")], [listed("ANT_old"), listed("BBB_old")]
    )
    seed_bystanders(conn, source)

    report = run(migrated_db, source, eodhd)

    assert [(p.ticker, p.error_type) for p in report.pending] == [
        ("ANT", "UniqueViolation")
    ]
    assert [m.ticker for m in report.moves] == ["BBB"]
    assert bar_count(conn, "BBB_old") == len(OLD_BARS)
    assert bar_count(conn, "ANT") == len(OLD_BARS)


def test_a_quarter_of_active_rows_missing_refuses_the_whole_run(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    source = FakeSource([listed("NEWONE")])
    seed_bystanders(conn, source, count=12)
    source.active = source.active[:-4] + [listed("NEWONE")]  # 4 of 12 missing: a third
    before = snapshot(conn)
    recorder, _ = recorder_for(migrated_db)

    report = run(migrated_db, source, eodhd, recorder=recorder)

    assert report.outcome is PassRunOutcome.FAILED
    assert report.message is not None and "4 of 12" in report.message
    assert snapshot(conn) == before
    assert instrument(conn, "NEWONE") is None
    [(kind, outcome, detail)] = pass_run_rows(conn)
    assert (kind, outcome) == ("symbols", "FAILED")
    assert "4 of 12" in detail


def test_a_forbidden_list_call_is_provider_unavailable(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    source = FakeSource(
        [], error=EodhdAccessError("EODHD fetch US failed with HTTP 403")
    )
    recorder, _ = recorder_for(migrated_db)

    report = run(migrated_db, source, eodhd, recorder=recorder)

    assert report.outcome is PassRunOutcome.PROVIDER_UNAVAILABLE
    assert rows(conn, "SELECT outcome FROM pass_runs") == [("PROVIDER_UNAVAILABLE",)]


def test_a_provider_error_naming_the_url_does_not_store_the_token(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    url = "https://eodhd.com/api/exchange-symbol-list/US?api_token=SECRET123&fmt=json"
    source = FakeSource([], error=httpx.HTTPError(f"Server error for url '{url}'"))
    recorder, _ = recorder_for(migrated_db)

    report = run(migrated_db, source, eodhd, recorder=recorder)

    assert report.outcome is PassRunOutcome.PROVIDER_UNAVAILABLE
    assert report.message is not None and "SECRET123" not in report.message
    [(_, _, detail)] = pass_run_rows(conn)
    assert "SECRET123" not in detail and "api_token=REDACTED" in detail


def test_an_unexpected_exception_closes_the_run_failed_and_propagates(
    migrated_db: str, conn: psycopg.Connection[Any], eodhd: FakeEodhd
) -> None:
    source = FakeSource([], error=RuntimeError("boom"))
    recorder, _ = recorder_for(migrated_db)

    with pytest.raises(RuntimeError, match="boom"):
        run(migrated_db, source, eodhd, recorder=recorder)

    [(kind, outcome, detail)] = pass_run_rows(conn)
    assert (kind, outcome) == ("symbols", "FAILED")
    assert "boom" in detail
