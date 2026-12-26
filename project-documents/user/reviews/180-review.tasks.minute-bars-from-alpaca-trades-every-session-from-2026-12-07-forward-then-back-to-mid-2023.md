---
docType: review
layer: project
reviewType: tasks
slice: minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: bb5b7effdaf8d81378d1d5acc2e83879b1916f88
reviewedBlob: 8b7e557f39c7835d335050d28b9f8d4cbaf0b3f7
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md"
    chars: 48479
    sha256: 1fcf2cfdfb8fc9da2150baaaa19eb9682cbe1370d070caa3a315a27ba8f7f5d8
    whole: true
  - key: against
    path: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md"
    chars: 39561
    sha256: ed35c531174c9f9b2c3861aa495a83a2a5c0c9f5c80bde209ead99c93d2231b0
    whole: true
filesRead:
  - "src/manta_trading/config/__init__.py"
  - "src/manta_trading/data/historical_minute/alpaca_trades.py"
  - "src/manta_trading/api/http_retry.py"
  - "src/manta_trading/data/quality/minute_volume.py"
  - "test/integration/test_minute_volume_query.py"
  - "test/unit/data/quality/test_minute_volume.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "test/load/test_921_minute_session_mass_nfr.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/market/maintenance/coverage_jobs.py"
  - "src/manta_trading/firing_schedule.py"
  - "src/manta_trading/market/closing_print.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/data/acquisition/pass_runs.py"
  - "src/manta_trading/data/locking.py"
  - "src/manta_trading/market/maintenance/off_tape_sweep.py"
  - "src/manta_trading/data/quality/off_tape_store.py"
  - "src/manta_trading/data/acquisition/state.py"
  - "scripts/upgrade_production.py"
  - "src/manta_trading/cli/commands/minute_session_mass.py"
  - "test/unit/test_minute_migrations_128.py"
