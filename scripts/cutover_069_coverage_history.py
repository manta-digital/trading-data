#!/usr/bin/env python3
"""Deploy a release carrying migration 069: old daily coverage heals itself.

    uv run python scripts/cutover_069_coverage_history.py <ref>

Run as the operator from the dev checkout root with the release checked out.
Every step is check-then-act; after a failure, fix the cause and re-run.

Steps
  1. preflight      ref exists here and on origin
  2. hold timers    stop each acquisition timer, then wait out its pass
  3. install        deploy/install-production.sh --ref <ref>
  4. migrate        minute to 069 (target verified)
  5. restart serve  mt-serve onto the new code
  6. verify         the history policy is scheduled and runs, then every
                    judged daily coverage window matches its source
  7. release timers started again, as found (skipped after a failed migrate)

The narration goes to project-documents/user/notes/; exit 0 only when every
check passed.
"""

from __future__ import annotations

import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import psycopg

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cutover_common import (  # noqa: E402
    NOTES_DIR,
    PRIMARY_URL_KEYS,
    SERVE_UNIT,
    CutoverError,
    checkout_value,
    install,
    log_text,
    migrate,
    preflight,
    restart_serve_if_active,
    run,
    say,
    start_log,
    unit_active,
)
from upgrade_production import hold_timers, release_timers  # noqa: E402

MIGRATION = ("minute", "069_daily_coverage_history_policy")

_HISTORY_JOB_SQL = """
    SELECT job_id, scheduled FROM timescaledb_information.jobs
    WHERE hypertable_name = 'daily_coverage'
      AND proc_name = 'policy_refresh_continuous_aggregate'
      AND config->>'start_offset' IS NULL
"""


def run_history_policy() -> None:
    url = checkout_value(Path(".env").read_text(), PRIMARY_URL_KEYS[0])
    with psycopg.connect(url, autocommit=True) as conn:
        rows = conn.execute(_HISTORY_JOB_SQL).fetchall()
        if len(rows) != 1 or not rows[0][1]:
            raise CutoverError(f"expected one scheduled history policy, got {rows}")
        started = datetime.now(UTC)
        conn.execute("CALL run_job(%s)", (rows[0][0],))
    seconds = (datetime.now(UTC) - started).total_seconds()
    print(f"    history policy (job {rows[0][0]}) ran in {seconds:.1f}s")


def verify_parity() -> None:
    command = "uv run mt data caggs rebuild-coverage --family daily --verify"
    result = run(command.split(), check=False)
    log_text((result.stdout or "") + (result.stderr or ""))
    if result.returncode != 0:
        raise CutoverError(f"daily coverage parity exited {result.returncode}")
    print("    every judged daily coverage window matches its source")


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[1].startswith("-"):
        print(__doc__)
        return 2
    ref = argv[1]
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    print(f"narration -> {start_log(NOTES_DIR / f'cutover-{ref}-{stamp}.log')}")

    held: list[str] = []
    release = True
    try:
        say(f"1/7 preflight — {ref}")
        commit = preflight(ref)

        say("2/7 hold the acquisition timers")
        hold_timers(held)  # fills ``held`` as each timer stops

        say(f"3/7 install {ref}")
        version = install(ref, commit)
        if ref.lstrip("v") not in version:
            raise CutoverError(f"installed mt reports {version!r}, expected {ref}")

        say("4/7 migrate")
        release = False  # a half-migrated host keeps its timers stopped
        migrate(*MIGRATION)
        release = True

        say(f"5/7 restart {SERVE_UNIT}")
        restart_serve_if_active()
        if not unit_active(SERVE_UNIT):
            raise CutoverError(f"{SERVE_UNIT} is not active after the restart")

        say("6/7 verify")
        run_history_policy()
        verify_parity()
    except (
        CutoverError,
        subprocess.CalledProcessError,
        OSError,
        psycopg.Error,
    ) as exc:
        say(f"FAILED: {exc}")
        if not release:
            say(f"timers left stopped after a failed migrate: {held}")
        return 1
    finally:
        if release:
            say("7/7 release the timers")
            release_timers(held)

    say(f"PASS — production is at {ref} ({commit[:12]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
