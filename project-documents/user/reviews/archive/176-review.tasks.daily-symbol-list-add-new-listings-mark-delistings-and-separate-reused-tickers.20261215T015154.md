---
docType: review
layer: project
reviewType: tasks
slice: daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers
projectRules: [general.md]
project: trading-data
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: 19b0275dd3ac740a6ff4aee4d307aef0565949e0
reviewedBlob: ec2825eaa597a6b4fe15a69484263305bcec6158
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md"
    chars: 34677
    sha256: 3b69d94434fe8fd1c78b5c8bb1af5ef1b89febc8e2facd806a4e5ecf04ee6e7f
    whole: true
  - key: against
    path: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md"
    chars: 45820
    sha256: 0554756e282afb855fe143f555fd5727a7b9c1cf4539ad8fd6117f11ad0d9f51
    whole: true
filesRead:
  - "src/manta_trading/market/schema/migrations/__init__.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/data/acquisition/pass_runs.py"
  - "src/manta_trading/firing_schedule.py"
  - "scripts/provision_roles.sql"
  - "src/manta_trading/cli/commands/health.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/data/locking.py"
  - "src/manta_trading/api/eodhd_sync.py"
  - "test/integration/test_migration_060_pass_kind_tick.py"
  - "test/integration/test_migration_055_pass_runs.py"
  - "docs/api/agents.md"
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "src/manta_trading/data/universe/eodhd_classification.py"
  - "test/integration/data/test_role_privileges.py"
  - "README.md"
  - "test/conftest.py"
  - "src/manta_trading/data/quality/migrate_cold_start.py"
  - ".github/workflows/ci.yml"
