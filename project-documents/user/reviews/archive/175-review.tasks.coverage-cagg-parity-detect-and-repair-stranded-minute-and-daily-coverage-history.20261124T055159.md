---
docType: review
layer: project
reviewType: tasks
slice: coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history
conventionsSource: none
projectRules: [general.md]
project: trading-data
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261123
dateUpdated: 20261123
reviewedSha: b6de30027c0f67f2eaad3cf3ce68998dc51ce695
reviewedBlob: c99f221612a666656e995738aba171a0bc6d0029
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 56
injected:
  - key: input
    path: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md"
    chars: 30922
    sha256: 271ad4860e465cad0e379bbe5e03d313c3f89785b4418f16a270bfcbb198e743
    whole: true
  - key: against
    path: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md"
    chars: 32774
    sha256: 4464a1a662b3a998f3f8fb2488eb3d034bef193c0e3c714f3e34abaf3f0424b7
    whole: true
filesRead:
  - "src/manta_trading/market/maintenance/coverage_rebuild.py"
  - "src/manta_trading/market/maintenance/cagg_parity.py"
  - "src/manta_trading/market/maintenance/cagg_repair.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/cli/commands/health.py"
  - "scripts/cutover_common.py"
  - ".github/workflows/ci.yml"
  - "test/unit/cli/commands/test_data_health.py"
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - "test/integration/test_coverage_rebuild_sweep.py"
  - "src/manta_trading/constants.py"
