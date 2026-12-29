"""The runner's call of the split refresh (issue #107)."""

from __future__ import annotations

from datetime import date
from unittest.mock import patch

import pytest

from manta_trading.data.acquisition.daemon.runner import _refresh_split_history

_REFRESH = "manta_trading.data.adjustment.split_refresh.refresh_splits"


def test_a_failed_refresh_is_logged_and_does_not_stop_the_pass(
    caplog: pytest.LogCaptureFixture,
) -> None:
    today = date(2026, 12, 29)
    with (
        patch("psycopg.connect") as connect,
        patch(_REFRESH, side_effect=RuntimeError("EODHD answered 402")) as refresh,
    ):
        _refresh_split_history("db", "key", today)
    connect.assert_called_once_with("db", autocommit=True)
    assert refresh.call_args.kwargs == {"api_key": "key", "today": today}
    assert "the split refresh stopped early" in caplog.text
