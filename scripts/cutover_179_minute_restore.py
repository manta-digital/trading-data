#!/usr/bin/env python
"""Release slice 179 and restore the minute history, in one command.

    uv run python scripts/cutover_179_minute_restore.py <ref> [--dry-run]

Run as ``manta`` from the dev checkout root, with the checkout at ``<ref>``.
Each step looks at the host or the data to see what is left to do, so after a
failure or a kill the same command continues where the last run stopped.

Steps
  1. preflight  the ref is on origin; the maintenance URL is production; the
                backup of 2026-12-13 answers (it is started if it is down);
                300 GB are free; the minute timer is disabled. Then the health
                checks that pass now are written down, once, and jobs an earlier
                run left paused are resumed.
  2. hold       the daily and Kalshi timers are stopped and running passes are
                waited out: the daily pass moves tickers, which would miss the
                weeks not yet copied.
  3. install    ``install-production.sh``; skipped when already at the ref
  4. migrate    073, ``minute_ohlcv.provider``
  5. serve      mt-serve restarted; the Kalshi timer is released
  6. map        which symbols production has renamed or split since the backup
  7. load       the weeks production does not hold, newest first
  8. gaps       the sessions after the restored history recorded as missing;
                the daily timer is released
  9. rollups    4h, 1h, 15m and 5m rebuilt, newest first
 10. coverage   ``minute_coverage`` rebuilt
 11. verify     the restored data against the backup and through what reads it
 12. report     every restored session's minute volume against its daily volume;
                a session that fails the comparison does not fail the step

However the run ends, both timers are started again if they are enabled, and a
report of the steps is written to ``project-documents/user/notes/``.
``--dry-run`` checks the conditions of a run, prints the map and the weeks left,
and writes nothing. The backup is still started if it is down.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import cutover_172_build as build  # noqa: E402
import cutover_176_checks as checks_176  # noqa: E402
import cutover_179_checks as checks  # noqa: E402
import cutover_179_report as report  # noqa: E402
import minute_restore as restore  # noqa: E402
import psycopg  # noqa: E402
from cutover_172_eligible_rollups import (  # noqa: E402
    Context,
    Step,
    StepFailed,
    _connect,
    _installed_commit,
    _maintenance_url,
    _mt,
    _repair_one,
    run_steps,
)
from cutover_176_symbol_list import _health_output, _http_json  # noqa: E402
from cutover_common import (  # noqa: E402
    ENV_FILE,
    INSTALL_DIR,
    NOTES_DIR,
    install,
    migrate,
    out,
    preflight,
    restart_serve_if_active,
    run,
    say,
    start_log,
    unit_active,
    verify_migrate_target,
    wait_for_serve,
    wait_for_unit_to_end,
)
from minute_restore_gaps import GapReport, record_later_sessions  # noqa: E402
from minute_restore_map import SymbolMap, SymbolMove, read_map  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from manta_trading.cli.commands.data import (  # noqa: E402
    _DEFAULT_HEALTH_FILTER,
    EXIT_COVERAGE_PENDING,
)
from manta_trading.constants import (  # noqa: E402
    GRANULARITY_SOURCE,
    MINUTE_COVERAGE_VIEW,
    MINUTE_OHLCV_TABLE,
    CaggTarget,
    Granularity,
)
from manta_trading.data.quality.minute_volume import open_read_only  # noqa: E402
from manta_trading.market.maintenance.cagg_repair import (  # noqa: E402
    REPAIR_RUN_ORDER,
)

Connection = psycopg.Connection[Any]

MIGRATION_TRACK = "minute"
MIGRATION_ID = "073_minute_ohlcv_provider"
CHECKOUT_ENV = Path(".env")

#: The backup of 2026-12-13, restored on this host as its own cluster.
BACKUP_ROOT = Path("/data/restore-20261213")
BACKUP_DATA = BACKUP_ROOT / "pgdata"
BACKUP_CONFIG = BACKUP_ROOT / "conf/postgresql.conf"
BACKUP_LOG = BACKUP_ROOT / "conf/server.log"
BACKUP_CONNINFO = make_conninfo(
    host=str(BACKUP_ROOT / "conf/sock"),
    port=5499,
    user="postgres",
    dbname="trading",
    connect_timeout=10,
)
PG_CTL = "/usr/lib/postgresql/17/bin/pg_ctl"

#: In the backup the bars take 138 GB and their rollups about 61 GB. The rest is
#: for the write-ahead log and for one uncompressed week per worker.
MIN_FREE_GB = 300

MINUTE_TIMER = "mt-minute-pass.timer"
DAILY_TIMER = "mt-daily-pass.timer"
KALSHI_TIMER = "mt-kalshi-pass.timer"
HELD_TIMERS = (DAILY_TIMER, KALSHI_TIMER)
PASS_UNITS = (
    "mt-minute-pass.service",
    "mt-daily-pass.service",
    "mt-kalshi-pass.service",
)

#: The current rollups, 4h first: the coverage view reads it.
ROLLUPS = tuple((g, GRANULARITY_SOURCE[g]) for g in REPAIR_RUN_ORDER)
#: Everything a step pauses jobs of.
PAUSED_RELATIONS = (
    MINUTE_OHLCV_TABLE,
    *(view for _, view in ROLLUPS),
    MINUTE_COVERAGE_VIEW,
)

HEALTH_BASELINE = "179-health-baseline.json"


@dataclass
class RestoreContext(Context):
    """What the steps hand on to each other."""

    symbols: SymbolMap = field(default_factory=lambda: SymbolMap((), ()))
    """Filled by the map step."""


# --- host seams (every one is patched in the unit test) -----------------------


def _backup_answers() -> bool:
    try:
        with psycopg.connect(BACKUP_CONNINFO) as conn:
            conn.execute("SELECT 1")
    except psycopg.OperationalError as exc:
        # Down, or still starting: the caller starts it and asks once more.
        say(f"  the backup does not answer: {exc}")
        return False
    return True


def _start_backup() -> None:
    """A reboot stops it. ``-l`` also keeps the server off this process's pipes."""
    options = f"-c config_file={BACKUP_CONFIG}"
    result = run(
        [PG_CTL, "-w", "-D", str(BACKUP_DATA), "-o", options, "-l", str(BACKUP_LOG),
         "start"],
        check=False,
    )  # fmt: skip
    say(f"  pg_ctl start exited {result.returncode}: {result.stdout.strip()}")


