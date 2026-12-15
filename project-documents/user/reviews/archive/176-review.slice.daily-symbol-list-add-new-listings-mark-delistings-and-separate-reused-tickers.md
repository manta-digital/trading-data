---
docType: review
layer: project
reviewType: slice
slice: daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers
projectRules: [general.md]
project: trading-data
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: dd73d048ed0bdc1661dd9bbcdcd49d6bb9950a48
reviewedBlob: 4329be423d44a514bf014726250ea4c0962737c5
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md"
    chars: 33516
    sha256: 1431ffab31fdbe85bc838514754da78f13675bc9ccdccaf93189cdbdbdf4a84a
    whole: true
  - key: against
    path: "project-documents/user/architecture/140-arch.data-quality-operations.md"
    chars: 93511
    sha256: 5dee39905edce6778346b7f6256a29ffe687c52783ad36297b6e5cea2739a767
    whole: true
filesRead:
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/data/universe/names.py"
  - "src/manta_trading/data/acquisition/pass_runs.py"
  - "src/manta_trading/firing_schedule.py"
  - "src/manta_trading/data/base/instrument_registry.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/data/acquisition/symbols.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/market/schema/migrations/index_symbols.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/data/universe/eodhd_symbol_list_client.py"
  - "src/manta_trading/cli/commands/health.py"
  - "src/manta_trading/data/universe/eodhd_classification.py"
  - "src/manta_trading/data/lists.py"
  - "deploy/mt-run"
  - "deploy/sudoers.d/manta-ops"
  - "project-documents/user/slices/913-slice.least-privilege-database-roles.md"
  - "src/manta_trading/api_server/routes/symbols.py"
  - "test/unit/api_server/test_api_docs.py"
  - "test/unit/test_schema_migrations.py"
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "src/manta_trading/data/acquisition/daemon/pass_run_recorder.py"
  - "src/manta_trading/data/acquisition/daemon/cadence.py"
  - "src/manta_trading/cli/commands/overview.py"
  - "test/unit/test_firing_schedule.py"
  - "test/integration/test_migration_060_pass_kind_tick.py"
  - "test/unit/cli/commands/test_overview.py"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "test/unit/api_server/test_openapi_operations_schema.py"
  - "docs/api/reference.md"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/data/locking.py"
  - "src/manta_trading/data/acquisition/daemon/minute.py"
  - "src/manta_trading/data/gaps/repair_921.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/api/eodhd_sync.py"
  - "README.md"
  - "src/manta_trading/cli/help_layout.py"
