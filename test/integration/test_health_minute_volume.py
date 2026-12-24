"""Integration tests: ``minute volume vs daily`` in ``mt data health`` (slice 178).

``gather`` runs on a connection opened as ``data_health`` opens it, at a time
when 2026-12-08 is the judged session.
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Any
from unittest.mock import patch

import psycopg
import pytest
from kalshi_support.schema import apply_kalshi_track
from minute_volume_support import load_market, seed_market
from typer.testing import CliRunner

from manta_trading.cli.app import app
from manta_trading.cli.commands import health_minute_volume
from manta_trading.cli.commands.health import HealthCheck, gather
from manta_trading.cli.commands.health_minute_volume import (
    MINUTE_VOLUME_CHECK,
    gather_minute_volume,
)
from manta_trading.cli.commands.minute_session_mass import TradingSessionBounds
from manta_trading.config import Settings

SESSION = date(2026, 12, 8)
BOUNDS = TradingSessionBounds(
    session_open_utc=datetime(2026, 12, 8, 14, 30, tzinfo=UTC),
    session_close_utc=datetime(2026, 12, 8, 21, tzinfo=UTC),
)
AT = datetime(2026, 12, 9, 17, tzinfo=UTC)

#: After every split in the fixture, the last of which is dated 2026-12-11.
AFTER_SPLITS = datetime(2026, 12, 14, 17, tzinfo=UTC)
FIXTURE_DETAIL = (
    "2026-12-08: 95.3% of 2,277 liquid symbols off daily volume by more than 5% "
    "(limit 25%); 49 above, 2,122 below; median 0.66; 41 more without bars"
)


@pytest.fixture(scope="module")
def loaded_db(module_migrated_db: str) -> str:
    """The market fixture of 2026-12-08, minutes included."""
    with psycopg.connect(module_migrated_db) as conn:
        seed_market(conn, SESSION, load_market(SESSION))
    return module_migrated_db


@pytest.fixture
def parked_db(migrated_db: str) -> str:
    """Daily bars and no minute bars, with the Kalshi tables ``gather`` reads."""
    apply_kalshi_track(migrated_db)
    with psycopg.connect(migrated_db) as conn:
        seed_market(conn, SESSION, load_market(SESSION), minutes=False)
    return migrated_db


def _gather(url: str) -> list[HealthCheck]:
    with psycopg.connect(url) as conn:
        return gather(conn, Settings(_env_file=None), now=lambda: AT)


def _row(checks: list[HealthCheck]) -> HealthCheck:
    (row,) = [c for c in checks if c.name == MINUTE_VOLUME_CHECK]
    return row


def test_parked_minutes_are_informational_and_a_timeout_stops_nothing(
    parked_db: str,
) -> None:
    """One database for both cases: building one takes the full migration chain."""
    checks = _gather(parked_db)
    row = _row(checks)
    assert (row.ok, row.counted) == (False, False)
    assert row.detail.startswith("2026-12-08: no minute bars to compare: ")
    others = [c for c in checks if c is not row]
    assert sum(c.counted and not c.ok for c in checks) == sum(
        c.counted and not c.ok for c in others
    )

    def slow(conn: psycopg.Connection[Any], *args: Any, **kwargs: Any) -> None:
        conn.execute("SELECT pg_sleep(2)")

    with (
        patch.object(
            health_minute_volume, "HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT", "100ms"
        ),
        patch.object(health_minute_volume, "read_symbol_volumes", slow),
    ):
        timed_out = _gather(parked_db)
    row = _row(timed_out)
    assert (row.ok, row.counted) == (False, True)
    assert "100ms statement timeout" in row.detail
    assert [c.name for c in timed_out] == [c.name for c in checks]
    names = [c.name for c in timed_out]
    after = names[names.index(MINUTE_VOLUME_CHECK) + 1 :]
    assert {"off-tape unevaluated", "off-tape share", "kalshi trades"} <= set(after)


def test_the_fixture_session_fails_with_its_counts(loaded_db: str) -> None:
    with psycopg.connect(loaded_db) as conn:
        check = gather_minute_volume(conn, BOUNDS, now=AFTER_SPLITS)
    assert (check.ok, check.counted) == (False, True)
    assert check.detail == FIXTURE_DETAIL


def test_the_command_prints_the_rows_detail(loaded_db: str) -> None:
    """It runs at today's date, which is after every split in the fixture."""
    result = CliRunner().invoke(
        app, ["data", "minute-volume", "--from", str(SESSION), "--db-url", loaded_db]
    )
    assert result.exit_code == 1, result.output
    assert result.stdout == f"FAIL {FIXTURE_DETAIL}\n"
