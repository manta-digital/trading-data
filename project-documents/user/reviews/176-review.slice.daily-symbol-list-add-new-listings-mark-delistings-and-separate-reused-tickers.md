---
docType: review
layer: project
reviewType: slice
slice: daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers
conventionsSource: none
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: 7a817fc34a2bdd40409952c9f4a5b57288939e01
reviewedBlob: 4791bb488ae15778f2a7b02e8566a76e74ccd609
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 77
injected:
  - key: input
    path: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md"
    chars: 42392
    sha256: ed838c8227794eb3b2eb8a43200204820f72219ea25f09f5ba5fd57baf4c528c
    whole: true
  - key: against
    path: "project-documents/user/architecture/140-arch.data-quality-operations.md"
    chars: 93511
    sha256: 5dee39905edce6778346b7f6256a29ffe687c52783ad36297b6e5cea2739a767
    whole: true
filesRead:
  - "src/manta_trading/data/locking.py"
  - "src/manta_trading/data/acquisition/pass_runs.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/api/eodhd_sync.py"
  - "src/manta_trading/data/acquisition/quota.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/data/universe/populate_delisted_dates.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "test/integration/data/test_role_privileges.py"
  - "scripts/provision_roles.sql"
  - "src/manta_trading/cli/commands/health.py"
  - "src/manta_trading/cli/commands/data.py"
  - "scripts/cutover_046_index_symbols.py"
  - "src/manta_trading/market/schema/migrations/index_symbols.py"
  - "src/manta_trading/market/maintenance/coverage_jobs.py"
  - "src/manta_trading/firing_schedule.py"
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "src/manta_trading/data/eodhd_ticker.py"
searches:
  - "list_files src/manta_trading/data/universe/**/*.py in ."
  - "grep upsert_eodhd_universe|update_names|universe\\.names|from .*\\bnames\\b import|rebuild_orchestrator|only_names|only-names in ."
  - "grep class PassKind|def latest_ended|class PassRunRepository|OUTCOME|class .*Outcome|INCOMPLETE|PROVIDER_UNAVAILABLE in ."
  - "grep class PassKind|def latest_ended|class PassRunRepository|class PassRunOutcome|def open|def close|walk_anchor|PassRunOutcome\\.|INCOMPLETE|COMPLETE_QUOTA in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep OHLCV_CAGG_VIEWS|run_ca_update|_update_delisted_date_if_needed|DELETE FROM instruments|DELETE FROM\\s+\\w+|SECURITY DEFINER|max_tuples_decompressed|pg_try_advisory_lock|SYMBOL_LIST|\\b220_000_00\\d|262_000_001|175_000_00\\d in /home/manta/source/repos/manta/trading-data"
  - "grep def |QUOTA_BUCKET_VAR|class QuotaBucket|404|status_code|raise EodhdAccessError|class Eodhd\\w+Error|CallType in /home/manta/source/repos/manta/trading-data/src/manta_trading/api/eodhd_sync.py"
  - "grep QUOTA_BUCKET_VAR|class QuotaBucket|class CallType|EOD\\b|def |class |QuotaExhausted|raise  in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/quota.py"
  - "grep FIRING|firing|def schedule_for|DAILY|MINUTE\\b|PassKind\\.|HEALTH_|STALE|SYMBOL in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^def |^class |^[A-Z_]+ *[:=]|EodhdAccessError|EodhdSchemaError|status_code in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
  - "grep fetch_v1_universe|def run_rebuild|def _fetch in /home/manta/source/repos/manta/trading-data/src"
  - "grep def schedule_for|PassKind\\.|def |DAILY|MINUTE in /home/manta/source/repos/manta/trading-data/src/manta_trading/firing_schedule.py"
  - "grep spent_today|_spent_log|quota_ledger|daily_quota|EODHD_DAILY_QUOTA|mt-daily|mt-minute-pass|--stop-when-done|--daily in /home/manta/source/repos/manta/trading-data"
  - "grep _delisted\\b|delisted_at_eodhd|with_exchange in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
  - "grep def eodhd_ticker|SECURITY DEFINER|search_path|REVOKE|GRANT .* TO|maintenance role|migration role|mt_app|application role in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep populate_delisted_dates|QUOTA_BUCKET_VAR|QuotaBucket\\(|def instruments_|@instruments_app|rebuild|only_finnhub|instruments_app|caggs_app|def caggs_refresh|def refresh in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep GRANT[^;\\n]*(UPDATE|ALL)[^;\\n]*(instruments|daily_ohlcv|minute_ohlcv|splits|dividends|universe_members|data_gaps|acquisition_state)|GRANT[^\\n]*ON (instruments|daily_ohlcv|minute_ohlcv|splits|dividends|universe_members|data_gaps|acquisition_state)|ON TABLE|REVOKE in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep CREATE TABLE( IF NOT EXISTS)? instruments|symbol\\s+TEXT\\s+(NOT NULL\\s+)?UNIQUE|UNIQUE[^\\n]*symbol|canonical_id[^\\n]*UNIQUE|UNIQUE[^\\n]*canonical_id in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep GRANT|APP_ROLE in /home/manta/source/repos/manta/trading-data"
  - "grep GRANT|REVOKE|ALTER DEFAULT in /home/manta/source/repos/manta/trading-data/scripts/provision_roles.sql"
  - "grep def test_|instruments|DELETE|UPDATE|caggs|materializ|_hypertable|pass_kind|PassKind|migration_id|last in /home/manta/source/repos/manta/trading-data/test/integration/data/test_role_privileges.py"
  - "grep class HealthCheck|def gather|^def |^class |OHLCV_CAGG_VIEWS|HealthCheck\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health.py"
  - "list_files scripts/cutover_*.py in /home/manta/source/repos/manta/trading-data"
  - "grep cutover_0244|cutover pattern|cutover_1|instruments rebuild in /home/manta/source/repos/manta/trading-data"
  - "list_files {test/unit/universe/test_universe_upsert_rows.py,test/integration/test_instrument_names_refresh.py,test/integration/test_rebuild_orchestrator.py,test/integration/api_server/test_symbols_search.py,test/load/test_922_overview_nfr.py,test/unit/test_schema_migrations.py,test/unit/api_server/test_openapi\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep test_pass_tokens_equal_pass_kind|def test_.*pass_kind|index_symbols|renames|RENAME TO|ALTER TABLE .* RENAME in /home/manta/source/repos/manta/trading-data"
  - "grep UPDATE|symbol|cagg|rollup|MATERIALIZED|INDX in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/index_symbols.py"
  - "grep ^from |^import |^    from manta|^        from manta in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/instrument_registry.py"
  - "grep ^from |^import  in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/__init__.py"
  - "grep ^from manta_trading\\.data\\.(universe|acquisition)|^from manta_trading\\.data\\.base|^\\s+from manta_trading\\.data\\.universe in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition"
  - "grep mt-run in /home/manta/source/repos/manta/trading-data"
  - "grep @router\\.get|@app\\.get|APIRouter\\(|prefix= in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes"
  - "grep \"/api/v1/bars|\"/api/v1/symbols|\"1w\"|\"1d\"|1w\\b|granularity.*Query|Query\\(.*granularity in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep class Granularity|= \"1d\"|= \"1w\"|= \"1m\"|= \"1h\"|weekly|WEEKLY in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep def iter_active_instruments|WHERE|delisted|first_data_date|never|ORDER BY|IS NULL in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/symbols.py"
  - "grep delisted_date|first_data_date|effective_start|effective_end|PRE_LISTING|DELISTED in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps"
  - "grep def reconcile|def .*delete|DELETE FROM data_gaps|delisted|effective in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/daily_gap_reconcile.py"
  - "grep reconcile_daily_gaps|update_data_gaps\\(|def run_|clamp in /home/manta/source/repos/manta/trading-data"
  - "grep reconcile_daily_gaps\\( in /home/manta/source/repos/manta/trading-data"
  - "grep ^\\s*(symbol|old_symbol|new_symbol)\\s+(VARCHAR|TEXT|text)|CREATE TABLE[^(]*\\(|_pass_kind_check_sql|\"id\": \"0(6[5-9]|7\\d)_ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep DROP TABLE[^;\\n]*coverage_gaps|DROP TABLE[^;\\n]*backfill_state|coverage_gaps\\b.*(DROP|drop)|DROP TABLE IF EXISTS coverage_gaps in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep close_abandoned\\(|close_superseded\\(|for kind in PassKind|PassKind\\) in /home/manta/source/repos/manta/trading-data/src"
  - "grep def _conn_factory|conn_factory\\s*=|pool\\.connection\\(\\)|ConnectionPool\\(|pg_try_advisory_lock|pg_advisory_unlock|finally: in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep PassKind\\.(MINUTE|DAILY|TICK|KALSHI|ACCOUNTING|HEALTH)\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep COVERAGE_BUCKET_INTERVAL\\s*(:[^=]*)?=|^OHLCV_CAGG_VIEWS|^    \"(minute|daily)_\\w+_ohlcv\", in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep skip_finnhub|skip-finnhub|only_finnhub|only-finnhub|run_rebuild|instruments_rebuild|\\\"rebuild\\\"|gather\\(|len\\(checks\\)|check_names|== \\d+ checks|DAILY_PASS_FIRING_TIMES_UTC in /home/manta/source/repos/manta/trading-data/test"
  - "list_files project-documents/user/**/*140-slices* in /home/manta/source/repos/manta/trading-data"
  - "grep 176 in /home/manta/source/repos/manta/trading-data/project-documents/user"
  - "grep 176|symbol list|daily symbol|new listings|reused ticker|delist in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep adjusted_close|bar\\[\\\"close\\\"\\]|\\\"close\\\"\\]|\\.get\\(\\\"close\\\"\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep eodhd_get|import httpx|httpx\\.(Client|AsyncClient)|QuotaBucket|CallType in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/eodhd_symbol_list_client.py"
