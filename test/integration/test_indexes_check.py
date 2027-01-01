"""``mt data indexes check`` (slice 195 D5)."""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Iterator, Mapping
from contextlib import nullcontext
from dataclasses import replace
from datetime import date
from functools import partial
from typing import Any
from unittest.mock import MagicMock, patch

import httpx
import psycopg
import pytest
from alpaca_minutes_support import add_instrument, emptied_database
from click.testing import Result
from index_step_support import KEPT, FakeIndexes, Web, cboe_text, pages
from index_support import NO_PAUSE, add_index, web
from market_day_support import NIGHT, WEEK
from typer.testing import CliRunner

from manta_trading.cli.app import app
from manta_trading.cli.commands import indexes
from manta_trading.data.acquisition.daemon.session_work import SessionToRead
from manta_trading.data.acquisition.index_bars.check import read_source_closes
from manta_trading.data.acquisition.index_bars.sources import IndexSources

STORED: Mapping[str, float] = {
    "NDX.INDX": 21,
    "SOX.INDX": 21,
    "DXY.INDX": 50.1435,
    "VIX.INDX": 21,
    "DJX.INDX": 21,
    "DJI.INDX": 2100,
    "US10Y.INDX": 5.1,
}
"""What the stand-ins for the sources say."""

type Check = Callable[..., Result]


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    for one in emptied_database(session_migrated_db):
        for symbol, close in STORED.items():
            add_index(one, symbol, "eodhd", dict.fromkeys(WEEK, str(close)))
        add_index(one, "ADVN.CALC", "calculated")
        yield one


def store(
    conn: psycopg.Connection[Any], symbol: str, close: str, day: date = WEEK[3]
) -> None:
    conn.execute(
        "UPDATE daily_ohlcv SET close = %s WHERE symbol = %s"
        " AND time = %s::timestamp AT TIME ZONE 'UTC'",
        (close, symbol, day),
    )


@pytest.fixture
def check(session_migrated_db: str, monkeypatch: pytest.MonkeyPatch) -> Check:
    monkeypatch.setattr(indexes, "_utc_now", lambda: NIGHT)
    settings = MagicMock(timescale_db_url=session_migrated_db, polygon_api_key="k")

    def run(
        *args: str,
        polygon: FakeIndexes | None = None,
        web_pages: Web | None = None,
        reasons: Mapping[str, str] | None = None,
    ) -> Result:
        kept = {
            symbol: replace(source, differs=(reasons or {}).get(symbol))
            for symbol, source in KEPT.items()
        }
        client = nullcontext(polygon or FakeIndexes())
        monkeypatch.setattr(indexes, "index_sources", lambda: IndexSources(kept))
        monkeypatch.setattr(indexes, "polygon_session", lambda _url, _key: client)
        monkeypatch.setattr(
            indexes,
            "read_source_closes",
            partial(
                read_source_closes,
                transport=httpx.MockTransport(web(web_pages or pages())),
                policy=NO_PAUSE,
            ),
        )
        with (
            patch("manta_trading.cli.app.Settings", return_value=settings),
            patch("manta_trading.cli.app.setup_logging"),
        ):
            return CliRunner().invoke(
                app, ["data", "indexes", "check", "--sessions", "5", *args]
            )

    return run


def test_all_agree(conn: psycopg.Connection[Any], check: Check) -> None:
    count = "SELECT (SELECT count(*) FROM daily_ohlcv), max(updated_at)"
    before = conn.execute(f"{count} FROM acquisition_state").fetchone()
    result = check()
    assert result.exit_code == 0, result.output
    assert "polygon: 2 compared, 0 differ" in result.output
    assert "calculated: 1 compared, 0 differ" in result.output
    assert "cboe: 3 compared, 0 differ" in result.output
    assert "treasury: 1 compared, 0 differ" in result.output
    assert ".CALC" not in result.output
    assert conn.execute(f"{count} FROM acquisition_state").fetchone() == before


