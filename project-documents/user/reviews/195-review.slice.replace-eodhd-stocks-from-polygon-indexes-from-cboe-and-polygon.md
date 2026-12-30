---
docType: review
layer: project
reviewType: slice
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
targetKind: slice
rulesSource: project
projectRules: []
project: trading-data
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: c9460de95815ccdffeb711968e26aea0836d2e42
reviewedBlob: ac553210bfa79f7d82da4f207ebf36753a144e6f
reviewedBlobCurrent: true
injected:
  - key: input
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 23126
    sha256: 4beb983242a16a4990f8e5701672fb2f9a1fbca9264a8ae30825db8e34f65aab
    whole: true
  - key: against
    path: "project-documents/user/architecture/140-arch.data-quality-operations.md"
    chars: 102620
    sha256: 246a0457c533a8d19cc87a5ad25b3edbfb8f382d77c6f1b3f662ddccb946ad00
    whole: true
filesRead:
  - "src/manta_trading/config/__init__.py"
  - "src/manta_trading/data/adjustment/providers/__init__.py"
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "config/lists/sp500-snapshot.txt"
  - "config/symbol-lists.yaml"
  - "src/manta_trading/data/acquisition/daily/provider.py"
  - "src/manta_trading/data/quality/polygon_daily.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "test/integration/test_adjusted_rollup_bars.py"
  - "test/integration/test_split_refresh.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/data/adjustment/split_refresh.py"
  - "src/manta_trading/data/universe/move_history.py"
  - "test/unit/deploy/test_install_production.py"
  - "deploy/lib/service_env.sh"
  - "test/unit/test_settings.py"
  - "test/unit/api_server/test_operations.py"
  - "test/quote_support/seed.py"
  - "deploy/systemd/mt-daily-pass.timer"
  - "src/manta_trading/data/adjustment/refresh_queue.py"
  - "src/manta_trading/data/adjustment/traded_bars.py"
  - "src/manta_trading/data/acquisition/daily/providers/__init__.py"
  - "src/manta_trading/cli/commands/health.py"
  - "src/manta_trading/data/quality/accuracy.py"
