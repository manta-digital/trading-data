"""What ``deploy/install-production.sh`` does to the service's environment file, and
which timers it enables (slice 180 D12).

The script itself is never run here: its parts are functions of
``deploy/lib/service_env.sh``, run against files in ``tmp_path``.
"""

from __future__ import annotations

import getpass
import grp
import os
import re
import stat
import subprocess
from pathlib import Path

import pytest

from manta_trading.config import REMOVED_SETTINGS

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "deploy" / "install-production.sh"
LIB = ROOT / "deploy" / "lib" / "service_env.sh"
ENV_EXAMPLE = ROOT / "deploy" / "manta-trading.env.example"
ME = getpass.getuser()
GROUP = grp.getgrgid(os.getgid()).gr_name

KEY, SECRET = "MT_ALPACA_API_KEY", "MT_ALPACA_API_SECRET"
JUDGE = "MT_POLYGON_API_KEY"
CHECKOUT = (
    f'OTHER=1\n{KEY}="secret-key-1"\n{SECRET}="secret-word-2"\n{JUDGE}=secret-3\n'
)
"""As an ``.env`` is written by hand: values in double quotes."""


def _bash(
    function: str, *args: str | Path, path: Path | None = None
) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    if path is not None:
        env["PATH"] = f"{path}:{env['PATH']}"
    return subprocess.run(
        ["bash", "-euo", "pipefail", "-c", f'. "{LIB}"; "$@"', "bash", function]
        + [str(arg) for arg in args],
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )


@pytest.fixture
def service(tmp_path: Path) -> Path:
    return tmp_path / "service.env"


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    path = tmp_path / ".env"
    path.write_text(CHECKOUT)
    return path


def _update(service: Path, checkout: Path) -> subprocess.CompletedProcess[str]:
    result = _bash("service_env_update", service, checkout, ME, GROUP)
    assert "secret-" not in result.stdout + result.stderr
    return result


# -- the provider keys -----------------------------------------------------------


def test_missing_keys_are_copied_and_named(service: Path, checkout: Path) -> None:
    service.write_text("A=1\n")
    result = _update(service, checkout)
    assert result.returncode == 0, result.stderr
    assert f"keys copied from {checkout}: {KEY} {SECRET} {JUDGE}" in result.stdout
    assert service.read_text() == (
        f"A=1\n{KEY}=secret-key-1\n{SECRET}=secret-word-2\n{JUDGE}=secret-3\n"
    )
    assert stat.S_IMODE(service.stat().st_mode) == 0o640


def test_a_key_with_a_value_keeps_it(service: Path, checkout: Path) -> None:
    service.write_text(f"{KEY}=own\nA=1\n")
    result = _update(service, checkout)
    assert f": {SECRET} {JUDGE}\n" in result.stdout
    assert service.read_text() == (
        f"{KEY}=own\nA=1\n{SECRET}=secret-word-2\n{JUDGE}=secret-3\n"
    )


def test_a_key_without_a_value_counts_as_missing(service: Path, checkout: Path) -> None:
    service.write_text(f"{KEY}=\nA=1\n{SECRET}=own\n{JUDGE}=own\n")
    assert _bash("service_env_missing", service, checkout).stdout == ""
    assert _update(service, checkout).returncode == 0
    assert service.read_text() == (
        f"{KEY}=secret-key-1\nA=1\n{SECRET}=own\n{JUDGE}=own\n"
    )


def test_a_key_in_neither_file_is_named_and_nothing_is_written(
    service: Path, checkout: Path
) -> None:
    checkout.write_text(f"{KEY}=secret-key-1\n{SECRET}=\n{JUDGE}=secret-3\n")
    body = "MT_MINUTE_FIRING_DAYS=Sat\n"
    service.write_text(body)
    found = _bash("service_env_missing", service, checkout)
    assert (found.returncode, found.stdout) == (0, f"{SECRET}\n")
    service.write_text(f"{KEY}=own\n{body}")
    result = _update(service, checkout)
    assert result.returncode == 1
    assert SECRET in result.stderr
    assert service.read_text() == f"{KEY}=own\n{body}"


def test_without_either_file_all_keys_are_missing(tmp_path: Path) -> None:
    found = _bash("service_env_missing", tmp_path / "a", tmp_path / "b")
    assert (found.returncode, found.stdout) == (0, f"{KEY}\n{SECRET}\n{JUDGE}\n")


# -- the settings that are gone ------------------------------------------------


