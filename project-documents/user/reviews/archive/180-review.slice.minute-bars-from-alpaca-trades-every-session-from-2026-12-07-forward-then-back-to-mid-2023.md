---
docType: review
layer: project
reviewType: slice
slice: minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023
projectRules: [general.md]
project: trading-data
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: 2196a86e1f306dc62dccb2581716efe04ff68bdc
reviewedBlob: ae5708d391da5abd6696de413e5ff14a2066dd7e
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md"
    chars: 25928
    sha256: 52d5f1482d11904c6302c2b16c94950aacbb8b1b1b08525b2da8358cc69a05c4
    whole: true
  - key: against
    path: "project-documents/user/architecture/140-arch.data-quality-operations.md"
    chars: 101298
    sha256: e10e404ed895b2969c602cdfff1114ec17b37c38fce104f025a467097d83e3d8
    whole: true
filesRead:
  - "src/manta_trading/data/historical_minute/alpaca_trades.py"
  - "src/manta_trading/data/historical_minute/provider.py"
  - "deploy/systemd/mt-minute-pass.timer"
  - "src/manta_trading/api/http_retry.py"
  - "deploy/sudoers.d/manta-ops"
  - "src/manta_trading/data/universe/move_history.py"
  - "src/manta_trading/market/closing_print.py"
  - "deploy/install-production.sh"
  - "src/manta_trading/data/gaps/update_data_gaps.py"
  - "src/manta_trading/api_server/routes/bars_admission.py"
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "src/manta_trading/data/acquisition/daemon/minute_sessions.py"
  - "src/manta_trading/data/historical_minute/providers/eodhd.py"
  - "src/manta_trading/data/historical_minute/processor.py"
  - "src/manta_trading/data/acquisition/daemon/minute.py"
  - "src/manta_trading/data/locking.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "scripts/upgrade_production.py"
  - "deploy/systemd/mt-minute-pass.service"
  - "project-documents/user/notes/2026-12-26-125803-179-cutover.log"
  - "src/manta_trading/market/maintenance/off_tape_sweep.py"
  - "src/manta_trading/data/quality/minute_volume.py"
  - "src/manta_trading/data/quality/off_tape_store.py"
  - "src/manta_trading/data/acquisition/symbols.py"
  - "src/manta_trading/cli/commands/data.py"
