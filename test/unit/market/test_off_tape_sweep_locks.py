"""Off-tape sweep locking, deferral and limits (#36), without a database."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from unittest.mock import MagicMock

import pandas as pd
import psycopg
import pytest

from manta_trading.constants import (
    OFF_TAPE_SWEEP_LOCK_TIMEOUT,
    OFF_TAPE_SWEEP_STATEMENT_TIMEOUT,
)
from manta_trading.market.maintenance import off_tape_sweep
from manta_trading.market.maintenance.off_tape_sweep import (
    Chunk,
    context_chunks,
    plan,
    run_sweep,
    sweep_chunk,
)


def _chunk(name: str, start_day: int, end_day: int) -> Chunk:
    """A weekly chunk on TimescaleDB's Thursday 00:00 UTC origin."""
    return Chunk(
        f"_timescaledb_internal.{name}",
        datetime(2026, 1, start_day, tzinfo=UTC),
        datetime(2026, 1, end_day, tzinfo=UTC),
        compressed=False,
    )


# 2026-01-08 is a Thursday. Each chunk's first ET day starts on the Wednesday
# evening before (ET is UTC-5), so every chunk's widened read reaches both
# neighbours.
A = _chunk("a", 1, 8)
B = _chunk("b", 8, 15)
C = _chunk("c", 15, 22)


def test_context_is_both_neighbours_of_an_inner_chunk() -> None:
    assert context_chunks([A, B, C], B) == [A, C]


def test_context_is_empty_without_neighbours() -> None:
    assert context_chunks([B], B) == []


@pytest.fixture
def three_pending(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(off_tape_sweep, "list_chunks", lambda conn: [A, B, C])
    monkeypatch.setattr(off_tape_sweep, "unevaluated_chunks", lambda conn: [A, B, C])


@pytest.mark.usefixtures("three_pending")
def test_pass_defers_every_chunk_that_would_lock_the_newest(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(off_tape_sweep, "minute_pass_running", lambda conn: True)
    swept = plan(MagicMock())
    assert swept.pending == [A]
    assert swept.deferred == [B, C]


@pytest.mark.usefixtures("three_pending")
def test_nothing_deferred_without_a_pass(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(off_tape_sweep, "minute_pass_running", lambda conn: False)
    swept = plan(MagicMock())
    assert swept.pending == [A, B, C]
    assert swept.deferred == []


def test_chunk_transaction_sets_limits_and_locks_context_first(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(off_tape_sweep, "_checksum", lambda conn, chunk: (1, 2))
    monkeypatch.setattr(
        off_tape_sweep,
        "chunk_masks",
        lambda conn, chunk: pd.DataFrame({"symbol": [], "time": [], "mask": []}),
    )
    monkeypatch.setattr(off_tape_sweep, "write_masks", lambda conn, masks: 0)
    monkeypatch.setattr(
        off_tape_sweep, "minute_writer_lock", lambda conn: conn.execute("SHARE")
    )
    conn = MagicMock()
    sweep_chunk(conn, B, [A, C])
    sql = [call.args[0] for call in conn.execute.call_args_list]
    assert f"SET LOCAL statement_timeout = '{OFF_TAPE_SWEEP_STATEMENT_TIMEOUT}'" in sql
    assert f"LOCK TABLE {A.name}, {C.name}, {B.name} IN EXCLUSIVE MODE" in sql
    assert sql.index(f"LOCK TABLE {A.name}, {C.name}, {B.name} IN EXCLUSIVE MODE") > (
        sql.index(f"SET LOCAL statement_timeout = '{OFF_TAPE_SWEEP_STATEMENT_TIMEOUT}'")
    )
    # The publish lock comes before every other lock, with its wait bounded.
    share = sql.index("SHARE")
    assert sql.index(f"SET LOCAL lock_timeout = '{OFF_TAPE_SWEEP_LOCK_TIMEOUT}'") < (
        share
    )
    assert "LOCK TABLE" in sql[share + 1]


def test_deadlock_skips_the_chunk_and_retries_it_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(off_tape_sweep, "list_chunks", lambda conn: [A])
    monkeypatch.setattr(
        off_tape_sweep,
        "plan",
        lambda conn: off_tape_sweep.SweepPlan([A], []),
    )
    attempts: list[str] = []

    def deadlock(conn: Any, chunk: Chunk, context: list[Chunk]) -> Any:
        attempts.append(chunk.name)
        raise psycopg.errors.DeadlockDetected("deadlock detected")

    monkeypatch.setattr(off_tape_sweep, "sweep_chunk", deadlock)
    conn = MagicMock(autocommit=True)
    report = run_sweep(conn)
    assert attempts == [A.name, A.name]
    assert report.unlocked == [A.name]
    assert report.done == []
