#!/usr/bin/env python
"""Repair stranded coverage history on manta9000 (slice 175), in one command.

    uv run python scripts/cutover_175_coverage_parity.py [--dry-run]

Run as ``manta`` from the dev checkout root, with the checkout at the release
tag, **before** the deploy: the new health lines then never see the
pre-repair state. Each step stops the run on failure, naming the step, the
exit code and its meaning:

1. **guards** — the checkout's maintenance URL (what ``repair-coverage`` uses)
   and its ``MT_TIMESCALE_DB_URL`` (what ``rebuild-coverage --verify`` uses)
   both name the production database in ``/etc/manta-trading.env``. That file
   is read without sudo (``install-production.sh`` sets it ``root:manta-trading``
   0640); a ``PermissionError`` fails the step.
2. **rollup** — ``caggs verify --granularity 4h``: the minute coverage check
   reads the 4h rollup, so the rollup must be at parity first. Exit 2 names the
   out-of-parity windows: ``caggs repair`` (slice 163) comes first.
3. **before** — ``rebuild-coverage --verify`` for minute, then daily. PENDING
   (exit 1) is expected; only "could not run" (exit 5) stops.
4. **repair** — ``repair-coverage --family minute``, then ``--family daily``.
5. **after** — ``--verify`` exits 0 for both families, and every coverage job
   and ``minute_4hour_ohlcv``'s refresh job is scheduled.
6. **api** — ``/api/v1/symbols/VIX.INDX`` reports ``available.1d`` from
   1990-01-02, and ``/api/v1/bars/VIX.INDX?granularity=1d&limit=5`` returns 5.

``--dry-run`` runs guards, rollup and before, passes ``--dry-run`` to both
repairs, and skips after and api: it changes nothing. Coverage freshness reads
stale while a repair holds the jobs paused. The report
(``project-documents/user/notes/<date>-175-cutover.md``) lists the before and
after tables and each step's outcome. Exit 0 only when every step passed.
"""

from __future__ import annotations

import argparse
import json
import sys
import traceback
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import cutover_172_build as build  # noqa: E402
import cutover_common  # noqa: E402
from cutover_172_eligible_rollups import (  # noqa: E402
    Context,
    Step,
    StepFailed,
    _connect,
    _mt,
    run_steps,
)
from cutover_common import (  # noqa: E402
    NOTES_DIR,
    SERVE_URL,
    out,
    say,
    start_log,
    verify_migrate_target,
    verify_same_database,
)

FAMILIES = ("minute", "daily")
COVERAGE_VIEWS = ("minute_coverage", "daily_coverage")
ROLLUP_VIEW = "minute_4hour_ohlcv"
REFRESH_PROC = "policy_refresh_continuous_aggregate"
CHECKOUT_ENV = Path(".env")
_PARITY_FAILURE = 2  # caggs verify's exit code when a view is out of parity

EXIT_MEANINGS: dict[int, str] = {
    0: "every judged window DONE (or nothing pending)",
    1: "at least one window PENDING",
    2: "refused: a pre-flight failed or the repair lock is held",
    3: "a window's refresh failed (jobs were resumed)",
    4: "a coverage job could not be resumed or confirmed",
    5: "could not run: database error, statement timeout or missing config",
}
"""The coverage commands' exit codes, copied from the slice 175 design table."""

VIX_SYMBOL = "VIX.INDX"
VIX_DAILY_START = "1990-01-02"
VIX_BARS = 5


@dataclass
class CoverageContext(Context):
    dry_run: bool = False
    before: dict[str, tuple[int, dict[str, Any] | None]] = field(default_factory=dict)
    after: dict[str, tuple[int, dict[str, Any] | None]] = field(default_factory=dict)
    jobs: list[tuple[str, str, bool]] = field(default_factory=list)


def _meaning(code: int) -> str:
    return EXIT_MEANINGS.get(code, "unknown exit code")


def parity_object(output: str) -> dict[str, Any] | None:
    """The first JSON object in a command's output; log lines may surround it."""
    decoder = json.JSONDecoder()
    for index, char in enumerate(output):
        if char != "{":
            continue
        try:
            value, _ = decoder.raw_decode(output[index:])
        except json.JSONDecodeError:
            continue  # a "{" inside a log line, not the payload
        if isinstance(value, dict):
            return value
    return None


def _http_json(path: str) -> Any:
    with urllib.request.urlopen(SERVE_URL + path, timeout=30) as response:
        return json.loads(response.read())


def _verify(family: str) -> tuple[int, dict[str, Any] | None]:
    code, output = _mt("rebuild-coverage", "--family", family, "--verify", "--json")
    return code, parity_object(output)


def step_guards(ctx: CoverageContext, step: Step) -> None:
    env_file = cutover_common.ENV_FILE
    try:
        production = env_file.read_text()
    except PermissionError as exc:
        raise StepFailed(f"cannot read {env_file}: {exc}") from exc
    checkout = CHECKOUT_ENV.read_text()
    database = verify_migrate_target(checkout, production)
    verify_same_database(checkout, production, "MT_TIMESCALE_DB_URL")
    step.note(f"both checkout URLs name production database {database}")


def step_rollup(ctx: CoverageContext, step: Step) -> None:
    code, output = _mt("verify", "--granularity", "4h", "--detail", "--json")
    if code == _PARITY_FAILURE:
        failing = [
            f"{report['view']} {row['start'][:10]}"
            for report in build.json_list(output)
            if not report["in_parity"]
            for row in report["rows"]
            if row["parity"] != "DONE"
        ]
        raise StepFailed(
            f"rollup out of parity: {', '.join(failing)}; run `mt data caggs "
            "repair --granularity 4h` (slice 163) before repairing coverage"
        )
    if code != 0:
        raise StepFailed(f"caggs verify exited {code}")
    step.note(f"{ROLLUP_VIEW} at parity")