searches:
  - "list_files src/manta_trading/data/historical_minute/**/*.py in ."
  - "list_files src/manta_trading/data/acquisition/daemon/**/*.py in ."
  - "list_files scripts/{cut_minute_volume_fixtures,cutover_common,cutover_179_checks,measure_off_tape_share,repair_921_minute_sessions,cutover_921_minute_sessions,probe_eodhd_chunk_size,capture_eodhd_fixture,check_api_docs,backup_metadata.sh,upgrade_production}.* in ."
  - "list_files test/fixtures/alpaca_trades/** in ."
  - "list_files src/manta_trading/data/acquisition/state.py in ."
  - "grep ^(class |def |[A-Z_]+ = )(MinuteProviderName|RateLimitInfo|build_minute_provider|CallType|MINUTE_PROVIDER_PUBLICATION_LAG|MinutePassOutcome|MinuteFailureKind|MinutePassPhase|PassRunOutcome|EODHD_INTRADAY|COMPLETE_QUOTA) in src/manta_trading"
  - "grep class (MinuteProviderName|RateLimitInfo|CallType|MinutePassOutcome|MinuteFailureKind|MinutePassPhase|PassRunOutcome)\\b|def build_minute_provider|MINUTE_PROVIDER_PUBLICATION_LAG\\s*=|EODHD_INTRADAY_\\w+\\s*= in src/manta_trading"
  - "grep clear_walk_anchor|pass_runs|walk_anchor in src"
  - "grep MT_MINUTE_FIRING_DAYS|minute_firing_days|MT_MINUTE_HISTORY_START|minute_history_start|MT_MINUTE_PROVIDER|minute_provider\\b|reject_renamed_settings in ."
  - "grep INTRADAY|MINUTE_PROVIDER_PUBLICATION_LAG|COMPLETE_QUOTA|reject_renamed_settings|MINUTE_FIRING_DAYS|minute_history_start|minute_provider|HISTORY_START in src/manta_trading"
  - "grep env_file|dotenv|\\.env\\b in src/manta_trading/config"
  - "grep 429|502|503|504|status_forcelist|retry_statuses|class RetryPolicy|def request_with_retry|retry_on|RETRY_|TIMEOUT in src/manta_trading/api/http_retry.py"
  - "grep ALPACA_\\w+|OVERNIGHT_VOLUME_FIRST_SESSION|ALPACA_TRADES_DELAY|COVERAGE_BUCKET_INTERVAL|COVERAGE_REPAIR_LOCK_KEYS|OFF_TAPE_SHARE_(FLOOR|CEILING)|HEALTH_MINUTE_SESSION_COLLECTION_LAG|MINUTE_PASS_FIRING_TIMES_UTC|DAEMON_LOCK_TIMEOUT|MINUTE_PUBLISH|180_000|COVERAGE_REPAIR_LOCK in src/manta_trading"
  - "grep SessionWindow\\(|read_symbol_volumes|judge_session_volume|session_open_utc|extended_open_utc\\s*(,|$) in src"
  - "grep SessionWindow\\(|2026, 12, 4|2026-12-04|date\\(2026, 12, 4\\) in test"
  - "grep def (advisory_lock|try_advisory_lock|cancel_safe)\\b|def sweep_chunk|LOCK TABLE|SET LOCAL|def iter_symbol_frames|def write_masks|def _extended_closes|def compute_missing_minute_sessions|def clear_walk_anchor|def _pull_fetch_inner|def run_minute_cycle|run_minute_cycle in src"
  - "grep cancel_safe|pg_cancel_backend|conn\\.cancel|\\.cancel\\(\\) in src"
  - "grep cancel_safe in ."
  - "grep clear_walk_anchor|firing_days|firing_weekdays|minute_firing|walk_anchor in src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep alpaca|trades in scripts/cut_minute_volume_fixtures.py"
  - "list_files test/fixtures/**/*alpaca* in ."
  - "list_files test/**/{test_runner,test_runner_pass_runs,test_pass_run_outcome_mappings,test_stop_when_done_invocations,test_state,test_runner_sigterm,test_daemon_run,test_daemon_list_drains,test_quota,test_eodhd_retry,test_settings,test_firing_schedule,test_units,test_constants,test_data_health,test_921_minute_s\u2026 in ."
  - "list_files test/**/{test_locking,test_off_tape_sweep_locks,test_off_tape_sweep,test_move_history_tables,test_schema_migrations,test_cold_start,test_role_privileges,test_symbol_table_inventory,test_backup_metadata,test_data_status_view,test_data_status_equivalence,test_migration_056_data_status,test_data_status\u2026 in ."
  - "list_files test/**/{test_minute,test_minute_sessions,test_advance_minute_gap,test_minute_progress_callback,test_resolve_minute_history_start,test_minute_daemon_integration,test_data_processor,test_eodhd_provider,test_provider_seam,test_repair_921,test_cutover_921,test_repair_921_live,test_actionable_gap_select\u2026 in ."
  - "list_files test/**/{test_cutover_176,test_cutover_301,test_cutover_304_first_purchase,test_upgrade_production,test_provision_tick_lib,test_install_production,test_cutover_179,test_cutover_179_checks,test_overview,test_overview_command,test_overview_tick,test_overview_gather,test_operations,test_operations_serv\u2026 in ."
  - "list_files test/**/script_loader.py in ."
  - "list_files test/**/*upgrade_production* in ."
  - "grep minute_session_mass|def test_|run_minute|argument|\\(\\s*$ in test/load/test_921_minute_session_mass_nfr.py"
  - "grep def test_|_build_data_status_view_sql|import|PASS|assert in test/unit/market/test_data_status_view_sql.py"
  - "list_files test/load/test_167_data_status_nfr.py in ."
  - "grep def check_minute_session_mass|def select_judged_session|def minute_session_mass|def read_minute_session_mass in src/manta_trading/cli/commands/minute_session_mass.py"
  - "grep hold_timers|release_timers in ."
  - "grep (hold_timers|release_timers)\\( in scripts"
  - "grep mt-minute-pass|minute-pass|mt-accounting|systemctl (stop|start|enable|disable) in deploy/sudoers.d"
  - "grep def hold_timers|def release_timers|systemctl|TIMERS|SERVICES|def _run|wait in scripts/upgrade_production.py"
  - "grep --minute|--daily|--symbols|--list|granularities\\s*=|is refused|refuse|Refus|symbol.*scope in src/manta_trading/cli/commands/data.py"
  - "list_files **/backup_metadata* in ."
  - "grep EXCLUDED_RUNTIME_TABLES|SYMBOL_TABLES_NOT_MOVED|MINUTE_MIGRATIONS\\b|_fetch_status_check_sql|def _build_data_status_view_sql|\"073_|\"072_|\"074_|include_daily_branch|_STATUS_VALUES|PROVIDER_HOLE|FAILED_RETRYABLE in ."
  - "grep MINUTE_MIGRATIONS|_fetch_status_check_sql|def _build_data_status_view_sql|\"07[0-9]_|\"06[0-9]_|include_daily_branch|def _interval_literal|DATA_STATUS_VIEW|CREATE OR REPLACE VIEW data_status|LOCK TABLE data_status in src/manta_trading/market/schema/migrations/minute.py"
  - "grep 073_minute_ohlcv_provider|len\\(MINUTE_MIGRATIONS\\)|MINUTE_MIGRATIONS\\[-1\\]|\"073_|LAST_MIGRATION|074 in test"
  - "grep iter_symbol_frames|write_masks\\(|schedule_for\\(|is_firing_day\\(|parse_firing_days\\(|minute_firing_days in ."
  - "grep 13:05|13\\.05|1305 in deploy"
  - "grep acquisition_state in src/manta_trading/market/schema/migrations"
  - "list_files deploy/{install-production.sh,lib/env_add_keys.sh,lib/env_value.sh,manta-trading.env.example,sudoers.d/manta-ops} in ."
  - "grep class LastAttemptOutcome|SUCCESS|EMPTY|TRANSIENT_FAILURE|NEVER|= \"[a-z_]+\" in src/manta_trading/data/acquisition/outcomes.py"
  - "grep _env_commit|^env_add_keys\\(\\)|^env_remove|^[a-z_]+\\(\\) \\{|^\\w+\\(\\) in deploy/lib"
  - "grep MT_MINUTE_PROVIDER|MT_MINUTE_HISTORY_START|MT_MINUTE_FIRING_DAYS|MT_ALPACA|enable|UNITS|units=|\\.timer|header|usage|nothing|env_add_keys|env_value|service.*env|EnvironmentFile in deploy/install-production.sh"
  - "grep MT_MINUTE_PROVIDER|MT_MINUTE_HISTORY_START|MT_MINUTE_FIRING_DAYS|MT_ALPACA in ."
  - "list_files {.env_sample,.env.example,.env} in ."
  - "grep MT_MINUTE_PROVIDER|MT_MINUTE_HISTORY_START|MT_MINUTE_FIRING_DAYS|MT_ALPACA|minute_provider|minute_history_start|minute_firing_days|build_minute_provider|EodhdMinute|providers in test/unit/cli/commands/test_minute_scorecard_command.py"
  - "grep MT_|ALPACA|alpaca in .env_sample"
  - "grep MT_ALPACA|alpaca_api|ALPACA in deploy/manta-trading.env.example"
  - "grep historical_minute\\.providers|historical_minute\\.processor|historical_minute import processor|daemon\\.minute\\b|daemon import minute\\b|minute_sessions|gaps\\.repair_921|repair_921|actionable_gap_selector|gaps import actionable|probe_eodhd_chunk_size|capture_eodhd_fixture|repair_921_minute_sessions|cuto\u2026 in test"
  - "grep historical_minute\\.providers|historical_minute\\.processor|daemon\\.minute\\b|daemon import minute\\b|minute_sessions|gaps\\.repair_921|actionable_gap_selector|gaps import actionable|EODHD_INTRADAY|MINUTE_PROVIDER_PUBLICATION_LAG|MinutePassOutcome|MinuteFailureKind|MinutePassPhase|_insert_minute_bars|Rat\u2026 in src"
  - "grep historical_minute\\.providers|historical_minute\\.processor|daemon\\.minute\\b|minute_sessions|gaps\\.repair_921|actionable_gap_selector|EODHD_INTRADAY|MINUTE_PROVIDER_PUBLICATION_LAG|MinutePassOutcome|MinuteFailureKind|MinutePassPhase|_insert_minute_bars|RateLimitInfo|MinuteProviderName|minute_coverage \u2026 in src/manta_trading/market/timescale_minute_db.py"
  - "grep historical_minute\\.providers|historical_minute\\.processor|daemon\\.minute\\b|minute_sessions|gaps\\.repair_921|actionable_gap_selector|EODHD_INTRADAY|MINUTE_PROVIDER_PUBLICATION_LAG|MinutePassOutcome|MinuteFailureKind|MinutePassPhase|RateLimitInfo|MinuteProviderName|minute_coverage import in src/manta_trading/data/gaps/update_data_gaps.py"
  - "grep historical_minute\\.providers|historical_minute\\.processor|daemon\\.minute\\b|minute_sessions|gaps\\.repair_921|actionable_gap_selector|EODHD_INTRADAY|MINUTE_PROVIDER_PUBLICATION_LAG|MinutePassOutcome|MinuteFailureKind|MinutePassPhase|RateLimitInfo|MinuteProviderName|minute_coverage import in src/manta_trading/market/maintenance/coverage_rebuild.py"
  - "grep historical_minute\\.providers|historical_minute\\.processor|daemon\\.minute\\b|minute_sessions|gaps\\.repair_921|actionable_gap_selector|EODHD_INTRADAY|MINUTE_PROVIDER_PUBLICATION_LAG|MinutePassOutcome|MinuteFailureKind|MinutePassPhase|RateLimitInfo|MinuteProviderName|minute_coverage import in src/manta_trading/market/maintenance/cagg_repair.py"
  - "grep historical_minute\\.providers|historical_minute\\.processor|daemon\\.minute\\b|minute_sessions|gaps\\.repair_921|actionable_gap_selector|EODHD_INTRADAY|MINUTE_PROVIDER_PUBLICATION_LAG|MinutePassOutcome|MinuteFailureKind|MinutePassPhase|_insert_minute_bars|RateLimitInfo|MinuteProviderName|minute_coverage \u2026 in test/integration/test_cagg_repair_target_next.py"
  - "grep provider\\s+(IN|=\\s*ANY)|CHECK\\s*\\(\\s*provider|provider_check|minute_ohlcv_provider|'eodhd' in src/manta_trading/market/schema/migrations"
  - "grep ^from|^import|providers|processor in src/manta_trading/data/historical_minute/__init__.py"
  - "grep class OffTape\\b|ALL\\s*=|MINUTE_EXIT_OK|def minute_pass_exit_code|def pass_run_outcome_for_minute|COVERAGE_BUCKET_ORIGIN\\s*[:=]|NEXT_ROLLUP_VIEWS\\s*[:=]|ROLLUP_VIEWS\\s*[:=]|class ProviderResponseError|def _pull_fetch_inner|def run_step|def run_steps|class StepRunner|def make_step in src"
  - "grep ^[A-Z_]+_VIEW\\w*\\s*(:[^=]+)?=\\s*\"|_OHLCV_VIEW\\s*[:=]|minute_\\w+_ohlcv\" in src/manta_trading/constants.py"
  - "grep OnCalendar|Description|^#.*(UTC|firing) in deploy/systemd"
  - "list_files project-documents/user/{runbooks,notes}/*{100,200,179-cutover,179-health,921-cutover}* in ."
  - "grep ^## \\[?Unreleased|^## Unreleased in CHANGELOG.md"
  - "grep maintenance|def run_steps|def step|class Step|PASS|def check_|def _check|NOT_RUN|verify in scripts/cutover_179_checks.py"
  - "grep chunk_time_interval|create_hypertable\\(\\s*'?minute_ohlcv|INTERVAL '7 days'|interval_length|7 days in src/manta_trading/market/schema/migrations/minute.py"
  - "grep \\.log|\\.md|cutover.*notes|notes/|NOTES|def _report_path|write_report|report_path in scripts/cutover_common.py"
  - "grep PASS|FAIL|verdict|\\.log|\\.md in project-documents/user/notes/2026-12-26-125803-179-cutover.log"
  - "grep notes|\\.md\"|\\.log\"|_cutover\\.|-cutover in scripts/cutover_179_minute_restore.py"
  - "grep compute_k_factor\\(|def read_daily_volume|adjusted_close|k_factor|as.traded|as_traded in src/manta_trading/data/quality"
  - "grep current shares|in current|adjusted for splits|split-adjusted|raw (price|prices)|as traded|as-traded|unadjusted in src/manta_trading/data"
  - "list_files test/**/{test_cutover_267,test_migration_051_052}*.py in ."
  - "grep install-production|install_production|\\bcutover_|scripts/|mt-run|NOPASSWD in deploy/sudoers.d/manta-ops"
  - "grep ExecStart|TimeoutStopSec|TimeoutStartSec|KillMode|Restart in deploy/systemd/mt-minute-pass.service"
  - "grep MAINTENANCE_URL|maintenance_url|maintenance URL in scripts"
  - "grep MT_RUN_LOAD_TESTS|test/load|pytest.*load in .github"
  - "grep BUDGET|_SECONDS\\s*=|median|7\\.8|3\\.9 in test/load/test_167_data_status_nfr.py"
  - "grep MINUTE_OHLCV_CHUNK_INTERVAL\\s*[:=]|MINUTE_CAGG_CHUNK_INTERVAL\\s*[:=]|CHUNK_INTERVAL\\s*[:=] in src/manta_trading/constants.py"
  - "grep historical_minute\\.providers|historical_minute\\.processor|historical_minute import processor|daemon\\.minute\\b|daemon import minute\\b|daemon\\.minute_sessions|gaps\\.repair_921|actionable_gap_selector|EODHD_INTRADAY|MINUTE_PROVIDER_PUBLICATION_LAG|MinutePassOutcome|MinuteFailureKind|MinutePassPhase|min\u2026 in scripts"
  - "list_files .github/workflows/* in ."
  - "grep write_minute_data_bulk in ."
  - "list_files project-documents/user/architecture/140-slices.data-quality-operations.md in ."
  - "grep def _insert_minute_bars|import.*_insert_minute_bars|_insert_minute_bars\\b.*import|from .* import .*_insert_minute_bars in test"
  - "grep pass_runs.*outcome|outcome.*CHECK|CHECK.*outcome|COMPLETE_QUOTA|PROVIDER_UNAVAILABLE|'INCOMPLETE'|'FAILED' in src/manta_trading/market/schema/migrations"
  - "grep 13:05|MT_MINUTE_FIRING_DAYS|MT_MINUTE_PROVIDER|MT_MINUTE_HISTORY_START in README.md"
  - "grep 13:05|MT_MINUTE_FIRING_DAYS|MT_MINUTE_PROVIDER|MT_MINUTE_HISTORY_START in docs"
  - "grep 13:05|MT_MINUTE_FIRING_DAYS|MT_MINUTE_PROVIDER|MT_MINUTE_HISTORY_START in project-documents/user/runbooks"
  - "grep 13:05|MT_MINUTE_FIRING_DAYS|MT_MINUTE_PROVIDER|MT_MINUTE_HISTORY_START in project-documents/user/architecture"
  - "grep select_judged_session|judged_session|firing_times|HEALTH_MINUTE_SESSION_COLLECTION_LAG|MINUTE_PASS_FIRING_TIMES_UTC in src/manta_trading/cli/commands"
  - "list_files test/**/{test_loader,test_plan,test_identity,test_gap_rows,test_trade_bars,test_alpaca_symbols,test_alpaca_trades_batch,test_minute_exit,test_stop_request,test_health_minute_loads,test_health_minute_loads_query,test_cutover_180,test_cutover_180_checks,test_minute_refresh_job,test_alpaca_minutes_pull\u2026 in ."
  - "list_files src/manta_trading/data/historical_minute/**/*.py in ."
  - "list_files src/manta_trading/data/acquisition/daemon/**/*.py in ."
  - "list_files scripts/*{921,eodhd,minute_volume,cut_minute,cutover_179,cutover_common,backup_metadata,upgrade_production,check_api_docs,measure_off_tape}* in ."
  - "list_files test/**/{test_cutover_267,test_migration_051_052,test_script_loader,script_loader,test_cutover_176,test_cutover_301,test_cutover_304_first_purchase,test_provision_tick_lib,test_install_production,test_upgrade_production,test_api_docs_examples,test_167_data_status_nfr}*.py in ."
  - "grep MINUTE_PUBLISH|180_000|OFF_TAPE_SHARE_(FLOOR|CEILING)|COVERAGE_REPAIR_LOCK_KEYS|COVERAGE_BUCKET_INTERVAL|HEALTH_MINUTE_SESSION_COLLECTION_LAG|DAEMON_LOCK_TIMEOUT|ALPACA_MAX_PAGES|MINUTE_PASS_FIRING_TIMES_UTC|OVERNIGHT_VOLUME_FIRST_SESSION in src"
  - "grep def (advisory_lock|try_advisory_lock|cancel_safe)\\b|write_minute_data_bulk|def sweep_chunk|LOCK TABLE|def iter_symbol_frames|def write_masks|iter_symbol_frames\\(|write_masks\\( in src"
  - "grep class PassRunOutcome|COMPLETE_QUOTA|PROVIDER_UNAVAILABLE|INCOMPLETE|FAILED_RETRYABLE|class MinutePassPhase|class CycleReport|class MinutePassOutcome|class MinuteFailureKind|class RateLimitInfo|class MinuteProviderName|class CallType|INTRADAY in src"
  - "grep clear_walk_anchor|walk_anchor|firing_days|minute_firing_days|run_minute_cycle in src"
  - "grep pass_runs in src/manta_trading/market/schema"
  - "grep mark_inserted\\(|mark_days\\(|write_masks\\(|iter_symbol_frames\\(|chunk_masks\\(|build_session_window\\(|SessionWindow\\(|read_session_windows\\(|_extended_closes|read_symbol_volumes\\(|judge_session_volume\\( in ."
  - "grep status|sleep|class RetryPolicy|def request_with_retry|429|RETRY|retry_statuses|connect|read in src/manta_trading/api/http_retry.py"
  - "grep def (hold_timers|release_timers)|systemctl|mt-minute-pass|TIMERS|_TIMERS|timer in scripts/upgrade_production.py"
  - "list_files deploy/**/* in ."
  - "grep systemctl|NOPASSWD|mt-minute|minute-pass|install-production|env_add|manta in deploy/sudoers.d"
  - "grep 13:05|13:0|OnCalendar|minute-pass|minute_pass|MT_MINUTE|minute_provider|MINUTE_HISTORY in deploy"
  - "grep _env_commit|^[a-z_]+\\(\\)|env_add_keys|env_value|ENV_FILE|MT_ALPACA|usage|enable|UNITS|systemctl|--no-block|exit 1|die in deploy"
  - "grep def _pull_fetch_inner|ProviderResponseError|2004|run_minute_cycle|minute_firing_days|stop.when.done|--daily|--minute|def daemon_run|--verbose|--reset|cold in src/manta_trading/cli/commands/data.py"
  - "grep def _pull_fetch_inner|ProviderResponseError|def _cold|cold_symbol|def run_minute_refetch|def publish_symbol|minute_pull in src"
  - "list_files test/**/{test_runner,test_runner_pass_runs,test_pass_run_outcome_mappings,test_stop_when_done_invocations,test_state,test_runner_sigterm,test_daemon_run,test_daemon_list_drains,test_locking,test_off_tape_sweep_locks,test_off_tape_sweep,test_move_history_tables,test_symbol_table_inventory,test_schema\u2026 in ."
  - "grep hold_timers\\(|release_timers\\( in scripts"
  - "grep cancel_safe|def _insert_minute_bars|_insert_minute_bars in ."
  - "grep historical_minute\\.processor|historical_minute\\.providers|historical_minute import providers|daemon\\.minute_sessions|daemon\\.minute import|daemon import minute|gaps\\.repair_921|gaps\\.actionable_gap_selector|actionable_gap_selector|repair_921|from manta_trading\\.data\\.acquisition\\.daemon import minut\u2026 in test"
  - "grep hold_timers|release_timers|upgrade_production in test"
  - "grep historical_minute|daemon\\.minute|repair_921|actionable|minute_sessions|CallType|minute_firing_days|walk_anchor|clear_walk in scripts"
  - "grep historical_minute|daemon\\.minute|repair_921|actionable|minute_sessions|CallType|minute_firing_days|walk_anchor|clear_walk|hold_timers|minute_provider|minute_history_start|EODHD_INTRADAY|INTRADAY in scripts"
  - "grep cancel in src/manta_trading/data/acquisition"
  - "grep SIGTERM|signal\\.signal|def _on_signal|should_continue in src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep cancel_safe in ."
  - "grep from manta_trading\\.data\\.historical_minute(\\.processor|\\.providers| import providers)|from manta_trading\\.data\\.historical_minute\\.providers|build_minute_provider|from manta_trading\\.data\\.historical_minute\\.processor|from manta_trading\\.data\\.gaps import|from manta_trading\\.data\\.gaps\\.actionable|\u2026 in ."
  - "grep eodhd|EODHD|intraday|INTRADAY|processor|provider|DataProcessor|minute_sessions|daemon|GapRow in scripts"
  - "grep GapRow|pick_most_recent_actionable_gap|from manta_trading\\.data\\.historical_minute import processor|historical_minute import .*processor|DataProcessor in src"
  - "grep session_open_utc|session_close_utc in src/manta_trading/market/schema"
  - "grep reject_renamed_settings|minute_provider|minute_history_start|minute_firing_days|_RENAMED|RENAMED|MT_MINUTE in src/manta_trading/config/__init__.py"
  - "grep SYMBOL_TABLES_NOT_MOVED|EXCLUDED_RUNTIME_TABLES|def _build_data_status_view_sql|def _fetch_status_check_sql|MINUTE_MIGRATIONS\\s*[:=]|def compute_missing_minute_sessions|MT_RUN_LOAD_TESTS in ."
  - "grep _build_data_status_view_sql|_build_data_status|data_status in test/unit/market/test_data_status_view_sql.py"
  - "grep load|MT_RUN_LOAD_TESTS|run_tests in .github"
  - "grep def _data_status_doc_comment|STALE|index|delist in src/manta_trading/market/schema/migrations/minute.py"
  - "grep CREATE TABLE IF NOT EXISTS (acquisition_state|data_gaps|instruments)\\b|PRIMARY KEY \\((symbol|granularity|provider|symbol, granularity)|PROVIDER_HOLE\\s*=|class FetchStatus|UNIQUE \\(|acquisition_state_pkey|data_gaps_pkey in src/manta_trading"
  - "list_files .github/**/* in ."
  - "grep class OffTape\\b|ALL = |asyncio\\.run\\(|\\.fetch\\(|AlpacaTradesClient\\(|chunk_time_interval|MINUTE_CHUNK|CHUNK_INTERVAL|def run_steps|def run_step|class StepRunner|class Step\\b in ."
  - "list_files project-documents/user/{runbooks,notes,architecture}/*{100,200,140,921-cutover,179-cutover,cutover}*.md in ."
  - "list_files {docs/api/reference.md,docs/api/agents.md,docs/api/openapi.json,CHANGELOG.md,README.md,test/fixtures/alpaca_trades/**,test/unit/cli/commands/test_health_minute_loads.py,test/unit/data/acquisition/alpaca_minutes/**} in ."
  - "grep COVERAGE_BUCKET_ORIGIN\\s*[:=]|Thursday|origin|2000-01-0|1970-01-01 in src/manta_trading"
  - "grep ^def |^class |^[A-Z_]+ *[:=] in scripts/cutover_179_checks.py"
  - "grep ^def |^class |^[A-Z_]+ *[:=] in scripts/cutover_common.py"
  - "grep \"repair-coverage\"|\"rebuild-coverage\"|\"--verify\"|\"minute-volume\"|def caggs|\"caggs\"|\"verify\" in src/manta_trading/cli"
  - "grep ^MINUTE_[A-Z_]*VIEW[A-Z_]*\\s*:|^MINUTE_CAGG[A-Z_]*\\s*[:=]|MINUTE_CAGG_VIEWS|MINUTE_ROLLUP[A-Z_]*\\s*[:=]|_VIEWS\\s*[:=]|family in src/manta_trading/constants.py"
  - "grep 2026, 12, 4|2026-12-04|date\\(2026, 12, 4\\)|DEC_4|DECEMBER_4|session_4|FRIDAY in test/unit/data/quality/test_minute_volume.py"
  - "grep RateLimitInfo|prints.*eligible|\"eligible\"|prints: |prints=|\\bPrints\\b in src"
  - "grep run_minute_cycle|minute_pass_outcome|minute_trailing|_minute_cycle in test"
  - "grep walk_anchor|firing_days|is_firing_day|minute_firing|FIRING_DAYS|schedule_for\\(|13:05|MINUTE_PASS_FIRING|clear_walk_anchor|minute_pass_outcome|trailing_required in test"
  - "grep run_minute_cycle in test/load"
  - "grep clear_walk_anchor|walk_anchor_at=|walk_anchor|minute_firing_days|firing_days|is_firing_day|_minute_firing in test"
  - "grep advisory_lock|try_advisory_lock|def move_history|LOCK|SYMBOL_TABLES_NOT_MOVED in src/manta_trading"
  - "grep try_advisory_lock|advisory_lock\\( in src/manta_trading"
  - "grep provider\\s+IN\\s*\\(|provider_check|CHECK \\(provider|provider.*CHECK|MinuteProviderName|_provider_values|PROVIDER_CHECK in src/manta_trading/market/schema"
  - "list_files .env in ."
  - "grep ^\\s*(export\\s+)?MT_MINUTE_(PROVIDER|HISTORY_START|FIRING_DAYS)\\s*= in /home/manta/source/repos/manta/trading-data/.env"
  - "grep ^(MINUTE_PROVIDER_PUBLICATION_LAG|EODHD_INTRADAY_[A-Z_]+)\\s*[:=]|^MINUTE_PASS_[A-Z_]+\\s*[:=] in src/manta_trading/constants.py"
  - "grep eodhd_intraday in src"
  - "grep Timeout|ExecStart|Type=|Restart in deploy/systemd/mt-minute-pass.service"