searches:
  - "list_files project-documents/user/**/*140-slices* in ."
  - "grep 195|replace-eodhd in project-documents/user"
  - "grep REMOVED_SETTINGS|MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER|MT_EODHD_DAILY_LIMIT|DAILY_REFRESH_TRAILING_SESSIONS in src"
  - "grep 195|181|Polygon|Cboe|breadth|FIGI|cutover|two weeks in project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep \\((181|195|180|176|178)\\) in project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep daily_provider|eodhd_daily_limit|corporate_actions_provider|eodhd_api_key|polygon_api_key|alpaca_api_key in src/manta_trading/config/__init__.py"
  - "grep refresh.sp500|refresh_sp500|sp500-snapshot|credits in src"
  - "grep \\*\\*\\((18[0-9]|19[0-9])\\) in project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep sp500|priority2|snapshot in config"
  - "grep polygon|Polygon in src"
  - "list_files src/manta_trading/**/{traded_bars,move_history,ticker_changes,polygon_symbols,spin_offs,health_daily_sources,polygon_daily,market_day}*.py in ."
  - "list_files src/manta_trading/data/{universe,acquisition/index_bars,acquisition/daily,adjustment}/**/*.py in ."
  - "grep ^(async )?def |^class |DailyProviderName|bulk|per.symbol|mode in src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep polygon|Polygon in src/manta_trading"
  - "grep provider|source|DEFAULT|default in src/manta_trading/data/adjustment/split_refresh.py"
  - "grep INTO (splits|dividends)\\b|CA_UPDATE_SENTINEL|source\\s+text[^,\\n]*DEFAULT|DEFAULT 'eodhd' in ."
  - "list_files **/migrations/**/*.sql in ."
  - "grep volume|figi|cik|close_only|CREATE TABLE|ALTER TABLE in src/manta_trading/market/schema/migrations/daily.py"
  - "grep volume\\s+(BIGINT|NUMERIC|INTEGER|DOUBLE|bigint|numeric|integer|double)|\\bfigi\\b|\\bcik\\b|close_only|daily_ohlcv \\(|CREATE TABLE IF NOT EXISTS (daily_ohlcv|instruments|acquisition_state) in src/manta_trading"
  - "grep \\bactive\\b|class .*Symbol.*Record|class .*Instrument|delisted|ended in src/manta_trading/api_server/models"
  - "grep REMOVED_SETTINGS|reject_removed_settings|refresh-sp500|refresh_sp500|sp500-snapshot|priority2|api/v1/credits|get_credits|CorporateActionsProviderName|DailyProviderName|corporate_actions_provider|daily_provider|PolygonDays|Polygon does not serve|polygon_daily in test"
  - "grep REMOVED_SETTINGS|MT_EODHD|mt-daily-pass|05:35|17:35|OnCalendar|reference/daily-price-quality|\\.env_sample|runbook in ."
  - "grep REMOVED|MT_EODHD|EODHD in deploy"
  - "list_files deploy/systemd/*daily* in ."
  - "grep ^(async )?def |^class |per.symbol|1[ ,_]?200|NIGHT|due|LIMIT|MAX_|batch|for symbol in|for .* in due in src/manta_trading/data/adjustment/split_refresh.py"
  - "grep limit|def refresh_dividends|read_due_symbols|read_changed in src/manta_trading/data/adjustment/dividend_refresh.py"
  - "grep SPLIT.*LIMIT|DIVIDEND.*LIMIT|REFRESH.*LIMIT|REFRESH.*(PER|DUE|NIGHT)|HISTORY_REFRESH|_DUE|due_per in src/manta_trading/constants.py"
  - "grep OnCalendar|Persistent|RandomizedDelay in deploy/systemd/mt-daily-pass.timer"
  - "grep ^(async )?def |^class |100|2016|/v2/stocks/bars|adjust|split|feed|limit in src/manta_trading/data/adjustment/traded_bars.py"
  - "grep ^(async )?def |^class |rename|_old|DELETE|UPDATE in src/manta_trading/data/universe/move_history.py"
  - "grep add_typer\\(|Typer\\(name=|_app = typer\\.Typer|name=\"(daily|indexes|lists|instruments|health|ca)\" in src/manta_trading/cli"
  - "grep \"daily data\"|\"stock bars\"|\"indexes\"|\"corporate actions\"|\"symbol list\"|\"accuracy check\"|\"daily prices\" in src/manta_trading/cli"
  - "grep ACCURACY_BUDGET|ACCURACY_SESSIONS|MINUTE_VOLUME_FIRST|PRICE_CHECK_SYMBOLS_PER_DAY in src/manta_trading/constants.py"
  - "grep ExecStart|OnFailure|Environment|EnvironmentFile in deploy/systemd/mt-daily-pass.service"
  - "grep 429|TOO_MANY|retry|RETRY|timeout|5\\d\\d|def request_with_retry|class RetryPolicy|retries|backoff in src/manta_trading/api/http_retry.py"
  - "list_files {docs/api/reference.md,docs/api/agents.md,openapi.json,project-documents/user/reference/daily-price-quality.md,project-documents/user/reference/*runbook*,docs/**/*runbook*,.env_sample} in ."
  - "list_files {openapi.json,docs/**/openapi*.json,src/**/openapi*.json,project-documents/user/**/*runbook*.md,docs/**/*runbook*.md} in ."
  - "grep runbook in docs"
  - "grep runbook in project-documents/user/reference"
  - "grep (?i)fallback|rollback|shim|backward|compat|provider|eodhd|live test|no test calls|mock in CLAUDE.md"
  - "grep class CycleGranularity|SPLITS|DIVIDENDS|\"splits\"|\"dividends\" in src/manta_trading/data/acquisition/daemon"
  - "grep compute_k_factor|k_factor|restat in src/manta_trading/data/quality"
  - "grep compute_k_factor\\(|restat|current shares in src/manta_trading"
  - "list_files {/data/polygon-daily-snapshot,/data/backup,/home/manta/provider-compare,/data} in ."
  - "grep _PAGE|symbols|\"symbols\"|timeframe|start|end in src/manta_trading/data/adjustment/traded_bars.py"
  - "grep EODHD|eodhd in docs/api/reference.md"
  - "grep EODHD|eodhd in project-documents/user/reference/daily-price-quality.md"
  - "grep daily_(weekly|monthly|quarterly)_ohlcv|DAILY_.*START_OFFSET|start_offset\\s*=>|add_continuous_aggregate_policy in src/manta_trading/market/schema/migrations/minute.py"
  - "grep eodhd_type|eodhd_exchange|delisted_at_eodhd in ."
  - "grep DAILY_(MONTHLY|QUARTERLY)_REFRESH_START_OFFSET\\s*[:=]|DAILY_WEEKLY_REFRESH_START_OFFSET\\s*[:=]|DAILY_(MONTHLY|QUARTERLY)_REFRESH_START_OFFSET:  in src/manta_trading/constants.py"
  - "grep 403|FORBIDDEN|does not serve|forbid|== \\{\\}|assert .* == \\{\\} in test/unit/data/quality/test_polygon_daily.py"
  - "grep source in src/manta_trading/data/adjustment/ingest.py"
  - "grep source in src/manta_trading/data/adjustment/dividend_refresh.py"
  - "list_files {deploy,scripts,bin}/**/mt-run* in ."
  - "grep /api/v1/bars|granularity|\"limit\" in src/manta_trading/api_server/routes"
  - "grep instruments_app\\.command\\(|@instruments_app|\"update\"|name=\"update\" in src/manta_trading/cli/commands/data.py"
  - "list_files project-documents/user/**/*{140-slices,181,195,initiative-plan}* in ."
  - "grep (?i)eodhd.*polygon|polygon.*cboe|slice 195|replace-eodhd in project-documents"
  - "list_files src/**/{polygon*,traded_bars*,market_day*,daily*,ticker_changes*,polygon_symbols*,spin_offs*,dollar_index*,breadth*,health_daily_sources*,sources*} in ."
  - "grep (?i)(181|195|eodhd|polygon|cboe|breadth|spin|figi|index) in project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep (?i)polygon\\.io|api\\.polygon|POLYGON_|cboe|treasury|eodhd\\.com|api_token in src"
  - "list_files src/manta_trading/{api,data/acquisition/daily,data/acquisition/index_bars,data/universe,data/adjustment/providers,cli/commands}/**/*.py in ."
  - "grep \\b(195|181)\\b in project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep (?i)eodhd|credit|polygon in src/manta_trading/api"
  - "grep REMOVED_SETTINGS|MT_EODHD_API_KEY|MT_EODHD_DAILY_LIMIT|MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER|DAILY_REFRESH_TRAILING_SESSIONS|ALPACA_MINUTE_FIRST_SESSION in ."
  - "grep \\((181|195)\\)[^\\n]{0,400} in project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep REMOVED_SETTINGS|MT_CORPORATE_ACTIONS_PROVIDER|MT_DAILY_PROVIDER|MT_EODHD_DAILY_LIMIT|DAILY_REFRESH_TRAILING_SESSIONS|ALPACA_MINUTE_FIRST_SESSION in src"
  - "grep REMOVED_SETTINGS in deploy"
  - "grep eodhd_type|eodhd_exchange|delisted_at_eodhd in src"
  - "grep (?i)\\bfigi\\b|\\bcik\\b|close_only|sector.?etf in src"
  - "grep 05:35|17:35|OnCalendar in deploy"
  - "grep (?i)refresh.?sp500|sp500-snapshot|refresh_sp500 in ."
  - "grep sp500|priority2|source: in config/symbol-lists.yaml"
  - "grep polygon_daily|accuracy|run_accuracy|check_accuracy in src/manta_trading/data/acquisition/daemon"
  - "grep Timezone|TZ=|Asia/|Europe/|America/ in deploy"
  - "grep ^(class |def |[A-Z_]+ *[:=]|.*limit|.*Limiter|.*rate) in src/manta_trading/data/quality/polygon_daily.py"
  - "grep (?i)eodhd|per.?symbol|batch|_LIMIT|PER_PASS|symbols_per|def refresh_|1200|1_200|max_ in src/manta_trading/data/adjustment"
  - "grep (?i)(class |def |_PAGE|100|2016|BATCH|MAX_|limit) in src/manta_trading/data/adjustment/traded_bars.py"
  - "list_files config/lists/* in ."
  - "grep (SPLIT_REFRESH_SYMBOLS_PER_DAY|DIVIDEND_REFRESH_SYMBOLS_PER_DAY|PRICE_CHECK_SYMBOLS_PER_DAY|ALPACA_SYMBOLS_PER_REQUEST|ACCURACY_BUDGET)\\s*[:=] in src/manta_trading/constants.py"
  - "grep . in config/lists/sp500-snapshot.txt"
  - "grep . in config/lists/sp500.txt"
  - "grep snapshot|sp500|def refresh|EODHD|fundamentals|Components in src/manta_trading/data/lists.py"
  - "grep ^def |^class |^async def  in src/manta_trading/data/universe/move_history.py"
  - "grep eodhd_type|eodhd_exchange|delisted_at_eodhd in ."
  - "grep credits in src/manta_trading/api_server"
  - "grep (?i)\\bmode\\b|per.?symbol|bulk|def |_refresh_histories|refresh_splits|refresh_dividends in src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep (?i)eodhd|\\.US|Polygon|provider in src/manta_trading/data/universe/move_history.py"
  - "grep ^\\s*def |symbol_list|symbol list|update_symbol|_refresh_histories\\(|make_price_check_fn|run_daily_cycle\\(|except |_logger\\.exception|raise in src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep (?i)source|default\\s+'eodhd'|DEFAULT 'eodhd' in src/manta_trading/data/adjustment/ingest.py"
  - "grep (?i)'daily data'|\"daily data\"|\"symbol list\"|corporate actions|\"indexes\" in src/manta_trading/cli/commands"
  - "grep SERVICE_ENV_REMOVED_KEYS|REMOVED_SETTINGS|refresh.sp500|CREDITS_NO_KEY|api/v1/credits|manta-trading.env.example|\\.env_sample in ."
  - "grep (?i)\\bactive\\b|close_only|delisted in src/manta_trading/api_server/routes/symbols.py"
  - "grep ENV_EXAMPLE|REMOVED_SETTINGS|SERVICE_ENV_REMOVED_KEYS in test/unit/deploy/test_install_production.py"
  - "grep read_credits|credit_report|fetch_credit_usage in src"
  - "grep build_daily_provider|DailyProviderName|class I[A-Z]\\w*Provider|def fetch_daily|adjusted_close in src"
  - "grep (?i)\"audit\"|def audit|stage b|refetch|\"refetch\" in src/manta_trading/cli/commands/data.py"
  - "grep @\\w+\\.command\\(\\s*\"(pull|refetch|audit|ca|indexes|daily|instruments|lists|health|status|overview|minute-volume)[^)]*\\)|def (pull|refetch|audit)\\w*\\( in src/manta_trading/cli"
  - "grep compute_k_factor|k_factor|restat in src/manta_trading/data/quality/minute_volume.py"
  - "grep INDX|\\.US\\b|split\\(|rsplit in src/manta_trading/data/eodhd_ticker.py"
  - "grep (?i)polygon-daily-snapshot|2021-12-22|rounded|below \\$1|under \\$1|\\$1\\b.*cent in project-documents/user/reference"
  - "grep provider|eodhd in src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep eodhd|EODHD in src/manta_trading/cli/commands/_minute_pull.py"
  - "grep adjusted|params|\"limit\"|_URL|apiKey|Authorization|apiKey=|rate|sleep in src/manta_trading/data/quality/polygon_daily.py"
  - "grep class ProviderType|EODHD|ALPACA|POLYGON|CBOE|TREASURY|\\w+ = \"\\w+\" in src/manta_trading/providers/types.py"
  - "grep INDX|\\.CALC|EODHD_INDEX_EXCHANGE in src/manta_trading/api_server"
  - "grep (?i)polygon|alpaca|cboe|treasury|source in src/manta_trading/data/adjustment/providers/eodhd.py"
  - "grep \"\"\"|CREATE TABLE|index_symbols in src/manta_trading/market/schema/migrations/index_symbols.py"
  - "grep @\\w+_app\\.command\\(\\s*\"update\"|command\\(\"update\"|\"instruments\"|add_typer\\(.*instruments in src/manta_trading/cli"
  - "grep mt-run|MT_API in ."
  - "grep \"/api/v1/bars/\\{|api/v1/bars/\\{ in src/manta_trading/api_server"
  - "grep (?i)eodhd in src/manta_trading/cli/commands"
  - "list_files {openapi.json,docs/api/reference.md,docs/api/agents.md,reference/daily-price-quality.md,runbooks/*.md,project-documents/user/runbooks/*.md} in ."
  - "list_files **/openapi*.json in ."
  - "grep k_factor|compute_k|minute_volume|judge|\\.volume|shares in src/manta_trading/data/quality/accuracy.py"
  - "grep fetch_bulk_splits|fetch_bulk_dividends|bulk_ca|run_daily_refetch|_do_daily_symbol\\(|eodhd_get\\( in src"
  - "grep fetch_bulk_splits|fetch_bulk_dividends|bulk_ca|run_daily_refetch|_do_daily_symbol\\( in src/manta_trading"