searches:
  - "grep OHLCV_CAGG_VIEWS|MINUTE_COVERAGE_VIEW|DAILY_COVERAGE_VIEW in /home/manta/source/repos/manta/trading-data"
  - "grep _LOCK_KEY\\s*[:=]|LOCK_KEY\\s*=\\s*\\d in /home/manta/source/repos/manta/trading-data/src"
  - "grep APP_ROLE\\s*[:=]|^TRACKS|TRACKS\\s*[:=]|MIGRATIONS\\s*[:=] in /home/manta/source/repos/manta/trading-data/src"
  - "grep upsert_eodhd_universe|update_names|refresh_names|cutover_0244|load_existing_by_symbol in /home/manta/source/repos/manta/trading-data"
  - "grep \"id\":\\s*\"0(5[5-9]|6\\d|7\\d)|_pass_kind|pass_runs_pass_check in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep len\\(MIGRATIONS\\)|test_chain_ends_at|def test_pass_tokens_equal_pass_kind|SYMBOLS|PassKind in /home/manta/source/repos/manta/trading-data/test"
  - "grep only.names|skip.finnhub|only.finnhub|_refresh_instrument_names|Next, in order|No instruments found|def rebuild|def populate_delisted|populate-delisted|QUOTA_BUCKET_VAR|pass_run_recorder|run_rebuild|def instruments|@instruments|caggs in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep len\\(MIGRATIONS\\)|test_chain_ends_at_0|== 72|== 6\\d|MIGRATIONS\\[-1\\]|last.*id in /home/manta/source/repos/manta/trading-data/test/unit"
  - "grep _update_delisted_date_if_needed|if sym_bars:|if bars:|def update_data_gaps|update_data_gaps\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon"
  - "grep class PassKind|def latest_ended|def latest_|DAILY_PASS_FIRING_TIMES_UTC|def schedule_for|class PassRunOutcome|PROVIDER_UNAVAILABLE\\s*=|INCOMPLETE\\s*=|FAILED\\s*=|COMPLETE\\s*=|class PassRunRecorder|def close_open|def open\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep OHLCV_CAGG_VIEWS|minute_5min_ohlcv|\"minute_15min_ohlcv\"|Granularity\\.M5\\s*: in /home/manta/source/repos/manta/trading-data"
  - "grep def gather|class HealthCheck|def try_advisory_lock|def advisory_lock|max_tuples_decompressed|statement_timeout in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep class Runner\\b|def _open_daily_run|QUOTA_BUCKET_VAR\\s*[:=]|def fetch_v1_universe|def filter_v1_universe|def build_upsert_rows|class EodhdAccessError|class EodhdSchemaError|def eodhd_get|def eodhd_ticker|class QuotaBucketMisconfiguredError|class QuotaWaitAborted|EOD\\s*=\\s*\" in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files {scripts/cutover_175_coverage_parity.py,scripts/cutover_common.py,scripts/capture_eodhd_fixture.py,scripts/dump_openapi.py,scripts/check_openapi_additive.py,scripts/check_api_docs.py,scripts/provision_roles.sql,scripts/cutover_0244_symbol_names.py,test/unit/test_cutover_175.py,test/unit/test_firing_\u2026 in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/user/architecture/140-arch.data-quality-operations.md in /home/manta/source/repos/manta/trading-data"
  - "grep mt-run in /home/manta/source/repos/manta/trading-data"
  - "grep DELETE\\s+FROM|\\.delete\\(|DELETE\\b.*instruments in /home/manta/source/repos/manta/trading-data/src"
  - "grep _update_delisted_date_if_needed|populate.delisted|delisted_date in /home/manta/source/repos/manta/trading-data/test"
  - "grep delisted_date|_update_delisted_date_if_needed|delisted_at_eodhd in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon"
  - "grep delisted|no bars|empty in /home/manta/source/repos/manta/trading-data/test/integration"
  - "grep assert_not_called|assert_called|call_count|mock_delisted|delisted in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon"
  - "grep instruments rebuild|instruments_rebuild|only.names|skip.finnhub|rebuild in /home/manta/source/repos/manta/trading-data/test"
  - "grep \"rebuild\"|'rebuild'|only-finnhub|only_finnhub|skip-finnhub|skip_finnhub|only-names|instruments_app|run_rebuild|_refresh_instrument_names|MT_FINNHUB|Next, in order|No instruments found in /home/manta/source/repos/manta/trading-data/test"
  - "grep def __init__|_open_daily_run\\(|self\\._open_daily_run|daily_granularity|_DAILY_GRANULARITY|granularities|def run_once|def _run_daily in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep left open|orphan|killed|stale|close_open|UPDATE pass_runs|status\\s*=\\s*'open'|ended_at IS NULL in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/pass_run_recorder.py"
  - "grep def test_pass_tokens_equal_pass_kind|PassKind|\"tick\"|\\btick\\b.*pass|accounting in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_openapi_operations_schema.py"
  - "grep PassKind|pass_runs|INSERT INTO pass_runs|kind in /home/manta/source/repos/manta/trading-data/test/load/test_922_overview_nfr.py"
  - "grep PassKind|DAILY|MINUTE|schedule_for|SYMBOLS|kind in /home/manta/source/repos/manta/trading-data/test/unit/test_firing_schedule.py"
  - "grep pass_kind|PassKind|\\b(minute|daily|kalshi|accounting|health|tick)\\b.*\\| in /home/manta/source/repos/manta/trading-data/docs/api"
  - "grep ^def |^async def |@pytest\\.fixture|WRITE_TABLES|provisioned_roles|app_conn|SET ROLE in /home/manta/source/repos/manta/trading-data/test/integration/data/test_role_privileges.py"
  - "grep provisioned_roles|app_conn|def migrated_db|def migrated|@pytest.fixture in /home/manta/source/repos/manta/trading-data/test/integration/conftest.py"
  - "grep GRANT|INSERT|UPDATE|DELETE|instruments|TABLE|write in /home/manta/source/repos/manta/trading-data/scripts/provision_roles.sql"
  - "grep <!-- from: manta_trading in /home/manta/source/repos/manta/trading-data/docs/api"
  - "grep GRANT .*APP_ROLE|GRANT .*\\{APP_ROLE\\}|GRANT .*app_role|GRANT .*trading_app|provision_roles in /home/manta/source/repos/manta/trading-data"
  - "grep provision_roles|provision-roles|provision in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep CREATE TABLE( IF NOT EXISTS)?\\s+(public\\.)?\\w+|^\\s+symbol\\s+(TEXT|VARCHAR)|^\\s+symbol\\s+\\w+\\s+(NOT NULL|PRIMARY)|\\bsymbol\\s+TEXT in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep coverage_gaps|DROP TABLE|provider_symbol_mapping|backfill_state in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep import|refresh_names|names|rebuild|subprocess in /home/manta/source/repos/manta/trading-data/scripts/cutover_0244_symbol_names.py"
  - "grep _delisted|delisted_at_eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
  - "grep _delisted\\b|\"delisted_at_eodhd\"|delisted_at_eodhd\\\" in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep non_us_dropped|non_us_left|_count_and_sample_orphans|_delete_orphans|run_rebuild|load_existing_by_symbol|fetch_v1_universe|build_upsert_rows|universe\\.rebuild|universe\\.names|eodhd_symbol_list_client in /home/manta/source/repos/manta/trading-data/test"
  - "grep def invalidate|_cache\\b|def _cache|def get_by_symbol|def __init__|class InstrumentRegistry|lru_cache|self\\._cache\\w* = in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/instrument_registry.py"
  - "grep first_listing_date|first_data_date|delisted_date|delisted_at_eodhd|trading_calendar_id|timezone|added_date|ex_date in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep rebuild|First-time universe|universe build|EODHD|Finnhub in /home/manta/source/repos/manta/trading-data/README.md"
  - "grep rebuild|EODHD|Finnhub|instruments in /home/manta/source/repos/manta/trading-data/.env_sample"
  - "grep MT_TIMESCALE_TEST_URL in /home/manta/source/repos/manta/trading-data/test/conftest.py"
  - "grep def session_migrated_db|def ephemeral_db|def migrated_db|def instruments_clean_db in /home/manta/source/repos/manta/trading-data/test"
  - "grep #.*|DAILY|daily_quarterly|weekly|monthly in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep InstrumentRegistry\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep docstring|__doc__|getdoc|from:|def _render|enum in /home/manta/source/repos/manta/trading-data/scripts/check_api_docs.py"
  - "grep OHLCV_CAGG_VIEWS|_ALL_CAGG_VIEWS in /home/manta/source/repos/manta/trading-data"
  - "grep advisory_lock\\(\\s*\\d|advisory_xact_lock\\(\\s*\\d|pg_try_advisory\\w*\\(\\s*\\d|advisory_lock\\(\\s*[A-Z_]+_KEY|_LOCK_ID\\s*=|_LOCK_KEY\\s*=\\s*[\\d_]+ in /home/manta/source/repos/manta/trading-data/src"
  - "grep _update_first_data_date|_insert_daily_bars|update_data_gaps|_update_delisted_date_if_needed in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon"
  - "grep 176|NFR|sub-second|ms\\b|load test in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep \\b176\\b[^\\n]{0,120} in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep OHLCV_CAGG_VIEWS|MINUTE_COVERAGE_VIEW|DAILY_COVERAGE_VIEW in /home/manta/source/repos/manta/trading-data"
  - "grep SYNC_ADVISORY_LOCK_KEY|TICK_ACQUISITION_LOCK_KEY|TICK_INGEST_LOCK_KEY|_LOCK_KEY\\s*= in /home/manta/source/repos/manta/trading-data/src"
  - "grep APP_ROLE\\b in /home/manta/source/repos/manta/trading-data/src"
  - "grep upsert_eodhd_universe|update_names|refresh_names|cutover_0244|_refresh_instrument_names|load_existing_by_symbol in /home/manta/source/repos/manta/trading-data"
  - "grep OHLCV_CAGG_VIEWS|MINUTE_COVERAGE_VIEW|DAILY_COVERAGE_VIEW|_LOCK_KEY|advisory_lock in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep OHLCV_CAGG_VIEWS in /home/manta/source/repos/manta/trading-data"
  - "grep def (try_advisory_lock|advisory_lock)|MT_DAEMON_DEBUG|single.lock|assert in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/locking.py"
  - "grep MIGRATIONS|test_chain_ends_at|len\\(|assert .*== \\d+ in /home/manta/source/repos/manta/trading-data/test/unit/test_schema_migrations.py"
  - "grep TRACKS|\"0(6\\d|7\\d)|def _pass_kind|pass_kind_tick|060_|TRACKS\\[ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep 060|pass_kind_tick|tick in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep def (test_chain_ends_at_052|test_policy_advances_head|test_chain_ends_at_069)|test_policy_advances_head|test_chain_ends_at_052 in /home/manta/source/repos/manta/trading-data/test"
  - "grep \"id\": \"\\d{3}_ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep class PassKind|class PassRunRecorder|def latest_ended|def latest_with_outcome|class PassRunRepository|def schedule_for|DAILY_PASS_FIRING_TIMES_UTC\\s*[:=]|def _open_daily_run|def __init__|pass_run_recorder|QUOTA_BUCKET_VAR|class CallType|EOD\\b.*=|class QuotaBucketMisconfiguredError|class QuotaWaitAbo\u2026 in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep DELETE\\s+FROM\\s+instruments|DELETE\\s+FROM\\s+\\w+|_update_delisted_date_if_needed|if sym_bars:|if bars:|def update_data_gaps|update_data_gaps\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep @instruments\\.command|def rebuild|def instruments|only.finnhub|only.names|skip.finnhub|non_us|DELETE|def populate_delisted|populate-delisted-dates|def caggs|@caggs\\.command|rebuild.coverage|repair.coverage|def verify|def repair|\\\"verify\\\"|\\\"repair\\\"|--pending in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep non_us_dropped|non_us_left|test_.*rebuild|instruments rebuild|instruments_rebuild|upsert_eodhd_universe in /home/manta/source/repos/manta/trading-data/test"
  - "grep non_us_dropped|instruments_rebuild|\\\"rebuild\\\"|'rebuild'|instruments rebuild|Next, in order|No instruments found|restore in /home/manta/source/repos/manta/trading-data"
  - "grep non_us_dropped|Next, in order|No instruments found|instruments rebuild|rebuild --only|rebuild --skip in /home/manta/source/repos/manta/trading-data"
  - "grep def provisioned_roles|def app_conn|WRITE_TABLES|SET ROLE|def test_|^import|^from in /home/manta/source/repos/manta/trading-data/test/integration/data/test_role_privileges.py"
  - "list_files test/integration/conftest.py in /home/manta/source/repos/manta/trading-data"
  - "grep WRITE|GRANT|CREATE ROLE|trading_app|TABLE|FUNCTION in /home/manta/source/repos/manta/trading-data/scripts/provision_roles.sql"
  - "grep app_conn|provisioned_roles|def migrated_db|def migrated\\b|symbol_prefix|unique in /home/manta/source/repos/manta/trading-data/test/integration"
  - "grep def (app_conn|provisioned_roles|session_migrated_db)|fixture|@pytest\\.fixture in /home/manta/source/repos/manta/trading-data/test/integration"
  - "grep GRANT|CREATE ROLE|trading_app|APP_ROLE in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def test_|pending|delisted_date|symbol in /home/manta/source/repos/manta/trading-data/test/integration/test_pending_daily_symbols_sql.py"
  - "grep GRANT|trading_app|provision_roles|CREATE ROLE in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep provision_roles|trading_app|First-time universe|instruments rebuild|migrate apply in /home/manta/source/repos/manta/trading-data/README.md"
  - "grep provision_roles in /home/manta/source/repos/manta/trading-data"
  - "grep trading_app|session_migrated_db\\(|def session_migrated_db|CREATE ROLE|provision in /home/manta/source/repos/manta/trading-data/test"
  - "grep MT_TIMESCALE_TEST_URL|MT_TIMESCALE_TEST|TEST_URL in /home/manta/source/repos/manta/trading-data"
  - "grep pg_roles|IF EXISTS \\(SELECT.*role|rolname|APP_ROLE|trading_app in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/kalshi.py"
  - "grep trading_app\\b|pg_roles|CREATE ROLE in /home/manta/source/repos/manta/trading-data/test"
  - "grep kalshi in /home/manta/source/repos/manta/trading-data/test/integration/test_kalshi_migrations.py"
  - "grep PassKind\\b.*(list|len|\\[|set\\(|sorted|==)|list\\(PassKind|len\\(PassKind|tuple\\(PassKind|set\\(PassKind|pass_tokens|\"tick\",|'tick',|\\\"tick\\\" in /home/manta/source/repos/manta/trading-data/test"
  - "list_files {scripts/cutover_175_coverage_parity.py,scripts/cutover_common.py,test/unit/test_cutover_175.py,scripts/dump_openapi.py,scripts/check_openapi_additive.py,scripts/check_api_docs.py,test/unit/api_server/test_api_docs.py,test/unit/api_server/test_openapi_operations_schema.py,test/unit/test_firing_sched\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep test/load|pytest.*load|tests/load|-m load|load_tier|load tier in /home/manta/source/repos/manta/trading-data/.github"
  - "grep test_pass_tokens_equal_pass_kind|list\\(PassKind\\)|PassKind\\)|in PassKind|for kind in PassKind|len\\(PassKind|PassKind\\.TICK|\\\"kalshi\\\", \\\"tick\\\"|\\['minute', 'daily'|pass.*enum in /home/manta/source/repos/manta/trading-data/test"
  - "grep PassKind in /home/manta/source/repos/manta/trading-data/src/manta_trading/firing_schedule.py"
  - "grep def gather|class HealthCheck|HealthCheck\\(|checks\\s*=|def _check|len\\(.*checks|\"daily data\"|check.*count in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health.py"
  - "grep class PassRunOutcome|class PassKind|INCOMPLETE|PROVIDER_UNAVAILABLE|FAILED\\s*=|COMPLETE\\s*=|detail|class EodhdSchemaError|class EodhdAccessError in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/pass_runs.py"
  - "grep class EodhdSchemaError|class EodhdAccessError|class EodhdSymbolListClient|def fetch_active_us|def fetch_delisted_us|def fetch_indx in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
  - "grep CREATE TABLE(?: IF NOT EXISTS)? \\w+|^\\s+symbol\\s+TEXT|symbol\\s+TEXT\\s|symbol VARCHAR|\\bsymbol\\s+(TEXT|VARCHAR) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep coverage_gaps|backfill_state|provider_symbol_mapping in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ex_date|added_date|\\btimezone\\b|updated_at|first_data_date|first_listing_date|delisted_date|range_start|range_end|gap_start|gap_end|\\bstart_(date|ts)\\b|\\bend_(date|ts)\\b|split_date|\\bdate\\s+DATE|\\bday\\s+DATE in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep test_policy_advances_head in /home/manta/source/repos/manta/trading-data"
  - "list_files {.github/workflows/*.yml,.github/workflows/*.yaml,src/manta_trading/data/universe/*.py} in /home/manta/source/repos/manta/trading-data"
  - "grep run:|pytest|run_tests|tier|load|integration|unit in /home/manta/source/repos/manta/trading-data/.github/workflows/ci.yml"
  - "grep load|tier|\"unit\"|integration in /home/manta/source/repos/manta/trading-data/scripts/run_tests.py"
  - "grep PassKind\\.|PassKind\\]|\\{PassKind|PassKind:|_KIND|for kind in in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^(export\\s+)?MT_TIMESCALE_(DB_URL|TEST_URL|MAINTENANCE_URL)=|^(export\\s+)?MT_EODHD_API_KEY|^# .*EODHD|^# .*Finnhub|^(export\\s+)?MT_FINNHUB in /home/manta/source/repos/manta/trading-data/.env_sample"
  - "grep def pending_daily_symbols|delisted_date in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition"