searches:
  - "grep def plan_windows|class SubWindow|def assert_coverage_index_scheduled|def assert_policies_paused|def family_view|def family_source|class CoverageFamily|^REBUILD_SUBWINDOW|^REBUILD_STATEMENT_TIMEOUT|class RebuildResult|def _window_is_materialized|class PreflightError|def resolve_cagg_jobs|class CaggJo\u2026 in /home/manta/source/repos/manta/trading-data/src"
  - "grep verify_coverage|_print_coverage_verification|_refresh_windows|CoverageResumeError in /home/manta/source/repos/manta/trading-data"
  - "grep COVERAGE_BUCKET_ORIGIN|COVERAGE_BUCKET_INTERVAL|COVERAGE_REFRESH_START_OFFSET|MINUTE_CAGG_MAINTENANCE_STATEMENT_TIMEOUT|COVERAGE_SOURCE_TABLE|MINUTE_CAGG_REFRESH_START_OFFSET in /home/manta/source/repos/manta/trading-data/src"
  - "grep def _resolve_url_or_exit|def _get_maintenance_url|PreflightError|_CAGG_MAINTENANCE_STANDING_RULE =|^from manta_trading.market.maintenance|CoverageRebuildError|def data_health|QueryCanceled|OperationalError|caggs_app\\.command|@caggs_app|def rebuild_coverage_cmd|def caggs_verify|--granularity|--json in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep def data_health|def gather|check_cagg_freshness|check_coverage|value parity|check_value|def health_|QueryCanceled|ProgrammingError|psycopg.errors in /home/manta/source/repos/manta/trading-data/src"
  - "grep _CAGG_MAINTENANCE_STANDING_RULE|ENV_FILE|NOTES_DIR|SERVE_URL|def verify_migrate_target|def verify_same_database in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep row_factory|dict_row|row\\[0\\]|row\\[\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/maintenance/status_coverage.py"
  - "grep def check_value_parity|def gather_value_parity|row_factory|dict_row|fetchone|\\[0\\]|\\[\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health_value_parity.py"
  - "grep row_factory|dict_row in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health_off_tape.py"
  - "list_files test/**/{test_coverage_rebuild,test_cagg_parity,test_data_health,test_data_caggs,test_coverage_rebuild_sweep,test_cagg_repair_target_next,test_cutover_172,test_167_data_status_nfr,test_policy_advances_head,test_health_coverage,test_coverage_parity,test_coverage_jobs,coverage_fixtures,test_cutover_17\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep def test_rebuild_daily_next_raises_before_any_query|def test_rebuild_checks_the_targets_parent|class _FakeConn|rebuild_coverage\\(|def test_gather_produces_a_session_mass_check_and_no_quota_check|check_value_parity|gather_value_parity in /home/manta/source/repos/manta/trading-data/test"
  - "grep _NFR_SECONDS|^def test_|nfr|NFR in /home/manta/source/repos/manta/trading-data/test/load"
  - "grep no tool detects or repairs|accepted residual|_CAGG_MAINTENANCE_STANDING_RULE|365-day|R2a|R2b|alter_job\\(|stay exact regardless|pg_try_advisory_lock|220_000_001|262_000_001|220_000_002|COVERAGE_REPAIR_LOCK|caggs verify|caggs repair in /home/manta/source/repos/manta/trading-data"
  - "grep load|MT_RUN_LOAD_TESTS|pytest in /home/manta/source/repos/manta/trading-data/.github"
  - "grep residual|coverage lag|advisory in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-arch.data-quality-operations.md"
  - "grep pg_advisory_lock|pg_try_advisory_lock|pg_advisory_unlock in /home/manta/source/repos/manta/trading-data/src"
  - "list_files {.github/**,.gitlab-ci.yml,Makefile,.pre-commit-config.yaml,.circleci/**,.woodpecker/**} in /home/manta/source/repos/manta/trading-data"
  - "grep accepted|coverage cagg|coverage_cagg|minute_coverage in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-arch.data-quality-operations.md"
  - "grep ^def _apply_migrations|^def _seed|^def _pause_coverage_jobs|^def _connect|^def _rows|^SYMBOL|^START|^SPAN|^SUBWINDOW|^def test_|^_SUBWINDOW|^_SYMBOL|^_START|^_SPAN in /home/manta/source/repos/manta/trading-data/test/integration/test_coverage_rebuild_sweep.py"
  - "grep def ephemeral_db|MT_TIMESCALE_TEST_URL in /home/manta/source/repos/manta/trading-data/test"
  - "grep mt data caggs|rebuild-coverage|repair-coverage|caggs verify|caggs repair in /home/manta/source/repos/manta/trading-data/README.md"
  - "grep follow-up|candidate|hourly|backfill|rollup parity|automatic coverage|coverage refresh in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep class HealthCheck|^EXIT_UNAVAILABLE|^EXIT_HEALTHY|^EXIT_UNHEALTHY in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
  - "grep 0640|manta-trading\\b.*group|group manta-trading|chmod .*manta-trading.env|mode 0640 in /home/manta/source/repos/manta/trading-data"
  - "grep ^## \\[Unreleased\\]|^## \\[ in /home/manta/source/repos/manta/trading-data/CHANGELOG.md"
  - "grep 175|coverage parity|repair-coverage in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep verify|head_within|head_lag|_print_coverage|rebuild-coverage|rebuild_coverage|exit_code == 1|exit_code == 0 in /home/manta/source/repos/manta/trading-data/test/integration/test_cagg_repair_target_next.py"
  - "grep verify|rebuild|coverage in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_data_caggs.py"
  - "grep _TimeoutConnection|psycopg.connect|statement_timeout|def test_ in /home/manta/source/repos/manta/trading-data/test/unit/market/test_cagg_parity.py"
  - "grep detects or repairs|no tool|detect or repair|repairs it in /home/manta/source/repos/manta/trading-data"
  - "grep REFERENCES instruments|REFERENCES\\s+instruments|FOREIGN KEY.*instruments|references instruments in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep def _cli|def cli_runner|CliRunner|_cli\\( in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_data_caggs.py"
  - "grep INSTALL_DIR|/opt/manta-trading|CHECKOUT|checkout_path|project_root in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep minute_count|AS bars\\b|\\bbars\\b.*coverage|SUM\\(bars\\)|count\\(\\*\\) AS bars|first_bucket|last_bucket in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep class StepFailed|class Step\\b|^def step|def _mt|def run_step|except Exception|traceback|def main|__main__ in /home/manta/source/repos/manta/trading-data/scripts/cutover_172_eligible_rollups.py"
  - "grep patch\\(|import cutover|from cutover|_mt|def test_ in /home/manta/source/repos/manta/trading-data/test/unit/test_cutover_172.py"
  - "grep MT_RUN_LOAD_TESTS|def prod_shaped_db|skip|_PRE_167_RAW_SCAN_SECONDS\\s*= in /home/manta/source/repos/manta/trading-data/test/load"
  - "grep advisory|hashtext|LOCK_KEY\\s*=|lock_key\\s*= in /home/manta/source/repos/manta/trading-data"
  - "grep pg_advisory|pg_try_advisory|hashtext|hashtextextended|def advisory_lock|key in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/locking.py"
  - "grep     def test_|^def test_|verify_coverage\\( in /home/manta/source/repos/manta/trading-data/test/integration/test_coverage_rebuild_sweep.py"