turns: 161
promptTokens: 10047808
cachedTokens: 9665034
cacheWriteTokens: 382650
completionTokens: 405368
durationSeconds: 1661.0
costUsd: 1.701094
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: fail
    category: architecture-boundary
    summary: "Alpaca bars are stored as history and used to fill holes, against the comparison-only rule"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:139-140"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F002
    severity: fail
    category: data-model
    summary: "Absent symbols stop being gaps, against the architecture's gap definition"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:116-117"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F003
    severity: concern
    category: architecture-boundary
    summary: "Daily bars come from several providers with no record of which provider made each bar"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:154-167"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F004
    severity: concern
    category: sequencing
    summary: "Stage 1 can be released alone and cuts renamed companies' history"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:39"
  - id: F005
    severity: concern
    category: data-correctness
    summary: "The volume convention changes, and the minute-volume rule multiplies by the split factor"
    location: "src/manta_trading/data/quality/minute_volume.py:330"
  - id: F006
    severity: concern
    category: error-handling
    summary: "Failure modes for the new I/O paths are not enumerated"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:107-109"
  - id: F007
    severity: concern
    category: rollback
    summary: "The rollback steps rely on saved artifacts that no step creates"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:280-284"
  - id: F008
    severity: concern
    category: behavior-change
    summary: "The 403 rule changes existing behavior that the design does not mention"
    location: "src/manta_trading/data/quality/polygon_daily.py:83-89"
  - id: F009
    severity: concern
    category: operator-walk
    summary: "The installer step cannot run as written"
    location: "deploy/lib/service_env.sh:30-32"
  - id: F010
    severity: concern
    category: completeness
    summary: "The component table omits the existing daily and CA code the design replaces"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:87-95"
  - id: F011
    severity: concern
    category: integration
    summary: "The provider seams and their per-symbol contracts do not fit the by-date design"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:93"
  - id: F012
    severity: concern
    category: completeness
    summary: "Universe, credits and operator surfaces the design does not account for"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:94"
  - id: F013
    severity: concern
    category: data-correctness
    summary: "`RENAME` in `move_history` marks the row delisted, so the design's rename needs a new move kind"
    location: "src/manta_trading/data/universe/move_history.py:269-279"
  - id: F014
    severity: concern
    category: test-impact
    summary: "Existing tests that these changes break are not listed"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:343-346"
  - id: F015
    severity: concern
    category: evidence
    summary: "The two-week comparison gate can be met by files that already exist"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:253-257"
  - id: F016
    severity: concern
    category: proportionality
    summary: "Proportionality: cut or defer these"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
  - id: F017
    severity: concern
    category: scope
    summary: "The price repair window is wider than the plan's \"recent\""
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:148-150"
    conflictsWith: "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - id: F018
    severity: concern
    category: sequencing
    summary: "New symbols' volume is rescaled before their splits are read"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:101-104"
  - id: F019
    severity: concern
    category: state
    summary: "No gap or state row is written for a session that failed or came back empty"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:102"
  - id: F020
    severity: concern
    category: state
    summary: "The new daily path does not say how it writes acquisition state, gaps, the walk anchor or locks"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:101-105"
  - id: F021
    severity: concern
    category: state
    summary: "The stage-1 state-row rename sweeps index rows and the CA gate's sentinel"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:278-280"
  - id: F022
    severity: concern
    category: data-correctness
    summary: "Rollups do not follow the repaired closes through their existing refresh policies"
    location: "src/manta_trading/market/schema/migrations/minute.py:2092-2093"
  - id: F023
    severity: concern
    category: scope
    summary: "D1's free-plan claim is contradicted by the nightly 2016 dividend sweep"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:128-130"
  - id: F024
    severity: concern
    category: integration
    summary: "The limiter is per process, and the design's other Polygon callers run outside it"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:124-126"
  - id: F025
    severity: concern
    category: database
    summary: "Dropping the `splits.source` default breaks test helpers and integration tests"
    location: "test/quote_support/seed.py:79-83"
  - id: F026
    severity: concern
    category: manual-step
    summary: "An unexplained difference has no named record, so a person must write it"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:255-256"
  - id: F027
    severity: concern
    category: manual-step
    summary: "Seeding the test database for the ticker-change dry run is left to an operator"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:374-375"
  - id: F028
    severity: concern
    category: under-specification
    summary: "The price repair has no named entry point, and it writes production rows"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:145-152"
  - id: F029
    severity: concern
    category: scope
    summary: "The TRIN series is dropped, against the plan's \"breadth (our own version)\""
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:197-199"
    conflictsWith: "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - id: F030
    severity: concern
    category: state
    summary: "State after a killed or partial run is undefined for the cursor and the turn stamp"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:232-234"
  - id: F031
    severity: concern
    category: integration
    summary: "Data Flow describes today's pass wrongly: firing times, order, and failure handling"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:704-747"
  - id: F032
    severity: concern
    category: walkthrough
    summary: "A clean start from the shipped env examples fails after Stage 5"
    location: ".env_sample:30"
  - id: F033
    severity: concern
    category: coverage
    summary: "The standing coverage-parity rule is not in Stages 1 or 3"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:41-45"
  - id: F034
    severity: concern
    category: tests
    summary: "Test Cases lacks lines for three normal-use behaviors the design decides"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:394-408"
  - id: F035
    severity: concern
    category: scope
    summary: "Sector ETFs, which the plan requires in place of sector indexes, are not in the design"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:169-172"
  - id: F036
    severity: concern
    category: consistency
    summary: "The index gate contradicts the design's own table and success criteria"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:157-178"
  - id: F037
    severity: concern
    category: proportionality
    summary: "Breadth is rebuilt back to 2016, the heaviest option where forward-only meets the plan"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:197-199"
  - id: F038
    severity: concern
    category: scope
    summary: "D10 removes an architecture-documented command and \"the empty list\" without naming it"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:268-272"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F039
    severity: note
    category: completeness
    summary: "Sector ETFs replacing sector indexes is not stated"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:169-172"
  - id: F040
    severity: note
    category: consistency
    summary: "Index counts differ from the plan"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:158"
  - id: F041
    severity: note
    category: accuracy
    summary: "\"About 40 files\" read the three EODHD-named columns; 81 match"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:54-55"
  - id: F042
    severity: note
    category: accuracy
    summary: "The daily-pass times are UTC in the unit, not local"
    location: "deploy/systemd/mt-daily-pass.timer:8-9"
  - id: F043
    severity: note
    category: integration
    summary: "The Polygon client path is incomplete, and it must serve both async and sync callers"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:89"
  - id: F044
    severity: note
    category: consistency
    summary: "The thresholds are not named as constants"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:148"
  - id: F045
    severity: note
    category: accuracy
    summary: "The runbook is not identified"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:346"
  - id: F046
    severity: note
    category: testability
    summary: "\"The same results as before\" is not a testable criterion"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:350"
  - id: F047
    severity: note
    category: accuracy
    summary: "The present-way arithmetic uses one call per symbol"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:233-234"
  - id: F048
    severity: note
    category: consistency
    summary: "Two counts do not match the code or the plan"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:54-55"
  - id: F049
    severity: note
    category: consistency
    summary: "Some paths and names in the design do not resolve"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:346"
  - id: F050
    severity: note
    category: under-specification
    summary: "The EODHD \"health rows\" to remove do not exist"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:48-49"
  - id: F051
    severity: note
    category: consistency
    summary: "The status view and symbol API grow without restating the parent NFR"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:348-353"
  - id: F052
    severity: note
    category: process
    summary: "The Stage 2 precondition has no owner and no check"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:324-325"
  - id: F053
    severity: note
    category: under-specification
    summary: "`.CALC` rows need a venue and a trading calendar that the design does not give"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:192-194"
  - id: F054
    severity: note
    category: consistency
    summary: "The 100-symbol batch is in `price_check.py`, not in the Alpaca client"
    location: "src/manta_trading/data/adjustment/price_check.py:81"
  - id: F055
    severity: note
    category: consistency
    summary: "The present cost in D7 is understated by half"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:232-234"
  - id: F056
    severity: note
    category: tests
    summary: "The stock-bars health rule has no Test Cases line"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:352-353"
---

# Review: slice — slice 195

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 39 findings | $0.8647 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 35 findings | $0.8281 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 56 → 38 findings | $0.0083 |

## Findings

### [FAIL] Alpaca bars are stored as history and used to fill holes, against the comparison-only rule

The architecture's Scope (lines 35–37) allows a second provider only "as a comparison source when nothing it returns is stored." Lines 1669–1673 and 1697–1699 keep multi-provider hole-filling out of scope for daily data. The design stores Alpaca's raw daily bars as the past of every new symbol (139–140). It fills holes from Alpaca in stage 3 (line 45, "holes filled"). It stores Alpaca's spin-offs as splits (243–246). Slice 180 is the only precedent, and it covers minutes only (arch 43–45). The plan's item 4 asks for a check "to find holes," not a fill (plan line 123). Either amend the architecture with a daily exception that names what it covers, or remove the fill and the Alpaca backfill from this slice. Without the Alpaca backfill, new symbols have no past source, which the plan does not provide for.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Alpaca bars are stored as history and used to fill holes, against the architecture's comparison-only rule" (project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:139-140)

Architecture 140 lines 35–37 allow a second provider "as a comparison source when nothing it returns is stored." Lines 1667–1672, 1697–1699 and 1730–1732 say multi-provider hole-filling is "explicitly not in scope" and needs a separate design. The design stores Alpaca's raw daily bars as history for every new symbol (lines 139–140; the test at line 401 depends on it). It stores Alpaca-derived spin-off ratios as splits (lines 243–246). Stage 3 fills holes from Alpaca (line 45). The plan entry (140-slices line 123, item 4) asks only to "find holes." Fix: keep Alpaca read-only and report holes. New symbols start at the first session Polygon serves, and the gap is recorded. Decide how spin-offs are sourced without storing Alpaca as a provider. Or amend architecture 140 first and say so in the design.

