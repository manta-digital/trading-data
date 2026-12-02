"""``GET /api/v1/quotes`` through ``TestClient`` with the read patched (191 Task 4).

The app is built as ``test_bars.py`` builds it: a stub pool, no lifespan.
"""

from __future__ import annotations

from collections.abc import Iterator
from datetime import date
from decimal import Decimal
from typing import Any
from unittest.mock import MagicMock, patch

import psycopg
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from manta_trading.api_server.app import create_app
from manta_trading.api_server.deps import get_db_pool
from manta_trading.api_server.models.responses import GATEWAY_TIMEOUT_RESPONSE
from manta_trading.api_server.routes import quotes
from manta_trading.api_server.routes.quotes import parse_symbols
from manta_trading.constants import API_MAX_QUOTE_SYMBOLS, API_SERVING_SESSION
from manta_trading.market.latest_quotes import LatestQuotesRead, RawBar, SymbolRead

_URL = "/api/v1/quotes"
_D1, _D2 = date(2026, 11, 16), date(2026, 11, 17)


def _stub_pool() -> MagicMock:
    pool = MagicMock(name="stub_pool")
    pool.connection.return_value.__enter__.return_value = MagicMock(
        spec=psycopg.Connection
    )
    return pool


@pytest.fixture
def app() -> FastAPI:
    built = create_app()
    built.state.db_pool = MagicMock(name="sentinel_pool")
    # The 504 handler names the configured timeout; the lifespan would set it.
    built.state.statement_timeout = API_SERVING_SESSION.statement_timeout
    built.dependency_overrides[get_db_pool] = _stub_pool
    return built


def _read_for(_conn: Any, symbols: list[str], _now: Any) -> LatestQuotesRead:
    """Every symbol a known equity with two bars."""
    bars = (RawBar(_D2, Decimal("11"), 5), RawBar(_D1, Decimal("10"), 4))
    return LatestQuotesRead(
        symbols=tuple(SymbolRead(s, True, bars) for s in symbols),
        splits=(),
        expected_session_date=_D2,
    )


@pytest.fixture
def read(app: FastAPI) -> Iterator[MagicMock]:
    with patch.object(quotes, "read_latest_quotes", side_effect=_read_for) as mock:
        yield mock


def _get(app: FastAPI, query: str, **kwargs: Any) -> Any:
    return TestClient(app, **kwargs).get(f"{_URL}?{query}" if query else _URL)


# -- parser -------------------------------------------------------------------


@pytest.mark.parametrize(
    ("raw", "parsed"),
    [
        (" AAPL , SPY ", ["AAPL", "SPY"]),
        ("AAPL,,SPY,", ["AAPL", "SPY"]),
        ("SPY,AAPL,SPY", ["SPY", "AAPL"]),
        ("aapl,AAPL", ["aapl", "AAPL"]),
        (" , ,", []),
    ],
)
def test_parse_symbols(raw: str, parsed: list[str]) -> None:
    assert parse_symbols(raw) == parsed


# -- refusals -----------------------------------------------------------------


def test_repeated_symbols_key_is_refused(app: FastAPI, read: MagicMock) -> None:
    response = _get(app, "symbols=AAPL&symbols=SPY")
    assert response.status_code == 422
    assert set(response.json()) == {"error"}
    read.assert_not_called()


def test_nothing_left_after_trimming_is_refused(app: FastAPI, read: MagicMock) -> None:
    response = _get(app, "symbols=%20,%20,")
    assert response.status_code == 422
    assert set(response.json()) == {"error"}
    read.assert_not_called()


def test_over_the_cap_names_the_cap_and_the_count(
    app: FastAPI, read: MagicMock
) -> None:
    over = API_MAX_QUOTE_SYMBOLS + 1
    response = _get(app, "symbols=" + ",".join(f"S{i}" for i in range(over)))
    assert response.status_code == 422
    message = response.json()["error"]
    assert str(API_MAX_QUOTE_SYMBOLS) in message and str(over) in message
    read.assert_not_called()


@pytest.mark.parametrize("query", ["", "symbols=AAPL&realtime=maybe"])
def test_fastapi_validation_keeps_its_own_shape(
    app: FastAPI, read: MagicMock, query: str
) -> None:
    response = _get(app, query)
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)
    read.assert_not_called()


def test_exactly_the_cap_with_repeats_is_accepted(
    app: FastAPI, read: MagicMock
) -> None:
    names = [f"S{i}" for i in range(API_MAX_QUOTE_SYMBOLS)]
    response = _get(app, "symbols=" + ",".join(names + names[:10]))
    assert response.status_code == 200
    body = response.json()
    assert body["count"] == API_MAX_QUOTE_SYMBOLS
    assert [q["symbol"] for q in body["quotes"]] == names


# -- the happy path and realtime ----------------------------------------------


def test_rows_and_envelope(app: FastAPI, read: MagicMock) -> None:
    body = _get(app, "symbols=AAA,BBB").json()
    assert body["expected_session_date"] == "2026-11-17"
    assert body["count"] == 2
    assert body["quotes"][0] == {
        "symbol": "AAA",
        "status": "ok",
        "basis": "daily_close",
        "session_date": "2026-11-17",
        "previous_session_date": "2026-11-16",
        "close": 11.0,
        "previous_close": 10.0,
        "change": 1.0,
        "change_pct": 10.0,
        "volume": 5,
    }
    ((_, symbols, now), _) = read.call_args
    assert symbols == ["AAA", "BBB"]
    assert now.utcoffset().total_seconds() == 0


def test_realtime_reaches_the_rules(app: FastAPI, read: MagicMock) -> None:
    body = _get(app, "symbols=AAA&realtime=true").json()
    assert [q["status"] for q in body["quotes"]] == ["realtime_unavailable"]
    assert body["quotes"][0]["close"] == 11.0


# -- failures -----------------------------------------------------------------


def test_cancelled_statement_is_504(app: FastAPI) -> None:
    cancelled = psycopg.errors.QueryCanceled("canceling statement due to timeout")
    with patch.object(quotes, "read_latest_quotes", side_effect=cancelled):
        response = _get(app, "symbols=AAA")
    assert response.status_code == 504


def test_other_failure_is_sanitized_500(app: FastAPI) -> None:
    with patch.object(quotes, "read_latest_quotes", side_effect=RuntimeError("secret")):
        response = _get(app, "symbols=AAA", raise_server_exceptions=False)
    assert response.status_code == 500
    assert response.json() == {"error": "internal server error"}


# -- schema -------------------------------------------------------------------


def test_quotes_504_description_is_its_own(app: FastAPI) -> None:
    paths = app.openapi()["paths"]
    quotes_504 = paths[_URL]["get"]["responses"]["504"]["description"]
    bars_504 = paths["/api/v1/bars/{symbol}"]["get"]["responses"]["504"]["description"]
    assert quotes_504 == "The database did not answer in time; retry later."
    assert bars_504 == GATEWAY_TIMEOUT_RESPONSE[504]["description"]


def test_both_parameters_are_described(app: FastAPI) -> None:
    params = app.openapi()["paths"][_URL]["get"]["parameters"]
    assert {p["name"]: bool(p.get("description")) for p in params} == {
        "symbols": True,
        "realtime": True,
    }
