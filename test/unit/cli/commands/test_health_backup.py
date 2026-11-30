"""Tests for the backup rows of ``mt data health`` (slice 924).

Flag fixtures under ``test/unit/fixtures/backup_flags/`` are laid out exactly
as ``backup_health_cron.sh`` writes them: title, ``detected:``, then the whole
``check_backup_health.sh`` output.
"""

from __future__ import annotations

import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from backup_support.glue import CHECKER_FLAGS_OK, CHECKER_PASS, REPO_ROOT, make_glue

from manta_trading.cli.commands.health import HealthCheck
from manta_trading.cli.commands.health_backup import (
    NOT_SET,
    RootObservation,
    check_backup_root,
    parse_backup_roots,
    read_root,
    summarise_flag,
)
from manta_trading.constants import (
    BACKUP_GROWTH_FLAG,
    BACKUP_HEALTH_LOG,
    BACKUP_STALE_FLAG,
    HEALTH_BACKUP_CHECKER_QUIET_AFTER,
)

_FLAGS = Path(__file__).parents[2] / "fixtures" / "backup_flags"
NOW = datetime(2026, 10, 18, 12, 50, tzinfo=UTC)
LIMIT = HEALTH_BACKUP_CHECKER_QUIET_AFTER


def _fixture(name: str) -> str:
    return (_FLAGS / name).read_text()


class TestParseBackupRoots:
    def test_two_roots(self) -> None:
        assert parse_backup_roots("/data/backup,/data/backup/17-tick") == [
            "/data/backup",
            "/data/backup/17-tick",
        ]

    def test_spaces_and_trailing_comma(self) -> None:
        assert parse_backup_roots(" /a , /b ,") == ["/a", "/b"]

    def test_duplicates_collapse_in_order(self) -> None:
        assert parse_backup_roots("/b,/a,/b") == ["/b", "/a"]

    @pytest.mark.parametrize("raw", [None, "", " , "])
    def test_unset_or_blank(self, raw: str | None) -> None:
        assert parse_backup_roots(raw) == NOT_SET

    @pytest.mark.parametrize("bad", ["relative/path", "/data/../etc"])
    def test_invalid_entry_named(self, bad: str) -> None:
        result = parse_backup_roots(f"/data/backup,{bad}")
        assert isinstance(result, str)
        assert repr(bad) in result


_STALE_FIXTURE = "backup_stale_2026-11-29.txt"
_GROWTH_BODY = """ABNORMAL GROWTH — see the backup-and-restore runbook
detected: 2026-11-30T05:00:01-07:00
PASS growth: db_size 24h 0.4 GiB
FAIL growth_wal: 24h 80.0 GiB, median 15.0 GiB (ratio 3, floor 5 GiB)
FAIL growth_root_fs: 24h 41.0 GiB, median 0.2 GiB (ratio 3, floor 5 GiB)
FAIL weekly_run_failed: no weekly backup run has finished end to end
FAILED stale=weekly_run_failed growth=growth_wal,growth_root_fs
FLAGS stale=1 growth=2
"""


class TestSummariseFlag:
    def test_growth_body_names_its_metric_lines(self) -> None:
        text = summarise_flag(BACKUP_GROWTH_FLAG, _GROWTH_BODY)
        assert text == (
            "GROWTH-ANOMALY since 2026-11-30T05:00:01-07:00: "
            "growth_wal: 24h 80.0 GiB, median 15.0 GiB (ratio 3, floor 5 GiB); "
            "growth_root_fs: 24h 41.0 GiB, median 0.2 GiB (ratio 3, floor 5 GiB)"
        )

    def test_stale_body_names_only_its_class(self) -> None:
        text = summarise_flag(BACKUP_STALE_FLAG, _fixture(_STALE_FIXTURE))
        assert text == (
            "BACKUP-STALE since 2026-11-30T04:30:01-07:00: weekly_run_failed: "
            "/data/backup/weekly-ok.stamp does not exist — no weekly backup run "
            "has finished end to end; tail base.log beside it"
        )

    def test_crlf_and_leading_spaces(self) -> None:
        body = "title\r\n  detected: T1\r\n  FAIL a_check: broke\r\n"
        assert summarise_flag("X", body) == "X since T1: a_check: broke"

    def test_detected_not_on_line_two(self) -> None:
        body = "title\nFAIL a: one\ndetected: T2\n"
        assert summarise_flag("X", body) == "X since T2: a: one"

    def test_no_detected_line(self) -> None:
        assert summarise_flag("X", "FAIL a: one\nFAIL b: two\n") == (
            "X (no detected time): a: one; b: two"
        )

    def test_no_fail_line_shows_first_line(self) -> None:
        assert summarise_flag("X", "\n  someone touched this\n") == (
            "X (no detected time): someone touched this"
        )

    def test_empty_file(self) -> None:
        assert summarise_flag("X", "") == "X (no detected time): (empty)"

    def test_cannot_check_has_no_failed_line(self) -> None:
        body = "t\ndetected: T\nFAIL cannot_check: MT_URL not found in /e\n"
        assert summarise_flag(BACKUP_STALE_FLAG, body) == (
            "BACKUP-STALE since T: cannot_check: MT_URL not found in /e"
        )


