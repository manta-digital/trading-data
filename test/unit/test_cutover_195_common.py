"""What the cutovers of slice 195 share, on a stand-in host."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from cutover_195_support import (
    ACCOUNTING,
    COMMIT,
    DAILY,
    HEALTH,
    HOLD,
    KALSHI,
    PREVIOUS_TAG,
    RELEASE,
    TAG,
    Host,
    Killed,
    common,
    patch_host,
)

PRICES, INDEXES = common.Name.PRICES, common.Name.INDEXES
Verdict = common.Verdict
HEADER = ("symbol", "close")


@pytest.fixture
def host(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Host:
    return patch_host(tmp_path, monkeypatch)


def cut_over(*actions: Any, done: Any = Verdict.PASS) -> int:
    steps = [("hold", common.hold), *((one.__name__, one) for one in actions)]
    run = common.Run(PRICES, TAG if done is Verdict.PASS else PREVIOUS_TAG)
    return int(common.cut_over(run, steps, done=done))


def succeed(_run: Any, _step: Any) -> None:
    pass


def fail(_run: Any, _step: Any) -> None:
    raise ValueError("no such price")


def save(value: str) -> Any:
    def save_backup(run: Any, step: Any) -> None:
        path = common.save_rows(run, "prices", HEADER, [("AAA", value)])
        step.note(path.name)

    return save_backup


# --- the frame ----------------------------------------------------------------


def test_a_run_holds_works_releases_and_reports(host: Host) -> None:
    def install(run: Any, step: Any) -> None:
        run.commit = COMMIT
        common.install_release(run, step)

    assert cut_over(install) == 0
    assert host.events == [
        *HOLD,
        f"install {TAG}",
        "restart serve",
        "serve answers",
        *RELEASE,
    ]
    report = host.report("prices")
    assert f"Release {TAG} ({COMMIT}): PASS." in report
    assert "- **install**: PASS" in report


def test_a_failed_step_ends_the_run_and_starts_the_timers(host: Host) -> None:
    assert cut_over(fail, succeed) == 1
    assert host.events == [*HOLD, *RELEASE]
    report = host.report("prices")
    assert ": FAIL." in report
    assert "ValueError: no such price" in report
    assert "succeed" not in report


def test_a_service_that_does_not_answer_fails_the_run(host: Host) -> None:
    def install(run: Any, step: Any) -> None:
        common.install_release(run, step)

    host.failing["serve answers"] = OSError("refused")
    assert cut_over(install) == 1
    assert host.active == {DAILY, KALSHI, HEALTH}


def test_what_stays_open_is_closed_before_the_timers_start(host: Host) -> None:
    def open_session(run: Any, _step: Any) -> None:
        run.open.callback(host.event, "session ends")

    cut_over(open_session)
    assert host.events == [*HOLD, "session ends", *RELEASE]


def test_the_release_starts_what_a_killed_run_left_stopped(host: Host) -> None:
    host.kill()
    assert cut_over(succeed) == 0
    assert host.active == {DAILY, KALSHI, HEALTH}
    assert ACCOUNTING not in host.active


# --- reports ------------------------------------------------------------------


def test_only_a_newest_report_with_pass_lets_the_next_stage_go_on(host: Host) -> None:
    def refused(message: str) -> None:
        with pytest.raises(common.StepFailed, match=message):
            common.require_passed(PRICES)

    refused("no report")
    cut_over(succeed)
    assert "passed" in common.require_passed(PRICES)
    with pytest.raises(common.StepFailed, match="no report"):
        common.require_passed(INDEXES)
    cut_over(succeed, done=Verdict.UNDONE)
    refused("says UNDONE")  # an older PASS does not count
    cut_over(fail)
    refused("says FAIL")
    cut_over(succeed)
    assert "passed" in common.require_passed(PRICES)
    newest = max(host.notes.glob("*-195-prices-cutover.md"))
    newest.write_text("cut short")
    refused("says None")


# --- backup files -------------------------------------------------------------


def names(host: Host) -> list[str]:
    return sorted(path.name for path in host.backups.iterdir())


def saved(path: Path) -> list[list[str]]:
    return [list(row) for row in common.read_rows(path, HEADER)]


def in_force() -> Path:
    path = common.backup_in_force(PRICES, "prices", ".csv")
    assert isinstance(path, Path)
    return path


def test_a_backup_cut_short_does_not_count(host: Host) -> None:
    def rows() -> Iterator[tuple[str, str]]:
        yield ("AAA", "1")
        raise Killed

    def cut_short(run: Any, _step: Any) -> None:
        common.save_rows(run, "prices", HEADER, rows())

    with pytest.raises(Killed):
        cut_over(cut_short)
    assert all(name.endswith(".part") for name in names(host))
    assert common.backup_in_force(PRICES, "prices", ".csv") is None


@pytest.mark.parametrize("first", [fail, succeed])
def test_a_rerun_uses_the_first_backup(host: Host, first: Any) -> None:
    cut_over(save("old"), first)
    cut_over(save("new"))
    assert len(names(host)) == 1
    assert saved(in_force()) == [["AAA", "old"]]


def test_after_an_undo_the_values_are_saved_anew(host: Host) -> None:
    cut_over(save("first"))
    cut_over(succeed, done=Verdict.UNDONE)
    assert common.backup_in_force(PRICES, "prices", ".csv") is None
    cut_over(save("second"))
    cut_over(save("third"))
    assert saved(in_force()) == [["AAA", "second"]]


def test_a_failed_undo_leaves_the_backup_in_force(host: Host) -> None:
    cut_over(save("first"))
    cut_over(fail, done=Verdict.UNDONE)
    assert saved(in_force()) == [["AAA", "first"]]


def test_a_folder_is_a_backup_too(host: Host) -> None:
    folder = host.backups / "195-corporate-actions-20270101T000000Z"
    folder.mkdir(parents=True)
    (host.backups / f"{folder.name}.part").mkdir()
    name = common.Name.CORPORATE_ACTIONS
    assert common.backup_in_force(name, "corporate-actions") == folder


def test_a_file_with_other_columns_is_refused(host: Host) -> None:
    cut_over(save("old"))
    with pytest.raises(common.StepFailed, match="has the columns"):
        common.read_rows(in_force(), ("symbol", "open"))
