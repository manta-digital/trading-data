---
docType: review
layer: project
reviewType: slice
slice: instrument-metadata-endpoint-one-shape-for-every-market
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: ddc189185862a0d6f1411752ecef256e888aab6c
reviewedBlob: 121a1c2daa00f8d2df8411bafdb700ba14cea9d5
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md"
    chars: 29768
    sha256: 5d21121da004bd711ada944ea1eead2064fb3c910ec41730d7d8d9d2387898ca
    whole: true
  - key: against
    path: "project-documents/user/architecture/180-arch.data-serving.md"
    chars: 27774
    sha256: f789edb0b6ba2ffca32167f2b3b3cfe24d0973bd088f967c2b8feb11e16646d3
    whole: true
filesRead:
  - "src/manta_trading/market/calendar_days.py"
  - "src/manta_trading/api_server/tick_access.py"
  - "src/manta_trading/api_server/app.py"
  - "src/manta_trading/api_server/admission.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/api_server/deps.py"
  - "src/manta_trading/data/tick/get_plan.py"
  - "src/manta_trading/data/tick/roll_inputs.py"
  - "src/manta_trading/data/tick/catalog_reads.py"
  - "src/manta_trading/data/kalshi/serve_catalog.py"
  - "src/manta_trading/data/kalshi/serve_timeseries.py"
  - "src/manta_trading/api_server/routes/kalshi_timeseries.py"
  - "src/manta_trading/data/kalshi/serve_candle_periods.py"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/api_server/models/kalshi_timeseries.py"
  - "src/manta_trading/data/tick/time_bar_source.py"
  - "src/manta_trading/market/schema/migrations/kalshi.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "test/unit/api_server/test_openapi_error_contract.py"
  - "scripts/check_openapi_additive.py"
  - "scripts/check_api_docs.py"
  - "src/manta_trading/api_server/models/futures_ticks.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/api_server/routes/symbols.py"
  - "project-documents/user/architecture/180-slices.data-serving-api.md"
  - "src/manta_trading/api_server/queries.py"
  - "src/manta_trading/api_server/models/futures_catalog.py"
  - "src/manta_trading/data/tick/universe.py"
  - "scripts/dump_openapi.py"
  - "test/unit/api_server/test_openapi_operations_schema.py"
  - "src/manta_trading/api_server/routes/calendars.py"
  - "src/manta_trading/api_server/models/futures.py"
  - "src/manta_trading/data/tick/status_reads.py"
