---
docType: review
layer: project
reviewType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 8a6f7f6b4f33cff37ea0d6fa43caba0725e60aaa
reviewedBlob: 8e8d77971f4e484e56c223dc2b9b7f28f52524ec
reviewedBlobCurrent: true
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
    chars: 22953
    sha256: bcc20626cd855b0f042cdc0895902ae4453894dc218fcfb9335176f1775358c6
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 51685
    sha256: ae1410f0fbc6a944968c9dcf3e1320c025b9d57b83f7b018de730111bc23a387
    whole: true
filesRead:
  - "src/manta_trading/api/http_retry.py"
  - "src/manta_trading/providers/types.py"
  - "scripts/cutover_common.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/data/quality/polygon_daily.py"
  - "src/manta_trading/data/gaps/update_data_gaps.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/data/acquisition/symbols.py"
  - "test/unit/test_provider_types.py"
  - "src/manta_trading/data/gaps/calendar_reconcile.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/data/quality/accuracy.py"
  - "test/unit/data/acquisition/daemon/test_runner_histories.py"
searches:
  - "list_files project-documents/user/tasks/195-tasks*.md in ."
  - "grep polygon_daily in /home/manta/source/repos/manta/trading-data"
  - "grep class RetryPolicy|def request_with_retry|retry_on|RETRYABLE_STATUS|TransportError in /home/manta/source/repos/manta/trading-data/src"
  - "grep _run_steady_state_cycle|_bulk_eod_url|_bars_by_symbol|_fetch_trailing_sessions|_select_daily_mode|DailyMode|EODHD_BULK_EOD_BASE_COST in /home/manta/source/repos/manta/trading-data"
  - "grep INSERT INTO splits|DELETE FROM splits|UPDATE splits|INSERT INTO\\s+splits|UPDATE\\s+splits|DELETE\\s+FROM\\s+splits in /home/manta/source/repos/manta/trading-data"
  - "grep ^(HISTORY|class |def |from_polygon_symbol|read_market_day)|^\\s+(open|high|low|close|volume|vwap|session|symbol)\\b.*: in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality/polygon_daily.py"
  - "grep def update_data_gaps|provider:|counts_attempt|force_reset_terminal|RETRY_EXHAUSTED|MAX_ATTEMPTS|FAILED_RETRYABLE in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep update_data_gaps\\( in /home/manta/source/repos/manta/trading-data"
  - "grep ['\"]eodhd['\"]|ProviderType\\.EODHD\\b in /home/manta/source/repos/manta/trading-data/src"
  - "grep def pending_daily_symbols|def iter_active_instruments|class ProviderType|def read_history_weeks|def hold_timers|def release_timers|def env_remove_keys in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/market/schema/migrations/**/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep chain_ends|052|081|080 in /home/manta/source/repos/manta/trading-data/test"
  - "grep \\b0(79|80)_[a-z_]+|\\b(7[89]|8[01])_[a-z_]+ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep len\\(.*(MIGRATION|migration).*\\)\\s*==\\s*\\d+|== \\d{2,3}\\b.*migration|migration.*count|_EXPECTED_COUNT|EXPECTED_MIGRATIONS|applied\\)\\s*==\\s*\\d+ in /home/manta/source/repos/manta/trading-data/test"
  - "grep ['\"]eodhd['\"]|ProviderType\\.EODHD\\b|provider\\s*=|provider\\s*IN|AND provider|acquisition_state\\s+\\w+\\s+ON|JOIN acquisition_state in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep ['\"]eodhd['\"]|ProviderType\\.EODHD\\b|provider\\s*=|JOIN acquisition_state|acquisition_state in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/symbols.py"
  - "grep ['\"]eodhd['\"]|ProviderType\\.EODHD\\b|provider in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/calendar_reconcile.py"
  - "list_files **/{cutover_common.py,session_accuracy_sql.py,script_loader.py,provision_roles.sql,test_cold_start.py,test_role_privileges.py,minute_restore_gaps.py,health_daily_sources.py,polygon_session.py,split_store.py,market_days.py} in /home/manta/source/repos/manta/trading-data"
  - "grep DAILY_REFRESH_TRAILING_SESSIONS|DAILY_OWED_SESSIONS_PER_PASS|POLYGON_\\w+|ROUNDED_PRICE_OFF|PRICE_SOURCES_AGREE|STOCK_BARS_MIN_SHARE|ACCURACY_BUDGET|CORPORATE_ACTIONS_WINDOW|PRICE_CHECK_SYMBOLS_PER_DAY|HISTORY\\b|INDEX_CHECK_SESSIONS|SWITCH_EVIDENCE|SYMBOL_LIST_MAX_DELIST_FRACTION|LOCK_KEY\\w*\\s*[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep class LockNotAvailable|pg_try_advisory|pg_advisory|def .*symbol_lock|def .*lock_symbol|pg_stat_activity in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep nothing_actionable|def run_daily_cycle|def _validate_credentials|INCOMPLETE|stop_when_done|\"FAILED\"|FAILED\\b.*pass|\\bdaily\\b.*group|@daily\\.command|daily_group|@data\\.group|add_typer|name=\"daily\" in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^\\s*(async )?def |PassRunOutcome\\.|_validate_credentials|run_ca_update|QuotaBucket|max_credits|except |polygon|POLYGON|MT_POLYGON in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep 403|404|HTTPStatusError|def |polygon_daily|HISTORY|MarketDays|PolygonDays|since|budget in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality/accuracy.py"
  - "grep def _validate_credentials|EODHD|eodhd|MT_POLYGON|api_key|required in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep 403|FORBIDDEN|DailyBar\\(|PolygonDays\\(|policy=|transport=|class \\w*Days|def read\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep def daemon_run|daemon_app\\.command|_validate_credentials\\(|MT_POLYGON_API_KEY|polygon_api_key in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files * in /data"
  - "grep 403|FORBIDDEN|DailyBar\\(|PolygonDays\\(|policy=|transport=|def read\\(|class \\w+ in /home/manta/source/repos/manta/trading-data/test/unit/data/quality/test_polygon_daily.py"
  - "grep 403|FORBIDDEN|DailyBar\\(|PolygonDays|policy=|transport=|def read\\(|class \\w+|MarketDays in /home/manta/source/repos/manta/trading-data/test/integration/test_accuracy_check.py"
  - "grep eodhd_api_key|polygon_api_key|_validate_credentials|ctx\\.|settings\\. in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep max_tuples|decompress|fetched_at|set_config|timescaledb\\.|def \\w+ in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/price_check.py"
  - "grep def |fetched_at|ex_date|INSERT INTO splits|DELETE FROM splits|lock|advisory|ratio_from|ratio_to in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/ingest.py"
  - "grep def |fetched_at|INSERT INTO splits|DELETE FROM splits|advisory|lock|ratio_from|ex_date\\b.*(<|>|today|date\\.)|refus|ended|source in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/split_refresh.py"
  - "grep MAX_RETRY_COUNT\\s*[:=]|PROVIDER_HOLE\\s*=|RETRY_EXHAUSTED\\s*=|FAILED_RETRYABLE\\s*=|def _delete_intersecting in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep rebuild-coverage|repair-coverage|\"--verify\"|def rebuild_coverage|def repair_coverage in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep 076_|\"076 in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "list_files {test/load/test_167*.py,project-documents/user/reference/daily-price-quality.md,project-documents/user/runbooks/100-production-operations.md,.env_sample,deploy/manta-trading.env.example,CHANGELOG.md,test/fixtures/polygon,test/integration/test_cli_lists.py,test/unit/data/quality/test_polygon_daily.py\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep MT_POLYGON_API_KEY|MT_EODHD_API_KEY in /home/manta/source/repos/manta/trading-data"
  - "grep MT_POLYGON_API_KEY|MT_EODHD_API_KEY in /home/manta/source/repos/manta/trading-data"
  - "grep alpaca|Alpaca|AlpacaClient|def _read_bars|def _read_splits in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/price_check.py"
  - "grep daily_app|add_typer\\(\\s*daily|name=\"daily\"|@daily_app|\"daily\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep mt-daily|daily.*\\.timer|\\.timer.*daily|DAILY_TIMER|mt-daemon|mt-run data daemon in /home/manta/source/repos/manta/trading-data/deploy"
  - "grep iter_active_instruments\\( in /home/manta/source/repos/manta/trading-data"
  - "grep _check_prices|_run_price_check|price check|FAILED|run_daily_cycle raised|raises in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon"
  - "grep upsert_splits|ingest_corporate_actions|store_split_history|split_refresh\\.|_upsert\\(|_delete\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep MT_EODHD_API_KEY|eodhd_api_key|run_daily_cycle|daemon_run|polygon in /home/manta/source/repos/manta/trading-data/test/integration/test_daemon_run.py"
  - "grep upsert_splits|ingest_corporate_actions|store_split_history|PolygonDays|polygon|make_price_check|price_check|_refresh_histories|detail in /home/manta/source/repos/manta/trading-data/test"
  - "grep in ProviderType\\b|list\\(ProviderType\\)|ProviderType\\]|len\\(ProviderType|ProviderType\\)\\s*==|for p in ProviderType|ProviderType\\.__members__|\\{p\\.value|RATE_LIMITS\\[ in /home/manta/source/repos/manta/trading-data"
  - "grep _trailing_session_dates|_last_completed_session|DAILY_REFRESH_TRAILING_SESSIONS|_insert_daily_bars|_update_first_data_date|_update_delisted_date_if_needed|eodhd_get\\(|CallType\\.BULK_EOD|DailyMode in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep FetchStatus\\.UNKNOWN|\"UNKNOWN\"|UNKNOWN\\b.*daily|daily.*UNKNOWN in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep polygon_daily in /home/manta/source/repos/manta/trading-data"
  - "grep class RetryPolicy|def request_with_retry|retry_on|RETRY_STATUS|attempts|delays in /home/manta/source/repos/manta/trading-data/src/manta_trading/api/http_retry.py"
  - "grep INSERT INTO splits|DELETE FROM splits|UPDATE splits|INSERT INTO\\s+splits|UPDATE\\s+splits|DELETE\\s+FROM\\s+splits in /home/manta/source/repos/manta/trading-data/src"
  - "grep pg_advisory|advisory_lock|LOCK_KEY\\s*= in /home/manta/source/repos/manta/trading-data/src"
  - "grep def run_daily_cycle|def _run_steady_state_cycle|def _bulk_eod_url|def _bars_by_symbol|def _fetch_trailing_sessions|def _select_daily_mode|class DailyMode|nothing_actionable|EODHD_BULK_EOD_BASE_COST|walk_anchor|anchor in /home/manta/source/repos/manta/trading-data/src"
  - "grep \"(0[6-9][0-9]|08[0-9])_[a-z_0-9]+\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep def update_data_gaps|counts_attempt|RETRY_EXHAUSTED|FAILED_RETRYABLE|PROVIDER_HOLE|MAX_ATTEMPTS|attempt_count|attempts\\s*[>=]+\\s* in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep class ProviderType|def pending_daily_symbols|def iter_active_instruments|POLYGON_LOCK|POLYGON_|ROUNDED_PRICE|PRICE_SOURCES_AGREE|STOCK_BARS_MIN|DAILY_REFRESH_TRAILING|DAILY_OWED|POLYGON_PUBLISH_DELAY in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep MAX_RETRY_COUNT\\s*[:=]|def reconcile|sub-range|def _split|fetch_status\\s*=\\s*row|def _rewrite|def _reconcile in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep update_data_gaps\\( in /home/manta/source/repos/manta/trading-data"
  - "grep def _loop|def _validate_credentials|stop_when_done|run_ca_update|max_credits|QuotaBucket in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep max_tuples_decompressed|decompress|fetched_at|def store_split_history|def upsert_splits|hold_timers|release_timers|def read_history_weeks|rebuild-coverage|repair-coverage|def env_remove_keys in /home/manta/source/repos/manta/trading-data"
  - "grep max_tuples|max_tuples_decompressed|def hold_timers|def release_timers|def read_history_weeks|def env_remove_keys|price_check in /home/manta/source/repos/manta/trading-data"
  - "list_files **/{price_check,cutover_common,script_loader,env_add_keys,calendar_reconcile,daily_session_reads,session_accuracy_sql,provision_roles}* in /home/manta/source/repos/manta/trading-data"
  - "grep MarketDayError|DailyBar\\(|from_polygon_symbol|read_market_day|PolygonDays\\(|HISTORY\\b in /home/manta/source/repos/manta/trading-data"
  - "list_files {test/load/test_167*,test/fixtures/polygon/**,test/unit/data/quality/test_polygon_daily.py,test/integration/test_accuracy_check.py,test/unit/data/quality/test_accuracy*.py,test/unit/api/test_*.py,test/integration/test_migration_051_052.py,test/**/test_migration_051_052.py,test/**/test_cold_start.py,\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep POLYGON|polygon in /home/manta/source/repos/manta/trading-data/.env_sample"
  - "grep ^def |^class |^[A-Z_]+ *[:=] in /home/manta/source/repos/manta/trading-data/scripts/cutover_common.py"
  - "grep DailyMode|_select_daily_mode|_run_steady_state_cycle|_bulk_eod_url|_bars_by_symbol|_fetch_trailing_sessions in /home/manta/source/repos/manta/trading-data"
  - "grep accuracy|_check_prices|def _run_daily_cycle|run_daily_cycle|make_accuracy|check_accuracy in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep eodhd|EODHD|'daily'|provider|def reconcile_calendar_gaps|update_data_gaps\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/calendar_reconcile.py"
  - "grep fetched_at|^def |max_tuples|splits in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/price_check.py"
  - "grep ^def |^async def |^class  in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/ingest.py"
  - "grep ^def |^async def |^class |store_split_history|upsert_splits in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/split_refresh.py"
  - "grep run_accuracy|accuracy_fn|_accuracy|check_accuracy in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep 'eodhd'|ProviderType\\.EODHD|str\\(ProviderType\\.EODHD\\) in /home/manta/source/repos/manta/trading-data/src"
  - "grep \\.read\\(|403|FORBIDDEN|empty|MarketDays|since|def _|session_close|close in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality/accuracy.py"
  - "grep 403|FORBIDDEN|forbid|polygon|Polygon|\\.read\\( in /home/manta/source/repos/manta/trading-data/test/unit/data/quality/test_accuracy.py"
  - "grep def test_chain_ends_at_052|priority1|def test_.*cold_start|provision in /home/manta/source/repos/manta/trading-data/test"
  - "grep 195_000|pg_stat_activity|name=\"daily\"|add_typer\\(.*daily|daily_app|test_chain_ends_at_052|priority1 in /home/manta/source/repos/manta/trading-data"
  - "list_files /data/polygon-daily-snapshot* in ."
  - "grep load|test/load|pytest in /home/manta/source/repos/manta/trading-data/.github"
  - "grep update_data_gaps\\(|minute_restore_gaps in /home/manta/source/repos/manta/trading-data/scripts/minute_restore_gaps.py"
  - "grep \"daily\"|'daily'|daily_typer|DailyCli|daily_cmd in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep pass_run|PassRunOutcome|FAILED|INCOMPLETE in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/pass_runs.py"
  - "list_files {test/unit/test_provider_types.py,test/integration/test_calendar_gap_reconcile.py,test/unit/data/gaps/test_update_data_gaps.py,project-documents/user/runbooks/100-production-operations.md,project-documents/user/reference/daily-price-quality.md,deploy/manta-trading.env.example,test/unit/test_settings\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep CREATE TABLE[^\\n]*(nyse|session|calendar)|nyse_sessions|trading_sessions|session_calendar|CREATE TABLE IF NOT EXISTS (nyse|trading|session|calendar) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep POLYGON|polygon in /home/manta/source/repos/manta/trading-data/deploy"
  - "grep make_price_check_fn|_run_price_check|check_accuracy|PolygonDays|polygon_daily|accuracy\\.check|_check_prices|run_price_check in /home/manta/source/repos/manta/trading-data/test"
  - "grep 403|FORBIDDEN|forbidden|def test_|status_code in /home/manta/source/repos/manta/trading-data/test/unit/data/quality/test_polygon_daily.py"
  - "grep 403|FORBIDDEN|def test_.*403|Days\\(|def read|class Days in /home/manta/source/repos/manta/trading-data/test/integration/test_accuracy_check.py"
  - "grep add_compression_policy|timescaledb\\.compress|compress_segmentby|compress_orderby|CREATE TABLE IF NOT EXISTS daily\\b|CREATE TABLE daily\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/daily.py"
  - "grep CREATE TABLE[^\\n]*\\bdaily\\b|create_hypertable\\(\\s*'daily'|timescaledb\\.compress_segmentby|add_compression_policy\\(\\s*'daily|daily_ohlcv in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep iter_active_instruments\\(|granularity=|CycleGranularity\\.MINUTE|granularity=_MINUTE|granularity=\"minute\" in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep gather_accuracy|\"accuracy check\"|len\\(checks\\)|check_names|== \\d+ rows|expected_rows|HEALTH_ROWS|\\[\"accuracy|\"daily prices\" in /home/manta/source/repos/manta/trading-data/test"
turns: 128
promptTokens: 7693477
cachedTokens: 7212299
cacheWriteTokens: 481082
completionTokens: 339075
durationSeconds: 1356.3
costUsd: 1.375901
runId: run-20261231-p5-1518ed2a
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: test-coverage
    summary: "Unnamed daemon test pins the price-check path that Tasks 3 and 9 change"
    location: "test/unit/data/acquisition/daemon/test_runner_histories.py:37-56"
  - id: F002
    severity: concern
    category: existing-code
    summary: "Task 3 puts the 403 rule and its test in the wrong files"
    location: "test/unit/data/quality/test_polygon_daily.py:63"
  - id: F003
    severity: concern
    category: test-coverage
    summary: "No task runs the load NFR that the design restates"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:260"
  - id: F004
    severity: concern
    category: commits
    summary: "Commit markers sit after almost every task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:80"
  - id: F005
    severity: concern
    category: size
    summary: "Task 8 is too large for one pass"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:168"
  - id: F006
    severity: concern
    category: existing-code
    summary: "Task 12's timer helper holds the Kalshi timer and loses its state on a kill"
    location: "scripts/cutover_common.py:150-167"
  - id: F007
    severity: concern
    category: existing-code
    summary: "`_validate_credentials` is not on the `daemon run` path"
    location: "src/manta_trading/cli/commands/data.py:370"
  - id: F008
    severity: concern
    category: sequencing
    summary: "The `_loop` change cannot give the holder's name or run the price check after a failure, as written"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:735-747"
  - id: F009
    severity: concern
    category: sequencing
    summary: "Task 8's walk over \"all active stocks\" would take in new stocks"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:172"
  - id: F010
    severity: concern
    category: data-integrity
    summary: "Task 9 removes the only reader of UNKNOWN daily gap rows"
    location: "src/manta_trading/data/acquisition/daemon/daily.py:522-531"
  - id: F011
    severity: concern
    category: scope
    summary: "Task 9's deletion list leaves dead code and an unused import, and it says to \"update\" a test of a deleted function"
    location: "src/manta_trading/data/acquisition/daemon/daily.py:728"
  - id: F012
    severity: concern
    category: completeness
    summary: "Task 12 Step 3 needs Alpaca's prices and names no source"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:241"
  - id: F013
    severity: concern
    category: completeness
    summary: "Task 12 Step 6 says \"run the jobs of migration 076\" and gives no command"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:244"
  - id: F014
    severity: concern
    category: completeness
    summary: "Phase 7's \"every active stock has its bar\" has no check that can fail"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:270"
  - id: F015
    severity: concern
    category: size
    summary: "Task 9 bundles four separable changes"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:190"
  - id: F016
    severity: concern
    category: correctness
    summary: "Widened-window reset drops the other days' PROVIDER_HOLE rows"
    location: "src/manta_trading/data/gaps/update_data_gaps.py:146"
  - id: F017
    severity: concern
    category: correctness
    summary: "A new stock's state row written \"at once\" defeats the killed-read test"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:194"
  - id: F018
    severity: concern
    category: error-handling
    summary: "The price check swallows errors, so the pass is never FAILED for them"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:522"
  - id: F019
    severity: concern
    category: correctness
    summary: "The one Polygon client is not plumbed through the daily pass"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:946"
  - id: F020
    severity: concern
    category: correctness
    summary: "The move list omits `MarketDayError`"
    location: "src/manta_trading/data/quality/polygon_daily.py:33"
  - id: F021
    severity: concern
    category: correctness
    summary: "Price repair writes compressed chunks without the decompression lift"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:243"
  - id: F022
    severity: concern
    category: wrong-claim
    summary: "Task 12 names helpers that are not where it says"
    location: "scripts/cutover_common.py:150"
  - id: F023
    severity: concern
    category: scope
    summary: "Task 12 leaves out the window, the jobs and the undo mechanism"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:241"
  - id: F024
    severity: concern
    category: performance
    summary: "The migration counts bars over all history on a compressed table"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:120"
  - id: F025
    severity: concern
    category: correctness
    summary: "`bars` has no definition, so the health ratio can compare different measures"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:176"
  - id: F026
    severity: concern
    category: design-consistency
    summary: "`market_days.py` and the command module are not in the design"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:170"
  - id: F027
    severity: concern
    category: success-criteria
    summary: "The stage's \"no EODHD read\" criterion has no check"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:264"
  - id: F028
    severity: note
    category: completeness
    summary: "`mt data daily` does not exist yet"
    location: "src/manta_trading/cli/commands/data.py:117-156"
  - id: F029
    severity: note
    category: completeness
    summary: "Migration 081's track and list are not named"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:118"
  - id: F030
    severity: note
    category: test-coverage
    summary: "The 429 wait cannot be checked without patching"
    location: "src/manta_trading/api/http_retry.py:88"
  - id: F031
    severity: note
    category: existing-code
    summary: "Line 133 gives the wrong reason for `test_provider_types.py`"
    location: "test/unit/test_provider_types.py:21"
  - id: F032
    severity: note
    category: data-integrity
    summary: "`iter_active_instruments` loses its provider join for every granularity"
    location: "src/manta_trading/data/acquisition/symbols.py:71-74"
  - id: F033
    severity: note
    category: existing-code
    summary: "`polygon_session` signature conflicts with \"a connection of its own\""
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:106"
  - id: F034
    severity: note
    category: unverified
    summary: "Some paths could not be checked here"
    location: "unverified"
  - id: F035
    severity: pass
    category: test-coverage
    summary: "Every stage-1 test case is covered by a test bullet"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:177-186"
  - id: F036
    severity: pass
    category: existing-code
    summary: "Retry policy and moved helpers match the code"
    location: "src/manta_trading/data/quality/polygon_daily.py:67-69"
  - id: F037
    severity: note
    category: design-consistency
    summary: "Task 4's lock signature is ambiguous"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:106"
  - id: F038
    severity: note
    category: scope
    summary: "Task 10 registers under a group that does not exist"
    location: "src/manta_trading/cli/commands/data.py"
  - id: F039
    severity: note
    category: process
    summary: "Task 13's dry run conflicts with the convention and may be refused"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:262"
  - id: F040
    severity: note
    category: docs
    summary: "The deploy env template is not updated for the now-required key"
    location: "deploy/manta-trading.env.example:27"
  - id: F041
    severity: note
    category: verification
    summary: "The snapshot path could not be verified"
    location: "unverified"
  - id: F042
    severity: note
    category: performance
    summary: "One update call per session per stock is an unestimated cost"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:174"
  - id: F043
    severity: note
    category: docs
    summary: "`_validate_credentials` is filed under the wrong bullet"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:202"
---

# Review: tasks — slice 195

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $0.7092 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $0.6630 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 32 → 27 findings | $0.0037 |

## Findings

### [CONCERN] Unnamed daemon test pins the price-check path that Tasks 3 and 9 change

Line 210 names only the bulk-mode daemon tests. `test_runner_histories.py` asserts that `make_price_check_fn(settings)` still runs the price check when the Polygon key is absent (lines 47-56). Task 3 moves the `PolygonDays`/`HISTORY` import used there (`runner.py:919`), and Task 9 takes the client from `polygon_session`, which changes the function. No rule covers this file, and the design's requirement that the daily cycle needs the key reverses the assertion. Name the file and the changed assertion.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "An existing test pins the code Task 9 rewrites, and the task does not name it" (test/unit/data/acquisition/daemon/test_runner_histories.py:47)

`test_without_a_polygon_key_only_the_accuracy_check_is_left_out` (lines 47-59) pins the no-key branch of `make_price_check_fn`. The accuracy check is not called, and `MT_POLYGON_API_KEY` is logged. Task 9 puts the accuracy check inside `polygon_session`, which needs the key, and `_validate_credentials` now requires it. No task names this test or says whether the branch stays. Say which, and add the test to Task 9's test updates (line 210).

### [CONCERN] Task 3 puts the 403 rule and its test in the wrong files

The "every 403 is an empty day" rule is in `PolygonDays.read` (`src/manta_trading/data/quality/polygon_daily.py:83-89`), not in `accuracy.py`, which only imports `DailyBar` and `MarketDays` (`accuracy.py:45`). The 403 case is `test_polygon_daily.py:63`. `test/integration/test_accuracy_check.py` has no 403 case; its fake `Days` is at lines 60-71. Lines 91 and 98 send the reader to the accuracy check and its test. Point the 403 change at the moved client and its test, and keep the accuracy check's change to the new answer type.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 3 names the wrong 403 test, and the real assertion is not noted" (test/unit/data/quality/test_polygon_daily.py:59)

Task 3 line 98 says `test_accuracy_check.py` changes its 403 case. That file has no 403 case: its `Days` fake returns bars (`test_accuracy_check.py:60-67`). The 403-to-empty assertion is in `test_polygon_daily.py:59-63`, in `test_a_day_without_bars_or_outside_the_plan_is_empty`. D1 reverses it (design lines 235-236), and the design's test table lists this file for the 403 rule (design line 605). The file's rule requires each changed assertion to be noted under its task. Line 98 must name this test, and say that an old session now raises rather than returning `{}`.

### [CONCERN] No task runs the load NFR that the design restates

The design's Technical Requirements (lines 596-597) restate `test/load/test_167_data_status_nfr.py`: the status read stays under 3.9 s. That file exists. Line 260 lists unit, integration, format, lint and types only, and no task runs the load tier. Add the load test to the checks at line 260.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The NFR load test is not scheduled, and CI does not run it" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:259)

The design restates an NFR: `test/load/test_167_data_status_nfr.py` must still pass, with the status read under 3.9 s (design lines 596-597). No task runs it. Task 13's checks (lines 259-262) list the unit and integration tiers, format, lint and types. CI runs only `pytest test/unit -m "not database"` (`.github/workflows/ci.yml:21`), so nothing gates it. Add the load test to Task 13's checks, and say whether it runs in Phase 7 or in CI.

### [CONCERN] Commit markers sit after almost every task

Tasks 2 to 13 each end with a `**Commit**` marker (lines 80, 102, 111, 135, 143, 166, 188, 212, 222, 234, 254, 266). The standard is working, tested points. Task 5's commit (line 135) leaves EODHD bars stamped as `polygon` (line 115), which is not a working state. Suggest markers after Task 7 (the split store changes existing writes and is tested alone), Task 9 (the pass reads Polygon) and Task 13 (stage end).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Commit markers after every task" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:80)

There are 12 `**Commit**:` markers, after Tasks 2 to 13 (lines 80, 102, 111, 135, 143, 166, 188, 212, 222, 234, 254, 266). That is one commit per task, which the marker rule rejects. Several of those points are not working states. Task 2 adds fixtures that nothing reads until Task 8. Task 6 adds a flag that nothing calls until Task 8. Task 8's `market_days.py` is not called by the daemon until Task 9. Keep markers after Task 3 (client and tests, daily pass still on EODHD), Task 9 (Polygon reads wired), Task 12 (cutover) and Task 13 (stage end). Remove the others.

### [CONCERN] Task 8 is too large for one pass

Task 8 (effort 4) covers session selection, the stock selection rule, the per-stock transaction, the widening of terminal rows, the walk-then-write ordering and nine test bullets (lines 178-186). Split it into (a) session selection, the publish and failed rules and the `daily_session_reads` writes (lines 171, 173, 176, 178-180, 185), and (b) the per-stock write and gap rules (lines 172, 174-175, 181-184, 186).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 8 is too large for one task" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:168)

Task 8 is effort 4, with six bullets, nine integration cases and a new module. It covers session choice, stock choice, the gap rules, the per-stock transaction, window widening, and the `daily_session_reads` write. Split it into (a) session selection, read-before-write, INCOMPLETE and the raise, with `daily_session_reads`, and (b) the per-stock write and its gap rules. Each part can then be tested alone.

### [CONCERN] Task 12's timer helper holds the Kalshi timer and loses its state on a kill

Task 12 (line 238) says to write the cutover "with the helpers of `cutover_common.py` and `hold_timers`/`release_timers`". Neither plural function exists in `cutover_common.py`. The singular `hold_timer()` and `release_timer(was_active)` use `PASS_TIMER = "mt-kalshi-pass.timer"` (line 33). The daily timer is `mt-daily-pass.timer` (`deploy/install-production.sh:36`), so using the helper unchanged holds the Kalshi pass. `was_active` is held only in process memory. A run killed after Step 2 leaves the daily timer stopped; the rerun reads `was_active=False` and never starts it. That contradicts line 250 ("killed after every step and run again: the end state is that of an undisturbed run"). Name the unit as a parameter and record the held state durably, or always start the daily timer at Step 7.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `_validate_credentials` is not on the `daemon run` path

Line 202 says `_validate_credentials` "asks `mt data daemon run` for Polygon's key". The function (`data.py:370-379`) checks only `eodhd_api_key`. Its callers are at lines 604, 804, 1793 and 1917. `daemon_run` (`data.py:1462-1463`) does not call it. The only daemon key gate today is `run_daily_cycle` raising on the EODHD key (`daily.py:327-328`). Name the gate to add (in `daemon_run`, or beside `daily.py:327`) and drop the claim.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The `_loop` change cannot give the holder's name or run the price check after a failure, as written

`_check_prices()` runs at line 736, inside the `try` and after `_close_daily_run`. When `run_daily_cycle` raises, the `except` at 737-747 records FAILED and the price check never runs. Line 200 requires the later steps to run, but the task does not say to move `_check_prices` out of the `try`. The `except` records `detail=type(exc).__name__` (line 746), so the row cannot carry "the holder's name" (line 199) unless the detail changes to the message. `test/unit/data/acquisition/daemon/test_runner_pass_runs.py:148` asserts `detail == "RuntimeError"`, and no rule covers that changed assertion. `_check_prices` also swallows its own errors (`runner.py:522-527`), so line 208's "pass row says FAILED" needs an explicit path. Spell out the restructure and the changed assertion.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 8's walk over "all active stocks" would take in new stocks

Line 172 selects stocks "by the rule in the Context Summary", and line 176 walks "all active stocks". Neither excludes new stocks. Line 45 defines a new stock as one whose history was never answered, and the design (lines 276-283) says those must come from EODHD's per-symbol read. If the Polygon walk runs first, it writes a `polygon` row and recent bars for the new stock. That stock is then no longer new, so its history is never read. Line 193 implies the exclusion, but Task 8 must state it, and the task must state the order of the two readers inside `run_daily_cycle`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 9 removes the only reader of UNKNOWN daily gap rows

`_select_daily_mode` sends any stock with a daily `UNKNOWN` gap row to the per-symbol EODHD read. Task 9 deletes that function (line 197). The new-stock rule (line 45) does not mention UNKNOWN rows. UNKNOWN daily rows are still written: `calendar_reconcile.py:167` passes `FetchStatus.UNKNOWN` when `seed` is set, and `outcomes.py:48` maps PARTIAL to UNKNOWN. After Task 8, a stock with a daily row and bars counts as answered. Task 8 rewrites only the sessions it reads (line 171), so older UNKNOWN rows would have no reader. Say where they go: keep such stocks on the per-symbol read, or have Task 8 read the sessions they cover.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 9's deletion list leaves dead code and an unused import, and it says to "update" a test of a deleted function

`_trailing_session_dates` (`daily.py:728`) is called only by `_fetch_trailing_sessions` (line 767), which Task 9 deletes (line 197). The line says "and what only it used" but omits it. `DAILY_REFRESH_TRAILING_SESSIONS` (`daily.py:20`) has one use, at line 768, so it becomes an unused import, and the lint check at line 260 fails. Line 210 says to update `test_daily_mode_selection_sql.py`, which tests `_select_daily_mode`, a function Task 9 deletes. That file should be deleted, not updated.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 12 Step 3 needs Alpaca's prices and names no source

Step 3 selects bars where "Alpaca agrees with Polygon within `PRICE_SOURCES_AGREE`" (design D4, lines 311-312). The step names only Polygon's sources, the snapshot and the API. `price_check.py` has no Alpaca code, and its `_read_bars` (line 162) reads stored bars. Name the Alpaca client (slice 180, design line 58) and the endpoint, and whether it is read per symbol, or the step cannot be written.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 12 Step 6 says "run the jobs of migration 076" and gives no command

Migration 076 (`src/manta_trading/market/schema/migrations/minute.py:3066-3101`) adds continuous-aggregate refresh policies for the weekly, monthly and quarterly rollups, on a schedule. The design (lines 320-321) says these bars "follow by the nightly jobs". Step 6 names no command, and it then runs `rebuild-coverage --verify` straight away, which can report gaps that only the scheduled jobs would fill. Name the refresh call and its range, or drop the step and let the verify report.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Phase 7's "every active stock has its bar" has no check that can fail

The design's success criterion (line 580) says every active stock that traded has its bar. Line 270 restates it as an expectation with no command. The `stock bars` row (line 227) fails only below 90% of the previous session's symbols, and the walkthrough (line 261) prints counts. Name a check that fails when a traded stock lacks its bar, for example comparing the stored count with the `market-day` dry run's bars matching active symbols (line 217).

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 9 bundles four separable changes

Task 9 (effort 4) rewrites `run_daily_cycle`, deletes six functions, changes the runner's pass handling and credential check, and updates about a dozen test files (lines 192-210). Split it into (a) per-symbol selection and the new-stock path (lines 192-196), (b) the bulk deletion (line 197, after (a) passes), and (c) runner pass handling and credentials (lines 198-202).

Reviewer: haiku-xhigh, run 1

### [CONCERN] Widened-window reset drops the other days' PROVIDER_HOLE rows

Task 8 line 175 says a bar clears an old `PROVIDER_HOLE` or `RETRY_EXHAUSTED` row, and that when the row spans more days, the window is widened and the other days keep their status. Test line 182 pins that. `update_data_gaps` cannot do both. With `force_reset_terminal`, every terminal row contained in the window is deleted (`_reset_terminal_rows`, lines 146-152). A row is re-inserted only when `fetch_status_for_unfilled` is not None (line 207). A bar-arrival call passes None, so widening to a two-day absence row removes both days. Line 175 also needs `force_reset_terminal=True`, which the task never names. `daily_gap_reconcile.py:139-141` already rebuilds a row's sub-ranges with the row's own status. The task should use that approach and say so.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A new stock's state row written "at once" defeats the killed-read test

Line 194 says the state row is `polygon` "at once". Line 206 requires that a killed history read is read again as new. The Context Summary rule (line 45) calls a stock new only when it has no daily state row, or no bar and a failed last attempt. A row written before the bars makes a killed read look answered, and no failed attempt is recorded. The row must be written in the same transaction as the stock's bars. `update_data_gaps` does this through its `acquisition_state` upsert (`update_data_gaps.py:244`). Line 194 should say so.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The price check swallows errors, so the pass is never FAILED for them

Task 9 line 200 says a raising step is logged and the pass is recorded FAILED. Line 208 tests only the bars. The price check and the accuracy check run inside `_check_prices`, which catches every `Exception` and logs it (lines 522-527). `_loop` calls it at line 736. So an accuracy-check error, which D1 makes a failed step (design line 236), never marks the pass FAILED. Change `_check_prices` so the failure reaches the pass row, and add a test for it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The one Polygon client is not plumbed through the daily pass

D1 (design lines 221-225) and Task 9 line 199 have the daily pass hold one lock, with one client yielded to its steps and to the accuracy check. The code creates clients in two places. `make_price_check_fn` builds its own `PolygonDays(settings.polygon_api_key)` at line 946. `run_daily_cycle` takes no client (`daily.py:291-297`). Spacing is per client (Task 3 line 87), so two clients can together exceed five calls a minute. Task 9 should say how the yielded client reaches `run_daily_cycle` and `make_price_check_fn`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The move list omits `MarketDayError`

Line 86 lists what moves to `api/polygon.py` and then deletes `polygon_daily.py`. It omits `MarketDayError`, which the moved test imports (`test_polygon_daily.py:15`, and raised at `:76`). The class would be left with no home. Add it to the list.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Price repair writes compressed chunks without the decompression lift

Line 243 updates up to 1.27 million stored prices. `daily_ohlcv` is a compressed hypertable segmented by symbol (`minute.py:936-948`). Other rewrites of stored bars in the repo set `timescaledb.max_tuples_decompressed_per_dml_transaction = 0` first (`price_check.py:196`, `alpaca_minutes/publish_steps.py:32`). Task 7 line 151 says so. Task 12 does not, and TimescaleDB's default per-transaction limit can refuse the update. Add the `SET LOCAL` to step 5.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 12 names helpers that are not where it says

Line 238 says the script uses "the helpers of `cutover_common.py` and `hold_timers`/`release_timers`". `cutover_common.py` has no `hold_timers` or `release_timers`. It has `hold_timer()` and `release_timer(was_active)` (lines 150 and 162). The `hold_timers(held)`/`release_timers(held)` pair is in `scripts/upgrade_production.py:83,108`, with a different signature. Name the one the script calls.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 12 leaves out the window, the jobs and the undo mechanism

Step 3 (line 241) omits D4's window, 2021-12-22 up to the switch (design line 312). The snapshot covers only that window, so an unbounded scan would repair years the design does not cover. Step 6 (line 244) says "run the jobs of migration 076" without naming the jobs or how to run them. The undo (line 247) restores "the previous version" without naming the install step that does it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The migration counts bars over all history on a compressed table

Line 120 fills `daily_session_reads` with a bar count for every NYSE session through the newest, across all history. The bars are in `daily_ohlcv`, a compressed hypertable segmented by symbol (`minute.py:936-948`). A count per session over all history reads every compressed batch, which the project's TimescaleDB guide calls decompress-everything (`tool-guides/timescaledb/05-query-discipline.md`). The migration runs on production at release. Bound the count to the sessions the health row reads, and say what the older rows hold.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `bars` has no definition, so the health ratio can compare different measures

Nothing says what `bars` counts. Line 120 counts "bars" for the migration. Line 176 writes the rows after the walk over active stocks, with no count given. The `stock bars` row (line 227) compares the last session's symbols with the previous one's. If the migration counts rows on a date from a table that also holds indexes or delisted symbols, and Task 8 counts only active stocks, the first health run after the cutover compares two measures. Name one definition, and use it in the migration, Task 8 and Task 11.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `market_days.py` and the command module are not in the design

Task 8 (line 170) creates `data/acquisition/daemon/market_days.py`. Task 10 (line 216) puts the command in "its own module". Neither is in the design's component table (design lines 83-92). The convention at line 57 says new code goes into the design's new modules. Add both to the design table, or place the code in a listed module.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The stage's "no EODHD read" criterion has no check

Line 264 ("No code of this stage reads a stock's bar from EODHD, except …") names no check. A junior agent cannot tell what counts as reading one. Name the command and the paths that may match, for example `rg -n "eodhd" src/manta_trading/data/acquisition/daemon src/manta_trading/data/adjustment`, with the two allowed cases listed.

Reviewer: haiku-xhigh, run 2

### [NOTE] `mt data daily` does not exist yet

Line 216 says "registered under `mt data daily`". The `add_typer` list has no `daily` group. The task should say to create the group and add it to `data_app`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Migration 081's track and list are not named

Line 118 says to write migration 081 but not which track or list it joins. Migration 080 sits in `minute.py:3147`, and `test/unit/test_schema_migrations.py:260` pins `len(MIGRATIONS) == 83`. Task 12's `migrate(track, id)` (`scripts/cutover_common.py:316`) needs the track, so name it.

Reviewer: haiku-xhigh, run 1

### [NOTE] The 429 wait cannot be checked without patching

Line 93 asks for "two of them, then the answer", which means the 15 s and 30 s waits. Line 87 says to take "the sleep as parameters", but `request_with_retry` calls `asyncio.sleep` directly (`http_retry.py:88` and `:102`). Say the test patches `asyncio.sleep` in that module, or add a sleep parameter.

Reviewer: haiku-xhigh, run 1

### [NOTE] Line 133 gives the wrong reason for `test_provider_types.py`

Line 133 lists `test_provider_types.py` among tests that "seed daily rows". It pins `len(ProviderType) == 4` (line 21), which `ProviderType.POLYGON` breaks. The rule at line 60 covers the change; only the stated reason is wrong.

Reviewer: haiku-xhigh, run 1

### [NOTE] `iter_active_instruments` loses its provider join for every granularity

Line 126 removes the provider from the join. The function takes `granularity` (`symbols.py:37`). Its production caller uses daily only (`daily.py:343`), but the unit tests call it with `minute` (`test/unit/data/acquisition/test_symbols.py:76, 91`). EODHD and Alpaca rows coexist per symbol (`calendar_reconcile.py:59`), so a minute join without a provider returns one row per provider. Limit the change to daily.

Reviewer: haiku-xhigh, run 1

### [NOTE] `polygon_session` signature conflicts with "a connection of its own"

Design D1 (line 221) gives `polygon_session(conn, api_key)`, while line 106 says the lock is on "a connection of its own". The task should state the signature: it takes a database URL and opens its own connection.

Reviewer: haiku-xhigh, run 1

### [NOTE] Some paths could not be checked here

`/data` is outside the working directory and blocked for reads here. I could not verify `/data/polygon-daily-snapshot`, `/data/backup/` or `/data/provider-compare`. Task 2 (line 74) and Task 12 (line 241) depend on the snapshot.

Reviewer: haiku-xhigh, run 1

### [PASS] Every stage-1 test case is covered by a test bullet

Each stage-1 item in the design's Test Cases (lines 673-698) maps to a bullet. The newest-session and two-day-old refusals, and the ten-failure case, are at lines 178-180. The absent-stock cases are at lines 181 and 231. The new-stock case is at line 204, the 89% row at line 230, the 429 at line 93, the lock at line 109, the killed pass at line 183, the second daily row at line 131, the killed cutover at line 250, split add/correct/remove at line 157, and the minute verdict at line 161. The stage 2 to 5 cases belong to files 2 to 5, which I did not review.

Reviewer: haiku-xhigh, run 1

### [PASS] Retry policy and moved helpers match the code

`PolygonDays` already uses `RetryPolicy(retries=4, backoff_seconds=[15, 30, 60, 60])`, so design D1's table and its "today's policy" are right for Polygon. `HISTORY`, `DailyBar`, `MarketDays`, `PolygonDays`, `read_market_day` and `from_polygon_symbol` exist at the lines Task 3 names (29, 38, 47, 55, 98, 112). `RetryPolicy`'s default retries the three named exceptions (`api/http_retry.py:94`), as Task 3 line 84 says.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 4's lock signature is ambiguous

Task 4 says the lock is held "on a connection of its own". The design's signature takes `conn` (design line 221). Say whether the caller passes a dedicated connection or a DSN is given. `make_price_check_fn` opens its own connection with `psycopg.connect` (`runner.py:930`), which is the pattern to follow.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 10 registers under a group that does not exist

Line 216 says the command is "registered under `mt data daily`". No `daily` group exists in `cli/commands/data.py`. The word "daily" there is only a granularity value. Say that the group is created and registered.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 13's dry run conflicts with the convention and may be refused

Line 262 runs `cutover_195_prices.py --dry-run` against production. Line 54 says "Never run a cutover script to see whether it works." Say that this dry run is the one permitted run. If the minute history reload is still running, step 1 (line 239) refuses, and the walkthrough cannot print. Say what the task does then.

Reviewer: haiku-xhigh, run 2

### [NOTE] The deploy env template is not updated for the now-required key

`deploy/manta-trading.env.example:27` and `.env_sample:63` both comment out `MT_POLYGON_API_KEY`. Line 258 makes the key required in `.env_sample` and `README.md`. It leaves the deploy example, which the design names as an env template to keep in step (design line 171).

Reviewer: haiku-xhigh, run 2

### [NOTE] The snapshot path could not be verified

Task 2 (line 74) and Task 12 (line 241) read `/data/polygon-daily-snapshot`. This review could not read `/data`, which is outside the working directory, so the path and its format are unverified.

Reviewer: haiku-xhigh, run 2

### [NOTE] One update call per session per stock is an unestimated cost

Line 174 makes one `update_data_gaps` call per session per stock, about 25 × 12,000 per pass. Each call recomputes the stock's missing ranges (`update_data_gaps.py:191`) and upserts `acquisition_state` (line 244). Nothing estimates that cost. Measure one pass on a copy before the release.

Reviewer: haiku-xhigh, run 2

### [NOTE] `_validate_credentials` is filed under the wrong bullet

Line 202 lists `_validate_credentials` under the `_loop` bullet. The function is at `src/manta_trading/cli/commands/data.py:370`. It is the CLI's check, not the runner's.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 25883 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 128
- Tokens — prompt / cached / cache write / completion / reasoning: 7693477 / 7212299 / 481082 / 339075 / not computed
- Duration: 1356.3 s
- Cost: $1.38
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
