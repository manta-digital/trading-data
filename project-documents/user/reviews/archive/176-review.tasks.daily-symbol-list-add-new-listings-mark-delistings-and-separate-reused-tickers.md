---
docType: review
layer: project
reviewType: tasks
slice: daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers
conventionsSource: none
projectRules: [general.md]
project: trading-data
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: ee1b627201b518042d27efe6bf58e6dd1e091bcf
reviewedBlob: 07d5f582cf802adf6054567eecb9e76f3a0b7a75
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 90
injected:
  - key: input
    path: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md"
    chars: 38119
    sha256: f2525ab8ad626d6e5797667ee267c5d229bdcc574d08ee0447b387ae4ced4ad2
    whole: true
  - key: against
    path: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md"
    chars: 45820
    sha256: 0554756e282afb855fe143f555fd5727a7b9c1cf4539ad8fd6117f11ad0d9f51
    whole: true
filesRead:
  - "/home/manta/.claude/projects/-home-manta-source-repos-manta-trading-data/6c2ede56-3b8f-4888-80d4-9480860efcfe/tool-results/toolu_01TyZ8c3VyNHoXT7NaYbxYjB.txt"
  - "src/manta_trading/data/locking.py"
  - "src/manta_trading/cli/commands/health.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/data/acquisition/daemon/pass_run_recorder.py"
  - "src/manta_trading/data/acquisition/pass_runs.py"
  - "src/manta_trading/firing_schedule.py"
  - "scripts/provision_roles.sql"
  - "src/manta_trading/market/schema/migrations/kalshi.py"
  - "test/integration/data/test_role_privileges.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/cli/commands/data.py"
  - "test/unit/cli/commands/test_data_health.py"
  - "test/integration/test_cagg_repair_target_next.py"
  - "src/manta_trading/api/eodhd_sync.py"
