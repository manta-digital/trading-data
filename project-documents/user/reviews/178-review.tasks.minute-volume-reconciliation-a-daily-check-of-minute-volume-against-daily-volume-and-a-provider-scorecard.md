---
docType: review
layer: project
reviewType: tasks
slice: minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261223
dateUpdated: 20261223
reviewedSha: 7fbd3153692f1f06630eb59d799c90fe15ab7d9e
reviewedBlob: ffe6223f03e7bde6ec6f326c4630ca70c379d672
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md"
    chars: 29185
    sha256: f4e23b67e653bf70e288b5ec48f41e35ad57e71951ada3a2d21272eb730a9b78
    whole: true
  - key: against
    path: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md"
    chars: 27395
    sha256: db22123f8a318a8386cc9998842716f6615ad8ad0136d0530c69f1fb0465ed9e
    whole: true
filesRead:
  - "src/manta_trading/cli/commands/health.py"
  - "src/manta_trading/cli/commands/minute_session_mass.py"
  - "src/manta_trading/cli/commands/health_off_tape.py"
  - "test/unit/cli/commands/test_data_health.py"
  - "test/integration/test_cagg_repair_target_next.py"
  - "src/manta_trading/api/http_retry.py"
  - "test/conftest.py"
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - "test/unit/test_constants.py"
  - "src/manta_trading/data/adjustment/k_factor.py"
  - "src/manta_trading/cli/commands/health_coverage.py"
  - "src/manta_trading/data/universe/eodhd_classification.py"
  - "src/manta_trading/data/quality/off_tape_store.py"
  - "test/integration/test_health_coverage_parity.py"
  - "test/unit/cli/test_data_help_layout.py"
  - "src/manta_trading/cli/commands/calendar_sessions.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "scripts/cut_off_tape_fixtures.py"
  - "test/fixtures/off_tape/README.md"
  - "src/manta_trading/data/base/session_population.py"
  - "src/manta_trading/market/schema/migrations/nyse_session_bounds.py"
