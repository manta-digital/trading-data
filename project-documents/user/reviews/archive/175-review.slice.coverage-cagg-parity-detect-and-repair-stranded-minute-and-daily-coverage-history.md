---
docType: review
layer: project
reviewType: slice
slice: coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history
targetKind: slice
rulesSource: project
conventionsSource: none
projectRules: []
project: trading-data
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261123
dateUpdated: 20261123
reviewedSha: ea5005f364e162adac9216b0db0330f5dffea5d7
reviewedBlob: 35502b3baa30a0d9d087e3232a9255e377d59a46
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 47
injected:
  - key: input
    path: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md"
    chars: 22375
    sha256: 3eeaf1acbd23a63bee67ccec93c24c6fa2c99e66e53c7cf649f3397a2cb2cc0f
    whole: true
  - key: against
    path: "project-documents/user/architecture/140-arch.data-quality-operations.md"
    chars: 89388
    sha256: eef4e7a7119ffc438f421573cc76285b7cdf1da421c705407ddaddd6262c2715
    whole: true
filesRead:
  - "src/manta_trading/market/maintenance/coverage_rebuild.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/market/maintenance/cagg_parity.py"
  - "src/manta_trading/cli/commands/health.py"
  - "src/manta_trading/cli/commands/health_value_parity.py"
  - "test/unit/cli/commands/test_data_health.py"
  - "scripts/cutover_172_eligible_rollups.py"
  - "scripts/cutover_common.py"
  - "scripts/cutover_173_eligible_rollup_swap.py"
  - "test/integration/test_cagg_repair_target_next.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/market/schema/eligible_swap_sql.py"
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
searches:
  - "grep COVERAGE_REPAIR_LOCK_KEY|COVERAGE_PARITY_STATEMENT_TIMEOUT|REBUILD_STATEMENT_TIMEOUT|REBUILD_SUBWINDOW|MINUTE_CAGG_MAINTENANCE_STATEMENT_TIMEOUT|_CAGG_MAINTENANCE_STANDING_RULE|COVERAGE_BUCKET_ORIGIN|COVERAGE_REFRESH_START_OFFSET|COVERAGE_CONTENT_STALENESS in ."
  - "list_files **/{coverage_rebuild,cagg_parity,cagg_repair,cagg_freshness,status_coverage,cutover_174_calendar,caggs,health,coverage_jobs,caggs_coverage,health_coverage}*.py in ."
  - "list_files **/*{140-slices,310-coverage,175,slices.data-quality}* in ."
  - "grep COVERAGE_REPAIR_LOCK_KEY|COVERAGE_PARITY_STATEMENT_TIMEOUT|REBUILD_STATEMENT_TIMEOUT|REBUILD_SUBWINDOW|MINUTE_CAGG_MAINTENANCE_STATEMENT_TIMEOUT|_CAGG_MAINTENANCE_STANDING_RULE|COVERAGE_BUCKET_ORIGIN|COVERAGE_REFRESH_START_OFFSET|COVERAGE_CONTENT_STALENESS in /home/manta/source/repos/manta/trading-data"
  - "grep 175 in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep coverage-cagg-parity|Coverage Cagg Parity|coverage parity|stranded in /home/manta/source/repos/manta/trading-data/project-documents/user"
  - "grep verify_coverage|rebuild-coverage|rebuild_coverage|caggs_app|pg_try_advisory_lock|pg_advisory_lock|class _TimeoutConnection|class WindowCounts|def _get_maintenance_url|verify_migrate_target|verify_same_database|as_owner in /home/manta/source/repos/manta/trading-data"
  - "grep LOCK_KEY|ADVISORY|advisory in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def gather|def check_value_parity|class HealthCheck|def check_|QueryCanceled|test_gather_produces|timescale_db_url|statement_timeout|_TimeoutConnection in /home/manta/source/repos/manta/trading-data"
  - "grep test_gather_produces_a_session_mass_check_and_no_quota_check|gather_value_parity|TimeoutStartSec|OnCalendar|mt-health in /home/manta/source/repos/manta/trading-data"
  - "grep gather\\(|gather_value_parity|monkeypatch.setattr\\(.*health|patch\\(.*health|settings\\s*=|timescale_db_url in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_data_health.py"
  - "grep alter_job|def resolve_cagg_jobs|class CaggJob|def preflight|def paused_|contextmanager|columnstore|PROC_COLUMNSTORE|PROC_REFRESH\\b|_REFRESH_SUBWINDOW\\s*[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance"
  - "grep def |notes|StepFailed|returncode|code != 0|code == 0|dry|verify|sys.exit|raise SystemExit|traceback in /home/manta/source/repos/manta/trading-data/scripts/cutover_174_calendar.py"
  - "grep INSERT INTO|time|2025|2024|def _seed|def _insert|timedelta|now\\(\\)|NOW\\(\\) in /home/manta/source/repos/manta/trading-data/test/integration/test_cagg_repair_target_next.py"
  - "grep verify_coverage|report\\[|report\\.|def test_|assert .*head_|assert .*span|symbols in /home/manta/source/repos/manta/trading-data/test/integration/test_coverage_rebuild_sweep.py"
  - "grep _next|NEXT in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep class CaggTarget|NEXT\\s*=|def target_view_name in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep RENAME TO|NEXT_COVERAGE_VIEW\\s*=|CAGG_NEXT_SUFFIX\\s*=|swap in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^MINUTE_CAGG_REFRESH_START_OFFSET|^MINUTE_CAGG_REFRESH_END_OFFSET|def check_coverage_freshness|def assert_cagg_fresh|def _print_coverage_verification|add_typer\\(|_app\\.command\\( in /home/manta/source/repos/manta/trading-data/src"
  - "grep debug_app\\s*=|^from .*tick_debug_cmds|^from .*import .*debug_app|import tick_debug_cmds|from manta_trading.cli.commands.data import|from manta_trading.cli.commands import data in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep COVERAGE_VIEW|_coverage|coverage_floor|head probe|head_probe|slice 187|floor in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep (?i)(^#+ .*(17[0-9]|coverage|parity|repair)|^\\s*[-*]?\\s*\\**(slice )?17[4-9]\\b|coverage|#18|issue 18) in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep ^### \\[|^summary:|^verdict|^## Summary|Status in /home/manta/source/repos/manta/trading-data/project-documents/user/reviews/175-review.slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md"
  - "grep len\\(checks\\)|len\\(names\\)|== \\d+ checks|checks\\) == |assert len\\(.*\\) == \\d|NOT scheduled|not scheduled|scheduled\\b.*stale|def _resolve_url_or_exit in /home/manta/source/repos/manta/trading-data"
  - "grep len\\(|exit_code == |\\.exit_code ==|\"checks\" in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_data_health.py"
  - "grep scheduled in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/cagg_freshness.py"
