"""Loading one week of minute bars between two databases (slice 179, D2)."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any

import psycopg
import pytest
from minute_restore_support import (
    Bar,
    add_bars,
    pause_jobs,
    read_bars,
)
from psycopg import sql
from script_loader import load_script

restore_map: Any = load_script("minute_restore_map")
restore: Any = load_script("minute_restore")
Refused = restore_map.MinuteRestoreRefused

WEEK = restore.Week(datetime(2024, 4, 4, tzinfo=UTC))
LAST_WEEK = restore.Week(datetime(2026, 12, 3, tzinfo=UTC))
ANT_TO_OLD = restore_map.SymbolMap((restore_map.SymbolMove("ANT", "ANT_old"),), ())
EVENING_OF_LAST_SESSION = datetime(2026, 12, 5, 0, 0, tzinfo=UTC)  # 19:00 ET
BARS = [
    Bar(WEEK.start, "ANT", volume=1, off_tape=2),
    Bar(WEEK.start + timedelta(days=1, hours=15), "ANT", instrument_id=77),
    Bar(WEEK.start + timedelta(days=4), "IBM", off_tape=None, created_at=None),
    Bar(WEEK.end - timedelta(minutes=1), "IBM", close=Decimal("1234.5678")),
]


class Pair:
    """The two databases and one load connection to each."""

    def __init__(self, backup_url: str, production_url: str) -> None:
        self.backup_url, self.production_url = backup_url, production_url
        self.backup = restore.connect(backup_url, read_only=True)
        self.production = restore.connect(production_url, read_only=False)

    def load(self, week: Any = WEEK) -> Any:
        return restore.load_week(self.backup, self.production, ANT_TO_OLD, week)

    def chunks(self) -> list[tuple[Any, ...]]:
        return self.production.execute(
            "SELECT range_start, range_end, is_compressed"
            " FROM timescaledb_information.chunks"
            " WHERE hypertable_name = 'minute_ohlcv' ORDER BY range_start"
        ).fetchall()

    def close(self) -> None:
        self.backup.close()
        self.production.close()


@pytest.fixture
def pair(restore_source_db: str, migrated_db: str) -> Iterator[Pair]:
    for url in (restore_source_db, migrated_db):
        pause_jobs(url)
    databases = Pair(restore_source_db, migrated_db)
    yield databases
    databases.close()


def expected(bars: list[Bar]) -> list[tuple[Any, ...]]:
    """The bars as production should hold them, in ``read_bars``' order."""
    rows = [
        (row[0], "ANT_old" if row[1] == "ANT" else row[1], *row[2:], "eodhd")
        for row in (bar.row() for bar in bars)
    ]
    return sorted(rows, key=lambda r: (r[1], r[0]))


def test_the_weeks() -> None:
    weeks = restore.all_weeks()
    assert len(weeks) == 1197
    assert weeks[0] == LAST_WEEK
    assert weeks[-1].start == datetime(2004, 1, 1, tzinfo=UTC)
    assert weeks == sorted(weeks, key=lambda w: w.start, reverse=True)
    assert restore.CUTOFF == datetime(2026, 12, 5, 5, tzinfo=UTC)
    assert LAST_WEEK.read_end == restore.CUTOFF
    assert LAST_WEEK.end == datetime(2026, 12, 10, tzinfo=UTC)


def test_a_week_arrives_whole_mapped_and_compressed(pair: Pair) -> None:
    add_bars(pair.backup_url, BARS)
    result = pair.load()
    assert (result.rows, result.loaded) == (4, True)
    assert read_bars(pair.production_url, provider=True) == expected(BARS)
    assert pair.chunks() == [(WEEK.start, WEEK.end, True)]


def test_the_last_week_ends_with_the_last_session(pair: Pair) -> None:
    kept = Bar(EVENING_OF_LAST_SESSION, "IBM")
    monday = Bar(datetime(2026, 12, 7, 15, tzinfo=UTC), "IBM")
    add_bars(pair.backup_url, [kept, monday])
    assert pair.load(LAST_WEEK).rows == 1
    assert read_bars(pair.production_url, provider=True) == expected([kept])
    assert pair.chunks() == [(LAST_WEEK.start, LAST_WEEK.end, True)]


def test_four_hour_chunks_become_one_week(pair: Pair) -> None:
    with psycopg.connect(pair.backup_url, autocommit=True) as conn:
        conn.execute("SELECT set_chunk_time_interval('minute_ohlcv', interval '4 h')")
    add_bars(pair.backup_url, BARS)
    row = pair.backup.execute(
        "SELECT count(*) FROM timescaledb_information.chunks"
        " WHERE hypertable_name = 'minute_ohlcv'"
    ).fetchone()
    assert row == (4,)
    pair.load()
    assert read_bars(pair.production_url, provider=True) == expected(BARS)
    assert pair.chunks() == [(WEEK.start, WEEK.end, True)]