searches:
  - "grep OVERNIGHT_VOLUME_FIRST_SESSION|HEALTH_MINUTE_SESSION_CALENDAR|HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT|DB_CONNECT_TIMEOUT_SECONDS|MINUTE_VOLUME_|SCORECARD_|ALPACA_ in ."
  - "grep def (compute_k_factor|et_day_start|request_with_retry|select_judged_session|fetch_candidate_sessions)\\b|class (RetryPolicy|EodhdSymbolListClient|TradingSessionBounds|EodhdType|HealthCheck|CheckSeverity)\\b in ."
  - "list_files **/{constants.py,config/__init__.py,cli/commands/health*.py,cli/commands/minute_session_mass.py,cli/commands/data.py,cli/help_layout.py,cli/commands/calendar_sessions.py,data/historical_minute/*.py,data/quality/*.py,scripts/cut_*.py,test/fixtures/**/README.md,test/*.py,test/unit/test_constants.py,te\u2026 in ."
  - "grep OVERNIGHT_VOLUME_FIRST_SESSION|HEALTH_MINUTE_SESSION_CALENDAR|HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT|DB_CONNECT_TIMEOUT_SECONDS|MINUTE_VOLUME_|SCORECARD_|ALPACA_|OFF_TAPE_SHARE in /home/manta/source/repos/manta/trading-data/src"
  - "grep def (compute_k_factor|et_day_start|request_with_retry|select_judged_session|fetch_candidate_sessions|gather)\\b|class (RetryPolicy|EodhdSymbolListClient|TradingSessionBounds|EodhdType|HealthCheck|CheckSeverity)\\b in /home/manta/source/repos/manta/trading-data/src"
  - "grep savepoint|QueryCanceled|try:|except psycopg|transaction\\(\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health_coverage.py"
  - "grep gather\\(|from manta_trading.cli.commands.health import|cagg_repair_target_next|062 in /home/manta/source/repos/manta/trading-data/test"
  - "grep checks failing|of \\d+ checks|len\\(checks\\)|len\\(\\w*checks\\w*\\)|== \\d+ checks|\"minute session mass\"|render_lines\\(|verdict_line\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep extended_open_utc|extended_close_utc in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep import gather|health\\.gather|commands\\.health import|from manta_trading.cli.commands import health in /home/manta/source/repos/manta/trading-data/src"
  - "grep 068|extended_open_utc|ALTER TABLE trading_sessions in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep api_key|api_secret|_api_key|env_prefix|alpaca|polygon|eodhd|class Settings|model_config in /home/manta/source/repos/manta/trading-data/src/manta_trading/config/__init__.py"
  - "grep class Split\\b|class Split\\(|class Dividend\\b|ca_snapshot|def _load|prev_closes\\b.*=|dividends.*or|splits.*or in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/k_factor.py"
  - "grep Everyday|\"health\"|health|minute-session|minute_session in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep Everyday|help_layout|def test_.*(panel|registered|every) in /home/manta/source/repos/manta/trading-data/test"
  - "grep def (session_migrated_db|module_migrated_db|ephemeral_db|full_chain\\w*|\\w*full_chain\\w*)\\b|def apply_kalshi_track|\\\"--db-url\\\"|\\\"--eodhd-dir\\\"|add_argument\\(\\s*\\\"--(db-url|eodhd-dir)\\\" in /home/manta/source/repos/manta/trading-data"
  - "grep MinuteVolumeBar|class .*Alpaca|alpaca|__all__ in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/historical_minute"
  - "grep AsyncClient\\(|async with|def _fetch|def preflight|def fetch_symbols|self\\._policy in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/eodhd_symbol_list_client.py"
  - "grep typer\\.Option|def _.*date|date\\.fromisoformat|strptime|datetime\\.date|parser|typer in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/calendar_sessions.py"
  - "grep CREATE TABLE(?: IF NOT EXISTS)?\\s+(instruments|splits|daily_ohlcv|minute_ohlcv|trading_sessions)\\b|2028-12-29|2020-01-02|CREATE UNIQUE INDEX.*instruments|instruments.*UNIQUE in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep CREATE TABLE IF NOT EXISTS instruments|PRIMARY KEY \\(symbol|UNIQUE \\(symbol|CREATE UNIQUE INDEX[^\\n]*instruments|CREATE TABLE IF NOT EXISTS daily_ohlcv|hypertable.*daily_ohlcv|daily_ohlcv.*time in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep 2028|2020-01-02|seed.*calendar|populate.*trading_sessions|trading_sessions.*INSERT|ensure_trading_sessions|NYSE in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep MT_EODHD_API_KEY|MT_FINNHUB_API_KEY|MT_DATABENTO_API_KEY|Optional|env_sample|\\.env_sample in /home/manta/source/repos/manta/trading-data"
  - "grep ^## |^### |Off-tape|off-tape|mt data health|Revision Log|introduction in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks/100-production-operations.md"
  - "grep Scope amendment|^## |^### |amend|178|reconcil in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep ^## \\[?Unreleased|^## Unreleased|^## \\[Unreleased\\] in /home/manta/source/repos/manta/trading-data/CHANGELOG.md"
  - "grep HEALTH_MINUTE_SESSION_COLLECTION_LAG|MINUTE_PASS_FIRING_TIMES_UTC|HEALTH_MINUTE_SESSION_SYMBOL_MIN_BARS|HEALTH_MINUTE_SESSION_MIN_SYMBOLS|HEALTH_MINUTE_SESSION_MIN_BARS_PER_MINUTE in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep apply_kalshi_track|def _(fixture|db|gather|settings)|@pytest.fixture|import in /home/manta/source/repos/manta/trading-data/test/integration/test_health_coverage_parity.py"
  - "grep comparison provider|read-only comparison|comparison source|Scope amendment|amend in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep minute_firing_days|MT_MINUTE_FIRING_DAYS in /home/manta/source/repos/manta/trading-data/src/manta_trading/config/__init__.py"
  - "grep comparison|read-only|Alpaca|alpaca|Polygon|trades in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep comparison in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep minute_firing_days.*=|firing_days.*None|parse_firing_days\\(|def parse_firing_days in /home/manta/source/repos/manta/trading-data/src/manta_trading/config/__init__.py"
  - "list_files project-documents/user/architecture/140*.md in ."
  - "grep comparison provider|read-only comparison|comparison source|allow a read-only in /home/manta/source/repos/manta/trading-data/project-documents"
  - "list_files JPM.json.gz in /data/eodhd-final-pull/eod"
  - "list_files postgresql.conf in /data/restore-20261213/conf"
  - "list_files test/integration/{test_health_value_parity.py,test_health_coverage_parity.py,test_cagg_repair_target_next.py,test_minute_volume_query.py,test_health_minute_volume.py} in ."
  - "list_files {test/fixtures/minute_volume,scripts/cut_minute_volume_fixtures.py,test/minute_volume_support.py,src/manta_trading/cli/commands/minute_volume.py,src/manta_trading/cli/commands/health_minute_volume.py,src/manta_trading/data/quality/minute_volume.py,src/manta_trading/data/quality/minute_scorecard.py,s\u2026 in ."
  - "grep import gather|gather,|from manta_trading.cli.commands.(health|overview)|^from .*gather in /home/manta/source/repos/manta/trading-data/test/integration/test_operations_serving.py"
  - "grep env_sample|__all__|CHANGELOG|README\\.md|runbook|100-production|architecture/140|dateUpdated in /home/manta/source/repos/manta/trading-data/test"
  - "grep env_sample|CHANGELOG|runbook|architecture/140|100-production|README\\.md|dateUpdated|Revision Log in /home/manta/source/repos/manta/trading-data/test"
  - "grep \\\"(health|accounting|off-tape|status)\\\"\\s*[,)]|\\[\\\"health\\\"|\\bcommands\\b.*==|registered.*== in /home/manta/source/repos/manta/trading-data/test/unit"
  - "grep commands\\.health\\.gather|health\\.psycopg\\.connect|def _run|invoke\\(app, \\[\\\"data\\\", \\\"health\\\" in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands"
  - "grep \\\"data\\\", \\\"health\\\"|'data', 'health'|mt data health|\\\"health\\\"\\] in /home/manta/source/repos/manta/trading-data/test"
  - "grep \\\"data\\\", \\\"health\\\"|mt data health in /home/manta/source/repos/manta/trading-data/test"
  - "grep cut_off_tape|cut_tick_fixtures|minute session mass|off-tape share in /home/manta/source/repos/manta/trading-data"
  - "grep mt data health|data health in /home/manta/source/repos/manta/trading-data/README.md"
  - "grep CREATE TABLE IF NOT EXISTS (minute_ohlcv|trading_sessions)\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "list_files src/manta_trading/providers/profiles.py in ."
  - "grep def _(key|check)\\w*|api_key|one key|key check in /home/manta/source/repos/manta/trading-data/src/manta_trading/providers/profiles.py"
  - "grep HEALTH_MINUTE_SESSION_CALENDAR|HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT|DB_CONNECT_TIMEOUT_SECONDS|OVERNIGHT_VOLUME_FIRST_SESSION|MINUTE_VOLUME_|SCORECARD_|ALPACA_|class MinuteVolumeBar|class SessionWindow in /home/manta/source/repos/manta/trading-data"
  - "grep def compute_k_factor|def request_with_retry|class RetryPolicy|def et_day_start|class EodhdType|def select_judged_session|def fetch_candidate_sessions|class CheckSeverity|class HealthCheck|def verdict_line|EXIT_HEALTHY\\s*=|EXIT_UNAVAILABLE\\s*=|def gather\\b|class EodhdSymbolListClient|default_transact\u2026 in /home/manta/source/repos/manta/trading-data/src"
  - "list_files **/{constants.py,data_structures.py,k_factor.py,http_retry.py,off_tape_store.py,eodhd_classification.py,minute_session_mass.py,health.py,health_coverage.py,calendar_sessions.py,help_layout.py,data.py} in /home/manta/source/repos/manta/trading-data/src"
  - "grep HEALTH_MINUTE_SESSION_CALENDAR|HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT|DB_CONNECT_TIMEOUT_SECONDS|OFF_TAPE_SHARE|alpaca|ALPACA|MINUTE_VOLUME|SCORECARD in /home/manta/source/repos/manta/trading-data/src"
  - "grep alpaca|ALPACA|minute_volume|minute-volume|minute_scorecard|OVERNIGHT_VOLUME in /home/manta/source/repos/manta/trading-data"
  - "list_files test/**/{test_constants.py,test_settings.py,test_data_help_layout.py,test_data_health.py,test_cagg_repair_target_next.py,test_health_coverage_parity.py,test_health_value_parity.py,conftest.py} in /home/manta/source/repos/manta/trading-data"
  - "grep def (session_migrated_db|module_migrated_db|migrated_db)\\b|seed_nyse|trading_sessions|2028|2020-01-02|migrat\\w+ through|up to 0\\d\\d|version\\s*<=?\\s*\\d+|upgrade\\(.*\\d{3} in /home/manta/source/repos/manta/trading-data/test"
  - "grep \\bgather\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep def test_|minute session mass|len\\(checks\\)|checks\\[\\d|assert .*len\\(|symbol list|patch\\( in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_data_health.py"
  - "list_files {src/manta_trading/config/__init__.py,.env_sample,README.md,CHANGELOG.md,src/manta_trading/providers/profiles.py,scripts/cut_off_tape_fixtures.py,test/fixtures/off_tape/*,test/unit/data/quality,test/unit/data/historical_minute,test/unit/cli/commands/test_health_value_parity.py,src/manta_trading/data\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep eodhd_api_key|polygon|finnhub|alpaca|api_key in /home/manta/source/repos/manta/trading-data/src/manta_trading/config"
  - "grep ^__all__|^class |MinuteVolumeBar|first_price in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/historical_minute/data_structures.py"
  - "grep extended_open_utc|extended_close_utc in /home/manta/source/repos/manta/trading-data/src"
  - "grep \"id\": \"06[0-9]_|\"id\":\\s*\"06[0-9] in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "list_files test/unit/data/{quality,historical_minute}/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep ^#+ |Optional|MT_ALPACA|MT_EODHD_API_KEY|mt data health|EODHD_API_KEY in /home/manta/source/repos/manta/trading-data/.env_sample"
  - "grep MT_EODHD|mt data health|Environment|^\\|.*MT_ in /home/manta/source/repos/manta/trading-data/README.md"
  - "grep health|Everyday|minute-|minute_volume|def _date|typer.Option|DateParam|datetime.strptime|date\\.fromisoformat|BadParameter in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep AsyncClient|async with|def fetch|class |asyncio\\.run in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/eodhd_symbol_list_client.py"
  - "grep ^#+ .*[Oo]ff.tape|^#+ .*[Hh]ealth|^#+ .*[Rr]evision|Revision Log|^\\| .*Revision|dateUpdated|^version|^updated in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks/100-production-operations.md"
  - "grep Scope|amend|Amend|^## |^### .*[Rr]econcil in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep Unreleased|^##  in /home/manta/source/repos/manta/trading-data/CHANGELOG.md"
  - "grep health|minute|import|register|add_typer|command\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep comparison|read-only|Scope|scope amendment|amended|Amendment in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep _INDEX\\s*=|THROUGH_063\\s*=|MINUTE_MIGRATIONS\\[:_INDEX\\] in /home/manta/source/repos/manta/trading-data/test/integration/test_cagg_repair_target_next.py"
  - "grep alpaca|Alpaca|minute volume|reconcil in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep ^_ID\\s*=|^_ID:|_ID =  in /home/manta/source/repos/manta/trading-data/test/integration/test_cagg_repair_target_next.py"
  - "grep MINUTE_SESSION|HEALTH_MINUTE|OFF_TAPE_SHARE|def test_|import|assert in /home/manta/source/repos/manta/trading-data/test/unit/test_constants.py"
  - "grep read-only|comparison provider|comparison source|nothing it returns is stored|amended in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep ^- \\[|^## |^###  in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks/100-production-operations.md"
  - "grep Alpaca[^\\n]{0,200}(stored|store|read-only)|(stored|store|read-only)[^\\n]{0,200}Alpaca in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep CREATE TABLE (IF NOT EXISTS )?(instruments|splits|daily_ohlcv)\\b|instruments.*(UNIQUE|PRIMARY KEY)|ex_date|ratio_from|eodhd_type in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep add_argument|argparse|--db-url|--eodhd-dir|read_only|default_transaction_read_only|def main|def _require|sys.exit|raise SystemExit|offset|LIMIT|TABLESAMPLE in /home/manta/source/repos/manta/trading-data/scripts/cut_off_tape_fixtures.py"
  - "grep CREATE TABLE IF NOT EXISTS minute_ohlcv|off_tape\\s+BOOLEAN|volume\\s+(BIGINT|NUMERIC|INTEGER|BIGINT)|ADD COLUMN .*off_tape in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep ^MT_ALPACA_API_(KEY|SECRET)= in /home/manta/source/repos/manta/trading-data/.env"
  - "grep class TradingSessionBounds|from manta_trading.cli.commands.minute_session_mass import|TradingSessionBounds in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/minute_session_mass.py"
  - "grep commands\\.health import|commands import health|health\\.gather|from manta_trading\\.cli\\.commands\\.health import in /home/manta/source/repos/manta/trading-data"
  - "grep minute_firing_days|MT_MINUTE_FIRING_DAYS|def firing_days|firing_weekdays\\s*= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
