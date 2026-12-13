---
docType: review
layer: project
reviewType: slice
slice: trading-calendar-endpoint
projectRules: [general.md]
project: trading-data
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/192-slice.trading-calendar-endpoint.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: 513d76166c3a31c8ce905842896613d659d3be8d
reviewedBlob: 2c2e05d926fa124bd3246e7120566e33b1247548
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md"
    chars: 24550
    sha256: cc617e5c4688649298586beafb5942e832dd12f9d8c74e9693e1afc4704fa205
    whole: true
  - key: against
    path: "project-documents/user/architecture/180-arch.data-serving.md"
    chars: 26378
    sha256: 0c3b6d20a9078e9836a2be457a758de8f10fdde953cc279672a550c1623caabc
    whole: true
filesRead:
  - "src/manta_trading/data/base/trading_calendar.py"
  - "src/manta_trading/api_server/admission.py"
  - "src/manta_trading/api_server/app.py"
  - "src/manta_trading/api_server/routes/symbols.py"
  - "src/manta_trading/data/base/symbol_calendar.py"
  - "src/manta_trading/api_server/deps.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "test/unit/api_server/test_openapi_error_contract.py"
  - "test/unit/api_server/test_symbols.py"
  - "scripts/check_api_docs.py"
  - "test/unit/api_server/test_api_docs.py"
  - "scripts/dump_openapi.py"
  - "test/integration/test_api_docs_examples.py"
  - "test/unit/api_server/test_openapi_operations_schema.py"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/market/schema/nyse_session_changes.py"
  - "src/manta_trading/data/base/session_eras.py"
  - "src/manta_trading/data/base/session_population.py"
  - "src/manta_trading/data/tick/constants.py"
  - "src/manta_trading/market/schema/seed_cme_equity_history.py"
  - "project-documents/user/architecture/180-slices.data-serving-api.md"
  - "project-documents/user/slices/301-slice.cme-calendar-history.md"
  - "test/conftest.py"
  - "test/integration/test_status_queries.py"
  - "docs/api/reference.md"
  - "src/manta_trading/data/base/session_extension.py"
  - "src/manta_trading/cli/commands/calendar_sessions.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/market/schema/seed_cme_calendar.py"
  - "src/manta_trading/market/schema/migrations/nyse_session_bounds.py"
  - "src/manta_trading/api_server/models/futures_catalog.py"
  - "test/unit/api_server/test_health.py"
  - "test/integration/api_server/test_symbols_search.py"
