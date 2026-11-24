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
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261123
dateUpdated: 20261123
reviewedSha: cd0d8eb3949de8ae68d98a2b5567070190e926a4
reviewedBlob: 8ab7ec429d608c3eb4c58d18dde40ed623959ed0
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 70
injected:
  - key: input
    path: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md"
    chars: 27443
    sha256: 18828a4bf647496ede8cba0c1bb11524a51944a99bed62b6555c84fc937942e0
    whole: true
  - key: against
    path: "project-documents/user/architecture/140-arch.data-quality-operations.md"
    chars: 89388
    sha256: eef4e7a7119ffc438f421573cc76285b7cdf1da421c705407ddaddd6262c2715
    whole: true
filesRead:
  - "src/manta_trading/market/maintenance/coverage_rebuild.py"
  - "src/manta_trading/market/maintenance/cagg_parity.py"
  - "src/manta_trading/market/maintenance/cagg_repair.py"
  - "src/manta_trading/cli/commands/data.py"
  - "test/integration/test_coverage_rebuild_sweep.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "test/unit/market/test_coverage_rebuild.py"
  - "test/integration/test_cagg_repair_target_next.py"
  - "src/manta_trading/market/maintenance/cagg_freshness.py"
  - "src/manta_trading/cli/commands/health.py"
  - "test/unit/cli/commands/test_data_health.py"
  - "src/manta_trading/constants.py"
  - "scripts/cutover_172_eligible_rollups.py"
  - "project-documents/user/runbooks/300-cagg-maintenance-pausing.md"
  - "project-documents/user/runbooks/310-coverage-cagg-rebuild.md"
  - "src/manta_trading/data/maintenance/status_coverage.py"
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
searches:
  - "list_files **/{coverage_rebuild,coverage_jobs,coverage_parity,cagg_parity,cagg_repair,cagg_freshness,status_coverage,health_coverage,coverage_report}.py in ."
  - "list_files **/cutover_17*.py in ."
  - "list_files **/{test_coverage_rebuild_sweep,test_cagg_repair_target_next,test_167_data_status_nfr}.py in ."
  - "grep _CAGG_MAINTENANCE_STANDING_RULE|COVERAGE_REPAIR_LOCK_KEY|220_000_00|262_000_001|COVERAGE_PARITY_STATEMENT_TIMEOUT|REBUILD_STATEMENT_TIMEOUT|MINUTE_CAGG_MAINTENANCE_STATEMENT_TIMEOUT in ."
  - "grep ^def |^class |PROC_|^[A-Z_]+ *(:[^=]*)?=|scheduled|proc_name|job_id|hypertable_id|config in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/cagg_repair.py"
  - "grep verify_coverage|_print_coverage_verification|rebuild.coverage|def _resolve_url_or_exit|def _get_maintenance_url|QueryCanceled|DatabaseNotConfiguredError|def data_health|def rebuild_coverage_cmd|_TimeoutConnection\\(|coverage_rebuild|REBUILD_STATEMENT_TIMEOUT|exit\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep verify_coverage|head_within_one_bucket|_print_coverage_verification|_TARGET_HELP =|def target_view_name|minute_coverage_next|CaggTarget.NEXT in /home/manta/source/repos/manta/trading-data"
  - "grep DROP (MATERIALIZED )?VIEW|RENAME TO|_next|064 in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep rebuild-coverage|rebuild_coverage|verify_coverage|coverage_rebuild in /home/manta/source/repos/manta/trading-data/test"
  - "grep class _FakeConn|def execute|def _job|self\\.executed|return _Result|fetchall|fetchone|def __init__ in /home/manta/source/repos/manta/trading-data/test/unit/market/test_coverage_rebuild.py"
  - "grep scheduled|PROC_REFRESH|jobs|paused|def check_coverage_freshness|def assert_cagg_fresh|def _raw_max|def _cagg_edge|def _content_edge in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/cagg_freshness.py"
  - "grep check_coverage_freshness|COVERAGE_CONTENT_STALENESS|assert_cagg_fresh in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def gather|value_parity|check_value_parity|session_mass|def data_health|OperationalError|QueryCanceled|HealthCheck\\b|timescale_db_url|def check_|^def |sys.exit|typer.Exit in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health.py"
  - "grep test_gather_produces_a_session_mass_check_and_no_quota_check|check_value_parity|value_parity in /home/manta/source/repos/manta/trading-data/test"
  - "grep gather\\(|len\\(checks\\)|len\\(result|check_count|assert len\\(|timescale_db_url|ProgrammingError|QueryCanceled|OperationalError in /home/manta/source/repos/manta/trading-data/test"
  - "grep COVERAGE_REFRESH_START_OFFSET|COVERAGE_BUCKET_ORIGIN|no tool detects|MINUTE_CAGG_REFRESH_START_OFFSET|pg_try_advisory_lock|pg_advisory_lock|pg_advisory_xact|hashtext|CAGG_NEXT_SUFFIX\\s*[:=]|_TARGET_HELP\\s*[:=]|^EXIT_UNAVAILABLE|^EXIT_UNHEALTHY in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep detect|repair in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep ^def |^from |^import |as_owner|verify_migrate_target|verify_same_database|_resolve_url in /home/manta/source/repos/manta/trading-data/scripts/cutover_174_calendar.py"
  - "grep ^def |^from |^import |as_owner|def _mt|_NOTES|user/notes|cutover_17 in /home/manta/source/repos/manta/trading-data/scripts/cutover_172_eligible_rollups.py"
  - "grep verify_migrate_target|verify_same_database|def main|traceback|def _mt in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep def resolve_database_url|MAINTENANCE|class Credential|class Database|env_var_for|DatabaseNotConfiguredError\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep AS bars|bars,|SUM\\(minute_count\\)|sum\\(minute_count\\)|count\\(\\*\\) AS bars|COUNT\\(\\*\\) AS bars|first_bucket|last_bucket in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep def _interval_literal|COVERAGE_BUCKET_INTERVAL in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep DAILY_COVERAGE_VIEW|MINUTE_COVERAGE_VIEW|daily_coverage|minute_coverage|COVERAGE_BUCKET_LAG|first_bucket|last_bucket in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep TimeoutStartSec|OnCalendar|mt-health|mt-run in /home/manta/source/repos/manta/trading-data"
  - "grep first_bucket|last_bucket|_coverage in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep TimeoutStartSec|OnCalendar|RandomizedDelay|Unit=|ExecStart in /home/manta/source/repos/manta/trading-data/deploy"
  - "grep coverage|first_bucket|floor|limit in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/latest_bars.py"
  - "grep coverage|first_bucket|available|floor in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/symbols.py"
  - "list_files project-documents/user/runbooks/{300-cagg-maintenance-pausing,310-coverage-cagg-rebuild}.md in ."
  - "grep 365|R2a|next|--verify|bucket|pause|resume in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks/300-cagg-maintenance-pausing.md"
  - "grep next|--verify|--target|365|bucket|verify|repair|pause|resume|step|^# in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks/310-coverage-cagg-rebuild.md"
  - "grep alter_job|bgw_job|multiple refresh policies|hierarchical in /home/manta/source/repos/manta/trading-data/src"
  - "grep def _pause_coverage_jobs|alter_job|bgw_job in /home/manta/source/repos/manta/trading-data/test"
  - "grep MARGIN|margin|THRESHOLD|recorded|BASELINE|assert .*<|ceiling|NFR in /home/manta/source/repos/manta/trading-data/test/load/test_167_data_status_nfr.py"
  - "list_files test/unit/test_cutover_17*.py in ."
  - "grep caggs (verify|repair|rebuild-coverage)|rebuild-coverage in /home/manta/source/repos/manta/trading-data"
  - "grep caggs (verify|repair|rebuild-coverage)|rebuild-coverage in /home/manta/source/repos/manta/trading-data/README.md"
  - "grep _START\\s*=|_SUBWINDOW\\s*=|generate_series|INTERVAL '|timedelta\\(days|now\\(\\)|def swept_db|def ephemeral_db|_SEED|_DAYS|_WEEKS in /home/manta/source/repos/manta/trading-data/test/integration/test_coverage_rebuild_sweep.py"
  - "grep gather\\(|data_health|\"health\"|\\[\"data\", \"health\"|'health' in /home/manta/source/repos/manta/trading-data/test/integration"
  - "grep MINUTE_COVERAGE_VIEW|DAILY_COVERAGE_VIEW|minute_coverage|daily_coverage|assert_cagg_fresh\\(conn, |assert_cagg_fresh\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/data"
  - "grep is_fresh\\s*=|def is_fresh|return not self\\.signals|not signals in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/cagg_freshness.py"
  - "grep 175|repair-coverage|coverage parity|accepted residual|verify-coverage in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture"
