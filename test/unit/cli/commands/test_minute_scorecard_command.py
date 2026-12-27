"""``mt data minute-scorecard`` with its database readers patched (slice 178, D6)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from functools import partial
from typing import Any
from unittest.mock import MagicMock, patch

import httpx
import psycopg
import pytest
from click.testing import Result
from minute_volume_support import FIXTURES, load_bars
from typer.testing import CliRunner

from manta_trading.api.http_retry import RetryPolicy
from manta_trading.cli.app import app
from manta_trading.cli.commands import minute_volume as mod
from manta_trading.constants import OFF_TAPE_DAY_TZ
from manta_trading.data.historical_minute import alpaca_trades
from manta_trading.data.historical_minute.alpaca_trades import AlpacaTradesClient
from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    build_session_window,
)

REGULAR = date(2026, 12, 1)
OVERNIGHT = date(2026, 12, 8)
NOT_A_SESSION = date(2026, 12, 6)
NOW = datetime(2026, 12, 11, 12, tzinfo=UTC)
JPM_DAILY = Decimal(5_735_172)

JPM_BLOCK = """\
JPM  2026-12-01  stored
  minute sum 11,051,922   daily 5,735,172   ratio 1.927
  735 minutes, 04:00 to 19:55 ET, 0 outside extended hours
  after close: 16:00 2,950,522 @324.30 | 18:30 1,329,038 @324.11 | 16:10 1,329,015 @324.11
  repeated block: 3 of about 1,329,038 @324.11 at 16:10, 18:30, 19:00
