---
docType: review
layer: project
reviewType: tasks
slice: minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: 6677093657f470efc1a6fa1f5db8958cd7f9da73
reviewedBlob: 3a0fee9a502d613bd8b87d33e55730e256f9d6bb
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md"
    chars: 31026
    sha256: 7d043c95d807c63c53b4b79c6023177f21d9a77d11d659f5631861d01ff8e0cc
    whole: true
  - key: against
    path: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md"
    chars: 25942
    sha256: 8cdd5ce2baef6952a5df49e470f2499a6bcfecb5aa4252df013f1736c55fc1b3
    whole: true
filesRead:
  - "src/manta_trading/data/quality/restore_metadata.py"
  - "scripts/cutover_172_eligible_rollups.py"
  - "scripts/cutover_172_build.py"
  - "src/manta_trading/cli/commands/data.py"
  - "docs/api/reference.md"
  - "docs/api/agents.md"
  - "src/manta_trading/data/gaps/minute_coverage.py"
  - "src/manta_trading/data/gaps/update_data_gaps.py"
  - "src/manta_trading/data/gaps/calendar_reconcile.py"
  - "src/manta_trading/market/timescale_minute_db.py"
  - "src/manta_trading/data/acquisition/daemon/minute.py"
  - "test/integration/test_policy_advances_head.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/market/schema/eligible_rollups_sql.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/market/maintenance/cagg_repair.py"
  - "test/unit/test_schema_migrations.py"
  - "test/integration/data/test_drill_228_bookkeeping_pins.py"
  - "test/conftest.py"
  - "test/load/conftest.py"
  - "test/integration/coverage_fixtures.py"
  - "scripts/cutover_common.py"
  - "src/manta_trading/market/maintenance/rechunk.py"
  - "src/manta_trading/data/universe/reused_tickers.py"
  - "test/integration/test_api_docs_examples.py"
  - "src/manta_trading/cli/commands/health_minute_volume.py"
