"""``instruments update`` and ``caggs refresh --pending`` (slice 176 task 12)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace
from typing import Any

import httpx
import psycopg
import pytest
from eodhd_support import FakeEodhd
from rollup_move_support import refresh_all_views, seed_bars, view_rows
from symbol_list_support import (
    OLD_BARS,
    FakeSource,
    listed,
    pass_run_rows,
    rows,
    seed_bystanders,
    seed_row,
    serve_twin,
)

from manta_trading.cli.commands import symbol_list as cli
from manta_trading.data.acquisition.daemon.runner import QUOTA_BUCKET_VAR
from manta_trading.data.universe.rollup_pending import (
    list_pending,
    record_pending_bucket,
)
from manta_trading.data.universe.symbol_list_update import symbol_list_run_lock

VIEW = "daily_weekly_ohlcv"


@pytest.fixture
def conn(migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    with psycopg.connect(migrated_db, autocommit=True) as connection:
        yield connection


@pytest.fixture
def wired(
    migrated_db: str, conn: psycopg.Connection[Any], monkeypatch: pytest.MonkeyPatch
) -> SimpleNamespace:
    """The CLI over a fixture database with EODHD served from memory."""
    eodhd = FakeEodhd()
    seed_row(conn, "ANT", bars=OLD_BARS)
    serve_twin(eodhd, "ANT_old", OLD_BARS)
    source = FakeSource([listed("ANT"), listed("NEWONE")], [listed("ANT_old")])
    seed_bystanders(conn, source)
    seen: dict[str, Any] = {}

    real_client = httpx.Client

    def client(**_kwargs: Any) -> Any:
        seen["bucket"] = QUOTA_BUCKET_VAR.get()
        return real_client(transport=httpx.MockTransport(eodhd))

    monkeypatch.setattr("httpx.Client", client)
    monkeypatch.setattr(
        "manta_trading.data.universe.eodhd_symbol_list_client.EodhdSymbolListClient",
        lambda _key: source,
    )
    settings = SimpleNamespace(timescale_db_url=migrated_db, eodhd_api_key="KEY")
    return SimpleNamespace(settings=settings, seen=seen, eodhd=eodhd)


def test_dry_run_sets_its_own_quota_bucket_and_writes_nothing(
    wired: SimpleNamespace,
    conn: psycopg.Connection[Any],
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert QUOTA_BUCKET_VAR.get() is None  # the caller sets none
    code = cli.run_instruments_update(wired.settings, "KEY", dry_run=True)

    assert code == cli.EXIT_COMPLETE
    assert wired.eodhd.calls  # the comparison calls succeeded
    assert wired.seen["bucket"] is not None  # through the CLI's own bucket
    out = capsys.readouterr().out
    assert "(dry run — nothing written)" in out
    assert pass_run_rows(conn) == []
    assert rows(conn, "SELECT count(*) FROM instruments WHERE symbol = 'NEWONE'") == [
        (0,)
    ]


def test_apply_writes_a_symbols_run_that_opens_the_daily_gate(
    wired: SimpleNamespace, conn: psycopg.Connection[Any], migrated_db: str
) -> None:
    from symbol_list_support import recorder_for

    from manta_trading.data.universe.symbol_list_daily import first_run_done

    _, repository = recorder_for(migrated_db)
    assert not first_run_done(repository)

    code = cli.run_instruments_update(wired.settings, "KEY", dry_run=False)

    assert code == cli.EXIT_COMPLETE
    [(kind, outcome, _)] = pass_run_rows(conn)
    assert (kind, outcome) == ("symbols", "COMPLETE")
    assert first_run_done(repository)


def test_a_held_run_lock_exits_2(wired: SimpleNamespace, migrated_db: str) -> None:
    with symbol_list_run_lock(migrated_db):
        assert cli.run_instruments_update(wired.settings, "KEY", dry_run=False) == 2


def test_pending_with_an_empty_table_refreshes_nothing(migrated_db: str) -> None:
    result = cli.refresh_pending_buckets(migrated_db, datetime.now(UTC))
    assert (result.refreshed, result.waiting, result.remaining) == ([], [], [])
    assert cli.run_caggs_refresh_pending(migrated_db, json_output=False) == 0


@pytest.fixture
def pending_bucket(
    migrated_db: str, conn: psycopg.Connection[Any]
) -> tuple[str, datetime]:
    """A weekly bucket holding the moved ticker's bars, recorded as pending."""
    day = date(2015, 1, 6)
    seed_bars(conn, "ZZHELP", [day], [])  # learns the bucket's start
    refresh_all_views(conn)
    [(start, *_)] = view_rows(conn, VIEW, "ZZHELP")
    seed_bars(conn, "ZZMOVED", [day], [])
    record_pending_bucket(
        conn,
        view_name=VIEW,
        bucket_start=start,
        bucket_end=start + timedelta(days=7),
        old_symbol="ZZOLD",
        new_symbol="ZZMOVED",
    )
    return "ZZMOVED", start


def test_pending_row_is_refreshed_and_removed(
    migrated_db: str,
    conn: psycopg.Connection[Any],
    pending_bucket: tuple[str, datetime],
) -> None:
    symbol, start = pending_bucket

    result = cli.refresh_pending_buckets(migrated_db, datetime(2026, 1, 1, tzinfo=UTC))

    assert [b.bucket_start for b in result.refreshed] == [start]
    assert result.remaining == []
    assert [p for p in list_pending(conn) if p.new_symbol == symbol] == []
    assert [r[0] for r in view_rows(conn, VIEW, symbol)] == [start]


def test_an_open_bucket_is_skipped_and_listed_as_waiting(
    migrated_db: str,
    conn: psycopg.Connection[Any],
    pending_bucket: tuple[str, datetime],
) -> None:
    _, start = pending_bucket

    result = cli.refresh_pending_buckets(migrated_db, start + timedelta(days=1))

    assert [b.bucket_start for b in result.waiting] == [start]
    assert result.refreshed == []
    assert "Waiting for the bucket to close: 1" in cli.render_pending_refresh(result)


def test_the_health_check_reads_through_the_connection_it_is_given(
    migrated_db: str, conn: psycopg.Connection[Any]
) -> None:
    from symbol_list_support import recorder_for

    from manta_trading.cli.commands.health_symbol_list import gather_symbol_list
    from manta_trading.data.acquisition.pass_runs import PassKind, PassRunOutcome

    empty = gather_symbol_list(conn, datetime.now(UTC))
    assert not empty.ok and "no complete run" in empty.detail

    recorder, _ = recorder_for(migrated_db)
    run_id = recorder.open(PassKind.SYMBOLS)
    detail = "added=1 delisted=0 relisted=0 moved=0 refused=0 pending=0"
    recorder.close(run_id, outcome=PassRunOutcome.COMPLETE, exit_code=0, detail=detail)

    fresh = gather_symbol_list(conn, datetime.now(UTC))
    assert fresh.ok and detail in fresh.detail