sectionsInDocument: 36
sectionsCovered: 36
effort: xhigh
turns: 78
promptTokens: 8291589
cachedTokens: 7948481
cacheWriteTokens: 343038
completionTokens: 206928
durationSeconds: 915.6
costUsd: 1.096551
costBasis: provider
runId: run-20261214-p4-cc6d8feb
squadronVersion: 0.25.13
findings:
  - id: F001
    severity: concern
    category: data-integrity
    summary: "A whole-row move assumes no new-company bars sit under the old row"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:192"
  - id: F002
    severity: concern
    category: under-specification
    summary: "The renamed-row case has no defined write set"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:193"
  - id: F003
    severity: concern
    category: correctness
    summary: "A partial move leaves gap rows that cover sessions before X's new start"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:221"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F004
    severity: concern
    category: concurrency
    summary: "The run lock may share a connection with the moves, which the ruling forbids"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:170"
  - id: F005
    severity: concern
    category: failure-handling
    summary: "A twin's insert is outside the move's transaction, so a re-run reclassifies the twin"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:213"
  - id: F006
    severity: concern
    category: operations
    summary: "\"Displaces nothing\" is not backed by the quota design"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:300"
  - id: F007
    severity: concern
    category: integration
    summary: "D2 assumes `eodhd_get` raises on 4xx and 5xx; it returns them"
    location: "src/manta_trading/api/eodhd_sync.py:107-109"
  - id: F008
    severity: concern
    category: integration
    summary: "The daily final-fetch change misses both call sites and the ordering"
    location: "src/manta_trading/data/acquisition/daemon/daily.py:698-701"
  - id: F009
    severity: concern
    category: dependency
    summary: "The writer in `data/base` takes a type defined in `data/universe`"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:116"
  - id: F010
    severity: concern
    category: walkthrough
    summary: "A fresh database has no designed path to a populated `instruments`"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:168"
  - id: F011
    severity: concern
    category: failure-handling
    summary: "Move transactions have no timeout and no overrun behaviour"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:213-216"
  - id: F012
    severity: concern
    category: state
    summary: "A deterministic failure leaves a ticker pending with no operator exit"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:188"
  - id: F013
    severity: concern
    category: state
    summary: "Refused tickers are not stored and are never examined again"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:154"
  - id: F014
    severity: concern
    category: accuracy
    summary: "The index-symbol precedent does not rename the same tables"
    location: "src/manta_trading/market/schema/migrations/index_symbols.py:33-40"
  - id: F015
    severity: concern
    category: numbers
    summary: "The relaxed measurement does not match the rule as written"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:197"
  - id: F016
    severity: concern
    category: cross-document
    summary: "Cutover verification omits `caggs verify`, which the architecture requires"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:421"
  - id: F017
    severity: concern
    category: cross-document
    summary: "The architecture still names the rebuild as the instrument-list mechanism"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:49"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F018
    severity: concern
    category: scope
    summary: "The slice plan requires the design to settle renamed companies; it does not"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:175-208"
  - id: F019
    severity: concern
    category: proportionality
    summary: "Proportionality: sections restate the decisions, and one paragraph is arithmetic with no decision"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:124-156"
  - id: F020
    severity: note
    category: clarity
    summary: "Outcome counts mix tickers and twins"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:316"
  - id: F021
    severity: note
    category: numbers
    summary: "The \"Added\" figure does not reconcile"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:61"
  - id: F022
    severity: note
    category: accuracy
    summary: "\"Coverage year\" is stale"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:249"
  - id: F023
    severity: note
    category: security
    summary: "The provisioning artifact already grants DML on new tables by default"
    location: "scripts/provision_roles.sql:305-308"
  - id: F024
    severity: note
    category: security
    summary: "\"No code path issues DELETE on instruments\" is a convention, not a grant"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:390"
  - id: F025
    severity: note
    category: integration
    summary: "The runner hook's signature differs from `run_ca_update`, and the quota variable's home is not named"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:163"
  - id: F026
    severity: note
    category: error-handling
    summary: "Symbol-list calls bypass the quota bucket, and the quota error types are not named"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:169"
  - id: F027
    severity: note
    category: under-specification
    summary: "The comparison must use the raw close"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:182"
  - id: F028
    severity: note
    category: metadata
    summary: "Frontmatter dependencies and interfaces are incomplete"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:6-10"
  - id: F029
    severity: note
    category: operations
    summary: "Delisted rows with no bars stay in the daily work list indefinitely"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:271"
  - id: F030
    severity: note
    category: walkthrough
    summary: "Walkthrough step 7 expects every count to be zero"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:423"
  - id: F031
    severity: note
    category: error-handling
    summary: "`caggs refresh --pending` has no failure rule and no exclusivity rule"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:256"
  - id: F032
    severity: note
    category: architecture
    summary: "A second persisted work table sits against the architecture's \"one control table\""
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:155"
  - id: F033
    severity: note
    category: under-specification
    summary: "D3's whole-row `instruments` update does not say how the row is chosen"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:224"