searches:
  - "list_files {scripts/cutover_17*.py,scripts/cutover_common.py,scripts/measure_off_tape_sweep_chunk.py,scripts/check_api_docs.py,src/manta_trading/market/schema/migrations/minute.py,src/manta_trading/market/timescale_minute_db.py,data/acquisition/daemon/minute.py,data/universe/symbol_list_diff.py,data/gaps/calen\u2026 in /home/manta/source/repos/manta/trading-data"
  - "list_files {test/conftest.py,test/unit/test_cutover_176.py,test/unit/test_schema_migrations.py,test/unit/test_minute.py,test/integration/test_migration_062_off_tape.py,test/integration/test_migration_063_eligible_rollups_next.py,test/integration/test_cagg_repair_target_next.py,test/integration/test_off_tape_ma\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep INSERT INTO +minute_ohlcv|COPY minute_ohlcv|write_minute_data_bulk\\(|_insert_minute_bars\\( in /home/manta/source/repos/manta/trading-data"
  - "grep INSERT INTO +minute_ohlcv|COPY minute_ohlcv|write_minute_data_bulk|_insert_minute_bars|minute_ohlcv in /home/manta/source/repos/manta/trading-data/test_timescale_performance_demo.py"
  - "grep minute_ohlcv|write_minute_data_bulk in /home/manta/source/repos/manta/trading-data/sql/final_working.sql"
  - "grep write_minute_data_bulk|_insert_minute_bars|INSERT INTO minute_ohlcv in /home/manta/source/repos/manta/trading-data/docs/api/foundation_usage_examples.md"
  - "grep def (read_session_windows|read_symbol_volumes|judge_session_volume|describe_verdict|open_read_only|move_history|compute_missing_minute_sessions|update_data_gaps|fetch_status_rows_with_freshness|fetch_all_health_counts_with_freshness|summarise_flag|_rewrite|symbol_is_twin|is_twin)\\b|^(class RestoreRe\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep ^(def |class |[A-Z_]+\\s*(:|=))|BUILD_ORDER|headroom|_next|assume.headroom in /home/manta/source/repos/manta/trading-data/scripts/cutover_172_build.py"
  - "grep def |except|class |Step\\(|finally|raise SystemExit|return 1|BuildRefused|RestoreRefused in /home/manta/source/repos/manta/trading-data/scripts/cutover_172_eligible_rollups.py"
  - "grep ^def |^class |^[A-Z_]+\\s*[:=] in /home/manta/source/repos/manta/trading-data/scripts/cutover_common.py"
  - "grep def resolve_cagg_jobs|proc_name|policy_refresh|policy_compression|hypertable_name|cagg_name|view_name in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep \"--target\"|--target|default=|\\\"current\\\"|\\\"next\\\"|--order|assume.headroom|exit\\(2\\)|return 2|_PARITY|exit 2|exit 1|return 1|--verify|repair-coverage|rebuild-coverage in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
  - "grep def resolve_cagg_jobs|class CaggJob|proc_name|policy_compression|hypertable_name in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def resolve_cagg_jobs in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep _TARGET_HELP|class CaggTarget|CURRENT = |NEXT = |def target_view_name in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^PROC_COLUMNSTORE|^PROC_REFRESH|PROC_COLUMNSTORE\\s*=|PROC_REFRESH\\s*= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^(def |class )|^[A-Z_]+\\s*[:=]|symbol|provider in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/symbol_list_diff.py"
  - "grep MinuteProviderName|class MinuteProviderName in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep (def |^[A-Z_]+\\s*[:=]|GROWTH-ANOMALY|BACKUP-STALE|growth) in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health_backup.py"
  - "list_files {**/test_minute.py,test/instrument_support/seed.py,test/performance/*.py,test/unit/test_cutover_179*.py,test/integration/test_minute_restore*.py,**/cutover_179*.py} in /home/manta/source/repos/manta/trading-data"
  - "grep HELD_TIMERS|HELD_PASSES|mt-daily-pass|mt-minute-pass|mt-kalshi-pass|MIGRATION_ID|MIGRATION_TRACK|\\b300\\b|headroom in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep _COLUMNS|psycopg\\.sql|sql\\.SQL|COPY|provider|def main|def _copy in /home/manta/source/repos/manta/trading-data/scripts/measure_off_tape_sweep_chunk.py"
  - "grep def _throwaway_database|def second_migrated_tick_db|def migrated_db|DATABASE_FIXTURES|restore_source|def _load|DATABASE_FIXTURES = frozenset in /home/manta/source/repos/manta/trading-data/test"
  - "grep not established in /home/manta/source/repos/manta/trading-data/docs/api"
  - "grep Minute bar provider \\(slice 179\\)|Scope amendment|slice 179|179 in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture"
  - "grep MT_MINUTE_PROVIDER|^## Unreleased|^## \\[Unreleased\\]|Unreleased in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/**/*{100,runbook,Runbook}* in /home/manta/source/repos/manta/trading-data"
  - "grep def _update_acquisition_state|UPDATE acquisition_state|INSERT INTO acquisition_state|last_attempt_ts|last_attempt_outcome in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/update_data_gaps.py"
  - "grep MINUTE_MIGRATIONS|\"07[0-9]_|\"072|\"071|\"063_|id=\"07 in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep test_chain_ends_at_072|== 75|len\\(.*MINUTE_MIGRATIONS|75|072 in /home/manta/source/repos/manta/trading-data/test/unit/test_schema_migrations.py"
  - "grep def write_minute_data_bulk|except|return False|return True|INSERT INTO|COPY|CREATE TEMP|staging|def _|def |provider in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/timescale_minute_db.py"
  - "grep _insert_minute_bars|write_minute_data_bulk|def _do_minute_symbol|minute_provider|provider in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/minute.py"
  - "grep _insert_minute_bars|write_minute_data_bulk\\(|minute_provider|_do_minute_symbol\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep INSERT INTO +minute_ohlcv|COPY minute_ohlcv|write_minute_data_bulk\\(|_insert_minute_bars\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep write_minute_data_bulk\\(|_insert_minute_bars\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep INSERT INTO +minute_ohlcv|COPY minute_ohlcv in /home/manta/source/repos/manta/trading-data/test"
  - "grep INSERT INTO \\{|INSERT INTO \\{\\w+\\}|INSERT INTO %s|MINUTE_OHLCV_TABLE|sql\\.Identifier\\(MINUTE|f\"INSERT|f'INSERT|sql\\.Identifier\\(table|minute_table|ohlcv_table in /home/manta/source/repos/manta/trading-data/test"
  - "grep ^def |^async def |^class  in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/minute.py"
  - "grep ^\\s*(TABLE|DAILY_TABLE|_TABLE)\\s*[:=]|^\\s*(TABLE|_TABLE)\\s*=|import.*TABLE|TABLE =  in /home/manta/source/repos/manta/trading-data/test/integration"
  - "grep ADD COLUMN|CREATE TABLE IF NOT EXISTS minute_ohlcv|CREATE TABLE minute_ohlcv|ALTER TABLE minute_ohlcv|minute_ohlcv \\(|ALTER COLUMN .* (SET|DROP)|REFERENCES instruments|FOREIGN KEY in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep testpaths|python_files|\\[tool.pytest in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "grep minute_coverage in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep last_bucket|CREATE MATERIALIZED VIEW .*minute_coverage|minute_coverage AS|minute_coverage_ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep SATS|NINE_old|BCOM_old|SATS_old in /home/manta/source/repos/manta/trading-data/project-documents/user"
  - "grep COVERAGE_SOURCE_TABLE|CONTENT_EDGE_COLUMN|def _max_probe|CAGG_FRESHNESS_PROBE|statement_timeout in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/maintenance/status_coverage.py"
  - "grep COVERAGE_SOURCE_TABLE\\s*[:=]|CONTENT_EDGE_COLUMN\\s*[:=]|COVERAGE_SOURCE_TABLE:  in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep BACKUP_GROWTH_FLAG\\s*[:=]|BACKUP_STALE_FLAG\\s*[:=]|BACKUP-STALE|GROWTH-ANOMALY in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def _insert_bars|daily_ohlcv|def _insert|INSERT INTO|MINUTE_OHLCV_TABLE|minute_ohlcv in /home/manta/source/repos/manta/trading-data/test/integration/coverage_fixtures.py"
  - "grep def _insert|INSERT INTO|minute_ohlcv|MINUTE_OHLCV_TABLE|def  in /home/manta/source/repos/manta/trading-data/test/minute_volume_support.py"
  - "grep ^def _load|importlib|spec_from_file_location in /home/manta/source/repos/manta/trading-data/test/unit/test_cutover_176.py"
  - "grep 173|rollup swap|Rollup swap|^## |^#  in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks/100-production-operations.md"
  - "grep 072_pass_kind_symbols|MINUTE_MIGRATIONS\\[-1\\]|len\\(MINUTE_MIGRATIONS\\) ==|len\\(MIGRATIONS\\) ==|== 75\\b|\"off_tape\"|'off_tape'|off_tape\\s*,\\s*created_at|information_schema\\.columns in /home/manta/source/repos/manta/trading-data/test"
  - "grep class FetchStatus|PROVIDER_HOLE\\s*=|RETRY_EXHAUSTED\\s*=|FAILED_RETRYABLE\\s*=|UNKNOWN\\s*= in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality/fetch_status.py"
  - "grep INSERT INTO \\{|INSERT INTO %s|INSERT INTO \\\" *\\+|sql\\.Identifier\\(MINUTE|MINUTE_OHLCV_TABLE\\}|INSERT INTO .*SELECT \\*|CREATE TABLE .* AS SELECT \\* FROM minute|COPY \\{ in /home/manta/source/repos/manta/trading-data"
  - "grep _rechunk_stage|CREATE TABLE|LIKE |SELECT \\*|minute_ohlcv|def |MINUTE|tbl\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/rechunk.py"
  - "list_files test/load/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep 7\\.8|scan slice 167|status.*nfr|data status|fetch_status_rows_with_freshness|fetch_all_health_counts in /home/manta/source/repos/manta/trading-data/test/load"
  - "grep ^import cutover|^from cutover|^import build|cutover_172_build|cutover_172_eligible_rollups|sys\\.path|cutover_common in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep MINUTE_MIGRATIONS|072_|test_chain_ends_at_072|073 in /home/manta/source/repos/manta/trading-data"
  - "grep def write_minute_data_bulk|def _insert_minute_bars|^_COLUMNS|_COLUMNS =|def _do_minute_symbol in /home/manta/source/repos/manta/trading-data"
  - "grep def second_migrated_tick_db|def _throwaway_database|DATABASE_FIXTURES|def migrated_db in /home/manta/source/repos/manta/trading-data/test"
  - "grep class BuildRefused|def jobs|def set_scheduled|REPAIR_RUN_ORDER|GRANULARITY_SOURCE|BUILD_ORDER|def headroom_gb|headroom_gb\\s*=|def json_list|MINUTE_OHLCV_TABLE\\s*=|MINUTE_OHLCV_CHUNK_INTERVAL\\s*=|def free_space|def measure_free in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep MINUTE_MIGRATIONS|MINUTE_OHLCV_TABLE|MINUTE_OHLCV_CHUNK_INTERVAL|LATE_BAR_GRACE_PERIOD|CAGG_FRESHNESS_PROBE_STATEMENT_TIMEOUT in /home/manta/source/repos/manta/trading-data/src"
  - "grep test_chain_ends|len\\(MINUTE_MIGRATIONS\\)|== 75|== 74|chain_ends in /home/manta/source/repos/manta/trading-data/test"
  - "grep \"id\": \"|^    \\{$|\"id\": in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep class MinuteProviderName|EODHD\\s*=|minute_provider|MT_MINUTE_PROVIDER in /home/manta/source/repos/manta/trading-data/src"
  - "grep \"072_pass_kind_symbols\"|\"071_rollup_refresh_pending\"|\"062_minute_ohlcv_off_tape\"|\"062_ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep write_minute_data_bulk|_insert_minute_bars\\b in /home/manta/source/repos/manta/trading-data"
  - "grep _COLUMNS in /home/manta/source/repos/manta/trading-data/scripts/measure_off_tape_sweep_chunk.py"
  - "grep class TimescaleMinuteDataDB in /home/manta/source/repos/manta/trading-data/src"
  - "grep write_minute_data_bulk\\(|_insert_minute_bars\\( in /home/manta/source/repos/manta/trading-data"
  - "grep write_minute_data_bulk|write_data|minute_db|TimescaleMinuteDataDB in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/historical_minute/processor.py"
  - "grep settings|^from|^import in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/minute.py"
  - "grep SELECT \\*[^;]{0,80}minute_ohlcv|minute_ohlcv\\s*\\(|COPY minute_ohlcv\\s+(FROM|TO)|INSERT INTO \\{?[A-Za-z_.]*MINUTE_OHLCV_TABLE\\}?\\s+VALUES|INSERT INTO minute_ohlcv\\s+VALUES|INSERT INTO minute_ohlcv\\s*$ in /home/manta/source/repos/manta/trading-data"
  - "grep INSERT INTO minute_ohlcv|INSERT INTO \\{[A-Z_]*\\}|COPY minute_ohlcv|COPY \\{ in /home/manta/source/repos/manta/trading-data"
  - "grep INSERT INTO \\{|COPY \\{|INSERT INTO \\{table|INSERT INTO \\{tbl|INSERT INTO \\{MINUTE|INSERT INTO \\{[a-z_]*\\} in /home/manta/source/repos/manta/trading-data/test"
  - "grep def _insert_bars|def insert_bars|def _write_bars|def write_bars|def _seed_bars|MINUTE_OHLCV_TABLE|minute_ohlcv_table in /home/manta/source/repos/manta/trading-data/test"
  - "grep ^(TABLE|_TABLE|DAILY_TABLE|BAR_TABLE)\\s*[:=]|^\\s+(TABLE|_TABLE)\\s*[:=]|table: str|def _insert_bars|def _seed in /home/manta/source/repos/manta/trading-data/test"
  - "grep INSERT INTO +minute_ohlcv|COPY minute_ohlcv|write_minute_data_bulk\\(|_insert_minute_bars\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep ^def |^async def  in /home/manta/source/repos/manta/trading-data/test/load/conftest.py"
  - "grep INSERT|COPY|copy\\(|INTO|\\.execute\\(f\"|create_chunk|LIKE in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality/off_tape_store.py"
  - "grep minute_ohlcv|MINUTE_OHLCV_TABLE in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/rechunk.py"
  - "grep MINUTE_COVERAGE_VIEW\\s*[:=]|CREATE MATERIALIZED VIEW .*minute_coverage|minute_coverage\\s*\\(|GROUP BY|symbol.*instrument_id|instrument_id.*symbol in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep minute_coverage in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps"
  - "grep MINUTE_COVERAGE_VIEW|minute_coverage_view|\"minute_coverage\"|minute_coverage AS|last_bucket|first_bucket in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def compute_missing_minute_sessions|def update_data_gaps|def _rewrite|precomputed_ranges|def move_history|pg_advisory|advisory_lock\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def _delete_intersecting|def _fetch_prior_rows|def _reset_terminal_rows in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps"
  - "grep last_attempt_ts|last_attempt_outcome|UPDATE acquisition_state|INSERT INTO acquisition_state in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/update_data_gaps.py"
  - "grep ^class Context|^class Step|^def run_steps|^def _connect|^def _maintenance_url|^def _installed_commit|^def wait_for_serve|^def preflight|^def verify_migrate_target|^def main|^def _run|BuildRefused|except .*BuildRefused|timer|TIMER in /home/manta/source/repos/manta/trading-data/scripts"
  - "list_files scripts/cutover_*.py in /home/manta/source/repos/manta/trading-data"
  - "grep def preflight|def verify_migrate_target|def wait_for_serve|def unit_active|def wait_for_unit_to_end|def headroom|def free_gb|def json_list|RELEASE_STEPS\\s*[:=]|BUILD_STEPS\\s*[:=]|MIGRATION_ID|def install|def migrate|def serve|def start_log|def say|def out\\(|def run\\(|SERVICE_USER\\s*=|INSTALL_DIR\\s*=\u2026 in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep mt-daily-pass|mt-kalshi-pass|mt-minute-pass|TIMERS?\\s*= in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep def resolve_cagg_jobs|proc_name|policy_compression|policy_refresh|hypertable_name|materialization_hypertable in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance"
  - "grep assume-headroom-gb|newest-first|\"--family\"|--verify|repair-coverage|rebuild-coverage|\"--json\"|--granularity|exit\\w*\\s*=\\s*[0-2]|return [0-3]$|sys.exit\\(2\\)|EXIT_ in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
  - "grep def fetch_status_rows_with_freshness|def fetch_all_health_counts_with_freshness|def summarise_flag|def read_session_windows|def read_symbol_volumes|def judge_session_volume|def describe_verdict|def open_read_only|_old\\w*|def is_twin|def .*twin|def .*old_symbol|def .*split in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files **/symbol_list_diff.py in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^def |^class |^[A-Z_]+\\s*[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/reused_tickers.py"
  - "grep first_data_date|delisted_date|eodhd_type|delisted_at_eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep INDEX in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/minute_coverage.py"
  - "grep coverage_index|build_minute_coverage_index\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/minute_coverage.py"
  - "grep INSERT INTO +minute_ohlcv|COPY minute_ohlcv in /home/manta/source/repos/manta/trading-data/test"
  - "grep INSERT INTO +minute_ohlcv|COPY minute_ohlcv|write_minute_data_bulk\\(|_insert_minute_bars\\( in /home/manta/source/repos/manta/trading-data/test/load/conftest.py"
  - "grep not established in /home/manta/source/repos/manta/trading-data"
  - "grep reference\\.md|agents\\.md|api/reference|docs/api in /home/manta/source/repos/manta/trading-data/test"
  - "list_files project-documents/user/architecture/140* in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/**/*runbook*100* in /home/manta/source/repos/manta/trading-data"
  - "grep Minute bar provider \\(slice 179\\)|Scope amendment|MT_MINUTE_PROVIDER|^## \\[?Unreleased|^## Unreleased in /home/manta/source/repos/manta/trading-data"
  - "list_files **/*runbook* in /home/manta/source/repos/manta/trading-data"
  - "grep (?i)scope amendment|slice 179 in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture"
  - "grep (?i)runbook[ -]?(100|310)\\b in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/user/runbooks/100* in /home/manta/source/repos/manta/trading-data"
  - "grep mt-minute-pass|minute timer|backup|basebackup|5499|restore-20261213 in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks"
  - "grep glob\\(|iterdir|rglob|CHANGELOG|cutover_\\*|scripts/\\*|\\\"scripts\\\" in /home/manta/source/repos/manta/trading-data/test"
  - "grep def _load|spec_from_file_location|import_module|sys.modules in /home/manta/source/repos/manta/trading-data/test/unit/test_cutover_176.py"
  - "grep GROWTH-ANOMALY|BACKUP-STALE|def summarise_flag|GiB a day|5 GiB|growth in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health_backup.py"
  - "grep information_schema\\.columns|pg_attribute|column_name|attnum|len\\(cols|expected_columns|COLUMNS\\s*= in /home/manta/source/repos/manta/trading-data/test"
  - "grep created_at|off_tape\\s+(smallint|SMALLINT|INT|integer|BOOLEAN)|ADD COLUMN IF NOT EXISTS (off_tape|created_at|instrument_id)|instrument_id\\s+(BIGINT|INTEGER|bigint) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep staging_minute_ohlcv|_minute_stage|ON CONFLICT \\(symbol, time\\)|assert_called_once_with|assert_called_with|call_args|_insert_minute_bars in /home/manta/source/repos/manta/trading-data/test/unit"
  - "grep staging_minute_ohlcv|INSERT INTO minute_ohlcv|COPY minute_ohlcv|_COLUMNS in /home/manta/source/repos/manta/trading-data/test"
  - "grep REPAIR_RUN_ORDER\\s*[:=]|REPAIR_RUN_ORDER: |MINUTE_CAGG_GRANULARITIES\\s*[:=]|def next_rollup_view in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep @router\\.get\\(\\s*\"/bars|\"/bars/\\{|granularity: |def get_bars|minute-volume|\"--from\"|--from in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep cutover_176|cutover_179|hold|symbol_list|TODO|NOT_IMPLEMENTED in /home/manta/source/repos/manta/trading-data/test/unit/test_cutover_176.py"
  - "grep minute.volume|minute_volume|\"--from\"|@router\\.get\\(\\s*$|@router\\.get\\(\"/bars|/bars/\\{symbol\\} in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep \\b300\\b|headroom|_BYTES_PER_GB\\s*=|SERVE_READY_SECONDS\\s*=|SERVE_URL\\s*= in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep def require_sweep_complete in /home/manta/source/repos/manta/trading-data/scripts/cutover_172_build.py"
  - "list_files test/**/test_{coverage_parity,coverage_repair,minute_volume_query,migration_062_off_tape,migration_063_eligible_rollups_next,cagg_repair_target_next,off_tape_marking}.py in /home/manta/source/repos/manta/trading-data"
  - "list_files {scripts/check_api_docs.py,test/unit/test_cutover_176.py,test_timescale_performance_demo.py,project-documents/user/notes/*.md} in /home/manta/source/repos/manta/trading-data"
