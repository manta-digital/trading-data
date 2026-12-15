"""The symbol-list writer on a real database (slice 176 D5)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime
from typing import Any

import psycopg
import pytest
from tick_support.api import client_for

from manta_trading.data.base.instrument_registry import InstrumentRegistry
from manta_trading.data.lists import intersect_with_active


def _row(
    symbol: str, *, canonical_id: str | None = None, delisted: bool = False
) -> dict[str, Any]:
    return {
        "canonical_id": canonical_id or f"{symbol}.US",
        "symbol": symbol,
        "asset_class": "equity",
        "venue": "NYSE" if canonical_id else "US",
        "currency": "USD",
        "trading_calendar_id": "NYSE",
        "eodhd_type": "Common Stock",
        "eodhd_exchange": "NYSE",
        "delisted_at_eodhd": delisted,
        "name": f"{symbol} Corp",
    }


@pytest.fixture
def registry(migrated_db: str) -> Iterator[InstrumentRegistry]:
    reg = InstrumentRegistry(conninfo=migrated_db)
    yield reg
    reg.close()


@pytest.fixture
def conn(migrated_db: str) -> Iterator[psycopg.Connection[Any]]:
    with psycopg.connect(migrated_db, autocommit=True) as connection:
        yield connection


def _id(conn: psycopg.Connection[Any], symbol: str) -> int:
    row = conn.execute(
        "SELECT instrument_id FROM instruments WHERE symbol = %s", (symbol,)
    ).fetchone()
    assert row is not None
    return int(row[0])


def _state(conn: psycopg.Connection[Any], symbol: str) -> tuple[Any, ...]:
    row = conn.execute(
        "SELECT delisted_at_eodhd, delisted_date, name, eodhd_type, eodhd_exchange, "
        "canonical_id, venue, updated_at FROM instruments WHERE symbol = %s",
        (symbol,),
    ).fetchone()
    assert row is not None
    return row


def _bar(conn: psycopg.Connection[Any], symbol: str, day: date) -> None:
    conn.execute(
        "INSERT INTO daily_ohlcv (time, symbol, open, high, low, close, volume) "
        "VALUES (%s, %s, 1, 1, 1, 1, 1)",
        (datetime(day.year, day.month, day.day, tzinfo=UTC), symbol),
    )


def _delist(instrument_id: int, *, in_eodhd_delisted: bool) -> dict[str, Any]:
    return {"instrument_id": instrument_id, "in_eodhd_delisted": in_eodhd_delisted}


def test_in_neither_list_takes_the_last_stored_bar_and_drops_out_of_active(
    registry: InstrumentRegistry, conn: psycopg.Connection[Any], migrated_db: str
) -> None:
    registry.apply_symbol_list_changes([_row("NEIA"), _row("NEIB")], [], [], [])
    _bar(conn, "NEIA", date(2024, 3, 1))
    _bar(conn, "NEIA", date(2024, 3, 4))

    counts = registry.apply_symbol_list_changes(
        [],
        [
            _delist(_id(conn, "NEIA"), in_eodhd_delisted=False),
            _delist(_id(conn, "NEIB"), in_eodhd_delisted=False),
        ],
        [],
        [],
    )

    assert counts.delisted == 2
    assert _state(conn, "NEIA")[:2] == (True, date(2024, 3, 4))
    assert _state(conn, "NEIB")[:2] == (True, None)  # no bars: the date stays NULL
    assert intersect_with_active(["NEIA", "NEIB"], conn) == []
    for client in client_for(migrated_db, None):
        assert client.get("/api/v1/symbols/NEIA").json()["active"] is False


def test_in_eodhd_delisted_list_leaves_the_date_for_the_final_fetch(
    registry: InstrumentRegistry, conn: psycopg.Connection[Any]
) -> None:
    registry.apply_symbol_list_changes([_row("DELA")], [], [], [])
    _bar(conn, "DELA", date(2024, 3, 4))
    registry.apply_symbol_list_changes(
        [], [_delist(_id(conn, "DELA"), in_eodhd_delisted=True)], [], []
    )
    assert _state(conn, "DELA")[:2] == (True, None)


def test_relisted_clears_the_flag_and_the_date(
    registry: InstrumentRegistry, conn: psycopg.Connection[Any]
) -> None:
    registry.apply_symbol_list_changes([_row("REL")], [], [], [])
    _bar(conn, "REL", date(2024, 3, 4))
    instrument_id = _id(conn, "REL")
    registry.apply_symbol_list_changes(
        [], [_delist(instrument_id, in_eodhd_delisted=False)], [], []
    )
    assert _state(conn, "REL")[:2] == (True, date(2024, 3, 4))

    counts = registry.apply_symbol_list_changes(
        [], [], [{"instrument_id": instrument_id}], []
    )
    assert counts.relisted == 1
    assert _state(conn, "REL")[:2] == (False, None)


def test_a_call_with_no_difference_changes_no_updated_at(
    registry: InstrumentRegistry, conn: psycopg.Connection[Any]
) -> None:
    registry.apply_symbol_list_changes(
        [_row("SAME"), _row("GONE", delisted=True)], [], [], []
    )
    same, gone = _id(conn, "SAME"), _id(conn, "GONE")
    before = (_state(conn, "SAME"), _state(conn, "GONE"))
    counts = registry.apply_symbol_list_changes(
        [],
        [_delist(gone, in_eodhd_delisted=True)],  # already delisted
        [{"instrument_id": same}],  # already active
        [
            {
                "instrument_id": same,
                "name": "SAME Corp",
                "eodhd_type": "Common Stock",
                "eodhd_exchange": "NYSE",
            }
        ],  # same values
    )
    assert (counts.delisted, counts.relisted, counts.refreshed) == (0, 0, 0)
    assert (_state(conn, "SAME"), _state(conn, "GONE")) == before


def test_refresh_changes_only_name_type_and_exchange_in_place(
    registry: InstrumentRegistry, conn: psycopg.Connection[Any]
) -> None:
    registry.apply_symbol_list_changes(
        [_row("XNY", canonical_id="XNY.NYSE")], [], [], []
    )
    before = _state(conn, "XNY")
    counts = registry.apply_symbol_list_changes(
        [],
        [],
        [],
        [
            {
                "instrument_id": _id(conn, "XNY"),
                "name": "New Name",
                "eodhd_type": "ETF",
                "eodhd_exchange": "NASDAQ",
            }
        ],
    )
    after = _state(conn, "XNY")
    assert counts.refreshed == 1
    assert after[2:5] == ("New Name", "ETF", "NASDAQ")
    assert after[5:7] == before[5:7] == ("XNY.NYSE", "NYSE")  # canonical_id, venue kept
    assert after[7] > before[7]
    assert conn.execute(
        "SELECT count(*) FROM instruments WHERE symbol = 'XNY'"
    ).fetchone() == (1,)


def test_the_writer_is_one_transaction(
    registry: InstrumentRegistry, conn: psycopg.Connection[Any]
) -> None:
    registry.apply_symbol_list_changes([_row("TX")], [], [], [])
    with pytest.raises(psycopg.errors.UniqueViolation):
        registry.apply_symbol_list_changes([_row("TXNEW"), _row("TX")], [], [], [])
    assert conn.execute(
        "SELECT count(*) FROM instruments WHERE symbol = 'TXNEW'"
    ).fetchone() == (0,)


def test_empty_lists_issue_no_statement(registry: InstrumentRegistry) -> None:
    counts = registry.apply_symbol_list_changes([], [], [], [])
    assert (counts.inserted, counts.delisted, counts.relisted, counts.refreshed) == (
        0,
        0,
        0,
        0,
    )
