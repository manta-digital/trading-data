#!/usr/bin/env python
"""Put the daily symbol-list update into production (slice 176, issue #87).

    uv run python scripts/cutover_176_symbol_list.py <release-tag>

Run as the operator from the dev checkout root with the release checked out.
Every step is check-then-act and the run stops at the first failure, naming the
step. The acquisition timers are held for the whole run and released in a
``finally``, so a kill at any step leaves them to ``release_timers`` or to a
re-run. Re-running from the start is safe: install and migrate are idempotent,
the dry-run checks relax once an earlier apply has written changes (a
``symbols`` run that ended COMPLETE or INCOMPLETE),
and a second update continues where the first stopped.

Steps (the slice design's Verification Walkthrough, 1-9)
  1. install    the release, then the minute migrations 070-072
  2. dry run    ``sudo mt-run data instruments update --dry-run``: the guard
                did not refuse, nothing is pending, ``ANT -> ANT_old`` is among
                the separated tickers, about 135 are separated
  3. apply      ``sudo mt-run data instruments update``; its counts line equals
                the dry run's
  4. pending    ``mt data caggs refresh --pending``; ``rollup_refresh_pending``
                is empty
  5. parity     ``caggs verify`` (``repair`` on failure); ``rebuild-coverage
                --verify`` for daily and minute (``repair-coverage`` on exit 1)
  6. api        ANT is "Anthropic, PBC Class A Common Stock" and active;
                ANT_old is Anteon International Corp and inactive, with 1d
                bars 2002-03-12..2006-06-08 and 1w, 1mo and 1q rollups equal
                to its 1d bars grouped
  7. again      a second update moves, inserts and marks nothing
  8. daily      fire the daily pass; ANT has no 1d bar before 2026-11-18 (the
                IPO pricing bar, zero volume) and first trades on 2026-11-19
  9. health     ``mt data health``: the ``symbol list`` line is OK

The report goes to ``project-documents/user/notes/``. Exit 0 only when every
step passed.
"""

from __future__ import annotations

import json
import sys
import traceback
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import cutover_176_checks as checks  # noqa: E402
from cutover_172_eligible_rollups import (  # noqa: E402
    Context,
    Step,
    StepFailed,
    _connect,
    _installed_commit,
    _mt,
    run_steps,
)
from cutover_common import (  # noqa: E402
    ENV_FILE,
    NOTES_DIR,
    SERVE_URL,
    fire_unit,
    install,
    migrate,
    out,
    preflight,
    restart_serve_if_active,
    run,
    say,
    start_log,
    verify_same_database,
    wait_for_serve,
)
from upgrade_production import hold_timers, release_timers  # noqa: E402

MIGRATION_TRACK = "minute"
LAST_MIGRATION = "072_pass_kind_symbols"
DAILY_UNIT = "mt-daily-pass.service"
HEALTH_CHECK = "symbol list"
CHECKOUT_ENV = Path(".env")
PARITY_FAILED = 2  # caggs verify's exit code when a view is out of parity
COVERAGE_PENDING = 1  # rebuild-coverage --verify's exit code for a PENDING window
COVERAGE_FAMILIES = ("daily", "minute")
BARS_START = "2002-01-01"  # before every bar either symbol holds


@dataclass
class SymbolListContext(Context):
    apply_started_before: bool = False
    dry: checks.UpdateReport | None = None
    applied: checks.UpdateReport | None = None
    second: checks.UpdateReport | None = None
    repaired: list[str] = field(default_factory=list)
    health_detail: str = ""


# --- host seams (every one is patched in the unit test) -----------------------


def _update(*, dry_run: bool) -> tuple[int, str]:
    """``sudo mt-run data instruments update`` through the production front door."""
    args = ["mt-run", "data", "instruments", "update"]
    if dry_run:
        args.append("--dry-run")
    say(f"  $ sudo {' '.join(args)}")
    result = run(args, sudo=True, check=False)
    print(result.stdout, end="")
    return result.returncode, (result.stdout or "") + (result.stderr or "")