searches:
  - "list_files src/manta_trading/api_server/**/*.py in ."
  - "list_files src/manta_trading/data/base/*.py in ."
  - "list_files {docs/api/*,scripts/check_api_docs.py,scripts/dump_openapi.py,project-documents/user/architecture/180-slices*} in ."
  - "grep class (MarketStatus|SessionHorizonError|MissingExtendedBoundsError|CalendarNotFoundError|TradingCalendar|Refusal|RefusalReason)\\b in src/manta_trading"
  - "grep GATEWAY_TIMEOUT_RESPONSE|NOT_FOUND_RESPONSE|class SymbolDetail|class SymbolSummary|class AvailableRange|class ErrorResponse|calendar in src/manta_trading/api_server"
  - "grep trading_calendar_id|holidays_seeded_through|exchange_name|has_extended_hours|CREATE TABLE|UNIQUE|PRIMARY KEY in src"
  - "list_files **/migrations/**/*.sql in ."
  - "grep (?i)create table (if not exists )?(trading_sessions|trading_holidays|trading_calendars)|trading_sessions_pkey|trading_holidays_pkey|idx_trading_|UNIQUE \\(calendar_id|PRIMARY KEY \\(calendar_id in ."
  - "grep extended_open_utc|extended_close_utc|extended_close_time|holidays_seeded_through|ADD COLUMN in src/manta_trading/market/schema"
  - "grep openapi|_INSTRUMENT_SQL|SymbolDetail|check_api_docs|api/v1/symbols/[A-Z\\\"]|\"available\"|ErrorResponse|test_.*route|app\\.routes|routes\\b.*== in test"
  - "grep def calendar_for_product|CME_EQUITY|CME_METALS|NYSE|NASDAQ|LSE in src/manta_trading/data/tick/constants.py"
  - "grep 2010-11-26|2011-11-25|2012-10-30|2020-01-02|2028-12-29|holidays_seeded_through.*=|HISTORY_END|LSE in src/manta_trading/market/schema"
  - "grep routes|exception_handler|RequestValidationError|len\\(|include_router|/api/v1/ in test/unit/api_server/test_app.py"
  - "grep ^#{1,4} |<!-- endpoint:  in docs/api"
  - "grep clamp|holidays_seeded_through|CME_DATASET_START|2010, 6, 7|date\\(2010|date\\(2020, 1, 2|2028|LSE|late_open|2010-11-26|2011-11-25|2012-10-30 in src/manta_trading"
  - "grep CME_DATASET_START\\s*=|CME_EQUITY_CALENDAR_ID\\s*=|CME_METALS_CALENDAR_ID\\s*=|date\\(2010,\\s*11,\\s*26\\)|date\\(2011,\\s*11,\\s*25\\)|date\\(2012,\\s*10,\\s*30\\)|HOLIDAYS_SEEDED_THROUGH\\s*=|2028, 12, 29|2028, 12, 31 in src/manta_trading"
  - "grep def generate_holidays|weekday\\(\\) ?(>=|==|<) ?5|observed|Saturday|Sunday in src/manta_trading/market/schema"
  - "grep 192|301|calendar_url in project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep calendar_url\\s*=|calendar_url:|MT_CALENDAR|calendar_url=|calendar_db|TICK_CALENDAR|CALENDAR_URL in src/manta_trading"
  - "grep trading_calendar_id in src/manta_trading/market/schema/migrations/minute.py"
  - "grep def calendar_url|def _calendar_url|def tick_url|tick_db_url\\b.*=|calendar_url\\s*=\\s* in src/manta_trading"
  - "grep 192|#39|priority in project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep open_tick_pool in src/manta_trading/api_server/tick_access.py"
  - "grep calendar in project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep CME_DATASET_START|CME_EQUITY_HOLIDAYS_SEEDED_THROUGH|CME_METALS_HOLIDAYS_SEEDED_THROUGH in src/manta_trading"
  - "grep CME_METALS_SEED_START|CME_METALS_HOLIDAYS_SEEDED_THROUGH:|has_extended_hours|extended_open=|extended_close=|market_open=|market_close= in src/manta_trading/market/schema"
  - "grep SymbolDetail\\(|SymbolDetail\\b in src test"
  - "grep ^    \"/api/v1/ in docs/api/openapi.json"
  - "grep def migrated_db|def ephemeral_db|trading_calendars|INSERT INTO trading_(calendars|sessions|holidays) in test"
  - "grep SymbolDetail\\(|SymbolDetail\\b in ."
  - "grep EARLY_EXTENDED_CLOSE\\s*[:=]|def _seed|def seed_|seed_calendars|populate_trading_sessions\\(|run_trading_sessions_population in src/manta_trading/market/schema"
  - "grep generate_holidays_insert_sql|seed_calendar|_seed_nyse|_seed_cme_equity_calendar\\(conn|_seed_cme_metals_calendar\\(conn|\"id\": \"00[78]_|\"id\": \"02[3-7]_ in src/manta_trading/market/schema/migrations/minute.py"
  - "grep generate_series in src"
  - "grep products: list|class FuturesProductsResponse|products: in src/manta_trading/api_server/models/futures_catalog.py"
  - "grep TRADING_SESSIONS_EXTENSION_YEARS\\s*[:=]|DELETE FROM trading_sessions|DELETE FROM|session_date >|session_date <=|BETWEEN|def _rewrite|rewrite in src/manta_trading"
  - "grep T00:00:00|T00%3A00|time component|datetime.*422|422.*datetime in test/unit/api_server"
  - "grep OutOfPopulatedRangeError|populated_span\\(|horizon_end\\(\\) in src"
  - "grep 2025, 7, [345]\\b|Day before Independence|Independence Day\" in src/manta_trading/market/schema"
  - "list_files src/manta_trading/api_server/**/*.py in ."
  - "list_files src/manta_trading/data/base/*.py in ."
  - "list_files project-documents/user/slices/19*.md in ."
  - "list_files project-documents/user/architecture/180-slices*.md in ."
  - "list_files scripts/*.py in ."
  - "grep (CREATE TABLE|CREATE TABLE IF NOT EXISTS|ALTER TABLE)\\s+(trading_sessions|trading_holidays|trading_calendars|instruments)\\b|CREATE (UNIQUE )?INDEX.*(trading_sessions|trading_holidays|trading_calendars)|ADD COLUMN.*(extended_close_time|holidays_seeded_through|trading_calendar_id) in /home/manta/source/repos/manta/trading-data"
  - "grep MissingExtendedBoundsError|holidays_seeded_through|sessions_through|calendar_horizon|CalendarSpanError|CalendarDataError|SessionStatus in /home/manta/source/repos/manta/trading-data/src"
  - "grep MissingExtendedBoundsError|CalendarSpanError|CalendarDataError|class SessionStatus|SessionHorizonError\\( in /home/manta/source/repos/manta/trading-data/src"
  - "grep trading_calendar_id|\"calendar\"|calendar=|calendar: in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep trading_calendar_id in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep def calendar_for_product|NYSE_HOLIDAYS_SEEDED_THROUGH\\s*=|CME.*SEEDED|2010, 6, 7|date\\(2010, *6, *7\\)|2028, *12, *31|2028, *12, *29 in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^#{1,4} |<!-- endpoint: in /home/manta/source/repos/manta/trading-data/docs/api/reference.md"
  - "grep ^#{1,4} |<!-- endpoint: in /home/manta/source/repos/manta/trading-data/docs/api/agents.md"
  - "grep symbols/|SymbolDetail|\"available\"|\\.keys\\(\\)|model_fields|len\\(.*paths|openapi|GATEWAY_TIMEOUT|/api/v1/calendars|ErrorResponse in /home/manta/source/repos/manta/trading-data/test"
  - "grep available|== \\{|keys\\(\\)|set\\(body|json\\(\\) ==|\\.json\\(\\)\\s*== in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_symbols.py"
  - "grep late_open|LATE_OPEN|def with_sunday_opens|sunday in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep 2010-11-26|2011-11-25|2012-10-30|2025-06-30|2025-07-01|2025-07-03 in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep _INSTRUMENT\\s*=|def _mock_conn_for_detail|fetchone|return_value\\s*=\\s*\\( in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_symbols.py"
  - "grep date\\(2010, 11, 26\\)|date\\(2011, 11, 25\\)|date\\(2012, 10, 30\\)|date\\(2012, 10, 31\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep MissingExtendedBoundsError|SessionHorizonError|calendar_horizon in /home/manta/source/repos/manta/trading-data/test"
  - "grep EXPECTED|len\\(|== \\[|== \\{|parametrize|reference\\.md|agents\\.md|RefusalReason|exception_handlers|\\.routes in /home/manta/source/repos/manta/trading-data/test/unit/api_server"
  - "grep def test_|RefusalReason|reason|\u00a7|2\\.7|reference in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_api_docs.py"
  - "grep 192|193|calendar|Calendar in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "list_files project-documents/user/**/*193* in ."
  - "grep SEED_START\\s*[:=]|Day before Independence Day|\"Independence Day\"|EARLY_CLOSE\\b.*=|first_session|date\\(2020, *1, *2\\)|date\\(2010, *6, *7\\)|has_extended_hours in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep serve|8100 in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/serve.py"
  - "grep /api/v1/symbols/|== \\{\"symbol\"|\"available\" in /home/manta/source/repos/manta/trading-data/test/integration"
  - "grep horizon in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health.py"
  - "grep CME Globex Equity Index|CME Globex Metals|\"exchange_name\"|exchange_name= in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep horizon|holidays_seeded_through in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
  - "grep def (health|extend|status|overview)\\b|@.*\\.command\\(|name=\"(health|extend)\"|\"health\"|\"extend\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep def data_health|def data_status|horizon|days_remaining in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep trading_sessions|session_horizon|calendar|sessions in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health.py"
  - "grep _START: Final|HISTORY_START|date\\(2010, *6, *7\\)|date\\(2020, *1, *2\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep session_bounds\\(|sessions_between\\(|_fetch_sessions\\(|symbol_calendar\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep calendar_sessions|calendars_app|add_typer\\(.*calendar in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep def test_|EXPECTED|description|operationId|tags in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_openapi_operations_schema.py"
  - "grep date_from_datetime_inexact|date_from_datetime_parsing in /home/manta/source/repos/manta/trading-data/.venv/lib"
