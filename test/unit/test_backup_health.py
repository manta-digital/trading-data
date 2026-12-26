"""Tests for ``scripts/check_backup_health.sh`` and its cron glue (920, 925).

No database. The checker runs against a real ``tmp_path`` layout (a base-backup
directory, the two success stamps, a growth file) with ``df`` stubbed on
``PATH``; ``growth_tsv.py`` is the real script unless a test stubs it. The glue
runs in the ``backup_support.glue`` harness.
"""

from __future__ import annotations

import os
import subprocess
import time
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
from backup_support.glue import (
    CHECKER_FLAGS_OK,
    CHECKER_PASS,
    GLUE,
    SAMPLED_DB_BYTES,
    SAMPLED_WAL_BYTES,
    STUB_PASSWORD,
    GlueLayout,
    echo_body,
    make_glue,
)
from backup_support.stubs import StubBin

_REPO_ROOT = Path(__file__).parents[2]
_SCRIPT = _REPO_ROOT / "scripts" / "check_backup_health.sh"

_REQUIRED = ("--pgdata", "--system-stamp", "--base-dir", "--growth-file")
_GIB = 1024**3
_GROWTH_TOOL = "growth_tsv.py"


def _age(path: Path, minutes: float) -> None:
    then = time.time() - minutes * 60
    os.utime(path, (then, then))


@dataclass
class Layout:
    root: Path
    stubs: StubBin
    base: Path
    system_stamp: Path
    growth_file: Path

    def stub_used_percent(self, percent: int) -> None:
        self.stubs.add("df", echo_body(["Use%", f" {percent}%"]))

    def stub_growth(self, lines: list[str], rc: int = 0) -> None:
        self.stubs.add(_GROWTH_TOOL, echo_body(lines, rc))

    def run(self, *extra: str) -> subprocess.CompletedProcess[str]:
        args = [
            "--pgdata", str(self.root / "pgdata"),
            "--system-stamp", str(self.system_stamp),
            "--base-dir", str(self.base),
            "--growth-file", str(self.growth_file),
            *extra,
        ]  # fmt: skip
        env = dict(os.environ, PATH=self.stubs.path(os.environ["PATH"]))
        return subprocess.run(
            [str(_SCRIPT), *args], capture_output=True, text=True, timeout=60, env=env
        )


@pytest.fixture
def healthy(tmp_path: Path) -> Layout:
    """Everything green: room on disk, fresh stamps, a base backup dated today."""
    layout = Layout(
        root=tmp_path,
        stubs=StubBin(tmp_path),
        base=tmp_path / "base",
        system_stamp=tmp_path / "system-backup.stamp",
        growth_file=tmp_path / "growth.tsv",
    )
    for d in (layout.base, tmp_path / "pgdata"):
        d.mkdir()
    (layout.base / date.today().strftime("%Y%m%d")).mkdir()
    layout.system_stamp.touch()
    (tmp_path / "weekly-ok.stamp").touch()
    layout.stub_used_percent(40)
    return layout


def _fail_names(output: str) -> list[str]:
    return [
        line.split()[1].rstrip(":")
        for line in output.splitlines()
        if line.startswith("FAIL ")
    ]


def _flags_line(output: str) -> str:
    return output.strip().splitlines()[-1]


_GROWTH_FAIL = "FAIL growth_wal: 24h 80.0 GiB, median 15.0 GiB (ratio 3, floor 5 GiB)"
_GROWTH_PASS = "PASS growth: db_size 24h 0.1 GiB"


