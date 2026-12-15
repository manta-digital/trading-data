"""``symbol_list_hook``: which daemon runs get the symbol-list update (slice 176 D1)."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock

from manta_trading.cli.commands.symbol_list import symbol_list_hook


def _settings(**overrides: Any) -> Any:
    values = {"timescale_db_url": "postgresql://app/db", "eodhd_api_key": "key"}
    return SimpleNamespace(**{**values, **overrides})


def test_a_scoped_run_gets_no_update() -> None:
    hook = symbol_list_hook(_settings(), MagicMock(), MagicMock(), all_active=False)
    assert hook is None


def test_an_all_active_run_gets_the_update() -> None:
    assert callable(
        symbol_list_hook(_settings(), MagicMock(), MagicMock(), all_active=True)
    )


def test_without_recording_or_credentials_the_daily_cycle_runs_alone() -> None:
    assert symbol_list_hook(_settings(), None, None, all_active=True) is None
    assert (
        symbol_list_hook(
            _settings(eodhd_api_key=None), MagicMock(), MagicMock(), all_active=True
        )
        is None
    )