turns: 139
promptTokens: 9727738
cachedTokens: 9209432
cacheWriteTokens: 518186
completionTokens: 265874
durationSeconds: 1174.1
costUsd: 1.380966
runId: run-20261213-p4-c0b18976
squadronVersion: 0.25.10
findings:
  - id: F001
    severity: concern
    category: testing
    summary: "Existing API tests pin the artifact's path count, the 404 route set and the ErrorResponse fields; the design does not list them"
    location: "test/unit/api_server/test_openapi_artifact.py:126"
  - id: F002
    severity: concern
    category: testing
    summary: "Symbol-detail tests break when the instrument row and model gain a field"
    location: "test/unit/api_server/test_symbols.py:116"
  - id: F003
    severity: concern
    category: contract
    summary: "The horizon departs from slice-plan entry 12 without saying so"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:124-133"
    conflictsWith: "project-documents/user/architecture/180-slices.data-serving-api.md"
  - id: F004
    severity: concern
    category: contract
    summary: "The `calendar_horizon` 422 fields are not in the published schema"
    location: "src/manta_trading/api_server/models/responses.py:309-333"
  - id: F005
    severity: concern
    category: proportionality
    summary: "The design is heavier than its 2/5 effort; several sections restate others"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:249-255"
  - id: F006
    severity: fail
    category: uncategorized
    summary: "The session-day SQL cannot run as written"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:101"
  - id: F007
    severity: concern
    category: testing
    summary: "The integration fixture collides with the calendars and sessions the migrations already create"
    location: "test/conftest.py:254-269"
  - id: F008
    severity: concern
    category: duplication
    summary: "The design adds a second session read, a second list query and a second span query; existing code already has them"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:85-87"
  - id: F009
    severity: concern
    category: proportionality
    summary: "The design's own Interfaces section and D2 disagree on how the 422 is built"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:133"
  - id: F010
    severity: concern
    category: documentation
    summary: "Reference §2.1 and the §2.7 404 row would be wrong after this change"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:156"
  - id: F011
    severity: concern
    category: documentation
    summary: "The docs gate and the example test need markers and capture dates the design does not mention"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:262"
  - id: F012
    severity: concern
    category: architecture
    summary: "D5 drops the architecture's one row ceiling and rejects a second number on a false premise"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:162-165"
  - id: F013
    severity: concern
    category: uncategorized
    summary: "The operator alarm the design cites does not exist"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:243"
  - id: F014
    severity: concern
    category: uncategorized
    summary: "The list route drops the seeded horizon the slice plan requires"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:36"
  - id: F015
    severity: concern
    category: uncategorized
    summary: "The sessions refusal reuses `calendar_horizon` with a different meaning"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:127"
    conflictsWith: "project-documents/user/architecture/180-arch.data-serving.md"
  - id: F016
    severity: concern
    category: uncategorized
    summary: "The new session read duplicates the reader the bars use"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:87"
  - id: F017
    severity: concern
    category: uncategorized
    summary: "The computed `status` departs from the architecture's \"serves stored data\" rule"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:138"
    conflictsWith: "project-documents/user/architecture/180-arch.data-serving.md"
  - id: F018
    severity: note
    category: contract
    summary: "Test-case message for an unknown calendar does not match the exception it reuses"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:172"
  - id: F019
    severity: note
    category: correctness
    summary: "Two classification gaps in D1, D3 and D4"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:121"
  - id: F020
    severity: note
    category: data-integrity
    summary: "A weekday with no session and no holiday row inside the span reads as silently closed"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:129"
  - id: F021
    severity: note
    category: testing
    summary: "Test case at line 341 is unverified"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:341"
  - id: F022
    severity: note
    category: dependencies
    summary: "Slice 301 is consumed but not declared as a dependency"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:6-8"
  - id: F023
    severity: note
    category: documentation
    summary: "The parent architecture's endpoint map and Symbol Detail example would not mention the new routes"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:347-352"
  - id: F024
    severity: note
    category: code-structure
    summary: "Handler and model files are already over the size guideline"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:90"
  - id: F025
    severity: note
    category: architecture
    summary: "The status rule is a projection, not computation, and should say so"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:135-151"
  - id: F026
    severity: note
    category: uncategorized
    summary: "Existing data-layer helpers for the same refusal are not mentioned"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:133"
  - id: F027
    severity: note
    category: uncategorized
    summary: "Interfaces and D2 disagree on how 422 bodies are built"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:78"
  - id: F028
    severity: note
    category: uncategorized
    summary: "`symbol_calendar()` already resolves a symbol's calendar"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:91"
  - id: F029
    severity: note
    category: uncategorized
    summary: "Error-path coverage is incomplete"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:170"
  - id: F030
    severity: note
    category: uncategorized
    summary: "Test case at line 341 may not hold"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:341"
  - id: F031
    severity: note
    category: uncategorized
    summary: "`app.py` is already over the size guideline"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:90"
  - id: F032
    severity: note
    category: uncategorized
    summary: "The architecture's endpoint map is not amended"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md#Integration Points"
  - id: F033
    severity: note
    category: uncategorized
    summary: "D5 departs from the architecture's one-ceiling convention without saying so"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:165"
  - id: F034
    severity: note
    category: uncategorized
    summary: "The docs-gate markers are not specified"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:262"
  - id: F035
    severity: note
    category: uncategorized
    summary: "The walkthrough timing target is not numeric"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:314"
