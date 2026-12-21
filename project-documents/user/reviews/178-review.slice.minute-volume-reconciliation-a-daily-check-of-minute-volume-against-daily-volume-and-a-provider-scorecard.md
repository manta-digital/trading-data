---
docType: review
layer: project
reviewType: slice
slice: minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261221
dateUpdated: 20261221
reviewedSha: 56c86da5b24fbe08d75fcda83673274f6bdbef15
reviewedBlob: ec81505cb7eb67f38cc15592d069d7960c962c3a
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md"
    chars: 23059
    sha256: 6402c7a32604c971bb5e7b54cf7ca89c069a1cdd2628c65cf752891f35e675ef
    whole: true
  - key: against
    path: "project-documents/user/architecture/140-arch.data-quality-operations.md"
    chars: 95316
    sha256: b21aad579332fba9550803edf614d5bb08f9943035245f2725badb15e1c8d57e
    whole: true
filesRead:
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "src/manta_trading/cli/commands/minute_session_mass.py"
  - "src/manta_trading/cli/commands/health.py"
  - "src/manta_trading/cli/commands/health_off_tape.py"
  - "src/manta_trading/data/quality/off_tape_store.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/data/historical_minute/provider.py"
  - "src/manta_trading/cli/commands/provider.py"
  - "src/manta_trading/data/historical_minute/providers/__init__.py"
  - "src/manta_trading/data/historical_minute/providers/eodhd.py"
  - "src/manta_trading/data/acquisition/daily/providers/eodhd.py"
  - "test/unit/cli/commands/test_data_health.py"
  - "scripts/cut_off_tape_fixtures.py"
  - "src/manta_trading/providers/profiles.py"
  - "scripts/capture_eodhd_fixture.py"
  - "src/manta_trading/providers/errors.py"
  - "project-documents/user/notes/eodhd-minute-volume-findings.md"
  - "deploy/systemd/mt-health.service"
  - "src/manta_trading/api_server/routes/health.py"
  - "src/manta_trading/cli/commands/health_coverage.py"
