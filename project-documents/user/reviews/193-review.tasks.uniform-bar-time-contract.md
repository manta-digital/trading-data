---
docType: review
layer: project
reviewType: tasks
slice: uniform-bar-time-contract
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: f193730c65f5dd176d10ef98e74c771c6f92efd1
reviewedBlob: d85f664f58b23a9fef869c2a6d0cc7feb778c73d
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md"
    chars: 31225
    sha256: 650c35b32f5598d5c080e470896da548cae68d9ca435633e505d7c259c56a53d
    whole: true
  - key: against
    path: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md"
    chars: 31217
    sha256: 65baa42314e2c5f74821899ddc0b04513e76142ee4d7b681d23acc214a3650df
    whole: true
filesRead:
  - "src/manta_trading/market/calendar_days.py"
  - "src/manta_trading/data/base/symbol_calendar.py"
  - "src/manta_trading/market/session_phases.py"
  - "src/manta_trading/market/session_bars_sql.py"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/api_server/models/futures.py"
  - "src/manta_trading/api_server/models/futures_tick_bars.py"
  - "src/manta_trading/api_server/models/kalshi_timeseries.py"
  - "test/unit/api_server/test_futures_models.py"
  - "src/manta_trading/api_server/routes/bars.py"
  - "src/manta_trading/api_server/models/session_responses.py"
  - "test/unit/api_server/test_bars.py"
  - "test/unit/api_server/test_query_canceled.py"
  - "test/unit/api_server/test_kalshi_models.py"
  - "test/unit/api_server/test_futures_tick_bar_models.py"
  - "src/manta_trading/market/schema/eligible_rollups_sql.py"
  - "src/manta_trading/constants.py"
  - "test/unit/data/quality/test_off_tape.py"
  - "test/integration/test_session_bars.py"
  - "test/integration/api_server/test_bars_session.py"
  - "test/integration/api_server/test_calendars.py"
  - "src/manta_trading/api_server/routes/futures_time_bars.py"
  - "src/manta_trading/data/tick/time_bar_source.py"
  - "src/manta_trading/data/tick/bar_reads.py"
  - ".github/workflows/ci.yml"
  - "scripts/dump_openapi.py"
  - "src/manta_trading/cli/commands/serve.py"
  - "src/manta_trading/data/adjustment/_adjusted.py"
  - "test/load/test_187_api_nfr.py"
  - "test/load/conftest.py"
  - "src/manta_trading/market/timescale_minute_db.py"
  - "test/unit/api_server/test_app.py"
  - "test/integration/test_api_docs_examples.py"
  - "test/unit/scripts/test_purchase_accounting.py"
  - "src/manta_trading/data/tick/tick_reads.py"
  - "test/conftest.py"
  - "test/unit/api_server/test_kalshi_timeseries.py"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "test/load/test_188_kalshi_api_nfr.py"
  - "test/load/test_309_time_bars_nfr.py"
  - "test/integration/api_server/test_futures_time_bars.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