---

# Review: slice — slice 192

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 20 findings | $0.7332 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 21 findings | $0.6444 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 23 → 17 findings | $0.0033 |

## Findings

### [CONCERN] Existing API tests pin the artifact's path count, the 404 route set and the ErrorResponse fields; the design does not list them

- `EXPECTED_ARTIFACT_PATH_COUNT = 28` is checked against `docs/api/openapi.json`, which has 28 path keys today (`test_openapi_artifact.py:221-229`). Two new paths make the test fail.
- `test/unit/api_server/test_openapi_error_contract.py:33-51` pins `NOT_FOUND_ROUTES` as an exact set, so the sessions route's `404` (design line 184) must be added there.
- The success criterion at line 261 describes the artifact change as "two paths, their models, SymbolDetail.calendar". It omits these constants.
- Development Approach steps 2–3 (lines 350–351) add routes before step 4 (line 352) regenerates the artifact. `test_committed_artifact_matches_the_app` and the docs gate are red in between. The constants and the artifact should change in the same step as the routes.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Schema pins in the test suite fail on the new routes" (test/unit/api_server/test_openapi_artifact.py:126)

The design adds two paths and gives the sessions route a 404. `EXPECTED_ARTIFACT_PATH_COUNT = 28` (`test_openapi_artifact.py:126`) must become 30. `NOT_FOUND_ROUTES` (`test_openapi_error_contract.py:33-51`) must list the sessions path, or `test_404_is_declared_on_exactly_the_routes_that_send_it` (`:88-90`) fails. `test_committed_artifact_matches_the_app_ignoring_version` (`test_openapi_artifact.py:56-64`) fails from the moment any route or model changes until `openapi.json` is regenerated. The design's order (routes at step 2, artifact at step 4, Development Approach lines 349-352) leaves the suite red in between. Routes, models, the regenerated artifact and these pins should land as one change. The "additions only" criterion (line 261) does not account for these pins.

### [CONCERN] Symbol-detail tests break when the instrument row and model gain a field

`_INSTRUMENT` is a 6-tuple (line 116), fed through `_mock_conn_for_detail` (lines 128–159) into every detail test. Once `_INSTRUMENT_SQL` (`routes/symbols.py:65-70`) selects `trading_calendar_id` and the handler reads `row[6]`, those tests raise `IndexError` and return 500. `test_symbol_detail_available_empty` (lines 71–81) constructs `SymbolDetail` without `calendar`, so a required `calendar: str | None` fails validation. Design line 226 should say whether the field has a default; the fixture needs a 7-tuple either way.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The symbol-detail change breaks existing unit tests the design does not name" (test/unit/api_server/test_symbols.py:116)

