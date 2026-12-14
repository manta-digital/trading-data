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
reviewedSha: 6832219aaf9bdb6a9804881649900a408007e5f0
reviewedBlob: ca3d5f8e9444b458a7326e4e546e226b6ff23e56
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/manta_trading/market/calendar_days.py"
  - "src/manta_trading/api_server/routes/calendars.py"
  - "src/manta_trading/api_server/app.py"
  - "src/manta_trading/api_server/admission.py"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/data/base/symbol_calendar.py"
  - "src/manta_trading/data/base/trading_calendar.py"
  - "src/manta_trading/api_server/deps.py"
  - "src/manta_trading/api_server/routes/symbols.py"
  - "src/manta_trading/market/session_phases.py"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "src/manta_trading/data/base/session_population.py"
  - "test/conftest.py"
  - "test/tick_support/parity_seed.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/data/tick/plan_sessions.py"
  - "test/unit/api_server/test_openapi_error_contract.py"
  - "src/manta_trading/data/base/session_extension.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
searches:
  - "grep /api/v1/calendars|\"calendar\" in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep calendar|Calendar in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep API_SERVING_SESSION|GATEWAY_TIMEOUT_RESPONSE\\s*[:=]|class SessionMode|class DbSessionSettings in /home/manta/source/repos/manta/trading-data/src"
  - "grep SymbolDetail\\(|CalendarDay\\(|SessionDay\\(|calendar_days|session_span in /home/manta/source/repos/manta/trading-data"
  - "grep def (session_migrated_db|migrated_db|migrated_tick_db|tick_client|client_for|seed_ticks_only|sessions_dated|calendar_for_product)\\b|^SESSION\\b|asyncio_mode|timeout\\s*=|pytest-timeout|pytest-asyncio|class ParityDb|TICK_UNIVERSE\\s*[:=] in /home/manta/source/repos/manta/trading-data"
  - "grep ^    \"/api/ in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep def (session_migrated_db|migrated_db|migrated_tick_db|tick_client|client_for|seed_ticks_only|sessions_dated|calendar_for_product|_client)\\b in /home/manta/source/repos/manta/trading-data/test"
  - "grep def (populate_trading_sessions|session_interval|sessions_dated|calendar_for_product)\\b|weekday|isoweekday|weekend in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep NOT_FOUND_RESPONSE\\s*[:=]|GATEWAY_TIMEOUT_RESPONSE\\s*[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/responses.py"
  - "grep America/Denver|test cluster in /home/manta/source/repos/manta/trading-data"
  - "grep seed_ticks_only\\(|seed_parity\\(|def ingest_inputs|def session_window|def tick_minutes in /home/manta/source/repos/manta/trading-data/test"
  - "grep def calendar_for_product|calendar=|\"calendar\"|class .*Products?.*|product: str in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/futures_catalog.py"
  - "grep missing row|reason|weekday|holds no sessions|closed date|no row in /home/manta/source/repos/manta/trading-data/project-documents/user/slices/192-slice.trading-calendar-endpoint.md"
  - "grep INSERT INTO trading_sessions|insert into trading_sessions|trading_sessions \\( in /home/manta/source/repos/manta/trading-data/src"
  - "grep def _at|^DENVER|^def test_weekend|^def test_closed_holiday in /home/manta/source/repos/manta/trading-data/test/unit/market/test_calendar_days.py"
  - "grep def with_sunday_opens|def plan_segments|def is_dated|late_open|_SUNDAY|Sunday in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/session_eras.py"
turns: 38
promptTokens: 1703761
cachedTokens: 1510274
cacheWriteTokens: 193457
completionTokens: 73424
durationSeconds: 320.5
costUsd: 0.293276
runId: run-20261214-p6-075cbceb
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A weekday with no session row and no holiday row is served as closed"
    location: "src/manta_trading/market/calendar_days.py:93-99"
  - id: F002
    severity: note
    category: consistency-rot
    summary: "The sessions route declares its 404 with a private copy of `NOT_FOUND_RESPONSE`"
    location: "src/manta_trading/api_server/routes/calendars.py:35-40"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "Two different `Holiday` types in neighbouring modules"
    location: "src/manta_trading/market/calendar_days.py:48-52"
  - id: F004
    severity: note
    category: correctness
    summary: "`calendar_days` returns an empty list for a reversed range"
    location: "src/manta_trading/market/calendar_days.py:166-199"
  - id: F005
    severity: note
    category: type-contract-debt
    summary: "`list_calendars` hands an untyped dict across the market-to-API boundary"
    location: "src/manta_trading/market/calendar_days.py:119-123"
  - id: F006
    severity: pass
    category: error-handling-observability
    summary: "Sessions-route error paths reach the handlers the design names"
    location: "src/manta_trading/api_server/routes/calendars.py:100-109"
  - id: F007
    severity: note
    category: other
    summary: "Several referenced symbols could not be verified from the diff alone"
    location: "unverified"
---

