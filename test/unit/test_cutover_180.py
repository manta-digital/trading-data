"""The cutover to Alpaca's minutes (slice 180), every host seam patched. The wait
and the checks have their own test files."""

from __future__ import annotations

import json
import subprocess
from collections.abc import Callable, Iterator
from datetime import date
from pathlib import Path
from typing import Any

import httpx
import pytest
from script_loader import load_script

from manta_trading.constants import MINUTE_PASS_FIRING_TIMES_UTC
from manta_trading.data.historical_minute.alpaca_trades import AlpacaKeyRefusedError

cut: Any = load_script("cutover_180_alpaca_minutes")
checks: Any = load_script("cutover_180_checks")
common: Any = load_script("cutover_common")
upgrade: Any = load_script("upgrade_production")

COMMIT = "abc123def456"
SERVICE, MINUTE = cut.MINUTE_SERVICE, cut.MINUTE_TIMER
DAILY, KALSHI = "mt-daily-pass.timer", "mt-kalshi-pass.timer"
HEALTH, ACCOUNTING = "mt-health.timer", "mt-accounting-pass.timer"
SECRETS = ("secret-key-1", "secret-word-2", "secret-db-3", "secret-old-4")
CHECKOUT = (
    f'MT_ALPACA_API_KEY="{SECRETS[0]}"\nMT_ALPACA_API_SECRET="{SECRETS[1]}"\n'
    f"MT_TIMESCALE_MAINTENANCE_URL=postgresql://o:{SECRETS[2]}@localhost/trading\n"
)
PRODUCTION = (
    f"MT_TIMESCALE_DB_URL=postgresql://a:{SECRETS[2]}@localhost/trading\n"
    "MT_MINUTE_FIRING_DAYS=Sat\n"
)
START_PASS = f"start --no-block {SERVICE}"


class Host:
    """The host as the script sees it. Records what changes it, in order."""

    def __init__(self, root: Path) -> None:
        self.notes = root / "notes"
        self.notes.mkdir()
        self.env = root / ".env"
        self.env.write_text(CHECKOUT)
        self.production_env = PRODUCTION
        self.write_179("2026-12-30-010203", ok=True)
        self.events: list[str] = []
        self.enabled = {DAILY, KALSHI, HEALTH}
        self.active = {DAILY, KALSHI, HEALTH}
        self.installed = "older"
        self.asked: list[tuple[str, str]] = []
        self.trades: int | Exception = 500
        self.failing: dict[str, BaseException] = {}
        """Event to the error it raises."""

    def write_179(self, stamp: str, *, ok: bool) -> None:
        step = cut.Step("verify", "PASS" if ok else "FAIL")
        text = cut.cutover_note("v0.33.0", COMMIT, ok, [step], date(2026, 12, 30))
        (self.notes / f"{stamp}-179-cutover.md").write_text(text)

    def event(self, name: str) -> None:
        self.events.append(name)
        if name in self.failing:
            raise self.failing[name]

    # -- seams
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

    def install(self, _ref: str, commit: str, *options: str) -> str:
        self.event(" ".join(("install", *options)))
        self.installed = commit
        self.production_env = (
            f"{PRODUCTION.splitlines()[0]}\n"
            f"MT_ALPACA_API_KEY={SECRETS[0]}\nMT_ALPACA_API_SECRET={SECRETS[1]}\n"
        )
        if options:
            self.enabled.add(options[-1])
            self.active.add(options[-1])
        return "0.34.0"

    def ask_alpaca(self, api_key: str, api_secret: str) -> int:
        self.asked.append((api_key, api_secret))
        if isinstance(self.trades, Exception):
            raise self.trades
        return self.trades

    def health_output(self) -> str:
        names = ("daily data", "symbol list", "minute data")
        rows = [
            {"name": name, "ok": name != "minute data", "detail": ""} for name in names
        ]
        return json.dumps({"checks": rows})

    def seams(self) -> dict[str, Any]:
        return {
            "NOTES_DIR": self.notes,
            "CHECKOUT_ENV": self.env,
            "preflight": lambda _ref: COMMIT,
            "_production_env": lambda: self.production_env,
            "_ask_alpaca": self.ask_alpaca,
            "_installed_commit": lambda: self.installed,
            "install": self.install,
            "migrate": lambda _track, name: self.event(f"migrate {name}"),
            "restart_serve_if_active": lambda: self.event("restart serve"),
            "wait_for_serve": lambda: self.event("serve answers"),
            "LOAD_STEPS": [
                ("timer", cut.step_timer),
                ("wait", lambda _ctx, _step: self.event("wait")),
                ("verify", lambda _ctx, _step: self.event("verify")),
            ],
        }

    def cut_over(self) -> int:
        return int(cut.main(["v0.34.0"]))

    def report(self) -> str:
        return max(self.notes.glob("*-180-cutover.md")).read_text()