searches:
  - "grep OHLCV_CAGG_VIEWS|MINUTE_COVERAGE_VIEW|DAILY_COVERAGE_VIEW in /home/manta/source/repos/manta/trading-data"
  - "grep LOCK_KEY\\s*[:=]|_LOCK_KEY\\b.*=|advisory_lock\\w*\\(\\s*\\d|pg_try_advisory|pg_advisory in /home/manta/source/repos/manta/trading-data/src"
  - "grep MINUTE_MIGRATIONS|APP_ROLE\\b in /home/manta/source/repos/manta/trading-data/src"
  - "list_files **/{constants.py,data/locking.py,market/schema/migrations/minute.py,scripts/provision_roles.sql,test/integration/conftest.py,scripts/run_tests.py,scripts/cutover_common.py,scripts/cutover_175_coverage_parity.py,test/unit/test_cutover_175.py,scripts/capture_eodhd_fixture.py,scripts/check_api_docs.py,\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep Granularity\\.M5\\s*:|Granularity\\.H4\\s*:|minute_5min_ohlcv|minute_15min_ohlcv|minute_4hour_ohlcv|daily_weekly|daily_monthly|daily_quarterly in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep \\bsymbol\\s+(TEXT|VARCHAR|varchar|text)\\b|\\bsymbol\\s+TEXT\\b|\\bsymbol\\s+VARCHAR in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep CREATE (TABLE|MATERIALIZED VIEW)[^\\n]*\\n? in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/tick.py"
  - "grep \\bsymbol\\b.*(TEXT|VARCHAR) in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick"
  - "grep CREATE (TABLE|MATERIALIZED VIEW|TABLE IF NOT EXISTS|MATERIALIZED VIEW IF NOT EXISTS)\\s+\\S+ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep coverage_gaps|provider_symbol_mapping|backfill_state in /home/manta/source/repos/manta/trading-data/src"
  - "grep \\bsymbol\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/tick.py"
  - "grep first_listing_date|first_data_date|delisted_at_eodhd|delisted_date\\s|eodhd_type|eodhd_exchange|ON instruments\\s*\\(|ux_instruments|UNIQUE \\(symbol|instruments_symbol in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep DELETE FROM\\s+instruments|DELETE FROM\\s+\\w+|TRUNCATE|\\.execute\\(\\s*f?\"DELETE|\"DELETE\\b in /home/manta/source/repos/manta/trading-data"
  - "grep DELETE\\s+FROM|DELETE\\s*\\n?\\s*FROM in /home/manta/source/repos/manta/trading-data"
  - "grep delisted_at_eodhd|_delisted\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def filter_v1_universe|def build_upsert_rows|def fetch_v1_universe|def upsert_eodhd_universe|def update_names|def fetch_active_us|def fetch_delisted_us|def fetch_indx|def preflight|class EodhdSchemaError|class EodhdAccessError in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep _update_delisted_date_if_needed|if sym_bars:|if bars:|update_data_gaps\\(|def _update_delisted in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon"
  - "grep ^def |^class |^async def |    def \\w+\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/symbols.py"
  - "grep cache|_invalidate|def |^class  in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/instrument_registry.py"
  - "grep class PassKind|class PassRunOutcome|class PassRunRecorder|def latest_ended|def latest_|PROVIDER_UNAVAILABLE|INCOMPLETE|FAILED =|COMPLETE =|def close_open|open rows|left open|killed in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition"
  - "grep def schedule_for|DAILY_PASS_FIRING_TIMES_UTC|MINUTE_PASS|PassKind\\. in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep _rewind_to_059|def _rewind|PassKind|CHECK in /home/manta/source/repos/manta/trading-data/test/integration/test_migration_060_pass_kind_tick.py"
  - "grep for kind in|PassKind\\)|list\\(PassKind|tuple\\(PassKind|in PassKind|OVERVIEW|PASS_KINDS|_KINDS\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep len\\(MIGRATIONS\\)|test_chain_ends_at|069|== 7\\d|\"0\\d\\d_\\w+\" in /home/manta/source/repos/manta/trading-data/test/unit/test_schema_migrations.py"
  - "grep def provisioned_roles|def app_conn|WRITE_TABLES|^def |^class |fixture|def test_\\w+ in /home/manta/source/repos/manta/trading-data/test/integration/data/test_role_privileges.py"
  - "grep WRITE|GRANT|TO trading_app|enumerat|minute_ohlcv|rollup|coverage in /home/manta/source/repos/manta/trading-data/scripts/provision_roles.sql"
  - "grep provision_roles|GRANT[^;\\n]*pass_runs|GRANT[^;\\n]*TO \\{APP_ROLE\\}|GRANT[^\\n]*TO \\{app_role\\} in /home/manta/source/repos/manta/trading-data"
  - "grep provision_roles|provision in /home/manta/source/repos/manta/trading-data"
  - "list_files {scripts/cutover_0244_symbol_names.py,src/manta_trading/data/universe/names.py,test/integration/test_rebuild_orchestrator.py,test/integration/test_instrument_names_refresh.py,test/integration/test_instrument_registry_integration.py,test/integration/api_server/test_symbols_search.py,test/unit/univers\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep def session_migrated_db|def app_conn|def provisioned_roles|def fire_unit|def hold_timer|def release_timer|def hold_|def release_|def fire_unit in /home/manta/source/repos/manta/trading-data"
  - "grep QuotaBucketMisconfiguredError|class QuotaWaitAborted|QUOTA_BUCKET_VAR\\s*[:=]|class QuotaBucket\\b|class CallType|EOD\\s*=|def eodhd_get|def eodhd_ticker in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep only.names|skip.finnhub|only.finnhub|def instruments_rebuild|def rebuild|Next, in order|No instruments found|_refresh_instrument_names|summary\\.get\\(|non_us|rebuild|populate.delisted|QUOTA_BUCKET_VAR|pass_run_recorder|all.active|--symbols|--list in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep class Runner|def __init__|def _open_daily_run|def run_|_open_daily_run\\(|daily_granularity|DAILY|if .*DAILY.* in|pass_run_recorder|QUOTA_BUCKET_VAR in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep _START_OFFSET|_END_OFFSET|REFRESH_WINDOW|refresh.*window|COVERAGE_REFRESH|COVERAGE.*OFFSET in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep upsert_eodhd_universe|update_names\\(|refresh_instrument_names|_refresh_instrument_names|load_existing_by_symbol|_count_and_sample_orphans|_delete_orphans|_ORPHAN_GATE|non_us_dropped|orphans_deleted|only_names|only-names|skip_finnhub|skip-finnhub|names\\.py|from manta_trading.data.universe.names|unive\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep run_rebuild|instruments_rebuild|\"rebuild\"|instruments rebuild|\\brebuild\\b.*instruments|Finnhub enrichment|only_finnhub in /home/manta/source/repos/manta/trading-data"
  - "grep First-time universe build|instruments rebuild|cutover_0244|EODHD|FINNHUB|Finnhub in /home/manta/source/repos/manta/trading-data"
  - "grep \"minute_hourly_ohlcv\"|Granularity\\.H1\\s*:|Granularity\\.M15\\s*:|Granularity\\.M5\\s*:|^[A-Z_]+\\s*(:[^=]+)?=\\s*\\{$|_GRANULARITY_TABLE|GRANULARITY_TABLE\\w*\\s*[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep def test_pass_tokens_equal_pass_kind|accounting|PassKind|def test_.*kind|seed.*pass_runs|INSERT INTO pass_runs in /home/manta/source/repos/manta/trading-data"
  - "grep PassKind|for kind in|len\\(PassKind|_ALL_KINDS|expected.*kinds|\"daily\", \"minute\"|\\(\"daily\"|\\[\\\"daily\\\" in /home/manta/source/repos/manta/trading-data/test"
  - "grep CaggTarget\\.NEXT|_next|NEXT_SUFFIX|DROP MATERIALIZED VIEW IF EXISTS \\{ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep def test_\\w+.*(kind|pass)|PassKind|for kind in in /home/manta/source/repos/manta/trading-data/test/load/test_189_operations_nfr.py"
  - "grep _prev|PREV_SUFFIX|drop.*_prev|DROP.*prev in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ADD COLUMN[^\\n]*timezone|timezone\\s+TEXT|timezone\\s+VARCHAR|\\btimezone\\b.*trading_calendars|trading_calendars.*\\btimezone\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep @caggs_app\\.command\\(\\s*\"[a-z-]+\"|\"--family\"|\"--verify\"|MT_TIMESCALE_TEST_URL|MT_RUN_LOAD_TESTS|ALLOW|allowlist|_STRIP|PRODUCTION in /home/manta/source/repos/manta/trading-data"
  - "grep def \\w+|caggs_app|refresh|--granularity|--start|--end|\"--verify\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep def gather|def _check_|HealthCheck\\(|checks = \\[|return \\[|CheckSeverity\\.|check_coverage_freshness\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health.py"
  - "grep gather\\(|len\\(checks\\)|len\\(result\\.checks\\)|\\.checks\\)\\s*==|check names|\"daily data\"|\"data status\"|EXPECTED_CHECKS|CHECK_NAMES in /home/manta/source/repos/manta/trading-data/test"
  - "grep EXIT_HEALTHY|exit_code == 0|\\.ok for|all\\(c\\.ok|all\\(.*\\.ok\\b|verdict.*== \"OK\"|\"healthy\"|overall|assert .*ok is True|EXIT_UNHEALTHY in /home/manta/source/repos/manta/trading-data/test"
  - "grep delisted_date|_update_delisted|delisted.*stay.*NULL|assert.*delisted_date\\s+is None in /home/manta/source/repos/manta/trading-data/test"
  - "grep staging_\\w+|CREATE (TEMP|TEMPORARY|UNLOGGED)? ?TABLE|CREATE TABLE (IF NOT EXISTS )?\\{ in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep . in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep ^(async )?def |^class  in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep ^ in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep _do_daily_symbol\\(|_process_daily_symbol\\(|run_daily_refetch\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
