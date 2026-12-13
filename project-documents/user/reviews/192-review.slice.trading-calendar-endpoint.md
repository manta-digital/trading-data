---
docType: review
layer: project
reviewType: slice
slice: trading-calendar-endpoint
conventionsSource: none
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/192-slice.trading-calendar-endpoint.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: 4d3fa0a61fae08730c310066ab3079fc79bfdf54
reviewedBlob: d2c77143652b1ad821f20327e234984cedcf64a1
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 59
injected:
  - key: input
    path: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md"
    chars: 21610
    sha256: e657d5ac5283adea7fb43e8b625065297b555d195b5e0d31e05ccc26aca70cb4
    whole: true
  - key: against
    path: "project-documents/user/architecture/180-arch.data-serving.md"
    chars: 26378
    sha256: 0c3b6d20a9078e9836a2be457a758de8f10fdde953cc279672a550c1623caabc
    whole: true
filesRead:
  - "project-documents/user/architecture/180-slices.data-serving-api.md"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/data/base/trading_calendar.py"
  - "src/manta_trading/data/base/symbol_calendar.py"
  - "src/manta_trading/api_server/admission.py"
  - "src/manta_trading/api_server/app.py"
  - "src/manta_trading/api_server/routes/symbols.py"
  - "src/manta_trading/api_server/deps.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "test/unit/api_server/test_openapi_error_contract.py"
  - "test/unit/api_server/test_symbols.py"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "docs/api/reference.md"
  - "src/manta_trading/api_server/routes/futures_time_bars.py"
  - "src/manta_trading/data/base/session_extension.py"
  - "src/manta_trading/data/maintenance/auto_extend.py"
searches:
  - "grep CALENDARS_LIST_SQL|def session_bounds|def check_horizon|class SessionHorizonError|class CalendarNotFoundError|class CalendarDataError|class MarketStatus|class RefusalReason|class Refusal\\b|range_reversed|row_ceiling|class SymbolCalendar|class MissingExtendedBoundsError|EXPECTED_ARTIFACT_PATH_COUNT|N\u2026 in ."
  - "list_files project-documents/user/architecture/* in ."
  - "list_files project-documents/user/slices/*19[0-3]* in ."
  - "list_files project-documents/user/slices/*301* in ."
  - "grep calendar in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT|NOT_FOUND_ROUTES|NOT_FOUND_RESPONSE|GATEWAY_TIMEOUT_RESPONSE\\s*=|_INSTRUMENT\\b|_INSTRUMENT =|_INSTRUMENT_[A-Z_]* =|def calendar_for_product|CME_EQUITY|CME_METALS in /home/manta/source/repos/manta/trading-data"
  - "grep futures/products|/bars|\"products\"|\\.products|@router\\.get in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT|NOT_FOUND_ROUTES|_INSTRUMENT|calendar|len\\(.*paths|def test_ in /home/manta/source/repos/manta/trading-data/test/unit/api_server"
  - "grep ^#{1,4} |<!-- endpoint|params:|errors:|Captured|calendar_horizon|row_ceiling|404 in /home/manta/source/repos/manta/trading-data/docs/api/reference.md"
  - "grep endpoint:|params|errors|Captured|def |re\\.compile|_MARKER|PATTERN|parse in /home/manta/source/repos/manta/trading-data/scripts/check_api_docs.py"
  - "grep from manta_trading\\.market|import manta_trading\\.market in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base"
  - "grep holidays_seeded_through in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep FROM trading_holidays|JOIN trading_holidays|trading_holidays in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep GranularityParam|StartParam|EndParam|RuleParam in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/futures_params.py"
  - "grep class FuturesProductsResponse|products:|class FuturesProduct\\b|class ProductEntry|calendar: str|product: str in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/futures_catalog.py"
  - "grep holidays_seeded_through|2028-12-31|NASDAQ_HOLIDAYS|HOLIDAYS_SEEDED in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/seed_calendar.py"
  - "grep GranularityParam\\s*=|GRANULARITY_DESCRIPTION|granularity: str = Query|granularity: Annotated in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep 2028, 12, 31|2028-12-31|date\\(2028 in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def extend_calendar|def extend|INSERT INTO trading_holidays|INSERT INTO trading_sessions|BEGIN|transaction\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/session_extension.py"
  - "grep def session_horizon|end=|--end|typer.Option.*end|extend_calendar_sessions\\(|horizon in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/maintenance/auto_extend.py"
  - "grep extend_calendar_sessions\\(|def session_horizon|\"--end\"|--end in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep TRADING_SESSIONS_EXTENSION_YEARS\\s*[:=]|TRADING_SESSIONS_HORIZON_WARN_DAYS\\s*[:=]|NASDAQ_HOLIDAYS_SEEDED_THROUGH.*=|NYSE_HOLIDAYS_SEEDED_THROUGH.*= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep extension_years|EXTENSION_YEARS|extend.*2027|2027.*extend in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep CalendarDataError|SessionStatus|class SessionMode|EXTENDED\\s*=|def migrated_db|def session_horizon in /home/manta/source/repos/manta/trading-data"
  - "list_files {docs/api/agents.md,scripts/dump_openapi.py,scripts/check_api_docs.py,src/manta_trading/data/base/calendar_days.py,src/manta_trading/api_server/routes/calendars.py,src/manta_trading/api_server/models/calendars.py,src/manta_trading/api_server/routes/quotes.py,test/integration/conftest.py} in ."
  - "grep ^    \"/api/v1|^    \"/api/v1/futures in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep def migrated_db|CalendarDataError|class SessionStatus|api_server.*calendar.*products|\"calendar\" in /home/manta/source/repos/manta/trading-data/test"
  - "grep CalendarDataError|class SessionStatus in /home/manta/source/repos/manta/trading-data/src"
  - "grep trading_holidays in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep SymbolDetail|_INSTRUMENT_SQL|_fetch_instrument in /home/manta/source/repos/manta/trading-data"
  - "grep date\\(2025, (1, 9|7, 3|7, 4)\\)|date\\(2025, 7, 3\\)|_EARLY|def _early|def _closed in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/nyse_calendar_history.py"
  - "grep 2025-07-0[34]|date\\(2025, 7, [34]\\)|2012-10-30|2010-11-26|2011-11-25 in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep date\\(2010, 11, 26\\)|date\\(2011, 11, 25\\)|date\\(2012, 10, 30\\)|late_open_day\\(|def late_open in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep NYSE_SEED_START|NYSE_CALENDAR_START|date\\(2020, 1, 1\\)|SEED_START.*= in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep ^status: in /home/manta/source/repos/manta/trading-data/project-documents/user/slices"
  - "grep ^_JULY3 =|^_JULY4 =|^_XMAS = in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/nyse_calendar_history.py"
