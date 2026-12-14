---
docType: review
layer: project
reviewType: code
slice: trading-calendar-endpoint
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/192-slice.trading-calendar-endpoint.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: 95fb1a21767e3cfdd7449767843204c5facda681
reviewedBlob: 1f6300c9116035d5015d92c78eb4ba9e94369a3c
reviewedBlobCurrent: true
revision_number: 2
injected: []
filesRead:
  - "src/manta_trading/market/calendar_days.py"
  - "src/manta_trading/api_server/routes/calendars.py"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/api_server/admission.py"
  - "src/manta_trading/data/base/symbol_calendar.py"
  - "src/manta_trading/market/session_phases.py"
  - "src/manta_trading/api_server/app.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/api_server/routes/symbols.py"
  - "src/manta_trading/data/base/session_population.py"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "docs/api/openapi.json"
  - "test/load/test_191_quotes_nfr.py"
  - "test/load/conftest.py"
  - "src/manta_trading/data/base/trading_calendar.py"
  - "test/tick_support/parity_seed.py"
  - "src/manta_trading/data/base/session_extension.py"
  - "src/manta_trading/cli/commands/calendar_sessions.py"
searches:
  - "grep exception_handler|_logger|HTTPException|def create_app|lifespan|statement_timeout|QueryCanceled|CalendarDataError|MissingExtendedBounds|OutOfHorizon|SessionHorizon in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/app.py"
  - "grep class MarketStatus|class OutOfHorizonError|class CalendarNotFoundError|CLOSED|EARLY_CLOSE|LATE_OPEN|OPEN\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/trading_calendar.py"
  - "grep NOT_FOUND_RESPONSE|GATEWAY_TIMEOUT_RESPONSE|UNPROCESSABLE|422 in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep exchange_name AS calendar_name|CALENDARS_LIST_SQL|holidays_seeded_through FROM trading_calendars|INSERT INTO trading_sessions|trading_calendar_id|def is_weekend|weekday\\(\\) in /home/manta/source/repos/manta/trading-data/src"
  - "grep /api/v1/symbols/\\{symbol\\}|/api/v1/gaps|api/v1/quotes in /home/manta/source/repos/manta/trading-data"
  - "grep \"/api/v1/calendars|\"calendar\":|\"EXPECTED|\"/api/v1/symbols/\\{symbol\\}\" in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep calendar|/api/v1/symbols/\\{symbol\\} in /home/manta/source/repos/manta/trading-data/docs/api"
  - "grep calendar|Calendar in /home/manta/source/repos/manta/trading-data/CHANGELOG.md"
  - "grep ^    \"/api/v1/ in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep def (migrated_db|session_migrated_db|migrated_tick_db|tick_client|client_for|seed_ticks_only|sessions_dated|_client)\\b|asyncio_mode|timeout in /home/manta/source/repos/manta/trading-data"
  - "list_files **/conftest.py in /home/manta/source/repos/manta/trading-data/test"
  - "grep asyncio_mode|timeout|markers|\\[tool.pytest in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "grep def (migrated_db|session_migrated_db|migrated_tick_db|tick_client)|session_migrated|trading_sessions|NYSE|2025 in /home/manta/source/repos/manta/trading-data/test/conftest.py"
  - "grep def (migrated_db|session_migrated_db|migrated_tick_db|tick_client|client)\\b|session_migrated_db|sessions in /home/manta/source/repos/manta/trading-data/test/integration/api_server/conftest.py"
  - "grep def (seed_ticks_only|client_for|sessions_dated|calendar_for_product)\\b|class ParityDb|^SESSION\\b|^SESSION:|TICK_UNIVERSE\\b.*=|class TickUniverseEntry|product: str in /home/manta/source/repos/manta/trading-data"
  - "grep ^async def sessions_dated\\(|^async def seed_ticks_only\\(|^def client_for\\(|^class ParityDb|^SESSION\\b|^def calendar_for_product|^TICK_UNIVERSE|product: str|calendar: str in /home/manta/source/repos/manta/trading-data"
  - "grep from manta_trading\\.(market|data) in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models"
  - "grep def with_sunday_opens|def is_dated|weekday|Sunday|Saturday|weekend in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/session_eras.py"
  - "grep API_SERVING_SESSION\\b|def get_db|def ingest_inputs|class TickWindow|open_ns: int|close_ns: int in /home/manta/source/repos/manta/trading-data"
  - "grep TRADING_SESSIONS_EXTENSION_YEARS\\s*=|HOLIDAY_SEED_YEARS|holidays_seeded_through|def seed_holidays|range\\(.*year|END_YEAR|through_year in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep TRADING_SESSIONS_EXTENSION_YEARS\\s*(:\\s*\\w+\\s*)?=|HOLIDAY_SEED\\w*\\s*=|SEED_THROUGH\\w*\\s*=|seeded_through.*2028|2028-12-31 in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep 2028|2029 in /home/manta/source/repos/manta/trading-data/test/integration/api_server"
  - "grep def _apply_nyse_session_bounds|DELETE FROM trading_sessions|2028|holidays_seeded_through|datetime.now|date.today in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep DELETE|datetime.now|date.today|end_year|2028|seeded_through|extend_calendar_sessions|populate_trading_sessions in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/nyse_session_bounds.py"
  - "grep \"id\": \"026_|_SEED_END_YEAR\\s*=|NYSE_HOLIDAYS_SEEDED_THROUGH\\s*=|\"_run_trading_sessions_population\" in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def test_the_whole_held_span|def test_a_range_outside|2028-12-29|2028-12-30|assert all\\(|^_INSTANTS|def test_outside_the_held_sessions|reason|range_reversed|raise HTTPException|_CALENDAR_NOT_FOUND_RESPONSE:  in /home/manta/source/repos/manta/trading-data"
