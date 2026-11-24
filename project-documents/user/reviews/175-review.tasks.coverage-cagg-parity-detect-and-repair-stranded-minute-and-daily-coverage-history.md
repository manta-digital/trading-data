---
docType: review
layer: project
reviewType: tasks
slice: coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history
conventionsSource: none
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261123
dateUpdated: 20261123
reviewedSha: 59226fcf6496386979d1133099356f95e12b756f
reviewedBlob: 8269c99bc50274ad5844ee40e5b7632666ccd067
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 57
injected:
  - key: input
    path: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md"
    chars: 37925
    sha256: e05e7da8d4e5349cd816e2d5bc5476387b6c9f80fdff087cf054dc8430ecd4bd
    whole: true
  - key: against
    path: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md"
    chars: 33832
    sha256: ee1ab3947381fdecf1059023dc622b2a9d4427a8ca244255f39149f0ce10ff86
    whole: true
filesRead:
  - "src/manta_trading/market/maintenance/coverage_rebuild.py"
  - "src/manta_trading/market/maintenance/cagg_parity.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/market/maintenance/cagg_repair.py"
  - "test/unit/market/test_coverage_rebuild.py"
  - "test/unit/cli/commands/test_data_health.py"
  - "scripts/cutover_common.py"
  - "src/manta_trading/cli/commands/health.py"
  - "test/unit/cli/commands/test_data_caggs.py"
  - "scripts/cutover_172_eligible_rollups.py"
  - "test/integration/test_coverage_rebuild_sweep.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "test/integration/data/test_health_tick.py"
  - "test/integration/test_cagg_repair_target_next.py"