sectionsInDocument: 33
sectionsCovered: 33
effort: xhigh
turns: 71
promptTokens: 7866418
cachedTokens: 7588716
cacheWriteTokens: 277620
completionTokens: 168714
durationSeconds: 703.0
costUsd: 0.958118
costBasis: provider
squadronVersion: 0.24.37
findings:
  - id: F001
    severity: concern
    category: alignment
    summary: "Minute parity measures coverage against the 4h rollup, not raw, which departs from the architecture's whole-chain rule"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:144-148"
  - id: F002
    severity: concern
    category: scope-claims
    summary: "The Value claim overstates what the minute check catches, and the 2024 rollup is unmeasured"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:48"
  - id: F003
    severity: concern
    category: alignment
    summary: "The standing-rule amendment keeps a trigger that is not the coverage failure's trigger"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:61"
  - id: F004
    severity: concern
    category: error-handling
    summary: "Exit 5 for missing configuration cannot happen as designed"
    location: "src/manta_trading/cli/commands/data.py:396-405"
  - id: F005
    severity: concern
    category: error-handling
    summary: "A lock refusal from `rebuild-coverage` has no exit code and no CLI mapping"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:107"
  - id: F006
    severity: concern
    category: integration
    summary: "The repair's re-check and return contract cannot express exit 1"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:108"
  - id: F007
    severity: concern
    category: testing
    summary: "Adding a lock to `rebuild_coverage` breaks two existing unit tests unless the lock's position is specified"
    location: "test/unit/market/test_coverage_rebuild.py:321-347"
  - id: F008
    severity: concern
    category: integration
    summary: "The health wiring reads the wrong database for an existing integration test"
    location: "test/integration/test_cagg_repair_target_next.py:272-283"
  - id: F009
    severity: concern
    category: behavior-change
    summary: "`--verify` stops reporting the head verdict, which the design does not say"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:154"
  - id: F010
    severity: concern
    category: consistency
    summary: "`--target next` must \"keep working\" but cannot run on production after migration 064"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:210"
  - id: F011
    severity: concern
    category: dependencies
    summary: "The pause mechanism is unnamed, and runbook 300 R2b says it fails on this cagg"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:101-103"
  - id: F012
    severity: concern
    category: alignment
    summary: "D4 reverses a documented discipline without naming it"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:213-217"
  - id: F013
    severity: concern
    category: error-handling
    summary: "D5's rationale is wrong: the existing freshness check fails at once on a paused refresh job"
    location: "src/manta_trading/market/maintenance/cagg_freshness.py:755-756"
  - id: F014
    severity: concern
    category: error-handling
    summary: "\"Freshness catches a persistent gap inside the boundary\" contradicts line 19"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:131"
  - id: F015
    severity: concern
    category: nfr
    summary: "The `data_status` NFR is not restated with its target"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:288"
  - id: F016
    severity: concern
    category: testing
    summary: "The cutover's stop rules and API checks have no test plan"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:245-247"
  - id: F017
    severity: concern
    category: sequencing
    summary: "Operator steps cannot run as written"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:222"
  - id: F018
    severity: concern
    category: proportionality
    summary: "The design is larger than the plan's effort entry, and several parts can be cut"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:296-302"
  - id: F019
    severity: concern
    category: alignment
    summary: "The architecture amendment omits the new command, the health checks and the lock"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:59-62"
  - id: F020
    severity: note
    category: docs
    summary: "The README command list goes stale"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:318"
  - id: F021
    severity: note
    category: docs
    summary: "The `plan_windows` description is inaccurate"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:133"
  - id: F022
    severity: note
    category: state-management
    summary: "A repair with no pending windows still locks, pauses and can refuse"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:109-112"
  - id: F023
    severity: note
    category: state-management
    summary: "SIGTERM is missing from the state list"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:176"
  - id: F024
    severity: note
    category: docs
    summary: "The frontmatter `interfaces` field does not list what the design provides"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:7"
  - id: F025
    severity: note
    category: integration
    summary: "Cutover mechanics are mis-described"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:242"
  - id: F026
    severity: note
    category: state-management
    summary: "The coverage lock check is not scoped to the database, and its two reads are not atomic"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:104"