def _timer_enabled(timer: str) -> bool:
    state = run(["systemctl", "is-enabled", timer], check=False).stdout.strip()
    return state.startswith("enabled")


def _stop_timer(timer: str) -> None:
    run(["systemctl", "stop", timer], sudo=True)


def _start_timer(timer: str) -> None:
    run(["systemctl", "start", timer], sudo=True)


def _production_env() -> str:
    return out(["cat", str(ENV_FILE)], sudo=True)


def _resume_paused_jobs() -> list[int]:
    """Resume what an earlier run paused and was killed before it resumed."""
    with _connect() as conn:
        paused = [
            job
            for relation in PAUSED_RELATIONS
            for job in build.jobs(conn, relation)
            if not job.scheduled
        ]
        return build.set_scheduled(conn, paused, True)


def _with_both[T](read: Callable[[Connection, Connection], T]) -> T:
    """``read`` on read-only connections to the backup and to production."""
    with (
        restore.connect(BACKUP_CONNINFO, read_only=True) as backup,
        restore.connect(_maintenance_url(), read_only=True) as production,
    ):
        return read(backup, production)


def _read_map() -> SymbolMap:
    return _with_both(read_map)


def _weeks_left() -> list[tuple[restore.Week, int]]:
    return restore.weeks_left(BACKUP_CONNINFO, _maintenance_url())


def _load(symbols: SymbolMap, weeks: list[restore.Week]) -> list[restore.WeekResult]:
    return restore.load_history(
        BACKUP_CONNINFO, _maintenance_url(), symbols, weeks, _say_indented
    )