searches:
  - "grep 194|instrument in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep def (calendar_by_id|session_span|has_extended_hours|session_bounds|contracts_for|held_session_bounds|_held|held_sessions|fetch_market|market_context|tape_facts|tape_filtered|get_universe_edges|get_db_pool|get_db|tick_connection|tick_checkout)\\b|class (CalendarDataError|RefusalReason|ErrorResponse|Ba\u2026 in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/api_server/**/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep 194 in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep _held\\b|held_sessions|held_session_bounds in /home/manta/source/repos/manta/trading-data"
  - "grep price_ranges|settlement_ts|settlement_value_dollars|open_time|close_time|tick_size|lot_size|trading_calendar_id|first_listing_date|delisted_date|delisted_at_eodhd|asset_class|unit_of_measure|contract_multiplier|activation_ns|expiration_ns|tick_ingest_ledger|CREATE (UNIQUE )?INDEX|PRIMARY KEY in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep COLLECTED_CANDLE_PERIOD|price_ranges|\\bperiod\\b.*(1440|60)\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep CREATE TABLE[^;]*\\b(instruments|tick_definition|tick_ingest_ledger|kalshi\\.markets|markets)\\b|ADD COLUMN (tick_size|lot_size|currency|trading_calendar_id|first_listing_date|delisted_date|settlement_ts|open_time|close_time|status|result)\\b|tick_size|lot_size in /home/manta/source/repos/manta/trading-data"
  - "grep price_ranges|tick_ingest_ledger|FAMILY_LEDGER\\s*[:=]|trading_calendar_id TEXT|lot_size|tick_size\\s+(NUMERIC|numeric|DOUBLE|REAL|double) in /home/manta/source/repos/manta/trading-data"
  - "grep stamp\\s*:\\s*BarStamp|stamp: BarStamp|stamp\\b.*=\\s*BarStamp|period_end.*BarStamp in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep price_ranges|settlement_ts|settlement_value_dollars in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep tick_size|lot_size|trading_calendar_id|first_listing_date|delisted_date|currency|CREATE TABLE.*instruments|tick_ingest_ledger|CREATE TABLE.*kalshi|kalshi\\.markets in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep price_ranges in /home/manta/source/repos/manta/trading-data"
  - "grep FAMILY_LEDGER|ledger_units|def ledger_units|SchemaFamily\\.|_LEDGER\\s*= in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick/schema_families.py"
  - "grep MARKET_DOC\\s*=|TICK_LEDGER_TABLE\\s*=|BAR_LEDGER_TABLE\\s*=|STATISTICS_LEDGER_TABLE\\s*= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep price_ranges in /home/manta/source/repos/manta/trading-data/test/fixtures/kalshi/market.json"
  - "grep TICK_LEDGER_TABLE|BAR_LEDGER_TABLE in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick"
  - "grep endpoint:|params:|errors: in /home/manta/source/repos/manta/trading-data/docs/api/reference.md"
  - "list_files scripts/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep argv|argparse|add_argument|sys\\.argv|--check|additions only|consistent over|def main|paths\\b.*len|endpoint: in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep def _check_|def check_|enum|errors|params|\\b500\\b|missing|reference\\.md|agents\\.md in /home/manta/source/repos/manta/trading-data/scripts/check_api_docs.py"
  - "grep <!-- from: |^#{2,3} .*(2\\.7|glossary|Glossary|Error|error)|served_from|calendar_horizon in /home/manta/source/repos/manta/trading-data/docs/api"
  - "grep <!-- endpoint: in /home/manta/source/repos/manta/trading-data/docs/api/agents.md"
  - "grep \"/api/v1/[^\"]*\":\\s*\\{ in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep tick_connection|tick_access|dependency_overrides|MT_TICK_DB_URL|tick_db_url in /home/manta/source/repos/manta/trading-data"
  - "grep tick_db|tick_url|tick_db_url|mt_tick_db|MT_TICK|\"tick_db\" in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep calendar_url\\s*=|state\\.calendar_url|app\\.state\\.calendar_url in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep bid_px|ask_px|bid_sz|ask_sz|yes_price_dollars|count_fp|open_dollars|previous_dollars|mean_dollars|volume_fp|open_interest_fp|first_session|min_price_increment|def _fixed|: Decimal|: str = |sessions:|contracts:|open_time:  in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models"
  - "grep class (FuturesBar|FuturesTimeBar|TimeBar|Bar|FuturesBarsResponse|ContractRecord|FuturesContract)\\w*|open: |close: |volume: |price: |size:  in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models"
  - "grep TICK_UNIVERSE\\b.*(=|:)|class TickUniverseEntry|^\\s*product:\\s in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^def |^async def |^class |^[A-Z_]+ = |^[A-Z_]+: Final in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/queries.py"
  - "grep first_data_date\\s+DATE|ADD COLUMN IF NOT EXISTS first_data_date|first_data_date\\s+(DATE|TIMESTAMP) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep app\\.routes|len\\(.*routes\\)|route_paths|\\.routes\\b in /home/manta/source/repos/manta/trading-data/test"
  - "grep UNIQUE\\s*\\(\\s*symbol|UNIQUE \\(symbol|instruments_symbol_key|ON instruments \\(symbol\\)\\s*WHERE|CREATE UNIQUE INDEX[^;]*instruments|reused|one row per symbol|same symbol in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^TICK_UNIVERSE\\b|TICK_UNIVERSE: |TICK_UNIVERSE =|TickUniverseEntry\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^        \"[A-Z0-9]{1,4}\",$ in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick/universe.py"
  - "grep fetchone\\(\\)|_INSTRUMENT_SQL|def _fetch_instrument|UtcIso\\s*=|def utc_iso|strftime|isoformat\\(|Z\"\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep ^OUTAGES|^READ_FAILURES|OUTAGES\\s*[:=]|READ_FAILURES\\s*[:=]|OUTAGES = \\(|READ_FAILURES = \\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/tick_access.py"
  - "grep tick_errors\\(|read_tick\\(|tick_connection\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes"
  - "grep OUTAGES\\b.*=|^\\s*OUTAGES\\b|READ_FAILURES\\b.*= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def serve\\(|command\\(\\\"serve\\\"|name=\\\"serve\\\"|class HealthResponse|status: |tick_db:  in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files src/manta_trading/api_server/**/*.py in ."
  - "grep TICK_UNIVERSE|def tick_connection|def tick_checkout|async def get_db_pool|def get_universe_edges|def get_db\\b in src/manta_trading"
  - "grep def calendar_by_id|def has_extended_hours|def session_span|class CalendarDataError|def session_bounds|holidays_seeded_through in src/manta_trading"
  - "grep def contracts_for|def held_session_bounds|def _held|_held\\(|def fetch_market|def market_context|def tape_facts|def tape_filtered|def price_steps|step in src/manta_trading"
  - "grep class RefusalReason|class ErrorResponse|BarStamp|ambiguous|class .*StrEnum|Literal\\[\"period_start\"|stamp: |NOT_FOUND_RESPONSE|reason:  in src/manta_trading/api_server"
  - "grep exception_handler|QueryCanceled|TickServiceUnavailable|CalendarDataError|RefusalError|def _error|ErrorResponse|_refusal in src/manta_trading/api_server/app.py"
  - "grep _held\\b|get_plan\\._held|tick_connection|dependency_overrides|EXPECTED_ARTIFACT_PATH_COUNT|NOT_FOUND_ROUTES|ErrorResponse|RefusalReason|check_openapi_additive|check_api_docs in tests"
  - "grep class ContractAmbiguous|class ContractNotFound|class Shape\\b|class Shape\\(|^class Shape|class CatalogContract|class ResolvedRef in src/manta_trading"
  - "list_files scripts/*.py in ."
  - "list_files **/test_openapi_*.py in ."
  - "grep _held|tick_connection|tick_checkout|session_bounds|held_session_bounds|get_plan|contracts_for|fetch_market|market_context|tape_facts|price_ranges|instrument_facts|calendar_facts in test"
  - "grep min_price_increment|unit_of_measure|contract_multiplier|expiration|first_session|bid_px|bid_sz|yes_price_dollars|count_fp|volume_fp|open_interest_fp|coverage_from|settlement_value_dollars|settlement_ts|previous_price|mean_price|yes_bid|class CandlePrice|class CandleRecord|class TradeRecord|class Bar\u2026 in src/manta_trading/api_server/models"
  - "grep unit_of_measure_qty|contract_multiplier|min_price_increment|price_ranges|tapered|\"step\"|'step'|\\bstep\\b.*Decimal in src/manta_trading"
  - "grep price_ranges|tapered_deci_cent|deci_cent in ."
  - "grep tick_size|lot_size|first_listing_date|delisted_date|delisted_at_eodhd|trading_calendar_id|IPNT|TRYOZ|unit_of_measure in src/manta_trading/market/schema"
  - "grep _MARKET_SELECT|CREATE TABLE IF NOT EXISTS kalshi\\.markets|kalshi\\.markets \\(|raw\\s+JSONB|raw JSONB|settlement_ts|settlement_value_dollars|class MarketRow in src/manta_trading"
  - "grep _held|held_sessions|tick_checkout|instrument_resolve|instruments\\.py|api_server/routes/instruments|instrument_build|instrument_profiles|MarketId|AdjustmentBasis|EndKind in src/manta_trading"
  - "grep COLLECTED_CANDLE_PERIOD|period_minutes|CANDLE_PERIODS|ALLOWED_PERIOD|VALID_PERIOD in src/manta_trading"
  - "grep <!-- endpoint:|^#{1,4} .*(2\\.7|3\\.4|Glossary|glossary|capabilit)|^## |^###  in docs/api"
  - "grep class BarStamp|class Granularity|class CycleGranularity|class SessionMode|PERIOD_START|PERIOD_END|M1 =|D1 =|TICK in src/manta_trading/constants.py"
  - "grep asset_class|eodhd_type in src/manta_trading/market/schema/migrations/index_symbols.py"
  - "grep \\b_held\\b|tick_connection|tick_access import|from manta_trading.api_server.tick_access in test"
  - "grep 'index'|\"index\"|INDEX|currency VARCHAR|currency\\s+VARCHAR|ADD COLUMN IF NOT EXISTS currency in src/manta_trading"
  - "grep MT_TICK_DB_URL|\"--port\"|\"--host\"|def serve in src/manta_trading"
  - "grep 194|instrument-metadata|instruments/\\{|GET /api/v1/instruments|issue #52|#52|#11\\b|#91|#41 in project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep instrument|metadata|Instrument in project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep outright|OUTRIGHT|is_spread|SPREAD|instrument_class ==|InstrumentClass|class SpreadKind|spread in src/manta_trading/data/tick"
  - "grep calendar_id|calendar_url|trading_calendar|CME_EQUITY|CME_METALS in src/manta_trading/api_server/routes/futures_catalog.py"
  - "grep tick_db|\"status\"|DB_OK|db:  in src/manta_trading/api_server/routes/health.py"
  - "grep \"--port\"|\"--host\"|default=|port:|host: in src/manta_trading/cli/commands/serve.py"
  - "grep \"CME_EQUITY\"|CME_EQUITY_CALENDAR|CME_METALS_CALENDAR|calendar_for_product|calendar_id_for|PRODUCT_CALENDAR|product_calendar in src/manta_trading"
  - "grep delisted_date|delisted_at_eodhd in src/manta_trading/data/universe"
  - "grep class BarRecord|open: float|open: |volume: |class SessionDay|open_time: |class FuturesContractsResponse|contracts: list|held:  in src/manta_trading/api_server/models"
  - "grep RefusalReason|ErrorResponse|ambiguous|calendar_horizon in test"
  - "grep <!-- from:  in docs/api"
  - "grep set\\(RefusalReason|list\\(RefusalReason|for r in RefusalReason|RefusalReason\\)|ErrorResponse\\.model_fields|ErrorResponse\\.__annotations__|model_fields\\) in test"
  - "grep class TickLineState|^\\s+OK = |UtcIso = |UtcIso =|def utc_from_ns|isoformat\\(timespec|strftime\\( in src/manta_trading"
