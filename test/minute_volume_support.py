"""Loaders for the slice 178 fixtures, shared by the unit and integration tiers."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from manta_trading.data.adjustment.k_factor import Split

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "minute_volume"


@dataclass(frozen=True)
class MarketRow:
    """One liquid symbol of a market file, volumes as stored."""

    symbol: str
    minute_volume: int | None
    daily_volume: int
    splits: tuple[Split, ...]


@dataclass(frozen=True)
class BarRow:
    """One stored minute bar of a bars file."""

    time: datetime
    open: Decimal
    volume: int


def _parse_splits(symbol: str, cell: str) -> tuple[Split, ...]:
    splits: list[Split] = []
    for part in filter(None, cell.split(";")):
        ex_date, ratio = part.split(":")
        ratio_to, ratio_from = ratio.split("/")
        splits.append(
            Split(
                symbol,
                date.fromisoformat(ex_date),
                Decimal(ratio_to),
                Decimal(ratio_from),
            )
        )
    return tuple(splits)


def load_market(session: date) -> list[MarketRow]:
    """The rows of ``market_<session>.csv``."""
    with (FIXTURES / f"market_{session}.csv").open(newline="") as handle:
        return [
            MarketRow(
                symbol=row["symbol"],
                minute_volume=(
                    int(row["minute_volume"]) if row["minute_volume"] else None
                ),
                daily_volume=int(row["daily_volume"]),
                splits=_parse_splits(row["symbol"], row["splits"]),
            )
            for row in csv.DictReader(handle)
        ]


def load_bars(symbol: str, session: date) -> list[BarRow]:
    """The rows of ``bars_<symbol>_<session>.csv``, oldest first."""
    with (FIXTURES / f"bars_{symbol}_{session}.csv").open(newline="") as handle:
        return [
            BarRow(
                time=datetime.fromisoformat(row["time"]),
                open=Decimal(row["open"]),
                volume=int(row["volume"]),
            )
            for row in csv.DictReader(handle)
        ]
