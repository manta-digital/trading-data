"""Tests for reused-ticker detection (slice 176 D2): the pure rule and find_moves
with EODHD mocked at the HTTP boundary."""

from __future__ import annotations

import time
from contextlib import contextmanager
from datetime import date
from decimal import Decimal
from typing import Any

import pytest
from eodhd_support import FakeEodhd

from manta_trading.data.acquisition.daemon.runner import QUOTA_BUCKET_VAR
from manta_trading.data.acquisition.quota import CallType, QuotaBucket, QuotaWaitAborted
from manta_trading.data.universe.move_history import MoveKind
from manta_trading.data.universe.reused_tickers import (
    DEADLINE_ERROR_TYPE,
    PendingTicker,
    RefusalReason,
    Verdict,
    classify_ticker,
    find_moves,
    is_previous_holder,
    match_date,
)
from manta_trading.data.universe.symbol_list_diff import diff_symbol_list

D = date.fromisoformat
LAST = D("2006-06-08")


# --- the pure rule -------------------------------------------------------------------


@pytest.mark.parametrize(
    ("ours", "theirs", "same"),
    [
        ("12.34", "12.3401", True),
        ("12.34", "12.40", True),
        ("12.34", "12.41", False),
        ("0.4936", "0.49", True),
        ("0.0849", "0.08", True),
        ("0.0849", "0.07", False),
    ],
)
def test_closes_of_two_sources_need_not_be_equal(
    ours: str, theirs: str, same: bool
) -> None:
    """Ours are Polygon's since slice 195; EODHD rounds below $1 to the cent."""
    day = match_date({LAST: Decimal(ours)}, {LAST: Decimal(theirs)})
    assert day == (LAST if same else None)


def test_one_close_near_another_is_no_proof() -> None:
    days = [D(f"2006-06-0{n}") for n in (2, 5, 6, 7)]
    stored = {one: Decimal(10 + n) for n, one in enumerate(days)}
    twin = {one: Decimal(30) for one in days}
    assert match_date(stored | {LAST: Decimal(5)}, twin | {LAST: Decimal(5)}) is None


def test_twin_with_an_empty_history_is_not_the_holder() -> None:
    assert not is_previous_holder({LAST: Decimal("1")}, {}, None)


def test_nothing_stored_on_or_before_the_last_bar_is_not_the_holder() -> None:
    stored = {D("2020-01-02"): Decimal("5")}
    assert not is_previous_holder(stored, {LAST: Decimal("5")}, None)


def test_p_is_the_latest_stored_bar_on_or_before_the_twins_last_bar() -> None:
    stored = {
        D("2006-06-07"): Decimal("1"),
        LAST: Decimal("2"),
        D("2007-01-02"): Decimal("3"),
    }
    assert (
        match_date(stored, {D("2006-06-07"): Decimal("1"), LAST: Decimal("2")}) == LAST
    )
    # L is 2006-06-09 here, so p is still 2006-06-08; the twin has no bar on it.
    assert (
        match_date(
            stored, {D("2006-06-07"): Decimal("1"), D("2006-06-09"): Decimal("4")}
        )
        is None
    )


@pytest.mark.parametrize(
    ("served", "expected"),
    [
        (None, True),
        (Decimal("99"), True),
        (Decimal("12.34"), False),
        (Decimal("12.3400"), False),
    ],
)
def test_ticker_serving_the_stored_bar_means_no_move(
    served: Decimal | None, expected: bool
) -> None:
    stored = {LAST: Decimal("12.34")}
    assert is_previous_holder(stored, {LAST: Decimal("12.34")}, served) is expected


def test_only_the_newest_of_three_twins_matches() -> None:
    # NINE: three twins; two are other companies and fail step 3 before step 4.
    stored = {LAST: Decimal("3")}
    twins = {
        "NINE_old1": {LAST: Decimal("1")},
        "NINE_old2": {D("2001-01-02"): Decimal("3")},
        "NINE_old3": {LAST: Decimal("3")},
    }
    holders = [c for c, h in twins.items() if is_previous_holder(stored, h, None)]
    assert holders == ["NINE_old3"]


