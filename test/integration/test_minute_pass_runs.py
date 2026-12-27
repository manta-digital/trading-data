"""The minute pass with the real loader and database, and a real SIGTERM (180 D10)."""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from collections.abc import Callable, Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import psycopg
import pytest
from alpaca_minutes_support import FakeTradesClient, add_instrument, emptied_database

from manta_trading.data.acquisition.alpaca_minutes.loader import connect_loader
from manta_trading.data.acquisition.daemon.minute_exit import MINUTE_EXIT_OK
from manta_trading.data.acquisition.daemon.minute_pass import MinutePass
from manta_trading.data.acquisition.daemon.pass_run_recorder import PassRunRecorder
from manta_trading.data.acquisition.daemon.stop_request import StopRequest
from manta_trading.data.acquisition.pass_runs import PassRunRepository

NOW = datetime(2026, 12, 10, 1, 25, tzinfo=UTC)
"""2026-12-07, 12-08 and 12-09 are due."""

_TEST_ROOT = Path(__file__).parents[1]


@pytest.fixture
def db_url(provisioned_roles: tuple[str, str]) -> str:
    return provisioned_roles[0]


@pytest.fixture
def admin(db_url: str) -> Iterator[psycopg.Connection[Any]]:
    yield from emptied_database(db_url)


@pytest.fixture
def run_pass(db_url: str) -> Callable[[], int]:
    def run() -> int:
        recorder = PassRunRecorder(
            PassRunRepository(lambda: psycopg.connect(db_url)), lambda: NOW
        )
        minute_pass = MinutePass(
            connect=lambda: connect_loader(db_url),
            client=FakeTradesClient({}),
            recorder=recorder,
            clock=lambda: NOW,
        )
        return minute_pass.run(StopRequest(clock=lambda: NOW))

    return run


def finish_history(admin: psycopg.Connection[Any]) -> None:
    admin.execute(
        "INSERT INTO minute_session_loads (session_date, status, provider, span_start,"
        " span_end, symbols, symbols_kept, bars, published_at)"
        " SELECT session_date, 'kept', 'alpaca', session_open_utc, session_close_utc,"
        " 1, 1, 0, now() FROM trading_sessions WHERE calendar_id = 'NYSE'"
        " AND session_date >= '2023-06-20' AND session_date < '2026-12-07'"
    )


def test_a_night_with_due_sessions_and_the_one_after(
    admin: psycopg.Connection[Any], run_pass: Callable[[], int]
) -> None:
    finish_history(admin)
    add_instrument(admin, "AAA")

    assert run_pass() == MINUTE_EXIT_OK
    assert run_pass() == MINUTE_EXIT_OK

    rows = admin.execute(
        "SELECT walk_anchor_at, outcome, exit_code, progress_done, progress_total"
        ", detail FROM pass_runs ORDER BY walk_anchor_at NULLS LAST"
    ).fetchall()
    assert rows == [
        (
            NOW,
            "COMPLETE",
            0,
            3,
            3,
            "3 sessions finished · 0 left · 3 requests",
        ),
        (None, "COMPLETE", 0, 0, 0, "0 sessions finished · 0 left · 0 requests"),
    ]


_SLOW_PASS = """
import sys, time
from datetime import UTC, datetime
import psycopg
from alpaca_minutes_support import FakeTradesClient
from manta_trading.constants import CycleGranularity
from manta_trading.data.acquisition.alpaca_minutes.loader import connect_loader
from manta_trading.data.acquisition.daemon.minute_pass import MinutePass
from manta_trading.data.acquisition.daemon.runner import Runner, RunnerConfig
from manta_trading.data.acquisition.quota import QuotaBucket

url = sys.argv[1]
now = datetime(2026, 12, 10, 1, 25, tzinfo=UTC)

def slow(count):
    print("request", count, flush=True)
    time.sleep(0.5)

minute_pass = MinutePass(
    connect=lambda: connect_loader(url),
    client=FakeTradesClient({}, on_request=slow),
    clock=lambda: now,
)
runner = Runner(
    RunnerConfig(
        granularities=frozenset({CycleGranularity.MINUTE}),
        terminate_when_drained=True,
    ),
    QuotaBucket(),
    lambda: psycopg.connect(url),
    run_minute_cycle=minute_pass.run,
    clock=lambda: now,
)
sys.exit(runner.start())
"""


def test_sigterm_ends_a_real_process_within_seconds(
    admin: psycopg.Connection[Any], db_url: str
) -> None:
    """The history has hundreds of sessions, each a request of half a second."""
    add_instrument(admin, "AAA")
    process = subprocess.Popen(
        [sys.executable, "-c", _SLOW_PASS, db_url],
        env={**os.environ, "PYTHONPATH": str(_TEST_ROOT)},
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert process.stdout is not None
        assert process.stdout.readline().strip() == "request 1"
        asked = time.monotonic()
        process.send_signal(signal.SIGTERM)
        assert process.wait(timeout=30) == MINUTE_EXIT_OK
        assert time.monotonic() - asked < 10
    finally:
        process.kill()
        process.communicate()
    listed = admin.execute("SELECT count(*) FROM minute_session_loads").fetchone()
    assert listed == (0,)