turns: 187
promptTokens: 14444527
cachedTokens: 13942579
cacheWriteTokens: 501770
completionTokens: 346006
durationSeconds: 1386.2
costUsd: 1.7178
runId: run-20261226-p5-78adb55a
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "Task 8's `finally` writes a report that Task 11 defines"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:211"
  - id: F002
    severity: concern
    category: proportionality
    summary: "Task 8 is too large for one task"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:198-223"
  - id: F003
    severity: concern
    category: missed-caller
    summary: "Task 2 misses a caller outside `test/`"
    location: "test_timescale_performance_demo.py:66"
  - id: F004
    severity: concern
    category: wrong-claim
    summary: "Task 8's 300 GB pointer names a function with no threshold"
    location: "scripts/cutover_172_build.py:98"
  - id: F005
    severity: concern
    category: verification-gap
    summary: "Gap rows after the cutoff are never checked on production"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:401"
  - id: F006
    severity: concern
    category: commit-cadence
    summary: "Commit markers sit after 14 of 16 tasks, and two commits hold only notes"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:282"
  - id: F007
    severity: concern
    category: naming
    summary: "`RestoreRefused` already exists under that name"
    location: "src/manta_trading/data/quality/restore_metadata.py:218"
  - id: F008
    severity: concern
    category: reuse-hazard
    summary: "Tasks 8 and 9 point at 172 helpers that hard-code `_next`"
    location: "scripts/cutover_172_eligible_rollups.py:203"
  - id: F009
    severity: concern
    category: docs-content
    summary: "Task 13 gives contradictory closing-volume advice"
    location: "docs/api/agents.md:160-161"
  - id: F010
    severity: concern
    category: coverage-gap
    summary: "Task 13 leaves out D7's third point"
    location: "docs/api/reference.md:531-532"
  - id: F011
    severity: concern
    category: test-coverage
    summary: "One listed test case is only half covered"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:174"
  - id: F012
    severity: concern
    category: test-impact
    summary: "Task 2 names the load conftest's literal `COPY`s but not its table-name loop"
    location: "test/load/conftest.py:168"
  - id: F013
    severity: concern
    category: sequencing
    summary: "Task 8's dry run cannot use `cutover_common.preflight` as written"
    location: "scripts/cutover_common.py:127"
  - id: F014
    severity: concern
    category: state
    summary: "The health baseline exists only in the log, so a rerun recomputes it"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:204"
  - id: F015
    severity: concern
    category: sequencing
    summary: "The gap step runs after the daily timer is released, so a ticker move can reach its candidate list"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:209"
  - id: F016
    severity: concern
    category: task-size
    summary: "Task 10 is too large for one task"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:241"
  - id: F017
    severity: concern
    category: duplication
    summary: "Task 9 duplicates the 172 repair and coverage functions"
    location: "scripts/cutover_172_eligible_rollups.py:188"
  - id: F018
    severity: concern
    category: data-integrity
    summary: "Task 9 omits the off-tape sweep precondition that 172 checks"
    location: "scripts/cutover_172_build.py:52"
  - id: F019
    severity: concern
    category: commit-cadence
    summary: "Task 12's commit would contain only notes"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:282"
  - id: F020
    severity: note
    category: precision
    summary: "Task 2 gives the daemon test file without its path"
    location: "test/unit/data/acquisition/daemon/test_minute.py"
  - id: F021
    severity: note
    category: precision
    summary: "Task 10 reads a string timeout as a number"
    location: "src/manta_trading/constants.py:366"
  - id: F022
    severity: note
    category: unverified-claim
    summary: "Task 10's \"SATS has no instrument\" is unverified, and the 404 makes that check unable to fail"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:247"
  - id: F023
    severity: note
    category: precision
    summary: "The checksum cannot literally run the same SQL on both sides"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:149"
  - id: F024
    severity: note
    category: data-state
    summary: "In-window FAILED_RETRYABLE rows lose their status and attempt count"
    location: "src/manta_trading/data/gaps/update_data_gaps.py:338"
  - id: F025
    severity: note
    category: performance
    summary: "Task 10 counts every symbol over the full table on both sides"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:242"
  - id: F026
    severity: note
    category: precision
    summary: "Bar dates for unlisted symbols come from a continuous aggregate"
    location: "src/manta_trading/market/schema/eligible_rollups_sql.py:63-85"
  - id: F027
    severity: note
    category: precision
    summary: "Task 9 names no current coverage view"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:230"
  - id: F028
    severity: note
    category: precision
    summary: "Task 10 does not say which `repair-coverage` exits fail the step"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:245"
  - id: F029
    severity: note
    category: verification-gap
    summary: "The `mt-minute-pass.timer` end-state is checked only before the gap step"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:414"
  - id: F030
    severity: note
    category: scope
    summary: "The #93 post and the release sit outside the task list"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:319-321"
  - id: F031
    severity: note
    category: proportionality
    summary: "Task 3's fixture test tests the harness, not a criterion"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:117"
  - id: F032
    severity: note
    category: format
    summary: "Task 1 has no checkbox problem, but Task 12 line 278 does"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:278"
  - id: F033
    severity: note
    category: test-coverage
    summary: "The \"backup stops during a COPY\" rerun path is covered only by a mocked test"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:217"
  - id: F034
    severity: pass
    category: coverage
    summary: "Design Test Cases are covered by named tasks"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:462"
  - id: F035
    severity: pass
    category: verified-claim
    summary: "Existing pins and helpers match the plan"
    location: "test/unit/test_schema_migrations.py:251"
  - id: F036
    severity: note
    category: estimate
    summary: "Task 2's effort is probably understated"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:90"
  - id: F037
    severity: note
    category: verification-gap
    summary: "Task 6's base-backup wait depends on what the role can see"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:166"
  - id: F038
    severity: note
    category: claim
    summary: "The timeout constant is a string, not a duration"
    location: "src/manta_trading/constants.py:366"
  - id: F039
    severity: note
    category: performance
    summary: "The verify step scans the whole table per symbol on both sides"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:242"
  - id: F040
    severity: note
    category: health
    summary: "The `minute volume vs daily` row fails after restore by design, and the rule wording is unclear"
    location: "src/manta_trading/cli/commands/health_minute_volume.py:71"
  - id: F041
    severity: note
    category: claim
    summary: "\"SATS has no instrument\" is an unverified fact behind an expected 404"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:247"
  - id: F042
    severity: note
    category: verification-gap
    summary: "Task 10's API check and Task 7's gap rows are not the only checks of their designs"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:103"
  - id: F043
    severity: note
    category: claim
    summary: "`FAILED_RETRYABLE` is added beyond the design's D5 rule"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:183"
  - id: F044
    severity: note
    category: verification-gap
    summary: "Gap rows stop at the run date, and nothing extends them until slice 180"
    location: "project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:186"
  - id: F045
    severity: pass
    category: coverage
    summary: "Every Test Case in the design has a task test"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:460"
  - id: F046
    severity: pass
    category: existing-code
    summary: "The gap writer's terminal-row handling matches Task 7"
    location: "src/manta_trading/data/gaps/update_data_gaps.py:312"
  - id: F047
    severity: pass
    category: existing-code
    summary: "The `caggs` exit codes match Tasks 9 and 10"
    location: "src/manta_trading/cli/commands/data.py:3864"
  - id: F048
    severity: pass
    category: existing-code
    summary: "The Task 1 migration pins and tip match the code"
    location: "test/unit/test_schema_migrations.py:251"
  - id: F049
    severity: pass
    category: existing-code
    summary: "Task 4's twin helper and Task 13's sentences exist"
    location: "src/manta_trading/data/universe/symbol_list_diff.py:48"
