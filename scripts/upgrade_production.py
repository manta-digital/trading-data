#!/usr/bin/env python3
"""Upgrade production to a release that needs no migration.

    uv run python scripts/upgrade_production.py v0.19.0

For a code-only release: no new migration for the production database and
no new unit to enable. A release that needs either still gets its own cutover
script (see ``cutover_922_overview.py``). This script compares pending
migrations before and after the install, and if any are new it stops without
restarting anything.

Run it as the operator from the dev checkout root, with the release checked
out, so the track list comes from the release being installed. Every step is
check-then-act; after a failure, fix the cause and re-run.

Steps
  1. preflight      ref exists here and on origin
  2. hold timers    stop each acquisition timer, then wait out its pass, or
                    stop the minute pass, which can run for days and goes on
                    where it was; record pending migrations under the
                    installed code
  3. install        deploy/install-production.sh --ref <ref>; /opt at the
                    ref's commit, installed mt reports the ref's version
  4. migrations     no primary-database track has a pending id that was not
                    pending before the install; otherwise stop, timers held
  5. restart serve  mt-serve onto the new code
  6. verify         mt data overview exits 0 through the production binary
  7. release timers and a stopped minute pass started again, as found (skipped
                    if step 4 stopped)

The report goes to project-documents/user/notes/; exit 0 only when every
check passed.
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cutover_common import (  # noqa: E402
    NOTES_DIR,
    SERVE_UNIT,
    CutoverError,
    install,
    log_text,
    out,
    preflight,
    restart_serve_if_active,
    run,
    say,
    start_log,
    stop_unit,
    unit_active,
    wait_for_unit_to_end,
)

from manta_trading.market.schema.databases import Database  # noqa: E402
from manta_trading.market.schema.migrations import TRACK_REGISTRY  # noqa: E402

ACQUISITION_UNITS = (
    ("mt-minute-pass.service", "mt-minute-pass.timer"),
    ("mt-daily-pass.service", "mt-daily-pass.timer"),
    ("mt-kalshi-pass.service", "mt-kalshi-pass.timer"),
    ("mt-health.service", "mt-health.timer"),
    ("mt-accounting-pass.service", "mt-accounting-pass.timer"),
)
"""Held for the install: a pass must not start while the venv is rebuilt."""

STOPPED_SERVICES = frozenset({"mt-minute-pass.service"})
"""Passes a release stops instead of waiting for them. The minute pass can run for
days while it fetches the history, and goes on with the batches already staged."""

PRIMARY_TRACKS = tuple(
    name for name, spec in TRACK_REGISTRY.items() if spec.database is Database.PRIMARY
)


def hold_timers(held: list[str] | None = None) -> list[str]:
    """Stop each active timer first, then end its pass; return the units held.

    A running pass is waited for, unless it is one of :data:`STOPPED_SERVICES`: that
    one is stopped and held as well. A caller that must release what was stopped
    even when this fails part-way passes its own ``held`` list, which gets each unit
    as it stops.
    """
    held = [] if held is None else held
    for service, timer in ACQUISITION_UNITS:
        if unit_active(timer):
            run(["systemctl", "stop", timer], sudo=True)
            held.append(timer)
            print(f"    {timer} stopped for the upgrade")
        else:
            print(f"    {timer} was not active — leaving it as found")
        if service in STOPPED_SERVICES and unit_active(service):
            stop_unit(service)
            held.append(service)
            print(f"    {service} stopped for the upgrade; it is started again after")
        else:
            wait_for_unit_to_end(service)
    return held


def release_timers(held: list[str]) -> None:
    """Start the held timers, then the passes that were stopped.

    A pass is started without waiting for its end, which can be days away.
    """
    services = [unit for unit in held if unit in STOPPED_SERVICES]
    for timer in (unit for unit in held if unit not in STOPPED_SERVICES):
        run(["systemctl", "start", timer], sudo=True, check=False)
        print(f"    {timer} started again (Persistent=true may fire at once)")
    for service in services:
        run(["systemctl", "start", "--no-block", service], sudo=True, check=False)
        print(f"    {service} started again")


def pending_migrations() -> dict[str, list[str]]:
    """Pending ids per primary track, read through the production front door."""
    pending: dict[str, list[str]] = {}
    for track in PRIMARY_TRACKS:
        raw = out(
            ["mt-run", "data", "migrate", "status", "--track", track, "--json"],
            sudo=True,
        )
        payload = json.loads(raw)
        if not payload.get("connected"):
            raise CutoverError(f"migrate status ({track}): {payload.get('error')}")
        pending[track] = [entry["id"] for entry in payload["pending"]]
    return pending


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    ref = argv[1]
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    log = start_log(NOTES_DIR / f"upgrade-{ref}-{stamp}.log")
    print(f"narration -> {log}")

    held: list[str] = []
    release = True
    try:
        say(f"1/7 preflight — {ref}")
        commit = preflight(ref)

        say("2/7 hold the acquisition timers and end the passes")
        hold_timers(held)

        # Baseline from the code still installed: the legacy `daily` track
        # (MarketDB-era; its tables came in through minute 036) has always
        # shown 002-004 pending on the primary. Only new pending ids block.
        before = pending_migrations()

        say(f"3/7 install {ref}")
        version = install(ref, commit)
        if ref.lstrip("v") not in version:
            raise CutoverError(f"installed mt reports {version!r}, expected {ref}")

        say("4/7 newly pending migrations on the primary database")
        after = pending_migrations()
        new = {
            track: [m for m in ids if m not in before.get(track, [])]
            for track, ids in after.items()
        }
        if any(new.values()):
            release = False
            raise CutoverError(
                f"newly pending migrations {new}: this release needs a cutover "
                f"script. Left stopped: {', '.join(held) or 'nothing'}"
            )
        print(f"    none new; unchanged since before the install: {before}")

        say(f"5/7 restart {SERVE_UNIT}")
        restart_serve_if_active()
        if not unit_active(SERVE_UNIT):
            raise CutoverError(f"{SERVE_UNIT} is not active after the restart")

        say("6/7 verify")
        result = run(["mt-run", "data", "overview"], sudo=True, check=False)
        log_text(result.stdout or "")
        if result.returncode != 0:
            log_text(result.stderr or "")
            raise CutoverError(f"mt data overview exited {result.returncode}")
        print("    mt data overview renders")
    except (CutoverError, subprocess.CalledProcessError) as exc:
        say(f"FAILED: {exc}")
        return 1
    finally:
        if release:
            say("7/7 release the timers")
            release_timers(held)

    say(f"PASS — production is at {ref} ({commit[:12]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
