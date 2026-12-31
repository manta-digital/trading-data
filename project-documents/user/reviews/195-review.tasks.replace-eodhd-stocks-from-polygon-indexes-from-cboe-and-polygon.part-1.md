---
docType: review
layer: project
reviewType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
targetKind: slice
rulesSource: project
conventionsSource: none
projectRules: []
project: trading-data
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 304a5723bbeefbeac75176e433ab0538ca0fde85
reviewedBlob: ed19f49bd29236352f99641b3435caf074c90ee6
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 91
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
    chars: 35536
    sha256: 1968e63b4ee69a42b0ca0760ef20d4b5c86bb3e04ddc02097a3de8a0e57ee70f
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 60178
    sha256: a566c60c938888b43a0cf1c8c3da144371af0f2d4be123a8917eb193ec2b32f3
    whole: true
filesRead:
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/data/acquisition/symbols.py"
  - "src/manta_trading/data/quality/polygon_daily.py"
  - "src/manta_trading/api/http_retry.py"
  - "src/manta_trading/data/quality/accuracy.py"
  - "test/unit/data/quality/test_polygon_daily.py"
  - "test/unit/data/acquisition/daemon/test_review_fixes_912.py"
  - "src/manta_trading/data/gaps/update_data_gaps.py"
  - "test/unit/data/acquisition/daemon/test_daily_completion_flag.py"
  - "src/manta_trading/constants.py"
  - "test/unit/data/acquisition/daemon/test_runner.py"
  - "test/unit/data/acquisition/daemon/test_runner_pass_runs.py"
  - "test/unit/data/acquisition/daemon/test_runner_histories.py"
  - "src/manta_trading/data/adjustment/traded_bars.py"
  - "src/manta_trading/data/adjustment/ingest.py"
  - "src/manta_trading/data/gaps/daily_gap_reconcile.py"
  - "src/manta_trading/cli/commands/data.py"
  - "test/unit/data/acquisition/daemon/_harness.py"
  - "test/load/test_146_part2_nfrs.py"
  - "test/integration/test_daily_volume_refresh.py"
  - "scripts/cutover_180_alpaca_minutes.py"
  - "scripts/upgrade_production.py"
  - "test/unit/data/acquisition/daemon/test_daily_cycle_work_gating.py"
