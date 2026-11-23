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
reviewedSha: e3f2dc8f4e2e0bf617956e98ad02091aa7c71b2d
reviewedBlob: 1e35e051007b5f187c003cd38613912ae25cb56b
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 34
injected:
  - key: input
    path: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md"
    chars: 13185
    sha256: 57236a96d977ea32d9ee23f6afe3f628b01cdbf84764b3644c53ccbe0b346db2
    whole: true
  - key: against
    path: "project-documents/user/architecture/140-arch.data-quality-operations.md"
    chars: 89388
    sha256: eef4e7a7119ffc438f421573cc76285b7cdf1da421c705407ddaddd6262c2715
    whole: true
filesRead:
  - "src/manta_trading/market/maintenance/coverage_rebuild.py"
  - "src/manta_trading/market/maintenance/cagg_parity.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/cli/commands/health.py"
  - "src/manta_trading/data/maintenance/status_coverage.py"
  - "test/integration/test_cagg_repair_target_next.py"
  - "test/unit/cli/commands/test_data_health.py"
  - "src/manta_trading/cli/commands/health_value_parity.py"
  - "test/integration/test_test_cluster_parity.py"
  - "src/manta_trading/market/schema/eligible_rollups_sql.py"
searches:
  - "list_files **/{coverage_rebuild,cagg_parity,cagg_repair,cagg_freshness,status_coverage,health_backup,health_coverage,health}*.py in /home/manta/source/repos/manta/trading-data"
  - "grep COVERAGE_|MINUTE_COVERAGE|DAILY_COVERAGE|HEALTH_.*TIMEOUT|STATEMENT_TIMEOUT in /home/manta/source/repos/manta/trading-data"
  - "list_files **/{310-coverage*,175*,174*,cutover_17*}* in /home/manta/source/repos/manta/trading-data"
  - "grep rebuild.coverage|rebuild_coverage|verify_coverage|caggs_app|--verify|coverage_rebuild in /home/manta/source/repos/manta/trading-data"
  - "grep minute_coverage|daily_coverage in /home/manta/source/repos/manta/trading-data"
  - "grep OnCalendar|TimeoutStartSec|ExecStart|\\[Timer\\]|\\[Service\\] in /home/manta/source/repos/manta/trading-data"
  - "grep (minute|daily)_coverage in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^def |^class |_REFRESH_SUBWINDOW|statement_timeout|proc_name|PROC_REFRESH in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/cagg_repair.py"
  - "grep as_owner|\\.env|MAINTENANCE|environ|def _mt|def _read_env|dotenv in /home/manta/source/repos/manta/trading-data/scripts/cutover_common.py"
  - "grep verify_coverage|head_within_one_bucket|head_lag|_print_coverage_verification|coverage_span|source_span in /home/manta/source/repos/manta/trading-data"
  - "grep def _mt|as_owner|MT_TIMESCALE|env=|environ in /home/manta/source/repos/manta/trading-data/scripts/cutover_172_eligible_rollups.py"
  - "grep (minute|daily)_coverage|first_bucket|last_bucket|AS bars|minute_count|time_bucket\\(|bucket_interval|COVERAGE_BUCKET_INTERVAL in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep len\\(checks\\)|len\\(result|check_coverage_freshness|gather\\(|render_lines|verdict_line|UNHEALTHY|healthy is|exit_code == 1|EXIT_UNHEALTHY in /home/manta/source/repos/manta/trading-data/test"
  - "grep mock|Mock|patch|execute\\.call|call_count|assert_called in /home/manta/source/repos/manta/trading-data/test/unit/market/test_coverage_rebuild.py"
  - "grep statement_timeout|QueryCanceled in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/minute_session_mass.py"
  - "grep scheduler|max_background_workers|background_workers|timescaledb_job|run_maintenance in /home/manta/source/repos/manta/trading-data/test"
  - "grep ^MINUTE_CAGG_CHUNK_INTERVAL|^MINUTE_[A-Z0-9_]*START_OFFSET|^MINUTE_CAGG_[A-Z_]*OFFSET|^MINUTE_CAGG_GRANULARITIES|^_CAGG_MAINTENANCE_STANDING_RULE|^_CAGG_MAINTENANCE_STANDING_RULE in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^def |^[A-Z_]+ *[:=] in /home/manta/source/repos/manta/trading-data/scripts/cutover_common.py"
  - "grep MINUTE_CAGG_REFRESH_START_OFFSET|MINUTE_CAGG_REFRESH_END_OFFSET in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep alter_job|scheduled => false|pause|verify|standing in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks/310-coverage-cagg-rebuild.md"
  - "grep mt-run in /home/manta/source/repos/manta/trading-data"
  - "grep minute_coverage|daily_coverage|COVERAGE in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/queries.py"
  - "grep verify_same_database|verify_migrate_target|PRIMARY_URL_KEYS in /home/manta/source/repos/manta/trading-data/scripts"
