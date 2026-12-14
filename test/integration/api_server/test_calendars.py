"""The calendar routes against the calendars the migration chain creates.

Tests on ``session_migrated_db`` only read. The one test that inserts uses its
own ``migrated_db`` and its own calendar id, never one of the four real ones.
"""

from __future__ import annotations

import asyncio
from collections.abc import Iterator
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

import pandas as pd
import psycopg
import pytest
from fastapi.testclient import TestClient
from tick_support.api import client_for
from tick_support.parity_seed import SESSION, ParityDb, seed_ticks_only

from manta_trading.data.tick.constants import calendar_for_product
from manta_trading.data.tick.plan_sessions import sessions_dated
from manta_trading.data.tick.universe import TICK_UNIVERSE

_LIST_URL = "/api/v1/calendars"
_REAL_IDS = ["CME_EQUITY", "CME_METALS", "NASDAQ", "NYSE"]
_INSTANTS = (
    "open_time",
    "close_time",
    "extended_open_time",
    "extended_close_time",
)


@pytest.fixture
def client(session_migrated_db: str) -> Iterator[TestClient]:
    yield from client_for(session_migrated_db, None)


def _url(calendar_id: str) -> str:
    return f"/api/v1/calendars/{calendar_id}/sessions"


def _sessions(
    client: TestClient, calendar_id: str, start: date | str, end: date | str
) -> list[dict[str, Any]]:
    response = client.get(
        _url(calendar_id), params={"start": str(start), "end": str(end)}
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["count"] == len(body["sessions"])
    return body["sessions"]  # type: ignore[no-any-return]


def _instant(text: str | None) -> datetime | None:
    if text is None:
        return None
    assert text.endswith("Z"), text
    return datetime.fromisoformat(text)


def _rows(url: str, query: str, params: tuple[Any, ...] = ()) -> list[Any]:
    with psycopg.connect(url) as conn:
        return conn.execute(query, params).fetchall()


def test_list_equals_the_calendar_table(
    client: TestClient, session_migrated_db: str
) -> None:
    response = client.get(_LIST_URL)

    assert response.status_code == 200
    body = response.json()
    stored = _rows(
        session_migrated_db,
        "SELECT calendar_id, exchange_name, timezone, has_extended_hours, "
        "holidays_seeded_through FROM trading_calendars ORDER BY calendar_id",
    )
    assert body["calendars"] == [
        {
            "calendar_id": row[0],
            "name": row[1],
            "timezone": row[2],
            "has_extended_hours": row[3],
            "holidays_seeded_through": row[4].isoformat(),
        }
        for row in stored
    ]
    assert body["count"] == len(stored)
    assert set(_REAL_IDS) <= {c["calendar_id"] for c in body["calendars"]}


@pytest.mark.parametrize("calendar_id", _REAL_IDS)
def test_a_year_matches_the_stored_rows(
    client: TestClient, session_migrated_db: str, calendar_id: str
) -> None:
    start, end = date(2025, 1, 1), date(2025, 12, 31)

    rows = _sessions(client, calendar_id, start, end)

    dates = [start + timedelta(days=n) for n in range((end - start).days + 1)]
    assert [r["session_date"] for r in rows] == [d.isoformat() for d in dates]

    stored = _rows(
        session_migrated_db,
        "SELECT session_date, session_open_utc, session_close_utc, "
        "extended_open_utc, extended_close_utc FROM trading_sessions "
        "WHERE calendar_id = %s AND session_date BETWEEN %s AND %s "
        "ORDER BY session_date",
        (calendar_id, start, end),
    )
    served = [
        (r["session_date"], *(_instant(r[key]) for key in _INSTANTS))
        for r in rows
        if r["status"] != "closed"
    ]
    assert served == [(row[0].isoformat(), *row[1:]) for row in stored]
    assert all(r[key] is None for r in rows for key in _INSTANTS if not r["open_time"])

    holidays = _rows(
        session_migrated_db,
        "SELECT holiday_date, holiday_name FROM trading_holidays "
        "WHERE calendar_id = %s AND holiday_date BETWEEN %s AND %s "
        "ORDER BY holiday_date",
        (calendar_id, start, end),
    )
    assert [
        (r["session_date"], r["holiday_name"]) for r in rows if r["holiday_name"]
    ] == [(day.isoformat(), name) for day, name in holidays]


def test_independence_day_2025(client: TestClient) -> None:
    response = client.get(
        _url("NYSE"), params={"start": "2025-07-03", "end": "2025-07-05"}
    )

    closed = dict.fromkeys(_INSTANTS)
    assert response.status_code == 200
    assert response.json() == {
        "calendar_id": "NYSE",
        "timezone": "America/New_York",
        "start": "2025-07-03",
        "end": "2025-07-05",
        "count": 3,
        "sessions": [
            {
                "session_date": "2025-07-03",
                "status": "early_close",
                "open_time": "2025-07-03T13:30:00Z",
                "close_time": "2025-07-03T17:00:00Z",
                "extended_open_time": "2025-07-03T08:00:00Z",
                "extended_close_time": "2025-07-03T21:00:00Z",
                "holiday_name": "Day before Independence Day",
            },
            {
                "session_date": "2025-07-04",
                "status": "closed",
                **closed,
                "holiday_name": "Independence Day",
            },
            {
                "session_date": "2025-07-05",
                "status": "closed",
                **closed,
                "holiday_name": None,
            },
        ],
    }


def test_a_cme_session_opens_the_day_before(client: TestClient) -> None:
    sunday, monday = _sessions(client, "CME_EQUITY", "2024-09-15", "2024-09-16")

    assert sunday["status"] == "closed"
    assert monday["open_time"] == "2024-09-15T22:00:00Z"
    assert monday["close_time"] == "2024-09-16T21:00:00Z"
    assert monday["extended_open_time"] is None
    assert monday["extended_close_time"] is None


def test_a_late_open_that_also_closes_early(client: TestClient) -> None:
    (row,) = _sessions(client, "CME_EQUITY", "2012-10-30", "2012-10-30")

    assert row["status"] == "late_open"
    assert row["close_time"] == "2012-10-30T13:15:00Z"
    assert row["holiday_name"] == "Hurricane Sandy"


def test_the_whole_held_span_is_served(client: TestClient) -> None:
    rows = _sessions(client, "NYSE", "2020-01-02", "2028-12-29")

    assert rows[0]["session_date"] == "2020-01-02"
    assert rows[-1]["session_date"] == "2028-12-29"
    assert len(rows) == (date(2028, 12, 29) - date(2020, 1, 2)).days + 1


@pytest.mark.parametrize(
    ("start", "end"),
    [("2020-01-01", "2020-01-31"), ("2028-12-30", "2028-12-31")],
)
def test_a_range_outside_the_held_sessions_is_refused(
    client: TestClient, start: str, end: str
) -> None:
    response = client.get(_url("NYSE"), params={"start": start, "end": end})

    assert response.status_code == 422
    assert response.json() == {
        "error": "NYSE sessions are held from 2020-01-02 through 2028-12-29; "
        f"the requested range {start}..{end} is outside them",
        "reason": "calendar_span",
    }


def test_past_the_holiday_bound_is_calendar_horizon(client: TestClient) -> None:
    response = client.get(
        _url("NYSE"), params={"start": "2028-12-01", "end": "2029-01-01"}
    )

    assert response.status_code == 422
    body = response.json()
    assert body["reason"] == "calendar_horizon"
    assert body["holidays_seeded_through"] == "2028-12-31"
    assert "sessions" not in body


def test_unknown_calendar(client: TestClient) -> None:
    response = client.get(
        _url("LSE"), params={"start": "2025-01-01", "end": "2025-01-31"}
    )

    assert response.status_code == 404
    assert response.json() == {"error": "Trading calendar 'LSE' not found"}


@pytest.fixture
def empty_calendar_client(migrated_db: str) -> Iterator[TestClient]:
    with psycopg.connect(migrated_db) as conn:
        conn.execute(
            "INSERT INTO trading_calendars (calendar_id, exchange_name, timezone, "
            "market_open, market_close, has_extended_hours, "
            "holidays_seeded_through) VALUES "
            "('T192', 'No sessions', 'UTC', '09:00', '17:00', FALSE, '2030-12-31')"
        )
    yield from client_for(migrated_db, None)


def test_a_calendar_without_sessions(empty_calendar_client: TestClient) -> None:
    listed = empty_calendar_client.get(_LIST_URL).json()["calendars"]
    assert "T192" in {c["calendar_id"] for c in listed}

    inside = empty_calendar_client.get(
        _url("T192"), params={"start": "2030-01-01", "end": "2030-12-31"}
    )
    assert inside.status_code == 422
    assert inside.json() == {
        "error": "T192 holds no sessions",
        "reason": "calendar_span",
    }

    past = empty_calendar_client.get(
        _url("T192"), params={"start": "2030-01-01", "end": "2031-01-01"}
    )
    assert past.status_code == 422
    assert past.json()["reason"] == "calendar_horizon"


# -- futures products and bars -------------------------------------------------


def test_every_futures_product_calendar_resolves(tick_client: TestClient) -> None:
    products = tick_client.get("/api/v1/futures/products").json()["products"]

    assert products
    for product in products:
        assert _sessions(tick_client, product["calendar"], "2024-12-02", "2024-12-06")


@pytest.fixture
async def ticks_only(
    migrated_tick_db: str, session_migrated_db: str, tmp_path: Path
) -> ParityDb:
    return await seed_ticks_only(migrated_tick_db, session_migrated_db, tmp_path)


def test_session_instants_are_the_bounds_bars_are_cut_on(
    ticks_only: ParityDb, tick_client: TestClient
) -> None:
    (row,) = _sessions(tick_client, calendar_for_product("ES"), SESSION, SESSION)

    assert pd.Timestamp(row["open_time"]).value == ticks_only.window.open_ns
    assert pd.Timestamp(row["close_time"]).value == ticks_only.window.close_ns

    bars = tick_client.get(
        "/api/v1/futures/products/ES/bars",
        params={
            "granularity": "1d",
            "rule": "c.0",
            "start": SESSION.isoformat(),
            "end": (SESSION + timedelta(days=1)).isoformat(),
        },
    )
    assert bars.status_code == 200, bars.text
    (bar,) = bars.json()["bars"]
    assert pd.Timestamp(bar["time"]) == pd.Timestamp(row["open_time"])


@pytest.mark.parametrize("product", [entry.product for entry in TICK_UNIVERSE])
def test_sessions_equal_those_the_futures_bars_use(
    client: TestClient, session_migrated_db: str, product: str
) -> None:
    start, end = date(2024, 12, 2), date(2024, 12, 6)
    used = asyncio.run(
        sessions_dated(session_migrated_db, product, start, end + timedelta(days=1))
    )

    rows = _sessions(client, calendar_for_product(product), start, end)

    served = [
        (
            date.fromisoformat(r["session_date"]),
            _instant(r["open_time"]),
            _instant(r["close_time"]),
        )
        for r in rows
        if r["status"] != "closed"
    ]
    assert served == [(s.session_date, s.open_utc, s.close_utc) for s in used]
    assert served
