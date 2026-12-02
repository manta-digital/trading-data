"""Quote models and the pure row rules (slice 191 Task 3). No database."""

from __future__ import annotations

import logging
from datetime import date
from decimal import Decimal
from typing import Any
from unittest.mock import patch

import pytest

from manta_trading.api_server import quote_rows
from manta_trading.api_server.models.quotes import Quote, QuotesResponse
from manta_trading.api_server.quote_rows import build_quotes
from manta_trading.constants import QuoteBasis, QuoteStatus
from manta_trading.data.adjustment.k_factor import Split, compute_k_factor
from manta_trading.market.latest_quotes import LatestQuotesRead, RawBar, SymbolRead

D0 = date(2026, 11, 13)
D1 = date(2026, 11, 16)  # previous session
D2 = date(2026, 11, 17)  # latest session
D3 = date(2026, 11, 18)  # after the latest session

_NULLABLE = (
    "basis",
    "session_date",
    "previous_session_date",
    "close",
    "previous_close",
    "change",
    "change_pct",
    "volume",
)


def _two(symbol: str, latest: str, previous: str) -> SymbolRead:
    return SymbolRead(
        symbol,
        True,
        (RawBar(D2, Decimal(latest), 500), RawBar(D1, Decimal(previous), 400)),
    )


def _read(*entries: SymbolRead, splits: tuple[Split, ...] = ()) -> LatestQuotesRead:
    return LatestQuotesRead(symbols=entries, splits=splits, expected_session_date=D2)


def _split(symbol: str, ex_date: date, to: str, frm: str = "1") -> Split:
    return Split(symbol, ex_date, Decimal(to), Decimal(frm))


def _only(read: LatestQuotesRead, realtime: bool = False) -> Quote:
    (row,) = build_quotes(read, realtime)
    return row


# -- models -------------------------------------------------------------------


def test_null_row_serializes_every_nullable_field_as_null() -> None:
    row = _only(_read(SymbolRead("NOPE", False, ())))
    body = QuotesResponse(expected_session_date=None, count=1, quotes=[row])
    dumped = body.model_dump(mode="json")
    assert dumped["expected_session_date"] is None
    assert {k: dumped["quotes"][0][k] for k in _NULLABLE} == dict.fromkeys(_NULLABLE)


def test_quantized_decimal_goes_out_as_a_plain_number() -> None:
    row = _only(_read(_two("AAA", "228.4100", "226.9000")))
    dumped = row.model_dump(mode="json")
    assert dumped["close"] == 228.41
    assert row.model_dump_json().count("228.41,") == 1


# -- status precedence (D3) ---------------------------------------------------


@pytest.mark.parametrize(
    ("entry", "realtime", "status"),
    [
        (SymbolRead("NOPE", False, ()), True, QuoteStatus.UNKNOWN_SYMBOL),
        (SymbolRead("NOPE", False, ()), False, QuoteStatus.UNKNOWN_SYMBOL),
        (SymbolRead("OLD", True, ()), True, QuoteStatus.NO_RECENT_CLOSE),
        (SymbolRead("OLD", True, ()), False, QuoteStatus.NO_RECENT_CLOSE),
        (_two("AAA", "10", "9"), True, QuoteStatus.REALTIME_UNAVAILABLE),
        (_two("AAA", "10", "9"), False, QuoteStatus.OK),
    ],
)
def test_status_precedence(
    entry: SymbolRead, realtime: bool, status: QuoteStatus
) -> None:
    row = _only(_read(entry), realtime)
    assert row.status == status
    filled = status in (QuoteStatus.OK, QuoteStatus.REALTIME_UNAVAILABLE)
    assert row.basis == (QuoteBasis.DAILY_CLOSE if filled else None)
    assert (row.close is not None) == filled


def test_realtime_returns_the_same_prices() -> None:
    read = _read(_two("AAA", "10.5", "10"))
    ok, unavailable = _only(read, False), _only(read, True)
    assert ok.model_dump(exclude={"status"}) == unavailable.model_dump(
        exclude={"status"}
    )


def test_rows_keep_request_order() -> None:
    rows = build_quotes(
        _read(
            _two("BBB", "2", "1"), SymbolRead("NOPE", False, ()), _two("AAA", "2", "1")
        ),
        False,
    )
    assert [r.symbol for r in rows] == ["BBB", "NOPE", "AAA"]


# -- split window (D2) --------------------------------------------------------