turns: 152
promptTokens: 10281132
cachedTokens: 9706127
cacheWriteTokens: 574879
completionTokens: 322427
durationSeconds: 1343.5
costUsd: 1.586469
runId: run-20261226-p4-487288d6
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: architecture
    summary: "Derived-value rules in the API layer go beyond the architecture's exception"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:83"
    conflictsWith: "project-documents/user/architecture/180-arch.data-serving.md"
  - id: F002
    severity: concern
    category: under-specification
    summary: "The futures bar-family held sessions are never read"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:96-98"
  - id: F003
    severity: concern
    category: error-handling
    summary: "A tick outage during a read becomes a 500, not a 503"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:237"
  - id: F004
    severity: concern
    category: api-contract
    summary: "`fields` declares `float64` for values the wire sends as strings, integers or lists"
    location: "src/manta_trading/api_server/models/responses.py:69"
  - id: F005
    severity: concern
    category: docs
    summary: "agents.md needs an endpoint marker, which the docs gate requires"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:308"
  - id: F006
    severity: concern
    category: data-integrity
    summary: "An equity symbol with two `instruments` rows is not handled"
    location: "src/manta_trading/market/schema/migrations/minute.py:1142"
  - id: F007
    severity: concern
    category: duplication
    summary: "Contract-symbol resolution and its ambiguity error already exist"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:94"
  - id: F008
    severity: concern
    category: data-integrity
    summary: "`listing` ignores `first_data_date`, which the code uses as the lifecycle anchor"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:192"
  - id: F009
    severity: concern
    category: integration
    summary: "The route's registration and two shared types' files are missing from the component table"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:78-89"
  - id: F010
    severity: concern
    category: operator-walk
    summary: "The verification walkthrough cannot run as written in three places"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:337"
  - id: F011
    severity: concern
    category: docs
    summary: "The architecture update omits 503"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:309"
  - id: F012
    severity: concern
    category: integration
    summary: "The consumer's breaking differences are deferred to a release step nobody owns"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:315"
  - id: F013
    severity: concern
    category: hidden-dependency
    summary: "Frontmatter dependencies omit slices 231 and 187"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:6-10"
  - id: F014
    severity: concern
    category: proportionality
    summary: "The design is heavier than an effort-2/5 slice needs"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:86"
  - id: F015
    severity: concern
    category: performance
    summary: "The performance claim omits the tick-ledger reads"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:470"
  - id: F016
    severity: concern
    category: concurrency
    summary: "The tick connection's release point is not stated"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:98-102"
  - id: F017
    severity: concern
    category: contract
    summary: "`fields` is one flat list, not keyed to `served_from` tokens"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:212-226"
  - id: F018
    severity: concern
    category: contract
    summary: "Kalshi `end_of_life` is named two different ways"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:186"
  - id: F019
    severity: concern
    category: reuse
    summary: "The equity `available` ranges are built by a route-private closure, so \"reusing\" them means duplicating them"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:70"
  - id: F020
    severity: concern
    category: dependency
    summary: "Several dependencies the design relies on are not in Interfaces Required"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:68-72"
  - id: F021
    severity: concern
    category: walkthrough
    summary: "No step regenerates `docs/api/openapi.json`, and the walkthrough and tests need it regenerated"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:337"
  - id: F022
    severity: concern
    category: test-coverage
    summary: "The contract-shaped equity case that normal use depends on has no Test Case"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:421-444"
  - id: F023
    severity: concern
    category: proportionality
    summary: "Proportionality: the design restates other documents and the issue thread"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:217-226"
  - id: F024
    severity: concern
    category: proportionality
    summary: "Proportionality: a new calendar read duplicates three existing ones, and edge-case prose duplicates Test Cases"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:86"
  - id: F025
    severity: note
    category: api-contract
    summary: "Instants are spelled differently from the futures catalog the design says it matches"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:293"
  - id: F026
    severity: note
    category: error-handling
    summary: "The 504 body's advice does not fit this route"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:238"
  - id: F027
    severity: note
    category: doc-consistency
    summary: "Two renames are named, but only one exists"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:461"
  - id: F028
    severity: note
    category: docs
    summary: "The docs gate does not pin the new enum token sets or the unit constant"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:145-156"
  - id: F029
    severity: note
    category: api-contract
    summary: "Two ambiguity refusals have different shapes"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:236"
  - id: F030
    severity: note
    category: under-specification
    summary: "Product prefix collisions are unspecified"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:135"
  - id: F031
    severity: note
    category: layering
    summary: "The API would import a planning module for a read"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:88"
  - id: F032
    severity: note
    category: verification
    summary: "One success criterion has no check"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:343"
  - id: F033
    severity: pass
    category: verification
    summary: "Named reads, modules and models exist as described"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:66-72"
  - id: F034
    severity: pass
    category: verification
    summary: "Existing-test pins match the design's list"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:305-306"
  - id: F035
    severity: pass
    category: verification
    summary: "Kalshi and bar-stamp facts match"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:158"
  - id: F036
    severity: pass
    category: verification
    summary: "Checkout failures map to 503, and the pool opens without waiting"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:401-407"
  - id: F037
    severity: pass
    category: verification
    summary: "Scope and dependency direction are consistent with the plan"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:46-58"
  - id: F038
    severity: note
    category: design-consistency
    summary: "Data Flow step 1 reads both primary rows unconditionally; step 3 says `market` skips the other lookup"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:93-95"
  - id: F039
    severity: note
    category: walkthrough
    summary: "Walkthrough step 4's second market has no command"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:384"
  - id: F040
    severity: note
    category: contract
    summary: "The instant spelling differs from the futures routes"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:293"
  - id: F041
    severity: note
    category: walkthrough
    summary: "Walkthrough step 8's expected text does not match the script's output"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:415"
  - id: F042
    severity: note
    category: integration
    summary: "The SPY example's calendar reach is narrower than its bars"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:343"
  - id: F043
    severity: note
    category: dependency
    summary: "Frontmatter omits slice 231, which the design consumes"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:6-10"
  - id: F044
    severity: note
    category: contract
    summary: "The index profile lists a `split_dividend` basis"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:155"
  - id: F045
    severity: note
    category: contract
    summary: "`served_from` is defined as a guarantee and conceded as conditional"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:197"
  - id: F046
    severity: note
    category: test-coverage
    summary: "The fixed-order rule for ambiguous ids is never stated"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:422"
  - id: F047
    severity: note
    category: plan-accuracy
    summary: "The `_held` rename wording overstates the change"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:461"
  - id: F048
    severity: note
    category: dependency
    summary: "The `markets` field needs its plumbing named, and the shared error model would take an instrument enum"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:241"
  - id: F049
    severity: note
    category: contract
    summary: "The Kalshi tick rule says \"only one\" in one place and \"distinct\" in another"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:170"
  - id: F050
    severity: note
    category: process
    summary: "The trading-engine handoff has no owner in this slice"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:315"
  - id: F051
    severity: pass
    category: test-coverage
    summary: "The existing OpenAPI pins are listed for update"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:305-306"
  - id: F052
    severity: pass
    category: dependency
    summary: "The named functions exist with the stated signatures"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:68-72"
  - id: F053
    severity: pass
    category: error-handling
    summary: "The route is read-only, so no partial state can be left behind"
    location: "project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:104-106"