searches:
  - "list_files **/*{alpaca,historical_minute,minute_sessions,cutover,upgrade_production,env_add_keys,install-production}* in ."
  - "list_files **/{daemon/minute,daemon/runner,providers/eodhd,processor,constants,off_tape,session_phases}.py in ."
  - "list_files **/migrations/*.py in ."
  - "list_files **/cli/commands/health*.py in ."
  - "grep import|^class |^def |^async def  in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/historical_minute/providers/eodhd.py"
  - "grep historical_minute\\.(providers\\.eodhd|processor)|from \\.\\.?(providers|processor)|build_minute_provider|EODHD_INTRADAY|intraday in /home/manta/source/repos/manta/trading-data/src"
  - "grep ALPACA_MAX_PAGES_PER_SYMBOL|ALPACA_TRADES_PAGE_LIMIT|MINUTE_PASS_FIRING_TIMES_UTC|MINUTE_PROVIDER_PUBLICATION_LAG|MT_MINUTE_FIRING_DAYS|OVERNIGHT_VOLUME_FIRST_SESSION|OFF_TAPE_SHARE_(FLOOR|CEILING)|MINUTE_VOLUME_[A-Z_]+|SCORECARD_[A-Z_]+|minute_session_mass|MINUTE_SESSION_MASS[A-Z_]*|MINUTE_MASS[A-Z\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep MT_ALPACA|ALPACA_API in /home/manta/source/repos/manta/trading-data"
  - "grep historical_minute import processor|historical_minute\\.processor|from \\.processor|import processor in /home/manta/source"
  - "grep ^(ALPACA_MAX_PAGES_PER_SYMBOL|ALPACA_TRADES_PAGE_LIMIT|MINUTE_PASS_FIRING_TIMES_UTC|MINUTE_PROVIDER_PUBLICATION_LAG|OVERNIGHT_VOLUME_FIRST_SESSION|OFF_TAPE_SHARE_FLOOR|OFF_TAPE_SHARE_CEILING|EODHD_INTRADAY_HORIZON|MINUTE_VOLUME_[A-Z_]+|HEALTH_MINUTE_SESSION_[A-Z_]+|COVERAGE_PARITY_STATEMENT_TIMEOUT|\u2026 in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep MT_MINUTE_FIRING_DAYS|minute_firing_days|firing_days in /home/manta/source/repos/manta/trading-data/src"
  - "grep 429|Retry-After|RateLimit|reset|class RetryPolicy|def request_with_retry|backoff|max_attempts|timeout in /home/manta/source/repos/manta/trading-data/src/manta_trading/api/http_retry.py"
  - "grep def move_history|_TABLES|minute_ohlcv|daily_ohlcv|data_gaps|staged|UPDATE .* SET symbol|DELETE FROM in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep clear_walk_anchor|walk_anchor_at in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep systemctl (enable|disable)|enable-timer|mt-minute-pass|minute.pass|wait.*minute in /home/manta/source/repos/manta/trading-data"
  - "grep \\b07[0-9]\\b|MIGRATION_VERSION|version\\s*[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep MINUTE_PASS_FIRING_TIMES_UTC|mt-minute-pass\\.timer|OnCalendar in /home/manta/source/repos/manta/trading-data/test"
  - "grep ^\"\"\"|^class |^def |Slice 921|slice 921|minute_sessions in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/minute_sessions.py"
  - "grep ^(DAILY_PASS_FIRING_TIMES_UTC|KALSHI_PASS_FIRING_MINUTE|HEALTH_FIRING_MINUTE|ACCOUNTING[A-Z_]*FIRING[A-Z_]*|[A-Z_]*ACCOUNTING[A-Z_]*)\\s*[:=].*|^\\s*\\(?\\s*\\d+\\s*,\\s*\"[a-z_]+\"|ADD COLUMN IF NOT EXISTS provider|ADD COLUMN provider|provider text NOT NULL in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep minute_sessions|judge_chunk_by_sessions|sessions_without_bars in /home/manta/source/repos/manta/trading-data"
  - "grep wait|minute|MINUTE in /home/manta/source/repos/manta/trading-data/scripts/upgrade_production.py"
  - "grep MINUTE_PROVIDER_PUBLICATION_LAG|CallType\\.INTRADAY|INTRADAY\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep 073|074|MIGRATIONS\\s*[:=]|def migration_ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep typer\\.Option|@.*command|def minute_volume|--from|--to\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/minute_volume.py"
  - "grep MT_TIMESCALE_DB_URL in /home/manta/source/repos/manta/trading-data/src/manta_trading/config/__init__.py"
  - "grep ALPACA|enable|managed|env_add_keys|--[a-z-]+\\)|EnvFile|echo.*name in /home/manta/source/repos/manta/trading-data/deploy"
  - "grep def wait_for_unit_to_end|def hold_timers|def run_minute_cycle|def _wait|wait_for_unit_to_end\\( in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep add_continuous_aggregate_policy|start_offset|10 days|INTERVAL '10 days' in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep _MINUTE_REFRESH_START_SQL\\s*=|_MINUTE_REFRESH_START\\b.*=|MINUTE_CAGG_REFRESH_START\\w*\\s*[:=]|INTERVAL '10 days'|10 days in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^\\s*(data|health|[a-z-]+\\)|case|\\*\\))|usage in /home/manta/source/repos/manta/trading-data/deploy/mt-run"
  - "grep def update_data_gaps|DELETE FROM data_gaps|gap_start\\s*>=|gap_end\\s*<=|commit\\(|\\.transaction\\(\\)|advisory_lock|try_advisory_lock|def _delete|contained|wholly|overlap in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/update_data_gaps.py"
  - "grep class OffTape|ALL\\s*=|OPEN\\s*=|HIGH\\s*= in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality/off_tape.py"
  - "grep minute_session_loads|minute_stage_|data\\.alpaca\\.markets|timeframe|1Day in /home/manta/source/repos/manta/trading-data"
  - "grep \\blimit\\b.*Query|\\bcount\\b\\s*:|prints|closing_print\\s*: in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/bars.py"
  - "grep timescale_db_url in /home/manta/source/repos/manta/trading-data/src/manta_trading/config/__init__.py"
  - "grep \\blimit\\b|\\bcount\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep beside|with_start|start.*limit|limit.*start|cannot be combined|may not be combined|both in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes"
  - "grep 180|Alpaca|alpaca in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep \\(180\\)[^\\n]{0,600} in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep ^class OffTape|^class SessionWindow|^def read_session_windows|^def read_symbol_volumes|^def judge_session_volume|^def counts_toward_volume|^def try_advisory_lock|^def advisory_lock|^class MinuteProviderName|^class MinuteSource|^class PrintMode in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep PRIMARY KEY|CREATE TABLE IF NOT EXISTS minute_ohlcv|CREATE TABLE minute_ohlcv|create_hypertable\\('minute_ohlcv' in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep PRIMARY KEY \\(symbol, time|PRIMARY KEY \\(symbol, provider|UNIQUE \\(symbol, time|minute_ohlcv_pkey in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep PRIMARY KEY in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep (CREATE (UNIQUE )?INDEX|CONSTRAINT|UNIQUE)[^\\n]*minute_ohlcv|minute_ohlcv[^\\n]*(UNIQUE|PRIMARY)|ON minute_ohlcv \\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep pause|PAUSE|refuse|COVERAGE_JOB|_JOB_NAMES|job_name|add_job|alter_job in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance"
  - "list_files **/{alpaca_trades,trade_bars,alpaca_symbols,minute_sessions,health_minute_loads,cutover_common,upgrade_production,cutover_180*,install-production*,env_add_keys*,eodhd,processor,minute}.{py,sh} in ."
  - "list_files **/migrations/*.py in ."
  - "grep counts_toward_volume|def read_session_windows|def read_symbol_volumes|def judge_session_volume|class SessionWindow|MINUTE_VOLUME_|OVERNIGHT_VOLUME_FIRST_SESSION|SCORECARD_ in ."
  - "list_files src/manta_trading/data/historical_minute/**/*.py in ."
  - "grep EODHD_INTRADAY|build_minute_provider|minute_provider\\b|EODHDMinuteProvider|DataProcessor|historical_minute\\.processor|historical_minute\\.providers|firing_schedule|minute_firing_days|MT_MINUTE_FIRING_DAYS|minute_history_start|MT_MINUTE_HISTORY_START in /home/manta/source/repos/manta/trading-data"
  - "grep ^(MINUTE_PASS_FIRING_TIMES_UTC|MINUTE_PROVIDER_PUBLICATION_LAG|OFF_TAPE_SHARE_\\w+|ALPACA_\\w+|MINUTE_OHLCV_CHUNK_INTERVAL|MINUTE_CAGG_CHUNK_INTERVAL|MAX_RETRY_COUNT|DAEMON_LOCK_TIMEOUT|EODHD_INTRADAY_HORIZON|DB_BULK_SESSION|MINUTE_TRAILING_\\w+|HEALTH_MINUTE_\\w+)\\b.*$ in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep class MinuteProviderName|class OffTape|ALPACA|def move_history|def update_data_gaps|def advisory_lock|closing_print|max_locks_per_transaction|max_tuples_decompressed|walk_anchor_at in /home/manta/source/repos/manta/trading-data"
  - "grep add_continuous_aggregate_policy|start_offset|end_offset|schedule_interval|10 days|timedelta\\(days=10\\)|1 day in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep LEFT JOIN acquisition_state|JOIN acquisition_state|SYMBOL_MOVED_TABLES\\s*=|_SPLIT_PREDICATES\\s*=|def try_advisory_lock|def advisory_lock|pg_advisory_(x)?lock|max_locks|\\bMINUTE_OHLCV_TABLE\\b\\s*=|id\\s*=\\s*\"07[0-9]\"|\"07[0-9]\"|^MIGRATION_ID|migration_id\\s*=\\s*07 in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep \\b07[0-4]\\b|provider\\s+text|ALPACA|class MinuteProviderName|EODHD =  in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep MINUTE_PASS_FIRING_TIMES_UTC|MINUTE_PROVIDER_PUBLICATION_LAG|mt-minute-pass|mt-accounting-pass|OnCalendar|enable-timer|--enable|systemctl enable|mt-run\\b in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/user/notes/*179* in ."
  - "grep PASS|FAIL|exit in /home/manta/source/repos/manta/trading-data/project-documents/user/notes/2026-12-26-125803-179-cutover.log"
  - "grep def read_session_windows|def read_symbol_volumes|def judge_session_volume|class SessionWindow|def select_judged_session|def fetch_candidate_sessions|off_tape IS NULL|off_tape IS NOT NULL|def sweep|def et_day_start|class RetryPolicy|def request_with_retry|Retry-After|X-RateLimit|status_code == 429|42\u2026 in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep STALE|is_stale|stale in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
  - "grep ^def |^class |^    [a-z_]+: .*,?$ in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality/minute_volume.py"
  - "grep def iter_symbol_frames|def write_masks|def mark_symbol_days|SELECT|WHERE|HAVING|off_tape IS NULL|EXISTS in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality/off_tape_store.py"
  - "grep def chunk_masks|def _pending|_HAS_NULL|iter_symbol_frames|mark_symbol_days|provider|for frame in|def run_sweep|pending in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/off_tape_sweep.py"
  - "grep STALE|def refetch|def pull|\\\"refetch\\\"|\\\"pull\\\"|EODHD_INTRADAY_HORIZON|DAILY_HISTORY_FLOOR in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
  - "grep refetch|run_minute_refetch|DAILY_HISTORY_FLOOR in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep eodhd_intraday in /home/manta/source/repos/manta/trading-data/src"
  - "grep eodhd_intraday in /home/manta/source/repos/manta/trading-data/src"
  - "grep daemon\\.minute\\b|daemon import minute|build_minute_provider|providers\\.eodhd|EODHDMinuteProvider|DataProcessor|minute_firing_days|MT_MINUTE_FIRING_DAYS|13, 5|13:05|MINUTE_PASS_FIRING_TIMES_UTC|ALPACA_MAX_PAGES|ALPACA_TRADES|firing_schedule|MINUTE_PROVIDER_PUBLICATION_LAG|minute_history_start in /home/manta/source/repos/manta/trading-data/test"
  - "list_files {docs/**/*100*runbook*,docs/**/*runbook*100*,project-documents/**/*100*runbook*,.claude/skills/release/**,.claude/**/release*} in ."
  - "grep cutover|CHANGELOG in /home/manta/source/repos/manta/trading-data/.claude/skills/release/SKILL.md"
  - "grep mark_inserted|minute_provider|build_minute_provider|OffTape|13, 5|MINUTE_PASS_FIRING|import .*minute in /home/manta/source/repos/manta/trading-data/test/integration/test_off_tape_marking.py"
  - "grep MINUTE_PASS_FIRING_TIMES_UTC|minute-pass|13|OnCalendar in /home/manta/source/repos/manta/trading-data/test/unit/deploy/test_units.py"
  - "grep [Rr]unbook in /home/manta/source/repos/manta/trading-data"
  - "grep alpaca|ALPACA in /home/manta/source/repos/manta/trading-data/src/manta_trading/config"
  - "grep env_add_keys|MT_BACKUP_ROOTS|managed|ENV_KEYS|env_add_key in /home/manta/source/repos/manta/trading-data/deploy"
  - "grep max_locks_per_transaction|max_connections|shared_buffers in /home/manta/source/repos/manta/trading-data"
  - "grep \"--from\"|\"--source\"|@.*\\.command\\(\\\"minute-volume\\\"|minute-volume|minute-scorecard|port.*8100|8100|granularity: |limit: |Query\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep from manta_trading\\.data\\.acquisition\\.daemon\\.minute_sessions|from manta_trading\\.data\\.gaps\\.repair_921|from manta_trading\\.data\\.gaps\\.minute_coverage|compute_missing_minute_sessions|build_minute_coverage_index|build_symbol_minute_coverage|build_truncated_day_index|firing_schedule import|run_minu\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep \"--from\"|\"--to\"|command\\(|@.*command|8100|--port in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/minute_volume.py"
  - "grep 8100|mt-serve|--port in /home/manta/source/repos/manta/trading-data/deploy"
  - "grep \\b(start|end|session|prints|limit)\\b.*Annotated|Query\\(alias= in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/bars.py"
  - "grep 8100|\"start\"|start: Annotated|end: Annotated|granularity: Annotated|granularity: Granularity = Query|1h\" in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep minute session mass|minute session loads|minute_session_mass|CHECK_NAME|MINUTE_SESSION_MASS_CHECK|OFF_TAPE_CHECK|off-tape share|off_tape_share in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
