"""The calendar routes through ``TestClient`` with the reads patched."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime
from typing import Any
from unittest.mock import MagicMock, patch
from zoneinfo import ZoneInfo

import psycopg
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from manta_trading.api_server.app import create_app
from manta_trading.api_server.deps import get_db
from manta_trading.api_server.routes import calendars
from manta_trading.constants import API_SERVING_SESSION
from manta_trading.data.base.symbol_calendar import SymbolCalendar
from manta_trading.data.base.trading_calendar import CalendarNotFoundError
from manta_trading.market.calendar_days import (
    CalendarDataError,
    CalendarDay,
    CalendarSpanError,
    SessionStatus,
)
from manta_trading.market.session_bars import SessionHorizonError

_LIST_URL = "/api/v1/calendars"
_SESSIONS_URL = "/api/v1/calendars/NYSE/sessions"
_RANGE = "start=2025-07-03&end=2025-07-04"
_BOUND = date(2028, 12, 31)
_NYSE = SymbolCalendar("NYSE", ZoneInfo("America/New_York"), _BOUND)
_SESSION_KEYS = {
    "session_date",
    "status",
    "open_time",
    "close_time",
    "extended_open_time",
    "extended_close_time",
    "holiday_name",
}
_ROW = {
    "calendar_id": "NYSE",
    "calendar_name": "New York Stock Exchange",
    "timezone": "America/New_York",
    "market_open_time": None,
    "market_close_time": None,
    "has_extended_hours": True,
    "extended_open_time": None,
    "extended_close_time": None,
    "holidays_seeded_through": _BOUND,
}
_DAYS = [
    CalendarDay(
        session_date=date(2025, 7, 3),
        status=SessionStatus.EARLY_CLOSE,
        open_time=datetime(2025, 7, 3, 13, 30, tzinfo=UTC),
        close_time=datetime(2025, 7, 3, 17, tzinfo=UTC),
        extended_open_time=datetime(2025, 7, 3, 8, tzinfo=UTC),
        extended_close_time=datetime(2025, 7, 3, 21, tzinfo=UTC),
        holiday_name="Day before Independence Day",
    ),
    CalendarDay(
        date(2025, 7, 4),
        SessionStatus.CLOSED,
        None,
        None,
        None,
        None,
        "Independence Day",
    ),
]


@pytest.fixture
def app() -> FastAPI:
    built = create_app()
    # The 504 handler names the configured timeout; the lifespan would set it.
    built.state.statement_timeout = API_SERVING_SESSION.statement_timeout
    built.dependency_overrides[get_db] = lambda: MagicMock(spec=psycopg.Connection)
    return built


@pytest.fixture
def reads() -> Iterator[dict[str, MagicMock]]:
    """The route module's reads, patched to succeed."""
    with (
        patch.object(calendars, "list_calendars", return_value=[_ROW]) as listed,
        patch.object(calendars, "calendar_by_id", return_value=_NYSE) as by_id,
        patch.object(calendars, "calendar_days", return_value=_DAYS) as days,
    ):
        yield {"list": listed, "by_id": by_id, "days": days}


def _get(app: FastAPI, url: str, **kwargs: Any) -> Any:
    return TestClient(app, **kwargs).get(url)


def test_list_shape(app: FastAPI, reads: dict[str, MagicMock]) -> None:
    response = _get(app, _LIST_URL)

    assert response.status_code == 200
    assert response.json() == {
        "calendars": [
            {
                "calendar_id": "NYSE",
                "name": "New York Stock Exchange",
                "timezone": "America/New_York",
                "has_extended_hours": True,
                "holidays_seeded_through": "2028-12-31",
            }
        ],
        "count": 1,
    }


def test_sessions_shape(app: FastAPI, reads: dict[str, MagicMock]) -> None:
    response = _get(app, f"{_SESSIONS_URL}?{_RANGE}")

    assert response.status_code == 200
    body = response.json()
    assert list(body) == [
        "calendar_id",
        "timezone",
        "start",
        "end",
        "count",
        "sessions",
    ]
    assert body["calendar_id"] == "NYSE"
    assert body["timezone"] == "America/New_York"
    assert (body["start"], body["end"]) == ("2025-07-03", "2025-07-04")
    assert body["count"] == len(body["sessions"]) == 2
    early, closed = body["sessions"]
    assert set(early) == set(closed) == _SESSION_KEYS
    assert early["status"] == "early_close"
    for key in (
        "open_time",
        "close_time",
        "extended_open_time",
        "extended_close_time",
    ):
        assert early[key].endswith("Z"), key
        assert closed[key] is None, key
    assert closed["status"] == "closed"


def test_unknown_calendar(app: FastAPI, reads: dict[str, MagicMock]) -> None:
    reads["by_id"].side_effect = CalendarNotFoundError("X")

    response = _get(app, f"/api/v1/calendars/X/sessions?{_RANGE}")

    assert response.status_code == 404
    assert response.json() == {"error": "Trading calendar 'X' not found"}


def test_reversed_range_reads_nothing(
    app: FastAPI, reads: dict[str, MagicMock]
) -> None:
    response = _get(app, f"{_SESSIONS_URL}?start=2025-02-01&end=2025-01-01")

    assert response.status_code == 422
    assert set(response.json()) == {"error", "reason"}
    assert response.json()["reason"] == "range_reversed"
    for read in reads.values():
        read.assert_not_called()


def test_past_the_horizon(app: FastAPI, reads: dict[str, MagicMock]) -> None:
    reads["days"].side_effect = SessionHorizonError("NYSE", date(2029, 1, 1), _BOUND)

    response = _get(app, f"{_SESSIONS_URL}?{_RANGE}")

    assert response.status_code == 422
    assert response.json()["reason"] == "calendar_horizon"
    assert response.json()["holidays_seeded_through"] == "2028-12-31"


def test_outside_the_held_sessions(app: FastAPI, reads: dict[str, MagicMock]) -> None:
    reads["days"].side_effect = CalendarSpanError("NYSE holds no sessions")

    response = _get(app, f"{_SESSIONS_URL}?{_RANGE}")

    assert response.status_code == 422
    assert response.json() == {
        "error": "NYSE holds no sessions",
        "reason": "calendar_span",
    }


@pytest.mark.parametrize(
    "query",
    ["end=2025-01-01", "start=2025-01-01", "start=soon&end=2025-01-01"],
)
def test_missing_or_unparseable_dates(
    app: FastAPI, reads: dict[str, MagicMock], query: str
) -> None:
    response = _get(app, f"{_SESSIONS_URL}?{query}")

    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)


@pytest.mark.parametrize(
    ("read", "url"),
    [("list", _LIST_URL), ("by_id", f"{_SESSIONS_URL}?{_RANGE}")],
)
def test_statement_timeout_is_504(
    app: FastAPI, reads: dict[str, MagicMock], read: str, url: str
) -> None:
    reads[read].side_effect = psycopg.errors.QueryCanceled("canceling statement")

    response = _get(app, url)

    assert response.status_code == 504
    assert set(response.json()) == {"error"}


def test_damaged_calendar_data_is_a_sanitized_500(
    app: FastAPI, reads: dict[str, MagicMock]
) -> None:
    detail = "2025-07-03: a trading_sessions row, but trading_holidays says closed"
    reads["days"].side_effect = CalendarDataError(detail)

    with patch("manta_trading.api_server.app._logger") as logger:
        response = _get(app, f"{_SESSIONS_URL}?{_RANGE}", raise_server_exceptions=False)

    assert response.status_code == 500
    assert response.json() == {"error": "internal server error"}
    logger.exception.assert_called_once()
