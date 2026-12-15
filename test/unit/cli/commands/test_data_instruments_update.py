"""CLI wiring of ``instruments update`` and ``caggs refresh --pending`` (slice 176)."""

from __future__ import annotations

import contextlib
from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from manta_trading.cli.app import app

runner = CliRunner()


def _settings(**overrides: object) -> MagicMock:
    s = MagicMock()
    s.timescale_db_url = "postgresql://app/db"
    s.eodhd_api_key = "key"
    s.daily_provider.value = "eodhd"
    for key, value in overrides.items():
        setattr(s, key, value)
    return s


@contextlib.contextmanager
def _patch_app(settings: MagicMock):  # type: ignore[no-untyped-def]
    with (
        patch("manta_trading.cli.app.Settings", return_value=settings),
        patch("manta_trading.cli.app.setup_logging"),
    ):
        yield


def test_update_exits_with_the_runs_code() -> None:
    with (
        _patch_app(_settings()),
        patch(
            "manta_trading.cli.commands.symbol_list.run_instruments_update",
            return_value=2,
        ) as run,
    ):
        result = runner.invoke(app, ["data", "instruments", "update", "--dry-run"])
    assert result.exit_code == 2
    assert run.call_args.kwargs == {"dry_run": True}


def test_update_without_a_database_url_exits_1() -> None:
    with _patch_app(_settings(timescale_db_url=None)):
        result = runner.invoke(app, ["data", "instruments", "update"])
    assert result.exit_code == 1


def test_pending_refuses_to_combine_with_a_window() -> None:
    with (
        _patch_app(_settings(timescale_maintenance_url="postgresql://mig/db")),
        patch("manta_trading.cli.commands.data._get_maintenance_url", return_value="x"),
    ):
        for extra in (
            ["--granularity", "5m"],
            ["--start", "2020-01-01"],
            ["--end", "2020-02-01"],
        ):
            result = runner.invoke(
                app, ["data", "caggs", "refresh", "--pending", *extra]
            )
            assert result.exit_code == 1
            assert "cannot be combined" in result.output


def test_pending_runs_the_pending_refresh() -> None:
    with (
        _patch_app(_settings()),
        patch("manta_trading.cli.commands.data._get_maintenance_url", return_value="x"),
        patch(
            "manta_trading.cli.commands.symbol_list.run_caggs_refresh_pending",
            return_value=0,
        ) as run,
    ):
        result = runner.invoke(app, ["data", "caggs", "refresh", "--pending"])
    assert result.exit_code == 0
    assert run.call_args.args == ("x", False)
