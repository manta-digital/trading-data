"""What the cutovers of slice 195 share: the frame of a run, its report, its backup
files and the rollups.

A run stops the acquisition timers, does its steps, starts the timers again and leaves
the report ``{stamp}-195-{name}-cutover.md`` in the notes. The next stage's cutover
asks for that report. Every step looks at what is already done, so after a failure or a
kill the same command completes the work.
"""

from __future__ import annotations

import csv
import re
import sys
import traceback
from collections.abc import Callable, Iterable, Sequence
from contextlib import ExitStack
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Any, Final

import psycopg

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from cutover_172_eligible_rollups import (  # noqa: E402
    Step,
    StepFailed,
    _installed_commit,
    _maintenance_url,
    _mt,
)
from cutover_180_alpaca_minutes import release_all  # noqa: E402
from cutover_common import (  # noqa: E402
    ENV_FILE,
    INSTALL_DIR,
    NOTES_DIR,
    install,
    out,
    preflight,
    restart_serve_if_active,
    say,
    start_log,
    verify_migrate_target,
    wait_for_serve,
)
from upgrade_production import hold_timers  # noqa: E402

from manta_trading.api.polygon import PolygonClient  # noqa: E402
from manta_trading.config import Settings  # noqa: E402
from manta_trading.data.acquisition.alpaca_minutes.plan import (  # noqa: E402
    read_history_weeks,
)
from manta_trading.data.adjustment.traded_bars import TradedBarsClient  # noqa: E402
from manta_trading.data.polygon_session import polygon_session  # noqa: E402

BACKUPS = Path("/data/backup")
"""Where a cutover saves what it is about to change."""

_STAMP: Final = r"\d{8}T\d{6}Z"

DAILY_ROLLUPS: Final = (
    "daily_weekly_ohlcv",
    "daily_monthly_ohlcv",
    "daily_quarterly_ohlcv",
)


class Name(StrEnum):
    """The cutovers, by the name in their reports."""

    PRICES = "prices"
    INDEXES = "indexes"
    HOLES = "holes"
    CORPORATE_ACTIONS = "corporate-actions"
    REMOVE = "remove"


class Verdict(StrEnum):
    PASS = "PASS"  # noqa: S105 - a verdict
    FAIL = "FAIL"
    UNDONE = "UNDONE"


def maintenance_url() -> str:
    """The database, as the owner of its jobs and rollups."""
    return _maintenance_url()


def connect() -> psycopg.Connection[Any]:
    """The database as :func:`maintenance_url` names it, committing each statement."""
    return psycopg.connect(maintenance_url(), autocommit=True)


def polygon_key() -> str:
    key = Settings().polygon_api_key
    if not key:
        raise StepFailed("MT_POLYGON_API_KEY is not set")
    return key


def database_url() -> str:
    """The database as the settings name it, for what only reads."""
    url = Settings().timescale_db_url
    if not url:
        raise StepFailed("MT_TIMESCALE_DB_URL is not set")
    return str(url)


def alpaca_client() -> TradedBarsClient:
    settings = Settings()
    key, secret = settings.alpaca_api_key, settings.alpaca_api_secret
    if not key or not secret:
        raise StepFailed("MT_ALPACA_API_KEY and MT_ALPACA_API_SECRET are needed")
    return TradedBarsClient(key, secret)


def new_stamp() -> str:
    """Names what one run leaves. Sorted by name, the last is the newest."""
    return datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")


# --- reports ------------------------------------------------------------------

_VERDICT = re.compile(rf"^Release .*: (?P<verdict>{'|'.join(Verdict)})\.\s*$", re.M)


def read_verdicts(name: Name) -> dict[str, Verdict | None]:
    """Verdict by stamp of each report of ``name``, oldest first. ``None``: the report
    has none that can be read."""
    verdicts: dict[str, Verdict | None] = {}
    for path in sorted(NOTES_DIR.glob(f"*-195-{name}-cutover.md")):
        stamp = path.name.removesuffix(f"-195-{name}-cutover.md")
        if re.fullmatch(_STAMP, stamp):
            found = _VERDICT.search(path.read_text(encoding="utf-8"))
            verdicts[stamp] = Verdict(found["verdict"]) if found else None
    return verdicts


def require_passed(name: Name) -> str:
    """Refuse unless the newest report of ``name`` says PASS."""
    verdicts = read_verdicts(name)
    if not verdicts:
        raise StepFailed(f"no report of the cutover '{name}' in {NOTES_DIR}")
    stamp, verdict = list(verdicts.items())[-1]
    if verdict is not Verdict.PASS:
        raise StepFailed(f"the cutover '{name}' of {stamp} says {verdict}, not PASS")
    return f"the cutover '{name}' passed ({stamp})"


