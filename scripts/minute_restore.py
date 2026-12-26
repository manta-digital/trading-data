"""Copy the minute history from the backup into production (slice 179, D2).

One week, a 7-day chunk of production's grid, is the unit. It is copied, checked
and compressed in one transaction, so production holds it whole or not at all,
and a rerun sees from the bar counts what is left. Nothing else records progress.
"""

from __future__ import annotations

import threading
import time
from collections import deque
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor, wait
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from datetime import time as wall_time
from typing import Any

import psycopg
from cutover_172_build import jobs, set_scheduled
from minute_restore_map import MinuteRestoreRefused, SymbolMap, mapped_symbol
from psycopg import sql
from psycopg.rows import dict_row, tuple_row

from manta_trading.constants import (
    MINUTE_OHLCV_CHUNK_INTERVAL,
    MINUTE_OHLCV_TABLE,
    OFF_TAPE_DAY_TZ,
)
from manta_trading.data.historical_minute.provider import MinuteProviderName

#: The start of the chunk that holds the first bar, on production's grid.
FIRST_WEEK = datetime(2004, 1, 1, tzinfo=UTC)
#: The last session restored. EODHD's later sessions are not trusted (slice 180).
LAST_SESSION = date(2026, 12, 4)
#: Bars before this instant are restored: the midnight ET that ends that session.
CUTOFF = datetime.combine(
    LAST_SESSION + timedelta(days=1), wall_time(0), tzinfo=OFF_TAPE_DAY_TZ
)
#: The largest week, near 10 million rows, takes about two minutes.
LOAD_STATEMENT_TIMEOUT = timedelta(minutes=30)
#: Four load about 375,000 rows/s, one about 120,000 (measured 2026-12-26).
LOAD_WORKERS = 4
#: The last weekly base backup took 51 minutes.
BASE_BACKUP_MAX_WAIT = timedelta(hours=6)
BASE_BACKUP_POLL = timedelta(seconds=30)
_BASE_BACKUP_QUERY = "SELECT pid FROM pg_stat_progress_basebackup"

#: The columns copied, in the order the checksum reads them. The backup has no
#: ``provider``; the source query supplies it.
COPIED_COLUMNS = (
    "time",
    "symbol",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "created_at",
    "instrument_id",
    "off_tape",
    "provider",
)
_COLUMN_LIST = sql.SQL(", ").join(sql.Identifier(c) for c in COPIED_COLUMNS)
_TABLE = sql.Identifier(MINUTE_OHLCV_TABLE)


@dataclass(frozen=True)
class Week:
    """One chunk of production's grid."""

    start: datetime

    @property
    def end(self) -> datetime:
        return self.start + MINUTE_OHLCV_CHUNK_INTERVAL

    @property
    def read_end(self) -> datetime:
        """Where the restored history ends in it: the last week is cut short."""
        return min(self.end, CUTOFF)

    def __str__(self) -> str:
        return f"week {self.start:%Y-%m-%d}"


@dataclass(frozen=True)
class WeekResult:
    week: Week
    rows: int
    loaded: bool
    """False when production already held the week."""


def all_weeks() -> list[Week]:
    """Every week of the history, newest first."""
    weeks = []
    start = FIRST_WEEK
    while start < CUTOFF:
        weeks.append(Week(start))
        start += MINUTE_OHLCV_CHUNK_INTERVAL
    return weeks[::-1]


def connect(conninfo: str, *, read_only: bool) -> psycopg.Connection[Any]:
    """A load connection. The checksum is taken over text, so both sides print
    times in UTC."""
    conn = psycopg.connect(conninfo, autocommit=True, row_factory=tuple_row)
    conn.execute(
        "SELECT set_config('TimeZone', 'UTC', false),"
        " set_config('statement_timeout', %s, false),"
        " set_config('default_transaction_read_only', %s, false)",
        (
            f"{int(LOAD_STATEMENT_TIMEOUT.total_seconds() * 1000)}ms",
            "on" if read_only else "off",
        ),
    )
    return conn


def count_bars(conn: psycopg.Connection[Any], start: datetime, end: datetime) -> int:
    query = sql.SQL("SELECT count(*) FROM {} WHERE time >= %s AND time < %s")
    row = conn.execute(query.format(_TABLE), (start, end)).fetchone()
    assert row is not None
    return int(row[0])


def weeks_left(backup: str, production: str) -> list[tuple[Week, int]]:
    """The weeks production does not hold as the backup supplies them, newest
    first, with the backup's rows. The counts take about a minute on each side."""
    with (
        connect(backup, read_only=True) as source,
        connect(production, read_only=True) as target,
    ):
        counted = (
            (
                week,
                count_bars(source, week.start, week.read_end),
                count_bars(target, week.start, week.end),
            )
            for week in all_weeks()
        )
        return [(week, rows) for week, rows, stored in counted if stored != rows]