sectionsInDocument: 33
sectionsCovered: 27
sectionsNotCovered:
  - "D1: Compare windows, not edges"
  - "D2: Both sides are cheap, so no sampling"
  - "D3: One check, two verbs"
  - "D4: Repair needs the policies paused, and the command can do the pausing"
  - "D5: Health judges parity and coverage job state"
  - "D6: No automatic refresh after a backfill in this slice"
effort: xhigh
turns: 48
promptTokens: 4930412
cachedTokens: 4697790
cacheWriteTokens: 232562
completionTokens: 142052
durationSeconds: 604.8
costUsd: 0.711355
costBasis: provider
squadronVersion: 0.24.37
findings:
  - id: F001
    severity: fail
    category: concurrency
    summary: "The repair lock covers only `--pause-jobs`; a plain repair can run under another run's pause and outlive its resume"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:86-90"
  - id: F002
    severity: concern
    category: correctness
    summary: "The judged boundary leaves three weeks of policy-abandoned buckets unchecked, and the stated reason for the margin is backwards"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:102-110"
  - id: F003
    severity: concern
    category: correctness
    summary: "`Value` overclaims: a rollup stranding and the unjudged zone would not fail health within the hour"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:36"
  - id: F004
    severity: concern
    category: operability
    summary: "`--dry-run` with `--pause-jobs` pauses and resumes production policies, contrary to \"changes nothing\""
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:261"
  - id: F005
    severity: concern
    category: operability
    summary: "The before report would halt the cutover on its expected exit code; the copied helper's source is not `cutover_174`"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:212-213"
  - id: F006
    severity: concern
    category: error-handling
    summary: "The health error-handling claim does not match `health.py`: other psycopg errors do not exit 2"
    location: "src/manta_trading/cli/commands/health.py:302-315"
  - id: F007
    severity: concern
    category: error-handling
    summary: "Exit codes leave three cases open: unexpected database errors exit 1 like PENDING, missing configuration exits 1 too, and the refresh-plus-resume failure precedence is unstated"
    location: "src/manta_trading/cli/commands/data.py:4007-4012"
  - id: F008
    severity: concern
    category: architecture
    summary: "`caggs_coverage.py` registered on `caggs_app` while `data.py` imports its printer creates an import cycle"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:91"
  - id: F009
    severity: concern
    category: scope
    summary: "The plan entry for 175 names `verify-coverage` and a narrower parity scope; the design deviates from both and does not amend the plan"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:175"
  - id: F010
    severity: concern
    category: proportionality
    summary: "`repair-coverage --target next` targets a view migration 064 removed; the design's surface is larger than the plan's effort allows"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:44"
  - id: F011
    severity: concern
    category: testing
    summary: "Deleting `verify_coverage` breaks the whole sweep test module; the design does not name that file"
    location: "test/integration/test_coverage_rebuild_sweep.py:39"
  - id: F012
    severity: concern
    category: operability
    summary: "\"Resume every job it resolved\" un-pauses jobs an operator paused for another reason"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:90"
  - id: F013
    severity: note
    category: documentation
    summary: "The repair lock key and its `pg_locks` encoding are unspecified"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:141"
  - id: F014
    severity: note
    category: operability
    summary: "The health budget counts only the coverage scans; the rest of the hourly run is not budgeted against `TimeoutStartSec=600`"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:170"
  - id: F015
    severity: note
    category: documentation
    summary: "The design says no NFR applies, but the repair writes the coverage caggs that the `data_status` NFR is measured against"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:193"
  - id: F016
    severity: note
    category: operability
    summary: "The freshness guard reads a paused job as stale, so `data_status` readers report stale for the whole repair window"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:282-285"
  - id: F017
    severity: note
    category: correctness
    summary: "The plan-window widening contradicts the design's \"last window is cut at boundary\""
    location: "src/manta_trading/market/maintenance/coverage_rebuild.py:279-280"
  - id: F018
    severity: concern
    category: documentation
    summary: "The architecture amendment leaves an arch claim that the slice's own evidence contradicts, and does not describe the coverage repair's mechanism"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:47-49"
  - id: F019
    severity: note
    category: documentation
    summary: "`CoverageParity` reuses `WindowCounts`, whose fields are named `raw_count` and `cagg_count`"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:81"
  - id: F020
    severity: note
    category: documentation
    summary: "`interfaces: []` in the frontmatter omits what this slice provides"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:7"
  - id: F021
    severity: pass
    category: correctness
    summary: "Window alignment and the force requirement match the code"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:84"
  - id: F022
    severity: pass
    category: correctness
    summary: "The pre-flight polarity matches D4"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:181"
  - id: F023
    severity: pass
    category: correctness
    summary: "The timeout constants match the code"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:72"
  - id: F024
    severity: pass
    category: correctness
    summary: "Cancel-on-interrupt covers the repair path as the design describes"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:91"
  - id: F025
    severity: pass
    category: correctness
    summary: "The health timer, the service timeout and the `gather` test patch match the code"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:192"
  - id: F026
    severity: pass
    category: testing
    summary: "The `next` integration test still judges correctly against parity"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:250"