def _report(run: Run, verdict: Verdict, steps: Sequence[Step]) -> str:
    day = f"{datetime.now(UTC):%Y%m%d}"
    lines = [
        "---",
        "docType: notes",
        "project: trading-data",
        f"dateCreated: {day}",
        f"dateUpdated: {day}",
        "status: complete",
        "---",
        "",
        f"# Slice 195 cutover: {run.name}",
        "",
        f"Release {run.ref} ({run.commit[:12] or 'not resolved'}): {verdict}.",
        "",
        "## Steps",
        "",
    ]
    for step in steps:
        lines.append(f"- **{step.title}**: {step.outcome}")
        lines += [f"  - {text}" for text in step.seen]
    return "\n".join(lines) + "\n"


# --- the frame of a run -------------------------------------------------------


@dataclass
class Run:
    """What the steps of one run hand on to each other."""

    name: Name
    ref: str
    stamp: str = field(default_factory=lambda: new_stamp())
    commit: str = ""
    held: list[str] = field(default_factory=list)
    """Units the run stopped, to be started again."""
    installs: bool = False
    """The installer was reached, so mt-serve may run the code before it."""
    open: ExitStack[bool | None] = field(default_factory=ExitStack)
    """What stays open for the whole run, such as the Polygon session."""


type Action[R: Run] = Callable[[R, Step], None]


def cut_over[R: Run](
    run: R, steps: Iterable[tuple[str, Action[R]]], *, done: Verdict = Verdict.PASS
) -> int:
    """Do ``steps`` and leave the report; the exit code.

    Whatever happens, the services run again and the report says how it ended.
    """
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    start_log(NOTES_DIR / f"{run.stamp}-195-{run.name}-cutover.log")
    record: list[Step] = []
    verdict = Verdict.FAIL
    try:
        ok = False
        try:
            ok = _do_steps(run, steps, record)
        finally:
            ok = _release(run, record) and ok
        verdict = done if ok else Verdict.FAIL
    finally:
        report = NOTES_DIR / f"{run.stamp}-195-{run.name}-cutover.md"
        report.write_text(_report(run, verdict, record), encoding="utf-8")
        say(f"{verdict}; report written to {report}")
    return 0 if verdict is done else 1


def _do_steps[R: Run](
    run: R, steps: Iterable[tuple[str, Action[R]]], record: list[Step]
) -> bool:
    return all(_do(run, title, action, record) for title, action in steps)


def _do[R: Run](run: R, title: str, action: Action[R], record: list[Step]) -> bool:
    step = Step(title)
    record.append(step)
    say(f"step: {title}")
    try:
        action(run, step)
    except Exception as exc:  # noqa: BLE001
        # Process boundary: the report names it and the run ends here.
        traceback.print_exc()
        step.outcome = "FAIL"
        step.note(f"FAIL: {type(exc).__name__}: {exc}")
        return False
    step.outcome = "PASS"
    return True


def _release(run: Run, record: list[Step]) -> bool:
    """Everything runs again. The Polygon session ends first: a timer that is due
    starts its pass at once."""

    def release(run: Run, step: Step) -> None:
        run.open.close()
        restarted = True
        if run.installs:
            try:
                restart_serve_if_active()
                wait_for_serve()
                step.note("mt-serve answers")
            except Exception as exc:  # noqa: BLE001
                # The timers must start all the same.
                step.note(f"mt-serve does not answer: {exc}")
                restarted = False
        released = release_all(run.held)
        step.note(f"started {', '.join(run.held) or 'nothing'}")
        if not (restarted and released):
            raise StepFailed("not every service runs again")

    return _do(run, "release", release, record)


def check_target(run: Run, step: Step) -> None:
    """The release is on origin, and the checkout writes to production's database."""
    run.commit = preflight(run.ref)
    step.note(f"{run.ref} = {run.commit[:12]}, on origin")
    database = verify_migrate_target(
        Path(".env").read_text(encoding="utf-8"), out(["cat", str(ENV_FILE)], sudo=True)
    )
    step.note(f"the maintenance URL is the production database ({database})")


def open_polygon(run: Run, step: Step) -> PolygonClient:
    """The one client of the whole run. It holds the lock, so no pass calls Polygon."""
    session = polygon_session(maintenance_url(), polygon_key())
    client = run.open.enter_context(session)
    step.note("nobody else calls Polygon")
    return client


def hold(run: Run, step: Step) -> None:
    hold_timers(run.held)
    step.note(f"stopped {', '.join(run.held) or 'nothing'}; no pass is running")


def installed_commit() -> str:
    return _installed_commit()