searches:
  - "grep verify_coverage|_print_coverage_verification|_TIME_COLUMN|FAMILY_TIME_COLUMN in /home/manta/source/repos/manta/trading-data"
  - "grep class _TimeoutConnection|MINUTE_CAGG_MAINTENANCE_STATEMENT_TIMEOUT|statement_timeout in /home/manta/source/repos/manta/trading-data/src"
  - "grep def resolve_cagg_jobs|class CaggJob|class PreflightError|class CoverageRebuildError|class RebuildResult|class SubWindow|def plan_windows|class CaggTarget|def family_view|def family_source|class CoverageFamily|def assert_policies_paused|def assert_coverage_index_scheduled|def _window_is_materialized|\u2026 in /home/manta/source/repos/manta/trading-data/src"
  - "grep COVERAGE_BUCKET_ORIGIN|COVERAGE_BUCKET_INTERVAL|COVERAGE_REFRESH_START_OFFSET|REBUILD_SUBWINDOW|REBUILD_STATEMENT_TIMEOUT|MINUTE_CAGG_REFRESH_START_OFFSET|MINUTE_CAGG_MAINTENANCE_STATEMENT_TIMEOUT|COVERAGE_SOURCE_TABLE in /home/manta/source/repos/manta/trading-data/src"
  - "grep ^def test_|^class |_FakeConn|^from |^import |coverage_rebuild import in /home/manta/source/repos/manta/trading-data/test/unit/market/test_coverage_rebuild.py"
  - "grep def test_|^def _|^from |^import |verify_coverage|REBUILD_SUBWINDOW =|SYMBOL|^START|^SPAN|SUBWINDOW =|pytestmark in /home/manta/source/repos/manta/trading-data/test/integration/test_coverage_rebuild_sweep.py"
  - "grep on:|tags|push|pull_request|schedule|pytest|test|load|jobs:|MT_RUN_LOAD in /home/manta/source/repos/manta/trading-data/.github/workflows"
  - "grep _NFR_SECONDS|MT_RUN_LOAD_TESTS|^def test_|skipif|^import|^from in /home/manta/source/repos/manta/trading-data/test/load/test_167_data_status_nfr.py"
  - "grep _PRE_167_RAW_SCAN_SECONDS\\s*[:=]|_NFR_SECONDS\\s*=|^def |^from |^import |gather|check_value_parity|check_coverage|session_mass|no_quota in /home/manta/source/repos/manta/trading-data"
  - "grep def gather|check_value_parity|coverage_freshness|freshness|lazy|from manta_trading.cli.commands|import health|HealthCheck\\b|class HealthCheck|def check_|psycopg\\.|QueryCanceled|OperationalError in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health.py"
  - "grep except \\(psycopg|OperationalError, psycopg|QueryCanceled|def data_health|def _resolve_url_or_exit|def _get_maintenance_url|exit_code|def _mt|as_owner|def _connect|def run_steps|class Context|class Step|class StepFailed|def _report|PRIMARY_URL_KEYS|ENV_FILE|SERVE_URL|NOTES_DIR|def verify_migrate_targ\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep ENV_FILE|manta-trading|0640|chown|chmod|install .*env|step 4|^# ?4|Step 4|== 4|4\\) in /home/manta/source/repos/manta/trading-data/deploy/install-production.sh"
  - "grep _CAGG_MAINTENANCE_STANDING_RULE|rebuild-coverage|verify_coverage|coverage in /home/manta/source/repos/manta/trading-data"
  - "grep _CAGG_MAINTENANCE_STANDING_RULE|no tool currently detects|no automated detection or remedy|[Uu]ntil #18 lands|ACCEPTED RESIDUAL in /home/manta/source/repos/manta/trading-data"
  - "grep caggs_app|def caggs_|\"verify\"|\"repair\"|--granularity|_TARGET_HELP|\"rebuild-coverage\"|@caggs_app|Exit\\(2\\)|granularity.*json|json_output.*verify|raise typer.Exit\\(exit_code\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep rebuild-coverage|rebuild_coverage|verify_coverage|coverage_rebuild|--verify|_TimeoutConnection|PreflightError|exit_code|CoverageRebuildError in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_data_caggs.py"
  - "grep rebuild.coverage|verify_coverage|coverage_rebuild|rebuild_coverage|CoverageParity|--verify|psycopg\\.connect|_psycopg in /home/manta/source/repos/manta/trading-data/test/integration/test_cagg_repair_target_next.py"
  - "grep _TimeoutConnection\\(|_get_maintenance_url\\(|_EXIT_PARITY_FAILURE\\s*=|EXIT_ in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep the remedy after a deep backfill|ACCEPTED RESIDUAL|stay exact regardless of coverage lag|regardless of coverage lag|mt data caggs|caggs verify|rebuild-coverage in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-arch.data-quality-operations.md"
  - "list_files project-documents/user/runbooks/{300,310}*.md in /home/manta/source/repos/manta/trading-data"
  - "grep rebuild-coverage|repair-coverage|caggs verify|caggs repair|caggs rebuild|mt data caggs|\\[Unreleased\\] in /home/manta/source/repos/manta/trading-data"
  - "grep backfill|hourly rollup|parity|follow-up|candidate in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep class WindowParity|DONE|PENDING|class CaggTarget|CURRENT =|NEXT = in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep json\\.loads|from cutover_172|from cutover_common|_mt\\(.*json in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep available|\"1d\"|start|limit|bars in /home/manta/source/repos/manta/trading-data/scripts/cutover_172_eligible_rollups.py"
  - "grep available|class .*Available|class .*Bar.*Response|bars:|bars\\b.*list|class SymbolDetail|class .*Symbol.*Response|\\bd1\\b|\"1d\"|one_day|daily: in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/responses.py"
  - "grep json\\.loads|json\\.dumps|parse|_json|def _read|loads in /home/manta/source/repos/manta/trading-data/scripts/cutover_173_eligible_rollup_swap.py"
  - "grep loads\\( in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep AS bars|bars,|minute_count|AS first_bucket|AS last_bucket|CREATE MATERIALIZED VIEW .*(minute_coverage|daily_coverage) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep 220_000_001|220_000_002|262_000_001|175_000_001|pg_try_advisory_lock|pg_advisory_lock in /home/manta/source/repos/manta/trading-data/src"
  - "grep R2a|R2b|365|7-day|7 day|alter_job.*minute_coverage|minute_coverage.*alter_job|cannot pause|2\\.21\\.3|2\\.29\\.1 in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks/300-cagg-maintenance-pausing.md"
  - "grep ^#+ .*Step|Step [0-9]|verify|rebuild-coverage|head|#18|health in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks/310-coverage-cagg-rebuild.md"
  - "grep def ephemeral_db in /home/manta/source/repos/manta/trading-data/test"
  - "grep COVERAGE|#18|issue #18|REFRESH_START_OFFSET|no tool|until in /home/manta/source/repos/manta/trading-data/test/unit/test_constants.py"
  - "grep REFERENCES instruments|REFERENCES public\\.instruments|FOREIGN KEY.*instruments in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep _TimeoutConnection|SET statement_timeout|MINUTE_CAGG_MAINTENANCE_STATEMENT_TIMEOUT in /home/manta/source/repos/manta/trading-data/test/unit/market/test_cagg_parity.py"
  - "grep registered_commands|command_names|len\\(checks\\)|len\\(names\\)|check names|\"cagg rebuild|gather\\(|data health|\\\"health\\\"|\\bhealth\\b.*invoke in /home/manta/source/repos/manta/trading-data/test"
  - "grep MAINTENANCE|maintenance_url|timescale_maintenance|def _cli|env= in /home/manta/source/repos/manta/trading-data/test"