"""  # noqa: E501


def _window(session: date) -> SessionWindow:
    def at(day: date, hour: int) -> datetime:
        return datetime.combine(day, time(hour), tzinfo=OFF_TAPE_DAY_TZ)

    return build_session_window(
        session,
        open=at(session, 9),
        close=at(session, 16),
        extended_open=at(session, 4),
        extended_close=at(session, 20),
        previous_extended_close=at(date(2026, 12, 7), 20),
    )


def _windows(_: object, first: date, last: date) -> list[SessionWindow]:
    assert first == last
    return [] if first == NOT_A_SESSION else [_window(first)]


Bars = list[tuple[datetime, int, Decimal]]


@pytest.fixture
def conn() -> Iterator[MagicMock]:
    """The connection the command opens; ``execute`` serves the JPM bars."""
    with (
        patch.object(mod, "open_read_only") as opener,
        patch.object(mod, "_utc_now", return_value=NOW),
        patch.object(mod, "read_session_windows", side_effect=_windows),
        patch.object(mod, "SCORECARD_SYMBOLS", ("JPM", "XOM")),
    ):
        opener.return_value.__exit__.return_value = False
        connection = opener.return_value.__enter__.return_value
        connection.opener = opener
        connection.execute.side_effect = _stored_bars
        yield connection


def _stored_bars(_: str, params: dict[str, Any]) -> Bars:
    session = OVERNIGHT if params["end"] == _window(OVERNIGHT).end else REGULAR
    return [(b.time, b.volume, b.open) for b in load_bars("JPM", session)]


def _run(*args: str, daily: object = JPM_DAILY, **settings_values: Any) -> Result:
    """``daily`` is one daily volume, or a list with one result per read."""
    settings = MagicMock(
        **{
            "timescale_db_url": "postgresql://ts/configured",
            "alpaca_api_key": "key-hunter2",
            "alpaca_api_secret": "secret-hunter2",
            **settings_values,
        }
    )
    results = {"side_effect": daily} if isinstance(daily, list) else {}
    with (
        patch("manta_trading.cli.app.Settings", return_value=settings),
        patch("manta_trading.cli.app.setup_logging"),
        patch.object(mod, "read_daily_volume", return_value=daily, **results),
    ):
        return CliRunner().invoke(app, ["data", "minute-scorecard", *args])


STORED = ("--source", "stored")


class TestStored:
    def test_the_block_is_the_designs_example(self, conn: MagicMock) -> None:
        result = _run(*STORED, "--sessions", "2026-12-01")
        assert result.exit_code == 0, result.output
        assert result.stdout == JPM_BLOCK + JPM_BLOCK.replace("JPM", "XOM")
        conn.opener.assert_called_once_with("postgresql://ts/configured")

    def test_overnight_minutes_carry_their_date(self, conn: MagicMock) -> None:
        result = _run(*STORED, "--sessions", "2026-12-08")
        assert "2026-12-07 21:00 to 19:56 ET, 79 outside" in result.stdout
        assert "repeated block: none" in result.stdout

    def test_symbols_are_the_outer_loop(self, conn: MagicMock) -> None:
        result = _run(*STORED, "--sessions", "2026-12-08, 2026-12-01")
        heads = [x for x in result.stdout.splitlines() if not x.startswith(" ")]
        assert heads == [
            "JPM  2026-12-08  stored",
            "JPM  2026-12-01  stored",
            "XOM  2026-12-08  stored",
            "XOM  2026-12-01  stored",
        ]

    def test_default_sessions(self, conn: MagicMock) -> None:
        with patch.object(mod, "SCORECARD_SESSIONS", (OVERNIGHT,)):
            result = _run(*STORED)
        assert result.stdout.startswith("JPM  2026-12-08  stored")


class TestCannotRun:
    @pytest.mark.parametrize(
        ("daily", "reason"),
        [(None, "no daily bar"), (Decimal(0), "the daily volume is 0")],
    )
    def test_no_daily_volume_reads_no_minutes(
        self, conn: MagicMock, daily: Decimal | None, reason: str
    ) -> None:
        result = _run(*STORED, "--sessions", "2026-12-01", daily=daily)
        assert result.exit_code == 2
        assert f"JPM 2026-12-01: {reason}" in result.stderr
        assert result.stdout == ""
        conn.execute.assert_not_called()

    @pytest.mark.parametrize("bars", [[], [(_window(REGULAR).close, 0, Decimal(1))]])
    def test_no_minutes(self, conn: MagicMock, bars: Bars) -> None:
        conn.execute.side_effect = None
        conn.execute.return_value = bars
        result = _run(*STORED, "--sessions", "2026-12-01")
        assert result.exit_code == 2
        assert "JPM 2026-12-01: no minutes" in result.stderr
        assert "ratio" not in result.output

    @pytest.mark.parametrize(
        ("sessions", "message"),
        [
            ("2026-12-01,2026-12-06", "2026-12-06 is not a trading session"),
            ("2026-12-01,yesterday", "'yesterday' is not a date"),
            ("", "'' is not a date"),
        ],
    )
    def test_a_bad_session_stops_it_before_any_output(
        self, conn: MagicMock, sessions: str, message: str
    ) -> None:
        result = _run(*STORED, "--sessions", sessions)
        assert result.exit_code == 2
        assert message in result.stderr
        assert result.stdout == ""

    @pytest.mark.parametrize(
        ("failure", "message"),
        [
            (None, "XOM 2026-12-01: no daily bar"),
            (psycopg.errors.QueryCanceled("canceling statement"), "canceling"),
        ],
    )
    def test_earlier_blocks_stay(
        self, conn: MagicMock, failure: Exception | None, message: str
    ) -> None:
        result = _run(*STORED, "--sessions", "2026-12-01", daily=[JPM_DAILY, failure])
        assert result.exit_code == 2
        assert result.stdout == JPM_BLOCK
        assert message in result.stderr


ALPACA = ("--source", "alpaca", "--sessions", "2026-12-08")
TC_PAGES = [
    (FIXTURES / f"alpaca_TC_2026-12-08_page{n}.json").read_bytes() for n in (1, 2)
]


@pytest.fixture
def alpaca() -> Iterator[MagicMock]:
    """Alpaca's side; its return value or side effect is the response."""
    handler = MagicMock()
    client = partial(
        AlpacaTradesClient,
        policy=RetryPolicy(retries=1, backoff_seconds=[0.0]),
        transport=httpx.MockTransport(handler),
    )
    with patch.object(alpaca_trades, "AlpacaTradesClient", client):
        yield handler