---

# Review: slice — slice 175

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Minute parity measures coverage against the 4h rollup, not raw, which departs from the architecture's whole-chain rule

The architecture's `COVERAGE_SOURCE_TABLE` comment says coverage verdicts should be measured against raw so that "the verdict covers the whole two-hop chain" (140-arch lines 1308–1314). The design keeps the minute check at the 4h intermediate and says `COVERAGE_SOURCE_TABLE` is unchanged, but it does not amend 140 to record the deviation. The stated reason is real (a raw COUNT over 4.6 B rows every hour), so the trade-off belongs in 140 rather than leaving the two documents in disagreement.

### [CONCERN] The Value claim overstates what the minute check catches, and the 2024 rollup is unmeasured

Value says that when coverage strands history, `mt-health.service` fails within the hour. For minute that holds only when the 4h rollup is correct. The design says a backfill older than 10 days strands in the rollup first (lines 144–146), and D6 names a backfill as the root cause (line 230). So the most likely minute stranding is the one the hourly check cannot see. Line 23 says "The bars themselves are intact", but the evidence covers 2025 only (2025 raw equals the 4h rollup). 2024 is 9% short against the rollup and has no raw comparison. State the minute guarantee as coverage-versus-rollup, or measure 2024 against raw before the cutover claims a repair.

