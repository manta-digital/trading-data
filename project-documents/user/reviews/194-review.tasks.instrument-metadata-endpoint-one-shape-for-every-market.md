---
docType: review
layer: project
reviewType: tasks
slice: instrument-metadata-endpoint-one-shape-for-every-market
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: a5829551814222cc452baf481068f04fa65e9f9f
reviewedBlob: 14cf8fc099bf9bbf6a6da08e7261f95a6a78d66e
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md"
    chars: 27534
    sha256: e08e463d308adb7adf747c367fd491e8ee98dd7ff85695d13a55cde2b224307b
    whole: true
  - key: against
    path: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md"
    chars: 32035
    sha256: 59c01947575ef5cafab8c11ccf5503334de6df5261bf3429c9c279a77a5c7313
    whole: true
filesRead:
  - "src/manta_trading/api_server/tick_access.py"
  - "src/manta_trading/data/tick/get_plan.py"
  - "test/integration/api_server/conftest.py"
  - "src/manta_trading/constants.py"
  - "test/conftest.py"
  - "test/tick_support/api.py"
  - "test/quote_support/seed.py"
  - "test/tick_support/rows.py"
  - "test/integration/api_server/test_bars_latest.py"
  - "src/manta_trading/api_server/admission.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "test/unit/api_server/test_openapi_error_contract.py"
  - "src/manta_trading/api_server/app.py"
  - "test/unit/api_server/test_tick_access.py"
  - "src/manta_trading/data/kalshi/candle_repository.py"
  - "test/kalshi_support/samples.py"
  - "src/manta_trading/data/kalshi/serve_catalog.py"
  - "src/manta_trading/data/kalshi/serve_timeseries.py"
  - "src/manta_trading/market/schema/migrations/kalshi.py"
  - "src/manta_trading/data/kalshi/trade_status.py"
  - "test/integration/test_kalshi_serving.py"
  - "docs/api/agents.md"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "test/unit/api_server/test_health.py"
  - "src/manta_trading/api_server/models/kalshi_timeseries.py"
  - "src/manta_trading/cli/commands/serve.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/data/tick/catalog_reads.py"
  - "src/manta_trading/data/tick/universe.py"
  - "src/manta_trading/api_server/routes/symbols.py"
  - "test/integration/rollup_move_support.py"
  - "src/manta_trading/api_server/latest_bars.py"
  - "src/manta_trading/api_server/models/__init__.py"
  - "scripts/check_api_docs.py"
  - "docs/api/reference.md"
  - "test/tick_support/roll_seed.py"
  - "src/manta_trading/data/tick/roll_inputs.py"
  - "src/manta_trading/market/calendar_days.py"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/api_server/routes/calendars.py"
  - "test/integration/test_api_docs_examples.py"
  - "test/integration/coverage_fixtures.py"
  - "src/manta_trading/data/tick/tick_format.py"
  - "src/manta_trading/api_server/models/futures_catalog.py"
  - "scripts/check_openapi_additive.py"
  - "test/integration/api_server/test_tick_pool.py"
  - "test/unit/api_server/test_api_docs.py"
  - "src/manta_trading/api_server/routes/kalshi_timeseries.py"