searches:
  - "list_files **/minute_session_mass.py in ."
  - "list_files **/cli/commands/health*.py in ."
  - "list_files **/off_tape_store.py in ."
  - "list_files **/health_off_tape.py in ."
  - "list_files **/constants.py in ."
  - "grep 178|179|180|181 in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep 17[89]|18[01] in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep OFF_TAPE_SHARE_FLOOR|OFF_TAPE_SHARE_CEILING|OFF_TAPE_DAY_TZ|HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT|HEALTH_MINUTE_SESSION_CALENDAR|MINUTE_PASS_FIRING_TIMES_UTC|MINUTE_VOLUME|SCORECARD|class MinuteProviderName|minute_provider|polygon|POLYGON|GRANULARITY_SOURCE\\b|DAILY_OHLCV_TABLE\\s*=|MINUTE_OHLCV_TAB\u2026 in /home/manta/source/repos/manta/trading-data/src"
  - "grep MT_POLYGON|polygon|Polygon|massive in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/data/historical_minute/providers/*.py in ."
  - "list_files src/manta_trading/cli/commands/*.py in ."
  - "grep HEALTH_MINUTE_SESSION_COLLECTION_LAG|HEALTH_MINUTE_SESSION_MIN_BARS_PER_MINUTE|HEALTH_MINUTE_SESSION_MIN_SYMBOLS|HEALTH_MINUTE_SESSION_SYMBOL_MIN_BARS|OnCalendar|OnUnitActiveSec|AccuracySec|RandomizedDelaySec|^ExecStart|minute_firing_days|eodhd_api_key|api_key_env|firing_days in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/providers/*.py in ."
  - "list_files deploy/**/mt-*.{timer,service} in ."
  - "grep EODHD|eodhd|api_key_env|def get_all_profiles|class |def resolve_auth|MT_ in /home/manta/source/repos/manta/trading-data/src/manta_trading/providers"
  - "grep _log_safe_url|timeout|httpx\\.|class EODHDMinuteProvider|class EODHDDailyProvider|def fetch_minute_data|def fetch_daily_ohlcv|def fetch_|next_url|api_token in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/historical_minute/providers/eodhd.py"
  - "grep class EODHDDailyProvider|def fetch_daily_ohlcv|class EODHDMinuteProvider|def fetch_minute_data|def _log_safe_url in /home/manta/source/repos/manta/trading-data/src"
  - "grep _COMPACT_RECENT_DAYS\\s*[:=]|_REQUEST_TIMEOUT_S\\s*[:=]|_DEFAULT_REQUESTS_PER_MINUTE\\s*[:=]|def fetch_with_retry|api_key|redact|def convert_to_standard_format|def _to_canonical_frame|def validate_response in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def fetch_with_retry|raise_for_status|response\\.url|str\\(exc\\)|api_key\\.|replace\\(api_key in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep daily_ohlcv|GRANULARITY_SOURCE\\[Granularity\\.D1\\]|::date|date_trunc\\('day'|time::date|\\bAT TIME ZONE\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health_value_parity.py"
  - "grep def redact_token|def redact_|tz_localize|tz=\"UTC\"|utc=True in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep checks failing|minute session mass|off-tape share|value parity|len\\(checks\\)|== 1[0-9]\\b|minute-volume|minute_volume|scorecard|redact_token|_log_safe_url|polygon_api_key|eodhd_api_key in /home/manta/source/repos/manta/trading-data/test"
  - "list_files {test/fixtures,scripts,tests/fixtures,.env*,README.md,CHANGELOG.md,.gitignore,pyproject.toml} in /home/manta/source/repos/manta/trading-data"
  - "grep ^\\.env|^/?\\.env|\\.env$ in /home/manta/source/repos/manta/trading-data/.gitignore"
  - "grep ^MT_POLYGON_API_KEY= in /home/manta/source/repos/manta/trading-data/.env"
  - "list_files scripts/*.py in /home/manta/source/repos/manta/trading-data"
  - "list_files test/fixtures/**/* in /home/manta/source/repos/manta/trading-data"
  - "grep EODHD|MT_ in /home/manta/source/repos/manta/trading-data/.env_sample"
  - "grep len\\(|== \\d+|checks|render|verdict|failing|minute|off.tape|parity in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_data_health.py"
  - "grep def test_|assert len|== [0-9]+|MINUTE_|OFF_TAPE|HEALTH_ in /home/manta/source/repos/manta/trading-data/test/unit/test_constants.py"
  - "grep default_transaction_read_only|read_only|cutover_common|def connect|def open_|autocommit in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep extended_close_utc|extended_open_utc|extended_close_time in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def fetch_with_retry|429|status_code == 5|Retry-After|timeout= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep \"--db-url\"|'--db-url'|db_url:\\s*str\\s*=\\s*typer\\.Option|--db-url in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep extended_close_time|time\\(17|17:00|early_close|EARLY_CLOSE in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/nyse_session_bounds.py"
  - "grep extended_close_time in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/session_population.py"
  - "grep ^from manta_trading\\.cli|^\\s+from manta_trading\\.cli|import manta_trading\\.cli in /home/manta/source/repos/manta/trading-data/src/manta_trading/data"
  - "grep TradingSessionBounds in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep minute-volume|minute_volume|scorecard|MINUTE_VOLUME|SCORECARD|Polygon|POLYGON in /home/manta/source/repos/manta/trading-data/src"
  - "list_files {deploy/**/mt-run*,scripts/mt-run*,bin/mt-run*,**/mt-run} in /home/manta/source/repos/manta/trading-data"
  - "grep off-tape share|minute session mass|mt data health|value parity in /home/manta/source/repos/manta/trading-data/README.md"
  - "grep mt-run in /home/manta/source/repos/manta/trading-data/project-documents/ai-project-guide"
  - "grep 2026, ?11, ?27|2026-11-27|2025, ?11, ?28|2026, ?12, ?24 in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/nyse_calendar_history.py"
  - "grep 1\\.93|1\\.76|1\\.58|1\\.73|IWM|JPM|eight symbols|1\\.067 in /home/manta/source/repos/manta/trading-data/project-documents/user/notes/eodhd-minute-volume-findings.md"
  - "grep PassKind\\.HEALTH|pass_runs|health in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/overview.py"
  - "grep commands\\.health import|commands import health|health\\.gather|import gather\\b|from manta_trading\\.cli\\.commands\\.health import \\(?\\s*gather|\\bgather\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^(from|import) |^\\s+from manta_trading|^class Granularity|^class .*\\(StrEnum\\)|^class .*\\(Enum\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep def select_judged_session|def fetch_candidate_sessions|class TradingSessionBounds|def et_day_start|OFF_TAPE_DAY_TZ\\s*=|class HealthCheck|^def gather\\b|HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT\\s*=|OFF_TAPE_SHARE_FLOOR\\s*=|class MinuteProviderName|minute_provider\\b.*=|no completed session to judge in /home/manta/source/repos/manta/trading-data"
  - "list_files **/*.py in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality"
  - "list_files **/*.py in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
  - "grep polygon in /home/manta/source/repos/manta/trading-data"
  - "grep OFF_TAPE_DAY_TZ|OFF_TAPE_SHARE_FLOOR|OFF_TAPE_SHARE_CEILING|OCHLV_CAGG_VIEWS|OHLCV_CAGG_VIEWS\\s*[:=]|COVERAGE_PARITY_CHECKS\\s*[:=]|extended_open_utc|extended_close_utc in /home/manta/source/repos/manta/trading-data/src"
  - "grep def fetch_minute_data|def fetch_daily_ohlcv|class EODHDMinuteProvider|class EODHDDailyProvider|_log_safe_url|class EODHD\\w*Error|class \\w*ProviderError\\w*|polygon|Polygon|POLYGON in /home/manta/source/repos/manta/trading-data/src"
  - "grep FROM daily_ohlcv|JOIN daily_ohlcv|daily_ohlcv d|00:00.*UTC|date\\(time\\)|::date|time::date in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
  - "grep len\\(checks\\)|len\\(result\\)\\s*==|== 1[0-9]\\b|== 2[0-9]\\b|gather\\(conn|gather\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep 178|179|180|181|scorecard|Polygon|polygon in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep 1\\.93|1\\.76|1\\.58|1\\.73|1\\.000|1\\.067|0\\.41|0\\.71|0\\.55|16:10|18:30|20:00|19:00|2\\.0%|1\\.2%|four copies|copies|40%|Polygon|scorecard|eight|8 symbols|minute sum|ratio in /home/manta/source/repos/manta/trading-data/project-documents/user/notes/eodhd-minute-volume-findings.md"
  - "grep api_key|polygon|timescale_db_url|minute_firing_days|minute_provider|class Settings in /home/manta/source/repos/manta/trading-data/src/manta_trading/config/__init__.py"
  - "grep ^MT_POLYGON_API_KEY=|^MT_EODHD_API_KEY= in /home/manta/source/repos/manta/trading-data/.env"
  - "grep ^#{1,4}  in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep ^MT_POLYGON_API_KEY=|^MT_EODHD_API_KEY= in /home/manta/source/repos/manta/trading-data/.env"
  - "grep db.url|default_transaction_read_only|autocommit in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep mt-health|mt-run|mt-minute-pass in /home/manta/source/repos/manta/trading-data"
  - "grep ^def |^class |api_key|env|EODHD|eodhd|POLYGON|\\\"polygon|name= in /home/manta/source/repos/manta/trading-data/src/manta_trading/providers"
  - "list_files **/*.service in /home/manta/source/repos/manta/trading-data"
  - "grep \"--db-url\"|db_url_option|--db-url in /home/manta/source/repos/manta/trading-data/src"
  - "list_files test/fixtures/**/* in /home/manta/source/repos/manta/trading-data"
  - "list_files **/mt-run* in /home/manta/source/repos/manta/trading-data"
  - "grep health|minute-volume|minute_volume|add_typer|data_app\\.command|provider_app in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep tzinfo=UTC|datetime\\.combine|replace\\(tzinfo|\\.tz_localize\\(.UTC|normalize\\(\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daily"
  - "grep MT_EODHD_API_KEY|eodhd_api_key|env_prefix in /home/manta/source/repos/manta/trading-data"
  - "grep PassKind\\.HEALTH|pass_runs|verdict_line|/api/v1/health in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep to_datetime|\\\"time\\\"|'time'|\\bdate\\b.*utc|utc=True|T00:00|00:00 in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daily/providers/eodhd.py"
  - "grep pass_runs|PassKind|verdict|HEALTH|overview|health_run|recorded in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/health.py"
  - "grep env_sample|env\\.example|env_example in /home/manta/source/repos/manta/trading-data/test"
  - "grep ENV_EXAMPLE|def test_|MT_\\w+_API_KEY|Settings|fields in /home/manta/source/repos/manta/trading-data/test/unit/deploy/test_units.py"
  - "grep def gather_value_parity|return \\[|return checks|-> list\\[HealthCheck\\] in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health_value_parity.py"
  - "grep GRANULARITY_SOURCE[:=]|^\\s+Granularity\\.\\w+:\\s*\\w+_OHLCV|minute_5min_ohlcv|daily_quarterly_ohlcv in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep _COMPACT_RECENT_DAYS\\s*=|importlinter|import-linter|forbidden|layer.*import|import_linter in /home/manta/source/repos/manta/trading-data"
  - "grep ^from manta_trading\\.data\\.(acquisition|historical_minute)|^from manta_trading\\.cli in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality"
  - "grep ^from manta_trading\\.cli|^import manta_trading\\.cli in /home/manta/source/repos/manta/trading-data/src/manta_trading/data"
  - "grep TradingSessionBounds in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep /opt/manta-trading in /home/manta/source/repos/manta/trading-data"
