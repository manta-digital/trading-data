"""``mt data daily market-day`` with Polygon's saved session (slice 195 D2)."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, date, datetime
from typing import Any
from unittest.mock import MagicMock, patch

import httpx
import psycopg
import pytest
from alpaca_minutes_support import add_instrument, emptied_database
from click.testing import Result
from market_day_support import answered, read_before
from polygon_support import FRIDAY, THURSDAY, client_for, saved
from typer.testing import CliRunner

from manta_trading.api.polygon import PolygonClient
from manta_trading.cli.app import app
from manta_trading.cli.commands import market_day
from manta_trading.constants import POLYGON_LOCK_KEY
from manta_trading.data.universe.eodhd_classification import EodhdType

NOW = datetime(2026, 12, 19, 12, tzinfo=UTC)
STOCKS = ("AAPL", "MSFT", "AHG", "NONE")
"""The last two have no bar on Friday."""

type Answer = Callable[[httpx.Request], httpx.Response]
type Invoke = Callable[..., Result]


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    for one in emptied_database(session_migrated_db):
        for symbol in STOCKS:
            add_instrument(one, symbol)
        read_before(one, *STOCKS)
        add_instrument(one, "GSPC.INDX", kind=EodhdType.INDEX)
        yield one


@pytest.fixture
def invoke(
    session_migrated_db: str,
    conn: psycopg.Connection[Any],
    monkeypatch: pytest.MonkeyPatch,
) -> Invoke:
    """Run the command at :data:`NOW` with ``answer`` in place of Polygon."""
    monkeypatch.setattr(market_day, "_utc_now", lambda: NOW)
    settings = MagicMock(timescale_db_url=session_migrated_db, polygon_api_key="k")

    def run(*args: str, answer: Answer | None = None) -> Result:
        @contextmanager
        def session(_url: str, _key: str) -> Iterator[PolygonClient]:
            yield client_for(answer or serve_friday, now=NOW)

        monkeypatch.setattr(market_day, "polygon_session", session)
        with (
            patch("manta_trading.cli.app.Settings", return_value=settings),
            patch("manta_trading.cli.app.setup_logging"),
        ):
            return CliRunner().invoke(app, ["data", "daily", "market-day", *args])

    return run


def serve_friday(request: httpx.Request) -> httpx.Response:
    assert request.url.path.endswith(f"/{FRIDAY}")
    return httpx.Response(200, text=saved(f"stocks_{FRIDAY}"))


def never(request: httpx.Request) -> httpx.Response:
    raise AssertionError(f"Polygon was asked for {request.url.path}")


def bars(conn: psycopg.Connection[Any]) -> list[tuple[str, date]]:
    return conn.execute(
        "SELECT symbol, (time AT TIME ZONE 'UTC')::date FROM daily_ohlcv"
        " ORDER BY symbol"
    ).fetchall()


def test_a_dry_run_compares_and_writes_nothing(
    conn: psycopg.Connection[Any], invoke: Invoke
) -> None:
    result = invoke(str(FRIDAY), "--dry-run")
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        "38 bars read",
        "2 match an active stock",
        "2 of them not stored, such as AAPL, MSFT",
        "2 active stocks absent",
        "0 written",
    ]
    assert bars(conn) == []
    assert answered(conn) == {}


def test_the_session_is_stored_and_a_lost_bar_is_seen(
    conn: psycopg.Connection[Any], invoke: Invoke
) -> None:
    result = invoke(str(FRIDAY))
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines()[-1] == "2 written"
    assert bars(conn) == [("AAPL", FRIDAY), ("MSFT", FRIDAY)]
    assert answered(conn) == {FRIDAY: 2}
    assert "0 of them not stored" in invoke(str(FRIDAY), "--dry-run").stdout

    conn.execute("DELETE FROM daily_ohlcv WHERE symbol = 'MSFT'")
    assert (
        "1 of them not stored, such as MSFT" in invoke(str(FRIDAY), "--dry-run").stdout
    )
    assert bars(conn) == [("AAPL", FRIDAY)]


def test_a_new_stock_waits_for_its_history(
    conn: psycopg.Connection[Any], invoke: Invoke
) -> None:
    add_instrument(conn, "BACC")
    result = invoke(str(FRIDAY))
    assert "3 match an active stock" in result.stdout
    assert "2 written" in result.stdout
    assert "1 new stocks left out" in result.stdout


@pytest.mark.parametrize(
    ("day", "message"),
    [
        ("2026-12-19", "is not a trading session that has ended"),
        ("2026-12-21", "is not a trading session that has ended"),
        ("2024-12-19", "Polygon answers from 2024-12-20 on"),
    ],
    ids=["a Saturday", "a session to come", "too old"],
)
def test_a_day_without_an_answer_is_refused_before_the_call(
    invoke: Invoke, day: str, message: str
) -> None:
    result = invoke(day, answer=never)
    assert result.exit_code == 1
    assert message in " ".join(result.stderr.split())


@pytest.mark.parametrize(
    ("name", "status", "day", "message"),
    [
        ("stocks_no_session", 200, FRIDAY, "Polygon has no bars of 2026-12-18 yet"),
        ("stocks_refused", 403, THURSDAY, "403"),
    ],
)
def test_without_bars_nothing_is_written(
    conn: psycopg.Connection[Any],
    invoke: Invoke,
    name: str,
    status: int,
    day: date,
    message: str,
) -> None:
    result = invoke(
        str(day), answer=lambda _request: httpx.Response(status, text=saved(name))
    )
    assert result.exit_code == 1
    assert message in " ".join(result.stderr.split())
    assert answered(conn) == {}


def test_a_taken_lock_ends_with_a_message(
    session_migrated_db: str,
    conn: psycopg.Connection[Any],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(market_day, "_utc_now", lambda: NOW)
    settings = MagicMock(timescale_db_url=session_migrated_db, polygon_api_key="k")
    with (
        psycopg.connect(session_migrated_db, application_name="mt data daemon") as held,
        patch("manta_trading.cli.app.Settings", return_value=settings),
        patch("manta_trading.cli.app.setup_logging"),
    ):
        held.execute("SELECT pg_advisory_lock(%s)", (POLYGON_LOCK_KEY,))
        result = CliRunner().invoke(app, ["data", "daily", "market-day", str(FRIDAY)])
    assert result.exit_code == 1
    assert "another process is calling Polygon: mt data daemon" in " ".join(
        result.stderr.split()
    )
    assert answered(conn) == {}
