"""``mt data minute-volume`` with its readers patched (slice 178, D5)."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Sequence
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any
from unittest.mock import MagicMock, patch

import psycopg
import pytest
from click.testing import Result
from typer.testing import CliRunner

from manta_trading.cli.app import app
from manta_trading.cli.commands import minute_volume as mod
from manta_trading.data.quality.minute_volume import (
    SessionWindow,
    SessionWindowError,
    SymbolVolume,
)

URL = "postgresql://ts/configured"
NOW = datetime(2026, 12, 11, 12, tzinfo=UTC)
FIRST = date(2026, 12, 8)
Volumes = Sequence[SymbolVolume]


def _window(session: date) -> SessionWindow:
    """A session ending at 20:00 ET on its date."""
    end = datetime(session.year, session.month, session.day, 1, tzinfo=UTC) + timedelta(
        days=1
    )
    return SessionWindow(
        session=session,
        start=end - timedelta(days=1),
        end=end,
        open=end - timedelta(hours=10, minutes=30),
        close=end - timedelta(hours=4),
        extended_open=end - timedelta(hours=16),
        extended_close=end,
    )


def _market(minutes: int | None) -> list[SymbolVolume]:
    """600 symbols that all have the same minute volume."""
    return [SymbolVolume(f"S{n}", minutes, Decimal(2_000_000)) for n in range(600)]


GOOD = _market(2_000_000)
BAD = _market(3_000_000)


@pytest.fixture
def opened() -> Iterator[MagicMock]:
    with patch.object(mod, "open_read_only") as opener:
        opener.return_value.__exit__.return_value = False
        yield opener


def _run(
    *args: str,
    days: int = 1,
    volumes: Volumes | list[Volumes | Exception] | Callable[..., Volumes] = GOOD,
    url: str | None = URL,
) -> Result:
    """Run over ``days`` sessions from FIRST; ``volumes`` is a reader or its results."""
    settings = MagicMock(timescale_db_url=url)
    windows = [_window(FIRST + timedelta(days=n)) for n in range(days)]
    reader: dict[str, Any] = (
        {"side_effect": volumes}
        if callable(volumes) or not isinstance(volumes[0], SymbolVolume)
        else {"return_value": volumes}
    )
    with (
        patch("manta_trading.cli.app.Settings", return_value=settings),
        patch("manta_trading.cli.app.setup_logging"),
        patch.object(mod, "_utc_now", return_value=NOW),
        patch.object(mod, "read_session_windows", return_value=windows),
        patch.object(mod, "read_symbol_volumes", **reader),
    ):
        return CliRunner().invoke(app, ["data", "minute-volume", *args])


def _labels(result: Result) -> list[str]:
    """``FAIL 2026-12-08`` and so on, one per printed line."""
    return [line.split(":")[0] for line in result.stdout.splitlines()]


@pytest.mark.usefixtures("opened")
class TestVerdicts:
    def test_every_session_passing_is_exit_0(self) -> None:
        result = _run("--from", "2026-12-08", "--to", "2026-12-09", days=2)
        assert result.exit_code == 0, result.output
        assert _labels(result) == ["OK   2026-12-08", "OK   2026-12-09"]
        assert "0.0% of 600 liquid symbols" in result.stdout

    def test_one_failure_is_exit_1_and_later_sessions_are_judged(self) -> None:
        result = _run(
            "--from",
            "2026-12-08",
            "--to",
            "2026-12-10",
            days=3,
            volumes=[BAD, GOOD, GOOD],
        )
        assert result.exit_code == 1
        assert _labels(result) == [
            "FAIL 2026-12-08",
            "OK   2026-12-09",
            "OK   2026-12-10",
        ]

    def test_no_minute_bars_fails(self) -> None:
        result = _run("--from", "2026-12-08", volumes=_market(None))
        assert result.exit_code == 1
        assert result.stdout == "FAIL 2026-12-08: no minute bars to compare\n"


class TestCannotRun:
    def test_a_timeout_keeps_the_printed_lines(self, opened: MagicMock) -> None:
        timeout = psycopg.errors.QueryCanceled("canceling statement due to timeout")
        result = _run(
            "--from",
            "2026-12-08",
            "--to",
            "2026-12-10",
            days=3,
            volumes=[GOOD, BAD, timeout],
        )
        assert result.exit_code == 2
        assert _labels(result) == ["OK   2026-12-08", "FAIL 2026-12-09"]
        assert "canceling statement" in result.stderr

    def test_a_session_whose_span_has_not_ended(self, opened: MagicMock) -> None:
        judged = MagicMock(return_value=GOOD)
        result = _run(
            "--from", "2026-12-10", "--to", "2026-12-11", days=4, volumes=judged
        )
        assert result.exit_code == 2
        assert "session 2026-12-11 has not ended" in result.stderr
        assert result.stdout == ""
        judged.assert_not_called()

    def test_a_range_without_a_session(self, opened: MagicMock) -> None:
        result = _run("--from", "2026-12-05", "--to", "2026-12-06", days=0)
        assert result.exit_code == 2
        assert "no trading session from 2026-12-05 to 2026-12-06" in result.stderr

    def test_a_reversed_range(self, opened: MagicMock) -> None:
        result = _run("--from", "2026-12-09", "--to", "2026-12-08")
        assert result.exit_code == 2
        assert "--to 2026-12-08 is before --from 2026-12-09" in result.stderr

    def test_a_session_without_its_bounds(self, opened: MagicMock) -> None:
        def broken(*_: object, **__: object) -> Volumes:
            raise SessionWindowError("session 2026-12-08: extended close is missing")

        result = _run("--from", "2026-12-08", volumes=broken)
        assert result.exit_code == 2
        assert "extended close is missing" in result.stderr


class TestDatabaseUrl:
    @pytest.mark.parametrize(
        ("args", "url"),
        [((), URL), (("--db-url", "postgresql://ts/other"), "postgresql://ts/other")],
    )
    def test_the_connection_is_read_only(
        self, opened: MagicMock, args: tuple[str, ...], url: str
    ) -> None:
        assert _run("--from", "2026-12-08", *args).exit_code == 0
        opened.assert_called_once_with(url)

    def test_no_url_is_configured(self, opened: MagicMock) -> None:
        result = _run("--from", "2026-12-08", url=None)
        assert result.exit_code == 2
        assert "MT_TIMESCALE_DB_URL" in result.stderr
        opened.assert_not_called()

    def test_an_empty_option_does_not_read_the_default(self, opened: MagicMock) -> None:
        result = _run("--from", "2026-12-08", "--db-url", "")
        assert result.exit_code == 2
        assert "--db-url is empty" in result.stderr
        opened.assert_not_called()

    @pytest.mark.parametrize(
        "url",
        [
            "postgresql://me:hunter2%zz@ts/db",
            "postgresql://me:x@hunter2@ts/db",
            "postgresql://me:hunter2/x@ts/db",
            "ts password hunter2",
        ],
    )
    def test_a_malformed_url_is_not_repeated(self, url: str) -> None:
        """Nothing patches the connection: the driver would quote the string."""
        result = _run("--from", "2026-12-08", "--db-url", url)
        assert result.exit_code == 2
        assert "the database URL cannot be parsed" in result.stderr
        assert "hunter2" not in result.output