sectionsInDocument: 32
sectionsCovered: 26
sectionsNotCovered:
  - "D1 \u2014 One row per calendar date, closed dates included"
  - "D2 \u2014 The horizon is the seeded horizon the session bars already use"
  - "D3 \u2014 Status is the stored status"
  - "D4 \u2014 Field names and shapes"
  - "D5 \u2014 The existing row ceiling applies"
  - "D6 \u2014 Errors"
effort: xhigh
turns: 60
promptTokens: 4285830
cachedTokens: 4065636
cacheWriteTokens: 220138
completionTokens: 116763
durationSeconds: 520.1
costUsd: 0.592255
costBasis: provider
runId: run-20261213-p4-c0b18976
squadronVersion: 0.25.10
findings:
  - id: F001
    severity: concern
    category: data-correctness
    summary: "Dates past the populated sessions read as `closed`"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:126"
  - id: F002
    severity: concern
    category: dependency-direction
    summary: "`calendar_days.py` in `data/base` calls into `market`"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:85"
  - id: F003
    severity: concern
    category: existing-tests
    summary: "An existing test that the `SymbolDetail` change breaks is not in the change list"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:232"
  - id: F004
    severity: concern
    category: under-specification
    summary: "Return types and homes the implementer must invent"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:85"
  - id: F005
    severity: concern
    category: proportionality
    summary: "The row ceiling cannot bind, so cut D5"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:156-159"
  - id: F006
    severity: concern
    category: architecture-alignment
    summary: "\"Not a computation\" contradicts the architecture's computation boundary"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:133"
    conflictsWith: "project-documents/user/architecture/180-arch.data-serving.md"
  - id: F007
    severity: concern
    category: docs-accuracy
    summary: "The architecture update list leaves the error contract stale"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:235"
  - id: F008
    severity: concern
    category: walkthrough
    summary: "Walkthrough step 3 cannot run as written"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:289-291"
  - id: F009
    severity: concern
    category: docs-accuracy
    summary: "Reference edits name rows that do not exist, and §2.1 needs a sentence"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:234"
  - id: F010
    severity: note
    category: error-handling
    summary: "The 404 is translated in the route, not by an app handler"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:88"
  - id: F011
    severity: note
    category: failure-modes
    summary: "Failure modes for the DB read path are not enumerated"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:164-172"
  - id: F012
    severity: note
    category: docs-accuracy
    summary: "The sessions 422 schema does not declare the horizon field"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:178"
  - id: F013
    severity: note
    category: docs-accuracy
    summary: "Column count is wrong"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:95"
  - id: F014
    severity: note
    category: proportionality
    summary: "Editing the shared 404 description changes 17 published paths"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:233"
  - id: F015
    severity: note
    category: reuse
    summary: "Name the existing refusal helpers"
    location: "project-documents/user/slices/192-slice.trading-calendar-endpoint.md:76"