---

# Review: tasks — slice 179

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 27 findings | $0.7826 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 28 findings | $0.9322 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 25 → 19 findings | $0.0030 |

## Findings

### [CONCERN] Task 8's `finally` writes a report that Task 11 defines

Line 211 makes the Task 8 `finally` "release both timers and write the report". The report writer is Task 11 (lines 265–266), and Task 8's commit is at line 223. The Task 8 unit tests (lines 214–220) never mention a report. As written, the Task 8 script calls a report function that does not exist yet, or the implementer writes an early one that Task 11 rewrites. The 172 pattern is in `scripts/cutover_172_eligible_rollups.py:356-362`, where `main`'s `finally` calls `_report`. Either move the report writer into Task 8 or make Task 8's `finally` release timers only and let Task 11 add the report call.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 8's `finally` writes a report that Task 11 defines" (project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:211)

Line 211 has the `finally` "writes the report". The report is specified in Task 11 (line 265) and unit-tested there (line 266). As written, Task 8's `finally` and its "a failure in each step" test (line 218) depend on code from a later task. Give Task 8 only the timer release, and put the report write in Task 11's step. Or give Task 8 a placeholder that Task 11 replaces.

### [CONCERN] Task 8 is too large for one task

Task 8 holds about 25 bullets: preflight with a backup restart, hold, install/migrate/serve, the map call, the load call, the timer-release rule, the `finally`, the dry run, six unit-test groups, and an integration test that needs Tasks 4 and 6. Split it into 8a (preflight, hold, release rules, install/migrate/serve, the `finally`, and tests at lines 214–219) and 8b (map, load wiring, dry run, and the moved-ticker test at line 221).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 8 is too large for one task" (project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:200)

