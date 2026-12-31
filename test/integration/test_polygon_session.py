"""One process at a time calls Polygon (slice 195 D1)."""

from __future__ import annotations

import subprocess
import sys
import time

import psycopg
import pytest

from manta_trading.api.polygon import PolygonClient
from manta_trading.data.polygon_session import (
    PolygonLockHeldError,
    polygon_session,
)

HOLDER = """
import sys, time
from manta_trading.data.polygon_session import polygon_session
url = sys.argv[1]
sys.argv = ["/usr/bin/mt", "data", "daemon", "run", "--daily"]
with polygon_session(url, "key"):
    print("held", flush=True)
    time.sleep(60)
"""


def _wait_until_free(url: str) -> None:
    """Return once the lock can be taken; a killed backend needs a moment to go."""
    for _ in range(100):
        try:
            with polygon_session(url, "key"):
                return
        except PolygonLockHeldError:
            time.sleep(0.1)
    raise AssertionError("the lock is still held")


def test_the_lock_is_free_again_after_an_error(session_ephemeral_db: str) -> None:
    with pytest.raises(ZeroDivisionError):
        with polygon_session(session_ephemeral_db, "key") as client:
            assert isinstance(client, PolygonClient)
            raise ZeroDivisionError
    with polygon_session(session_ephemeral_db, "key"):
        pass


def test_a_second_process_is_told_who_has_it(session_ephemeral_db: str) -> None:
    url = session_ephemeral_db
    with subprocess.Popen(
        [sys.executable, "-c", HOLDER, url], stdout=subprocess.PIPE, text=True
    ) as first:
        try:
            assert first.stdout is not None
            assert first.stdout.readline() == "held\n"
            with pytest.raises(PolygonLockHeldError) as caught:
                with polygon_session(url, "key"):
                    raise AssertionError("both hold the lock")
            assert "mt data daemon run (database pid " in str(caught.value)
        finally:
            first.kill()
    _wait_until_free(url)


def test_a_lock_of_another_database_is_no_obstacle(
    session_ephemeral_db: str, ephemeral_db: str
) -> None:
    with polygon_session(session_ephemeral_db, "key"):
        with polygon_session(ephemeral_db, "key"):
            with psycopg.connect(ephemeral_db) as conn:
                assert conn.execute("SELECT 1").fetchone() == (1,)