def test_classification() -> None:
    stored = {D("2005-01-03"): Decimal("1"), LAST: Decimal("2")}
    later = {**stored, D("2026-01-05"): Decimal("9")}
    assert classify_ticker({}, stored, row_delisted=False).verdict is Verdict.NO_MOVE
    assert (
        classify_ticker({"X_old": LAST}, stored, row_delisted=False).verdict
        is Verdict.RENAME
    )
    split = classify_ticker({"X_old": LAST}, later, row_delisted=False)
    assert (split.verdict, split.cutoff_day, split.twin_code) == (
        Verdict.SPLIT,
        LAST,
        "X_old",
    )
    two = classify_ticker({"X_old1": LAST, "X_old2": LAST}, stored, row_delisted=False)
    assert (two.verdict, two.reason, two.candidates) == (
        Verdict.REFUSED,
        RefusalReason.MULTIPLE_CANDIDATES,
        ("X_old1", "X_old2"),
    )
    delisted = classify_ticker({"X_old": LAST}, later, row_delisted=True)
    assert (delisted.verdict, delisted.reason) == (
        Verdict.REFUSED,
        RefusalReason.DELISTED_WITH_LATER_BARS,
    )
    assert delisted.last_bar == LAST


# --- find_moves ----------------------------------------------------------------------


class FakeConn:
    """Serves stored daily closes by symbol and records the symbols it was asked."""

    def __init__(self, stored: dict[str, dict[date, Decimal]]) -> None:
        self.stored = stored
        self.asked: list[str] = []
        self._rows: list[tuple[date, Decimal]] = []

    @contextmanager
    def transaction(self) -> Any:
        yield

    @contextmanager
    def cursor(self) -> Any:
        yield self

    def execute(self, _sql: str, params: tuple[str]) -> None:
        self.asked.append(params[0])
        self._rows = list(self.stored.get(params[0], {}).items())

    def fetchall(self) -> list[tuple[date, Decimal]]:
        return self._rows


@pytest.fixture()
def eodhd() -> FakeEodhd:
    return FakeEodhd()


@pytest.fixture(autouse=True)
def _bucket() -> Any:
    token = QUOTA_BUCKET_VAR.set(QuotaBucket())
    yield
    QUOTA_BUCKET_VAR.reset(token)


@pytest.fixture()
def twins(symbol_lists: list[dict]) -> dict[str, list[dict]]:
    return diff_symbol_list(symbol_lists, []).new_twins


def _row(*, delisted: bool = False) -> dict[str, Any]:
    return {"delisted_at_eodhd": delisted}


def _run(
    conn: FakeConn,
    eodhd: FakeEodhd,
    twins: dict[str, list[dict]],
    existing: dict[str, dict[str, Any]],
    deadline: float | None = None,
) -> Any:
    only = {t: rows for t, rows in twins.items() if t in {*existing, *conn.stored}}
    return find_moves(conn, eodhd.client(), "KEY", only, existing, deadline=deadline)  # type: ignore[arg-type]


def _ant(eodhd: FakeEodhd) -> dict[str, dict[date, Decimal]]:
    """ANT stored through 2006-06-08; ANT_old (Anteon) served at EODHD through then."""
    stored = {D("2006-06-07"): Decimal("11"), LAST: Decimal("12.34")}
    eodhd.history["ANT_old.US"] = dict(stored)
    return {"ANT": stored}


@pytest.mark.parametrize("status", [200, 404])
def test_rename_when_the_ticker_no_longer_serves_the_bar(
    eodhd: FakeEodhd, twins: dict[str, list[dict]], status: int
) -> None:
    conn = FakeConn(_ant(eodhd))
    if status == 404:
        eodhd.status["ANT.US"] = 404
    result = _run(conn, eodhd, twins, {"ANT": _row()})
    [move] = result.moves
    assert (move.old_symbol, move.new_symbol, move.kind, move.cutoff_day) == (
        "ANT",
        "ANT_old",
        MoveKind.RENAME,
        None,
    )
    assert move.twin_row["Name"] == "Anteon International Corp"
    assert eodhd.calls == [("ANT_old.US", None), ("ANT.US", "2006-06-08")]
    assert not (result.refused or result.pending)


def test_split_when_the_active_row_holds_later_bars(
    eodhd: FakeEodhd, twins: dict[str, list[dict]]
) -> None:
    stored = _ant(eodhd)
    stored["ANT"][D("2026-12-01")] = Decimal("500")
    result = _run(FakeConn(stored), eodhd, twins, {"ANT": _row()})
    [move] = result.moves
    assert (move.kind, move.cutoff_day) == (MoveKind.SPLIT, LAST)