turns: 199
promptTokens: 14063188
cachedTokens: 13448153
cacheWriteTokens: 614885
completionTokens: 390295
durationSeconds: 1688.0
costUsd: 1.969165
runId: run-20261226-p5-458f0990
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: wrong-claim
    summary: "Design and tasks disagree on what a 429 or an unreadable answer ends the pass as"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:129-136"
  - id: F002
    severity: concern
    category: existing-code
    summary: "`cancel_safe` does not exist"
    location: "src/manta_trading/market/maintenance/cagg_parity.py:169"
  - id: F003
    severity: concern
    category: ci-gating
    summary: "The restated load-test NFR has no CI gate, and the file does not say so"
    location: ".github/workflows/ci.yml"
  - id: F004
    severity: concern
    category: commit-markers
    summary: "Commit markers sit after 27 of 28 tasks"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:94"
  - id: F005
    severity: concern
    category: test-coverage
    summary: "Task 5 leaves out a test file that design D11 names for rewrite"
    location: "test/unit/market/test_data_status_view_sql.py:39"
  - id: F006
    severity: concern
    category: error-handling
    summary: "Client errors with no named outcome fall through to FAILED"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:331"
  - id: F007
    severity: concern
    category: release-sequencing
    summary: "Removed settings in the checkout's `.env` are neither removed nor checked"
    location: "src/manta_trading/config/__init__.py:32"
  - id: F008
    severity: concern
    category: sequencing
    summary: "The wait step can fail on the previous run's FAILED pass"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:465"
  - id: F009
    severity: concern
    category: coverage
    summary: "Nothing verifies that loaded sessions hold `alpaca` bars"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:466"
  - id: F010
    severity: concern
    category: proportionality
    summary: "Several tasks are too large for their effort"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:458"
  - id: F011
    severity: concern
    category: docs-coverage
    summary: "Task 27's grep criterion fails on lines no task rewrites"
    location: "README.md:340"
  - id: F012
    severity: concern
    category: error-handling
    summary: "`reject_renamed_settings` is written for one Kalshi prefix"
    location: "src/manta_trading/config/__init__.py:62"
  - id: F013
    severity: concern
    category: state-consistency
    summary: "A renamed symbol's staging mark is not cleared, so its re-pull is skipped"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:230"
  - id: F014
    severity: concern
    category: sequencing
    summary: "Task 5's test depends on an anchored pass that later tasks build"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:157"
  - id: F015
    severity: concern
    category: missing-callers
    summary: "Task 16 changes two helpers' arguments but names one caller"
    location: "src/manta_trading/data/quality/off_tape_store.py:105"
  - id: F016
    severity: concern
    category: missing-requirement
    summary: "Task 12's database-week origin is not given, and the code has a conflicting one"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:266"
  - id: F017
    severity: concern
    category: design-drift
    summary: "Task 14 adds a rule to the single-statement delete that the design does not contain"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:295"
  - id: F018
    severity: concern
    category: sequencing
    summary: "Task 25's wait can never finish if the first history week is all kept"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:465"
  - id: F019
    severity: concern
    category: sequencing
    summary: "A rerun after the timer is enabled never starts the pass"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:470"
  - id: F020
    severity: concern
    category: proportionality
    summary: "The breakdown has 29 tasks and 27 commits, and some tasks are over-sized"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:376"
  - id: F021
    severity: note
    category: wrong-claim
    summary: "Task 6 names three tests for 2026-12-04; only one asserts that span"
    location: "test/unit/data/quality/test_minute_volume.py:46"
  - id: F022
    severity: note
    category: wrong-claim
    summary: "Task 23 says ten cutover scripts call the hold and release functions; 14 do"
    location: "scripts/upgrade_production.py:75"
  - id: F023
    severity: note
    category: existing-code
    summary: "Task 23's test file does not exist, and the task does not say to create it"
    location: "scripts/upgrade_production.py:75"
  - id: F024
    severity: note
    category: sequencing
    summary: "Task 12 names the week's origin only as \"the chunk interval\""
    location: "src/manta_trading/constants.py:707"
  - id: F025
    severity: note
    category: wrong-claim
    summary: "Task 9 names the outcome column `outcome`; the table column is `last_attempt_outcome`"
    location: "src/manta_trading/market/schema/migrations/minute.py:1490"
  - id: F026
    severity: note
    category: documentation
    summary: "`.env_sample` still lists the removed setting, and the Alpaca keys are commented out"
    location: ".env_sample:45"
  - id: F027
    severity: note
    category: duplication
    summary: "Two definitions of the minute exit codes until Task 20"
    location: "src/manta_trading/data/acquisition/daemon/minute.py:106"
  - id: F028
    severity: note
    category: ambiguity
    summary: "Task 4 does not say whether `fetch_batch` is async"
    location: "src/manta_trading/data/historical_minute/alpaca_trades.py:143"
  - id: F029
    severity: note
    category: existing-code
    summary: "Task 16 makes the filter required but names one caller"
    location: "src/manta_trading/market/maintenance/off_tape_sweep.py:189"
  - id: F030
    severity: note
    category: sequencing
    summary: "Task 5's integration test relies on an \"anchored pass\" that Task 18 creates"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:157"
  - id: F031
    severity: note
    category: documentation
    summary: "Some \"Decided during the breakdown\" items are not in the design"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:58"
  - id: F032
    severity: note
    category: test-coverage
    summary: "`test_firing_schedule.py` pins more weekday rules than Task 21 names"
    location: "test/unit/test_firing_schedule.py:34"
  - id: F033
    severity: note
    category: conventions
    summary: "Basename rule is already broken for two files the plan extends"
    location: "test/unit/data/test_locking.py"
  - id: F034
    severity: note
    category: precondition
    summary: "Slice 179's cutover has not reported PASS yet"
    location: "project-documents/user/notes/2026-12-26-125803-179-cutover.log"
  - id: F035
    severity: note
    category: wrong-claim
    summary: "The design's session count for 2026-12-26 is 14, not 16"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:473"
  - id: F036
    severity: note
    category: coverage
    summary: "The WAL-growth risk has no check"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:675"
  - id: F037
    severity: note
    category: process
    summary: "Task 20's scripts import check needs the script loader"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:395"
  - id: F038
    severity: pass
    category: coverage
    summary: "Every design Test Cases bullet has a task"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:604"
  - id: F039
    severity: note
    category: existing-code
    summary: "Task 4 does not say the new client method is async"
    location: "src/manta_trading/data/historical_minute/alpaca_trades.py:143"
  - id: F040
    severity: note
    category: wrong-claim
    summary: "Task 6 overstates the tests that change, and leaves the new field's plumbing unstated"
    location: "test/unit/data/quality/test_minute_volume.py:47"
  - id: F041
    severity: note
    category: wrong-claim
    summary: "Task 12's test sentence is false about the calendar"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:271"
  - id: F042
    severity: note
    category: test-coverage
    summary: "Task 13 tests only the high side of the 1% rule"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:283"
  - id: F043
    severity: note
    category: wording
    summary: "Task 11's lock sentence reads backwards"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:247"
  - id: F044
    severity: note
    category: existing-code
    summary: "Task 19 adds a second `run_minute_refetch` without saying the old one goes"
    location: "src/manta_trading/data/acquisition/daemon/minute.py:1147"
  - id: F045
    severity: note
    category: test-coverage
    summary: "Task 20 does not name the replacement for `_insert_minute_bars` in the off-tape test"
    location: "src/manta_trading/data/acquisition/daemon/minute.py:1502"
  - id: F046
    severity: note
    category: design-drift
    summary: "Task 21 adds a three-hour lag that the design does not state"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:407"
  - id: F047
    severity: note
    category: sequencing
    summary: "Task 25's wait blocks for about a day in one command"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:465"
  - id: F048
    severity: note
    category: existing-code
    summary: "Task 25 reuses `cutover_179_checks.py`, whose bar and gap judges assume EODHD only"
    location: "scripts/cutover_179_checks.py:141"
  - id: F049
    severity: note
    category: test-coverage
    summary: "Nothing tests the timer starting a new pass"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:337"
  - id: F050
    severity: note
    category: convention
    summary: "`test_locking.py` already exists in both tiers"
    location: "test/unit/data/test_locking.py"
  - id: F051
    severity: note
    category: wording
    summary: "Task 27 does not name which \"Architecture 140\" file to edit"
    location: "project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:495"
  - id: F052
    severity: pass
    category: coverage
    summary: "Every Test Cases entry in the design has a named task test"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:606-669"
  - id: F053
    severity: pass
    category: existing-code
    summary: "Named existing code and tests match the task file's claims"
    location: "deploy/sudoers.d/manta-ops:21"