---

# Review: slice — slice 194

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 29 findings | $0.7982 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 29 findings | $0.7843 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 29 → 24 findings | $0.0040 |

## Findings

### [CONCERN] Derived-value rules in the API layer go beyond the architecture's exception

`instrument_build.py` holds the D3–D6 rules: the IPNT/TRYOZ multiplier mapping (line 175), the Kalshi single-step tick rule (line 177), `held_through` as a min of two bounds (line 161) and the `served_from` lower-bound semantics (lines 201–206). The architecture's Thin Wrapper principle (arch lines 36–45) and "Aggregation or computation — the API serves stored data" (arch line 370) permit derived fields only through named, per-slice exceptions (191, 192, 193). The design's general exception at line 309 covers instants but not the multiplier mapping, the taper rule or the min-of-bounds. Move the rules to the data or market layer, or have the architecture exception name each derived field.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Business rules sit in the API layer, and the planned architecture amendment does not cover what they compute" (project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:83)

The architecture says "the API does not contain business logic" and that new query capability goes to the data access layer first (lines 36-45). Its "Aggregation or computation" exclusion names only the 191, 192 and 193 exceptions (line 370). The builders compute: the futures multiplier from `unit_of_measure_qty` through an IPNT/TRYOZ constant (line 175), tick-size selection (lines 170, 177), the delisting instant as 00:00 of the next calendar day (line 192), `held_through` as the earlier of last session and holiday bound (line 161), and `served_from` as a minimum across ledgers (lines 199-203). Slices 191-193 set a precedent for derived fields in `api_server`, so the placement can stand. But the planned amendment (line 309, "composes stored facts and turns stored dates into instants") covers none of these. The architecture's Relationship section (line 379, "both paths return the same stored data") is also untrue for these derived terms. Fix: name each derivation in the exception and in the Relationship note, or move the rules to `market/` and keep the builder a serializer.

### [CONCERN] The futures bar-family held sessions are never read

Step 4 takes "first held session per family" from `contracts_for` rows. But `contracts_for`'s `held` reads only `tick_ingest_ledger` (`src/manta_trading/data/tick/catalog_reads.py:31-38`). The bar tokens need the BAR_1M family, whose ledger is `tick_bar_ledger` (`schema_families.py:43-46`). Name the call: `_held(conn, iid, family)` (`get_plan.py:225`) for a contract, or `held_session_bounds(conn, shape, family)` (`roll_inputs.py:95`) for a product, which needs a `Shape` from `shape_of(entry)`. Test Case line 438 cannot be met without this read.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The bar-token `served_from` for futures has no single defined read" (project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:202)

Line 202 says bar tokens read "the tick and provider-bar ledgers, as the bars route's default range does". The reads the design names define "held" by record presence: `_held` and `held_session_bounds` count records (`get_plan.py:225-238`, `roll_inputs.py:95-108`), and `contracts_for.held` is tick-tier only (`catalog_reads.py:31-38`). The default range it cites uses verdicts, meaning sessions whose provider verdict is COMPLETE (`data/tick/time_bar_source.py:40-53`). The two differ when a provider session is partly loaded, so the same id can get different bar tokens. Fix: name the read for each family and state which definition `served_from` uses. Walkthrough step 3 is the check.

### [CONCERN] A tick outage during a read becomes a 500, not a 503

The 503 row cites "the futures routes' body". The design covers only checkout (`tick_connection` → `_checkout`, `api_server/tick_access.py:166-187, 202-213`). Every futures route wraps tick reads in `with tick_errors(app):` (e.g., `routes/futures_catalog.py:70, 96, 121`), which maps `OUTAGES` (`psycopg.OperationalError`, `data/tick/line_state.py:30`) to `TickServiceUnavailable` (`tick_access.py:246-263`). Without it, a connection dropped during `contracts_for` or the held read reaches the catch-all handler (`app.py:333-340`) as a 500. State that tick reads run under `tick_errors(app)`, and add a Test Case line for a read that fails after checkout.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Tick-read failures after checkout are not mapped to 503; the design names no error mapping for tick reads" (project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:231-239)

The futures routes map tick read failures through `tick_errors(app)` (`src/manta_trading/api_server/tick_access.py:246-263`). `OUTAGES` becomes `TickServiceUnavailable` (503). `TickPreflightError` subclasses, including `ContractAmbiguous` and `ContractNotFound`, become 422 and 404 (`data/tick/get_plan.py:48-52`). `QueryCanceled` stays a 504. The design says only "unavailable → 503" and `tick_checkout(app)` (line 89). Checkout failures are covered by `_checkout` (`tick_access.py:166-187`). A connection lost or a statement failing inside `contracts_for`, `held_sessions` or `held_session_bounds` would reach the global handler and return a generic 500 (`api_server/app.py:333-340`). The contract-collision 422 (line 236) has no named exception. The D7 table also has no row for primary pool timeout or primary DB failure. Fix: state that every tick read runs inside `tick_errors(app)`, and add rows for mid-read tick failure (503) and primary failure (sanitized, logged 500).

### [CONCERN] `fields` declares `float64` for values the wire sends as strings, integers or lists

Line 215 declares every field `value_type: float64`. Equity bars send `volume` as `int` (`responses.py:69`), as do futures bars (`models/futures.py:114`) and futures tick bars (`models/futures_tick_bars.py:49`). Futures bar prices are `str` (`models/futures.py:110, 113`). Kalshi candle and trade prices are `Decimal`, which serialize as strings (`models/kalshi_timeseries.py:36-55, 164-166`; arch lines 238–240). Futures ticks are columnar fixed-point `list[int | None]` (`models/futures_ticks.py:61-67`). Line 292 says "Terms and prices are decimal text", which conflicts with equity bar prices as JSON floats (`responses.py:65-68`). Declare each field's real wire type, or say that `value_type` is the canonical type rather than the wire type.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`fields` declares every value `float64`, but the served values are decimal text, scaled integers and integers" (project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:215)

Line 215 says every field is `value_type: float64`. Line 292 says terms and prices are decimal text, and the plan (`user/architecture/180-slices.data-serving-api.md` line 52) says "numbers are decimal text". The served shapes disagree with the table:
- Futures bars: `open` is text and `volume` is an int (`src/manta_trading/api_server/models/futures.py:110-114`).
- Futures ticks: `price` and `bid_px` are integers scaled by `price_scale` (`models/futures_ticks.py:61-67`, `:128-129`).
- Kalshi prices and sizes are `Decimal`, serialized as strings (`models/kalshi_timeseries.py:36-39`, `:78-79`, `:164-165`; `docs/api/reference.md` §2.3, line 107).
- Equity `volume` is an int (`models/responses.py:69`), so the "sizes, volumes false" rule also mistypes it.
Fix: give each field an encoding (`float64`, `decimal_text`, `int`, or `scaled_int` with `price_scale`) and state which encoding each market uses.

### [CONCERN] agents.md needs an endpoint marker, which the docs gate requires