def test_ticker_still_serving_the_stored_bar_is_not_moved(
    eodhd: FakeEodhd, twins: dict[str, list[dict]]
) -> None:
    stored = _ant(eodhd)
    eodhd.history["ANT.US"] = dict(stored["ANT"])  # the ticker still serves it
    result = _run(FakeConn(stored), eodhd, twins, {"ANT": _row()})
    assert not (result.moves or result.refused or result.pending)
    assert result.twins_not_holder == 1


def test_failed_status_on_the_twin_makes_the_ticker_pending(
    eodhd: FakeEodhd, twins: dict[str, list[dict]]
) -> None:
    conn = FakeConn(_ant(eodhd))
    eodhd.status["ANT_old.US"] = 500
    result = _run(conn, eodhd, twins, {"ANT": _row()})
    assert result.pending == [PendingTicker("ANT", "HTTP 500")]
    assert not result.moves


def test_network_error_on_a_comparison_call_makes_the_ticker_pending(
    eodhd: FakeEodhd, twins: dict[str, list[dict]]
) -> None:
    conn = FakeConn(_ant(eodhd))
    eodhd.network_error.add("ANT.US")
    result = _run(conn, eodhd, twins, {"ANT": _row()})
    assert result.pending == [PendingTicker("ANT", "ConnectError")]


def test_a_bar_with_no_usable_close_is_pending_not_a_missing_bar(
    eodhd: FakeEodhd, twins: dict[str, list[dict]]
) -> None:
    conn = FakeConn(_ant(eodhd))
    eodhd.history["ANT.US"] = {LAST: Decimal("12.34")}
    eodhd.unusable.add("ANT.US")  # a bar comes back, unreadable: not "no bar"
    result = _run(conn, eodhd, twins, {"ANT": _row()})
    assert result.pending == [PendingTicker("ANT", "ValueError")]
    assert not result.moves


def test_http_402_ends_the_checks_for_every_undecided_ticker(
    eodhd: FakeEodhd, twins: dict[str, list[dict]]
) -> None:
    stored = _ant(eodhd)
    stored["NINE"] = {LAST: Decimal("3")}
    eodhd.status["ANT_old.US"] = 402
    result = _run(FakeConn(stored), eodhd, twins, {k: _row() for k in stored})
    assert result.pending == [
        PendingTicker("ANT", "EodhdAllowanceSpentError"),
        PendingTicker("NINE", "EodhdAllowanceSpentError"),
    ]
    assert eodhd.calls == [("ANT_old.US", None)]  # NINE's twins were not called


def test_twin_with_empty_history_is_counted_not_pending(
    eodhd: FakeEodhd, twins: dict[str, list[dict]]
) -> None:
    conn = FakeConn({"ANT": {LAST: Decimal("12.34")}})
    result = _run(conn, eodhd, twins, {"ANT": _row()})  # EODHD has nothing for ANT_old
    assert not (result.moves or result.refused or result.pending)
    assert result.twins_not_holder == 1
    assert eodhd.calls == [("ANT_old.US", None)]  # no /eod/ANT call for it


class _StubBucket:
    """Allows ``allowed`` calls, then the quota wait is aborted."""

    def __init__(self, allowed: int) -> None:
        self.allowed = allowed

    def consume(self, _call_type: CallType) -> None:
        if self.allowed == 0:
            raise QuotaWaitAborted
        self.allowed -= 1


def test_quota_error_leaves_every_undecided_ticker_pending(
    eodhd: FakeEodhd, twins: dict[str, list[dict]]
) -> None:
    stored = _ant(eodhd)
    nine = {LAST: Decimal("3")}
    eodhd.history["NINE_old3.US"] = dict(nine)
    stored["NINE"] = nine
    stored["CTX"] = {LAST: Decimal("4")}
    token = QUOTA_BUCKET_VAR.set(_StubBucket(2))  # type: ignore[arg-type]
    try:
        result = _run(FakeConn(stored), eodhd, twins, {k: _row() for k in stored})
    finally:
        QUOTA_BUCKET_VAR.reset(token)
    assert [m.old_symbol for m in result.moves] == [
        "ANT"
    ]  # decided before the quota ended
    assert result.pending == [
        PendingTicker("CTX", "QuotaWaitAborted"),
        PendingTicker("NINE", "QuotaWaitAborted"),
    ]