searches:
  - "list_files {scripts/*.py,test/unit/scripts/*.py,test/load/*.py,src/manta_trading/market/*.py,src/manta_trading/api_server/models/*.py,src/manta_trading/api_server/routes/*.py,src/manta_trading/data/base/symbol_calendar.py,src/manta_trading/constants.py,docs/api/*} in ."
  - "grep ^(def |class |[A-Z_]+ = ) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/session_phases.py"
  - "grep _has_extended_hours|def session_span|holidays_seeded_through|def session_bounds|def has_extended_hours|MissingExtendedBoundsError in /home/manta/source/repos/manta/trading-data"
  - "grep def eligible_ohlcv_select|def without_unevaluated_flag|def get_session_bars|test_eligible_session_statement_ends_with_the_flag_and_raw_has_none|test_bars_equal_the_eligible_minutes_they_cover|def assign_span|def read_session_bars in /home/manta/source/repos/manta/trading-data"
  - "grep def parse_bar_size|width_ns|def ts_text|class TickWindow|close_ns:|def scan_params|class GetPlan|segments:|def cell_value|BAR_COLUMNS *=|TICK_BAR_COLUMNS *=|CANDLE_COLUMNS *= in /home/manta/source/repos/manta/trading-data/src"
  - "grep test_row_order_is_the_record_field_order|test_bar_fields_are_the_read_columns_in_order|test_no_integer_on_the_wire_reaches_2_to_the_53|test_nested_field_set_is_exactly_what_candle_columns_describes|CandleRecord\\.from_row|FuturesTickBarRecord\\.from_row|FuturesBarRecord|BarRecord\\(|from_dataframe|test\u2026 in /home/manta/source/repos/manta/trading-data/test"
  - "list_files {test/integration/test_session_bars.py,test/integration/test_kalshi_candle_periods.py,test/integration/test_calendars.py,test/integration/test_api_docs_examples.py,test/integration/test_adjustment_local_date.py,test/integration/test_kalshi_candle_periods.py,test/integration/api_server/test_futures_t\u2026 in ."
  - "grep def dense_minute_db|def prod_shaped_db|def session_migrated_db|def migrated_db|def module_migrated_db|def ticks_only|MT_RUN_LOAD_TESTS in /home/manta/source/repos/manta/trading-data/test"
  - "grep ^\\s*(def |class |async def )|checkout|connection|pool|\\.execute|fetch|from_dataframe|_probe|stub in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_bars.py"
  - "grep GRANULARITY_BAR_MINUTES|^class Granularity|API_MAX_BARS_PER_REQUEST *=|CAGG_BASE_GRANULARITY *[:=]|GRANULARITY_SOURCE *[:=]|MINUTE_GRAINS *= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep GRANULARITY_BAR_MINUTES|Granularity\\b|_has_extended_hours|SESSION_BAR_COLUMNS|session_bars_sql|read_session_bars|get_session_bars|assign\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep GRANULARITY_BAR_MINUTES|for .* in Granularity|set\\(Granularity|list\\(Granularity|Granularity\\) in /home/manta/source/repos/manta/trading-data/test/unit/test_constants.py"
  - "grep _has_extended_hours|patch\\( in /home/manta/source/repos/manta/trading-data/test/unit/market/test_calendar_days.py"
  - "grep bars|tick-bars|FuturesBars|from_plan|FIELDS|def test_|ticks_only|session_migrated_db|module_migrated_db|migrated_db in /home/manta/source/repos/manta/trading-data/test/integration/api_server/test_calendars.py"
  - "grep FIELDS|format=msgpack|def test_|ticks_only in /home/manta/source/repos/manta/trading-data/test/integration/api_server/test_futures_tick_bars.py"
  - "grep --check|def main\\(|Captured|2000|2_000|\"serve\"|def serve|--port|--host in /home/manta/source/repos/manta/trading-data"
  - "list_files .github/workflows/*.{yml,yaml} in ."
  - "grep MT_RUN_LOAD_TESTS|test/load|pytest.*load|run_tests.py load in /home/manta/source/repos/manta/trading-data"
  - "grep env_file|pytest|test/load|load in /home/manta/source/repos/manta/trading-data"
  - "grep ^#{1,4} |36%|14\u201336|14-36|Closing volume|close-stamp|close stamp|stub|11\\.58|msgpack.*%|saves|savings|Captured in /home/manta/source/repos/manta/trading-data/docs/api/reference.md"
  - "grep ^#{1,4} |14\u201336|14-36|36%|Closing volume|closing volume|capabilit|saves|bars|candles in /home/manta/source/repos/manta/trading-data/docs/api/agents.md"
  - "grep env_file in /home/manta/source/repos/manta/trading-data/src"
  - "grep 11\\.58|derived|period_start|closing_print|session-bars|session bars|msgpack|slice 193|193 in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture"
  - "grep Captured|saves|% in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-arch.data-serving.md"
  - "grep def minutes|def test_.*msgpack|msgpack|def _max_span_days|def test_ceiling_bars|def test_.*ceiling|DENSE_SYMBOL =|def symbol_name|def dense_minute_db|_seed_dense\\(|def _seed_dense in /home/manta/source/repos/manta/trading-data/test"
  - "grep FuturesBarsResponse|FuturesBarRecord|FuturesTickBarRecord|TICK_BAR_COLUMNS|tick_bar_reads import|CandleRecord|CandlesResponse|BarsResponse|SessionBarRecord|read_session_bars|get_session_bars|symbol_calendar in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def test_.*msgpack|def minutes|def _minutes|format=msgpack|msgpack in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_kalshi_timeseries.py"
  - "grep def minutes|def _minutes|@pytest.fixture|def test_ in /home/manta/source/repos/manta/trading-data/test/integration/test_kalshi_candle_periods.py"
  - "grep api/v1/bars|/bars/|BarRecord|SessionBarRecord|from_dataframe|\"timestamp\",|\\\"closing_print\\\"|set\\(bar|keys\\(\\) == in /home/manta/source/repos/manta/trading-data/test"
  - "grep api/v1/bars|set\\(|== \\{|keys|closing|from_dataframe|get_minute_data|MagicMock\\(spec|pool\\.connection|cursor|fetchall|fetchone in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_app.py"
  - "grep set\\(|== \\{|keys|\\[\"timestamp\"\\]|volume|api/v1/bars|def test_ in /home/manta/source/repos/manta/trading-data/test/integration/api_server/test_bars_prints.py"
  - "grep api/v1/bars|set\\(|== \\{|keys|bars|def test_ in /home/manta/source/repos/manta/trading-data/test/integration/test_off_tape_sweep.py"
  - "grep get_minute_data\\.return_value|get_minute_data\\.side_effect|get_daily_data\\.return_value|get_session_bars\\.return_value in /home/manta/source/repos/manta/trading-data/test"
  - "grep ^def |^async def |CAPTURE_DATE|Captured|assert .*keys|set\\(|match_keys|shape|CAPTURE|today|date\\.today|max_age|stale in /home/manta/source/repos/manta/trading-data/test/integration/test_api_docs_examples.py"
  - "grep \"BarRecord\": \\{|\"SessionBarRecord\": \\{|\"CandleRecord\": \\{|\"FuturesBarRecord\": \\{ in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep bars|candlestick|futures|timestamp|volume in /home/manta/source/repos/manta/trading-data/test/integration/test_api_docs_examples.py"
  - "grep gzip|GZip|Content-Encoding|content-encoding in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep SESSION_BAR_COLUMNS|session_bars_sql|_frame\\(|read_session_bars|get_session_bars|assign\\b in /home/manta/source/repos/manta/trading-data/test/unit"
  - "list_files test/integration/{market,data/tick,tick_support,data/adjustment}/**/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep symbol_calendar|UnknownSymbolError|session_bounds|calendar_days|_has_extended_hours|get_session_bars|bar_periods in /home/manta/source/repos/manta/trading-data/test/integration"
  - "grep symbol_calendar|UnknownSymbolError|session_bounds|calendar_days|_has_extended_hours|get_session_bars|session_span in /home/manta/source/repos/manta/trading-data/test/integration"
  - "grep \"--csv\"|\"--json\"|\"--product\"|\"--start\"|\"--end\"|def get\\(|ENV_FILE *=|ticks_per_bar|\"ticks\" in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files test/**/test_cutover_267.py in /home/manta/source/repos/manta/trading-data"
  - "grep def _apply_schema|def ephemeral_db|def migrated_db|upgrade|alembic|migrat|trading_sessions|calendar in /home/manta/source/repos/manta/trading-data/test/load/conftest.py"
  - "grep description|docstring|__doc__|slice \\d|decision|D\\d+\\b in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_openapi_operations_schema.py"
  - "grep description|docstring|__doc__|slice \\d|decision|must have|every field in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_api_docs.py"
  - "grep end_period_ts|open_time.*close_time|\"period_end\"|\"partial\"|== \\{\"open_time\"|set\\(bar|set\\(candle|candlesticks\\\"\\]\\[0\\]|bars\\\"\\]\\[0\\] in /home/manta/source/repos/manta/trading-data/test"
  - "grep set\\(|== \\{|keys|candlesticks\\\"\\]|\\[0\\]\\.keys|\\.keys\\(\\) in /home/manta/source/repos/manta/trading-data/test/integration/test_kalshi_serving.py"
  - "grep set\\(|== \\{|keys\\(\\)|candlesticks\\\"\\]\\[0\\]|candlesticks\\\"\\]|api/v1 in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_kalshi_timeseries.py"
  - "list_files {scripts/dump_openapi.py,scripts/check_api_docs.py,scripts/check_openapi_additive.py,test/unit/scripts/*.py,test/load/*.py,test/integration/test_kalshi_candle_periods.py,test/unit/data/quality/test_off_tape.py,test/integration/test_session_bars.py,test/integration/test_adjustment_local_date.py,test/\u2026 in ."
  - "list_files {src/manta_trading/market/*.py,src/manta_trading/data/base/symbol_calendar.py,src/manta_trading/constants.py,src/manta_trading/api_server/routes/bars.py,src/manta_trading/api_server/models/*.py,src/manta_trading/api_server/app.py} in ."
  - "grep API_MAX_BARS_PER_REQUEST|DENSE_BARS_PER_DAY|DENSE_START|_BARS_BOUND_S|def test_|MT_RUN_LOAD_TESTS|def dense_minute_db in test/load"
  - "grep GZip|gzip|Content-Length|content-length in src/manta_trading/api_server"
  - "grep MT_RUN_LOAD_TESTS|test/load|run_tests.py load in .github"
  - "grep API_MAX_BARS_PER_REQUEST\\s*=|class Granularity|GRANULARITY_BAR_MINUTES|class PrintMode in src/manta_trading/constants.py"
  - "list_files {.github/**,.gitlab-ci.yml,.circleci/**,Makefile,.pre-commit-config.yaml,scripts/run_tests.py,scripts/check_api_docs.py,.gitignore} in ."
  - "grep load|MT_RUN_LOAD in scripts/run_tests.py"
  - "grep def _max_span_days|INTRADAY_MINUTES_PER_TRADING_DAY\\s*[:=]|BARS_PER_TRADING_DAY in src"
  - "grep pytest|run_tests|mypy|ruff|load in .github/workflows/ci.yml"
  - "grep class CandleRecord|def from_row|def build|period|end_period_ts in src/manta_trading/api_server/models/kalshi_timeseries.py"
  - "grep def test_nested_field_set|def test_|from_row\\(|CANDLE_COLUMNS in test/unit/api_server/test_kalshi_models.py"
  - "grep class FuturesTickBarRecord|def from_row|TICK_BAR_COLUMNS|open_time|close_time in src/manta_trading/api_server/models/futures_tick_bars.py"
  - "grep def test_row_order|def test_ in test/unit/api_server/test_futures_tick_bar_models.py"
  - "grep class FuturesBarRecord|def from_plan|BAR_COLUMNS|parse_bar_size|width_ns|ts_text|segments|close_ns|def |granularity in src/manta_trading/api_server/models/futures.py"
  - "grep def test_bar_fields_are_the_read_columns_in_order|def test_no_integer_on_the_wire|TickWindow|def test_|from_plan in test/unit/api_server/test_futures_models.py"
  - "grep def scan_params|close_ns|segments\\s*[:=]|class TickWindow|class GetPlan|def served_plan|def time_bar_source in src/manta_trading"
  - "grep def test_|BAR_COLUMNS|from_plan|TickWindow|segments= in test/unit/api_server/test_futures_models.py"
  - "grep clip\\(|scan_params\\(|from_plan\\(|served_plan\\( in src/manta_trading"
  - "grep clip|from_plan|served_plan|limit|def |bounds|ticks_per_bar|Depends|router\\.(get|post) in src/manta_trading/api_server/routes/futures_time_bars.py"
  - "grep def |clip\\( in src/manta_trading/api_server/futures_read.py"
  - "grep def assign|def session_bounds|class SessionMode|EXTENDED|MissingExtendedBoundsError|def session_span|holidays_seeded_through|_has_extended_hours|def has_extended_hours|def symbol_calendar|class UnknownSymbolError|class SymbolCalendar in src/manta_trading"
  - "grep def adjusted\\b|def adjusted\\(|columns|return |\\.copy\\(|DataFrame\\(|PRICES|volume in src/manta_trading/data/adjustment/_adjusted.py"
  - "grep SESSION_BAR_COLUMNS|unevaluated|def session_bars_sql|LEAST|GROUP BY|phase_end|phase_start|volume|\\)\\s*AS|unevaluated\\b in src/manta_trading/market/session_bars_sql.py"
  - "grep def without_unevaluated_flag|def test_eligible_session_statement|unevaluated|\\[:-1\\]|-1\\] in src/manta_trading/data/quality/off_tape.py"
  - "grep limit|symbol_calendar|ValueError|QueryCanceled|db_pool|def |adjusted|session|prints|from_dataframe|HTTPException|404|status_code in src/manta_trading/api_server/routes/bars.py"
  - "grep ValueError|QueryCanceled|OperationalError|UnknownSymbolError|OutOfHorizonError|MissingExtendedBoundsError|exception_handler|504|logger.exception|status_code=500 in src/manta_trading/api_server/app.py"
  - "grep def test_cagg_granularity_checks_out|def test_non_empty_response_checkout_count|def test_app|def _stub|class _Stub|class .*Conn|checkout|pool|def test_ in test/unit/api_server/test_bars.py"
  - "grep def test_cancelled_bars_probe|def test_|execute|fetchall|return_value|def _ in test/unit/api_server/test_query_canceled.py"
  - "grep def test_eligible_session_statement|def test_bars_equal_the_eligible|def test_.*two_time|def test_.*zone|def test_default_response_unchanged|def test_.*prints|def _oracle|def _expected|assign\\(|prints= in test"
  - "grep _has_extended_hours|has_extended_hours in test"
  - "grep Session bars|session_responses|default bars|pay for|extra keys|session_date|phase in src/manta_trading/api_server/models/session_responses.py"
  - "grep def ticks_only|def minutes|def test_|FIELDS\\s*=|format=msgpack|msgpack in test/integration"
  - "grep ^#{1,4} |\\*Captured|~36%|14\u201336%|14-36%|36%|Closing volume|11\\.58|slice 186|both paths|msgpack.*sav|sav.*msgpack in docs/api"
  - "grep 11\\.58|slice 186|both paths return|msgpack|saving|saves|closing_print|sentence|candle in project-documents/user/architecture/180-arch.data-serving.md"
  - "grep 6\\.6|6\\.9|\u00a76|#66|#69|stub|short|close-stamp|close stamp|16:00|seeded|field table|bar fields|Bar fields|## 6\\.|### 6\\.1  in docs/api/reference.md"
  - "grep ^### |bars|candles|candlestick in docs/api/agents.md"
  - "grep --check|def main|argv|add_argument|sys.exit|return 0|return 1 in scripts/dump_openapi.py"
  - "grep --check|def main|argv in scripts/check_api_docs.py"
  - "grep importlib|spec_from_file_location|import_module|sys.path|_SCRIPT|SCRIPTS|purchase_accounting in test/unit/scripts/test_purchase_accounting.py"
  - "grep \\[project\\.scripts\\]|^mt\\s*=|manta_trading\\.cli in pyproject.toml"
  - "grep --csv|--json|--product|def tick_get|\"get\"|@.*command|def serve|--host|--port|\"serve\" in src/manta_trading/cli"
  - "grep env_file|class Settings|MT_TIMESCALE_TEST_URL|MT_TIMESCALE_ in src/manta_trading"
  - "grep command\\(\"get\"|tick_app|add_typer|\"tick\"|--product|--start|--end|--csv|--json in src/manta_trading/cli"
  - "grep env_file|SettingsConfigDict|BaseSettings|load_dotenv|dotenv in src/manta_trading"
  - "grep /health\"|\\\"/api/v1/health\\\"|api/v1/health in src/manta_trading/api_server"
  - "grep command\\(|def |--json|--csv|--product|env_file in src/manta_trading"
  - "grep ^ENV_FILE|ENV_FILE\\s*= in src/manta_trading/config/__init__.py"
  - "grep msgpack|def test_.*msgpack|keys|set\\( in test/unit/api_server/test_kalshi_timeseries.py"
  - "grep def test_|from_row\\(|period in test/integration/test_kalshi_candle_periods.py"
  - "grep \\bBarRecord\\b|SessionBarRecord|get_session_bars\\(|read_session_bars\\(|SESSION_BAR_COLUMNS|FuturesBarRecord|\\bCandleRecord\\b|CandlesResponse\\b|FuturesTickBarRecord|symbol_calendar\\(|_has_extended_hours in src"
  - "grep \\bBarRecord\\b|SessionBarRecord|get_session_bars\\(|read_session_bars\\(|SESSION_BAR_COLUMNS|FuturesBarRecord|\\bCandleRecord\\b|CandlesResponse\\b|FuturesTickBarRecord|symbol_calendar\\( in test"
  - "grep BarRecord|from_dataframe|class BarsResponse|def from_dataframe|closing|period|symbol_exists|columns in src/manta_trading/api_server/models/responses.py"
  - "grep CandleRecord|from_row|CandlesResponse|build\\( in src/manta_trading/api_server/routes/kalshi_timeseries.py"
  - "grep BarRecord|bars|keys|set\\(|fields|closing|timestamp|period in test/unit/api_server/test_openapi_artifact.py"
  - "grep symbol_calendar|UnknownSymbolError|SessionBar|session_bounds|_frame|get_session_bars in src/manta_trading/api_server/routes/bars_session_admission.py"
  - "grep class BarSize|def parse_bar_size|width_ns|def ts_text|BAR_COLUMNS\\s*[:=]|TICK_BAR_COLUMNS\\s*[:=] in src/manta_trading/data/tick"
  - "grep def test_|def check|keys|set\\(|fields|model_fields|match|Captured|openapi|field table|documented in test/integration/test_api_docs_examples.py"
  - "grep def test_|def _check|def check_|field|documented|Captured|keys in test/unit/api_server/test_api_docs.py"
  - "grep ^def |field|Captured|table|documented|drift|mismatch in scripts/check_api_docs.py"
  - "grep bars|candlestick|futures|closing|period in test/integration/test_api_docs_examples.py"
  - "grep parse_bar_size|def parse_bar_size in src/manta_trading/data/tick"
  - "grep api/v1/bars/|/bars/SPY|granularity=(1m|5m|15m|1h|4h)|get_minute_data\\.return_value|get_session_bars\\.return_value in test/unit"
  - "grep api/v1/bars/|get_minute_data|get_session_bars in test/unit"
  - "grep api/v1/bars/|get_minute_data|get_session_bars|granularity= in test/unit/api_server"
  - "grep api/v1/bars/|granularity= in test/unit/api_server/test_bars.py"
  - "grep get_session_bars|read_session_bars|session_bars_sql|SESSION_BAR|session_bars|columns|_frame|unevaluated|without_unevaluated in test/unit"
  - "grep def _max_span_days in test/load"
  - "grep def test_symbol_without_an_instrument_is_unknown|def test_.* in test/integration/test_adjustment_local_date.py"
  - "grep GRANULARITY_BAR_MINUTES|def test_ in test/unit/test_constants.py"
  - "grep FuturesBarsResponse|FuturesBarRecord\\(|FuturesTickBarRecord\\(|CandleRecord\\(|BarRecord\\(|BarsResponse\\(|SessionBarsResponse\\(|FuturesTickBarsResponse\\( in test"
  - "grep FuturesBarsResponse|FuturesTickBarsResponse|FuturesBarRecord\\(|FuturesTickBarRecord\\(|CandleRecord\\(|BarRecord\\( in src"
  - "grep REFERENCES\\s+instruments|FOREIGN KEY.*instruments|REFERENCES instruments\\(symbol\\)|instruments\\(symbol\\) in src/manta_trading/market/schema"
  - "grep ticks.per.bar|ticks_per_bar|TICK_BAR_COLUMNS|tick.bar|tick_bar in src/manta_trading/cli"