def install_release(run: Run, step: Step) -> None:
    run.installs = True
    if _installed_commit() == run.commit:
        step.note(f"{INSTALL_DIR} already at {run.commit[:12]}")
        return
    step.note(install(run.ref, run.commit))


def require_loaded_minutes(conn: psycopg.Connection[Any]) -> str:
    """Refuse while the minute pass still replaces history: a cutover would stop it."""
    weeks = read_history_weeks(conn)
    if weeks:
        raise StepFailed(f"{len(weeks)} weeks of minute history are still to load")
    return "the minute history is loaded"


# --- backup files -------------------------------------------------------------


def stamped(label: str, suffix: str = "") -> dict[str, Path]:
    """Every ``195-{label}-{stamp}{suffix}`` by its stamp, oldest first."""
    form = re.compile(rf"195-{re.escape(label)}-({_STAMP}){re.escape(suffix)}")
    return dict(
        sorted(
            (match[1], path)
            for path in BACKUPS.glob(f"195-{label}-*")
            if (match := form.fullmatch(path.name))
        )
    )


def backup_in_force(name: Name, label: str, suffix: str = "") -> Path | None:
    """The backup ``195-{label}-{stamp}{suffix}`` with the values from before the
    first write, or ``None``.

    The oldest one after the cutover's newest undo: an undo brought its values back,
    so the next run saves them anew. A folder has no ``suffix``.
    """
    undone = [
        stamp for stamp, one in read_verdicts(name).items() if one is Verdict.UNDONE
    ]
    since = max(undone, default="")
    paths = [one for stamp, one in stamped(label, suffix).items() if stamp > since]
    return paths[0] if paths else None


def save_rows(
    run: Run, label: str, header: Sequence[str], rows: Iterable[Sequence[Any]]
) -> Path:
    """The rows' CSV in force, written now if there is none."""
    found = backup_in_force(run.name, label, ".csv")
    if found is not None:
        return found
    BACKUPS.mkdir(parents=True, exist_ok=True)
    path = BACKUPS / f"195-{label}-{run.stamp}.csv"
    write_rows(path, header, rows)
    return path


def write_rows(
    path: Path, header: Sequence[str], rows: Iterable[Sequence[Any]]
) -> None:
    """Write a CSV. It has its name only once it is complete."""
    unfinished = path.with_name(f"{path.name}.part")
    with unfinished.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)
    unfinished.rename(path)


def read_rows(path: Path, header: Sequence[str]) -> list[list[str]]:
    """The rows of a file :func:`write_rows` wrote."""
    with path.open(newline="", encoding="utf-8") as file:
        found, *rows = csv.reader(file)
    if found != list(header):
        raise StepFailed(f"{path} has the columns {found}, not {list(header)}")
    return rows


# --- rollups ------------------------------------------------------------------

_HISTORY_JOB: Final = """
SELECT job_id FROM timescaledb_information.jobs
WHERE hypertable_name = %s
  AND proc_name = 'policy_refresh_continuous_aggregate'
  AND config->>'start_offset' IS NULL
"""


def refresh_rollups(step: Step) -> None:
    """Bring the weekly to quarterly bars and the coverage up to the daily bars.

    The jobs of migration 076 cover all of history and stop before the open period.
    """
    with connect() as conn:
        for view in DAILY_ROLLUPS:
            jobs = conn.execute(_HISTORY_JOB, (view,)).fetchall()
            if len(jobs) != 1:
                raise StepFailed(f"{view} has {len(jobs)} history jobs, expected one")
            conn.execute("CALL run_job(%s)", jobs[0])
            step.note(f"{view} refreshed")
    family = ("--family", "daily")
    if _verify_coverage(family) == 0:
        step.note("the daily coverage matches its source")
        return
    code, _ = _mt("repair-coverage", *family)
    if code != 0:
        raise StepFailed(f"repair-coverage exited {code}; rerun to resume")
    step.note("the daily coverage was repaired")


def _verify_coverage(family: tuple[str, str]) -> int:
    code, _ = _mt("rebuild-coverage", *family, "--verify", as_owner=True)
    return code


__all__ = [
    "BACKUPS",
    "Name",
    "Run",
    "Step",
    "StepFailed",
    "Verdict",
    "alpaca_client",
    "backup_in_force",
    "check_target",
    "connect",
    "cut_over",
    "database_url",
    "hold",
    "install_release",
    "installed_commit",
    "maintenance_url",
    "new_stamp",
    "open_polygon",
    "polygon_key",
    "read_rows",
    "read_verdicts",
    "refresh_rollups",
    "require_loaded_minutes",
    "require_passed",
    "save_rows",
    "stamped",
    "write_rows",
]