sectionsInDocument: 14
sectionsCovered: 14
effort: xhigh
turns: 58
promptTokens: 4035389
cachedTokens: 3781983
cacheWriteTokens: 253360
completionTokens: 165937
durationSeconds: 689.9
costUsd: 0.741629
costBasis: provider
runId: run-20261124-p5-8ecc1175
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: pass
    category: coverage
    summary: "Every design success criterion has a task"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md"
  - id: F002
    severity: concern
    category: existing-code
    summary: "Task 8 misstates the existing gather test, which does not patch parity"
    location: "test/unit/cli/commands/test_data_health.py:600-641"
  - id: F003
    severity: concern
    category: state
    summary: "`rebuild_coverage` takes the lock after its pre-flight, which leaves a race"
    location: "src/manta_trading/market/maintenance/coverage_rebuild.py:435-438"
  - id: F004
    severity: concern
    category: interfaces
    summary: "`CoverageParity.pending` cannot supply the shortfall that Tasks 3 and 8 require"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:109"
  - id: F005
    severity: concern
    category: state
    summary: "The lock flag in `coverage_job_state` is lost when a view has no jobs"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:148"
  - id: F006
    severity: concern
    category: state
    summary: "The resume step in `paused_coverage_jobs` must try every job before it raises"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:145"
  - id: F007
    severity: concern
    category: testing
    summary: "The cutover's `--json` reads are unspecified and would fail on merged output"
    location: "scripts/cutover_172_eligible_rollups.py:114"
  - id: F008
    severity: concern
    category: release
    summary: "The load test has no CI gate, and the breakdown does not add one"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:312"
  - id: F009
    severity: concern
    category: release
    summary: "Release order is not recorded anywhere in the tasks"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:322"
  - id: F010
    severity: note
    category: proportionality
    summary: "`resume_coverage_jobs` has no consumer"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:96"
  - id: F011
    severity: note
    category: interfaces
    summary: "`repair_coverage`'s return value is under-specified"
    location: "src/manta_trading/market/maintenance/coverage_rebuild.py:191-214"
  - id: F012
    severity: note
    category: testing
    summary: "`check_coverage_parity` takes no `now`, so the `now` seam in `gather` does not reach parity"
    location: "test/integration/test_cagg_repair_target_next.py:280"
  - id: F013
    severity: note
    category: testing
    summary: "CLI tests need the maintenance URL set, and the task does not say so"
    location: "test/integration/test_cagg_repair_target_next.py:147"
  - id: F014
    severity: note
    category: interfaces
    summary: "`repair-coverage --dry-run` breaks the existing dry-run convention"
    location: "src/manta_trading/cli/commands/data.py:3794"
  - id: F015
    severity: note
    category: proportionality
    summary: "Exit codes are written as literals, not named constants"
    location: "src/manta_trading/cli/commands/data.py:3497"
  - id: F016
    severity: note
    category: proportionality
    summary: "Task 8's `SET LOCAL` read and restore duplicates an existing helper"
    location: "src/manta_trading/market/maintenance/cagg_freshness.py:224"
  - id: F017
    severity: note
    category: testing
    summary: "The no-mutation AST test will false-positive on prose and miss split SQL"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:124"
  - id: F018
    severity: note
    category: proportionality
    summary: "Some proportionality points"
    location: "project-documents/user/tasks/175-tasks.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:205"
