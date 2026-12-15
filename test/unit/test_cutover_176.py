"""The slice 176 cutover script's control flow and checks (Task 15.2).

``scripts/`` is not a package: the modules load by path, as
``test_cutover_175.py`` does. Every host, subprocess, HTTP and database seam is
patched; what is pinned is the order of the steps and where each failure stops
the run. The report text the checks parse is the real ``render_report`` layout.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"


def _load(name: str) -> Any:
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def cutover() -> Any:
    return _load("cutover_176_symbol_list")


@pytest.fixture(scope="module")
def checks() -> Any:
    return _load("cutover_176_checks")


def update_output(
    *,
    separated: int = 135,
    ant: bool = True,
    pending: int = 0,
    added: int = 40,
    delisted: int = 7,
    failure: str | None = None,
) -> str:
    """The layout of ``render_report`` (symbol_list_report.py)."""
    lines = ["Symbol list update", "  EODHD: 50,000 active, 40,000 delisted"]
    if failure:
        lines.insert(1, f"  FAILED: {failure}")
    lines.append(
        f"  Reused tickers separated:   {separated:>5,}   (130 renamed, 5 split)"
    )
    if ant:
        lines.append(
            "    ANT  -> ANT_old  2002-03-12..2006-06-08   "
            "1,070 daily bars, 0 minute bars"
        )
    lines.append(f"  Reused tickers pending:   {pending:>5,}")
    lines.append(
        f"added={added} delisted={delisted} relisted=0 moved={separated} "
        f"refused=0 pending={pending}"
    )
    return "\n".join(lines)


def _day(year: int, month: int, day: int) -> str:
    return f"{year}-{month:02d}-{day:02d}T00:00:00Z"


TWIN_DAILY = [
    {"timestamp": _day(2002, 3, 12), "volume": 100},
    {"timestamp": _day(2002, 3, 13), "volume": 200},
    {"timestamp": _day(2002, 3, 18), "volume": 300},
    {"timestamp": _day(2002, 4, 2), "volume": 400},
    {"timestamp": _day(2002, 7, 9), "volume": 500},
    {"timestamp": _day(2006, 6, 8), "volume": 600},
]


class Harness:
    """Records every seam call, in order, as a readable event."""

    def __init__(self, cutover: Any, checks: Any) -> None:
        self.cutover = cutover
        self.checks = checks
        self.events: list[str] = []
        self.codes: dict[str, int] = {}
        self.symbols_run_exists = False
        self.pending_rows: list[str] = []
        self.dry_output = update_output()
        self.apply_outputs = [
            update_output(),
            update_output(separated=0, ant=False, added=0, delisted=0),
        ]
        self.ant_name = "Anthropic, PBC Class A Common Stock"
        self.twin_volume_shift = 0
        # As EODHD serves ANT: the IPO pricing day as a flat zero-volume bar,
        # then the first traded day.
        self.ant_bars = [("2026-11-18", 0), ("2026-11-19", 857_312_300)]
        self.health = {
            "healthy": True,
            "checks": [{"name": "symbol list", "ok": True, "detail": "ran 1 h ago"}],
        }

    # -- seams
    def update(self, *, dry_run: bool) -> tuple[int, str]:
        if dry_run:
            self.events.append("update dry")
            return self.codes.get("update dry", 0), self.dry_output
        self.events.append("update apply")
        return self.codes.get("update apply", 0), self.apply_outputs.pop(0)

    def mt(self, *args: str, as_owner: bool = False) -> tuple[int, str]:
        name = " ".join(args)
        self.events.append(f"caggs {name}")
        return self.codes.get(f"caggs {name}", 0), ""

    def http(self, path: str) -> Any:
        self.events.append(f"api {path.split('?')[0]}")
        symbol = path.split("/")[4].split("?")[0]
        if "/symbols/" in path:
            if symbol == "ANT":
                return {"name": self.ant_name, "active": True}
            return {"name": "Anteon International Corp", "active": False}
        # The live route answers 422 unless start and end are both given.
        assert "&start=" in path and "&end=" in path, path
        granularity = path.split("granularity=")[1].split("&")[0]
        if symbol == "ANT":
            return {
                "bars": [
                    {"timestamp": _day(*map(int, day.split("-"))), "volume": volume}
                    for day, volume in self.ant_bars
                ]
            }
        if granularity == "1d":
            return {"bars": TWIN_DAILY}
        grouped = self.checks.group_daily(TWIN_DAILY, granularity)
        bars = [{"timestamp": "x", "volume": volume} for _, volume in grouped]
        if bars and self.twin_volume_shift:
            bars[0]["volume"] += self.twin_volume_shift
        return {"bars": bars}

    def run(self, tmp_path: Path) -> int:
        cut = self.cutover
        env = tmp_path / "env"
        env.write_text("x")

        def hold(held: list[str]) -> list[str]:
            self.events.append("hold timers")
            held.append("mt-daily-pass.timer")
            return held

        def release(held: list[str]) -> None:
            self.events.append(f"release {held}")

        with (
            patch.object(cut, "hold_timers", hold),
            patch.object(cut, "release_timers", release),
            patch.object(cut, "preflight", return_value="abc123def456"),
            patch.object(cut, "verify_same_database", return_value="prod"),
            patch.object(cut, "out", return_value="x"),
            patch.object(cut, "_installed_commit", return_value="abc123def456"),
            patch.object(cut, "migrate", lambda *a: self.events.append("migrate")),
            patch.object(cut, "_update", self.update),
            patch.object(cut, "_apply_wrote_changes", lambda: self.symbols_run_exists),
            patch.object(cut, "_pending_rows", lambda: self.pending_rows),
            patch.object(cut, "_mt", self.mt),
            patch.object(cut, "_http_json", self.http),
            patch.object(cut, "_fire_daily", lambda: self.events.append("daily")),
            patch.object(cut, "_health_output", lambda: json.dumps(self.health)),
            patch.object(cut, "CHECKOUT_ENV", env),
            patch.object(cut, "NOTES_DIR", tmp_path),
            patch.object(cut, "start_log", MagicMock()),
        ):
            return int(cut.main(["cutover_176", "v0.31.0"]))

    def report(self, tmp_path: Path) -> str:
        return next(tmp_path.glob("*-176-cutover.md")).read_text()


@pytest.fixture
def harness(cutover: Any, checks: Any) -> Harness:
    return Harness(cutover, checks)


def _stops_at(harness: Harness, tmp_path: Path, last: str) -> None:
    assert harness.run(tmp_path) == 1
    assert harness.events[-1].startswith("release"), "timers released in finally"
    assert harness.events[-2] == last
    assert "FAIL" in harness.report(tmp_path)


def test_a_clean_run_passes_every_step_in_order(
    harness: Harness, tmp_path: Path
) -> None:
    assert harness.run(tmp_path) == 0
    names = [e for e in harness.events if not e.startswith("api")]
    assert names == [
        "hold timers",
        "migrate",
        "update dry",
        "update apply",
        "caggs refresh --pending",
        "caggs verify",
        "caggs rebuild-coverage --family daily --verify",
        "caggs rebuild-coverage --family minute --verify",
        "update apply",
        "daily",
        "release ['mt-daily-pass.timer']",
    ]
    assert "PASS" in harness.report(tmp_path)


@pytest.mark.parametrize(
    ("change", "last"),
    [
        (lambda h: setattr(h, "dry_output", update_output(pending=2)), "update dry"),
        (
            lambda h: setattr(
                h, "dry_output", update_output(failure="would mark 30% delisted")
            ),
            "update dry",
        ),
        (lambda h: setattr(h, "dry_output", update_output(ant=False)), "update dry"),
        (lambda h: setattr(h, "dry_output", update_output(separated=40)), "update dry"),
        (lambda h: h.codes.update({"update dry": 2}), "update dry"),
    ],
    ids=["pending", "guard", "no-ANT", "count", "lock-held"],
)
def test_the_dry_run_checks_stop_the_run(
    harness: Harness, tmp_path: Path, change: Any, last: str
) -> None:
    change(harness)
    _stops_at(harness, tmp_path, last)


def test_a_re_run_after_a_partial_apply_passes_step_two_and_skips_the_comparison(
    harness: Harness, tmp_path: Path
) -> None:
    harness.symbols_run_exists = True
    harness.dry_output = update_output(ant=False, separated=60)
    harness.apply_outputs[0] = update_output(ant=False, separated=60, added=1)
    assert harness.run(tmp_path) == 0


def test_a_re_run_still_rejects_a_pending_ticker(
    harness: Harness, tmp_path: Path
) -> None:
    harness.symbols_run_exists = True
    harness.dry_output = update_output(ant=False, pending=1)
    _stops_at(harness, tmp_path, "update dry")


def test_an_apply_whose_counts_differ_from_the_dry_run_stops(
    harness: Harness, tmp_path: Path
) -> None:
    harness.apply_outputs[0] = update_output(added=41)
    _stops_at(harness, tmp_path, "update apply")


def test_a_pending_rollup_bucket_stops_after_the_refresh(
    harness: Harness, tmp_path: Path
) -> None:
    harness.pending_rows = ["XYZ daily_weekly_ohlcv"]
    _stops_at(harness, tmp_path, "caggs refresh --pending")


def test_verify_failure_runs_repair_then_verifies_again(
    harness: Harness, tmp_path: Path
) -> None:
    calls = iter([2, 0])
    base = harness.mt

    def mt(*args: str, as_owner: bool = False) -> tuple[int, str]:
        _, output = base(*args)
        return (next(calls) if args[0] == "verify" else 0), output

    harness.mt = mt  # type: ignore[method-assign]
    assert harness.run(tmp_path) == 0
    assert harness.events.count("caggs verify") == 2


def test_verify_still_failing_after_repair_stops(
    harness: Harness, tmp_path: Path
) -> None:
    harness.codes["caggs verify"] = 2
    _stops_at(harness, tmp_path, "caggs verify")
    assert "caggs repair" in harness.events


def test_a_pending_coverage_family_is_repaired_then_verified(
    harness: Harness, tmp_path: Path
) -> None:
    verdicts = iter([1, 0])
    base = harness.mt

    def mt(*args: str, as_owner: bool = False) -> tuple[int, str]:
        code, out = base(*args)
        if args[:3] == ("rebuild-coverage", "--family", "daily"):
            return next(verdicts), out
        return code, out

    harness.mt = mt  # type: ignore[method-assign]
    assert harness.run(tmp_path) == 0
    assert "caggs repair-coverage --family daily" in harness.events


def test_coverage_still_pending_after_its_repair_stops(
    harness: Harness, tmp_path: Path
) -> None:
    harness.codes["caggs rebuild-coverage --family minute --verify"] = 1
    _stops_at(harness, tmp_path, "caggs rebuild-coverage --family minute --verify")
    assert "caggs repair-coverage --family minute" in harness.events


def test_ant_not_anthropic_stops_the_api_step(harness: Harness, tmp_path: Path) -> None:
    harness.ant_name = "Anteon International Corp"
    assert harness.run(tmp_path) == 1
    assert [e for e in harness.events if e.startswith("api")] == [
        "api /api/v1/symbols/ANT"
    ]


def test_a_rollup_whose_volume_differs_from_the_grouped_daily_bars_stops(
    harness: Harness, tmp_path: Path
) -> None:
    harness.twin_volume_shift = 5
    assert harness.run(tmp_path) == 1
    assert "daily" not in harness.events
    assert "1w" in harness.report(tmp_path) or "differ" in harness.report(tmp_path)


def test_a_second_update_that_still_changes_things_stops(
    harness: Harness, tmp_path: Path
) -> None:
    harness.apply_outputs[1] = update_output(added=1, ant=False, separated=0)
    _stops_at(harness, tmp_path, "update apply")


@pytest.mark.parametrize(
    "ant_bars",
    [
        [("2006-06-08", 100), ("2026-11-18", 0), ("2026-11-19", 1)],  # Anteon left
        [("2026-11-18", 0), ("2026-11-20", 1)],  # first trade off the day
        [("2026-11-19", 0), ("2026-11-20", 1)],
        [],
    ],
)
def test_ant_daily_bars_off_the_expected_start_stop(
    harness: Harness, tmp_path: Path, ant_bars: list[tuple[str, int]]
) -> None:
    harness.ant_bars = ant_bars
    _stops_at(harness, tmp_path, "api /api/v1/bars/ANT")


@pytest.mark.parametrize(
    "health",
    [
        {
            "healthy": False,
            "checks": [{"name": "symbol list", "ok": False, "detail": "stale"}],
        },
        {"healthy": True, "checks": []},
    ],
    ids=["not-ok", "missing"],
)
def test_the_symbol_list_health_line_must_be_ok(
    harness: Harness, tmp_path: Path, health: dict[str, Any]
) -> None:
    harness.health = health
    assert harness.run(tmp_path) == 1
    assert "health" in harness.report(tmp_path)


def test_the_timers_are_released_when_a_step_raises(
    harness: Harness, tmp_path: Path
) -> None:
    harness.update = lambda *, dry_run: (_ for _ in ()).throw(  # type: ignore[method-assign]
        RuntimeError("boom")
    )
    with pytest.raises(RuntimeError, match="boom"):
        harness.run(tmp_path)
    assert harness.events[-1].startswith("release")
    assert "FAIL" in harness.report(tmp_path)


@pytest.mark.parametrize(
    ("outcomes", "expected"),
    [
        ([], False),
        (["PROVIDER_UNAVAILABLE"], False),
        (["COMPLETE"], True),
        (["INCOMPLETE"], True),
        # Moves commit one transaction each, so an apply that fails after them
        # has written: a re-run must not expect ANT -> ANT_old again.
        (["FAILED"], True),
    ],
)
def test_which_earlier_apply_runs_may_have_written(
    checks: Any, outcomes: list[str], expected: bool
) -> None:
    assert checks.apply_may_have_written(outcomes) is expected


def test_parse_update_report_reads_the_real_report_layout(checks: Any) -> None:
    from datetime import date

    from manta_trading.data.acquisition.pass_runs import PassRunOutcome
    from manta_trading.data.universe.move_history import MoveKind
    from manta_trading.data.universe.symbol_list_report import (
        MoveLine,
        SymbolListReport,
        render_report,
    )

    report = SymbolListReport(
        dry_run=False,
        outcome=PassRunOutcome.COMPLETE,
        eodhd_active=10,
        eodhd_delisted=5,
        moves=[
            MoveLine(
                "ANT",
                "ANT_old",
                MoveKind.RENAME,
                date(2002, 3, 12),
                date(2006, 6, 8),
                1070,
                0,
            )
        ],
        added_active=3,
    )
    parsed = checks.parse_update_report(render_report(report), 0, dry_run=False)
    assert parsed.moves == frozenset({("ANT", "ANT_old")})
    assert parsed.separated == 1
    assert parsed.counts_line == report.counts_line
    assert parsed.failure is None


def test_parse_update_report_names_a_refusal_from_the_real_layout(
    checks: Any,
) -> None:
    from manta_trading.data.acquisition.pass_runs import PassRunOutcome
    from manta_trading.data.universe.symbol_list_report import (
        SymbolListReport,
        render_report,
    )

    report = SymbolListReport(
        dry_run=True, outcome=PassRunOutcome.FAILED, message="guard refused"
    )
    parsed = checks.parse_update_report(render_report(report), 1, dry_run=True)
    assert parsed.failure == "guard refused"


def test_parse_update_report_without_a_counts_line_fails(checks: Any) -> None:
    with pytest.raises(checks.CheckFailed, match="no counts line"):
        checks.parse_update_report("Traceback ...", 1, dry_run=False)
