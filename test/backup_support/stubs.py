"""Recording stubs for the backup shell scripts (slice 925).

A stub stands in for a tool on ``PATH``. It appends the arguments and ``PG*``
variables it was called with to one log shared by all stubs, then runs its own
bash body, so a test can assert on call order, on every ``argv`` and on what
reached libpq.
"""

from __future__ import annotations

import shlex
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Call:
    tool: str
    argv: tuple[str, ...]
    pg_env: dict[str, str]


class StubBin:
    """A directory of recording stubs and the log of their calls."""

    def __init__(self, root: Path) -> None:
        self.dir = root / "stub-bin"
        self.dir.mkdir(parents=True)
        self._log = root / "stub-calls"

    def add(self, name: str, body: str = "") -> None:
        """Stub ``name``; ``body`` is bash run after the call is recorded."""
        log = shlex.quote(str(self._log))
        # NUL-separated fields; an empty field ends the record.
        record = (
            "{\n"
            f"  printf 'tool=%s\\0' {shlex.quote(name)}\n"
            '  for arg in "$@"; do printf \'arg=%s\\0\' "$arg"; done\n'
            "  env -0 | grep -z '^PG' || true\n"
            "  printf '\\0'\n"
            f"}} >> {log}\n"
        )
        stub = self.dir / name
        stub.write_text(f"#!/usr/bin/env bash\n{record}{body}\n")
        stub.chmod(0o755)

    def path(self, inherited: str) -> str:
        """``PATH`` with the stubs ahead of ``inherited``."""
        return f"{self.dir}:{inherited}"

    def calls(self, tool: str | None = None) -> list[Call]:
        """Calls in the order they were made, of ``tool`` or of every stub."""
        if not self._log.exists():
            return []
        calls = [_parse(r) for r in self._log.read_text().split("\0\0") if r]
        return [c for c in calls if tool is None or c.tool == tool]


def _parse(record: str) -> Call:
    pairs = [field.partition("=") for field in record.split("\0") if field]
    return Call(
        tool=next(value for name, _, value in pairs if name == "tool"),
        argv=tuple(value for name, _, value in pairs if name == "arg"),
        pg_env={name: value for name, _, value in pairs if name.startswith("PG")},
    )