---

# Review: tasks — slice 180

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 30 findings | $1.0700 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 28 findings | $0.8956 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 25 → 20 findings | $0.0036 |

## Findings

### [CONCERN] Design and tasks disagree on what a 429 or an unreadable answer ends the pass as

D1 (lines 129–136) ends the pass as **incomplete** after ten 429s, after an unreadable answer, and after retried 502–504 failures. The Test Cases (lines 614–617) say the same. D10 (lines 367–369) says a provider failure records PROVIDER_UNAVAILABLE. Task 17 (task file line 336) follows D10: "ten 429 answers and an unreadable page give provider unavailable." The task file's "Decided during the breakdown" (line 48) says the design was updated to match, but D1 and the Test Cases were not. Task 4 line 136 only says "Ten in a row raise," so it does not settle the question. A junior agent would have to pick one. Update D1 and the Test Cases, then make Task 17 and its test agree.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A provider failure is recorded under two different outcomes" (project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:131)

D1 (lines 131-132 and 134-135) and the Test Cases (lines 614-617) say ten 429 answers in a row, and an answer that cannot be read, end the pass as `INCOMPLETE`. D10 (line 367) and Task 17 (line 336) instead record `PROVIDER_UNAVAILABLE` for a provider failure, and Task 17 gives that outcome for an unreadable page. The task file's Context Summary (line 59) says the design was updated to match, but D1 and the Test Cases were not. An implementer who follows the Test Cases gets the opposite outcome from Task 17. Pick one, and update D1 and the Test Cases to match.