sectionsInDocument: 33
sectionsCovered: 33
effort: xhigh
turns: 35
promptTokens: 1852643
cachedTokens: 1659877
cacheWriteTokens: 192738
completionTokens: 118225
durationSeconds: 501.6
costUsd: 0.449597
costBasis: provider
squadronVersion: 0.24.37
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "Repair as specified skips the stranded windows it exists to fix"
    location: "src/manta_trading/market/maintenance/coverage_rebuild.py:483-487"
  - id: F002
    severity: concern
    category: architecture-alignment
    summary: "Minute parity measures against the rollup, contrary to the architecture's decided source"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:79-82"
  - id: F003
    severity: concern
    category: architecture-alignment
    summary: "Architecture is not amended, though the design changes what it states"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:39-42"
  - id: F004
    severity: concern
    category: error-handling
    summary: "Exit-code contract is unspecified and conflicts with the sibling command"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:39-40"
  - id: F005
    severity: concern
    category: integration
    summary: "The `--verify` switch leaves `verify_coverage` and its callers unaccounted for"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:107"
  - id: F006
    severity: concern
    category: integration
    summary: "The new commands have no `--target`, but the NEXT path and the Provides claim need one"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:135"
  - id: F007
    severity: concern
    category: correctness
    summary: "The judged range is misdescribed, and the 2024 windows fall outside the stated scope"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:38"
  - id: F008
    severity: concern
    category: under-specification
    summary: "`COVERAGE_PARITY_SETTLE` and the statement timeouts have no values"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:84"
  - id: F009
    severity: concern
    category: error-handling
    summary: "The health error path contradicts D2 and D5, and the stated timeout is not in the code"
    location: "src/manta_trading/cli/commands/health.py:302-315"
  - id: F010
    severity: concern
    category: integration
    summary: "`_TimeoutConnection` cannot take the named timeout the design requires, and repair loses cancel-on-interrupt"
    location: "src/manta_trading/market/maintenance/cagg_parity.py:193-208"
  - id: F011
    severity: concern
    category: integration
    summary: "Health wiring is unspecified, and an existing `gather` test breaks without a patch"
    location: "test/unit/cli/commands/test_data_health.py:600-647"
  - id: F012
    severity: concern
    category: testing
    summary: "The \"no TimescaleDB scheduler\" premise is contradicted by the test suite"
    location: "test/integration/test_test_cluster_parity.py:68-76"
  - id: F013
    severity: concern
    category: state-management
    summary: "The stated backstop for a paused job fires days late, and a killed script leaves jobs paused"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:180"
  - id: F014
    severity: concern
    category: state-management
    summary: "The cutover's states and transitions are not enumerated"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:112"
  - id: F015
    severity: concern
    category: operator-walk
    summary: "Operator walk: the health unit goes red on deploy and stays red after any deep backfill"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:164-168"
  - id: F016
    severity: concern
    category: scope
    summary: "D6's trigger is undefined, and the repair path is not reusable"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:123"
  - id: F017
    severity: concern
    category: proportionality
    summary: "Proportionality: one check is exposed twice, and the Provides claim is speculative"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:39-41"
  - id: F018
    severity: concern
    category: safety
    summary: "The cutover script omits the URL guards that five cutovers use"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:112"
  - id: F019
    severity: concern
    category: dependencies
    summary: "Frontmatter dependencies and interfaces are incomplete"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:6-7"
  - id: F020
    severity: concern
    category: error-handling
    summary: "Zero judged windows would pass vacuously"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:84"
  - id: F021
    severity: note
    category: evidence
    summary: "Measured minute population differs from the architecture's record"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:101"
  - id: F022
    severity: note
    category: clarity
    summary: "The component structure contradicts itself and does not name the new module"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:72"
  - id: F023
    severity: note
    category: clarity
    summary: "Development Approach step 6 is unclear"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:191"
  - id: F024
    severity: note
    category: non-functional
    summary: "Hourly load is not assessed"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:118"
  - id: F025
    severity: pass
    category: correctness
    summary: "Window alignment and the rejection of the 70-day grid are correct"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:94-97"
  - id: F026
    severity: pass
    category: integration
    summary: "The pre-flight functions exist with the polarity D4 states"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:109-113"
  - id: F027
    severity: pass
    category: dependencies
    summary: "The health timer and the dependency on slice 919 match the code"
    location: "project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md:58"