---

# Review: slice — slice 192

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Dates past the populated sessions read as `closed`

Description: D2 bounds the read by `holidays_seeded_through`, the bound `check_horizon` tests (`src/manta_trading/market/session_bars.py:76-81`). Sessions are not guaranteed to reach that bound. `extend_calendar_sessions` clamps to `min(end, holidays_seeded_through)` (`src/manta_trading/data/base/session_extension.py:100-101`), and `end` is Dec 31 of `current_year + TRADING_SESSIONS_EXTENSION_YEARS` (`src/manta_trading/constants.py:507`, `2`; `auto_extend.py:79`). `auto_extend` does not re-extend while the horizon is at least 90 days out (`auto_extend.py:96`). So a calendar extended in 2025 holds sessions only through 2027-12-31, while NYSE and NASDAQ holidays run through 2028-12-31. A 2028 request passes `check_horizon`, finds no session row and no holiday row, and D3 labels every weekday `closed`. That is the false "market closed" D2 exists to prevent for dates before the first session. Session bars merely omit such bars. Here the absence is reported as a status. `TradingCalendar.is_trading_day` already refuses past `MAX(session_date)` (`src/manta_trading/data/base/trading_calendar.py:369-371`). Fix: refuse an `end` past the calendar's session horizon with the `calendar_horizon` 422, and add a Test Cases line for it. The design must also say what `holidays_seeded_through` means in that body, since the value would then be the session horizon. Check production with `SELECT calendar_id, MAX(session_date) FROM trading_sessions GROUP BY 1` against `holidays_seeded_through`.

### [CONCERN] `calendar_days.py` in `data/base` calls into `market`

Description: The component table puts `calendar_days.py` in `src/manta_trading/data/base/`, and the reuse section and data flow have it read through `session_bounds` (line 93, lines 104-106). `session_bounds` lives in `market/session_bars.py`. Nothing under `data/base` imports `manta_trading.market` today. `session_bars.py` imports from `data.base` (lines 24-25), so the new module inverts the layering. Fix: place `calendar_days.py` in `market/` beside `session_bars.py`, or have the route call `session_bounds` and pass its rows into a projection that stays in `data/base`.

### [CONCERN] An existing test that the `SymbolDetail` change breaks is not in the change list

Description: D4 makes `SymbolDetail.calendar` a `string | null` field with no default, so it is required. `test/unit/api_server/test_symbols.py:71-81` (`test_symbol_detail_available_empty`) builds `SymbolDetail` without `calendar` and will fail with a Pydantic `ValidationError`. Line 232 covers the mocked `_INSTRUMENT` rows and the detail assertions but not this constructor. Add it to the list, passing `calendar=None`, or give the field a default and say so.

### [CONCERN] Return types and homes the implementer must invent

Description: (a) `calendar_by_id` "returns the existing `SymbolCalendar`", but that dataclass holds only `calendar_id`, `zone` and `holidays_seeded_through` (`src/manta_trading/data/base/symbol_calendar.py:22-28`). Line 97 has the same statement also return the first `session_date`, and no field holds it. Either extend `SymbolCalendar`, which every bars caller sees, or define a new return type. (b) The return type of `calendar_days` is not named. Slice 193, which the design says consumes it, needs it. (c) `CalendarDataError` (lines 106, 140-143) does not exist anywhere in `src`. The design does not say where it lives or what it subclasses. (d) The module for `SessionStatus` is not named. (e) Line 127 says a calendar with no sessions "refuses every request the same way", but that refusal "names that date", and there is no first date to name. Define the message.