turns: 124
promptTokens: 12134370
cachedTokens: 11536201
cacheWriteTokens: 598057
completionTokens: 383477
durationSeconds: 1557.2
costUsd: 1.849949
runId: run-20261226-p4-3fd23a41
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: data-integrity
    summary: "Publish leaves EODHD-era PROVIDER_HOLE rows over sessions that now have bars"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:192-195"
  - id: F002
    severity: concern
    category: error-handling
    summary: "No cleanup rule for staged state: partial batches, kept sessions and published sessions"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:122-124"
  - id: F003
    severity: concern
    category: architecture
    summary: "The architecture's standing verification rules are missing from the verification and success criteria"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:350"
  - id: F004
    severity: concern
    category: error-handling
    summary: "The 429 handling does not match the existing retry policy"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:134-136"
  - id: F005
    severity: concern
    category: integration
    summary: "Removing MT_MINUTE_FIRING_DAYS leaves at least a dozen consumers the design does not name"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:305-306"
  - id: F006
    severity: concern
    category: integration
    summary: "Ticker moves: move_history renames rows, while the design says it deletes staged rows"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:202-204"
  - id: F007
    severity: concern
    category: error-handling
    summary: "The installer key-copy claim is wrong: install-production.sh manages one key and says it touches no other"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:331-332"
  - id: F008
    severity: concern
    category: verification
    summary: "Off-tape health bounds: the ceiling leaves little margin, and the re-measurement has no owner"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:312-313"
  - id: F009
    severity: concern
    category: integration
    summary: "closing_print on utc rollups cannot be computed from the rule given"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:220-222"
  - id: F010
    severity: concern
    category: integration
    summary: "The Provides statement overclaims: kept sessions do not add up to daily volume"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:374"
  - id: F011
    severity: fail
    category: concurrency
    summary: "Publish takes every symbol's advisory lock in one transaction, which the locking helper and the architecture's one-lock rule both forbid"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:192-195"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F012
    severity: fail
    category: data-integrity
    summary: "The 2026-12-04 span deletes 2026-12-07's Friday-evening bars"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:189-191"
  - id: F013
    severity: fail
    category: data-integrity
    summary: "Publishing does not split the 179 UNKNOWN row, so loaded sessions stay covered by a gap"
    location: "src/manta_trading/data/gaps/update_data_gaps.py:319-346"
  - id: F014
    severity: concern
    category: verification
    summary: "Walkthrough step 5's first request is refused as written"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:450"
  - id: F015
    severity: concern
    category: verification
    summary: "Walkthrough steps 3 and 4 state outcomes the design's own rules do not guarantee"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:444-446"
  - id: F016
    severity: concern
    category: concurrency
    summary: "The new refresh job is outside the coverage repair lock and the repair pause"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:279-283"
  - id: F017
    severity: concern
    category: integration
    summary: "The refresh job's schedule is not stated, and the 24-hour health bound depends on it"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:279-282"
  - id: F018
    severity: concern
    category: error-handling
    summary: "Failure modes have no stated values and several are not handled"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:139-142"
  - id: F019
    severity: concern
    category: integration
    summary: "The design relies on an Alpaca daily-bars request that does not exist, and the selector parameter is not named"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:247-250"
  - id: F020
    severity: concern
    category: architecture
    summary: "Per-symbol EODHD fallback in replaced sessions conflicts with the architecture; the slice plan asks for it"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:251-252"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F021
    severity: concern
    category: verification
    summary: "The 01:25 timer breaks an existing ordering test and pins the old time in another"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:295-297"
  - id: F022
    severity: concern
    category: integration
    summary: "\"providers/eodhd.py\" names three files, and deleting the wrong one breaks daily and split code"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:318"
  - id: F023
    severity: concern
    category: architecture
    summary: "Removing EODHD_INTRADAY_* removes the minute history floor, and the 2023-06-20 cut-off has no name"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:318-321"
  - id: F024
    severity: concern
    category: integration
    summary: "Orphaned modules are missing from the removal list, and the new package name collides with one of them"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:100"
  - id: F025
    severity: concern
    category: architecture
    summary: "A universe-layer move now depends on the acquisition loader's private staging tables"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:88"
  - id: F026
    severity: concern
    category: architecture
    summary: "Indexes and delisted symbols become permanently STALE for minutes"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:303-304"
  - id: F027
    severity: concern
    category: proportionality
    summary: "Proportionality: evidence is repeated across sections, and the design can be cut by several dozen lines"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:33-50"
  - id: F028
    severity: concern
    category: error-handling
    summary: "D1's reason for removing the 500-page cap misdescribes the present client"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:132-133"
  - id: F029
    severity: concern
    category: verification
    summary: "The existing test suite is not run, and many tests pin what the design removes or changes"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:421-424"
  - id: F030
    severity: concern
    category: under-specification
    summary: "The `acquisition_state` provider tag is unspecified, and the readers would break on either choice"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:192-193"
  - id: F031
    severity: concern
    category: correctness
    summary: "The `_old` rule misses the `_old1`, `_old2` and `_old3` twins that exist in production"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:249-250"
  - id: F032
    severity: concern
    category: under-specification
    summary: "Client, daily-bar and judge interfaces are not specified"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:97"
  - id: F033
    severity: concern
    category: data-integrity
    summary: "The off-tape sweep rewrites trade-built marks"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:167-170"
  - id: F034
    severity: concern
    category: integration
    summary: "A release waits for the whole history run"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:307-308"
  - id: F035
    severity: concern
    category: correctness
    summary: "Publish and the rollups disagree about what readers see"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:187-188"
  - id: F036
    severity: concern
    category: under-specification
    summary: "Indexes, delisted symbols and the history's symbol set are inconsistent"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:303-304"
  - id: F037
    severity: concern
    category: under-specification
    summary: "The cutover's waiting and stop/start steps have no stated mechanism"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:346-349"
  - id: F038
    severity: concern
    category: architecture
    summary: "The `data_status` NFR is not restated"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:302-304"
  - id: F039
    severity: concern
    category: scope
    summary: "Scope that can be cut or deferred"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:348-349"
  - id: F040
    severity: note
    category: integration
    summary: "The request spec omits feed=sip, which the existing client sends"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:131"
  - id: F041
    severity: note
    category: architecture
    summary: "Publishing one history week per transaction departs from the architecture's session unit"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:196-197"
  - id: F042
    severity: note
    category: verification
    summary: "Walkthrough step 2's check on 179's result names no report"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:343-344"
  - id: F043
    severity: note
    category: integration
    summary: "Consumes-from says no other part of 179 is needed, but the publish needs 179's provider column"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:381"
  - id: F044
    severity: note
    category: scope
    summary: "The start-date rationale conflicts with its own 2023-06-16 measurement"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:238-240"
  - id: F045
    severity: note
    category: scope
    summary: "Issues #88 and #93 are outside the plan entry, and updating them is outward-facing"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:396-397"
  - id: F046
    severity: pass
    category: scope
    summary: "The plan's scope items (1) to (6) are all in the design"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:52-62"
  - id: F047
    severity: pass
    category: integration
    summary: "The interfaces and names the design consumes exist"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:85-89"
  - id: F048
    severity: pass
    category: integration
    summary: "The leftover MT_MINUTE_FIRING_DAYS line and the systemctl claim are right"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:305-306, 333-334"
  - id: F049
    severity: note
    category: correctness
    summary: "\"The start is where the fault starts\" is unclear"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:238-240"
  - id: F050
    severity: note
    category: verification
    summary: "The 179 precondition is not yet met"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:343-344"
  - id: F051
    severity: note
    category: integration
    summary: "Indexes and delisted symbols will show STALE permanently"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:303-304"
  - id: F052
    severity: note
    category: architecture
    summary: "The architecture contradicts itself on keeping symbols within a replaced session"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:251-252"