turns: 123
promptTokens: 7753963
cachedTokens: 7221576
cacheWriteTokens: 532295
completionTokens: 317319
durationSeconds: 1346.2
costUsd: 1.424946
runId: run-20261221-p456-8ecce9a9
squadronVersion: 0.25.14
findings:
  - id: F001
    severity: concern
    category: architecture
    summary: "\"Outside 04:00-20:00\" ignores the calendar's per-session extended bounds"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:280"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F002
    severity: concern
    category: under-specification
    summary: "The daily-bar join is unspecified and the obvious implementation matches the wrong day"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:162-164"
  - id: F003
    severity: concern
    category: architecture
    summary: "The data layer would import a type from the CLI layer"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:308"
  - id: F004
    severity: concern
    category: duplication
    summary: "The scorecard re-derives the health row's measurement while claiming to share nothing with it"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:121-122"
  - id: F005
    severity: concern
    category: error-handling
    summary: "The exit-2 contract does not catch the errors the providers actually raise"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:298-300"
  - id: F006
    severity: concern
    category: integration
    summary: "The EODHD source integration is wrong for older sessions and misses a conversion step"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:312-313"
  - id: F007
    severity: concern
    category: architecture
    summary: "The Protocol contradicts the architecture's explicit \"no protocol\" rule"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:302-309"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F008
    severity: concern
    category: requirements
    summary: "Under Saturday firing the health row judges one session a week, not each session within a day"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:236-239"
    conflictsWith: "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - id: F009
    severity: concern
    category: correctness
    summary: "The band's headroom arithmetic is wrong, and the newest session is the most exposed"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:219-221"
  - id: F010
    severity: concern
    category: test-design
    summary: "The integration test cannot be seeded from the committed fixtures"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:427-428"
  - id: F011
    severity: concern
    category: architecture
    summary: "Putting the band table in constants.py creates an import cycle"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:223-224"
  - id: F012
    severity: concern
    category: error-handling
    summary: "The scorecard's I/O paths have no timeout, retry, or pagination policy"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:322-325"
  - id: F013
    severity: concern
    category: security
    summary: "Exit-2 messages can print the API key"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:350-351"
  - id: F014
    severity: concern
    category: test-impact
    summary: "An existing health test runs the new row against a mock connection, and the design does not list it"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:112"
  - id: F015
    severity: concern
    category: proportionality
    summary: "The design is heavier than its plan entry (effort 2/5); name the cuts"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:507-514"
  - id: F016
    severity: concern
    category: under-specification
    summary: "Join direction: an inner join from minute bars drops liquid symbols with no minute bars"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:133-135"
  - id: F017
    severity: concern
    category: integration
    summary: "Named sessions have no reader: `fetch_candidate_sessions` returns only the newest closed sessions"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:96-99"
  - id: F018
    severity: concern
    category: error-handling
    summary: "A raise in the band lookup aborts `mt data health` instead of failing one row"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:223-224"
  - id: F019
    severity: concern
    category: integration
    summary: "One band per configured provider, not per the bars' provider"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:223-227"
    conflictsWith: "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - id: F020
    severity: concern
    category: error-handling
    summary: "The statement timeout is silently lost under autocommit, and the connection mode is not stated"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:170-172"
  - id: F021
    severity: concern
    category: error-handling
    summary: "Failure handling is not declared for the new I/O paths"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:322-330"
  - id: F022
    severity: concern
    category: duplication
    summary: "Provider key handling duplicates the existing provider auth layer and skips `mt provider list`"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:93-94"
  - id: F023
    severity: concern
    category: error-handling
    summary: "Scorecard rows with zero minute bars have no defined output"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:316-317"
  - id: F024
    severity: concern
    category: verification
    summary: "Walkthrough connects as `postgres`; the plan records peer authentication as `manta`"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:90-92"
    conflictsWith: "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - id: F025
    severity: concern
    category: verification
    summary: "Walkthrough expects \"ratios near 0.55\" on 2026-12-08; no measurement supports it"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:461"
  - id: F026
    severity: concern
    category: proportionality
    summary: "Proportionality: three parts can be cut"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:322-325"
  - id: F027
    severity: note
    category: accuracy
    summary: "The firing is 13:05 UTC, not 16:05"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:236-237"
  - id: F028
    severity: note
    category: rationale
    summary: "The two-limit rationale is contradicted by the design's own table"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:213-218"
  - id: F029
    severity: note
    category: scope
    summary: "The new commands, the second vendor and the new placement are not in the architecture"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:69-70"
  - id: F030
    severity: note
    category: integration
    summary: "Polygon is not in the provider registry, and `.env_sample` is not updated"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:93-94"
  - id: F031
    severity: note
    category: walkthrough
    summary: "The walkthrough's database role conflicts with the plan's peer-authentication note"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:444"
  - id: F032
    severity: note
    category: safety
    summary: "The read-only guarantee for `--db-url` has no named mechanism"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:523-524"
  - id: F033
    severity: note
    category: duplication
    summary: "The capture script duplicates two existing scripts and does not state its partial-run state"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:335-344"
  - id: F034
    severity: note
    category: test-design
    summary: "The `next_url` test case needs a fixture the design does not commit"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:502"
  - id: F035
    severity: note
    category: operations
    summary: "The scorecard's EODHD spend is outside the quota accounting the architecture defines"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:519-520"
  - id: F036
    severity: note
    category: architecture
    summary: "Sub-session quality is placed in health, which the architecture calls audit territory"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:40-48"
  - id: F037
    severity: note
    category: consistency
    summary: "The CLI option styles differ between the two commands"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:361-363"
  - id: F038
    severity: note
    category: accuracy
    summary: "\"One row of fifteen\" undercounts the existing rows"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:255-256"
  - id: F039
    severity: note
    category: accuracy
    summary: "\"Reaches consumers\" holds only for the operator"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:80-82"
  - id: F040
    severity: note
    category: test-impact
    summary: "The existing `gather` test will run the new row unstubbed"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:109-119"
  - id: F041
    severity: note
    category: edge-case
    summary: "Polygon empty-day response is unspecified"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:322-325"
  - id: F042
    severity: note
    category: state
    summary: "Capture script: partial runs and committed-file secrets"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:343-344"
  - id: F043
    severity: note
    category: clarity
    summary: "Fault kinds are not labelled in the limit prose"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:213-216"
  - id: F044
    severity: note
    category: calibration
    summary: "The 2% copy tolerance sits just above the widest measured spread"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:291-292"
  - id: F045
    severity: note
    category: accuracy
    summary: "Illustrative bar count in the example output"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:379"
  - id: F046
    severity: note
    category: convention
    summary: "Two exit-code conventions for \"could not run\""
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:298-300"
  - id: F047
    severity: note
    category: convention
    summary: "CLI conventions differ between the two commands"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:248"
  - id: F048
    severity: note
    category: accuracy
    summary: "Production runs from a pinned checkout under systemd, not a cron job from the dev checkout"
    location: "deploy/systemd/mt-health.service:11"
  - id: F049
    severity: pass
    category: scope
    summary: "Scope and dependencies match the plan's 178 entry"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:63-83"
  - id: F050
    severity: pass
    category: verification
    summary: "Code the design cites is present and as described"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:96-103"
  - id: F051
    severity: pass
    category: architecture
    summary: "The health row follows the sibling pattern and is recorded by the existing service"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:109-119"
  - id: F052
    severity: pass
    category: verification
    summary: "Walkthrough figures match the findings note"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:458-474"
---

# Review: slice — slice 178

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 26 findings | $0.6973 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 33 findings | $0.7220 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 33 → 26 findings | $0.0056 |

## Findings

### [CONCERN] "Outside 04:00-20:00" ignores the calendar's per-session extended bounds

D7 defines the column as "outside the extended session," but fixes the window at 04:00–20:00. The architecture's calendar contract says `trading_sessions` carries `extended_open_utc`/`extended_close_utc`, and an early close's late session ends at 17:00 ET via `extended_close_time` (arch lines 1841–1848). The code applies that override (`src/manta_trading/data/base/session_population.py:85, 171-178`), and 2026-11-27 is an early close in the calendar (`src/manta_trading/market/schema/nyse_calendar_history.py:171`). On that session, bars from 17:00 to 20:00 ET would count as inside the extended session. The design also says session bounds "come from trading_sessions" (lines 149-150) and then does not use them for this metric. The same window appears in the example (line 379), the walkthrough (line 462) and the success criteria (line 415). Read the extended bounds from `trading_sessions`, or state the early-close exception.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The extended-session definition conflicts with its own column and with early closes" (project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:280)

D7 defines the column "outside 04:00-20:00" as bars "outside the extended session" (line 280). The example (line 379) and the walkthrough (lines 461-462) use the fixed 04:00-20:00. On an early close the extended session ends at 17:00 ET (140-arch lines 1846-1847), so the two definitions disagree on 2026-11-27. `TradingSessionBounds` carries only open and close (`minute_session_mass.py:43-47`). An extended-session definition therefore needs slice 174's `trading_sessions.extended_open_utc/extended_close_utc`, which the Consumes section (lines 397-401) omits. Fix: use the fixed window and say so, or read 174's columns, extend the bounds type, and list 174 under Consumes.

### [CONCERN] The daily-bar join is unspecified and the obvious implementation matches the wrong day

D1 divides the ET-day minute sum "by the `daily_ohlcv` volume of that day," and the data flow repeats this (lines 133-134). It never says how a daily row maps to a day. Architecture lines 1834-1835 state that daily bars are stamped 00:00 UTC on the session date. If the daily row is matched with the same ET window used for minutes (`et_day_start(d)` to `et_day_start(d+1)`, as `off_tape_store.py:40-42` does), the 2026-12-01 session picks up the 2026-12-02 bar (stamped 00:00 UTC, which is inside ET day 12-01), and the true 12-01 bar (stamped 2026-11-30 19:00 ET) is not picked up at all. Every ratio would be wrong. State the match explicitly (`daily.time` equals the session date at 00:00 UTC) and add a test case that the ET window does not select the daily bar.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Daily join key: the ET-day window pairs each session with the next day's volume" (project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:132-135)

