"""Slice 178 fixtures: file loaders for both test tiers, and a database loader."""

from __future__ import annotations

import csv
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, time
from decimal import Decimal
from pathlib import Path
from typing import Any

import psycopg

from manta_trading.constants import OFF_TAPE_DAY_TZ
from manta_trading.data.adjustment.k_factor import Split
from manta_trading.data.universe.eodhd_classification import EodhdType

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "minute_volume"
SESSION_OPEN_ET = time(9, 30)


@dataclass(frozen=True)
class MarketRow:
    """One liquid symbol of a market file, volumes as stored."""

    symbol: str
    minute_volume: int | None
    daily_volume: int
    splits: tuple[Split, ...] = ()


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


_TEMP = "_market_fixture"


def _copy(
    conn: psycopg.Connection[Any],
    table: str,
    columns: str,
    rows: Iterable[Sequence[object]],
    *,
    skip_existing: bool = False,
) -> None:
    """COPY rows into a table, optionally leaving rows already there alone."""
    with conn.cursor() as cur:
        target = table
        if skip_existing:
            target = _TEMP
            cur.execute(
                f"CREATE TEMP TABLE {_TEMP} AS SELECT {columns} FROM {table} LIMIT 0"
            )
        with cur.copy(f"COPY {target} ({columns}) FROM STDIN") as copy:
            for row in rows:
                copy.write_row(row)
        if skip_existing:
            cur.execute(
                f"INSERT INTO {table} ({columns}) SELECT {columns} FROM {_TEMP}"
                " ON CONFLICT DO NOTHING"
            )
            cur.execute(f"DROP TABLE {_TEMP}")


def seed_market(
    conn: psycopg.Connection[Any],
    session: date,
    rows: Sequence[MarketRow],
    *,
    minutes: bool = True,
    eodhd_type: EodhdType = EodhdType.COMMON_STOCK,
) -> None:
    """Load market rows into a migrated throwaway database.

    Writes instruments, splits, the daily bars, and one minute bar per symbol at
    the session open that holds its whole minute sum. Types and prices are not in
    the fixtures, so they are fixed values. Instruments and splits already there
    are kept, so two sessions can share a database.
    """
    opened = datetime.combine(session, SESSION_OPEN_ET, tzinfo=OFF_TAPE_DAY_TZ)
    midnight = datetime.combine(session, time(0), tzinfo=UTC)
    _copy(
        conn,
        "instruments",
        "canonical_id, symbol, asset_class, venue, eodhd_type, eodhd_exchange",
        (
            (f"{r.symbol}.US", r.symbol, "equity", "US", eodhd_type, "NYSE")
            for r in rows
        ),
        skip_existing=True,
    )
    _copy(
        conn,
        "splits",
        "symbol, ex_date, ratio_to, ratio_from",
        (
            (s.symbol, s.ex_date, s.ratio_to, s.ratio_from)
            for r in rows
            for s in r.splits
        ),
        skip_existing=True,
    )
    columns = "time, symbol, open, high, low, close, volume"
    _copy(
        conn,
        "daily_ohlcv",
        columns,
        ((midnight, r.symbol, 1, 1, 1, 1, r.daily_volume) for r in rows),
    )
    if minutes:
        _copy(
            conn,
            "minute_ohlcv",
            f"{columns}, provider",
            (
                (opened, r.symbol, 1, 1, 1, 1, r.minute_volume, "eodhd")
                for r in rows
                if r.minute_volume is not None
            ),
        )