---

# Review: slice — slice 180

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 37 findings | $0.8492 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 27 findings | $0.9908 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 51 → 39 findings | $0.0099 |

## Findings

### [CONCERN] Publish leaves EODHD-era PROVIDER_HOLE rows over sessions that now have bars

`_delete_intersecting` never deletes PROVIDER_HOLE or RETRY_EXHAUSTED rows (update_data_gaps.py:333-336, 346). They are cleared only with `force_reset_terminal=True`. The architecture says a PROVIDER_HOLE overlapped by a fetch that returns bars is replaced (140-arch.data-quality-operations.md:954-956). EODHD-era fetches recorded PROVIDER_HOLE for empty minute ranges (arch 1644-1648), so replaced history will carry holes beside bars. The design does not mention the flag. Fix: publish passes `force_reset_terminal=True` for the published span (with the same window-widening caveat as the FAIL above), and a test line covers a PROVIDER_HOLE over a replaced session.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Gap rows from the EODHD era survive publishing" (project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:231-233)

D6 cuts only `UNKNOWN` rows (lines 231–233), and the success criterion at line 395 checks only `UNKNOWN`. `update_data_gaps` deletes only contained rows and keeps `PROVIDER_HOLE` and `RETRY_EXHAUSTED` (`update_data_gaps.py:338-356`). So a `PROVIDER_HOLE` from the EODHD era over a published session survives. The architecture says such a row is replaced when bars arrive (`140-arch` lines 954–956).

`FAILED_RETRYABLE` rows are open gaps (`140-arch` lines 124–127) and are not cut either. `gap_count` and the health GAPS verdict would then stay non-zero for loaded sessions.

Fix: publish should delete every gap row in the span that its bars cover. Add Test Case lines for a `PROVIDER_HOLE` and a `FAILED_RETRYABLE` row over a published session.

### [CONCERN] No cleanup rule for staged state: partial batches, kept sessions and published sessions

- A batch killed mid-pull leaves some bars in `minute_stage_bars`. The design re-pulls that batch (test line 474) but never says its partial rows are removed. Re-pulled rows duplicate (symbol, time), and the unique index `ux_minute_ohlcv_symbol_time` (src/manta_trading/market/schema/migrations/minute.py:1307-1308) rejects the publish. Releases stop the pass as a matter of course (lines 307-308), so this is normal use.
- A kept session's staged bars (lines 254-256) are never said to be discarded.
- The publish transaction (lines 192-195) does not say it deletes the session's staging rows, so a crash after commit leaves them behind.
Fix: write each batch's bars and its finished mark in one transaction, so a killed batch leaves nothing. Delete a session's staging rows in the publish transaction, and delete a kept session's staging when it is decided.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Staged rows are never cleared" (project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:113-114)

The publish transaction lists `minute_ohlcv`, `data_gaps`, `acquisition_state` and the ledger (lines 113–114). It does not delete the session's staged bars or finished marks, and State Management (lines 122–124) does not say when they go. Leftover rows accumulate with each session. A later run that reads the staging tables could also mistake them for unfinished work.

Fix: name the staging delete inside the publish transaction, and add a Test Case: publish, then the session's staging rows are empty.

### [CONCERN] The architecture's standing verification rules are missing from the verification and success criteria

Architecture 1899-1903 requires `caggs verify` after any raw minute chunk restructuring, and `rebuild-coverage --verify` for the family, with `repair-coverage` on exit 1, after any restatement older than 365 days. The history rewrite is both, since every replaced session is older than 365 days. Neither the walkthrough nor the success criteria (lines 388-397, 439-446) runs them. Fix: add `uv run mt data caggs verify` and `uv run mt data caggs rebuild-coverage --family minute --verify` to step 5 and the functional criteria.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The coverage parity rule for restated history is not applied" (project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:279-284)

The architecture's standing rule says that after any backfill or restatement older than the 365-day coverage window, run `rebuild-coverage --verify` for the family and, on exit 1, `repair-coverage` (`140-arch` lines 1899–1903). The history replacement is such a restatement, since it reaches back to 2023.

D9 uses its own refresh job, and neither the success criteria nor the walkthrough runs the parity check or cites the rule.

Fix: add the verify and repair step to the migration plan after step 5, and a matching success criterion.

### [CONCERN] The 429 handling does not match the existing retry policy

The design says "On HTTP 429 the client waits until the reset time in the response headers." `request_with_retry` retries 429 with fixed waits of 1, 2 and 4 seconds (src/manta_trading/api/http_retry.py:34-35, 81-90) and then raises. Nothing reads a reset header. At the measured 215 to 300 requests a minute against a 200 limit (lines 134-135), a 429 streak exhausts three retries within seconds, so the pass ends incomplete each time. That contradicts the 429 test (line 472), which says the client waits and no trade is lost. The shared policy is documented for all new API clients (http_retry.py:1), so changing it affects other clients. Fix: the Alpaca client reads the reset header from Alpaca's response (the design names the header and its format), waits, and does not count those waits against the retry budget.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The 429 handling and retry budget do not match the existing helper" (project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:134-136)

The client calls `request_with_retry` with the default `RetryPolicy` (`alpaca_trades.py:140`, `:169-171`). That policy retries 429 three times, waiting 1, 2 and 4 seconds, then raises (`src/manta_trading/api/http_retry.py:37`, `:81-90`). The design's "waits until the reset time in the response headers" is therefore new behaviour. Other clients already read `x-ratelimit-reset` (`api/finnhub/finnhubapi.py:184-194`).

At the measured 215–300 requests a minute, 429s are continuous, so a seven-second budget would fail batches. The client's docstring (`alpaca_trades.py:123-125`) says a 429 clears within the first retry's wait, which the design's own measurement contradicts.

Line 141's "a fixed number of times" is also unspecified. Give the retry count, the timeouts (RetryPolicy's read timeout is 30 s), and whether SIGTERM interrupts a 429 wait. The service's `TimeoutStopSec` is 300 s (`deploy/systemd/mt-minute-pass.service:23`).

### [CONCERN] Removing MT_MINUTE_FIRING_DAYS leaves at least a dozen consumers the design does not name

The setting is read in `config/__init__.py:350-363`, `data/acquisition/daemon/runner.py:389-404, 561`, `data/acquisition/daemon/minute.py:138, 344-356`, `data/acquisition/daemon/daily.py:120`, `cli/commands/health.py:206`, `cli/commands/minute_session_mass.py:76-84`, `cli/commands/overview.py:192-202, 318`, `cli/commands/data.py:1618`, `api_server/app.py:113`, and the whole of `firing_schedule.py`. It also drives the walk-anchor rule (`trailing_required`) and the `clear_walk_anchor` amendment (architecture 352-360, slice 922 F010). The design says none of what replaces them. Fix: list each consumer with its replacement.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The removal list leaves `MT_MINUTE_FIRING_DAYS`, its callers and several other dependencies unaccounted for" (project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:315-321)

- **`MT_MINUTE_FIRING_DAYS`** (line 305–306) is read or used by `firing_schedule.py`, `config/__init__.py:350-359`, `daemon/runner.py:49,561`, `cli/commands/health.py:206`, `cli/commands/overview.py:202`, `cli/commands/data.py:1618` and `api_server/app.py:113`. None appears on the removal list, and none has a replacement. `deploy/manta-trading.env.example:24` still lists it; the design should update that file too.
- **`mt data refetch` for 1m** calls `run_minute_refetch` in `minute.py` (`cli/commands/data.py:3033-3039`). The design does not name the replacement.
- **`MT_MINUTE_HISTORY_START`** (`config/__init__.py:343-347`, `minute.py:261-278`) is not listed.
- **`daemon/minute_sessions.py`** is the EODHD session judge. It is imported only by `minute.py` and its own test, so it becomes dead. Its name also matches the new `data/acquisition/minute_sessions/` package (lines 100, 106).
- **The success criterion at line 404** (`grep -ri eodhd_intraday src` is empty) matches 10 lines today. Three are comments or docstrings the design does not list: `cli/commands/data.py:2840`, `config/__init__.py:343` and `constants.py:396`.
- **`providers/eodhd.py`** (line 318) matches three files. Only `data/historical_minute/providers/eodhd.py` is intraday. The `daily/` and `adjustment/` copies must stay. Give the full path.

