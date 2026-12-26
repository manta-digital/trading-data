"""Stub harness for ``scripts/backup_health_cron.sh`` (slices 920, 924, 925).

The glue runs with ``check_backup_health.sh``, ``logger`` and the sampler's
``psql``, ``df`` and ``du`` stubbed on ``PATH``, so a test chooses what the
checker reports and what is sampled, and counts journal transitions, while the
growth file, the flag files and the log are written for real. Shared by the
writer's own tests and the 924 reader's writer-to-reader test.
"""

from __future__ import annotations

import os
import shlex
import subprocess
from dataclasses import dataclass
from pathlib import Path

from backup_support.stubs import StubBin

REPO_ROOT = Path(__file__).parents[2]
GLUE = REPO_ROOT / "scripts" / "backup_health_cron.sh"
CHECKER_PASS = "PASS growth: wal 24h 0.0 GiB"
CHECKER_FLAGS_OK = "FLAGS stale=0 growth=0"
STUB_PASSWORD = "stub-secret"
#: What the ``psql`` stub answers the sampler with: pg_wal folder size, database size.
SAMPLED_WAL_BYTES = 1000
SAMPLED_DB_BYTES = 2000


def echo_body(stdout_lines: list[str], rc: int = 0) -> str:
    """A stub body that prints the lines and exits ``rc``."""
    echoes = "".join(f"echo {shlex.quote(line)}\n" for line in stdout_lines)
    return f"{echoes}exit {rc}"


@dataclass
class GlueLayout:
    root: Path
    stubs: StubBin
    env_file: Path
    stale_flag: Path
    growth_flag: Path
    growth_file: Path
    log: Path
    journal: Path

    def stub_checker(self, lines: list[str], rc: int) -> None:
        self.stubs.add("check_backup_health.sh", echo_body(lines, rc))

    def run(self, *extra: str) -> subprocess.CompletedProcess[str]:
        args = [
            "--env-file", str(self.env_file),
            "--url-key", "MT_TIMESCALE_MAINTENANCE_URL",
            "--pgdata", str(self.root / "pgdata"),
            "--system-stamp", str(self.root / "system-stamp"),
            "--base-dir", str(self.root / "base"),
            "--backup-root", str(self.root),
            "--growth-file", str(self.growth_file),
            "--stale-flag", str(self.stale_flag),
            "--growth-flag", str(self.growth_flag),
            "--log", str(self.log),
            *extra,  # last, so a test's own --url-key wins
        ]  # fmt: skip
        env = dict(os.environ, PATH=self.stubs.path(os.environ["PATH"]))
        return subprocess.run(
            [str(GLUE), *args], capture_output=True, text=True, timeout=60, env=env
        )

    def journal_lines(self) -> list[str]:
        if not self.journal.exists():
            return []
        return self.journal.read_text().splitlines()

    def samples(self) -> list[list[str]]:
        """The growth file's rows, split into columns."""
        if not self.growth_file.exists():
            return []
        return [row.split("\t") for row in self.growth_file.read_text().splitlines()]


def make_glue(root: Path, *, growth_flag: str, stale_flag: str, log: str) -> GlueLayout:
    """Glue writing its flags, log and growth file under ``root``; all stubs pass.

    The harness's own files (stub bin, env file, journal) live in a sibling
    directory so ``root`` holds only what the glue writes.
    """
    harness = root.parent / f"{root.name}-harness"
    layout = GlueLayout(
        root=root,
        stubs=StubBin(harness),
        env_file=harness / "env",
        stale_flag=root / stale_flag,
        growth_flag=root / growth_flag,
        growth_file=root / "growth.tsv",
        log=root / log,
        journal=harness / "journal",
    )
    root.mkdir(exist_ok=True)
    layout.env_file.write_text(
        "MT_TIMESCALE_MAINTENANCE_URL="
        f'"postgresql://stub:{STUB_PASSWORD}@stub-host/stubdb"\n'
    )
    # logger(1) stub: append its message to a file so transitions can be counted.
    layout.stubs.add(
        "logger", f'shift 2\necho "$*" >> {shlex.quote(str(layout.journal))}'
    )
    layout.stubs.add(
        "psql",
        f'case "$*" in *pg_ls_waldir*) echo {SAMPLED_WAL_BYTES} ;; '
        f"*) echo {SAMPLED_DB_BYTES} ;; esac",
    )
    layout.stubs.add("df", echo_body(["Used", "5000"]))
    layout.stubs.add("du", "printf '100\\t%s\\n' \"$2\"")
    layout.stub_checker([CHECKER_PASS, CHECKER_FLAGS_OK], 0)
    return layout