---

# Review: slice — slice 175

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] The repair lock covers only `--pause-jobs`; a plain repair can run under another run's pause and outlive its resume

The lock is taken only by `paused_coverage_jobs` (step 1, line 88), and line 141 calls it "the only shared state." `repair_coverage` (line 84) runs the pre-flight on every invocation but never takes the lock. A `repair-coverage` without `--pause-jobs` passes `assert_policies_paused` whenever another run has the jobs paused, because that check reads only catalog state (`src/manta_trading/market/maintenance/coverage_rebuild.py:326-356`). It then refreshes with no lock and keeps refreshing after the other run's `finally` resumes the jobs. That is the race D4 exists to prevent ("A refresh racing a policy refresh is the slice 163 failure," line 181). State 7 (line 151) covers only two `--pause-jobs` runs. Success criterion line 241 ("exits 2 when another session holds the lock") cannot be met by a path that never reads the lock. The guard also sits in the CLI-level context manager rather than in the refresh function every path calls. Fix: take the lock inside `repair_coverage`, so both paths hold it, and keep only pause and resume in the wrapper.

### [CONCERN] The judged boundary leaves three weeks of policy-abandoned buckets unchecked, and the stated reason for the margin is backwards

With `now = 2026-11-23`, the design's boundary is 2025-11-03. Buckets are Monday-aligned from `COVERAGE_BUCKET_ORIGIN` (`src/manta_trading/constants.py:695`), so the last whole bucket ending on or before 2025-11-16 starts 2025-11-03. The policy refreshes only buckets fully inside `[now − 365 d, now − end_offset]` (`coverage_rebuild.py:250-256`; arch lines 1316-1321), and that window starts 2025-11-23. The buckets starting 2025-11-03, 11-10 and 11-17 are therefore neither judged nor refreshed. Line 108 says the margin is needed because "the policy is still reaching that bucket." It is not: a bucket whose start is older than `now − 365 d` can never be fully inside the window again, so judging it cannot flap. Stranding in this zone is what the check must catch, and the cutover's "`--verify` exits 0" (line 244) would pass over it. Line 110 asserts that the 2024 and 2025 holes lie inside the judged range with no per-window evidence, and 2025 is 80% short. Fix: set the boundary to the first bucket starting on or after `now − START_OFFSET` (2025-11-24 today), and publish the November 2025 window counts.