---

# Review: slice — slice 175

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Repair as specified skips the stranded windows it exists to fix

The design makes `repair_coverage` "the existing sub-window refresh loop pointed at a given list of windows" (slice line 71) and says repair "refreshes each PENDING window" (line 86). The loop skips any window for which `_window_is_materialized` is true unless `force=True` (483-484). That check is an EXISTS over any row in the window's `time_bucket` range (296-318), and its docstring says a window holding some rows counts as done. A stranded window is partly materialized by definition: minute 2025 holds 88 M of 443 M minutes (slice line 23), and any window with rows for any symbol passes the check. Repair would therefore skip the PENDING windows, re-check them, and exit 1 (lines 40 and 145/149 fail). The VIX.INDX case (lines 24, 159) stays wrong, and the `--dry-run` in walkthrough step 2 (line 165) would list the wrong windows. `rebuild-coverage --force` already exists for this (data.py:3882-3888). The design must say repair runs with force semantics and takes its windows from the parity result. It must also say that `repair_coverage` calls `assert_policies_paused` itself (coverage_rebuild.py:326), since D4 (line 111) requires the pre-flight there, and what type `windows` is.

### [CONCERN] Minute parity measures against the rollup, contrary to the architecture's decided source

The Data Flow table compares `minute_coverage` against `SUM(minute_count)` of `minute_4hour_ohlcv`. The SQL matches the cagg definition (`SUM(minute_count) AS bars`, minute.py:2289). But the architecture fixes the coverage caggs' measurement source as raw (`COVERAGE_SOURCE_TABLE`, constants.py:710-712; architecture lines 1301-1314), and says measuring against raw "makes the verdict cover the whole two-hop chain." The design's check is blind to a hole in `minute_4hour_ohlcv`, because that hole is copied into `minute_coverage` and both sides agree. The rollup's policy reaches back only `MINUTE_CAGG_REFRESH_START_OFFSET`, 10 days (constants.py:767; eligible_rollups_sql.py:182-186), so a stranded rollup window is outside policy too. The raw-to-4h hop is checked only by slice 163's `caggs verify`, which `gather()` never calls (health.py:164-226). The design should either compare against raw and name its cost (slice 163's raw COUNT is the expensive scan), or keep 4h, state that the raw-to-4h hop is unchecked hourly, and amend `COVERAGE_SOURCE_TABLE`. `WindowCounts.raw_count` (cagg_parity.py:66-72) would also carry the rollup sum under the name "raw."

### [CONCERN] Architecture is not amended, though the design changes what it states

The architecture says `verify` is the standing source-parity detector (architecture lines 792-801), and the standing rule text names only verify and repair (data.py:3491-3495). It also records the coverage caggs as excluded from verify/repair, with a bounded sub-window refresh as the remedy (architecture lines 1378-1384). This slice adds two verbs beside verify (D3), a health line, and new behavior for `rebuild-coverage --verify`. After it lands, the standing rule would not cover the coverage caggs and the "accepted residual" paragraph would be false. Technical Scope (lines 36-44) and the doc list (line 44) contain no architecture amendment. Add a dated amendment in the architecture's own form, and update `_CAGG_MAINTENANCE_STANDING_RULE` so an operator following the rule runs the coverage check too.

### [CONCERN] Exit-code contract is unspecified and conflicts with the sibling command

`verify-coverage` exits 1 on mismatch and `repair-coverage` exits 1 if anything still disagrees (lines 39-40). Refusal "with a named reason" (line 147) has no code. Existing `caggs verify` exits 2 on parity failure (data.py:3497-3498). `rebuild-coverage` exits 2 on `PreflightError` and 3 on `CoverageRebuildError` (data.py:4007-4012). Repair can also fail mid-sweep with `CoverageRebuildError`, which the design does not mention. The cutover script branches on return codes (scripts/cutover_172_eligible_rollups.py:244-252). Specify one table covering pass, mismatch, refused, and refresh failure, and say how it relates to `caggs verify`'s 2.

### [CONCERN] The `--verify` switch leaves `verify_coverage` and its callers unaccounted for

D3 says the switch is "so the repo does not keep a second, weaker verification," but never says what happens to `verify_coverage` (coverage_rebuild.py:539-588). It has three live callers: `--verify` (data.py:3990-3993), the post-rebuild report on every run (data.py:4004-4006, printed at 4052), and `_print_coverage_verification` (data.py:4064-4084), which reads its keys. Its tests pin the edge keys and `head_within_one_bucket` (test/integration/test_coverage_rebuild_sweep.py:184-188, 314-318, 334-337, 368-374). The design must either delete the function and rewrite those tests and the printer, or keep it and say the post-rebuild report stays edge-based.

### [CONCERN] The new commands have no `--target`, but the NEXT path and the Provides claim need one

`rebuild-coverage` takes `--target current|next` (data.py:3903-3907), and `family_view` resolves it (coverage_rebuild.py:103-113). `compute_coverage_parity` takes a target (line 70), but `verify-coverage` and `repair-coverage` as described (lines 39-40) do not, and `repair_coverage` (line 71) has none. `rebuild-coverage --verify --target next` is exercised by test/integration/test_cagg_repair_target_next.py:238-241 and by runbook 310 (line 181). The Provides claim (line 135) covers 169-style migrations, the same `_next` case slice 172 used, so it needs the target too.

### [CONCERN] The judged range is misdescribed, and the 2024 windows fall outside the stated scope

Line 38 says the parity runs "over the same 365-day, bucket-aligned windows `rebuild_coverage` already sweeps." Two things are wrong. First, `rebuild_coverage` sweeps the full source span, min to max plus one bucket (coverage_rebuild.py:440, 467), not a 365-day lookback. The 365 days is the policy's lookback, and the stranded data is older. Second, the windows are not 365 days: `plan_windows` snaps the sub-window to whole buckets, and `(365 d // 7 d) * 7 d` is 52 buckets, or 364 days (coverage_rebuild.py:283). The walkthrough judges 2024 windows (line 164), and Overview reports 2024 as 9% short (line 23). An implementer following "365-day windows" would miss exactly that data. D5 also judges to SETTLE (line 84) while rebuild includes the open bucket (coverage_rebuild.py:467), so the two are not "the same." State the range: full source span, to the SETTLE-judged end, in 364-day windows.

### [CONCERN] `COVERAGE_PARITY_SETTLE` and the statement timeouts have no values

`COVERAGE_PARITY_SETTLE` (line 84) does not exist in constants.py, and no PARITY constant exists. Its value decides whether live buckets are judged. The minute rollup's refresh has end_offset 4 h and schedule 1 h (constants.py:904-912), and the daily end_offset is 1 h (948-956). A SETTLE below about 5 h judges buckets the policy has not yet materialized, so the hourly unit would flap during ingest. The named statement timeouts (lines 102, 118) also have no values. The daily side measured 26 s (line 101), and `mt-health.service` has `TimeoutStartSec=600` (deploy/systemd/mt-health.service:18). Give SETTLE with its derivation, and both timeouts with margin over measured cost.

### [CONCERN] The health error path contradicts D2 and D5, and the stated timeout is not in the code

D5 says "the health command already runs under a statement timeout" (line 118). Only `check_minute_session_mass` (minute_session_mass.py:193) and the value-parity sample (health_value_parity.py:165-168) set a `SET LOCAL` timeout. The other queries in `gather` have none. D2 says a timeout "is reported as the check failing with the reason, never as a pass" (line 102). In `data_health`, `gather` is wrapped in an `except (OperationalError, QueryCanceled)` that exits 2 and prints only the early checks (302-315). A parity timeout would therefore abort the whole run and drop the other lines, not fail one line. The new check needs its own handler that returns a failing `HealthCheck` with the reason, or the design must accept exit 2 and say so. Other psycopg errors, such as `UndefinedTable`, also escape this handler.

### [CONCERN] `_TimeoutConnection` cannot take the named timeout the design requires, and repair loses cancel-on-interrupt

Line 63 requires `cagg_parity._TimeoutConnection` to supply the statement timeout and the backend cancel. The class hardcodes `MINUTE_CAGG_MAINTENANCE_STATEMENT_TIMEOUT` (1800 s) with no parameter (204-207). Health needs its own named timeout (line 118), so the class needs a timeout argument, which the design does not mention. Separately, `repair_coverage` takes a `conn` (line 71), and the existing loop has no cancel path. Its error message tells the operator to run `pg_cancel_backend` by hand (coverage_rebuild.py:509-514). D2 (line 102) and the interface both need the wrapper, so the design should say repair uses `_TimeoutConnection(autocommit=True)`.

### [CONCERN] Health wiring is unspecified, and an existing `gather` test breaks without a patch

`compute_coverage_parity` takes a `conninfo` and opens its own connection (line 70; `compute_parity` does the same at cagg_parity.py:366-385). `gather` takes an open `conn` and `settings` (health.py:164-169). The design does not say which argument the health check receives. `test_gather_produces_a_session_mass_check_and_no_quota_check` patches every I/O call in `gather` with a mock connection (602-639). A new unpatched parity call would open a real connection to the settings URL and fail the test. The design should name the call and the test change, following how value parity is patched at lines 636-639.

### [CONCERN] The "no TimescaleDB scheduler" premise is contradicted by the test suite

Line 154 says the test cluster has no scheduler, so staleness is deterministic. The repo's parity test asserts `timescaledb.max_background_workers > 0` and says zero workers "turns policy tests into hangs" (68-76). `test/integration/test_policy_advances_head.py` waits on the background scheduler (19-22, 259-267). Policies on the new coverage caggs would fire during a test and could refresh the stale window. The fixture should pause the coverage jobs, as `_paused` does in test_cagg_repair_target_next.py, or the design should state another way to hold the staleness. (test_tick_compressed.py:3 makes the same claim and may also be stale.)

### [CONCERN] The stated backstop for a paused job fires days late, and a killed script leaves jobs paused

Line 180 says the minute freshness check "would also fail if the minute job stayed paused." That check trips when the content lag exceeds `COVERAGE_CONTENT_STALENESS` = 7 d 4 h (constants.py:964-965; status_coverage.py:196). A paused job lets the lag grow one day per day, so the check fires only after roughly a week, not within the hour. A SIGKILL skips the `finally`. The stated recovery, "the next run's first step" resuming jobs, is not in Technical Scope (line 43) and is not described. Until someone reruns the script, `repair-coverage`'s pre-flight passes against paused jobs and leaves them paused. Name the first-step resume, the lock, and the time-to-detect.

### [CONCERN] The cutover's states and transitions are not enumerated

D4 says pause, repair, then resume in a `finally`, and check the resumed state from the catalog. The design does not say: (a) what happens when the resume itself fails, and what exit status results; (b) what happens when the second job's pause fails after the first succeeded, which the `finally` must cover; (c) what happens when two invocations overlap. The second run's pause sees the jobs already paused, and the first run's `finally` resumes them while the second is still refreshing. That is the race D4 (line 111) exists to prevent, and no run lock is described. `cutover_172_eligible_rollups.py:241-247` has the same shape and no lock. Each state needs a named continuation.

### [CONCERN] Operator walk: the health unit goes red on deploy and stays red after any deep backfill

From an existing installation: production already has the 2024–2025 strandings (lines 23-24). Once the code is deployed, the next `mt-health.timer` run at :50 (deploy/systemd/mt-health.timer:8) fails until the cutover runs. The design does not order deploy against cutover. From a clean start: any deep backfill (line 30, or a cold-start daily history) strands windows older than 365 days (line 19 and D6), and health then fails until someone repairs. The only manual path is the runbook's SQL pause, then `repair-coverage` with the owner URL (runbook 310:159-181). Walkthrough step 5 (line 168) expects both lines passing, but the design gives no route there after the one-off cutover. State the deploy and cutover order, and the operator path after a backfill.

### [CONCERN] D6's trigger is undefined, and the repair path is not reusable

D6 says "if health fires repeatedly after the cutover, the backfill-refresh is the next slice." The health line is a standing state, failing every hour until repaired, so "repeatedly" is not a usable trigger. Name a count, for example repairs needed more than N times in a period. The one-off `scripts/cutover_175_coverage_parity.py` (line 43) is also not reusable, so the only path for the next stranding is the manual runbook. Put the pause, repair, and resume sequence behind a `repair-coverage` option that the cutover script calls. Then the next stranding has one command and the cutover is a thin wrapper.

### [CONCERN] Proportionality: one check is exposed twice, and the Provides claim is speculative

`verify-coverage` (line 39) and `rebuild-coverage --verify` (line 41, D3 at 107) would run the same parity check and print the same per-window table. Keep one. `rebuild-coverage --verify` already exists, takes `--family` and `--target`, and is pinned by the NEXT test and runbook 310, so it is the natural home. The Provides section (lines 133-135) names a future migration use that the design does not depend on; cut it to a sentence. The Value section (28-32) restates Overview (15-26) and can be cut.

### [CONCERN] The cutover script omits the URL guards that five cutovers use

The design says the script "uses the maintenance URL from `.env`." `scripts/cutover_common.py:248-290` defines `verify_same_database` and `verify_migrate_target`, which refuse when the checkout `.env` and `/etc/manta-trading.env` name different databases. Cutovers 083, 174, 304 and 922 call them (cutover_083_daily_gaps.py:115, cutover_174_calendar.py:214, cutover_922_overview.py:219). Cutover 172 sets `MT_TIMESCALE_DB_URL` to the maintenance URL with `_mt(..., as_owner=True)` (cutover_172_eligible_rollups.py:114-125). This script runs refresh and `alter_job` as the owner against production, so it should reuse the guard and the owner-URL pattern.

### [CONCERN] Frontmatter dependencies and interfaces are incomplete

`dependencies` lists 169, 172, 173 and 919. The design also depends on slice 163's `cagg_parity._TimeoutConnection` (line 63) and cagg_repair's job resolution and pre-flight (`resolve_cagg_jobs`, cagg_repair.py:134). It depends on slice 168's `assert_cagg_fresh` and the freshness check it cites (line 180). `interfaces` is `[]`, yet lines 133-135 provide `compute_coverage_parity` and `repair_coverage`. Add 163 and 168 to dependencies, and the two provided functions to interfaces.

### [CONCERN] Zero judged windows would pass vacuously

The judged range ends at the last bucket closed at least SETTLE ago (line 84). If the source is empty, or SETTLE leaves no windows, `compute_coverage_parity` returns no `WindowCounts`. `WindowCounts`-based `in_parity` is `all([])`, which is True (cagg_parity.py:141-143). The design says nothing about this, so the health line, exit code, and walkthrough would report healthy. The codebase rule for this is the vacuous-verdict rule (status_coverage.py:134-135). The design should give a verdict for zero judged windows and for an empty source, since a fresh install is legitimately empty.

### [NOTE] Measured minute population differs from the architecture's record

D2 says the minute comparison ran "over 12,163 symbols." The architecture records 5,871 minute symbols on a prod-shaped database in 2026-08 (architecture lines 1282-1283). Universe growth may explain the gap, but the design should say which population its cost was measured on, since D5 budgets an hourly run from that cost.

### [NOTE] The component structure contradicts itself and does not name the new module

Line 72 says the commands go "beside `rebuild-coverage`" in `data.py` and, in the same sentence, that they go in "a new module registered on the same `caggs_app`." No module name is given. Name the file.

### [NOTE] Development Approach step 6 is unclear

"both API references need nothing" does not say which references. Name them, or drop the phrase.

### [NOTE] Hourly load is not assessed

D5 accepts a roughly 30 s hourly full-history `COUNT(*)` over 71 M raw daily rows, on a host that also runs the daemon (architecture lines 1350-1353 raise the same concern for the policy). The figure is a single measured run, not sustained load. The architecture states no NFR for this path, so this is a note. The design should still state the hourly load it accepts.

### [PASS] Window alignment and the rejection of the 70-day grid are correct

`plan_windows` snaps to `COVERAGE_BUCKET_ORIGIN` (coverage_rebuild.py:274-278; constants.py:695), and `cagg_parity`'s 70-day grid is anchored at 1970 (cagg_parity.py:146-159), so it does not align to the 7-day origin. D1's rejection holds. The daily source (`COUNT(*)` over raw `daily_ohlcv`) matches the cagg definition (minute.py:2522-2524).

### [PASS] The pre-flight functions exist with the polarity D4 states

`assert_policies_paused` (coverage_rebuild.py:326-356) requires the target paused, and `assert_coverage_index_scheduled` (359-392) requires the parent scheduled, matching D4. The pause-and-resume-in-`finally` pattern and resolving jobs by name have precedent (cutover_172_eligible_rollups.py:241-247). The interfaces listed on line 62 all exist.

### [PASS] The health timer and the dependency on slice 919 match the code

`deploy/systemd/mt-health.timer:8` runs `OnCalendar=*-*-* *:50:00 UTC`, and `mt-health.service` runs `mt data health --record`, as the design says.

### Run Digest

- Response length: 30499 chars
- Response is newline-free: no
- Tool calls made: 34
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 35
- Tokens — prompt / cached / cache write / completion / reasoning: 1852643 / 1659877 / 192738 / 118225 / not computed
- Duration: 501.6 s
- Cost: $0.45 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 27
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 27
- Finding-shaped matches — surviving validation: 27

## Response (2026-11-23)

The design has been revised. Every FAIL and CONCERN is answered in it. Two premises were wrong, and each answer below says what was done instead.

- **Repair skipping stranded windows (FAIL).** Confirmed: `_window_is_materialized` treats any window with a row as done. `repair_coverage` now refreshes with `force=True`, takes its windows from the parity result as `list[SubWindow]`, and calls the pre-flight itself.
- **Minute source is the rollup.** Kept on purpose. Coverage is built from the 4h rollup, so that is the hop this check owns. The raw-to-4h hop stays with slice 163's `caggs verify`, and the design now says so. `COVERAGE_SOURCE_TABLE` is the freshness-edge source and does not change. The table labels the column `source`, not `raw`.
- **Architecture not amended.** Added to scope, together with the standing rule text.
- **Exit codes.** A table is added: 0 / 1 mismatch / 2 refused / 3 refresh failed / 4 jobs not resumed, following `rebuild-coverage`.
- **`verify_coverage` left behind, and one check exposed twice.** `verify-coverage` is dropped. `rebuild-coverage --verify` becomes the parity check, and `verify_coverage` is deleted with its tests rewritten.
- **No `--target`.** Added.
- **Judged range misdescribed.** Rewritten. The check now judges only history older than the policy boundary plus one bucket, in 364-day windows. That removes the settle constant and the flapping, because inside the boundary the policy self-heals every hour.
- **Missing values.** `COVERAGE_PARITY_STATEMENT_TIMEOUT` is 90 s, and repair keeps the existing 600 s.
- **Health error path.** The check catches `QueryCanceled` on its own connection and returns a failing line. Other database errors exit 2.
- **`_TimeoutConnection`.** It gains a `statement_timeout` keyword, and repair uses it with `autocommit=True`.
- **Health wiring.** Named, along with the `gather` test patch.
- **Scheduler premise.** The fixture now pauses both coverage jobs, whichever premise holds. (Measured earlier on the test cluster: policies never run there. The pause makes that irrelevant.)
- **Paused-job backstop and killed script.** Health now fails within the hour when a coverage job is unscheduled and no repair holds the advisory lock.
- **Cutover states not enumerated.** The seven states and their outcomes are listed. The lock prevents overlapping runs.
- **Health red on deploy.** The cutover runs from the checkout before the deploy. The operator path after a backfill is one command, which the health line names.
- **D6 trigger and reusability.** The trigger is two failing days within 30 days. The sequence lives in `repair-coverage --pause-jobs`, and the script is a thin wrapper around it.
- **URL guards.** `verify_migrate_target`, `verify_same_database` and the owner URL are added.
- **Dependencies.** 163 and 168 are added. `interfaces` in this project lists slice numbers, so it stays `[]`.
- **Zero judged windows.** Explicit named-reason passes for an empty source and for no history older than the boundary.
- **Notes.** The minute population is dated, the module is named, the API references are named, and the hourly load is accepted.
