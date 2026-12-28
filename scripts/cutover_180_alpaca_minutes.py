#!/usr/bin/env python
"""Release slice 180 and start the minute pass from Alpaca's trades, in one command.

    uv run python scripts/cutover_180_alpaca_minutes.py <ref>

Run as ``manta`` from the dev checkout root, with the checkout at ``<ref>``. Each
step looks at the host or the data to see what is left to do, so after a failure or
a kill the same command continues where the last run stopped.

Steps
  1. check      the ref is on origin; slice 179's cutover passed; the checkout's
                ``.env`` holds both Alpaca keys and none of the settings this
                release removes; the maintenance URL is production; Alpaca answers.
                Then the health checks that pass now are written down, once.
  2. hold       the acquisition timers are stopped, running passes waited out, and
                a running minute pass is stopped
  3. install    ``install-production.sh``; skipped when already at the ref
  4. migrate    074, the ledger and the staging tables
  5. serve      mt-serve restarted; then the timers are released, also after a
                failure: the other passes do not need 074
  6. timer      the minute timer enabled by the installer, and the pass started
  7. wait       once a minute, until every due session from 2026-12-07 on is loaded
                and the first history week is finished, with their rollups
  8. verify     the loaded sessions, the rollups, the API, the timer and health

The script holds nothing during steps 7 and 8: the pass goes on without it, and
replaces the rest of the history on its own. A report of the steps is written to
``project-documents/user/notes/`` however the run ends.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import subprocess
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

SCRIPTS = Path(__file__).resolve().parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import cutover_179_checks as checks_179  # noqa: E402
import cutover_179_minute_restore as cut_179  # noqa: E402
import cutover_180_checks as checks  # noqa: E402
import cutover_180_wait as wait  # noqa: E402
import httpx  # noqa: E402
import minute_restore as restore  # noqa: E402
from cutover_172_eligible_rollups import (  # noqa: E402
    Context,
    Step,
    StepFailed,
    _installed_commit,
    _maintenance_url,
    _mt,
    run_steps,
)
from cutover_176_symbol_list import _health_output, _http_json  # noqa: E402
from cutover_179_report import cutover_note  # noqa: E402
from cutover_common import (  # noqa: E402
    ENV_FILE,
    INSTALL_DIR,
    NOTES_DIR,
    CutoverError,
    env_value,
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
)
from upgrade_production import (  # noqa: E402
    ACQUISITION_UNITS,
    hold_timers,
    release_timers,
)

from manta_trading.cli.commands.health_minute_loads import (  # noqa: E402
    MINUTE_LOADS_CHECK,
)
from manta_trading.config import (  # noqa: E402
    REMOVED_SETTINGS,
    RemovedSettingError,
    reject_removed_settings,
)
from manta_trading.data.historical_minute.alpaca_trades import (  # noqa: E402
    AlpacaKeyRefusedError,
    AlpacaTradesError,
    TradesBySymbol,
    build_trades_client,
)

TITLE = "Slice 180 cutover: minute bars from Alpaca trades"
MIGRATION_TRACK = "minute"
MIGRATION_ID = "074_minute_session_loads"
CHECKOUT_ENV = Path(".env")
KEYS = ("MT_ALPACA_API_KEY", "MT_ALPACA_API_SECRET")
HEALTH_BASELINE = "180-health-baseline.json"
MINUTE_SERVICE, MINUTE_TIMER = "mt-minute-pass.service", "mt-minute-pass.timer"

#: One minute of one large stock: the request that shows Alpaca answers.
ASKED_SYMBOL = "AAPL"
ASKED_FROM = datetime(2026, 12, 8, 15, 0, tzinfo=UTC)

_VERDICT_179 = re.compile(r"^Release .*: (?P<verdict>PASS|FAIL)\.\s*$", re.MULTILINE)


@dataclass
class LoadContext(Context):
    """What the steps hand on to each other."""

    held: list[str] = field(default_factory=list)
    """Units the hold step stopped, to be started again."""
    pass_started: datetime = datetime.max.replace(tzinfo=UTC)
    """When this run asked for the pass. Set by the timer step."""


# --- host seams (every one is patched in the unit test) -----------------------


def _production_env() -> str:
    return out(["cat", str(ENV_FILE)], sudo=True)


def _timer_enabled(timer: str) -> bool:
    return cut_179._timer_enabled(timer)


def _timer_calendar(timer: str) -> str:
    return out(["systemctl", "show", timer, "-p", "TimersCalendar", "--value"])


def _start(*command: str) -> None:
    run(["systemctl", "start", *command], sudo=True)


def _ask_alpaca(api_key: str, api_secret: str) -> int:
    """The trades Alpaca returns for :data:`ASKED_SYMBOL`."""
    trades = 0

    def count(page: TradesBySymbol) -> None:
        nonlocal trades
        trades += sum(len(of_symbol) for of_symbol in page.values())

    client = build_trades_client(api_key, api_secret)
    end = ASKED_FROM + timedelta(minutes=1)
    asyncio.run(
        client.fetch_batch(
            [ASKED_SYMBOL], ASKED_FROM, end, on_page=count, should_continue=lambda: True
        )
    )
    return trades


def _read_progress() -> wait.Progress:
    with restore.connect(_maintenance_url(), read_only=True) as conn:
        return wait.read_progress(conn, datetime.now(UTC))


# --- timers -------------------------------------------------------------------


def release_all(held: list[str]) -> bool:
    """Start what this run stopped, then every enabled timer that is not active: a
    killed run leaves them stopped. One that is meant to stay off is disabled."""
    release_timers(held)
    released = True
    for _, timer in ACQUISITION_UNITS:
        try:
            if _timer_enabled(timer) and not unit_active(timer):
                _start(timer)
                say(f"  {timer} started; an earlier run left it stopped")
        except (subprocess.SubprocessError, OSError) as exc:
            # The others still get started; the exit code carries the failure.
            say(f"FAIL: {timer} could not be started: {exc}")
            released = False
    return released


# --- the release --------------------------------------------------------------


def require_restored_history(notes: Path) -> str:
    """Slice 179's newest cutover report says it passed."""
    # Their names begin with the time, so the last name is the newest.
    reports = sorted(notes.glob("*-179-cutover.md"))
    if not reports:
        raise StepFailed(
            f"no report of slice 179's cutover in {notes}; run"
            " scripts/cutover_179_minute_restore.py first"
        )
    verdict = _VERDICT_179.search(reports[-1].read_text())
    if verdict is None or verdict["verdict"] != "PASS":
        raise StepFailed(f"slice 179's cutover did not pass; see {reports[-1]}")
    return f"slice 179's cutover passed ({reports[-1].name})"