---

# Review: tasks — slice 175

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [PASS] Every design success criterion has a task

I checked the Functional, Technical and Integration requirements in the design (lines 283–309) against Tasks 2–10. Each maps to a test or a cutover step. The two production criteria (cutover exit 0, health lines passing after deploy) are deferred to release in Task 10 (line 322). Each consumer task follows its producer: Task 3 → 4 → 5 → 6 → 7 → 8 → 9.

### [CONCERN] Task 8 misstates the existing gather test, which does not patch parity

Task 8 (line 269) says `test_gather_produces_a_session_mass_check_and_no_quota_check` "patches `manta_trading.cli.commands.health_coverage.check_coverage_parity` … and passes." It does not. The test patches freshness, catalog, candidate-session and value-parity fetch functions (lines 602–640) and then calls `gather(conn, _settings(), now=…)` on `self._conn(...)`, a mock. Nothing patches the parity check. Once `gather` calls it, the real check runs against that mock connection. The task should say "add this patch" and not "passes".

### [CONCERN] `rebuild_coverage` takes the lock after its pre-flight, which leaves a race

`rebuild_coverage` checks `assert_policies_paused` at lines 435–436. Task 5 (line 162) takes the repair lock only at the sweep. A `repair-coverage` that runs in the gap passes its own pause, refreshes, and resumes both jobs before the rebuild takes the lock. The rebuild then sweeps with the jobs scheduled, which is the overlap the design rules out ("so a rebuild and a repair can never overlap", design line 111). The unit tests Task 5 cites (`test_coverage_rebuild.py:321-347`) only need the family and parent checks to fail before any query. Re-running `assert_policies_paused` (and the parent check) inside the lock keeps them passing. Either make that change or justify the window.

### [CONCERN] `CoverageParity.pending` cannot supply the shortfall that Tasks 3 and 8 require

`pending` is `list[SubWindow]` (line 109). `SubWindow` has only `start` and `end` (coverage_rebuild.py:163–171), so the first pending window cannot report its shortfall. Task 8 requires "start, end and shortfall" (line 246), and the Task 3 integration test asserts a shortfall on the pending window (line 127). The shortfall exists only on `CoverageWindow`. Also, line 109 gives `CoverageWindow` a `done` bool, while Task 6 (line 187) says DONE/PENDING must come from `WindowParity`, so two representations are specified. Fix: make `pending` a list of `CoverageWindow` and derive `SubWindow`s only for the repair call.

### [CONCERN] The lock flag in `coverage_job_state` is lost when a view has no jobs

Task 4 specifies one statement whose rows become `CaggJob`s, and the lock flag is read from those rows. A view with no refresh or columnstore job returns zero rows, so `lock_held` has no value. In that case health would report "lock not held" and fail with the pending window, not "repair in progress" (Task 8 line 245). Fix: return `lock_held` as its own value that does not depend on job rows (for example, an EXISTS on `pg_locks` cross-joined to a LEFT JOIN on the jobs), and add a test on a view with no jobs.

### [CONCERN] The resume step in `paused_coverage_jobs` must try every job before it raises

Task 4 step 3 (line 145) says to resume each job in `finally`, but not to continue after one resume fails. If the first `alter_job(…, scheduled => true)` raises, the second job stays paused. That breaks design state 2 ("the `finally` resumes every job it resolved", design line 181). An `alter_job` error during resume is also a `psycopg.Error`, which Task 7 (lines 225–226) maps to exit 5. The design maps a failed resume to exit 4 (state 5, line 184). Fix: attempt every job, collect the failures, and raise `CoverageResumeError` naming all of them.

### [CONCERN] The cutover's `--json` reads are unspecified and would fail on merged output

