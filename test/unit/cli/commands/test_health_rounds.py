"""The verdict of the monthly rounds' health checks (issues #107, #109)."""

from __future__ import annotations

import pytest

from manta_trading.cli.commands.health_rounds import check_round


def test_all_listed_symbols_read_lately_passes() -> None:
    check = check_round("splits", 20_000, 0, 0)
    assert check.ok
    assert "20000" in check.detail


@pytest.mark.parametrize(("never", "stale"), [(3, 0), (0, 7)])
def test_a_waiting_symbol_fails(never: int, stale: int) -> None:
    check = check_round("splits", 20_000, never, stale)
    assert not check.ok
    assert str(never or stale) in check.detail
