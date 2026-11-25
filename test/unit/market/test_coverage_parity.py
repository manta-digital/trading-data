"""Unit tests for the slice 175 coverage parity module: the boundary rule, the
window verdict arithmetic, and the no-mutation guard. The database side is
covered by ``test/integration/test_coverage_parity.py``."""

from __future__ import annotations

import ast
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from manta_trading.constants import COVERAGE_BUCKET_INTERVAL, COVERAGE_BUCKET_ORIGIN
from manta_trading.market.maintenance import coverage_parity
from manta_trading.market.maintenance.cagg_parity import WindowParity
from manta_trading.market.maintenance.coverage_parity import (
    CoverageParity,
    CoverageWindow,
    coverage_boundary,
)
from manta_trading.market.maintenance.coverage_rebuild import CoverageFamily

_FAMILIES = [CoverageFamily.MINUTE, CoverageFamily.DAILY]


def _on_grid(moment: datetime) -> bool:
    return (moment - COVERAGE_BUCKET_ORIGIN) % COVERAGE_BUCKET_INTERVAL == timedelta(0)


class TestCoverageBoundary:
    @pytest.mark.parametrize("family", _FAMILIES)
    def test_design_example(self, family: CoverageFamily) -> None:
        now = datetime(2026, 11, 23, tzinfo=UTC)
        assert coverage_boundary(family, now) == datetime(2025, 11, 24, tzinfo=UTC)

    @pytest.mark.parametrize("family", _FAMILIES)
    def test_now_on_a_bucket_start_returns_that_bucket(
        self, family: CoverageFamily
    ) -> None:
        # 2025-11-24 + 365 d is a moment whose edge lands exactly on 2025-11-24.
        bucket = datetime(2025, 11, 24, tzinfo=UTC)
        now = bucket + coverage_parity._START_OFFSET[family]
        assert coverage_boundary(family, now) == bucket

    @pytest.mark.parametrize("family", _FAMILIES)
    @pytest.mark.parametrize(
        "now",
        [
            datetime(2026, 11, 23, 13, 7, tzinfo=UTC),
            datetime(2026, 3, 8, 9, 0, tzinfo=UTC),  # US DST transition day
            datetime(2027, 1, 1, tzinfo=UTC),
            datetime(2026, 7, 4, 23, 59, 59, tzinfo=UTC),
        ],
    )
    def test_result_is_on_the_grid_and_not_before_the_edge(
        self, family: CoverageFamily, now: datetime
    ) -> None:
        boundary = coverage_boundary(family, now)
        edge = now - coverage_parity._START_OFFSET[family]
        assert _on_grid(boundary)
        assert edge <= boundary < edge + COVERAGE_BUCKET_INTERVAL

    def test_non_utc_input_gives_the_same_boundary(self) -> None:
        from zoneinfo import ZoneInfo

        now_utc = datetime(2026, 11, 23, 3, 0, tzinfo=UTC)
        now_denver = now_utc.astimezone(ZoneInfo("America/Denver"))
        assert coverage_boundary(CoverageFamily.DAILY, now_denver) == (
            coverage_boundary(CoverageFamily.DAILY, now_utc)
        )


_T0 = datetime(2015, 3, 2, tzinfo=UTC)


def _window(coverage: int, source: int) -> CoverageWindow:
    return CoverageWindow(_T0, _T0 + COVERAGE_BUCKET_INTERVAL, coverage, source)


def _parity(windows: list[CoverageWindow]) -> CoverageParity:
    return CoverageParity(
        family=CoverageFamily.DAILY,
        view_name="daily_coverage",
        source="daily_ohlcv",
        boundary=_T0 + COVERAGE_BUCKET_INTERVAL,
        judged_start=_T0,
        windows=windows,
        pending=[w for w in windows if w.status is WindowParity.PENDING],
        empty_reason=None,
    )


class TestVerdicts:
    @pytest.mark.parametrize(
        ("coverage", "source", "shortfall", "status"),
        [
            (10, 10, 0, WindowParity.DONE),
            (7, 10, 3, WindowParity.PENDING),
            (12, 10, -2, WindowParity.PENDING),
        ],
    )
    def test_window(
        self, coverage: int, source: int, shortfall: int, status: WindowParity
    ) -> None:
        window = _window(coverage, source)
        assert window.shortfall == shortfall
        assert window.status is status
        assert _parity([window]).ok is (status is WindowParity.DONE)

    def test_no_windows_is_ok(self) -> None:
        assert _parity([]).ok


_MUTATING = re.compile(
    r"\b(CALL|INSERT|UPDATE|DELETE|alter_job|CREATE|DROP|ALTER|TRUNCATE)\b",
    re.IGNORECASE,
)


def _docstring_nodes(tree: ast.Module) -> set[int]:
    ids: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(
            node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
        ):
            body = node.body
            if (
                body
                and isinstance(body[0], ast.Expr)
                and isinstance(body[0].value, ast.Constant)
            ):
                ids.add(id(body[0].value))
    # Attribute docstrings: a bare string expression right after an assignment.
    for node in ast.walk(tree):
        for field in ("body", "orelse"):
            stmts = getattr(node, field, None)
            if not isinstance(stmts, list):
                continue
            for prev, cur in zip(stmts, stmts[1:], strict=False):
                if (
                    isinstance(prev, (ast.Assign, ast.AnnAssign))
                    and isinstance(cur, ast.Expr)
                    and isinstance(cur.value, ast.Constant)
                ):
                    ids.add(id(cur.value))
    return ids


def test_module_has_no_mutation_path() -> None:
    """Errs toward false positives: keep these words out of messages too. It
    misses SQL split across literals, which is acceptable for a guard."""
    source = Path(coverage_parity.__file__).read_text()
    tree = ast.parse(source)
    docstrings = _docstring_nodes(tree)
    offenders = [
        (node.lineno, node.value)
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and id(node) not in docstrings
        and _MUTATING.search(node.value)
    ]
    assert not offenders, f"mutating SQL keyword in coverage_parity.py: {offenders}"


def test_guard_catches_a_mutating_literal() -> None:
    """The guard itself must fire, or a pass proves nothing."""
    tree = ast.parse('"""doc"""\nX = 1\n"""attr doc with CALL"""\nQ = "CALL x()"\n')
    docstrings = _docstring_nodes(tree)
    flagged = [
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and id(node) not in docstrings
        and _MUTATING.search(node.value)
    ]
    assert flagged == ["CALL x()"]