### [CONCERN] `cancel_safe` does not exist

Task 17 line 326 says `request()` "cancels the registered connection's statement with `cancel_safe`," as though the helper existed. A repo-wide search finds the name only in the task file. The existing cancel is `cancel_conn.execute("SELECT pg_cancel_backend(%s)", (pid,))` at cagg_parity.py:169. The task should either create `cancel_safe` and say where it goes, or use that pattern. The signal-safety requirement comes from D4 (design lines 211–213).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 17 names a helper that does not exist" (project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:326)

`request()` is said to cancel the registered statement "with `cancel_safe`". No `cancel_safe` exists anywhere in the repository outside this task file. The SIGTERM path that Tasks 10, 17 and 18 depend on therefore has no defined implementation. The task must say to write the helper, over psycopg's cancel API, and state what "safe to call from a signal handler" requires.

### [CONCERN] The restated load-test NFR has no CI gate, and the file does not say so

Design lines 537–539 restate the NFR (median under 3.9 s, `test/load/test_167_data_status_nfr.py` with `MT_RUN_LOAD_TESTS=1`). Tasks 5 (line 161) and 28 (line 507) run it by hand. `.github/workflows/ci.yml` does not set `MT_RUN_LOAD_TESTS` or run `test/load`, and the task file has no CI task and no statement that the load test is manual. Either add a task that gates on it, or state that load tests run by hand in this repo, as the other load tests do.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The NFR load test has no CI gate" (.github/workflows/ci.yml)

The design restates the `data_status` NFR (median under 3.9 s). Tasks 5 and 28 run `test/load/test_167_data_status_nfr.py` by hand. `.github/workflows/ci.yml` does not mention load tests or `MT_RUN_LOAD_TESTS`, and the breakdown has no CI task. The gate is therefore left implicit. Add a CI wiring task, or state in Task 5 that this NFR stays a manual gate, following the repository's current convention.

### [CONCERN] Commit markers sit after 27 of 28 tasks

The markers are at lines 94, 111, 121, 141, 163, 175, 190, 208, 224, 242, 259, 274, 288, 306, 314, 322, 340, 358, 374, 398, 413, 426, 439, 456, 475, 486 and 512. Task 1 (line 94) commits fixtures that no test reads until Task 2, and Task 3 (line 121) commits a function with no caller until Task 8. The conventions ask for markers at working, tested points. About six would do: after Task 2 (bars, with the Task 1 fixtures), after Task 10 (a session publishes end to end), after Task 14 (history), after Task 19 (pass and rebuild), after Task 20 (removal), and at Task 28.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Commit markers follow nearly every task" (project-documents/user/tasks/180-tasks.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:94)

Tasks 1 to 26 and 28 carry a `**Commit**:` marker, 27 in all. The rule is markers at working, tested points, not after every task. Keep markers after Tasks 5, 10, 14, 17, 20 and 25, and remove the rest. Each kept point should be one where the tests of that group pass.

### [CONCERN] Task 5 leaves out a test file that design D11 names for rewrite

Design lines 423–424 name `test_data_status_view_sql.py` for the migration 074 change. The file pins `_build_data_status_view_sql` variants. Task 5 line 153 and its success criteria (lines 160–161) list other files and omit it. State whether it changes: the new flag keeps the old variants, so the file may need only a new assertion for the 074 variant.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 5 misses the `data_status` doc comment and `test_data_status_view_sql.py`" (src/manta_trading/market/schema/migrations/minute.py:698)

The doc comment that the migration reissues says "The anchor is written when a pass OPENS". After D10 the anchor is written only when a session is due, so the comment becomes false. `test/unit/market/test_data_status_view_sql.py:344` pins the comment ("it must not lie"), and D11 lists that test as rewritten. Task 5 names neither the comment nor the test.

