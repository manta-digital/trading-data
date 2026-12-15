---
docType: review
layer: project
reviewType: tasks
slice: daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers
conventionsSource: none
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: 7f18eb3f44fb3fa254fe78dc24b6f4fdac778f2d
reviewedBlob: 689167febb8d96e3332bb2c1ea3f16c3a4562e59
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 144
injected:
  - key: input
    path: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md"
    chars: 39641
    sha256: ddf52102b5f96945d21357c052e894f52fa07cb18d7857ebc8bb4e513dbcf794
    whole: true
  - key: against
    path: "project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md"
    chars: 45820
    sha256: 0554756e282afb855fe143f555fd5727a7b9c1cf4539ad8fd6117f11ad0d9f51
    whole: true
filesRead:
  - "src/manta_trading/cli/commands/health.py"
  - "test/unit/test_schema_migrations.py"
  - "scripts/provision_roles.sql"
  - "test/integration/data/test_role_privileges.py"
  - "src/manta_trading/data/acquisition/pass_runs.py"
  - "test/unit/test_firing_schedule.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/data/acquisition/outcomes.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/cli/commands/_pass_run.py"
  - "test/integration/test_cagg_repair_target_next.py"
  - "test/unit/cli/commands/test_data_health.py"
  - "test/integration/data/test_health_tick.py"
  - "test/integration/test_health_coverage_parity.py"
  - "src/manta_trading/market/schema/migrations/daily.py"
  - "src/manta_trading/market/schema/migrations/__init__.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/api/eodhd_sync.py"
  - "scripts/cutover_common.py"
  - "src/manta_trading/data/locking.py"
  - "test/integration/test_migration_055_pass_runs.py"
  - "src/manta_trading/firing_schedule.py"
