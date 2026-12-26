"""``scripts/growth_tsv.py``: the growth sample file and the 24-hour check."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import ModuleType

import pytest

_REPO_ROOT = Path(__file__).parents[2]
_SCRIPT = _REPO_ROOT / "scripts" / "growth_tsv.py"
_FIXTURES = Path(__file__).parent / "fixtures" / "growth"
_WAL_HISTORY = _FIXTURES / "wal_main_2026-11-15_to_2026-11-29.tsv"
#: The file the sampler wrote on its first read-only run against production
#: ``17/main`` (2026-11-30), copied byte for byte.
_LIVE_ROW = _FIXTURES / "live_row_main.tsv"

#: The onset of the recorded 2026-11-21 WAL jump: the first of two consecutive
#: 30-minute rows growing more than 3x the median 30-minute growth of
#: 2026-11-15 to 11-19 (a single such row also occurs days before the jump).
_WAL_ONSET = datetime(2026, 11, 21, 13, 30, tzinfo=UTC)
_DETECTION_BOUND = timedelta(hours=24, minutes=30)

_GIB = 1024**3
_START = datetime(2026, 1, 1, tzinfo=UTC)
_INTERVAL = timedelta(minutes=30)
_ROWS_PER_DAY = 48
#: A baseline whose 30-minute growth is a whole number of bytes (2**28), so
#: that multiples of it compare exactly.
_BASE = 12.0


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("growth_tsv", _SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


growth = _load()
#: The checker's starting values (design, "Added: daily growth alarm").
_LIMITS = growth.Limits(ratio=3, floor_gib=5, min_history_days=3)


def _history(*phases: tuple[float, float], metric: str = "wal") -> list:
    """Rows every 30 minutes; each phase is (days, GiB grown per day)."""
    column = growth.METRICS.index(metric)

    def row(ts: datetime, value: int):
        values: list[int | None] = [None] * len(growth.METRICS)
        values[column] = value
        return growth.Sample(ts, tuple(values))

    ts, value = _START, 10_000 * _GIB
    samples = [row(ts, value)]
    for days, per_day in phases:
        step = round(per_day * _GIB / _ROWS_PER_DAY)
        for _ in range(round(days * _ROWS_PER_DAY)):
            ts, value = ts + _INTERVAL, value + step
            samples.append(row(ts, value))
    return samples


def _states(samples: list, metric: str = "wal") -> list[tuple[datetime, str]]:
    """The check evaluated at each row in turn: (row time, metric's line)."""
    states = []
    for end in range(1, len(samples) + 1):
        lines = growth.verdicts(samples[:end], _LIMITS)
        (line,) = [x for x in lines if metric in x or "insufficient" in x]
        states.append((samples[end - 1].ts, line))
    return states


def _failing(samples: list, metric: str = "wal") -> list[datetime]:
    prefix = f"FAIL growth_{metric}:"
    return [ts for ts, line in _states(samples, metric) if line.startswith(prefix)]


def _after(days: float) -> datetime:
    return _START + timedelta(days=days)


class TestRecordedWalHistory:
    def test_the_jump_flags_within_a_day_and_nothing_before_it(self) -> None:
        content = growth.read_file(_WAL_HISTORY)
        assert content.malformed == []
        failing = _failing(content.samples)
        assert failing, "the recorded jump never flagged"
        assert _WAL_ONSET <= failing[0] <= _WAL_ONSET + _DETECTION_BOUND

    def test_unsampled_metrics_are_reported_as_such(self) -> None:
        lines = growth.check(_WAL_HISTORY, _LIMITS)
        for metric in ("db_size", "root_fs", "data_fs"):
            assert f"INFO growth: {metric} not sampled" in lines


class TestLiveSamplerRow:
    def test_a_row_the_sampler_wrote_parses_with_every_metric(self) -> None:
        content = growth.read_file(_LIVE_ROW)
        assert content.malformed == []
        (sample,) = content.samples
        assert all(isinstance(v, int) and v > 0 for v in sample.values)
        assert growth.check(_LIVE_ROW, _LIMITS) == [
            "WARN growth: insufficient history (0.0 days)"
        ]


class TestSynthetic:
    def test_flat_history_never_flags(self) -> None:
        assert _failing(_history((12, 0))) == []

    @pytest.mark.parametrize("per_day", [0, _BASE])
    def test_a_three_day_gap_does_not_flag(self, per_day: float) -> None:
        samples = [
            s for s in _history((14, per_day)) if not _after(6) < s.ts < _after(9)
        ]
        assert _failing(samples) == []

    def test_root_filesystem_growth_flags_on_the_first_day(self) -> None:
        # 41 GB a day, the Chrome syslog growth, after three steady days.
        samples = _history((3, 1), (1, 41e9 / _GIB), metric="root_fs")
        failing = _failing(samples, "root_fs")
        assert failing and _after(3) < failing[0] <= _after(4)

    def test_clears_on_the_first_row_back_under_the_threshold(self) -> None:
        states = _states(_history((6, _BASE), (1, 6 * _BASE), (2, _BASE)))
        failing = [i for i, (_, line) in enumerate(states) if line.startswith("FAIL")]
        assert failing == list(range(failing[0], failing[-1] + 1))
        threshold = _LIMITS.ratio * _BASE
        assert _grown(states[failing[-1]][1]) > threshold
        cleared = states[failing[-1] + 1][1]
        assert cleared.startswith("PASS growth: wal")
        assert _grown(cleared) <= threshold

    def test_under_the_minimum_history_warns_and_never_passes(self) -> None:
        lines = [line for _, line in _states(_history((2.9, _BASE)))]
        assert all(x.startswith("WARN growth: insufficient history") for x in lines)
        assert lines[-1] == "WARN growth: insufficient history (2.9 days)"

    def test_missing_file_is_no_history(self, tmp_path: Path) -> None:
        assert growth.check(tmp_path / "absent.tsv", _LIMITS) == [
            "WARN growth: insufficient history (0.0 days)"
        ]

    def test_sustained_step_flags_then_clears_as_it_becomes_usual(self) -> None:
        samples = _history((8, _BASE), (7, 4 * _BASE))
        step = _after(8)
        failing = _failing(samples)
        assert failing[0] == step + timedelta(hours=16, minutes=30)
        assert failing[0] <= step + timedelta(hours=24)
        # Four of the seven prior windows have to be at the new rate: it clears
        # 99 hours after the step and stays clear.
        assert failing[-1] == step + timedelta(hours=98, minutes=30)
        assert len(failing) == (failing[-1] - failing[0]) / _INTERVAL + 1

    def test_exactly_the_ratio_is_not_over_it(self) -> None:
        samples = _history((8, _BASE), (7, _LIMITS.ratio * _BASE))
        assert _failing(samples) == []

    @pytest.mark.parametrize("usual", [-10, 0])
    @pytest.mark.parametrize(("now", "flags"), [(6, True), (4, False)])
    def test_median_at_or_below_zero_leaves_the_floor(
        self, usual: float, now: float, flags: bool
    ) -> None:
        failing = _failing(_history((7, usual), (1, now)))
        assert bool(failing) is flags


def _grown(line: str) -> float:
    return float(line.split("24h ")[1].split(" GiB")[0])


class TestMetricLines:
    def test_a_metric_sampled_too_recently_has_no_baseline(self) -> None:
        samples = _history((5, _BASE))
        recent = [
            growth.Sample(s.ts, (s.values[0], 1, None, None))
            if s.ts > _after(4.5)
            else s
            for s in samples
        ]
        lines = growth.verdicts(recent, _LIMITS)
        assert "WARN growth: db_size no baseline window" in lines
        assert not any(x.startswith("PASS growth: db_size") for x in lines)

    @pytest.mark.parametrize(
        "row",
        [
            "2026-01-01T00:00:00Z\t1\t2\t-",
            "yesterday\t1\t2\t-\t-",
            "2026-01-01T00:00:00\t1\t2\t-\t-",
            "2026-01-01T00:00:00Z\t1.5\t2\t-\t-",
        ],
        ids=["short", "bad-time", "no-zone", "not-an-integer"],
    )
    def test_malformed_row_is_skipped_with_a_warning(
        self, tmp_path: Path, row: str
    ) -> None:
        path = tmp_path / "growth.tsv"
        path.write_text(f"# note\n\n{row}\n")
        assert growth.check(path, _LIMITS) == [
            f"WARN growth: skipped malformed row {row}",
            "WARN growth: insufficient history (0.0 days)",
        ]


def _cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(_SCRIPT), *args], capture_output=True, text=True, timeout=60
    )