def load_week(
    backup: psycopg.Connection[Any],
    production: psycopg.Connection[Any],
    symbols: SymbolMap,
    week: Week,
) -> WeekResult:
    """Load the week unless production holds it already.

    Raises :class:`MinuteRestoreRefused`, naming the week, when production holds
    another number of bars, when what arrived differs from the backup, and on
    any database error. The week is then as it was.
    """
    try:
        expected = count_bars(backup, week.start, week.read_end)
        stored = count_bars(production, week.start, week.end)
        if stored == expected:
            return WeekResult(week, expected, loaded=False)
        if stored:
            raise MinuteRestoreRefused(
                f"{week}: production holds {stored:,} bars and the backup supplies "
                f"{expected:,}. Something else wrote to it."
            )
        chunk = _ensure_chunk(production, week)
        source = _source_query(symbols, week)
        with production.transaction():
            _copy(backup, production, source)
            _require_equal(backup, production, source, week)
            _compress(production, chunk)
    except psycopg.Error as exc:
        raise MinuteRestoreRefused(f"{week}: {type(exc).__name__}: {exc}") from exc
    return WeekResult(week, expected, loaded=True)


def _ensure_chunk(production: psycopg.Connection[Any], week: Week) -> str:
    """The week's chunk, created empty in its own transaction if absent.

    A chunk created inside the load transaction would lock the table until the
    commit, and the workers would run one after another.
    """
    chunk = _find_chunk(production, week)
    if chunk is None:
        start, end = (_microseconds(t) for t in (week.start, week.end))
        production.execute(
            "SELECT _timescaledb_functions.create_chunk(%s::regclass,"
            " jsonb_build_object('time', jsonb_build_array(%s::bigint, %s::bigint)))",
            (MINUTE_OHLCV_TABLE, start, end),
        )
        chunk = _find_chunk(production, week)
    if chunk is None:
        raise MinuteRestoreRefused(f"{week}: production has no chunk of its range")
    return chunk


def _find_chunk(production: psycopg.Connection[Any], week: Week) -> str | None:
    row = production.execute(
        "SELECT format('%%I.%%I', chunk_schema, chunk_name)"
        " FROM timescaledb_information.chunks"
        " WHERE hypertable_name = %s AND range_start = %s AND range_end = %s",
        (MINUTE_OHLCV_TABLE, week.start, week.end),
    ).fetchone()
    return None if row is None else str(row[0])


def _microseconds(instant: datetime) -> int:
    """Since 1970 UTC, the unit of a hypertable's time slices."""
    return (instant - datetime(1970, 1, 1, tzinfo=UTC)) // timedelta(microseconds=1)


def _source_query(symbols: SymbolMap, week: Week) -> sql.Composed:
    """The week's bars as production will hold them. The bounds are literals,
    because ``COPY (query)`` takes no parameters."""
    mapped = mapped_symbol(symbols, "b", "time")
    supplied: dict[str, sql.Composable] = {
        "symbol": mapped.symbol,
        "provider": sql.SQL("{}::text").format(
            sql.Literal(str(MinuteProviderName.EODHD))
        ),
    }
    return sql.SQL(
        "SELECT {columns} FROM {table} b {join}"
        " WHERE b.time >= {start} AND b.time < {end}"
    ).format(
        columns=sql.SQL(", ").join(
            sql.SQL("{} AS {}").format(
                supplied.get(c, sql.Identifier("b", c)), sql.Identifier(c)
            )
            for c in COPIED_COLUMNS
        ),
        table=_TABLE,
        join=mapped.join,
        start=sql.Literal(week.start),
        end=sql.Literal(week.read_end),
    )


def _copy(
    backup: psycopg.Connection[Any],
    production: psycopg.Connection[Any],
    source: sql.Composed,
) -> None:
    read = sql.SQL("COPY ({} ORDER BY symbol, time) TO STDOUT (FORMAT BINARY)")
    write = sql.SQL("COPY {} ({}) FROM STDIN (FORMAT BINARY)")
    with (
        production.cursor().copy(write.format(_TABLE, _COLUMN_LIST)) as into,
        backup.cursor().copy(read.format(source)) as out,
    ):
        for block in out:
            into.write(block)


def _require_equal(
    backup: psycopg.Connection[Any],
    production: psycopg.Connection[Any],
    source: sql.Composed,
    week: Week,
) -> None:
    """Refuse the week unless both sides give one count and one checksum."""
    stored = sql.SQL("SELECT {} FROM {} WHERE time >= {} AND time < {}").format(
        _COLUMN_LIST, _TABLE, sql.Literal(week.start), sql.Literal(week.end)
    )
    supplied, arrived = _fingerprint(backup, source), _fingerprint(production, stored)
    if arrived != supplied:
        raise MinuteRestoreRefused(
            f"{week}: the bars that arrived differ from the backup's: count and "
            f"checksum {arrived} instead of {supplied}"
        )