searches:
  - "list_files src/manta_trading/data/universe/*.py in ."
  - "list_files src/manta_trading/data/base/*.py in ."
  - "list_files scripts/*.py in ."
  - "list_files test/integration/**/*.py in ."
  - "list_files test/unit/**/*.py in ."
  - "list_files src/manta_trading/market/schema/migrations/*.py in ."
  - "grep OHLCV_CAGG_VIEWS|MINUTE_COVERAGE_VIEW|DAILY_COVERAGE_VIEW|COVERAGE_BUCKET_INTERVAL in /home/manta/source/repos/manta/trading-data"
  - "grep MIGRATIONS\\b|MINUTE_MIGRATIONS|def test_chain_ends|len\\(MIGRATIONS\\) in /home/manta/source/repos/manta/trading-data"
  - "grep LOCK_KEY\\s*=|_LOCK_KEY\\b in /home/manta/source/repos/manta/trading-data/src"
  - "grep def (try_advisory_lock|advisory_lock|pg_try_advisory_lock)|assert|AssertionError|MT_DAEMON_DEBUG in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/locking.py"
  - "grep OHLCV_CAGG_VIEWS|MINUTE_COVERAGE_VIEW\\s*=|DAILY_COVERAGE_VIEW\\s*= in /home/manta/source/repos/manta/trading-data/src"
  - "grep OHLCV_CAGG_VIEWS in /home/manta/source/repos/manta/trading-data/test"
  - "grep OHLCV_CAGG_VIEWS in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep ^\\s*(\\(|\\[)?\\s*\\d{3}_|\"\\d{3}_|id=\\\"\\d{3}|^\\s*_?M\\w*\\s*=|\\bid\\s*=\\s*\\\"0\\d\\d|\\(\\\"0[0-9][0-9]_ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep MINUTE_COVERAGE|DAILY_COVERAGE|minute_coverage|daily_coverage in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^(\\s*)\"?\\d{3}_\\w+|\\bid\\b.*:\\s*\\d{3}|\"\\d{3}\"|\\(\\s*\\d{3},|\\(\\\"\\d{3}\\\"|Migration\\(\\s*$|^\\s+\\(\\s*\\\"?\\d{3} in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep minute_coverage|daily_coverage|Granularity\\.|minute_5min_ohlcv in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep MINUTE_MIGRATIONS|MIGRATIONS\\s*[:=]|\\b0(6[0-9]|7[0-9])_\\w+|\\b0[0-9]{2}_\\w+ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/__init__.py"
  - "grep MINUTE_MIGRATIONS in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep MIGRATIONS|len\\(|069|072|070|071 in /home/manta/source/repos/manta/trading-data/test/unit/test_schema_migrations.py"
  - "grep test_chain_ends_at|POSITION_CRITICAL_IDS\\s*=|\"069_|\"068_|\"067_|\"061_|\"062_|\"063_|\"064_|\"065_|\"066_ in /home/manta/source/repos/manta/trading-data"
  - "grep health import|from manta_trading.cli.commands.health|OHLCV_CAGG in /home/manta/source/repos/manta/trading-data"
  - "grep provisioned_roles|app_conn|WRITE_TABLES|def test_|APP_ROLE|SET ROLE|^import|^from in /home/manta/source/repos/manta/trading-data/test/integration/data/test_role_privileges.py"
  - "grep provisioned_roles|app_conn|def \\w+|SET ROLE in /home/manta/source/repos/manta/trading-data/test/integration/conftest.py"
  - "grep CREATE TABLE|GRANT|REVOKE|ROLE|instruments|rollup|pass_runs|acquisition_state|data_gaps|universe_members in /home/manta/source/repos/manta/trading-data/scripts/provision_roles.sql"
  - "grep APP_ROLE\\s*[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/kalshi.py"
  - "grep def pass_kind|class PassKind|TICK\\b|= \\\"tick\\\"|PassKind\\.|schema_check|pass_runs_pass_check|CHECK \\(pass|symbols in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/pass_runs.py"
  - "grep def \\w+|class \\w+ in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/pass_runs.py"
  - "grep class PassRunRecorder|def pass_run_recorder|class PassRunRecorder|def close_open_rows|close_abandoned|def open_run in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep _rewind_to_059|def _rewind|PassKind|pass_kind|rewind in /home/manta/source/repos/manta/trading-data/test/integration/test_migration_060_pass_kind_tick.py"
  - "grep 060_pass_kind_tick|_pass_kind_check_sql in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep schedule_for|DAILY_PASS_FIRING_TIMES_UTC|def \\w+ in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/firing_schedule.py"
  - "grep for \\w+ in PassKind|list\\(PassKind\\)|len\\(PassKind\\)|sorted\\(PassKind\\)|set\\(PassKind\\)|in PassKind\\b|PassKind\\)\\s*==|\\bPassKind\\b.*\\bmatch\\b in /home/manta/source/repos/manta/trading-data"
  - "grep PassKind\\.\\w+|\"tick\"|'tick' in /home/manta/source/repos/manta/trading-data/test/unit/test_firing_schedule.py"
  - "grep def schedule_for|DAILY_PASS_FIRING_TIMES_UTC\\s*[:=]|MINUTE_PASS_FIRING_TIMES_UTC\\s*[:=]|is_manual|def describe in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def _open_daily_run|def __init__|def run\\(|daily_granularity|Granularity\\.D1|_open_daily_run\\(|pass_run_recorder|run_symbol|def _run_daily|def _daily|class Runner in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep _update_delisted_date_if_needed|if sym_bars:|if bars:|EMPTY|TRANSIENT_FAILURE|def _\\w+|bulk in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep _update_delisted_date_if_needed|def update_data_gaps in /home/manta/source/repos/manta/trading-data/src"
  - "grep def classify_outcome|def outcome_to_fetch_status|EMPTY|SUCCESS|TRANSIENT_FAILURE|status_code|== 404|== 200|json\\(\\)|return in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep def classify_outcome in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep delisted_date|delisted_at_eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/symbols.py"
  - "grep delisted_date in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep DELETE\\s+FROM\\s+instruments|DELETE FROM \\\"?instruments|delete.*instruments|instruments.*DELETE in /home/manta/source/repos/manta/trading-data"
  - "grep upsert_eodhd_universe|update_names|refresh_names|cutover_0244|names\\.py|from manta_trading.data.universe.names|universe\\.names|non_us_dropped|load_existing_by_symbol|_refresh_instrument_names|only_names|skip_finnhub in /home/manta/source/repos/manta/trading-data"
  - "grep instruments rebuild|\"rebuild\"|'rebuild'|only-finnhub|only_finnhub|only-names|skip-finnhub|non_us|data\\.universe\\.rebuild|from manta_trading\\.data\\.universe import|universe\\.rebuild|rebuild_universe|run_rebuild in /home/manta/source/repos/manta/trading-data"
  - "grep def \\w+|_cache|cache|class \\w+|updated_at in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/instrument_registry.py"
  - "grep def build_upsert_rows|def fetch_v1_universe|def filter_v1_universe|def load_existing_by_symbol|def run_rebuild|def _\\w+|^async def|^def  in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/rebuild.py"
  - "grep def build_upsert_rows|def filter_v1_universe|def fetch_v1_universe in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep _delisted\\b|\"_delisted\"|delisted_at_eodhd\"\\]|\\[\"delisted_at_eodhd\"\\]|delisted_at_eodhd\\\"\\s*:|_delisted\"\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep \\[\\s*\"instruments\"|\"instruments\", \"|instruments_app|rebuild|populate-delisted|help_layout|Next, in order in /home/manta/source/repos/manta/trading-data/test"
  - "grep No instruments found|Next, in order|mt data instruments|instruments rebuild|--only-finnhub|data health|symbol list in /home/manta/source/repos/manta/trading-data/test"
  - "grep gather\\(|len\\(checks\\)|len\\(result\\)|== \\d{2}\\b.*check|checks\\) ==|count.*checks|check names|CHECK_NAMES|\"minute session mass\" in /home/manta/source/repos/manta/trading-data/test"
  - "grep is_healthy|\"healthy\"|healthy\\b.*==|verdict_line\\(|render\\(|exit_code == 0|EXIT_HEALTHY in /home/manta/source/repos/manta/trading-data/test"
  - "grep \\bsymbol\\s+(TEXT|VARCHAR|varchar|text)\\b|\\bsymbol\\s+TEXT\\b|\"symbol\"\\s*:|\\bsymbol\\s+\\w+\\s+(NOT NULL|PRIMARY|REFERENCES)|ADD COLUMN IF NOT EXISTS symbol\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep CREATE TABLE IF NOT EXISTS \\w+|CREATE TABLE \\w+ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep coverage_gaps in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep symbol in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/kalshi.py"
  - "grep CREATE TABLE|ADD COLUMN|symbol in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/index_symbols.py"
  - "grep _next\\b|_next\"|_next'|DROP MATERIALIZED VIEW|DROP VIEW|RENAME TO in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep ^\\s+symbol\\s+\\w|^\\s+\\w+\\s+\\w+\\s+symbol\\b|\\(symbol|symbol,\\s*\\w+\\)|PRIMARY KEY \\(symbol in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep timezone|tz\\b|time_zone in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep UNIQUE.*symbol|ux_instruments|instruments.*UNIQUE|ON instruments \\(symbol|DROP COLUMN IF EXISTS active|DROP COLUMN active|ADD CONSTRAINT.*instruments in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep make_pass_run_recorder|pass_run_recorder|Runner\\(|all_active|symbols_scope|stop_when_done|def daemon|def run_daemon in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep ExecStart=.*daily|ExecStart=.*daemon|ExecStart=.*mt data|ExecStart=.*run in /home/manta/source/repos/manta/trading-data/deploy/systemd"
  - "grep def run_daily_cycle|def _daily_cycle|_daily_cycle\\(|run_daily_cycle\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep class QuotaBucketMisconfiguredError|class QuotaWaitAborted|QUOTA_BUCKET_VAR\\s*[:=]|class CallType|EOD\\s*=|def eodhd_get|def eodhd_ticker|class EodhdAccessError|class EodhdSchemaError|class QuotaBucket\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def eodhd_get|raise_for_status|def _request|except httpx|except Exception|raise  in /home/manta/source/repos/manta/trading-data/src/manta_trading/api/eodhd_sync.py"
  - "grep ^def \\w+|^class \\w+|^[A-Z_]+\\s*[:=] in /home/manta/source/repos/manta/trading-data/scripts/cutover_common.py"
  - "grep ^def \\w+|^class \\w+|^[A-Z_]+\\s*[:=]|mt-run|caggs|rebuild-coverage|repair-coverage|verify|timer in /home/manta/source/repos/manta/trading-data/scripts/cutover_175_coverage_parity.py"
  - "grep APP_ROLE in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep trading_app|APP_ROLE|CREATE ROLE|provision_roles in /home/manta/source/repos/manta/trading-data/test/conftest.py"
  - "grep trading_app|ROLE trading_app|CREATE ROLE in /home/manta/source/repos/manta/trading-data/test"
  - "grep LOCK|lock_key|advisory|_KEY\\b|= \\d{6}_\\d{3} in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/coverage_jobs.py"
  - "grep tier|MT_RUN_LOAD_TESTS|MT_TIMESCALE_TEST_URL|ALLOW|allowlist|choices in /home/manta/source/repos/manta/trading-data/scripts/run_tests.py"
  - "grep @caggs_app\\.command\\(\"\\w+\"\\)|caggs_app\\b.*=|\"refresh\"|--granularity|--start|--end\\b|\"--family\"|--verify|maintenance_url|_get_maintenance_url|def caggs_refresh in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "list_files test/load/*.py in ."
  - "grep First-time universe build|rebuild|instruments|EODHD|Finnhub in /home/manta/source/repos/manta/trading-data"
  - "grep rebuild|cutover_0244|upsert_eodhd|instruments in /home/manta/source/repos/manta/trading-data/docs"
  - "grep instruments rebuild|rebuild --only|--skip-finnhub|rebuild --skip|upsert_eodhd|update_names|refresh_names|cutover_0244 in /home/manta/source/repos/manta/trading-data"
  - "grep def test_pass_tokens_equal_pass_kind|def test_\\w*pass_kind\\w* in /home/manta/source/repos/manta/trading-data/test"
  - "grep delisted_date|_update_delisted_date_if_needed|delisted_at_eodhd in /home/manta/source/repos/manta/trading-data/test"
  - "grep _eodhd_row\\(|upsert_eodhd_universe|update_names|def test_\\w+ in /home/manta/source/repos/manta/trading-data/test/integration/test_instrument_registry_integration.py"
  - "grep delisted|_update_delisted|EMPTY|empty in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon/test_daily.py"
  - "grep delisted in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon/test_daily_completion_flag.py"
  - "grep call_count|assert_called|assert_not_called|execute\\.|mock_calls|call_args_list|patch\\( in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon/test_daily_bulk_eod.py"
  - "grep _DAILY_GRANULARITY\\s*[:=]|_MINUTE_GRANULARITY\\s*[:=]|advisory_lock\\(\\s*$|granularity\\s*=\\s*\"|\"daily\"|\"minute\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon"
  - "grep advisory_lock\\(|try_advisory_lock\\(|lock_key\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep class CycleGranularity|DAILY = |MINUTE = |_DAILY\\s*[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition"
  - "grep QUOTA_BUCKET_VAR|QuotaBucket\\(\\)|\\.set\\(|latest_with_outcome in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep len\\(\\w*MIGRATIONS\\w*\\)\\s*==\\s*\\d+|== \\d+\\s*#.*migration|assert len\\(.*TRACKS|subcommand|\"instruments\"|'instruments'|\\binstruments\\b.*help in /home/manta/source/repos/manta/trading-data/test"
  - "list_files deploy/systemd/mt-*-pass.timer in ."
  - "grep mt-run in /home/manta/source/repos/manta/trading-data/deploy"
  - "list_files docs/api/*.md in ."
  - "grep ^COVERAGE_BUCKET_INTERVAL|COVERAGE_BUCKET_INTERVAL\\s*[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep len\\(checks\\)\\s*==|len\\(names\\)\\s*==|len\\(gather|checks\\)\\s*==\\s*\\d|names\\)\\s*==\\s*\\[ in /home/manta/source/repos/manta/trading-data/test"
  - "grep GROUP BY[^;]*symbol|symbol,\\s*$|SELECT\\s+symbol|CREATE MATERIALIZED VIEW IF NOT EXISTS \\{(MINUTE|DAILY)_COVERAGE|CREATE MATERIALIZED VIEW \\{MINUTE_COVERAGE|CREATE MATERIALIZED VIEW .*coverage in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep def parse_ohlc_prices|adjusted|\"close\"|\\'close\\' in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def parse_ohlc_prices in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep \"accounting\"|'accounting'|\"kalshi\", \"health\"|\\\"tick\\\", \\\"accounting|\\bkinds?\\s*==\\s*\\[|\"minute\", \"daily\" in /home/manta/source/repos/manta/trading-data/test"
  - "grep delisted_at_eodhd|delisted_date|\\bactive\\b.*=|\"active\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep _readers\\(|pre_063_db|post_063|def test_\\w+|MINUTE_MIGRATIONS\\[:|apply_kalshi_track|_apply\\( in /home/manta/source/repos/manta/trading-data/test/integration/test_cagg_repair_target_next.py"
  - "grep def _settings|def _conn|conn = |with patch\\(\\\"manta_trading.cli.commands.health.psycopg|psycopg.connect|MagicMock\\(\\) in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_data_health.py"
sectionsInDocument: 18
sectionsCovered: 18
effort: xhigh
turns: 145
promptTokens: 16115340
cachedTokens: 15772550
cacheWriteTokens: 342636
completionTokens: 193493
durationSeconds: 880.4
costUsd: 1.48187
costBasis: provider
runId: run-20261215-p5-e4bf5fe4
squadronVersion: 0.25.13
findings:
  - id: F001
    severity: concern
    category: existing-tests
    summary: "Health check breaks the existing `_readers` integration test, which the plan does not name"
    location: "test/integration/test_cagg_repair_target_next.py:262"
  - id: F002
    severity: concern
    category: existing-tests
    summary: "Health check breaks a unit test that calls the real `gather` with a mock connection"
    location: "test/unit/cli/commands/test_data_health.py:619"
  - id: F003
    severity: concern
    category: granularity
    summary: "The move's lock granularity strings are unspecified, so a wrong choice silently removes the daemon's exclusion"
    location: "src/manta_trading/data/locking.py:52"
  - id: F004
    severity: concern
    category: state
    summary: "Migration 070 freezes the rollup view list, so a later constant edit cannot reach the installed function"
    location: "src/manta_trading/market/schema/migrations/minute.py"
  - id: F005
    severity: concern
    category: error-handling
    summary: "The bulk-path parse failure is swallowed into an empty list, which the new `delisted_date` write would read as \"EODHD returned nothing\""
    location: "src/manta_trading/data/acquisition/daemon/daily.py:646"
  - id: F006
    severity: concern
    category: sequencing
    summary: "The CLI apply's run record is not specified, so the first production run may leave the daily gate closed"
    location: "src/manta_trading/cli/commands/_pass_run.py:63"
  - id: F007
    severity: concern
    category: sequencing
    summary: "\"Holds and releases the daily timer\" would act on the Kalshi timer"
    location: "scripts/cutover_common.py:150"
  - id: F008
    severity: concern
    category: sizing
    summary: "Task 10.1 is too large, and its module will exceed the 300-line rule"
    location: "unverified"
  - id: F009
    severity: concern
    category: state
    summary: "Refused tickers have no end state and no health visibility"
    location: "src/manta_trading/cli/commands/health.py:164"
  - id: F010
    severity: concern
    category: error-handling
    summary: "`--only-finnhub` will print four permanent zeros after the change"
    location: "src/manta_trading/cli/commands/data.py:654"
  - id: F011
    severity: note
    category: scope
    summary: "The constant-derivation condition in 2.1 is false as written"
    location: "src/manta_trading/constants.py:1228"
  - id: F012
    severity: note
    category: sequencing
    summary: "Module ownership is ambiguous between tasks 4.2 and 5.1"
    location: "unverified"
  - id: F013
    severity: note
    category: sequencing
    summary: "The task order departs from the design's Risk Assessment, and the design is not updated"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:39"
  - id: F014
    severity: note
    category: sequencing
    summary: "Task 8.3 makes a live daily-pass change before the update runs, which contradicts D1's \"a release that is merely installed changes nothing\""
    location: "src/manta_trading/data/acquisition/daemon/daily.py:698"
  - id: F015
    severity: note
    category: state
    summary: "Steady-state runs set `delisted_date` from stored bars without the per-symbol final fetch the design describes"
    location: "src/manta_trading/data/acquisition/daemon/daily.py:661"
  - id: F016
    severity: note
    category: sequencing
    summary: "Cutover step 3 does not require the apply to end COMPLETE"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:261"
  - id: F017
    severity: note
    category: scope
    summary: "The cutover has no production check that ANT_old's values match the pre-run values"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:261"
  - id: F018
    severity: note
    category: existing-tests
    summary: "The mechanical item in 13.2 names pins that do not exist"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:240"
  - id: F019
    severity: note
    category: docs
    summary: "README and API reference text is stale beyond what 15.3 names"
    location: "README.md:115"
  - id: F020
    severity: note
    category: state
    summary: "The app role keeps `DELETE` on `instruments` at the database level"
    location: "scripts/provision_roles.sql:249"
  - id: F021
    severity: note
    category: error-handling
    summary: "`instruments.symbol` is not unique, so the symbol-keyed diff can silently drop duplicates"
    location: "src/manta_trading/market/schema/migrations/minute.py:1155"
  - id: F022
    severity: note
    category: coverage
    summary: "Several specified behaviors have no test"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:81"
  - id: F023
    severity: note
    category: sizing
    summary: "The fixture capture in 6.1 needs live EODHD access, and the task does not say where the key comes from"
    location: "project-documents/user/tasks/176-tasks.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md:131"
  - id: F024
    severity: pass
    category: coverage
    summary: "Migration count pin and the `test_chain_ends_at_069` pin match task 3.1"
    location: "test/unit/test_schema_migrations.py:248"
  - id: F025
    severity: pass
    category: coverage
    summary: "The table inventory lists match the symbol-bearing tables"
    location: "src/manta_trading/market/schema/migrations/minute.py:1089"
  - id: F026
    severity: pass
    category: existing-code
    summary: "The existing-code claims the tasks rely on are accurate"
    location: "src/manta_trading/cli/commands/health.py:70"
  - id: F027
    severity: pass
    category: sequencing
    summary: "The runner's daily hook sits inside the quota bucket's scope"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:811"
---

# Review: tasks — slice 176

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Health check breaks the existing `_readers` integration test, which the plan does not name

`_readers` calls `gather` (line 282) on `pre_063_db`, a database migrated only through 062 (fixture, lines 294–298). It runs again after 063 (line 306 onward). Task 13.1 (task L235–237) adds a `rollup_refresh_pending` read to `gather`, and that table is created by migration 071 (task L97–100). Unless the check tolerates a missing table, this test raises `UndefinedTable`. Task 13.2 (L240) covers only "pins the number or names of health checks", which does not reach this test. Name the test in 13.2, or state how the check behaves on an unmigrated database.

### [CONCERN] Health check breaks a unit test that calls the real `gather` with a mock connection

`test_gather_produces_a_session_mass_check_and_no_quota_check` calls the real `gather` (about line 667) with a `MagicMock` connection. Its settings URL is the fake `postgresql://ts/db` (lines 109–111). The test patches only the existing checks. Task 13.1 (L236) reads pass runs through `latest_with_outcome`, a `PassRunRepository` method that uses whatever connect callable it was given (pass_runs.py:183–186). The plan does not say whether that callable is `conn`. Either way the new check will likely fail in this test. Name the test in 13.2 and say how the check gets its connection.

### [CONCERN] The move's lock granularity strings are unspecified, so a wrong choice silently removes the daemon's exclusion

Task 5.1 (L111) says "at daily and minute granularity" without naming the strings. `lock_key` hashes the literal `symbol|granularity` text (locking.py:52–76). The daemon locks under `str(CycleGranularity.DAILY)` = `"daily"` (daily.py:52; state.py:38) and under `"minute"` (minute.py:943, 1100). The `Granularity` enum uses `"1d"` and similar values (constants.py:1229–1236). A move that takes the enum's values never collides with the daemon, so it can rewrite bars the daily pass is writing. Name `"daily"` and `"minute"` in the task. The 5.2 lock-held test should take the lock through the daemon's own `advisory_lock`, so a wrong string fails the test rather than passing it.

### [CONCERN] Migration 070 freezes the rollup view list, so a later constant edit cannot reach the installed function

Task 3.1 (L79) renders the view list from `SYMBOL_KEYED_ROLLUP_VIEWS` when the migration is built. Once 070 has run, the list is fixed in the database. A later change to the constant (a new rollup or coverage view) does not reach the installed function, and the function skips that view. The 2.2 inventory test (L70) compares the constant against the database, so it still passes. Add a test that compares the installed function's view list with the constant, for example through `pg_get_functiondef`, or have the function read the list from a table. Say which in 3.2.

### [CONCERN] The bulk-path parse failure is swallowed into an empty list, which the new `delisted_date` write would read as "EODHD returned nothing"

Task 8.3 (L171) says the bulk site must not write when the bulk response fails to parse. The current code sets `all_bars = []` in the `except` (daily.py:646–652). Every symbol then gets `sym_bars == []` and outcome `EMPTY` (lines 685–687). Once 8.3 adds the empty-bars call, a parse failure writes `delisted_date` = last stored bar for every delisted row. The task does not point to these lines or say to carry a parse-success flag to the call site at lines 698–701. Task 8.4 (L174) needs a case that makes the bulk parse fail.

### [CONCERN] The CLI apply's run record is not specified, so the first production run may leave the daily gate closed

Task 10.1 (L195) requires the run record to come through a `PassRunRecorder` passed in by the caller. Task 12.1 (L225–226) does not say the CLI passes one. The daily pass's first-run gate opens only on a COMPLETE `symbols` run (task 10.2 L200; design D1 at design L140). If the CLI apply writes no row, the gate never opens and the health check stays FAIL. The existing helper is `pass_run_recorder(settings)` (_pass_run.py:63). Name it in 12.1. Test 12.3 should check that apply writes a `symbols` row and dry run does not.

### [CONCERN] "Holds and releases the daily timer" would act on the Kalshi timer

Task 15.1 (L260) says to follow `cutover_175` with `cutover_common.py`. `hold_timer` and `release_timer` act only on `PASS_TIMER`, which is `mt-kalshi-pass.timer` (cutover_common.py:33, 150–167). `wait_for_pass_to_end` waits on the Kalshi unit (116–119). The design's walkthrough says "holds and releases the timers" (design L396), in the plural, and both `mt-daily-pass.timer` and `mt-minute-pass.timer` exist. Name a parameterized helper that takes the unit, and name both timers.

### [CONCERN] Task 10.1 is too large, and its module will exceed the 300-line rule

Task 10.1 (L189–196) combines the run path, guard, outcome mapping, pending semantics, recorder and report return in one effort-4 task. Task 10.2 (L197–200) adds the run lock, dry run, deadline and daily-pass entry. Both write to `symbol_list_update.py` (design L111). The working-notes limit is about 300 lines (L46–47). Split the guard and outcome mapping into their own module, and split the run lock and daily entry into another, and say so in the task.

### [CONCERN] Refused tickers have no end state and no health visibility

Refused tickers stay refused every run. Their twins are never inserted, the run does not become INCOMPLETE (design D2, design L163), and the health check (13.1, L236) has no FAIL for them. The design excludes a force command (design L82). The only way to end the state is a manual change to the database or code, and the task does not say so. Decide whether refused tickers appear as an INFO row in `gather`, and name the manual procedure. Test 10.5 (L207) only checks that they are reported again.

### [CONCERN] `--only-finnhub` will print four permanent zeros after the change

Task 14.1 (L247) renames `non_us_dropped` in the summary key list. It keeps `inserted`, `updated`, `unchanged` and `orphans_deleted`, which only the deleted EODHD path sets (data.py:654–659; rebuild.py:320–326, 390–392, 409). `summary.get(key, 0)` then prints zeros for a step that no longer exists, which is the silent-zero problem the task's own note warns about. Remove those keys from the summary and the table.

### [NOTE] The constant-derivation condition in 2.1 is false as written

Task 2.1 (L64) says to derive `OHLCV_CAGG_VIEWS` from the granularity map "if it gives the same seven names in the same order". The map has nine entries, including `M1 → minute_ohlcv` and `D1 → daily_ohlcv`, which are not continuous aggregates. The condition does not hold, so the reader will re-spell the names. Either name the seven explicitly or say to filter the map.

### [NOTE] Module ownership is ambiguous between tasks 4.2 and 5.1

Task 4.2 (L102) says `data/universe/move_history.py` is "created here". Task 5.1 (L109) describes the same file as new. Task 4.2 is also a one-function task whose test is 4.3, so it could merge into 4.1 or 4.3. Pick one owner for the module.

### [NOTE] The task order departs from the design's Risk Assessment, and the design is not updated

The design's Risk Assessment names the `move_history` test as the first implementation task (design L487). Task L39 reorders the work and says the task "refines" the design, but the design text is unchanged. Update the design's Risk Assessment to match.

### [NOTE] Task 8.3 makes a live daily-pass change before the update runs, which contradicts D1's "a release that is merely installed changes nothing"

Design D1 says a release that is merely installed changes nothing (design L140). Task 8.3 changes the daily fetch in the same release, so the change is live from install, before the cutover's dry run. The behavior matches `populate-delisted-dates`, so the impact is small, but the claim is wrong. Either gate 8.3 on the first run or restate D1.

### [NOTE] Steady-state runs set `delisted_date` from stored bars without the per-symbol final fetch the design describes

Design D5 says the daily pass "makes its final fetch" for a row in EODHD's delisted list (design L252). Steady-state mode routes every row through the bulk response and makes no per-symbol call (daily.py:661–702), so the final fetch happens only in backfill mode. Task 8.3 sets `delisted_date` from stored bars on the first bulk cycle. This may be intended, but say which mode runs it.

### [NOTE] Cutover step 3 does not require the apply to end COMPLETE

Step 3 compares the apply's counts line with the dry run's, but not its outcome. An INCOMPLETE first run leaves the daily gate closed (design L140). The health check then fails at step 9, so the cutover stops there. Name the COMPLETE requirement at step 3 so the failure appears where it happened.

### [NOTE] The cutover has no production check that ANT_old's values match the pre-run values

Design success criterion (design L371) requires "the same values stored under ANT before the run". The cutover checks the date range and rollup-versus-1d counts, not values. Tests 5.2 and 5.4 cover equality, so the risk is low. Capture a pre-run count and sum for ANT in the cutover to make the production check complete. Walkthrough step 10 (the removed command on production) is also not in the cutover; test 14.2 covers it.

### [NOTE] The mechanical item in 13.2 names pins that do not exist

I found no test under `test/` that pins the number of health checks (no `len(checks) ==` matches). Name the tests the item refers to, or drop it. The two breaking tests above are the real health-check impacts.

### [NOTE] README and API reference text is stale beyond what 15.3 names

Task 15.3 (L269) replaces only the "First-time universe build" block. README.md:115 still says the EODHD key is for "universe rebuild". README.md:251 keeps a `populate-delisted-dates` step after the block. `docs/api/reference.md:695` says the registry is "rebuilt after migration 065". Update these in 15.3.

### [NOTE] The app role keeps `DELETE` on `instruments` at the database level

The provisioning script grants INSERT, UPDATE and DELETE on `instruments` to the application role (grant at line 239, list entry at 249). The design's "never delete" holds in code only (criterion design L377; test 14.2 scans `src/`). Task 14 does not mention revoking the grant. Decide whether to revoke it.

### [NOTE] `instruments.symbol` is not unique, so the symbol-keyed diff can silently drop duplicates

The only index is non-unique (minute.py:1155–1156), and `canonical_id` is the unique key. Task 6.2 (L134) matches rows by `symbol`. A dictionary keyed by symbol would silently keep one of two rows with the same symbol. Have the diff raise on duplicate symbols.

### [NOTE] Several specified behaviors have no test

- 3.1 (L81) says the function raises when a listed view does not exist. No test in 3.2 (L88–91) checks this.
- 8.1 (L166) says empty lists issue no statement. Test 8.2 (L169) does not check it.
- 12.1 (L226) sets the exit codes 0, 1 and 2. Test 12.3 (L230–231) checks only exit 2 and the caggs cases.

### [NOTE] The fixture capture in 6.1 needs live EODHD access, and the task does not say where the key comes from

Capturing the real list rows requires `MT_EODHD_API_KEY` and network access. Say where the key comes from, or allow a fixture recorded earlier to stand in.

### [PASS] Migration count pin and the `test_chain_ends_at_069` pin match task 3.1

`assert len(MIGRATIONS) == 72` is at line 248, and `test_chain_ends_at_069` is at line 1327. Task 3.1 (L84) names both correctly.

### [PASS] The table inventory lists match the symbol-bearing tables

The primary-database tables with a `symbol` column are `minute_ohlcv`, `daily_ohlcv`, `instruments`, `data_gaps`, `acquisition_state`, `splits`, `dividends` and `universe_members`. `coverage_gaps` was dropped in 020, and `provider_symbol_mapping` uses `provider_symbol`. The two coverage caggs group by `symbol` (minute.py:2288, 2303). The 064 swap renames the `_next` views into place, so task 2.2's list is complete.

### [PASS] The existing-code claims the tasks rely on are accurate

Checked and matching the tasks: `OHLCV_CAGG_VIEWS` is defined here, with `health.py:186` as its only user; the lock keys (task 2.1); `APP_ROLE` (kalshi.py:50); `try_advisory_lock` and the single-lock assertion (locking.py:151, 29); `PassRunOutcome` values (pass_runs.py:58–79); `latest_ended` (pass_runs.py:289); `QUOTA_BUCKET_VAR` and `populate-delisted-dates` setting its bucket (data.py:837–838); the removal list for `non_us_dropped` and the orphan delete (rebuild.py:100, 277); and the API's `active` derived from `NOT delisted_at_eodhd` (routes/symbols.py:48).

### [PASS] The runner's daily hook sits inside the quota bucket's scope

`QUOTA_BUCKET_VAR` is set for the whole loop (runner.py:501). The daily-cycle block that the hook precedes runs inside it (811–815), so the update's EODHD calls will find their bucket.

### Run Digest

- Response length: 36515 chars
- Response is newline-free: no
- Tool calls made: 144
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 145
- Tokens — prompt / cached / cache write / completion / reasoning: 16115340 / 15772550 / 342636 / 193493 / not computed
- Duration: 880.4 s
- Cost: $1.48 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 27
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 27
- Finding-shaped matches — surviving validation: 27

## Resolution

- [concern] `_readers` integration test: 13.2 names `_readers` in `test/integration/test_cagg_repair_target_next.py` as a mechanical update; it patches the `symbol list` check out, since its database stops at 062 and has no `rollup_refresh_pending`.
- [concern] Unit test calling the real `gather` with a mock connection: 13.2 says the check reads through the `conn` `gather` is given, and names `test_gather_produces_a_session_mass_check_and_no_quota_check` as a mechanical update that patches the new read.
- [concern] Lock granularity strings: 5.1 names the daemon's strings, `str(CycleGranularity.DAILY)` (`"daily"`) and `"minute"`, and forbids the `Granularity` values. 5.2 takes the held lock through the daemon's own `advisory_lock`, so a wrong string fails the test.
- [concern] Migration 070 freezes the view list: 3.2 adds a test that the installed function's view list (`pg_get_functiondef`) equals `SYMBOL_KEYED_ROLLUP_VIEWS`, so a constant edit fails until a new migration re-creates the function.
- [concern] Bulk parse failure read as "no bars": 8.3 points at the steady-state `response.json()` `except` that sets `all_bars = []` and says to carry a parse-succeeded flag to the `if sym_bars:` call site. 8.4 already has the bulk parse-failure case.
- [concern] CLI apply's run record: 12.1 says apply passes the recorder from `pass_run_recorder(settings)` and dry run passes none. 12.3 checks that apply writes a `symbols` row and dry run does not.
- [concern] Timer helper acts on Kalshi only: 15.1 uses `hold_timers`/`release_timers` from `scripts/upgrade_production.py`, as cutover_301 and cutover_303 do. They hold every acquisition timer, including `mt-daily-pass.timer` and `mt-minute-pass.timer`. It also says `cutover_common.hold_timer` acts only on the Kalshi timer.
- [concern] 10.1 too large, module over 300 lines: the guard and outcome mapping move to `data/universe/symbol_list_outcome.py` (10.1), and the run lock and `run_for_daily_pass` to `data/universe/symbol_list_daily.py` (10.2).
- [concern] Refused tickers have no end state or visibility: 13.1 names refused tickers in the `symbol list` line (OK or FAIL), and 13.2 adds a case. The end state is deferred to issue #89, which 13.1 links; this slice excludes a force command by design (D2, Technical Scope).
- [concern] `--only-finnhub` permanent zeros: 14.1 removes `inserted`, `updated`, `unchanged`, `orphans_deleted`, `would_process` and `type_counts` from the summary, the CLI table and the dry-run line. 14.2 checks the output shows none of them.
- [note] 2.1 derivation condition false: corrected. 2.1 now derives the seven views from `GRANULARITY_SOURCE` without its `M1` and `D1` raw-table entries.
- [note] Module ownership between 4.2 and 5.1: no change. 4.2 creates `move_history.py`, and 5.1 adds to it without calling it new.
- [note] Task order versus the design's Risk Assessment: no change. The task file states the refinement; editing the design is outside this step.
- [note] 8.3 is live before the update runs: no change. It is a NOTE asking for added material, and the write uses the D5 definition.
- [note] Steady-state runs set `delisted_date` without a per-symbol final fetch: no change (a NOTE asking for added material).
- [note] Cutover step 3 does not require COMPLETE: no change (added material). Health at step 9 still stops the cutover.
- [note] No production value check for ANT_old: no change (added material). 5.2 and 5.4 test value equality.
- [note] 13.2 names pins that do not exist: removed. The line now names the two real affected tests (see the first two findings).
- [note] README and API reference stale beyond 15.3: no change (added material).
- [note] App role keeps `DELETE` on `instruments`: no change (added material). Rejected for this slice: the role grant is shared provisioning, and the no-delete rule is enforced in code by the 14.2 scan.
- [note] `instruments.symbol` not unique: no change (added material).
- [note] Several behaviors have no test: no change (added material).
- [note] 6.1 fixture key source: no change (added material).
- [pass] Migration count pin and `test_chain_ends_at_069` pin: no change.
- [pass] Table inventory lists: no change.
- [pass] Existing-code claims: no change.
- [pass] Runner's daily hook inside the quota bucket's scope: no change.