turns: 127
promptTokens: 9171218
cachedTokens: 8705889
cacheWriteTokens: 465209
completionTokens: 292314
durationSeconds: 1154.6
costUsd: 1.328253
runId: run-20261223-p5-3b462ac8
squadronVersion: 0.26.1
findings:
  - id: F001
    severity: concern
    category: requirements-coverage
    summary: "Health row has no `today` for the splits read"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:183"
  - id: F002
    severity: concern
    category: clarity
    summary: "The early-close test names the wrong session"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:130"
  - id: F003
    severity: concern
    category: correctness
    summary: "`minute-volume` judges sessions that have not closed"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:119"
  - id: F004
    severity: concern
    category: requirements-coverage
    summary: "Task 11's repeated-block rule contradicts D6"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:233"
  - id: F005
    severity: concern
    category: docs
    summary: "The architecture section and amendment are in the other 140 file"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:291"
  - id: F006
    severity: concern
    category: safety
    summary: "The read-only connection is not wired into either command"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:206"
  - id: F007
    severity: concern
    category: clarity
    summary: "The Alpaca fetch in the fixture script is unspecified"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:91"
  - id: F008
    severity: concern
    category: error-handling
    summary: "A missing EODHD file is treated as \"no minute bars\""
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:89"
  - id: F009
    severity: concern
    category: duplication
    summary: "The 2026-12-08 database loader is not shared"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:94"
  - id: F010
    severity: concern
    category: test-coverage
    summary: "The liquidity side of the 4-for-1 split case is not tested"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:171"
  - id: F011
    severity: concern
    category: task-size
    summary: "Task 11 is too large for one task"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:226"
  - id: F012
    severity: concern
    category: requirements-coverage
    summary: "The walkthrough claim about hours for all five symbols is wrong"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:248"
  - id: F013
    severity: concern
    category: sequencing
    summary: "Fixture script needs an Alpaca client that Task 12 creates later"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:91"
  - id: F014
    severity: concern
    category: spec-gap
    summary: "The COPY loader in Task 7 cannot fill NOT NULL columns, and Tasks 8 and 10 reuse a load no task defines for them"
    location: "src/manta_trading/market/schema/migrations/minute.py:1637"
  - id: F015
    severity: concern
    category: docs
    summary: "The architecture 140 amendment that Task 13 says is present does not appear in the file"
    location: "project-documents/user/architecture/140-slices.data-quality-operations.md:117"
  - id: F016
    severity: concern
    category: granularity
    summary: "Tasks 11 and 12 are too large for one pass"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:226"
  - id: F017
    severity: note
    category: clarity
    summary: "`gather`'s `now` argument is a callable"
    location: "src/manta_trading/cli/commands/health.py:156"
  - id: F018
    severity: note
    category: clarity
    summary: "The `minute-volume` text for no minute bars is unspecified"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:207"
  - id: F019
    severity: note
    category: clarity
    summary: "Task 10's \"design's table\" is ambiguous"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:222"
  - id: F020
    severity: note
    category: clarity
    summary: "The connect-timeout constant is outside `constants.py`"
    location: "src/manta_trading/data/kalshi/constants.py:230"
  - id: F021
    severity: note
    category: clarity
    summary: "Band and limit constant names are missing"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:146"
  - id: F022
    severity: note
    category: performance
    summary: "The health path reads raw `minute_ohlcv`, and the timing is unmeasured on production"
    location: "src/manta_trading/cli/commands/minute_session_mass.py:168"
  - id: F023
    severity: note
    category: clarity
    summary: "The success-criterion counts need the split factor"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:97"
  - id: F024
    severity: note
    category: docs
    summary: "Task 13 lets output differences rewrite the design"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:299"
  - id: F025
    severity: note
    category: sequencing
    summary: "The settings commit stands alone"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:76"
  - id: F026
    severity: pass
    category: requirements-coverage
    summary: "INFO rows do not count toward the verdict"
    location: "src/manta_trading/cli/commands/health.py:250"
  - id: F027
    severity: pass
    category: existing-code
    summary: "The named test stubs are accurate, and no other test needs one"
    location: "test/unit/cli/commands/test_data_health.py:619"
  - id: F028
    severity: pass
    category: requirements-coverage
    summary: "Retry behaviour matches what Task 12 assumes"
    location: "src/manta_trading/api/http_retry.py:81-92"
  - id: F029
    severity: pass
    category: sequencing
    summary: "Test placement and commit markers follow the rules"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:136"
  - id: F030
    severity: note
    category: test-spec
    summary: "`gather`'s `now` is a callable, not a datetime"
    location: "src/manta_trading/cli/commands/health.py:152-157"
  - id: F031
    severity: note
    category: conventions
    summary: "`DB_CONNECT_TIMEOUT_SECONDS` does not live in `constants.py`"
    location: "src/manta_trading/data/kalshi/constants.py:230"
  - id: F032
    severity: note
    category: validation
    summary: "Walkthrough step 2 does not run the scorecard or Alpaca tests"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:297"
  - id: F033
    severity: note
    category: spec-gap
    summary: "The `minute-volume` no-minute-bars line has no text"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:207"
  - id: F034
    severity: note
    category: error-handling
    summary: "A zero or negative split ratio escapes both the row and the command"
    location: "src/manta_trading/data/adjustment/k_factor.py:172"
  - id: F035
    severity: note
    category: test-setup
    summary: "A \"policy without waits\" needs non-empty backoff lists"
    location: "src/manta_trading/api/http_retry.py:83"
  - id: F036
    severity: note
    category: scope
    summary: "Some behaviour in Tasks 9 and 11 is not in the design"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:239"
  - id: F037
    severity: pass
    category: coverage
    summary: "Every design success criterion and Test Cases bullet has a task"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:514"
  - id: F038
    severity: pass
    category: existing-tests
    summary: "Existing tests affected by the new row are named or covered by the rule"
    location: "test/integration/test_health_coverage_parity.py:92"
  - id: F039
    severity: pass
    category: existing-code
    summary: "The existing-code claims in the task file hold"
    location: "src/manta_trading/cli/commands/health_coverage.py:120"
  - id: F040
    severity: pass
    category: sequencing
    summary: "Test-with pattern, commit markers and dependencies are sound"
    location: "project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:136"
