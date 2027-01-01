"""``mt data daemon run``: a symbol scope is for the daily pass only (slice 180)."""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock

import pytest
from typer.testing import CliRunner

from manta_trading.cli.app import app
from manta_trading.constants import CycleGranularity

_RUN = ["data", "daemon", "run"]


@pytest.fixture
def runner_class(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """A stand-in for ``Runner`` whose loop ends at once with exit code 0."""
    monkeypatch.setenv("MT_TIMESCALE_DB_URL", "postgresql://nobody@127.0.0.1:1/none")
    monkeypatch.setenv("MT_POLYGON_API_KEY", "not-a-key")
    runner = MagicMock()
    runner.return_value.start.return_value = 0
    monkeypatch.setattr("manta_trading.data.acquisition.daemon.runner.Runner", runner)
    return runner


@pytest.fixture
def connect(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    connection = MagicMock()
    monkeypatch.setattr("psycopg.connect", connection)
    return connection


@pytest.mark.parametrize(
    "args",
    [
        ["--minute", "--symbols", "AAPL"],
        ["--minute", "--list", "priority1"],
        ["--minute", "--daily", "--symbols", "AAPL"],
        ["--symbols", "AAPL"],
        ["--list", "priority1"],
    ],
    ids=" ".join,
)
def test_a_scope_with_the_minute_pass_is_refused(
    args: list[str], runner_class: MagicMock, connect: MagicMock
) -> None:
    result = CliRunner().invoke(app, [*_RUN, *args])

    assert result.exit_code == 1
    assert "--daily" in result.output
    runner_class.assert_not_called()
    connect.assert_not_called()


def test_a_daily_run_takes_symbols(runner_class: MagicMock) -> None:
    result = CliRunner().invoke(app, [*_RUN, "--daily", "--symbols", "AAPL,MSFT"])

    assert result.exit_code == 0, result.output
    config: Any = runner_class.call_args.args[0]
    assert config.scope == ("AAPL", "MSFT")
    assert config.granularities == frozenset({CycleGranularity.DAILY})
    assert config.terminate_when_drained
    assert runner_class.call_args.kwargs["run_index_step"] is None


def test_a_run_over_all_symbols_reads_the_indexes(
    runner_class: MagicMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        "manta_trading.cli.commands.data.make_pass_run_recorder",
        MagicMock(return_value=(None, None)),
    )
    result = CliRunner().invoke(app, [*_RUN, "--daily"])

    assert result.exit_code == 0, result.output
    assert runner_class.call_args.kwargs["run_index_step"] is not None


@pytest.mark.parametrize("args", [["--daily"], []], ids=["--daily", "both"])
def test_a_daily_run_needs_the_polygon_key(
    args: list[str],
    runner_class: MagicMock,
    connect: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MT_POLYGON_API_KEY", "")
    result = CliRunner().invoke(app, [*_RUN, *args])

    assert result.exit_code == 1
    assert "MT_POLYGON_API_KEY" in result.output
    runner_class.assert_not_called()
    connect.assert_not_called()


def test_a_minute_run_needs_no_polygon_key(
    runner_class: MagicMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MT_POLYGON_API_KEY", "")
    monkeypatch.setenv("MT_ALPACA_API_KEY", "not-a-key")
    monkeypatch.setenv("MT_ALPACA_API_SECRET", "not-a-secret")
    result = CliRunner().invoke(app, [*_RUN, "--minute"])

    assert result.exit_code == 0, result.output
    runner_class.assert_called_once()


def test_a_minute_run_needs_the_alpaca_keys(
    runner_class: MagicMock, connect: MagicMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MT_ALPACA_API_KEY", "")
    result = CliRunner().invoke(app, [*_RUN, "--minute"])

    assert result.exit_code == 1
    assert "MT_ALPACA_API_KEY" in result.output
    runner_class.assert_not_called()
    connect.assert_not_called()