Effort 3 covers five preflight sub-items (200-205), hold, install/migrate/serve, map, load, release, the `finally`, dry-run mode, six unit-test groups (214-220) and an integration test (221). Split it into (a) the script skeleton, preflight and dry run, and (b) hold, release and `finally` with their unit tests. Keep the ticker-move integration test with (b), since it needs Task 6.

### [CONCERN] Task 2 misses a caller outside `test/`

Task 2 (lines 95–103) and Task 0's grep (line 73) cover `test/` only. The repo-root script calls `db.write_minute_data_bulk('DEMO_TEST', test_data)` with no provider, at line 66. After Task 2 that raises `TypeError` before the `try` in `write_minute_data_bulk` (`timescale_minute_db.py:129-238`), so it is not swallowed. It also deletes from `minute_ohlcv` at line 126. pytest's `testpaths` is `test`, so the file is not collected, but it still breaks. Add it to Task 2's list, or name it as a manual script to update.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 2 misses the root-level demo caller of `write_minute_data_bulk`" (test_timescale_performance_demo.py:66)

Task 0's grep (task file line 73) and Task 2's inventory (lines 95-100) are scoped to `test/`. This root file calls `db.write_minute_data_bulk('DEMO_TEST', ...)`. Once `provider` is a required keyword (line 92), that call raises `TypeError`. Add it to Task 2 and widen Task 0's grep to the repo root.

### [CONCERN] Task 8's 300 GB pointer names a function with no threshold

Line 203 says "At least 300 GB free (`headroom_gb` in `cutover_172_build.py`)". `headroom_gb` is a function that measures free GB (lines 98–118). No 300 constant exists in `cutover_172_build.py` or any 172 script. The threshold needs to be a new named constant in the 179 script, or the implementer will look for a 300 that is not there.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The "300 GB (`headroom_gb`)" claim is wrong" (scripts/cutover_172_build.py:98)

Task 8 line 203 says "At least 300 GB free (`headroom_gb` in `cutover_172_build.py`)". `headroom_gb` measures the free GB on the database volume and returns a float (lines 98-118). No 300 GB threshold exists in the cutover scripts or in `cutover_common.py`. Define a named threshold, and use `headroom_gb` for the measurement, which Task 9's `--assume-headroom-gb` also needs.

### [CONCERN] Gap rows after the cutoff are never checked on production

The design's functional criterion (line 401) requires a gap row after 2026-12-04 for each D5 symbol. Task 10's gap check (task file line 243) covers only rows that end by the cutoff. Task 7's tests (lines 186–192) run on throwaway databases. Nothing checks production after the run. Add a check to Task 10: for each D5 symbol, the sessions from 2026-12-07 to the last completed one are covered by its rows.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Nothing checks production for the post-cutoff gap rows" (project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:243)

Design success criterion line 401 (every session after 2026-12-04 has a gap row for each D5 symbol) is tested only on synthetic rows (Task 7, lines 186-192). Task 10's gap check covers only rows that end by the cutoff (line 243), and nothing counts post-cutoff rows against the candidate set. Add that count to the verify step: the Task 7 candidate query against symbols with a row covering 2026-12-07 through the last completed session.

### [CONCERN] Commit markers sit after 14 of 16 tasks, and two commits hold only notes

The markers are at lines 109, 119, 139, 159, 176, 194, 223, 237, 256, 269, 282, 293, 307 and 317. The rule places them at working, tested points. Task 12's commit (line 282) holds a dry-run note and a walkthrough correction, with no code change. Task 15's commit (line 317) holds check-offs. Line 280 says the fix goes "in the commit below", but that commit is titled `docs:`. Merge Task 3 into Task 4 (its fixture is used only by Tasks 4 and 5), Tasks 13 and 14 into one docs commit, and Tasks 12 and 15 into the final docs commit.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Commit markers follow nearly every task" (project-documents/user/tasks/179-tasks.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:119)