### [CONCERN] The standing-rule amendment keeps a trigger that is not the coverage failure's trigger

`_CAGG_MAINTENANCE_STANDING_RULE` (`src/manta_trading/cli/commands/data.py:3491-3495`) and 140-arch lines 799–801 say to run the detector "after any raw chunk restructuring". D6 (line 230) names a backfill or restatement older than the policy window as the cause. Line 61 adds the coverage pair to that rule and keeps the restructuring trigger, so an operator who follows the rule after a backfill would not run `rebuild-coverage --verify`. The amendment must name the backfill and restatement trigger.

### [CONCERN] Exit 5 for missing configuration cannot happen as designed

Lines 159–161 say both commands exit 5 on `DatabaseNotConfiguredError`, and that only `_resolve_url_or_exit` gains `exit_code`. But `_get_maintenance_url` (data.py:550–563) delegates to `_resolve_url_or_exit`, which already catches the error and exits 1. `rebuild-coverage`'s own missing-URL check also exits 1 (data.py:3945–3947). Either thread the keyword through `_get_maintenance_url` and that check, or change the missing-configuration row to exit 1.

### [CONCERN] A lock refusal from `rebuild-coverage` has no exit code and no CLI mapping

Line 107 says `rebuild_coverage` now takes the repair lock, but the exit table (lines 152–159) defines the lock refusal (exit 2) only for `repair-coverage`. The CLI catches `PreflightError` (exit 2) and `CoverageRebuildError` (exit 3) only (data.py:4007–4012). A `CoverageLockHeld` from a rebuild, including one started while a repair is running, would reach the operator as a traceback. The design does not name its code.

### [CONCERN] The repair's re-check and return contract cannot express exit 1

`compute_coverage_parity` takes no window subset (line 96), so "recomputes parity for those windows only" (line 135) has no signature. `repair_coverage` returns `RebuildResult` (line 108), and `RebuildResult` (`coverage_rebuild.py:191-214`) has no field for windows still pending after the refresh. Exit 1 ("still PENDING after its refresh", line 155) therefore cannot be produced from the declared types. Name the function that recomputes a window list and the field that carries its result.

### [CONCERN] Adding a lock to `rebuild_coverage` breaks two existing unit tests unless the lock's position is specified

These tests drive `rebuild_coverage` through `_FakeConn` (lines 169–184), which returns the same job rows for every query, so a `pg_try_advisory_lock` query reads a job row as its lock result. `test_rebuild_checks_the_targets_parent` (321–335) expects a `PreflightError` and exactly two catalog queries. `test_rebuild_daily_next_raises_before_any_query` (337–347) expects `executed == []`, which holds only if the lock comes after `family_view`. The design names neither the file nor the lock's position (line 107; step 2 at line 314).

### [CONCERN] The health wiring reads the wrong database for an existing integration test

Line 226 has each parity check open its own connection from `settings.timescale_db_url`. The existing test calls the real `gather` with a connection to a throwaway database and `Settings(_env_file=None)`, whose URL is not guaranteed to be that database. Under the design the parity check reads a different database or fails on an unset URL, so the test breaks. Derive the DSN from the `conn` that `gather` receives. The design's test note (line 226) covers only the unit test.