### [FAIL] Absent symbols stop being gaps, against the architecture's gap definition

The design says: "`data_gaps` keeps its meaning. A symbol Polygon does not list for a session did not trade that day." The architecture defines a gap as a session where the calendar says trading and the data table holds zero bars for the symbol (arch 73–75). An `empty` outcome becomes `PROVIDER_HOLE` with `attempt_count` incremented, in the same transaction as the bars (arch 411, 414–416). Test case line 397 ("nothing is written") repeats the omission. Under the design, a symbol Polygon drops from a trading session never appears in `mt data status`, `/api/v1/status` or the stock-bars health row. That is the architecture's second question, "Where are the holes?" (arch 24). Keep the architecture's rule, or amend arch 73–75 and state what status will show.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`data_gaps` keeps its meaning is false: a symbol missing from a day's answer creates no gap" (project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:116-117)

Architecture 140 defines a gap as a trading session where the data table has zero bars for the symbol (lines 73–78). The design says "A symbol Polygon does not list for a session did not trade that day" (line 117). So a stock that traded but is missing from Polygon's answer produces no gap and no error. The only check is the 90% row (lines 352–353), which catches large drops, not a few percent. The plan's measurement (284 unlisted symbols on 2026-12-29, none traded) supports the claim for that day only. Fix: keep the architecture's rule (zero bars on a trading session is a gap, `UNKNOWN`, then `PROVIDER_HOLE` under the mapping at lines 407–412). Add the test line "A stock absent from a session's answer gets a gap row, and the health row counts it."

### [CONCERN] Daily bars come from several providers with no record of which provider made each bar

The architecture says "One provider per granularity (EODHD by default)" (arch 32–33) and "Daily bars keep one" (arch 39–41, amended 2026-12-26). D4 stores index daily bars from four sources (table, lines 160–167). `daily_ohlcv` has no provider column (`src/manta_trading/market/schema/migrations/minute.py:1701-1716`). The design does not say whether an index's source is recorded in `acquisition_state.provider` (one per symbol), only in `sources.yaml`, or both. The plan accepts "each index names its source" (plan line 123), so this is an architecture amendment plus a decision on where the source is recorded.

Reviewer: haiku-xhigh, run 1

Also raised in run 1: "The architecture is not amended, and the design does not list it among the documents to update" (project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:300-301)

The design updates `docs/api/reference.md`, `docs/api/agents.md`, `openapi.json`, `reference/daily-price-quality.md` and `.env_sample` (300–301, 346). It does not update `140-arch.data-quality-operations.md`, which still says EODHD is the sole OHLCV provider (1757). It also still describes `mt data ca` as EODHD-sourced (689–700), the bulk daily path (1126–1138), `mt data lists refresh-sp500` (682–683) and the EODHD constants (1536–1542). Earlier slices amended 140 each time (for example, "Amended 2026-12-26, slice 180"). Add the architecture amendment to the deliverables, with the decisions from the first three findings.

Also raised in run 2: "Two index and breadth sources and calculated series, against "one provider per granularity"" (project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:113-117)

Architecture 140 scopes the system to "Equities daily and minute. One provider per granularity" (lines 32–33) and says "Daily bars keep one" (line 41). It defines no index sources and no calculated series, and line 1757 says "EODHD is the sole OHLCV provider." The design puts daily bars from three providers into `daily_ohlcv` (EODHD history, Polygon from stage 1, Alpaca for new symbols). It adds indexes from Polygon, Cboe and Treasury, plus two calculated series (DXY and breadth). State Management (lines 113–117) moves only `acquisition_state` rows. It adds no per-bar provider column, which `minute_ohlcv` has. No architecture amendment is listed. Fix: amend architecture 140 for the index sources, calculated series and daily switch, and add a per-bar provider to `daily_ohlcv` or explain why it is not needed.

### [CONCERN] Stage 1 can be released alone and cuts renamed companies' history

Line 39 says each stage can be released alone. Lines 204–205 say Polygon gives no rename and "a ticker change would now cut the history in two." Stage 1 switches daily bars to Polygon (line 280). The FIGI move that fixes this ships in stage 4 (line 283). Until then the EODHD symbol list (step 1) still runs. A company renamed between stage 1 and stage 4 therefore gets new bars under its new ticker, while its stored history stays under the old one, and the old row is marked delisted. The plan records 133 renames applied since the backup (plan line 119), so this happens in normal use. Move the FIGI and ticker step before stage 1, or state that stage 1 cannot be released before stage 4.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Stage 1 switches bars to Polygon while ticker changes are still handled by EODHD's list" (project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:41-47)

Stage 1 keys Polygon bars by Polygon's tickers, for "our active symbols" (line 90). Ticker-change handling is Stage 4 work (lines 201–227), and the symbol list stays on EODHD until then (line 47). The design's own example, NXTC to AVRX on 2026-12-14 (line 206), therefore leaves the old ticker without a bar, which line 117 reads as "did not trade," and drops the new ticker's bars as unknown. That is a silent hole after the Stage 1 release. The plan requires each stage to be releasable alone (140-slices line 123). Fix: move the rename mapping into Stage 1, or have Stage 1 mark those sessions `UNKNOWN` and state that Stage 4 repairs them, with a test line.

### [CONCERN] The volume convention changes, and the minute-volume rule multiplies by the split factor

The rule returns `stored * compute_k_factor(...)`. That is correct only for volume restated to current shares, which the architecture states for EODHD (arch 1990–1992). Polygon's grouped request uses `adjusted=false` (`src/manta_trading/data/quality/polygon_daily.py:81`), so its volume is as traded. D2 stores Polygon volume "as traded" (141–142) and rescales Alpaca-filled volume to today's shares (139–140). After the switch `daily_ohlcv` holds two conventions. The rule then multiplies as-traded rows by k for every symbol that split after the session, so `mt data minute-volume` and the scorecard fail for those sessions. Choose one convention for stored volume, change the rule to match, and say so in the design.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Stored daily volume has two conventions, and the slice 178 rule breaks on one of them" (src/manta_trading/data/quality/minute_volume.py:330)

Polygon's grouped answer is as traded: `polygon_daily.py:81` sends `adjusted=false`, and the design stores it as traded (line 141). The slice 178 rule multiplies stored daily volume by `compute_k_factor` for splits since the session (`minute_volume.py:330`; architecture 140 lines 1991–1993), on the premise that EODHD restates volume in current shares. For a Polygon-stored session before a later split, that multiplication cuts the volume by the split ratio, so `mt data health` and `mt data minute-volume` fail sessions that pass. The accuracy check uses Polygon's unrestated volume (`accuracy.py:251–264`), so the two checks would disagree. Line 401 stores Alpaca history "in today's shares," a third convention. Integration Requirements (lines 350–353) do not include the minute-volume row. Fix: define one unit for stored daily volume, mark rows by source or effective date, change the k-factor step for rows already in that unit, and add a Test Cases line for a session before a later split.

### [CONCERN] Failure modes for the new I/O paths are not enumerated

The design covers the 403 cases (124–126), a Cboe redirect (80–81) and "each step fails on its own" (109). It does not say:
- what a paged read writes when page N of M fails (dividends come 1,000 to a page, 107–108), and whether a partial month is kept;
- what happens on a timeout or a 5xx. The repo's `api/http_retry.py` retries 429 and 502–504 and transport errors, three times by default (lines 36–37, 57), and does not retry 403 or other 5xx;
- what happens to a Cboe file that is truncated or malformed, beyond "ends a session early" (line 399);
- what happens when a Treasury CSV's header changes;
- how "a session that is not over yet" is decided, which the 403 rule depends on (124–126).

Each needs a rule. Write only complete pages. Name the retry policy. Define "not over" as session close plus `LATE_BAR_GRACE_PERIOD` (arch 291–300).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Failure modes are missing for every new I/O path, and the limiter does not cover separate processes" (project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:121-130)

D1 handles a 403 and says nothing else. Not stated: Polygon 429 and 5xx responses, connect and read timeouts for Polygon, Cboe, Treasury and Alpaca, a disconnect part-way through a paged answer (dividends at 1,000 a page, 14,000 to 25,000 rows a month, lines 107–108; splits; the tickers list), a Cboe 404 or changed file shape, and Alpaca corporate actions refused on the free plan (named as a risk at lines 414–415 but not handled). The existing reader retries refusals with backoff (`polygon_daily.py:66–69`), and the design does not say whether the new client keeps that. "One limiter across the process" (line 124) does not cover `mt data indexes check` or `market-day --dry-run`, which run as separate processes; alongside the daemon they double the 5-a-minute allowance. Fix: a table per source with timeout, retry policy, 429 handling, what a part-way failure leaves, and one test line per case.

### [CONCERN] The rollback steps rely on saved artifacts that no step creates

Stage 2 says "Clear the end marks from the saved list." Stage 3 says "Delete by the saved list of added bars." Stage 4 says "rows from the saved tables." No step saves any of these. The index end marks, the bars added by the hole fill, and the splits and dividends tables are not copied anywhere before the switch. Only the final index copy is saved (433–435). Add a named save step, with its path and a check that it opens, to each stage that writes, as D3 does for prices.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Rollback leaves state the previous release misreads" (project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:278-284)

