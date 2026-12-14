---
docType: review
layer: project
reviewType: tasks
slice: trading-calendar-endpoint
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: 92c17c36820720d54eb486db3fe6f2c06c34a017
reviewedBlob: 2ee4c25f36212db2e62bd4cc49e33f3eacfb8677
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md"
    chars: 21227
    sha256: 17b3dbed9e13c7346fcfd1a7eda538d0c330f5e5d5fa0b4f8d14a0cd5cc1dcee
    whole: true
  - key: against
    path: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md"
    chars: 23205
    sha256: 745bcd9c836f75b4d9f54af90b673f29895effbe786be6d857a01167d756c14d
    whole: true
filesRead:
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/data/base/symbol_calendar.py"
  - "src/manta_trading/data/base/trading_calendar.py"
  - "src/manta_trading/api_server/routes/symbols.py"
  - "src/manta_trading/api_server/app.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "test/unit/test_cli_data.py"
  - "test/unit/api_server/test_openapi_error_contract.py"
  - "test/unit/api_server/test_query_canceled.py"
  - "scripts/dump_openapi.py"
  - "scripts/check_api_docs.py"
  - "test/tick_support/parity_seed.py"
  - "test/integration/api_server/test_symbols_search.py"
  - "src/manta_trading/market/session_phases.py"
  - "src/manta_trading/cli/commands/serve.py"
  - "test/integration/test_api_docs_examples.py"
  - "src/manta_trading/data/tick/universe.py"
  - "project-documents/user/architecture/180-slices.data-serving-api.md"
  - "test/unit/api_server/test_api_docs.py"
  - "docs/api/reference.md"
  - "src/manta_trading/api_server/admission.py"
  - "test/conftest.py"
  - "docs/api/agents.md"
  - "src/manta_trading/api_server/routes/bars_admission.py"
  - "test/unit/api_server/test_symbols.py"
  - "src/manta_trading/api_server/routes/quotes.py"
  - "src/manta_trading/api_server/models/futures_catalog.py"
  - "test/unit/api_server/test_health.py"
  - "test/unit/api_server/test_openapi_operations_schema.py"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "src/manta_trading/api_server/deps.py"
  - "project-documents/ai-project-guide/project-guides/rules/git.md"