Line 308 asks only for "a capability entry" in agents.md. `scripts/check_api_docs.py:407-421` requires every declared path to be documented in both `reference.md` and `agents.md`, each with its own `<!-- endpoint: -->` block. agents.md has one for each of the 30 paths (`docs/api/agents.md:51-556`). Without the block, `check_api_docs.py --check` fails, and walkthrough step 8 ("consistent over 31 paths", line 415) cannot pass. Add the agents.md marker and say which document the marker at lines 295–301 goes in.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The docs gate needs an endpoint marker in `agents.md` too; the design adds one only for `reference.md`" (project-documents/user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md:308)

`check_api_docs.py` requires every declared path to be documented in both files (`scripts/check_api_docs.py:407-436`). `docs/api/agents.md` carries a marker for each route (lines 51-556). The design shows one marker (lines 298-300) without naming a file, and describes the `agents.md` change only as "a capability entry". Without a marker there, `check_api_docs.py --check` (success criterion line 338) fails with "declared but not documented". Fix: say the marker goes in both files, and that the new capability heading carries it.

### [CONCERN] An equity symbol with two `instruments` rows is not handled

The design says the resolver returns "the one match" (line 81), the equity read is "one statement over instruments by symbol" (line 85), and step 1 reads "the instruments row for the id" (line 93). `symbol` has no UNIQUE constraint and its index is non-unique; only `canonical_id` is unique. `data/base/instrument_registry.py:218` says "multiple venues may list the same symbol". The existing `/symbols/{symbol}` route takes `fetchone()` on `WHERE symbol = %s` with no ORDER BY (`api_server/routes/symbols.py:65-70, 146-148`), so duplicates already return an arbitrary row. D1 covers collisions between markets only. Decide the rule for two rows in one market (the route's only key is the symbol, so a 422 needs a way to pick one) and add a Test Case line for it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Contract-symbol resolution and its ambiguity error already exist

`src/manta_trading/data/tick/get_plan.py:183-212` has `_candidates` (instruments carrying a raw symbol) and `_one`, which raises `ContractNotFound` for none and `ContractAmbiguous` for several, naming each expiration. Step 2 (line 94) and D7 (line 236) re-specify this with `contracts_for(product)` and a `raw_symbol` match. Two reads with different keys could answer the same id differently. Reuse `_candidates`/`_one`, or justify the second path. `tick_errors` maps `ContractNotFound` but not `ContractAmbiguous`, so the 422 needs its own mapping either way.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `listing` ignores `first_data_date`, which the code uses as the lifecycle anchor

Line 192 sets `listing` to `first_listing_date`, and line 188 treats it as null for 97% of equities. The code's lifecycle anchor is `instruments.first_listing_date or instruments.first_data_date` (`src/manta_trading/constants.py:395-397`), and `first_data_date` is a stored column (`market/schema/migrations/minute.py:1392`). The plan entry asks the design to settle "which values are really unknown" (`180-slices.data-serving-api.md:52`). The design never mentions `first_data_date`. Say why it does not feed `listing`, or fill from it, and record the decision in D4.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The route's registration and two shared types' files are missing from the component table

Nothing says `app.py` must add `app.include_router(...)` (`src/manta_trading/api_server/app.py:212-226`). Without it the route is a 404. `RefusalReason` lives in `api_server/admission.py:61-71`, not in the models, and `ErrorResponse` in `models/responses.py:328-349`. Line 241 changes both without naming their files. Add `app.py`, `admission.py` and `models/responses.py` to the component table and to Development Approach step 4.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The verification walkthrough cannot run as written in three places

(a) Line 337 says `openapi.json` "is regenerated" with no command. The command is `uv run python scripts/dump_openapi.py` (named at `test/unit/api_server/test_openapi_artifact.py:131`). (b) Step 4 ends, at line 384, with "after that, take any market with `status: active`", which names no command or market. Use the events route the design already has (`/api/v1/kalshi/events/{event_ticker}/markets?status=`, arch line 221), or pin a market whose state is known. (c) Line 347 marks the walkthrough "Draft; refined in Phase 6". Finish it now.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The architecture update omits 503

Line 309 lists `404` and `422` for the Error Handling update, but the route declares `503` (lines 237, 254). The architecture's Error Handling section (`180-arch.data-serving.md:328-339`) names no 503 at all. Add 503 to the same update.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The consumer's breaking differences are deferred to a release step nobody owns

Line 42 says the engine's data-access code "is finished and expects this shape". D1 (line 116) and D3 (lines 140–148) change that shape: bare `ES` and `GC` now return 422, and names and values differ. Line 315 defers telling the engine to "release work, not a task of this slice". Write the differences and the `market` requirement into `docs/api/agents.md` and `reference.md` as part of this slice, and report them to the Project Manager at the end. An issue comment to the engine is outward-facing and needs the Project Manager's approval.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Frontmatter dependencies omit slices 231 and 187

The design consumes the futures catalog (231, line 320) and builds on `tick_connection`, `contracts_for`, `held_session_bounds` and `get_plan` (lines 71, 89), all from 231. Line 468 relies on slice 187's bounds rule. Neither appears in the frontmatter, which lists 188, 190, 192 and 193. The plan entry (`180-slices.data-serving-api.md:52`) lists the same four. Add 231 and 187 here and in the plan.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The design is heavier than an effort-2/5 slice needs

Cuts: (a) `calendar_facts` (line 86) duplicates `calendar_by_id`, `has_extended_hours` and `session_span` (`src/manta_trading/market/calendar_days.py:133, 173, 149`). Compose the three existing reads and add no function. (b) The same read list appears in Interfaces Required (lines 66–72), Component Structure (lines 78–89) and Data Flow (lines 93–100). Keep it once. (c) Walkthrough step 7 starts a second server to check what Test Case line 444 already states. Keep the test and shorten the step. (d) Special Considerations restates measurements (line 470); keep one line.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The performance claim omits the tick-ledger reads

Line 470 says every read is an existing fast one and gives timings for symbol detail, the largest product's contracts and market trades. Not measured: `held_session_bounds` (`src/manta_trading/data/tick/roll_inputs.py:100-104`), a min/max over a whole family ledger for a shape with no date bound, and `_held` (`get_plan.py:230-236`). Every futures `served_from` value depends on them (lines 98, 202). Line 468 cites slice 187, whose finding is that an unbounded MIN/MAX over a hypertable costs seconds (arch lines 172–174). Measure both on production or bound them, and state the statement timeout (504) as this route's latency guard.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The tick connection's release point is not stated

Step 2 checks out a tick connection. Step 4 then reads calendar facts "on the primary database", and line 102 says "No connection to one database is held while waiting for the other." The steps do not say the tick connection is returned before the primary read. `tick_checkout` is an async context manager (line 89), so a primary read inside its block would hold a tick connection during a primary wait. Tick connections are capped per worker (`tick_access.py:205-206`). State the release point and the call order.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `fields` is one flat list, not keyed to `served_from` tokens

Kalshi serves two series with different names: candles (`open…close`, `yes_bid_*`, `volume`, `open_interest`, lines 221-223) and trades (`price`, `size`, line 224). Futures serve bars and ticks (lines 219-220). `served_from` is keyed by token (lines 199-203), but nothing says which field list belongs to which token. On a Kalshi market `price` is an OHLC object on `1m` and a trade price on `ticks`. Fix: key `fields` by token, or state the token each field list covers.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Kalshi `end_of_life` is named two different ways

The Kalshi row (line 186) says the result lifecycle carries `settlement_ts` and `settlement_value_dollars`. Every other `end_of_life` in the design uses `{kind, time, price}` (the ESZ4 example, line 285). Walkthrough step 4 (line 384) expects `result` with `price "0.0000"`. The two cannot both pass. Fix: use one `end_of_life` object with fixed keys for all kinds, and map `settlement_ts` to `time` and `settlement_value_dollars` to `price`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The equity `available` ranges are built by a route-private closure, so "reusing" them means duplicating them

`available` is built inside `routes/symbols.py::get_symbol`. The `_fetch_ranges` closure (lines 150-162) runs edges → coverage → head → merge. `_FAMILY_GRANULARITIES` (lines 83-92) expands families to tokens. `queries.py` exports the four steps (`fetch_universe_edges` :141, `fetch_symbol_coverage` :244, `fetch_symbol_head` :273, `merge_available_ranges` :359) but not the sequence or the token map. D5 (line 201, "the start that `available` gives") therefore needs the new route to repeat the sequence and redeclare the map. That breaks the no-duplicate-logic rule. Fix: move the sequence and the family-to-token map into `queries.py` as a prerequisite, and have both routes call it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Several dependencies the design relies on are not in Interfaces Required

The design depends on names it does not list:
- Product→calendar: `calendar_for_product` (`data/tick/constants.py:222`), needed for `market.calendar` and the calendar facts on products.
- Outright and spread classes: `OUTRIGHT_CLASS = "F"` and `SPREAD_CLASS = "S"` (`constants.py:369-373`), needed for "the value its outrights share" (lines 170-173). `outright_definitions` raises when a product has none (`data/tick/roll_inputs.py:36-50`), so the "else null" case needs its own rule.
- Shape: `shape_of(entry)` (used at `data/tick/time_bar_source.py:29`), required by `held_session_bounds(conn, shape, family)` (`roll_inputs.py:95`).
- Kalshi trades filter: `tape_filtered(category, excluded)` (`data/kalshi/serve_timeseries.py:149`) needs `get_kalshi_trades_excluded` (`api_server/deps.py:82`), which is not listed.
- Candle period: `market_context` requires `period=` (`serve_timeseries.py:99-101`); the route passes `COLLECTED_CANDLE_PERIOD` (`data/kalshi/constants.py:246`).
- Async and sync mix: `contracts_for` (`catalog_reads.py:68`), `held_session_bounds` and `_held` (`get_plan.py:225`) are `async def`, while `calendar_by_id` and `fetch_market` are sync. The design says the primary reads run in the executor and says nothing about how the async tick reads are awaited.
Fix: list each name, and state the async/executor boundary.

Reviewer: haiku-xhigh, run 2

### [CONCERN] No step regenerates `docs/api/openapi.json`, and the walkthrough and tests need it regenerated

The artifact is written by `uv run python scripts/dump_openapi.py` (`scripts/dump_openapi.py:1-9`, `:32-60`). `test/unit/api_server/test_openapi_artifact.py:56-64` requires the committed file to equal the app's schema, and `:221-229` pins 31 paths after this change. Step 8 (lines 409-415) compares the unchanged committed file against `main`. The additive check would report no additions, and the new path would not be in the file. Fix: add the regenerate command before step 8 and in Development Approach step 5 (line 464).

Reviewer: haiku-xhigh, run 2

### [CONCERN] The contract-shaped equity case that normal use depends on has no Test Case

Line 134 says five equities have contract-shaped symbols (ESA1 and four others). Those must resolve to the equity when the tick database is up and no contract matches. No Test Case covers this. Line 436 covers the collision. Line 444 covers the tick database being down. Add one line: an equity with a contract-shaped symbol, tick database up, no matching definition, resolves to `us_equity` with 200.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Proportionality: the design restates other documents and the issue thread

The wire-name table (lines 217-224) duplicates the mapping the design says the reference carries (line 226). The mapping belongs in `reference.md` §8 only. Cut the table to one line pointing there, and cut the Kalshi previous/mean sentence to a reference pointer. D8 (lines 243-248) is issue bookkeeping for `#11`, `#41`, `#52` and `#91`; reduce it to one line of closure statements. For scale: the plan entry sizes this at 2/5 (line 52), and the document carries eight decisions, six new modules and eight walkthrough steps.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Proportionality: a new calendar read duplicates three existing ones, and edge-case prose duplicates Test Cases

`calendar_facts` (line 86) is a new read over facts that three existing functions already return: `calendar_by_id` (`market/calendar_days.py:133`, id and timezone), `has_extended_hours` (`:173`) and `session_span` (`:149`). Compose them and drop the new function. Technical Scope line 51 says the design reuses the existing calendar reads, which this contradicts. The following prose duplicates Test Cases lines and should be cut to one line in Test Cases: the `determined` Kalshi case (lines 190, 440), delisting without a date (191, 427), an unexpired contract (189, 433), spreads (176, 434), and the tick database down (133-134, 444). The `tapered_deci_cent` parenthetical (line 177) names a value that appears nowhere in the repository's code or fixtures, and the "only one step" rule already covers the case. The sentence "the same rule covers them if that changes" (line 128) is speculation.

Reviewer: haiku-xhigh, run 2

### [NOTE] Instants are spelled differently from the futures catalog the design says it matches

The design says instants are `Z` (line 293). The futures catalog serializes instants with `datetime.isoformat()` (`models/futures_catalog.py:33-34`), so its `expiration` reads `...+00:00`, as walkthrough line 377 expects. Line 328 says each value "equals its existing route's". The same instant in two spellings fails a text comparison. State that the comparison is by instant.

Reviewer: haiku-xhigh, run 1

### [NOTE] The 504 body's advice does not fit this route

Line 238 uses "the existing body". That body (`src/manta_trading/api_server/app.py:270-287`) says "narrow the requested range or use a coarser granularity". This route has neither. Accept it knowingly, or give the route its own 504 text.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two renames are named, but only one exists

Line 461 says "the two renames". Only `_held` → `held_sessions` (`get_plan.py:225`) is named, and its one caller (`get_plan.py:265`) is in the same module. Line 88 says "existing callers" (plural). No test references `_held`. Correct the count.

Reviewer: haiku-xhigh, run 1

### [NOTE] The docs gate does not pin the new enum token sets or the unit constant

The gate checks `from:` value markers exactly (`scripts/check_api_docs.py:44-47`). The `MarketId` members, the IPNT/TRYOZ constant and the per-market token sets (lines 145–156, 175, 199–203) are hand-written with no marker, so a changed constant or a new enum member will not fail the gate. Add `from:` markers in `reference.md` for the profile constants and enums.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two ambiguity refusals have different shapes

D1 (line 116) gives an ambiguous id a 422 with `reason: ambiguous_instrument`. The contract-symbol case (line 236) returns `error` only. A client keyed on `reason` cannot handle the second. Use a `reason` for both, or justify the difference.

Reviewer: haiku-xhigh, run 1

### [NOTE] Product prefix collisions are unspecified

Step 2 (line 94) matches an id that "starts with a product code". `TICK_UNIVERSE` has two products today, `ES` and `GC` (`src/manta_trading/data/tick/universe.py:81, 89`), so no collision occurs now. Line 135 says a new product "is covered with no change here". If one product code is a prefix of another, an id matches both. Give the rule (longest code wins, or refuse) before a product is added.

Reviewer: haiku-xhigh, run 1

### [NOTE] The API would import a planning module for a read

`held_sessions` would be the public form of `_held`, which lives in `data/tick/get_plan.py`, a planning module. The same kind of per-family read already sits in `roll_inputs.py` (`held_session_bounds`) and `catalog_reads.py`. Move it there so the API depends on read modules rather than the planner.

Reviewer: haiku-xhigh, run 1

### [NOTE] One success criterion has no check

"A client can go from an id to its bars using only this response" appears in Integration Requirements, but no walkthrough step or Test Case exercises it. Add one step: fetch the response, then request bars using only `market_id`, `calendar_id` and `served_from`.

Reviewer: haiku-xhigh, run 1

### [PASS] Named reads, modules and models exist as described

Found with the stated names: `calendar_by_id`, `session_span`, `has_extended_hours`, `session_bounds`, `CalendarDataError`, `contracts_for`, `fetch_market`, `market_context`, `tape_facts`, `tape_filtered`, `get_db_pool`, `get_universe_edges`, `fetch_symbol_coverage`, `fetch_symbol_head`, `merge_available_ranges`, `tick_connection`, `BarStamp`, `RefusalReason`, `ErrorResponse`. Exceptions are in the findings above: `held_session_bounds` takes a `Shape`, and `_held` is private.

Reviewer: haiku-xhigh, run 1

### [PASS] Existing-test pins match the design's list

`EXPECTED_ARTIFACT_PATH_COUNT = 30` (`test/unit/api_server/test_openapi_artifact.py:126`) becomes 31. `NOT_FOUND_ROUTES` (`test_openapi_error_contract.py:33-52`) needs the new path. The `ErrorResponse` property test (`:98-105`) needs `markets`. The `RefusalReason` enum test (`:106-107`) follows from the enum. I found no other test that pins these, and none patches `tick_connection`.

Reviewer: haiku-xhigh, run 1

### [PASS] Kalshi and bar-stamp facts match

`CandlesResponse.stamp` defaults to `PERIOD_END` (`api_server/models/kalshi_timeseries.py:117-120`). The bar responses default to `PERIOD_START` (`responses.py:117`, `models/futures.py:219`). Kalshi `1h` and `1d` candles are built from minutes on read (`routes/kalshi_timeseries.py:136-139`), so D5's Kalshi keys are served.

Reviewer: haiku-xhigh, run 1

### [PASS] Checkout failures map to 503, and the pool opens without waiting

`_checkout` turns pool timeouts, pending migrations and unset URLs into `TickServiceUnavailable` (`tick_access.py:166-187`), which `app.py:289-305` maps to 503. `open_tick_pool` opens with `wait=False` (`tick_access.py:142`), so walkthrough step 7's second server starts with a closed tick port.

Reviewer: haiku-xhigh, run 1

### [PASS] Scope and dependency direction are consistent with the plan

Included and Excluded match the plan entry (`180-slices.data-serving-api.md:52`). Index symbols are "instruments the bar routes serve", so D3's `index` market is inside scope. No storage, migration or acquisition. The design's dependencies run from the API to market and data code, with no reverse dependency. The minute fill condition holds: the head probe is skipped when the universe edge is `None` (`api_server/queries.py:291-294`), so a coverage refresh is needed, as lines 206 and 316 say.

Reviewer: haiku-xhigh, run 1

### [NOTE] Data Flow step 1 reads both primary rows unconditionally; step 3 says `market` skips the other lookup

Step 1 (line 93) reads `instruments` and `kalshi.markets` unconditionally. Step 3 (line 95) says "with `market` given, only that market's lookup runs". Say which is intended.

Reviewer: haiku-xhigh, run 2

### [NOTE] Walkthrough step 4's second market has no command

Line 384 says "after that, take any market with `status: active`" with no command to find one. The step runs as written today, but after the named market settles it cannot. Give a command, such as a `/api/v1/kalshi/search` call. The walkthrough is also still marked "Draft; refined in Phase 6" (line 347).

Reviewer: haiku-xhigh, run 2

### [NOTE] The instant spelling differs from the futures routes

Line 293 says instants are UTC with `Z`. The futures routes spell instants `+00:00` (`api_server/models/futures_catalog.py:32-35`), and step 3 expects `+00:00` from the catalog (line 377). Line 328 says every value equals its existing route's, which is false as strings. Pick one spelling and state the difference.

Reviewer: haiku-xhigh, run 2

### [NOTE] Walkthrough step 8's expected text does not match the script's output

`check_api_docs.py` prints "checked 31 paths, …" and then "docs/api documentation is consistent with openapi.json" (`scripts/check_api_docs.py:654-687`). It does not print "consistent over 31 paths".

Reviewer: haiku-xhigh, run 2

### [NOTE] The SPY example's calendar reach is narrower than its bars

The SPY example shows `held_from` 2020-01-02 (line 265) and `served_from.1d` 1993-01-29 (line 275). The sessions route refuses dates before the first held session (`market/calendar_days.py:201-206`). So the integration requirement (line 343), that `calendar_id` gives the sessions, cannot describe the 1993-2019 bars. State that the sessions reach starts at `held_from`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Frontmatter omits slice 231, which the design consumes

Line 320 says the design consumes the futures catalog (231), and the futures reads it names are 231 code. The frontmatter dependencies list 188, 190, 192 and 193 only, as the plan entry does (`180-slices` line 52). Add 231, or state that it is a read-only consumer of an existing route.

Reviewer: haiku-xhigh, run 2

### [NOTE] The index profile lists a `split_dividend` basis

Line 155 gives `us_equity` and `index` the bases `raw` and `split_dividend`. Indexes have no splits or dividends, so the adjusted and raw values should be equal. Listing a `split_dividend` basis for an index suggests an adjustment exists. Consider `raw` only for `index`, and state the equality.

Reviewer: haiku-xhigh, run 2

### [NOTE] `served_from` is defined as a guarantee and conceded as conditional

Line 197 defines `served_from` as "an instant before which nothing is held". Line 210 concedes that an equity start can be later than the true first bar until coverage is refreshed. Under stale coverage, "nothing before this" is false. Say the bound is conditional on coverage freshness in the definition.

Reviewer: haiku-xhigh, run 2

### [NOTE] The fixed-order rule for ambiguous ids is never stated

The Test Case says "listing both, in a fixed order", but no order is defined. D1's example (lines 119-120) shows one ordering as an example, not a rule. State the order, such as the TICK_UNIVERSE order or alphabetical.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `_held` rename wording overstates the change

Line 461 refers to "the two renames", but one function is renamed (`_held` to `held_sessions`) and one is extracted (`tick_connection` to `tick_checkout`). Only `get_plan.py:265` calls `_held`. No test references `_held`, and `tick_connection` stays a `Depends` target (`test/integration/api_server/test_tick_pool.py:41`), so neither change breaks a test. Correct the wording.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `markets` field needs its plumbing named, and the shared error model would take an instrument enum

`RefusalReason` lives in `api_server/admission.py:61`, not in the models. The handler merges a `Refusal`'s `fields` into the body (`app.py:241-244`), so `markets` must be passed as a `Refusal` field, and the design should say so. `ErrorResponse` is in `models/responses.py:328`. If `markets` is typed with the `MarketId` enum from `models/instruments.py`, the shared error model depends on an instrument module. Type it as a list of strings, or name the enum's home.

Reviewer: haiku-xhigh, run 2

### [NOTE] The Kalshi tick rule says "only one" in one place and "distinct" in another

Line 170 says the step is used "when there is only one". The architecture table (line 87) says "the distinct `step` values". Two ranges that share a step give one distinct value. Choose one rule and use it in both places.

Reviewer: haiku-xhigh, run 2

### [NOTE] The trading-engine handoff has no owner in this slice

Line 315 says the engine's agent is told the D3 differences "at release". Line 454 relies on that handoff to mitigate the risk of a breaking contract. The handoff is release work and is outside this slice's tasks. Name the owner at release, so the mitigation is not left implicit.

Reviewer: haiku-xhigh, run 2

### [PASS] The existing OpenAPI pins are listed for update

The count pin (`test_openapi_artifact.py:126`, 30 to 31) and the `ErrorResponse` field set (`test_openapi_error_contract.py:98-105`) are both listed, as is `NOT_FOUND_ROUTES` (`:33-52`). `RefusalReason` equality (`:107`) follows automatically. No other test pins these members.

Reviewer: haiku-xhigh, run 2

### [PASS] The named functions exist with the stated signatures

Verified: `deps.get_db_pool` (`deps.py:33`), `deps.get_universe_edges` (`:93`), `calendar_days.calendar_by_id`, `has_extended_hours`, `session_span` and `CalendarDataError` (`calendar_days.py:74, 133, 149, 173`), `session_bars.session_bounds` (`session_bars.py:41`), the `queries.py` coverage and head reads, `catalog_reads.contracts_for` (`:68`), `roll_inputs.held_session_bounds` (`:95`), `get_plan._held` (`:225`), `serve_catalog.fetch_market` (`serve_catalog.py:206`), and `serve_timeseries.market_context`, `tape_facts` and `tape_filtered` (`:99, 124, 149`). The signatures differ from what the design implies, as the findings above note.

Reviewer: haiku-xhigh, run 2

### [PASS] The route is read-only, so no partial state can be left behind

The flow writes nothing. The only cache is the existing `UniverseEdgeCache` (`api_server/queries.py:175-234`), which already has a lock and TTL. A killed or cancelled request returns its pooled connections through `pool.connection()` and `tick_connection`'s `finally`.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 35173 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 152
- Tokens — prompt / cached / cache write / completion / reasoning: 10281132 / 9706127 / 574879 / 322427 / not computed
- Duration: 1343.5 s
- Cost: $1.59
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

- F001: fixed. The rules stay in `api_server`, as in slices 191 to 193. The planned architecture exception now names each derived value, and the "Relationship to trading-engine" note is updated with it.
- F002: fixed. Data Flow step 4 names the read per family: `held_sessions` for a contract, `held_session_bounds` for a product. D5 says which session counts as first held.
- F003: fixed. Every tick read runs inside `tick_errors(app)`. D7 covers a loss during a read and a primary failure; one Test Case added.
- F004: fixed. D6 says `value_type` is the type a client holds, as the engine asked, not the wire encoding. The decimal-text line now covers only `terms` and `end_of_life.price`.
- F005: fixed. The endpoint marker goes in both `reference.md` and `agents.md`.
- F006: fixed. Two rows for one symbol in one market is a logged `500`; an equity and an index row fall under D1. No symbol has two rows today. One Test Case added.
- F007: fixed. Resolution now wraps the existing `_candidates` and `_one`, so this route and the bars route agree. `contracts_for` only supplies the terms. `tick_errors` already maps `ContractAmbiguous` to `422`, because it is a `TickPreflightError`.
- F008: fixed. D4 says why `first_data_date` does not feed `listing`: it is the first bar held, not the listing date (#91).
- F009: fixed. `app.py`, `admission.py` and `models/responses.py` are in the component table and in Development Approach step 4.
- F010: fixed. The regenerate command and a command that finds an open Kalshi market are added, and the "Draft" label is gone.
- F011: fixed. `503` is in the planned Error Handling update.
- F012: fixed. The docs state the `market` requirement, and this slice posts the differences on issue #52, with a success criterion. The issue is in this project's own repository and was opened for this contract, so no further approval is needed.
- F013: fixed. 187 and 231 added to the frontmatter, Prerequisites and the slice plan entry.
- F014: fixed. Cut `calendar_facts`, the tick-down walkthrough step (its Test Case stays), the wire-name table and most of D8. Data Flow now refers to the reads instead of listing them again.
- F015: fixed. Measured on production: held-session reads take 5 ms or less over a 24,437-row ledger. The statement timeout is named as the latency guard.
- F016: fixed. The tick connection is released at the end of step 4, before any further primary read.
- F017: fixed. D6 states which fields belong to the bar tokens and which to `ticks`. The list stays flat, as the engine proposed; no name is in both groups within a market.
- F018: fixed. `end_of_life` always has `kind`, `time` and `price`; the Kalshi row says which column fills which key.
- F019: fixed. The design now names `latest_bars.available_ranges` and `family_of`, which already share the sequence and the token map outside the symbols route. No move into `queries.py` is needed.
- F020: fixed. The missing names are listed, grouped by synchronous (executor) and asynchronous (event loop) reads. A product with no outrights has a Test Case.
- F021: fixed. `dump_openapi.py` is in the walkthrough, the success criteria and Development Approach step 5.
- F022: fixed. Test Case added for `ESA1` with the tick database up.
- F023: fixed. The wire-name table is replaced by the field groups, with the mapping left to the reference. D8 is one paragraph.
- F024: fixed. `calendar_facts` is dropped for the three existing reads. The duplicated edge-case prose and the speculative sentence are cut.
- F025: fixed. The success criterion compares instants as instants, not text.
- F026: no change. Accepted: the shared `504` body is kept.
- F027: fixed. The "two renames" wording is gone.
- F028: no change. Optional docs markers; not added for a note.
- F029: no change. `ambiguous_instrument` tells the caller to pass `market`, which does not help with a repeated contract symbol, so that case does not carry the reason.
- F030: no change needed. The product now comes from the matched definition, not from the id's prefix.
- F031: no change. The futures routes already import `get_plan`.
- F032: no change. Steps 1, 3 and 6 cover the parts.
- F033 to F037: pass, no change.
- F038: fixed. Step 1 says that with `market` only the row that market needs is read.
- F039: fixed with F010.
- F040: fixed with F025.
- F041: fixed. Step 7 quotes the scripts' real output.
- F042: no change. `held_from` already states where the sessions begin.
- F043: fixed with F013.
- F044: no change. The bars route accepts `adjusted=true` for an index.
- F045: fixed. The definition now says "as of the last coverage refresh" for equities.
- F046: fixed. The order is `MarketId` order.
- F047: fixed with F027.
- F048: no change. The enum's home and the type of `markets` are left to implementation.
- F049: fixed. Both places now say "distinct".
- F050: fixed with F012.
- F051 to F053: pass, no change.