### [CONCERN] Client errors with no named outcome fall through to FAILED

Task 17 line 331 says "anything else is raised," and Task 18 line 355 records a raised error as FAILED with exit 3. D10 (line 368) reserves FAILED for a refused key. Some client errors have no outcome in either document: a 400 that names no ticker (Task 4 line 129), a repeated page token, and the page limit (Task 4 line 130; design line 618, "the pull stops with an error"). As written, these reach the runner as raised errors and read as a refused key. Name an outcome for each error, or map all of them to one type that becomes PROVIDER_UNAVAILABLE.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Removed settings in the checkout's `.env` are neither removed nor checked

`Settings` reads `.env` from the working directory (`ENV_FILE = ".env"` at line 32, `env_file=ENV_FILE` at line 110), and `reject_renamed_settings` raises when a removed name is set there (lines 120–125). Task 24 line 446 removes the three settings only from the service's env file. The cutover reads keys from the checkout's `.env` (Task 25, line 462), and the walkthrough runs `mt` from the checkout (design lines 573–576, 580). If the checkout's `.env` still holds `MT_MINUTE_FIRING_DAYS`, `MT_MINUTE_PROVIDER` or `MT_MINUTE_HISTORY_START`, every `mt` command run there raises after the release. The check step should refuse and name any such line, or remove it with `env_remove_keys`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The wait step can fail on the previous run's FAILED pass

The wait "fails when the newest pass is `FAILED`" (line 465; design lines 472–473). The walkthrough says to rerun the command after any failure (design line 564). The rerun starts the pass with `systemctl start --no-block` (line 464) and begins polling at once. Until the new pass opens its own `pass_runs` row, the newest row is the previous run's FAILED row, so the first poll can fail before the new pass has started. The step should only consider passes that started after it began, or wait until a newer row exists.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Nothing verifies that loaded sessions hold `alpaca` bars

Design line 518 requires that every completed session from 2026-12-07 on has bars with provider `alpaca`. Task 25's wait and verify steps (lines 465–466) check ledger status, volume, rollups, gap rows, caggs, the API, the timer and health. None of them queries `minute_ohlcv.provider`. Add a verify item: for each `loaded` session, the span holds bars of provider `alpaca` and no `eodhd` bars.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Several tasks are too large for their effort

- **Task 25** (effort 4, lines 458–475): one script with six cutover steps, eight verification items and seven unit tests. Split into (a) check and release (lines 461–463) and (b) timer, wait and verify (lines 464–466, 472).
- **Task 18** (lines 342–358): the runner's minute cycle, the exit mapping, the CLI refusal and eight test files. Split the CLI refusal and `--verbose` (line 351) from the runner (lines 345–350).
- **Task 19** (lines 360–374): `publish_symbol`, `run_minute_refetch`, and the `_pull_fetch_inner` rewiring with the rest of the command. Split the publish path from the command.
- **Task 20** (lines 376–398): deletions in `src/`, `scripts/`, settings, tests and comments. Split `src/` from the rest.
- **Task 21** (lines 400–413): timer, firing-day removal across six files, and the judging rule. Split the timer and judging from the firing-day removal.
- Merge **Task 3** (effort 1) into **Task 2**; both are pure functions tested on fixtures.
- Merge **Task 26** (effort 1) into **Task 27**; both are docs.
- Tasks 5, 10 and 14 are large but cohesive; leave them.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 27's grep criterion fails on lines no task rewrites

The grep at task line 499 must find only past text. It still finds current text in:
- `README.md:340` and `:346`: the `mt data overview` example shows "minute 13:05 on Sat" and "minute Sat 09-19 13:05." Task 27's README bullet (line 496) does not cover these.
- `docs/api/reference.md:2188–2190`: the operations example shows cadence "13:05," the next firing at 13:05, and "not a firing day." Task 26 (lines 479–482) does not name these lines.
- `project-documents/user/architecture/140-arch.data-quality-operations.md:287, 339, 1262, 1264, 2063`: current text about `MT_MINUTE_HISTORY_START` and `MT_MINUTE_FIRING_DAYS`.

Task 27 line 495 says "Architecture 140" and names no file. The slice-plan entry is in `140-slices.data-quality-operations.md` (the frontmatter parent), and the architecture text is in `140-arch...`. Name both files and these lines.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `reject_renamed_settings` is written for one Kalshi prefix

`_renamed_settings_in_use` scans only `MT_KALSHI_CANDLE_` (line 69), and the error text describes the Kalshi rename (lines 91–98). Task 20 line 387 says the function "gains a table of removed names," but does not say to generalise the scan or the message. Reusing it as is would build a "renamed to" list from the Kalshi prefix, which is wrong for the removed minute settings. Give the removed names their own exact-match check and message, and keep the Kalshi check.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A renamed symbol's staging mark is not cleared, so its re-pull is skipped

Task 10 deletes staged rows whose instrument now has another ticker and publishes nothing. It does not say that the symbol's `minute_stage_symbols` mark goes too. Task 8 (line 196) pulls only symbols with no mark, so a surviving mark makes the re-pull that Task 17 asks for skip the symbol. The next publish then has nothing staged for it, and the case at line 237 cannot pass. The task must clear both staging tables for that instrument and session.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 5's test depends on an anchored pass that later tasks build

"Index and delisted symbol after an anchored pass" needs a pass that writes a walk anchor (changed in Task 18) and a publish (Task 10). Task 5 runs before both. Move that case to Task 18 or 21, or say that the test inserts the `pass_runs` row directly.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 16 changes two helpers' arguments but names one caller

`write_masks` is called by `sweep_chunk` (`off_tape_sweep.py:217`) and by `mark_days` (`off_tape_store.py:151`). `mark_days` is the insert-path marker: `mark_inserted` runs from `timescale_minute_db.py:230`, and `test/integration/test_off_tape_marking.py:155` calls `mark_days`. `iter_symbol_frames` is called by `chunk_masks` (`off_tape_sweep.py:189`) and by `scripts/measure_off_tape_share.py:109`. Task 16 names only the script. Making the arguments required leaves the other callers wrong. The task must list them and say what each passes. It must also say whether the insert path marks alpaca rows. D2 says the detector no longer runs on new bars, and the `write_masks` filter is what stops it on the insert path.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 12's database-week origin is not given, and the code has a conflicting one

"Grouped by database week (Thursday to Wednesday in UTC, from the chunk interval)" names no origin. `src/manta_trading/constants.py:707` defines a 7-day origin of 2000-01-03, a Monday. `src/manta_trading/market/maintenance/cagg_parity.py:151` describes a 1970-01-01 grid, which is a Thursday. An implementer could pick either, and Task 12's expected result ("the first history week is 2026-12-03 and 2026-12-04") depends on the choice. State the origin, or read the real chunk bounds from the hypertable's chunk catalogue.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 14 adds a rule to the single-statement delete that the design does not contain

D4 (design lines 208-210) deletes symbols replaced in every session of a week with one statement, and the rest session by session. Task 14 adds an exception for weeks that hold a kept session, an already-listed session, or a session before 2023-06-20. The exception is needed, since a one-statement delete would remove a kept session's bars. But D4 is not updated, and the "Decided during the breakdown" list does not include it. Add it to D4.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 25's wait can never finish if the first history week is all kept

Wait ends when the first history week "is in the ledger with its rollups stamped". Task 11 (line 248) stamps only `loaded` and `replaced` rows, and the design says a `kept` session "needs no refresh". A week made only of kept sessions therefore never gets a stamp, and the step fails after an hour with no batch. The first week has two sessions, 12-03 and 12-04, so this can happen. The predicate should be "every replaced session in the week is stamped". Walkthrough step 3 (design line 575) needs the same change.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A rerun after the timer is enabled never starts the pass

The Timer step is the installer with `--enable-timer`, then `systemctl start --no-block mt-minute-pass.service` (line 464). Line 470 says a rerun with the timer already enabled "passes the step". If the run is killed between the enable and the start, the rerun passes without starting the pass, and the Wait step fails an hour later. The start is idempotent (starting an active unit does nothing), so it should run on every rerun.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The breakdown has 29 tasks and 27 commits, and some tasks are over-sized

Merge Task 3 (spelling, one function and one test file) into Task 2, which is also pure bar logic. Merge Tasks 15 and 16, both effort 1, into one task. Split Task 20: its deletions under `src/` and `scripts/` are separate from the settings removal and the comment rewrites. Task 18 (effort 3) also touches the runner, a new exit module, `cli/commands/data.py` and about ten test files. Its CLI change could be its own task.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 6 names three tests for 2026-12-04; only one asserts that span

Only `test_calendar_day_before_overnight_trading` (lines 46–51) asserts the span of 2026-12-04. Lines 53–56 use it only as the previous session of 12-07, and line 131 is a verdict-table row. Task 6 line 170 should name one test.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 23 says ten cutover scripts call the hold and release functions; 14 do

