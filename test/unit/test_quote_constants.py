"""Wire values of the slice 191 enums: API contract and stored data."""

from __future__ import annotations

from manta_trading.constants import AssetClass, QuoteBasis, QuoteStatus


def test_asset_class_values_match_stored_rows() -> None:
    assert [m.value for m in AssetClass] == ["equity", "index"]


def test_quote_status_values_in_precedence_order() -> None:
    assert [m.value for m in QuoteStatus] == [
        "unknown_symbol",
        "no_recent_close",
        "realtime_unavailable",
        "ok",
    ]


def test_quote_basis_values() -> None:
    assert [m.value for m in QuoteBasis] == ["daily_close"]