### [CONCERN] `Value` overclaims: a rollup stranding and the unjudged zone would not fail health within the hour

Line 36 says "the next stranding fails `mt-health.service` within the hour." The minute line compares coverage with the 4h rollup (line 121), so it cannot see a stranding in the rollup. The rollups refresh over a 10-day window (`src/manta_trading/constants.py:767`), so a backfill older than that is stranded in the rollup, coverage built from it matches, and the line passes. Line 225 ("one-command repair for any later stranding") repeats the overclaim, because repairing coverage copies a stranded parent. The unjudged zone in the finding above also means coverage strandings there would not fail within the hour. Fix: state what is detected (coverage against its parent, history older than the boundary) and record the rollup stranding as an open residual with a follow-up.

### [CONCERN] `--dry-run` with `--pause-jobs` pauses and resumes production policies, contrary to "changes nothing"

Lines 217 and 261 say the dry run "changes nothing." The cutover passes `--pause-jobs` (line 213), and `--dry-run` passes through. Line 182 makes `paused_coverage_jobs` the only path for every repair, so `--dry-run --pause-jobs` takes the lock, pauses the production refresh and columnstore jobs, and resumes them. Without `--pause-jobs`, the dry run hits the pre-flight and exits 2 on production. The design never says whether the dry run runs the pre-flight; `rebuild_coverage` skips it on dry run (`coverage_rebuild.py:435-438`). Fix: return from the dry run before the lock and the pause, and state whether it runs the pre-flight.

### [CONCERN] The before report would halt the cutover on its expected exit code; the copied helper's source is not `cutover_174`

Line 212 makes the before report `rebuild-coverage --verify` for both families. Before repair that exits 1 by design (lines 131-132 and 260). Line 213 says "the script stops at the first non-zero exit code," and the historical cutovers treat any non-zero as a step failure (`scripts/cutover_172_eligible_rollups.py:248-252`, `scripts/cutover_173_eligible_rollup_swap.py:100-101`). If the rule applies to the before report, the script halts before it repairs anything. Line 209 says the script follows `cutover_174_calendar.py`, but `_mt(..., as_owner=True)` is defined in `cutover_172` (`scripts/cutover_172_eligible_rollups.py:114-136`), not in `cutover_174`. Fix: record the before report's exit code without stopping, stop only on repair and after-report failures, and name the source of `_mt`.

### [CONCERN] The health error-handling claim does not match `health.py`: other psycopg errors do not exit 2

The design says other psycopg errors from the new check "propagate to the existing handler and exit 2 ('could not run')" (line 171). The handler catches only `psycopg.OperationalError` and `psycopg.errors.QueryCanceled` (line 302). Any other `psycopg.Error`, such as a `ProgrammingError` from a missing relation or a privilege error, escapes `data_health` uncaught, so the run never reports exit 2. Fix: widen the handler to `psycopg.Error`, or have the new check return a failing line for the errors it can name, and say which.