sectionsInDocument: 14
sectionsCovered: 14
effort: xhigh
turns: 57
promptTokens: 3598876
cachedTokens: 3375592
cacheWriteTokens: 223236
completionTokens: 141345
durationSeconds: 598.8
costUsd: 0.603346
costBasis: provider
runId: run-20261124-p5-8ecc1175
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: fail
    category: sequencing
    summary: "Tasks 4 and 5 create an import cycle between `coverage_jobs` and `coverage_rebuild`"
    location: "src/manta_trading/market/maintenance/coverage_rebuild.py:61"
  - id: F002
    severity: concern
    category: existing-code
    summary: "Task 8 wires a tuple-row connection into code that reads rows by name"
    location: "src/manta_trading/cli/commands/health.py:297"
  - id: F003
    severity: concern
    category: error-handling
    summary: "Task 8 would catch `QueryCanceled` inside the savepoint, which breaks the savepoint and the health run"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:238"
  - id: F004
    severity: concern
    category: sequencing
    summary: "Task 4 does not say the pauses sit inside the `try` that resumes them"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:133"
  - id: F005
    severity: concern
    category: scope
    summary: "Task 6 misses one of the four `verify_coverage` call sites in the sweep tests"
    location: "test/integration/test_coverage_rebuild_sweep.py:184"
  - id: F006
    severity: concern
    category: fixtures
    summary: "The \"fully refreshed\" starting state for the fixtures has no helper"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:92"
  - id: F007
    severity: concern
    category: test-coverage
    summary: "The \"unmaterialized buckets stay ok\" test would pass for the wrong reason"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:119"
  - id: F008
    severity: concern
    category: test-coverage
    summary: "Task 6's CLI test expects the constant's name in output, not the reason it prints"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:190"
  - id: F009
    severity: concern
    category: design-consistency
    summary: "`repair-coverage`'s parity runs under the 600 s repair timeout, not the 90 s parity timeout"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:202"
  - id: F010
    severity: concern
    category: error-handling
    summary: "A pending window during an active repair fails health with a fix that cannot run"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:233"
  - id: F011
    severity: concern
    category: unverified-requirement
    summary: "The runnable command's checkout path has no source in the code"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:236"
  - id: F012
    severity: concern
    category: test-coverage
    summary: "The load test passes only when `MT_RUN_LOAD_TESTS=1` is set"
    location: "test/load/test_167_data_status_nfr.py:54"
  - id: F013
    severity: concern
    category: ci
    summary: "The NFR load test has no CI gate"
    location: ".github/workflows/ci.yml:3"
  - id: F014
    severity: concern
    category: test-coverage
    summary: "The \"no mutation path\" criterion has no check"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:101"
  - id: F015
    severity: concern
    category: scope
    summary: "The cutover's `after` step does not check that the coverage jobs are scheduled"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:271"
  - id: F016
    severity: concern
    category: docs
    summary: "The architecture amendment replaces a paragraph that does not exist"
    location: "project-documents/user/architecture/140-arch.data-quality-operations.md:150"
  - id: F017
    severity: concern
    category: docs
    summary: "Task 11's verification grep matches nothing, so the check is vacuous"
    location: "src/manta_trading/constants.py:941"
  - id: F018
    severity: concern
    category: proportionality
    summary: "Tasks 4, 5 and 7 test the same lock, resume and dry-run behaviour at three layers"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:160"
  - id: F019
    severity: note
    category: sequencing
    summary: "`CoverageResumeError` is used but never defined by any task"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:135"
  - id: F020
    severity: note
    category: sequencing
    summary: "Task 2's commit ships helpers that no test in the task exercises"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:97"
  - id: F021
    severity: note
    category: existing-code
    summary: "Task 3 re-declares a time-column map that already exists privately"
    location: "src/manta_trading/market/maintenance/coverage_rebuild.py:123"
  - id: F022
    severity: note
    category: design-consistency
    summary: "Task 5's `_refresh_windows` signature differs from the design, and the file grows past its limit"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:150"
  - id: F023
    severity: note
    category: unverified-requirement
    summary: "Task 9's `verify_same_database` needs a key argument the task does not name"
    location: "scripts/cutover_common.py:275"
  - id: F024
    severity: note
    category: proportionality
    summary: "Tasks 7 and 8 are large, though cohesive"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:196"
  - id: F025
    severity: note
    category: scope
    summary: "The production cutover and deploy are not tasks"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:303"
  - id: F026
    severity: note
    category: unverified-requirement
    summary: "The context points to \"memory notes\" the implementer cannot read"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:62"
  - id: F027
    severity: pass
    category: uncategorized
    summary: "Task 6 does not depend on Task 7's exit-code keyword"
    location: "src/manta_trading/cli/commands/data.py:3945"
  - id: F028
    severity: pass
    category: uncategorized
    summary: "Repair's pause does not trip the pre-flight"
    location: "src/manta_trading/market/maintenance/coverage_rebuild.py:375"
  - id: F029
    severity: pass
    category: uncategorized
    summary: "Lock keys and the lock position are consistent with the code"
    location: "test/unit/market/test_coverage_rebuild.py:321"
  - id: F030
    severity: pass
    category: uncategorized
    summary: "Cutover assumptions hold against the code"
    location: "scripts/cutover_common.py:35"