searches:
  - "list_files **/{rebuild,names,eodhd_classification,instrument_registry,pass_runs,firing_schedule,runner,health,data,eodhd_sync,quota,constants}.py in /home/manta/source/repos/manta/trading-data/src"
  - "list_files project-documents/**/*slices*.md in /home/manta/source/repos/manta/trading-data"
  - "grep 176 in /home/manta/source/repos/manta/trading-data/project-documents/user"
  - "grep 176|symbol list|delist|reused|instruments update|rebuild in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep def |ON CONFLICT|DELETE|UPDATE instruments|INSERT INTO instruments|delisted|active in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/instrument_registry.py"
  - "grep FIRING_TIMES_UTC|HEALTH_FIRING_MINUTE|MINUTE_FIRING|SYMBOL|PROVIDER_UNAVAILABLE|PASS_FIRING in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep DAILY_CYCLE_RETRY_INTERVAL|def daily_pass_boundary|def open\\(|walk_anchor_at in /home/manta/source/repos/manta/trading-data/src"
  - "grep delisted|first_data_date|never.fetched|ORDER BY|SELECT .* FROM instruments|iter_active|def run_daily_cycle|def _select|eod-bulk|bulk in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon"
  - "grep delisted|iter_active_instruments|def _minute_scope|first_listing_date in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/minute.py"
  - "grep add_continuous_aggregate_policy|start_offset|REFERENCES|CREATE (MATERIALIZED )?VIEW|segmentby|SECURITY DEFINER|GRANT |TRACKS|\"id\": in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep \"id\": \"(0[5-9][0-9]|1[0-9][0-9])_[a-z_0-9]+\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep universe_members|CREATE TABLE.*(data_gaps|acquisition_state|splits|dividends|provider_symbol_mapping)|symbol\\s+TEXT|REFERENCES instruments|FOREIGN KEY in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep add_continuous_aggregate_policy|start_offset\\s*=>|start_offset\\s+=|_SHORT_|POLICY in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep _MINUTE_REFRESH_START_SQL\\s*=|_DAILY_MONTHLY_REFRESH_START_SQL\\s*=|MINUTE_REFRESH_START|CAGG_REFRESH|REFRESH_START_OFFSET\\s*[:=]|REFRESH_END in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep universe_members|added_date|ex_date|compress_segmentby|segmentby in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep CREATE MATERIALIZED VIEW (IF NOT EXISTS )?\\w+ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep rebuild|only.finnhub|only.names|skip.finnhub|instruments|caggs|def refresh|--granularity|--start|--end|--json|--dry-run in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep class HealthCheck|def gather|HealthCheck\\(|def _check_|name= in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health.py"
  - "grep instruments rebuild|rebuild --only|--only-names|only_names|run_rebuild|rebuild\\.py|names\\.py|build_upsert_rows|load_existing_by_symbol|_delete_orphans|_count_and_sample_orphans|refresh_names in /home/manta/source/repos/manta/trading-data"
  - "grep instruments rebuild|rebuild --only|--only-names|only_names|run_rebuild|build_upsert_rows|load_existing_by_symbol|_delete_orphans|_count_and_sample_orphans|refresh_names|upsert_eodhd_universe|fetch_v1_universe|rebuild_orchestrator|skip_finnhub in /home/manta/source/repos/manta/trading-data"
  - "grep class Granularity\\b|class Granularity\\(|_ALL_CAGG_VIEWS\\s*[:=]|\"1w\"|\"1mo\"|\"1q\"|1mo|1q\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep rebuild|names|build_upsert_rows|fetch_v1_universe|upsert_eodhd_universe|from manta_trading in /home/manta/source/repos/manta/trading-data/scripts/cutover_0244_symbol_names.py"
  - "grep rebuild in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep ^def test_|rebuild|names|build_upsert|eodhd_universe|from manta_trading in /home/manta/source/repos/manta/trading-data/test/integration/test_instrument_names_refresh.py"
  - "grep class CallType|EOD\\b|EXCHANGE|LIST|class EodhdAccessError|class EodhdSchemaError|def eodhd_get|def filter_v1_universe|def fetch_active_us|def fetch_delisted_us|def fetch_indx|def preflight|def consume|cost in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep gather\\(|HealthCheck|health_symbol|symbol list|len\\(checks\\)|check_names|== \\[ in /home/manta/source/repos/manta/trading-data/test"
  - "grep _delisted|delisted_at_eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/data"
  - "grep delisted_at_eodhd|delisted_date in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep mt-run in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/**/*913* in /home/manta/source/repos/manta/trading-data"
  - "grep mt-run|mt-serve in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "grep maintenance|MAINT|migration role|maint in /home/manta/source/repos/manta/trading-data/project-documents/user/slices/913-slice.least-privilege-database-roles.md"
  - "grep universe_members|splits|dividends|acquisition_state|data_gaps|UPDATE|DELETE|instruments in /home/manta/source/repos/manta/trading-data/project-documents/user/slices/913-slice.least-privilege-database-roles.md"
  - "grep def advisory_lock|pg_advisory_(x)?lock|max_tuples_decompressed|DAEMON_LOCK_TIMEOUT\\s*[:=]|def _lock_key|hashtext|hashtextextended in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep get_instrument\\(|get_by_symbol\\(|UnknownSymbolError|active in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep 069_|068_daily|\"069|list\\(PassKind\\)|len\\(PassKind\\)|PassKind\\)|\"daily data\"|minute session mass|check_names|len\\(checks\\)|pass_kind_check|_pass_kind_check_sql in /home/manta/source/repos/manta/trading-data/test"
  - "grep from: manta_trading\\.data\\.acquisition\\.pass_runs\\.PassKind|from: manta_trading\\.[a-z_.]*(Granularity|PassKind|CallType) in /home/manta/source/repos/manta/trading-data"
  - "grep adjusted_close|\\[\"close\"\\]|\"close\":|get\\(\"close\"\\)|SECURITY DEFINER|search_path in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep \\(17[5-7]\\) in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep OHLCV_CAGG_VIEWS\\s*[:=]|MINUTE_COVERAGE_VIEW\\s*[:=]|DAILY_COVERAGE_VIEW\\s*[:=]|COVERAGE_VIEWS|CAGG_VIEWS\\s*[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep @router\\.get\\(\\s*\"/bars|\"/bars/|get_daily_data|get_by_symbol|get_instrument\\(|UnknownSymbolError|active_only in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes"
  - "list_files src/manta_trading/data/universe/**/*.py in ."
  - "list_files src/manta_trading/data/acquisition/**/*.py in ."
  - "list_files src/manta_trading/cli/commands/*.py in ."
  - "list_files src/manta_trading/data/base/instrument*.py in ."
  - "grep rebuild in /home/manta/source/repos/manta/trading-data"
  - "grep rebuild|only.names|skip.finnhub|only.finnhub|dry.run|instruments in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "list_files src/manta_trading/firing_schedule*.py in ."
  - "grep DAILY_CYCLE_RETRY_INTERVAL|SYMBOL_LIST|HEALTH_.*STALE|DELIST|_old in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep DAILY_CYCLE_START_OFFSET\\s*[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep OnCalendar|00:35|12:35|stop-when-done|mt-run|data instruments in /home/manta/source/repos/manta/trading-data"
  - "grep PassKind|pass_runs_pass_check|_pass_kind_check_sql|schedule_for\\( in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/market/schema/migrations/*.py in ."
  - "list_files deploy/mt-run in ."
  - "grep PassKind\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep pass.*(CHECK|IN \\(|tick) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep PassKind|len\\(.*passes|== 7|== 6|== 5|pass.*count|symbols in /home/manta/source/repos/manta/trading-data/test"
  - "grep for kind in PassKind|list\\(PassKind\\)|PassKind\\)|len\\(.*passes\\)|passes\\)\\s*==|\\\"tick\\\"\\)|'tick'\\)|\\.passes\\b in /home/manta/source/repos/manta/trading-data/test"
  - "grep pass_runs_pass_check|pass IN|060_pass_kind|rebuild|only_names|only-names|skip_finnhub|skip-finnhub|rebuild_orchestrator|populate_delisted|upsert_eodhd_universe|build_upsert_rows|_delete_orphans|load_existing_by_symbol|update_names in /home/manta/source/repos/manta/trading-data/test"
  - "grep openapi\\.json|from: manta_trading.data.acquisition.pass_runs|pass_runs\\.PassKind in /home/manta/source/repos/manta/trading-data"
  - "grep check_api_docs|run_checks\\(\\s*\\)|ROOT\\s*/\\s*\\\"docs\\\" in /home/manta/source/repos/manta/trading-data/test"
  - "grep instruments|symbol_list|symbols_pass|\\.symbols|minute_coverage|rename in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep ^\\s*\\\"id\\\": \\\"\\d{3}_[a-z_0-9]+\\\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep \"id\": \"(0[7-9]\\d|1\\d\\d)_|canonical_id.*UNIQUE|UNIQUE.*symbol|symbol.*UNIQUE|updated_at</|instruments_name|symbol TEXT|symbol text|instrument_id.*NULL in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep pg_advisory|advisory_lock|hashtext|lock_key in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep data_gaps in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps"
  - "grep delisted|first_data_date|never|ORDER BY|def select|def iter_active|symbols_for|get_work|actionable in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep def iter_active_instruments|delisted|first_data_date|ORDER BY|def _.*select|never in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/symbols.py"
  - "grep iter_active_instruments|first_data_date|first_listing_date|delisted|trailing|def run_minute_cycle in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/minute.py"
  - "grep iter_active_instruments|symbol_source|SymbolSource|get_symbols in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep universe\\.names|from manta_trading\\.data\\.universe import|refresh_names|universe\\.rebuild|run_rebuild|build_upsert_rows|load_existing_by_symbol|update_names|upsert_eodhd_universe|populate_delisted_dates|universe\\.tracking in /home/manta/source/repos/manta/trading-data"
  - "grep ^class HealthCheck|^def gather|^def _check|^def |^CHECKS|checks\\s*=|HealthCheck\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health.py"
  - "grep .* in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health.py"
  - "grep HealthCheck|gather\\(|health\\.gather|from manta_trading\\.cli\\.commands\\.health import in /home/manta/source/repos/manta/trading-data/test"
  - "grep len\\(checks\\)|len\\(lines\\)|== \\d+ checks|of \\d+ checks|checks\\) ==|verdict|render_lines\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep health import gather|health\\.gather|from manta_trading\\.cli\\.commands\\.health import|data_health\\(|is_healthy\\(|exit_code == 0.*health|\\\"health\\\"\\] in /home/manta/source/repos/manta/trading-data/test"
  - "grep PRE_LISTING|instruments_clean|_ROWS\\s*=|INSERT INTO instruments|INSERT INTO instruments \\(|delisted_date in /home/manta/source/repos/manta/trading-data/test/integration/test_instrument_registry_integration.py"
  - "grep \\\"instruments\\\",\\s*\\\"rebuild\\\"|\\\"rebuild\\\"|--only-names|--skip-finnhub|--only-finnhub|instruments rebuild|test_universe_upsert_rows in /home/manta/source/repos/manta/trading-data/test"
  - "grep ^from|^import|build_upsert_rows|def test_ in /home/manta/source/repos/manta/trading-data/test/unit/universe/test_universe_upsert_rows.py"
  - "grep ex_date|CREATE TABLE IF NOT EXISTS (splits|dividends|daily_ohlcv|minute_ohlcv|data_gaps|acquisition_state)|time\\s+TIMESTAMPTZ|symbol\\s+(TEXT|VARCHAR) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/daily.py"
  - "grep ON CONFLICT|compress|segmentby|segment_by|orderby in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep @caggs_app\\.command\\(\"refresh\"\\)|def caggs_refresh|\"--granularity\"|\"--start\"|\"--end\"|\"--granularity\", \"-g\"|help=\\\"Refresh a granular in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep SECURITY DEFINER|search_path|REVOKE .* FROM PUBLIC|GRANT EXECUTE in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep Runner\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep CREATE ROLE|GRANT |REVOKE |migration_role|app_role|application role|maintenance credential|MT_MAINTENANCE in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep GRANT|REVOKE|ALTER DEFAULT PRIVILEGES in /home/manta/source/repos/manta/trading-data"
  - "grep class Granularity\\(|^\\s+(DAILY|WEEKLY|MONTHLY|QUARTERLY|MINUTE_\\w+|MIN\\w*|HOURLY|FOUR_HOUR|FIVE\\w*)\\s*=\\s*\\\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep _ALL_CAGG_VIEWS\\s*[:=]|_ALL_CAGG_VIEWS = \\[|\\(Granularity\\.[A-Z0-9]+, \\\"\\w+\\\"\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep _delisted|delisted_at_eodhd|def filter_v1_universe|def classify|return|Code|Exchange in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/eodhd_classification.py"
  - "grep _delisted|delisted_at_eodhd|def fetch_|exchange-symbol-list|def preflight|def fetch_active_us|def fetch_delisted_us|def fetch_indx|class EodhdAccessError|class EodhdSchemaError in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/eodhd_symbol_list_client.py"
  - "grep def eodhd_get|class CallType|EOD\\s*=|class EodhdAccessError|class EodhdSchemaError|raise_for_status|QUOTA_BUCKET_VAR|def consume|import httpx in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def populate_delisted_dates|UPDATE instruments|SET delisted_date|delisted_date\\s*= in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/populate_delisted_dates.py"
  - "grep OnCalendar|MINUTE_PASS_FIRING_TIMES_UTC|DAILY_PASS_FIRING_TIMES_UTC\\s*[:=]|RandomizedDelaySec|Persistent in /home/manta/source/repos/manta/trading-data/deploy/systemd"
  - "grep MINUTE_PASS_FIRING_TIMES_UTC|DAILY_PASS_FIRING_TIMES_UTC|MT_MINUTE_FIRING_DAYS in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep instruments rebuild|instruments\\s+rebuild|instruments_rebuild in /home/manta/source/repos/manta/trading-data"
  - "grep instruments|populate-delisted|\\\"list\\\", \\\"seed\\\"|rebuild|help_layout in /home/manta/source/repos/manta/trading-data/test/unit/cli/test_data_help_layout.py"
  - "grep instruments_app|\\\"instruments\\\"|instruments list|instruments\\b.*commands in /home/manta/source/repos/manta/trading-data/test/unit"
  - "grep instruments|rebuild|populate in /home/manta/source/repos/manta/trading-data/test/unit/test_cli_data.py"
  - "grep instruments in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/help_layout.py"
  - "grep Runner\\(|assert.*open.*call_count|open_calls|len\\(.*opened|\\.open\\.assert|assert_called_once in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon/test_runner_pass_runs.py"
  - "grep Runner\\( in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon/test_runner.py"
  - "grep QUOTA_BUCKET_VAR\\.set|QuotaBucket\\(|_cli_bucket|bucket= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep CREATE OR REPLACE VIEW data_status|CREATE VIEW data_status|AS symbol|s\\.symbol,|i\\.symbol,\\s*$|enum|additive.*enum|enum.*additive in /home/manta/source/repos/manta/trading-data"
  - "grep @router\\.get\\(\\s*\\\"[^\\\"]*(bars|symbols)[^\\\"]*\\\"|\\\"/api/v1/bars|\\\"/bars|\\\"/symbols|/api/v1/symbols/\\{|/api/v1/bars/\\{ in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