def test_a_difference_needs_a_reason(
    conn: psycopg.Connection[Any], check: Check
) -> None:
    store(conn, "SOX.INDX", "21.03")
    result = check()
    assert result.exit_code == 1
    assert "SOX.INDX: 0.143% on 2026-12-17" in result.output
    assert "NO REASON" in result.output

    result = check(reasons={"SOX.INDX": "the auction counts there"})
    assert result.exit_code == 0, result.output
    assert "polygon: 2 compared, 1 differ, 0 of them" in result.output
    assert "the auction counts there" in result.output


@pytest.mark.parametrize(
    ("symbol", "close", "agrees"),
    [
        ("US10Y.INDX", "5.11", True),
        ("US10Y.INDX", "5.13", False),
        ("DJI.INDX", "2101", True),
        ("DJI.INDX", "2102", False),
    ],
)
def test_what_agrees(
    symbol: str,
    close: str,
    agrees: bool,
    conn: psycopg.Connection[Any],
    check: Check,
) -> None:
    store(conn, symbol, close)
    result = check()
    assert (result.exit_code == 0) is agrees
    assert (symbol in result.output) is not agrees


def test_an_index_without_a_stored_bar_is_named(
    conn: psycopg.Connection[Any], check: Check
) -> None:
    conn.execute("DELETE FROM daily_ohlcv WHERE symbol = 'NDX.INDX'")
    result = check()
    assert result.exit_code == 0, result.output
    assert "polygon: 1 compared" in result.output
    assert "no stored close to compare: NDX.INDX" in result.output


def test_an_index_without_a_source_is_listed(
    conn: psycopg.Connection[Any], check: Check
) -> None:
    for symbol in ("MOVE.INDX", "OVER.INDX"):
        add_index(conn, symbol, "eodhd")
    conn.execute(
        "UPDATE instruments SET delisted_at_eodhd = true WHERE symbol = 'OVER.INDX'"
    )
    add_instrument(conn, "AAPL")
    result = check()
    assert result.exit_code == 0, result.output
    assert "1 active indexes have no source" in result.output
    assert "MOVE.INDX" in result.output
    assert "OVER" not in result.output and "AAPL" not in result.output


def test_fewer_sessions(conn: psycopg.Connection[Any], check: Check) -> None:
    store(conn, "SOX.INDX", "25", WEEK[1])
    polygon = FakeIndexes()
    result = check("--sessions", "3", polygon=polygon)
    assert result.exit_code == 0, result.output
    assert "3 sessions, 2026-12-16 to 2026-12-18" in result.output
    assert [day for what, day in polygon.asked if what == "indexes"] == WEEK[2:]


@pytest.mark.parametrize(
    ("answers", "says"),
    [
        ({"polygon": FakeIndexes(refused=[WEEK[2]])}, "Polygon: Polygon answered 403"),
        ({"web_pages": pages(VIX=httpx.Response(500))}, "VIX.INDX: https:"),
        ({"web_pages": pages(yields="<html>")}, "the Treasury: no date"),
        (
            {"polygon": FakeIndexes(missing=dict.fromkeys(WEEK, ["SOX"]))},
            "not at the source: SOX.INDX",
        ),
        (
            {"web_pages": pages(VIX=cboe_text("VIX", [date(2026, 3, 2)]))},
            "not at the source: VIX.INDX",
        ),
    ],
)
def test_a_source_that_fails_is_named(
    answers: dict[str, Any],
    says: str,
    conn: psycopg.Connection[Any],
    check: Check,
) -> None:
    result = check(**answers)
    assert result.exit_code == 1
    assert says in " ".join(result.output.split())
    assert "DJI.INDX" not in result.output


def test_the_days_polygon_has_are_compared(
    conn: psycopg.Connection[Any], check: Check
) -> None:
    result = check(polygon=FakeIndexes(unpublished=[WEEK[-1]]))
    assert result.exit_code == 0, result.output
    assert "polygon: 2 compared" in result.output


def test_the_readers_give_a_breadth_series_no_closes() -> None:
    """Also when nobody has taken the breadth series out before."""
    read = asyncio.run(
        read_source_closes(
            FakeIndexes(),
            KEPT,
            [SessionToRead(day, NIGHT, owed=False) for day in WEEK],
            transport=httpx.MockTransport(web(pages())),
            policy=NO_PAUSE,
        )
    )
    assert read.errors == []
    assert set(read.closes) == set(STORED)