### [CONCERN] `--verify` stops reporting the head verdict, which the design does not say

Today `--verify` exits 1 on head lag (data.py:3993). The sweep tests assert `head_within_one_bucket` (test/integration/test_coverage_rebuild_sweep.py:318, 337, 374), and runbook 310 step 6 passes on "head within one bucket". Under line 154, exit 0 means every judged window is DONE, so a stale head passes `--verify`. The head is now judged only by the freshness check (D5). The design should say this moves and name where the post-rebuild head check lives.

### [CONCERN] `--target next` must "keep working" but cannot run on production after migration 064

Line 210 drops `--target` from `repair-coverage` because migration 064 removed `minute_coverage_next`. But line 115 keeps `--target` on `--verify`, and line 287 requires `test_cagg_repair_target_next.py` and the runbook's `next` step to keep working. Migration 064 renames the `_next` views to the current names (`src/manta_trading/market/schema/migrations/minute.py:2781-2790`), so on production `--target next` names a view that does not exist and would exit 5. The sweep test passes only against the pre-swap fixture (test/integration/test_coverage_rebuild_sweep.py:353). Remove `--target` from `--verify` as well, or state that `next` is test-only.

### [CONCERN] The pause mechanism is unnamed, and runbook 300 R2b says it fails on this cagg

`paused_coverage_jobs` "pauses them" without naming how. Runbook 300 R2b (lines 143–161) says `alter_job(..., scheduled => false)` "fails outright" on `minute_coverage`'s refresh policy, measured on TimescaleDB 2.21.3, and prescribes a direct catalog `UPDATE`. Runbook 310 step 4 and the sweep helper (test/integration/test_coverage_rebuild_sweep.py:71–77, 360) use `alter_job` on the same kind of cagg, which suggests it works on the current engine. The design does not reconcile the two. Its runbook corrections (line 66) cover R2a only. Its dry run never pauses (line 250), so the first real pause happens on production. State the engine version and verify on it before cutover, or correct R2b.

### [CONCERN] D4 reverses a documented discipline without naming it

`coverage_rebuild.py` says the module "refuses rather than pausing them itself" (module docstring, lines 32–36), and `assert_policies_paused` says that burying a pause in a sweep "makes it easy to leave a job paused after a crash". `cagg_repair.preflight` (`src/manta_trading/market/maintenance/cagg_repair.py:230`) refuses rather than pausing for the same reason. D4 makes `repair_coverage` pause. D5 covers the crash case, but the design should record the superseded decision and why the new one is acceptable.

### [CONCERN] D5's rationale is wrong: the existing freshness check fails at once on a paused refresh job

Line 225 says the freshness check "would take about 7 days to trip" on a paused coverage job. But `assert_cagg_fresh` appends `NOT_SCHEDULED` whenever the refresh job is unscheduled (`cagg_freshness.py:755-756`), and `is_fresh = not signals` (line 774). `check_coverage_freshness` runs this for both coverage views, and health reports each verdict (`src/manta_trading/cli/commands/health.py:189-190`). So a killed repair already fails the existing freshness line within the hour. D5's second case still adds value for the columnstore job, which the freshness check does not read, but the rationale and the claim that it is the detector need correcting.

### [CONCERN] "Freshness catches a persistent gap inside the boundary" contradicts line 19

Line 19 says `assert_cagg_fresh` compares only the newest edge, so a hole in the middle passes. Line 131 says that a persistent gap inside the boundary is caught by "the freshness check and the job-state half of D5". Freshness catches a stalled head, and the job-state check reads only `scheduled`, not run status. A policy that fails on one window while the head advances is caught by neither. Narrow the claim or add a check.

### [CONCERN] The `data_status` NFR is not restated with its target

Line 288 says the recorded `data_status` number "must stay within that test's margin" without giving the margin. The repair adds rows to the caggs that test reads. The margin is `_NFR_SECONDS`, half the pre-167 raw scan (test/load/test_167_data_status_nfr.py:69). 140-arch lines 246–259 frame the NFR as a no-regression margin against that scan, which the architecture gives as 7.8 s. The slice should state the target.

### [CONCERN] The cutover's stop rules and API checks have no test plan