---

# Review: tasks — slice 175

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Tasks 4 and 5 create an import cycle between `coverage_jobs` and `coverage_rebuild`

Task 4 (task file l.131–132) has `paused_coverage_jobs(conn, family: CoverageFamily)` call `family_view`, and both are defined in `coverage_rebuild.py`. Task 5 (l.151, l.154) has `rebuild_coverage` and `repair_coverage` in that module call `coverage_repair_lock` and `paused_coverage_jobs` from the new `coverage_jobs.py`. Each module then needs a top-level import of the other. Whichever loads first sees a partly initialised module and raises `ImportError`. The plan does not say how to break this. Taking the view name in `paused_coverage_jobs` and `coverage_job_state`, with callers resolving it through `family_view`, removes the dependency, because `coverage_jobs.py` then imports nothing from `coverage_rebuild`.

### [CONCERN] Task 8 wires a tuple-row connection into code that reads rows by name

`data_health` opens `psycopg.connect(...)` with no `row_factory`, then passes that connection to `gather` (l.297–301). Existing health checks index tuples (`health_value_parity.py:151`, `row[0]`). The helpers the plan reuses read by name: `_source_bounds` does `row["lo"]` (`coverage_rebuild.py:240`), and `resolve_cagg_jobs` does `row["job_id"]` (`cagg_repair.py:148`). The plan never says which row style `compute_coverage_parity` or `coverage_job_state` must use under `check_coverage_parity`. A dict-style implementation raises `TypeError` on every health run. `data_health` catches only `psycopg.Error` (`health.py:302`), so that error escapes as a traceback. Task 8's unit tests patch `compute_coverage_parity`, so only the integration test would catch it. The plan should require positional access or `conn.cursor(row_factory=dict_row)` inside `check_coverage_parity`.