def _value_or_empty(text: str, key: str) -> str:
    try:
        return env_value(text, key)
    except CutoverError:
        # Not in the file, which the callers judge.
        return ""


def require_alpaca(checkout_env: str, production_env: str) -> str:
    """Both keys are there, and Alpaca answers to the ones the pass will use: the
    installer leaves a key that already has a value in the service's file."""
    missing = [key for key in KEYS if not _value_or_empty(checkout_env, key)]
    if missing:
        raise StepFailed(f"{', '.join(missing)} has no value in {CHECKOUT_ENV}")
    used = [
        _value_or_empty(production_env, key) or env_value(checkout_env, key)
        for key in KEYS
    ]
    try:
        trades = _ask_alpaca(*used)
    except (AlpacaKeyRefusedError, AlpacaTradesError, httpx.HTTPError) as exc:
        raise StepFailed(f"Alpaca: {type(exc).__name__}: {exc}") from exc
    if not trades:
        raise StepFailed(f"Alpaca has no trades of {ASKED_SYMBOL} at {ASKED_FROM}")
    return f"Alpaca answers with {trades:,} trades"


def step_check(ctx: LoadContext, step: Step) -> None:
    ctx.commit = preflight(ctx.ref)
    step.note(f"{ctx.ref} = {ctx.commit[:12]}, on origin")
    step.note(require_restored_history(NOTES_DIR))
    try:
        reject_removed_settings(CHECKOUT_ENV)
    except RemovedSettingError as exc:
        raise StepFailed(str(exc)) from exc
    checkout_env, production_env = CHECKOUT_ENV.read_text(), _production_env()
    database = verify_migrate_target(checkout_env, production_env)
    step.note(f"the maintenance URL is the production database ({database})")
    step.note(require_alpaca(checkout_env, production_env))
    step.note(cut_179.keep_health_baseline(HEALTH_BASELINE))


def step_hold(ctx: LoadContext, step: Step) -> None:
    hold_timers(ctx.held)
    step.note(f"stopped {', '.join(ctx.held) or 'nothing'}; no pass is running")


def _is_installed(commit: str) -> bool:
    """The checkout is at the commit and the installer got past it: it changes the
    environment file after the checkout, and may have been stopped in between."""
    if _installed_commit() != commit:
        return False
    text = _production_env()
    return all(_value_or_empty(text, key) for key in KEYS) and not any(
        _value_or_empty(text, key) for key in REMOVED_SETTINGS
    )