The dry run skips the repair (line 250), so the stop rules (any non-zero repair exit stops; anything but 0 from the after-report stops) run only on production. The repo unit-tests earlier cutovers this way (test/unit/test_cutover_172.py, test_cutover_173.py). Development step 5 (line 317) has no test step. Line 247 also does not give the base URL or credentials for the two VIX.INDX API checks.

### [CONCERN] Operator steps cannot run as written

The health line names `repair-coverage --family F` (line 222). D6 says the command must run from the checkout with `uv run`, because the maintenance URL lives only in the checkout's `.env` (line 231). Run bare from anywhere else, it exits 1. Line 252 says "deploys the health change second" but names no command; the existing deploy path is `deploy/install-production.sh --ref <tag>`. Put the full runnable command in the health message and name the deploy step.

### [CONCERN] The design is larger than the plan's effort entry, and several parts can be cut

The plan rates this slice Effort 2/5 (`140-slices` line 113). The design adds four new modules, a six-code exit table, a seven-state machine, a cutover script, runbook rewrites and six decisions. Cuts: the Verification Walkthrough (296–302) repeats the Success Criteria (266–294). `coverage_report.py` (line 114) has two callers, both in `data.py`, so it can stay there. The D6 follow-up trigger (line 232) is a plan item, not design. The timezone note (line 324) and the reader list (line 323) restate existing behaviour or belong in a runbook.

### [CONCERN] The architecture amendment omits the new command, the health checks and the lock

The 140 amendment lists three changes. It does not add `repair-coverage` to the `mt data caggs` operator-command section (140-arch lines 782–801), the new health lines to the health sections (140-arch lines 294–350 and 1792–1796), or the new advisory-lock class to the concurrency section (140-arch lines 987–1030). 140's Purpose (lines 18–28) makes it the document an operator relies on for these answers.

### [NOTE] The README command list goes stale

`README.md:458-464` lists `caggs verify`, `repair` and `rebuild-coverage` ("Rebuild the coverage aggregates that back available ranges"). Implementation note 6 names only `docs/api/reference.md` and `agents.md` as unchanged, and README is not mentioned.

### [NOTE] The `plan_windows` description is inaccurate

The design says `plan_windows` widens a short last window to its two-bucket minimum. The code absorbs a short trailing remainder into the previous window (`coverage_rebuild.py:287-292`) and widens only when the whole span is under two buckets (lines 279–280). With the boundary on the grid, the refresh does not run past the boundary except in that case.

### [NOTE] A repair with no pending windows still locks, pauses and can refuse

Pending windows are checked only in the dry run. With zero PENDING windows, a real run still takes the lock, pauses both jobs, and can exit 2 on a paused parent (state 3, line 173), with nothing to repair. Return 0 before the lock when no windows are pending.

### [NOTE] SIGTERM is missing from the state list

State 6 covers SIGKILL only. SIGTERM also skips `finally`, because Python's default handler terminates without unwinding, so it leaves the same paused jobs. Recovery is the same, but the design should say so.

### [NOTE] The frontmatter `interfaces` field does not list what the design provides

`interfaces: []` (line 7), but Provides (lines 256–258) offers `repair-coverage` as a one-command repair to other slices, and the health lines are provided too.

### [NOTE] Cutover mechanics are mis-described

Line 242 says the guards come from `cutover_174_calendar.py`, but `verify_migrate_target` and `verify_same_database` are defined in `scripts/cutover_common.py` (lines 254, 275). `_mt(..., as_owner=True)` only sets `MT_TIMESCALE_DB_URL` (`scripts/cutover_172_eligible_rollups.py:114-125`). `repair-coverage` reads the maintenance URL through `_get_maintenance_url`, so "as the owner" holds without that flag. The flag is harmless but misleading.

### [NOTE] The coverage lock check is not scoped to the database, and its two reads are not atomic

`pg_locks` is cluster-wide, and advisory keys are per database, so the check should filter on the current database. D5 also reads the job state and the lock in separate statements (line 224), so a repair that starts or ends between them gives one false FAIL. Reading both in one statement narrows the window.

### Run Digest

- Response length: 32753 chars
- Response is newline-free: no
- Tool calls made: 70
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 71
- Tokens — prompt / cached / cache write / completion / reasoning: 7866418 / 7588716 / 277620 / 168714 / not computed
- Duration: 703.0 s
- Cost: $0.96 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 26
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 26
- Finding-shaped matches — surviving validation: 26