---

# Review: tasks — slice 178

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 25 findings | $0.7519 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $0.5734 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 18 → 16 findings | $0.0030 |

## Findings

### [CONCERN] Health row has no `today` for the splits read

Task 6 (line 159) makes `read_symbol_volumes(conn, window, *, today)` require `today`, because splits are read "up to today" (line 162). Task 8 (line 183) gives `gather_minute_volume(conn, session)` no `today`, and no step says where it comes from. The only clock in `gather` is `at = now()` (`src/manta_trading/cli/commands/health.py:159`), and the new call sits after the session-mass row at `health.py:206`. Task 8's integration test (line 196) depends on this: its fixture's splits run to the 2026-12-23 cut date (Task 2, line 85), so without the right `today` the expected FAIL counts change. Name the source: `at.date()` in `gather`, and the run date in `minute-volume`.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The health row's signature drops the `today` its reader needs" (src/manta_trading/cli/commands/health.py:199-206)

Task 6 gives the reader `read_symbol_volumes(conn, window, *, today)` (line 159), which reads splits up to `today` (line 162). Task 8 gives the row `gather_minute_volume(conn, session)` (line 183), with no `now` or `today`. `gather` computes `at = now()` (health.py:159) and `judged` from it (lines 199–203). The new call needs `at` passed in. Task 8's integration test pins `gather(..., now=...)` to 2026-12-09 17:00 UTC (line 196). If the row used the wall-clock date, splits dated between 2026-12-09 and today would change the counts the test expects. Fix: `gather_minute_volume(conn, session, *, now: datetime)`, with `today=now.date()` and `gather` passing `at`.