`_INSTRUMENT` is a six-element tuple. Adding `trading_calendar_id` to `_INSTRUMENT_SQL` (`routes/symbols.py:65-70`) means the route reads a seventh column. `get_symbol` builds the response from `row[0]` through `row[5]` (`symbols.py:176-183`). Run against this mock, the new read raises `IndexError`, which becomes a 500. Every detail test using `_mock_conn_for_detail(_INSTRUMENT)`, such as `test_symbols.py:293`, then fails. `test_symbol_detail_available_empty` (`test_symbols.py:71-81`) constructs `SymbolDetail` without a calendar, so it fails if `calendar: str | None` has no default, which D4 does not say. The design should state that the column is appended, whether `calendar` has a default, and that the fixture gains a seventh element. The comment at `routes/symbols.py:137-139` ("openapi.json must show no diff for this route") becomes false and needs updating.

### [CONCERN] The horizon departs from slice-plan entry 12 without saying so

The plan (line 48) says the list "lists the calendars with their zone and seeded horizon", and that a range past the horizon "names the horizon" and is verified by "a 422 that names the horizon". The design's list has no `holidays_seeded_through` (lines 186–198). Its 422 names `sessions_through` (2028-12-29) rather than the holiday bound (2028-12-31). Line 130 gives a sound reason, but the design should record that it departs from the plan. Either keep the plan's wording and add `holidays_seeded_through`, or change the plan.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The sessions refusal bound contradicts the slice plan" (project-documents/user/slices/192-slice.trading-calendar-endpoint.md:130)

The plan says a range past the seeded horizon "fails explicitly ... never with silently short data" (line 48) and verifies it as "a range past the horizon is a 422 that names the horizon." D2 refuses past the last populated session instead (NYSE 2028-12-29, not the seeded 2028-12-31), so weekend dates the holiday rows already cover are refused. The reasoning is sound. `extend_calendar_sessions` clamps to the holiday bound (`session_extension.py:100-101`), so if population lapses, an absent row cannot yet be read as closed. But D2 never says it changes the plan. Record the change in the plan or get the Project Manager's acceptance, and show both bounds in the list.

### [CONCERN] The `calendar_horizon` 422 fields are not in the published schema

The sessions route's 422 body carries `sessions_from` and `sessions_through` (design lines 174 and 223). The only 422 body declared in `openapi.json` is `ErrorResponse` (`app.py:348-377`). `ErrorResponse` declares six properties (`error`, `reason`, `limit`, `estimate`, `granularity`, `max_span_days`), and `test_openapi_error_contract.py:93-106` pins that set. Generated clients cannot see the new fields. Issue #23 added `limit` and `estimate` to `ErrorResponse`; this should follow that pattern, and the pinned test changes with it. The existing `holidays_seeded_through` on the bars refusal is also undeclared. Line 261 should list this change.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The refusal fields are not in the published schema" (project-documents/user/slices/192-slice.trading-calendar-endpoint.md:174)

D6 gives the out-of-span 422 body `sessions_from` and `sessions_through`. The sessions route's 422 is published as `anyOf` of `ErrorResponse` and `HTTPValidationError`, and `ErrorResponse` declares only `error, reason, limit, estimate, granularity, max_span_days` (`src/manta_trading/api_server/models/responses.py:320-333`). A client generating from the schema cannot see the two fields it needs. The bars refusal's `holidays_seeded_through` (`app.py:327`) is also undeclared, so this has a precedent, but line 261 does not mention it. Either declare the fields on `ErrorResponse`, which changes an existing component and its pin (`test_openapi_error_contract.py:97-104`), or accept the precedent and say so.

### [CONCERN] The design is heavier than its 2/5 effort; several sections restate others

Cut or shorten these:
- Functional Requirements (lines 249–255) restate D2, D6 and the Test Cases. Replace them with a pointer to the Test Cases.
- Data Flow steps 1–5 (lines 97–105) restate D2 and D3.
- Line 238 says `calendar_days()` is provided for "other server code". The plan names no such consumer.
- Line 178 (the `date` versus `datetime` rationale) duplicates the Test Case at line 341.
- Lines 129 and 131 restate Test Cases at 333–335.
- Line 358 restates `TradingCalendar._fetch_sessions`'s UTC conversion (`trading_calendar.py:319-326`).
Keep the decisions, the error table, the walkthrough and the test list.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Proportionality: several pieces can be cut" (project-documents/user/slices/192-slice.trading-calendar-endpoint.md:238)

- Line 238, "`calendar_days()` is a plain function other server code can call for a per-date view," has no consumer. Cut it.
- Prerequisite "`trading_holidays.extended_close_time`" (line 71): this slice never reads that column. The instants come from `trading_sessions`, and the read lists three holiday columns (line 230). Cut it.
- The `date | datetime` rationale (line 178) duplicates test case line 341. Keep one.
- The D2 bullet on calendars with no session rows (line 131) duplicates test case line 336.
- D5 (lines 162-165) argues for a non-decision. One sentence suffices: the longest response is 6,417 rows, bounded by the span.
- Technical Decisions is about 40% of the document, mostly rejected alternatives and measurements.

### [FAIL] The session-day SQL cannot run as written

