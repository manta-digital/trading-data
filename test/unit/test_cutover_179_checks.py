"""The checks of the minute restore's verify step (slice 179), without a host or
a database."""

from __future__ import annotations

import json
from datetime import UTC, date, datetime, timedelta
from typing import Any

import pytest
from script_loader import load_script

from manta_trading.cli.commands.health_backup import (
    RootObservation,
    check_backup_root,
)

checks: Any = load_script("cutover_179_checks")
CheckFailed = checks.CheckFailed


def test_every_check_runs_and_all_that_failed_are_named() -> None:
    def passes() -> str:
        return "equal"

    def fails(error: Exception) -> Any:
        def check() -> str:
            raise error

        return check

    notes: list[str] = []
    with pytest.raises(CheckFailed, match="2 check.s. failed: bars, health"):
        checks.run_checks(
            [
                ("bars", fails(CheckFailed("one is missing"))),
                ("gap rows", passes),
                ("health", fails(OSError("no output"))),
                ("times", passes),
            ],
            notes.append,
        )
    assert notes == [
        "bars: FAIL: one is missing",
        "gap rows: equal",
        "health: FAIL: no output",
        "times: equal",
    ]


def test_checks_that_all_pass_raise_nothing() -> None:
    checks.run_checks([("bars", lambda: "equal")], lambda _note: None)


class Caggs:
    """``mt data caggs``: one answer after another for each command name."""

    def __init__(self, **answers: list[int]) -> None:
        self.answers = {k.replace("_", "-"): list(v) for k, v in answers.items()}
        self.ran: list[tuple[str, ...]] = []

    def __call__(self, *args: str) -> tuple[int, str]:
        self.ran.append(args)
        code = self.answers[args[0]].pop(0)
        output = "INFO pool opened\n" + json.dumps(
            [
                {"view": "minute_4hour_ohlcv", "in_parity": True},
                {"view": "minute_5min_ohlcv", "in_parity": code == 0},
            ]
        )
        return code, output if args[0] == "verify" else ""


# --- rollups ------------------------------------------------------------------


def test_rollups_at_parity_are_not_repaired() -> None:
    caggs, repaired = Caggs(verify=[0]), list[Any]()
    assert checks.check_rollups(caggs, repaired.append) == "every rollup at parity"
    assert not repaired
    assert caggs.ran == [("verify", "--granularity", "all", "--json")]


def test_only_the_rollup_out_of_parity_is_repaired() -> None:
    caggs, repaired = Caggs(verify=[2, 0]), list[Any]()
    said = checks.check_rollups(caggs, repaired.append)
    assert repaired == [["minute_5min_ohlcv"]]
    assert "after a repair of minute_5min_ohlcv" in said


def test_a_rollup_out_of_parity_after_its_repair_fails() -> None:
    caggs, repaired = Caggs(verify=[2, 2]), list[Any]()
    with pytest.raises(CheckFailed, match="minute_5min_ohlcv"):
        checks.check_rollups(caggs, repaired.append)
    assert len(repaired) == 1


def test_a_verify_that_cannot_run_repairs_nothing() -> None:
    caggs, repaired = Caggs(verify=[1]), list[Any]()
    with pytest.raises(CheckFailed, match="exited 1"):
        checks.check_rollups(caggs, repaired.append)
    assert not repaired


# --- coverage -----------------------------------------------------------------


def test_coverage_that_matches_is_not_repaired() -> None:
    caggs = Caggs(rebuild_coverage=[0])
    assert "every window" in checks.check_coverage(caggs)
    assert caggs.ran == [("rebuild-coverage", "--family", "minute", "--verify")]


def test_a_pending_window_is_repaired_and_verified_again() -> None:
    caggs = Caggs(rebuild_coverage=[1, 0], repair_coverage=[0])
    assert "after a repair" in checks.check_coverage(caggs)
    assert [args[0] for args in caggs.ran] == [
        "rebuild-coverage",
        "repair-coverage",
        "rebuild-coverage",
    ]


@pytest.mark.parametrize(
    ("answers", "message"),
    [
        ({"rebuild_coverage": [1, 1], "repair_coverage": [0]}, "after the repair"),
        ({"rebuild_coverage": [1], "repair_coverage": [3]}, "repair-coverage exited 3"),
        ({"rebuild_coverage": [5]}, "--verify exited 5"),
    ],
)
def test_coverage_that_cannot_be_repaired_fails(
    answers: dict[str, list[int]], message: str
) -> None:
    with pytest.raises(CheckFailed, match=message):
        checks.check_coverage(Caggs(**answers))


# --- times --------------------------------------------------------------------


class Reads:
    """Reads that take the given seconds on a clock of their own."""

    def __init__(self) -> None:
        self.now = 0.0

    def clock(self) -> float:
        return self.now

    def timed(self, name: str, seconds: list[float]) -> Any:
        left = iter(seconds)

        def read() -> None:
            self.now += next(left)

        return checks.TimedRead(name, timedelta(seconds=2.5), read)


