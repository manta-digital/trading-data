"""Two host helpers of the slice 227 cutover that later scripts still use: the
backup tier's env-file read (the restore drill) and the step requirement check
(the 234 cutover).
"""

from __future__ import annotations

from pathlib import Path
from typing import NoReturn

from cutover_common import Step, StepFailed, run

SCRIPTS = Path(__file__).resolve().parent


def env_value(env_file: Path, key: str) -> str:
    """The one env-file read the backup tier uses (deploy/lib/env_value.sh)."""
    lib = SCRIPTS.parent / "deploy" / "lib" / "env_value.sh"
    cmd = f'. "{lib}"; env_value "$1" "$2"'
    return run(["bash", "-c", cmd, "_", str(env_file), key]).stdout.strip()


def fail(step: Step, message: str) -> NoReturn:
    step.seen.append(f"FAILED: {message}")
    raise StepFailed(message)


def require(condition: bool, step: Step, message: str) -> None:
    if not condition:
        fail(step, message)