turns: 155
promptTokens: 13039734
cachedTokens: 12499970
cacheWriteTokens: 539614
completionTokens: 359708
durationSeconds: 1555.6
costUsd: 1.786283
runId: run-20261215-p5-e4bf5fe4
squadronVersion: 0.25.13
findings:
  - id: F001
    severity: concern
    category: test-spec
    summary: "The 14.2 DELETE scan fails on the existing migration 040"
    location: "src/manta_trading/market/schema/migrations/minute.py:2141"
  - id: F002
    severity: concern
    category: sequencing
    summary: "The 14.2 grep check fails at its own commit, because the release guide is changed in 15.1"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:258"
  - id: F003
    severity: concern
    category: sequencing
    summary: "Commit markers sit after every top-level task"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:58-286"
  - id: F004
    severity: concern
    category: coverage
    summary: "The FR1 post-deploy checks are in no task"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:264-268"
  - id: F005
    severity: concern
    category: sizing
    summary: "Task 10.3 is too large for one sub-item"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:206-207"
  - id: F006
    severity: concern
    category: correctness
    summary: "Cutover bucket rule contradicts itself for minute views and the 4-hour test"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:81-83"
  - id: F007
    severity: concern
    category: correctness
    summary: "The move loop would rename `instruments`, and no-cutoff renames are unstated"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:117"
  - id: F008
    severity: concern
    category: sequencing
    summary: "The daily budget does not bound the moves"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:200"
  - id: F009
    severity: concern
    category: correctness
    summary: "A twin with no bars of its own has no L, and the plan does not say what follows"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:152-153"
  - id: F010
    severity: concern
    category: test-fidelity
    summary: "The 9.2 migration test would copy a fixture that now admits `symbols`"
    location: "test/integration/test_migration_060_pass_kind_tick.py:35-39"
  - id: F011
    severity: concern
    category: test-coverage
    summary: "No task checks that the daily pass fetches the rows the update inserts"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:391"
  - id: F012
    severity: concern
    category: verification
    summary: "Cutover verification does not cover the daily rollups that D4 renames"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:266"
  - id: F013
    severity: concern
    category: test-coverage
    summary: "The \"no new row\" assertion from the design is not tested"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:158"
  - id: F014
    severity: concern
    category: sizing
    summary: "Task 5.1 bundles four units of work at effort 5"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:113-120"
  - id: F015
    severity: fail
    category: plan-gap
    summary: "Dry run has no defined way to produce the counts the cutover checks against apply"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:194"
  - id: F016
    severity: concern
    category: sequencing
    summary: "Cutover re-run from the start cannot finish after a partial apply"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:267"
  - id: F017
    severity: concern
    category: doc-accuracy
    summary: "Working note waives failures under a test that does not exist"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:45"
  - id: F018
    severity: concern
    category: safety
    summary: "Test setup tells the implementer to take the test URL from `.env`, which also holds production"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:44"
  - id: F019
    severity: concern
    category: error-handling
    summary: "Renaming `non_us_dropped` can leave a silent zero in the CLI output"
    location: "src/manta_trading/cli/commands/data.py:657"
  - id: F020
    severity: note
    category: sequencing
    summary: "Step 8.3 changes production before the cutover"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:171-172"
  - id: F021
    severity: note
    category: robustness
    summary: "Step 3 of the cutover requires exact equality of the counts line"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:266"
  - id: F022
    severity: note
    category: test-fixture
    summary: "The 6.1 fixture omits DCM, which 10.3 needs"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:132"
  - id: F023
    severity: note
    category: sequencing
    summary: "2.1 fills `SYMBOL_TABLES_NOT_MOVED` from a query that 2.2 never defines"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:66"
  - id: F024
    severity: note
    category: clarity
    summary: "Task 4.1's hedge on `SYMBOL_TABLES_NOT_MOVED` can never fire"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:101"
  - id: F025
    severity: note
    category: accuracy
    summary: "`TRACKS` is not defined in `minute.py`"
    location: "src/manta_trading/market/schema/migrations/__init__.py:36"
  - id: F026
    severity: note
    category: accuracy
    summary: "The 14.1 parenthetical misstates the cutover script"
    location: "scripts/cutover_0244_symbol_names.py:67-69"
  - id: F027
    severity: note
    category: duplication
    summary: "A third copy of the seven cagg names, in a command 12.2 edits"
    location: "src/manta_trading/cli/commands/data.py:3146-3155"
  - id: F028
    severity: note
    category: docs
    summary: "The README EODHD table row still says \"universe rebuild\""
    location: "README.md:115"
  - id: F029
    severity: note
    category: docs
    summary: "The frontmatter `projectState` is cut off mid-sentence"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:10-11"
  - id: F030
    severity: note
    category: coverage
    summary: "The parent scope item for minute backfill has no check"
    location: "project-documents/user/architecture/140-slices.data-quality-operations.md:114"
  - id: F031
    severity: note
    category: maintainability
    summary: "The stored function's view list is fixed when migration 070 runs"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:80"
  - id: F032
    severity: pass
    category: verification
    summary: "The table list in 2.1 is complete"
    location: "src/manta_trading/market/schema/migrations/minute.py:1521-1528"
  - id: F033
    severity: pass
    category: verification
    summary: "The code claims in the plan hold"
    location: "src/manta_trading/api/eodhd_sync.py:83-179"
  - id: F034
    severity: note
    category: plan-gap
    summary: "The table-inventory \"add a table\" path has no task that implements the move"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:70"
  - id: F035
    severity: note
    category: doc-accuracy
    summary: "Frontmatter `projectState` is cut off mid-sentence"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:11"
  - id: F036
    severity: note
    category: doc-accuracy
    summary: "The risk-first order is attributed to the design, but the design says something else"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:38"
  - id: F037
    severity: note
    category: sequencing
    summary: "2.1 depends on a query listed later, and 4.1 has a conditional that is a no-op"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:66"
  - id: F038
    severity: note
    category: environment
    summary: "Migration 070's grant needs `trading_app` to exist on the test cluster"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:79"
  - id: F039
    severity: note
    category: edge-case
    summary: "7.1 and 7.3 leave three cases open"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:152"
  - id: F040
    severity: note
    category: integration
    summary: "Task 8.3's change to selection is not reconciled with the design's \"no change to selection\""
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:172"
  - id: F041
    severity: note
    category: plan-gap
    summary: "`SymbolListReport` has no stated home"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:202"
  - id: F042
    severity: note
    category: plan-gap
    summary: "The step-3 counts check is stricter than the step-2 check"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:266"
  - id: F043
    severity: note
    category: environment
    summary: "CI runs no tests, so every gate in 15.4 is manual"
    location: ".github/workflows/ci.yml:17-32"
  - id: F044
    severity: note
    category: test-coverage
    summary: "Design test case \"nothing moves\" for a renamed company is not asserted"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:140"
  - id: F045
    severity: note
    category: granularity
    summary: "Some small tasks could fold into their consumers"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:53"
  - id: F046
    severity: pass
    category: test-coverage
    summary: "Test cases map to tasks, and test-with pairing and dependency order hold"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:282"
  - id: F047
    severity: pass
    category: existing-code
    summary: "Named code and pins match the plan"
    location: "src/manta_trading/data/locking.py:151"
