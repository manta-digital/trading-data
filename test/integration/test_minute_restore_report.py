"""The volume report judges as ``mt data minute-volume`` does (slice 179)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime
from typing import Any
from unittest.mock import patch

import psycopg
import pytest
from minute_volume_support import load_market, seed_market
from script_loader import load_script
from typer.testing import CliRunner

from manta_trading.cli.app import app
from manta_trading.data.quality.minute_volume import open_read_only

report: Any = load_script("cutover_179_report")

FIRST, LAST = date(2026, 12, 1), date(2026, 12, 4)
#: After every split in the fixtures.
TODAY = date(2026, 12, 15)


@pytest.fixture(scope="module")
def loaded_db(module_migrated_db: str) -> str:
    with psycopg.connect(module_migrated_db) as conn:
        for session in (FIRST, LAST):
            seed_market(conn, session, load_market(session))
    return module_migrated_db


@pytest.fixture
def conn(loaded_db: str) -> Iterator[psycopg.Connection[Any]]:
    with open_read_only(loaded_db) as opened:
        yield opened


def test_the_note_has_the_commands_lines(
    loaded_db: str, conn: psycopg.Connection[Any]
) -> None:
    judged = report.judge_sessions(conn, today=TODAY, first=FIRST, last=LAST)
    now = datetime(TODAY.year, TODAY.month, TODAY.day, 12, tzinfo=UTC)
    with patch("manta_trading.cli.commands.minute_volume._utc_now", lambda: now):
        shown = CliRunner().invoke(
            app,
            ["data", "minute-volume", "--from", str(FIRST), "--to", str(LAST),
             "--db-url", loaded_db],
        )  # fmt: skip
    lines = shown.stdout.splitlines()
    # The two seeded sessions, and the two between them without any bars.
    assert len(judged) == len(lines) == 4
    assert "liquid symbols off daily volume" in lines[0]
    assert "liquid symbols off daily volume" in lines[-1]
    assert "\n".join(lines) in report.volume_note(judged, TODAY)


def test_a_range_without_sessions_is_refused(conn: psycopg.Connection[Any]) -> None:
    with pytest.raises(report.ReportFailed, match="holds no session"):
        report.judge_sessions(
            conn, today=TODAY, first=date(2019, 1, 2), last=date(2019, 1, 4)
        )


def test_a_session_that_cannot_be_read_is_named(
    conn: psycopg.Connection[Any],
) -> None:
    def too_slow(conn: psycopg.Connection[Any], *_args: Any, **_named: Any) -> None:
        conn.execute("SET statement_timeout = '1ms'")
        conn.execute("SELECT pg_sleep(1)")

    with (
        patch.object(report, "read_symbol_volumes", too_slow),
        pytest.raises(report.ReportFailed, match="session 2026-12-01: .*timeout"),
    ):
        report.judge_sessions(conn, today=TODAY, first=FIRST, last=LAST)