def _apply_wrote_changes() -> bool:
    """Whether an earlier apply may have written (``checks.apply_may_have_written``)."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT DISTINCT outcome FROM pass_runs WHERE pass = 'symbols' "
            "AND outcome IS NOT NULL"
        ).fetchall()
    return checks.apply_may_have_written(r["outcome"] for r in rows)


def _pending_rows() -> list[str]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT new_symbol, view_name FROM rollup_refresh_pending "
            "ORDER BY new_symbol, view_name"
        ).fetchall()
    return [f"{r['new_symbol']} {r['view_name']}" for r in rows]


def _http_json(path: str) -> Any:
    with urllib.request.urlopen(SERVE_URL + path, timeout=60) as response:
        return json.loads(response.read())


def _health_output() -> str:
    return run(["mt-run", "data", "health", "--json"], sudo=True, check=False).stdout


def _fire_daily() -> None:
    fire_unit(DAILY_UNIT, ["daily"])


def _judge(check: Callable[..., None], *args: Any, **kwargs: Any) -> None:
    try:
        check(*args, **kwargs)
    except checks.CheckFailed as exc:
        raise StepFailed(str(exc)) from exc


# --- steps --------------------------------------------------------------------


def step_install(ctx: SymbolListContext, step: Step) -> None:
    ctx.commit = preflight(ctx.ref)
    verify_same_database(
        CHECKOUT_ENV.read_text(), out(["cat", str(ENV_FILE)], sudo=True),
        "MT_TIMESCALE_DB_URL",
    )  # fmt: skip
    if _installed_commit() == ctx.commit:
        step.note(f"already installed at {ctx.commit[:12]}")
    else:
        step.note(install(ctx.ref, ctx.commit))
        restart_serve_if_active()
        wait_for_serve()
    migrate(MIGRATION_TRACK, LAST_MIGRATION)
    step.note(f"{MIGRATION_TRACK} track at {LAST_MIGRATION}")


def step_dry_run(ctx: SymbolListContext, step: Step) -> None:
    ctx.apply_started_before = _apply_wrote_changes()
    code, output = _update(dry_run=True)
    ctx.dry = checks.parse_update_report(output, code, dry_run=True)
    _judge(checks.check_dry_run, ctx.dry, apply_started_before=ctx.apply_started_before)
    step.note(f"{ctx.dry.counts_line}; {ctx.dry.separated} separated")
    if ctx.apply_started_before:
        step.note("an earlier apply wrote changes: only guard and pending")


def step_apply(ctx: SymbolListContext, step: Step) -> None:
    assert ctx.dry is not None
    code, output = _update(dry_run=False)
    ctx.applied = checks.parse_update_report(output, code, dry_run=False)
    _judge(
        checks.check_apply,
        ctx.applied,
        ctx.dry,
        apply_started_before=ctx.apply_started_before,
    )
    step.note(ctx.applied.counts_line)


def step_pending(ctx: SymbolListContext, step: Step) -> None:
    code, _ = _mt("refresh", "--pending")
    if code != 0:
        raise StepFailed(f"caggs refresh --pending exited {code}")
    rows = _pending_rows()
    _judge(checks.check_pending_empty, rows)
    step.note("rollup_refresh_pending is empty")


def step_parity(ctx: SymbolListContext, step: Step) -> None:
    code, _ = _mt("verify")
    if code == PARITY_FAILED:
        ctx.repaired.append("caggs repair")
        if _mt("repair")[0] != 0 or _mt("verify")[0] != 0:
            raise StepFailed("caggs verify still fails after caggs repair")
    elif code != 0:
        raise StepFailed(f"caggs verify exited {code}")
    step.note("caggs verify: at parity")
    for family in COVERAGE_FAMILIES:
        code, _ = _mt("rebuild-coverage", "--family", family, "--verify")
        if code == COVERAGE_PENDING:
            ctx.repaired.append(f"repair-coverage {family}")
            repaired, _ = _mt("repair-coverage", "--family", family)
            code, _ = _mt("rebuild-coverage", "--family", family, "--verify")
            if repaired != 0:
                raise StepFailed(f"repair-coverage --family {family} exited {repaired}")
        if code != 0:
            raise StepFailed(
                f"rebuild-coverage --family {family} --verify exited {code}"
            )
        step.note(f"{family} coverage at parity")


def _bars_end() -> str:
    """Tomorrow: the route requires an end, and it must cover today's bars."""
    return (date.today() + timedelta(days=1)).isoformat()


def _bars(symbol: str, granularity: str) -> list[dict[str, Any]]:
    path = (
        f"/api/v1/bars/{symbol}?granularity={granularity}"
        f"&start={BARS_START}&end={_bars_end()}&adjusted=false"
    )
    return list(_http_json(path)["bars"])