def _append(path: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    return _cli(
        "append", "--file", str(path),
        "--db-bytes", "200", *extra,
    )  # fmt: skip


def _row(age: timedelta) -> str:
    stamp = (datetime.now(UTC) - age).strftime("%Y-%m-%dT%H:%M:%SZ")
    return f"{stamp}\t1\t2\t-\t-"


class TestAppend:
    def test_creates_a_readable_file(self, tmp_path: Path) -> None:
        path = tmp_path / "growth.tsv"
        assert _append(path).returncode == 0
        (sample,) = growth.read_file(path).samples
        assert sample.values == (None, 200, None, None)
        assert path.read_text().endswith("\t-\t200\t-\t-\n")
        assert path.stat().st_mode & 0o777 == 0o644
        assert [p.name for p in tmp_path.iterdir()] == ["growth.tsv"]

    def test_filesystem_columns(self, tmp_path: Path) -> None:
        path = tmp_path / "growth.tsv"
        result = _append(
            path, "--wal-dir-bytes", "100",
            "--root-used-bytes", "3", "--data-used-bytes", "4",
        )  # fmt: skip
        assert result.returncode == 0, result.stderr
        assert growth.read_file(path).samples[0].values == (100, 200, 3, 4)

    def test_drops_expired_and_malformed_rows_keeps_comments(
        self, tmp_path: Path
    ) -> None:
        path = tmp_path / "growth.tsv"
        expired = _row(timedelta(days=9, hours=1))
        kept = _row(timedelta(days=8, hours=23))
        path.write_text(f"# recorded by hand\n{expired}\ngarbage\n{kept}\n")
        result = _append(path)
        assert result.returncode == 0, result.stderr
        assert "WARN growth: dropped malformed row garbage" in result.stdout
        lines = path.read_text().splitlines()
        assert lines[:2] == ["# recorded by hand", kept]
        assert len(lines) == 3
        check = growth.check(path, _LIMITS)
        assert "PASS growth: wal" not in "".join(check)
        assert not any("malformed" in x for x in check)

    @pytest.mark.parametrize("option", ["--wal-dir-bytes", "--root-used-bytes"])
    def test_one_filesystem_column_alone_is_refused(
        self, tmp_path: Path, option: str
    ) -> None:
        result = _append(tmp_path / "growth.tsv", option, "3")
        assert result.returncode == 2
        assert not (tmp_path / "growth.tsv").exists()


class TestCheckCommand:
    _ARGS = {"--ratio": "3", "--floor-gib": "5", "--min-history-days": "3"}

    def test_prints_verdicts_and_exits_zero_on_a_failing_history(self) -> None:
        args = [a for pair in self._ARGS.items() for a in pair]
        result = _cli("check", "--file", str(_WAL_HISTORY), *args)
        assert result.returncode == 0, result.stderr
        assert "PASS growth: wal" in result.stdout

    @pytest.mark.parametrize("missing", ["--file", *_ARGS])
    def test_every_argument_is_required(self, missing: str) -> None:
        values = {"--file": str(_WAL_HISTORY), **self._ARGS}
        args = [a for k, v in values.items() if k != missing for a in (k, v)]
        result = _cli("check", *args)
        assert result.returncode == 2
        assert missing in result.stderr

    def test_is_executable_with_a_python_shebang(self) -> None:
        assert _SCRIPT.stat().st_mode & 0o111
        assert _SCRIPT.read_text().startswith("#!/usr/bin/env python3\n")