class TestArguments:
    @pytest.mark.parametrize("missing", _REQUIRED)
    def test_each_required_argument_is_named_when_missing(
        self, healthy: Layout, missing: str
    ) -> None:
        args = []
        for name in _REQUIRED:
            if name != missing:
                args += [name, "x"]
        result = subprocess.run(
            [str(_SCRIPT), *args], capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 2
        assert missing in result.stderr

    @pytest.mark.parametrize("unknown", ["--frobnicate", "--db-url"])
    def test_unknown_argument_refused(self, healthy: Layout, unknown: str) -> None:
        result = healthy.run(unknown, "x")
        assert result.returncode == 2
        assert "unknown argument" in result.stderr


class TestPassThrough:
    def test_healthy_is_the_growth_lines_plus_zero_flags(self, healthy: Layout) -> None:
        healthy.stub_growth([_GROWTH_PASS, "INFO growth: root_fs not sampled"])
        result = healthy.run()
        assert result.returncode == 0, result.stdout + result.stderr
        assert result.stdout.splitlines() == [
            _GROWTH_PASS,
            "INFO growth: root_fs not sampled",
            "FLAGS stale=0 growth=0",
        ]

    def test_a_growth_fail_line_is_printed_once(self, healthy: Layout) -> None:
        healthy.stub_growth([_GROWTH_PASS, _GROWTH_FAIL])
        result = healthy.run()
        assert result.stdout.splitlines().count(_GROWTH_FAIL) == 1

    def test_no_growth_file_yet_warns_and_passes(self, healthy: Layout) -> None:
        result = healthy.run()
        assert result.returncode == 0, result.stdout + result.stderr
        assert result.stdout.splitlines() == [
            "WARN growth: insufficient history (0.0 days)",
            "FLAGS stale=0 growth=0",
        ]


class TestWalDisk:
    def test_low_disk_counts_as_stale(self, healthy: Layout) -> None:
        healthy.stub_used_percent(97)
        result = healthy.run()
        assert result.returncode == 1
        assert _fail_names(result.stdout) == ["wal_disk_low"]
        assert "3% free" in result.stdout
        assert _flags_line(result.stdout) == "FLAGS stale=1 growth=0"

    def test_free_space_at_the_floor_passes(self, healthy: Layout) -> None:
        healthy.stub_used_percent(85)
        assert healthy.run().returncode == 0

    def test_asks_about_the_pgdata_filesystem(self, healthy: Layout) -> None:
        healthy.run()
        (call,) = healthy.stubs.calls("df")
        assert call.argv[-1] == str(healthy.root / "pgdata")


class TestGrowth:
    def test_a_growth_fail_counts_as_growth(self, healthy: Layout) -> None:
        healthy.stub_growth([_GROWTH_PASS, _GROWTH_FAIL])
        result = healthy.run()
        assert result.returncode == 1
        assert _flags_line(result.stdout) == "FLAGS stale=0 growth=1"
        assert "FAILED stale= growth=growth_wal" in result.stdout.splitlines()

    def test_the_constants_reach_the_tool(self, healthy: Layout) -> None:
        healthy.stub_growth([_GROWTH_PASS])
        healthy.run()
        (call,) = healthy.stubs.calls(_GROWTH_TOOL)
        assert call.argv == (
            "check",
            "--file", str(healthy.growth_file),
            "--ratio", "3",
            "--floor-gib", "5",
            "--min-history-days", "3",
        )  # fmt: skip

    @pytest.mark.parametrize(
        ("lines", "rc"),
        [
            (["Traceback (most recent call last):", "KeyError: 'x'"], 1),
            ([], 0),
            (["WARN something else"], 0),
            ([_GROWTH_PASS], 2),
        ],
        ids=["crash", "silent", "no-verdict", "verdict-then-nonzero"],
    )
    def test_a_check_that_did_not_finish_is_uncheckable(
        self, healthy: Layout, lines: list[str], rc: int
    ) -> None:
        healthy.stub_growth(lines, rc)
        result = healthy.run()
        assert result.returncode == 1
        assert _fail_names(result.stdout) == ["growth_uncheckable"]
        assert _flags_line(result.stdout) == "FLAGS stale=0 growth=1"
        for line in lines:
            assert line in result.stdout

    def test_the_real_tool_reports_a_jump(self, healthy: Layout) -> None:
        start = datetime(2026, 1, 1, tzinfo=UTC)
        rows = []
        used = 0
        for day in range(6):
            used += (41 if day == 5 else 0) * _GIB
            stamp = (start + timedelta(days=day)).strftime("%Y-%m-%dT%H:%M:%SZ")
            rows.append(f"{stamp}\t0\t0\t{used}\t0\n")
        healthy.growth_file.write_text("".join(rows))
        result = healthy.run()
        assert _fail_names(result.stdout) == ["growth_root_fs"]
        assert _flags_line(result.stdout) == "FLAGS stale=0 growth=1"

    def test_an_unlisted_failure_counts_as_stale(self, healthy: Layout) -> None:
        healthy.stub_growth([_GROWTH_PASS, "FAIL something_new: unexpected"])
        result = healthy.run()
        assert result.returncode == 1
        assert _flags_line(result.stdout) == "FLAGS stale=1 growth=0"
        assert "FAILED stale=something_new growth=" in result.stdout.splitlines()


class TestStaleChecks:
    def test_missing_system_stamp(self, healthy: Layout) -> None:
        healthy.system_stamp.unlink()
        result = healthy.run()
        assert _fail_names(result.stdout) == ["system_backup_stale"]
        assert _flags_line(result.stdout) == "FLAGS stale=1 growth=0"

    def test_aged_system_stamp(self, healthy: Layout) -> None:
        _age(healthy.system_stamp, minutes=2 * 1440 + 1)
        result = healthy.run()
        assert _fail_names(result.stdout) == ["system_backup_stale"]

    def test_old_base_directory_by_name_not_mtime(self, healthy: Layout) -> None:
        for d in healthy.base.iterdir():
            d.rmdir()
        old = healthy.base / "20260101"
        old.mkdir()  # mtime is now; only the name says it is old
        result = healthy.run()
        assert _fail_names(result.stdout) == ["weekly_base_stale"]
        assert "20260101" in result.stdout
        assert _flags_line(result.stdout) == "FLAGS stale=1 growth=0"

    def test_base_eight_days_old_passes(self, healthy: Layout) -> None:
        for d in healthy.base.iterdir():
            d.rmdir()
        (healthy.base / (date.today() - timedelta(days=8)).strftime("%Y%m%d")).mkdir()
        assert healthy.run().returncode == 0

    def test_no_base_directory_at_all(self, healthy: Layout) -> None:
        for d in healthy.base.iterdir():
            d.rmdir()
        result = healthy.run()
        assert _fail_names(result.stdout) == ["weekly_base_stale"]

    def test_missing_weekly_ok_stamp(self, healthy: Layout) -> None:
        (healthy.root / "weekly-ok.stamp").unlink()
        result = healthy.run()
        assert _fail_names(result.stdout) == ["weekly_run_failed"]
        assert _flags_line(result.stdout) == "FLAGS stale=1 growth=0"

    def test_weekly_run_missed_a_week(self, healthy: Layout) -> None:
        _age(healthy.root / "weekly-ok.stamp", minutes=8 * 1440 + 1)
        result = healthy.run()
        assert _fail_names(result.stdout) == ["weekly_run_failed"]

    def test_weekly_run_within_limit_passes(self, healthy: Layout) -> None:
        _age(healthy.root / "weekly-ok.stamp", minutes=7 * 1440)
        assert healthy.run().returncode == 0


class TestSummaryLine:
    def test_mixed_faults_count_by_class(self, healthy: Layout) -> None:
        healthy.stub_growth([_GROWTH_FAIL])
        healthy.system_stamp.unlink()
        (healthy.root / "weekly-ok.stamp").unlink()
        result = healthy.run()
        assert result.returncode == 1
        assert _fail_names(result.stdout) == [
            "system_backup_stale",
            "weekly_run_failed",
            "growth_wal",
        ]
        assert result.stdout.splitlines()[-2:] == [
            "FAILED stale=system_backup_stale,weekly_run_failed growth=growth_wal",
            "FLAGS stale=2 growth=1",
        ]

    def test_no_failed_line_when_healthy(self, healthy: Layout) -> None:
        result = healthy.run()
        assert "FAILED" not in result.stdout


# --- Runbook alarm table ↔ class array (Task 7.2) ------------------------------

_RUNBOOK = (
    _REPO_ROOT / "project-documents" / "user" / "runbooks" / "200-backup-and-restore.md"
)


def _class_array() -> dict[str, str]:
    text = _SCRIPT.read_text(encoding="utf-8")
    block = text[
        text.index("declare -A CHECK_CLASS=(") : text.index(")\nUNLISTED_CLASS")
    ]
    entries = (
        line.strip()[1:].split("]=")
        for line in block.splitlines()
        if line.strip().startswith("[")
    )
    return {name: flag_class for name, flag_class in entries}


def _runbook_alarm_names() -> set[str]:
    names = set()
    for line in _RUNBOOK.read_text(encoding="utf-8").splitlines():
        if line.startswith("| `") and "→ `" in line:
            names.add(line.split("`")[1])
    return names


def test_runbook_alarm_table_names_exactly_the_class_array() -> None:
    script_names = set(_class_array())
    assert len(script_names) == 9, script_names
    assert _runbook_alarm_names() == script_names


def test_every_growth_metric_is_listed_as_growth_class() -> None:
    metrics = ("wal", "db_size", "root_fs", "data_fs")
    expected = {f"growth_{m}" for m in metrics} | {"growth_uncheckable"}
    listed = {name for name, cls in _class_array().items() if cls == "growth"}
    assert listed == expected
    source = (_REPO_ROOT / "scripts" / _GROWTH_TOOL).read_text(encoding="utf-8")
    assert f"METRICS = {metrics}".replace("'", '"') in source


# --- backup_health_cron.sh: the sampler and the two flags -----------------------

_GLUE_REQUIRED = (
    "--env-file",
    "--url-key",
    "--pgdata",
    "--system-stamp",
    "--base-dir",
    "--backup-root",
    "--growth-file",
    "--stale-flag",
    "--growth-flag",
    "--log",
)


@pytest.fixture
def glue(tmp_path: Path) -> GlueLayout:
    """Glue with the checker, ``logger`` and the sampling tools stubbed."""
    return make_glue(
        tmp_path / "root",
        growth_flag="GROWTH-ANOMALY",
        stale_flag="BACKUP-STALE",
        log="health.log",
    )


def _stale_run(*names: str) -> list[str]:
    return [
        *(f"FAIL {name}: x" for name in names),
        f"FAILED stale={','.join(names)} growth=",
        f"FLAGS stale={len(names)} growth=0",
    ]


_GROWTH_RUN = [
    _GROWTH_FAIL,
    "FAILED stale= growth=growth_wal",
    "FLAGS stale=0 growth=1",
]


class TestGlueArguments:
    @pytest.mark.parametrize("missing", _GLUE_REQUIRED)
    def test_each_required_argument_is_named_when_missing(self, missing: str) -> None:
        args = []
        for name in _GLUE_REQUIRED:
            if name != missing:
                args += [name, "x"]
        result = subprocess.run(
            [str(GLUE), *args], capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 2
        assert missing in result.stderr

    @pytest.mark.parametrize("unknown", ["--frobnicate", "--flag", "--wal-dir"])
    def test_unknown_argument_refused(self, unknown: str) -> None:
        result = subprocess.run(
            [str(GLUE), unknown, "x"], capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 2
        assert "unknown argument" in result.stderr


class TestGlueFlags:
    def test_healthy_writes_no_flag_and_one_log_line(self, glue: GlueLayout) -> None:
        result = glue.run()
        assert result.returncode == 0, result.stderr
        assert not glue.stale_flag.exists()
        assert not glue.growth_flag.exists()
        assert len(glue.log.read_text().splitlines()) == 1
        assert glue.journal_lines() == []

    def test_stale_only_writes_stale_flag_not_growth_flag(
        self, glue: GlueLayout
    ) -> None:
        glue.stub_checker(_stale_run("weekly_run_failed"), 1)
        result = glue.run()
        assert result.returncode == 1
        assert not glue.growth_flag.exists()
        assert glue.stale_flag.read_text().startswith("A BACKUP TIER IS STALE")
        assert glue.journal_lines() == ["BACKUP-STALE raised: weekly_run_failed"]

    def test_growth_flag_raised_then_cleared_one_line_each(
        self, glue: GlueLayout
    ) -> None:
        glue.stub_checker(_GROWTH_RUN, 1)
        glue.run()
        glue.run()
        assert glue.growth_flag.read_text().startswith("ABNORMAL GROWTH")
        assert _GROWTH_FAIL in glue.growth_flag.read_text()
        assert not glue.stale_flag.exists()
        assert glue.journal_lines() == ["GROWTH-ANOMALY raised: growth_wal"]
        assert len(glue.log.read_text().splitlines()) == 2

        glue.stub_checker([CHECKER_PASS, CHECKER_FLAGS_OK], 0)
        assert glue.run().returncode == 0
        assert not glue.growth_flag.exists()
        assert glue.journal_lines()[1:] == ["GROWTH-ANOMALY cleared"]

    def test_both_cleared_on_healthy_run(self, glue: GlueLayout) -> None:
        glue.growth_flag.write_text("old content")
        glue.stale_flag.write_text("old content")
        result = glue.run()
        assert result.returncode == 0
        assert not glue.growth_flag.exists()
        assert not glue.stale_flag.exists()
        assert sorted(glue.journal_lines()) == [
            "BACKUP-STALE cleared",
            "GROWTH-ANOMALY cleared",
        ]

    def test_missing_url_raises_stale_only_and_still_runs_the_checker(
        self, glue: GlueLayout
    ) -> None:
        glue.env_file.write_text("OTHER=1\n")
        result = glue.run()
        assert result.returncode == 1
        assert not glue.growth_flag.exists()
        assert "FAIL cannot_check: MT_TIMESCALE" in glue.stale_flag.read_text()
        assert len(glue.stubs.calls("check_backup_health.sh")) == 1
        assert glue.stubs.calls("psql") == []
        assert glue.samples() == []
        assert glue.journal_lines() == ["BACKUP-STALE raised: cannot_check"]

    def test_checker_without_summary_raises_stale(self, glue: GlueLayout) -> None:
        glue.stub_checker(["bash: something exploded"], 127)
        result = glue.run()
        assert result.returncode == 1
        assert not glue.growth_flag.exists()
        assert "cannot_check" in glue.stale_flag.read_text()
        assert "something exploded" in glue.stale_flag.read_text()
        assert glue.journal_lines() == ["BACKUP-STALE raised: cannot_check"]


class TestGlueMixedClasses:
    def test_each_flag_journal_line_names_only_its_own_class(
        self, glue: GlueLayout
    ) -> None:
        glue.stub_checker(
            [
                "FAIL growth_wal: x",
                "FAIL system_backup_stale: y",
                "FAIL weekly_run_failed: z",
                "FAILED stale=system_backup_stale,weekly_run_failed growth=growth_wal",
                "FLAGS stale=2 growth=1",
            ],
            1,
        )
        result = glue.run()
        assert result.returncode == 1
        assert sorted(glue.journal_lines()) == [
            "BACKUP-STALE raised: system_backup_stale weekly_run_failed",
            "GROWTH-ANOMALY raised: growth_wal",
        ]

    def test_the_glue_failures_join_the_checker_names(self, glue: GlueLayout) -> None:
        glue.stubs.add("psql", "exit 2")
        glue.stub_checker(_GROWTH_RUN, 1)
        glue.run()
        assert glue.journal_lines() == ["GROWTH-ANOMALY raised: growth_wal growth"]
        assert (
            glue.growth_flag.read_text().splitlines()[-1]
            == "FAILED stale= growth=growth_wal,growth"
        )


class TestGlueSampler:
    def test_appends_the_cluster_sample(self, glue: GlueLayout) -> None:
        assert glue.run().returncode == 0
        (row,) = glue.samples()
        assert row[1:] == ["-", str(SAMPLED_DB_BYTES), "-", "-"]
        assert glue.stubs.calls("df") == []
        assert glue.stubs.calls("du") == []

    def test_filesystems_leave_out_the_backup_root(self, glue: GlueLayout) -> None:
        assert glue.run("--sample-filesystems").returncode == 0
        (row,) = glue.samples()
        assert row[1:] == [
            str(SAMPLED_WAL_BYTES), str(SAMPLED_DB_BYTES), "5000", "4900",
        ]  # fmt: skip
        assert [c.argv[-1] for c in glue.stubs.calls("df")] == ["/", str(glue.root)]
        (du,) = glue.stubs.calls("du")
        assert du.argv == ("-sb", str(glue.root))

    def test_wal_is_the_folder_size_never_the_volume_written(
        self, glue: GlueLayout
    ) -> None:
        # 643 GiB written in a day by a bulk load raised the alarm while pg_wal
        # stayed at 1 GiB (2026-12-26).
        glue.run("--sample-filesystems")
        queries = [" ".join(c.argv) for c in glue.stubs.calls("psql")]
        assert sum("pg_ls_waldir()" in q for q in queries) == 1
        assert not any("lsn" in q for q in queries)

    @pytest.mark.parametrize(
        ("tool", "body"),
        [
            ("psql", "exit 2"),
            ("df", "exit 1"),
            ("du", "exit 1"),
            ("psql", "echo not-a-number nor-this"),
        ],
        ids=["psql", "df", "du", "append"],
    )
    def test_a_failed_step_raises_growth_and_appends_nothing(
        self, glue: GlueLayout, tool: str, body: str, request: pytest.FixtureRequest
    ) -> None:
        step = request.node.callspec.id
        glue.stubs.add(tool, body)
        result = glue.run("--sample-filesystems")
        assert result.returncode == 1
        assert glue.samples() == []
        assert f"FAIL growth: sample failed ({step})" in glue.growth_flag.read_text()
        assert not glue.stale_flag.exists()
        assert glue.journal_lines() == ["GROWTH-ANOMALY raised: growth"]

    def test_a_sunday_base_does_not_count_as_data_growth(
        self, glue: GlueLayout
    ) -> None:
        sizes = glue.root.parent / "sizes"
        sizes.mkdir()
        glue.stubs.add(
            "df",
            f'if [ "${{@: -1}}" = / ]; then n=root; else n=fs; fi\n'
            f'echo Used; cat "{sizes}/$n"',
        )
        glue.stubs.add("du", f'printf "%s\\t%s\\n" "$(cat "{sizes}/backup")" "$2"')

        def sample_a_day(base_bytes: int) -> None:
            _shift_samples_a_day_back(glue.growth_file)
            (sizes / "root").write_text(f"{100 * _GIB}\n")
            (sizes / "fs").write_text(f"{800 * _GIB + base_bytes}\n")
            (sizes / "backup").write_text(f"{300 * _GIB + base_bytes}\n")
            assert glue.run("--sample-filesystems").returncode == 0

        for _ in range(5):
            sample_a_day(0)
        sample_a_day(150 * _GIB)  # the new base, beside the old one
        assert {row[4] for row in glue.samples()} == {str(500 * _GIB)}
        checked = subprocess.run(
            [
                str(_REPO_ROOT / "scripts" / _GROWTH_TOOL), "check",
                "--file", str(glue.growth_file), "--ratio", "3",
                "--floor-gib", "5", "--min-history-days", "3",
            ],
            capture_output=True, text=True, timeout=30, check=True,
        )  # fmt: skip
        assert "PASS growth: data_fs 24h 0.0 GiB" in checked.stdout.splitlines()


def _shift_samples_a_day_back(path: Path) -> None:
    if not path.exists():
        return
    rows = []
    for line in path.read_text().splitlines():
        stamp, _, rest = line.partition("\t")
        earlier = datetime.fromisoformat(stamp) - timedelta(days=1)
        rows.append(f"{earlier:%Y-%m-%dT%H:%M:%SZ}\t{rest}\n")
    path.write_text("".join(rows))


class TestGlueUrlKey:
    """Slice 227: --url-key names the env key read; absent means production's."""

    @pytest.fixture(autouse=True)
    def two_urls(self, glue: GlueLayout) -> None:
        glue.env_file.write_text(
            f'MT_TIMESCALE_MAINTENANCE_URL="postgresql://m:{STUB_PASSWORD}@h/maindb"\n'
            f'MT_TICK_MAINTENANCE_URL="postgresql://t:{STUB_PASSWORD}@h/tickdb"\n'
        )

    @pytest.mark.parametrize(
        ("extra", "database"),
        [
            ((), "maindb"),
            (("--url-key", "MT_TICK_MAINTENANCE_URL"), "tickdb"),
        ],
        ids=["production", "tick"],
    )
    def test_named_key_reaches_the_sampler_through_the_environment(
        self, glue: GlueLayout, extra: tuple[str, ...], database: str
    ) -> None:
        result = glue.run(*extra)
        assert result.returncode == 0, result.stderr
        (call,) = glue.stubs.calls("psql")
        assert call.pg_env["PGDATABASE"] == database
        assert call.pg_env["PGPASSWORD"] == STUB_PASSWORD

    def test_no_url_in_any_argv_and_none_for_the_checker(
        self, glue: GlueLayout
    ) -> None:
        glue.run()
        for call in glue.stubs.calls():
            assert not any(
                "postgresql://" in arg or STUB_PASSWORD in arg for arg in call.argv
            ), call
        (checker,) = glue.stubs.calls("check_backup_health.sh")
        assert "--db-url" not in checker.argv
        assert checker.pg_env == {}

    def test_an_unusable_url_fails_the_sample_without_naming_it(
        self, glue: GlueLayout
    ) -> None:
        glue.env_file.write_text(
            f'MT_TIMESCALE_MAINTENANCE_URL="mysql://m:{STUB_PASSWORD}@h/db"\n'
        )
        result = glue.run()
        assert result.returncode == 1
        assert "sample failed (url)" in glue.growth_flag.read_text()
        assert STUB_PASSWORD not in glue.log.read_text()
        assert glue.stubs.calls("psql") == []

    def test_missing_key_names_it(self, glue: GlueLayout) -> None:
        result = glue.run("--url-key", "MT_NOT_THERE_URL")
        assert result.returncode != 0
        assert "cannot_check: MT_NOT_THERE_URL not found" in glue.log.read_text()
        assert glue.stale_flag.exists()

    @pytest.mark.parametrize("key", ["mt_lower", "TIMESCALE_URL", "MT_A;rm", ""])
    def test_bad_key_exits_2(self, glue: GlueLayout, key: str) -> None:
        result = glue.run("--url-key", key)
        assert result.returncode == 2
        assert "--url-key" in result.stderr
        assert not glue.log.exists()