turns: 191
promptTokens: 15156722
cachedTokens: 14567555
cacheWriteTokens: 588991
completionTokens: 355862
durationSeconds: 1529.5
costUsd: 1.916146
runId: run-20261214-p5-a6ee4a11
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: ci
    summary: "The new load test has no CI gate"
    location: ".github/workflows/ci.yml:3"
  - id: F002
    severity: concern
    category: sequencing
    summary: "Commit markers sit after 12 of 14 tasks"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:81"
  - id: F003
    severity: concern
    category: process
    summary: "Numbered steps have no checkboxes"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:194-199"
  - id: F004
    severity: concern
    category: docs
    summary: "Early-close prints also fall inside 4h buckets, but the docs step names only the winter case"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:269"
  - id: F005
    severity: concern
    category: proportionality
    summary: "Task 9 is too large for one task"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:221-251"
  - id: F006
    severity: concern
    category: coverage
    summary: "Validation skips the integration tick and market areas the design names"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:296-300"
  - id: F007
    severity: concern
    category: granularity
    summary: "Task 8 is too large and should be split"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:186-219"
  - id: F008
    severity: concern
    category: granularity
    summary: "Task 9 is too large, and the split has a constraint"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:221-251"
  - id: F009
    severity: concern
    category: granularity
    summary: "Task 11 bundles a capture procedure with three documents"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:260-281"
  - id: F010
    severity: concern
    category: docs
    summary: "Tasks 3 and 4 add public fields with no description"
    location: "src/manta_trading/api_server/models/kalshi_timeseries.py:66"
  - id: F011
    severity: concern
    category: coverage
    summary: "Task 10's latency and session-bar load runs have no command and no gating variable"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:255-256"
  - id: F012
    severity: concern
    category: coverage
    summary: "No route-level futures time-bar read across a roll"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:145-148"
  - id: F013
    severity: note
    category: proportionality
    summary: "Task 8 could split at its pure/database seam"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:186-217"
  - id: F014
    severity: note
    category: tests
    summary: "`-k ceiling` runs four existing tests as well"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:79"
  - id: F015
    severity: note
    category: docs
    summary: "Task 1 measures 74,880 bars, not the design's 75,000"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:76"
  - id: F016
    severity: note
    category: coverage
    summary: "Task 5 lists `test_calendars.py` as touched but gives no step for it"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:150"
  - id: F017
    severity: note
    category: coverage
    summary: "No route-level product-roll test for futures periods"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:143-148"
  - id: F018
    severity: note
    category: docs
    summary: "Task 6 says the flag follows the price columns; it follows `volume`"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:165"
  - id: F019
    severity: note
    category: tests
    summary: "Task 2's tests miss two failure modes its implementation names"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:86-94"
  - id: F020
    severity: note
    category: tests
    summary: "Renaming the two connection-count tests is not enough; their assertions change too"
    location: "test/unit/api_server/test_bars.py:375"
  - id: F021
    severity: pass
    category: coverage
    summary: "Existing code and test names match the task file"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:63-304"
  - id: F022
    severity: pass
    category: coverage
    summary: "Every design Test Case has a task test"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:301"
  - id: F023
    severity: pass
    category: docs
    summary: "The architecture amendments and reference anchors exist"
    location: "project-documents/user/architecture/180-arch.data-serving.md:105"
  - id: F024
    severity: note
    category: sequencing
    summary: "Task 5 should say which close `from_plan` uses"
    location: "src/manta_trading/data/tick/bar_reads.py:107"
  - id: F025
    severity: note
    category: coverage
    summary: "Task 5 names a test file it never explains"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:150"
  - id: F026
    severity: note
    category: performance
    summary: "Futures time-bar load bounds are not re-measured"
    location: "test/load/test_309_time_bars_nfr.py:65"
  - id: F027
    severity: note
    category: error-handling
    summary: "Task 10's fallback names no function"
    location: "src/manta_trading/api_server/models/responses.py:115"
  - id: F028
    severity: note
    category: sequencing
    summary: "Task 13 has no fallback when a Test Cases line lacks a test"
    location: "project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:301"