### [CONCERN] Exit codes leave three cases open: unexpected database errors exit 1 like PENDING, missing configuration exits 1 too, and the refresh-plus-resume failure precedence is unstated

The exit-code table (lines 129-135) does not cover these. (a) In `rebuild-coverage --verify`, `compute_coverage_parity` can raise a `QueryCanceled` from the 90 s timeout (line 167), and the command's `except` clauses catch only `PreflightError` and `CoverageRebuildError`. The error escapes as a traceback, and Python exits 1, which the table reads as PENDING. The post-refresh recheck in `repair-coverage` has the same gap. (b) `_resolve_url_or_exit` exits 1 when the maintenance URL is missing (`data.py:396-405`), so exit 1 means both PENDING and misconfiguration. (c) When a refresh fails (exit 3) and the resume then also fails (exit 4), the design does not say which code wins (lines 134-135). Fix: add a code for unexpected database errors, give missing configuration a code of its own, and state the precedence in (c).

### [CONCERN] `caggs_coverage.py` registered on `caggs_app` while `data.py` imports its printer creates an import cycle

`caggs_coverage.py` is "registered on `caggs_app`," and `caggs_app` is defined in `data.py` (line 106). `rebuild-coverage --verify` in `data.py` calls a printer that lives in `caggs_coverage.py`. The two modules import each other, so they load only in one order, or lazily, which the design does not say. The codebase already has a working pattern: `tick_debug_cmds.py` defines its own `debug_app`, and `tick.py` attaches it (`src/manta_trading/cli/commands/tick.py:24`, `tick_debug_cmds.py:51`). `rebuild-coverage` and `_print_coverage_verification` already live in `data.py` (lines 3866 and 4064). Fix: put `repair-coverage` in `data.py` beside `rebuild-coverage`. That removes the module and the cycle.

### [CONCERN] The plan entry for 175 names `verify-coverage` and a narrower parity scope; the design deviates from both and does not amend the plan

The plan entry (`project-documents/user/architecture/140-slices.data-quality-operations.md:113`, scope item 2) names `mt data caggs verify-coverage` and `repair-coverage`. Line 175 drops `verify-coverage`: "There is no separate `verify-coverage` command." That is a defensible choice, but the plan still promises the command and the design does not amend it. Plan item 1 excludes only "the trailing open bucket," while the design judges only history older than the boundary (line 105), which excludes the whole recent window. The plan's dependency list is `[169, 172, 173, 919]`. The design correctly adds 163 and 168 (lines 6 and 63-64), so the plan needs updating. Fix: amend the plan entry for each deviation, or restore the narrower scope.

### [CONCERN] `repair-coverage --target next` targets a view migration 064 removed; the design's surface is larger than the plan's effort allows

The swap renames `minute_coverage_next` to `minute_coverage` and drops the `_prev` copies (`src/manta_trading/market/schema/eligible_swap_sql.py:83-89` and `:92-100`). After migration 064, `--target next` on `repair-coverage` refers to a relation that does not exist. The only remaining `next` use is the historical pre-swap test (`test/integration/test_cagg_repair_target_next.py:225-241`), which needs no new verb. Cut `--target` from `repair-coverage`. With the `caggs_coverage.py` module (see the cycle finding above), that is the cut list. The plan rates this 2/5 effort (`140-slices...md:113`), and the design has three new modules, a lock and pause manager with read-back, five exit codes, a health locks check, and a two-report cutover.

### [CONCERN] Deleting `verify_coverage` breaks the whole sweep test module; the design does not name that file

`verify_coverage` is imported at line 39 and called at lines 184, 314, 334 and 368. Line 175 says "its tests are rewritten against parity" without naming the file. Deleting the function (line 85) makes the whole module fail to import, including the sweep, resume, force and dry-run tests (lines 169-306) that never call it. The parity report also has a different shape (`coverage_span`, `head_within_one_bucket` at lines 187-188, 316-318, 337 and 374), so each assertion needs a counterpart. Fix: name the file, and state that the rewrite keeps the non-parity tests running.

### [CONCERN] "Resume every job it resolved" un-pauses jobs an operator paused for another reason