The migration table says going back is "release the previous version" (line 280), with no undo for the state rename. The previous release picks up daily work by `provider = 'eodhd'` (`src/manta_trading/data/acquisition/daemon/daily.py:188,266`), and the splits and dividends rounds do the same (`refresh_queue.py:27–28`). After a rollback of Stage 1 or 4, the old release finds no `eodhd` rows, treats every symbol as never attempted, and can start a full per-symbol backfill. Stages 2 and 3 undo "by the saved list" (lines 281–282) without saying where the list is written. Fix: each migration ships its reverse in the table, and each saved list is named with its path and the stage that writes it.

### [CONCERN] The 403 rule changes existing behavior that the design does not mention

`PolygonDays.read` returns an empty answer for any 403 and logs "Polygon does not serve." D1 makes a 403 for an older session an error that fails the health row (124–126). The design says `quality/polygon_daily.py` "uses it too" (89) but does not say that the accuracy check's handling of 403 changes. The existing unit test pins the old behavior (`test/unit/data/quality/test_polygon_daily.py:63`). The existing comment (lines 84–85) says a refused key "looks the same" as a plan refusal, which D1's rule cannot tell apart for today's session. State the new classification and the test change.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D1 changes the 403 behavior of an existing consumer, against the promise that the accuracy check's results do not change" (src/manta_trading/data/quality/polygon_daily.py:83-89)

Today `PolygonDays.read` returns `{}` for every 403 and notes that it cannot tell "not over yet" from "too old" (`polygon_daily.py:83–89`). D1 requires the two to be told apart, and an older-session 403 to fail the health row (lines 124–126). The accuracy check treats an empty result as too few bars to judge (`accuracy.py:251`). Integration Requirements (line 350) say the accuracy check gives "the same results as before." Fix: state the new 403 rule against `polygon_daily.py`, and either drop the "same results" claim for the accuracy check or name the sessions whose results change.

### [CONCERN] The installer step cannot run as written

The design says `MT_EODHD_API_KEY`, `MT_EODHD_DAILY_LIMIT`, `MT_DAILY_PROVIDER` and `MT_CORPORATE_ACTIONS_PROVIDER` "join `REMOVED_SETTINGS`, so the installer deletes them" (286–289). The installer does not read `REMOVED_SETTINGS`. It uses the bash array `SERVICE_ENV_REMOVED_KEYS` (`deploy/lib/service_env.sh:30-32`), and `test/unit/deploy/test_install_production.py:164-171` fails unless the array and the Python tuple match. `test/unit/test_settings.py:332-344` pins the tuple's names. Name both edits and both tests. Also, `deploy/manta-trading.env.example:19` names `MT_EODHD_API_KEY`, and that file is not in the design's update list.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Installer deletes a separate shell list, and a test pins that list to `REMOVED_SETTINGS`" (deploy/lib/service_env.sh:28-32)

Stage 5 adds four names to `REMOVED_SETTINGS` (lines 286–289) and says "the installer deletes them." The installer deletes only `SERVICE_ENV_REMOVED_KEYS`, a hardcoded list in `deploy/lib/service_env.sh:28–32`. `test/unit/deploy/test_install_production.py:164–171` requires the two to match. Changing `REMOVED_SETTINGS` alone fails that test and leaves the keys in place on an existing installation, where `config/__init__.py:110–120` then refuses every command. Fix: name `deploy/lib/service_env.sh` in the Stage 5 list, with the test.

### [CONCERN] The component table omits the existing daily and CA code the design replaces

The table lists new files and one changed file. It omits the existing EODHD path:
- `src/manta_trading/data/acquisition/daemon/runner.py:850-880` (`run_ca_update`, `_refresh_histories`, gated by `ca_update_due`);
- `data/adjustment/providers/bulk_ca.py` (`fetch_bulk_splits`);
- `data/adjustment/split_refresh.py` and `dividend_refresh.py` (the 1,200-symbols-a-night loop, `src/manta_trading/constants.py:1642`);
- `data/adjustment/ingest.py` (upserts with the `'eodhd'` literal);
- `data/acquisition/daily/providers/eodhd.py` and `daily/provider.py`;
- `data/adjustment/providers/eodhd.py`.

Each needs an edit or a deletion, and the stage in which it changes.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Component Structure omits the modules the design changes or depends on" (project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:87-95)

The table lists seven entries. The code it changes or depends on is not listed, and none of those modules' fate is stated. These include `data/adjustment/split_refresh.py` and `dividend_refresh.py`, which are EODHD per-symbol readers (1,200 a night, `src/manta_trading/constants.py:1642–1651`) and whose rules D7 says "stay." Also `data/adjustment/refresh_queue.py:27–28`, which keys rounds on the literals `'eodhd'` and `'alpaca'`. Also `providers/bulk_ca.py` with the once-a-UTC-day CA step in `runner.py:814–903`, `data/adjustment/ingest.py`, `symbol_list_update.py`, `eodhd_symbol_list_client.py`, `reused_tickers.py` and `eodhd_classification.py` (where D6's type mapping sits). Also `providers/types.py:9–15` (`ProviderType` has no Polygon or Alpaca member), `daemon/daily.py` (both modes), `api/credit_report.py`, `api/eodhd_account.py`, `cli/commands/overview.py`, and `data/quality/polygon_daily.py`, which D1 says uses the new client. Fix: one row per module stating rewritten, replaced by X, or deleted in stage N. Say what `eodhd_type` and `eodhd_exchange` hold for Polygon-only rows.

### [CONCERN] The provider seams and their per-symbol contracts do not fit the by-date design

`ICorporateActionsProvider` is per symbol: `fetch_splits(symbol)` and `fetch_dividends(symbol)` (`src/manta_trading/data/adjustment/providers/__init__.py:56-74`). `build_corporate_actions_provider` dispatches on `MT_CORPORATE_ACTIONS_PROVIDER` (lines 98–108). Daily bars use `DailyProviderName`, which has only EODHD (`src/manta_trading/data/acquisition/daily/provider.py:24-32`), selected by the `daily_provider` setting (`src/manta_trading/config/__init__.py:290`). D7 reads by ex-date window (232–234), so `providers/polygon.py` cannot implement the protocol as written. The design also rejects "a setting that chooses the provider" (259–260) without saying whether these settings are kept and used for the switch or removed in stage 4. Say which seam the new providers implement, with its signature, and how the stage 4 switch is selected.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The new readers do not fit the existing provider seams" (src/manta_trading/data/acquisition/daily/provider.py:35-50)

`IDailyDataProvider.fetch_daily_ohlcv` returns `adjusted_close` (`provider.py:35–50`). Polygon's grouped answer has no adjusted close, and the design does not say whether `market_day.py` implements the protocol or bypasses it. `ICorporateActionsProvider` is per symbol (`fetch_splits(symbol)`, `fetch_dividends(symbol)`, `src/manta_trading/data/adjustment/providers/__init__.py:38–74`), but D7 reads by ex-date window. The dispatchers `build_daily_provider` (`daily/providers/__init__.py:19–43`) and `build_corporate_actions_provider` (`adjustment/providers/__init__.py:77–108`) are not mentioned, and neither is what replaces them after D8 rejects a provider setting. The existing reader keeps only high, low, close and volume (`polygon_daily.py:102–106`), and stored bars need open. Fix: state which protocol each new reader implements and what the dispatchers return after stages 4 and 5.

### [CONCERN] Universe, credits and operator surfaces the design does not account for

- **Symbol list:** `data/universe/eodhd_symbol_list_client.py`, `eodhd_classification.py`, `symbol_list_update.py` and `symbol_list_diff.py` are not mentioned. Neither is `reused_tickers.py`, which already detects reused tickers and overlaps with the new `ticker_changes.py`.
- **Credits:** D9 keeps the route (265–266). The reader is `src/manta_trading/api/credit_report.py` `read_credits`, which uses `api/eodhd_account.py`. The "EODHD credits" line in `mt overview` (`src/manta_trading/cli/rendering/overview.py:289`) would keep saying EODHD. The new error text ("no provider with credits is in use", line 299) must be produced where `credits_unavailable` builds its message.
- **CLI:** `mt data ca update`, `show` and `list` (`src/manta_trading/cli/commands/data.py:1870`; arch 689–744) are the operator path for splits and dividends. The design does not mention them.

Add each to the table with the stage that changes it.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Operator commands that read EODHD are left out, and D2 removes what one of them needs" (src/manta_trading/cli/commands/data.py:3100-3102)

`mt data pull 1d` calls `run_daily_refetch`, which fetches one symbol at a time from EODHD (`data.py:3100–3102`; the per-symbol call is at `daemon/daily.py:895`; `constants.py:1063` documents the command). D2 says the per-symbol mode "cannot survive" (line 137–138), and the design does not say whether `pull` survives. `mt data ca update` fetches EODHD's bulk splits and dividends (`data.py:1960–1990`), and the design never mentions it. `mt data overview` shows the credit line from the same `read_credits` path (`cli/commands/overview.py:234`), which D9 does not cover. Fix: list each command with its behavior after the switch and the stage that changes it.

### [CONCERN] `RENAME` in `move_history` marks the row delisted, so the design's rename needs a new move kind