---

# Review: tasks — slice 176

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 28 findings | $0.9196 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $0.8639 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 24 → 19 findings | $0.0027 |

## Findings

### [CONCERN] The 14.2 DELETE scan fails on the existing migration 040

Task line 257 asks for a unit test that scans `src/` and finds no `DELETE` on `instruments`. Migration 040 (`040_drop_preferred_stock`) runs `DELETE FROM instruments WHERE eodhd_type = 'Preferred Stock'`, so the scan fails on day one. The task does not exempt migrations. Exclude `market/schema/migrations/` from the scan, since applied migrations are history, and keep the rule for new code.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The DELETE scan in 14.2 fails on migration 040" (src/manta_trading/market/schema/migrations/minute.py:2141)

14.2 requires a unit test that scans `src/` and finds no `DELETE` on `instruments`. Migration `040_drop_preferred_stock` contains `DELETE FROM instruments WHERE eodhd_type = 'Preferred Stock'` (line 2141), so the scan fails as written. The other two hits (`rebuild.py:100` and `:277`) are removed by 14.1. Exempt applied migrations, or limit the scan to non-migration modules, and say so.

### [CONCERN] The 14.2 grep check fails at its own commit, because the release guide is changed in 15.1

Line 258 requires `grep -rn … .claude` to find nothing. Task 14.1 deletes `scripts/cutover_0244_symbol_names.py`, but `.claude/skills/release/SKILL.md:56` still names it until 15.1 changes the pointer (line 268). The commit at task 14 therefore leaves the release guide pointing at a deleted file, and its own acceptance check fails. Move the SKILL.md pointer change into 14.1.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 14 cannot pass its own grep; its commit leaves the release skill naming a deleted script" (.claude/skills/release/SKILL.md:56)