searches:
  - "grep CALENDARS_LIST_SQL|def calendars_list|test_sql_selects_only_real_columns in /home/manta/source/repos/manta/trading-data"
  - "grep def session_bounds|def check_horizon|class SessionHorizonError|class SessionMode|class SessionBounds|class MissingExtendedBoundsError|def _.*session in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep class MarketStatus|class CalendarNotFoundError|class SymbolCalendar|class SymbolCalendar|CLOSED|EARLY_CLOSE|LATE_OPEN in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def not_found|def range_reversed|class Refusal|def refusal in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep exception_handler|add_exception_handler|QueryCanceled|include_router|statement_timeout|def _.*handler|status_code=|lifespan|create_task|background in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/app.py"
  - "grep class SymbolDetail|class SymbolSummary|GATEWAY_TIMEOUT_RESPONSE|NOT_FOUND_RESPONSE|ErrorResponse\\b|UNPROCESSABLE|HTTP_422|anyOf|REFUSAL in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep range_reversed|start > end|start>end|reversed in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT|NOT_FOUND_ROUTES|def test_504_is_declared_on_every_data_route|_INSTRUMENT\\b|_INSTRUMENT =|test_symbol_detail_available_empty|SymbolDetail\\(|ErrorResponse|info|version in /home/manta/source/repos/manta/trading-data/test"
  - "grep mt data calendars list|calendars.*list|--json in /home/manta/source/repos/manta/trading-data/test"
  - "grep _INSTRUMENT|test_symbol_detail_available_empty|SymbolDetail|def test_|statement_timeout|fixture|def test_app|TestClient\\( in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_symbols.py"
  - "grep statement_timeout|def .*app|fixture|def test_app|create_app|dependency_overrides|get_db in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_quotes_route.py"
  - "grep app\\.routes|openapi\\(\\)\\[.paths.\\]|def test_504_is_declared_on_every_data_route|ROUTE|data_route in /home/manta/source/repos/manta/trading-data/test"
  - "grep from:|endpoint:|Captured|2,?000|errors:|def |re\\.compile|MARKER|marker in /home/manta/source/repos/manta/trading-data/scripts/check_api_docs.py"
  - "grep DOCUMENT_PATHS|REMEDY =|statuses_checked|paths_checked in /home/manta/source/repos/manta/trading-data/scripts/check_api_docs.py"
  - "grep ^#{1,4} |Captured|holidays_seeded_through|NOT_FOUND|404|Does this symbol exist|row ceiling|ceiling|session_date|UTC date|calendar in /home/manta/source/repos/manta/trading-data/docs/api/reference.md"
  - "grep ^#{1,4} |Does this symbol exist|404|calendar|Captured|<!-- endpoint|<!-- from in /home/manta/source/repos/manta/trading-data/docs/api/agents.md"
  - "list_files project-documents/user/architecture/180-* in ."
  - "grep Aggregation or computation|What This Does NOT Include|### Quotes|Quotes|Symbol Detail|Error Handling|slice 191|404|422|calendar in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-arch.data-serving.md"
  - "grep def seed_ticks_only|open_ns|close_ns|2024-12-03|^SESSION|^def |^[A-Z_]+ = in /home/manta/source/repos/manta/trading-data/test/tick_support/parity_seed.py"
  - "grep seed_ticks_only|ParityDb|parity_seed in /home/manta/source/repos/manta/trading-data/test"
  - "grep def (session_migrated_db|migrated_db|migrated_tick_db|client_for|test_db|_db)\\b|@pytest.fixture|scope= in /home/manta/source/repos/manta/trading-data/test"
  - "grep def client_for|def seed|tick_support|lifespan|contextmanager in /home/manta/source/repos/manta/trading-data/test/tick_support/api.py"
  - "grep def serve|\"--host\"|\"--port\"|host:|port:|tick_db|def health|class HealthResponse|tick_db: in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^    \"/api/v1/ in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep calendars|\"list\"|--json in /home/manta/source/repos/manta/trading-data/test/integration"
  - "grep Captured|captured in /home/manta/source/repos/manta/trading-data/test"
  - "grep \"version\": \"|^version|version = in /home/manta/source/repos/manta/trading-data"
  - "grep Query\\(|from_|until|alias=|granularity|rule:|: str \\| None = None|start:|end: in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/futures_time_bars.py"
  - "grep calendar=|calendar:|CME_|NYSE|CME_EQUITY|CME_METALS|TickUniverseEntry\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick/universe.py"
  - "grep 192|NFR|[Ll]oad test|latency|second|tests/load|p95|budget in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep SymbolDetail\\(|_INSTRUMENT|calendar_days|class CalendarDay|SessionStatus|CalendarSpanError|CalendarDataError|routes/calendars|models/calendars in /home/manta/source/repos/manta/trading-data"
  - "grep 192|trading-calendar|calendar endpoint|NFR|non-functional|performance|second in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep CREATE TABLE.*trading_holidays|CREATE TABLE.*trading_sessions|holiday_name|market_status\\s+VARCHAR|holiday_date\\s+DATE|session_date\\s+DATE|PRIMARY KEY \\(calendar_id|trading_calendar_id in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep openapi|artifact|/api/v1/symbols/|docs/api in /home/manta/source/repos/manta/trading-data/test/integration/api_server"
  - "grep check_api_docs|paths_checked|markers_checked|statuses_checked|params_checked|NOT_FOUND_RESPONSE|len\\(schemas|schemas\"\\]\\)|len\\(spec\\[|== 17|== 28|== 29 in /home/manta/source/repos/manta/trading-data/test"
  - "list_files test/unit/market/**/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep env_file|dotenv|load_dotenv|\\.env\" in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep /api/v1/|28 paths|endpoints in /home/manta/source/repos/manta/trading-data"
  - "grep ENV_FILE in /home/manta/source/repos/manta/trading-data/src/manta_trading/config/__init__.py"
  - "grep /api/v1/|endpoint in /home/manta/source/repos/manta/trading-data/README.md"
  - "grep CALENDARS_LIST_SQL|def calendars_list|def session_bounds|def check_horizon|class SessionHorizonError|class MissingExtendedBoundsError|class SessionMode|class SessionBounds|class MarketStatus|class CalendarNotFoundError|class SymbolCalendar|def range_reversed|def not_found|GATEWAY_TIMEOUT_RESPONSE\\s*\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep GATEWAY_TIMEOUT_RESPONSE|NOT_FOUND_RESPONSE|_INSTRUMENT_SQL|class SymbolDetail|range_reversed\\(|run_in_executor|class ErrorResponse|trading_calendar_id|calendar in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT|NOT_FOUND_ROUTES|def test_504_is_declared_on_every_data_route|_INSTRUMENT\\b|_INSTRUMENT_|SymbolDetail\\(|def test_symbol_detail_available_empty|raise_server_exceptions|def _client|statement_timeout|seed_ticks_only|def client_for|MT_TIMESCALE_TEST_URL|def session_migrated_\u2026 in /home/manta/source/repos/manta/trading-data/test"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT|NOT_FOUND_ROUTES|def test_504_is_declared_on_every_data_route|^_INSTRUMENT|SymbolDetail\\(|def test_symbol_detail_available_empty|_INSTRUMENT\\s*=|_INSTRUMENT_[A-Z_]*\\s*= in /home/manta/source/repos/manta/trading-data/test"
  - "grep def session_migrated_db|def migrated_db|def ephemeral_db|def session_ephemeral_db|def client_for|def seed_ticks_only|open_ns|close_ns in /home/manta/source/repos/manta/trading-data/test"
  - "grep \"version\"|\"/api/v1/ in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep ^version|version\\s*=|def package_version in /home/manta/source/repos/manta/trading-data"
  - "grep ^#{1,4} |<!-- endpoint:|<!-- from:|Captured in /home/manta/source/repos/manta/trading-data/docs/api/reference.md"
  - "grep ^#{1,4} |<!-- endpoint:|<!-- from:|Captured|Does this symbol|\u00a75|404 in /home/manta/source/repos/manta/trading-data/docs/api/agents.md"
  - "grep api/v1/symbols/|fetchone\\.return_value|_INSTRUMENT|SymbolDetail in /home/manta/source/repos/manta/trading-data/test"
  - "list_files test/**/test_quotes_route.py in /home/manta/source/repos/manta/trading-data"
  - "list_files {test/unit/market,test/integration/api_server,test/tick_support}/* in /home/manta/source/repos/manta/trading-data"
  - "grep api/v1/symbols/|fetchone\\.return_value|_INSTRUMENT\\b in /home/manta/source/repos/manta/trading-data/test"
  - "grep latency|p95|p99|NFR|seconds in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture"
  - "grep ^#{1,4} |Quotes|Symbol Detail|calendar|Aggregation or computation|404|422|sub-second|second in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-arch.data-serving.md"
  - "grep INSERT INTO instruments|insert into instruments|INSERT INTO trading_calendars|CME_METALS|'NASDAQ' in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep statement_timeout|def get_db|def get_db_pool|yield in /home/manta/source/repos/manta/trading-data"
  - "grep MT_TIMESCALE_TEST_URL|session_migrated_db|migrated_db in /home/manta/source/repos/manta/trading-data/test/integration/api_server/conftest.py"
  - "grep class SessionMode|    EXTENDED|    UTC|    REGULAR|class SessionBounds|session_date:|    open:|    close:|extended_open:|extended_close:|CREATE TABLE trading_holidays|CREATE TABLE trading_sessions|CREATE TABLE trading_calendars|holiday_name|market_status|holidays_seeded_through|has_extended_hours|ex\u2026 in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep calendars.*list|calendars_list|CALENDARS_LIST|\\\"list\\\", \\\"--json\\\"|--json in /home/manta/source/repos/manta/trading-data/test"
  - "grep calendars|\\\"list\\\"|--json in /home/manta/source/repos/manta/trading-data/test"
  - "grep def serve|\"--port\"|\"--host\"|tick_db|def health in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def get_symbol|sessions|calendar in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/futures_catalog.py"
  - "grep \\brule\\b|granularity|class .*Product|calendar:|calendar\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/futures_time_bars.py"
  - "grep len\\(app\\.routes|\\.routes|exception_handlers|== 28|== 29|paths\\)\\s*==|len\\(paths|len\\(markers|markers_checked|paths_checked|== 4[0-9]|== 3[0-9]|== 2[0-9]\\b|info\\]\\[\"version|\"version\" in /home/manta/source/repos/manta/trading-data/test"
  - "list_files test/**/test_api_docs*.py in /home/manta/source/repos/manta/trading-data"
  - "grep openapi|dump_openapi|ARTIFACT in /home/manta/source/repos/manta/trading-data/test"
  - "grep class SessionStatus|class SessionDay|class CalendarDay|class CalendarSummary|class SessionDay|SessionStatus\\b in /home/manta/source/repos/manta/trading-data/src"
  - "grep reference\\.md|agents\\.md|REFERENCE|AGENTS\\b in /home/manta/source/repos/manta/trading-data/test"
  - "grep Quotes|Symbol Detail|## Endpoints|### Quotes|Aggregation or computation|404|422 in /home/manta/source/repos/manta/trading-data/test"
  - "grep set\\(body|set\\(response|\\.keys\\(\\)|== \\{\"symbol\"|\"available\"|json\\(\\)\\)\\s*==|body\\[|available in /home/manta/source/repos/manta/trading-data/test/load/test_187_api_nfr.py"
  - "grep ORDER BY|calendar|instrument in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/queries.py"
  - "grep TBBO_DAY\\s*=|def migrated_tick_db|def client_for|with TestClient|yield|TestClient\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep --check|ARTIFACT_PATH\\s*=|add_argument in /home/manta/source/repos/manta/trading-data/scripts/dump_openapi.py"
  - "grep Git Rules|git rules|slice branch|create.*branch from main in /home/manta/source/repos/manta/trading-data/project-documents"
turns: 145
promptTokens: 11844853
cachedTokens: 11278286
cacheWriteTokens: 566427
completionTokens: 282337
durationSeconds: 1208.8
costUsd: 1.552726
runId: run-20261214-p5-5ea5fdc7
squadronVersion: 0.25.10
findings:
  - id: F001
    severity: concern
    category: design-consistency
    summary: "Empty calendar past its bound: design and task disagree, and that case has no test"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:102"
  - id: F002
    severity: concern
    category: sizing
    summary: "Task 5 is too large for effort 2"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:155-176"
  - id: F003
    severity: concern
    category: test-coverage
    summary: "Per-product session bounds are checked for ES only"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:152"
  - id: F004
    severity: concern
    category: nfr
    summary: "A restated latency requirement has no load test or gate"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:203-204"
  - id: F005
    severity: concern
    category: environment
    summary: "The capture script starts the server from outside the checkout"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:162"
  - id: F006
    severity: concern
    category: accuracy
    summary: "`session_bounds` is described as keyed by date; it returns a list"
    location: "src/manta_trading/market/session_bars.py:41"
  - id: F007
    severity: concern
    category: docs-gate
    summary: "agents.md \"carrying both markers\" does not say which markers, and the gate needs an endpoint marker per new path there"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:171"
  - id: F008
    severity: concern
    category: docs
    summary: "The span refusal's 422 is not described in the reference's error table or the agents' 422 guidance"
    location: "docs/api/reference.md:256"
  - id: F009
    severity: note
    category: test-coverage
    summary: "Task 2's \"no refusal reads sessions or holidays\" is ambiguous"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:107"
  - id: F010
    severity: note
    category: existing-code
    summary: "`session_bounds` returns a list, not a date-keyed mapping"
    location: "src/manta_trading/market/session_bars.py:41"
  - id: F011
    severity: note
    category: test-coverage
    summary: "The futures parity test does not name its fixtures or calendar"
    location: "test/integration/api_server/conftest.py:32"
  - id: F012
    severity: note
    category: sequencing
    summary: "The test baseline does not cover all of test/unit/"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:209"
  - id: F013
    severity: note
    category: sequencing
    summary: "The slice branch is a precondition outside any task"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:46"
  - id: F014
    severity: note
    category: docs
    summary: "Reference §2.7's 422 row does not name the new span refusal"
    location: "docs/api/reference.md:256"
  - id: F015
    severity: note
    category: design-consistency
    summary: "Task 3 does not restate the sessions route's 422 declaration"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:118-124"
  - id: F016
    severity: note
    category: sizing
    summary: "Task 1 dictates an implementation detail, and its tests skip list_calendars"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:74-75"
  - id: F017
    severity: note
    category: metadata
    summary: "dateUpdated is one day after today"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:18"
  - id: F018
    severity: pass
    category: existing-code
    summary: "Existing-code claims and existing-test impacts check out"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md"
  - id: F019
    severity: pass
    category: sequencing
    summary: "Commit markers sit at tested points"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:81"
  - id: F020
    severity: note
    category: implementation-hint
    summary: "Task 3: `not_found` is returned, not raised, and the handler names can shadow the reader"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:118"
  - id: F021
    severity: note
    category: test-setup
    summary: "Task 4's futures check calls an async seed that needs a tick database and a temp path"
    location: "test/tick_support/parity_seed.py:88"
  - id: F022
    severity: note
    category: commits
    summary: "Commit grouping: Tasks 3 and 4 have no marker, so the Task 5 commit carries three tasks"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:114"
  - id: F023
    severity: note
    category: duplication
    summary: "Duplicated SQL: `calendar_by_id` repeats `symbol_calendar`'s projection, and the CLI keeps its own loop"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:74"
  - id: F024
    severity: note
    category: git
    summary: "The branch precondition sits outside the task list and hard-codes `main`"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:46"
  - id: F025
    severity: note
    category: process
    summary: "Task 7 asks to check off the design's Success Criteria without saying where"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:211"
  - id: F026
    severity: note
    category: coverage
    summary: "Task 6's integration test covers AAPL, not SPY; SPY is checked only on production in Task 7"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:187"
  - id: F027
    severity: note
    category: verification
    summary: "Verification limits: nothing was run, and some claims are unverified"
    location: "unverified"
  - id: F028
    severity: pass
    category: tests
    summary: "Existing pins and their changes are all named"
    location: "test/unit/api_server/test_openapi_artifact.py:126"
  - id: F029
    severity: pass
    category: error-handling
    summary: "Error mapping in the plan matches the app's handlers"
    location: "src/manta_trading/api_server/app.py:313"
  - id: F030
    severity: pass
    category: commits
    summary: "Commit markers sit at working, tested points"
    location: "project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:81"
  - id: F031
    severity: pass
    category: docs-gate
    summary: "Doc-gate marker syntax in the plan matches the gate, and the `*_time` claim holds"
    location: "scripts/check_api_docs.py:106"
---

# Review: tasks — slice 192

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 16 findings | $0.7726 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $0.7792 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 10 → 8 findings | $0.0009 |

## Findings

### [CONCERN] Empty calendar past its bound: design and task disagree, and that case has no test

Slice design D2 (line 128) says a calendar with no sessions "refuses every request with `X holds no sessions`". Test Case line 340 says "any sessions request". The data flow (design line 104) runs `check_horizon` first, and Task 2 line 102 implements that order. Task 2 then says "D2 fixes this order", which D2 does not say. Task 4 line 149 tests only a request inside the holiday bound, so no task covers an empty calendar with `end` past the bound. Correct D2 and the Test Case line to horizon-first, and add that case to Task 4.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Calendars with no sessions: horizon check versus "holds no sessions" is unresolved, and the task says D2 settles it" (project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:102)

Task 2 (line 102) runs `check_horizon` before the span check. So an `end` past the holiday bound on a calendar with no sessions gets `calendar_horizon`, and the line adds "D2 fixes this order." D2 does not say that. The design's D2 bullet (slice line 128) says such a calendar "refuses every request with `X holds no sessions`", and its Test Case (slice line 340) says "any sessions request is the `holds no sessions` `422`." The Data Flow (slice line 104) puts the horizon first. The task picks one reading and cites a design line that does not support it. Task 4 (line 149) tests only a request inside the holiday bound, so no test pins the past-horizon case either way.

Fix: record the chosen order as a decision with its reason, correct slice lines 128 and 340 to match, and add a Task 2 unit test for a session-less calendar past its horizon.

### [CONCERN] Task 5 is too large for effort 2

One task covers the artifact regeneration and two pinned-set edits, a live capture with a script and five requests, reference §3.8 and §3.9 with markers, field tables, errors, executed examples and about seven required §3.9 points, the §2.1 and §2.7 edits, an agents entry with both markers and the §5 row, envelope tests, and both gates. Split it into (a) artifact, pinned tests and gates, (b) reference §3.8–§3.9 with captures, and (c) §2.1, §2.7, agents and envelope tests. Keep the single commit at the end.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 5 bundles too many deliverables" (project-documents/user/tasks/192-tasks.trading-calendar-endpoint.md:155)

Task 5 covers artifact regeneration with two test pins, a manual capture procedure that starts and stops a server, two reference sections with field tables, the §2.1 and §2.7 edits, an agents.md entry and its §5 edits, envelope tests, and two gate runs. That is about 25 leaf items spanning code, a process, and long prose. A failure partway leaves the artifact regenerated and the gate red, with no clean resume point.

Fix: split it into (5a) artifact, pins, envelope tests and the artifact check; (5b) capture and reference §2.1, §2.7, §3.8, §3.9; (5c) agents.md and its §5 edits, with the gate check. Give 5c the commit marker, or give each part one.

### [CONCERN] Per-product session bounds are checked for ES only

The Integration Requirement (design line 266) says each futures product's session instants equal the bounds its bars were cut on. Task 4 checks this once, through `seed_ticks_only`, which ingests only the ES TBBO day (`test/tick_support/parity_seed.py:88-104`). The universe also has GC on CME_METALS (`src/manta_trading/data/tick/universe.py:88-95`), and no task checks its bounds. Add a GC case, seeded or via the synthetic-product fixture at `test/integration/api_server/conftest.py:52`, or narrow the requirement to ES and say why.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A restated latency requirement has no load test or gate

The parent slice (`project-documents/user/architecture/180-slices.data-serving-api.md:48`) restates "a year of sessions returns in well under a second". Task 7 records the step 6 time as a note, and no task adds a test under `test/load/`. Slice 187 (parent line 38) is the precedent: a load tier with a documented manual gate, and CI gating deferred to slice 907. Add a `test/load/` task for the sessions route over a year, and state that CI gating is deferred to 907 as 187 does.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The capture script starts the server from outside the checkout

Step 1 runs `.venv/bin/mt serve` from a script kept outside the repo. Settings reads `.env` by relative path (`src/manta_trading/config/__init__.py:32`, `env_file=ENV_FILE` at line 110). From another working directory the production URL is not found, and the lifespan raises "MT_TIMESCALE_DB_URL is required" (`src/manta_trading/api_server/app.py:100-101`) unless the variable is already exported. The health poll then fails after 30 seconds. The step should say to `cd` into the checkout first.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `session_bounds` is described as keyed by date; it returns a list

Task 2 step 3 (line 100) says `session_bounds(...)` and the holiday rows are "both keyed by date." `session_bounds` is declared `-> list[SessionBounds]` (session_bars.py:41-47) and builds a list (lines 59-68). The design repeats the claim (slice line 105). An implementer who follows the text and calls `.get(day)` on the result gets an `AttributeError`.

Fix: have Task 2 say to build `{b.session_date: b}` from the list, and correct slice line 105.

Reviewer: haiku-xhigh, run 2

### [CONCERN] agents.md "carrying both markers" does not say which markers, and the gate needs an endpoint marker per new path there

The design lists endpoint markers only for the two reference sections (slice lines 211-219). The gate's `check_paths` runs over both documents (`scripts/check_api_docs.py:414-421`, `DOCUMENT_PATHS` at :101). Reference §9 step 2 (`docs/api/reference.md:2516-2517`) says the gate "requires every path in both documents." All 28 current paths have an endpoint marker in agents.md. Without one per new path, `check_api_docs.py --check` in Task 5 (line 173) fails. "Both markers" reads as endpoint plus `from:`, which is wrong here.

Fix: name the two `<!-- endpoint: -->` markers for agents.md, and say whether a `from:` marker goes there too.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The span refusal's 422 is not described in the reference's error table or the agents' 422 guidance

Task 5 (lines 169-170) and the design (slice lines 229-234) update §2.7 only for the `holidays_seeded_through` and `404` rows. The §2.7 422 row (reference.md:256) says a 422 is "malformed, the range is reversed, or the result would exceed a ceiling." The "two 422 shapes" table (reference.md:266-269) lists only the `detail` shape and the reversed/ceiling `error` shape. agents.md §5's 422 row (agents.md:597) says "narrow the window ... fix the reversed range," and its 422 table (agents.md:634-637) has the same gap. The span refusal is an `error`-only 422 that none of these describe. "Narrow the window" is also wrong advice for it, since the fix is to move the range inside the held span. The architecture doc gets the new meaning (Task 7, line 201), but the two consumer documents do not.

Fix: in Task 5, add the span refusal to reference §2.7's 422 row and both 422 tables, and to agents §5's 422 row.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 2's "no refusal reads sessions or holidays" is ambiguous

`session_span` reads `trading_sessions` (line 95), and the span refusal depends on it (line 99), so the sentence cannot hold literally. The intent is that `session_bounds` and the holiday read are not called on any refusal. Say that.

Reviewer: haiku-xhigh, run 1

### [NOTE] `session_bounds` returns a list, not a date-keyed mapping

Task 2 line 100 says `session_bounds` and the holiday rows are "both keyed by date". `session_bounds` returns `list[SessionBounds]` ordered by date. The projection has to build the date-keyed dict itself.

Reviewer: haiku-xhigh, run 1

### [NOTE] The futures parity test does not name its fixtures or calendar

`seed_ticks_only(url, calendar, tmp_path)` writes to the tick database and takes the calendar as a string (`test/tick_support/parity_seed.py:88`). The sessions route reads the primary database. Task 4 line 152 should name the fixture pairing that `tick_client` uses (`session_migrated_db` with `migrated_tick_db`) and pass `CME_EQUITY` for ES.

Reviewer: haiku-xhigh, run 1

### [NOTE] The test baseline does not cover all of test/unit/

Task 7 requires all of `test/unit/` to pass, but Task 0 (line 65) baselines only three unit paths. If an unrelated unit test already fails on main, nothing records it as pre-existing. Add a full `test/unit/` run to Task 0.

Reviewer: haiku-xhigh, run 1

### [NOTE] The slice branch is a precondition outside any task

The branch is to be created "before Task 0 … (not a task)". No checkbox verifies it, and the first commit (Task 1, line 81) lands on whatever branch is checked out. Add a check under Task 0.

Reviewer: haiku-xhigh, run 1

### [NOTE] Reference §2.7's 422 row does not name the new span refusal

The row describes a 422 as malformed, reversed, or over a ceiling. The out-of-span refusal (design D5, line 166) fits none of those. Task 5 line 170 edits §2.7 only for `holidays_seeded_through` and the 404 row. §3.9 documents the refusal, so this is a completeness point: add it to the row.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 3 does not restate the sessions route's 422 declaration

Design line 174 says the sessions route declares "the 422 anyOf shape", and Task 3 does not mention it. No action is needed: `app.py:340` patches every 422 to the anyOf body, and FastAPI adds a 422 to any route with query parameters.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 1 dictates an implementation detail, and its tests skip list_calendars

Line 75 places the psycopg import inside `calendars_list`. That follows the file's convention and is not something the slice requires. `list_calendars` (line 74) has no test in Task 1's list. Task 4 line 141 covers it through the route, which is acceptable.

Reviewer: haiku-xhigh, run 1

### [NOTE] dateUpdated is one day after today

The front matter says 20261214, and today is 2026-12-13. Check the date against the file-naming convention.

Reviewer: haiku-xhigh, run 1

### [PASS] Existing-code claims and existing-test impacts check out

Verified:
- `CALENDARS_LIST_SQL` (`src/manta_trading/cli/commands/data.py:880-891`) aliases `exchange_name AS calendar_name` and orders by `calendar_id`, so Task 3's mapping and ordering hold.
- `test_sql_selects_only_real_columns` (`test/unit/test_cli_data.py:381-396`) imports from the old home, as Task 1 says.
- `EXPECTED_ARTIFACT_PATH_COUNT` is 28 (`test_openapi_artifact.py:126`), and the artifact has 28 GET paths. Its `info.version` is 0.28.3 and `pyproject.toml` has 0.29.2.
- `NOT_FOUND_ROUTES` (`test_openapi_error_contract.py:33`) and the 504 list (`test_query_canceled.py:198`) match Tasks 3 and 5.
- `_INSTRUMENT` is a 6-tuple (`test_symbols.py:116`). `SymbolDetail(` is built only in `routes/symbols.py:176` and `test_symbols.py:72`.
- The `not_found` and `range_reversed` wordings match D5.
- `app.py` maps `HTTPException` to `{"error": …}`, `QueryCanceled` to 504, `SessionHorizonError` to 422, and everything else to a sanitized 500.
- The docs-gate tests (`test_api_docs.py`) pin no count the plan changes.

Not verified here: the mypy counts (Task 0 line 67), the ruff-format status of three files (Conventions line 56), and the production data claims in the front matter.

Reviewer: haiku-xhigh, run 1

### [PASS] Commit markers sit at tested points

Markers after Tasks 1, 2, 5, 6 and 7 each follow a passing state. Tasks 3 and 4 have no marker because the unit suite is red until Task 5 (line 114), so they ship in Task 5's commit. That matches the cadence rule.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 3: `not_found` is returned, not raised, and the handler names can shadow the reader

`not_found` returns an `HTTPException`, and its docstring (`admission.py:140-141`) says callers return it so they raise it after the executor call. Step 3 (line 122) does not say where to raise it. The handler names are not given either. A route handler named `list_calendars` beside the imported reader `list_calendars` (Task 1, line 74) would shadow it. The unit tests that patch "the read functions in the route module" (line 126) would then patch the wrong object.

Fix: name the handlers (for example `get_calendars` and `get_calendar_sessions`) and say to raise the 404 in the async handler.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 4's futures check calls an async seed that needs a tick database and a temp path

`seed_ticks_only` is `async def seed_ticks_only(url, calendar, tmp_path)`. `url` is the tick database and `calendar` is the primary URL (`test_futures_time_bars.py:55` shows the call). Line 152 names neither the `await`, the `migrated_tick_db` fixture, nor `tmp_path`. The pattern is copyable from `test_futures_time_bars.py`, but naming it removes the guesswork.

Reviewer: haiku-xhigh, run 2

### [NOTE] Commit grouping: Tasks 3 and 4 have no marker, so the Task 5 commit carries three tasks

The reason is sound. A route without its artifact turns the artifact pins red (`test_openapi_artifact.py:56-70`, `test_openapi_error_contract.py:88-90`, `test_api_docs.py:51`). But Task 4's own tests pass before Task 5, so both are working, tested points under the commit rule. Either accept the bundle, or put a marker at Task 4 and note that the unit tier is red until Task 5. Not blocking.

Reviewer: haiku-xhigh, run 2

### [NOTE] Duplicated SQL: `calendar_by_id` repeats `symbol_calendar`'s projection, and the CLI keeps its own loop

`symbol_calendar` already selects `calendar_id, timezone, holidays_seeded_through` from `trading_calendars` and builds a `SymbolCalendar` (`symbol_calendar.py:40-52`). `calendar_by_id` would repeat that projection and the `ZoneInfo` mapping. The CLI keeps its own connect-and-cursor loop (`cli/commands/data.py:905-908`) rather than calling `list_calendars`, so the statement runs in two places. Project rules forbid duplicated logic.

Fix: have `calendar_by_id` and `symbol_calendar` share one row-to-`SymbolCalendar` helper, and have `calendars_list` call `list_calendars(conn)`.

Reviewer: haiku-xhigh, run 2

### [NOTE] The branch precondition sits outside the task list and hard-codes `main`

Line 46 says the slice branch is created "from `main` before Task 0 under the Git Rules (not a task)." The Git Rules do cover it (`rules/git.md:42-45`), but they fork from the configured target (`cf config get git.integration_branch`, default `main`). Use "from the target." Nothing in the task file checks which branch Task 1's commit lands on.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 7 asks to check off the design's Success Criteria without saying where

The criteria are checkboxes in the slice design (slice lines 251-262), not in the task file. Say whether the check-off goes in the design or in a note under Task 7.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 6's integration test covers AAPL, not SPY; SPY is checked only on production in Task 7

The design's Integration Requirement (slice line 267) names SPY. `test_symbols_search.py` seeds AAPL and others on NYSE (line 34), so Task 6 checks AAPL. SPY is covered only by walkthrough step 2 (Task 7), against production. That is acceptable; the task should say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] Verification limits: nothing was run, and some claims are unverified

Bash was disabled, so I verified names, signatures, counts, markers and pins by reading. Unverified: the mypy baseline of 84 errors and "nothing else differs" in the artifact (Task 0, lines 66-67); the ruff-unclean state of three files (line 56); and the production data claims (calendar spans, the 2025-07 rows, the CME times in walkthrough step 3, and the 23-bar count). Walkthrough step 6's 250 trading days is consistent with my own count for 2025 NYSE: 261 weekdays, minus 10 weekday holidays, minus the 9 January 2025 closure.

Reviewer: haiku-xhigh, run 2

### [PASS] Existing pins and their changes are all named

Checked: `EXPECTED_ARTIFACT_PATH_COUNT = 28` (:126); `NOT_FOUND_ROUTES`, compared by exact equality (`test_openapi_error_contract.py:33`, `:90`); the 504 path list (`test_query_canceled.py:198-209`); the `_INSTRUMENT` tuple and `test_symbol_detail_available_empty` (`test_symbols.py:71`, `:116`); and the `CALENDARS_LIST_SQL` import (`test_cli_data.py:383`). The unnamed docs-gate and artifact-match tests (`test_api_docs.py:51`, `test_openapi_artifact.py:56`) are covered by Task 5's regeneration and `--check` steps. I found no other unit test that the new code breaks.

Reviewer: haiku-xhigh, run 2

### [PASS] Error mapping in the plan matches the app's handlers

`SessionHorizonError` maps to 422 with `reason` and `holidays_seeded_through` (:313-329). `QueryCanceled` maps to 504 (:246-285). The generic `Exception` handler gives a sanitized 500 with `logger.exception` (:331-338). There is no `ValueError` handler, so Task 3's by-name catch of `CalendarNotFoundError` and `CalendarSpanError` is required, as written.

Reviewer: haiku-xhigh, run 2

### [PASS] Commit markers sit at working, tested points

Markers sit at the ends of Tasks 1, 2, 5, 6 and 7 (lines 81, 110, 176, 194, 213). Each follows a green step. They are not on every task, and not only at the end.

Reviewer: haiku-xhigh, run 2

### [PASS] Doc-gate marker syntax in the plan matches the gate, and the `*_time` claim holds

The planned `<!-- endpoint: … params … errors … -->` blocks match `ENDPOINT_MARKER` (:106-110). The `<!-- from: manta_trading.market.calendar_days.SessionStatus -->` sentence with four backticked tokens matches the token-set rule in `check_value_markers` (:555-567). `start:date` canonicalizes to `date` (:217-218). The design's claim that `*_time` fields fall under reference §2.1 holds (`docs/api/reference.md:71`).

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 18589 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 145
- Tokens — prompt / cached / cache write / completion / reasoning: 11844853 / 11278286 / 566427 / 282337 / not computed
- Duration: 1208.8 s
- Cost: $1.55
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Line numbers in the findings refer to the file as reviewed. Task 5 was split, so the later tasks are renumbered: symbol detail is now Task 8 and the architecture entry Task 9.

- F001 (empty calendar past its bound): changed. The horizon check runs first. Design D2 and its Test Case line now say that an empty calendar gives `holds no sessions` inside its holiday bound and `calendar_horizon` past it. The past-the-bound case is added to Task 2's unit tests and Task 4's integration tests.
- F002 (Task 5 too large): changed. Split into Task 5 (artifact, pinned tests, envelope tests), Task 6 (captures and reference) and Task 7 (agents document and gates), with the one commit after Task 7.
- F003 (session bounds checked for ES only): changed. Task 4 compares the sessions route with `sessions_dated`, the function the futures bars routes take their sessions from, for every product in `TICK_UNIVERSE`. That covers GC on CME_METALS without seeding GC ticks.
- F004 (latency requirement has no test): changed. Task 4 gains a load test for one year of NYSE sessions, median under 500 ms, the bound and form of the slice 191 test. CI gating stays with slice 907.
- F005 (capture script's working directory): changed. The script first changes to the checkout root, and the step says why.
- F006 (`session_bounds` keyed by date): changed. Task 2 says both reads return lists and to build the date-keyed dicts from them. The design's Data Flow line is corrected too.
- F007 ("both markers"): changed. Task 7 names them: one endpoint marker per new path, and the `SessionStatus` value marker on the status-token sentence.
- F008 (span refusal missing from the 422 text): changed. Task 6 adds it to reference §2.7's `422` row and shape table. Task 7 adds it to agents §5's row and table, with the advice to move the range rather than narrow it.
- F009 ("no refusal reads sessions" ambiguous): changed. The sentence was wrong as written, because `session_span` reads `trading_sessions`. It now says `session_bounds` and the holiday read are not called on a refusal.
- F010 (`session_bounds` returns a list): changed, with F006.
- F011 (futures parity test fixtures not named): no change. A note with nothing wrong to correct; `test_futures_time_bars.py` shows the call.
- F012 (baseline does not cover all of `test/unit/`): no change. A note asking for added material; a failure found in Task 9 can be checked against `main` then.
- F013 (slice branch outside any task): no change. The Git Rules create and check the branch before implementation, and git steps are not tasks in this project.
- F014 (reference §2.7 `422` row): changed, with F008.
- F015 (422 declaration not restated): no change. The finding says none is needed.
- F016 (import placement; `list_calendars` untested in Task 1): no change. The placement follows the file's convention, and Task 4 covers the function through the route.
- F017 (`dateUpdated` a day ahead): changed to 20261213.
- F018 (pass): no change.
- F019 (pass): no change.
- F020 (`not_found` returned; handler names may shadow the reader): no change. A note asking for added material; names are the implementer's choice, and the route tests would expose a shadowed reader.
- F021 (async seed needs a tick database and temp path): no change, as F011.
- F022 (one commit for the route tasks): no change. A commit after Task 4 would leave the unit suite red. The bundle now spans Tasks 3 to 7.
- F023 (duplicated SQL): rejected. The two statements differ in their tables and lookup key, and share only a one-line constructor call. The CLI and the route already share one `CALENDARS_LIST_SQL`, which is what the design asks for.
- F024 (branch precondition hard-codes `main`): no change. `git.integration_branch` is unset, so the target is `main`.
- F025 (where to check off the Success Criteria): no change. The task says "the design's Success Criteria", and those checkboxes are in the design.
- F026 (Task 6 tests AAPL, not SPY): no change. The finding accepts it; the walkthrough covers SPY.
- F027 (verification limits): no change. While writing the tasks I ran the mypy invocations, the formatter check and both `--check` scripts, and read the calendar spans from the test database and production.
- F028 (pass): no change.
- F029 (pass): no change.
- F030 (pass): no change.
- F031 (pass): no change.
