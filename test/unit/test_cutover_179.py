"""The minute restore's cutover script (slice 179), every host and database seam
patched. What the seams themselves do is tested in the files of their modules."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock

import pytest
from script_loader import load_script

from manta_trading.data.quality.minute_volume import SessionVerdict, VolumeStatus

cut: Any = load_script("cutover_179_minute_restore")
cut_172: Any = load_script("cutover_172_eligible_rollups")

MINUTE, DAILY, KALSHI = cut.MINUTE_TIMER, cut.DAILY_TIMER, cut.KALSHI_TIMER
ONE = Decimal(1)


MOVES = cut.SymbolMap(
    renames=(cut.SymbolMove("SATS", "SATS_old"),),
    splits=(cut.SymbolMove("NINE", "NINE_old3", datetime(2024, 5, 1, 4, tzinfo=UTC)),),
)


class Host:
    """The host and the databases as the script sees them. Records every call
    that changes something, in order, as a readable event."""

    def __init__(self, notes: Path) -> None:
        self.notes = notes
        self.events: list[str] = []
        self.enabled = {DAILY, KALSHI}
        self.active = {DAILY, KALSHI}
        self.backup_up = True
        self.backup_starts = True
        self.free_gb = 1100.0
        self.wrong_database = False
        self.installed = "older"
        self.paused_jobs: list[int] = []
        self.weeks_left = [(week, 100) for week in cut.restore.all_weeks()[:3]]
        self.unmarked_bars = False
        self.commands: list[tuple[str, ...]] = []
        """Every ``mt data caggs`` command."""
        self.exit_codes: dict[str, int] = {}
        """Command event to its exit code."""
        self.on_event: dict[str, Callable[[], None]] = {}
        """Event to what changes on the host while it happens."""
        self.failing: dict[str, Exception] = {}
        """Event to the error it raises."""
        self.health = [
            {"name": "minute data", "ok": False, "detail": "no rows"},
            {"name": "daily data", "ok": True, "detail": "fresh"},
        ]

    def event(self, name: str) -> None:
        self.events.append(name)
        if name in self.on_event:
            self.on_event[name]()
        if name in self.failing:
            raise self.failing[name]

    # -- seams
    def verify_target(self, _checkout: str, _production: str) -> str:
        if self.wrong_database:
            raise cut.build.BuildRefused("the maintenance URL targets another database")
        return "trading"

    def start_backup(self) -> None:
        self.event("start backup")
        self.backup_up = self.backup_starts

    def stop_timer(self, timer: str) -> None:
        self.event(f"stop {timer}")
        self.active.discard(timer)

    def start_timer(self, timer: str) -> None:
        self.event(f"start {timer}")
        self.active.add(timer)

    def resume_jobs(self) -> list[int]:
        resumed, self.paused_jobs = self.paused_jobs, []
        if resumed:
            self.event(f"resume {resumed}")
        return resumed

    def install(self, _ref: str, commit: str) -> str:
        self.event("install")
        self.installed = commit
        return "0.33.0"

    def read_map(self) -> Any:
        self.event("map")
        return MOVES

    def load(self, symbols: Any, weeks: list[Any]) -> list[Any]:
        assert symbols == MOVES
        self.event(f"load {len(weeks)} weeks")
        self.weeks_left = []
        return [cut.restore.WeekResult(week, 100, loaded=True) for week in weeks]

    def record_gaps(self) -> Any:
        self.event("record gaps")
        return cut.GapReport(10_983, 11_000, datetime(2026, 12, 24, 18, tzinfo=UTC))

    def jobs(self, _conn: Any, view: str) -> list[Any]:
        return [SimpleNamespace(job_id=len(view), view=view)]

    def set_scheduled(self, _conn: Any, jobs: list[Any], scheduled: bool) -> Any:
        for job in jobs:
            self.event(f"{'resume' if scheduled else 'pause'} {job.view}")
        return [job.job_id for job in jobs]

    def require_sweep_complete(self, _conn: Any) -> None:
        if self.unmarked_bars:
            raise cut.build.BuildRefused("3 minute chunk(s) still hold")

    def mt(self, *args: str, as_owner: bool = False) -> tuple[int, str]:
        self.commands.append(args)
        name = args[0]
        if name == "repair":
            name += f" {args[args.index('--granularity') + 1]}"
        elif name == "rebuild-coverage":
            assert as_owner, "it refreshes, which needs the owner's URL"
        self.event(name)
        return self.exit_codes.get(name, 0), ""

    def check(self) -> str:
        self.event("check bars")
        return "equal"

    def judge_volume(self, _today: date) -> list[Any]:
        self.event("judge volume")
        return [
            cut.report.JudgedSession(
                day, SessionVerdict(VolumeStatus.OUT_OF_BAND, 1_000, 600, 100, 0, ONE)
            )
            for day in (date(2026, 12, 3), date(2026, 12, 4))
        ]

    def health_output(self) -> str:
        return "log line\n" + json.dumps({"healthy": False, "checks": self.health})

    def seams(self) -> dict[str, Any]:
        """Name in the script to what stands in for it."""
        env = self.notes / "env"
        env.write_text("")
        return {
            "NOTES_DIR": self.notes,
            "CHECKOUT_ENV": env,
            "start_log": MagicMock(),
            "preflight": lambda _ref: "abc123def456",
            "verify_migrate_target": self.verify_target,
            "_production_env": lambda: "",
            "_maintenance_url": lambda: "postgresql://production/trading",
            "_backup_answers": lambda: self.backup_up,
            "_start_backup": self.start_backup,
            "_timer_enabled": lambda timer: timer in self.enabled,
            "unit_active": lambda unit: unit in self.active,
            "_stop_timer": self.stop_timer,
            "_start_timer": self.start_timer,
            "wait_for_unit_to_end": lambda unit: self.event(f"wait {unit}"),
            "_health_output": self.health_output,
            "_resume_paused_jobs": self.resume_jobs,
            "_installed_commit": lambda: self.installed,
            "install": self.install,
            "migrate": lambda _track, name: self.event(f"migrate {name}"),
            "restart_serve_if_active": lambda: self.event("restart serve"),
            "wait_for_serve": lambda: self.event("serve answers"),
            "_read_map": self.read_map,
            "_weeks_left": lambda: self.weeks_left,
            "_load": self.load,
            "_record_gaps": self.record_gaps,
            "_connect": MagicMock(),
            "_mt": self.mt,
            "_judge_volume": self.judge_volume,
            "_checks": lambda _step: [("bars", self.check)],
        }

    @contextmanager
    def patched(self) -> Iterator[None]:
        with pytest.MonkeyPatch.context() as patch:
            for name, stand_in in self.seams().items():
                patch.setattr(cut, name, stand_in)
            patch.setattr(cut_172, "_mt", self.mt)
            for name, stand_in in {
                "headroom_gb": lambda _url: self.free_gb,
                "jobs": self.jobs,
                "set_scheduled": self.set_scheduled,
                "require_sweep_complete": self.require_sweep_complete,
            }.items():
                patch.setattr(cut.build, name, stand_in)
            yield

    def run(self, *args: str) -> int:
        with self.patched():
            return int(cut.main(list(args) or ["v0.33.0"]))

    def note(self, ending: str) -> str:
        """The text of the one note whose name ends so."""
        (path,) = self.notes.glob(f"*-{ending}")
        return path.read_text()

    def baseline(self) -> list[str]:
        names: list[str] = json.loads((self.notes / cut.HEALTH_BASELINE).read_text())
        return names


@pytest.fixture
def host(tmp_path: Path) -> Host:
    return Host(tmp_path)


HOLD = [
    f"stop {DAILY}",
    f"stop {KALSHI}",
    "wait mt-minute-pass.service",
    "wait mt-daily-pass.service",
    "wait mt-kalshi-pass.service",
]
SERVE = ["restart serve", "serve answers", f"start {KALSHI}"]
RELEASE = [f"start {DAILY}", f"start {KALSHI}"]
BEFORE_MAP = [*HOLD, "install", f"migrate {cut.MIGRATION_ID}", *SERVE]
REBUILD = [
    "pause minute_4hour_ohlcv",
    "repair 4h",
    "resume minute_4hour_ohlcv",
    "pause minute_hourly_ohlcv",
    "repair 1h",
    "resume minute_hourly_ohlcv",
    "pause minute_15min_ohlcv",
    "repair 15m",
    "resume minute_15min_ohlcv",
    "pause minute_5min_ohlcv",
    "repair 5m",
    "resume minute_5min_ohlcv",
    "pause minute_coverage",
    "rebuild-coverage",
    "resume minute_coverage",
]
LOAD = ["map", "load 3 weeks", "record gaps", f"start {DAILY}"]


def test_the_release_steps_run_in_order(host: Host) -> None:
    assert host.run() == 0
    before_verify = [*BEFORE_MAP, *LOAD, *REBUILD]
    assert host.events[: len(before_verify)] == before_verify
    assert host.active == {DAILY, KALSHI}


def test_a_release_that_is_installed_is_not_installed_again(host: Host) -> None:
    host.installed = "abc123def456"
    assert host.run() == 0
    assert "install" not in host.events
    # An earlier run may have stopped between the install and the restart.
    assert "restart serve" in host.events


@pytest.mark.parametrize(
    "change",
    [
        lambda h: h.enabled.add(MINUTE),
        lambda h: h.active.add(MINUTE),
        lambda h: setattr(h, "free_gb", 299.9),
        lambda h: setattr(h, "wrong_database", True),
    ],
    ids=["minute-enabled", "minute-active", "space", "database"],
)
def test_an_unmet_condition_stops_before_anything_is_held(
    host: Host, change: Callable[[Host], None]
) -> None:
    change(host)
    assert host.run() == 1
    assert host.events == RELEASE
    assert not (host.notes / cut.HEALTH_BASELINE).exists()


def test_a_backup_that_is_down_is_started_once(host: Host) -> None:
    host.backup_up = False
    assert host.run() == 0
    assert host.events.count("start backup") == 1


def test_a_backup_that_does_not_start_stops_the_run(host: Host) -> None:
    host.backup_up = host.backup_starts = False
    assert host.run() == 1
    assert host.events == ["start backup", *RELEASE]


def test_the_health_baseline_is_written_once(host: Host) -> None:
    assert host.run() == 0
    assert host.baseline() == ["daily data"]
    host.health[1]["ok"] = False
    assert host.run() == 0
    assert host.baseline() == ["daily data"]
    assert not list(host.notes.glob("*.tmp"))


@pytest.mark.parametrize("event", [*BEFORE_MAP[:-1], *LOAD[:-1]])
def test_a_failure_releases_both_timers(host: Host, event: str) -> None:
    host.failing[event] = subprocess.CalledProcessError(1, event)
    assert host.run() == 1
    assert host.events[-3:] == [event, *RELEASE]
    assert host.active == {DAILY, KALSHI}


@pytest.mark.parametrize("error", [KeyError("unexpected"), KeyboardInterrupt()])
def test_an_unexpected_end_releases_both_timers(host: Host, error: Any) -> None:
    host.failing["install"] = error
    with pytest.raises(type(error)):
        host.run()
    assert host.events[-2:] == RELEASE


def test_a_timer_that_does_not_start_fails_the_run_and_not_the_other(
    host: Host,
) -> None:
    host.failing[f"start {DAILY}"] = subprocess.CalledProcessError(1, "systemctl")
    assert host.run() == 1
    assert host.events[-2:] == RELEASE
    assert KALSHI in host.active


def test_a_disabled_daily_timer_is_not_started(host: Host) -> None:
    host.enabled.discard(DAILY)
    host.active.discard(DAILY)
    assert host.run() == 0
    assert f"start {DAILY}" not in host.events


def test_a_rerun_after_a_kill_resumes_jobs_and_starts_timers(host: Host) -> None:
    host.active.clear()
    host.paused_jobs = [1148, 1151]
    assert host.run() == 0
    assert host.events[0] == "resume [1148, 1151]"
    assert host.active == {DAILY, KALSHI}


def test_the_load_is_skipped_when_no_week_is_left(host: Host) -> None:
    host.weeks_left = []
    assert host.run() == 0
    assert not [event for event in host.events if event.startswith("load")]
    assert "record gaps" in host.events


def test_a_minute_timer_enabled_during_the_load_stops_the_gap_step(
    host: Host,
) -> None:
    host.on_event["load 3 weeks"] = lambda: host.enabled.add(MINUTE)
    assert host.run() == 1
    assert "record gaps" not in host.events


def test_every_rebuild_is_of_the_current_views(host: Host) -> None:
    assert host.run() == 0
    repairs = [args for args in host.commands if args[0] == "repair"]
    assert len(repairs) == 4
    for args in repairs:
        assert args[args.index("--target") + 1] == "current"
        assert args[args.index("--assume-headroom-gb") + 1] == "1100.0"
    # The current view is the default of the coverage command.
    assert ("rebuild-coverage", "--family", "minute") in host.commands


def test_a_refused_map_stops_the_run_before_anything_is_loaded(host: Host) -> None:
    host.failing["map"] = cut.restore.MinuteRestoreRefused("1 symbol(s) cannot be")
    assert host.run() == 1
    assert host.events == [*BEFORE_MAP, "map", *RELEASE]
    assert "FAIL: 1 symbol(s) cannot be" in host.note("179-cutover.md")


def test_an_unmarked_bar_stops_the_run_before_any_repair(host: Host) -> None:
    host.unmarked_bars = True
    assert host.run() == 1
    assert host.commands == []


@pytest.mark.parametrize("command", ["repair 1h", "rebuild-coverage"])
def test_a_failed_rebuild_resumes_its_jobs_and_stops(host: Host, command: str) -> None:
    host.exit_codes[command] = 3
    assert host.run() == 1
    at = REBUILD.index(command)
    ran = host.events[len(BEFORE_MAP) + len(LOAD) :]
    assert ran == [*REBUILD[: at + 2], *RELEASE]


@pytest.mark.parametrize("view", ["minute_4hour_ohlcv", "minute_coverage"])
def test_a_pause_that_fails_partway_is_undone(host: Host, view: str) -> None:
    host.failing[f"pause {view}"] = cut.psycopg.OperationalError("connection lost")
    assert host.run() == 1
    assert host.events[-4:] == [f"pause {view}", f"resume {view}", *RELEASE]


def test_a_pending_coverage_window_is_left_to_the_verify_step(host: Host) -> None:
    host.exit_codes["rebuild-coverage"] = 1
    assert host.run() == 0


def test_a_failed_check_fails_the_run(host: Host) -> None:
    host.failing["check bars"] = cut.checks.CheckFailed("one bar is missing")
    assert host.run() == 1
    assert host.events[-3:] == ["check bars", *RELEASE]


def test_sessions_that_fail_the_comparison_do_not_fail_the_run(
    host: Host, capsys: pytest.CaptureFixture[str]
) -> None:
    assert host.run() == 0
    assert "| 2026 | 2 | 0 | 2 |" in host.note("179-minute-volume.md")
    assert "| 2026 | 2 | 0 | 2 |" in host.note("179-minute-volume-summary.txt")
    assert "179-minute-volume-summary.txt" in capsys.readouterr().out


def test_a_session_that_cannot_be_read_fails_the_run(host: Host) -> None:
    host.failing["judge volume"] = cut.report.ReportFailed("session 2026-12-03: gone")
    assert host.run() == 1
    assert "FAIL: session 2026-12-03: gone" in host.note("179-cutover.md")


def test_the_cutover_note_tells_what_every_step_saw(host: Host) -> None:
    assert host.run() == 0
    note = host.note("179-cutover.md")
    assert "Release v0.33.0 (abc123def456): PASS." in note
    for seen in ("1 renames and 1 splits", "loaded 3 weeks, 300 rows", "bars: equal"):
        assert seen in note


@pytest.mark.parametrize(
    "error", [subprocess.CalledProcessError(1, "x"), KeyboardInterrupt()]
)
def test_the_cutover_note_is_written_after_the_timers_when_a_step_fails(
    host: Host, error: BaseException
) -> None:
    host.failing["load 3 weeks"] = error  # type: ignore[assignment]
    notes_at_release: list[Path] = []
    host.on_event[f"start {DAILY}"] = lambda: notes_at_release.extend(
        host.notes.glob("*-179-cutover.md")
    )
    if isinstance(error, KeyboardInterrupt):
        with pytest.raises(KeyboardInterrupt):
            host.run()
    else:
        assert host.run() == 1
    assert notes_at_release == []
    note = host.note("179-cutover.md")
    assert "FAIL." in note
    assert "- **map**: PASS" in note
    assert "- **load**: PASS" not in note


def test_the_verify_step_repairs_only_the_views_it_is_given(host: Host) -> None:
    with host.patched():
        cut._repair(cut.Step("verify"), ["minute_5min_ohlcv"])
    assert host.events == REBUILD[9:12]


def test_a_dry_run_only_reads(host: Host, capsys: pytest.CaptureFixture[str]) -> None:
    def not_on_origin(_ref: str) -> str:
        raise cut.StepFailed("the ref is not on origin")

    with host.patched(), pytest.MonkeyPatch.context() as patch:
        patch.setattr(cut, "preflight", not_on_origin)
        host.active.clear()
        host.paused_jobs = [1148]
        assert cut.main(["HEAD", "--dry-run"]) == 0
        cut.start_log.assert_not_called()
    assert host.events == ["map"]
    assert host.paused_jobs == [1148] and not host.active
    assert [path.name for path in host.notes.iterdir()] == ["env"]
    shown = capsys.readouterr().out
    assert "SATS -> SATS_old" in shown
    assert "NINE -> NINE_old3, bars before 2024-05-01T04:00:00+00:00" in shown
    assert "1 renames and 1 splits" in shown
    assert "3 weeks left, 300 rows" in shown


def test_a_dry_run_starts_a_backup_that_is_down(host: Host) -> None:
    host.backup_up = False
    assert host.run("HEAD", "--dry-run") == 0
    assert host.events == ["start backup", "map"]


def test_a_dry_run_reports_an_unmet_condition(host: Host) -> None:
    host.free_gb = 299.9
    assert host.run("HEAD", "--dry-run") == 1
    assert host.events == []


def test_help_calls_no_seam(host: Host, capsys: pytest.CaptureFixture[str]) -> None:
    def called(*_args: object, **_options: object) -> None:
        raise AssertionError("a seam was called")

    with pytest.MonkeyPatch.context() as patch:
        for name, stand_in in host.seams().items():
            if callable(stand_in):
                patch.setattr(cut, name, called)
        with pytest.raises(SystemExit) as ended:
            cut.main(["--help"])
    assert ended.value.code == 0
    assert "Release slice 179" in capsys.readouterr().out


# --- the seams that hold a rule of their own ----------------------------------


@pytest.mark.parametrize(
    ("state", "enabled"),
    [
        ("enabled", True),
        ("enabled-runtime", True),
        ("disabled", False),
        ("masked", False),
        ("static", False),
        ("", False),
    ],
)
def test_which_timer_states_are_enabled(
    monkeypatch: pytest.MonkeyPatch, state: str, enabled: bool
) -> None:
    monkeypatch.setattr(
        cut, "run", lambda *_a, **_k: SimpleNamespace(stdout=f"{state}\n")
    )
    assert cut._timer_enabled(DAILY) is enabled


def test_only_paused_jobs_of_the_restored_relations_are_resumed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked: list[str] = []
    resumed: list[int] = []

    def jobs(_conn: object, relation: str) -> list[Any]:
        asked.append(relation)
        paused = relation in ("minute_ohlcv", "minute_coverage")
        return [SimpleNamespace(job_id=len(asked), scheduled=not paused)]

    def set_scheduled(_conn: object, view_jobs: list[Any], scheduled: bool) -> Any:
        assert scheduled
        resumed.extend(job.job_id for job in view_jobs)
        return resumed

    monkeypatch.setattr(cut, "_connect", MagicMock())
    monkeypatch.setattr(cut.build, "jobs", jobs)
    monkeypatch.setattr(cut.build, "set_scheduled", set_scheduled)
    assert cut._resume_paused_jobs() == [1, 6]
    assert asked == [
        "minute_ohlcv",
        "minute_4hour_ohlcv",
        "minute_hourly_ohlcv",
        "minute_15min_ohlcv",
        "minute_5min_ohlcv",
        "minute_coverage",
    ]
