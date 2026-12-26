"""Loading all weeks with several workers (slice 179, D2)."""

from __future__ import annotations

import threading
import time
from collections import Counter
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from typing import Any

import psycopg
import pytest
from minute_restore_support import (
    Bar,
    add_bars,
    add_instrument,
    pause_jobs,
    read_bars,
)
from rollup_move_support import seed_bars, twin_row
from script_loader import load_script

from manta_trading.data.universe.move_history import (
    MoveKind,
    TickerMove,
    move_history,
)

restore_map: Any = load_script("minute_restore_map")
restore: Any = load_script("minute_restore")
Refused = restore_map.MinuteRestoreRefused

NO_MOVES = restore_map.SymbolMap((), ())
WEEKS = [
    restore.Week(datetime(2024, 4, 4, tzinfo=UTC) + timedelta(weeks=n))
    for n in reversed(range(6))
]
BARS = [
    Bar(week.start + timedelta(days=day, hours=15), "IBM", volume=100 + n * 10 + day)
    for n, week in enumerate(WEEKS)
    for day in range(3)
]
PATIENCE = 60.0
"""Seconds a test waits for another thread before it fails."""


@pytest.fixture
def urls(restore_source_db: str, migrated_db: str) -> tuple[str, str]:
    for url in (restore_source_db, migrated_db):
        pause_jobs(url)
    add_bars(restore_source_db, BARS)
    return restore_source_db, migrated_db


def load(urls: tuple[str, str], weeks: list[Any] = WEEKS) -> list[Any]:
    results: list[Any] = restore.load_history(*urls, NO_MOVES, weeks, print)
    return results


def stored_weeks(url: str) -> Counter[datetime]:
    """Bars stored per week, by the week's start."""
    times = [row[0] for row in read_bars(url)]
    return Counter(
        week.start for t in times for week in WEEKS if week.start <= t < week.end
    )


def before_copy(monkeypatch: pytest.MonkeyPatch, action: Callable[[], None]) -> None:
    copy = restore._copy

    def run(*args: Any) -> None:
        action()
        copy(*args)

    monkeypatch.setattr(restore, "_copy", run)


def compression_scheduled(url: str) -> bool:
    with psycopg.connect(url) as conn:
        row = conn.execute(
            "SELECT scheduled FROM timescaledb_information.jobs"
            " WHERE hypertable_name = 'minute_ohlcv'"
            " AND proc_name = 'policy_compression'"
        ).fetchone()
    assert row is not None
    return bool(row[0])