### [CONCERN] The early-close test names the wrong session

Line 130 reads "The session after an early close (use 2027's day after Thanksgiving): the span starts at that session's 17:00 ET close." The day after Thanksgiving 2027 (2027-11-26) is the early-close session itself. The session under test is the next one, Monday 2027-11-29, whose span starts at 2027-11-26 17:00 ET. Read literally, an implementer may test Friday and expect 17:00 ET for Friday's own span, which is wrong. Name the tested session and its expected start.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Early-close test names the wrong session" (project-documents/user/tasks/178-tasks.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:130)

Line 130 says "The session after an early close (use 2027's day after Thanksgiving): the span starts at that session's 17:00 ET close." The day after Thanksgiving is itself the early-close session. The design's D6 names 2026-11-27, the day after Thanksgiving 2026, as the early close. Its span starts at the previous session's extended close, not at 17:00 ET. The 17:00 ET close is the start of the span of the session after it. As written, a junior either tests the wrong day or asserts a value that does not match. Fix: use 2027-11-29, the Monday after the early close on 2027-11-26, and assert that its span starts at that Friday's 17:00 ET close.

### [CONCERN] `minute-volume` judges sessions that have not closed

The reader in Task 3 (line 119) returns every calendar session dated `first` through `last`, and Task 9 (line 206) accepts any `--from` and `--to`. `trading_sessions` runs about two years ahead. `src/manta_trading/cli/commands/minute_session_mass.py:127-140` calls the `session_close_utc <= now` bound "load-bearing", because without it sessions that have not happened get judged. Here, `mt data minute-volume --from <today>` or any future range prints `FAIL ... no daily bars` and exits 1 for sessions whose daily bar does not exist yet. Neither D5 nor the tasks say what to do. Have the reader take `now` and exclude sessions that have not closed, or exit 2 naming the open session, and add a test.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 11's repeated-block rule contradicts D6

D6 defines a block as copies "whose volumes are within 2% of the largest among them", and says the block with the most minutes is reported (`project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:309-312`). Task 11 (line 233) replaces this with a "take each minute in turn as the largest" search and adds a volume tie-break. It justifies this with "a larger real print at the same price therefore does not hide the copies". D6's rule does hide the copies in that case, and the Task 11 test at line 245 pins the new behaviour. Either D6 gets the new definition and the task says so, or the task follows D6 and drops the test.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The architecture section and amendment are in the other 140 file

Line 291 says "Architecture 140 ... The Scope amendment is already there." The `## Scope` section and the amendment (lines 30-37, "*(Amended 2026-12-23, slice 178.)*") are in `project-documents/user/architecture/140-arch.data-quality-operations.md`. The file the frontmatter `parent:` names, `140-slices.data-quality-operations.md`, has no Scope section and no amendment. Task 13 does not name the file, so an agent using the frontmatter path will not find the amendment and may put the section in the wrong file. Name `140-arch.data-quality-operations.md` for the section.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The read-only connection is not wired into either command

D5 (design lines 285-288) requires both commands to open their connection with `DB_CONNECT_TIMEOUT_SECONDS` and `default_transaction_read_only=on`, so read-only holds in any transaction mode. Task 6 defines `open_read_only` (line 165), but Task 9 (line 206) and Task 11 (line 237) name only `--db-url`. No step says to use `open_read_only`. The existing `data_health` connects with plain `psycopg.connect` (`src/manta_trading/cli/commands/health.py:299-302`), so an implementer may copy that. Name `open_read_only` in Tasks 9 and 11, and have Task 9's tests assert the read-only option.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The Alpaca fetch in the fixture script is unspecified

Task 2 (line 91) requires `alpaca_TC_2026-12-08_page<n>.json` to be unmodified response bodies fetched with `limit=100` and `feed=sip`, but it does not say how the script calls Alpaca. The client that would do this is built in Task 12 (lines 254-261), after Task 2. Task 2 also bars the script from depending on code under test (line 81). So Task 2 needs its own HTTP path: a plain `httpx` GET to the trades endpoint with the two credential headers, paging on `next_page_token` until it is null, `raise_for_status()` on each response, one request at a time. Write that down, or the implementer will invent it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A missing EODHD file is treated as "no minute bars"

Line 89 says `minute_volume` "is empty when the backup has no minute bars for the symbol or the file has no such date." A missing `<symbol>.json.gz` fits neither clause, so an implementer would write an empty cell. That is a silent fallback, and it lowers the revisions-only fixture's "with bars" count without any error. The general rules forbid silent fallbacks. A missing or unreadable file should raise; only "no such date" should be empty.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The 2026-12-08 database loader is not shared

Task 7 (line 169) loads the market fixtures with `COPY`, inside `test_minute_volume_query.py`. Task 8 (line 198) needs "the 2026-12-08 fixture loaded" into a full-chain database, and Task 10 (line 221) needs "the loaded 2026-12-08 database". `test/minute_volume_support.py` (line 94) is specified only as a file parser. Three test files would each write a loader. Put the database loader in `test/minute_volume_support.py` and have Tasks 7, 8 and 10 import it. `test/eodhd_support.py` is the precedent.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The liquidity side of the 4-for-1 split case is not tested

The design test case (design lines 519-520) says the daily volume is divided by 4 "before the comparison and before the liquidity test". Task 7 (line 171) asserts only the quartered value. Nothing shows that a split can move a symbol out of the liquid set. Add a seeded symbol whose stored volume is at least 1,000,000 but whose as-traded volume after the split is below it, and assert it is not counted as liquid.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 11 is too large for one task