turns: 55
promptTokens: 3365513
cachedTokens: 3165986
cacheWriteTokens: 199473
completionTokens: 91418
durationSeconds: 400.9
costUsd: 0.443705
runId: run-20261214-p6-075cbceb
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: consistency-rot
    summary: "Span refusal returns a 422 with no machine-readable reason, unlike its sibling refusals"
    location: "src/manta_trading/api_server/routes/calendars.py:105-109"
  - id: F002
    severity: concern
    category: consistency-rot
    summary: "A second 404 constant on the sessions route, against the project's define-once rule"
    location: "src/manta_trading/api_server/routes/calendars.py:35-40"
  - id: F003
    severity: concern
    category: correctness
    summary: "Weekend rows are not held to the damaged-data rule the weekday case enforces"
    location: "src/manta_trading/market/calendar_days.py:93-123"
  - id: F004
    severity: note
    category: architectural-decay
    summary: "Two copies of the calendar-list SQL, kept aligned by a comment"
    location: "src/manta_trading/market/calendar_days.py:26-37"
  - id: F005
    severity: note
    category: performance-resource
    summary: "One request reads the same calendar row twice"
    location: "src/manta_trading/market/calendar_days.py:173-180"
  - id: F006
    severity: note
    category: documentation-drift
    summary: "`ErrorResponse.reason` docs and the 422 description no longer match what is sent"
    location: "src/manta_trading/api_server/models/responses.py:323-326"
  - id: F007
    severity: pass
    category: documentation-drift
    summary: "The committed OpenAPI artifact matches the new routes and the symbol `calendar` field"
    location: "docs/api/openapi.json"
  - id: F008
    severity: pass
    category: error-handling-observability
    summary: "A damaged-data error reaches the logged 500, as the docstrings say"
    location: "src/manta_trading/market/calendar_days.py:74-77"
  - id: F009
    severity: note
    category: test-debt
    summary: "Committed OpenAPI artifact is not updated in this diff"
    location: "test/unit/api_server/test_openapi_artifact.py"
  - id: F010
    severity: note
    category: error-handling-observability
    summary: "Horizon error handling is not visible in the calendar route"
    location: "src/manta_trading/api_server/routes/calendars.py"
---

# Review: code — slice 192

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 9 findings | $0.4317 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0120 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | test/integration/api_server/test_calendars.py:191-215 | Integration tests pin the held span to 2028, which is derived from the wall clock |

## Findings

### [CONCERN] Span refusal returns a 422 with no machine-readable reason, unlike its sibling refusals

The route raises a bare `HTTPException` for `CalendarSpanError`, so the body is `{"error": ...}` only. Its siblings on the same route are structured. A reversed range raises `range_reversed` (`routes/calendars.py:79-83`, `admission.py:89-91`). The horizon refusal sends `reason: calendar_horizon` (`app.py:315-331`). `RefusalReason` (`admission.py:61-70`) is the closed set that issue #23 introduced, and `ErrorResponse.reason` is documented as set on refusals (`models/responses.py:323-326`). A client must now parse prose to tell "outside the held sessions" from "bad filter". Raw `HTTPException` 422s do exist elsewhere (`routes/quotes.py:44`, `routes/status.py`), so this is not the only pattern. But this route now has two structured range refusals and one bare one. Add a `RefusalReason` value and raise through `_refuse`, then update the exact-body assertions at `test_calendars.py:207-211` and `test/unit/api_server/test_calendars_route.py::test_outside_the_held_sessions`.

Reviewer: haiku-xhigh

### [CONCERN] A second 404 constant on the sessions route, against the project's define-once rule

`models/responses.py:337-346` already defines `NOT_FOUND_RESPONSE` for every route that can answer 404. The 504 constant's docstring says "Defined once — a per-route literal would drift" (`responses.py:358-360`). This slice adds `_CALENDAR_NOT_FOUND_RESPONSE` with its own wording, and changes the shared docstring to say "The calendar sessions route declares its own." The shared description still reads "symbol, product, contract, series, event or market," so the wording now diverges for this route. Add "calendar" to `NOT_FOUND_RESPONSE`, use it here, and regenerate `docs/api/openapi.json`. `test_openapi_artifact.py:56-64` will flag a stale artifact.