`MoveKind.RENAME` sets `delisted_at_eodhd = TRUE` on the renamed row (lines 270–272). D6 says a ticker change "moves everything stored to the new ticker; the row stays active," and that `move_history` "gains a rename that leaves the row active" "as today" (219). Today's rename is the reused-ticker case, where the old company's row is marked delisted. A ticker change through `RENAME` would make the company inactive in the API. The design needs a new `MoveKind`. The invariant in `TickerMove.__post_init__` (`move_history.py:66-68`), which ties RENAME to a null cutoff, would also change. Name the kind and the invariant.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`move_history` already has a RENAME kind that marks the row delisted, which D6 needs to change" (src/manta_trading/data/universe/move_history.py:269-283)

The design says `move_history` "gains a rename that leaves the row active" (line 219). The existing RENAME does the opposite: `_move_instrument` sets `delisted_at_eodhd = TRUE` on the renamed row (lines 269–279). The API's `active` is `NOT delisted_at_eodhd` (`src/manta_trading/api_server/routes/symbols.py:48,57,67`), so a company renamed under the current code is served as `active: false`. The SPLIT path, used for the reused-ticker case (line 216), refuses unless the twin is in EODHD's delisted list (lines 282–283), and `TickerMove.twin_row` is typed as an EODHD list row (lines 62–64). Fix: specify the RENAME change (row stays active, flag cleared), drop the EODHD guard, make the twin row provider-neutral, and add the test line "a renamed company stays active in `/api/v1/symbols`."

### [CONCERN] Existing tests that these changes break are not listed

Technical requirements say which tests are new, but not which existing tests the changes fail or rewrite. Named here:
- `test/unit/data/quality/test_polygon_daily.py:63` (403 → empty; changed by D1);
- `test/unit/api_server/test_operations.py:163-193` (credits route pinned to EODHD usage numbers and the `unavailable (...)` text; changed by D9);
- `test/integration/test_operations_serving.py:99,112`;
- `test/unit/api_server/test_api_docs.py:246-262` and `test_openapi_operations_schema.py:85` (documented credits errors);
- `test/unit/data/test_lists.py:125-162` and `test/integration/test_cli_lists.py:50-93` (`refresh-sp500`, removed by D10);
- `test/unit/test_corporate_actions_provider.py:27-33,95-112` (enum and dispatch);
- `test/unit/test_settings.py:74-79,131-136,332-344` (the `corporate_actions_provider` default and the removed-settings tuple);
- `test/unit/data/acquisition/daemon/test_review_fixes_912.py:174` and `test/integration/test_runner_ca_update.py` (the sentinel).

List each as removed, rewritten or kept.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Technical Requirements say the touched tests pass but name none, and several break" (project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:343-346)

Named in the repo and broken by the changes: `test/integration/test_cli_lists.py:50–93` and `test/unit/data/test_lists.py:125–162` (refresh-sp500, removed by D10). The credits tests pin `CREDITS_NO_KEY` and its text: `test/unit/api_server/test_operations.py:206`, `test/unit/api/test_credit_report.py:47`, `test/unit/cli/commands/test_overview.py:306–531`, `test/integration/test_operations_serving.py:102`, `test/unit/api_server/test_operations_models.py:365–369`. D9 changes that text (line 299). `test/load/test_189_operations_nfr.py:252` measures contention on the EODHD call that D9 removes. The symbol-list and reused-ticker tests (`test/unit/universe/test_reused_tickers.py`, `test_symbol_list_diff.py`) cover the EODHD logic that D6 replaces. The install test is in the clean-start and installer findings. Fix: list each file with the change it needs.

### [CONCERN] The two-week comparison gate can be met by files that already exist

The gate refuses to switch "while fewer than ten mornings are saved" (255). The design says the comparison "already holds October to December" (253–254). If those files count, the gate is met on day one and the two weeks the plan asks for (plan line 123, item 2) never run. Line 256 claims the design "keeps the two weeks." The plan's October–December figures are a one-time measurement of ex-dates from 2026-10-01 to 2026-12-29 (plan line 123), not weekday snapshots. Define a morning as a weekday file written by the script from 2026-12-31. State whether the older files use the same format.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D8's gate depends on files outside the repo, and the design deletes them after Stage 4" (project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:253-257)

The gate reads the comparison "outside the repo" (lines 253–255) through `scripts/cutover_195_corporate_actions.py`, but the design names no path or setting for it. It says the store "already holds October to December" (line 254) but not whether those mornings count toward the ten (line 256). If they do, the gate passes at once, which the design says must not happen. Lines 436–437 then delete the comparison (`~/provider-compare` and its cron line) after Stage 4, with no retention and no confirmation, and that deletion cannot be undone. Fix: name the path as a setting; count only mornings from 2026-12-31; keep the evidence in `/data/backup/` until Stage 5 has run for a pass; have the PM confirm the deletion.

### [CONCERN] Proportionality: cut or defer these

The design has ten decisions and five stages for a slice rated 4 of 5. Cuts that do not remove plan scope:
1. The nightly 2016 dividend sweep (232–234; see the D1 finding). This carries the most risk.
2. The Alpaca hole fill (line 45 and the Alpaca backfill). The plan asks for a check "to find holes."
3. The 2021–2026 price repair window (148–150). The plan says "recent" (plan line 123).
4. The renumbering history in the Overview (22–24). It belongs in the plan or git history.
5. Walkthrough step 3, which repeats test lines 402–404.
6. The first Special Considerations bullet (443–444), which restates an architecture rule about closed windows.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Overweight: the design restates measurements and plan history that belong in a note" (project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:22-27)

Cut: the renumbering paragraph (lines 22–24), which is plan history. The Overview's measurement caveat can stay as one sentence (26–27). Also the coverage table's agreement figures (lines 160–167) and the measurement sentences in D4, D6 and D7 (for example lines 204–208, 226–227, 240, 243–246). Keep each decision and one link to a note. The Special Considerations rollup note (lines 443–444) restates the architecture's closed-window rule. Move the evidence to `project-documents/user/notes/`.

### [CONCERN] The price repair window is wider than the plan's "recent"

The plan's item 1 repairs "the recent stored closes EODHD rounded" (plan line 123). D3 repairs 2021-12-22 to 2026-12-18 from a snapshot copy, and everything later from the API. That is about five years. Either the PM confirms the window, or the design narrows it to the plan's window. If the older window stays, say why it is needed for the rounding bug.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D3 repairs a window wider than the plan's "recent," from a snapshot the API can serve" (project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:148-150)

The plan asks for "the recent stored closes" (140-slices line 123). D3 repairs 2021-12-22 to 2026-12-18 from `/data/polygon-daily-snapshot` (lines 149–150). D1 says the key already serves stock bars from 2021-12-31 (lines 128–129), so the snapshot duplicates the API for every session after that date. Its path, format and provenance are outside the repo and unverified. The only reason given is that the free plan may shrink (line 414), a hedge rather than a requirement. Fix: repair the recent window from the API, use the snapshot only for sessions the API no longer serves, and state the hedge if the snapshot is kept.

### [CONCERN] New symbols' volume is rescaled before their splits are read

The data flow runs stock bars (step 2, which includes "any older session still missing") before splits (step 4). D2 rescales a new symbol's Alpaca volume "by the splits table" (139–140). Test line 401 expects today's shares. On the pass that adds the symbol, step 2 reads a splits table that step 4 has not yet filled for that symbol, so its older volume is stored unscaled. Step 2 re-reads only sessions still missing, so no later pass corrects it. The 803 active symbols missing from our list (plan line 114) are the new symbols, and many have splits since 2016. Fetch a new symbol's splits and dividends before its bars, and say so in the data flow.

Reviewer: haiku-xhigh, run 1

### [CONCERN] No gap or state row is written for a session that failed or came back empty

Step 2 re-reads "any older session still missing," and D2 reads "sessions with an open daily gap." Nothing writes a gap or state row for a session that failed or returned empty. Test line 397 says "nothing is written." Test line 398 says a session missed for a week "is read once Polygon answers again," which needs a record to read it from. Once a session leaves the trailing five, nothing re-reads it. Write a failed or empty session to `data_gaps` with its architecture `fetch_status` (UNKNOWN, FAILED_RETRYABLE or PROVIDER_HOLE), so step 2 has something to find.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The new daily path does not say how it writes acquisition state, gaps, the walk anchor or locks

The architecture requires each chunk's bars and its `acquisition_state` and `data_gaps` writes to share one transaction (arch 414–416). The daemon holds at most one `(symbol, granularity)` lock at a time (arch 1017–1033). The STALE rule compares `acquisition_state.last_attempt_ts` with the newest `pass_runs.walk_anchor_at` (arch 326–350). The design writes about 12,000 symbols per session and says nothing about any of this. Without `last_attempt_ts`, `data_status` marks every symbol STALE. Name the writes, the transaction, the lock order and whether the pass still opens a walk anchor.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The stage-1 state-row rename sweeps index rows and the CA gate's sentinel

