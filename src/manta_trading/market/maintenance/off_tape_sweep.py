"""Mark all ``minute_ohlcv`` history with off-tape masks (slice 171).

One chunk per transaction, oldest first, single process (design "Sweep"):

    SET LOCAL lock_timeout, statement_timeout
      -> share the minute publish lock (waits for a session being published)
      -> LOCK the chunk and every chunk its widened read touches
         (inserts wait, reads continue)
      -> raw checksum -> read the chunk's bars widened to whole ET days
      -> masks per symbol-day -> decompress_chunk (if compressed)
      -> UPDATE every row of the chunk, trade-built bars excepted
      -> raw checksum -> compress_chunk
      -> COMMIT

The locks come first so no insert lands anywhere the sweep reads between the
read and the write. That includes the neighbour chunks holding the context of
a day that crosses a chunk edge (#36): an insert there, uncommitted when the
sweep read, would re-mark only masks that differ from what it saw before this
commit, so the sweep's older mask could survive. Context chunks are locked
before the chunk itself, so in a deadlock with an insert the sweep is the
waiter that times out first, and it treats the deadlock like a lock timeout.

Progress is data state: a chunk is pending while it holds any ``NULL`` mark,
so a rerun skips finished chunks and redoes an interrupted one. The newest
chunk, and any chunk whose widened read reaches it, is deferred while a
minute pass is running, so acquisition never waits on a chunk rewrite.

Failure handling (#36):

- lock timeout or deadlock: skip the chunk and retry it once at the end;
- checksum mismatch: roll back and stop;
- a statement over ``OFF_TAPE_SWEEP_STATEMENT_TIMEOUT``, a dropped connection
  (TCP keepalives on the CLI's connection detect a dead peer) or any other
  error: the transaction rolls back (the server aborts it when the client is
  gone), the error is logged and re-raised, and the process exits non-zero;
- a commit whose acknowledgement was lost: nothing to repair. The rerun reads
  the data: a committed chunk holds no ``NULL`` mark and is skipped, an
  uncommitted one is redone.
"""

from __future__ import annotations

import time as clock
from contextlib import nullcontext
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

import pandas as pd
import psycopg
from psycopg.rows import tuple_row

from manta_trading.constants import (
    MINUTE_OHLCV_TABLE,
    OFF_TAPE_DAY_TZ,
    OFF_TAPE_SWEEP_LOCK_TIMEOUT,
    OFF_TAPE_SWEEP_STATEMENT_TIMEOUT,
)
from manta_trading.data.acquisition.pass_runs import PassKind, PassRunRepository
from manta_trading.data.locking import minute_writer_lock
from manta_trading.data.quality.off_tape import mark_symbol_days
from manta_trading.data.quality.off_tape_store import (
    et_day_start,
    iter_symbol_frames,
    write_masks,
)
from manta_trading.logging import get_logger

logger = get_logger(__name__)

_CHUNKS = """
SELECT format('%%I.%%I', chunk_schema, chunk_name), range_start, range_end,
       is_compressed
FROM timescaledb_information.chunks
WHERE hypertable_name = %s
ORDER BY range_start
"""
_HAS_NULL = (
    "SELECT EXISTS (SELECT 1 FROM minute_ohlcv"
    " WHERE time >= %s AND time < %s AND off_tape IS NULL)"
)
#: Order-independent and constant-memory: no string_agg over millions of rows.
_RAW_CHECKSUM = """
SELECT count(*), sum(hashtextextended(
    concat_ws(',', symbol, time, open, high, low, close, volume), 0))
FROM minute_ohlcv WHERE time >= %s AND time < %s
"""


class ChecksumMismatch(RuntimeError):
    """Raw columns changed during a chunk rewrite; the chunk was rolled back."""


@dataclass(frozen=True)
class Chunk:
    """One ``minute_ohlcv`` chunk: qualified name, time range, compression."""

    name: str
    start: datetime
    end: datetime
    compressed: bool


@dataclass(frozen=True)
class ChunkResult:
    rows: int
    marked: int
    seconds: float


@dataclass
class SweepPlan:
    pending: list[Chunk]
    deferred: list[Chunk]


@dataclass
class SweepReport:
    done: list[str] = field(default_factory=list)
    unlocked: list[str] = field(default_factory=list)
    deferred: list[str] = field(default_factory=list)


def list_chunks(conn: psycopg.Connection[Any]) -> list[Chunk]:
    # Positional unpacking below: a caller's dict_row connection (the 172
    # cutover's) would yield column names, so ask for tuples explicitly.
    cur = conn.cursor(row_factory=tuple_row)
    rows = cur.execute(_CHUNKS, (MINUTE_OHLCV_TABLE,)).fetchall()
    return [
        Chunk(name, start, end, bool(compressed))
        for name, start, end, compressed in rows
    ]


def _has_null(conn: psycopg.Connection[Any], chunk: Chunk) -> bool:
    cur = conn.cursor(row_factory=tuple_row)
    row = cur.execute(_HAS_NULL, (chunk.start, chunk.end)).fetchone()
    return bool(row and row[0])


def minute_pass_running(conn: psycopg.Connection[Any]) -> bool:
    """True when ``pass_runs`` holds an open minute pass."""
    return bool(PassRunRepository(lambda: nullcontext(conn)).open_runs(PassKind.MINUTE))


def unevaluated_chunks(conn: psycopg.Connection[Any]) -> list[Chunk]:
    """Chunks holding at least one unevaluated (``NULL``) mark, oldest first.

    Empty once the history sweep is complete; slice 172's build waits for it.
    """
    return [chunk for chunk in list_chunks(conn) if _has_null(conn, chunk)]