Fourteen of sixteen tasks carry a marker. Task 3 (line 119) is a fixture and its test with no production code. Tasks 13 (line 293) and 14 (line 307) are both docs, and Task 15 (line 317) only closes out. Keep markers at Tasks 2, 6, 9, 11 and 14 (with 13), and fold Task 3 into Task 4.

### [CONCERN] `RestoreRefused` already exists under that name

Task 4 (line 124) creates `RestoreRefused`, a subclass of `BuildRefused`. `restore_metadata.py:218` already defines `RestoreRefused(RuntimeError)` for the 2026-08-04 restore. Two classes with one name in the restore path invites a wrong `except`. Give the new class another name, such as `MinuteRestoreRefused`. The subclass approach itself works, because `run_steps` catches `build.BuildRefused` (`scripts/cutover_172_eligible_rollups.py:296`).

Reviewer: haiku-xhigh, run 1

### [CONCERN] Tasks 8 and 9 point at 172 helpers that hard-code `_next`

`_repair_one` passes `--target next` (lines 203–206), and `step_coverage` passes `--target next` (line 238). `build.paused_next_jobs` (`cutover_172_build.py:134`) only looks at `NEXT_VIEWS`. Task 9 says "Keep the repair of one view as a function" (line 229), and Task 8 says to resume jobs of `minute_ohlcv`, the four rollups and `minute_coverage` (line 205), but neither says to write new ones. Reusing these would silently target the removed `_next` views. The current-target commands in Task 9 (line 228) are correct as written, since `--target` defaults to `current` (`data.py:3564-3566`, `3729-3733`). Say that Task 9 writes a current-target function, and that the resume check is new.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 13 gives contradictory closing-volume advice

Line 288 says to "change the advice to count closing volume from the 16:00 minute: it is not usable before 2023-06-20 and is one of several copies after it", then "Use `1d`". The first clause keeps the advice the docs already give (`agents.md:160-161`; `reference.md:537-538`), and the second says that minute is wrong on those dates. A reader gets both. Use D7's advice (`1d` for a day's volume, and the 16:00 minute carries the fault on those dates) and drop "count from the 16:00 minute".

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 13 leaves out D7's third point

D7 (design lines 305–309) has three points: the history end date; the auction missing through about 2023-06-20 and repeated after, at 16:10, 18:30 and 19:00 ET; and UTC-aligned `1h` and `4h` bars containing those minutes carry the fault, while `session=regular` bars do not. Task 13 line 286 says to state "the three points of D7", and its sub-bullets cover only the first two. The current text at `reference.md:531-532` says only that the UTC buckets carry the stamp bar on unmarked days. Add the `1h`/`4h` point.

Reviewer: haiku-xhigh, run 1

### [CONCERN] One listed test case is only half covered

Design Test Case (design lines 479–480): "Base backup starts during the load: workers finish their week and wait. Still running after six hours: the run stops." Task 6's unit tests (line 174) cover the wait function (no row, a row that goes away, a row still there after six hours). Nothing tests that a worker inside its `COPY` completes the week before it waits. Add an integration case: a basebackup row appears during a `COPY`; that week completes; the next week does not start until the row goes away.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 2 names the load conftest's literal `COPY`s but not its table-name loop

`_seed_prod_shape` (line 120) writes minute bars in a loop, `COPY {table} (... volume, off_tape)`, with `table` drawn from a tuple that includes `"minute_ohlcv"` (168-175). Task 0's grep does not match it. Task 2 lists the file only for its literal `COPY minute_ohlcv` lines (254, 413). An implementer working from that list can leave the loop, and the fixtures that depend on `_seed_prod_shape` (for example `prod_shaped_db`, line 204) then fail with `NotNullViolation`. Name the loop in Task 2.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 8's dry run cannot use `cutover_common.preflight` as written

Task 8 (line 201) says to run "the ref with `cutover_common.preflight`", and line 212 says `--dry-run` skips the ref check. `preflight(ref)` is one function. It always checks `deploy/install-production.sh`, `.env`, and `git ls-remote origin <ref>` (lines 129-146). Task 12 runs `HEAD --dry-run` (line 273), which fails whenever HEAD is not on origin. The task must say to split the reading checks out of `preflight`, or give the dry run its own path.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The health baseline exists only in the log, so a rerun recomputes it

Line 204 keeps the passing `mt data health` checks "for Task 10" and writes them to the log. Line 219 requires that a rerun after a kill works. The rerun's preflight then reads health from a partly restored database. A check that broke during the killed run is not in the new baseline, so Task 10's rule (line 248) never flags it. Persist the baseline (for example a file under `user/notes`, written at the first preflight and read on rerun) and state that in Task 8.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The gap step runs after the daily timer is released, so a ticker move can reach its candidate list

Line 209 releases the daily timer after the load. Tasks 9 (line 231) and 10 then run the rollups, coverage and gap steps. The design's D3 (lines 215-219) holds the daily pass out of the load for this exact reason. The gap step has the same exposure: it reads its candidate instruments once, and the design says slice 176 moves minute `data_gaps` rows with their tickers (design line 255). `move_history` takes a try-lock per symbol (`src/manta_trading/data/universe/move_history.py:135`), so a move can land between the candidate read and a symbol's write. The gap step would then add rows for a new holder that was never fetched, which Test Case line 491 forbids. Hold the daily timer through the gap step, or re-read each candidate's instrument under its lock.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 10 is too large for one task

Effort 3 covers seven check families (242-248), a run-all rule (249), six unit-test bullets (250-253) and an integration set (254). Split it into (a) bars and gap-row comparisons (242-243), which need the map and backup reads, and (b) rollups, coverage, times, API and health (244-248), each with its unit tests.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 9 duplicates the 172 repair and coverage functions

`_repair_one` (188-220) already pauses one view's jobs, runs `repair`, and resumes in a `finally`. `step_coverage` (237-253) already does the coverage pause, rebuild and verify. Both hard-code `--target next` and the `_next` views from `BUILD_ORDER`. Task 9 (lines 228-229) asks for the same operation without naming either. Name them and say to adapt them (drop `--target`, take views from `GRANULARITY_SOURCE`) or to move the shared body to a common module. Do not copy them. Task 8's use of `_connect`, `_maintenance_url` and `_installed_commit` imports private helpers across scripts. Note that too.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 9 omits the off-tape sweep precondition that 172 checks

172's `step_build` calls `build.require_sweep_complete` (`cutover_172_eligible_rollups.py:229`) before any repair, because "repair checks counts, not values". Design line 173-174 copies `off_tape` as stored, so the sweep is not run again. Nothing in Tasks 9 or 10 checks that no restored row has an unevaluated mark. A backup with an unswept chunk would produce rollups with wrong values, and count-based verify would accept them. Call `require_sweep_complete` before the rollups step.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 12's commit would contain only notes

When the dry run matches, the only change is the note under Task 12 (line 278). The git rules say "Never make a commit that only checks boxes or only adds notes." Fold the note into the Task 13 or Task 15 commit.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 2 gives the daemon test file without its path

Line 104 says "in `test_minute.py`". The only such file is `test/unit/data/acquisition/daemon/test_minute.py`. Give the full path so no new file gets created.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 10 reads a string timeout as a number

`CAGG_FRESHNESS_PROBE_STATEMENT_TIMEOUT` is the string `"10s"`. Task 10 (line 246) says "a quarter of" it, which needs parsing. Say so, or state the target as 2.5 s.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 10's "SATS has no instrument" is unverified, and the 404 makes that check unable to fail