@pytest.fixture
def host(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Host]:
    host = Host(tmp_path)
    for name, stand_in in host.seams().items():
        monkeypatch.setattr(cut, name, stand_in)
    for module in (common, upgrade, cut, cut.cut_179):
        monkeypatch.setattr(module, "run", host.run)
    monkeypatch.setattr(cut.cut_179, "NOTES_DIR", host.notes)
    monkeypatch.setattr(cut.cut_179, "_health_output", host.health_output)
    for name in (*cut.KEYS, *cut.REMOVED_SETTINGS, "MT_TIMESCALE_MAINTENANCE_URL"):
        monkeypatch.delenv(name, raising=False)
    yield host


HOLD = [f"stop {timer}" for timer in (DAILY, KALSHI, HEALTH)]
RELEASE = [f"start {timer}" for timer in (DAILY, KALSHI, HEALTH)]
STEPS = ["install", f"migrate {cut.MIGRATION_ID}", "restart serve", "serve answers"]
FIRST_RUN = [
    *HOLD,
    *STEPS,
    *RELEASE,
    f"install --enable-timer {MINUTE}",
    START_PASS,
    "wait",
    "verify",
]


def test_the_steps_run_in_order_and_are_reported(host: Host) -> None:
    assert host.cut_over() == 0
    assert host.events == FIRST_RUN
    assert host.active == {DAILY, KALSHI, HEALTH, MINUTE, SERVICE}
    report = host.report()
    assert f"# {cut.TITLE}" in report
    assert "Release v0.34.0 (abc123def456): PASS." in report
    names = ("check", "hold", "install", "migrate", "serve", "timer", "wait", "verify")
    for name in names:
        assert f"- **{name}**: PASS" in report


def test_a_rerun_finds_what_is_done_and_starts_the_pass_again(host: Host) -> None:
    host.cut_over()
    host.events.clear()
    host.active.discard(SERVICE)  # it failed, or the first run was killed
    assert host.cut_over() == 0
    assert not [event for event in host.events if event.startswith("install")]
    assert START_PASS in host.events
    assert SERVICE in host.active


def test_an_install_that_was_cut_short_runs_again(host: Host) -> None:
    host.installed = COMMIT  # but the service's file still has the old setting
    assert host.cut_over() == 0
    assert "install" in host.events


# -- the check step ------------------------------------------------------------


def _drop_179(host: Host) -> None:
    for path in host.notes.glob("*-179-*"):
        path.unlink()


def _add(line: str) -> Callable[[Host], None]:
    return lambda host: host.env.write_text(CHECKOUT + line)  # type: ignore[return-value]


def _without(key: str) -> Callable[[Host], None]:
    kept = [line for line in CHECKOUT.splitlines() if not line.startswith(key)]
    return lambda host: host.env.write_text("\n".join(kept))  # type: ignore[return-value]


def _alpaca(answer: int | Exception) -> Callable[[Host], None]:
    return lambda host: setattr(host, "trades", answer)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (_drop_179, "no report of slice 179's cutover"),
        (lambda h: h.write_179("2026-12-31-000000", ok=False), "did not pass; see"),
        (_without("MT_ALPACA_API_SECRET"), "MT_ALPACA_API_SECRET has no value"),
        (_add("MT_MINUTE_PROVIDER=eodhd\n"), "MT_MINUTE_PROVIDER"),
        (_add("MT_MINUTE_HISTORY_START=2020-01-01\n"), "MT_MINUTE_HISTORY_START"),
        (_add("MT_MINUTE_FIRING_DAYS=Sat\n"), "MT_MINUTE_FIRING_DAYS"),
        (
            lambda h: h.env.write_text(CHECKOUT.replace("/trading", "/other")),
            "refusing to migrate a different database",
        ),
        (_alpaca(AlpacaKeyRefusedError("HTTP 403")), "AlpacaKeyRefusedError: HTTP 403"),
        (_alpaca(httpx.ConnectError("no route")), "ConnectError: no route"),
        (_alpaca(0), "Alpaca has no trades of AAPL"),
    ],
)
def test_an_unmet_condition_refuses_before_anything_is_held(
    host: Host, change: Callable[[Host], Any], message: str
) -> None:
    change(host)
    assert host.cut_over() == 1
    assert host.events == []
    report = host.report()
    assert "- **check**: FAIL" in report and message in report
    assert not (host.notes / cut.HEALTH_BASELINE).exists()


def test_the_newest_report_of_slice_179_counts(host: Host) -> None:
    host.write_179("2026-12-29-000000", ok=False)
    assert host.cut_over() == 0