Task 11 (effort 3) holds the pure scorecard metrics (hours, after-close, repeated block), the stored reader, the source enum, a command with four distinct exits, registration, two test files, and a walkthrough run on the backup. Split it into 11a, the pure metrics with their unit tests (lines 229-233 and 243-246), and 11b, the reader, enum, command, command tests and backup walkthrough (lines 234-242 and 247-248). Task 12 (effort 3) is also large but cohesive. Its command branch (lines 263-266) could stand as its own task.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The walkthrough claim about hours for all five symbols is wrong

Line 248 says walkthrough step 3 "shows the blocks and hours the design lists for all five symbols." The design lists hours only for JPM (design lines 400-401: "735 minutes, 04:00 to 19:55 ET, 0 outside", and line 488: 79 outside on 2026-12-08). For XOM, IBM, AAPL and IWM it gives blocks but no hours. Check blocks for all five symbols, check hours for JPM, and record the others as observed.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Fixture script needs an Alpaca client that Task 12 creates later

Task 2 requires the script to write Alpaca page files (line 91, `limit=100`, `feed=sip`) and to check the Alpaca settings (line 82). The only Alpaca client is created in Task 12 (line 254), after Task 2. Task 2 does not say how the script fetches, so an agent would either call httpx directly, which duplicates the client and breaks D7's single-client design, or stop. Task 2 also says the market and stored-bar files cover "the span in D1" (lines 86, 90). The D1 span is built in Task 3 (line 116), after Task 2, and the task does not say which SQL computes it. Fix: say which SQL computes the span, and move the Alpaca page cut (line 91 and its README entry) into a task after Task 12.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The COPY loader in Task 7 cannot fill NOT NULL columns, and Tasks 8 and 10 reuse a load no task defines for them

The market fixtures carry only `symbol, minute_volume, daily_volume, splits` (line 85). The tables Task 7 loads need more:
- `daily_ohlcv` has NOT NULL `open`, `high`, `low`, `close` and `volume` (minute.py:1637–1643).
- `instruments` has NOT NULL `canonical_id` (unique), `asset_class`, `venue`, and `eodhd_type`, which must pass the check added in migration 016 (minute.py:1142–1147, 1400–1418).
- `minute_ohlcv` has NOT NULL `volume` (minute.py:1100).

No fixture carries a type or a price, so Task 7 must say what it writes for these columns. Tasks 8 and 10 also need "the loaded 2026-12-08 database" (lines 198, 221), but Task 7 puts the loader inside `test_minute_volume_query.py`. Fix: add `eodhd_type` to the market files or say the loader writes a fixed type, and move the loader into `test/minute_volume_support.py` so Tasks 8 and 10 import it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The architecture 140 amendment that Task 13 says is present does not appear in the file

Task 13 (line 291) says "The Scope amendment is already there." The design (line 68–69) says 140's scope "is amended with this design to allow" a read-only comparison source that stores nothing. I searched 140 for "read-only", "comparison provider", "comparison source" and "nothing it returns is stored". The only matches are the 175 entry's "Amended 2026-11-23" note (line 113) and line 117, where the 178 entry's Scope names "bars built from Alpaca trades" as a scorecard source and mentions a psql "read-only" note. Commit 81006726 may have used different wording, so check the file at HEAD first. If the amendment is missing, Task 13 must add it rather than assume it is there.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Tasks 11 and 12 are too large for one pass

Task 11 (effort 3) adds `MinuteVolumeBar`, the metrics, the stored reader and the source enum (lines 228–236). It also adds a command with validation and progress (237–242), two test files (243–247), and a walkthrough step (248). Task 12 (effort 3, line 252) adds an HTTP client with paging, retry and error mapping (254–261), the source wiring (262), credential, span and error handling in the command (263–266), two test files (267–279), and a live run of about 350 requests (280). Each mixes pure logic, I/O and CLI wiring, so a failing live run or a command bug leaves the whole commit unfinished. Split Task 11 into 11a (metrics, stored reader, source enum and `test_minute_scorecard.py`) and 11b (command, its tests and the walkthrough note). Split Task 12 into 12a (`AlpacaTradesClient`, `counts_toward_volume`, `volume_by_minute` and `test_alpaca_trades.py`) and 12b (source wiring, command, command tests and the live run).

Reviewer: haiku-xhigh, run 2

### [NOTE] `gather`'s `now` argument is a callable

`gather(..., now=...)` takes `Callable[[], datetime]`. Task 8 (line 196) writes "`gather(..., now=...)` set to 2026-12-09 17:00 UTC". The test must pass `now=lambda: datetime(2026, 12, 9, 17, tzinfo=UTC)`, as `test/integration/test_cagg_repair_target_next.py:289` does.

Reviewer: haiku-xhigh, run 1

### [NOTE] The `minute-volume` text for no minute bars is unspecified

Line 207 says "No minute bars is FAIL here", and line 188 says the text is shared with the health row "except for the no-minute-bars case". That case's text is not given. Name it, for example "no minute bars to compare" with the session date.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 10's "design's table" is ambiguous

The design has two tables: the D3 production table (design lines 199-206) and the walkthrough table for the backup (lines 469-474). The backup numbers match only the walkthrough table. Say "the walkthrough table".

Reviewer: haiku-xhigh, run 1

### [NOTE] The connect-timeout constant is outside `constants.py`

`DB_CONNECT_TIMEOUT_SECONDS = 10` is in `data/kalshi/constants.py`, and `health.py:57` imports it from there. Task 6 (line 165) and the "every threshold ... in constants.py" convention (line 53) do not say where to import it from. Say to import it from there, as health does, and not to add a second constant.

Reviewer: haiku-xhigh, run 1

### [NOTE] Band and limit constant names are missing

Line 146 says to add "the band and the 25% limit" without names, though the other constants are named. Name them, so `test/unit/test_constants.py` can pin them the way it pins its neighbours.

Reviewer: haiku-xhigh, run 1

### [NOTE] The health path reads raw `minute_ohlcv`, and the timing is unmeasured on production

Task 6 sums raw bars (line 161). The session-mass docstring says health reads `minute_4hour_ohlcv` and "NEVER raw `minute_ohlcv`" (lines 168-169). The off-tape row already reads raw `minute_ohlcv` in health (`src/manta_trading/cli/commands/health_off_tape.py:59-62`), and the 0.3 s figure comes from the backup, not from production's compressed chunks. Say that the timing is unmeasured on production, and what the 30 s timeout does if it is hit.