---

# Review: slice — slice 176

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] A whole-row move assumes no new-company bars sit under the old row

Line 192 justifies moving everything under X: "A delisted row has had no bars fetched since it was delisted." The daily and minute selectors still fetch a row flagged delisted whose `delisted_date` is NULL (`src/manta_trading/data/acquisition/symbols.py:75-76, 89-90`), and the daily pass writes every bar it gets (`src/manta_trading/data/acquisition/daemon/daily.py:698-701`). A flagged row with stored old-company bars and no `delisted_date` keeps being fetched. Once EODHD serves the new company under X, those bars land under X, and the whole-row branch moves them to T with the old data. D2 does not check this, and the dry-run gate (line 418) does not count it. Fix: require `delisted_date IS NOT NULL` for the whole-row branch, or refuse it when bars under X fall after the twin's last bar. Add a dry-run count and a Test Cases line.

### [CONCERN] The renamed-row case has no defined write set

Line 193 renames X's row to T when the active row's data through L is all of X's data. Step 5 (line 224) defines only a whole-row move (sets `delisted_at_eodhd = true`; line 222 moves `acquisition_state` for whole-row only) and a partial move (X keeps its row). Neither covers a renamed row with a cutoff. Nothing sets `delisted_at_eodhd`, `delisted_date`, `acquisition_state`, `canonical_id` or `first_data_date` for T, and step 2 inserts no row for T. Name the write set and add a Test Cases line.