sectionsInDocument: 18
sectionsCovered: 15
sectionsNotCovered:
  - "Context Summary"
  - "Working notes for every task"
  - "Tasks"
effort: xhigh
turns: 91
promptTokens: 9116723
cachedTokens: 8798437
cacheWriteTokens: 318200
completionTokens: 218934
durationSeconds: 947.6
costUsd: 1.154888
costBasis: provider
runId: run-20261215-p5-e4bf5fe4
squadronVersion: 0.25.13
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "8.3 retires delisted rows on a failed fetch and on a malformed bulk response"
    location: "src/manta_trading/data/acquisition/daemon/daily.py:859"
  - id: F002
    severity: concern
    category: design-alignment
    summary: "7.3 drops the design's requirement that X has a row here"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:150-151"
  - id: F003
    severity: concern
    category: testability
    summary: "The 5.2 timeout test cannot be written as specified"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:112-117"
  - id: F004
    severity: concern
    category: correctness
    summary: "\"Exactly the rows X returned before\" is false for a split"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:115-123"
  - id: F005
    severity: concern
    category: coverage
    summary: "Cutover live checks omit the symbol endpoints and the ANT_old range"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:257"
  - id: F006
    severity: concern
    category: correctness
    summary: "An open pending bucket never clears by policy or by --pending"
    location: "src/manta_trading/constants.py:664"
  - id: F007
    severity: concern
    category: size
    summary: "10.1 and 10.3 are too large for their efforts"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:188-206"
  - id: F008
    severity: note
    category: specification
    summary: "The rename function's bucket width and return shape are unspecified"
    location: "src/manta_trading/market/schema/migrations/minute.py:2283"
  - id: F009
    severity: note
    category: scope
    summary: "2.2's \"it moves\" branch hands a data-moving decision to the implementer"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:71"
  - id: F010
    severity: note
    category: error-handling
    summary: "A target twin that still has rows blocks its move"
    location: "src/manta_trading/data/universe/rebuild.py:277"
  - id: F011
    severity: note
    category: correctness
    summary: "14.1 undercounts the `non_us_dropped` rename sites"
    location: "src/manta_trading/data/universe/rebuild.py:324"
  - id: F012
    severity: note
    category: duplication
    summary: "A second copy of the view list sits outside 2.1's grep"
    location: "src/manta_trading/cli/commands/data.py:3148"
  - id: F013
    severity: note
    category: coverage
    summary: "15.1 omits walkthrough steps 10 and 11 and adds checks the design does not ask for"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:257-260"
  - id: F014
    severity: note
    category: size
    summary: "15.2's cutover unit tests exceed what the success criteria need"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:262"
  - id: F015
    severity: note
    category: commits
    summary: "The commit at line 208 bundles three features"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:208"
  - id: F016
    severity: note
    category: documentation
    summary: "Frontmatter `projectState` is truncated"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:10-11"
  - id: F017
    severity: note
    category: design-alignment
    summary: "Task order departs from the design's Risk Assessment without updating it"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:487"
  - id: F018
    severity: pass
    category: coverage
    summary: "Every design test case maps to a task"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:69-260"
  - id: F019
    severity: pass
    category: correctness
    summary: "Named code, constants and counts match the repo"
    location: "src/manta_trading/constants.py:1227"
  - id: F020
    severity: pass
    category: correctness
    summary: "Lock release on rollback fits the move design"
    location: "src/manta_trading/data/locking.py:168"