Task 9 needs values from `--json` output (steps 3 and 5, lines 286 and 288) and from the API (line 289). The task does not say how to read them. `_mt` merges stderr into stdout (`stderr=subprocess.STDOUT`, lines 126–136), so a bare `json.loads` fails when a log line comes first. Existing cutovers slice from the first JSON line (`scripts/cutover_174_calendar.py:180`, `scripts/cutover_301_calendar_history.py:80`). The API paths are also unnamed: `available` is a dict of `AvailableRange`, which has `start` (`api_server/models/responses.py:137-171`), and the bars list is `BarsResponse.bars` (`responses.py:83-94`). Name the paths and the slicing rule.

### [CONCERN] The load test has no CI gate, and the breakdown does not add one

Task 10 says "This slice adds no CI gate" and defers to issue #32. The project rule requires a CI wiring task whenever a load test is in the breakdown. The workflow runs only on `v*` tags and has no test job (`.github/workflows/ci.yml:3-9`), so a gate would be new work (a job with a database). Either add that task or record the rule exception in the design. The issue reference alone does not satisfy the rule.

### [CONCERN] Release order is not recorded anywhere in the tasks

The design requires the cutover to run before the health change is deployed, so the new health line never sees the pre-repair state (design line 267). No task states this. Task 10 sends the production checks to "Phase 7 release work", but the file never defines that phase or schedules the production cutover run. Record the order in Task 9 or Task 10.

### [NOTE] `resume_coverage_jobs` has no consumer

Task 2 adds `resume_coverage_jobs`, but no later task calls it. Tasks 4 and 7 test resume through the production code and the CLI. Drop the helper or name its consumer.

### [NOTE] `repair_coverage`'s return value is under-specified

Task 5 (line 163) says `repair_coverage` returns `RebuildResult`. That class requires `span_start`, `span_end`, `subwindow` and `elapsed_seconds`, and the repair path has no natural values for them. Say what to pass, or define the return shape.

### [NOTE] `check_coverage_parity` takes no `now`, so the `now` seam in `gather` does not reach parity

`_readers` calls `gather(conn, …, now=lambda: at)` (line 282). Task 8 (line 250) gives `check_coverage_parity(conn, family)` no `now`, so the parity lines judge against the wall clock. The assertion `after == before` still holds unless the boundary moves, but the test is clock-dependent. Add an optional `now` or note the limit.

### [NOTE] CLI tests need the maintenance URL set, and the task does not say so

`_cli` sets `settings.timescale_maintenance_url = url` before invoking the command. `repair-coverage` resolves that URL (Task 7, line 216), so the CliRunner tests in Tasks 6 and 7 (lines 229–236) fail with exit 5 unless they set it too. Point them at this pattern.

### [NOTE] `repair-coverage --dry-run` breaks the existing dry-run convention

Task 7 (line 216) resolves the maintenance URL even for `--dry-run`. The existing `caggs repair` dry run uses `_get_timescale_url` (`data.py:3794`), so a dry run does not need the owner credential. Either follow that convention or state why this command differs.

### [NOTE] Exit codes are written as literals, not named constants

Tasks 7 and 9 name exits 2, 3, 4, 5 as literals (lines 222–226, 283–288). Other caggs commands use `_EXIT_*` constants (`data.py:3497`, `3698-3705`). Follow that convention so the table in the design and the code cannot drift.

### [NOTE] Task 8's `SET LOCAL` read and restore duplicates an existing helper

Task 8 (lines 252–254) reads and restores `statement_timeout` by hand. `cagg_freshness` already has `_read_statement_timeout` and a restore helper (`cagg_freshness.py:224-267`), and `status_coverage.py` imports one. The helpers use session-level `SET`, not `SET LOCAL`, so reuse may not fit exactly. Decide and say so, to avoid the DRY violation.

### [NOTE] The no-mutation AST test will false-positive on prose and miss split SQL

The test (line 124) matches case-insensitive whole words such as "update", "create" and "drop" in any non-docstring string literal. Ordinary English in a message will fail it. SQL built from concatenated literals will pass it. That is acceptable for a guard, but say which way it errs.

