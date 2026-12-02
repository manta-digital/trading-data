"""``GET /api/v1/quotes`` end to end on a throwaway database (slice 191 Task 6).

Seeds instruments, daily bars and splits under ``Q191`` symbols on recent
sessions of the migrated NYSE calendar, then reads through ``TestClient`` with
the lifespan entered so the real pool and read run.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any

import psycopg
from fastapi.testclient import TestClient
from quote_support.seed import (
    PREFIX,
    seed_bars,
    seed_instrument,
    seed_split,
    stored_sessions,
)

from manta_trading.api_server.app import create_app
from manta_trading.constants import (
    EXPECTED_SESSION_SEARCH_DAYS,
    QUOTE_LOOKBACK_DAYS,
    US_EQUITY_CALENDAR_ID,
    AssetClass,
)

AAA, BBB, IDX, OLD, NOPE = (
    f"{PREFIX}{s}" for s in ("AAA", "BBB", "IDX", "OLD", "NOPE")
)


def _quotes(db_url: str, query: str) -> dict[str, Any]:
    with TestClient(create_app(db_url=db_url)) as client:
        response = client.get(f"/api/v1/quotes?{query}")
    assert response.status_code == 200, response.text
    return response.json()  # type: ignore[no-any-return]


def _sessions(db_url: str) -> list[date]:
    with psycopg.connect(db_url) as conn:
        return stored_sessions(conn, datetime.now(UTC), 2)


def test_known_equities_in_request_order_with_stored_values(migrated_db: str) -> None:
    latest, previous = _sessions(migrated_db)
    with psycopg.connect(migrated_db) as conn:
        for symbol in (AAA, BBB):
            seed_instrument(conn, symbol)
        seed_bars(
            conn,
            AAA,
            [(latest, Decimal("101.5"), 900), (previous, Decimal("100"), 800)],
        )
        seed_bars(
            conn, BBB, [(latest, Decimal("20"), 50), (previous, Decimal("25"), 40)]
        )

    body = _quotes(migrated_db, f"symbols={BBB},{AAA}")
    assert body["expected_session_date"] == latest.isoformat()
    assert body["count"] == 2
    bbb, aaa = body["quotes"]
    assert (bbb["symbol"], aaa["symbol"]) == (BBB, AAA)
    assert aaa == {
        "symbol": AAA,
        "status": "ok",
        "basis": "daily_close",
        "session_date": latest.isoformat(),
        "previous_session_date": previous.isoformat(),
        "close": 101.5,
        "previous_close": 100.0,
        "change": 1.5,
        "change_pct": 1.5,
        "volume": 900,
    }
    assert (bbb["change"], bbb["change_pct"]) == (-5.0, -20.0)

    realtime = _quotes(migrated_db, f"symbols={BBB},{AAA}&realtime=true")
    assert [q["status"] for q in realtime["quotes"]] == ["realtime_unavailable"] * 2
    strip = [{k: v for k, v in q.items() if k != "status"} for q in realtime["quotes"]]
    assert strip == [
        {k: v for k, v in q.items() if k != "status"} for q in body["quotes"]
    ]


def test_unknown_index_and_stale_symbols(migrated_db: str) -> None:
    stale_day = datetime.now(UTC).date() - timedelta(days=QUOTE_LOOKBACK_DAYS + 10)
    with psycopg.connect(migrated_db) as conn:
        seed_instrument(conn, IDX, asset_class=AssetClass.INDEX)
        seed_instrument(conn, OLD)
        seed_bars(conn, IDX, [(stale_day, Decimal("5000"), 0)])
        seed_bars(conn, OLD, [(stale_day, Decimal("10"), 1)])

    for realtime in ("false", "true"):
        body = _quotes(migrated_db, f"symbols={NOPE},{IDX},{OLD}&realtime={realtime}")
        assert [(q["symbol"], q["status"]) for q in body["quotes"]] == [
            (NOPE, "unknown_symbol"),
            (IDX, "unknown_symbol"),
            (OLD, "no_recent_close"),
        ]
        assert all(q["close"] is None and q["basis"] is None for q in body["quotes"])


def test_split_on_the_latest_session_and_duplicate_instrument_rows(
    migrated_db: str,
) -> None:
    latest, previous = _sessions(migrated_db)
    with psycopg.connect(migrated_db) as conn:
        seed_instrument(conn, AAA)
        seed_instrument(conn, AAA, canonical_id=f"{AAA}.XNYS")
        seed_bars(
            conn, AAA, [(latest, Decimal("51"), 10), (previous, Decimal("200"), 10)]
        )
        seed_split(conn, AAA, latest, Decimal("4"), Decimal("1"))

    (row,) = _quotes(migrated_db, f"symbols={AAA}")["quotes"]
    assert (row["previous_close"], row["change"], row["change_pct"]) == (50.0, 1.0, 2.0)


def test_damaged_calendar_gives_null_expected_session(migrated_db: str) -> None:
    latest, previous = _sessions(migrated_db)
    now = datetime.now(UTC)
    with psycopg.connect(migrated_db) as conn:
        seed_instrument(conn, AAA)
        seed_bars(conn, AAA, [(latest, Decimal("11"), 1), (previous, Decimal("10"), 1)])
        # Allowed: migrated_db's own throwaway database.
        conn.execute(
            "DELETE FROM trading_sessions WHERE calendar_id = %s "
            "AND session_close_utc > %s AND session_close_utc <= %s",
            (
                US_EQUITY_CALENDAR_ID,
                now - timedelta(days=EXPECTED_SESSION_SEARCH_DAYS + 1),
                now,
            ),
        )

    body = _quotes(migrated_db, f"symbols={AAA}")
    assert body["expected_session_date"] is None
    assert body["quotes"][0]["status"] == "ok"
    assert body["quotes"][0]["close"] == 11.0