---

# Review: tasks — slice 176

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] 8.3 retires delisted rows on a failed fetch and on a malformed bulk response

Task lines 170–173 call `_update_delisted_date_if_needed` at both sites "whether or not bars came back", with no outcome gate. Two paths then write `delisted_date` for a row the fetch never confirmed as over:
- Per-symbol path (`_do_daily_symbol`, daily.py:843–862): a 5xx or network failure gives `TRANSIENT_FAILURE` with `bars = []`. `eodhd_get` returns non-429 responses to the caller (eodhd_sync.py:179). The new behavior sets `delisted_date` to the last stored bar. The row then leaves the daily selector (`data/acquisition/symbols.py:75–76` selects `delisted_date IS NULL`), so its final fetch is never retried.
- Bulk path (daily.py:698–701): a JSON parse failure sets `all_bars = []` (daily.py:648–652). Every symbol becomes `EMPTY`, so every delisted row with a NULL `delisted_date` gets the same write in one cycle.

Design D5 (design line 259) covers "EODHD returns no bars". A failed call is not that. Fix: call only when the outcome is SUCCESS or EMPTY at both sites. Add TRANSIENT_FAILURE and parse-failure cases to 8.4 (lines 172–173), which tests only "no bars".

### [CONCERN] 7.3 drops the design's requirement that X has a row here

