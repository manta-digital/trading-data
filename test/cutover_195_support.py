"""A host for the cutovers of slice 195: systemd, the installer and the notes."""

from __future__ import annotations

import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from script_loader import load_script

common: Any = load_script("cutover_195_common")
_host_modules: tuple[Any, ...] = tuple(
    load_script(name)
    for name in (
        "cutover_common",
        "upgrade_production",
        "cutover_180_alpaca_minutes",
        "cutover_179_minute_restore",
    )
)

COMMIT, PREVIOUS = "abc123def456", "0123456789ab"
TAG, PREVIOUS_TAG = "v0.40.0", "v0.39.0"
DAILY, KALSHI = "mt-daily-pass.timer", "mt-kalshi-pass.timer"
HEALTH, ACCOUNTING = "mt-health.timer", "mt-accounting-pass.timer"
HOLD = [f"stop {timer}" for timer in (DAILY, KALSHI, HEALTH)]
RELEASE = [f"start {timer}" for timer in (DAILY, KALSHI, HEALTH)]


class Killed(BaseException):
    """The process ends here."""


class Host:
    """Three timers run; ``ACCOUNTING`` is disabled. Records what changes the host."""

    def __init__(self, root: Path) -> None:
        self.notes = root / "notes"
        self.backups = root / "backup"
        self.events: list[str] = []
        self.enabled = {DAILY, KALSHI, HEALTH}
        self.active = {DAILY, KALSHI, HEALTH}
        self.installed = PREVIOUS
        self.failing: dict[str, BaseException] = {}
        """Event to the error it raises, once."""
        self.stamps = [f"20270101T0000{second:02}Z" for second in range(60)]

    def event(self, name: str) -> None:
        self.events.append(name)
        if name in self.failing:
            raise self.failing.pop(name)

    def run(self, cmd: list[str], **_: Any) -> subprocess.CompletedProcess[str]:
        assert cmd[0] == "systemctl", cmd
        verb, unit = cmd[1], cmd[-1]
        if verb == "is-active":
            state = "active" if unit in self.active else "inactive"
            return subprocess.CompletedProcess(cmd, 0, f"{state}\n", "")
        if verb == "is-enabled":
            state = "enabled" if unit in self.enabled else "disabled"
            return subprocess.CompletedProcess(cmd, 0, f"{state}\n", "")
        self.event(" ".join(cmd[1:]))
        change = self.active.discard if verb == "stop" else self.active.add
        change(unit)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    def install(self, ref: str, commit: str, *_options: str) -> str:
        self.event(f"install {ref}")
        self.installed = commit
        return ref

    def check_target(self, run: Any, _step: Any) -> None:
        self.event("check")
        run.commit = COMMIT if run.ref == TAG else PREVIOUS

    def next_stamp(self) -> str:
        return self.stamps.pop(0)

    def report(self, name: str) -> str:
        return str(max(self.notes.glob(f"*-195-{name}-cutover.md")).read_text())

    def kill(self) -> None:
        """Leave the host as a killed run does: its timers stay stopped."""
        self.active.clear()


def patch_host(root: Path, monkeypatch: pytest.MonkeyPatch) -> Host:
    """Replace every call to the host in the shared modules."""
    host = Host(root)
    host.notes.mkdir()
    for module in _host_modules:
        monkeypatch.setattr(module, "run", host.run)
    for name, stand_in in {
        "NOTES_DIR": host.notes,
        "BACKUPS": host.backups,
        "new_stamp": host.next_stamp,
        "check_target": host.check_target,
        "install": host.install,
        "_installed_commit": lambda: host.installed,
        "restart_serve_if_active": lambda: host.event("restart serve"),
        "wait_for_serve": lambda: host.event("serve answers"),
    }.items():
        monkeypatch.setattr(common, name, stand_in)
    return host


def run_killed_after(
    cut: Any,
    host: Host,
    monkeypatch: pytest.MonkeyPatch,
    steps: str,
    title: str,
    *args: str,
) -> None:
    """Run the script ``cut`` and kill it when the step ``title`` is done."""

    def then_die(action: Callable[..., None]) -> Callable[..., None]:
        def act(run: Any, step: Any) -> None:
            action(run, step)
            raise Killed

        return act

    whole = getattr(cut, steps)
    with monkeypatch.context() as patch:
        patch.setattr(
            cut,
            steps,
            [(name, then_die(one) if name == title else one) for name, one in whole],
        )
        with pytest.raises(Killed):
            cut.main(list(args))
    # A killed process writes no report and starts no timer.
    max(host.notes.glob("*-cutover.md")).unlink()
    host.kill()