### [CONCERN] A partial move leaves gap rows that cover sessions before X's new start

The architecture computes gap rows clamped to `COALESCE(first_listing_date, first_data_date)` and never stores `PRE_LISTING` ranges (140-arch lines 55-57, 843-852). Line 224 moves X's `first_data_date` forward, so a gap row that spans the cutoff and stays under X covers sessions now before X's start. Test line 463 asserts that behaviour. Nothing reconciles it at runtime: `reconcile_daily_gaps` is called only by a one-time cutover script (`scripts/cutover_083_daily_gaps.py:69`). Fix: clip spanning rows for X to the first session after the cutoff, or recompute X with `update_data_gaps`, and change test 463.

### [CONCERN] The run lock may share a connection with the moves, which the ruling forbids

D1 takes `SYMBOL_LIST_UPDATE_LOCK_KEY` as a session lock with `pg_try_advisory_lock`. The ruling, restated in step 1 (line 215), requires the move to run "on a connection that holds no other advisory lock." The design never says which connection holds the run lock. The daemon's `_conn_factory` returns one `psycopg.connect(...)` per call (`src/manta_trading/cli/commands/data.py:1604-1605`), so a run that does its moves on the connection that took the run lock would break step 1. Fix: state that the run lock has its own connection, held for the whole run and released in `finally` (as `src/manta_trading/market/maintenance/coverage_jobs.py:99-102` does), and that the moves use another connection.

### [CONCERN] A twin's insert is outside the move's transaction, so a re-run reclassifies the twin

The move is one transaction per ticker (line 213), and the twin's row is inserted later by step 2 (line 193). If the process dies between them, the next run evaluates D2 again. X's bars on or before L have already moved, so step 2 finds no `p` and reports T as "not the holder" (line 181). The test at line 467 passes because a row is inserted, but the outcome depends on kill timing, and the report never records the move. The rule is not idempotent under its own move. Fix: insert T's row in the move's transaction, or persist the decision.

### [CONCERN] "Displaces nothing" is not backed by the quota design

`QuotaBucket` keeps its spend log in memory (`src/manta_trading/data/acquisition/quota.py:134`), and each process creates its own (`src/manta_trading/cli/commands/data.py:1638`). The daily and minute passes run as separate `--stop-when-done` processes (`deploy/systemd/mt-daily-pass.service:16`, `deploy/systemd/mt-minute-pass.service:16`). No bucket sees the other's spend, but EODHD's 100k/day allowance is one account allowance. `src/manta_trading/cli/commands/health.py:201-205` says normal operation "is DESIGNED to consume the whole daily allowance on backfill." D8's backfill of about 310,000 credits can therefore use the allowance the daily pass needs. The design gives no reservation, ordering or shared ledger. Fix: specify how daily work gets credits during a backfill (for example, the minute pass yields when the daily pass is due), and add a test.