The `finally` resumes every job the context manager resolved (line 90), including jobs that were already paused before the repair started. Line 146 relies on resume being a no-op for a job that was never paused, but the same rule un-pauses a job an operator paused for another reason, such as a manual pause under the maintenance runbook (`300-cagg-maintenance-pausing.md`). The recovery path at line 150 depends on resuming whatever is found paused, so the fix is not simply to resume only jobs this run paused. Either accept and document that `--pause-jobs` resumes any paused coverage job, or record the pre-run state and separately handle a job left paused by a killed run.

### [NOTE] The repair lock key and its `pg_locks` encoding are unspecified

`COVERAGE_REPAIR_LOCK_KEY` has no value, and line 190 checks `pg_locks` without saying how a bigint advisory key maps to its `pg_locks` columns. Existing keys in use are `262_000_001` (`src/manta_trading/data/kalshi/constants.py:234`) and `220_000_001`/`220_000_002` (`src/manta_trading/data/tick/constants.py:242`, `:310`), so the value must not collide with them. Name the value and the lookup.

### [NOTE] The health budget counts only the coverage scans; the rest of the hourly run is not budgeted against `TimeoutStartSec=600`

Line 170 says both families together stay under 180 s "inside `mt-health.service`'s `TimeoutStartSec=600`." That is true of the new scans alone (`deploy/systemd/mt-health.service:18`). The same run also executes the cagg freshness checks, session mass, value parity and Kalshi recency. State the total budget or the margin left for those checks.

### [NOTE] The design says no NFR applies, but the repair writes the coverage caggs that the `data_status` NFR is measured against

Line 193 says "the architecture states no NFR for this path." The health path has none. The repair and the new hourly scans run on the coverage caggs, which the arch's `data_status` NFR covers (arch lines 233-259, and the regression test named at 249-251). Restate that NFR in the slice doc, with the test that tracks it, or say why these writes and reads cannot move it.

### [NOTE] The freshness guard reads a paused job as stale, so `data_status` readers report stale for the whole repair window

`cagg_freshness.py:755` marks a job that is not scheduled as stale. During a `--pause-jobs` repair, `mt data status`, `/api/v1/status` and `/api/v1/health` report the coverage caggs stale. That is correct under the arch's rule that stale verdicts are reported, but the design's special-considerations section does not mention it. Add it there so operators are not surprised during the cutover.

### [NOTE] The plan-window widening contradicts the design's "last window is cut at boundary"

The design says "the last window is cut at `boundary`" (line 103). `plan_windows` widens a span shorter than 14 days to 14 days (lines 279-280), so the last window can run past the boundary. That is harmless for today's production but can judge buckets inside the policy window on a database whose history is under two weeks long. Either state the exception or require a minimum judged span.

### [CONCERN] The architecture amendment leaves an arch claim that the slice's own evidence contradicts, and does not describe the coverage repair's mechanism

The arch says `/api/v1/symbols` ranges "stay exact regardless of coverage lag" (`140-arch.data-quality-operations.md:160-162`). That holds only for head lag. The `available` floor comes from the coverage caggs (`src/manta_trading/api_server/queries.py:45-95`, `routes/symbols.py:137-160`), and the slice's own evidence shows a stranded floor giving the wrong `available.1d` (line 24). The amendment's listed changes (lines 47-49) do not cover this claim. The standing-rule paragraph also describes `repair` as drop, force-refresh, compress (arch lines 796-801). The coverage repair is refresh-only under a pause, so the amendment must describe it separately or the rule misleads.

### [NOTE] `CoverageParity` reuses `WindowCounts`, whose fields are named `raw_count` and `cagg_count`

For the minute family, `WindowCounts.raw_count` holds the 4h rollup total (line 81). The design fixes the printer label but not the field name in `src/manta_trading/market/maintenance/cagg_parity.py:66-72`, so the dataclass will mislead the next reader. Rename the field, or add a separate type.

### [NOTE] `interfaces: []` in the frontmatter omits what this slice provides

The slice provides `repair-coverage` and `check_coverage_parity`, and the runbook and cutover consume them. List them under `interfaces`.

### [PASS] Window alignment and the force requirement match the code