### [CONCERN] Task 8 would catch `QueryCanceled` inside the savepoint, which breaks the savepoint and the health run

Steps 1–4 (l.238–241) sit inside `with conn.transaction():`. Step 5 (l.242) says to return a failing line on `QueryCanceled` and not re-raise. If that catch sits inside the `with` block, the block exits without an exception and issues `RELEASE SAVEPOINT` on an aborted transaction. As I read psycopg, that raises `InFailedSqlTransaction` at the `with` exit. `data_health` catches `psycopg.Error`, so the whole run exits 2, when D5 says one failing line and the rest of `gather` should continue. The catch belongs around the `with` block. A unit test that patches `compute_coverage_parity` with a mock connection would not catch this.

### [CONCERN] Task 4 does not say the pauses sit inside the `try` that resumes them

Step 2 pauses each job and step 3 resumes "in finally". The task does not say the `try` opens before the first pause. If the second `alter_job` fails, the first job stays paused. Design state 2 (l.179) requires the `finally` to resume every job the call resolved, and Task 7's exit 5 relies on that. The `try` must open before step 2.

### [CONCERN] Task 6 misses one of the four `verify_coverage` call sites in the sweep tests

Task 6 (l.183–187) lists three tests to rewrite. The module calls `verify_coverage` at line 184 (inside `test_materializes_the_full_span`, l.169), 314, 334 and 368. The design (l.216) says four. Task 7 deletes the function and requires `grep -rn verify_coverage src test scripts` to return nothing (l.215), so Task 7's check fails on line 184. Add `test_materializes_the_full_span` to Task 6's list.

### [CONCERN] The "fully refreshed" starting state for the fixtures has no helper

Task 2's `strand_one_window` requires both coverage caggs to be "fully refreshed" first, and Task 3's "Fully refreshed seeded database" (l.117) requires the same. The existing `_seed` does the reverse: it drops the coverage cagg chunks (`test/integration/test_coverage_rebuild_sweep.py:127–132`), so the caggs start empty. No task adds a refresh helper. The plan should specify it, for example `CALL refresh_continuous_aggregate(view, NULL, NULL)` on both coverage caggs, and whether the jobs are paused at that point.

### [CONCERN] The "unmaterialized buckets stay ok" test would pass for the wrong reason

With one recent source row and no older history, the first row falls at or after the boundary, so step 2 returns `NO_HISTORY`, and `ok` is True. The assertion passes without judging any window that contains an unrefreshed bucket inside the policy window. The design's shape (l.284) needs seeded, refreshed history plus one recent row that is not refreshed. The test should assert on judged windows under that shape.

### [CONCERN] Task 6's CLI test expects the constant's name in output, not the reason it prints

Line 190 says the empty-source run "prints `SOURCE_EMPTY`". Task 3 (l.103) defines `SOURCE_EMPTY = "source empty"`, and the design (l.143–146) says the printed reason is `source empty`. The printer will not print the identifier, so as written the assertion fails or the printer is changed to match the test. Assert on the constant's value.

### [CONCERN] `repair-coverage`'s parity runs under the 600 s repair timeout, not the 90 s parity timeout

The connection is `_TimeoutConnection(url, autocommit=True, statement_timeout=REBUILD_STATEMENT_TIMEOUT)`, so the pre-check and the post-repair recompute run at 600 s. D2's table (design l.203–206) says `COVERAGE_PARITY_STATEMENT_TIMEOUT` applies to "the parity check, per family", and `--verify` uses 90 s (Task 6, l.176). The plan should say which timeout each parity call uses inside `repair-coverage`.