def step_api(ctx: SymbolListContext, step: Step) -> None:
    _judge(
        checks.check_symbol,
        _http_json(f"/api/v1/symbols/{checks.TICKER}"),
        name=checks.TICKER_NAME, active=True, symbol=checks.TICKER,
    )  # fmt: skip
    twin = _http_json(f"/api/v1/symbols/{checks.TWIN}")
    _judge(
        checks.check_symbol,
        twin,
        name=checks.TWIN_NAME, active=False, symbol=checks.TWIN,
    )  # fmt: skip
    daily = _bars(checks.TWIN, "1d")
    _judge(checks.check_twin_daily_range, daily)
    step.note(f"{checks.TWIN}: {len(daily)} daily bars {checks.TWIN_FIRST_DAY}..")
    for granularity in checks.ROLLUP_GRANULARITIES:
        _judge(checks.check_rollup, daily, _bars(checks.TWIN, granularity), granularity)
        step.note(f"{checks.TWIN} {granularity}: count and volume match the 1d bars")


def step_again(ctx: SymbolListContext, step: Step) -> None:
    code, output = _update(dry_run=False)
    ctx.second = checks.parse_update_report(output, code, dry_run=False)
    _judge(checks.check_second_run, ctx.second)
    step.note(ctx.second.counts_line)


def step_daily(ctx: SymbolListContext, step: Step) -> None:
    _fire_daily()
    bars = _bars(checks.TICKER, "1d")
    _judge(checks.check_ticker_first_bar, bars)
    step.note(
        f"{checks.TICKER}: {len(bars)} daily bars from {bars[0]['timestamp'][:10]}"
    )


def step_health(ctx: SymbolListContext, step: Step) -> None:
    try:
        ctx.health_detail = checks.check_health(_health_output(), HEALTH_CHECK)
    except checks.CheckFailed as exc:
        raise StepFailed(str(exc)) from exc
    step.note(f"{HEALTH_CHECK}: {ctx.health_detail}")


Action = Callable[[SymbolListContext, Step], None]
STEPS: list[tuple[str, Action]] = [
    ("install", step_install),
    ("dry run", step_dry_run),
    ("apply", step_apply),
    ("pending", step_pending),
    ("parity", step_parity),
    ("api", step_api),
    ("again", step_again),
    ("daily", step_daily),
    ("health", step_health),
]


def _report(started: str, steps: list[Step], ctx: SymbolListContext, ok: bool) -> str:
    lines = [
        f"# Slice 176 symbol list cutover {started}",
        "",
        f"Release {ctx.ref} ({ctx.commit[:12]}); {'PASS' if ok else 'FAIL'}.",
        "",
        "## Steps",
        "",
        *(f"- {s.title}: {s.outcome}; {'; '.join(s.seen)}" for s in steps),
    ]
    for title, report in (
        ("Dry run", ctx.dry),
        ("Apply", ctx.applied),
        ("Second run", ctx.second),
    ):
        if report is not None:
            lines += ["", f"## {title}", "", report.counts_line]
    if ctx.repaired:
        lines += ["", "## Repairs run", "", *(f"- {r}" for r in ctx.repaired)]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(argv) == 2 else 2
    now = datetime.now().astimezone()
    started = now.isoformat(timespec="seconds")
    # The time is in the name: a same-day re-run must not overwrite the failure
    # it was run to diagnose.
    stamp = now.strftime("%Y-%m-%d-%H%M%S")
    start_log(NOTES_DIR / f"{stamp}-176-cutover.log")
    ctx = SymbolListContext(ref=argv[1])
    steps: list[Step] = []
    held: list[str] = []
    ok = False
    try:
        say("hold the acquisition timers")
        hold_timers(held)  # fills ``held`` as each timer stops
        ok = run_steps(ctx, STEPS, steps)  # type: ignore[arg-type]
    except Exception:
        # Process boundary: narrate the unexpected failure, then let it
        # propagate (non-zero exit with the traceback).
        say("cutover failed unexpectedly:\n" + traceback.format_exc())
        raise
    finally:
        say("release the timers")
        release_timers(held)
        report = NOTES_DIR / f"{stamp}-176-cutover.md"
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(_report(started, steps, ctx, ok))
        say(f"report written to {report} — {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