Fix: list each file and constant with its replacement or deletion.

### [CONCERN] Ticker moves: move_history renames rows, while the design says it deletes staged rows

`move_history`'s loop runs `UPDATE {table} SET symbol = new` for every table in `SYMBOL_MOVED_TABLES` (src/manta_trading/data/universe/move_history.py:204-221). Adding the staging tables there renames them, not deletes them. An import-time guard (move_history.py:101-106) raises unless each moved table has a predicate in `_SPLIT_PREDICATES`, so the staging tables also need one. Fix: give the staging tables an explicit DELETE branch in `_move_tables` and name the predicate.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`move_history` renames staged rows where D4 requires deleting them" (project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:88)

`move_history` runs `UPDATE ... SET symbol = new` on every table in `SYMBOL_MOVED_TABLES` (`src/manta_trading/data/universe/move_history.py:190-221`). The module refuses to load unless each table has a split predicate (lines 88–106). "Gains the two staging tables" therefore renames staged bars under the new ticker. D4 (lines 202–204) requires deleting them.

Adding the tables also makes slice 176 depend on the loader's table names, which is a hidden dependency.

Fix: name a separate staging delete in the move path and the predicate it needs, and add a test.

### [CONCERN] The installer key-copy claim is wrong: install-production.sh manages one key and says it touches no other

The design says the installer copies the two Alpaca keys "as it does its other managed keys". `deploy/install-production.sh:161-162` says it "manages exactly MT_BACKUP_ROOTS" and "[n]ever touch[es] a key you do not manage — the PM's filled-in credentials must survive every re-run". The design does not say whether an Alpaca key already in the service environment file is kept or overwritten on re-run. Fix: state keep-if-present or overwrite, and use `deploy/lib/env_add_keys.sh` the way `deploy/add-tick-env.sh:61` does.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The installer claim is wrong, and one claim about the existing client is wrong" (project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:331-332)

D12 says the installer copies the Alpaca keys "as it does its other managed keys." `deploy/install-production.sh:6` and `:162` say it manages exactly `MT_BACKUP_ROOTS`. The existing precedent for copying keys from the checkout is `deploy/add-tick-env.sh` (`env_add_keys`, line 61).

The `--enable-timer` reasoning holds for the minute timer: sudoers grants `enable --now` only for the accounting timer (`deploy/sudoers.d/manta-ops:20`). The installer's header ("ENABLES NOTHING," lines 7–9 and 57) and its final message (line 231) will need changing too.

Separately, D1 says the 500-page limit goes "because a cut-off session would look complete" (lines 131–133). The current client raises `AlpacaTradesError` at the cap (`alpaca_trades.py:181-183`), so a cut-off session does not look complete today.

Fix: correct both claims.

### [CONCERN] Off-tape health bounds: the ceiling leaves little margin, and the re-measurement has no owner

`OFF_TAPE_SHARE_CEILING` is 0.0069 and the floor 0.0013 (src/manta_trading/constants.py:1662, 1669). The trade-built sample is 0.35% to 0.63% (line 165). The ceiling sits 0.06 points above the sample maximum, from a three-session sample. The minute session mass bounds (constants.py:152, 160) were set the same way. The design says these "are measured again" without a method, a target or an owner. The success criterion at line 412 does not check them. Fix: name the measurement, the new bounds and where they are set, and add the check to the walkthrough.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The health bounds are "measured again" with no procedure" (project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:311-313)

D10 says the bounds of `minute session mass` and the off-tape share row "are measured again on the sessions the cutover loads." No procedure, owner, value or criterion is given. Line 412 requires that health gain no new failure.

The current values are `OFF_TAPE_SHARE_FLOOR` 0.0013 and `CEILING` 0.0069 (`constants.py:1662`, `:1669`), `HEALTH_MINUTE_SESSION_MIN_BARS_PER_MINUTE` 2,500 and `MIN_SYMBOLS` 5,000 (`constants.py:152`, `:160`).

Fix: name the measurement, the walkthrough step that records it, and the criterion.

### [CONCERN] closing_print on utc rollups cannot be computed from the rule given

D5 says the flag becomes true "only where the stored bar came from EODHD". `closing_print_marks` is computed from timestamps alone (src/manta_trading/market/closing_print.py:36-54), and rollups do not carry the provider column (architecture 2014-2015). The utc rollups at 5m to 4h stamped at the extended close are served with the flag, and the test (line 491) covers only 1m. Fix: state the rule for rollups, and add a rollup test line.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`closing_print` cannot depend on the bar's provider for rollups" (project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:220-222)

`closing_print` is computed from the calendar only (`src/manta_trading/market/closing_print.py:63-84`, `:87-98`; `api_server/routes/bars.py:273-284`). It never reads the provider. The rollups carry no provider column (`140-arch` lines 2014–2015). So "true only where the stored bar came from EODHD" cannot be met for 5m, 15m, 1h and 4h bars at 20:00 ET.

Fix: either limit the provider rule to 1m bars and document it, or drop it. Keep the calendar flag and say in the API reference that it marks the extended-close stamp whatever its source. Test line 491 then applies to 1m only.

### [CONCERN] The Provides statement overclaims: kept sessions do not add up to daily volume

"Minute bars that add up to daily volume from 2023-06-20 on" is false for kept sessions, which keep EODHD bars that failed the check (lines 254-256; the 2026-12-01 example at lines 445-446). Fix: "... except sessions whose `minute_session_loads` status is `kept`."

Reviewer: haiku-xhigh, run 1

Also raised in run 2: ""Minute bars that add up to daily volume from 2023-06-20 on" overstates what the design delivers" (project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:374)

Kept sessions (lines 255–256) and symbols that fail the identity check (lines 251–252) keep EODHD bars, and those do not add up. The architecture's own sentence at lines 2025–2026 makes the same broad claim, while lines 2037–2039 allow keeping.

Fix: narrow the claim to replaced sessions, and name the kept list in `minute_session_loads`.

### [FAIL] Publish takes every symbol's advisory lock in one transaction, which the locking helper and the architecture's one-lock rule both forbid

D4 publishes "one transaction" and "takes the symbols' advisory locks in sorted order" across about 12,240 symbols (line 270). `advisory_lock` raises `AssertionError` when the connection already holds a lock, and the check is on unless `MT_DAEMON_DEBUG=0` (`src/manta_trading/data/locking.py:29`, `:120-128`). The second symbol therefore fails. The minute path catches `Exception` and records a DATABASE failure (`src/manta_trading/data/acquisition/daemon/minute.py:792-797`), so the session would retry without a clear error.

The architecture says the daemon holds at most one (symbol, granularity) lock and that slice 145's daemon must enforce it (`140-arch` lines 1013–1029). The publish is the minute pass's own work.

Lock-table sizing is also unaddressed. PostgreSQL's default `max_locks_per_transaction` of 64 gives about 6,400 slots at `max_connections` 100. The repo does not show a production value, so 12,000 advisory locks in one transaction need confirming. No `lock_timeout` is named for publish, though the daemon uses `DAEMON_LOCK_TIMEOUT` (`minute.py:944`).

`move_history` try-locks the same keys (`move_history.py:128-139`). While a publish holds them, every ticker move fails with `MoveLockUnavailableError`. The design should say so.

Fix: name the locking scheme and its timeouts, then either conform to the one-lock rule or amend architecture 140 and say so.

Reviewer: haiku-xhigh, run 2

Also raised in run 1: "Publish takes every symbol's advisory lock at once, against the architecture's daemon rule" (project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:193-194)