# Review: code — slice 192

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 7 findings | $0.2804 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0129 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/market/calendar_days.py:132-139 | `calendar_by_id` repeats the trading-calendar-to-`SymbolCalendar` mapping |

## Findings

### [CONCERN] A weekday with no session row and no holiday row is served as closed

`project_day` returns `SessionStatus.CLOSED` whenever there is no session row and no non-closure holiday. Every writer of `trading_sessions` goes through `populate_trading_sessions`, which skips only weekends and `closed` holidays (`src/manta_trading/data/base/session_population.py:101-112`). The writers are `session_extension.py:134-150` and the migration at `minute.py:783-789`. So a weekday inside the held span with neither row is damaged data, for example a deleted session row. The API would still return `status: closed` with a 200. That is the silent-fallback case the core rules prohibit.

The module's own `CalendarSpanError` docstring (lines 68-70) says a missing row must not be read as "closed". That reasoning applies inside the span too, and the contradiction checks do not cover this case. The unit tests miss it as well: `test_weekend` (`test/unit/market/test_calendar_days.py:75`) uses a Saturday, so no test covers a weekday gap.

Fix: raise `CalendarDataError` when there is no session row, no holiday row, and `day.weekday() < 5`, then add a weekday case to the unit tests. I rated this CONCERN rather than FAIL because it needs a damaged database and no current writer produces it.

Reviewer: haiku-xhigh

### [NOTE] The sessions route declares its 404 with a private copy of `NOT_FOUND_RESPONSE`

The shared `NOT_FOUND_RESPONSE` (`src/manta_trading/api_server/models/responses.py:337-345`) is documented as "Declared on every route that can answer 404". This route declares `_CALENDAR_NOT_FOUND_RESPONSE` instead. The shared description lists symbol, product, contract, series, event and market, and omits calendar. The 404 contract test checks only which routes declare a 404, not the description, so nothing catches the drift. Adding "calendar" to the shared text and reusing it would keep the declarations in one place.

Reviewer: haiku-xhigh

### [NOTE] Two different `Holiday` types in neighbouring modules

`calendar_days.Holiday` is a NamedTuple of `(name, status)`. `src/manta_trading/data/base/trading_calendar.py:49-63` defines a `Holiday` dataclass with `holiday_date`, `holiday_name`, `market_status` and two optional times. The same name refers to two shapes in neighbouring modules, which invites mixing them up. Rename the new type, for example to `StoredHoliday`, or reuse the existing dataclass.

Reviewer: haiku-xhigh

### [NOTE] `calendar_days` returns an empty list for a reversed range

The route rejects `start > end` before it calls `calendar_days`, but the function does not check it. If both dates fall inside the held span, the span check passes, the reads return nothing, and `range((end - start).days + 1)` is empty. The function then returns `[]` for a call whose docstring promises one row per date. The route guard is the only protection today. Adding a `ValueError` guard inside `calendar_days` would make the function fail explicitly.

Reviewer: haiku-xhigh

### [NOTE] `list_calendars` hands an untyped dict across the market-to-API boundary

`list_calendars` returns `list[dict[str, Any]]`. The route reads keys such as `row["calendar_name"]`, which are SQL aliases defined in `CALENDARS_LIST_SQL` (lines 25-36). The unit test's `_ROW` fixture in `test/unit/api_server/test_calendars_route.py` copies those alias names by hand, so it cannot catch an alias change. The integration test `test_list_equals_the_calendar_table` does catch it. A small typed record built in the SQL layer would move that failure to the type checker.

Reviewer: haiku-xhigh

### [PASS] Sessions-route error paths reach the handlers the design names

I read `app.py` and the route. An unknown id raises `CalendarNotFoundError`, which the route turns into a 404 (lines 102-104). A span refusal raises `CalendarSpanError`, which becomes a 422 `{"error": ...}` (lines 105-109) through the `HTTPException` handler at `app.py:228-246`. A horizon refusal is not caught here, so it reaches the 422 `calendar_horizon` handler at `app.py:315-331`. A `CalendarDataError` reaches the logged 500 at `app.py:333-340`. A statement timeout reaches the 504 handler at `app.py:248-287`. This matches the D5 table in the slice design. I verified this by reading the code, not by running the tests.

Reviewer: haiku-xhigh

### [NOTE] Several referenced symbols could not be verified from the diff alone

Without file access, these references could not be checked against their definitions: `CalendarNotFoundError.calendar_id` (used in `routes/calendars.py` when building the 404), `starlette.status.HTTP_422_UNPROCESSABLE_CONTENT` (used in the sessions route's `HTTPException`), `manta_trading.api_server.app._logger` (patched in `test_calendars_route.py::test_damaged_calendar_data_is_a_sanitized_500`), and the `SessionHorizonError` constructor arity used in the unit tests. The changed lines are consistent with their usage, but a reviewer with repository access should confirm them.

Reviewer: haiku

### Run Digest

- Response length: 5693 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 38
- Tokens — prompt / cached / cache write / completion / reasoning: 1703761 / 1510274 / 193457 / 73424 / not computed
- Duration: 320.5 s
- Cost: $0.29
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
