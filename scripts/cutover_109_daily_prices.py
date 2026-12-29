#!/usr/bin/env python3
"""Put the release with migrations 076 and 077 into production.

    uv run python scripts/cutover_109_daily_prices.py <release-tag>

076 adds jobs that refresh old weekly, monthly and quarterly bars (issue #109).
077 has the minute pass load the sessions again whose closing auctions were missing
(issue #88); it does so by itself after its next start. Run as the operator from the dev checkout root with the release checked out. Every step is
check-then-act; after a failure, fix the cause and run it again.

Steps
  1. preflight      ref exists here and on origin
  2. hold timers    stop each acquisition timer, then end or wait out its pass
  3. install        deploy/install-production.sh --ref <ref>
  4. migrate        minute to 077 (target verified)
  5. restart serve  mt-serve onto the new code
  6. verify         mt data health calls the three rounds and rollups OK
  7. release timers started again, as found, also after a failure: no pass
                    needs either migration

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

MINUTE_MIGRATION = ("minute", "077_reload_sessions_missing_auctions")
CHECKS = (
    "splits",
    "dividends",
    "daily prices",
    "cagg daily_weekly_ohlcv",
    "cagg daily_monthly_ohlcv",
    "cagg daily_quarterly_ohlcv",
)


def read_checks(health: str) -> list[str]:
    """The health lines of ``CHECKS``; an error unless each says OK."""
    lines: list[str] = []
    for check in CHECKS:
        line = re.search(rf"^(\w+)\s+{check}\s.*$", health, re.MULTILINE)
        if line is None:
            raise CutoverError(f"mt data health has no line for {check}")
        if line[1] != "OK":
            raise CutoverError(line[0])
        lines.append(line[0])
    return lines


def verify() -> None:
    # Its exit code is about every check, and others may fail for their own reasons.
    result = run(["mt-run", "data", "health"], sudo=True, check=False)
    log_text(result.stdout or "")
    log_text(result.stderr or "")
    for line in read_checks(result.stdout or ""):
        print(f"    {line}")


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[1].startswith("-"):
        print(__doc__)
        return 2
    ref = argv[1]
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    log = start_log(NOTES_DIR / f"cutover-{ref}-{stamp}.log")
    print(f"narration -> {log}")

    held: list[str] = []
    try:
        say(f"1/7 preflight — {ref}")
        commit = preflight(ref)
        say("2/7 hold the acquisition timers")
        hold_timers(held)
        say(f"3/7 install {ref}")
        install(ref, commit)
        say("4/7 migrate")
        migrate(*MINUTE_MIGRATION)
        say("5/7 restart mt-serve")
        restart_serve_if_active()
        wait_for_serve()
        say("6/7 verify")
        verify()
    except (CutoverError, subprocess.CalledProcessError, OSError) as exc:
        say(f"FAILED: {exc}")
        return 1
    finally:
        say("7/7 release the timers")
        release_timers(held)

    say(f"PASS — production is at {ref} ({commit[:12]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
