"""Unit tests for the coverage parity health rows (slice 175, D5)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock, patch

import psycopg
import pytest

from manta_trading.cli.commands import health_coverage
from manta_trading.cli.commands.health_coverage import (
    COVERAGE_PARITY_CHECKS,
    REPAIR_IN_PROGRESS,
    check_coverage_parity,
    judge_coverage,
)
from manta_trading.market.maintenance.cagg_parity import WindowParity
from manta_trading.market.maintenance.cagg_repair import PROC_REFRESH, CaggJob
from manta_trading.market.maintenance.coverage_jobs import CoverageJobState
from manta_trading.market.maintenance.coverage_parity import (
    NO_HISTORY,
    SOURCE_EMPTY,
    CoverageParity,
    CoverageWindow,
)
from manta_trading.market.maintenance.coverage_rebuild import CoverageFamily

_START = datetime(2024, 1, 1, tzinfo=UTC)
_END = _START + timedelta(days=364)
_BOUNDARY = datetime(2025, 11, 24, tzinfo=UTC)


def _parity(
    family: CoverageFamily,
    windows: list[CoverageWindow] | None = None,
    empty_reason: str | None = None,
) -> CoverageParity:
    windows = windows or []
    return CoverageParity(
        family=family,
        view_name=f"{family.value}_coverage",
        source="the_source",
        boundary=_BOUNDARY,
        judged_start=None if empty_reason else _START,
        windows=windows,
        pending=[w for w in windows if w.status is WindowParity.PENDING],
        empty_reason=empty_reason,
    )


_SHORT = CoverageWindow(_START, _END, coverage_bars=90, source_bars=1_290)
_DONE = CoverageWindow(_START, _END, coverage_bars=100, source_bars=100)


def _job(family: CoverageFamily) -> CaggJob:
    return CaggJob(1021, PROC_REFRESH, f"{family.value}_coverage", scheduled=False)


def _state(family: CoverageFamily, *, paused: bool, lock: bool) -> CoverageJobState:
    return CoverageJobState(
        unscheduled=[_job(family)] if paused else [], lock_held=lock
    )


_FAMILIES = [CoverageFamily.MINUTE, CoverageFamily.DAILY]


@pytest.mark.parametrize("family", _FAMILIES)
class TestJudgeCoverage:
    def test_pending_window_fails_naming_it(self, family: CoverageFamily) -> None:
        check = judge_coverage(
            family, _parity(family, [_SHORT]), _state(family, paused=False, lock=False)
        )
        assert not check.ok
        assert check.name == COVERAGE_PARITY_CHECKS[family]
        for text in (family.value, "2024-01-01", "2024-12-30", "1,200"):
            assert text in check.detail

    def test_excess_coverage_reads_as_exceeds(self, family: CoverageFamily) -> None:
        over = CoverageWindow(_START, _END, coverage_bars=12, source_bars=10)
        check = judge_coverage(
            family, _parity(family, [over]), _state(family, paused=False, lock=False)
        )
        assert not check.ok
        assert "exceeds the_source by 2 bars" in check.detail
        assert "-2" not in check.detail

    def test_paused_job_without_lock_fails_naming_it(
        self, family: CoverageFamily
    ) -> None:
        check = judge_coverage(
            family, _parity(family, [_DONE]), _state(family, paused=True, lock=False)
        )
        assert not check.ok
        assert "job 1021" in check.detail
        assert PROC_REFRESH in check.detail
        assert f"{family.value}_coverage" in check.detail

    def test_paused_job_with_lock_passes(self, family: CoverageFamily) -> None:
        check = judge_coverage(
            family, _parity(family, [_DONE]), _state(family, paused=True, lock=True)
        )
        assert check.ok

    def test_pending_window_with_lock_passes_as_repair_in_progress(
        self, family: CoverageFamily
    ) -> None:
        check = judge_coverage(
            family, _parity(family, [_SHORT]), _state(family, paused=True, lock=True)
        )
        assert check.ok
        assert check.detail == REPAIR_IN_PROGRESS

    @pytest.mark.parametrize("reason", [SOURCE_EMPTY, NO_HISTORY])
    def test_empty_case_passes_with_its_reason(
        self, family: CoverageFamily, reason: str
    ) -> None:
        check = judge_coverage(
            family,
            _parity(family, empty_reason=reason),
            _state(family, paused=False, lock=False),
        )
        assert check.ok
        assert check.detail == reason

    def test_all_done_passes(self, family: CoverageFamily) -> None:
        check = judge_coverage(
            family, _parity(family, [_DONE]), _state(family, paused=False, lock=False)
        )
        assert check.ok

    @pytest.mark.parametrize(
        ("windows", "paused"), [([_SHORT], False), ([_DONE], True)]
    )
    def test_every_failure_names_the_repair_command(
        self, family: CoverageFamily, windows: list[CoverageWindow], paused: bool
    ) -> None:
        check = judge_coverage(
            family, _parity(family, windows), _state(family, paused=paused, lock=False)
        )
        assert not check.ok
        assert check.detail.endswith(
            "run from the trading-data checkout: "
            f"uv run mt data caggs repair-coverage --family {family.value}"
        )


def test_timeout_is_a_failing_row_not_an_exception() -> None:
    conn = MagicMock()
    with (
        patch.object(health_coverage, "_read_statement_timeout", return_value="0"),
        patch.object(
            health_coverage,
            "compute_coverage_parity",
            side_effect=psycopg.errors.QueryCanceled("canceling statement"),
        ),
    ):
        check = check_coverage_parity(conn, CoverageFamily.DAILY)
    assert not check.ok
    assert "timeout" in check.detail
    assert check.name == COVERAGE_PARITY_CHECKS[CoverageFamily.DAILY]