The design (lines 113–114, 280) renames `acquisition_state` rows with provider `eodhd` for "daily bars" to `polygon` in stage 1. Index rows are daily rows too (arch 1579–1581 for INDX venue), but indexes move only in stage 2. After stage 1 they would say `polygon` while EODHD still serves them. The code also keeps a daily row under provider `eodhd` for the CA gate: `CA_UPDATE_SENTINEL_SYMBOL = "__bulk_ca__"` (`runner.py:63`). `ca_update_due` reads it with `provider = 'eodhd'` (`runner.py:278-280`), and `_advance_ca_sentinel` writes it (`runner.py:964-972`). After the rename, `ca_update_due` finds no row and returns True every time, and the next advance inserts a second row under `eodhd`. The design also says splits and dividends have `acquisition_state` rows (line 309). The only CA row in the code is this sentinel. Specify the migration by venue, specify the sentinel's replacement and its gate, and correct the claim about splits and dividends.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Rollups do not follow the repaired closes through their existing refresh policies

D3 says "Weekly to quarterly bars follow through their existing refresh job" (151–152). The weekly policy's start offset is 21 days (`minute.py:2092-2093`). The monthly one is 120 days (`src/manta_trading/constants.py:659`) and the quarterly one 365 days (`constants.py:668`). D3 repairs sessions from 2021-12-22 to 2026-12-18 (149–150). Most of those closes fall outside every window, so the rollups keep the rounded values. The architecture's standing rule is `caggs verify`, then `caggs repair` after restructuring (arch 818–822). The stranding boundary (arch 1407–1410) describes the same gap. Name that repair step for D3.

Reviewer: haiku-xhigh, run 1

### [CONCERN] D1's free-plan claim is contradicted by the nightly 2016 dividend sweep

D1 says "Nothing in this design relies on that. Every nightly call asks for recent sessions only," and that the key serves stocks back to 2021-12-31. D7 re-reads "one older month in turn, so all months since 2016" every night (232–234). Those are nightly calls back to 2016 that the design never measured. The plan says the free plan gives two years of stock history (plan line 123). A refusal for an old month is an error that fails the corporate-actions row (line 126), so that row would fail every night. Measure dividends back to 2016 before committing. Otherwise cut the sweep to a 30-day window plus full history for new symbols, and add monthly full reads only once they are measured.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The limiter is per process, and the design's other Polygon callers run outside it

D1 says one limiter works "because the daily pass and the accuracy check run in the same process." That is true for the daily pass and the accuracy check (`src/manta_trading/data/acquisition/daemon/runner.py:906-952`; `deploy/systemd/mt-daily-pass.service` runs `mt data daemon run --daily --stop-when-done`). But the design adds CLI commands that call Polygon (`mt data daily market-day`, `mt data indexes check`, and `mt data instruments update` after the switch) and a cron job outside the repo that calls both providers every weekday morning (253–254). Each of these runs its own limiter, so the account's 5-calls-a-minute limit is not enforced. The accuracy check's 45-minute budget (`src/manta_trading/constants.py:1730`) draws on the same allowance, and the "about 15 minutes" at lines 107–108 counts steps 1–4 only. Make the limiter shared across processes, with a database-held token or an advisory lock. Also say what the accuracy check loses when steps 1–4 take their share.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Dropping the `splits.source` default breaks test helpers and integration tests

The design drops `DEFAULT 'eodhd'` on `splits.source` and `dividends.source` (310–311; the defaults are at `src/manta_trading/market/schema/migrations/daily.py:36,51`) "so that every writer names its source." Production writers already name it (`src/manta_trading/data/adjustment/ingest.py:132-138,171-178`; `split_refresh.py:226-232`; `dividend_refresh.py:154-156`). But the shared seed helper does not (`test/quote_support/seed.py:79-83`). Neither do six integration tests: `test/integration/test_adjusted_rollup_bars.py:42`, `test_adjustment_local_date.py:46`, `test_eligible_minute_read.py:107`, `test_minute_volume_query.py:225`, `test_session_bars.py:114` and `test_migrations_029_036.py:233`. Those inserts fail with NOT NULL. Also, the production writers hard-code `'eodhd'` (`ingest.py:134,173`), so "every writer names its source" needs those literals changed, and `ingest.py` is not in the component table.

Reviewer: haiku-xhigh, run 1

### [CONCERN] An unexplained difference has no named record, so a person must write it

The switch refuses while "a difference has no recorded cause" (255–256). The walkthrough expects "how many have no cause" (380–381). The design does not say where a cause is recorded or who records it. Explaining a difference is work the agent can do with the saved answers and the code. The script should read a named file, and the agent should write the cause into it with a command the design names.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Seeding the test database for the ticker-change dry run is left to an operator

Walkthrough step 3 says "Run against a test database seeded with NXTC." The design does not say how that database is seeded, and seeding a test database is not a production step. The repo already has symbol-list fixtures (`test/integration/symbol_list_support.py`). Name the fixture or the command that seeds it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The price repair has no named entry point, and it writes production rows

D3 changes stored closes in `daily_ohlcv`. The migration table says "repaired prices from the saved rows" (280). The component table, the walkthrough and the development notes name no command or script for the repair, and no order against the daily pass. Name the script (for example, `scripts/cutover_195_prices.py`, following the `cutover_NNN` pattern in `scripts/`), its dry-run mode, and where it sits relative to the daily pass.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The TRIN series is dropped, against the plan's "breadth (our own version)"

The plan keeps "breadth (our own version)" (plan line 123). D5 does not rebuild TICK, TRIN or the S&P 500 percentages. TICK needs live data, and that reason holds. TRIN is excluded with the reason "follows from the series above" (line 199), which argues for building it. TRIN is (advancers ÷ decliners) ÷ (up volume ÷ down volume), and D5's 17 series include all four inputs (192–194). Rebuild TRIN from those series, or state that it ends under the plan's rule.

Reviewer: haiku-xhigh, run 1

### [CONCERN] State after a killed or partial run is undefined for the cursor and the turn stamp

D7 reads "one older month in turn" (lines 232–233) but does not say where the cursor is stored, so a pass killed between the read and the write has no defined state. The architecture requires bars and gap state to be written in one transaction (architecture 140 lines 414–416), and the design does not say the turn stamp shares that transaction. The existing `stamp_turn` (`refresh_queue.py:50–62`) stamps the symbols it was given, so a killed pass could record a turn it did not finish. D3 backs up rows "first" (line 151) with no naming or re-run rule. D6's first run stores FIGI and CIK for every active row (line 210) without saying what a killed first run leaves. Fix: name the cursor's table and columns; state that bars, gap rows, the turn stamp and the cursor advance in one transaction per symbol or batch; state how a re-run skips rows already repaired and backed up.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Data Flow describes today's pass wrongly: firing times, order, and failure handling

Three claims about the existing pass are wrong. (1) Firing times: the design says "05:35 and 17:35 local time" (line 99). The timers are `OnCalendar=*-*-* 00:35:00 UTC` and `12:35:00 UTC` (`deploy/systemd/mt-daily-pass.timer:8–9`), and no timezone is set in `deploy/`. (2) Order: the design says the pass "keeps its order" (line 99), which puts splits and dividends last (lines 101–104). The loop runs the once-a-UTC-day CA step first (`runner.py:704–711`), then the symbol list (721), the daily cycle (724) and the price check (736). (3) Failure isolation: "each step fails on its own… the later steps run" (lines 108–109). If `run_daily_cycle` raises, the loop closes the run as FAILED and skips `_check_prices` (`runner.py:736–747`). Fix: state the new order and cadence (the CA step is per UTC day), write the firing times in UTC, and name the change to `_loop`'s error handling.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A clean start from the shipped env examples fails after Stage 5

`.env_sample:30` has `MT_EODHD_API_KEY=your-eodhd-api-key` as an active line, and `deploy/manta-trading.env.example:19` has an active placeholder. After Stage 5 the key is a refused setting (`config/__init__.py:110–120`), so copying either file gives a start that refuses everything. README lists the key and two other removed settings as current (`README.md:117,127–128`). The success criterion (line 346) asks only that `.env_sample` name the new sources. Fix: Stage 5 removes the active lines and the README rows, and the verification walkthrough gets a clean-start step.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The standing coverage-parity rule is not in Stages 1 or 3

Architecture 140 requires `rebuild-coverage --verify`, and on exit 1 `repair-coverage`, after "any backfill or restatement older than the coverage policy window (365 days)" (lines 1912–1916). Stage 1's repair of 2021–2026 closes (lines 148–150) and Stage 3's fill back to 2016 (line 45) both qualify. Neither stage names the check. Fix: add both commands to Stages 1 and 3 and to the verification walkthrough.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Test Cases lacks lines for three normal-use behaviors the design decides

(a) Dividends in another currency: 1,433 of 52,946 rows in three months (lines 240–242). Add: "A dividend in another currency converts at the prior session's rate; a disagreement over 1% with EODHD's amount skips the row and counts it." (b) The cutover refusal (lines 253–257): add "With nine mornings saved, `--check` exits non-zero and names the count." (c) A stock Polygon omits from a session's answer (line 117): add the line from the gap finding above.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Sector ETFs, which the plan requires in place of sector indexes, are not in the design