---

# Review: tasks — slice 193

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $0.9501 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.9640 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 15 → 12 findings | $0.0020 |

## Findings

### [CONCERN] The new load test has no CI gate

Task 1 adds `test_ceiling_body_sizes` to the load tier. Task 10 re-checks the 15 s bound that design lines 442–445 restate. The only workflow runs on tag pushes and runs no pytest. `README.md:891` says the load tier is gated only by `MT_RUN_LOAD_TESTS=1`. Nothing in the plan wires either the test or the bound into a gate. Either add a CI wiring step, or state in Task 10 where the gate lives (for example, a named pre-release step run by hand).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "No CI wiring for the new load test" (.github/workflows/ci.yml:1)

Task 1 adds `test_ceiling_body_sizes` to `test/load/test_187_api_nfr.py`, gated by `MT_RUN_LOAD_TESTS` (line 76). The only workflow runs on tag push (lines 3–5) and runs no pytest, ruff or mypy step, so the load tier is run by hand and nothing gates it. The criteria require a CI-gating task whenever a load test task exists. Either add a CI task, or state in the task file that the load tier stays manual, as it is for every other NFR test.

### [CONCERN] Commit markers sit after 12 of 14 tasks

Markers are at lines 81, 96, 111, 124, 152, 173, 184, 219, 251, 281, 289 and 304. Only Tasks 0 and 10 have none. The design asks for one commit per route family (design lines 611–612), not per task. Each marker is at a working, tested point, but several are small. Suggested cuts: fold Task 1 into Task 2 (a measurement test), Task 7 into Task 8, Task 6 into Task 9 (both equity, so one route family), and Task 12 into Task 11. That leaves commits for Tasks 2, 3, 4, 5, 8, 9, 11 and 13.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Commit markers sit after 12 of 14 tasks" (project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:81)