Task 23 line 432 says "ten cutover scripts call them." The grep finds 14: `cutover_046`, `063`, `069`, `083`, `172`, `173`, `174`, `176`, `234`, `301`, `303`, `304`, `921` and `922`. The conclusion (the signatures stay) still holds.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 23's test file does not exist, and the task does not say to create it

Task 23 line 434 names `test/unit/test_upgrade_production.py`, which does not exist. The tests that cover these functions are `test_cutover_176.py`, `test_cutover_301.py` and `test_cutover_304_first_purchase.py`. Say that the file is new.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 12 names the week's origin only as "the chunk interval"

Task 12 line 266 groups history by "database week (Thursday to Wednesday in UTC, from the chunk interval)." The chunk interval is `MINUTE_OHLCV_CHUNK_INTERVAL` (7 days, constants.py:409). The only week origin in code is `COVERAGE_BUCKET_ORIGIN` (line 707, 2000-01-03, a Monday), which gives Monday weeks and would fail the task's own test "the first history week is 2026-12-03 and 2026-12-04" (line 270). Name the chunk's epoch-aligned origin explicitly.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 9 names the outcome column `outcome`; the table column is `last_attempt_outcome`

`acquisition_state` has `last_attempt_outcome` with a CHECK allowing `empty`, `partial`, `success` and `transient_failure`, and a primary key of `(symbol, granularity, provider)`. Task 9 line 216 uses the wrong name. The values it writes are valid.

Reviewer: haiku-xhigh, run 1

### [NOTE] `.env_sample` still lists the removed setting, and the Alpaca keys are commented out

`.env_sample` line 45 has `# MT_MINUTE_PROVIDER=eodhd`, and lines 61–62 hold the Alpaca keys commented out. Neither Task 24 (which edits `deploy/manta-trading.env.example`) nor Task 27 names this file. Add it to Task 24.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two definitions of the minute exit codes until Task 20

`MINUTE_EXIT_OK` (line 106) and `minute_pass_exit_code` (lines 114–161) stay in `daemon/minute.py`, while Task 18 adds `MINUTE_EXIT_*` in `minute_exit.py` (task line 344). That breaks the define-once rule for the interval. Move the constants into `minute_exit.py` in Task 18 and import them in `minute.py`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 4 does not say whether `fetch_batch` is async

The existing `fetch` is `async def`, uses `httpx.AsyncClient`, and `request_with_retry` sleeps with `asyncio.sleep` (`api/http_retry.py:88`). Task 4 asks for an injected clock and sleep and a `should_continue` poll (lines 127, 133). Say whether `fetch_batch` is async and how the sleep is injected.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 16 makes the filter required but names one caller

`iter_symbol_frames` is called at `off_tape_sweep.py:189` and `scripts/measure_off_tape_share.py:109`, and `write_masks` at `off_tape_store.py:151` and `off_tape_sweep.py:217`. Task 16 line 318 names only the measurement script. Say that the sweep passes the same filter at its callers.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 5's integration test relies on an "anchored pass" that Task 18 creates

Line 157 asks for "Index and delisted symbol after an anchored pass." The walk anchor is set by Task 18 (line 346), which comes later. Say that Task 5's test sets the anchor directly.

Reviewer: haiku-xhigh, run 1

### [NOTE] Some "Decided during the breakdown" items are not in the design

Line 48 says the design was updated to match, but two items are not in it: the `daemon run` refusal message naming `--daily` (line 58), and the 10-day windows keeping their values with only their explanations changing (line 61; Task 20 line 389). Add them to the design, or drop the claim.

Reviewer: haiku-xhigh, run 1

### [NOTE] `test_firing_schedule.py` pins more weekday rules than Task 21 names

Task 21 line 408 names only "its daily-before-minute assertion." The weekday rules are also pinned at lines 34–50 (`parse_firing_days`), 59–63 (`Settings._parse_firing_days`), 71–76 (`is_firing_day`) and 223–239 (`schedule_for` with a days argument). Design D10 covers the change. Say so, and list them when they change.

Reviewer: haiku-xhigh, run 1

### [NOTE] Basename rule is already broken for two files the plan extends

`test_locking.py` exists in `test/unit/data/` and `test/integration/data/`, and `test_closing_print.py` exists in `test/unit/market/` and `test/integration/`. Tasks 7 (line 183) and 15 (line 311) add tests to both pairs. The conventions (line 69) forbid shared basenames across tiers, so note the existing pairs. None of the new test names collides with an existing file.

Reviewer: haiku-xhigh, run 1

### [NOTE] Slice 179's cutover has not reported PASS yet

The newest 179 cutover log has no PASS or FAIL line, and no `-179-cutover.md` exists yet. The check at Task 25 line 462 and the Phase 7 step (line 516) both refuse until that note says PASS. This is not a plan defect, but the release cannot start until it is true.

Reviewer: haiku-xhigh, run 1

### [NOTE] The design's session count for 2026-12-26 is 14, not 16

Design lines 473–474 say "On 2026-12-26 that is 16 sessions." From Monday 2026-12-07 through Thursday 2026-12-24 is 14 sessions, since Friday 2026-12-25 is a market holiday. Correct the figure or state the basis.

Reviewer: haiku-xhigh, run 1

### [NOTE] The WAL-growth risk has no check

The risk section (lines 677–678) says the history writes about 30 GB more database log a day and must stay under the growth alarm. No task or verify step checks the alarm. Add a verify item, or accept the risk in writing.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 20's scripts import check needs the script loader

Scripts are not a package (conventions, line 69). Importing a script runs its top-level code unless it has a `__main__` guard. Say to use `test/script_loader.py`, which exists.

Reviewer: haiku-xhigh, run 1

### [PASS] Every design Test Cases bullet has a task

I checked each bullet against the tasks. The bar rules are in Task 2, the 429 and retry cases in Task 4, staging and stop cases in Tasks 8 and 17, the publish lock and rename cases in Tasks 7 and 10, the span cases in Task 6, the gap rows in Task 9, identity and kept sessions in Tasks 13 and 14, the closing print in Task 15, the refresh job in Task 11, the installer and removed settings in Tasks 20 and 24, and release and timer in Tasks 23 and 25. Coverage has no gaps; the findings above concern wording, not missing tests.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 4 does not say the new client method is async

`AlpacaTradesClient.fetch` is `async` and uses `httpx.AsyncClient`. Its only caller, `src/manta_trading/data/quality/minute_scorecard.py:158`, runs it through `asyncio.run`, while the daemon and the loader are synchronous. Task 4 should say `fetch_batch` is async, and Task 17 should say how the synchronous loader drives it. `request_with_retry` also sleeps with `asyncio.sleep` (`src/manta_trading/api/http_retry.py:88` and `:102`), so Task 4's "injected sleep" must patch that or be the client's own wait.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 6 overstates the tests that change, and leaves the new field's plumbing unstated

Task 6 says "the three tests that use 2026-12-04 now expect the extended close". Only `test_calendar_day_before_overnight_trading` (lines 47-51) asserts the end of 12-04, and its `contains(20:00)` check fails under the new rule. The other 12-04 uses (lines 54-56 and 131) do not assert the end. Also, `build_session_window` needs a regular-open argument so that `read_session_windows` can fill `SessionWindow.open`, and `_SESSION_BOUNDS` (`src/manta_trading/data/quality/minute_volume.py:109-127`) does not select that column. Task 6 says neither.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 12's test sentence is false about the calendar

"The week that contains 2023-06-20 holds no session before it." The Thursday-to-Wednesday week of 2023-06-15 to 06-21 holds Friday 2023-06-16, which D7 itself names. The intent is that the plan lists no session before 2023-06-20 for that week. Say that.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 13 tests only the high side of the 1% rule

Line 279 requires the regular-hours high and low to both be within 1%. The test at line 283 checks only the high. Add a low-side case.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 11's lock sentence reads backwards

"Returns when the lock is taken or a refresh policy ... is paused" can be read the wrong way round. Use the wording of D9 (design lines 338-339): does nothing when the lock is held or a policy is paused.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 19 adds a second `run_minute_refetch` without saying the old one goes

A function of that name already exists in the EODHD module, which Task 20 deletes. Task 19 should say the new function replaces it, so that the CLI and `test_data_pull.py` patch the new one.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 20 does not name the replacement for `_insert_minute_bars` in the off-tape test

`test/integration/test_off_tape_marking.py:19` and `:65` load fixtures through `_insert_minute_bars`, which Task 20 deletes. The task says a helper "is replaced" without naming the replacement. The test is about marking on insert, so the choice decides what it tests. Name the remaining insert path (`write_minute_data_bulk`, `src/manta_trading/market/timescale_minute_db.py:130`, is the only one in `src/`), and say whether the test still covers the marking.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 21 adds a three-hour lag that the design does not state