def _record_gaps() -> GapReport:
    with restore.connect(_maintenance_url(), read_only=False) as conn:
        return record_later_sessions(conn, now=datetime.now(UTC), say=_say_indented)


def _judge_volume(today: date) -> list[report.JudgedSession]:
    with open_read_only(_maintenance_url()) as conn:
        return report.judge_sessions(conn, today=today)


def _say_indented(line: str) -> None:
    say(f"  {line}")


# --- timers -------------------------------------------------------------------


def release(timer: str) -> None:
    """Start the timer if it is enabled, whether or not this run stopped it: a
    killed run leaves it stopped. One that is meant to stay off is disabled."""
    if _timer_enabled(timer):
        _start_timer(timer)
        say(f"  {timer} started")
    else:
        say(f"  {timer} is not enabled; left as it is")


def release_all() -> bool:
    """Release both timers; one that fails does not keep the other stopped."""
    released = True
    for timer in HELD_TIMERS:
        try:
            release(timer)
        except (subprocess.SubprocessError, OSError) as exc:
            # The run is ending: report it, and let the exit code carry it.
            say(f"FAIL: {timer} could not be started: {exc}")
            released = False
    return released


# --- steps --------------------------------------------------------------------


def require_ready(step: Step) -> None:
    """The conditions of a run. Reads only, except that it starts the backup."""
    database = verify_migrate_target(CHECKOUT_ENV.read_text(), _production_env())
    step.note(f"the maintenance URL is the production database ({database})")
    require_minute_timer_off()
    step.note(f"{MINUTE_TIMER} is off")
    if not _backup_answers():
        _start_backup()
        if not _backup_answers():
            raise StepFailed(f"the backup does not start; see {BACKUP_LOG}")
    step.note("the backup answers")
    free = build.headroom_gb(_maintenance_url())
    if free < MIN_FREE_GB:
        raise StepFailed(
            f"{free} GB free on the database volume; {MIN_FREE_GB} GB are needed"
        )
    step.note(f"{free} GB free on the database volume")


def require_minute_timer_off() -> None:
    """The minute pass would fetch the later sessions from EODHD (D5)."""
    if _timer_enabled(MINUTE_TIMER) or unit_active(MINUTE_TIMER):
        raise StepFailed(
            f"{MINUTE_TIMER} is enabled or active; it must stay off until the "
            "sessions after the restored history have another source (slice 180)"
        )


def keep_health_baseline(name: str = HEALTH_BASELINE) -> str:
    """Write down which health checks pass before the first run.

    Never replaced: a rerun's own reading would accept what the first run broke.
    """
    path = NOTES_DIR / name
    if path.exists():
        return f"health baseline kept from an earlier run ({path})"
    try:
        rows = checks_176.health_checks(_health_output())
    except checks_176.CheckFailed as exc:
        raise StepFailed(str(exc)) from exc
    passing = [row["name"] for row in rows if row["ok"]]
    partial = path.with_suffix(".tmp")
    partial.write_text(json.dumps(passing, indent=2) + "\n")
    partial.rename(path)
    return f"{len(passing)} of {len(rows)} health checks pass now ({path})"


def step_preflight(ctx: RestoreContext, step: Step) -> None:
    ctx.commit = preflight(ctx.ref)
    step.note(f"{ctx.ref} = {ctx.commit[:12]}, on origin")
    require_ready(step)
    step.note(keep_health_baseline())
    resumed = _resume_paused_jobs()
    if resumed:
        step.note(f"resumed job(s) {resumed} left paused by an earlier run")


def step_hold(ctx: RestoreContext, step: Step) -> None:
    for timer in HELD_TIMERS:
        _stop_timer(timer)
    for unit in PASS_UNITS:
        wait_for_unit_to_end(unit)
    step.note(f"stopped {', '.join(HELD_TIMERS)}; no pass is running")