Architecture 1013-1029 says the daemon "holds at most one (symbol, granularity) lock at any time", that this is a design constraint, and that slice 145's daemon "must enforce it". D4 has the publish take all symbols' locks in sorted order inside one transaction, which the rule forbids. The rule was written so that no daemon-versus-backtest deadlock is possible, so it cannot be relaxed silently. Fix: publish takes a single session-scoped key in another family, or the architecture amends the rule for publish explicitly.

### [FAIL] The 2026-12-04 span deletes 2026-12-07's Friday-evening bars

Lines 189–191 say the span before 2026-12-07 is the ET calendar day, and that the evening minutes "belong to 2026-12-07, so replacing 2026-12-04 leaves them alone." Both cannot hold.

`build_session_window` gives 2026-12-04 the window [00:00 ET 12-04, 00:00 ET 12-05) (`src/manta_trading/data/quality/minute_volume.py:91-93`). That window includes Friday 20:00–24:00 ET, which the design gives to 2026-12-07 (2026-12-07's span starts at 12-04's extended close). Only 2026-12-04 overlaps this way.

Replacing 2026-12-04 after 2026-12-07 is loaded, as Test Case line 479 requires, would delete 12-07's evening bars. Slice 178's judge for 12-04 would also count them.

Fix: clamp the delete range and the judged window for pre-2026-12-07 sessions to their own extended close (20:00 ET, or 17:00 on an early close). State which of the 178 judge or the publish takes the clamp.

Reviewer: haiku-xhigh, run 2

Also raised in run 1: "The 2026-12-04 span overlaps 2026-12-07 and the pull, staging and delete are not clipped" (project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:189-191)

D4 gives 2026-12-04 the ET calendar day, which runs to midnight and so includes 20:00 to 24:00 ET on 12-04. Those minutes belong to 2026-12-07 (line 191; test line 479). The design says only "leaves them alone". If the staged 12-04 bars include them, the insert collides with the stored 12-07 bars on the unique (symbol, time) index (minute.py:1307-1308), and the first history week fails at publish. Fix: state the clipped window [ET day start, 20:00 ET) for 12-04 across the pull, staging, delete and insert.

### [FAIL] Publishing does not split the 179 UNKNOWN row, so loaded sessions stay covered by a gap

The design says "`update_data_gaps` replaces only rows that lie wholly inside its window, so publishing splits a longer row itself" (project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:231-233). The test at lines 482-483 expects two rows left, without 12-15. The code deletes only rows with `gap_start >= from_ts AND gap_end <= to_ts` (lines 341-346). Its docstring (lines 328-331) says a straddling row survives and that callers must widen the window to contain it, as `scripts/repair_921_minute_sessions.py` does. The 179 row runs 2026-12-07 to 12-24 (design line 482), so each forward session published with a session-sized window leaves that row covering it. Success criterion line 395 ("No UNKNOWN minute gap row covers a loaded session") then fails on every session in that range during normal nightly loads. Fix: publish widens its window to each straddling row, and the test case expects the row to be split.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Walkthrough step 5's first request is refused as written

The API refuses `limit` with `start`: "limit counts back from end; omit start" (src/manta_trading/api_server/routes/bars_admission.py:138-142, HTTP 422). The request is `granularity=1m&start=2026-12-08&end=2026-12-08&limit=5`. Fix: drop `start=` and send `end=2026-12-08&limit=5`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Walkthrough steps 3 and 4 state outcomes the design's own rules do not guarantee

Step 3 expects `replaced` for every history session. Step 4 expects `PASS` for 2026-12-01 (`--to` defaults to `--from`, so only that day is judged; src/manta_trading/cli/commands/minute_volume.py:141-149). The design lets a history session be `kept` when its new share is not lower (lines 254-256), and a kept session keeps the EODHD bars that failed. Step 4 also judges 2026-12-08, whose daily volume may not be final when the cutover runs (success criterion line 389 says "that has final daily volume"). Fix: step 3 accepts `kept` with its figures; step 4 names the expected status and runs 12-08 only once its daily volume is final.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The new refresh job is outside the coverage repair lock and the repair pause

D9's job refreshes the four rollups and `minute_coverage`, the caggs that `caggs repair` and `repair-coverage` also work on. Architecture 1893-1898 says a coverage repair pauses the family's coverage jobs and takes its family lock (1928-1931). `caggs repair` refuses while the coverage index's refresh is paused (src/manta_trading/market/maintenance/cagg_repair.py:209-222), and its pre-flight checks refresh and columnstore policies (cagg_repair.py:21-22). The design does not say whether the job takes `COVERAGE_REPAIR_LOCK_KEYS`, is in the pause set, or is visible to either pre-flight. Fix: state the job's lock, pause and pre-flight behaviour.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The refresh job's schedule is not stated, and the 24-hour health bound depends on it

D9 defines the job without an interval. Health fails when a published session's rollups are not refreshed after 24 hours (lines 309-311), and the cutover waits for a week's refresh (line 350). Fix: state the interval and first run, and set the 24-hour bound at a clear multiple of the interval.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Failure modes have no stated values and several are not handled

"Retried a fixed number of times" and "timeouts" give no number and no timeout. The existing values are three retries, a 10-second connect and a 30-second read (http_retry.py:32-35). Not covered: the status and body of a refused batch (`invalid symbol`); a response that is not JSON or has no page token (`_parse_page` raises `AlpacaTradesError`, alpaca_trades.py:91-107); a 429 with no reset header; and a publish that cannot take its locks (`try_advisory_lock` returns false). Fix: name the values and add one Test Cases line for each case.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The design relies on an Alpaca daily-bars request that does not exist, and the selector parameter is not named

D7 compares Alpaca's daily bars "under both readings" for delisted and `_old` symbols, and says Alpaca follows history from today's name "unless told otherwise". The only Alpaca endpoint in `src/` is the single-symbol trades client (src/manta_trading/data/historical_minute/alpaca_trades.py:27). D1 specifies only the trades request and its budget (lines 131-138), so the daily-bar requests are unbudgeted. The parameter that selects the old reading is not named. Fix: specify the endpoint, the parameter and the budget, and add the client to Component Structure.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Per-symbol EODHD fallback in replaced sessions conflicts with the architecture; the slice plan asks for it

Architecture 1690-1691 (out of scope) says "A second minute provider replaces whole sessions; it does not fill holes inside another's." Architecture 2028-2031 defines the unit as a session. D7 keeps EODHD bars for failing symbols, so one replaced session can hold two providers. The slice plan entry (project-documents/user/architecture/140-slices.data-quality-operations.md, line 121) asks for the same thing: "A symbol whose prices do not match its daily bar keeps its EODHD bars." The architecture and the plan disagree, and the design follows the plan. The PM needs to reconcile them before implementation: amend the architecture sentence, or change the plan and drop the fallback, which changes this slice's scope.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The 01:25 timer breaks an existing ordering test and pins the old time in another

`test/unit/test_firing_schedule.py:255` asserts `max(DAILY_PASS_FIRING_TIMES_UTC) < min(MINUTE_PASS_FIRING_TIMES_UTC)`. Daily is (00:35, 12:35) (src/manta_trading/constants.py:252), so 12:35 is not before 01:25 and the assertion fails. `test/unit/test_constants.py:424` pins `(time(13, 5),)`. The design names only the drift test (`test/unit/deploy/test_units.py`). The comment at `deploy/systemd/mt-minute-pass.timer:6-10` still explains the 30-minute offset from the daily pass. Fix: list all three, and decide whether daily-before-minute ordering is still wanted, since the EODHD quota reason for it goes away.

Reviewer: haiku-xhigh, run 1

### [CONCERN] "providers/eodhd.py" names three files, and deleting the wrong one breaks daily and split code

Three `providers/eodhd.py` modules exist: `src/manta_trading/data/historical_minute/providers/eodhd.py` (the minute provider), `src/manta_trading/data/acquisition/daily/providers/eodhd.py`, and `src/manta_trading/data/adjustment/providers/eodhd.py`. The last two stay under D11. D11 also removes `build_minute_provider` (`historical_minute/providers/__init__.py:28`), which leaves that package empty. `MinuteProviderName.ALPACA` must be added in `historical_minute/provider.py:52-61`, and the component table omits that file. Fix: give full paths for each removal and each addition.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Removing EODHD_INTRADAY_* removes the minute history floor, and the 2023-06-20 cut-off has no name

