"""Our tickers in Alpaca's spelling (slice 180 D8)."""

from __future__ import annotations

import pytest

from manta_trading.data.historical_minute.alpaca_symbols import to_alpaca_symbol


@pytest.mark.parametrize(
    ("ours", "theirs"),
    [
        ("AAPL", "AAPL"),
        ("BRK-B", "BRK.B"),
        ("BAC-PL", "BAC.PRL"),
        ("BAC-P-L", "BAC.PRL"),
        ("BAC-PR", "BAC.PRR"),
        ("BAC-P", "BAC.PR"),
        ("IPV-WS", "IPV.WS"),
        ("IPV-WT", "IPV.WS"),
        ("ALUB-UN", "ALUB.U"),
        ("ALUB-U", "ALUB.U"),
        ("GDL-R", "GDL.RT"),
        ("GDL-RT", "GDL.RT"),
        ("GEV-WI", "GEV.WI"),
        ("X_old", "X"),
        ("X_old1", "X"),
        ("X_old2", "X"),
        ("BRK-B_old", "BRK.B"),
    ],
)
def test_a_ticker_with_a_spelling(ours: str, theirs: str) -> None:
    assert to_alpaca_symbol(ours) == theirs


@pytest.mark.parametrize(
    "ours", ["ABC1", "A2B", "X-WS-A", "X-P1", "", "-B", "GSPC.INDX2"]
)
def test_a_ticker_without_one(ours: str) -> None:
    assert to_alpaca_symbol(ours) is None


def test_two_tickers_can_share_a_spelling() -> None:
    assert to_alpaca_symbol("ALUB-U") == to_alpaca_symbol("ALUB-UN")