14.2 (line 258) greps `.claude` for `cutover_0244` and requires no matches. The skill's pointer changes only in 15.1 (line 268). So 14.2 fails at its own commit, and the commit for task 14 leaves SKILL.md naming a script that 14.1 deletes. Move the SKILL.md edit into 14.1, or drop `.claude` from the 14.2 grep until 15.1.

### [CONCERN] Commit markers sit after every top-level task

There are 15 `**Commit**:` markers (lines 58, 73, 94, 109, 127, 142, 160, 176, 189, 210, 221, 233, 244, 260, 286), one per top-level task. The review criteria ask for markers at working, tested points, not after every task. Group tasks into commits that each leave the tree working. Commit 14 is not a working point until 14.2's grep passes, which is C6.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A commit marker sits after every top-level task" (project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:58)

There are fifteen markers (lines 58, 73, 94, 109, 127, 142, 160, 176, 189, 210, 221, 233, 244, 260, 286), one after each top-level task. The rule is markers at working, tested points, not after every task. Keep the ones where the system works end to end: after 3 (risk gate passed), after 5 (a move works), after 10 (the update run works), after 14 (removal), and after 15. Fold the rest into the next marker.

### [CONCERN] The FR1 post-deploy checks are in no task

Success criterion line 370 requires that `/api/v1/bars` for ANT start on 2026-11-19 after the following daily pass. Walkthrough steps 8 and 9 (the first bar, and `symbol list` reading OK) are not in 15.1, which stops at step 7, or in 15.4. Add them as operator checks, with the exact commands, to 15.4.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Walkthrough steps 8–9 and one success criterion have no owning task" (project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:278)