@pytest.mark.parametrize(
    ("ex_date", "previous_close"),
    [
        (D2, 50.0),  # ex-dated on the latest session: applied
        (D1, 100.0),  # on the previous session: not in the window
        (D0, 100.0),  # before it
        (D3, 100.0),  # after the latest session
    ],
)
def test_split_window(ex_date: date, previous_close: float) -> None:
    row = _only(_read(_two("AAA", "51", "100"), splits=(_split("AAA", ex_date, "2"),)))
    assert row.previous_close == previous_close


def test_two_splits_in_one_window_multiply() -> None:
    entry = SymbolRead(
        "AAA", True, (RawBar(D2, Decimal("10"), 1), RawBar(D0, Decimal("120"), 1))
    )
    splits = (_split("AAA", D1, "2"), _split("AAA", D2, "3"))
    assert _only(_read(entry, splits=splits)).previous_close == 20.0


def test_another_symbols_split_is_not_applied() -> None:
    row = _only(_read(_two("AAA", "51", "100"), splits=(_split("BBB", D2, "2"),)))
    assert row.previous_close == 100.0


def test_k_factor_sees_only_in_window_splits() -> None:
    inside = _split("AAA", D2, "2")
    splits = (
        inside,
        _split("AAA", D3, "4"),
        _split("AAA", D1, "5"),
        _split("BBB", D2, "7"),
    )
    seen: list[Any] = []

    def spy(*args: Any, **kwargs: Any) -> Decimal:
        seen.append(list(kwargs["splits"]))
        return compute_k_factor(*args, **kwargs)

    with patch.object(quote_rows, "compute_k_factor", spy):
        _only(_read(_two("AAA", "51", "100"), splits=splits))
    assert seen == [[inside]]


def test_three_for_one_rounding() -> None:
    row = _only(
        _read(_two("AAA", "101.23", "301.00"), splits=(_split("AAA", D2, "3"),))
    )
    # 301.00 / 3 = 100.3333...; 101.23 - 100.3333 = 0.8967;
    # 0.8967 / 100.3333 * 100 = 0.89372... -> 0.8937 (each step half-even, 4 dp)
    assert Decimal(str(row.previous_close)) == Decimal("100.3333")
    assert Decimal(str(row.change)) == Decimal("0.8967")
    assert Decimal(str(row.change_pct)) == Decimal("0.8937")


# -- bad data stays on its row (D2) -------------------------------------------


def _assert_unpriced(row: Quote) -> None:
    assert row.status == QuoteStatus.OK
    assert row.close is not None and row.session_date == D2 and row.volume == 500
    assert (
        row.previous_close,
        row.previous_session_date,
        row.change,
        row.change_pct,
    ) == (
        None,
        None,
        None,
        None,
    )


@pytest.mark.parametrize("previous", ["0", "-1.5"])
def test_non_positive_previous_close(
    previous: str, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING, logger=quote_rows.__name__):
        _assert_unpriced(_only(_read(_two("BAD", "10", previous))))
    assert [r.levelno for r in caplog.records] == [logging.WARNING]
    assert "BAD" in caplog.records[0].getMessage()


def test_non_positive_split_ratio(caplog: pytest.LogCaptureFixture) -> None:
    splits = (_split("BAD", D2, "0"),)
    with caplog.at_level(logging.WARNING, logger=quote_rows.__name__):
        _assert_unpriced(_only(_read(_two("BAD", "10", "20"), splits=splits)))
    assert [r.levelno for r in caplog.records] == [logging.WARNING]
    assert "BAD" in caplog.records[0].getMessage()


def test_previous_close_that_rounds_to_zero(caplog: pytest.LogCaptureFixture) -> None:
    """0.0001 after a 2-for-1 split is 0.00005, which quantizes to 0.0000: the
    row is unpriced, not a division by zero that fails the whole request."""
    splits = (_split("BAD", D2, "2"),)
    with caplog.at_level(logging.WARNING, logger=quote_rows.__name__):
        _assert_unpriced(_only(_read(_two("BAD", "10", "0.0001"), splits=splits)))
    assert [r.levelno for r in caplog.records] == [logging.WARNING]
    assert "BAD" in caplog.records[0].getMessage()


def test_one_bar_symbol(caplog: pytest.LogCaptureFixture) -> None:
    entry = SymbolRead("NEW", True, (RawBar(D2, Decimal("10"), 500),))
    with caplog.at_level(logging.WARNING, logger=quote_rows.__name__):
        _assert_unpriced(_only(_read(entry)))
    assert caplog.records == []


def test_one_bad_row_leaves_the_rest_priced() -> None:
    rows = build_quotes(_read(_two("BAD", "10", "0"), _two("AAA", "11", "10")), False)
    assert rows[0].previous_close is None
    assert rows[1].change == 1.0