def test_alpaca_is_asked_with_the_key_the_pass_will_use(host: Host) -> None:
    host.cut_over()
    host.production_env = f"{PRODUCTION}MT_ALPACA_API_KEY={SECRETS[3]}\n"
    host.cut_over()
    assert host.asked == [(SECRETS[0], SECRETS[1]), (SECRETS[3], SECRETS[1])]


def test_the_health_baseline_is_written_once(host: Host) -> None:
    host.cut_over()
    path = host.notes / cut.HEALTH_BASELINE
    assert json.loads(path.read_text()) == ["daily data", "symbol list"]
    path.write_text('["daily data"]')
    host.cut_over()
    assert json.loads(path.read_text()) == ["daily data"]


# -- the timers ----------------------------------------------------------------


@pytest.mark.parametrize("event", STEPS)
def test_a_failed_release_starts_the_timers_again(host: Host, event: str) -> None:
    host.failing[event] = subprocess.CalledProcessError(1, event)
    assert host.cut_over() == 1
    assert host.events[-4:] == [event, *RELEASE]
    assert host.active == {DAILY, KALSHI, HEALTH}


def test_an_interrupted_release_starts_the_timers_again(host: Host) -> None:
    host.failing["install"] = KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt):
        host.cut_over()
    assert host.active == {DAILY, KALSHI, HEALTH}
    assert "FAIL." in host.report()


@pytest.mark.parametrize("fails_again", [False, True])
def test_a_rerun_after_a_kill_starts_every_enabled_timer(
    host: Host, fails_again: bool
) -> None:
    """The killed run stopped them, so the rerun does not hold them itself."""
    host.active.clear()
    if fails_again:
        host.trades = 0
    assert host.cut_over() == int(fails_again)
    assert {DAILY, KALSHI, HEALTH} <= host.active
    assert ACCOUNTING not in host.active
    assert (MINUTE in host.active) is not fails_again


def test_a_timer_that_does_not_start_fails_the_run_and_not_the_others(
    host: Host,
) -> None:
    host.active.clear()
    host.failing[f"start {DAILY}"] = subprocess.CalledProcessError(1, "systemctl")
    assert host.cut_over() == 1
    assert host.active == {KALSHI, HEALTH}


def test_a_running_pass_is_stopped_and_started_again(host: Host) -> None:
    host.enabled.add(MINUTE)
    host.active |= {MINUTE, SERVICE}
    host.failing["install"] = subprocess.CalledProcessError(1, "install")
    assert host.cut_over() == 1
    assert f"stop {SERVICE}" in host.events
    assert host.events[-1] == START_PASS


# -- secrets -------------------------------------------------------------------


@pytest.mark.parametrize("trades", [500, AlpacaKeyRefusedError("HTTP 401")])
def test_no_output_or_report_holds_a_value(
    host: Host, capsys: pytest.CaptureFixture[str], trades: int | Exception
) -> None:
    host.trades = trades
    host.cut_over()
    captured = capsys.readouterr()
    texts = [captured.out, captured.err]
    texts += [path.read_text() for path in host.notes.iterdir()]
    assert len(texts) >= 5
    for text in texts:
        for secret in SECRETS:
            assert secret not in text


def test_the_installer_gets_the_options(monkeypatch: pytest.MonkeyPatch) -> None:
    commands: list[list[str]] = []

    def run(cmd: list[str], **_: Any) -> subprocess.CompletedProcess[str]:
        commands.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, "/checkout/.git\n", "")

    monkeypatch.setattr(common, "run", run)
    monkeypatch.setattr(common, "out", lambda *_, **__: COMMIT)
    common.install("v1", COMMIT, "--enable-timer", MINUTE)
    installer = "/checkout/deploy/install-production.sh"
    assert commands[-1] == [installer, "--ref", "v1", "--enable-timer", MINUTE]


# -- the checks that need no database -------------------------------------------


def test_both_api_reads_need_bars() -> None:
    assert "both reads" in checks.check_api(lambda _: {"bars": [1]})
    hourly = checks.API_READS[1]
    with pytest.raises(checks.CheckFailed) as caught:
        checks.check_api(lambda path: {"bars": [] if path == hourly else [1]})
    assert str(caught.value) == f"no bars from {hourly}"


def test_the_timer_must_be_enabled_for_the_firing_time() -> None:
    (firing,) = MINUTE_PASS_FIRING_TIMES_UTC
    calendar = f"{{ OnCalendar=*-*-* {firing:%H:%M:%S} UTC ; next_elapse=n/a }}"
    assert "fires at 01:25:00 UTC" in checks.check_timer(True, calendar)
    for enabled, seen in (
        (False, calendar),
        (True, calendar.replace("01:25", "13:05")),
        (True, f"{calendar} {calendar.replace('01:25', '13:05')}"),
    ):
        with pytest.raises(checks.CheckFailed):
            checks.check_timer(enabled, seen)