@pytest.mark.usefixtures("conn")
class TestAlpaca:
    def test_blocks_on_stdout_and_progress_on_stderr(self, alpaca: MagicMock) -> None:
        alpaca.side_effect = [httpx.Response(200, content=p) for p in TC_PAGES * 2]
        result = _run(*ALPACA, daily=Decimal(21_636))
        assert result.exit_code == 0, result.output
        assert result.stdout.startswith(
            "JPM  2026-12-08  alpaca\n"
            "  minute sum 21,636   daily 21,636   ratio 1.000\n"
        )
        assert "trades" not in result.stdout
        assert result.stderr.splitlines() == [
            "JPM 2026-12-08: 100 trades",
            "JPM 2026-12-08: 166 trades",
            "XOM 2026-12-08: 100 trades",
            "XOM 2026-12-08: 166 trades",
        ]

    @pytest.mark.parametrize(
        ("setting", "variable"),
        [
            ("alpaca_api_key", "MT_ALPACA_API_KEY"),
            ("alpaca_api_secret", "MT_ALPACA_API_SECRET"),
        ],
    )
    def test_a_missing_credential(
        self, alpaca: MagicMock, setting: str, variable: str
    ) -> None:
        result = _run(*ALPACA, **{setting: None})
        assert result.exit_code == 2
        assert f"{variable} is not set" in result.stderr
        alpaca.assert_not_called()

    def test_an_unusable_credential(self, alpaca: MagicMock) -> None:
        result = _run(*ALPACA, alpaca_api_secret="hunter2\n")
        assert result.exit_code == 2
        assert "credential" in result.stderr
        assert "hunter2" not in result.output

    @pytest.mark.parametrize("status", [429, 403])
    def test_an_http_error_prints_no_block(
        self, alpaca: MagicMock, status: int
    ) -> None:
        alpaca.return_value = httpx.Response(status)
        result = _run(*ALPACA)
        assert result.exit_code == 2
        assert "JPM 2026-12-08: " in result.stderr
        assert str(status) in result.stderr
        assert result.stdout == ""
        assert "hunter2" not in result.output

    def test_an_error_without_text_is_named(self, alpaca: MagicMock) -> None:
        alpaca.side_effect = httpx.ReadTimeout("")
        result = _run(*ALPACA)
        assert result.exit_code == 2
        assert "JPM 2026-12-08: ReadTimeout" in result.stderr

    def test_an_unusable_answer(self, alpaca: MagicMock) -> None:
        alpaca.return_value = httpx.Response(200, json={"message": "no"})
        result = _run(*ALPACA)
        assert result.exit_code == 2
        assert "JPM 2026-12-08: Alpaca's response has no trades" in result.stderr

    def test_a_symbol_without_trades(self, alpaca: MagicMock) -> None:
        body = {"trades": None, "next_page_token": None}
        alpaca.return_value = httpx.Response(200, json=body)
        result = _run(*ALPACA)
        assert result.exit_code == 2
        assert "JPM 2026-12-08: no minutes" in result.stderr

    @pytest.mark.parametrize(("minutes_after", "runs"), [(14, False), (15, True)])
    def test_the_free_plans_delay(
        self, alpaca: MagicMock, minutes_after: int, runs: bool
    ) -> None:
        alpaca.side_effect = [httpx.Response(200, content=p) for p in TC_PAGES * 2]
        now = _window(OVERNIGHT).end + timedelta(minutes=minutes_after)
        with patch.object(mod, "_utc_now", return_value=now):
            result = _run(*ALPACA)
        assert result.exit_code == (0 if runs else 2)
        assert alpaca.called is runs
        assert ("session 2026-12-08: Alpaca serves" in result.stderr) is not runs