The claim appears only in the task and slice files. The design's Migration Plan names `SATS_old` and `BCOM_old` as the renamed tickers with bars. If `SATS` held bars under the wrong symbol, a 404 would still pass. The per-symbol count at line 242 does catch that. Drop `SATS` from the API check, or say the count is what covers it.

Reviewer: haiku-xhigh, run 1

### [NOTE] The checksum cannot literally run the same SQL on both sides

Production's side is the table. The backup's side is the mapped query with a literal `'eodhd'`. `row::text` depends on column order. Specify one explicit column list, in the table's order (time, symbol, open, high, low, close, volume, created_at, instrument_id, off_tape, provider), for both sides. Otherwise every week fails the checksum loudly. The table order matches the schema (`minute.py:1093-1101`, `1233`, `2766`; the `adj_*` columns are dropped at `1803-1809`).

Reviewer: haiku-xhigh, run 1

### [NOTE] In-window FAILED_RETRYABLE rows lose their status and attempt count

`_delete_intersecting` (line 338) deletes every contained row except PROVIDER_HOLE and RETRY_EXHAUSTED. Carry-forward (lines 151–157) copies counts only from rows of the same status. A contained FAILED_RETRYABLE row is therefore replaced by an UNKNOWN row with `attempt_count` 0. Task 7's rule (line 183) covers only straddling rows. No bars are lost, and the cost is extra retries. State this in the plan.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 10 counts every symbol over the full table on both sides

The design warns against whole-table grouping ("takes over a minute", Task 5 line 146). The per-symbol count is also a whole-table grouping over 4.6 billion rows, on both sides, with production's side in one `REPEATABLE READ` transaction. Give it a time budget or accept the cost in the plan.

Reviewer: haiku-xhigh, run 1

### [NOTE] Bar dates for unlisted symbols come from a continuous aggregate

`minute_coverage` is a continuous aggregate over the 4h rollup, with one row per symbol per day bucket (`MAX(time_bucket) AS last_bucket`). Task 4 (line 127) says it "holds all 471" and uses it for bar dates. That holds only if the backup's aggregate is fresh, and the 471 figure is design text, not verified. The refusal rule (dates must contain the bars) would stop the run if they do not, so the risk is a stop rather than bad data. Say so in the task.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 9 names no current coverage view

"the same around `rebuild-coverage`" does not say which view's jobs to pause. The current view is `MINUTE_COVERAGE_VIEW` (imported at `src/manta_trading/data/maintenance/status_coverage.py:40`). 172's code uses `NEXT_COVERAGE_VIEW`. Name the current one.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 10 does not say which `repair-coverage` exits fail the step

Line 245 says "on exit 1 `repair-coverage` … then `--verify` once more", but `repair-coverage` also exits 3 (refresh failed), 4 (resume failed) and 5 (cannot run) (`data.py:3870-3877`). State that any other exit fails the step.

Reviewer: haiku-xhigh, run 1

### [NOTE] The `mt-minute-pass.timer` end-state is checked only before the gap step

The design requires the timer to be disabled at the end (line 414). The gap step checks it before verify and report, and nothing after that starts it. Add one check in the report step, or state that none is needed.

Reviewer: haiku-xhigh, run 1

### [NOTE] The #93 post and the release sit outside the task list

The design's criterion "the volume check's findings are in `user/notes` and on #93" (design line 402) is met only in the Phase 7 section, which has no tasks. The release and the post are the Project Manager's to authorize, so this is acceptable. It should be marked in the coverage.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 3's fixture test tests the harness, not a criterion

A test that the two databases differ tests the test harness, and no success criterion needs it. Fold it into Task 4's integration tests, or drop it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 1 has no checkbox problem, but Task 12 line 278 does

"Write the output of both as a note under this task…" is a bullet with no `[ ]`. The conventions require a checkbox on each item.

Reviewer: haiku-xhigh, run 1

### [NOTE] The "backup stops during a COPY" rerun path is covered only by a mocked test

Design Test Case (design lines 475–476): "the rerun starts the backup and loads it". Task 8's line 217 covers start-once with seams patched, and Task 5 covers the week. That is adequate; name the file for the start-once test.

Reviewer: haiku-xhigh, run 1

### [PASS] Design Test Cases are covered by named tasks

All 22 Test Case lines map to a task test: the cutoff and bar copy (Task 5), the renames, splits and refusals (Task 4), the killed `COPY` and week states (Task 5), the checksum and rollback (Task 5), the base-backup wait (Task 6, partly), the timer and job release (Task 8), the moved ticker (Task 8), the verify retry (Task 10), the gap rows (Task 7), and the insert keeping its provider (Task 2). Two are partial (see the Task 6 and Task 8 findings).

Reviewer: haiku-xhigh, run 1

### [PASS] Existing pins and helpers match the plan

The `len(MIGRATIONS) == 75` pin (line 251) and `test_chain_ends_at_072` (line 1347) match Task 1. `write_minute_data_bulk` catches every exception and returns `False` (`timescale_minute_db.py:236-238`), and its `INSERT` uses `ON CONFLICT (symbol, time) DO NOTHING` (line 214), so "keeps its provider" is correct. `_rewrite` and `_update_acquisition_state` match Task 7's "put back" rule. The raw compression job is found by `jobs()` (`cagg_repair.py:134-147`, with `PROC_COLUMNSTORE = policy_compression` at line 102). The `minute_ohlcv` column list in Task 5 (line 145) matches the schema exactly. The architecture amendment and its section exist (`140-arch.data-quality-operations.md:39` and `:1998`).

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 2's effort is probably understated

Effort 2 covers about thirty test files, two signatures, and five groups of named fixtures (lines 95-100). The change is mechanical, but the effort figure is low.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 6's base-backup wait depends on what the role can see

`pg_stat_progress_basebackup` shows other sessions' rows only to superusers and `pg_read_all_stats` members. The plan does not name the role the load connections use. If the rows are hidden, the wait never waits, and the design's "the backup is never blocked" rule (design lines 183-186) fails silently. Name the role, and make the wait fail loudly if the view is not readable.

Reviewer: haiku-xhigh, run 2

### [NOTE] The timeout constant is a string, not a duration

`CAGG_FRESHNESS_PROBE_STATEMENT_TIMEOUT: str = "10s"`. Task 10 (line 246) says "under a quarter of" it, so the implementer must parse the string. Use the design's explicit 2.5 s (design line 417), or parse the value and say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] The verify step scans the whole table per symbol on both sides

Line 146 says grouping the whole table by week takes over a minute, so do not do it. Task 10's per-symbol counts on both databases over about 4.6 billion rows are a larger scan, and no time is budgeted for it. Give it a budget, or compare the per-week counts from Task 5.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `minute volume vs daily` row fails after restore by design, and the rule wording is unclear

At preflight the row is `False` with INFORMATIONAL severity (lines 74-80), so Task 10's rule (line 248) does not flag it. After the load it fails for the judged session, which D6 expects (design line 289). Design line 363, "A check that still fails fails the run", could be read as failing the run on this row, though D6 says the volume check must not affect the exit code. Say which reading is meant.

Reviewer: haiku-xhigh, run 2

### [NOTE] "SATS has no instrument" is an unverified fact behind an expected 404