The criteria reject a marker after every task. The markers are at lines 81, 96, 111, 124, 152, 173, 184, 219, 251, 281, 289 and 304.
- Line 184 (Task 7) adds a function nothing calls until Task 8. Merge it into Task 8's commit.
- Line 289 (Task 12) changes two figures. Merge it into Task 11's commit.
- Line 304 (Task 13) is mostly validation notes and check-offs. The general rules forbid a commit of only notes; keep it only if it carries the design corrections the task mentions.

### [CONCERN] Numbered steps have no checkboxes

The six `with_periods` steps (194–199) and Task 11's capture steps 1–3 (263–265) are numbered without `[ ]`. The conventions require a checkbox on every item and subitem, and the check-off rule cannot be applied to a step that has none. Make them checkbox items.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Sub-items without checkboxes" (project-documents/user/tasks/193-tasks.uniform-bar-time-contract.md:194)

The conventions require `[ ]` on every item and subitem. Task 8's six `with_periods` steps (lines 194–199) and Task 11's three capture steps (lines 263–265) are numbered lines with no box. Task 10's fix paragraph (line 258) is an actionable step with no box either. None of them can be checked off.

### [CONCERN] Early-close prints also fall inside 4h buckets, but the docs step names only the winter case

Task 11 says the reference doc "names the winter case: at `4h` the print is inside the bucket stamped 00:00 UTC". The design (lines 254–257) has the same gap. The 4h grid is UTC-midnight aligned (00, 04, …, 20 UTC). Only a regular summer close (00:00 UTC) lands on a boundary. A regular winter close (01:00 UTC) falls in the 00:00 bucket, as the design says. An early close falls in the 20:00 UTC bucket in both seasons (21:00 UTC summer, 22:00 UTC winter), and that bucket also holds the post-market minutes before the print. So a 4h bar with `closing_print: false` on an early-close day hides the print just as the winter case does. The walkthrough checks early closes only at `1m`. Fix: have the docs step cover every 4h case where the print is not on a boundary, and state that the print is separable at `1h` and below in each.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 9 is too large for one task

