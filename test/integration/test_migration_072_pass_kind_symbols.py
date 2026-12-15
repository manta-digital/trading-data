"""Integration tests: migration 072 (pass_runs admits symbols, slice 176).

Same shape as the 060 test. A fresh apply renders the CHECK from the current
enum, so the fixture rewinds to production's state at 071: the CHECK rendered
from an explicit tuple of the kinds that existed then, 072 not recorded.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

import psycopg
import pytest

from manta_trading.data.acquisition.pass_runs import PassKind
from manta_trading.market.timescale_minute_db import TimescaleMinuteDataDB

_MIGRATION_ID = "072_pass_kind_symbols"
_KINDS_BEFORE_SYMBOLS = ("accounting", "daily", "health", "kalshi", "minute", "tick")


def _apply(url: str) -> list[str]:
    db = TimescaleMinuteDataDB(conninfo=url)
    try:
        return db.apply_schema_migrations()
    finally:
        db.close()


def _rewind_to_071(url: str) -> None:
    kinds = ", ".join(f"'{kind}'" for kind in _KINDS_BEFORE_SYMBOLS)
    with psycopg.connect(url) as conn:
        conn.execute("ALTER TABLE pass_runs DROP CONSTRAINT pass_runs_pass_check")
        conn.execute(
            "ALTER TABLE pass_runs ADD CONSTRAINT pass_runs_pass_check "
            f"CHECK (pass IN ({kinds}))"
        )
        conn.execute(
            "DELETE FROM schema_migrations WHERE migration_id = %s", (_MIGRATION_ID,)
        )


def _insert(url: str, kind: str) -> None:
    with psycopg.connect(url) as conn:
        conn.execute(
            "INSERT INTO pass_runs (run_id, pass, hostname, pid, started_at) "
            "VALUES (%s, %s, 'testhost', 1234, %s)",
            (uuid.uuid4(), kind, datetime(2026, 12, 15, 0, 35, tzinfo=UTC)),
        )


@pytest.fixture
def at_071(ephemeral_db: str) -> str:
    _apply(ephemeral_db)
    _rewind_to_071(ephemeral_db)
    return ephemeral_db


def test_the_rewound_database_rejects_symbols(at_071: str) -> None:
    with pytest.raises(psycopg.errors.CheckViolation):
        _insert(at_071, PassKind.SYMBOLS.value)


def test_072_applies_and_admits_every_kind(at_071: str) -> None:
    assert _apply(at_071) == [_MIGRATION_ID]
    for kind in PassKind:
        _insert(at_071, kind.value)


def test_unknown_pass_is_still_rejected_and_reapply_is_a_noop(at_071: str) -> None:
    _apply(at_071)
    with pytest.raises(psycopg.errors.CheckViolation):
        _insert(at_071, "sideways")
    assert _apply(at_071) == []