The criterion "After the following daily pass, `/api/v1/bars` for ANT starts on 2026-11-19 and has no bar before it" is in no task. 15.1 step 6 checks the symbol rows and ANT_old's range, not ANT's first bar. Walkthrough step 8 (ANT's first bar after the daily pass) and step 9 (`symbol list` reads OK after the run) are manual and assigned nowhere. Add both as explicit checks in 15.4, with expected output.

### [CONCERN] Task 10.3 is too large for one sub-item

One bullet at effort 4 lists about 27 cases: happy-path runs, refusals, guard, lock, quota, deadline, kill-and-resume, dry run, the no-COMPLETE hook, and the renderer. Split it into three sub-items: happy paths and no-op runs; refusal, pending and guard; and the run lock, deadline, kill-and-resume and dry run. Each then gets its own check-off.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Test tasks 10.3 and 5.2 are each too large for one task" (project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:207)

10.3 lists about 22 cases in one bullet at effort 4. 5.2 lists about a dozen more (lines 122–125) at effort 5. Split 10.3 into run outcomes (guard, error mapping, lock, quota, deadline) and run state (second run, kill after a split, dry run, first-run condition, run lock). Split 5.2 into bar-level cutoff cases and rollup/failure cases.

### [CONCERN] Cutover bucket rule contradicts itself for minute views and the 4-hour test

Lines 81–82 rename minute rollup rows whose bucket starts before `cutoff_instant`. Line 83 then says the bucket containing the cutoff "is not renamed", with no scope. A 4-hour bucket spanning the cutoff starts before it, so line 81 renames it, and the test at line 91 ("a 4-hour bucket on the cutoff day moves whole") expects that. An implementer who follows line 83 literally leaves the old company's minute rows under the ticker, and 5.2's "T returns exactly the rows X returned" fails. The same contradiction is in the design (slice lines 228 and 232). Scope the "not renamed" sentence to the daily and coverage views and say that a minute bucket spanning the cutoff moves whole.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The move loop would rename `instruments`, and no-cutoff renames are unstated

Line 64 puts `instruments` in `SYMBOL_MOVED_TABLES`. Line 117 says "rename in each table of `SYMBOL_MOVED_TABLES`", and its rules omit `instruments`. Read literally, the loop runs `UPDATE instruments SET symbol = T WHERE symbol = X`. On a split that moves X's row to T before line 119 inserts T's row, which then collides or leaves X without a row. Every rule in line 117 is a cutoff comparison, and nothing says that a rename (cutoff `None`, line 114) moves every row. Name the bar and link tables explicitly, exclude `instruments`, and state the no-cutoff case.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The daily budget does not bound the moves

Design D1 says that once the budget has passed, "no further ticker is checked or moved". Line 155 applies the deadline inside `find_moves` only. Line 200 passes it to `find_moves`, and then the run performs "each move via `move_history`" for every ticker found, with no deadline check. A move can run for up to `SYMBOL_MOVE_STATEMENT_TIMEOUT` (10 minutes) per statement, so the daily cycle can exceed the 20-minute bound. Check the deadline before each move, leave the rest pending, and add a 10.3 case where the deadline passes between two moves.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A twin with no bars of its own has no L, and the plan does not say what follows

D2 step 1 defines `L` as the twin's last bar date, and step 2 depends on `L`. Line 153 classifies a 200 with no rows as "no bar" for every call, including the twin's own history call. Nothing says what happens when the twin has no bars. If that case becomes pending, the run stays `INCOMPLETE` and the health check fails run after run, which the design calls a defect. Decide that an empty history means "not the holder", so the twin is inserted as an ordinary delisted symbol, and add a 7.2 case.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The 9.2 migration test would copy a fixture that now admits `symbols`

`_rewind_to_059` builds the pre-tick CHECK from `sorted(PassKind)` minus `TICK`. Once 9.1 adds `SYMBOLS`, that fixture admits `symbols`, which the 059 state never did, so the existing test's "as production had it" is no longer true. Task 9.2 needs a rewind to 071 that excludes `SYMBOLS`, and a copy of this helper gets the guard wrong. Derive the pre-072 CHECK from an explicit tuple, and note the 060 fixture change under 9.1.

Reviewer: haiku-xhigh, run 1

### [CONCERN] No task checks that the daily pass fetches the rows the update inserts

Success criterion line 372 requires that a new code "has a row after the next daily firing and daily bars after that firing's pass". Integration requirement line 391 says the daily pass "fetches the new rows without change to its selection". Tasks 8.2 and 10.3 test the writer and the run, but no task runs the daily selector over rows the update inserted or over an in-neither delisted row. Add that check to 10.3.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Cutover verification does not cover the daily rollups that D4 renames

`caggs verify` covers only the four minute caggs; the command's help says "Daily caggs are out of scope for parity/repair" (src/manta_trading/cli/commands/data.py:3516-3517). D4 renames the weekly, monthly and quarterly rollups in production, and the only production check is one 1w spot check for `ANT_old`. Add a per-view check for the three daily rollups, such as a comparison against `daily_ohlcv` aggregates for `X` and `T`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The "no new row" assertion from the design is not tested

Design line 436 says a rename with the ticker in neither list gives "row renamed; no new row for the ticker". Task 7.4 asserts only the move. Lines 434 ("keeps its bars; nothing moves") also have no move-level or run-level assertion. Add both assertions to 10.3.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 5.1 bundles four units of work at effort 5

Sub-item 5.1 covers the lock ordering and transaction, the statement timeout, six table rules, the rollup call with pending writes, and the `instruments` rename and split with gap clamping. Split it into the transaction shell with the bar-table rules, and the `instruments`, gap and pending writes, each with its own 5.2 subset.

Reviewer: haiku-xhigh, run 1

### [FAIL] Dry run has no defined way to produce the counts the cutover checks against apply

Task 10.1 recomputes the diff after the moves (line 194), and 12.1 says `--dry-run` prints the report and writes nothing (line 226). A dry run runs no moves, so nothing says how it gets the post-move figures. The report layout in the design (lines 326–344) prints post-move numbers: `Added 1,062 (927 active)` and `Marked active again: 6`. Without moves, the 119 renamed tickers still look "delisted here, active at EODHD," so the dry run reports roughly 125 relists and no inserts for them. Its counts line cannot match apply's. Step 3 (line 266) and 15.2 (line 270) both require that match, so the production cutover stops at step 3. Specify one path for both modes: apply each `TickerMove` to the in-memory rows (rename: X→T with delisted true; split: add T's row), then recompute the diff. Add a 10.3 case that compares the two counts lines on one fixture.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Cutover re-run from the start cannot finish after a partial apply

15.1 says the script is "safe to re-run from the start after a kill at any step." After a kill mid-apply, some tickers have moved. On re-run, the step-2 checks ("ANT -> ANT_old present," "separated count near 135") fail, because a moved ticker's twin now has a row and is no longer a candidate. The script stops at step 2. The only way forward is a manual `instruments update`. Make the step-2 checks state-aware, or drop the re-run claim.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Working note waives failures under a test that does not exist

Line 45 calls `test_policy_advances_head` a known pre-existing failure and says it is not a regression. No such test exists under `test/` or `src/`; the name appears only in project documents and the deploy config. An implementer cannot check the waiver, and it invites dismissing real failures. Name only failures that have been reproduced on `main`. `test_chain_ends_at_052` exists (`test/integration/test_migration_051_052.py:180`) and can be named once it is shown to fail there.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Test setup tells the implementer to take the test URL from `.env`, which also holds production

