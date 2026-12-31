"""The runner's calls of the history refreshes and the price check (#107, #109)."""

from __future__ import annotations

from datetime import date
from unittest.mock import MagicMock, patch

import pytest

from manta_trading.data.acquisition.daemon.runner import (
    _refresh_histories,
    make_price_check_fn,
)

_ADJUSTMENT = "manta_trading.data.adjustment"


def test_a_failed_refresh_is_logged_and_the_next_one_runs(
    caplog: pytest.LogCaptureFixture,
) -> None:
    today = date(2026, 12, 29)
    failing = MagicMock(
        side_effect=RuntimeError("EODHD answered 402"), __name__="refresh_splits"
    )
    with (
        patch("psycopg.connect") as connect,
        patch(f"{_ADJUSTMENT}.split_refresh.refresh_splits", failing),
        patch(f"{_ADJUSTMENT}.dividend_refresh.refresh_dividends") as dividends,
    ):
        _refresh_histories("db", "key", today)
    connect.assert_called_with("db", autocommit=True)
    assert failing.call_args.kwargs == {"api_key": "key", "today": today}
    assert dividends.call_args.kwargs == {"api_key": "key", "today": today}
    assert "refresh_splits stopped early" in caplog.text


def test_without_an_alpaca_key_the_price_check_says_so(
    caplog: pytest.LogCaptureFixture,
) -> None:
    settings = MagicMock(timescale_db_url="db", alpaca_api_key=None)
    with patch("psycopg.connect") as connect:
        make_price_check_fn(settings)(lambda: True, MagicMock())
    connect.assert_not_called()
    assert "MT_ALPACA_API_KEY" in caplog.text


def test_the_accuracy_check_gets_the_client_it_was_given() -> None:
    settings, polygon = MagicMock(timescale_db_url="db"), MagicMock()
    with (
        patch("psycopg.connect"),
        patch(f"{_ADJUSTMENT}.price_check.check_daily_prices") as prices,
        patch("manta_trading.data.quality.accuracy.check_accuracy") as accuracy,
    ):
        make_price_check_fn(settings)(lambda: True, polygon)
    prices.assert_called_once()
    assert accuracy.call_args.args[2] is polygon


def test_the_accuracy_check_runs_after_a_failed_price_check() -> None:
    settings = MagicMock(timescale_db_url="db")
    failing = MagicMock(side_effect=RuntimeError("boom"))
    with (
        patch("psycopg.connect"),
        patch(f"{_ADJUSTMENT}.price_check.check_daily_prices", failing),
        patch("manta_trading.data.quality.accuracy.check_accuracy") as accuracy,
        pytest.raises(RuntimeError, match="boom"),
    ):
        make_price_check_fn(settings)(lambda: True, MagicMock())
    accuracy.assert_called_once()