Reviewer: haiku-xhigh, run 1

### [NOTE] The success-criterion counts need the split factor

Line 97 says to count ratios "in the files by hand". The as-traded volume is not in the files; the count needs the split factor from the `splits` column. Say so, or the one-off count and the fixture will disagree.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 13 lets output differences rewrite the design

Line 299 says to "correct any output that differs" in the walkthrough. A difference can be a bug. Keep the design's expected output, record the difference under the task, and change the design only if the difference is a design detail, with the reason.

Reviewer: haiku-xhigh, run 1

### [NOTE] The settings commit stands alone

Ten of the fourteen task groups end with a commit marker. The Task 1 commit covers only the settings and is working and tested, so it is valid. It could fold into the Task 2 commit without losing a semantic unit.

Reviewer: haiku-xhigh, run 1

### [PASS] INFO rows do not count toward the verdict

`_status` prints INFO for `ok=False` with `INFORMATIONAL` severity, and `verdict_line` and `is_healthy` count only `counted` (VERDICT) rows (`health.py:88-90`, `238-239`, `246-247`). Task 8's `ok=False` plus `INFORMATIONAL` therefore prints INFO and leaves the failing count alone, which meets design criterion 6.

Reviewer: haiku-xhigh, run 1

### [PASS] The named test stubs are accurate, and no other test needs one

`test_gather_produces_a_session_mass_check_and_no_quota_check` (line 619) calls `gather` at line 672 with a mocked connection. `test/integration/test_cagg_repair_target_next.py:283-290` stubs the symbol-list row beside the new row's place, on a database through 062. Every other `data health` unit test patches `gather` (`test_data_health.py:163-164`, `212-216`; `test_health_tick.py:59-62`; `test_health_accounting_pass_runs.py:105-107`). `test/integration/test_health_coverage_parity.py:41-43` runs the real `gather` on a full-chain database, so the new row runs there unstubbed and must work on the full schema, which Task 8's integration tests cover.

Reviewer: haiku-xhigh, run 1

### [PASS] Retry behaviour matches what Task 12 assumes

429, 502, 503 and 504 are retried, and the final response is raised by `raise_for_status()`. 401, 403, 404 and 500 are returned without raising, so Task 12's rule to call `raise_for_status()` on every response is needed. `ConnectError` is not in the retried set, so it propagates at once; Task 12 expects a raise, which matches.

Reviewer: haiku-xhigh, run 1

### [PASS] Test placement and commit markers follow the rules

Each implementation task is followed by its tests, either in the same task or the next one (Tasks 3→4, 6→7, 9→10). Each commit marker (lines 76, 110, 136, 155, 179, 201, 224, 250, 282, 303) follows the tests for the work it commits. The cross-task dependencies hold, and no task depends on a later one.

Reviewer: haiku-xhigh, run 1

### [NOTE] `gather`'s `now` is a callable, not a datetime

Line 196 says `gather(..., now=...)` is set to 2026-12-09 17:00 UTC. `gather` takes `now: Callable[[], datetime]` (health.py:156) and calls `now()` (line 159). `test_cagg_repair_target_next.py:289` passes `now=lambda: at`. The new test must pass `now=lambda: datetime(2026, 12, 9, 17, tzinfo=UTC)`. A bare datetime fails at the call.

Reviewer: haiku-xhigh, run 2

### [NOTE] `DB_CONNECT_TIMEOUT_SECONDS` does not live in `constants.py`

Task 6 (line 165) names `DB_CONNECT_TIMEOUT_SECONDS` without a module. The constant is at `data/kalshi/constants.py:230`, and `health.py:57` imports it from there. Line 53 says every threshold lives in `constants.py`, so a junior might add a second constant with the same name. The task should name the existing import.

Reviewer: haiku-xhigh, run 2

### [NOTE] Walkthrough step 2 does not run the scorecard or Alpaca tests

`pytest -k minute_volume` matches names containing "minute_volume". It skips `test_minute_scorecard.py`, `test_minute_scorecard_command.py` and `test_alpaca_trades.py`, yet line 297 reports step 2 as passing. Task 13's `test/unit/` run (line 296) does cover them, so nothing is left untested. The step's selection should still match what it claims, for example `-k "minute_volume or minute_scorecard or alpaca"`.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `minute-volume` no-minute-bars line has no text

Line 188 says Task 9 prints the health text "except for the no-minute-bars case", and line 207 says minute-volume prints FAIL there. No text is given for that line. Name it, so the command's output and its test agree.

Reviewer: haiku-xhigh, run 2

### [NOTE] A zero or negative split ratio escapes both the row and the command

`compute_k_factor` raises `ValueError` on a non-positive ratio (lines 172–176). Task 8 catches only `QueryCanceled` and `SessionWindowError`, and `data_health` catches only `psycopg.Error` (health.py:304). A bad splits row would therefore turn `mt data health` into a traceback rather than a FAIL or exit 2. Normal data has no zero ratio, so this is a NOTE. The task should say which outcome is intended.

Reviewer: haiku-xhigh, run 2

### [NOTE] A "policy without waits" needs non-empty backoff lists

`request_with_retry` indexes `policy.backoff_seconds[min(attempt, len - 1)]` (line 83, and again at line 97). An empty `backoff_seconds` gives index -1 on an empty list and raises `IndexError`. Task 12 (line 267) says "a policy without waits"; it should say `backoff_seconds=[0.0, 0.0, 0.0]`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Some behaviour in Tasks 9 and 11 is not in the design

Task 11 prints a minute on another ET date with its date (line 239) and rejects a non-session `--sessions` date before any output (line 238). Task 9 rejects `--to` before `--from` (line 209). The design lists none of these. They are reasonable input checks, so this is a NOTE. If the design is meant to list every behaviour, add them to D5 and D6.

Reviewer: haiku-xhigh, run 2

### [PASS] Every design success criterion and Test Cases bullet has a task

I mapped all 28 Test Cases bullets (design lines 516–547) and all 12 success criteria to a named task, test or walkthrough step. The only gap is the early-close wording (see above).