Task 9 has about 26 checkboxes. They cover the model fields, two `from_dataframe` methods, the route, three existing test files, four new unit groups, a new route test file, five integration groups and the artifact, all at effort 3. The models and route cannot be committed separately, because a non-empty frame without the new columns fails. So the split has to be ordered sub-tasks under one commit marker: (a) models and existing-test updates; (b) route wiring, the `test_app` fixture, the connection-count changes and route unit tests; (c) the D9 rename and the new route integration file. Say that the commit comes after (c).

Reviewer: haiku-xhigh, run 1

### [CONCERN] Validation skips the integration tick and market areas the design names

Design line 446 requires "the API, market and tick test areas" to pass. Task 13 runs all of `test/unit/` plus the integration files named in Task 0 and "the new ones". Integration tests outside those lists are not run, for example `test/integration/data/test_tick_roll_inputs.py`, plus other market and tick integration files. Name those directories, or run `test/integration/` whole.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 8 is too large and should be split

Task 8 combines the constants mapping, a rename across two modules, a new `bar_periods.py`, a three-valued mark, a six-step database orchestration, the object-column rule, about nine unit and fifteen integration cases, and effort 3. Its pure rules and its database code would share one module, which runs against the ~300-line guideline. Split it into (a) the constants, the rename, the pure grid and mark functions and their unit tests, which have no caller yet and so change no behaviour, and (b) `with_periods` and its integration tests. Task 7 has no caller other than `with_periods`, so it can fold into (b).

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 9 is too large, and the split has a constraint

Task 9 changes both row models and both `from_dataframe` methods, the route, existing tests across three files, five new unit tests, a new five-scenario integration file on its own module database, and the artifact. Models and route cannot ship apart: `BarRecord` gains required fields, so the route tests in `test/unit/api_server/test_bars.py` fail until the route supplies the columns. Keep models, route and the existing-test edits together. Move `test/integration/api_server/test_bar_periods_route.py` (lines 242–247) and the new route unit tests (lines 234–238) into a following task with its own commit.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 11 bundles a capture procedure with three documents

Task 11 covers a server capture with three request groups, a new reference section with four field tables and link edits, four re-captured examples, §7 and §8 figures, and four agents.md edits. Split the capture, the three §3.2 examples, the §5.1 example and the §7 figures (which depend on the capture) from the prose, field tables and agents.md edits.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Tasks 3 and 4 add public fields with no description

The conventions say response-model docstrings are published in `openapi.json` and must be written for API clients. Tasks 3 and 4 (lines 100–102 and 115–116) add `period_start`/`period_end` to `CandleRecord` and `FuturesTickBarRecord` and say nothing about descriptions. `CandleRecord` currently says only "One candlestick, in the shape Kalshi serves", and `FuturesTickBarRecord` (`futures_tick_bars.py:29`) has no field prose. Tasks 5 and 9 both specify docstrings; Tasks 3 and 4 need the same.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 10's latency and session-bar load runs have no command and no gating variable

Line 255 names the Task 1 command, which sets `MT_RUN_LOAD_TESTS=1`. Line 256 asks for `test_latest_minute_bars_latency` and `test/load/test_174_session_bars_nfr.py` to pass, with no command and no variable. Both are skipped without the variable (`test/load/test_187_api_nfr.py:76`, `test/load/test_174_session_bars_nfr.py:41`), so a plain run reports skips. Task 6 also changes the session statement that the test_174 file exercises, and Task 10 does not say so. Give the exact command with `MT_RUN_LOAD_TESTS=1` and require zero skips.

Reviewer: haiku-xhigh, run 2

### [CONCERN] No route-level futures time-bar read across a roll