`EODHD_INTRADAY_HORIZON` (`src/manta_trading/constants.py:391`) is the default floor of minute history (constants.py:396; `config/__init__.py:343`; `cli/commands/data.py:2840`; `data/acquisition/daemon/minute.py:261, 278`). D11 removes it without a replacement. The 2023-06-20 cut-off appears in the Overview, D4, D7 and the test cases (lines 477-495) with no constant. The refetch refusal test (line 495) needs one. Fix: define `ALPACA_MINUTE_FIRST_SESSION = date(2023, 6, 20)`, say what `MT_MINUTE_HISTORY_START` does now, and update architecture 1250-1254.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Orphaned modules are missing from the removal list, and the new package name collides with one of them

`src/manta_trading/data/acquisition/daemon/minute_sessions.py` (`judge_chunk_by_sessions`) is imported only by `daemon/minute.py:37-38` and its own test. It is not in D11's removal list. `src/manta_trading/data/gaps/repair_921.py` is used only by the 921 scripts, which D11 does remove, and is not listed either. The new package `data/acquisition/minute_sessions/` shares the first module's name. The 15-minute `MINUTE_PROVIDER_PUBLICATION_LAG` (constants.py:193) is read today only by `minute_sessions.py:22, 87` and `repair_921.py`, both removed, and the design does not name its new reader. Fix: list both modules for removal or keep one by name, rename the new package, and name the 15-minute constant's reader.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A universe-layer move now depends on the acquisition loader's private staging tables

`data/universe/move_history.py` (176) would have to know the loader's staging tables. The dependency runs the wrong way, since the loader already depends on the universe layer. Alternative: key staging by `instrument_id`, which is stable across a rename (move_history.py:271 updates the ticker on `instruments`), or re-check at publish that the staged `instrument_id` still names the ticker. Then `move_history` stays unaware of the loader.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Indexes and delisted symbols become permanently STALE for minutes

D10 says they "read STALE for minutes". Architecture 338-342 explains that an always-on STALE is noise, which is why the 922 amendment changed the rule. Indexes have no minute bars (line 325-326), so the design makes a permanent STALE for symbols that cannot be loaded. Fix: give indexes and delisted symbols an empty minute target window, so `data_status` does not count them.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Proportionality: evidence is repeated across sections, and the design can be cut by several dozen lines

Measurements are repeated in Overview (38-40), Value (45-50), D2 (164-170), D4 (196-201), D7 (242-248), D8 (270-271), D9 (286-287), and D10 (303-304, which restates architecture 338-352). Cuts: (1) reduce Value to one line per claim and move the numbers into the slice notes; (2) reduce the D4 log-volume figures (196-201) to one sentence; (3) reduce the D7 match counts (242-245, 248) and the D8 counts (270-271) to their rules; (4) replace the D10 status paragraph (303-304) with a reference to the architecture. Keep the rejected alternatives.

Reviewer: haiku-xhigh, run 1

### [CONCERN] D1's reason for removing the 500-page cap misdescribes the present client

"A cut-off session would look complete" is not what the present `fetch` does: it raises `AlpacaTradesError` after 500 pages (src/manta_trading/data/historical_minute/alpaca_trades.py:168-183). Removing the cap also removes the only guard against a runaway page loop. The repeated-token test (line 473) catches only an exact repeat. Fix: correct the rationale, and keep a page ceiling that raises, sized above the 13,200 pages a session can need.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The existing test suite is not run, and many tests pin what the design removes or changes

Step 1 runs only `-k "trade_bars or alpaca or minute_sessions"`. No step runs the full suite, and the success criteria (lines 401–403) cover only new tests. Existing tests that the change breaks include:

- `test/unit/data/acquisition/daemon/test_minute.py` (193 matching lines)
- `test/unit/test_firing_schedule.py` (18)
- `test/unit/deploy/test_units.py` (the timer drift test, which pins `MINUTE_PASS_FIRING_TIMES_UTC`)
- `test/unit/test_data_processor.py` (7)
- `test/integration/test_off_tape_marking.py:19`, which imports `_insert_minute_bars` from `daemon/minute.py`
- the overview, health and operations tests that pin `minute_firing_days`

Fix: add the full unit and integration run to the walkthrough, and list the tests to delete or rewrite.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The `acquisition_state` provider tag is unspecified, and the readers would break on either choice

Publish writes `acquisition_state`, but the design never names the provider value. Two existing paths disagree with each other:

- `update_data_gaps` hard-codes `'eodhd'` (`src/manta_trading/data/gaps/update_data_gaps.py:377`), as does `_record_minute_attempt` (`minute.py:1459-1463`). Using either would label Alpaca attempts as EODHD.
- The table's key includes provider (`ON CONFLICT (symbol, granularity, provider)`). `data_status` joins on symbol and granularity only (`market/schema/migrations/minute.py:606-607`). A second `'alpaca'` row would double every symbol in `mt data status` and the API status.
- `iter_active_instruments` filters `s.provider = 'eodhd'` (`data/acquisition/symbols.py:71-74`), so `'alpaca'` rows would hide attempts from the ordering.

Also, `update_data_gaps` takes an `outcome` argument (`update_data_gaps.py:56`) that the interface list omits.

Fix: name the provider value publish writes, and change the `data_status` join and `symbols.py` to match, or keep `'eodhd'` and say so.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The `_old` rule misses the `_old1`, `_old2` and `_old3` twins that exist in production

D7 applies the two-reading check to "those ending in `_old`", and D8 lists only `X_old` and `X_old3`. Slice 176 creates `X_old`, `_old1`, … (`140-arch` lines 1956–1957). Production has them: the 179 cutover log lists `AGII -> AGII_old1` (line 47), `AAC -> AAC_old3` (line 39) and `APAC -> APAC_old2` (line 303). A symbol such as `AGII_old1` does not end in `_old`, so it gets only today's-name reading. Its history then belongs to the wrong company unless the identity check rejects it, and when it does reject it the symbol silently keeps EODHD bars.

Fix: match `_old\d*` in D7 and D8. Add a Test Case line beside line 485, which covers only `X_old`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Client, daily-bar and judge interfaces are not specified

- **The client.** `AlpacaTradesClient.fetch` is single-symbol and accumulates each symbol's trades in a list (`alpaca_trades.py:156-183`). The design needs a many-symbol request with a response keyed by symbol, per-page aggregation (line 530), a repeated-token guard (line 473) and the invalid-symbol retry (lines 139–140). The component row says only "gains the request for many symbols."
- **The daily-bar request.** D7's two-reading check (lines 249–250) fetches Alpaca daily bars, which has no component.
- **The new-set judge.** Lines 254–256 judge "the new set" with 178's check. `read_symbol_volumes` takes a connection and a window and reads stored volumes (`src/manta_trading/data/quality/minute_volume.py:318-319`). Nothing in it accepts a staged set, so the design must say how `SymbolVolume` values for staged bars are built.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The off-tape sweep rewrites trade-built marks

D2 says `mt data off-tape sweep` "works on EODHD bars only," and the architecture says the sweep skips trade-built bars (`140-arch` lines 1807–1809). The code does not do that. `off_tape_sweep.py` selects a chunk when it holds any NULL mark (lines 75–78, 134–135). Then `chunk_masks` (lines 185–195) reads every bar in the chunk through `iter_symbol_frames`, runs the statistical detector, and `write_masks` (`off_tape_store.py:105-128`) writes all of them back.

Trade-built bars in a pending chunk therefore get statistical marks in place of 0 or 15. Real prices can be clamped, and an all-marked minute can return to the rollups.

Fix: exclude `provider = 'alpaca'` rows from the read and the write. Add a Test Case: a chunk with both NULL-marked and trade-built bars leaves the trade-built marks unchanged.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A release waits for the whole history run

`upgrade_production.py` stops each active timer, then waits for its service to end (lines 82–89). Stopping `mt-minute-pass.timer` does not stop a running oneshot. After cutover, the pass runs from 01:25 UTC until 30 minutes before the next firing, which is nearly a day. A release would wait that long.