def step_install(ctx: LoadContext, step: Step) -> None:
    if _is_installed(ctx.commit):
        step.note(f"{INSTALL_DIR} already at {ctx.commit[:12]}")
        return
    step.note(install(ctx.ref, ctx.commit))


def step_migrate(ctx: LoadContext, step: Step) -> None:
    migrate(MIGRATION_TRACK, MIGRATION_ID)
    step.note(f"{MIGRATION_ID} applied")


def step_serve(ctx: LoadContext, step: Step) -> None:
    # Always: a run that stopped after the install left mt-serve on the old code.
    restart_serve_if_active()
    wait_for_serve()
    step.note("mt-serve answers")


# --- the first loads ----------------------------------------------------------


def step_timer(ctx: LoadContext, step: Step) -> None:
    if _timer_enabled(MINUTE_TIMER):
        step.note(f"{MINUTE_TIMER} is enabled already")
    else:
        install(ctx.ref, ctx.commit, "--enable-timer", MINUTE_TIMER)
        step.note(f"{MINUTE_TIMER} enabled")
    ctx.pass_started = datetime.now(UTC)
    # Does nothing to a pass that is running.
    _start("--no-block", MINUTE_SERVICE)
    step.note(f"{MINUTE_SERVICE} started, or running already")


def step_wait(ctx: LoadContext, step: Step) -> None:
    wait.wait_for_loads(
        _read_progress,
        ctx.pass_started,
        say=lambda line: say(f"  {line}"),
        clock=lambda: datetime.now(UTC),
        sleep=time.sleep,
    )
    step.note("the due sessions and the first history week are finished")


def step_verify(ctx: LoadContext, step: Step) -> None:
    try:
        checks_179.run_checks(_checks(step), step.note)
    except checks.CheckFailed as exc:
        raise StepFailed(str(exc)) from exc


def _checks(step: Step) -> list[tuple[str, checks_179.Check]]:
    now = datetime.now(UTC)
    return [
        ("loads", lambda: _with_production(lambda c: checks.check_loads(c, now))),
        ("gap rows", lambda: _with_production(checks.check_gap_rows)),
        ("volume", lambda: _with_production(lambda c: checks.check_volume(c, now))),
        ("hourly volume", lambda: _with_production(checks.check_hourly_volume)),
        (
            "rollups",
            lambda: checks_179.check_rollups(_mt, lambda v: cut_179._repair(step, v)),
        ),
        ("coverage", lambda: checks_179.check_coverage(_mt)),
        ("API", lambda: checks.check_api(_http_json)),
        ("timer", _check_timer),
        ("health", _check_health),
    ]


def _with_production(check: Callable[[Any], str]) -> str:
    with restore.connect(_maintenance_url(), read_only=True) as conn:
        return check(conn)


def _check_timer() -> str:
    return checks.check_timer(
        _timer_enabled(MINUTE_TIMER), _timer_calendar(MINUTE_TIMER)
    )


def _check_health() -> str:
    baseline = json.loads((NOTES_DIR / HEALTH_BASELINE).read_text())
    return checks_179.judge_health([*baseline, MINUTE_LOADS_CHECK], _health_output())


Action = Callable[[LoadContext, Step], None]
RELEASE_STEPS: list[tuple[str, Action]] = [
    ("check", step_check),
    ("hold", step_hold),
    ("install", step_install),
    ("migrate", step_migrate),
    ("serve", step_serve),
]
LOAD_STEPS: list[tuple[str, Action]] = [
    ("timer", step_timer),
    ("wait", step_wait),
    ("verify", step_verify),
]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("ref", help="the release to install (a tag on origin)")
    args = parser.parse_args(argv)
    started = datetime.now().astimezone()
    stamp = started.strftime("%Y-%m-%d-%H%M%S")
    start_log(NOTES_DIR / f"{stamp}-180-cutover.log")
    ctx = LoadContext(ref=args.ref)
    steps: list[Step] = []
    ok = False
    try:
        released = False
        try:
            released = run_steps(ctx, RELEASE_STEPS, steps)  # type: ignore[arg-type]
        finally:
            # Also after an unexpected error or Ctrl-C.
            released = release_all(ctx.held) and released
        ok = released and run_steps(ctx, LOAD_STEPS, steps)  # type: ignore[arg-type]
    finally:
        note = NOTES_DIR / f"{stamp}-180-cutover.md"
        note.write_text(
            cutover_note(ctx.ref, ctx.commit, ok, steps, started.date(), TITLE)
        )
        say(f"report written to {note}")
    say("PASS" if ok else "FAIL; run the same command again to continue")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