def plan(conn: psycopg.Connection[Any]) -> SweepPlan:
    """Pending chunks oldest first.

    During a minute pass, a chunk that would lock the newest chunk (the
    newest itself, or one whose widened read reaches it) is held back.
    """
    chunks = list_chunks(conn)
    pending = unevaluated_chunks(conn)
    if not chunks or not minute_pass_running(conn):
        return SweepPlan(pending, [])
    newest = chunks[-1]
    held = [c for c in pending if newest in (c, *context_chunks(chunks, c))]
    return SweepPlan([c for c in pending if c not in held], held)


def _checksum(conn: psycopg.Connection[Any], chunk: Chunk) -> tuple[object, ...]:
    row = conn.execute(_RAW_CHECKSUM, (chunk.start, chunk.end)).fetchone()
    assert row is not None  # an aggregate without GROUP BY always returns a row
    return tuple(row)


def _widened(chunk: Chunk) -> tuple[datetime, datetime]:
    """The chunk's range widened to whole ET days at both edges."""
    first = chunk.start.astimezone(OFF_TAPE_DAY_TZ).date()
    last = (chunk.end - timedelta(microseconds=1)).astimezone(OFF_TAPE_DAY_TZ).date()
    return et_day_start(first), et_day_start(last + timedelta(days=1))


def context_chunks(chunks: list[Chunk], chunk: Chunk) -> list[Chunk]:
    """The other chunks the widened read of ``chunk`` touches, oldest first."""
    start, end = _widened(chunk)
    return [c for c in chunks if c != chunk and c.start < end and c.end > start]


def chunk_masks(conn: psycopg.Connection[Any], chunk: Chunk) -> pd.DataFrame:
    """Masks (``symbol, time, mask``) for every row inside ``chunk``, bars built
    from trades left out: those are marked when they are built (slice 180 D2)."""
    start, end = _widened(chunk)
    parts: list[pd.DataFrame] = []
    for bars in iter_symbol_frames(conn, start, end, trade_built=False):
        bars["mask"] = mark_symbol_days(bars)
        inside = (bars["time"] >= chunk.start) & (bars["time"] < chunk.end)
        parts.append(bars.loc[inside, ["symbol", "time", "mask"]])
    if not parts:
        return pd.DataFrame(columns=["symbol", "time", "mask"])
    return pd.concat(parts, ignore_index=True)


def sweep_chunk(
    conn: psycopg.Connection[Any], chunk: Chunk, context: list[Chunk]
) -> ChunkResult:
    """Rewrite one chunk's masks in one transaction (module docstring).

    ``context`` is ``context_chunks`` for ``chunk``: locked with it, first.
    """
    began = clock.perf_counter()
    locked = ", ".join(c.name for c in (*context, chunk))
    with conn.transaction():
        conn.execute(f"SET LOCAL lock_timeout = '{OFF_TAPE_SWEEP_LOCK_TIMEOUT}'")
        conn.execute(
            f"SET LOCAL statement_timeout = '{OFF_TAPE_SWEEP_STATEMENT_TIMEOUT}'"
        )
        minute_writer_lock(conn)
        conn.execute(f"LOCK TABLE {locked} IN EXCLUSIVE MODE")
        before = _checksum(conn, chunk)
        masks = chunk_masks(conn, chunk)
        if chunk.compressed:
            conn.execute("SELECT decompress_chunk(%s::regclass)", (chunk.name,))
        rows = write_masks(conn, masks)
        if _checksum(conn, chunk) != before:
            raise ChecksumMismatch(f"raw checksum changed in {chunk.name}")
        if chunk.compressed:
            conn.execute("SELECT compress_chunk(%s::regclass)", (chunk.name,))
    marked = int((masks["mask"] != 0).sum()) if rows else 0
    return ChunkResult(rows, marked, clock.perf_counter() - began)


def _attempt(
    conn: psycopg.Connection[Any],
    chunk: Chunk,
    context: list[Chunk],
    report: SweepReport,
) -> bool:
    """Sweep one chunk; False when its locks were not granted."""
    try:
        result = sweep_chunk(conn, chunk, context)
    except (psycopg.errors.LockNotAvailable, psycopg.errors.DeadlockDetected):
        # Design failure table: skip the locked chunk, retry it at the end.
        # A deadlock with an insert is the same contention (module docstring);
        # the transaction rolled back, so nothing is half-written.
        logger.warning("off-tape sweep: %s locked, skipped", chunk.name)
        return False
    except Exception:
        # ChecksumMismatch included: the chunk rolled back and the run stops.
        logger.exception("off-tape sweep: %s failed, rolled back", chunk.name)
        raise
    share = result.marked / result.rows if result.rows else 0.0
    logger.info(
        "off-tape sweep: %s rows=%d marked=%.3f%% elapsed=%.1fs",
        chunk.name,
        result.rows,
        share * 100,
        result.seconds,
    )
    report.done.append(chunk.name)
    return True


def run_sweep(conn: psycopg.Connection[Any]) -> SweepReport:
    """Sweep every pending chunk; lock-skipped chunks get one retry.

    ``conn`` must be in autocommit mode, so each chunk's ``transaction()``
    is a real transaction and its ``SET LOCAL`` ends with it.
    """
    if not conn.autocommit:
        raise ValueError("run_sweep needs an autocommit connection")
    chunks = list_chunks(conn)
    swept = plan(conn)
    report = SweepReport(deferred=[c.name for c in swept.deferred])
    locked: list[Chunk] = []
    for chunk in swept.pending:
        if not _attempt(conn, chunk, context_chunks(chunks, chunk), report):
            locked.append(chunk)
    for chunk in locked:  # one retry each, after everything else
        if not _attempt(conn, chunk, context_chunks(chunks, chunk), report):
            report.unlocked.append(chunk.name)
    return report