The fix is to stop `mt-minute-pass.service`. Sudoers allows `systemctl stop mt-minute-pass.service` (`deploy/sudoers.d/manta-ops:10`). The wait should be skipped for the minute unit. Integration requirement line 413 depends on this.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Publish and the rollups disagree about what readers see

D4 promises "Readers see the old session or the new one, never a mixture" (lines 187–188). D9 says that until the refresh runs, "the rollups still show the old session" (line 284). A 1m reader and a 5m reader can therefore see different versions for hours. The refresh job's schedule is not stated (lines 279–282), so the 24-hour health bound (lines 309–311) cannot be checked.

Fix: state the job's schedule, and narrow lines 187–188 to `minute_ohlcv` readers.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Indexes, delisted symbols and the history's symbol set are inconsistent

D10 says indexes and delisted symbols "are no longer attempted" (lines 303–304). D7 applies the history loader to delisted symbols (lines 249–250). D6 names the symbol set only for forward sessions (line 228). The history's symbol set is never stated.

Fix: state the symbol set for history, and make D10 agree with it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The cutover's waiting and stop/start steps have no stated mechanism

Step 3 says "Follow the ledger until all sessions from 2026-12-07 to the last completed one are loaded." That is 14 sessions (12-07 through 12-24). At 8,500–13,200 requests each, the total is about 120,000–185,000 requests, or 10–15 hours at 200 a minute.

The design does not say whether the script blocks that long, how often it polls, or what it exits with when the pass is still running. Step 4 ("stop the pass in the middle of the first history week") names no command. Sudoers allows `systemctl stop` and `start --no-block` on `mt-minute-pass.service` (`deploy/sudoers.d/manta-ops:10`, `:21`).

Fix: state the wait and exit behaviour, and the commands for stop and start.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The `data_status` NFR is not restated

D10 changes the walk anchor and the `acquisition_state` rows that `data_status` reads. The architecture states that read's NFR: originally sub-second, now a no-regression margin against the 7.8 s raw scan, tracked by `test/load/test_167_data_status_nfr.py` (`140-arch` lines 117–119, 261–266). The design does not restate the target.

Fix: add the restatement and the test to Technical Requirements.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Scope that can be cut or deferred

- **Provider-aware `closing_print`** (lines 220–222) cannot be met for rollups (see the finding above). Limit it to 1m or drop it.
- **Two-reading Alpaca daily-bar check** for delisted and `_old` symbols (lines 249–250) adds an endpoint and a comparison. If the slice plan does not assign reused tickers to this slice, keep their EODHD bars and defer the check.
- **The production stop-and-restart drill** in step 4 (lines 348–349) repeats Test Case line 474, which covers the resume. Run it as an integration test and drop the drill.
- **Dead code** from the removal (`daemon/minute_sessions.py`, and `MINUTE_PROVIDER_PUBLICATION_LAG` if nothing else reads it). Delete it with the code.
- **Restated figures** in Value and Overview (lines 31–50) and the measurements in D2–D9 repeat what the walkthrough and Test Cases check. Keep one statement of each.

Any cut must still keep what the slice plan assigns to this slice, which I could not check.

Reviewer: haiku-xhigh, run 2

### [NOTE] The request spec omits feed=sip, which the existing client sends

The existing client sends `feed=sip` (alpaca_trades.py:28, 160). The volume match (lines 45-46) and the 15-minute timing in D10 (line 296) depend on the consolidated feed. Name it in D1.

Reviewer: haiku-xhigh, run 1

### [NOTE] Publishing one history week per transaction departs from the architecture's session unit

Architecture 2028-2030 defines the unit as a session, and D4 publishes up to five sessions per transaction. The week is needed for log volume (measured in the design), and no reader sees a mixture. Say that the history's atomic unit is the week, and amend architecture 2028 to match.

Reviewer: haiku-xhigh, run 1

### [NOTE] Walkthrough step 2's check on 179's result names no report

The check reads "slice 179's cutover reported PASS", but no path is given. A report exists at `project-documents/user/notes/2026-12-26-125803-179-cutover.log`. Name the file the script reads.

Reviewer: haiku-xhigh, run 1

### [NOTE] Consumes-from says no other part of 179 is needed, but the publish needs 179's provider column

Prerequisites (lines 78-80) list `minute_ohlcv.provider` from 179, and the publish must write it (NOT NULL, migration 073 at minute.py:2935-2947). State that dependency in the consumes line.

Reviewer: haiku-xhigh, run 1

### [NOTE] The start-date rationale conflicts with its own 2023-06-16 measurement

The section says "the start is where the fault starts" and then reports 25 symbols out of band on 2023-06-16, but replacement stops at 2023-06-20. Say why 06-16 is not replaced (it is inside the band), so the boundary is not read as the first fault.

Reviewer: haiku-xhigh, run 1

### [NOTE] Issues #88 and #93 are outside the plan entry, and updating them is outward-facing

The plan entry names #92 only. Closing #92 and updating #88 and #93 are actions on the project's GitHub issues. Confirm they are wanted before the work runs.

Reviewer: haiku-xhigh, run 1

### [PASS] The plan's scope items (1) to (6) are all in the design

Client (D1), trade bars and provider (D2, D5), forward load and nightly pass (D6, D10), history (D7), rollups (D9), EODHD intraday removal (D11), and the cutover and docs (line 62) all match the plan entry (140-slices line 121). The exclusions match its "not bought" list.

Reviewer: haiku-xhigh, run 1

### [PASS] The interfaces and names the design consumes exist

`SessionWindow`, `read_session_windows`, `read_symbol_volumes`, `judge_session_volume` (src/manta_trading/data/quality/minute_volume.py:54, 130, 199, 318) and `counts_toward_volume` (alpaca_trades.py:56) exist. `update_data_gaps` runs inside the caller's transaction (update_data_gaps.py:59-64). Migration 073 exists (minute.py:2935), so 074 is the next number (design line 102). `MT_ALPACA_API_KEY` and `MT_ALPACA_API_SECRET` are settings (README.md:118-119).

Reviewer: haiku-xhigh, run 1

### [PASS] The leftover MT_MINUTE_FIRING_DAYS line and the systemctl claim are right

`src/manta_trading/config/__init__.py:112` sets `extra="ignore"`, so a leftover line is ignored. `deploy/sudoers.d/manta-ops` allows `systemctl enable --now` only for `mt-accounting-pass.timer` (line 20) and allows the installer with any arguments (lines 25, 29). The design's `--enable-timer` route is therefore the right one.

Reviewer: haiku-xhigh, run 1

### [NOTE] "The start is where the fault starts" is unclear

The sentence names 2023-06-16, which had 25 symbols out of band, as an example of the fault. The boundary is 2023-06-20. State whether 06-16 is clean, and why sessions before 06-20 keep EODHD bars despite it.

Reviewer: haiku-xhigh, run 2

### [NOTE] The 179 precondition is not yet met

The 179 cutover log (`project-documents/user/notes/2026-12-26-125803-179-cutover.log`) ends at week 25 of 1,197 (lines 337–385) with no PASS line. Its line 9 confirms `mt-minute-pass.timer` is off, so the timer must be enabled at step 6. The design correctly gates on 179's PASS; this step cannot pass yet.

Reviewer: haiku-xhigh, run 2

### [NOTE] Indexes and delisted symbols will show STALE permanently

The default filter for `mt data status` is `GAPS,STALE,FAILED` (`cli/commands/data.py:982-984`), so these symbols will appear in the default output indefinitely. This is accepted in the design, but the operator should know.

Reviewer: haiku-xhigh, run 2

### [NOTE] The architecture contradicts itself on keeping symbols within a replaced session

The design follows the architecture's 180 amendment (`140-arch` lines 2037–2039), which keeps EODHD bars for symbols that are not replaced. The older text at lines 1690–1691 says a second provider "replaces whole sessions." The architecture should reconcile the two.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 45422 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 124
- Tokens — prompt / cached / cache write / completion / reasoning: 12134370 / 11536201 / 598057 / 383477 / not computed
- Duration: 1557.2 s
- Cost: $1.85
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