The plan says "sectors are represented by their ETFs" (140-slices line 123). The design ends about 615 indexes, "mostly S&P sector" ones (lines 169–172), and never names the ETFs or says they enter `instruments` and get Polygon bars. Fix: name one ETF per sector and state that they are added to the universe, or record the PM decision that drops them.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The index gate contradicts the design's own table and success criteria

D4 says an index enters `sources.yaml` only if ten sessions agree within 0.05%, or the cause is written beside it (lines 173–174). But GSPC is compared on one session (line 163). DXY has one comparison (line 166). The four Treasury series (US1M, US6M, US1Y, US5Y) are "not compared yet" (line 165). The 38 Cboe indexes were compared on 9 or 10 sessions (line 163). The three Polygon indexes that differ have no cause written (line 173). Yet the success criteria require GSPC's last close (lines 332–333) and "every active index row is in `sources.yaml`" (line 334), and the Polygon count of 237 (line 162) includes the three. Fix: state which rule governs entry and what status an unverified row gets, for example pending, shown as `active: false` until verified. Give the three Polygon rows an explicit status.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Breadth is rebuilt back to 2016, the heaviest option where forward-only meets the plan

The plan asks for "breadth (our own version)" and sets no history depth (140-slices line 123). D5 rebuilds 17 series from about 12,000 symbols' adjusted prices over ten years (lines 197–199). The final copy of EODHD's ADVN history (lines 433–435) already keeps the past. Cut: calculate forward from the cutover, keep EODHD's history under its end mark, and defer the 2016 rebuild. Line 319 lists "breadth back to 2016" as provided, so that line changes too.

Reviewer: haiku-xhigh, run 2

### [CONCERN] D10 removes an architecture-documented command and "the empty list" without naming it

Architecture 140 documents `mt data lists refresh-sp500` as an operator command (lines 682–683), and removing it changes that contract. The snapshot is a placeholder (`config/lists/sp500-snapshot.txt`, seven comment lines), so nothing reads its symbols, as line 271 says. But a separate `sp500` list with 503 symbols stands beside it (`config/symbol-lists.yaml:25–27`, `config/lists/sp500.txt`), and it is not from EODHD. The snapshot entry itself is defined at `src/manta_trading/data/lists.py:14–15`. Fix: name the snapshot list and its entry for removal, say the `sp500` list stays, and list the tests from the credits and symbol-list findings that the removal breaks.

Reviewer: haiku-xhigh, run 2

### [NOTE] Sector ETFs replacing sector indexes is not stated

The plan says "sectors are represented by their ETFs" (plan line 123). The design ends about 615 indexes, "mostly S&P sector" (170–171), without saying the sector ETFs replace them. The ETFs are probably already in the universe and get stock bars from the grouped call, so the outcome may already hold. Say so, and confirm the ETFs are active.

Reviewer: haiku-xhigh, run 1

### [NOTE] Index counts differ from the plan

The plan measured 904 index codes and says "Take a final full copy of all 904 indexes" (plan line 123). The design says 905 active index rows (158) and "about 615" ended (170). From the design's own table, 288 of 905 are mapped (237 plus IXIC, 38 plus GSPC, DJI, 9 Treasury and DXY), which leaves 617 ended. Reconcile the count and the rounding.

Reviewer: haiku-xhigh, run 1

### [NOTE] "About 40 files" read the three EODHD-named columns; 81 match

A content search for `eodhd_type|eodhd_exchange|delisted_at_eodhd` across `src/`, `test/` and `scripts/` returns 81 files, 24 of them under `src/`. Correct the count and the scope.

Reviewer: haiku-xhigh, run 1

### [NOTE] The daily-pass times are UTC in the unit, not local

The timer fires at `00:35:00 UTC` and `12:35:00 UTC`. The design says "05:35 and 17:35 local time" (line 99). Those local times match only in a UTC−7 zone. A UTC−8 host, which is what it is in winter, fires at 04:35 and 16:35. Write the UTC times.

Reviewer: haiku-xhigh, run 1

### [NOTE] The Polygon client path is incomplete, and it must serve both async and sync callers

`quality/polygon_daily.py` is at `src/manta_trading/data/quality/polygon_daily.py`. The table's other paths are under `data/`. The existing Polygon client (`polygon_daily.py:72`) and `api/http_retry.request_with_retry` are async. The nightly split refresh that the design replaces takes a sync `httpx.Client` (`src/manta_trading/data/adjustment/split_refresh.py:134-138`; `runner.py:898`). D1's single client must serve both, or the design must pick one.

Reviewer: haiku-xhigh, run 1

### [NOTE] The thresholds are not named as constants

Thresholds appear only in prose: 0.5% and 0.1% (148), 0.05% (174), 100 symbols per request (139), 90% (352), 1% (240–242), 25% (the reconciliation tolerance in D7) and ten mornings (255). The architecture requires named constants in `manta_trading.constants` (arch 1237–1238). Name them there.

Reviewer: haiku-xhigh, run 1

### [NOTE] The runbook is not identified

"the runbook" matches no file name in the repo. `project-documents/user/reference/daily-price-quality.md` mentions a runbook. Name the document.

Reviewer: haiku-xhigh, run 1

### [NOTE] "The same results as before" is not a testable criterion

D3 and D4 change stored closes and index sources, so the accuracy, price and minute checks cannot give the same results. State which results change and which must not.

Reviewer: haiku-xhigh, run 1

### [NOTE] The present-way arithmetic uses one call per symbol

"1,200 symbols a night one by one ... would take 4 hours at 5 calls a minute" counts one call per symbol. The present path makes two, one for splits and one for dividends (`split_refresh.py:154-156`; `dividend_refresh.py:83`). That is 2,400 calls, or 8 hours.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two counts do not match the code or the plan

"About 40 files read them" (lines 54–55): 81 `.py` files under `src/`, `test/` and `scripts/` mention the three columns, 24 of them under `src/`. The conclusion (do not rename) still holds, but the number should be corrected. Line 158 says "905 active index rows," and the plan (line 123) says 904 index codes and "all 904 indexes." Reconcile the two.

Reviewer: haiku-xhigh, run 2

### [NOTE] Some paths and names in the design do not resolve

`openapi.json` (line 300) is at `docs/api/openapi.json`. `reference/daily-price-quality.md` (line 346) is not at the repo root; it is `project-documents/user/reference/daily-price-quality.md`. "The runbook" (line 346) is not named; it is probably `project-documents/user/runbooks/100-production-operations.md`. Walkthrough step 5 uses `$MT_API` (line 385), which no document defines.

Reviewer: haiku-xhigh, run 2

### [NOTE] The EODHD "health rows" to remove do not exist

Stage 5 removes "the EODHD clients, key, quota code and health rows" (lines 48–49). No EODHD-specific health row exists in `src/manta_trading/cli/commands/health*.py`. The quota floor was already removed by slice 921 (`health.py:203–207`). Name the rows that remain, or drop the clause.

Reviewer: haiku-xhigh, run 2

### [NOTE] The status view and symbol API grow without restating the parent NFR

The design adds about 630 symbols (615 ended indexes and 17 `.CALC` series) to the registry that the status read and `/api/v1/symbols` serve, and adds a field to `/api/v1/symbols/{symbol}`. Architecture 140 restates the status read's NFR as a no-regression margin against 7.8 s, tracked by `test/load/test_167_data_status_nfr.py` (lines 261–266). The design should say that test is re-run and must pass.

Reviewer: haiku-xhigh, run 2

### [NOTE] The Stage 2 precondition has no owner and no check

Stage 2 is released only after trading-engine and trading-ui are "told" of the ended indexes, `close_only_from` and `.CALC` (lines 324–325). That is a contract notice to another repo, which the PM may handle. But the design names no owner and no check that it happened. Name both.

Reviewer: haiku-xhigh, run 2

### [NOTE] `.CALC` rows need a venue and a trading calendar that the design does not give

The 17 `.CALC` series are "close-only" (line 194), but gap computation reads the trading calendar by exchange (architecture 140 lines 852–884). Name the venue and calendar for these rows.

Reviewer: haiku-xhigh, run 2

### [NOTE] The 100-symbol batch is in `price_check.py`, not in the Alpaca client

The design says the client exists and reads "at 100 symbols a request" (lines 139–140). `TradedBarsClient.fetch` takes any list (`traded_bars.py:47–84`). The batch of 100 comes from `ALPACA_SYMBOLS_PER_REQUEST` (`constants.py:1785`) in `price_check.py:81`. Say where the batching lives.

Reviewer: haiku-xhigh, run 2

### [NOTE] The present cost in D7 is understated by half

Splits and dividends each read 1,200 symbols a night (`src/manta_trading/constants.py:1642–1651`). At 5 calls a minute the present per-symbol cost is about 8 hours for both, not the 4 hours the design states.

Reviewer: haiku-xhigh, run 2

### [NOTE] The stock-bars health rule has no Test Cases line

"`stock bars` fails when the last session has under 90% of the symbols of the one before" is decided behavior with no Test Cases line. Add one.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 53989 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 161
- Tokens — prompt / cached / cache write / completion / reasoning: 10047808 / 9665034 / 382650 / 405368 / not computed
- Duration: 1661.0 s
- Cost: $1.70
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