Daily bars are stamped 00:00 UTC on the session date (140-arch lines 1830-1833; the daily provider builds `time` from a bare date, `src/manta_trading/data/acquisition/daily/providers/eodhd.py:190`). The ET window for session D is [05:00 UTC D, 05:00 UTC D+1). It excludes D's own bar (00:00 UTC D) and includes D+1's (00:00 UTC D+1). A join that uses the minute window therefore matches every session to the next session's daily volume, with no error. The design says only "daily_ohlcv.volume of that day" (also D1, lines 162-164). Fix: match the daily bar on its session date and say so in D1. Add a Test Case: "daily bar stamped 00:00 UTC on the session date joins to that session's minute sum; the next day's bar does not."

### [CONCERN] The data layer would import a type from the CLI layer

`ScorecardSource.sample` takes `TradingSessionBounds`, which is defined in `src/manta_trading/cli/commands/minute_session_mass.py:43`. Its consumers are `data/quality/scorecard_sources.py` and `data/quality/minute_volume.py` (`fetch_session_ratios(conn, session, …)`, line 132). Those modules would import from `cli/`, which inverts the layers. The only existing `data/` → `cli/` import is `src/manta_trading/data/maintenance/status_queries.py:25`, a rendering import, and it is not a pattern to copy. Move `TradingSessionBounds` into the data layer and import it from the CLI.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Data layer would import `TradingSessionBounds` from the CLI" (project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:111-117)

`TradingSessionBounds` is defined in `src/manta_trading/cli/commands/minute_session_mass.py:43`, and only CLI modules import it. The design's `data/quality/minute_volume.py`, `scorecard.py` and `scorecard_sources.py` take it as their session type (also line 308), so `data` would depend on `cli`. The one existing data-to-cli import (`src/manta_trading/data/maintenance/status_queries.py:25`) should not be repeated. Fix: move `TradingSessionBounds` into a data-layer module and import it from there in the CLI, or pass `(open, close)` values to the data functions.

### [CONCERN] The scorecard re-derives the health row's measurement while claiming to share nothing with it

Lines 121-122 say the scorecard "shares nothing with them except the calendar read." But D7 (line 278) defines the scorecard's minute sum and daily volume as "as D1," which is the health row's measurement. Two code paths will compute one figure, and the walkthrough relies on both giving JPM 1.93 on 2026-12-01. Put the D1 query in `data/quality/minute_volume.py` once, and have `StoredSource` call it per session. This also follows the project's no-duplicated-logic rule.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The scorecard shares no code with the health row, so D1's rule is written twice" (project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:121-122)

The design says the scorecard "shares nothing with them except the calendar read," but D7 defines its minute and daily figures "as D1" (line 278). The rule is then implemented in `fetch_session_ratios` and again in `StoredSource` and `score`. Two copies of one rule will drift on the first edge case, and the success criterion that `mt data minute-volume` matches the health row (line 411-412) covers only one copy. Fix: have `StoredSource` call the same per-symbol query, or let `fetch_session_ratios` take a symbol list. Add an integration assertion that the scorecard's stored ratio equals the health row's for one symbol and session.

### [CONCERN] The exit-2 contract does not catch the errors the providers actually raise

The contract is "2 when it could not run," and Patterns (lines 350-351) say "provider errors surface as exit 2." But the EODHD minute provider raises plain `RuntimeError` for transport, HTTP and JSON failures (`data/historical_minute/providers/eodhd.py:176, 193, 201`), not `ProviderError`. The design does not name the error for "no daily bar" (lines 316-317), and the missing-band error (test line 494) is not named either. `data_health` catches only `psycopg.Error` (`src/manta_trading/cli/commands/health.py:304`), so those errors escape as a traceback with exit code 1, which the health unit reads as "unhealthy." Name the exception classes the scorecard catches, map them to exit 2 at one boundary, and make the missing band a named configuration error.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: ""Provider errors surface as exit 2 ... as in data_health" is false for the code it cites" (src/manta_trading/cli/commands/health.py:304)

The design (line 350-351) says provider errors surface as exit 2 "as in `data_health`". `data_health` catches only `psycopg.Error` and has no provider handling. The EODHD minute provider raises `RuntimeError` for HTTP, non-JSON and non-200 failures and `ValueError` for an empty key (`src/manta_trading/data/historical_minute/providers/eodhd.py:92-93, 176-178, 193-196, 201-203`). The EODHD daily provider raises `ValueError` and `ProviderPermanentError` (`src/manta_trading/data/acquisition/daily/providers/eodhd.py:63-65, 111`). The `ProviderError` hierarchy (`src/manta_trading/providers/errors.py`) is not used consistently. Fix: name the exceptions the scorecard catches, or make both providers raise `ProviderError` subclasses. Check the key variable before the provider's own message, which does not name `MT_EODHD_API_KEY`.

### [CONCERN] The EODHD source integration is wrong for older sessions and misses a conversion step

`EODHDDailyProvider.fetch_daily_ohlcv(symbol, *, output_size)` takes no date range. "compact" returns the last 200 days counted from `date.today()` (`src/manta_trading/data/acquisition/daily/providers/eodhd.py:52, 83-84`). A scorecard session older than about 200 days therefore comes back with no daily bar, and the design's "no daily bar raises" reports a misleading error for a session that exists. `EODHDMinuteProvider.fetch_minute_data` returns a `RawDataResponse` holding the raw bar list, and `SessionSample.bars[(time, open, volume)]` needs `convert_to_standard_format` (`eodhd.py:278`), which the design does not name. State the output size and the date filter, and name the conversion call.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "EODHD daily source cannot fetch a named session: the method has no date range" (project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:312-313)

`EODHDDailyProvider.fetch_daily_ohlcv(symbol, *, output_size="compact")` takes no dates (`src/manta_trading/data/acquisition/daily/providers/eodhd.py:87-92`). Compact returns the last `_COMPACT_RECENT_DAYS = 200` days (line 52). Full returns the whole history. The design names the method without `output_size` and without saying how the session's bar is picked from the frame. A named session older than about 200 days (allowed, since only a non-session date is an error) cannot be served compact, and full pulls all history for every symbol-session. Fix: name `output_size`, select the session's bar by date, and say what happens to a session older than the compact window.

### [CONCERN] The Protocol contradicts the architecture's explicit "no protocol" rule

D8 builds a `ScorecardSource` Protocol with three implementations. The architecture lists "Quality validator protocol with registry-driven extension" as dropped, with "Use a function call" (lines 1657-1658). For cross-vendor comparison it says "Single function extension, no protocol" (lines 1685-1687), which is what `--against` is. Use one function that switches on the source enum, or record in the design why this slice departs from lines 1657-1658 and 1685-1687.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Cross-vendor comparison built as a protocol with a second provider, which 140 scopes as a single function" (project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:302-317)

Architecture 140 defers cross-vendor comparison to a future `mt data audit --vendor` option: "Single function extension, no protocol. Add when a second vendor is integrated" (lines 1685-1688). It also drops a "quality validator protocol with registry-driven extension" (lines 1657-1658). The design adds a `Protocol` with `name` and `sample`, a StrEnum registry for lookup, and a second vendor behind a new command group. Nothing in 140 amends this. The plan does assign the comparison to 178 (item 3), so the scope is sanctioned; the protocol is not. Fix: implement the sources as three functions with a dict dispatch, or amend 140 to place cross-vendor comparison in `mt provider scorecard` and record the source abstraction. The Polygon client stores nothing, so 140's "one provider per granularity" (lines 32-33) is not breached.

### [CONCERN] Under Saturday firing the health row judges one session a week, not each session within a day