Line 44 says to export `MT_TIMESCALE_TEST_URL` from `.env`. `.env_sample:10` shows that `.env` carries `MT_TIMESCALE_DB_URL`, the production URL, and the general rules forbid tests from reading it. The repo's reviewed entry point is `scripts/run_tests.py <tier>`, which gives each tier only its allowlisted names (`scripts/run_tests.py:43–45`; the integration tier gets only `MT_TIMESCALE_TEST_URL`). Name that script, and say not to source `.env` wholesale.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Renaming `non_us_dropped` can leave a silent zero in the CLI output

14.1 (line 249) says to "count them as non_us_left," but says nothing about the CLI. The summary key is set at `data/universe/rebuild.py:143`, and the CLI table lists `non_us_dropped` at `data.py:657`. The table reads `summary.get(key, 0)` (`data.py:659`), so a rename that misses the table prints 0 with no error. Name all three sites (the summary key, the log line at `rebuild.py:148`, and the table key), and add a check that the `--only-finnhub` output shows the count.

Reviewer: haiku-xhigh, run 2

### [NOTE] Step 8.3 changes production before the cutover

The final-fetch change applies on the first daily pass after install, with no gate. It sets `delisted_date` on delisted rows that return no bars, before the cutover's dry run. Design D1 (slice line 140) says "a release that is merely installed changes nothing". The value is the D5 definition, so the effect is benign, but state it in the walkthrough or gate it behind the first `COMPLETE` run.

Reviewer: haiku-xhigh, run 1

### [NOTE] Step 3 of the cutover requires exact equality of the counts line

The counts line includes live EODHD totals. The dry run and the apply run are minutes apart, so a legitimate change in the lists stops the cutover. Compare moves, refusals and pending exactly, and compare list totals against the dry run's recorded totals.

Reviewer: haiku-xhigh, run 1

### [NOTE] The 6.1 fixture omits DCM, which 10.3 needs

Line 132 captures ANT, CTX, NINE, MRIN, INHD, one INDX row and "a handful" of others. Task 10.3 (line 207) needs DCM and DCM_old in its mocked list responses. Add both to the capture list.

Reviewer: haiku-xhigh, run 1

### [NOTE] 2.1 fills `SYMBOL_TABLES_NOT_MOVED` from a query that 2.2 never defines

Line 66 says to fill the list "from the inventory query of 2.2". Task 2.2 comes after 2.1 and describes only an assertion. From the migrations, the list will be empty, because the only public `symbol` tables are the eight in `SYMBOL_MOVED_TABLES`. Say so, so the implementer does not search for entries.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 4.1's hedge on `SYMBOL_TABLES_NOT_MOVED` can never fire

The inventory test checks only tables with a `symbol` column, and `rollup_refresh_pending` has none. Delete the sub-item.

Reviewer: haiku-xhigh, run 1

### [NOTE] `TRACKS` is not defined in `minute.py`

Line 78 says to append to `TRACKS["minute"]` in `minute.py`. `TRACKS` is built in `__init__.py` from `TRACK_REGISTRY`. The list to append to is `MINUTE_MIGRATIONS` (`minute.py:1056`).

Reviewer: haiku-xhigh, run 1

### [NOTE] The 14.1 parenthetical misstates the cutover script

Line 253 says the script "imports `refresh_names`". It defines its own `refresh_names()`, which runs `mt-run data instruments rebuild --only-names --json` through a subprocess. Deleting it is still right; fix the reason.

Reviewer: haiku-xhigh, run 1

### [NOTE] A third copy of the seven cagg names, in a command 12.2 edits

Line 63 asks for the list to be derived from the granularity map rather than re-spelled, and `GRANULARITY_SOURCE` (`constants.py:1227-1237`) does give the same seven names in order. But `_ALL_CAGG_VIEWS` in `caggs refresh` is a separate copy, and `caggs refresh --pending` (12.2) must also handle the coverage views, which that list omits. Derive it from the constant.

Reviewer: haiku-xhigh, run 1

### [NOTE] The README EODHD table row still says "universe rebuild"

Task 15.3 replaces the "First-time universe build" block (README.md:239-248) but not this table row. Add it to 15.3.

Reviewer: haiku-xhigh, run 1

### [NOTE] The frontmatter `projectState` is cut off mid-sentence

It ends at "(issue" with no number. Finish it or remove it.

Reviewer: haiku-xhigh, run 1

### [NOTE] The parent scope item for minute backfill has no check

The parent lists "backfill of the symbols missing today, daily and minute". Design D8 relies on existing passes, and only the daily backfill has a criterion. Add a post-deploy check that new symbols get minute bars, or record that it is verified operationally.

Reviewer: haiku-xhigh, run 1

### [NOTE] The stored function's view list is fixed when migration 070 runs

Migration 070 renders `SYMBOL_KEYED_ROLLUP_VIEWS` into the function body. A later change to the constant does not reach the stored function. Have 3.2 iterate the constant rather than a literal nine, and add a test that the function's view list equals the constant.

Reviewer: haiku-xhigh, run 1

### [PASS] The table list in 2.1 is complete

From the migrations, the public tables with a `symbol` column are `daily_ohlcv`, `minute_ohlcv`, `splits`, `dividends`, `universe_members`, `data_gaps`, `acquisition_state` and `instruments`. `coverage_gaps` was dropped by migration 020, and `provider_symbol_mapping` has no `symbol` column. The eight entries in 2.1 match.

Reviewer: haiku-xhigh, run 1

### [PASS] The code claims in the plan hold

`eodhd_get` returns 4xx (non-429) and 5xx responses to the caller and raises only after retries. `QuotaBucketMisconfiguredError` and `QuotaWaitAborted` exist. `try_advisory_lock` is transaction-scoped and skips the single-lock assertion, so task 5.1's lock choice is sound. `filter_v1_universe` copies `_delisted` into `delisted_at_eodhd`, so `build_upsert_rows` receives the right flag. The lock-key collisions named in 2.1 are the only fixed keys in `src/`.

Reviewer: haiku-xhigh, run 1

### [NOTE] The table-inventory "add a table" path has no task that implements the move

2.2 allows an unlisted per-symbol table to join `SYMBOL_MOVED_TABLES` "with a cutoff rule." 5.1 enumerates per-table rules and says nothing about tables added later, so the inventory test would pass while the table stays put. I checked the migrations: no other table in the primary database has a `symbol` column (`coverage_gaps` was dropped by migration 020; `backfill_state` and `provider_symbol_mapping` have none). The path is unlikely to be taken, but 5.1 should handle every `SYMBOL_MOVED_TABLES` entry generically.