Step 3 produces the rows with `generate_series(start, end)`. PostgreSQL defines `generate_series` for integers, bigints and numerics (with an optional step), and for timestamp and timestamptz only with an explicit interval step. There is no two-argument `date` form, so two `date` parameters fail with `function generate_series(date, date) does not exist`. A working form is `generate_series(%(start)s::timestamp, %(end)s::timestamp, interval '1 day')::date`. The same sentence joins holidays "on (calendar_id, date)", but the column is `holiday_date`: the unique index is `(calendar_id, holiday_date)` (`src/manta_trading/market/schema/migrations/minute.py:1211-1220`). Sessions use `session_date` (`minute.py:1694`, primary key at `:1697`). I judged this from the overload set, not an executed error. Fix the SQL in the design before implementation.

Reviewer: haiku-xhigh, run 2

Also raised in run 1: "`generate_series(start, end)` does not run as written" (project-documents/user/slices/192-slice.trading-calendar-endpoint.md:101)

PostgreSQL's date and timestamp series functions take a step argument (`generate_series(timestamp, timestamp, interval)`). There is no two-argument form for `date`, so `generate_series(start, end)` over two `date` values should fail with "function does not exist". Even with a step, the output is `timestamp`, so the join to `session_date` and the serialized `session_date` need an explicit `::date` cast. The architecture records a 3,100 ms regression from a date/timestamp mismatch on a similar bound (180-arch.data-serving.md:182). Fix: state the step and the cast in the design, and cover both in the integration tier.

### [CONCERN] The integration fixture collides with the calendars and sessions the migrations already create

Design lines 260 and 354 say the integration fixture seeds NYSE and CME_EQUITY rows. `migrated_db` applies the full `MINUTE_MIGRATIONS` chain, which seeds NYSE and NASDAQ (`migrations/minute.py:1234-1241`), CME_EQUITY and CME_METALS (`:345`, `:380`), and populates sessions for every calendar (`:725-800`). An `INSERT` of NYSE into `trading_calendars` or of 2025-07-03 into `trading_sessions` raises a primary-key violation. The repo's convention for test calendars is a synthetic id with `ON CONFLICT DO NOTHING` (`test/integration/test_status_queries.py:30-52`, `ZZZSTATQ_CAL`). The "calendar with no session rows" case (line 336) also needs a synthetic calendar, which the design does not name. Fix: use synthetic ids for every seeded case, and assert the NYSE and CME values against the migrated state.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The design adds a second session read, a second list query and a second span query; existing code already has them

- The Value section (line 44) says sessions are reachable only through `mt data calendars sessions`. It does not say that command's read is replaced or shared. `cli/commands/calendar_sessions.py:76-101` (`_session_rows`) already produces sessions with holiday names through `TradingCalendar.sessions_between`.
- `cli/commands/data.py:880-891` (`CALENDARS_LIST_SQL`) is nearly the query `list_calendars` restates.
- `TradingCalendar.horizon_end()` and `populated_span()` (`data/base/trading_calendar.py:269-294`) compute the span D2 computes. `OutOfPopulatedRangeError` (`:114-140`) already expresses "outside the populated sessions".
- `symbol_calendar()` (`data/base/symbol_calendar.py:31-52`) already resolves symbol to calendar. It raises on a null calendar, which is why D4 needs a different read, and the design should say so.

Line 93 rejects `TradingCalendar` for its per-instance pool, which is accurate (`trading_calendar.py:164`). It does not address the functions that could take a connection instead. Otherwise the CLI and the API can return different rows for the same request, which is the drift the Value section is meant to prevent. Fix: move the reads into `calendar_days.py` and have the CLI call them, or state why they stay separate.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The design's own Interfaces section and D2 disagree on how the 422 is built

Line 78 lists `Refusal` and `RefusalReason` as the interface "for the 422 bodies". Line 133 adds `CalendarSpanError` with its own handler. `admission.py:73-86` already provides `Refusal(422, message, reason=…, **fields)`, and `app.py:239-244` merges `fields` into the body. The lighter option is for the route to raise `Refusal` with `sessions_from` and `sessions_through`, with no new exception class or handler. One hazard: that handler calls `JSONResponse`, which cannot encode `date`, so the bounds must be ISO strings, as `SessionHorizonError`'s handler does (`app.py:327`).

Reviewer: haiku-xhigh, run 1

### [CONCERN] Reference §2.1 and the §2.7 404 row would be wrong after this change

- Line 156 says the instants are "in the format every other route uses (reference §2.1)". `docs/api/reference.md:71-79` applies to fields named `*_ts`, `*_time` or `*_at`, and says date-only fields are "UTC calendar dates". `open`, `close`, `extended_open` and `extended_close` do not match that rule. `session_date`, `sessions_from` and `sessions_through` are exchange session dates (CME dated by close, line 157), not UTC dates. The design needs a carve-out in §2.1.
- The §2.7 404 row (`reference.md:255`) says "**Only** that" for path resources. The unknown-calendar 404 (line 172) breaks that statement. `NOT_FOUND_RESPONSE` (`responses.py:336-341`) also enumerates the resources in its description.
- Line 262 lists only the new `reason` fields. It should list §2.1, the 404 row and the NOT_FOUND description.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The docs gate and the example test need markers and capture dates the design does not mention