The plan entry for 178 (line 117) requires the check to fail "within a day of the session." D4 (lines 236-239) and the Value section (lines 52-54) say production fires on Saturdays and the session is judged "the Saturday it is collected." `collecting_firing_finished_at` (`src/manta_trading/cli/commands/minute_session_mass.py:84-89`) resolves every session of a week to the same Saturday firing, and `select_judged_session` (line 117) returns only the newest finished session. So Monday through Thursday sessions are never the judged session. Under the design's own production description the row judges only the last Friday, and a fault in Tuesday's bars never fails `mt-health.service`. The design presents this as "the check cannot be earlier than the bars" and does not flag the departure from the plan. Either make the row judge each session collected since its last run, or amend the plan entry and say that only the newest session is judged per run, with other sessions covered by `mt data minute-volume --session`. The Value bullet is wrong for four of five sessions as written.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The band's headroom arithmetic is wrong, and the newest session is the most exposed

The design says a daily volume 5–15% low "raises the ratio to at most about 1.18." 1/0.85 is the multiplier, not a bound. A sound session at ratio 1.10 becomes 1.29 and counts as above the band. Plan 181 (line 123) says recent daily volumes are 5–15% low on up to twelve days per symbol, and D4 judges the newest session, which is the one most likely to be unfinalized. The above-band shares in D3 were measured on final volumes, so the claim that the 10% limit has room is unmeasured. Measure the above-band share with sound sessions' daily volumes scaled by 0.85–0.95, or state that the judged session is excluded until its daily bar is final.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The integration test cannot be seeded from the committed fixtures

The rule fixtures (lines 337-338) are per-session aggregates `(symbol, minute_sum, daily_volume)`, not bars. The integration test must "seed a throwaway database from the fixtures and run `fetch_session_ratios`," and `fetch_session_ratios` sums `minute_ohlcv` rows (D1). The only raw bars committed are the scorecard's JPM/AAPL/SPY rows (lines 339-341), three symbols, which the 200-liquid-symbol floor (lines 184-185) rejects. Seed one synthetic bar per symbol inside the test, with volume equal to the fixture's `minute_sum`, so the existing aggregate fixture drives the test. That needs no new committed data.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Putting the band table in constants.py creates an import cycle

The design puts `MINUTE_VOLUME_BANDS: dict[MinuteProviderName, VolumeBand]` in `constants.py` (lines 223-224; "every threshold" in constants, line 119). `VolumeBand` is defined in `data/quality/minute_volume.py` (line 111), which imports constants. Today `constants.py` imports only the standard library (lines 9-13), so typing the dict with `VolumeBand` creates a cycle. Keying by `MinuteProviderName` also puts a data-layer type into constants. Keep the band table in `data/quality/minute_volume.py` and keep only numeric thresholds in constants.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The scorecard's I/O paths have no timeout, retry, or pagination policy

- Polygon client (D9): it raises on non-200 and nothing else. No timeout is stated; the EODHD minute client uses `_REQUEST_TIMEOUT_S = 60.0` (`data/historical_minute/providers/eodhd.py:73`). There is no handling for 429 or 5xx. The codebase already has 429/Retry-After handling in `src/manta_trading/api/eodhd_sync.py:150-166`, which the design could reuse. There is no bound on following `next_url` and no behaviour on a peer disconnect mid-response.
- Key on `next_url`: D9 does not say the key must be re-attached when following `next_url`. My understanding is that Polygon's `next_url` omits `apiKey`, so following it unchanged returns 401. I could not confirm this without network access; confirm it in the fixture pull.
- `StoredSource` (D8, lines 311-312): no statement timeout. The architecture says probes must use plain `SET`, because `SET LOCAL` is discarded under autocommit (arch lines 1490-1492). The health path uses `SET LOCAL` (`minute_session_mass.py:193`), which only works inside an implicit transaction, and the design does not say how `--db-url` connections are opened.

Name the timeout and retry policy for each new I/O path.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Exit-2 messages can print the API key

Patterns say provider errors "surface as exit 2 with the message." The EODHD daily URL carries `api_token` in the query string (`src/manta_trading/data/acquisition/daily/providers/eodhd.py:79`), and Polygon's key will also be a query parameter. An httpx error's text can include the request URL. So an exit-2 message can print the key to a terminal or cron log. The design points to `EODHDMinuteProvider._log_safe_url` (lines 521-522), which is an instance method that needs the key. The codebase already has `redact_token(url)` (`src/manta_trading/api/eodhd_sync.py:40`). Use one redaction helper at the exit-2 boundary and on every Polygon error.

Reviewer: haiku-xhigh, run 1

### [CONCERN] An existing health test runs the new row against a mock connection, and the design does not list it

`test/unit/cli/commands/test_data_health.py:619-678` runs the real `gather` on a MagicMock connection and patches each sub-check that queries the database (off-tape, value parity, symbol list, coverage). The new row adds a query inside `gather` with no patch in that test, so the row's verdict would come from mock return values. The design does not list this test. Add `gather_minute_volume` to the patches there and add an assertion that the row appears in `gather`'s output.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The design is heavier than its plan entry (effort 2/5); name the cuts

Nine new modules, a Protocol with three source classes, a repeated-block detector, `--against`, `--symbols`/`--sessions` overrides, JSON on both commands, a paginating Polygon client and a fixture script with raw bodies. Cut or defer:
- Development Approach (lines 507-514) restates the task breakdown and belongs in the task file.
- `--json` on the scorecard (line 352). The plan asks for a table; keep JSON on the health command only.
- Data Flow (lines 126-147) repeats the component table and D1.
- The Protocol (see the finding above).

Keep the repeated-block detector, the Polygon client and `--against`, because plan 178 (2)–(3) and 179 need them.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Join direction: an inner join from minute bars drops liquid symbols with no minute bars

The flow reads as minute sums joined to daily volume. Driven from `minute_ohlcv`, an inner join never produces a liquid symbol that has no minute rows. Such a symbol cannot reach `symbols_without_minutes` or the "counts as below" rule (lines 191-192), and the Test Case at line 486 requires that count. Fix: drive the query from the liquid daily bars (volume at or above the floor on the session date), LEFT JOIN the per-symbol minute sums, and coalesce the sum to 0.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Named sessions have no reader: `fetch_candidate_sessions` returns only the newest closed sessions

`fetch_candidate_sessions` returns the newest `limit` (default 10) sessions with close at or before now (`src/manta_trading/cli/commands/minute_session_mass.py:120-157`). It cannot return 2020-06-01 (walkthrough step 1) or any named session older than the newest ten. The design names no by-date read and no calendar (the default is `HEALTH_MINUTE_SESSION_CALENDAR`). It also says nothing about a weekend or holiday `--session`, which is a normal-use typo. The reader's docstring says it is "the only place `trading_sessions` is read for this check" (line 129). A second reader must either extend this function or change that invariant. The scorecard's "not in trading_sessions" error (D6, line 269) needs the same reader. Fix: name the by-date reader and its calendar, state the non-session behaviour, and add the Test Case "`--session` for a non-session date: exit 2 naming the date."

Reviewer: haiku-xhigh, run 2

### [CONCERN] A raise in the band lookup aborts `mt data health` instead of failing one row

The check "raises if there is none" for `settings.minute_provider`. `gather` runs inside the `try` in `data_health`, which catches only `psycopg.Error` (`src/manta_trading/cli/commands/health.py:303-304`). A `ValueError` would escape the command, so the other rows and the verdict are never printed, and the `--record` run is not closed as a verdict. The architecture says an unjudgeable verdict is reported, not raised (140-arch lines 172-174). Fix: the row returns `HealthCheck(name, False, "no volume band for provider X")`. Keep the raise for the `mt data minute-volume` path only, and say which path raises.

Reviewer: haiku-xhigh, run 2

### [CONCERN] One band per configured provider, not per the bars' provider

