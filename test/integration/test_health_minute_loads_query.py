"""What the ``minute session loads`` row reads from the ledger (slice 180, D10)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from typing import Any

import psycopg
import pytest
from kalshi_support.schema import apply_kalshi_track

from manta_trading.cli.commands.health import gather
from manta_trading.cli.commands.health_minute_loads import (
    MINUTE_LOADS_CHECK,
    gather_minute_loads,
    read_minute_loads,
)
from manta_trading.config import Settings
from manta_trading.data.acquisition.alpaca_minutes.ledger import (
    SessionLoad,
    SessionLoadStatus,
    write_session_load,
)
from manta_trading.data.acquisition.alpaca_minutes.plan import read_history_weeks

LIVE = date(2026, 12, 8)
REPLACED = date(2026, 12, 3)
KEPT = date(2026, 12, 2)


@pytest.fixture
def conn(migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    apply_kalshi_track(migrated_db)  # which ``gather`` reads
    with psycopg.connect(migrated_db, autocommit=True) as conn:
        conn.execute("SET TIME ZONE 'UTC'")
        yield conn


def _load(
    conn: psycopg.Connection[Any],
    session: date,
    status: SessionLoadStatus,
    published_at: datetime,
    *,
    refreshed: bool,
) -> None:
    start = datetime(session.year, session.month, session.day, 14, 30, tzinfo=UTC)
    end = start + timedelta(hours=6)
    write_session_load(
        conn, SessionLoad(session, status, "alpaca", start, end, 5, 0, 9)
    )
    conn.execute(
        "UPDATE minute_session_loads SET published_at = %s, rollups_refreshed_at = %s"
        " WHERE session_date = %s",
        (published_at, published_at if refreshed else None, session),
    )


def test_the_ledger_is_read_and_a_kept_session_needs_no_refresh(
    migrated_db: str, conn: psycopg.Connection[Any]
) -> None:
    now = datetime.now(UTC)
    everything = sum(len(week.windows) for week in read_history_weeks(conn))
    assert everything > 800
    empty = gather_minute_loads(conn, now=now)
    assert (empty.ok, empty.detail) == (True, "no session is loaded yet")

    hour = timedelta(hours=1)
    # Due sessions are published every night and must not hide a quiet history.
    _load(conn, LIVE, SessionLoadStatus.LOADED, now - hour, refreshed=False)
    _load(conn, KEPT, SessionLoadStatus.KEPT, now - 60 * hour, refreshed=False)
    _load(conn, REPLACED, SessionLoadStatus.REPLACED, now - 50 * hour, refreshed=True)
    loads = read_minute_loads(conn)
    assert (loads.replaced, loads.kept, loads.left) == (1, 1, everything - 2)
    assert loads.first_load == now - 60 * hour
    assert loads.newest_history == now - 50 * hour
    assert loads.unrefreshed == ((LIVE, now - hour),)
    assert gather_minute_loads(conn, now=now).ok

    assert not gather_minute_loads(conn, now=now + 24 * hour).ok
    conn.execute("UPDATE minute_session_loads SET rollups_refreshed_at = now()")
    assert gather_minute_loads(conn, now=now + 22 * hour).ok
    quiet = gather_minute_loads(conn, now=now + 23 * hour)
    assert not quiet.ok and "none finished since" in quiet.detail

    with psycopg.connect(migrated_db) as fresh:
        checks = gather(fresh, Settings(_env_file=None), now=lambda: now)
    (row,) = [c for c in checks if c.name == MINUTE_LOADS_CHECK]
    assert row.ok and row.detail.startswith("history: 1 sessions replaced, 1 kept")