Reviewer: haiku-xhigh

### [CONCERN] Weekend rows are not held to the damaged-data rule the weekday case enforces

`project_day` refuses a weekday with neither a session nor a holiday row (lines 96-100). It does not apply the same rule to weekends, and it errs in both directions.
1. A session row on a Saturday or Sunday with no holiday row is returned as `open`, with its stored instants (lines 107-123). Nothing writes such a row. `populate_trading_sessions` skips weekends before it reads holidays (`src/manta_trading/data/base/session_population.py:107-109`), and `with_sunday_opens` dates Sunday-opening sessions on Monday (`src/manta_trading/data/base/session_eras.py:125-143`). So the row is damage, and the API would serve it as an open session.
2. An `early_close` or `late_open` holiday on a weekend, with no session, hits the `not closure` branch (lines 101-105). It raises `CalendarDataError`, which becomes a 500 for every range containing that date. The populator never creates a session there, so the row is inert, not damage.
Likelihood is low: `seed_calendar.py:159` and `:175` guard the altered-hours holidays to weekdays. Still, neither case has a test. Decide whether a weekend holiday row is closed or damaged, make `project_day` refuse weekend session rows, and add a unit test for each.

Reviewer: haiku-xhigh

### [NOTE] Two copies of the calendar-list SQL, kept aligned by a comment

`CALENDARS_LIST_SQL` and the inline SELECT in `TradingCalendar._ensure_loaded` (`src/manta_trading/data/base/trading_calendar.py:197-207`) select the same columns under the same aliases. The comment at `calendar_days.py:24-25` says they must match, but nothing enforces it. The slice moved one copy rather than removing the duplicate. `data/base` cannot import from `market` without a cycle, since `calendar_days` imports `data.base`. The shared constant belongs in `data/base`.

Reviewer: haiku-xhigh

### [NOTE] One request reads the same calendar row twice

`calendar_by_id` (`calendar_days.py:133-146`) already reads the `trading_calendars` row for the id. `calendar_days` then calls `_has_extended_hours` (line 211) to read `has_extended_hours` from the same row. That is one extra round trip per request, plus a `CalendarNotFoundError` path that can fire only if the row is deleted between the two reads. Carrying the flag in what `calendar_by_id` returns would remove it. Low priority.

Reviewer: haiku-xhigh

### [NOTE] `ErrorResponse.reason` docs and the 422 description no longer match what is sent

The docstring says `reason` is set for "a row ceiling, a trade ceiling or a reversed range. Absent on every other error." The sessions route sends `reason: calendar_horizon` (`app.py:315-331`), which the enum already has. The 422 description in `_openapi_with_both_422_shapes` (`app.py:371-376`) lists "a ceiling, a reversed range, a bad filter" and omits the horizon and span refusals. Update both when the span refusal gets its reason.

Reviewer: haiku-xhigh

### [PASS] The committed OpenAPI artifact matches the new routes and the symbol `calendar` field

At HEAD the artifact has 30 path keys, matching `EXPECTED_ARTIFACT_PATH_COUNT` (`test/unit/api_server/test_openapi_artifact.py:126`). It includes `/api/v1/calendars` and `/api/v1/calendars/{calendar_id}/sessions`, and `calendar` on the symbol-detail schema (around line 4679). The 404 description on the sessions route matches the route's own constant.

Reviewer: haiku-xhigh

### [PASS] A damaged-data error reaches the logged 500, as the docstrings say

`CalendarDataError` is a `RuntimeError`. The route catches only `CalendarNotFoundError` and `CalendarSpanError` (`routes/calendars.py:100-109`), so the error reaches the `Exception` handler. That handler calls `_logger.exception` and returns the sanitized `{"error": "internal server error"}` (`app.py:333-340`). `test_calendars_route.py::test_damaged_calendar_data_is_a_sanitized_500` pins this.

Reviewer: haiku-xhigh

### [NOTE] Committed OpenAPI artifact is not updated in this diff

`EXPECTED_ARTIFACT_PATH_COUNT` moves from 28 to 30 to account for the two new calendar paths. The diff does not touch `docs/api/openapi.json`. If the artifact test compares the generated schema against that committed file, the artifact needs regenerating in this change. I could not check that without reading the file.

Reviewer: haiku

### [NOTE] Horizon error handling is not visible in the calendar route

`get_calendar_sessions` catches `CalendarNotFoundError` and `CalendarSpanError` but not `SessionHorizonError`. `test_past_the_horizon` expects that error to become a 422 with `reason: calendar_horizon`. That only works if an app-level exception handler maps it, which I could not confirm from the diff alone. The same applies to the `_logger` patch target in `test_damaged_calendar_data_is_a_sanitized_500`.

Reviewer: haiku

### Run Digest

- Response length: 7416 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 55
- Tokens — prompt / cached / cache write / completion / reasoning: 3365513 / 3165986 / 199473 / 91418 / not computed
- Duration: 400.9 s
- Cost: $0.44
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
