"""``read_latest_quotes`` against a fake connection (slice 191 Task 2).

The fake records every statement and its parameters and answers each by which
statement it is, so the tests can pin the bounds and when the splits statement
runs without a database.
"""

from __future__ import annotations

import logging
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any

import pytest

from manta_trading.constants import (
    DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS,
    EXPECTED_SESSION_SEARCH_DAYS,
    QUOTE_LOOKBACK_DAYS,
    US_EQUITY_CALENDAR_ID,
    AssetClass,
)
from manta_trading.data.adjustment.k_factor import Split
from manta_trading.market import latest_quotes
from manta_trading.market.latest_quotes import RawBar, read_latest_quotes

NOW = datetime(2026, 11, 18, 15, 0, tzinfo=UTC)
D1, D2, D3 = date(2026, 11, 17), date(2026, 11, 16), date(2026, 11, 13)


class _Cursor:
    def __init__(self, rows: list[tuple[Any, ...]]) -> None:
        self._rows = rows

    def fetchall(self) -> list[tuple[Any, ...]]:
        return self._rows

    def fetchone(self) -> tuple[Any, ...] | None:
        return self._rows[0] if self._rows else None


class _FakeConn:
    def __init__(
        self,
        bars: list[tuple[Any, ...]],
        splits: list[tuple[Any, ...]] | None = None,
        expected: date | None = D1,
    ) -> None:
        self.answers = {
            latest_quotes._BARS_SQL: bars,
            latest_quotes._SPLITS_SQL: splits or [],
            latest_quotes._EXPECTED_SESSION_SQL: [(expected,)],
        }
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def execute(self, sql: str, params: dict[str, Any]) -> _Cursor:
        self.calls.append((sql, params))
        return _Cursor(self.answers[sql])

    def params(self, sql: str) -> list[dict[str, Any]]:
        return [p for s, p in self.calls if s == sql]


def _read(conn: _FakeConn, symbols: list[str]) -> latest_quotes.LatestQuotesRead:
    return read_latest_quotes(conn, symbols, NOW)  # type: ignore[arg-type]


def _is_aware_utc(value: datetime) -> bool:
    return value.utcoffset() == timedelta(0)


def test_bounds_are_aware_utc_at_their_offsets() -> None:
    conn = _FakeConn([("AAA", True, D1, Decimal("10"), 5)])
    _read(conn, ["AAA"])
    (bars,) = conn.params(latest_quotes._BARS_SQL)
    (expected,) = conn.params(latest_quotes._EXPECTED_SESSION_SQL)
    assert bars["since"] == NOW - timedelta(days=QUOTE_LOOKBACK_DAYS)
    assert bars["asset_class"] == AssetClass.EQUITY
    assert bars["symbols"] == ["AAA"]
    assert expected["cutoff"] == NOW - timedelta(
        hours=DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS
    )
    assert expected["floor"] == NOW - timedelta(days=EXPECTED_SESSION_SEARCH_DAYS)
    assert expected["calendar"] == US_EQUITY_CALENDAR_ID
    for bound in (bars["since"], expected["cutoff"], expected["floor"]):
        assert _is_aware_utc(bound)


def test_no_two_bar_symbol_issues_no_splits_statement() -> None:
    conn = _FakeConn(
        [
            ("AAA", True, D1, Decimal("10"), 5),
            ("BBB", True, None, None, None),
            ("NOPE", False, None, None, None),
        ]
    )
    read = _read(conn, ["AAA", "BBB", "NOPE"])
    assert conn.params(latest_quotes._SPLITS_SQL) == []
    assert read.splits == ()
    assert [(s.symbol, s.known, len(s.bars)) for s in read.symbols] == [
        ("AAA", True, 1),
        ("BBB", True, 0),
        ("NOPE", False, 0),
    ]


def test_splits_window_spans_every_two_bar_symbol() -> None:
    split = ("BBB", D2, Decimal("3"), Decimal("1"))
    conn = _FakeConn(
        [
            ("AAA", True, D1, Decimal("10"), 5),
            ("AAA", True, D2, Decimal("9"), 4),
            ("BBB", True, D2, Decimal("30"), 7),
            ("BBB", True, D3, Decimal("90"), 6),
            ("CCC", True, D1, Decimal("1"), 1),
        ],
        splits=[split],
    )
    read = _read(conn, ["AAA", "BBB", "CCC"])
    (params,) = conn.params(latest_quotes._SPLITS_SQL)
    assert params == {
        "two_bar_symbols": ["AAA", "BBB"],
        "earliest_previous": D3,
        "latest": D1,
    }
    assert read.splits == (Split(*split),)
    assert read.symbols[0].bars == (
        RawBar(D1, Decimal("10"), 5),
        RawBar(D2, Decimal("9"), 4),
    )


def test_expected_session_may_be_null(caplog: pytest.LogCaptureFixture) -> None:
    conn = _FakeConn([("AAA", True, None, None, None)], expected=None)
    with caplog.at_level(logging.WARNING, logger=latest_quotes.__name__):
        assert _read(conn, ["AAA"]).expected_session_date is None
    assert [r.levelno for r in caplog.records] == [logging.WARNING]
    assert US_EQUITY_CALENDAR_ID in caplog.records[0].getMessage()


def test_repeated_symbols_are_read_once() -> None:
    conn = _FakeConn([("AAA", True, D1, Decimal("10"), 5)])
    _read(conn, ["AAA", "AAA"])
    (bars,) = conn.params(latest_quotes._BARS_SQL)
    assert bars["symbols"] == ["AAA"]