def test_an_empty_chunk_left_by_a_kill_is_used(
    pair: Pair, monkeypatch: pytest.MonkeyPatch
) -> None:
    add_bars(pair.backup_url, BARS)
    left = restore._ensure_chunk(pair.production, WEEK)
    assert pair.chunks() == [(WEEK.start, WEEK.end, False)]

    used: list[str] = []
    compress = restore._compress

    def compress_and_note(conn: Any, chunk: str) -> None:
        used.append(chunk)
        compress(conn, chunk)

    monkeypatch.setattr(restore, "_compress", compress_and_note)
    assert pair.load().loaded
    assert used == [left]
    assert len(pair.chunks()) == 1
    assert read_bars(pair.production_url, provider=True) == expected(BARS)


def test_a_complete_week_is_skipped(
    pair: Pair, monkeypatch: pytest.MonkeyPatch
) -> None:
    add_bars(pair.backup_url, BARS)
    pair.load()

    def copied(*_args: object) -> None:
        raise AssertionError("copied a week that was complete")

    monkeypatch.setattr(restore, "_copy", copied)
    result = pair.load()
    assert (result.rows, result.loaded) == (4, False)


def test_a_week_with_another_count_is_refused_and_left(pair: Pair) -> None:
    add_bars(pair.backup_url, BARS)
    add_bars(pair.production_url, BARS[2:], provider="eodhd")
    with pytest.raises(Refused, match="week 2024-04-04: production holds 2 .* 4"):
        pair.load()
    assert read_bars(pair.production_url, provider=True) == expected(BARS[2:])


def then_fail(conn_at: int, statements: list[str]) -> Callable[[Any], Any]:
    """Wrap a step so that it does its work and then fails in the database."""

    def wrap(step: Any) -> Any:
        def run(*args: Any) -> None:
            step(*args)
            for statement in statements:
                args[conn_at].execute(statement)

        return run

    return wrap


ERROR = ["SELECT 1 / 0"]
TIMEOUT = ["SET LOCAL statement_timeout = '50ms'", "SELECT pg_sleep(5)"]


def change_a_price(step: Any) -> Any:
    def run(backup: Any, production: Any, source: Any) -> None:
        step(backup, production, source)
        production.execute("UPDATE minute_ohlcv SET close = close + 1 WHERE volume = 1")

    return run


class DyingBackup:
    """A backup connection whose session is ended after the first block read."""

    def __init__(self, conn: Any) -> None:
        self.conn = conn
        self.blocks = 0

    def cursor(self) -> DyingBackup:
        return self

    @contextmanager
    def copy(self, query: Any) -> Iterator[Iterator[Any]]:
        with self.conn.cursor().copy(query) as out:
            yield self._read(out)

    def _read(self, out: Any) -> Iterator[Any]:
        info = self.conn.info
        for block in out:
            self.blocks += 1
            yield block
            if self.blocks == 1:
                with psycopg.connect(info.dsn, password=info.password) as other:
                    other.execute(
                        "SELECT pg_terminate_backend(%s)", (info.backend_pid,)
                    )


def end_the_backup(step: Any) -> Any:
    """End the backup's session in the middle of its stream, which is made too
    long to have been sent whole by then."""

    def run(backup: Any, production: Any, source: Any) -> None:
        others = sql.SQL(", ").join(
            sql.Identifier(c) for c in restore.COPIED_COLUMNS[1:]
        )
        long = sql.SQL(
            "SELECT time + g * interval '1 microsecond' AS time, {} FROM ({}) AS s,"
            " generate_series(1, 300000) AS g"
        ).format(others, source)
        dying = DyingBackup(backup)
        try:
            step(dying, production, long)
        finally:
            assert dying.blocks > 1

    return run


@pytest.mark.parametrize(
    ("step", "failure", "message"),
    [
        ("_copy", change_a_price, "differ from the backup's"),
        ("_copy", end_the_backup, "AdminShutdown|OperationalError"),
        ("_copy", then_fail(1, ERROR), "DivisionByZero"),
        ("_copy", then_fail(1, TIMEOUT), "QueryCanceled"),
        ("_require_equal", then_fail(1, ERROR), "DivisionByZero"),
        ("_require_equal", then_fail(1, TIMEOUT), "QueryCanceled"),
        ("_compress", then_fail(0, ERROR), "DivisionByZero"),
        ("_compress", then_fail(0, TIMEOUT), "QueryCanceled"),
    ],
)
def test_a_failure_leaves_the_week_empty_and_a_rerun_loads_it(
    pair: Pair,
    monkeypatch: pytest.MonkeyPatch,
    step: str,
    failure: Callable[[Any], Any],
    message: str,
) -> None:
    add_bars(pair.backup_url, BARS)
    with monkeypatch.context() as patch:
        patch.setattr(restore, step, failure(getattr(restore, step)))
        with pytest.raises(Refused, match=f"week 2024-04-04: .*({message})"):
            pair.load()
    assert read_bars(pair.production_url) == []
    assert pair.chunks() == [(WEEK.start, WEEK.end, False)]

    again = Pair(pair.backup_url, pair.production_url)
    try:
        assert again.load().loaded
    finally:
        again.close()
    assert read_bars(pair.production_url, provider=True) == expected(BARS)