Reviewer: haiku-xhigh, run 2

### [NOTE] Frontmatter `projectState` is cut off mid-sentence

The value ends at "(issue", so the reason `instruments rebuild` must not run on production is lost. Finish the sentence.

Reviewer: haiku-xhigh, run 2

### [NOTE] The risk-first order is attributed to the design, but the design says something else

The design's Risk Assessment makes the `move_history` integration test the first implementation task. This plan puts the rename-function test (3.2) first, which is the stronger gate because it is the first real write. Say that this refines the design, and update the design to match.

Reviewer: haiku-xhigh, run 2

### [NOTE] 2.1 depends on a query listed later, and 4.1 has a conditional that is a no-op

2.1 says to fill `SYMBOL_TABLES_NOT_MOVED` "from the inventory query of 2.2," which comes after 2.1. Run the query first, or move it into 2.1. Line 101 says to add the pending table "if the inventory test sees it," then says it will not see it. Drop the conditional.

Reviewer: haiku-xhigh, run 2

### [NOTE] Migration 070's grant needs `trading_app` to exist on the test cluster

The minute track has no `GRANT` today, and `session_migrated_db` applies only the minute track (`test/conftest.py:289–298`). Migration 070's `GRANT EXECUTE … TO trading_app` therefore makes every migrated-database fixture depend on that role. The kalshi track already requires it and "fails loudly by design" (`src/manta_trading/market/schema/migrations/kalshi.py:25`), and the README provisions it before `mt data init` (`README.md:208`). Confirm the test cluster has the role, and name it as a precondition in 3.1.

Reviewer: haiku-xhigh, run 2

### [NOTE] 7.1 and 7.3 leave three cases open

First, when T's history is empty, L is undefined. 7.3 defines "200 empty = no bar" for the `/eod` calls but not what an empty history means for T. Treat it as "not the holder" and say so. Second, 7.3 always makes both comparison calls. D2's step 4 is needed only when step 3 matches, so skip the `/eod/X` call otherwise. Third, `eodhd_get` can raise `QuotaBucketUnsetError` (`src/manta_trading/api/eodhd_sync.py:112`), which 7.3 does not list. It would reach 10.1 as a run-level FAILED. Confirm that the CLI and runner always set the bucket.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 8.3's change to selection is not reconciled with the design's "no change to selection"

The daily work list is `delisted_date IS NULL` (`src/manta_trading/data/acquisition/symbols.py:75–76`). Setting `delisted_date` for delisted rows that EODHD no longer serves (8.3) removes those rows from the list. The design's Integration Requirements say the daily pass runs "without change to its selection." Either state that this change is intended, or add a test that the selection for other rows is unchanged.

Reviewer: haiku-xhigh, run 2

### [NOTE] `SymbolListReport` has no stated home

10.1 returns a `SymbolListReport`, and 10.2 renders it, but no task says which module defines the type or its fields. Name it in 10.1, since 10.1 needs it before 10.2 runs.

Reviewer: haiku-xhigh, run 2

### [NOTE] The step-3 counts check is stricter than the step-2 check

Step 2 accepts "separated count near 135, give or take," but step 3 requires an exact match with the dry run's counts line, and 15.2 tests that. EODHD can change between a dry run and an apply a few minutes later. Say what the cutover does on a mismatch: stop and print both lines.

Reviewer: haiku-xhigh, run 2

### [NOTE] CI runs no tests, so every gate in 15.4 is manual

The workflow builds and publishes only. The load tier also needs `MT_RUN_LOAD_TESTS` and a test cluster (`scripts/run_tests.py:45`). The CI-gating rule is not triggered, because 9.1 edits an existing load test rather than adding one. The operator should still know that every tier check depends on someone running it by hand.

Reviewer: haiku-xhigh, run 2

### [NOTE] Design test case "nothing moves" for a renamed company is not asserted

Design line 434 (a company renamed at EODHD: new code inserted, old row marked delisted, nothing moves) is covered by 6.3 for the diff only. No test checks that `find_moves` leaves a ticker with no new twin alone. Add that assertion to 7.4.

Reviewer: haiku-xhigh, run 2

### [NOTE] Some small tasks could fold into their consumers

1.1 is a move with one consumer (3.2). 4.3 repeats the last case of 5.2 (split pending row deleted after refresh). 9.2's pass-kind test could sit with 13.2 or 10.3. Folding these removes three test tasks and about three commit points without dropping a case.

Reviewer: haiku-xhigh, run 2

### [PASS] Test cases map to tasks, and test-with pairing and dependency order hold

Of the 51 Test Cases lines in the design (lines 431–481), 50 map to a named test task. The one exception is the "nothing moves" half of line 434 (see the note above). Each test task follows its implementation task. The dependency order (1 → 2 → 3 → 4 → 5 → 6, 7 → 8 → 9 → 10 → 11, 12, 13 → 14 → 15) has no cycles. 7.3 uses `TickerMove` from 5.1, which comes earlier.

Reviewer: haiku-xhigh, run 2

### [PASS] Named code and pins match the plan

Verified as described: `PassRunOutcome` already has COMPLETE, INCOMPLETE, PROVIDER_UNAVAILABLE and FAILED, so no outcome migration is needed; `latest_ended` exists; `try_advisory_lock` uses `pg_try_advisory_xact_lock`, so move locks release at commit or rollback; the lock keys 262_000_001, 220_000_001/2 and 175_000_001/2 exist; `OHLCV_CAGG_VIEWS` is used only in `health.py`; the `WRITE_TABLES` list and the provisioning list match 4.1; `DAILY_PASS_FIRING_TIMES_UTC` is (00:35, 12:35); the two `_update_delisted_date_if_needed` call sites (`daily.py:698, 859`) and the early return on empty bars (`daily.py:1046`) exist; `fetch_v1_universe` sets `_delisted`; the column names 5.1 cites (`ex_date`, `added_date`, `gap_start`/`gap_end`, `timezone`, `updated_at`) exist; and the caggs and `caggs refresh` options exist.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 25497 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 155
- Tokens — prompt / cached / cache write / completion / reasoning: 13039734 / 12499970 / 539614 / 359708 / not computed
- Duration: 1555.6 s
- Cost: $1.79
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