### [CONCERN] D2 assumes `eodhd_get` raises on 4xx and 5xx; it returns them

`eodhd_get` retries 429s and network errors, then raises. Other 4xx and 5xx responses come back as ordinary responses (`eodhd_sync.py:107-109, 179`). The design's "a 404 is 'no bar'" (line 183) and "a 4xx other than the 404 … is pending" (line 188) are therefore status checks that must be stated. `populate_delisted_dates.py:86-93` shows the trap: its `except httpx.HTTPStatusError` after `eodhd_get` never fires. The `/eod` URLs also need `eodhd_ticker` (`src/manta_trading/data/eodhd_ticker.py:24-29`, which adds `.US` to bare symbols), which line 183 does not mention. Fix: state the status classification and the URL construction.

### [CONCERN] The daily final-fetch change misses both call sites and the ordering

Line 276 changes `_update_delisted_date_if_needed` to set `delisted_date` from the stored last bar on an empty response. Both callers invoke it only inside `if sym_bars:` (line 698) and `if bars:` (line 859), and the function returns early on an empty list (`daily.py:1046-1047`). Both call sites and the function must change. The order also matters: `update_data_gaps` runs next in the same transaction (lines 702, 864), and the clamp at `src/manta_trading/data/gaps/compute_missing_ranges.py:148-150` applies only if `delisted_date` is already set. Otherwise PROVIDER_HOLE rows after the last bar get stored, which the architecture forbids. Fix: name both call sites and require the date write before `update_data_gaps`.

### [CONCERN] The writer in `data/base` takes a type defined in `data/universe`

`apply_symbol_list_diff(diff)` would live in `src/manta_trading/data/base/instrument_registry.py`, whose imports are the logger, `psycopg_pool`, `dataclass` and `date` (lines 8-16). The diff type `SymbolListDiff` is defined in `data/universe/symbol_list_diff.py` (line 110). The storage writer would import from the orchestration layer, which is the reverse of the existing direction (universe imports base). Fix: move the diff type to base, or pass plain rows, and keep orchestration in universe.

### [CONCERN] A fresh database has no designed path to a populated `instruments`

D1 gates the whole update on a `COMPLETE` symbols run, which only the production cutover script produces. On a clean install the daily pass does nothing, and health reports `symbol list` FAIL with "none" (line 307). The walkthrough (lines 409-440) covers only the production cutover. The only path the design leaves is running `mt data instruments update` by hand, and it never says so. Fix: add a clean-start sequence (install, migrate, `instruments update`, then daily), and state what health shows before it.

### [CONCERN] Move transactions have no timeout and no overrun behaviour

The move runs in the daemon before every daily cycle (line 163). Its lock calls are non-blocking, but nothing bounds the transaction. Step 2 sets `max_tuples_decompressed_per_dml_transaction` to 0 (unlimited), so an `UPDATE` over a large symbol's compressed minute history can run for a long time while the daily cycle waits behind it. The design states no statement timeout, no overrun handling and no limit on how long the update may hold the daily cycle. Fix: a per-move statement timeout that makes the ticker pending, and a stated bound on how long the update may delay the daily cycle.

### [CONCERN] A deterministic failure leaves a ticker pending with no operator exit

A pending ticker is retried every run (line 188). A deterministic failure, such as the unique violation in test line 458, keeps the run `INCOMPLETE` and health at FAIL (line 308). D9 names the tickers but gives no action, and line 80 excludes any command to force a move. The only exit is editing rows by hand. Fix: after a stated number of runs, record the ticker as refused, and put the action in the health detail line.

### [CONCERN] Refused tickers are not stored and are never examined again

`pass_runs.detail` holds the counts line and the pending tickers (line 154; API Contracts, line 339). A refused ticker and its candidates are not stored. Its twins become plain rows and are never looked at again (line 156), and health does not check refusals. CTX stays wrong after the run's output is gone, and "counted, never dropped" (line 316) is not met in storage. Fix: store refused tickers with their candidates, and give the operator a way to see them.

### [CONCERN] The index-symbol precedent does not rename the same tables

Line 228 says the index-symbol migration "renames the same tables the same way." Its `_RENAMED_TABLES` is `acquisition_state`, `data_gaps`, `dividends`, `splits`, `universe_members`. Its comment says "Bar tables are not listed: bars are never moved (step 1 refuses instead)" (line 33). It touches no rollup view. D3 moves bars and D4 renames rollups, so the design departs from the precedent in exactly the parts it adds. Say why, and say whether index rollups from that migration are stale.