### [CONCERN] A pending window during an active repair fails health with a fix that cannot run

A pending window fails the parity line and recommends `repair-coverage`, even while the repair lock is held. The job-state case is exempted while the lock is held (l.234), but nothing exempts the parity case. An hourly health run during a multi-minute repair reports a false failure and recommends a command that exits 2 because the lock is held. The plan should either pass with "repair in progress" when `lock_held` is true, or state that the false failure is accepted.

### [CONCERN] The runnable command's checkout path has no source in the code

The message must contain `cd <trading-data checkout>`, but nothing under `src/manta_trading` provides a checkout or install path. The only `/opt/manta-trading` constant is in `scripts/cutover_common.py:27`. The plan should name where the path comes from, and what happens when it is unset. Otherwise the implementer will hard-code a path or leave a placeholder.

### [CONCERN] The load test passes only when `MT_RUN_LOAD_TESTS=1` is set

The module is skipped unless `MT_RUN_LOAD_TESTS=1` (l.54–56). Task 10 (l.302) says "passes under `_NFR_SECONDS`" and to record the measured number. A default run reports skipped and records nothing. The step should name the variable and require the recorded number.

### [CONCERN] The NFR load test has no CI gate

The only CI workflow runs on version-tag pushes and publishes the package. It runs no test tier. Task 10 runs the load test once by hand and adds no CI wiring. The rule is that a load-test task requires a CI-wiring task that gates on it. Either add the gate, or state that load tests are manual by convention for this repo and why.

### [CONCERN] The "no mutation path" criterion has no check

Task 3 says the parity module must contain no `CALL`, `INSERT`, `UPDATE`, `alter_job` or DDL, but no step verifies it. Task 10 (l.303) requires every design criterion to map to a checked test, so this one cannot be satisfied. Add a source-scan test or a grep step.

### [CONCERN] The cutover's `after` step does not check that the coverage jobs are scheduled

The design's Integration Requirements (l.306) require both coverage jobs to be scheduled after the cutover. The `after` step runs only `--verify`. Repair's read-back (Task 7, step 5) makes this true when repair exits 0, but the cutover report never shows it. Add the `scheduled` check to `after`.

### [CONCERN] The architecture amendment replaces a paragraph that does not exist

Task 11 (l.308) says to replace the coverage "accepted residual" paragraph in `140-arch`. That phrase is not in the file. "This residual is accepted" appears only in the slice design (l.135). The nearest coverage text in `140-arch` is at lines 150–171. The task should name the paragraph it replaces.

### [CONCERN] Task 11's verification grep matches nothing, so the check is vacuous

The phrase in the code is "no tool currently detects or repairs it", and it appears once, in the DAILY docstring. The grep at Task 11 l.327 searches for "no tool detects or repairs", which never matches. Task 11 l.321 also says both docstrings contain the phrase. The MINUTE docstring does not. Fix the grep to the real phrase and name the one docstring that has it.

### [CONCERN] Tasks 4, 5 and 7 test the same lock, resume and dry-run behaviour at three layers

Task 5's integration list (l.160–165) repeats Task 7's CLI list (l.217–221) for post-repair scheduling, the refresh-failure case and dry-run flags. Task 4 (l.140–143) and Task 7 (l.219–220) both test the lock refusal. Keep the CLI tests and drop the duplicates at the function level, or keep the function tests and reduce Task 7 to the exit-code mapping.

### [NOTE] `CoverageResumeError` is used but never defined by any task

Task 4 (l.135) raises it, and Task 7 maps it to exit 4, but no bullet says to define it or where. Name the module, which is `coverage_jobs.py`.

### [NOTE] Task 2's commit ships helpers that no test in the task exercises

`resume_coverage_jobs`, `job_states` and `strand_one_window` are committed under the Task 2 marker, but Task 2's only check is the existing sweep test. The first test that uses them is Task 3. Move the marker to after Task 3, or add a smoke test for the helpers.

