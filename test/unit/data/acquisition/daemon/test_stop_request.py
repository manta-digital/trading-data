"""Asking a running pass to stop (slice 180 D10)."""

from __future__ import annotations

import threading
from datetime import UTC, datetime, timedelta

import psycopg
import pytest

from manta_trading.data.acquisition.daemon import stop_request
from manta_trading.data.acquisition.daemon.stop_request import StopRequest


class Connection:
    """Counts the cancels it gets; the first one fails."""

    def __init__(self) -> None:
        self.cancels = 0
        self.twice = threading.Event()

    def cancel_safe(self) -> None:
        self.cancels += 1
        if self.cancels == 1:
            raise psycopg.OperationalError("no answer")
        self.twice.set()


@pytest.fixture(autouse=True)
def short_poll(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(stop_request, "_POLL_S", 0.001)


def test_it_goes_on_until_asked_or_out_of_time() -> None:
    now = datetime(2026, 12, 9, tzinfo=UTC)
    stop = StopRequest(clock=lambda: now)
    assert stop.should_continue()

    stop.deadline = now + timedelta(microseconds=1)
    assert stop.should_continue()
    stop.deadline = now
    assert not stop.should_continue()
    assert not stop.requested

    stop.deadline = None
    stop.request()
    assert stop.requested
    assert not stop.should_continue()


def test_the_statement_is_cancelled_until_the_block_ends() -> None:
    stop, conn = StopRequest(), Connection()
    stop.request()

    with stop.cancels(conn):  # type: ignore[arg-type]
        assert conn.twice.wait(5)

    after = conn.cancels
    assert not [t for t in threading.enumerate() if t.name == "stop-request"]
    assert conn.cancels == after


def test_nothing_is_cancelled_without_a_request() -> None:
    stop, conn = StopRequest(), Connection()

    with stop.cancels(conn):  # type: ignore[arg-type]
        assert not conn.twice.wait(0.05)

    assert conn.cancels == 0