### [CONCERN] The relaxed measurement does not match the rule as written

Line 197 says the measurement "accepted list absence in step 4 for the 5 tickers EODHD lists nowhere." Line 183 forbids that. The table at lines 199-204 and the 138 in the report therefore do not come from the rule as written, though line 50 says every other figure comes from that table. The cutover's tolerance of 5 (line 418) is the only hedge. Re-measure under the rule as written, or label the difference.

### [CONCERN] Cutover verification omits `caggs verify`, which the architecture requires

The architecture's standing rule: "after any raw chunk restructuring, run `verify`; if parity fails, run `repair`" (140-arch lines 804-805, restated at 1880-1881). The move rewrites compressed raw chunks (D3 step 2 says they are compressed). Step 5 runs only `rebuild-coverage --verify` and `repair-coverage`. Add `caggs verify`, with `repair` on failure, or state why the move is not restructuring.

### [CONCERN] The architecture still names the rebuild as the instrument-list mechanism

The architecture says delisted rows keep gapping "until either the next universe rebuild marks them delisted_at_eodhd" (lines 1111-1115), and describes `instruments rebuild` as the operator's step (lines 1548-1574). The design removes the rebuild (line 49; D7) and makes the daily update the mechanism (D1). No amendment is included, although 140 records each such change in a dated amendment block (for example lines 100, 131, 787, 808, 1214, 1860). Add an amendment to 140 with this slice.

### [CONCERN] The slice plan requires the design to settle renamed companies; it does not

The plan entry for 176 says the design must settle "how a reused ticker is told apart from a renamed or relisted company" (`project-documents/user/architecture/140-slices.data-quality-operations.md:114`). D2 covers reuse (lines 178-186) and relisting (line 208). A renamed company, which gets a new EODHD code, is not discussed. Under the current rules it becomes a new insert, and its old row is marked delisted with its history under the old code. Say so, and add a test line.

### [CONCERN] Proportionality: sections restate the decisions, and one paragraph is arithmetic with no decision

- Data Flow (124-149) and State Management (151-156) restate D1 to D5. Keep the component table and one line of flow.
- The D8 credit paragraph (lines 299-300) is arithmetic for a decision that adds no code. Keep the claim and a pointer to the measurement.
- Risk's "wrong move" bullet (line 493) repeats D3's logging. Implementation Notes (lines 495-498) restate D3 and D4 and contain no implementation.

### [NOTE] Outcome counts mix tickers and twins

"Every ticker with a new twin ends in exactly one of moved, refused, not the holder, or pending." Moved and refused count tickers (lines 58-59, 350), but "not the holder" counts twins (lines 199-204, 352). NINE is both moved and not-holder. Give each category one unit.

### [NOTE] The "Added" figure does not reconcile

275 − 126 + 1 = 150, but the stated components give 149. The two CTX twins are already among the 275 (no row, delisted at EODHD) and are inserted as plain rows (line 448), so they add nothing extra. The "+1" has no source. The 1,079 at lines 299 and 353 depends on it. Correct the figure or state its source.

### [NOTE] "Coverage year" is stale

`COVERAGE_BUCKET_INTERVAL` is seven days (`src/manta_trading/constants.py:652`). Say "coverage week." The 365 days at line 255 is the policy start offset, which is correct.

### [NOTE] The provisioning artifact already grants DML on new tables by default

The design's `rollup_refresh_pending` grant (line 366) is a parallel mechanism. The artifact enumerates write tables (lines 239-249), and its test mirrors that list (`test/integration/data/test_role_privileges.py:40-52`). But `ALTER DEFAULT PRIVILEGES … GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES` already gives the application role DML on every future `public` table, which contradicts the artifact's own comment that SELECT is the default (lines 237-238). Add the table to the enumerated list and the test, or state which mechanism applies.

### [NOTE] "No code path issues DELETE on instruments" is a convention, not a grant

The application role keeps DELETE on `instruments`, because the enumerated list includes it (`scripts/provision_roles.sql:239-249`). The plan's "never deletes" could be enforced in the database with `REVOKE DELETE`, with a privilege test asserting it.

### [NOTE] The runner hook's signature differs from `run_ca_update`, and the quota variable's home is not named

The design gives `run_symbol_list_update: Callable[[], None]` "in the same way as run_ca_update." But `run_ca_update` is `Callable[[QuotaBucket], None]`, and the runner passes `self._bucket` (`src/manta_trading/data/acquisition/daemon/runner.py:385, 802`). State whether the update takes the bucket or reads `QUOTA_BUCKET_VAR`. That variable is imported from `daemon/runner.py` (`src/manta_trading/api/eodhd_sync.py:211`), which the interfaces list (line 95) does not name.