def step_install(ctx: RestoreContext, step: Step) -> None:
    if _installed_commit() == ctx.commit:
        step.note(f"{INSTALL_DIR} already at {ctx.commit[:12]}")
        return
    step.note(install(ctx.ref, ctx.commit))


def step_migrate(ctx: RestoreContext, step: Step) -> None:
    migrate(MIGRATION_TRACK, MIGRATION_ID)
    step.note(f"{MIGRATION_ID} applied")


def step_serve(ctx: RestoreContext, step: Step) -> None:
    # Always: a run that stopped after the install left mt-serve on the old code.
    restart_serve_if_active()
    wait_for_serve()
    step.note("mt-serve answers")
    release(KALSHI_TIMER)


def step_map(ctx: RestoreContext, step: Step) -> None:
    ctx.symbols = _read_map()
    for move in ctx.symbols.moves:
        say(f"  {_describe(move)}")
    step.note(
        f"{len(ctx.symbols.renames)} renames and {len(ctx.symbols.splits)} splits"
        " since the backup"
    )


def _describe(move: SymbolMove) -> str:
    before = "" if move.before is None else f", bars before {move.before.isoformat()}"
    return f"{move.old_symbol} -> {move.new_symbol}{before}"


def step_load(ctx: RestoreContext, step: Step) -> None:
    left = [week for week, _ in _weeks_left()]
    if not left:
        step.note("production holds every week")
        return
    results = _load(ctx.symbols, left)
    rows = sum(r.rows for r in results if r.loaded)
    step.note(f"loaded {len(results):,} weeks, {rows:,} rows")


def step_gaps(ctx: RestoreContext, step: Step) -> None:
    # Again: the load takes hours, and the minute pass would fetch these rows.
    require_minute_timer_off()
    gaps = _record_gaps()
    step.note(
        f"{gaps.rows:,} gap rows for {gaps.symbols:,} symbols, "
        f"through {gaps.through.isoformat()}"
    )
    release(DAILY_TIMER)


def step_rollups(ctx: RestoreContext, step: Step) -> None:
    with _connect() as conn:
        # The repair compares counts, not values, so it could not see a rollup
        # that was built from unmarked bars.
        build.require_sweep_complete(conn)
    step.note("every loaded bar has an off-tape mark")
    repair_rollups(step, ROLLUPS)


def repair_rollups(step: Step, rollups: Iterable[tuple[Granularity, str]]) -> None:
    """Rebuild the windows out of parity, one view at a time: a single refresh
    can take more than 100 GB of memory."""
    headroom = build.headroom_gb(_maintenance_url())
    for granularity, view in rollups:
        with _connect() as conn:
            _repair_one(conn, step, granularity, view, headroom, CaggTarget.CURRENT)


def step_coverage(ctx: RestoreContext, step: Step) -> None:
    with _connect() as conn:
        view_jobs = build.jobs(conn, MINUTE_COVERAGE_VIEW)
        try:
            build.set_scheduled(conn, view_jobs, False)
            code, _ = _mt(*checks.REBUILD_COVERAGE, as_owner=True)
        finally:
            ids = build.set_scheduled(conn, view_jobs, True)
            step.note(f"{MINUTE_COVERAGE_VIEW}: resumed job(s) {ids}")
    # A pending window passes. The verify step repairs it; another rebuild could
    # not, because it skips windows that hold rows.
    if code not in (0, EXIT_COVERAGE_PENDING):
        raise StepFailed(f"rebuild-coverage exited {code}")
    pending = "; a window is pending" if code == EXIT_COVERAGE_PENDING else ""
    step.note(f"{MINUTE_COVERAGE_VIEW}: rebuilt{pending}")


def step_verify(ctx: RestoreContext, step: Step) -> None:
    try:
        checks.run_checks(_checks(step), step.note)
    except checks.CheckFailed as exc:
        raise StepFailed(str(exc)) from exc


