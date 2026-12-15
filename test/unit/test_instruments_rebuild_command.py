"""``mt data instruments rebuild`` after slice 176: only the Finnhub pass is left."""

from __future__ import annotations

import re
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from click.testing import Result
from typer.testing import CliRunner

from manta_trading.cli.app import app

runner = CliRunner()
SRC = Path(__file__).resolve().parents[2] / "src"
MIGRATIONS = SRC / "manta_trading" / "market" / "schema" / "migrations"


def _settings() -> MagicMock:
    settings = MagicMock()
    settings.timescale_db_url = "postgresql://ts/db"
    settings.finnhub_api_key = "KEY"
    return settings


def _invoke(*args: str) -> tuple[Result, AsyncMock]:
    run = AsyncMock(return_value={"non_us_left": 1, "finnhub_populated": 0})
    with (
        patch("manta_trading.cli.app.Settings", return_value=_settings()),
        patch("manta_trading.cli.app.setup_logging"),
        patch("manta_trading.data.universe.rebuild.run_rebuild", run),
    ):
        result = runner.invoke(app, ["data", "instruments", "rebuild", *args])
    return result, run


def test_rebuild_without_only_finnhub_changes_nothing_and_names_update() -> None:
    result, run = _invoke()
    assert result.exit_code != 0
    assert "instruments update" in result.output
    run.assert_not_called()


def test_rebuild_only_finnhub_reports_non_us_left_and_no_removed_keys() -> None:
    result, run = _invoke("--only-finnhub", "--json")
    assert result.exit_code == 0
    run.assert_awaited_once()
    assert "non_us_left" in result.output
    for gone in ("non_us_dropped", "orphans_deleted", "inserted", "would_process"):
        assert gone not in result.output


def test_the_removed_options_are_gone() -> None:
    for option in ("--only-names", "--skip-finnhub"):
        result, _ = _invoke(option)
        assert result.exit_code == 2  # unknown option


def test_no_source_file_deletes_from_instruments() -> None:
    """Nothing is ever deleted from ``instruments`` (slice 176); migrations excepted."""
    pattern = re.compile(r"DELETE\s+FROM\s+instruments\b", re.IGNORECASE)
    offenders = [
        str(path.relative_to(SRC))
        for path in SRC.rglob("*.py")
        if MIGRATIONS not in path.parents and pattern.search(path.read_text())
    ]
    assert offenders == []
