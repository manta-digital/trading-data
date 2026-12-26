"""Slice 180: Alpaca's many-symbol answers from the fixtures, for both test tiers."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path
from typing import Any

from manta_trading.data.historical_minute.alpaca_trades import (
    AlpacaTrade,
    parse_trade,
)

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "alpaca_trades"
BATCH_PAGES = ("batch_page1", "batch_page2")
BATCH_SYMBOLS = ("SIF", "TC", "UG", "UUU")
"""The symbols the batch was asked for; ``UUU`` has no trades in it."""


def load_body(name: str) -> dict[str, Any]:
    """One stored response body, decimals kept exact."""
    text = (FIXTURES / f"{name}.json").read_text()
    body: dict[str, Any] = json.loads(text, parse_float=Decimal)
    return body


def load_page(name: str) -> dict[str, list[AlpacaTrade]]:
    """The trades by symbol of one stored response body."""
    trades: dict[str, list[dict[str, Any]]] = load_body(name)["trades"]
    return {
        symbol: [parse_trade(raw) for raw in raws] for symbol, raws in trades.items()
    }