def test_four_workers_load_every_week_at_the_same_time(
    urls: tuple[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Both of the first two copies must be reached before either goes on, so
    # two load transactions are open at once.
    both = threading.Barrier(2, timeout=PATIENCE)
    calls = iter(range(len(WEEKS)))
    copy = restore._copy

    def run(backup: Any, production: Any, source: Any) -> None:
        copy(backup, production, source)
        if next(calls) < 2:
            both.wait()

    monkeypatch.setattr(restore, "_copy", run)
    results = load(urls)
    assert len(results) == 6 and all(r.loaded and r.rows == 3 for r in results)
    assert read_bars(urls[1]) == read_bars(urls[0])


def test_weeks_are_taken_newest_first(
    urls: tuple[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(restore, "LOAD_WORKERS", 1)
    results = load(urls)
    starts = [r.week.start for r in results]
    assert starts == sorted(starts, reverse=True)


def test_a_failure_stops_the_others_after_their_week_and_a_rerun_finishes(
    urls: tuple[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    all_busy = threading.Barrier(4, timeout=PATIENCE)
    loaders: list[Any] = []
    started: list[Any] = []
    load_week = restore.load_week

    def run(backup: Any, production: Any, symbols: Any, week: Any) -> Any:
        started.append(week)
        all_busy.wait()
        if week == WEEKS[1]:
            raise Refused(f"{week}: broken")
        assert loaders[0].stop.wait(PATIENCE)
        return load_week(backup, production, symbols, week)

    class Loader(restore._Loader):  # type: ignore[misc, name-defined]
        def __init__(self, *args: Any) -> None:
            super().__init__(*args)
            loaders.append(self)

    with monkeypatch.context() as patch:
        patch.setattr(restore, "_Loader", Loader)
        patch.setattr(restore, "load_week", run)
        with pytest.raises(Refused, match=f"{WEEKS[1]}: broken"):
            load(urls)
    assert sorted(started, key=str) == sorted(WEEKS[:4], key=str)
    done = {WEEKS[n].start for n in (0, 2, 3)}
    assert stored_weeks(urls[1]) == dict.fromkeys(done, 3)

    results = load(urls)
    assert {r.week.start for r in results if not r.loaded} == done
    assert len(results) == 6
    assert read_bars(urls[1]) == read_bars(urls[0])


def test_no_week_starts_while_a_base_backup_runs(
    urls: tuple[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    production = urls[1]
    with psycopg.connect(production, autocommit=True) as conn:
        conn.execute("CREATE TABLE fake_base_backup (pid int)")
        monkeypatch.setattr(
            restore, "_BASE_BACKUP_QUERY", "SELECT pid FROM fake_base_backup"
        )
        monkeypatch.setattr(restore, "BASE_BACKUP_POLL", timedelta(milliseconds=50))
        monkeypatch.setattr(restore, "LOAD_WORKERS", 1)
        copies: list[float] = []

        def begin_backup() -> None:
            if not copies:
                conn.execute("INSERT INTO fake_base_backup VALUES (1)")
            copies.append(time.monotonic())

        before_copy(monkeypatch, begin_backup)
        run = threading.Thread(target=load, args=(urls, WEEKS[:2]))
        run.start()
        deadline = time.monotonic() + PATIENCE
        while not stored_weeks(production) and time.monotonic() < deadline:
            time.sleep(0.05)
        time.sleep(1)
        assert stored_weeks(production) == {WEEKS[0].start: 3}
        assert len(copies) == 1

        conn.execute("DELETE FROM fake_base_backup")
        run.join(PATIENCE)
    assert not run.is_alive()
    assert stored_weeks(production) == {WEEKS[0].start: 3, WEEKS[1].start: 3}


@pytest.mark.parametrize("fails", [False, True])
def test_the_compression_job_is_paused_only_during_the_load(
    urls: tuple[str, str], monkeypatch: pytest.MonkeyPatch, fails: bool
) -> None:
    production = urls[1]
    with psycopg.connect(production, autocommit=True) as conn:
        conn.execute(
            "SELECT alter_job(job_id, scheduled => true,"
            " next_start => now() + interval '1 day')"
            " FROM timescaledb_information.jobs"
            " WHERE hypertable_name = 'minute_ohlcv'"
        )
    assert compression_scheduled(production)
    seen: list[bool] = []

    def look() -> None:
        seen.append(compression_scheduled(production))
        if fails:
            raise Refused("broken")

    before_copy(monkeypatch, look)
    if fails:
        with pytest.raises(Refused, match="broken"):
            load(urls)
    else:
        load(urls)
    assert seen and not any(seen)
    assert compression_scheduled(production)


def test_the_weeks_left_are_those_production_does_not_hold(
    urls: tuple[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(restore, "all_weeks", lambda: WEEKS)
    load(urls, [WEEKS[1], WEEKS[4]])
    add_bars(urls[1], [Bar(WEEKS[2].start, "IBM")], provider="eodhd")
    # The third week holds a wrong number of bars: the load has to refuse it.
    assert restore.weeks_left(*urls) == [(WEEKS[n], 3) for n in (0, 2, 3, 5)]


def test_tickers_moved_between_a_failed_run_and_its_rerun(
    restore_source_db: str, migrated_db: str
) -> None:
    urls = (restore_source_db, migrated_db)
    began, last_old, first_new = date(2024, 4, 4), date(2024, 4, 30), date(2024, 5, 3)
    midnight_et = datetime(2024, 5, 1, 4, tzinfo=UTC)
    for url in urls:
        pause_jobs(url)
        add_instrument(url, 9001, "GONE", began)
        add_instrument(url, 9002, "REUSED", began)
        add_instrument(url, 9003, "IBM", began)
    add_bars(
        restore_source_db,
        [
            *BARS,
            *(Bar(b.time, "GONE") for b in BARS),
            *(Bar(b.time, "REUSED") for b in BARS if b.time.date() <= last_old),
            Bar(midnight_et - timedelta(minutes=1), "REUSED"),
            Bar(datetime(2024, 5, 3, 13, 30, tzinfo=UTC), "REUSED"),
        ],
    )

    def current_map() -> Any:
        with (
            restore.connect(restore_source_db, read_only=True) as backup,
            restore.connect(migrated_db, read_only=True) as production,
        ):
            return restore_map.read_map(backup, production)

    assert current_map() == NO_MOVES
    # The split's last day lies in a week already loaded.
    restore.load_history(*urls, NO_MOVES, WEEKS[:3], print)

    with psycopg.connect(migrated_db) as conn:
        seed_bars(conn, "REUSED", [began, last_old, first_new], [])
        conn.commit()
        for move in (
            TickerMove("GONE", "GONE_old", None, MoveKind.RENAME, twin_row("GONE_old")),
            TickerMove(
                "REUSED",
                "REUSED_old",
                last_old,
                MoveKind.SPLIT,
                twin_row("REUSED_old"),
            ),
        ):
            assert move_history(conn, move).table_rows["minute_ohlcv"] > 0
            conn.commit()
        # As the daily pass dates the twin it has just inserted.
        conn.execute(
            "UPDATE instruments SET delisted_date = %s WHERE symbol = 'REUSED_old'",
            (last_old,),
        )

    symbols = current_map()
    assert symbols.renames == (restore_map.SymbolMove("GONE", "GONE_old"),)
    assert symbols.splits == (
        restore_map.SymbolMove("REUSED", "REUSED_old", midnight_et),
    )
    results = restore.load_history(*urls, symbols, WEEKS, print)
    assert sum(r.loaded for r in results) == 3

    def new_name(moment: datetime, symbol: str) -> str:
        moved = symbol == "GONE" or (symbol == "REUSED" and moment < midnight_et)
        return f"{symbol}_old" if moved else symbol

    expected = Counter(new_name(t, s) for t, s, *_ in read_bars(restore_source_db))
    stored = Counter(symbol for _, symbol, *_ in read_bars(migrated_db))
    assert stored == expected
    assert "GONE" not in stored and stored["REUSED"] == 1