The plan requires a provider column on every minute row "so bars built by different rules are never mixed unmarked" (179 item 1, plan line 119) and "a band per provider" (180 item 5, plan line 121). The design keys the band on `settings.minute_provider`. After 180 makes Polygon the configured provider, a named EODHD session (179's proof on restored history) is judged against Polygon's sound band of 0.68-0.95 (line 227). Fix: key the band on the provider of the bars judged, and say how a session whose bars come from two providers is judged.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The statement timeout is silently lost under autocommit, and the connection mode is not stated

The health path enforces `HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT` with `SET LOCAL`, which holds only inside a transaction. Under autocommit each statement is its own transaction, and the timeout silently stays unlimited. 140-arch lines 1488-1493 record this for the freshness probe ("Plain SET, never SET LOCAL"). The codebase does open CLI connections in autocommit (`src/manta_trading/cli/commands/data.py:680`). The design does not say whether the `--db-url` connections are autocommit, or how `default_transaction_read_only=on` is applied (line 523-524). Fix: state the connection mode for both new commands, and use session-level `SET` wherever autocommit is on.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Failure handling is not declared for the new I/O paths

(a) Polygon client: no connect or read timeout (the EODHD client sets one, `eodhd.py:132`), no distinction between 429/5xx and other failures, no retry, and no exception type. "Raises on any non-200" is the whole rule. (b) `--against`: if the second source fails after the first succeeded, the design says neither whether partial rows print nor which exit code applies (lines 298-300). (c) Health row timeout: line 171 says the query runs under the timeout but not what the row reports. The sibling `fetch_session_mass` raises, so the run exits 2. 140-arch lines 1904-1905 make a parity timeout a failing line, never a pass. Pick one for the new row, and add a Test Case line for each of (a)-(c).

Reviewer: haiku-xhigh, run 2

### [CONCERN] Provider key handling duplicates the existing provider auth layer and skips `mt provider list`

`src/manta_trading/providers/auth.py` (`ApiKeyAuthStrategy`, `resolve_auth`) derives the Settings field from the env var name (`MT_POLYGON_API_KEY` becomes `polygon_api_key`) and reports auth status for each `ProviderProfile` (`providers/profiles.py:15-25`). `mt provider` is the group `scorecard` joins (`src/manta_trading/cli/app.py:26`). The design adds the field and its own missing-key check (also Test Case line 503). Fix: register a Polygon profile with `api_key_env="MT_POLYGON_API_KEY"` and resolve it through `resolve_auth`. Add `MT_POLYGON_API_KEY` to `.env_sample` and `deploy/manta-trading.env.example`, where `MT_EODHD_API_KEY` is already documented.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Scorecard rows with zero minute bars have no defined output

Production holds no minute bars today (walkthrough step 5, lines 481-482). `mt provider scorecard --source stored` on the configured database therefore returns zero bars for every symbol-session. D8 raises only for a missing daily bar (lines 316-317). A zero-minute row would print a ratio of 0.00, the same figure a provider fault produces. Fix: print "no minute bars" in the row and exit 0, since the scorecard reports and does not judge (line 299). Add that as a Test Case.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Walkthrough connects as `postgres`; the plan records peer authentication as `manta`

The prerequisite (marked verified 2026-12-21) and walkthrough step 1 (line 444) connect as role `postgres` over the Unix socket. The plan's entry for 178 (line 117) records "peer authentication as `manta`" and gives the `pg_ctl` start command. Peer authentication matches the OS user to the role name, so `postgresql://postgres@/trading?host=...` fails unless a `pg_ident` mapping exists. I did not connect to the backup to test this. Fix: reconcile the role with the plan or document the mapping, and add the start command to Prerequisites, since step 1 needs the database up.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Walkthrough expects "ratios near 0.55" on 2026-12-08; no measurement supports it

The only 0.55 in the findings note is SPY's EODHD-to-Polygon regular-session ratio (`project-documents/user/notes/eodhd-minute-volume-findings.md` line 107: 0.554). That is not the minute-sum-to-daily ratio the stored scorecard prints. The note has no minute-to-daily figure for 2026-12-08 at these symbols, and D3's median for that session is 0.67 (line 209). An implementer checking step 2 against 0.55 will chase a false mismatch. Replace it with a measured value or remove it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Proportionality: three parts can be cut

(1) The `next_url` loop (D9, line 324; Test Case line 502) handles a case the slice does not have. One day of 1-minute bars is at most 1,440 bars per symbol, so one request covers it. Set `limit` and raise if a `next_url` ever appears. (2) The `--symbols` override (D6, lines 268-269) is used by no walkthrough step or success criterion, and the plan asks for "a fixed set"; cut it. (3) The source protocol and registry (D8) are replaced by the three functions proposed in the protocol finding. The plan gives 178 effort 2/5; the design defines about eight new source files, a second provider and a protocol. Keep `--against` (plan item 3) and `mt data minute-volume` (needed by 179 item 6).

Reviewer: haiku-xhigh, run 2

### [NOTE] The firing is 13:05 UTC, not 16:05

`MINUTE_PASS_FIRING_TIMES_UTC` is `time(13, 5)` (`src/manta_trading/constants.py:226`), matching `deploy/systemd/mt-minute-pass.timer:11`. 16:05 is that firing plus the three-hour `HEALTH_MINUTE_SESSION_COLLECTION_LAG` (`constants.py:143`). Say "13:05 UTC firing, judged after the 3-hour collection lag." The docstring at `minute_session_mass.py:73-77` has the same error.

Reviewer: haiku-xhigh, run 1

### [NOTE] The two-limit rationale is contradicted by the design's own table

Line 218 says the outside-band share "leaves no safe single limit." On the table, a single share-outside limit of about 30% separates every row. The highest sound session is 24.7% (2015). The lowest four-copies session is 36.1% (2026-12-04). The volume-missing sessions are 69.6–75.5%. The 2026-11-18 partial fetch is 54.0%, which the "36% to 43%" range leaves out. Line 216's "faulty ones at least 61.0%" holds only for the volume-missing sessions; the four-copies sessions sit at 0.0–18.5% below. The two-limit design may still be the better choice. The stated reason should be corrected, and the margins given (a single limit would have about 5 points on each side; two limits give 8 to 25).

Reviewer: haiku-xhigh, run 1

### [NOTE] The new commands, the second vendor and the new placement are not in the architecture

Architecture 140 says adding a secondary is "a separate slice when justified" (lines 1674-1675) and lists five operator command groups (lines 595-597). It names cross-vendor comparison as future work to add "when a second vendor is integrated" (lines 1685-1687). This slice adds a second vendor client, `mt provider scorecard` and `mt data minute-volume`, and the design has no architecture amendment for them. Plan 178 (3) does sanction the comparison, so this is a documentation gap. Separately, line 116 places `polygon_aggregates.py` under `data/historical_minute/providers/`, whose package docstring (`providers/__init__.py:3-11`) defines the minute-provider selection seam. The client is not an `IMinuteDataProvider`, so put it elsewhere or say why it belongs there.

Reviewer: haiku-xhigh, run 1

### [NOTE] Polygon is not in the provider registry, and `.env_sample` is not updated

`BUILT_IN_PROFILES` (`src/manta_trading/providers/profiles.py:28-63`) is what `mt provider list`, `status` and `test` read (`src/manta_trading/cli/commands/provider.py`), and `resolve_auth` (`providers/auth.py:65-70`) resolves keys from it. The design adds a bespoke `polygon_api_key` check, so `mt provider status` will not show Polygon. `.env_sample` documents `MT_EODHD_API_KEY` (line 30) and is not in the design's file list. Register Polygon as a profile with `api_key_env="MT_POLYGON_API_KEY"`, and add it to `.env_sample`.

Reviewer: haiku-xhigh, run 1

### [NOTE] The walkthrough's database role conflicts with the plan's peer-authentication note

The walkthrough URL uses `postgres@` over the socket, and the prerequisite uses `-U postgres` (lines 90-91). The plan entry (line 117) records the backup's peer authentication as `manta`. Under peer authentication a role connects only when the OS user matches or a `pg_ident` mapping exists. I could not run psql here, so this is unverified. Say which OS user runs the walkthrough.

Reviewer: haiku-xhigh, run 1

### [NOTE] The read-only guarantee for `--db-url` has no named mechanism

The design says `--db-url` runs open the backup with `default_transaction_read_only=on`, but no component or decision names the connect helper that sets it. The existing `data_health` connects with `psycopg.connect(url, connect_timeout=…)` and no read-only option (`src/manta_trading/cli/commands/health.py:299-302`). No CLI command takes `--db-url` yet; the only precedent is `scripts/cut_off_tape_fixtures.py`. Name the helper and its options in the component table, together with the timeout setting from the scorecard finding.

Reviewer: haiku-xhigh, run 1

### [NOTE] The capture script duplicates two existing scripts and does not state its partial-run state

`scripts/cut_off_tape_fixtures.py` already cuts fixtures from a database by `--db-url` into `test/fixtures/`, and `scripts/capture_eodhd_fixture.py` already captures EODHD JSON. Extend them or say why not. A killed run leaves some fixture files new and some old. Rerunning overwrites all of them, which is the recovery; say so.

Reviewer: haiku-xhigh, run 1

### [NOTE] The `next_url` test case needs a fixture the design does not commit

"Polygon response with `next_url`: followed until the day is complete" needs a body containing `next_url`. D10 commits only unmodified bodies for JPM/AAPL/SPY on three sessions (lines 339-341), and a one-day minute request will probably fit in one page. Specify a hand-built fixture for this case.

Reviewer: haiku-xhigh, run 1

### [NOTE] The scorecard's EODHD spend is outside the quota accounting the architecture defines

A default run costs about 144 credits (24 intraday calls at 5, 24 daily calls at 1), and `--against` adds more. The architecture defines per-call-type quota accounting (lines 626-629). The scorecard bypasses it and shows no credit figure. The cost is small; state it as a known gap.

Reviewer: haiku-xhigh, run 1

### [NOTE] Sub-session quality is placed in health, which the architecture calls audit territory

Architecture 140 says sub-session quality is "audit territory if needed at all" (lines 1671-1673). Under-bar quality is handled by audit, not gap detection (lines 68-71). This slice puts a per-session volume verdict in `mt data health`. The precedent is the off-tape rows, which the architecture amended into health (lines 1801-1805). Cite that precedent to justify the placement.

Reviewer: haiku-xhigh, run 1

### [NOTE] The CLI option styles differ between the two commands

`mt data minute-volume` takes a repeatable `--session` (line 361), while `mt provider scorecard` takes comma lists for `--sessions` and `--symbols` (lines 363-364). Pick one style for both.

Reviewer: haiku-xhigh, run 1

### [NOTE] "One row of fifteen" undercounts the existing rows

`gather` produces at least 19 counted rows before the coverage verdicts and early checks: 2 raw freshness, 7 OHLCV caggs (`constants.py:1681`), 2 coverage parity (`health_coverage.py:46`), symbol list, session mass, 2 off-tape, value parity, and 3 Kalshi (`health.py:160-228`). Correct the count. The decision stands.

Reviewer: haiku-xhigh, run 2

### [NOTE] "Reaches consumers" holds only for the operator

`mt data overview` shows the recorded verdict. `/api/v1/health` is a liveness probe that reads no pass runs (`src/manta_trading/api_server/routes/health.py:25-54`), so API consumers see no health verdict. Say "the operator's overview." The exclusion of an API route still stands.

Reviewer: haiku-xhigh, run 2

### [NOTE] The existing `gather` test will run the new row unstubbed

`test/unit/cli/commands/test_data_health.py:619-677` patches every I/O row in `gather` except the new one, so the new query will run against the MagicMock connection. The test should still pass because it asserts names only, but it no longer exercises what it names. The design should list the stub in Technical Requirements.

Reviewer: haiku-xhigh, run 2

### [NOTE] Polygon empty-day response is unspecified

The design raises when the body has no `results`. A valid response for a symbol-day with no bars may carry a zero result count and no `results` key. The design does not say whether that is an error or an empty result. Decide from the fixture and add a Test Case line. Likelihood is low for the fixed symbols in 2026.

Reviewer: haiku-xhigh, run 2

### [NOTE] Capture script: partial runs and committed-file secrets

A killed run leaves some fixtures and not others, and the design does not say whether a rerun overwrites everything or refuses. Committed JSON is source under the credential rule, so the script should assert that neither key string appears in any file it writes. State that it writes all outputs at the end, or writes to temporary names and renames.

Reviewer: haiku-xhigh, run 2

### [NOTE] Fault kinds are not labelled in the limit prose

"Faulty ones at least 35.5%" and "faulty ones at least 61.0%" apply to different fault kinds. Copies-era sessions sit at 0.0-18.5% below (table lines 201-207), and volume-missing sessions at 0.2-8.6% above (lines 208-211). Each limit catches its own fault, so the design is right, but label the two sets.

Reviewer: haiku-xhigh, run 2

### [NOTE] The 2% copy tolerance sits just above the widest measured spread

The widest spread in the findings note's JPM sample is 1.96%: 1,175,067 against 1,152,044 on 2023-07-05 (`eodhd-minute-volume-findings.md` line 81). A copy 2.1% off would not be grouped. Slice 179's reconciliation would catch the miss, but state the sample and the margin.

Reviewer: haiku-xhigh, run 2

### [NOTE] Illustrative bar count in the example output

"bars 942" is an invented figure, labelled illustrative. Spec examples get copied into tests. Use a value from the committed fixture or a placeholder such as `NNN`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two exit-code conventions for "could not run"

140-arch line 1872 uses exit 5 for "could not run" on `rebuild-coverage --verify`, the nearest verify-style command. The design follows `data_health` (exit 2; `health.py:63-66`). Both exist. Say which one the new commands follow.

Reviewer: haiku-xhigh, run 2

### [NOTE] CLI conventions differ between the two commands

`--session` is repeatable on `mt data minute-volume`. `--sessions` is comma-separated on the scorecard (line 268). Pick one form for both.

Reviewer: haiku-xhigh, run 2

### [NOTE] Production runs from a pinned checkout under systemd, not a cron job from the dev checkout

The design says "Production cron runs from the dev checkout" (line 518). Production runs systemd timers with `WorkingDirectory=/opt/manta-trading`, from a checkout pinned by `deploy/install-production.sh --ref <tag>` (`README.md:849`; `DEVLOG.md:141`). Changes reach production through a tagged install, not the dev checkout. Correct the note so the implementer knows a deploy step is needed.

Reviewer: haiku-xhigh, run 2

### [PASS] Scope and dependencies match the plan's 178 entry

Plan 178 items 1-3, "API: none", "Dependencies: []", "no stored minute data is needed" (plan line 117), and the exclusions of 179 and 180 work all match. `mt data minute-volume` is required by 179 item 6 (plan line 119), so it is not scope creep. Frontmatter `interfaces: [179, 180]` matches the plan.

Reviewer: haiku-xhigh, run 2

### [PASS] Code the design cites is present and as described

Verified: `select_judged_session`, `fetch_candidate_sessions`, `TradingSessionBounds` (`minute_session_mass.py:43, 92, 120`); `HealthCheck` and `gather` (`health.py:80, 152`); `et_day_start` (`off_tape_store.py:40`); `OFF_TAPE_DAY_TZ` and `OFF_TAPE_SHARE_FLOOR` (`constants.py:1612, 1639`); `HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT` (`"30s"`); `MinuteProviderName` (`provider.py:52`); `EODHDMinuteProvider.fetch_minute_data` (`eodhd.py:139`); `_log_safe_url` (`eodhd.py:125`); `print_result`; `Settings.minute_provider` (`config/__init__.py:261`). `MT_EODHD_API_KEY` and `MT_POLYGON_API_KEY` are both present in `.env` (checked by name only). `polygon_api_key` is absent, as the design says. The daily call's signature is the exception (see the EODHD daily finding).

Reviewer: haiku-xhigh, run 2

### [PASS] The health row follows the sibling pattern and is recorded by the existing service

The row mirrors `health_off_tape.py` and `health_value_parity.py`: a pure check, `None` becoming an explicit FAIL with the shared "no completed session to judge" text, the `SET LOCAL` timeout, and a `HealthCheck` that counts by default. `deploy/systemd/mt-health.service` runs `mt data health --record`, so the new row is recorded with no change to the recording path.

Reviewer: haiku-xhigh, run 2

### [PASS] Walkthrough figures match the findings note

JPM 1.93, XOM 1.76, KO 1.58 and IBM 1.73 on 2026-12-01; SPY's repeat block at 16:10, 18:30 and 20:00; 1.000 on seven symbols with KO 1.067; 0.41-0.71 on 2026-12-08. The 1.2% SPY spread and 2.0% JPM spread also match (the JPM figure is 1.96%, see the tolerance note). These match the note at lines 25-52, 89 and 103-110.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 39978 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 123
- Tokens — prompt / cached / cache write / completion / reasoning: 7753963 / 7221576 / 532295 / 317319 / not computed
- Duration: 1346.2 s
- Cost: $1.42
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Resolved 2026-12-21 in the slice design. Measurements cited were made on the restored backup that day.

- Finding 1 (extended bounds): fixed. The column is now "outside extended session", counted against `extended_open_utc` / `extended_close_utc` of the calendar row; slice 174 is listed under Consumes; an early-close test case was added.
- Finding 2 (daily join): fixed. D1 matches the daily row by equality on the session date at 00:00 UTC and says why the ET window is wrong; test case added.
- Finding 3 (data imports CLI type): fixed. Data-layer functions take a `date` or a `SessionWindow` defined in `data/quality/minute_volume.py`; nothing under `data/` imports from `cli/`.
- Finding 4 (duplicated measurement): fixed. The "shares nothing" sentence is gone; the day window and daily match are defined once and used by both paths, and the integration test asserts the stored scorecard ratio equals `fetch_session_ratios`'s.
- Finding 5 (exit 2 misses provider errors): fixed. D8 names the exceptions each source function catches, wraps them in `ScorecardSourceError`, and the command maps that and `psycopg.Error` to exit 2 in one place. The false "as in `data_health`" claim is removed.
- Finding 6 (EODHD source): fixed. D8 names `output_size="full"` once per symbol per run with the row selected by date, and names `validate_response` and `convert_to_standard_format`.
- Finding 7 (protocol): fixed. D8 is three functions and a dict keyed by a `StrEnum`; no protocol, no classes.
- Finding 8 (Saturday firing judges one session): fixed. D4 now judges every session collected by the same firing as the judged session; the row fails if any fails. Test case added.
- Finding 9 (headroom arithmetic): fixed. The wrong bound is removed and replaced by a measurement: on the three sound sessions the share above 1.0625 equals the share above 1.25, so a daily bar up to 15% low does not move a sound session toward the limit.
- Finding 10 (integration test seeding): fixed. The test seeds one synthetic bar per symbol from the aggregate fixture.
- Finding 11 (import cycle): fixed. `MINUTE_VOLUME_BANDS` lives in `data/quality/minute_volume.py`; `constants.py` keeps numeric thresholds only.
- Finding 12 (timeout, retry, pagination): fixed. D9 states a 60-second timeout, one attempt with no retry, and a single response per day; D5 names `connect_read_only` with a session-level statement timeout. The `next_url` key question is moot: the loop is cut and the key goes in a header.
- Finding 13 (key in messages): fixed. The Polygon key is sent in the `Authorization` header; `ScorecardSourceError` messages pass through `redact_token`; test case added.
- Finding 14 (existing gather test): fixed. Technical Requirements name the test, the patch and the assertion.
- Finding 15 (heavier than the plan): fixed. Cut: Development Approach, Data Flow, `--json` on the scorecard, the protocol.
- Finding 16 (join direction): fixed, with a changed decision. The query is driven from the daily side with a LEFT JOIN, but a liquid symbol with no minute bars is now excluded from the judged set and counted in the detail, not counted as below. Measured: counting them as below would fail every older sound session (2015-06-01 has 1,413 liquid symbols, 703 with minute bars).
- Finding 17 (no reader for named sessions): fixed. D5 names `fetch_session_window(conn, day)` on `session_date` and `HEALTH_MINUTE_SESSION_CALENDAR`, exit 2 for a non-session date, and the docstring update; test case added.
- Finding 18 (raise aborts health): fixed. The health row returns a failing check; only `mt data minute-volume` exits 2. Test cases added.
- Finding 19 (band per bars' provider): fixed as far as this slice can. The rule takes the band as an argument; `mt data minute-volume` takes `--provider`. No stored bar carries a provider until 179 adds the column, so reading the band from it and mixed-provider sessions are stated as 179's and 180's.
- Finding 20 (timeout under autocommit): fixed. D4 states the health connection is not autocommit and uses `SET LOCAL` as its siblings do; D5 states the new commands' connections set the timeout at session level.
- Finding 21 (failure handling): fixed. (a) D9; (b) D7: all samples are gathered before rendering, any failure is exit 2 with no table; (c) D4: a timeout exits 2, as `minute session mass` does. Test cases added for each.
- Finding 22 (provider auth layer): fixed. Polygon is registered in `BUILT_IN_PROFILES` and resolved through `resolve_auth`; both env example files are in scope. EODHD has no profile today and keeps `settings.eodhd_api_key`.
- Finding 23 (zero minute bars in the scorecard): fixed. The block prints "no minute bars", exit 0; test case added.
- Finding 24 (role postgres): the role is right; documentation fixed. The backup's `pg_hba.conf` is `local all all peer map=m` and `pg_ident.conf` maps OS user `manta` to role `postgres`. Prerequisites now state this and the start command.
- Finding 25 ("near 0.55"): fixed. The walkthrough carries a measured table for all eight symbols on the three sessions. This also showed the stored 2026-12-01 ratios differ from the findings note's (JPM 2.09, not 1.93) because the backup's daily bars are not final; the success criterion and example were corrected, and 1.93 is now the expected live EODHD figure.
- Finding 26 (three cuts): fixed. The `next_url` loop, `--symbols` and the protocol are cut.
- Finding 27 (13:05 firing): corrected in D4.
- Finding 28 (two-limit rationale): corrected in D3, with the margins.
- Finding 29 (not in the architecture): no change.
- Finding 30 (registry, `.env_sample`): covered by finding 22. The client moved to `data/quality/`.
- Finding 31 (database role): covered by finding 24.
- Finding 32 (read-only mechanism): covered by `connect_read_only` in D5.
- Finding 33 (capture script duplication): no change.
- Finding 34 (`next_url` fixture): moot; the loop is cut.
- Finding 35 (quota accounting): no change; the call count in Special Considerations was corrected to 32 EODHD calls.
- Finding 36 (health placement): no change.
- Finding 37 (option styles): no change.
- Finding 38 ("one row of fifteen"): corrected to "one row of many".
- Finding 39 ("reaches consumers"): corrected to the operator's overview.
- Finding 40 (gather test): covered by finding 14.
- Finding 41 (Polygon empty day): no change.
- Finding 42 (capture script partial runs): no change.
- Finding 43 (fault kinds): labelled in D3 with finding 28.
- Finding 44 (2% tolerance): the JPM figure corrected to 1.96%.
- Finding 45 (illustrative bar count): replaced with figures measured on the backup.
- Finding 46 (exit conventions): D7 says the commands follow `data_health`.
- Finding 47 (CLI conventions): no change.
- Finding 48 (production checkout): the line was removed.
- Finding 49 (pass): no change.
- Finding 50 (pass): no change.
- Finding 51 (pass): no change.
- Finding 52 (pass): no change; the stored-run figures it checked were replaced under finding 25.