`scripts/check_api_docs.py:407-436` requires an `<!-- endpoint: path params errors -->` marker for each new path in both `reference.md` and `agents.md`. The params must match `start:date`, `end:date` and the status set. `test/integration/test_api_docs_examples.py:262-277` requires each curl block in both files to be followed by a `*Captured YYYY-MM-DD` line. Line 262 says "agents.md has the capability entry" and names neither. It also does not say where the new reference sections go: §3 is equity, §4 Kalshi, §6 futures.

Reviewer: haiku-xhigh, run 1

### [CONCERN] D5 drops the architecture's one row ceiling and rejects a second number on a false premise

The architecture's Range Policy (180-arch lines 336–348) has one row ceiling, `MT_API_MAX_BARS_PER_REQUEST`, which Kalshi (line 340) and futures (line 342) already reuse. D5 declines any ceiling and rejects "a separate span limit" as "a second number" (line 165). Reusing the existing ceiling adds no number. At 6,417 rows (the design's own figure) it never binds against the 75,000 default. Either apply it, or state in D5 that this route is an exception to the one-ceiling convention and why.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The operator alarm the design cites does not exist

The design says the "existing `mt data health` horizon warning is what tells the operator" and that this slice adds no second alarm. `data_health` (`src/manta_trading/cli/commands/health.py:272`) has no horizon check, and nothing in that module mentions sessions. The only horizon warning is in `mt data extend`, which prints it and exits 4 under `--strict` when a horizon is under 90 days (`src/manta_trading/cli/commands/data.py:1287-1401`, exit documented at `:1318`). Correct the reference, or decide that a lapsed extension needs its own alarm, since nothing reports it between extension runs.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The list route drops the seeded horizon the slice plan requires

The plan's 192 entry says the list "lists the calendars with their zone and seeded horizon" (`project-documents/user/architecture/180-slices.data-serving-api.md:48`). The design's list (line 36, JSON at lines 189-196) returns only `sessions_from` and `sessions_through`, and nothing says `holidays_seeded_through` is dropped. The field is already read with the calendar row (`src/manta_trading/data/base/session_extension.py:177`), so adding it costs nothing and gives clients the bound the bars route names.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The sessions refusal reuses `calendar_horizon` with a different meaning

The architecture defines `calendar_horizon` as "an `end` past the calendar's `holidays_seeded_through`, with that date" (lines 107-109), for session bars. D2 uses the same reason for a `start` refusal, bounded by the populated span, with different body fields. A client keyed on the reason gets two shapes from one value. Document the extension beside the bars definition in the architecture, or give the sessions refusal its own reason value.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The new session read duplicates the reader the bars use

The Value section (line 44) says the sessions are "the same session rows the session-aligned bars ... are built from, so the client's idea of a session can't drift from the server's." The bars route reads those rows through `session_bounds(conn, calendar_id, start, end, mode)` (`src/manta_trading/market/session_bars.py:41-68`, called from `api_server/routes/bars_session_admission.py:70`), which takes a connection as this design's read does. The design writes a second SQL over the same table, so the two can drift, and the Value claim rests on convention rather than a shared function. Call `session_bounds()` for the session rows (its extended mode supplies the extended pair) and read holidays in a second statement. The single-statement join at line 101 is not needed for correctness.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The computed `status` departs from the architecture's "serves stored data" rule

The architecture excludes "Aggregation or computation — the API serves stored data" (line 363). Its only named exception is slice 191's quote computation, recorded explicitly. `status: closed` for an absent session row is a classification derived from absence, which D1 says clients should not infer. That may be the right call, but it is a computed field. Record it as an exception, as 191 did, or argue that it is stored data.

Reviewer: haiku-xhigh, run 2

### [NOTE] Test-case message for an unknown calendar does not match the exception it reuses

D6 specifies `Trading calendar 'X' not found`. The exception the design reuses (`data/base/trading_calendar.py:111`) formats `… not found in database`. Pick one and say which.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two classification gaps in D1, D3 and D4

- `trading_holidays.market_status` is `VARCHAR(32) NOT NULL DEFAULT 'closed'` with no CHECK (`migrations/minute.py:1213`). The D3 table covers only three values, and `MarketStatus(...)` raises `ValueError` for any other (`trading_calendar.py:412`). Say that an unknown value fails with the 500 path.
- D1 (line 121) says a weekend date has `holiday_name: null`. D4 (line 158) says any date with a holiday row carries its name. The seeds shift holidays to weekdays (`seed_calendar.py:81-84`), so this does not occur today, but the design should state which rule wins.

Reviewer: haiku-xhigh, run 1

### [NOTE] A weekday with no session and no holiday row inside the span reads as silently closed

D2 refuses to treat missing rows as closed outside the span because that is "silently wrong data". Inside the span, a weekday hole reads as `closed` with a null name, with no detection. Population gaps are not a normal case, so this is a NOTE. A test that every weekday in the span has a session or a holiday row would catch it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Test case at line 341 is unverified

The case expects `end=2025-07-07T00:00:00` to return 422. I could not run pydantic here, and no existing test pins this case. Run it before relying on it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Slice 301 is consumed but not declared as a dependency

Line 242 says the walkthrough's CME history comes from slice 301, which is complete (its frontmatter, `dependencies: []`). The frontmatter and the Prerequisites section (lines 69–73) list only 174 and 190.

Reviewer: haiku-xhigh, run 1