turns: 170
promptTokens: 19297717
cachedTokens: 18589406
cacheWriteTokens: 708141
completionTokens: 377541
durationSeconds: 1699.0
costUsd: 2.338595
runId: run-20261214-p4-cc6d8feb
squadronVersion: 0.25.13
findings:
  - id: F001
    severity: concern
    category: error-handling
    summary: "Concurrent update runs have no run-level exclusion, and a second run's failure stops the daily unit"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:259"
  - id: F002
    severity: concern
    category: data-integrity
    summary: "`rebuild --only-finnhub` still deletes rows, contradicting \"nothing is ever deleted,\" and the next daily insert undoes it"
    location: "src/manta_trading/data/universe/rebuild.py:99-102"
  - id: F003
    severity: concern
    category: data-integrity
    summary: "A whole-row move deletes the old company's status and gap rows, so the moved row reads STALE"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:205"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F004
    severity: concern
    category: operations
    summary: "The refresh window in D4 is wrong, and the awaiting-refresh list is not persisted"
    location: "src/manta_trading/constants.py:778"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F005
    severity: concern
    category: operations
    summary: "Walkthrough step 2 cannot run as written"
    location: "src/manta_trading/cli/commands/data.py:3147"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F006
    severity: concern
    category: scope
    summary: "The minute pass selection is misdescribed, and the minute credit cost is not estimated"
    location: "src/manta_trading/data/acquisition/daemon/minute.py:369-373"
  - id: F007
    severity: concern
    category: testing
    summary: "The move figures do not reconcile"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:172"
  - id: F008
    severity: concern
    category: testing
    summary: "The removal list misses a shipped cutover script and existing tests"
    location: "scripts/cutover_0244_symbol_names.py:69"
  - id: F009
    severity: concern
    category: scope
    summary: "The design is overweight; the cuts are named"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:291"
  - id: F010
    severity: fail
    category: concurrency
    summary: "D3 holds two advisory locks on one ticker in one transaction, which the daemon's lock rule forbids"
    location: "src/manta_trading/data/locking.py:138"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F011
    severity: fail
    category: operations
    summary: "The live update runs unattended at the first daily firing after deploy, before the dry-run the design depends on"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:147-151"
  - id: F012
    severity: concern
    category: error-handling
    summary: "An EODHD failure during a holder check has no outcome and can be recorded as \"not the holder\""
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:157-175"
  - id: F013
    severity: concern
    category: data-integrity
    summary: "Rows marked delisted only by `delisted_date` still read as active in the API and named lists"
    location: "src/manta_trading/api_server/routes/symbols.py:48"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F014
    severity: concern
    category: data-integrity
    summary: "A row with no stored bars gets the run date as `delisted_date`"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:246"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F015
    severity: concern
    category: architecture
    summary: "Gap rows are deleted outside the single transactional writer the architecture names"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:205"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F016
    severity: concern
    category: data-integrity
    summary: "Cutoff comparison is undefined for timestamp columns, so cutoff-day minute bars and rollup buckets can split silently"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:203"
  - id: F017
    severity: concern
    category: operations
    summary: "The architecture's standing rule for restatements older than 365 days is missing"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:385-388"
  - id: F018
    severity: concern
    category: testing
    summary: "`reused_tickers` is specified as both pure and I/O-bound"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:361"
  - id: F019
    severity: concern
    category: architecture
    summary: "The reused upsert cannot perform the mark operations the design lists"
    location: "src/manta_trading/data/base/instrument_registry.py:364-377"
  - id: F020
    severity: concern
    category: data-integrity
    summary: "The guard covers the delisting count, but the holder rule trusts list absence"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:165"
  - id: F021
    severity: concern
    category: error-handling
    summary: "A non-provider exception in the update stops the daily pass for the whole universe"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:152"
  - id: F022
    severity: concern
    category: testing
    summary: "Existing pins and gates fail on the new migrations and the new `PassKind` member"
    location: "test/unit/test_schema_migrations.py:1343"
  - id: F023
    severity: concern
    category: architecture
    summary: "The view and table inventory duplicates lists that already exist"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:210"
  - id: F024
    severity: fail
    category: operator-walkthrough
    summary: "`instruments update` cannot reach EODHD as the design is written"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:375-379"
  - id: F025
    severity: concern
    category: error-handling
    summary: "A failed move or quota error stops the whole daily pass, and several failure paths are unassigned"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:152"
  - id: F026
    severity: concern
    category: contract
    summary: "D5 sets `delisted_date` on rows EODHD lists in neither list, which arch 140 defines differently"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:245-247"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F027
    severity: concern
    category: data-integrity
    summary: "The upsert keys on `canonical_id`, so an update can insert a second row for the same symbol"
    location: "src/manta_trading/data/base/instrument_registry.py:364-370"
  - id: F028
    severity: concern
    category: accuracy
    summary: "The final daily fetch does not always set `delisted_date`"
    location: "src/manta_trading/data/acquisition/daemon/daily.py:1043-1047"
  - id: F029
    severity: concern
    category: error-handling
    summary: "`latest_ended` would let a failed run pass the symbol-list health check"
    location: "src/manta_trading/data/acquisition/pass_runs.py:289-300"
  - id: F030
    severity: concern
    category: test-impact
    summary: "The runner hook has no injection point or no-op default, so existing runner tests would reach EODHD and the database"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:147"
  - id: F031
    severity: concern
    category: integration
    summary: "`instruments populate-delisted-dates` is a second writer of `delisted_date`, and the design does not mention it"
    location: "src/manta_trading/data/universe/populate_delisted_dates.py:33"
  - id: F032
    severity: concern
    category: test-impact
    summary: "The table-inventory test, as specified, fails on `data_status`"
    location: "src/manta_trading/market/schema/migrations/minute.py:557-581"
  - id: F033
    severity: concern
    category: test-impact
    summary: "Adding `PassKind.SYMBOLS` breaks the committed OpenAPI artifact and the API docs gate, and the design does not list them"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:284-292"
  - id: F034
    severity: note
    category: docs
    summary: "Frontmatter and plan ordering are incomplete"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:10"
  - id: F035
    severity: note
    category: docs
    summary: "The architecture needs an amendment for the changed universe mechanism"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:88-107"
  - id: F036
    severity: note
    category: operations
    summary: "The hook runs before every daily cycle, not once per firing"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:147-151"
  - id: F037
    severity: note
    category: scope
    summary: "`populate-delisted-dates` writes the same column and is not addressed"
    location: "src/manta_trading/cli/commands/data.py:809-812"
  - id: F038
    severity: note
    category: scope
    summary: "The clean-start bootstrap drops the Finnhub enrichment the old rebuild ran"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:261"
  - id: F039
    severity: note
    category: testing
    summary: "The table-inventory test needs to classify tables the move handles outside step 3"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:364"
  - id: F040
    severity: note
    category: testing
    summary: "`pass_runs.latest_ended` does not filter on outcome"
    location: "src/manta_trading/data/acquisition/pass_runs.py:289-300"
  - id: F041
    severity: note
    category: docs
    summary: "`.env_sample` still describes Finnhub as part of `instruments rebuild`"
    location: ".env_sample:33"
  - id: F042
    severity: pass
    category: architecture
    summary: "Named interfaces exist as the design describes them"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:79-86"
  - id: F043
    severity: note
    category: accuracy
    summary: "The update runs before every daily cycle, not only at each timer firing"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:147-151"
  - id: F044
    severity: note
    category: operator-walkthrough
    summary: "Clean-start prerequisite: `rebuild` applied migrations 015–017, and the update does not"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:261"
  - id: F045
    severity: note
    category: documentation
    summary: "The design changes architecture 140's contracts without an amendment"
    location: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md#technical-decisions"