The expected 404 assumes the new holder of SATS has no instrument row. Design D3 (lines 198-203) moves the old instrument to `_old`, and a new listing normally gets its own row. If SATS has one, the 404 check fails. The map read in the Task 12 dry run shows whether SATS has an instrument, so write the expectation from that.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 10's API check and Task 7's gap rows are not the only checks of their designs

The design's integration requirement (design line 424) says slice 180 can write bars with its own provider name without a schema change. Task 2's only test of a non-`eodhd` value is an `UPDATE` (line 103), not an insert. Add one insert test in Task 1's file.

Reviewer: haiku-xhigh, run 2

### [NOTE] `FAILED_RETRYABLE` is added beyond the design's D5 rule

Task 7 (line 183) treats `FAILED_RETRYABLE` like `UNKNOWN` for the window start. The design (lines 273-275) names only `UNKNOWN`. Either add it to D5 or drop it. The logic in `update_data_gaps` is the same for both.

Reviewer: haiku-xhigh, run 2

### [NOTE] Gap rows stop at the run date, and nothing extends them until slice 180

Rows cover sessions up to the last completed one on the run day. The minute pass stays disabled, so no step adds rows for later sessions until slice 180. The runbook section (Task 14, line 299) should say so, so that `mt data status` results after that date are read correctly.

Reviewer: haiku-xhigh, run 2

### [PASS] Every Test Case in the design has a task test

I matched all 22 cases in lines 462-492 to tests in Tasks 2, 4, 5, 6, 7, 8, 9 and 10. Task 8's "backup started" check covers the restart half of the backup-stops case.

Reviewer: haiku-xhigh, run 2

### [PASS] The gap writer's terminal-row handling matches Task 7

`_delete_intersecting` deletes only rows contained in the window. Terminal rows survive, and `compute_missing_minute_sessions` skips their sessions by default. A straddling `UNKNOWN` row therefore needs the window to start after its end, as Task 7 says.

Reviewer: haiku-xhigh, run 2

### [PASS] The `caggs` exit codes match Tasks 9 and 10

`rebuild-coverage` exits 1 for a pending window, 2 for refused, 3 for refresh failed and 4 for resume failed. Task 9's rule (exit 0 and 1 pass, others fail) and Task 10's repair-then-verify follow from that. The parity exit code 2 is also as Task 10 assumes.

Reviewer: haiku-xhigh, run 2

### [PASS] The Task 1 migration pins and tip match the code

`MINUTE_MIGRATIONS` ends at `072_pass_kind_symbols` (`minute.py:2918`), `test_chain_ends_at_072` is at line 1330, and the count check at line 251 is 75. Task 1's renames and pins match these.

Reviewer: haiku-xhigh, run 2

### [PASS] Task 4's twin helper and Task 13's sentences exist

`twin_base` is the `_old\d*` helper Task 4 asks for. The "not established" sentences are at `docs/api/reference.md:373`, `:529`, `:539` and `docs/api/agents.md:159`. No test pins their wording, and `test_api_docs_examples.py` checks response shape only.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 26578 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 187
- Tokens — prompt / cached / cache write / completion / reasoning: 14444527 / 13942579 / 501770 / 346006 / not computed
- Duration: 1386.2 s
- Cost: $1.72
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Task numbers in the findings are the old ones. Old Task 8 is now 8 and 9, old 9 is 10, old 10 is 11 and 12, and old 11 to 15 are 13 to 17. "Design" is the slice 179 design.

1. Fixed: Task 8's `finally` only releases the timers. Task 13 adds the report to it, with its test.
2. Fixed: split into Task 8 (preflight, hold, release, timer rules) and Task 9 (map, load, gaps, dry run, moved ticker).
3. Fixed: Task 2 names the root script and passes a provider at its call. Task 0's `grep` stays on `test/`, because it selects the tests for the baseline and that script is not one.
4. Fixed: 300 GB is a new constant of the 179 script; `headroom_gb` only measures.
5. Fixed: the gap step (Task 7) checks after its write that every session of every candidate from 2026-12-07 is under a gap row, and stops the run if not. It is there and not in verify because no ticker can move at that point. Design D5 updated.
6. Fixed in part: the two notes-only commits are gone. The dry run's note goes into the API docs commit, and Tasks 16 and 17 share one. Rejected for the rest: the process guide puts a marker after each task by default, and gives test infrastructure its own.
7. Fixed: renamed to `MinuteRestoreRefused` throughout.
8. Fixed: Task 8 says the check for paused jobs is new code and why. For the repair and coverage, see 17.
9. Fixed: Task 15 removes the advice to count from the 16:00 minute; the advice is `1d`.
10. Fixed: Task 15 names all three points of D7, with the `1h` and `4h` bars.
11. Fixed: test case added to Task 6, a base backup that starts during a worker's `COPY`.
12. Fixed: Task 2 names the loop in `_seed_prod_shape`, and design D1 counts four such places.
13. Fixed: Task 9 says the dry run does not call `cutover_common.preflight` and has its own path, with a test for a ref that is not on origin.
14. Fixed: the first preflight writes the baseline to `user/notes/179-health-baseline.json` and a rerun reads it. Test added; design State Management and verify list updated.
15. Fixed: the gap step now runs right after the load, and the daily timer is released after it. Test added; design D3, D5, data flow and steps table updated.
16. Fixed: split into Task 11 (bars and gap rows) and Task 12 (rollups, coverage, times, API, health).
17. Fixed: `_repair_one` gets a `target` argument and is called, not copied. The coverage step stays separate, because it passes on exit 1 and the 172 one does not. The private imports across scripts stay: the 173, 175 and 176 scripts do the same.
18. Fixed: the rollup step calls `require_sweep_complete` first, with a test; design D4 updated. The backup was checked on 2026-12-26 and has no unmarked bar in any of its 1,225 chunks.
19. Fixed: same change as 6.
20. No change: there is only one `test_minute.py` for the daemon.
21. Fixed: Task 12 says 2.5 s.
22. Fixed: `SATS` is out of the API check; the count per symbol covers it.
23. Fixed: Task 5 says both sides use one expression over the one column list, in its order.
24. No change: production has no such row after the cutoff, only `PROVIDER_HOLE` rows.
25. No change: the cost of one count per symbol is accepted; it is the check that finds a bar under the wrong symbol.
26. No change: checked on 2026-12-26. The view holds all 471 symbols, and the 19 that have an instrument in production pass the dates.
27. Fixed: Task 10 names `MINUTE_COVERAGE_VIEW`.
28. No change: the `--verify` that follows fails the step if the repair did not work.
29. No change: nothing in the script starts that timer.
30. No change: it is listed under Phase 7, where the release is.
31. Fixed: the fixture's own test is removed.
32. Wrong: that line has a checkbox.
33. No change: the finding calls the coverage adequate, and Task 8 names the test file.
34. PASS, no change.
35. PASS, no change.
36. Fixed: Task 2 is effort 3.
37. Wrong: a role without the privilege still sees the row, with its details empty, and the wait needs only the row.
38. Fixed: same change as 21.
39. No change: same as 25.
40. No change: the row stays informational, because the last session is after 2026-12-04 and has no minute bars.
41. Fixed: same change as 22.
42. No change: the column is plain `text` with no constraint on its value.
43. No change: D5 says "open row", and the code's open statuses are `UNKNOWN` and `FAILED_RETRYABLE`.
44. No change: extending the rows belongs to slice 180, which loads those sessions.
45. PASS, no change.
46. PASS, no change.
47. PASS, no change.
48. PASS, no change.
49. PASS, no change.
