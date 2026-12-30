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
        make_price_check_fn(settings)(lambda: True)
    connect.assert_not_called()
    assert "MT_ALPACA_API_KEY" in caplog.text


def test_without_a_polygon_key_only_the_accuracy_check_is_left_out(
    caplog: pytest.LogCaptureFixture,
) -> None:
    settings = MagicMock(timescale_db_url="db", polygon_api_key=None)
    with (
        patch("psycopg.connect"),
        patch(f"{_ADJUSTMENT}.price_check.check_daily_prices") as prices,
        patch("manta_trading.data.quality.accuracy.check_accuracy") as accuracy,
    ):
        make_price_check_fn(settings)(lambda: True)
    prices.assert_called_once()
    accuracy.assert_not_called()
    assert "MT_POLYGON_API_KEY" in caplog.text