def step_before(ctx: CoverageContext, step: Step) -> None:
    for family in FAMILIES:
        code, parity = _verify(family)
        ctx.before[family] = (code, parity)
        if code == 5:
            raise StepFailed(f"{family} --verify exited {code}: {_meaning(code)}")
        step.note(f"{family}: exit {code} ({_meaning(code)})")


def step_repair(ctx: CoverageContext, step: Step) -> None:
    extra = ("--dry-run",) if ctx.dry_run else ()
    for family in FAMILIES:
        code, _ = _mt("repair-coverage", "--family", family, *extra)
        if code != 0:
            raise StepFailed(
                f"repair-coverage --family {family} exited {code}: {_meaning(code)}"
            )
        step.note(f"{family}: repaired{' (dry run)' if ctx.dry_run else ''}")


def _job_states() -> list[tuple[str, str, bool]]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT hypertable_name, proc_name, scheduled "
            "FROM timescaledb_information.jobs "
            "WHERE hypertable_name = ANY(%s) "
            "   OR (hypertable_name = %s AND proc_name = %s) "
            "ORDER BY hypertable_name, proc_name",
            (list(COVERAGE_VIEWS), ROLLUP_VIEW, REFRESH_PROC),
        ).fetchall()
    return [
        (str(r["hypertable_name"]), str(r["proc_name"]), bool(r["scheduled"]))
        for r in rows
    ]


def step_after(ctx: CoverageContext, step: Step) -> None:
    for family in FAMILIES:
        code, parity = _verify(family)
        ctx.after[family] = (code, parity)
        if code != 0:
            raise StepFailed(f"{family} --verify exited {code}: {_meaning(code)}")
    step.note("both families: every judged window DONE")
    ctx.jobs = _job_states()
    paused = [f"{view} {proc}" for view, proc, scheduled in ctx.jobs if not scheduled]
    if paused:
        raise StepFailed(f"not scheduled: {', '.join(paused)}")
    step.note(f"{len(ctx.jobs)} job(s) scheduled")


def step_api(ctx: CoverageContext, step: Step) -> None:
    detail = _http_json(f"/api/v1/symbols/{VIX_SYMBOL}")
    start = detail["available"]["1d"]["start"]
    if start != VIX_DAILY_START:
        raise StepFailed(f"{VIX_SYMBOL} available.1d starts {start}")
    bars = _http_json(f"/api/v1/bars/{VIX_SYMBOL}?granularity=1d&limit={VIX_BARS}")
    if len(bars["bars"]) != VIX_BARS:
        raise StepFailed(f"{VIX_SYMBOL} limit={VIX_BARS} returned {len(bars['bars'])}")
    step.note(f"{VIX_SYMBOL}: 1d from {start}, {VIX_BARS} bars")


Action = Callable[[CoverageContext, Step], None]
STEPS: list[tuple[str, Action]] = [
    ("guards", step_guards),
    ("rollup", step_rollup),
    ("before", step_before),
    ("repair", step_repair),
    ("after", step_after),
    ("api", step_api),
]
DRY_RUN_STEPS = [s for s in STEPS if s[0] not in {"after", "api"}]


def _table(title: str, results: dict[str, tuple[int, dict[str, Any] | None]]) -> str:
    lines = [f"## {title}", ""]
    for family, (code, parity) in results.items():
        summary = parity["summary"] if parity else "no JSON report"
        lines.append(f"- {family}: exit {code} ({_meaning(code)}): {summary}")
        for window in (parity or {}).get("windows", []):
            if window["status"] != "DONE":
                lines.append(
                    f"  - {window['start'][:10]} .. {window['end'][:10]}: "
                    f"shortfall {window['shortfall']:,}"
                )
    return "\n".join(lines)


def _report(started: str, steps: list[Step], ctx: CoverageContext, ok: bool) -> str:
    lines = [
        f"# Slice 175 coverage parity cutover {started}",
        "",
        f"Checkout {ctx.ref}; {'dry run' if ctx.dry_run else 'live'}; "
        f"{'PASS' if ok else 'FAIL'}.",
        "",
        "Coverage freshness reads stale while a repair holds the jobs paused.",
        "",
        "## Steps",
        "",
        *(f"- {s.title}: {s.outcome}; {'; '.join(s.seen)}" for s in steps),
        "",
        _table("Before", ctx.before),
        "",
        _table("After", ctx.after),
        "",
        "## Jobs",
        "",
        *(f"- {v} {p}: {'scheduled' if s else 'PAUSED'}" for v, p, s in ctx.jobs),
    ]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--dry-run", action="store_true", help="change nothing")
    args = parser.parse_args(argv)
    started = datetime.now().astimezone().isoformat(timespec="seconds")
    start_log(NOTES_DIR / f"{started[:10]}-175-cutover.log")
    ctx = CoverageContext(ref=out(["git", "rev-parse", "HEAD"]), dry_run=args.dry_run)
    steps: list[Step] = []
    ok = False
    plan = DRY_RUN_STEPS if args.dry_run else STEPS
    try:
        ok = run_steps(ctx, plan, steps)  # type: ignore[arg-type]
    except Exception:
        # Process boundary: narrate the unexpected failure, then let it
        # propagate (non-zero exit with the traceback).
        say("cutover failed unexpectedly:\n" + traceback.format_exc())
        raise
    finally:
        # Written on every exit, an unexpected exception included: the
        # traceback still propagates, and the report says how far it got.
        report = NOTES_DIR / f"{started[:10]}-175-cutover.md"
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(_report(started, steps, ctx, ok))
        say(f"report written to {report} — {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
