"""The instrument metadata route when a read fails.

The client is built here with ``raise_server_exceptions=False``: the shared one
re-raises, so a ``500`` body is never seen through it.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import psycopg
import pytest
from fastapi.testclient import TestClient
from instrument_support import seed

from manta_trading.api_server import instrument_reads
from manta_trading.api_server.app import create_app

API = "/api/v1/instruments"
SECRET_TEXT = "connection to 192.0.2.7 lost"


@pytest.fixture
def client(instruments_db: str, instruments_tick_db: str) -> Iterator[TestClient]:
    app = create_app(db_url=instruments_db, tick_db_url=instruments_tick_db)
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


def _raising(error: type[psycopg.Error]) -> Any:
    def read(*_args: Any, **_kwargs: Any) -> Any:
        raise error(SECRET_TEXT)

    return read


@pytest.mark.parametrize(
    ("symbol", "detail"),
    [
        (seed.NO_CALENDAR, f"{seed.NO_CALENDAR} has no trading_calendar_id"),
        (seed.TWICE, f"'{seed.TWICE}' has more than one row in us_equity"),
    ],
)
def test_damaged_data_is_a_logged_500(
    client: TestClient, caplog: pytest.LogCaptureFixture, symbol: str, detail: str
) -> None:
    response = client.get(f"{API}/{symbol}")
    assert response.status_code == 500
    assert response.json() == {"error": "internal server error"}
    assert detail in caplog.text


@pytest.mark.parametrize(
    ("instrument_id", "read"),
    [
        (seed.LISTED, "calendar_by_id"),
        (seed.LISTED, "available_ranges"),
        (seed.KALSHI_ACTIVE, "price_steps"),
        # After the tick reads: the primary's fault is never the tick tier's 503.
        ("ESZ4", "session_bounds"),
        ("ES?market=cme_futures", "calendar_by_id"),
    ],
)
def test_a_primary_failure_is_a_sanitized_500(
    client: TestClient,
    caplog: pytest.LogCaptureFixture,
    monkeypatch: pytest.MonkeyPatch,
    instrument_id: str,
    read: str,
) -> None:
    monkeypatch.setattr(instrument_reads, read, _raising(psycopg.OperationalError))
    response = client.get(f"{API}/{instrument_id}")
    assert response.status_code == 500
    assert response.json() == {"error": "internal server error"}
    assert SECRET_TEXT in caplog.text


@pytest.mark.parametrize(
    ("instrument_id", "read"),
    [("ESZ4", "held_sessions"), ("ES?market=cme_futures", "held_session_bounds")],
)
def test_a_tick_connection_lost_during_a_read_is_a_503(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    instrument_id: str,
    read: str,
) -> None:
    async def lost(*_args: Any) -> Any:
        raise psycopg.OperationalError("server closed the connection unexpectedly")

    with monkeypatch.context() as patched:
        patched.setattr(instrument_reads, read, lost)
        response = client.get(f"{API}/{instrument_id}")
        assert response.status_code == 503
        assert set(response.json()) == {"error"}
    # The checkout was given back, so the next request is served.
    assert client.get(f"{API}/{instrument_id}").status_code == 200


def test_a_cancelled_primary_read_is_a_504(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        instrument_reads, "session_span", _raising(psycopg.errors.QueryCanceled)
    )
    response = client.get(f"{API}/{seed.LISTED}")
    assert response.status_code == 504
    assert set(response.json()) == {"error"}