### [CONCERN] The row ceiling cannot bind, so cut D5

Description: D5 adds a request-only row ceiling to the sessions route. The design itself says it does not bind for any held calendar (line 159). The D2 bounds already cap every request to the stored span: `start` is at least the first session date and `end` is at most the horizon. The longest held span is about 6,400 dates against a 75,000 ceiling. Keeping it costs the D5 section, the D6 row (line 168), the test line (line 340), the §2.7 `estimate` text, and a dependency on `MT_API_MAX_BARS_PER_REQUEST`. Cut all of those. If a guard against a future calendar is wanted, the horizon bound already provides one. If it is kept, reuse `admission.admit_rows` (`src/manta_trading/api_server/admission.py:106`).

### [CONCERN] "Not a computation" contradicts the architecture's computation boundary

Description: The architecture's "What This Does NOT Include" says the API serves stored data and excludes aggregation or computation (arch line 363). Slice 191 added a named exception for its computed change. D3 derives `closed` from the absence of a row and `open` from the absence of a holiday row, adds a contradiction rule, and then states the status is "a projection of stored rows, not a computation" (line 133). The table at lines 135-141 is a computation. Either drop the claim, or add an exception to the architecture as 191 did. The architecture update list (line 235) does not include it.

### [CONCERN] The architecture update list leaves the error contract stale

Description: The architecture's Error Handling section says `404` means "symbol not found in the instruments table" and lists the 422 cases (arch lines 324-328). After this slice, `404` also means an unknown calendar, and `422` also means a start before the first session. The update list covers only a Calendars entry under Endpoints and the Symbol Detail example. Add an Error Handling update. This is an omission, not a contradiction, so no tag.

### [CONCERN] Walkthrough step 3 cannot run as written

Description: `curl $API/api/v1/futures/products/ES/bars` omits `granularity`. `GranularityParam` (`src/manta_trading/api_server/routes/futures_time_bars.py:87-95`) is required with no default, so the call returns a 422. The step also gives no `start` or `end`. Futures `end` is exclusive (`docs/api/reference.md:101-104`), so "that session date" needs `start=2025-07-03&end=2025-07-04`. Give the exact command with a granularity.

### [CONCERN] Reference edits name rows that do not exist, and §2.1 needs a sentence

Description: Line 234 names §2.7's "calendar_horizon and row_ceiling rows". §2.7 has no per-reason rows. Its table is keyed by field (`docs/api/reference.md:228-236`), so the edits belong in the `estimate` row (line 232) and the `reason` row's prose. Line 150 says §2.1 "needs no change" because `*_time` names are UTC. That holds for `*_time`, but §2.1 says date-only fields are UTC calendar dates (`reference.md:78-79`), and `session_date` is the calendar's own date (line 151; `src/manta_trading/api_server/models/session_responses.py:28`). Add a §2.1 sentence saying calendar-zone dates are not UTC.

### [NOTE] The 404 is translated in the route, not by an app handler

Description: The design says "No new exception handler" and has the sessions route turn `CalendarNotFoundError` into a 404 (line 87). The precedent for a not-found domain exception is an app-level handler (`app.py:305-311`, `UnknownSymbolError`), and the architecture says handlers are registered in `app.py` (arch line 324). The route-level body also repeats the exception's message with different wording (`trading_calendar.py:111`). Prefer the precedent so one place owns the mapping.

### [NOTE] Failure modes for the DB read path are not enumerated

Description: D6 names the statement timeout (504) and contradictory rows (500). It does not name DB unavailable or pool checkout. `get_db` holds a pooled connection for the whole request (`src/manta_trading/api_server/deps.py:17-30`), so on exhaustion the request waits for the pool timeout and then reaches the generic 500 handler (`app.py:331-338`). That behaviour is inherited, but one row should say so.

### [NOTE] The sessions 422 schema does not declare the horizon field

Description: `holidays_seeded_through` in the `calendar_horizon` body is not declared on `ErrorResponse` (`src/manta_trading/api_server/models/responses.py:309-333`), so the published artifact never shows it, and the walkthrough and D2 depend on it. This is pre-existing for session bars, and the new route inherits it. Note it in the reference or declare it.