The design's Functional Requirement (design lines 427–429) says every row carries its period "including limit reads and product reads that cross a roll". Futures bars have no `limit` parameter (`src/manta_trading/api_server/routes/futures_time_bars.py`), so the roll clause is the one that applies. Task 5's roll test (line 143) uses hand-built windows, and its integration list (lines 145–148) has no product read across a roll. The tick-bar route has one (`test/integration/api_server/test_futures_tick_bars.py:162`, `test_product_bars_restart_at_the_roll`). Add a time-bar product read across a roll that checks each bar's end uses its own session's close.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 8 could split at its pure/database seam

Task 8 covers constants, a rename, a new module with pure grid and mark functions, a six-step database function, and about 15 integration cases. The pure functions with their unit tests are a working, tested point without `with_periods`. Split there (8a pure plus unit tests, 8b `with_periods` plus integration) with one commit at the end.

Reviewer: haiku-xhigh, run 1

### [NOTE] `-k ceiling` runs four existing tests as well

The filter also matches `test_bars_request_latency_at_the_admission_ceiling` (`test/load/test_187_api_nfr.py:249`, parametrized), `test_5m_bars_request_latency_at_the_admission_ceiling` (`:299`) and `test_ceiling_request_is_not_bounded_by_statement_timeout` (`:332`). Use `-k ceiling_body_sizes` for the new test alone, or say that running the others is intended.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 1 measures 74,880 bars, not the design's 75,000

78 days × 960 rows is 74,880. That is the largest window under the ceiling; 79 days would be 75,840. The design's Technical Requirements (line 442) say "75,000 bars". The choice is defensible, but Task 1 should say it is deliberate so the recorded figures are not read as 75,000.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 5 lists `test_calendars.py` as touched but gives no step for it

The futures test in `test/integration/api_server/test_calendars.py:283-302` asserts only `bar["time"]`, so it probably needs no change. Remove it from the list, or name what changes.

Reviewer: haiku-xhigh, run 1

### [NOTE] No route-level product-roll test for futures periods

Design lines 427–429 require the periods on product reads that cross a roll, and Test Case line 585 names that case. Task 5 covers it only at the builder level, with hand-built windows (line 143). Its integration tests (145–148) have no roll. The served plan keeps each session's window (`src/manta_trading/data/tick/time_bar_source.py:90-97`), so the unit case is a reasonable proxy. A route-level roll test would close the gap if the time-bar tests have a roll fixture.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 6 says the flag follows the price columns; it follows `volume`

In code, the flag is appended after `volume`, the last aggregate of `eligible_ohlcv_select` (`src/manta_trading/market/schema/eligible_rollups_sql.py:101-119`, `src/manta_trading/market/session_bars_sql.py:57-62`). The insertion point the task gives (`period_end` after `volume`, before the flag) is still right. Only the wording is wrong, and it could send an implementer to the wrong expression.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 2's tests miss two failure modes its implementation names

The implementation bullet (line 86) names a removed operation method as a failure, and line 89 requires a missing file to be "an error with a message, never a pass". The test list (91–94) covers paths, responses, schemas, properties, type, nullability, added properties, descriptions, the committed document and a document without `paths`. Add a removed-method case and a missing-file case.

Reviewer: haiku-xhigh, run 1

### [NOTE] Renaming the two connection-count tests is not enough; their assertions change too

Task 9 line 232 says "Rename both tests to fit." `test_cagg_granularity_checks_out_exactly_one_connection` asserts `call_count == 1` at line 386 for `5m`, which becomes 2. The parametrized table at lines 592–600 changes the same way. The prose gives the new counts, but a rename alone leaves failing asserts. Say that the counts change, which Conventions line 56 allows as a mechanical update.

Reviewer: haiku-xhigh, run 1

### [PASS] Existing code and test names match the task file

Checked and matching: `symbol_calendar` and its `DISTINCT` read (`src/manta_trading/data/base/symbol_calendar.py:31-52`); `_has_extended_hours` at `calendar_days.py:173` with its two patches at `test_calendar_days.py:169` and `:237`; `session_span`, `session_bounds` and `MissingExtendedBoundsError`; `GRANULARITY_BAR_MINUTES` as intraday-only (`constants.py:1513`) with its pin at `test_constants.py:334`; `CandleRecord.from_row` callers, all one-argument as Task 3 says (`test_kalshi_models.py:203-251`); `TickWindow.close_ns`, and `scan_params` copying rather than mutating the window; `_plan()` with `segments=()` at `test_futures_models.py:143`; the `test_app` MagicMock connection; `test_query_canceled.py:139`; the six-key pin at `test_bars_session.py:54`; `mt serve --host/--port`; the relative `.env` path (`config/__init__.py:32`); and the 2,000-character `*Captured` rule (`test_api_docs_examples.py:314`).

Reviewer: haiku-xhigh, run 1

### [PASS] Every design Test Case has a task test

I mapped all 43 Test Case bullets (design lines 552–594) to a task test, and each has one. The task also correctly leaves the empty-frame test at `test_bars.py:561-568` unchanged. Design D8 lists that line among the frames that must gain the new columns, but it is an empty frame, so it needs no change.

Reviewer: haiku-xhigh, run 1

### [PASS] The architecture amendments and reference anchors exist

The session-bars amendment (105–107) and the derived-fields exception (379) are already in place, as Task 12 says. The `11.58 MB (slice 186)` sentence is at line 357. The msgpack figures Task 12 updates are at lines 84–90 and 256. In the reference doc, §2 ends at 2.8 (`docs/api/reference.md:298`), so the new "Bar periods" subsection goes after the last existing one and no section number moves.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 5 should say which close `from_plan` uses

`scan_params` returns `close_ns` as the narrowed scan bound (`bar_reads.py:107`). The time-bar route passes the unclipped served plan (`routes/futures_time_bars.py:181`), so `plan.segments` is the right source; I checked this. The design's warning (design lines 633–634) is not in Task 5. Add a sentence to line 130. The 5m bounds test (line 147) catches the bug only when a bar straddles `until`; a 4h or 1d read with bounds is untested.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 5 names a test file it never explains