### [NOTE] Some proportionality points

The exit-5 "no URL" CLI test appears in both Task 6 (line 205) and Task 7 (line 235). Keep one. Efforts for Tasks 7, 8 and 9 (effort 2 each) look low for their scope. `coverage_rebuild.py` is already 606 lines (`coverage_rebuild.py:606`), and Task 5 adds `repair_coverage` and lock wiring to it. The import direction forces that placement, so note the growth.

### Run Digest

- Response length: 20404 chars
- Response is newline-free: no
- Tool calls made: 57
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 58
- Tokens — prompt / cached / cache write / completion / reasoning: 4035389 / 3781983 / 253360 / 165937 / not computed
- Duration: 689.9 s
- Cost: $0.74 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 18
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 18
- Finding-shaped matches — surviving validation: 18

## Resolution

- [PASS] Every design success criterion has a task: no change.
- [CONCERN] Gather test misstated: Task 8 now says the test does not patch parity today, and tells the implementer to add the `health_coverage.check_coverage_parity` patch.
- [CONCERN] Rebuild lock race: Task 5 re-runs the pre-flight inside the lock. The first pre-flight stays before the lock, so the two `_FakeConn` tests are unchanged. The design says the same.
- [CONCERN] `pending` cannot give a shortfall: `pending` is now `list[CoverageWindow]`. `CoverageWindow` has a `status` property returning `WindowParity` instead of a `done` bool. The repair call derives `SubWindow`s (Tasks 3 and 7; the design updated).
- [CONCERN] Lock flag lost with no jobs: Task 4 selects `lock_held` as an `EXISTS` over `pg_locks` with the jobs `LEFT JOIN`ed, and adds a test on a view with no jobs.
- [CONCERN] Resume must try every job: Task 4 attempts every resume, collects each `psycopg.Error`, and raises `CoverageResumeError` (exit 4) naming all failures. A test patches the first resume to raise.
- [CONCERN] Cutover JSON reads: Task 9 reads the rollup array with `cutover_172_build.json_list` and parity objects by `raw_decode` from the first parsable `{`. It names the API paths `available["1d"]["start"]` and `bars`.
- [CONCERN] No CI gate: recorded in the design's Technical Requirements as an exception to the rule, with the reason (CI has no test job and cannot reach the test cluster). Task 10 points to it; scheduled runs stay with existing issue #32, so no new issue.
- [CONCERN] Release order: Task 10's intro now states it as plain text, not a task: cutover from the checkout at the release tag first, then deploy.
- [NOTE] `resume_coverage_jobs` unused: dropped from Task 2.
- [NOTE] `repair_coverage` return value: Task 5 now says what to pass for each `RebuildResult` field.
- [NOTE] No `now` seam for parity: `check_coverage_parity` takes an optional `now`, and `gather` passes its clock.
- [NOTE] CLI tests need the maintenance URL: Tasks 6 and 7 set both URLs, as `_cli` in `test_cagg_repair_target_next.py` does.
- [NOTE] Dry-run convention: kept the maintenance URL for `--dry-run`. Task 7 now states why: the cutover's dry run then proves the owner credential resolves before the real run.
- [NOTE] Exit-code literals: Task 6 defines `_EXIT_COVERAGE_*` constants beside the existing `_EXIT_*` ones, and both commands use them. The cutover keeps its code-to-meaning dict in one place.
- [NOTE] Duplicated timeout read/restore: Task 8 now reuses `cagg_freshness._read_statement_timeout` and `_restore_probe_timeout`. The session-level restore to the prior value is correct inside the savepoint.
- [NOTE] AST test error direction: Task 3 says the test errs toward false positives (keep the words out of messages) and misses SQL split across literals.
- [NOTE] Proportionality:
  - Efforts for Tasks 7, 8 and 9 raised to 3.
  - Task 5 notes that `coverage_rebuild.py` grows and why: `coverage_jobs` must not import it.
  - Rejected removing one of the exit-5 "no URL" tests: Task 6 tests `rebuild-coverage`'s inline check and Task 7 tests `repair-coverage`'s `_get_maintenance_url` path, which are different code.