### [NOTE] Task 3 re-declares a time-column map that already exists privately

`_TIME_COLUMN` already maps each family to its time column. Task 3 (l.106) says "time column per family" without saying to reuse it. Reuse it, or promote it, rather than declaring a second copy.

### [NOTE] Task 5's `_refresh_windows` signature differs from the design, and the file grows past its limit

The task signature is `(conn, view_name, windows, *, force, dry_run, progress, on_progress)`. The design (l.109) omits `dry_run` and `progress`. The task's version matches what the loop uses, so it is the better one; update the design. `coverage_rebuild.py` is 606 lines (confirmed), and this adds to it. Note that the import-cycle fix may also move this code.

### [NOTE] Task 9's `verify_same_database` needs a key argument the task does not name

Task 9 (l.267) names both guards but not which key each one is called with. `verify_migrate_target` defaults to `PRIMARY_URL_KEYS`, while `verify_same_database` takes a required `key`. Name the key.

### [NOTE] Tasks 7 and 8 are large, though cohesive

Task 7 covers URL threading, the command, a six-branch exit mapping, the deletion and nine CLI tests. Task 8 covers a new module, the wiring, a handler change and three test groups. Both can be done in one pass, so no split is needed. If Task 7 is split, the deletion and the sweep-test rewrite are the natural separate piece.

### [NOTE] The production cutover and deploy are not tasks

Task 10 defers the production items to Phase 7 release work, and Task 9's script carries them. This is consistent with the design. Note that the production success criteria are met only by running the script, which is outside this breakdown.

### [NOTE] The context points to "memory notes" the implementer cannot read

The known-failure list depends on memory notes, and "the load tier list" is not given. Task 10's "apart from the known flakes" depends on this list. Task 0 captures a baseline, which mitigates this, but the list itself should be written into the task file.

### [PASS] Task 6 does not depend on Task 7's exit-code keyword

`rebuild-coverage` has its own missing-URL check and exits 1 directly (`data.py:3945–3947`). It does not go through `_resolve_url_or_exit`, so Task 6 (l.179) can change it to exit 5 without Task 7's keyword.

### [PASS] Repair's pause does not trip the pre-flight

`assert_coverage_index_scheduled` checks the parent's refresh job, not the coverage cagg. `assert_policies_paused` checks the target's jobs, which repair has just paused. Pausing `minute_coverage` inside `repair_coverage` therefore passes the pre-flight, as intended.

### [PASS] Lock keys and the lock position are consistent with the code

The listed keys match the code (`data/tick/constants.py:242`, `:310`; `data/kalshi/constants.py:234`). Per-symbol locks use `hashtextextended` bigint keys (`data/locking.py:65`), so a clash with `175_000_001` is not realistic. `test_rebuild_checks_the_targets_parent` (l.321) and `test_rebuild_daily_next_raises_before_any_query` (l.337) both raise before the lock, so placing the lock after the pre-flight does not disturb them.

### [PASS] Cutover assumptions hold against the code

`SERVE_URL`, `NOTES_DIR`, `ENV_FILE`, `verify_migrate_target` and `verify_same_database` exist. `caggs verify`'s parity exit is 2 (`data.py:3497`), and `--json` exists on `rebuild-coverage` (`data.py:3908`) and `caggs verify` (`data.py:3571`). Task 9's `_mt` shape matches `cutover_172`'s (`_mt` at l.114, `Step`, `StepFailed`). The `0640 root:manta-trading` env-file mode is documented (`deploy/install-production.sh:183`), which supports Task 9's no-sudo read.

### Run Digest

- Response length: 26133 chars
- Response is newline-free: no
- Tool calls made: 56
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 57
- Tokens — prompt / cached / cache write / completion / reasoning: 3598876 / 3375592 / 223236 / 141345 / not computed
- Duration: 598.8 s
- Cost: $0.60 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 30
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 30
- Finding-shaped matches — surviving validation: 30