---

# Review: slice — slice 176

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 32 findings | $1.0531 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 23 findings | $1.2788 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 43 → 33 findings | $0.0066 |

## Findings

### [CONCERN] Concurrent update runs have no run-level exclusion, and a second run's failure stops the daily unit

The daily unit (00:35 and 12:35) and an operator's `sudo mt-run data instruments update` (line 383) can both plan the same move. The per-symbol locks serialize the writes, but the second run then hits a refusal (line 228, "raising, if new_symbol already has a row") or a constraint error. Line 152 says non-provider exceptions "propagate", so that failure stops the daily unit. Take a run-level advisory lock, and re-check the holder conditions after acquiring the symbol locks.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Nothing serialises update runs, and the move decision is made outside its lock" (project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:199-201)

The 00:35/12:35 timer and a manual `sudo mt-run data instruments update` (walkthrough steps 1, 2 and 4) are separate processes, and the timer's unit does not stop a manual run. The holder rule (D2, lines 162–166) reads X's bars and row before `move_history` takes its locks. A second run can then act on a decision already made by the first: a move of rows already renamed, a duplicate row, or a logged move that did nothing. D3 also sets no lock wait timeout, though `advisory_lock` takes one (locking.py:90–96). The tick and coverage-repair passes already use a non-blocking session lock. Fix: a run-level lock that a second run refuses, and recheck the holder rule under the move lock.

### [CONCERN] `rebuild --only-finnhub` still deletes rows, contradicting "nothing is ever deleted," and the next daily insert undoes it

The Overview says "Nothing is ever deleted from `instruments`" (line 42). `rebuild --only-finnhub` stays unchanged (line 65), and its enrichment still runs `DELETE FROM instruments WHERE canonical_id = %s` for non-US Finnhub rows. D5 inserts every code in EODHD's filtered lists that lacks a row (line 245). These rows are in EODHD's US list, so the next daily firing re-inserts them and fetches their bars. Either remove that DELETE or make the daily insert skip codes the enrichment dropped. Correct line 42 in either case.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`rebuild --only-finnhub` still deletes rows, and the update would re-insert them" (src/manta_trading/data/universe/rebuild.py:96-104)

Design line 42 says nothing is ever deleted from `instruments`, and line 357 says the row count never decreases. The design keeps `rebuild --only-finnhub` "as it is" (line 65), but that path runs `DELETE FROM instruments WHERE canonical_id = …` for each non-US Finnhub result (`rebuild.py:99–103`). D5 inserts any EODHD code with no row (line 245), so the dropped rows return on the next update, and the next `--only-finnhub` drops them again. Fix: state the exception in the Overview, or change the non-US handling to mark rows rather than delete them.

### [CONCERN] A whole-row move deletes the old company's status and gap rows, so the moved row reads STALE

Step 5 deletes X's `acquisition_state` and `data_gaps` rows for a whole-row move. The instrument row moves to T, so T is left without an `acquisition_state` row. Architecture 140 (lines 302-313 and 320-324) reads a symbol with no such row as STALE, so `ANT_old` will show STALE indefinitely and its gap ledger is lost. The new company needs X's rows removed, not T's. Rename those rows to T with the instrument, and leave X with none. Add a test line: "whole-row move: T keeps its status and gaps; X has none."

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Deleting the old company's gap and state rows loses the holes record, and it bypasses the single gap writer" (project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:205-206)

D3 step 5 deletes X's `data_gaps` rows for the moved span and, for a whole-row move, X's `acquisition_state` row. The moved bars now sit under T (ANT_old), so T loses its gap record, and `data_status` reports it hole-free. Arch 140 asks "Where are the holes?" for each symbol (line 24) and says `data_gaps` has "one transactional writer" (line 830, `update_data_gaps`). Moving the old company's rows to T, and leaving X with none, meets both. Fix: rename the moved span's `data_gaps` and `acquisition_state` rows to T, and do any reset of X through `update_data_gaps`.