### [NOTE] Column count is wrong

Description: "The route serves four of its columns." `CALENDARS_LIST_SQL` selects nine (`src/manta_trading/cli/commands/data.py:880-890`). The contract serves five: `calendar_id`, `name`, `timezone`, `has_extended_hours`, `holidays_seeded_through` (lines 184-185 and 252). Correct the count.

### [NOTE] Editing the shared 404 description changes 17 published paths

Description: `NOT_FOUND_RESPONSE` is used by the 17 routes in `NOT_FOUND_ROUTES` (`test/unit/api_server/test_openapi_error_contract.py:33-51`). Adding "calendar" to it changes every one of those paths in `openapi.json`, which conflicts with the "additions only" criterion (line 261). A route-specific description on the sessions route alone keeps the diff additive.

### [NOTE] Name the existing refusal helpers

Description: Line 76 has the design build `Refusal` and `RefusalReason` directly for the reversed-range and row-ceiling cases. `admission.py` already provides `range_reversed()` (line 89) and `admit_rows()` (line 106). Name those. This is moot if D5 is cut.

### Run Digest

- Response length: 19814 chars
- Response is newline-free: no
- Tool calls made: 59
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 60
- Tokens — prompt / cached / cache write / completion / reasoning: 4285830 / 4065636 / 220138 / 116763 / not computed
- Duration: 520.1 s
- Cost: $0.59 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 15
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 15
- Finding-shaped matches — surviving validation: 15

## Resolution

- F001 (dates past the populated sessions read as `closed`): changed. D2 now refuses a range that ends after the calendar's last `session_date`, as well as one that starts before its first, with a `422` naming the held span. The existing `calendar_horizon` check still runs first and keeps its body and meaning, so `holidays_seeded_through` is never given the session horizon's value. Test case added. Production today: NYSE and NASDAQ sessions end 2028-12-29 against a 2028-12-31 holiday bound; both CME calendars end on their bound.
- F002 (`data/base` calling into `market`): changed. `calendar_days.py` moves to `market/`, beside `session_bars.py`.
- F003 (`test_symbol_detail_available_empty`): changed. Added to the change list, passing `calendar=None`.
- F004 (types and homes to invent): changed. The component table names each function's return type, a separate `session_span` for the first and last session date (`SymbolCalendar` is unchanged), the `CalendarDay` dataclass, and where `SessionStatus`, `CalendarSpanError` and `CalendarDataError` live and what they subclass. A calendar with no sessions has its own message.
- F005 (row ceiling cannot bind): changed. D5 is cut with its error row, test case and dependency; D2 states that its two bounds cap every answer at the held span. The errors decision is renumbered D5.
- F006 ("not a computation"): changed. The claim is dropped, and the architecture update list gains an exception on the "Aggregation or computation" line, as slice 191 has.
- F007 (architecture error contract): changed. The update list gains the Error Handling section: `404` for an unknown calendar, `422` for a range outside the held sessions.
- F008 (walkthrough step 3): changed. The step gives the exact bars command with `granularity=1h` and an exclusive `end`, on session 2024-09-16, where ES bars are held. Run against the local server: 23 bars, first at the session open. The 2025-07-03 comparison is dropped; no ES bars are held for it.
- F009 (reference rows that do not exist; §2.1): changed. The edits now name §2.7's `holidays_seeded_through` field row, and §2.1 gains a sentence that `session_date` is the calendar's own date.
- F010 (404 translated in the route): rejected. A route-level translation keeps `app.py`, already over the size guideline, to one added line; the route is the only sender of this `404`.
- F011 (database failure modes): no change. The pool and outage behaviour is inherited unchanged from every route.
- F012 (horizon field not in the published schema): no change. Pre-existing for the session bars; this slice leaves `ErrorResponse` as it is.
- F013 (column count): changed. The route serves five of the statement's nine columns.
- F014 (shared 404 description): changed. The sessions route declares its `404` with its own description, the shared `NOT_FOUND_RESPONSE` is untouched, and the OpenAPI diff is additions only.
- F015 (existing refusal helpers): changed. Interfaces names `admission.range_reversed()`; the row-ceiling helper is moot with D5 cut.