def _fingerprint(
    conn: psycopg.Connection[Any], query: sql.Composed
) -> tuple[int, int | None]:
    """Row count, and a sum of row hashes, which does not depend on order."""
    row = conn.execute(
        sql.SQL(
            "SELECT count(*), sum(hashtextextended(ROW({})::text, 0)) FROM ({}) AS bars"
        ).format(_COLUMN_LIST, query)
    ).fetchone()
    assert row is not None
    return int(row[0]), None if row[1] is None else int(row[1])


def _compress(production: psycopg.Connection[Any], chunk: str) -> None:
    production.execute("SELECT compress_chunk(%s::regclass)", (chunk,))


def wait_for_base_backup(
    production: psycopg.Connection[Any],
    *,
    clock: Callable[[], float],
    sleep: Callable[[float], object],
    stopped: Callable[[], bool] = lambda: False,
) -> None:
    """Wait until no base backup runs, or until the run is stopped.

    A running base backup stores all the write-ahead log the load writes, about
    2.8 GB for each recent week.
    """
    began = clock()
    while production.execute(_BASE_BACKUP_QUERY).fetchone() is not None:
        if clock() - began >= BASE_BACKUP_MAX_WAIT.total_seconds():
            raise MinuteRestoreRefused(
                f"a base backup is still running after {BASE_BACKUP_MAX_WAIT}"
            )
        sleep(BASE_BACKUP_POLL.total_seconds())
        if stopped():
            return


class _Loader:
    """What the workers share: the weeks left, the results and the errors."""

    def __init__(
        self,
        backup: str,
        production: str,
        symbols: SymbolMap,
        weeks: Iterable[Week],
        say: Callable[[str], None],
    ) -> None:
        self._backup, self._production = backup, production
        self._symbols = symbols
        self._weeks = deque(weeks)
        self._total = len(self._weeks)
        self._say = say
        self._lock = threading.Lock()
        self._began = time.monotonic()
        self.stop = threading.Event()
        self.errors: list[Exception] = []
        self.results: list[WeekResult] = []

    def work(self) -> None:
        """Load weeks until none is left or a worker has failed."""
        try:
            with (
                connect(self._backup, read_only=True) as backup,
                connect(self._production, read_only=False) as production,
            ):
                while (week := self._next(production)) is not None:
                    self._finished(load_week(backup, production, self._symbols, week))
        except Exception as exc:
            with self._lock:
                self.errors.append(exc)
            self.stop.set()
            raise

    def _next(self, production: psycopg.Connection[Any]) -> Week | None:
        wait_for_base_backup(
            production,
            clock=time.monotonic,
            sleep=self.stop.wait,
            stopped=self.stop.is_set,
        )
        with self._lock:
            if self.stop.is_set() or not self._weeks:
                return None
            return self._weeks.popleft()

    def _finished(self, result: WeekResult) -> None:
        with self._lock:
            self.results.append(result)
            loaded = sum(r.rows for r in self.results if r.loaded)
            rate = loaded / (time.monotonic() - self._began)
            what = "loaded" if result.loaded else "already there"
            self._say(
                f"{result.week}: {result.rows:,} rows {what}; "
                f"{len(self.results):,} of {self._total:,} weeks, "
                f"{loaded:,} rows loaded, {rate:,.0f} rows/s"
            )


def load_history(
    backup: str,
    production: str,
    symbols: SymbolMap,
    weeks: Iterable[Week],
    say: Callable[[str], None],
) -> list[WeekResult]:
    """Load the weeks in the given order with :data:`LOAD_WORKERS` workers.

    The raw table's compression job is paused meanwhile, so that it cannot take
    a chunk that was created and not yet loaded. When a worker fails, the others
    finish the week they are on and the first error is raised.
    """
    loader = _Loader(backup, production, symbols, weeks, say)
    try:
        _schedule_compression(production, False)
        with ThreadPoolExecutor(LOAD_WORKERS) as pool:
            try:
                wait([pool.submit(loader.work) for _ in range(LOAD_WORKERS)])
            finally:
                # Also on Ctrl-C: leaving the pool waits for the workers.
                loader.stop.set()
    finally:
        _schedule_compression(production, True)
    if loader.errors:
        raise loader.errors[0]
    return loader.results


def _schedule_compression(production: str, scheduled: bool) -> None:
    """Pause or resume the raw table's job, on a connection of its own: one held
    through the load could be gone when the job has to be resumed."""
    with psycopg.connect(production, autocommit=True, row_factory=dict_row) as conn:
        set_scheduled(conn, jobs(conn, MINUTE_OHLCV_TABLE), scheduled)
