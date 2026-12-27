"""What a release does to the timers and the passes (slice 180, D10)."""

from __future__ import annotations

import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest
from script_loader import load_script

upgrade = load_script("upgrade_production")
common = load_script("cutover_common")

MINUTE = "mt-minute-pass.service"
TIMERS = [timer for _, timer in upgrade.ACQUISITION_UNITS]
SUDOERS = Path(__file__).resolve().parents[2] / "deploy/sudoers.d/manta-ops"


class Host:
    """Units that are active, and every command that changed one."""

    def __init__(self, active: Sequence[str]) -> None:
        self.active = set(active)
        self.changes: list[str] = []
        self.fail_on = ""

    def run(self, cmd: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        if cmd[1] == "is-active":
            state = "active" if cmd[2] in self.active else "inactive"
            return subprocess.CompletedProcess(cmd, 0, f"{state}\n", "")
        command = " ".join(cmd)
        if command == self.fail_on:
            raise subprocess.CalledProcessError(1, cmd)
        assert kwargs["sudo"] is True
        self.changes.append(command)
        if cmd[1] == "stop":
            self.active.discard(cmd[-1])
        else:
            self.active.add(cmd[-1])
        return subprocess.CompletedProcess(cmd, 0, "", "")


@pytest.fixture
def host(monkeypatch: pytest.MonkeyPatch) -> Host:
    host = Host([*TIMERS, MINUTE])
    monkeypatch.setattr(common, "run", host.run)
    monkeypatch.setattr(upgrade, "run", host.run)
    return host


def test_a_running_minute_pass_is_stopped_and_started_after_the_timers(
    host: Host,
) -> None:
    held = upgrade.hold_timers()
    assert held == [TIMERS[0], MINUTE, *TIMERS[1:]]
    assert host.changes == [f"systemctl stop {unit}" for unit in held]

    host.changes.clear()
    upgrade.release_timers(held)
    assert host.changes == [
        *(f"systemctl start {timer}" for timer in TIMERS),
        f"systemctl start --no-block {MINUTE}",
    ]


def test_a_pass_that_does_not_run_is_neither_stopped_nor_started(host: Host) -> None:
    host.active.discard(MINUTE)
    held = upgrade.hold_timers()
    upgrade.release_timers(held)
    assert held == TIMERS
    assert not [command for command in host.changes if MINUTE in command]


def test_a_running_pass_without_its_timer_is_stopped_too(host: Host) -> None:
    host.active = {MINUTE}
    held = upgrade.hold_timers()
    assert held == [MINUTE]
    upgrade.release_timers(held)
    assert host.active == {MINUTE}


def test_other_passes_are_waited_for(
    host: Host, monkeypatch: pytest.MonkeyPatch
) -> None:
    waited: list[str] = []
    monkeypatch.setattr(upgrade, "wait_for_unit_to_end", waited.append)
    upgrade.hold_timers()
    assert waited == [service for service, _ in upgrade.ACQUISITION_UNITS[1:]]


def test_a_failure_in_the_middle_leaves_the_stopped_units_in_held(host: Host) -> None:
    host.fail_on = "systemctl stop mt-daily-pass.timer"
    held: list[str] = []
    with pytest.raises(subprocess.CalledProcessError):
        upgrade.hold_timers(held)
    assert held == [TIMERS[0], MINUTE]


@pytest.fixture
def release(host: Host, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Host:
    """``main`` on ``host``, with nothing installed and nothing pending."""
    monkeypatch.setattr(upgrade, "NOTES_DIR", tmp_path)
    monkeypatch.setattr(upgrade, "start_log", lambda path: path)
    monkeypatch.setattr(upgrade, "log_text", lambda text: None)
    monkeypatch.setattr(upgrade, "preflight", lambda ref: "c" * 40)
    monkeypatch.setattr(upgrade, "install", lambda ref, commit: "mt 9.9.9")
    monkeypatch.setattr(upgrade, "pending_migrations", lambda: {"minute": []})
    return host


def test_new_migrations_leave_the_pass_stopped_and_name_it(
    release: Host, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    pending = iter([{"minute": []}, {"minute": ["999_new"]}])
    monkeypatch.setattr(upgrade, "pending_migrations", lambda: next(pending))
    assert upgrade.main(["upgrade", "v9.9.9"]) == 1
    assert not release.active
    assert f"Left stopped: {TIMERS[0]}, {MINUTE}, " in capsys.readouterr().out


def test_a_release_that_fails_while_holding_starts_everything_again(
    release: Host,
) -> None:
    release.fail_on = "systemctl stop mt-daily-pass.timer"
    assert upgrade.main(["upgrade", "v9.9.9"]) == 1
    assert release.active == {*TIMERS, MINUTE}


def test_the_agent_may_run_the_commands_for_the_minute_pass(host: Host) -> None:
    allowed = SUDOERS.read_text(encoding="utf-8")
    upgrade.release_timers(upgrade.hold_timers())
    commands = [command for command in host.changes if "mt-minute-pass" in command]
    assert len(commands) == 4
    for command in commands:
        assert f"/usr/bin/{command}," in allowed