searches:
  - "list_files src/manta_trading/{api_server,market,data/tick,data/kalshi}/*.py in ."
  - "list_files test/{quote_support,kalshi_support,tick_support,instrument_support}/*.py in ."
  - "list_files test/integration/api_server/*.py in ."
  - "list_files test/unit/api_server/*.py in ."
  - "list_files {docs/api,scripts}/* in ."
  - "list_files project-documents/user/architecture/180* in ."
  - "grep ^def (seed_instrument|seed_bars|insert_definition|apply_kalshi_track|closed_port_url|client_for)\\b|^async def (seed_instrument|seed_bars)|def (seed_instrument|seed_bars|insert_definition|apply_kalshi_track|closed_port_url|client_for)\\( in test"
  - "grep MARKET_SAMPLE\\b|^VIEWS\\b|DAILY_COVERAGE_VIEW\\b|def (module_migrated_db|session_migrated_db|migrated_tick_db|kalshi_documented_db|instruments_db)|^__all__|class _Pool in test"
  - "grep class AssetClass|class BarStamp|class Granularity|class CycleGranularity|TIME_BAR_RANGE\\s*[:=]|COLLECTED_CANDLE_PERIOD\\s*[:=]|CANDLE_COLUMNS\\s*[:=]|OUTRIGHT_CLASS\\s*[:=]|TICK_UNIVERSE\\s*[:=]|def family_of|def available_ranges|def calendar_for_product in src/manta_trading"
  - "grep _held\\b|\\bresolve_contract\\b|held_sessions|tick_checkout in src test"
  - "grep _held\\b|\\bresolve_contract\\b|held_sessions|tick_checkout|from manta_trading.data.tick.get_plan import|import get_plan in ."
  - "grep first_listing_date|delisted_at_eodhd|delisted_date|lot_size|tick_size|trading_calendar_id|holidays_seeded_through|min_price_increment|unit_of_measure_qty|contract_multiplier in src/manta_trading/market/schema"
  - "grep CREATE TABLE (IF NOT EXISTS )?(instruments|tick_definition|trading_calendars|kalshi\\.\\w+|kalshi_\\w+)|UNIQUE[^,\\n]*symbol|CREATE SCHEMA in src/manta_trading/market/schema"
  - "grep def (calendar_by_id|has_extended_hours|session_span|session_bounds|calendar_sessions)\\b|class CalendarDataError|holidays_seeded_through|def utc_from_ns|def price_text|class CatalogContract|def contracts_for|def held_session_bounds|def shape_of|def tape_facts|def tape_filtered|def market_context|def \u2026 in src/manta_trading"
  - "grep first_listing_date|delisted_at_eodhd|delisted_date|lot_size|tick_size|currency|asset_class\\b.*(TEXT|VARCHAR|CHECK)|ADD COLUMN IF NOT EXISTS (first_listing|delisted|currency|tick|lot) in src/manta_trading/market/schema/migrations/minute.py"
  - "grep min_price_increment|unit_of_measure|currency|asset\\b|class\\b|CHECK \\( in src/manta_trading/market/schema/migrations/tick.py"
  - "grep ^(async )?def (session_bounds|session_span|held_session_bounds|market_context|has_extended_hours|calendar_by_id|tape_facts|contracts_for|available_ranges|family_of|resolve_contract|fetch_market)\\b[\\s\\S]{0,300}?\\)\\s*(->|:) in src/manta_trading"
  - "grep class RefusalReason|def not_found|def \\w+\\(.*\\) -> .*Refusal|class Refusal\\b|class ErrorResponse|reason:|markets in src/manta_trading/api_server"
  - "grep eight refusals|Eight closed token sets|closed token sets|^## |^### 3\\.|^### 2\\.7|^## 2\\.7|^## 8|^## 5|^## 7|calendars/\\{calendar_id\\}/sessions in docs/api"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT|NOT_FOUND_ROUTES|NOT_FOUND_RESPONSE|ErrorResponse|markets in test/unit/api_server"
  - "grep ^from |^import |include_router|kalshi_trades_excluded|def get_kalshi_trades_excluded|def get_universe_edges|add_argument\\(\\s*[\"']--(check|before)|sys\\.argv|argparse in src/manta_trading/api_server"
  - "grep add_argument|argv|--check|def main|usage in scripts"
  - "grep \\\"serve\\\"|'serve'|add_argument\\(\\s*\"--(host|port)\"|def serve|@.*command.*serve|health in src/manta_trading/cli"
  - "grep def serve\\(|\"--host\"|\"--port\"|--host|--port in src/manta_trading/cli"
  - "grep ^\\s+(raw|category|watermark_ts|coverage_from_ts|coverage_from|stream|market_ticker|category_excluded|kind|scope|key|period)\\s+\\w+|CREATE TABLE IF NOT EXISTS kalshi\\.(sync_state|market_candle_state|markets|series) in src/manta_trading/market/schema/migrations/kalshi.py"
  - "grep COLLECTED_CANDLE_PERIOD|CandlePeriod\\.(HOUR|DAY|MINUTE)|coverage_from|class CandlePeriod|PERIOD_MINUTES|def .*period in src/manta_trading/api_server/routes/kalshi_timeseries.py"
  - "grep STATE_QUERY\\s*=|live_floor|def effective_tape_floor|coverage_floor|TRADES_FLOOR|floor_ts|tape_floor in src/manta_trading"
  - "grep class ServeAddress|def _ensure|Kalshi|def test_|def seed|sync_state in test/integration/test_kalshi_serving.py"
  - "grep ^def \\w+|^    \\w+ = |FAMILY_LEDGER|tick_archive_unit|_ledger in test/tick_support/roll_seed.py"
  - "grep ^def \\w+\\( in test/tick_support/rows.py"
  - "grep class TickUniverseEntry|^TICK_UNIVERSE|product=|\"GC\"|\"ES\"|\\(\"ES\"|\\(\"GC\" in src/manta_trading/data/tick/universe.py"
  - "grep class (BarsResponse|FuturesBarsResponse|CandlesResponse)\\b|stamp: BarStamp|Futures routes only|two .*422|422.*shape|What This Does NOT Include|Relationship to trading-engine|^## |^### |503 in src/manta_trading/api_server/models/responses.py"
  - "grep Futures routes only|two .{0,20}422|422.{0,40}shape|What This Does NOT Include|Relationship to trading-engine|^## |^### |503|dateUpdated in project-documents/user/architecture/180-arch.data-serving.md"
  - "grep Futures routes only|two .{0,20}422|shapes|Error Handling|^\\| `(404|422|503|504)` in docs/api/reference.md"
  - "grep class (FuturesBarsResponse|CandlesResponse|FuturesBars\\w*|Candles\\w*Response)\\b|stamp: BarStamp in src/manta_trading/api_server"
  - "grep def (_?params|parse_marker|_marker)|params:|errors:|endpoint: in scripts/check_api_docs.py"
  - "grep class (Kalshi)?CandlesticksResponse|class \\w*Candle\\w*Response|class \\w*Futures\\w*BarsResponse|class \\w*Bars\\w*Response|stamp in src/manta_trading/api_server/models"
  - "grep len\\(.*(routes|paths|operations)|== 30\\b|== 8\\b|len\\(RefusalReason|RefusalReason\\)\\s*==|app\\.routes|/api/v1/symbols/\\{symbol\\}\"\\s*,|api_server_route_count|eight|8 refusals in test"
  - "grep ^## \\[?Unreleased|^## Unreleased|^### Added|^## \\[0\\.31|^# Changelog in CHANGELOG.md"
  - "grep enum|anyOf|required|def _check|breaking|additions only|removed|def \\w+\\( in scripts/check_openapi_additive.py"
  - "grep /health|tick_db|\"status\" in src/manta_trading/api_server/routes/health.py"
  - "grep class CandlePeriod\\b|MT_TIMESCALE_TEST_URL|^dev\\s*=|^\\[project.optional-dependencies\\]|^\\s*dev\\s*=\\s*\\[ in ."
  - "grep paths|endpoint|for path in|every route|all routes|EXPECTED|documented in test"
  - "grep class (SymbolDetail|AvailableRange)\\b|available:|calendar:|class (FuturesContract\\w*|ContractsResponse|\\w*ContractRecord)\\b|min_price_increment|held:|class \\w*Lifecycle\\w*|open_time|settlement_ts in src/manta_trading/api_server/models"
  - "grep INSERT INTO minute_ohlcv|def \\w*minute\\w*\\(|def seed_minute\\w* in test"
  - "grep HTTPValidationError|anyOf|openapi_schema|def custom_openapi|RequestValidationError|HTTP_422 in src/manta_trading/api_server"
  - "grep 422|ErrorResponse|_LOOKUP_ERRORS|FUTURES_ERRORS|responses= in src/manta_trading/api_server/routes/futures_catalog.py"
  - "grep NFR|latency|p95|load test|tests/load|instrument|194|#52|metadata in project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep NFR[^\\n]{0,80}|Non-functional[^\\n]{0,80}|ms\\b[^\\n]{0,40}p9|p9[0-9][^\\n]{0,60} in project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep create_task|asyncio\\.ensure_future|background|CALL |INSERT INTO|UPDATE |DELETE FROM|refresh_continuous|run_in_executor\\(\\s*None,\\s*lambda: \\w*(refresh|write|migrat)|apply_migrations|migrat in src/manta_trading/api_server/app.py"
  - "grep Futures routes only|Eight closed|eight refusals|Vocabularies|Capability index|checked \\{|paths_checked|closed token in ."
  - "grep FAMILY_LEDGER\\s*[:=]|SchemaFamily\\.TICK_TIER:|SchemaFamily\\.BAR_1M:|TICK_TIER\\s*=|BAR_1M\\s*= in src/manta_trading/data/tick/schema_families.py"
  - "grep TICK_LEDGER_TABLE\\s*[:=]|BAR_LEDGER_TABLE\\s*[:=] in src/manta_trading/data/tick"
  - "grep def seed_instrument|def seed_bars|def insert_definition|^MARKET_SAMPLE|def apply_kalshi_track|DAILY_COVERAGE_VIEW\\s*=|^VIEWS|def client_for|def closed_port_url|def kalshi_documented_db|def migrated_tick_db|def module_migrated_db|def session_migrated_db|def refresh in /home/manta/source/repos/manta/trading-data/test"
  - "grep class AssetClass|CANDLE_COLUMNS\\s*[:=]|class Granularity|class BarStamp|class CycleGranularity|TIME_BAR_RANGE\\s*[:=]|def family_of|def available_ranges|def price_text|def utc_from_ns|OUTRIGHT_CLASS\\s*[:=]|TICK_UNIVERSE\\s*[:=]|def calendar_for_product|class ContractTarget|class ContractNotFound|class\u2026 in /home/manta/source/repos/manta/trading-data/src"
  - "grep _held\\b|tick_connection|RefusalReason|EXPECTED_ARTIFACT_PATH_COUNT|NOT_FOUND_ROUTES|class _Pool|len\\(app\\.routes\\)|ErrorResponse in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/api_server/models/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep eight refusals|Eight closed|## 3\\.|### 3\\.|## 2\\.7|### 2\\.7|## 5|## 7|## 8|## Glossary|served_from|endpoint: in /home/manta/source/repos/manta/trading-data/docs/api"
  - "grep ^#{1,4} |from:  in /home/manta/source/repos/manta/trading-data/docs/api/reference.md"
  - "grep ^#{1,4} |from:  in /home/manta/source/repos/manta/trading-data/docs/api/agents.md"
  - "grep --check|def main|ARTIFACT_PATH\\s*=|additions only|add_argument in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep ^\\[project\\.optional-dependencies\\]|^dev\\s*=|^\\[project\\.scripts\\]|^mt\\s*=|mypy|^\\s*dev\\s*= in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "grep instrument|tick_db|symbols/\\{symbol\\} in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/health.py"
  - "grep ^def |^[A-Z_]+ = |^[A-Z_]+: |INSERT INTO|tick_definition|trading_sessions in /home/manta/source/repos/manta/trading-data/test/tick_support/roll_seed.py"
  - "grep first_listing_date|delisted_at_eodhd|delisted_date|trading_calendar_id|UNIQUE|unique index|CREATE UNIQUE|tick_size|lot_size|holidays_seeded_through|settlement_value_dollars|CREATE TABLE IF NOT EXISTS (kalshi\\.)?(sync_state|market_candle_state|series|events|markets)\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep currency|SET NOT NULL|asset_class|venue|eodhd_type in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep coverage_from|def tape_facts|def market_context|def tape_filtered|COLLECTED_CANDLE_PERIOD\\s*[:=]|class MarketContext|class TapeFacts|def fetch_market|class MarketRow|def price_steps in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def contracts_for|class CatalogContract|def held_session_bounds|def shape_of|def calendar_by_id|def has_extended_hours|def session_span|class CalendarDataError|def session_bounds|class CalendarFacts|class CalendarRow|class SessionSpan|def price_steps|def utc_from_ns|activation|min_price_increment|un\u2026 in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep session_span|holidays_seeded_through|CalendarSpanError|def sessions|held_from|held_through in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep CalendarSpanError\\(|def _span_check|def check_span|def calendar_span_check|first.*session|horizon_end in /home/manta/source/repos/manta/trading-data/src/manta_trading/market"
  - "grep price_ranges|\"step\"|def insert_|def seed_|def add_|^def |INSERT INTO kalshi in /home/manta/source/repos/manta/trading-data/test/kalshi_support"
  - "grep price_ranges|\\\"step\\\"|_price_ranges in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/kalshi"
  - "grep def _status_check_sql|def _surface_check_sql|def _period_check_sql|class MarketStatus|class Surface|class CandlePeriod in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep DAILY_COVERAGE_VIEW|MINUTE_COVERAGE_VIEW\\s*[:=]|def write_minute_data_bulk|def refresh_coverage|COVERAGE_VIEWS\\s*[:=] in /home/manta/source/repos/manta/trading-data"
  - "grep stamp: BarStamp|class FuturesBarsResponse|class CandlesResponse|class TradesResponse in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "list_files {CHANGELOG.md,project-documents/user/architecture/180-arch.data-serving.md,test/unit/data/tick,test/unit/data/kalshi,test/integration/test_kalshi_serving.py,test/integration/api_server/test_tick_pool.py,test/unit/api_server/test_tick_access.py,test/unit/api_server/test_openapi_artifact.py,tests/load\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep ^#|^## |Endpoints|Error Handling|What This Does NOT|Relationship to trading-engine|dateUpdated|^dateUpdated in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-arch.data-serving.md"
  - "grep stamp in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/kalshi_timeseries.py"
  - "grep delisted_date|delisted_at_eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep available|AvailableRange|family_of|CycleGranularity in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/symbols.py"
  - "grep NFR|sub-second|latency|load test|tests/load in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep ^## |^### |Instrument|instrument|194 in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "list_files test/unit/data/{tick,kalshi}/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep def serve|\"serve\"|name=\\\"serve\\\"|add_typer.*serve|--host|--port in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep ^## |Unreleased in /home/manta/source/repos/manta/trading-data/CHANGELOG.md"
  - "grep def get_db_pool|def get_universe_edges|def get_kalshi_trades_excluded|def get_db\\b|def get_db\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep \\bTICK_UNIVERSE|GC|IPNT|TRYOZ in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick/universe.py"
  - "grep 180-arch|data-serving\\.md|agents\\.md|reference\\.md|CHANGELOG in /home/manta/source/repos/manta/trading-data/test"
  - "grep _held_bounds|def _instrument|class InstrumentDataError|class InstrumentFacts|instrument_facts in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep /api/v1/|NFR|def test_|ROUTES|routes|EXPECT|count in /home/manta/source/repos/manta/trading-data/test/load/test_187_api_nfr.py"
  - "grep . in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/kalshi/serve_catalog.py"
  - "grep . in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/tick_access.py"
  - "grep ^### |^#### |^- \\[ \\]|^  - \\[ \\]|^    - \\[ \\] in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md"
  - "grep period_interval|COLLECTED_CANDLE_PERIOD|candle_collected|candle_coverage_from|coverage_from= in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep ^class (MarketId|AdjustmentBasis|Continuity|EndKind|EventKind|ValueType|Calendar|CalendarBlock|Market|MarketBlock|Terms|EndOfLife|Event|Lifecycle|Field|Instrument|InstrumentResponse|Served|ServedFrom)\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep Error Handling|## Error|Endpoints|What This Does NOT|Relationship to trading-engine|503 in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-arch.data-serving.md"
  - "grep \\.openapi\\(\\)|app\\.routes|dump_openapi|openapi_schema in /home/manta/source/repos/manta/trading-data/test"
turns: 182
promptTokens: 16601462
cachedTokens: 15982278
cacheWriteTokens: 619014
completionTokens: 336992
durationSeconds: 1352.0
costUsd: 1.959248
runId: run-20261226-p56-c41ba1ae
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: coverage
    summary: "Tick-side futures state is seeded by no fixture or task"
    location: "test/tick_support/roll_seed.py:172"
  - id: F002
    severity: concern
    category: coverage
    summary: "GC's collision is a success criterion with no seed and no test"
    location: "test/integration/api_server/conftest.py"
  - id: F003
    severity: concern
    category: coverage
    summary: "No test reaches the D7 `500` for a primary database failure"
    location: "src/manta_trading/api_server/app.py:333"
  - id: F004
    severity: concern
    category: sequencing
    summary: "Task 17 publishes before validation, and nothing can correct the post"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md"
  - id: F005
    severity: concern
    category: fixtures
    summary: "The route-test client cannot do what Task 14 asks"
    location: "test/tick_support/api.py:68"
  - id: F006
    severity: concern
    category: coverage
    summary: "Two design success criteria have no named check"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md"
  - id: F007
    severity: concern
    category: proportionality
    summary: "Task 14 bundles the route with eleven integration test groups"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md"
  - id: F008
    severity: concern
    category: proportionality
    summary: "Task 15 combines seven unrelated deliverables at effort 2"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md"
  - id: F009
    severity: concern
    category: sequencing
    summary: "Contract-shaped ids open the tick checkout even when `market=us_equity`"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md:221"
  - id: F010
    severity: concern
    category: sequencing
    summary: "The artifact regeneration and its pins come after the route that breaks them"
    location: "test/unit/api_server/test_openapi_artifact.py:56"
  - id: F011
    severity: concern
    category: test-data
    summary: "Minute bars cannot be seeded with the named helpers"
    location: "test/quote_support/seed.py:55"
  - id: F012
    severity: concern
    category: coverage
    summary: "No test pins the `served_from` keys or the per-market field lists"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md:97"
  - id: F013
    severity: concern
    category: proportionality
    summary: "Tasks 14 and 15 are too large for one pass"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md:224"
  - id: F014
    severity: concern
    category: docs
    summary: "Agents §7 gives the wrong count, and the task repeats it"
    location: "docs/api/agents.md:737"
  - id: F015
    severity: note
    category: fixtures
    summary: "Minute bars need a writer the plan does not name"
    location: "test/quote_support/seed.py:55"
  - id: F016
    severity: note
    category: fixtures
    summary: "Task 1 says `seed_instrument` leaves `trading_calendar_id` to an UPDATE"
    location: "test/quote_support/seed.py:30"
  - id: F017
    severity: note
    category: fixtures
    summary: "The futures seed names a column that does not exist, and skips the unit row"
    location: "test/tick_support/rows.py:101"
  - id: F018
    severity: note
    category: existing-code
    summary: "`available_ranges` needs a universe-edge cache the task never names"
    location: "src/manta_trading/api_server/latest_bars.py:72"
  - id: F019
    severity: note
    category: fixtures
    summary: "`VIEWS` is a constant in a test module"
    location: "test/integration/api_server/test_bars_latest.py:31"
  - id: F020
    severity: note
    category: duplication
    summary: "Contract reads hit the tick ledger twice"
    location: "src/manta_trading/data/tick/catalog_reads.py:31"
  - id: F021
    severity: note
    category: coverage
    summary: "Bare `ES` with the tick database down is asserted but not tested"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md"
  - id: F022
    severity: note
    category: sequencing
    summary: "The `<before>` artifact has no fixed path"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md"
  - id: F023
    severity: note
    category: existing-code
    summary: "`ESZ4` resolves with no date range, so a repeated symbol is a 422"
    location: "src/manta_trading/data/tick/get_plan.py:183"
  - id: F024
    severity: note
    category: existing-code
    summary: "The existing `_Pool` tests need `missing_migrations` patched"
    location: "test/unit/api_server/test_tick_access.py:127"
  - id: F025
    severity: note
    category: docs
    summary: "The design does not contain the import rule the task says it has"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:94"
  - id: F026
    severity: note
    category: docs
    summary: "Task 16's `dateUpdated` gives no value"
    location: "project-documents/user/architecture/180-arch.data-serving.md:13"
  - id: F027
    severity: note
    category: coverage
    summary: "Task 2's description requirement has no test"
    location: "test/unit/api_server/test_openapi_artifact.py:182"
  - id: F028
    severity: note
    category: granularity
    summary: "Tasks 4–7 are small tasks that commit in pairs"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md"
  - id: F029
    severity: pass
    category: coverage
    summary: "All 28 design Test Cases map to a named test"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md"
  - id: F030
    severity: pass
    category: existing-code
    summary: "Existing-test impacts are named or covered by a rule"
    location: "test/unit/api_server/test_openapi_error_contract.py:98"
  - id: F031
    severity: pass
    category: existing-code
    summary: "No import cycle in the planned module layout"
    location: "src/manta_trading/api_server/models/responses.py:13"
  - id: F032
    severity: pass
    category: existing-code
    summary: "Named code and columns exist as described"
    location: "src/manta_trading/api_server/tick_access.py:202"
  - id: F033
    severity: pass
    category: sequencing
    summary: "Commit markers and gates sit at tested points"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md"
  - id: F034
    severity: note
    category: test-data
    summary: "Kalshi \"settled\" is not a stored status"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md:87"
  - id: F035
    severity: note
    category: existing-code
    summary: "Task 1 misstates what `seed_instrument` takes, and omits `tick_size` and `lot_size`"
    location: "test/quote_support/seed.py:40"
  - id: F036
    severity: note
    category: test-tooling
    summary: "`client_for` cannot build the client Task 14 asks for"
    location: "test/tick_support/api.py:68"
  - id: F037
    severity: note
    category: coverage
    summary: "Task 5's \"not an array\" branch has no case"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md:122"
  - id: F038
    severity: note
    category: duplication
    summary: "Task 9 adds a decimal formatter beside an existing one"
    location: "src/manta_trading/data/tick/tick_format.py:31"
  - id: F039
    severity: note
    category: code-structure
    summary: "Several files Tasks 5, 6 and 8 add to are already past ~300 lines"
    location: "src/manta_trading/data/tick/get_plan.py:1"
  - id: F040
    severity: note
    category: docs
    summary: "The contract-ambiguity message names CLI flags for an HTTP client"
    location: "src/manta_trading/data/tick/get_plan.py:209"
  - id: F041
    severity: note
    category: error-handling
    summary: "A product in the tick database but not in the universe gives `422`"
    location: "src/manta_trading/data/tick/get_plan.py:219"
  - id: F042
    severity: note
    category: test-design
    summary: "The Task 2 key-for-key target is a truncated example"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md:99"
  - id: F043
    severity: note
    category: docs
    summary: "The capture-date form is not given"
    location: "test/integration/test_api_docs_examples.py:40"
  - id: F044
    severity: pass
    category: coverage
    summary: "Every Test Cases line has a covering task"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:423"
  - id: F045
    severity: pass
    category: sequencing
    summary: "Sequencing is acyclic and commit markers sit at tested points"
    location: "project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md:68"
  - id: F046
    severity: pass
    category: existing-code
    summary: "The existing-code claims the plan relies on hold"
    location: "src/manta_trading/data/tick/get_plan.py:225"
  - id: F047
    severity: pass
    category: docs
    summary: "The gates accept the planned changes"
    location: "scripts/check_openapi_additive.py:95"
---

# Review: tasks — slice 194

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 27 findings | $0.8748 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $1.0827 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 18 → 14 findings | $0.0017 |

## Findings

### [CONCERN] Tick-side futures state is seeded by no fixture or task

Task 1 defines futures seeds through `insert_definition` (line 83). The fixture it names (lines 84–87) seeds only equities, an index and Kalshi rows. Nothing creates tick-database state for the contract, spread and held-session tests in Task 6 (line 132, "on `migrated_tick_db`", which is a bare database per test/conftest.py:390). Nothing creates it for Task 14's outright, spread, product, two-instrument and held-ledger cases (lines 224–230). Name the fixture that seeds the tick database and reuse `seed_september_roll` (roll_seed.py:172, which seeds ES definitions and ledger rows) or `seed_definitions` and `seed_ledger` from the same module. Without this, the "values equal the existing routes" tests (line 226) and the ambiguity test have nothing to compare.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "No task names the tick-database rows the futures route tests need" (test/tick_support/roll_seed.py:66)

Task 1 names a futures seed "through `insert_definition`" (line 83). The only shared fixture it defines, `instruments_db` (line 84), seeds the primary database alone. `migrated_tick_db` (test/conftest.py:390) is empty and function-scoped. Tasks 6 (line 132) and 14 (line 224) need ES and ESZ4, a spread, a held ledger and CME sessions, and no task names a fixture that seeds the tick database. `seed_september_roll` (roll_seed.py:172) provides ESU4, ESZ4, ESH5, the spread and their ledgers. But `seed_definitions` (line 66) passes no `min_price_increment`, `unit_of_measure_qty` or currency, so the walkthrough's `0.25` and `50` (slice design lines 375, 384) cannot come from it. `insert_definition` also needs a `unit_id` (`definition_unit` in test/tick_support/api.py:87), and stored prices are fixed-point at `TICK_PRICE_SCALE`, which the plan does not mention. Fix: name the fixture that seeds both databases, with the increment, unit and currency for ES and GC, and state the scale.

### [CONCERN] GC's collision is a success criterion with no seed and no test

The design's success criterion (design line 333) requires bare `ES` and bare `GC` to return the D1 refusal, and each listed market to then answer. Task 14 tests only bare `ES` (line 228). The seeds in lines 85–87 include no GC equity, though the design says GC is a futures product and a delisted equity (design line 122). Add a delisted `GC` equity to `instruments_db`, and add the GC refusal and both market answers to Task 14.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "GC appears in the success criteria but no test runs it" (project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md:228)

Success criteria (slice design lines 332-333) name `GC` with `market=cme_futures`, and bare `GC` as the D1 refusal. The design says GC is "a futures product and a delisted equity" (line 122). Task 1's equity list (line 85) has no GC row, and Task 14 covers only ES (lines 225-228). The bare-GC refusal, GC with `cme_futures`, and the delisted GC equity under `us_equity` (walkthrough step 5, slice design line 397) are never run. Fix: seed a delisted GC equity and add GC cases to Task 14.

### [CONCERN] No test reaches the D7 `500` for a primary database failure

D7 (design line 241) gives `500` for a primary database failure, contradictory calendar data, and two `instruments` rows in one market. Task 14 covers the null calendar and the two rows (line 231) and the `504` (line 235). It does not cover a primary read that raises a non-timeout `psycopg` error, which the global handler at app.py:333–340 would sanitize. Task 13 covers only the null calendar id (line 213), not "no sessions" (line 209). The success criterion (design line 336) says every D7 case returns its listed status and body.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Two D7 `500` rows have no test" (project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md:231)

Success criterion (slice design line 336) says every D7 case returns its listed status and body. D7 (lines 241) lists `500` for "primary database failure, contradictory calendar data, or two `instruments` rows." Task 14 covers a null calendar and two rows (line 231). The primary-read failure is not tested; line 235 tests only the 504 from `QueryCanceled`. Contradictory calendar data (`CalendarDataError` from calendar_days.py:108, a session on a closed holiday) is not tested either. Fix: add one primary-read failure and one contradictory-calendar case to Task 14.

### [CONCERN] Task 17 publishes before validation, and nothing can correct the post

Task 17 (lines 272–277) posts to issue #52 the D3 differences, the `market` requirement and a claim that "the route is implemented". It runs before Task 18 (lines 279–290), which runs the walkthrough and corrects the design where expected values differ (line 281). A correction would then contradict the posted comment, and no step edits it. The design authorizes the post (design line 321, "once the docs are written"), so the issue is order, not permission. Move Task 17 after Task 18. The context also says release and closing #52 happen in Phase 7 after review (line 46), which the comment's "reaches production with the next release" already presumes.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 17 publishes the public comment before Task 18 validates the route" (project-documents/user/tasks/194-tasks.instrument-metadata-endpoint-one-shape-for-every-market.md:272)

Task 17 posts a comment on issue #52 that says the route "is implemented and reaches production with the next release" (lines 274-276). Task 18 runs the walkthrough afterwards (line 281), and it may correct the design. A failed walkthrough would leave a wrong public comment, and only a second comment could fix it. Fix: move Task 17 after Task 18. Commit order is unchanged.

### [CONCERN] The route-test client cannot do what Task 14 asks

Line 231 says to build the client with `raise_server_exceptions=False`. Line 232 says to set `app.state.kalshi_trades_excluded` on "the test's own app". `client_for` builds `TestClient(create_app(...))` with the default `raise_server_exceptions=True` and yields only the client (api.py:68–71), so the app is not reachable. The lifespan also overwrites `app.state.kalshi_trades_excluded` from settings (app.py:119), so the test must set it after the client starts. The precedent is test/unit/api_server/test_tick_access.py:44. Either give `client_for` the parameter and a way to reach the app, or say that Task 14 builds `TestClient` inline.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Two design success criteria have no named check

Task 18 (line 288) says to check off each design success criterion "on the test or walkthrough step that shows it". Two criteria have none: "A client can go from an id to its bars using only this response" (design line 350), and "No route or builder compares against a literal market id, kind or token" (design line 341; Task 9 line 159 states it only as an instruction). Name a test or walkthrough step for each, or say that the check is a code read.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 14 bundles the route with eleven integration test groups

Task 14 (lines 217–236) holds the route, its ordering and refusal rules (lines 219–223), and eleven integration groups (lines 225–235). Its own text anticipates the size: "split the file if it passes about 300 lines" (line 224). Split into a route task (ordering, refusal, executor rule, checked by a smoke test) and an integration task, grouped by tick state (up, down, failing reads).

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 15 combines seven unrelated deliverables at effort 2

Task 15 (lines 240–259) includes the pins and artifact (line 242), a live capture against production (lines 243–245), the reference section and §2.7/§8 edits (lines 246–251), agents.md (lines 252–254), a shape test (line 255), CHANGELOG (line 256) and gates (line 257). Split into: pins, artifact and gates; capture and reference.md; agents.md, the shape test and CHANGELOG. Only the capture starts a server, so it can stand alone.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Contract-shaped ids open the tick checkout even when `market=us_equity`

Task 14's order says "a contract-shaped id opens `tick_checkout`" with no condition on `market`. Data Flow step 2 (slice design line 105) says "No other id touches the tick database," and D2 (line 141) says "`market=us_equity` avoids the lookup." Task 14's own case at line 233 expects `200` for `ESA1` with `market=us_equity` while the tick database is down. Read as written, `ESA1?market=us_equity` opens the checkout and returns `503`. Fix: open `tick_checkout` only when the id is contract-shaped and `market` is absent or `cme_futures`, and put that condition in the design's Data Flow step 2.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The artifact regeneration and its pins come after the route that breaks them

Task 14 adds the router in `app.py` (line 219). Task 15 regenerates the artifact and moves the pins (line 242). `test_committed_artifact_matches_the_app_ignoring_version` compares the committed artifact to the live app, so it fails at the end of Task 14. Task 14's validation (line 236) names only `test/integration/api_server/` and mypy, so the failure goes unreported. Conventions line 64 requires a mechanical update (a count, a pinned set) to be made in the task that causes it. Fix: move the regeneration, `EXPECTED_ARTIFACT_PATH_COUNT` (test_openapi_artifact.py:126) and the `NOT_FOUND_ROUTES` addition (test_openapi_error_contract.py:33) into Task 14. Task 15 keeps the reference and agents text.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Minute bars cannot be seeded with the named helpers

Line 81 names `seed_bars`, which writes only `daily_ohlcv` (seed.py:63). Line 85 needs an equity with "daily and a few minute bars," and the Test Cases at slice design line 432 need five minute tokens. No task names a minute writer. The existing one is `write_minute_data_bulk`, used at test/integration/api_server/test_bars_latest.py:51. Fix: name it, and add the minute refresh (the `VIEWS` list, line 84) to the steps that follow the writes.

Reviewer: haiku-xhigh, run 2

### [CONCERN] No test pins the `served_from` keys or the per-market field lists

Line 97 types `served_from` as `dict[str, datetime | None]`, so the schema and pydantic accept any key set. Slice design line 293 says the keys are fixed per market (D5, lines 203-213), and D6 (lines 222-226) fixes each market's field list. Task 3's tests (lines 107-110) check uniqueness and price flags only. Tasks 9-11 check values. A builder that drops `4h` for equities, or adds `ticks` to them, passes every listed test. Fix: a Task 3 test that compares each market's `served_from` keys and field names with D5 and D6, plus a Task 14 check of the keys.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Tasks 14 and 15 are too large for one pass

Task 14 combines the route, the order of the tick reads, and eleven integration cases (lines 225-235). Task 15 combines six deliverables: pins and artifact (242), production example capture (243-245), a new reference section (246-251), the agents document (252-254), a docs-example test (255), the CHANGELOG (256), and the gates (257). Capture runs a background server on production data, which is a different kind of work from the document edits. Fix: split Task 14 into the route and its tick-down and ordering tests, and the kind and value tests. Split Task 15 into the reference and agents documents and the capture, after the artifact moves to Task 14.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Agents §7 gives the wrong count, and the task repeats it

§7 (lines 740-800) has nine token sets: bar granularity, data health, market status, pass kind, run outcome, futures bar size, roll method, tick state and storage family. Seven carry `from:` markers (lines 742, 746, 755, 761, 769, 780, 790). Futures bar size and storage family have none, so "Each is checked" is already false. Task 15 (line 254) changes "Eight" to "nine" and adds a MarketId marker, which gives ten sets and eight markers. Neither number is right. Fix: state the count from the sets (ten) or from the checked markers (eight), and say which.

Reviewer: haiku-xhigh, run 2

### [NOTE] Minute bars need a writer the plan does not name

Line 85 asks for "one with daily and a few minute bars", and the design's minute test case (design line 432) depends on them. `seed_bars` writes daily rows only (seed.py:55–69). test/integration/rollup_move_support.py:61–78 writes both, and test/integration/api_server/test_bars_session.py:44 inserts `minute_ohlcv` directly. Name one.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 1 says `seed_instrument` leaves `trading_calendar_id` to an UPDATE

Line 81 lists `trading_calendar_id` among the columns `seed_instrument` does not take. It does set it, to `US_EQUITY_CALENDAR_ID`, and sets `first_data_date` to 2020-01-02 (seed.py:40–50). The UPDATE is still needed to produce the null-calendar equity (design line 430), but say so.

Reviewer: haiku-xhigh, run 1

### [NOTE] The futures seed names a column that does not exist, and skips the unit row

Line 83 says "class". The column is `instrument_class` (src/manta_trading/market/schema/migrations/tick.py:214). `insert_definition` takes column names as overrides (rows.py:101–113). `unit_id` is a foreign key to a unit row, so the seed also needs one; `definition_unit` (test/tick_support/api.py:87) makes it.

Reviewer: haiku-xhigh, run 1

### [NOTE] `available_ranges` needs a universe-edge cache the task never names

Task 13 (line 211) calls `available_ranges`, which takes `pool` and `edges: UniverseEdgeCache` (latest_bars.py:72–76). The route must inject `edges` from `deps.get_universe_edges` (src/manta_trading/api_server/deps.py:93), as `symbols.py` does. Name the dependency.

Reviewer: haiku-xhigh, run 1

### [NOTE] `VIEWS` is a constant in a test module

Line 84 says to refresh "the views test_bars_latest.py refreshes (`VIEWS`)". Importing a constant from a test module into a fixture module is fragile. Move the list to a shared module, as test/integration/coverage_fixtures.py does for coverage views, or list the views in Task 1.

Reviewer: haiku-xhigh, run 1

### [NOTE] Contract reads hit the tick ledger twice

`contracts_for` returns each contract's tick-family span in `CatalogContract.held` (catalog_reads.py:31–38, 65). The `held` CTE reads `tick_ingest_ledger`, which is `FAMILY_LEDGER[TICK_TIER]`. Task 13 (line 208) reads `held_sessions` for a contract, which reads the same ledger and family. Take the tick span from `held` and read only the provider-bar family with `held_sessions`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Bare `ES` with the tick database down is asserted but not tested

Line 222 says bare `ES` answers `422` with the tick database down. The tick-down list (line 233) does not include bare `ES`, and no other line tests it. Add it to line 233.

Reviewer: haiku-xhigh, run 1

### [NOTE] The `<before>` artifact has no fixed path

Task 0 (line 75) saves `git show main:docs/api/openapi.json` to "a file outside the repo, as `<before>`". Tasks 15 and 18 (lines 242, 286) use it. A later session cannot find it. Name the path (the design uses `/tmp/openapi-before.json`, design line 413), or re-run `git show main:docs/api/openapi.json` at each use, since main's copy does not change.

Reviewer: haiku-xhigh, run 1

### [NOTE] `ESZ4` resolves with no date range, so a repeated symbol is a 422

`_candidates` applies no validity filter when `start` and `end` are None (get_plan.py:188–196), so `resolve_contract` returns every instrument with that raw symbol. A symbol that repeats (design D7) gives a 422 for `ESZ4`. The walkthrough (design line 384) and Task 15 (line 244) expect 200. That holds only if the tick database has one `ESZ4`. Task 18 will show it; say so in the plan.

Reviewer: haiku-xhigh, run 1

### [NOTE] The existing `_Pool` tests need `missing_migrations` patched

Task 7 (line 138) says to write the `tick_checkout` tests "with the existing `_Pool`". `_checkout` calls `missing_migrations(conn)` on the pool's `object()` (test_tick_access.py:110–121), which fails with AttributeError. The existing test patches `tick_access.missing_migrations` (test_tick_access.py:135–138). Say to do the same.

Reviewer: haiku-xhigh, run 1

### [NOTE] The design does not contain the import rule the task says it has

Line 53 says "the design is updated to match" and states that `models/instruments.py` must not import `admission.py` or `models/responses.py`. The design's Models row (design line 94) does not say this. Add it, or drop the claim. The rule is sound: responses.py:13 imports `admission`, so the reverse would be a cycle.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 16's `dateUpdated` gives no value

Line 268 lists `dateUpdated` without a value. The file currently has `dateUpdated: 20261214` (line 13). Say to set it to the date of the change.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 2's description requirement has no test

Line 98 requires each model field to have a description that states what `null` means. Line 99's test checks only required keys. The artifact test already reads field descriptions from the model (`_described_fields`, test_openapi_artifact.py:182–193); extend that pattern.

Reviewer: haiku-xhigh, run 1

### [NOTE] Tasks 4–7 are small tasks that commit in pairs

Tasks 4 to 7 are each one or two bullets at effort 1, and they share two commits (lines 125, 141). Merging them into one reads task gives the same commits with less overhead.

Reviewer: haiku-xhigh, run 1

### [PASS] All 28 design Test Cases map to a named test

Each Test Case (design lines 423–450) maps to a unit test or integration bullet in Tasks 2–14. The gaps above are success criteria, not Test Cases.

Reviewer: haiku-xhigh, run 1

### [PASS] Existing-test impacts are named or covered by a rule

The `ErrorResponse` field set (lines 98–105; Task 8 line 147), `NOT_FOUND_ROUTES` (lines 33–52; Task 15 line 242), `EXPECTED_ARTIFACT_PATH_COUNT` (test_openapi_artifact.py:126; line 242), "those eight refusals" (reference.md:231; line 149) and "Eight closed token sets" (agents.md:737; line 254) are all covered. The `RefusalReason` list test (test_openapi_error_contract.py:107) compares against the enum, so the appended value passes. No test pins the 503 row's wording.

Reviewer: haiku-xhigh, run 1

### [PASS] No import cycle in the planned module layout

`responses.py` imports `admission.py`. Task 8 has `admission.py` import `MarketId` from `models/instruments.py`. The task keeps `models/instruments.py` free of both imports, so the graph is acyclic.

Reviewer: haiku-xhigh, run 1

### [PASS] Named code and columns exist as described

Verified: `tick_connection`, `tick_errors` (ContractNotFound becomes a 404 at tick_access.py:256, so Task 12's catch is required), and `_checkout`; `_held` is called only at get_plan.py:265, so the rename is safe; `_candidates`, `_one`, `_entry_for` and `ContractTarget`; `calendar_by_id`, `session_span`, `has_extended_hours` and `CalendarDataError`; `session_bounds`'s mode argument; `held_session_bounds`; `shape_of`; `contracts_for` and `CatalogContract`; `fetch_market`, `market_context`, `tape_facts`, `tape_filtered` and `MarketRow` (which has no `raw`); `CANDLE_COLUMNS`; the `instruments` columns; `kalshi.sync_state.coverage_from_ts`; `AssetClass` (equity and index only); `BarStamp`; the stamp defaults of the three bar responses; the eight `RefusalReason` members; `not_found(resource, ticker)`; and the 422 post-processing (app.py:342), so the route's 422 needs no declaration.

Reviewer: haiku-xhigh, run 1

### [PASS] Commit markers and gates sit at tested points

The markers follow Tasks 1, 3, 5, 7, 8, 11, 13, 15, 16 and 18 (lines 90, 112, 125, 141, 151, 190, 215, 259, 270, 290), each after a validated group. No task pushes or merges. The parent architecture restates no NFR, so no load-test task is needed.

Reviewer: haiku-xhigh, run 1

### [NOTE] Kalshi "settled" is not a stored status

Task 1 says "a settled market" (line 87), and line 225 says the same. The `kalshi.markets` status CHECK (market/schema/migrations/kalshi.py:61-62) accepts the `MarketStatus` values (data/kalshi/constants.py:104), where the settled state is `finalized`. A seed with `status='settled'` fails. Write `finalized`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 1 misstates what `seed_instrument` takes, and omits `tick_size` and `lot_size`

Line 81 says the UPDATE covers columns `seed_instrument` does not take, including `trading_calendar_id`. `seed_instrument` inserts it (seed.py:40-48, always NYSE). The UPDATE still works. Line 81 also omits `tick_size` and `lot_size`, which Task 4's "one row with every column" (line 118) needs set to exercise the decimal path. Production has them null (slice design line 154), so the test has to set them.

Reviewer: haiku-xhigh, run 2

### [NOTE] `client_for` cannot build the client Task 14 asks for

Line 231 asks for `raise_server_exceptions=False`. `client_for` (api.py:68-71) builds `TestClient(create_app(...))` with no argument. Say to build `TestClient(create_app(...), raise_server_exceptions=False)` directly. Without the flag the test client re-raises, and the sanitized 500 (app.py:333-340) is never seen.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 5's "not an array" branch has no case

Line 122 says a document whose `price_ranges` is not an array gives an empty result. Line 123 tests a missing key and JSON `null`, not a string or object. Add one case.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 9 adds a decimal formatter beside an existing one

Line 156 adds `format(value, "f")` for equity and Kalshi decimals. `price_text` (tick_format.py:31-38) does the same with `normalize()`, which drops trailing zeros. The two differ only in trailing zeros, and D3 (line 154) needs `0.01000000` kept. Put the no-normalize form in one helper beside `price_text`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Several files Tasks 5, 6 and 8 add to are already past ~300 lines

get_plan.py is 358 lines and Task 6 adds `resolve_contract`. serve_catalog.py is 304 lines and Task 5 adds `price_steps`. responses.py is about 390 lines and Task 8 adds a field. The rule says ~300 lines "where practical." Put the new functions in new modules, or say why not.

Reviewer: haiku-xhigh, run 2

### [NOTE] The contract-ambiguity message names CLI flags for an HTTP client

`_one` raises `ContractAmbiguous` with "give --start/--end that separate them." Task 14 returns it verbatim (line 230), which D7 intends (slice design line 238). Task 15's note (line 250) says the advice is for the bars route, as the design requires. No code change is needed. The note stops a reviewer from reading it as a bug.

Reviewer: haiku-xhigh, run 2

### [NOTE] A product in the tick database but not in the universe gives `422`

`_entry_for` raises `TickPreflightError`, which `tick_errors` maps to `422` (tick_access.py:260-263). D7 has no row for this case. It cannot happen in normal use, because ingestion works from the universe. If it happens, the data is damaged, and D7's "contradictory data" rule says `500`.

Reviewer: haiku-xhigh, run 2

### [NOTE] The Task 2 key-for-key target is a truncated example

The SPY example in the design says "`fields` shortened to its first entry" (slice design line 281). Line 99 asks the test to match it "key for key." The test needs the full field list from D6 (slice design lines 222-226). Name that source.

Reviewer: haiku-xhigh, run 2

### [NOTE] The capture-date form is not given

`test_every_curl_block_is_followed_by_a_capture_date` requires `*Captured YYYY-MM-DD` within 2000 characters after each `sh` curl block in the two documents. Task 15 (lines 243-251) asks for "captured examples with their dates" without this form. A long JSON block can push the date past 2000 characters. State the form and the placement.

Reviewer: haiku-xhigh, run 2

### [PASS] Every Test Cases line has a covering task

I mapped all 28 lines (423-450) to tasks. Tasks 9 and 10 cover the builder cases (427-440, 448). Task 11 covers the Kalshi cases (441-444). Task 12 covers 447. Tasks 6 and 14 cover the contract-symbol, tick-down, `ESA1`, `%5ETNX` and 422 cases (423-426, 430, 438, 445-446, 449-450).

Reviewer: haiku-xhigh, run 2

### [PASS] Sequencing is acyclic and commit markers sit at tested points

Each task uses only earlier tasks: `MarketId` (Task 2) before the refusal (Task 8), the refusal before the resolver (Task 12), builders (9-11) before the reads (13). The ten markers (lines 90, 112, 125, 141, 151, 190, 215, 259, 270, 290) follow working, tested states. Task 14 has none, which line 238 states. Task 14's marker would fit once the artifact moves into it.

Reviewer: haiku-xhigh, run 2

### [PASS] The existing-code claims the plan relies on hold

`_held` has one caller, `contract_plan` (get_plan.py:265), and no test imports it. `_candidates` accepts `None` for both bounds (get_plan.py:188-189), so `resolve_contract` needs no range. `tick_errors` maps `ContractNotFound` to 404 (tick_access.py:256-257), as Task 12 says. `available_ranges` checks out its own connection (latest_bars.py:79). `tape_facts` returns `None` without a trades row (serve_timeseries.py:133-134). The candle route uses `COLLECTED_CANDLE_PERIOD` for every period (routes/kalshi_timeseries.py:156), so one `candle_coverage_from` serves `1m`, `1h` and `1d`. `AssetClass` has only EQUITY and INDEX, so "every AssetClass a market" can hold. The three `deps` providers the design lists all exist (deps.py:33, 82, 93).

Reviewer: haiku-xhigh, run 2

### [PASS] The gates accept the planned changes

`check_openapi_additive` fails only on removals, so new enum members and new properties pass. `check_api_docs` parses the multi-line endpoint marker (check_api_docs.py:106-109) and checks `errors` as a subset of declared statuses. The planned marker (slice design lines 300-302) parses.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 26699 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 182
- Tokens — prompt / cached / cache write / completion / reasoning: 16601462 / 15982278 / 619014 / 336992 / not computed
- Duration: 1352.0 s
- Cost: $1.96
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Task numbers are the new ones: the route is Tasks 14 to 16, the documents 17 to 19, validation 20, the issue comment 21.

- F001: fixed. Task 1 adds the fixture `instruments_tick_db`: `seed_september_roll`, the terms it leaves null, an earlier provider-bar session, a GC outright and a symbol on two instruments. It names the `TICK_PRICE_SCALE` storage. Tasks 6, 15 and 16 use it.
- F002: fixed. The delisted equity with a date has the symbol `GC`, and Task 15 tests bare `GC` and each market's answer.
- F003: fixed. Task 16 tests a primary `OperationalError` (`500`), also after the tick reads of a futures request; Task 14 states that no primary read is inside `tick_errors`. Task 13 tests a calendar with no sessions and a held date with no calendar row. A session on a closed holiday is not tested: only `calendar_days` checks that, and this route never calls it.
- F004: fixed. The comment is Task 21, after validation (Task 20). They share the last commit.
- F005: fixed. Task 16 builds `TestClient` in the test with `raise_server_exceptions=False`; Task 15 builds its own app and sets the excluded categories after the client is entered.
- F006: fixed. The id-to-bars criterion has a test (last case of Task 15); the no-literals criterion is named as a code read in Task 20.
- F007: fixed. Split into the route with its tick-down tests (14), every kind with the tick database up (15) and failing reads (16).
- F008: fixed. Split into the pins and artifact (moved to 14), the capture and reference (17), and agents, shape test and changelog (18).
- F009: fixed. Tasks 12 and 14 and the design's Data Flow step 2 say the futures lookup applies only when `market` is absent or `cme_futures`. Task 12 has the unit cases.
- F010: fixed. Task 14 regenerates the artifact, moves both pins and adds minimal entries to both documents, so the docs gate passes and the task has its own commit.
- F011: fixed. Task 1 names `write_minute_data_bulk` and lists the views to refresh, in order.
- F012: fixed. Task 3 pins each market's `served_from` tokens and field lists; Task 15 checks the response's keys.
- F013: fixed with F007 and F008.
- F014: fixed. Task 18 removes the count from §7 and says only the sets with a marker are checked.
- F015: fixed with F011.
- F016: fixed. Task 1 says `seed_instrument` always sets the NYSE calendar and the `UPDATE` nulls it.
- F017: fixed. The wrong line is gone; the fixture names `instrument_class` and `definition_unit`.
- F018: no change. The design's Interfaces Required lists `get_universe_edges`.
- F019: fixed with F011. The views are listed; nothing is imported from a test module.
- F020: no change. The second ledger read takes 5 ms or less, and one read for both families is simpler.
- F021: fixed. Bare `ES` is in the tick-down cases of Task 14.
- F022: no change. The file can be made again from `main` with the command in Task 0.
- F023: no change. No symbol is on two instruments in the production tick database (checked 2026-12-26), and D7 decides the `422`.
- F024: fixed. Task 7 says to patch `missing_migrations`, as the test beside it does.
- F025: fixed. The claim that the design is updated to match is removed.
- F026: no change.
- F027: no change.
- F028: no change. Separate tasks keep one concern each; the commits are the same.
- F029 to F033: pass, no change.
- F034: fixed. The settled market is seeded as `finalized`.
- F035: fixed. See F016; `tick_size` and `lot_size` are in the `UPDATE`.
- F036: fixed with F005.
- F037: no change. The three inputs take the same `jsonb_typeof` branch, and two of them are tested.
- F038: no change. `price_text` takes a scaled integer, not a `Decimal`; the new form is one standard call.
- F039: no change. The limit is "where practical", and the additions are one function each, beside the helpers they use.
- F040: no change. The design (D7) and Task 17 cover it.
- F041: no change. It cannot occur: ingestion only takes products from the universe.
- F042: fixed. Task 2 names D6 as the source of the full field list.
- F043: no change. An existing test enforces the form and names it when it fails.
- F044 to F047: pass, no change.