def _checks(step: Step) -> list[tuple[str, checks.Check]]:
    return [
        ("bars", lambda: _with_both(checks.compare_bars)),
        ("gap rows", lambda: _with_both(checks.compare_gap_rows)),
        ("rollups", lambda: checks.check_rollups(_mt, lambda v: _repair(step, v))),
        ("coverage", lambda: checks.check_coverage(_mt)),
        ("times", _check_times),
        ("API", _check_api),
        ("health", _check_health),
    ]


def _repair(step: Step, views: list[str]) -> None:
    repair_rollups(step, [(g, view) for g, view in ROLLUPS if view in views])


def _check_times() -> str:
    health = _DEFAULT_HEALTH_FILTER.split(",")
    with restore.connect(_maintenance_url(), read_only=True) as conn:
        return checks.check_times(checks.status_reads(conn, health), time.monotonic)


def _check_api() -> str:
    with restore.connect(_maintenance_url(), read_only=True) as conn:
        return checks.check_api(_http_json, lambda s: checks.last_bar_day(conn, s))


def _check_health() -> str:
    baseline = json.loads((NOTES_DIR / HEALTH_BASELINE).read_text())
    return checks.judge_health(baseline, _health_output())


def step_report(ctx: RestoreContext, step: Step) -> None:
    """Write how each session compares. Failing ones are the finding (D6)."""
    today = datetime.now().astimezone().date()
    try:
        judged = _judge_volume(today)
    except report.ReportFailed as exc:
        raise StepFailed(str(exc)) from exc
    note = NOTES_DIR / f"{today}-179-minute-volume.md"
    summary = NOTES_DIR / f"{today}-179-minute-volume-summary.txt"
    note.write_text(report.volume_note(judged, today))
    summary.write_text(report.volume_summary(judged))
    passed = sum(session.passed for session in judged)
    step.note(f"{passed:,} of {len(judged):,} sessions pass; see {note}")
    step.note(f"summary for issue 93: {summary}")


def step_weeks_left(ctx: RestoreContext, step: Step) -> None:
    """Only in a dry run: the load step counts for itself."""
    left = _weeks_left()
    step.note(f"{len(left):,} weeks left, {sum(rows for _, rows in left):,} rows")


Action = Callable[[RestoreContext, Step], None]
STEPS: list[tuple[str, Action]] = [
    ("preflight", step_preflight),
    ("hold", step_hold),
    ("install", step_install),
    ("migrate", step_migrate),
    ("serve", step_serve),
    ("map", step_map),
    ("load", step_load),
    ("gaps", step_gaps),
    ("rollups", step_rollups),
    ("coverage", step_coverage),
    ("verify", step_verify),
    ("report", step_report),
]
#: What a dry run does instead: no step of it writes or asks for the ref.
DRY_RUN_STEPS: list[tuple[str, Action]] = [
    ("conditions", lambda ctx, step: require_ready(step)),
    ("map", step_map),
    ("weeks left", step_weeks_left),
]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("ref", help="the release to install (a tag on origin)")
    parser.add_argument(
        "--dry-run", action="store_true", help="show what is left, write nothing"
    )
    args = parser.parse_args(argv)
    ctx = RestoreContext(ref=args.ref)
    steps: list[Step] = []
    if args.dry_run:
        return 0 if run_steps(ctx, DRY_RUN_STEPS, steps) else 1  # type: ignore[arg-type]
    started = datetime.now().astimezone()
    stamp = started.strftime("%Y-%m-%d-%H%M%S")
    start_log(NOTES_DIR / f"{stamp}-179-cutover.log")
    ok = False
    try:
        ok = run_steps(ctx, STEPS, steps)  # type: ignore[arg-type]
    finally:
        # Also after an unexpected error or Ctrl-C.
        ok = release_all() and ok
        note = NOTES_DIR / f"{stamp}-179-cutover.md"
        note.write_text(
            report.cutover_note(ctx.ref, ctx.commit, ok, steps, started.date())
        )
        say(f"report written to {note}")
    say("PASS" if ok else "FAIL; run the same command again to continue")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