Reviewer: haiku-xhigh, run 2

### [PASS] Existing tests affected by the new row are named or covered by the rule

`test_health_coverage_parity.py` runs the real `gather` (line 43) and asserts that "minute session mass" comes after the parity rows (line 92). The new row is inserted after "minute session mass", so the assertion survives. The two mocked callers, `test_data_health.py:619–672` and `test_cagg_repair_target_next.py:283–290`, are named in Task 8. I found no other real caller of `health.gather`. Line 57 of the task file covers the mechanical updates.

Reviewer: haiku-xhigh, run 2

### [PASS] The existing-code claims in the task file hold

Verified against the code:
- the savepoint with the `try` outside it (`health_coverage.py:120–138`);
- the sibling row placement and function-level imports (`health.py:199–212`);
- `CheckSeverity` and `HealthCheck.ok` (`health.py:69–90`);
- `verdict_line` counts only counted rows (`health.py:231–242`);
- the `EXIT_*` constants (`health.py:64–66`);
- `EodhdType.INDEX` and `et_day_start` (`eodhd_classification.py:21`, `off_tape_store.py:40`);
- `instruments.symbol` is not unique, because `canonical_id` is the UNIQUE column (`minute.py:1144`);
- migration 062 adds `off_tape` (`minute.py:2759–2766`) and 068 adds the extended bounds (`minute.py:2836`);
- the pre-063 database stops at 062 (`test_cagg_repair_target_next.py:54, 304`);
- `request_with_retry` returns 401, 403, 404 and 500 and raises on 429 after the retries (`http_retry.py:81–92`);
- `EodhdSymbolListClient` opens a client per call (`eodhd_symbol_list_client.py:52`);
- `.env` holds both Alpaca keys.

Reviewer: haiku-xhigh, run 2

### [PASS] Test-with pattern, commit markers and dependencies are sound

Task 4's tests follow Task 3 and Task 10's follow Task 9. The commit markers (lines 76, 110, 136, 155, 179, 201, 224, 250, 282, 303) sit after tested work, and Task 0 correctly has none. Dependencies have no cycles. The one out-of-order dependency is Task 2's Alpaca cut (above). The tasks contain no merge, push or hand-off to a person; Phase 7 is outside them.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 24193 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 127
- Tokens — prompt / cached / cache write / completion / reasoning: 9171218 / 8705889 / 465209 / 292314 / not computed
- Duration: 1154.6 s
- Cost: $1.33
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Resolved 2026-12-23 in the task file, which now has 16 tasks (0 to 15), and in the slice design where a finding was about a decision.

1. Fixed. `gather_minute_volume` takes `now`, `gather` passes its `at`, and `today` is `now.date()` (Task 8, design component table). The fixture-count test calls the row directly with `now` on 2026-12-14, because the fixture holds 21 splits dated 2026-12-09 to 2026-12-11. `minute-volume` uses the run's UTC date (Task 9).
2. Fixed. Task 4 tests Monday 2027-11-29, whose span starts at 17:00 ET on Friday 2027-11-26.
3. Fixed. Decided: a range holding a session whose span has not ended is exit 2 naming it, before any is judged (design D5 and Test Cases, Tasks 9 and 10).
4. Fixed, in the design. On the backup, the literal D6 rule misses `IWM`'s copies on 2026-12-01 and 2026-11-27, because a larger print at the same price hides them. D6 now defines the block as the task does, tie-break included, with a Test Cases line.
5. Fixed. Task 15 names `140-arch.data-quality-operations.md`.
6. Fixed. Tasks 9 and 12 take their connection from `open_read_only`, and Task 10 tests that `minute-volume` does. Task 7 already tests that it refuses writes.
7. Fixed. Task 2 describes the script's own `httpx` fetch: endpoint, headers, paging and `raise_for_status()`.
8. Fixed. A missing or unreadable EODHD file raises. All 2,283 symbols in that fixture have one, so the counts do not change.
9. Fixed. The database loader goes in `test/minute_volume_support.py` (Task 7), and Tasks 8 and 10 use it.
10. Fixed. Task 7 seeds a symbol with 2,000,000 stored shares and a later 4-for-1 split, and the rule does not count it as liquid.
11. Fixed. Split into Task 11 (metrics and their tests) and Task 12 (stored source, command, its tests and the backup run), each with a commit.
12. Fixed. Task 12 checks blocks for all five symbols and hours for `JPM`, and records the other hours as printed.
13. Fixed, by the other route. The script has its own fetch (finding 7), so nothing waits for the client, and moving the page cut is not needed. Task 2 now also says how the script computes the span.
14. Fixed. Task 7 lists the fixed values the loader writes for the `NOT NULL` columns; the shared loader is finding 9.
15. Rejected: the amendment is in `140-arch.data-quality-operations.md`, lines 35 to 37. The reviewer searched the slice plan. The file name added for finding 5 prevents the mix-up.
16. Fixed. Task 11 is split as in finding 11. The Alpaca task is split into Task 13 (client and its tests) and Task 14 (source, command, its tests and the live run).
17. Fixed. Task 8 passes `now` as a lambda.
18. No change (note): the command's wording for this case is left to the implementer.
19. No change (note): the line already says walkthrough step 1, whose table is the one with 2026-12-07.
20. No change (note): the name has one definition, and `health.py` shows the import.
21. No change (note): the names are left to the implementer.
22. No change (note): the off-tape row already reads raw bars in health, and D4 says what a timeout does.
23. No change (note): the line under the table says "with the rules above", which include the split factor.
24. Fixed by removal. Task 15 no longer tells the implementer to correct differing output in the design.
25. No change (note): the commit is valid as it is.
26. No change (pass).
27. No change (pass).
28. No change (pass).
29. No change (pass).
30. Fixed with finding 17.
31. No change (note): same as finding 20.
32. No change (note): the step runs the rule and query tests it describes, and `test/unit/` covers the rest.
33. No change (note): same as finding 18.
34. No change (note): a non-positive ratio is corrupt data, and `compute_k_factor` raises an error naming the split.
35. No change (note): an empty backoff list fails at once in the test that uses it.
36. No change (note): these are input checks and formatting, not design decisions.
37. No change (pass).
38. No change (pass).
39. No change (pass).
40. No change (pass).