def _obs(
    *,
    root: str = "/r",
    read_error: str | None = None,
    stale_flag: str | None = None,
    growth_flag: str | None = None,
    log_mtime: datetime | None = NOW - timedelta(minutes=18),
) -> RootObservation:
    return RootObservation(root, read_error, stale_flag, growth_flag, log_mtime)


class TestCheckBackupRoot:
    def test_healthy(self) -> None:
        check = check_backup_root(_obs(), NOW, LIMIT)
        assert check.ok
        assert check.name == "backup /r"
        assert check.detail == "no flags; checker ran 0.3 h ago; limit 2 h"
        assert check.counted

    def test_growth_flag_only(self) -> None:
        check = check_backup_root(_obs(growth_flag="FAIL g: x"), NOW, LIMIT)
        assert not check.ok
        assert check.detail == "GROWTH-ANOMALY (no detected time): g: x"

    def test_stale_flag_only(self) -> None:
        check = check_backup_root(_obs(stale_flag="FAIL s: y"), NOW, LIMIT)
        assert not check.ok
        assert check.detail == "BACKUP-STALE (no detected time): s: y"

    def test_both_flags_stale_first(self) -> None:
        check = check_backup_root(
            _obs(stale_flag="FAIL s: y", growth_flag="FAIL g: x"), NOW, LIMIT
        )
        assert check.detail == (
            "BACKUP-STALE (no detected time): s: y | "
            "GROWTH-ANOMALY (no detected time): g: x"
        )

    def test_both_flags_and_quiet_checker(self) -> None:
        check = check_backup_root(
            _obs(
                stale_flag="FAIL s: y",
                growth_flag="FAIL g: x",
                log_mtime=NOW - timedelta(hours=3),
            ),
            NOW,
            LIMIT,
        )
        problems = check.detail.split(" | ")
        assert len(problems) == 3
        assert problems[0].startswith("BACKUP-STALE")
        assert problems[1].startswith("GROWTH-ANOMALY")
        assert problems[2] == (
            "checker last ran 3.0 h ago; limit 2 h "
            "— backup_health_cron.sh is not running"
        )

    def test_log_absent(self) -> None:
        check = check_backup_root(_obs(log_mtime=None), NOW, LIMIT)
        assert not check.ok
        assert check.detail == (
            "no backup-health.log — backup_health_cron.sh has never run here"
        )

    def test_log_exactly_at_threshold_is_healthy(self) -> None:
        assert check_backup_root(_obs(log_mtime=NOW - LIMIT), NOW, LIMIT).ok

    def test_log_one_second_past_threshold_is_quiet(self) -> None:
        late = NOW - LIMIT - timedelta(seconds=1)
        check = check_backup_root(_obs(log_mtime=late), NOW, LIMIT)
        assert not check.ok
        assert "backup_health_cron.sh is not running" in check.detail

    def test_unreadable_root_skips_the_rest(self) -> None:
        check = check_backup_root(
            _obs(read_error="cannot read /r: Permission denied", log_mtime=None),
            NOW,
            LIMIT,
        )
        assert not check.ok
        assert check.detail == "cannot read /r: Permission denied"

    def test_stale_and_growth_shape(self) -> None:
        check = check_backup_root(
            _obs(
                root="/data/backup",
                stale_flag=_fixture(_STALE_FIXTURE),
                growth_flag=_GROWTH_BODY,
            ),
            NOW,
            LIMIT,
        )
        assert not check.ok
        assert check.detail.startswith("BACKUP-STALE since 2026-11-30T04:30")
        assert " | GROWTH-ANOMALY since 2026-11-30T05:00" in check.detail