### [CONCERN] The refresh window in D4 is wrong, and the awaiting-refresh list is not persisted

Line 231 says "the narrowest window is 21 days." The four minute caggs use `MINUTE_CAGG_REFRESH_START_OFFSET`, which is 10 days (constants.py:778), and architecture 140 says the same (lines 1891-1893). Line 231 also assumes a reuse is seen within a day, which the design does not establish. The list of buckets awaiting refresh appears only in the printed report (lines 302-304). `pass_runs.detail` keeps only the counts line (line 139). Line 457 says a move is reversible "only if the run recorded what it moved," but nothing records that. Correct the window, persist the pending buckets and the moved list, and have `mt data health` fail until the pending buckets are cleared.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Awaiting-refresh buckets exist only on the console, and "daily operation always inside the window" is unsupported" (project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:231-233)

Line 231 says that in daily operation the cutoff bucket is always inside the policy window, "a reuse is seen within a day of happening". Detection depends on when EODHD adds the twin to its delisted list, not on when the reuse happened, and the 12 backlog partial moves already have old cutoffs. Nothing in the design refreshes such a bucket in daily operation. The report is not stored: `pass_runs.detail` holds only the counts line (line 139). If the backlog run stops after the moves, its buckets survive only in logs, and a rerun moves nothing (the twins now have rows), so they are never refreshed. Line 457 says a move can be reversed "only if the run recorded what it moved", and nothing records it. Fix: store the awaiting list and each move's cutoff in the run's record, and state how daily runs refresh a bucket outside the window.

### [CONCERN] Walkthrough step 2 cannot run as written

`caggs refresh` accepts seven tokens: 5m, 15m, 1h, 4h, 1w, 1mo, 1q (data.py:3147-3155). It has no token for the coverage views, `minute_coverage` or `daily_coverage`. The walkthrough passes only `--granularity 1w,1mo,1q` (design line 387). The report line gives a bucket start and a view name, but not the bucket end or the token (line 303), so the operator cannot fill in `--start` and `--end`. Include the token and end in each report line, and route coverage buckets to `caggs repair-coverage` (see the next finding).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Coverage buckets are refreshed with a command that cannot reach them, against arch 140's restatement rule" (src/manta_trading/cli/commands/data.py:3147-3155)

D4 renames nine views, including `daily_coverage` and `minute_coverage` (design lines 204, 330). Its report lists a view for each awaiting bucket (lines 302–304). Step 2 (line 387) and line 233 refresh those buckets with `mt data caggs refresh --granularity 1w,1mo,1q`. That command covers only the seven bar caggs (`_ALL_CAGG_VIEWS`, data.py:3147–3155), so a coverage bucket cannot be refreshed as written. The report also prints view names where the command takes tokens (`daily_quarterly_ohlcv` is `1q`) and gives no `--end`. Arch 140 (Coverage cagg parity, lines 1880–1884) requires `rebuild-coverage --verify` and, on exit 1, `repair-coverage` after any restatement older than the 365-day coverage window. Line 233 says the 12 partial moves are older than those windows. Fix: send coverage views to `repair-coverage --family`, and map view names to tokens and buckets to windows in the report.

### [CONCERN] The minute pass selection is misdescribed, and the minute credit cost is not estimated

The design says the minute pass "fetches active symbols only" (line 66) and "selects active rows" (line 270). `minute.py:369-373` uses `iter_active_instruments`, whose SQL also selects `delisted_at_eodhd = true AND delisted_date IS NULL` (symbols.py:75-76). The 1,171 newly delisted rows will therefore be minute-fetched until the daily pass sets `delisted_date`, and any row the daily pass never gets bars for keeps being fetched weekly. D8 gives no minute credit figure. At `EODHD_INTRADAY_CALL_COST = 5` and 120-day chunks, a full 22-year history is about 335 credits per symbol, so 808 symbols is roughly 270k credits, about 2.7 days of quota. Correct the statement, add the estimate, and decide whether delisted rows belong in the minute selector.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Two statements about the minute pass are wrong, and the cost of delisted rows is missing" (src/manta_trading/data/acquisition/daemon/minute.py:369-374)