def test_removed_settings_go_and_every_other_line_stays(
    service: Path, checkout: Path
) -> None:
    kept = [
        "# note about MT_MINUTE_PROVIDER=eodhd\n",
        "#MT_MINUTE_FIRING_DAYS=Sat\n",
        f"{KEY}=own\n",
        "URL=postgresql://u:a&b\\c|d@h/db\n",
        "\n",
        f"  {SECRET}_2=x  \n",
        f"{SECRET}=own\n",
        f"{JUDGE}=own\n",
        "MT_MINUTE_PROVIDER_2=y\n",
    ]
    lines = list(kept)
    lines.insert(2, "MT_MINUTE_FIRING_DAYS=Sat\n")
    lines.insert(5, "  MT_MINUTE_PROVIDER = eodhd\n")
    lines.append("MT_MINUTE_HISTORY_START=2020-01-01")
    service.write_text("".join(lines))
    result = _update(service, checkout)
    assert result.returncode == 0, result.stderr
    assert service.read_text() == "".join(kept)
    assert "keys copied from" in result.stdout and ": none\n" in result.stdout
    assert (
        "settings deleted: MT_MINUTE_FIRING_DAYS MT_MINUTE_PROVIDER"
        " MT_MINUTE_HISTORY_START\n"
    ) in result.stdout


def test_a_second_run_changes_nothing(service: Path, checkout: Path) -> None:
    service.write_text("A=1\nMT_MINUTE_FIRING_DAYS=Sat\n")
    _update(service, checkout)
    body = service.read_bytes()
    again = _update(service, checkout)
    assert service.read_bytes() == body
    assert "settings deleted: none\n" in again.stdout


def test_the_list_is_the_one_the_code_refuses() -> None:
    listed = subprocess.run(
        ["bash", "-c", f'. "{LIB}"; echo "${{SERVICE_ENV_REMOVED_KEYS[@]}}"'],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    assert sorted(listed) == sorted(REMOVED_SETTINGS)


def test_the_example_names_both_keys_without_a_value() -> None:
    lines = ENV_EXAMPLE.read_text(encoding="utf-8").splitlines()
    assert f"#{KEY}=" in lines and f"#{SECRET}=" in lines


# -- --enable-timer ------------------------------------------------------------


def _units() -> list[str]:
    block = re.search(
        r"^UNITS=\(\n(.*?)^\)", SCRIPT.read_text(), re.MULTILINE | re.DOTALL
    )
    assert block is not None
    lines = (line.strip() for line in block[1].splitlines())
    return [line for line in lines if line and not line.startswith("#")]


@pytest.mark.parametrize(
    ("name", "known"),
    [
        ("mt-minute-pass.timer", True),
        ("mt-health.timer", True),
        ("mt-minute-pass.service", False),
        ("mt-tick-pass.timer", False),
        ("*.timer", False),
        ("", False),
    ],
)
def test_only_a_timer_of_the_unit_list_is_known(name: str, known: bool) -> None:
    result = _bash("known_timer", name, *_units())
    assert (result.returncode == 0) is known


def _systemctl(tmp_path: Path, *, code: int = 0) -> tuple[Path, Path]:
    """A directory with a ``systemctl`` that only writes down how it was called."""
    log, directory = tmp_path / "calls", tmp_path / "bin"
    directory.mkdir()
    stub = directory / "systemctl"
    stub.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\nexit {code}\n')
    stub.chmod(0o755)
    return directory, log


def test_each_timer_is_enabled_and_started(tmp_path: Path) -> None:
    directory, log = _systemctl(tmp_path)
    timers = ("mt-minute-pass.timer", "mt-health.timer")
    result = _bash("enable_timers", *timers, path=directory)
    assert result.returncode == 0, result.stderr
    assert log.read_text() == "".join(f"enable --now {name}\n" for name in timers)


def test_no_timer_asked_for_calls_nothing(tmp_path: Path) -> None:
    directory, log = _systemctl(tmp_path)
    assert _bash("enable_timers", path=directory).returncode == 0
    assert not log.exists()


def test_a_timer_that_cannot_be_enabled_fails_the_install(tmp_path: Path) -> None:
    directory, _ = _systemctl(tmp_path, code=1)
    result = _bash("enable_timers", "mt-health.timer", path=directory)
    assert result.returncode == 1


def test_the_checks_come_before_the_first_change() -> None:
    script = SCRIPT.read_text(encoding="utf-8")
    first_change = script.index('step "Step 1/')
    for call in ("known_timer ", "service_env_missing "):
        assert script.index(call) < first_change
    reload_units = script.index("systemctl daemon-reload\n")
    assert script.index('enable_timers "') > reload_units