searches:
  - "grep polygon_daily in /home/manta/source/repos/manta/trading-data"
  - "grep class RetryPolicy|def request_with_retry|retry_on|class .*Retry in /home/manta/source/repos/manta/trading-data/src"
  - "grep _run_steady_state_cycle|_select_daily_mode|_bulk_eod_url|_bars_by_symbol|_fetch_trailing_sessions|_trailing_session_dates|_WARM_OUTCOMES|DailyMode|EODHD_BULK_EOD_BASE_COST in /home/manta/source/repos/manta/trading-data"
  - "grep def run_daily_cycle|nothing_actionable in /home/manta/source/repos/manta/trading-data"
  - "grep polygon_daily in /home/manta/source/repos/manta/trading-data"
  - "grep _run_steady_state_cycle|_select_daily_mode|_bulk_eod_url|_bars_by_symbol|_fetch_trailing_sessions|_trailing_session_dates|_WARM_OUTCOMES|DailyMode|EODHD_BULK_EOD_BASE_COST in /home/manta/source/repos/manta/trading-data"
  - "grep def run_daily_cycle|run_daily_cycle\\( in /home/manta/source/repos/manta/trading-data"
  - "grep eodhd_get\\(|def _do_daily_symbol in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition"
  - "grep polygon|Polygon|POLYGON in /home/manta/source/repos/manta/trading-data/src/manta_trading/daemon/runner.py"
  - "grep advisory|application_name|pg_locks|pg_stat_activity in /home/manta/source/repos/manta/trading-data/src"
  - "grep class ProviderType|EODHD *=|POLYGON|class .*Provider.*Enum in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep 08[0-9]|83|len\\(|MINUTE_MIGRATIONS|052|LAST|newest in /home/manta/source/repos/manta/trading-data/test/unit/test_schema_migrations.py"
  - "grep \"0[78][0-9]\"|'0[78][0-9]'|08[0-4]|MINUTE_MIGRATIONS|\\(\\\"0 in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep ProviderType|len\\(|== 1[0-9]|members in /home/manta/source/repos/manta/trading-data/test/unit/test_provider_types.py"
  - "grep def |Polygon|polygon|price_check|_check_prices|make_price_check_fn|class Runner|run_ca_update|daily_pass|pass_runs|detail|RuntimeError in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep def pending_daily_symbols|def iter_active_instruments|def update_data_gaps|def force_reset_terminal|def _replace|def reconcile_calendar|def update_daily|provider = %s|'eodhd'|ProviderType\\.EODHD|DailyProviderName in /home/manta/source/repos/manta/trading-data/src"
  - "grep 'eodhd'|ProviderType\\.EODHD|\"eodhd\" in /home/manta/source/repos/manta/trading-data/scripts"
  - "list_files {scripts/cutover_common.py,scripts/cutover_*.py,scripts/upgrade_production.py,scripts/minute_restore_gaps.py,scripts/cut_*.py,test/script_loader.py,test/fixtures/**/README.md,test/fixtures/*} in /home/manta/source/repos/manta/trading-data"
  - "grep def hold_timers|def release_all|def require_passed|def read_history_weeks|def run_job|CALL run_job|start_offset|rebuild-coverage|repair-coverage|--family|def fetch|ALPACA_SYMBOLS_PER_REQUEST|polygon-daily-snapshot|-{stamp}|%Y%m%dT%H%M%SZ|-cutover\\.md|_cutover\\.md in /home/manta/source/repos/manta/trading-data"
  - "grep def hold_timers|def release_all|def require_passed|def read_history_weeks|def run_job|CALL run_job|start_offset|rebuild-coverage|repair-coverage|def fetch\\(|ALPACA_SYMBOLS_PER_REQUEST|polygon-daily-snapshot|cutover\\.md in /home/manta/source/repos/manta/trading-data"
  - "grep DailyBar\\(|PolygonDays\\(|MarketDays|read_market_day|from manta_trading.*polygon|a_day_without_bars|Days\\b.*class|class .*Days|RetryPolicy\\( in /home/manta/source/repos/manta/trading-data"
  - "grep DAILY_REFRESH_TRAILING_SESSIONS|DAILY_OWED_SESSIONS_PER_PASS|DAILY_BAR_REVISION_DAYS|POLYGON_|STOCK_BARS_MIN_SHARE|ROUNDED_PRICE_OFF|PRICE_SOURCES_AGREE|ACCURACY_BUDGET|PRICE_CHECK_SYMBOLS_PER_DAY|DAEMON_LOCK_TIMEOUT|195_000|_000_001 in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def test_chain_ends_at_052|priority1|052|newest in /home/manta/source/repos/manta/trading-data/test"
  - "grep chain_ends_at_052|priority1|MIGRATIONS\\[-1\\]|\\[-1\\]\\[\"id\"\\]|== \"052|052_ in /home/manta/source/repos/manta/trading-data/test"
  - "grep 080_session_accuracy|079_|\\[-1\\]|last migration|newest migration|MINUTE_MIGRATIONS\\[-1\\]|ids\\[-1\\]|\\[-1\\] in /home/manta/source/repos/manta/trading-data/test"
  - "grep INSERT INTO splits|DELETE FROM splits|UPDATE splits|INTO splits|FROM splits|UPDATE\\s+splits|splits\\s+SET|INSERT INTO\\s+\\w*splits|DELETE FROM\\s+\\w*splits in /home/manta/source/repos/manta/trading-data/src"
  - "grep counts_attempt|RETRY_EXHAUSTED|FAILED_RETRYABLE|PROVIDER_HOLE|def |MAX_ATTEMPTS|attempts in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/update_data_gaps.py"
  - "grep run_price_check|make_price_check_fn|polygon|Polygon|RuntimeError|detail in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon"
  - "grep \"daemon\",\\s*\"run\"|daemon run|MT_POLYGON_API_KEY|runner_class|test_a_daily_run_takes_symbols|--daily|--granularity|\\\"daily\\\"\\] in /home/manta/source/repos/manta/trading-data/test"
  - "grep def runner_class|MT_POLYGON_API_KEY|def test_a_daily_run_takes_symbols|--daily|invoke\\(|granularit in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_daemon_run_scope.py"
  - "grep \"daemon\",\\s*\"run\"|daemon run|\\[\"daemon\"|\"run\", \"--daily\"|--daily in /home/manta/source/repos/manta/trading-data/test"
  - "grep CliRunner|invoke\\(|daemon_run|Runner\\(|MT_ALPACA|alpaca_api_key|polygon|def _validate|granularit in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon/test_stop_when_done_invocations.py"
  - "grep def daemon_run|Runner\\(|make_price_check_fn|MT_ALPACA|alpaca_api_key|polygon_api_key|make_ca_update_fn|make_symbol_list|run_price_check|run_ca_update|_validate_credentials in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "list_files {src/manta_trading/cli/commands/market_day.py,src/manta_trading/cli/commands/health.py,src/manta_trading/cli/commands/indexes.py,src/manta_trading/data/quality/accuracy.py,test/load/test_167_data_status_nfr.py,test/load/test_146_part1_nfrs.py,project-documents/user/reference/daily-price-quality.md,p\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep fetched_at|max_tuples|decompress|def upsert_splits|def store_split_history|def refresh_splits|def fetch\\(|def check_daily_prices|def _rescale|timescaledb\\. in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment"
  - "grep add_typer|name=\"daily\"|daily_app|typer\\.Typer\\(|\\\"daily\\\"|@daily in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep def install|def release|def undo|def require|def stamp|def backup|def run_step|def _mt in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep class FetchStatus|FAILED_RETRYABLE|PROVIDER_HOLE *=|RETRY_EXHAUSTED *=|UNKNOWN *=|MAX_RETRY_COUNT|class LastAttemptOutcome in /home/manta/source/repos/manta/trading-data/src"
  - "grep polygon-daily-snapshot|polygon_daily_snapshot|daily-snapshot in /home/manta/source/repos/manta/trading-data"
  - "list_files {test/integration/test_split_refresh.py,test/integration/test_price_check.py,test/unit/data/adjustment/test_split_refresh.py,test/unit/data/adjustment/test_price_check.py,test/integration/test_daily_volume_refresh.py,test/integration/test_final_daily_fetch.py,test/unit/data/acquisition/daemon/test_d\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep import|patch\\(|eodhd|pending_daily|_do_daily_symbol|update_data_gaps|iter_active|provider|def test_ in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon/test_daily_resume_behavior.py"
  - "list_files /data/polygon-daily-snapshot* in ."
  - "grep def |should_continue|symbols=|run_daily_cycle|daily_func|polygon in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon/_harness.py"
  - "grep def fake_run_daily_cycle|def _daily|run_daily_cycle=|daily_func=|def .*daily.*\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep eod-bulk|bulk-last-day|eod_bulk|BULK_EOD|_bulk_eod|bulk_eod in /home/manta/source/repos/manta/trading-data/test"
  - "grep _do_daily_symbol|eodhd_get|run_daily_cycle|_run_daily_cycle|process_daily_symbol in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep def test_|patch\\(|_MOD|DailyMode in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon/test_daily_cycle_work_gating.py"
  - "grep session_accuracy|MIGRATIONS\\[-1\\]|last_id|LAST_MIGRATION|newest in /home/manta/source/repos/manta/trading-data/test/unit/test_schema_migrations.py"
  - "list_files {scripts/provision_roles.sql,test/**/test_cold_start.py,test/**/test_role_privileges.py,src/manta_trading/market/schema/session_accuracy_sql.py,src/manta_trading/data/gaps/calendar_reconcile.py,test/unit/test_migration_051_052.py,test/integration/test_cold_start.py,test/integration/test_role_privile\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep def _bulk|_run_steady_state_cycle|def _pool_mock|class _ExplodingHTTPClient|def _work in /home/manta/source/repos/manta/trading-data/test"
  - "grep upsert_splits|store_split_history|upsert_dividends|from manta_trading.data.adjustment.ingest|adjustment\\.ingest in /home/manta/source/repos/manta/trading-data/test"
  - "grep run_daily_cycle|daily|pytest\\.mark|load in /home/manta/source/repos/manta/trading-data/test/load/test_146_part1_nfrs.py"
  - "grep update_data_gaps\\( in /home/manta/source/repos/manta/trading-data"
  - "grep provider=|provider,|provider\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep provider=|provider,|_PROVIDER in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/calendar_reconcile.py"
  - "grep provider=|_PROVIDER in /home/manta/source/repos/manta/trading-data/scripts/minute_restore_gaps.py"
sectionsInDocument: 19
sectionsCovered: 19
effort: xhigh
turns: 92
promptTokens: 8637004
cachedTokens: 8304948
cacheWriteTokens: 331970
completionTokens: 193639
durationSeconds: 762.1
costUsd: 1.102999
costBasis: provider
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "Task 5 removes the `update_data_gaps` provider default but names only some callers"
    location: "src/manta_trading/data/acquisition/daemon/daily.py:920"
  - id: F002
    severity: concern
    category: sequencing
    summary: "Task 12b's re-cut after `--undo` depends on a rename that nothing makes re-runnable"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:296"
  - id: F003
    severity: concern
    category: completeness
    summary: "Task 9b's claim that only the two files Task 9c deletes still use a deleted name is false"
    location: "test/unit/data/acquisition/daemon/test_daily_completion_flag.py:112"
  - id: F004
    severity: concern
    category: test-coverage
    summary: "Task 9c's `rg` success criterion fails on comments and docstrings the task does not name"
    location: "src/manta_trading/constants.py:1056"
  - id: F005
    severity: concern
    category: test-coverage
    summary: "Task 13 runs one load test, though the stage changes what two others exercise"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:319"
  - id: F006
    severity: concern
    category: sizing
    summary: "Task 12b bundles too much for one effort-3 task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:292"
  - id: F007
    severity: note
    category: completeness
    summary: "`DailyBar` gains `open`, but no step says `read_market_day` fills it"
    location: "src/manta_trading/data/quality/polygon_daily.py:102"
  - id: F008
    severity: note
    category: completeness
    summary: "Some `run_daily_cycle` fakes are not named; only the catch-all covers them"
    location: "test/unit/data/acquisition/daemon/_harness.py:169"
  - id: F009
    severity: note
    category: granularity
    summary: "Task 6 is missing, and a line explains the gap"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:172"
  - id: F010
    severity: note
    category: completeness
    summary: "Task 7 says the store \"refuses\" a future split and `ingest` \"skips\" one, and does not say which layer filters"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:151"
  - id: F011
    severity: note
    category: completeness
    summary: "Task 10 creates a command module but does not say to register its group"
    location: "src/manta_trading/cli/commands/data.py:117"
  - id: F012
    severity: note
    category: unverified
    summary: "The Polygon snapshot path and format could not be checked"
    location: "unverified"
  - id: F013
    severity: note
    category: process
    summary: "Load tests have no CI gate, by explicit decision"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:69"
  - id: F014
    severity: note
    category: error-handling
    summary: "A session Polygon never answers leaves a permanent failure with no exit"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:193"
  - id: F015
    severity: note
    category: completeness
    summary: "A migration cannot print, so \"Print how many\" has no effect"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:131"
  - id: F016
    severity: note
    category: completeness
    summary: "The Task 5 `rg` also matches rows that must stay `eodhd` until stage 4"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:279"
  - id: F017
    severity: note
    category: completeness
    summary: "Task 5 says `test_schema_migrations.py` pins \"the newest one\" without naming the two pins"
    location: "test/unit/test_schema_migrations.py:260"
  - id: F018
    severity: note
    category: test-coverage
    summary: "`test_warnings_name_the_right_cause` asserts `nothing_actionable` with an owed-session query it does not patch"
    location: "test/unit/data/acquisition/daemon/test_review_fixes_912.py:239"
  - id: F019
    severity: pass
    category: uncategorized
    summary: "Every stage-1 test case in the design is covered by some task"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:729"
  - id: F020
    severity: pass
    category: uncategorized
    summary: "Most existing-code claims in the file are accurate"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:522"
  - id: F021
    severity: pass
    category: uncategorized
    summary: "Commit markers sit at working points, and tests follow their implementation"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:68"
---

# Review: tasks — slice 195

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 5 removes the `update_data_gaps` provider default but names only some callers

Task 5 says "all callers pass one" (line 135) and points the agent at `rg "'eodhd'|ProviderType.EODHD"` (line 138). The per-symbol call in `_do_daily_symbol` at `daily.py:920` passes no `provider=` and contains no token that rg matches. The bulk call at `daily.py:670` (live until Task 9c) is the same. Both rely on the default at `update_data_gaps.py:59`. Once the default is removed, both raise a TypeError for the missing keyword-only argument at the Task 5 marker, which line 68 says must not happen. Name both sites and say they pass the stock's provider from the one function in line 127 (`polygon` for stocks). Passing `'eodhd'` for a stock would write a second daily row, which the new index refuses.

### [CONCERN] Task 12b's re-cut after `--undo` depends on a rename that nothing makes re-runnable

Step 2 says "apply migration 081. Then run its rename of the stock state rows once more: after an `--undo` the migration counts as applied." After `--undo`, 081 is in the ledger, so applying it again does nothing. The rename exists only as SQL inside the 081 entry that Task 5 writes (lines 128–133). No task makes it a callable the cutover can run. The test at line 309 ("An `--undo`, then the cutover again: the state rows say `polygon`") cannot pass as written. Task 5 should put the rename in a SQL module, as `session_accuracy_sql.py` is, and Task 12b should call it.

### [CONCERN] Task 9b's claim that only the two files Task 9c deletes still use a deleted name is false

Line 239 says that after 9b only `test_daily_bulk_eod.py` and `test_daily_mode_selection_sql.py` still use a name 9c deletes. `test_daily_completion_flag.py` still imports `DailyMode` inside `_cycle` (line 112) and patches `daily._select_daily_mode` with `DailyMode.STEADY_STATE` (lines 135–138). Line 241 replaces only the `_run_steady_state_cycle` patch, so these survive 9b and break at 9c: the patch raises AttributeError and the import raises ImportError. Name their removal in 9b. Line 240 also has 9b update `test_daily_bulk_eod.py`, which 9c deletes. Drop it from 9b's list.

### [CONCERN] Task 9c's `rg` success criterion fails on comments and docstrings the task does not name

Line 254 requires `rg` for each deleted name over `src`, `test`, `scripts` and `deploy` to find nothing. Three mentions survive the listed deletions:
- `constants.py:1056`: "same pattern as DailyMode above".
- `test_review_fixes_912.py:66–73`: the docstring of `test_steady_state_preserves_unactionable_counts` names `_run_steady_state_cycle`. Task 9b edits that test (line 242).
- `test_daily_completion_flag.py:6–8`: text names `_run_steady_state_cycle`.

Name these edits in 9b or 9c, or drop `rg` from the criterion.

### [CONCERN] Task 13 runs one load test, though the stage changes what two others exercise

The convention (line 69) says the agent runs the load tests in the task that closes a stage, and that run is the gate. Task 13 (line 319) runs only `test_167`. Tasks 9a and 9b change the daily call and the `run_daily_cycle` fakes that `test/load/test_146_part1_nfrs.py:138` and `test/load/test_146_part2_nfrs.py:109` and `:146` use. Add both `test_146` files to Task 13's checks.

### [CONCERN] Task 12b bundles too much for one effort-3 task

Task 12b (lines 294–310) asks for a seven-step script with a repair rule over two sources, a lock-taking dry run, a backup that is written and recounted, a transactional rewrite with the decompression limit lifted, rollups, a report, an `--undo` that restores prices and state rows, and six test groups including kill-and-rerun. That is more than one effort-3 task, and more than the file's ~300-line convention (line 66) allows for one script. Split it: 12b-1 the repair rule as pure functions, the comparison and `--dry-run`, with the three-way tests; 12b-2 the steps, backup, `--undo` and report, with the kill and undo tests.

### [NOTE] `DailyBar` gains `open`, but no step says `read_market_day` fills it

`read_market_day` builds `DailyBar(h, l, c, v)` positionally (lines 102–105). A required `open` field fails there until someone adds `one["o"]`. The equality test at `test/unit/data/quality/test_polygon_daily.py:46–51` will pin it once its expected value includes `open`, and the mechanical-update rule covers that. Name the `o` field in Task 3 anyway, because Task 12b's repair compares all four prices.

### [NOTE] Some `run_daily_cycle` fakes are not named; only the catch-all covers them

Task 9b names the fakes in `test_runner_sigterm.py` and `test_146_part1` (line 240) and then says "those of the runner tests that name their arguments." `RecordingDailyCycle.__call__` (`_harness.py:169–175`, no `**kwargs`) feeds `test_daily_resume_behavior.py`, which the design's stage-1 table lists (slice line 662) and 9b does not. `test_146_part2_nfrs.py:109–111` and `:146–148` are the same kind of fake. Each raises TypeError once the runner passes `polygon=`. The catch-all probably covers them; name them.

### [NOTE] Task 6 is missing, and a line explains the gap

The numbering runs 1–5, 7, 8a, 8b and so on. Line 172 explains that "Number 6 is not used." Renumber or drop the note. This does not block work.

### [NOTE] Task 7 says the store "refuses" a future split and `ingest` "skips" one, and does not say which layer filters

Line 151 says the store refuses a split whose ex-date has not come, and line 155 says `ingest.upsert_splits` skips them. Today `upsert_splits` (`ingest.py:114–150`) accepts every row. If the store raises, one future split in a batch fails the whole batch. State that `ingest` filters first and the store raises, or that the store skips and returns what it skipped.

### [NOTE] Task 10 creates a command module but does not say to register its group

`mt data daily` needs a Typer group added to `data_app`. The groups are registered with `add_typer` at `data.py:117–156`. Line 261 says only "a new command group". Add the registration step.

### [NOTE] The Polygon snapshot path and format could not be checked

Tasks 2 (line 86) and 12b (line 297) read `/data/polygon-daily-snapshot`, described as one grouped answer per session. Reads outside the working directory are blocked in this environment, so I could not list it. Task 2 should list the directory and record the format in the README it already asks for.

### [NOTE] Load tests have no CI gate, by explicit decision

The criteria ask for a CI task when a load test exists. The file states the choice outright: CI runs unit tests only, the agent runs load tests at stage close, and no task changes CI. The slice says the same (slice lines 646–647). Because the decision is explicit, this is a note. If CI should gate `test_167`, that needs its own task, and CI has no database to run it on.

### [NOTE] A session Polygon never answers leaves a permanent failure with no exit

Under D1 (slice lines 245–247), an empty or 403 answer for a session older than `POLYGON_PUBLISH_DELAY` is an error. The step fails and the session stays owed. Task 8b (lines 193–197) covers ten failed passes followed by success, but not a session that never answers. Every pass would then fail and the health row would stay FAIL, with the walk re-asking that session each time. The design does not list this case, and no data is lost. Say what the operator should do.

### [NOTE] A migration cannot print, so "Print how many" has no effect

Migration SQL runs inside the migration runner, so its counts do not reach an operator unless recorded, for example by `RAISE NOTICE` or a table. Say where the count goes, or drop "print".

### [NOTE] The Task 5 `rg` also matches rows that must stay `eodhd` until stage 4

`ca_update_due` reads the `__bulk_ca__` sentinel with `provider = 'eodhd'` (`runner.py:279`), `_advance_ca_sentinel` writes it (`runner.py:966`), and `ingest.py` writes splits and dividends with source `'eodhd'` (lines 134 and 173). The slice renames the sentinel and the rounds in stage 4 (slice lines 213–214). Task 5 keeps minute rows and monthly rounds (line 138) but not these. Name them as kept so a rename does not reach them.

### [NOTE] Task 5 says `test_schema_migrations.py` pins "the newest one" without naming the two pins

Line 143 gives no detail. The count is at line 260 (`== 83`), and the last ID is at line 1357 in `test_chain_ends_at_074` (`"080_session_accuracy"`). Both change with 081. The convention (line 67) covers them, but a reader may only look at the count.

### [NOTE] `test_warnings_name_the_right_cause` asserts `nothing_actionable` with an owed-session query it does not patch

Line 242 says the rest of this file stays. The test at lines 225–245 asserts `report.nothing_actionable is True` (line 239) with no owed session, and it does not patch the query that 9b adds. The pool mock probably yields no rows, so it probably still passes, but that depends on how the query is written. Say in 9b that this test relies on an empty owed-session result, or patch the query.

### [PASS] Every stage-1 test case in the design is covered by some task

I checked each stage-1 line of the Test Cases section (729–760). The reading cases are covered by 8a, 8b and 9b, and 11 covers the health counts. The volume case is covered by Task 7 and 9b. The second-state-row refusal is covered by Task 5. The kill-and-rerun case for the price cutover is covered by 12b. The Cboe, Treasury, ticker-change, dividend and spin-off cases belong to later stages.

### [PASS] Most existing-code claims in the file are accurate

Verified: the `polygon_daily.py` symbols and its 403-is-empty rule (`polygon_daily.py:83–89`); `RetryPolicy` and the three retried errors (`http_retry.py:81–104`); four `ProviderType` members, matching the pinned test; migration count 83 and last ID 080; the `test_chain_ends_at_052` assertion at `test_migration_051_052.py:186`; `hold_timers`, `release_all`, `read_history_weeks`, `TradedBarsClient.fetch` (OHLCV), `run_job`, and the coverage commands; the split writers at `ingest.py:132` and `split_refresh.py:217,226`; `price_check.py`'s `fetched_at` query and decompression setting; no `application_name` in `src`; `POLYGON_LOCK_KEY` free of collisions; `DAILY_REFRESH_TRAILING_SESSIONS` = 5; the named test files; and the three `eodhd_get` sites in `daily.py`, one of which survives. Two claims were not verified: the `/data` snapshot (blocked) and a `RetryPolicy` change I could not see yet.

### [PASS] Commit markers sit at working points, and tests follow their implementation

Markers follow Tasks 2, 4, 5, 7, 8b, 9a, 9b, 9c, 11, 12b and 13. Tasks 3, 8a, 10 and 12a go with the next marker, as the convention states. Each implementation task includes its tests in the same task, and no marker is a checkbox.

### Run Digest

- Response length: 27437 chars
- Response is newline-free: no
- Tool calls made: 91
- Tool calls failed: 3
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 92
- Tokens — prompt / cached / cache write / completion / reasoning: 8637004 / 8304948 / 331970 / 193639 / not computed
- Duration: 762.1 s
- Cost: $1.10 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21