Design line 66 says the minute pass "fetches active symbols only". Its selector, `iter_active_instruments(..., granularity="minute")`, also yields `delisted_at_eodhd = true AND delisted_date IS NULL` (`symbols.py:75–76`, docstring 42–45). Every row D5 marks delisted before its final daily fetch (1,171 by the design's count) therefore gets minute attempts, and D8's quota figures leave that out. Line 270 says the 808 new symbols backfill "over the following Saturday firings". The minute timer fires every day (`deploy/systemd/mt-minute-pass.timer:11`), and non-firing days run backfill only (`constants.py:244–246`). Fix: add a delisted-exclusion parameter to the minute selector, and correct the cadence in line 270.

### [CONCERN] The move figures do not reconcile

Line 172 says "none of the 127 affected rows." The D2 table gives 128 whole-row (line 181) and 12 partial (line 182), a total of 140. Line 299 gives 126 whole-row plus 12 partial, a total of 138. Lines 48, 379 and 462 use 138. The walkthrough check and the mitigation cannot both be right. D8 also says the first run leaves 808 new active rows (line 269), but the report (line 307) shows 946 active additions. The 138 X rows created after the moves are new active rows that D8 does not count. Reconcile these against one measured set.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The numbers do not reconcile" (project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:181)

Whole-row moves are 128 (line 181), 127 (line 172, "the 127 affected rows") and 126 (line 299). The total of 138 (lines 48, 299) does not equal 128 + 12 = 140 from the table. Active rows added are 808 (lines 48, 269) and 946 (line 307). The 138 difference matches the reused-ticker count, but only whole-row moves insert a new active row for X, and the design gives 126–128 for those. Walkthrough step 1 and the Risk section check against 138. Fix: give each quantity one value and state its definition.

### [CONCERN] The removal list misses a shipped cutover script and existing tests

The cutover runs `mt-run data instruments rebuild --only-names --json` (line 69). `.claude/skills/release/SKILL.md:56` says each cutover "is safe to re-run," so removing `--only-names` (design lines 59 and 260) breaks that. `test/integration/test_instrument_names_refresh.py` tests `names.py` (line 16), which the design deletes (line 107). `test/unit/universe/test_universe_upsert_rows.py` tests `build_upsert_rows`, which D5 relies on (line 245). None of these is named in the removal list (lines 59 and 487). Name them, and decide whether the cutover is retired or kept working.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The deletion list misses code and tests that depend on what is deleted" (test/unit/universe/test_universe_upsert_rows.py:8)

Design line 107 deletes the EODHD upsert path in `rebuild.py` and `names.py`, and line 487 removes the `rebuild_orchestrator` tests. But `names.py` imports `build_upsert_rows` (`names.py:18–21`), and `test_universe_upsert_rows.py` pins it, including the name carry-over (#60) and the `{code}.INDX` index symbol (#46). D5 (line 245) says the insert is what `build_upsert_rows` does today, so it is reused, not deleted. `test/integration/test_instrument_names_refresh.py` and the `update_names` test (`test_instrument_registry_integration.py:309–323`) also cover deleted paths, and the design lists neither. Fix: say whether `build_upsert_rows` stays, and list every test removed with the code.

### [CONCERN] The design is overweight; the cuts are named

The mechanisms in D2-D4 are needed to meet the plan's requirement that stored data move. The surrounding material can be cut or moved:
- `--json` on `instruments update` (line 291): no consumer, no shape. The report and `pass_runs.detail` already carry the figures. Cut it or define it.
- Risk Assessment (452-463): lines 456-457 restate D3 and D4; lines 461-463 restate the walkthrough and D2. Keep the two real risks only.
- Special Considerations (483-487): lines 484-485 repeat D1 and D4. Keep 483 and 486.
- Line 332 ("`provider_symbol_mapping` is empty ... neither needs handling") and line 212 describe the data, not the design. Cut them.
- Development Approach (469-479) is task sequencing. Move it to the tasks file.
- The verification detail in D2 and D3 (lines 172, 177, 190-194, 212) can move to a notes file. Keep the rules.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Proportionality: restated results, duplicated sections, and repeated alternatives" (project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md)

Cuts, in priority order:
1. The backlog figures appear in Overview (48), Value (48), D2's table (179–186), D8 (269), walkthrough (307, 379) and Risk (462). Keep one table.
2. The "Alternatives rejected" paragraphs of D2, D3 and D4 (lines 188–194, 214–217, 235–238) carry measurements that belong in a decision record. Reduce each to one line.
3. "The size is small…" (line 212) restates the backlog.
4. Risk Assessment (452–463) and Special Considerations (481–487) repeat D3 and D4.
5. The Verification Walkthrough (373–425) restates the success criteria (346–371).

Keep the mechanisms the slice needs: the holder rule, the guard, the rename function, and the health check.

### [FAIL] D3 holds two advisory locks on one ticker in one transaction, which the daemon's lock rule forbids

Design line 201 has `move_history` take the (X, daily) and (X, minute) locks in one transaction. `advisory_lock` uses `pg_advisory_xact_lock` (locking.py:138), so each lock is held until commit, not until the context exits. The move runs inside the daemon (design line 147), and arch 140 "Daemon lock discipline" (lines 1000–1002) requires that it hold at most one (symbol, granularity) lock at any time. The helper enforces that only for nested `with` blocks (locking.py:120–128, on by default via `MT_DAEMON_DEBUG`), so the design would pass the check's surface and still break the invariant. Fix: use one lock key covering a ticker's moves, or split the work into separate transactions per granularity, and state which.

Reviewer: haiku-xhigh, run 2

Also raised in run 1: "The daemon holds two symbol locks at once, against the architecture's lock rule" (project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:199-201)

D3 step 1 takes the daily and minute advisory locks for X in one transaction. That runs inside the daemon (D1, line 147). Architecture 140, lines 1000-1016, says "the daemon holds at most one (symbol, granularity) lock at any time" and calls this a constraint slice 145's daemon must enforce. Sorted order prevents deadlock between daemon locks, but the stated invariant is broken and the design does not acknowledge it. Either amend the architecture with the exception or use one symbol-scoped lock that both passes take.

### [FAIL] The live update runs unattended at the first daily firing after deploy, before the dry-run the design depends on

D1 makes the update run before every daily cycle (line 147) and calls deployment "the normal release" (line 150). Nothing gates the first write. The next 00:35 or 12:35 UTC firing after deploy therefore writes the backlog: 138 moves, 1,171 delisting marks and about 1,221 inserts. The mitigation at line 462 says the first production run "is preceded by the dry run of walkthrough step 1". The walkthrough's step 1 (line 377) needs the new release installed, since `deploy/mt-run:170-173` runs the installed `mt` with `/etc/manta-trading.env`. The D6 guard does not stop it: 9% is under the 20% threshold (line 254). Add an enable setting that defaults to off, set only after the dry run and first apply, or state a deploy order that makes the dry run precede the hook.

Reviewer: haiku-xhigh, run 1

### [CONCERN] An EODHD failure during a holder check has no outcome and can be recorded as "not the holder"

Each twin is said to end in exactly one of moved, refused or not-the-holder (line 280). A failed `/eod` comparison call (lines 162, 165) fits none of these. If `reused_tickers` catches it, the twin becomes "not the holder", is inserted as a plain delisted row, and is never examined again (line 140). X then keeps the old company's rows while the daily pass writes the new company's bars onto them. If the error is raised, the run stops before step 2, which is safe. State which. Add a test line: "EODHD error during a twin's check: run aborts before any insert; the twin is still new on the next run."

Reviewer: haiku-xhigh, run 1

### [CONCERN] Rows marked delisted only by `delisted_date` still read as active in the API and named lists

D5 sets `delisted_date` on a row that EODHD lists in neither list and leaves `delisted_at_eodhd` false (line 246). The API computes `active` as `NOT delisted_at_eodhd` (symbols.py:48, 57, 67), and `data/lists.py:219` filters on `delisted_at_eodhd = false` alone. Both report such a row as active. Architecture 140 (lines 1185-1187) defines `delisted_date` only for rows with `delisted_at_eodhd = true`. Either set the flag for these rows and say why, or change the readers and say so. Add a test line: "neither-list row: API `active` false; named list excludes it."

Reviewer: haiku-xhigh, run 1

### [CONCERN] A row with no stored bars gets the run date as `delisted_date`

Line 246 substitutes the run date when there are no bars. Architecture 140 (lines 1185-1187) defines `delisted_date` as the last stored daily bar's date, and the general rules forbid silent fallback values. Leave `delisted_date` NULL, or write an obviously placeholder value and fail on it. Line 445 (test case) needs the same change.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Gap rows are deleted outside the single transactional writer the architecture names

Architecture 140 (lines 828-832) says gap state is maintained by two pure functions and one transactional writer, `update_data_gaps`. D3 step 5 deletes `data_gaps` directly. The index_symbols migration does something similar, so there is precedent, but this design neither cites it nor amends the architecture. Route the deletion through the writer, or add an amendment.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Cutoff comparison is undefined for timestamp columns, so cutoff-day minute bars and rollup buckets can split silently

Step 3 says `<date> <= C` for `time` columns (line 203) without saying how a timestamptz compares with a date. If C means 00:00 UTC, minute bars on T's last day stay under X. The only cutoff-day test (line 438) covers daily bars. D4 renames rollup rows only when the bucket ends on or before C (line 227), so buckets on day C that end after midnight stay under X. Line 231 reports only the bucket that contains the cutoff instant, so the others are not reported either. Define the cutoff as the end of day C (`time < C + 1 day`) and add two test lines: a minute bar at 16:00 UTC on C moves; a 4-hour bucket on C moves whole.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The architecture's standing rule for restatements older than 365 days is missing

Architecture 140, lines 1880-1884, requires `rebuild-coverage --verify` for the family, and `repair-coverage` on exit 1, after any restatement older than the 365-day coverage window "or after the rollup repair." The move restates history older than that: `ANT_old` runs 2002-2006, and the 12 partial moves are older still. The design has no such step, so `minute_coverage` and `daily_coverage` can stay short. Add the verify step to the first-run walkthrough.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `reused_tickers` is specified as both pure and I/O-bound

Line 361 requires the holder rule in `reused_tickers` to be pure and tested "without a database or network." Line 98 says the module "calls EODHD for the bars it compares," and line 473 tests it with EODHD mocked at the HTTP boundary. Split the pure rule from the fetch, and say which one line 361 covers.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The reused upsert cannot perform the mark operations the design lists

Line 82 says `upsert_eodhd_universe` is reused "unchanged" for inserts and updates. Its `ON CONFLICT` clause sets only `eodhd_type`, `eodhd_exchange`, `delisted_at_eodhd`, `currency` and `name` (lines 364-370). It never clears `delisted_date`, which "mark active" needs (line 247). It also never sees rows absent from the EODHD payload, which "mark delisted" must reach (line 246). Name the new SQL for the apply step, or the changed upsert.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The guard covers the delisting count, but the holder rule trusts list absence

D6 (line 254) checks only the count of rows marked delisted. The holder rule (D2 step 4, line 165) treats "X in neither list" as enough to conclude "X no longer serves." A truncated active list that drops X, combined with a dual-listed twin whose bars match, would move a live ticker's history. The guard never sees this. Require `/eod/X` to return no bar, not list absence alone, before step 4 passes. Add a test line: "X absent from the active list but `/eod/X` returns the bar on p: no move."

Reviewer: haiku-xhigh, run 1

### [CONCERN] A non-provider exception in the update stops the daily pass for the whole universe

Line 152 says exceptions other than the three provider types "close the run as FAILED and propagate." The hook would sit before `_open_daily_run`, outside the daily cycle's try/except (runner.py:815-839). A bug in the symbol-list code would then stop every daily cycle for the whole universe, although line 152 says "bars for known symbols do not depend on a fresh list." The ordering argument (line 149) justifies stopping only when a move has failed. Stop on a failed move; for other failures, log, close FAILED and continue.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Existing pins and gates fail on the new migrations and the new `PassKind` member

Line 1343 pins the last minute migration to `069_daily_coverage_history_policy`, so the two new migrations fail it. `docs/api/agents.md:756` and `docs/api/reference.md:1856` carry `from: PassKind` markers that the docs gate checks against the enum, so adding `SYMBOLS` fails the gate until both lists are regenerated. `test/load/test_922_overview_nfr.py:157` requires `latest_ended` for every kind, so the symbols pass needs seeding. The design mentions only the agents.md paragraph (line 286). List these in the implementation notes.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The view and table inventory duplicates lists that already exist

Line 210 puts the table and view lists in `move_history.py`. The same views are already defined in `cli/commands/health.py:70-78` (`OHLCV_CAGG_VIEWS`), `constants.py:636` and `644` (coverage names), `constants.py:722` (coverage source map) and `market/schema/migrations/index_symbols.py:34-40` (`_RENAMED_TABLES`). Architecture 140 (line 1211) puts constants in `manta_trading.constants`. Define the set once in `constants.py` and import it in health, `move_history` and the migration.

Reviewer: haiku-xhigh, run 1

### [FAIL] `instruments update` cannot reach EODHD as the design is written

Walkthrough step 1 and D7 (line 259) make `--dry-run` fetch "the comparison bars". Those bars come from `eodhd_get` with `CallType.EOD` (design line 83). `eodhd_get` takes its bucket from `QUOTA_BUCKET_VAR` and raises `QuotaBucketUnsetError` when none is set (src/manta_trading/api/eodhd_sync.py:205–219). The runner sets it (runner.py:501), and so do the CLI commands that call EODHD, for example `populate-delisted-dates` (src/manta_trading/cli/commands/data.py:837–838). The design never says the update command does this, so its first comparison call fails and step 1 never prints its report. Fix: state that `instruments update` sets a `QuotaBucket` for both dry-run and apply, as `populate-delisted-dates` does.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A failed move or quota error stops the whole daily pass, and several failure paths are unassigned

D1 continues the daily cycle only for `EodhdAccessError`, `EodhdSchemaError` and `httpx.HTTPError`. "Any other exception … propagates" (line 152). Three paths reach the runner outside that list:
- D4's `rename_symbol_in_rollups` raises on a conflict (line 228, test at line 440). A unique violation on `(symbol, time)` in `daily_ohlcv` or `minute_ohlcv` (`minute.py:1302`, `minute.py:1654`) aborts the D3 transaction.
- `eodhd_get` raises `QuotaBucketMisconfiguredError` after repeated 429s (eodhd_sync.py:111–116).
- A non-429 4xx from `/eod/{T}` passes through to the caller (eodhd_sync.py:107–109). D2 never says what it means. This is normal use: step 4 of D2 calls `/eod/X` for tickers that are in neither EODHD list.

The guard refusal (D6, line 254) is a FAILED outcome, not an exception, and the design does not say whether the daily cycle runs after it. Since the update is the first step of each firing, one bad ticker stops the daily pass for every symbol on every firing. Fix: count a per-ticker failure as refused and continue; map the quota errors to `PROVIDER_UNAVAILABLE`; state the 4xx rule; state whether the daily cycle runs after a guard refusal.

Reviewer: haiku-xhigh, run 2

### [CONCERN] D5 sets `delisted_date` on rows EODHD lists in neither list, which arch 140 defines differently

Line 246 sets `delisted_date` at once on rows in neither list, with `delisted_at_eodhd` left false. The value is the last stored bar, or the run date when there are none. Arch 140 defines `delisted_date` as "last date for which we have a stored daily bar for symbols where `delisted_at_eodhd = true`" (lines 1185–1187), and its migration section sets it only for those rows (lines 1094–1096). A run date is not a bar date. Either amend arch 140 in this slice, or keep the arch definition and record "gone from EODHD" another way.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The upsert keys on `canonical_id`, so an update can insert a second row for the same symbol

D5 reuses `upsert_eodhd_universe` for insert and refresh (design line 82). That method conflicts on `canonical_id` only (line 364), and its update list has no `delisted_date` (lines 365–370). An update built with `X.US` for an existing `X.NYSE` row inserts a second row with symbol X. `instruments.symbol` has no UNIQUE constraint (`minute.py:1141`), so nothing stops it, and `get_by_symbol` and the daily pass's `WHERE symbol = …` writes then pick either row. The writer for mark-delisted and mark-active is not named anywhere in the design. Fix: match on symbol, pass each row's existing `canonical_id`, and name the function that writes `delisted_date` and `delisted_at_eodhd`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The final daily fetch does not always set `delisted_date`

Lines 246 and 269 rely on the daily pass's final fetch setting `delisted_date`. `_update_delisted_date_if_needed` returns without writing when the fetch has no bars (daily.py:1046–1047). Such a row keeps `delisted_date` NULL, stays in `iter_active_instruments`, and is refetched on every daily cycle and minute firing with no end. Fix: specify a terminal rule for an empty final fetch, for example the run date, as D5 already does for neither-list rows.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `latest_ended` would let a failed run pass the symbol-list health check

D9 (line 275) fails unless the newest `symbols` run has outcome COMPLETE. `PassRunRepository.latest_ended` returns the newest ended run of any outcome. Built on it, the check reports OK after a `PROVIDER_UNAVAILABLE` or `FAILED` run, which is the stale case it exists to catch. Interfaces Required (line 84) lists the repository without an outcome-filtered query. Fix: name that query (for example `latest_completed(kind, outcome)`) in Interfaces Required.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The runner hook has no injection point or no-op default, so existing runner tests would reach EODHD and the database

Line 147 adds a step before each daily cycle but never says how the runner receives it. Every runner test injects its cycle functions (`test/unit/data/acquisition/daemon/test_runner.py:282–290`, `364–370`, `395–401`, `426–431`). Without a constructor argument whose default is a no-op (the existing pattern is `run_ca_update or _ca_update_noop`, `runner.py:420`), unit tests would call the real update. The design also does not say whether an explicit `--symbols` or `--list` scope runs the update, even though Decision 3 gives such a scope no recorder (`runner.py:394–398`). Fix: name the argument, its no-op default, and the scoped-run rule.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `instruments populate-delisted-dates` is a second writer of `delisted_date`, and the design does not mention it

`populate-delisted-dates` (`cli/commands/data.py:809–872`, slice 159) runs `UPDATE instruments SET delisted_date = %s WHERE symbol = %s`. It is step 3 of the README's first-time workflow (`README.md:250–251`). The design calls the update "the single entry point for changing the universe" (design line 339) and never says whether this command stays. Fix: keep it, remove it, or state that the update subsumes it, and name the one writer for `delisted_date`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The table-inventory test, as specified, fails on `data_status`

Design line 210 requires a test over "every table and view in the database that has a symbol column". `data_status` is a regular view whose select list starts `s.symbol` (`minute.py:557`, `581`). It stores nothing and is not in D3's steps 3 or 4, so the test fails unless the design names an exclusion rule for views that hold no rows. Fix: state that rule and list `data_status` under it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Adding `PassKind.SYMBOLS` breaks the committed OpenAPI artifact and the API docs gate, and the design does not list them

Design line 286 says there are "no route, parameter or field changes", but the `pass` enum gains `symbols` in the operations and overview responses (`src/manta_trading/api_server/models/operations.py:81`). Three checks then fail until files are updated:
- `test_committed_artifact_matches_the_app_ignoring_version` (`test/unit/api_server/test_openapi_artifact.py:56–64`): regenerate `docs/api/openapi.json` with `scripts/dump_openapi.py`.
- `test_pass_tokens_equal_pass_kind` (`test/unit/api_server/test_openapi_operations_schema.py:116`).
- The real-repo docs gate (`test/unit/api_server/test_api_docs.py:57–58`), which compares the "Pass kinds are …" sentence at `docs/api/reference.md:1855` and the list marked at `docs/api/agents.md:756` with the enum.

`scripts/check_openapi_additive.py` allows enum additions, so it will not catch this. Fix: list these three updates in the API section.

Reviewer: haiku-xhigh, run 2

### [NOTE] Frontmatter and plan ordering are incomplete

`interfaces: []` (line 10) conflicts with the "Provides" entry for `update_symbol_list(...)` (line 339), which has no stated signature. The plan's entry for 176 says "after the release carrying slices 192 and 193" (`project-documents/user/architecture/140-slices.data-quality-operations.md:114`), and the design's Dependencies (lines 70-86) omit it.

Reviewer: haiku-xhigh, run 1

### [NOTE] The architecture needs an amendment for the changed universe mechanism

Architecture 140 still documents `instruments rebuild` as the universe procedure (line 1550), the orphan delete (lines 1563-1567) and a maintenance cadence (lines 1113-1115). This slice replaces those. Other slices in this project record that kind of change as an architecture amendment; this design does not.

Reviewer: haiku-xhigh, run 1

### [NOTE] The hook runs before every daily cycle, not once per firing

The runner repeats the daily cycle every `DAILY_CYCLE_RETRY_INTERVAL`, 30 minutes (constants.py:465), while work remains (runner.py:811-813). So the update repeats too, and each repeat writes a `symbols` run row. Line 151 ("the second firing repeats the update") undercounts. The hook must also be gated on the daily granularity (runner.py:811).

Reviewer: haiku-xhigh, run 1

### [NOTE] `populate-delisted-dates` writes the same column and is not addressed

The existing `instruments populate-delisted-dates` command sets `delisted_date` for `delisted_at_eodhd = true AND delisted_date IS NULL` rows (populate_delisted_dates.py:28). D5 gives the same column to the daily pass. Say whether the command is retired or kept.

Reviewer: haiku-xhigh, run 1

### [NOTE] The clean-start bootstrap drops the Finnhub enrichment the old rebuild ran

D7 says `update` "serves as the bootstrap rebuild used to be." The default rebuild also ran Finnhub enrichment (`rebuild.py:419-421`), which now needs a separate `--only-finnhub` run. Say so.

Reviewer: haiku-xhigh, run 1

### [NOTE] The table-inventory test needs to classify tables the move handles outside step 3

The test compares the step-3 list with every table that has a `symbol` column. `instruments`, `data_gaps` and `acquisition_state` all have one (`minute.py:1445-1446`, `1485-1486`), and the design handles them in steps 5 and 6. The test as written fails unless it has an exclusion set. Name the set.

Reviewer: haiku-xhigh, run 1

### [NOTE] `pass_runs.latest_ended` does not filter on outcome

D9 needs the newest run with outcome COMPLETE. `latest_ended` returns the newest ended run of any outcome. Name the new query.

Reviewer: haiku-xhigh, run 1

### [NOTE] `.env_sample` still describes Finnhub as part of `instruments rebuild`

D7 covers the README but not `.env_sample`, whose comment says the Finnhub key is used "during instruments rebuild." That is still true only for `--only-finnhub`.

Reviewer: haiku-xhigh, run 1

### [PASS] Named interfaces exist as the design describes them

Verified: `fetch_v1_universe` and `filter_v1_universe` (rebuild.py:155-171; eodhd_classification.py:44-73, which propagates `_delisted` into `delisted_at_eodhd`); `EodhdAccessError` and `EodhdSchemaError` (eodhd_symbol_list_client.py:23-28); `eodhd_get` and `CallType.EOD` (eodhd_sync.py:83, quota.py:31); `PassKind`, `PassRunOutcome` including `PROVIDER_UNAVAILABLE` (pass_runs.py:30-79); `HealthCheck` and `gather` (health.py:91-98, 164); the application role's DML grants on every table the move writes (913 slice, lines 107-110). The exceptions are about what the upsert does, not whether it exists.

Reviewer: haiku-xhigh, run 1

### [NOTE] The update runs before every daily cycle, not only at each timer firing

Within one process, a daily cycle that is not drained repeats after `DAILY_CYCLE_RETRY_INTERVAL` (30 minutes, `constants.py:465`) while work remains (`runner.py:810–846`, `892–905`). The update therefore runs on every retry and writes a `symbols` row each time. Line 151 ("the second firing of the day") understates this. The timers at 00:35 and 12:35 are correct (`deploy/systemd/mt-daily-pass.timer:8–9`).

Reviewer: haiku-xhigh, run 2

### [NOTE] Clean-start prerequisite: `rebuild` applied migrations 015–017, and the update does not

`run_rebuild` applied migrations before and after its upsert (`rebuild.py:358–416`). Line 261 says the update serves as the bootstrap "rebuild used to be", but the update applies nothing, so a host without the lifecycle columns fails with missing-column errors. Production and a fresh `init` already have them, so the walkthrough runs, but the prerequisite (`mt data migrate apply` first) should be written down.

Reviewer: haiku-xhigh, run 2

### [NOTE] The design changes architecture 140's contracts without an amendment

It changes `delisted_date` (arch 1185–1187), the single gap writer (arch 830), the one-lock rule (arch 1000–1002), the coverage refresh rule (arch 1880–1884) and the universe rebuild step (arch 1548–1571). Arch 140 has status complete and records each earlier change in a dated amendment block. Add one for these changes, or record why they need none.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 37707 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 170
- Tokens — prompt / cached / cache write / completion / reasoning: 19297717 / 18589406 / 708141 / 377541 / not computed
- Duration: 1699.0 s
- Cost: $2.34
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