`REBUILD_SUBWINDOW` is 365 days and snaps to 52 buckets (`coverage_rebuild.py:132`, `:283`). `_window_is_materialized` is an EXISTS check (`:296-318`), so `force=True` is needed for repair as specified.

### [PASS] The pre-flight polarity matches D4

`assert_policies_paused` and `assert_coverage_index_scheduled` exist, with the polarity D4 states (`coverage_rebuild.py:326-392`).

### [PASS] The timeout constants match the code

`MINUTE_CAGG_MAINTENANCE_STATEMENT_TIMEOUT` is `"1800s"` (`src/manta_trading/constants.py:1078`) and `REBUILD_STATEMENT_TIMEOUT` is `"600s"` (`coverage_rebuild.py:151`). The keyword addition to `_TimeoutConnection` is additive, as line 72 states.

### [PASS] Cancel-on-interrupt covers the repair path as the design describes

`_TimeoutConnection.__exit__` cancels the server backend on `OperationalError` (which `QueryCanceled` subclasses) and on `KeyboardInterrupt` (`src/manta_trading/market/maintenance/cagg_parity.py:220-238`).

### [PASS] The health timer, the service timeout and the `gather` test patch match the code

`mt-health.timer` fires at `*:50` (`deploy/systemd/mt-health.timer:8`), the service sets `TimeoutStartSec=600`, and the one direct `gather` test (`test/unit/cli/commands/test_data_health.py:600-644`) is the one that needs the new check patched.

### [PASS] The `next` integration test still judges correctly against parity

`test_cagg_repair_target_next.py` seeds 2025 data, which is older than the policy window, so parity judges it and the `rebuild-coverage --verify --target next` assertions still apply.

### Run Digest

- Response length: 32390 chars
- Response is newline-free: no
- Tool calls made: 47
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 48
- Tokens — prompt / cached / cache write / completion / reasoning: 4930412 / 4697790 / 232562 / 142052 / not computed
- Duration: 604.8 s
- Cost: $0.71 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 26
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 26
- Finding-shaped matches — surviving validation: 26

## Response (2026-11-23)

The design has been revised. Every finding is taken except where noted.

- **Lock only on `--pause-jobs` (FAIL).** Confirmed. The flag is removed. `repair_coverage` itself takes the lock, pauses, runs the pre-flight, refreshes and resumes. `rebuild_coverage` takes the same lock.
- **Boundary.** Confirmed on production read-only, with UTC week starts. `daily_coverage` is about 7% short in the weeks of 2025-11-03, -10 and -17, and matches from 2025-11-24. The boundary is now the first bucket that starts at or after `now − START_OFFSET`. The weekly table is in the design.
- **Value overclaims.** Reworded. The rollup stranding (the 10-day rollup policy) is recorded as an open residual owned by slice 163's verify/repair, with a follow-up candidate.
- **Dry run.** It returns before the lock, the pause and the pre-flight.
- **Before report and `_mt`.** The before report's exit code is recorded, not acted on. `_mt` is credited to cutover 172.
- **Health error handling.** `data_health`'s handler is widened to `psycopg.Error`.
- **Exit codes.** Code 5 added for could not run (database error, timeout, missing configuration). 4 takes precedence over 3.
- **Import cycle.** The command module is cut. `repair-coverage` goes in `data.py`, and the printer goes in `coverage_report.py`, which imports nothing from `data.py`.
- **Plan not amended.** Plan entry 35 is amended (scope, judged range, dependencies).
- **`--target` on repair.** Cut.
- **Sweep test file.** Named. Its non-parity tests are kept.
- **Unconditional resume.** Accepted and documented. A rebuild now holds the same lock, so the remaining gap is a hand pause with no rebuild running yet, and runbook 310 says so.
- **Notes.**
  - The lock key is 175_000_001, with the `pg_locks` lookup given.
  - Health budget: the current run measured 22.6 s, so the total is about 53 s.
  - The `data_status` NFR test is run in the slice's test pass.
  - Stale readings during a repair are noted.
  - Counting stops at `boundary` even where `plan_windows` widens the refresh window.
  - The architecture amendment covers the `/api/v1/symbols` claim and the separate repair mechanism.
  - `CoverageWindow` is its own type.
- **Not taken: `interfaces`.** In this project that field lists the slice numbers that consume a slice, not functions. No slice consumes this one yet, so it stays `[]`.