### [NOTE] Symbol-list calls bypass the quota bucket, and the quota error types are not named

`EodhdSymbolListClient` makes its own `httpx.AsyncClient` calls (`src/manta_trading/data/universe/eodhd_symbol_list_client.py:52, 92`), not `eodhd_get`. The three list calls are therefore not counted and cannot raise a quota error, yet line 169 lists "a quota error from `eodhd_get`" among list-fetch failures. Name the errors `eodhd_get` actually raises: `QuotaBucketMisconfiguredError` (`eodhd_sync.py:50`) and `QuotaWaitAborted` (`quota.py:54`). `QuotaBucketUnsetError` (`eodhd_sync.py:60`) is a configuration error.

### [NOTE] The comparison must use the raw close

Stored closes are raw: `prices["close"]` (`src/manta_trading/data/acquisition/daemon/daily.py:988`). Adjusted values change with later splits and dividends, so the match must use EODHD's raw `close`, not `adjusted_close`. Say so.

### [NOTE] Frontmatter dependencies and interfaces are incomplete

The body relies on 913 (line 99), 922 (line 377), 175 (line 258) and 169, but `dependencies` lists only 141, 145 and 159, and `interfaces` is empty although the slice provides `instruments` to #41 and #52 (line 372). The plan entry matches the frontmatter, so add these to the frontmatter or justify their absence.

### [NOTE] Delisted rows with no bars stay in the daily work list indefinitely

A row with `delisted_at_eodhd = true` and NULL `delisted_date` stays in the selector (`src/manta_trading/data/acquisition/symbols.py:75-76`), so it is fetched on every daily firing with no end state. That matches today's treatment of active rows with no bars, but the 1,540 figure at line 299 leaves these rows out. Count them, or state the expected number.

### [NOTE] Walkthrough step 7 expects every count to be zero

EODHD name, type and exchange changes can happen between runs, so "Name/type/exchange changed" may be nonzero. Say "no moves, no inserts, no marks" instead.

### [NOTE] `caggs refresh --pending` has no failure rule and no exclusivity rule

The command is new. The design does not say what happens when one bucket's refresh fails, whether the run continues, or whether `--pending` may combine with `--granularity`, `--start` or `--end` (`src/manta_trading/cli/commands/data.py:3158-3169`).

### [NOTE] A second persisted work table sits against the architecture's "one control table"

The architecture names `data_gaps` as "One control table" (140-arch line 40) and lists earlier per-purpose tables as designed out (lines 1652-1681). `rollup_refresh_pending` is a second persisted work queue. It is justified by the partial-move problem, but the design should say so and consider an amendment alongside the rebuild one.

### [NOTE] D3's whole-row `instruments` update does not say how the row is chosen

`instruments.symbol` has only a non-unique index (`src/manta_trading/market/schema/migrations/minute.py:1155-1156`). Uniqueness is on `canonical_id` (line 1140). D5 keys every update by `instrument_id`; D3 step 5 does not say how its row is found. Key it by `instrument_id`.

### Run Digest

- Response length: 35680 chars
- Response is newline-free: no
- Tool calls made: 77
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 78
- Tokens — prompt / cached / cache write / completion / reasoning: 8291589 / 7948481 / 343038 / 206928 / not computed
- Duration: 915.6 s
- Cost: $1.10 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 33
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 33
- Finding-shaped matches — surviving validation: 33

## Resolution

Findings in the order listed above. "D" numbers are the design's Technical Decisions.