Task 21 judges a session at the first daily firing after its minute firing, plus `HEALTH_MINUTE_SESSION_COLLECTION_LAG` (3 hours, `src/manta_trading/constants.py:144`), so a Tuesday session is judged at 15:35 UTC. D10 (design line 383) says a session is judged once both firings have finished, with no lag. The 15:35 time follows from the existing constant, so add the lag to D10.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 25's wait blocks for about a day in one command

The Migration Plan has "no other time limit", which on 2026-12-26 means about one day at D1's rate. One agent command will not hold that long. Say how it runs: in the background with a log, or as a bounded poll that exits and is rerun. The design says a rerun continues from the ledger, so either works.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 25 reuses `cutover_179_checks.py`, whose bar and gap judges assume EODHD only

`judge_bars` reports any bar whose provider is not EODHD as a problem (lines 141-143), and the gap-row functions are specific to slice 179. Name the functions Task 25 reuses (`judge_health`, `check_rollups`, `check_coverage`, `check_times` are the ones that fit), and do not reuse the bar or gap judges. Task 25 also names the step runner of slice 172 (`run_steps` in `scripts/cutover_172_eligible_rollups.py:283`), while `scripts/cutover_common.py:62` already has a `Step`. Choose one.

Reviewer: haiku-xhigh, run 2

### [NOTE] Nothing tests the timer starting a new pass

The Test Cases entry at design line 662 says a pass running at the next firing's limit "stops, and the timer starts a new one". Task 17's test covers the stop and the next run. The timer's start is systemd behaviour, so this is a NOTE.

Reviewer: haiku-xhigh, run 2

### [NOTE] `test_locking.py` already exists in both tiers

The convention says no two test files share a basename across tiers. `test/unit/data/test_locking.py` and `test/integration/data/test_locking.py` both exist today, and Task 7 names both. Task 7 does not create the clash, but it edits both without fixing it.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 27 does not name which "Architecture 140" file to edit

Two files match: `project-documents/user/architecture/140-arch.data-quality-operations.md` and `140-slices.data-quality-operations.md`. The second holds the slice-plan entry 180 that the task also changes. Name both.

Reviewer: haiku-xhigh, run 2

### [PASS] Every Test Cases entry in the design has a named task test

I checked each entry against Tasks 1 to 25. The only partial case is the timer restart noted above.

Reviewer: haiku-xhigh, run 2

### [PASS] Named existing code and tests match the task file's claims

Checked and found as described: the sudoers rules for the minute service's stop and `start --no-block`; `hold_timers` already lists the minute pass; `TimeoutStopSec=300` and `TimeoutStartSec=infinity` in `deploy/systemd/mt-minute-pass.service`; the three removed settings; `reject_renamed_settings` checks both the environment and the env file; `PassRunOutcome` already has all five outcomes Task 18 needs; no CHECK constraint restricts `provider`; `write_minute_data_bulk` has no `src/` caller; the 22 test files that import the deleted modules are all in D11's lists; the local `.env` sets none of the three removed keys.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 29800 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 199
- Tokens — prompt / cached / cache write / completion / reasoning: 14063188 / 13448153 / 614885 / 390295 / not computed
- Duration: 1688.0 s
- Cost: $1.97
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Task numbers are those after the revision. Tasks 0 to 17 kept theirs. Of the reviewed file, Tasks 18 to 21 became 18 to 24; 22, 23 and 24 became 25, 26 and 27; 25 became 28 and 29; 26, 27 and 28 became 30, 31 and 32.

- Finding 1 (outcome of a 429 or unreadable answer): fixed. D1 and the two Test Cases now say provider failure, as D10 and Task 17 do.
- Finding 2 (`cancel_safe`): rejected. It is psycopg's own `Connection.cancel_safe`, present in the installed 3.3.3, not a project helper. Task 17 now says "psycopg's".
- Finding 3 (load test and CI): fixed. Task 5 says that it stays a check by hand, like every load test here; CI runs only the unit tier.
- Finding 4 (commit markers): rejected. The task breakdown guide asks for a marker after each task with its tests by default, and each point here is tested.
- Finding 5 (`test_data_status_view_sql.py`): fixed. Task 5 names the test, and the view's comment, which must state the exemption and the new anchor rule.
- Finding 6 (client errors without an outcome): fixed. Every client error except a refused key is a provider failure; stated in D1, D10, Tasks 4 and 17, and tested in Task 17.
- Finding 7 (removed settings in the checkout's `.env`): fixed. The cutover's check step names such a line and refuses (Task 28 and the Migration Plan).
- Finding 8 (an earlier run's failed pass): fixed. Only a pass that failed after this run started it counts; tested in Task 29.
- Finding 9 (provider of loaded sessions): fixed. Task 29 checks for `alpaca` bars and for no other provider after the span's first minute, which can hold one EODHD bar of a symbol delisted since.
- Finding 10 (task sizes): fixed by splitting the five tasks named: the symbol-scope refusal, the `pull` command, the settings removal and the cutover's wait and checks are tasks of their own. The two merges were not made; each pair is separate components or documents.
- Finding 11 (grep criterion): fixed. Tasks 30 and 31 name the operations example, the overview example and the passages in `140-arch`, and both architecture files. The criterion allows past entries.
- Finding 12 (`reject_renamed_settings`): fixed. Task 23 adds a guard of its own with an exact match and message; the Kalshi check is untouched.
- Finding 13 (staging mark of a renamed symbol): fixed. D4 and Task 10 clear both staging tables for it.
- Finding 14 (anchored pass in Task 5): fixed. The test inserts the ended, anchored `pass_runs` row itself.
- Finding 15 (callers in Task 16): fixed. `write_masks` always skips trade-built bars and needs no argument, so the insert path is covered; `iter_symbol_frames` gets the argument and both callers are named.
- Finding 16 (origin of the database week): fixed. 1970-01-01, in D4 and Task 12, with a test against the real chunk range.
- Finding 17 (exception to the one-statement delete): fixed. Added to D4.
- Finding 18 (first history week all kept): fixed. Only `loaded` and `replaced` sessions need a stamp; changed in Task 29, the Migration Plan and the walkthrough, and tested.
- Finding 19 (rerun does not start the pass): fixed. The start is made in every run; stated in Task 28 and the Migration Plan, and tested.
- Finding 20 (number and size of tasks): fixed by the splits under Finding 10. The merges and fewer commits were rejected, as under Findings 4 and 10.
- Finding 21 (tests for 2026-12-04): fixed. Task 6 names the one test that changes.
- Finding 22 (count of cutover scripts): fixed. Task 26 no longer gives a number.
- Finding 23 (`test_upgrade_production.py` is new): no change; the task writes the test there.
- Finding 24 (week origin): fixed with Finding 16.
- Finding 25 (`last_attempt_outcome`): fixed in Task 9.
- Finding 26 (`.env_sample`): no change, being a note. The line is a comment and is not read as a setting.
- Finding 27 (two sets of exit codes): no change; it lasts only from Task 19 to Task 22 on the branch.
- Finding 28 (`fetch_batch` async): no change; it follows `fetch` beside it.
- Finding 29 (callers in Task 16): fixed with Finding 15.
- Finding 30 (anchored pass in Task 5): fixed with Finding 14.
- Finding 31 (decisions not in the design): fixed. The heading now claims an update only where the design said otherwise.
- Finding 32 (weekday rules in `test_firing_schedule.py`): no change; Task 23 removes the rules and the convention on existing tests covers it.
- Finding 33 (shared basenames): fixed. The convention now speaks of new test files.
- Finding 34 (slice 179 not yet `PASS`): no change; the cutover checks it.
- Finding 35 (session count): fixed. 14, in the Migration Plan.
- Finding 36 (database log growth): no change; the design accepts it, and the growth alarm watches it.
- Finding 37 (importing scripts): no change; the conventions name the loader.
- Finding 38 (pass): no change.
- Finding 39 (`fetch_batch` async): no change, as Finding 28.
- Finding 40 (Task 6 tests and new field): the count is fixed with Finding 21; the rest is left to the task.
- Finding 41 (sentence about the week of 2023-06-20): fixed in Task 12.
- Finding 42 (low side of the 1% rule): no change; the task's rule names both sides.
- Finding 43 (lock sentence): fixed in Task 11.
- Finding 44 (second `run_minute_refetch`): no change; Task 21 points the command at the new one and Task 22 deletes the old.
- Finding 45 (replacement for `_insert_minute_bars`): no change; `write_minute_data_bulk` is the only insert path left.
- Finding 46 (three-hour lag): no change; the lag is the existing constant for "finished".
- Finding 47 (wait of about a day): no change; a rerun continues from the ledger.
- Finding 48 (`cutover_179_checks.py`): fixed. Task 29 names the three functions that fit.
- Finding 49 (timer starting a new pass): no change; it is systemd's behaviour.
- Finding 50 (`test_locking.py`): fixed with Finding 33.
- Finding 51 (which architecture file): fixed with Finding 11.
- Finding 52 (pass): no change.
- Finding 53 (pass): no change.