def test_the_median_of_three_is_judged() -> None:
    reads = Reads()
    said = checks.check_times([reads.timed("probe", [9.0, 1.0, 2.0])], reads.clock)
    assert said == "probe 2.00 s (limit 2.5 s)"


def test_a_slow_read_is_named_beside_every_time() -> None:
    reads = Reads()
    timed = [reads.timed("probe", [1.0] * 3), reads.timed("status", [2.5, 0.1, 3.0])]
    with pytest.raises(CheckFailed, match=r"too slow: status; probe 1.00 s .*2.50 s"):
        checks.check_times(timed, reads.clock)


# --- API ----------------------------------------------------------------------

LAST_DAYS = {
    "SATS_old": date(2026, 6, 23),
    "BCOM_old": date(2020, 9, 4),
    "NINE_old3": date(2026, 1, 31),
}


class Api:
    """mt-serve: one bar for each (symbol, granularity, day) it holds."""

    def __init__(self) -> None:
        self.held = {(symbol, "1m", day) for symbol, day in LAST_DAYS.items()} | {
            ("AAPL", granularity, day)
            for granularity in ("5m", "15m", "1h", "4h")
            for day in (date(2004, 1, 5), date(2026, 12, 4))
        }

    def __call__(self, path: str) -> dict[str, Any]:
        symbol, _, query = path.removeprefix("/api/v1/bars/").partition("?")
        asked = dict(part.split("=") for part in query.split("&"))
        assert asked["start"] == asked["end"]
        key = (symbol, asked["granularity"], date.fromisoformat(asked["start"]))
        return {"bars": [{}] if key in self.held else []}

    def check(self) -> str:
        said: str = checks.check_api(self, LAST_DAYS.__getitem__)
        return said


def test_the_api_serves_the_moved_tickers_and_every_rollup() -> None:
    assert "SATS_old, BCOM_old, NINE_old3" in Api().check()


@pytest.mark.parametrize("key", sorted(Api().held))
def test_missing_bars_fail_the_api_check(key: tuple[str, str, date]) -> None:
    api = Api()
    api.held.remove(key)
    with pytest.raises(CheckFailed, match=f"no {key[1]} bars of {key[0]} on {key[2]}"):
        api.check()


@pytest.mark.parametrize("symbol", ["BCOM", "NINE"])
def test_bars_left_under_the_old_symbol_fail_the_api_check(symbol: str) -> None:
    api = Api()
    api.held |= {(symbol, "1m", day) for day in LAST_DAYS.values()}
    with pytest.raises(CheckFailed, match=f"{symbol} still has the 1m bars"):
        api.check()


# --- health -------------------------------------------------------------------

GROWTH = """ABNORMAL GROWTH — see the backup-and-restore runbook
detected: 2026-12-27T05:00:01-07:00
FAIL growth_wal: 24h 480.0 GiB, median 15.0 GiB (ratio 3, floor 5 GiB)
FAILED stale= growth=growth_wal
FLAGS stale=0 growth=1
"""
STALE = """BACKUP STALE — see the backup-and-restore runbook
detected: 2026-12-27T05:00:01-07:00
FAIL weekly_run_failed: last complete run was 9 days ago
FAILED stale=weekly_run_failed growth=
FLAGS stale=1 growth=0
"""
BACKUP = "backup /data/backup"


def health(
    *, daily: bool = True, stale: str | None = None, growth: str | None = None
) -> str:
    now = datetime.now(UTC)
    backup = check_backup_root(
        RootObservation("/data/backup", None, stale, growth, now),
        now,
        timedelta(hours=2),
    )
    rows = [
        {"name": "minute data", "ok": False, "detail": "no rows"},
        {"name": "daily data", "ok": daily, "detail": "newest bar"},
        {"name": backup.name, "ok": backup.ok, "detail": backup.detail},
    ]
    return "log line\n" + json.dumps({"healthy": False, "checks": rows})


BASELINE = ["daily data", BACKUP]


def test_a_check_that_failed_before_may_still_fail() -> None:
    said = checks.judge_health(BASELINE, health())
    assert said == "2 checks that passed before still pass"


def test_a_check_that_passed_before_and_fails_now_is_named() -> None:
    with pytest.raises(CheckFailed, match="daily data: newest bar"):
        checks.judge_health(BASELINE, health(daily=False))


def test_a_check_that_is_gone_fails() -> None:
    with pytest.raises(CheckFailed, match="tick database: no longer reported"):
        checks.judge_health([*BASELINE, "tick database"], health())


def test_the_growth_flag_alone_is_left_out_and_said() -> None:
    said = checks.judge_health(BASELINE, health(growth=GROWTH))
    assert said.startswith("1 checks")
    assert said.endswith(f"left out for GROWTH-ANOMALY: {BACKUP}")


def test_a_stale_backup_is_not_left_out_with_the_growth_flag() -> None:
    with pytest.raises(CheckFailed, match="BACKUP-STALE.*GROWTH-ANOMALY"):
        checks.judge_health(BASELINE, health(stale=STALE, growth=GROWTH))