1. **Whole-row move assumes no new-company bars under the old row** — Changed (D2). A row is renamed only when no bar under X is dated after the twin's last bar. A delisted row with later bars is refused. The saved measurement has three such tickers (CMM, DCM, EMIS), so the backlog is now 123 renames, 12 splits and 4 refused. Test line added; the dry-run report counts and names them.
2. **Renamed-row case has no defined write set** — Changed (D2, D3 step 5). There are now two cases, rename and split, each with its write set; an active row with no later bars is a rename and its `delisted_date` stays NULL for the final fetch. Test line added.
3. **Partial move leaves gap rows before X's new start** — Changed (D3 step 5). In a split, X's remaining gap rows are clamped to its new `first_data_date`: a row ending before it is deleted, a spanning row starts at it. Test line changed.
4. **Run lock may share a connection with the moves** — Changed (D1). The run lock has its own connection, held for the whole run and closed in `finally`; moves use a second connection. Test line added.
5. **Twin's insert is outside the move's transaction** — Changed (D3 step 5). A split inserts T's row in the move's transaction. Test line changed.
6. **"Displaces nothing" is not backed by the quota design** — Changed (D8). The claim is removed. D8 now states what orders the two passes: the allowance resets at 00:00 UTC, the daily pass fires at 00:35 and 12:35 and the minute pass at 13:05. No reservation or shared ledger is added; that is existing behaviour this slice does not change. Test line added on the firing order.
7. **`eodhd_get` returns 4xx and 5xx** — Changed (D2, Interfaces Required). `find_moves` classifies the status itself: 200 with rows, "no bar" for 200 with an empty list or 404, any other status a failed call. URLs are built with `eodhd_ticker`. Test lines added.
8. **Daily final-fetch change misses both call sites and the ordering** — Changed (D5). Both call sites and the function are named, and the date is written before `update_data_gaps`. Test line changed.
9. **Writer in `data/base` takes a type from `data/universe`** — Changed. The writer is `apply_symbol_list_changes(inserts, delisted, relisted, refreshed)` and takes plain row lists.
10. **Fresh database has no designed path** — Changed (D1, D7). The clean-start sequence and what health shows before it are stated.
11. **Move transactions have no timeout and no overrun behaviour** — Changed (D1, D3 step 2). A per-move `statement_timeout` of 10 minutes makes the ticker pending; the daily pass gives the update a 20-minute budget, after which the remaining tickers are pending. Two test lines added.
12. **Deterministic failure leaves a ticker pending with no operator exit** — Partly rejected. `detail` now names each pending ticker with its error type (D2). The automatic change to refused after N runs is rejected: giving up would mark the ticker active and write the new company's bars onto the old company's row, which is issue #87 again. A ticker that stays pending is a defect to fix, and health stays FAIL until it is.
13. **Refused tickers are not stored and never examined again** — Changed (D2). A refused ticker and its twins are left untouched and examined again by every run; each run's report and `pass_runs.detail` list them with their candidates. No new table.
14. **Index-symbol precedent does not rename the same tables** — Changed (D3). The sentence now names the five tables that migration renames and says it moved no bars and left no rollup to rename, so no index rollup is stale.
15. **Relaxed measurement does not match the rule as written** — Changed (D2). The step-4 call was made on 2026-12-15 for the 5 tickers EODHD lists nowhere; each returned 200 with an empty list, so the counts are the rule as written. The cutover's tolerance of 5 is removed.
16. **Cutover verification omits `caggs verify`** — Changed (walkthrough step 5). `caggs verify`, with `caggs repair` on failure, is added.
17. **Architecture still names the rebuild** — Changed (Technical Scope). A dated amendment block in 140-arch is part of this slice's work. The architecture file itself is not edited in this step.
18. **Design does not settle renamed companies** — Changed (D2). A renamed company gets a new code and no `_old` twin: the new code is inserted, the old row is marked delisted, and the two are not joined. Test line added.
19. **Proportionality** — Changed. Data Flow is one paragraph, State Management is removed (its one needed rule moved to D2), the D8 credit arithmetic is cut to the claim, and the "wrong move" risk bullet and Implementation Notes are removed.
20. **Outcome counts mix tickers and twins** (note) — Corrected the sentence in Patterns and Conventions.
21. **"Added" figure does not reconcile** (note) — Corrected. The "+1" was CMM, a renamed ticker in EODHD's delisted list; CMM is now refused. The backlog table gives each component: 927 active, 135 delisted.
22. **"Coverage year" is stale** (note) — Corrected to "coverage week".
23. **Provisioning artifact already grants DML by default** (note) — Corrected. The new table is added to the enumerated list in `scripts/provision_roles.sql` and its privilege test, replacing the separate grant.
24. **"No DELETE on instruments" is a convention, not a grant** (note) — No change. A `REVOKE` is new material the plan does not ask for.
25. **Runner hook signature differs from `run_ca_update`** (note) — Corrected. "In the same way as `run_ca_update`" is removed.
26. **Symbol-list calls bypass the quota bucket** (note) — Corrected. The quota error is removed from the list-fetch failures in D1, and D2 names `QuotaBucketMisconfiguredError` and `QuotaWaitAborted`.
27. **Comparison must use the raw close** (note) — No change to the design. True, and for the task breakdown to carry.
28. **Frontmatter dependencies and interfaces incomplete** (note) — No change. The frontmatter matches the plan entry.
29. **Delisted rows with no bars stay in the daily work list** (note) — No change. D5 already states it, and it matches how an active row with no bars is treated today.
30. **Walkthrough step 7 expects every count to be zero** (note) — Corrected to "no moves, no inserts and no marks".
31. **`caggs refresh --pending` has no failure or exclusivity rule** (note) — No change. Left to the task breakdown.
32. **Second persisted work table against "one control table"** (note) — No change. D4 gives the reason for the table.
33. **D3's `instruments` update does not say how the row is chosen** (note) — Corrected. Step 5 is keyed by `instrument_id`.
