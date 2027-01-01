"""``mt data pull 1d`` reads stocks only (slice 195 D5)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import date
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import psycopg
import pytest
from alpaca_minutes_support import add_instrument, emptied_database
from click.testing import Result
from index_support import add_index
from typer.testing import CliRunner

from manta_trading.cli.app import app
from manta_trading.data.acquisition.daemon import daily

INDEX = "GSPC.INDX"


@pytest.fixture
def conn(session_migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    for one in emptied_database(session_migrated_db):
        add_instrument(one, "AAPL")
        add_instrument(one, "GONE", delisted=date(2026, 1, 2))
        add_index(one, INDEX, "polygon")
        add_index(one, "OLD.INDX", "eodhd")
        one.execute(
            "UPDATE instruments SET delisted_at_eodhd = true WHERE symbol = 'OLD.INDX'"
        )
        yield one


@pytest.fixture
def refetch(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """Stands for the read of one symbol."""
    read = MagicMock(
        return_value=MagicMock(success_count=1, partial_count=0, empty_count=0)
    )
    monkeypatch.setattr(daily, "run_daily_refetch", read)
    return read


def pull(url: str, *args: str) -> Result:
    env = {"MT_TIMESCALE_DB_URL": url, "MT_EODHD_API_KEY": "not-a-key"}
    return CliRunner(env=env).invoke(app, ["data", "pull", "1d", *args])


def test_a_named_index_refuses_the_run(
    session_migrated_db: str,
    conn: psycopg.Connection[Any],
    refetch: MagicMock,
    tmp_path: Path,
) -> None:
    lists = tmp_path / "lists.yaml"
    lists.write_text(f"lists:\n  mixed:\n    symbols: [AAPL, {INDEX}]\n")
    for args in (
        ("--symbol", INDEX),
        ("--symbols", f"AAPL,{INDEX.lower()}"),
        ("--list", "mixed", "--config", str(lists)),
        ("--symbols", f"AAPL,{INDEX}", "--reset", "--yes"),
        ("--symbols", f"AAPL,{INDEX}", "--dry-run"),
    ):
        result = pull(session_migrated_db, *args)
        assert result.exit_code == 1, result.output
        assert INDEX in result.output and "whole" in result.output
    refetch.assert_not_called()


def test_the_universe_holds_no_index(
    session_migrated_db: str, conn: psycopg.Connection[Any], refetch: MagicMock
) -> None:
    for args, stocks in (((), ["AAPL"]), (("--include-delisted",), ["AAPL", "GONE"])):
        refetch.reset_mock()
        result = pull(session_migrated_db, "--universe", *args)
        assert result.exit_code == 0, result.output
        assert [call.args[0] for call in refetch.call_args_list] == stocks