Design line 151 limits D2 to "a base ticker `X` that has a row here with stored daily bars". Line 151 skips only when `X` "has no stored daily bars". A base can have bars but no row: the old orphan delete removed `instruments` rows and left bars (rebuild.py:277). Such a ticker would be moved, which D2 excludes. 7.4 (line 157) tests only "a row and no stored bars". Fix: add the row condition to 7.3 and a 7.4 case for bars with no row.

### [CONCERN] The 5.2 timeout test cannot be written as specified

Line 112 sets `statement_timeout` from `SYMBOL_MOVE_STATEMENT_TIMEOUT`. Line 117 says the test "set[s] a tiny timeout". Nothing gives `move_history` a parameter, and a patch to the constants module would not reach a name imported by value. Fix: have `move_history` take the timeout as a parameter that defaults to the constant, and say so in 5.1.

### [CONCERN] "Exactly the rows X returned before" is false for a split

Lines 115 and 123 assert that after a move `T` returns exactly `X`'s earlier rows in each bar table and each of the nine views, with none for `X` in the span. That holds for a rename. For a split, `T` holds only data through `C`, `X` keeps the later bars, and D4 leaves the cutoff bucket under `X` until a refresh (design lines 232, 234). Design line 382 has the same wording. Fix: state the exact-rows assertion for renames, and for splits assert "rows through C move; the cutoff bucket stays under X until refreshed", as line 125 does for the pending case.

### [CONCERN] Cutover live checks omit the symbol endpoints and the ANT_old range

Design success criteria 1–2 (design lines 370–371) and walkthrough step 6 (design line 409) require `/api/v1/symbols/ANT` to return Anthropic and active, `/api/v1/symbols/ANT_old` to return Anteon International Corp and inactive, and ANT_old's 1d bars to run 2002-03-12 to 2006-06-08. Line 257 lists only "live API checks for ANT, ANT_old at 1d and 1w" plus the 1mo/1q comparison. The first production run would have no check on those criteria. Fix: add the symbol checks and the date range to line 257.

### [CONCERN] An open pending bucket never clears by policy or by --pending

constants.py:652–672 says a policy re-materializes only buckets fully inside its window, and "nothing does" refresh an open bucket. D4 (design line 238) says a recent reuse "clears this way". A reuse detected mid-week can give a cutoff bucket that is still open: coverage buckets are 7 days and quarterly rows are 3 months. Tasks 12.2 (lines 223–224) and 13.1 (lines 231–232) have no rule for this. The row turns 24 hours old, the health check fails, and the command it names may not clear it. Fix: state the rule in 12.2 and 13.1. For example, exclude open-bucket rows from the 24-hour check until the bucket closes, or have `--pending` refuse them. I could not verify whether an explicit refresh materializes an open bucket. The task should say which behavior it relies on.

### [CONCERN] 10.1 and 10.3 are too large for their efforts

10.1 (effort 5) has ten bullets (lines 189–198): run lock, fetch, diff, guard, `find_moves`, moves, pending clearing, recompute, apply, outcomes, recorder, deadline, `run_for_daily_pass`, and the report. 10.3 (effort 4) has 28 scenario items across lines 203–206. Split 10.1 into (a) the run path and outcomes and (b) lock, dry run, deadline and `run_for_daily_pass`. Split 10.3 along the design's own groups (moves and step 2; refusals, pending and outcomes; lock, deadline, restart and dry run), each with its own effort.

### [NOTE] The rename function's bucket width and return shape are unspecified

Lines 80–82 say "bucket ends on or before cutoff_day" for the daily and coverage views. Their widths differ: weekly, monthly and quarterly are calendar intervals, and coverage uses a 7-day `time_bucket` (minute.py:2283–2287). The task does not say how the function gets each width, nor the return columns 5.3 needs. 3.2's quarter case should catch a wrong quarter width.

### [NOTE] 2.2's "it moves" branch hands a data-moving decision to the implementer

I found no other live public table with a `symbol` column. `coverage_gaps` was dropped in migration 020 (minute.py:1521–1528), and the `_prev` caggs are dropped by 064, so the branch should not trigger. If it does, it asks for a table move with "a cutoff rule" the task never defines, plus a D3 amendment. Replace it with "stop and report".