class TestReadRoot:
    def test_empty_root(self, tmp_path: Path) -> None:
        obs = read_root(str(tmp_path))
        assert obs == RootObservation(str(tmp_path))

    def test_each_flag(self, tmp_path: Path) -> None:
        (tmp_path / BACKUP_GROWTH_FLAG).write_text("g body")
        assert read_root(str(tmp_path)).growth_flag == "g body"
        (tmp_path / BACKUP_GROWTH_FLAG).unlink()
        (tmp_path / BACKUP_STALE_FLAG).write_text("s body")
        obs = read_root(str(tmp_path))
        assert (obs.stale_flag, obs.growth_flag) == ("s body", None)

    def test_both_flags_and_log(self, tmp_path: Path) -> None:
        (tmp_path / BACKUP_STALE_FLAG).write_text("s")
        (tmp_path / BACKUP_GROWTH_FLAG).write_text("g")
        log = tmp_path / BACKUP_HEALTH_LOG
        log.write_text("line\n")
        os.utime(log, (1_760_000_000, 1_760_000_000))
        obs = read_root(str(tmp_path))
        assert obs.read_error is None
        assert (obs.stale_flag, obs.growth_flag) == ("s", "g")
        assert obs.log_mtime == datetime.fromtimestamp(1_760_000_000, tz=UTC)

    def test_missing_root(self, tmp_path: Path) -> None:
        missing = tmp_path / "gone"
        obs = read_root(str(missing))
        assert obs.read_error == f"cannot read {missing}: No such file or directory"

    def test_root_is_a_file(self, tmp_path: Path) -> None:
        afile = tmp_path / "f"
        afile.write_text("")
        expected = f"cannot read {afile}: Not a directory"
        assert read_root(str(afile)).read_error == expected

    @pytest.mark.skipif(os.geteuid() == 0, reason="root reads mode-000 files")
    def test_unreadable_flag(self, tmp_path: Path) -> None:
        flag = tmp_path / BACKUP_GROWTH_FLAG
        flag.write_text("x")
        flag.chmod(0)
        try:
            obs = read_root(str(tmp_path))
        finally:
            flag.chmod(0o644)
        assert obs.read_error == f"cannot read {flag}: Permission denied"

    def test_flag_is_a_directory(self, tmp_path: Path) -> None:
        flag = tmp_path / BACKUP_STALE_FLAG
        flag.mkdir()
        assert read_root(str(tmp_path)).read_error == (
            f"cannot read {flag}: Is a directory"
        )


class TestWriterToReader:
    """The real ``backup_health_cron.sh`` writes the root; ``read_root`` reads it."""

    def _judge(self, tmp_path: Path, lines: list[str], rc: int) -> HealthCheck:
        glue = make_glue(
            tmp_path / "root",
            growth_flag=BACKUP_GROWTH_FLAG,
            stale_flag=BACKUP_STALE_FLAG,
            log=BACKUP_HEALTH_LOG,
        )
        glue.stub_checker(lines, rc)
        glue.run()
        now = datetime.now(UTC)
        return check_backup_root(read_root(str(glue.root)), now, LIMIT)

    def test_all_pass(self, tmp_path: Path) -> None:
        check = self._judge(tmp_path, [CHECKER_PASS, CHECKER_FLAGS_OK], 0)
        assert check.ok, check.detail
        assert check.detail.startswith("no flags; checker ran 0.0 h ago")

    def test_growth_failure(self, tmp_path: Path) -> None:
        lines = [
            "FAIL growth_wal: 24h 80.0 GiB",
            "FAILED stale= growth=growth_wal",
            "FLAGS stale=0 growth=1",
        ]
        check = self._judge(tmp_path, lines, 1)
        assert not check.ok
        assert check.detail.startswith("GROWTH-ANOMALY since ")
        assert "growth_wal: 24h 80.0 GiB" in check.detail
        assert "BACKUP-STALE" not in check.detail

    def test_stale_failure(self, tmp_path: Path) -> None:
        lines = [
            CHECKER_PASS,
            "FAIL weekly_run_failed: last complete run was 9 days ago",
            "FAILED stale=weekly_run_failed growth=",
            "FLAGS stale=1 growth=0",
        ]
        check = self._judge(tmp_path, lines, 1)
        assert not check.ok
        assert check.detail.startswith("BACKUP-STALE since ")
        assert "weekly_run_failed: last complete run was 9 days ago" in check.detail
        assert "GROWTH-ANOMALY" not in check.detail


class TestCronTemplateParity:
    """D7: the names read here are the names the cron template renders."""

    def test_backup_health_cron_line_uses_the_constants(self) -> None:
        template = REPO_ROOT / "deploy" / "cron.d" / "manta-trading-backup.cluster"
        (line,) = [
            ln for ln in template.read_text().splitlines()
            if "backup_health_cron.sh" in ln and not ln.startswith("#")
        ]  # fmt: skip
        assert f"--growth-flag @CLUSTER_ROOT@/{BACKUP_GROWTH_FLAG} " in line
        assert f"--stale-flag @CLUSTER_ROOT@/{BACKUP_STALE_FLAG} " in line
        assert f"--log @CLUSTER_ROOT@/{BACKUP_HEALTH_LOG} " in line
