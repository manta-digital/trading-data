#!/usr/bin/env python3
"""Put the release with migration 075 into production (issue #103).

    uv run python scripts/cutover_103_quarterly_window.py <release-tag>

075 widens the window of the job that refreshes the quarterly bars. Run as the
operator from the dev checkout root with the release checked out. Every step is
check-then-act; after a failure, fix the cause and run it again.

Steps
  1. preflight      ref exists here and on origin
  2. hold timers    stop each acquisition timer, then end or wait out its pass
  3. install        deploy/install-production.sh --ref <ref>
  4. migrate        minute to 075 (target verified)
  5. restart serve  mt-serve onto the new code
  6. verify         mt data health calls the quarterly bars OK
  7. release timers started again, as found (skipped after a failed migrate;
                    a rerun after the fix releases them)

The narration goes to project-documents/user/notes/; exit 0 only on a pass.
"""

from __future__ import annotations

import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cutover_common import (  # noqa: E402
    NOTES_DIR,
    CutoverError,
    install,
    log_text,
    migrate,
    preflight,
    restart_serve_if_active,
    run,
    say,
    start_log,
    wait_for_serve,
)
from upgrade_production import hold_timers, release_timers  # noqa: E402

MINUTE_MIGRATION = ("minute", "075_daily_quarterly_refresh_window")
QUARTERLY_CHECK = "cagg daily_quarterly_ohlcv"


def check_quarterly(health: str) -> str:
    """The health line of the quarterly bars; an error unless it says OK."""
    line = re.search(rf"^(\w+)\s+{QUARTERLY_CHECK}\b.*$", health, re.MULTILINE)
    if line is None:
        raise CutoverError(f"mt data health has no line for {QUARTERLY_CHECK}")
    if line[1] != "OK":
        raise CutoverError(line[0])
    return line[0]


def verify() -> None:
    # Its exit code is about every check, and others may fail for their own reasons.
    result = run(["mt-run", "data", "health"], sudo=True, check=False)
    log_text(result.stdout or "")
    log_text(result.stderr or "")
    print(f"    {check_quarterly(result.stdout or '')}")


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[1].startswith("-"):
        print(__doc__)
        return 2
    ref = argv[1]
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    log = start_log(NOTES_DIR / f"cutover-{ref}-{stamp}.log")
    print(f"narration -> {log}")

    held: list[str] = []
    release = True
    try:
        say(f"1/7 preflight — {ref}")
        commit = preflight(ref)
        say("2/7 hold the acquisition timers")
        hold_timers(held)
        say(f"3/7 install {ref}")
        install(ref, commit)
        say("4/7 migrate")
        release = False  # a half-migrated host keeps its timers stopped
        migrate(*MINUTE_MIGRATION)
        release = True
        say("5/7 restart mt-serve")
        restart_serve_if_active()
        wait_for_serve()
        say("6/7 verify")
        verify()
    except (CutoverError, subprocess.CalledProcessError, OSError) as exc:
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