Line 150 lists `test/integration/api_server/test_calendars.py` as touched and says nothing about the change. `test_session_instants_are_the_bounds_bars_are_cut_on` (`test_calendars.py:283`) is the likely reason. Name the change, or drop the file from the list.

Reviewer: haiku-xhigh, run 2

### [NOTE] Futures time-bar load bounds are not re-measured

Task 5 adds per-row formatting to the futures time-bar builder, and no task re-runs the futures time-bar load tests. The bound is 1.0 s against a 0.485 s median on 4,919 bars (lines 61–62), so the risk is small. Add the test to Task 10 if you want it measured.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 10's fallback names no function

Line 258 says to build row dictionaries without per-field validation. `BarsResponse.from_dataframe` builds `BarRecord` objects one row at a time (`responses.py:115`), not dictionaries. Name the function and the form to build, so the fallback is not left to inference.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 13 has no fallback when a Test Cases line lacks a test

Line 301 checks that every Test Cases line has a test, but no task says what to do if one does not. Add a line saying to write the missing test in the task that owns that route family, then re-run validation.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 16996 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 191
- Tokens — prompt / cached / cache write / completion / reasoning: 15156722 / 14567555 / 588991 / 355862 / not computed
- Duration: 1529.5 s
- Cost: $1.92
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Task numbers in the finding titles are the reviewed ones. The file now has Tasks 0 to 14; "new Task" below means that numbering.

1. **[CONCERN] The new load test has no CI gate** — Deferred. The whole load tier runs by hand behind `MT_RUN_LOAD_TESTS=1`, and the only CI workflow publishes on a tag and runs no tests. CI gating of the tier is already slice 907's scope. The Conventions now say so, and that this slice runs the load tests it touches in new Tasks 1 and 11. No issue filed, because slice 907 tracks it.
2. **[CONCERN] Commit markers sit after 12 of 14 tasks** — Applied in part. There are now 10 markers for 15 tasks. The calendar lookup (old Task 7) is in the commit of the code that calls it, the architecture figures (old Task 12) share the commit of the captured examples, and validation no longer has a commit of only notes. The remaining tasks keep their own marker, which is the process guide's default.
3. **[CONCERN] Numbered steps have no checkboxes** — Applied. The six `with_periods` steps and the three capture steps are `[ ]` items, and so are the plain sub-bullets in new Tasks 5 and 10.
4. **[CONCERN] Early-close prints also fall inside 4h buckets** — Applied. New Task 12's reference text covers the regular winter close and an early close in either season, new Task 8 tests the `4h` bar stamped 20:00 UTC on 2025-11-28, and D5 of the design had the same gap and is corrected.
5. **[CONCERN] Task 9 is too large for one task** — Applied. Split into new Task 9 (models, route, existing tests) and new Task 10 (new tests).
6. **[CONCERN] Validation skips the integration tick and market areas** — Applied. New Tasks 0 and 14 run the whole of `test/integration/`, and Task 14 compares its failures with Task 0's list.
7. **[CONCERN] Task 8 is too large and should be split** — Applied. Split into new Task 7 (pure rules, no database) and new Task 8 (calendar read and database tests, with the old Task 7 lookup).
8. **[CONCERN] Task 9 is too large, and the split has a constraint** — Applied with finding 5. The models and the route stay together in new Task 9, which states why, and Tasks 9 and 10 share one commit.
9. **[CONCERN] Task 11 bundles a capture procedure with three documents** — Applied. Split into new Task 12 (contract text) and new Task 13 (capture, pasted examples and measured figures).
10. **[CONCERN] Tasks 3 and 4 add public fields with no description** — Applied. Each task now says what the record's docstring tells a client about the period.
11. **[CONCERN] Task 10's load runs have no command and no gating variable** — Applied. New Task 11 gives the exact command with `MT_RUN_LOAD_TESTS=1` and requires that nothing is skipped.
12. **[CONCERN] No route-level futures time-bar read across a roll** — Applied. New Task 5 adds one on the existing `seed_tick_bar_sessions` data (ESU4 to ESZ4, September 2024). A temporary probe, since removed, confirmed that the read returns three bars across the roll.
13. **[NOTE] Task 8 could split at its pure/database seam** — Applied with finding 7, at that seam.
14. **[NOTE] `-k ceiling` runs four existing tests as well** — No change. That is intended: the after-measurement relies on their bounds.
15. **[NOTE] Task 1 measures 74,880 bars, not the design's 75,000** — No change. The task already states the count and that it is the most whole days under the ceiling.
16. **[NOTE] Task 5 lists `test_calendars.py` as touched but gives no step for it** — Applied. Removed from the list; the full integration run covers it.
17. **[NOTE] No route-level product-roll test for futures periods** — Applied with finding 12.
18. **[NOTE] Task 6 says the flag follows the price columns; it follows `volume`** — Applied. Wording corrected.
19. **[NOTE] Task 2's tests miss two failure modes its implementation names** — No change. A note adds no material, and the implementation items already state every failure the script must report.
20. **[NOTE] Renaming the two connection-count tests is not enough** — Applied. The step now says to change the pinned counts and rename the tests.
21. **[PASS] Existing code and test names match the task file** — No change needed.
22. **[PASS] Every design Test Case has a task test** — No change needed.
23. **[PASS] The architecture amendments and reference anchors exist** — No change needed.
24. **[NOTE] Task 5 should say which close `from_plan` uses** — No change. The task already names it: `close_ns` from `plan.segments`, by session date and instrument.
25. **[NOTE] Task 5 names a test file it never explains** — Applied with finding 16.
26. **[NOTE] Futures time-bar load bounds are not re-measured** — No change. A note adds no material, and the futures mapping adds only arithmetic per row, with no query.
27. **[NOTE] Task 10's fallback names no function** — No change. The task points to the design's Mitigation Strategies, which describes it.
28. **[NOTE] Task 13 has no fallback when a Test Cases line lacks a test** — No change. The item cannot be checked off until every line has a test.