### [NOTE] A target twin that still has rows blocks its move

Bar and link tables have no foreign key to `instruments`, and the old orphan delete removed only `instruments` rows. If a twin still has bars or `acquisition_state` rows, its move hits a unique violation, the ticker stays pending, and no task says what to do. The design's measured counts assume none exist. The dry run would surface the pending ticker, but nothing in the plan clears it.

### [NOTE] 14.1 undercounts the `non_us_dropped` rename sites

Line 243 names "the summary dict and the log line in rebuild.py, and the key list ... in data.py". The key also appears at rebuild.py:74 and :104 (counter), :143 (assignment), :149 (log) and :324 (the summary's initial dict). Missing :324 leaves a stale zero key. Say "rename every occurrence".

### [NOTE] A second copy of the view list sits outside 2.1's grep

Line 64 asks for the list to be derived from the granularity map. But its importer check greps only `OHLCV_CAGG_VIEWS`. `caggs refresh` has its own `_ALL_CAGG_VIEWS` (data.py:3148–3154) with the same seven names. Add it to 2.1 so the names live in one place.

### [NOTE] 15.1 omits walkthrough steps 10 and 11 and adds checks the design does not ask for

Walkthrough step 10 (`rebuild` exits non-zero) is covered by the 14.2 unit test, and step 11 (stale health) by 13.2. The 1mo/1q bar-count and volume-sum comparisons on line 257 go beyond design step 6, which asks only for 1w. Justify them in the design or cut them.

### [NOTE] 15.2's cutover unit tests exceed what the success criteria need

The criteria need idempotent re-runs and the dry-run guards. The other cases (each step's pass and fail, the daily count mismatch, the first-bar date, health) are sensible but not required by the design. Keep the re-run and guard cases and trim the rest, or keep them and say why.

### [NOTE] The commit at line 208 bundles three features

Tasks 8, 9 and 10 (writer, pass kind with migration 072, update run) are each tested working points, but one commit covers all three. Add `**Commit**` markers after 8 and after 9 to keep commits semantic.

### [NOTE] Frontmatter `projectState` is truncated

Line 11 ends mid-sentence at "(issue" with no number and no closing parenthesis.

### [NOTE] Task order departs from the design's Risk Assessment without updating it

The design says the `move_history` test is the first implementation task. The task file reorders it (line 39) and says it refines the design. The design should be updated to match, since D4 requires that.

### [PASS] Every design test case maps to a task

I walked all 51 lines of the design's Test Cases (design lines 431–481). Each maps to a task: 3.2, 5.2, 5.4, 6.3, 7.2, 7.4, 8.2, 8.4, 9.2, 10.3, 11.2, 12.3, 13.2 or 14.2.

### [PASS] Named code, constants and counts match the repo

Checked against the code: `OHLCV_CAGG_VIEWS` (health.py:70–78) matches `GRANULARITY_SOURCE` in order. The lock keys (`SYNC_ADVISORY_LOCK_KEY` 262_000_001, `TICK_*` 220_000_001/2) match. `trading_calendars.timezone` exists. `data.py` is 4,249 lines ("~4,250"). `assert len(MIGRATIONS) == 72` and `test_chain_ends_at_069` match 3.1. `_rewind_to_059` builds its CHECK from `PassKind` minus `TICK` (test_migration_060_pass_kind_tick.py:38), as 9.1 says.

### [PASS] Lock release on rollback fits the move design

`try_advisory_lock` takes `pg_try_advisory_xact_lock`, so a rolled-back move releases every lock it took. The single-lock assertion (locking.py:120–128) tracks only `advisory_lock` keys, so 5.2's assertion case holds.

### Run Digest

- Response length: 25846 chars
- Response is newline-free: no
- Tool calls made: 90
- Tool calls failed: 3
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 91
- Tokens — prompt / cached / cache write / completion / reasoning: 9116723 / 8798437 / 318200 / 218934 / not computed
- Duration: 947.6 s
- Cost: $1.15 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 20
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 20
- Finding-shaped matches — surviving validation: 20