### [NOTE] The parent architecture's endpoint map and Symbol Detail example would not mention the new routes

The architecture's endpoint section lists each slice's routes ("Added by slice 188", "Added by slice 191") and its Symbol Detail example (180-arch lines 141–168) has no `calendar` field. The design does not include an update to the parent.

Reviewer: haiku-xhigh, run 1

### [NOTE] Handler and model files are already over the size guideline

`api_server/app.py` is about 380 lines and `models/responses.py` about 360, both above the ~300-line guideline. The design adds handlers to `app.py`. Put new handlers in their own module.

Reviewer: haiku-xhigh, run 1

### [NOTE] The status rule is a projection, not computation, and should say so

The architecture excludes "aggregation or computation" from the API (180-arch line 363), with slice 191 as the only exception. D3's `status` is derived from two stored tables, which is a projection like `CoverageVerdict.from_verdict`. One sentence in D3 saying so would close the question.

Reviewer: haiku-xhigh, run 1

### [NOTE] Existing data-layer helpers for the same refusal are not mentioned

`OutOfPopulatedRangeError` (`src/manta_trading/data/base/trading_calendar.py:114-140`) already refuses instants outside a calendar's populated sessions, for the same reason D2 gives (slice 221 D7). D2 rejects `SessionHorizonError` and adds `CalendarSpanError` without mentioning it. Reuse it, or say why a date-based version is needed.

Reviewer: haiku-xhigh, run 2

### [NOTE] Interfaces and D2 disagree on how 422 bodies are built

Interfaces Required says the 422 bodies come from `admission.Refusal` and `RefusalReason`. D2 makes the span refusal its own exception with its own handler. Pick one. `Refusal` already merges extra fields into the body (`app.py:239-242`) and needs no new handler, though the data layer would then import FastAPI-bound types.

Reviewer: haiku-xhigh, run 2

### [NOTE] `symbol_calendar()` already resolves a symbol's calendar

`src/manta_trading/data/base/symbol_calendar.py:31-52` resolves a symbol to its calendar in one query for the bars route. It raises on a null calendar (lines 49-50), which is presumably why the design reads the column directly. Say so, so the second path to the same column is a decision.

Reviewer: haiku-xhigh, run 2

### [NOTE] Error-path coverage is incomplete

- D6 gives the 404 body as `Trading calendar 'X' not found`. `CalendarNotFoundError` produces `... not found in database` (`trading_calendar.py:111`). Pick one.
- The 504 is declared (line 184) but not in D6. The app's `QueryCanceled` handler already covers it (`app.py:246-285`); say so.
- `MarketStatus(row["market_status"])` raises `ValueError` on an unexpected value (`trading_calendar.py:412`), and `trading_holidays.market_status` has no CHECK constraint (`minute.py:1213`). D3 covers only the contradictory pairs. The generic handler turns this into a logged 500, which is acceptable, but add it to Test Cases.

Reviewer: haiku-xhigh, run 2

### [NOTE] Test case at line 341 may not hold

unverified: I could not run pydantic here. My understanding is that pydantic v2 accepts a datetime string whose time is exactly `00:00:00` for a `date` field and rejects non-zero times. If so, `end=2025-07-07T00:00:00` returns 200, not the 422 this line expects. Check it, and consider a non-zero time such as `T13:00:00`.

Reviewer: haiku-xhigh, run 2

### [NOTE] `app.py` is already over the size guideline

`src/manta_trading/api_server/app.py` is about 378 lines, past the project's ~300-line guideline, and the design adds two more handlers there. Register the calendar handlers from `routes/calendars.py` or a small helper module.

Reviewer: haiku-xhigh, run 2

### [NOTE] The architecture's endpoint map is not amended

Slices 188, 189 and 191 each added an entry to the architecture (the Endpoints section, the Symbol Detail example and the Code Location layout). This design adds none. Add entries, or state that the architecture update is out of scope.

Reviewer: haiku-xhigh, run 2

### [NOTE] D5 departs from the architecture's one-ceiling convention without saying so

Row-producing routes reuse `MT_API_MAX_BARS_PER_REQUEST` by architectural choice (`180-arch.data-serving.md:336-342`). Leaving the sessions route uncapped is sound because the span bounds the response, but the design should name this as an exception where the architecture lists the others.

Reviewer: haiku-xhigh, run 2

### [NOTE] The docs-gate markers are not specified

`check_api_docs.py` requires an `<!-- endpoint: … params: … errors: … -->` marker in both `reference.md` and `agents.md` for each path (`scripts/check_api_docs.py:407-436`), and `test/unit/api_server/test_api_docs.py` runs the gate under pytest. The "passes" criterion does not say the markers are needed. The gate's message names the fix, so this is under-specification, not a blocker.

Reviewer: haiku-xhigh, run 2

### [NOTE] The walkthrough timing target is not numeric

The plan sets "well under a second" for a year of sessions (`180-slices.data-serving-api.md:48`), and step 6 repeats it without a number. Give a bound, such as `< 1 s`, so the step has a pass or fail result.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 26233 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 139
- Tokens — prompt / cached / cache write / completion / reasoning: 9727738 / 9209432 / 518186 / 265874 / not computed
- Duration: 1174.1 s
- Cost: $1.38
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