def test_deadline_passed_leaves_the_remaining_tickers_pending(
    eodhd: FakeEodhd, twins: dict[str, list[dict]]
) -> None:
    stored = _ant(eodhd)
    stored["NINE"] = {LAST: Decimal("3")}
    result = _run(
        FakeConn(stored),
        eodhd,
        twins,
        {k: _row() for k in stored},
        deadline=time.monotonic() - 1,
    )
    assert result.pending == [
        PendingTicker("ANT", DEADLINE_ERROR_TYPE),
        PendingTicker("NINE", DEADLINE_ERROR_TYPE),
    ]
    assert eodhd.calls == []


def test_an_unchecked_ticker_is_never_pending(
    eodhd: FakeEodhd, twins: dict[str, list[dict]]
) -> None:
    """Only ANT is held; CTX and NINE have twins but no row or bars, so they are
    never checked and must not be reported pending when the budget runs out."""
    stored = _ant(eodhd)
    assert {"CTX", "NINE"} <= set(twins)
    result = find_moves(
        FakeConn(stored),  # type: ignore[arg-type]
        eodhd.client(),
        "KEY",
        twins,
        {"ANT": _row()},
        deadline=time.monotonic() - 1,
    )
    assert result.pending == [PendingTicker("ANT", DEADLINE_ERROR_TYPE)]
    assert result.twins_not_holder == sum(
        len(rows) for ticker, rows in twins.items() if ticker != "ANT"
    )


def test_ticker_with_a_row_and_no_stored_bars_makes_no_call(
    eodhd: FakeEodhd, twins: dict[str, list[dict]]
) -> None:
    eodhd.history["ANT_old.US"] = {LAST: Decimal("12.34")}
    result = _run(FakeConn({}), eodhd, twins, {"ANT": _row()})
    assert eodhd.calls == []
    assert not (result.moves or result.refused or result.pending)
    assert result.twins_not_holder == 1


def test_ticker_with_stored_bars_and_no_row_makes_no_call(
    eodhd: FakeEodhd, twins: dict[str, list[dict]]
) -> None:
    result = _run(FakeConn(_ant(eodhd)), eodhd, twins, {})
    assert eodhd.calls == []
    assert not result.moves
    assert result.twins_not_holder == 1


def test_three_twins_only_the_newest_matches(
    eodhd: FakeEodhd, twins: dict[str, list[dict]]
) -> None:
    eodhd.history["NINE_old1.US"] = {LAST: Decimal("1")}
    eodhd.history["NINE_old2.US"] = {D("2001-01-02"): Decimal("3")}
    eodhd.history["NINE_old3.US"] = {LAST: Decimal("3")}
    result = _run(
        FakeConn({"NINE": {LAST: Decimal("3")}}), eodhd, twins, {"NINE": _row()}
    )
    [move] = result.moves
    assert move.new_symbol == "NINE_old3"
    assert result.twins_not_holder == 2


def test_two_matching_twins_refuse_the_ticker(
    eodhd: FakeEodhd, twins: dict[str, list[dict]]
) -> None:
    eodhd.history["CTX_old1.US"] = {LAST: Decimal("4")}
    eodhd.history["CTX_old2.US"] = {LAST: Decimal("4")}
    result = _run(
        FakeConn({"CTX": {LAST: Decimal("4")}}), eodhd, twins, {"CTX": _row()}
    )
    [refused] = result.refused
    assert (refused.ticker, refused.reason, refused.candidates) == (
        "CTX",
        RefusalReason.MULTIPLE_CANDIDATES,
        ("CTX_old1", "CTX_old2"),
    )
    assert not result.moves


def test_delisted_here_with_later_bars_is_refused(
    eodhd: FakeEodhd, twins: dict[str, list[dict]]
) -> None:
    eodhd.history["DCM_old.US"] = {LAST: Decimal("7")}
    stored = {"DCM": {LAST: Decimal("7"), D("2021-03-01"): Decimal("8")}}
    result = _run(FakeConn(stored), eodhd, twins, {"DCM": _row(delisted=True)})
    [refused] = result.refused
    assert (refused.ticker, refused.reason, refused.last_bar) == (
        "DCM",
        RefusalReason.DELISTED_WITH_LATER_BARS,
        LAST,
    )
