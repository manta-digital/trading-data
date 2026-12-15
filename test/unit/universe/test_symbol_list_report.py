"""The report's layout and the run's pure rules (slice 176)."""

from __future__ import annotations

from datetime import UTC, date, datetime

import httpx
import pytest

from manta_trading.data.acquisition.pass_runs import PassRunOutcome
from manta_trading.data.universe.eodhd_symbol_list_client import (
    EodhdAccessError,
    EodhdSchemaError,
)
from manta_trading.data.universe.move_history import MoveKind, TickerMove
from manta_trading.data.universe.reused_tickers import (
    PendingTicker,
    RefusalReason,
    RefusedTicker,
)
from manta_trading.data.universe.rollup_pending import PendingBucket
from manta_trading.data.universe.symbol_list_diff import (
    diff_symbol_list,
    project_moves,
)
from manta_trading.data.universe.symbol_list_outcome import (
    delist_guard_refusal,
    outcome_for,
    outcome_for_error,
)
from manta_trading.data.universe.symbol_list_report import (
    MoveLine,
    SymbolListReport,
    render_report,
)


def _report(*, dry_run: bool) -> SymbolListReport:
    return SymbolListReport(
        dry_run=dry_run,
        eodhd_active=12856,
        eodhd_delisted=19518,
        moves=[
            MoveLine(
                "ANT",
                "ANT_old",
                MoveKind.RENAME,
                date(2002, 3, 12),
                date(2006, 6, 8),
                1070,
                0,
            ),
            MoveLine(
                "ZZZ",
                "ZZZ_old",
                MoveKind.SPLIT,
                date(2001, 1, 2),
                date(2005, 5, 6),
                9,
                4,
            ),
        ],
        waiting_buckets=[
            PendingBucket(
                "daily_quarterly_ohlcv",
                datetime(2026, 1, 1, tzinfo=UTC),
                datetime(2026, 4, 1, tzinfo=UTC),
                "NINE",
                "NINE_old3",
                datetime(2026, 12, 15, tzinfo=UTC),
            )
        ],
        refused=[
            RefusedTicker(
                "CTX", RefusalReason.MULTIPLE_CANDIDATES, ("CTX_old1", "CTX_old2")
            ),
            RefusedTicker(
                "DCM",
                RefusalReason.DELISTED_WITH_LATER_BARS,
                ("DCM_old",),
                date(2021, 1, 4),
            ),
        ],
        pending=[PendingTicker("EMIS", "HTTP 500")],
        twins_not_holder=36,
        added_active=927,
        added_delisted=135,
        marked_delisted=1171,
        marked_active=6,
        refreshed=12,
    )


def test_apply_layout() -> None:
    assert render_report(_report(dry_run=False)).splitlines() == [
        "Symbol list update",
        "  EODHD: 12,856 active, 19,518 delisted",
        "  Reused tickers separated:     2   (1 renamed, 1 split at the old company's last bar)",  # noqa: E501
        "    ANT  -> ANT_old  2002-03-12..2006-06-08   1,070 daily bars, 0 minute bars",
        "    ZZZ  -> ZZZ_old  2001-01-02..2005-05-06   9 daily bars, 4 minute bars",
        "  Rollup buckets awaiting refresh: 1",
        "    NINE_old3  daily_quarterly_ohlcv  2026-01-01..2026-04-01",
        "  Reused tickers refused:       2",
        "    CTX  2 candidates: CTX_old1, CTX_old2",
        "    DCM  delisted here, bars after DCM_old's last bar",
        "  Reused tickers pending:       1",
        "    EMIS  HTTP 500",
        "  New twins not the holder:    36",
        "  Added:                    1,062   (927 active, 135 delisted)",
        "  Marked delisted:          1,171",
        "  Marked active again:          6",
        "  Name/type/exchange changed:   12",
        "added=1062 delisted=1171 relisted=6 moved=2 refused=2 pending=1",
    ]


def test_dry_run_title_and_detail() -> None:
    report = _report(dry_run=True)
    assert render_report(report).splitlines()[0] == (
        "Symbol list update (dry run — nothing written)"
    )
    assert report.detail.splitlines() == [
        "added=1062 delisted=1171 relisted=6 moved=2 refused=2 pending=1",
        "CTX  2 candidates: CTX_old1, CTX_old2",
        "DCM  delisted here, bars after DCM_old's last bar",
        "EMIS  pending: HTTP 500",
    ]


def test_a_refused_run_leads_its_detail_with_the_reason() -> None:
    report = SymbolListReport(
        dry_run=False, outcome=PassRunOutcome.FAILED, message="refused: 4 of 12"
    )
    assert report.detail.splitlines()[0] == "refused: 4 of 12"
    assert "FAILED: refused: 4 of 12" in render_report(report)


@pytest.mark.parametrize(
    ("marks", "active", "refused"),
    [
        (0, 0, False),
        (5, 0, False),
        (20, 100, False),
        (21, 100, True),
        (1171, 13092, False),
    ],
)
def test_guard(marks: int, active: int, refused: bool) -> None:
    reason = delist_guard_refusal(marks, active)
    assert (reason is not None) is refused
    if reason:
        assert f"{marks:,} of {active:,}" in reason


def test_outcomes() -> None:
    assert outcome_for([]) is PassRunOutcome.COMPLETE
    assert outcome_for([PendingTicker("X", "HTTP 500")]) is PassRunOutcome.INCOMPLETE
    for provider in (
        EodhdAccessError("403"),
        EodhdSchemaError("shape"),
        httpx.ConnectError("down"),
    ):
        assert outcome_for_error(provider) is PassRunOutcome.PROVIDER_UNAVAILABLE
    assert outcome_for_error(RuntimeError("boom")) is PassRunOutcome.FAILED


def _stored(symbol: str, instrument_id: int, *, delisted: bool = False) -> dict:
    return {
        "instrument_id": instrument_id,
        "symbol": symbol,
        "name": f"{symbol} Corp",
        "eodhd_type": "Common Stock",
        "eodhd_exchange": "NYSE",
        "delisted_at_eodhd": delisted,
    }


def test_projecting_moves_makes_the_dry_run_diff_equal_the_apply_diff(
    symbol_lists: list[dict],
) -> None:
    twin_row = next(r for r in symbol_lists if r["Code"] == "ANT_old")
    rename = TickerMove("ANT", "ANT_old", None, MoveKind.RENAME, twin_row)
    projected = project_moves([_stored("ANT", 1)], [rename])
    assert [
        (r["symbol"], r["delisted_at_eodhd"], r["instrument_id"]) for r in projected
    ] == [("ANT_old", True, 1)]

    twin = next(r for r in symbol_lists if r["Code"] == "CMM_old")
    split = TickerMove("CMM", "CMM_old", date(2001, 1, 2), MoveKind.SPLIT, twin)
    projected = project_moves([_stored("CMM", 2)], [split])
    assert {r["symbol"] for r in projected} == {"CMM", "CMM_old"}
    diff = diff_symbol_list(symbol_lists, projected)
    # The projected twin already carries EODHD's values: no write for it.
    assert "CMM_old" not in {r["symbol"] for r in diff.inserts + diff.refreshed}
