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
reviewedSha: 62401cf2dac42e14de0f26a2947059d4e62cb031
reviewedBlob: 7793e709234e29d9c93ffd57496cf274a5af3d0b
reviewedBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/manta_trading/market/calendar_days.py"
  - "src/manta_trading/api_server/routes/calendars.py"
  - "src/manta_trading/api_server/models/calendars.py"
  - "src/manta_trading/api_server/app.py"
  - "src/manta_trading/api_server/admission.py"
  - "src/manta_trading/data/base/trading_calendar.py"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/data/base/symbol_calendar.py"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/data/base/session_population.py"
  - "src/manta_trading/api_server/routes/symbols.py"
  - ".github/workflows/ci.yml"
  - "src/manta_trading/api_server/deps.py"
searches:
  - "grep calendars|trading_calendar_id in /home/manta/source/repos/manta/trading-data/docs/api"
  - "grep \"/api/v1/[a-z/{}_-]+\" in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep trading_holidays|trading_sessions|trading_calendar_id|holidays_seeded_through|exchange_name in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep SymbolDetail\\(|_INSTRUMENT_SQL|weekday\\(\\)|is_weekend in /home/manta/source/repos/manta/trading-data"
  - "grep HTTP_422|UNPROCESSABLE|run_in_executor|asyncio.to_thread in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep class ErrorResponse|reason|holidays_seeded_through in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/responses.py"
  - "grep asyncio_mode|timeout|\\[tool\\.pytest|markers in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "list_files test/load/**/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep def (migrated_db|session_migrated_db|migrated_tick_db|tick_client|client_for)\\b|MT_RUN_LOAD_TESTS|load in /home/manta/source/repos/manta/trading-data/test"
  - "grep load|pytest|run_tests|on: in /home/manta/source/repos/manta/trading-data/.github/workflows"
  - "grep def sessions_dated|def seed_ticks_only|class ParityDb|def calendar_for_product|TICK_UNIVERSE\\s*[:=]|\"calendar\" in /home/manta/source/repos/manta/trading-data"
  - "grep class SessionBounds|^    (session_date|open|close|extended_open|extended_close): in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/session_phases.py"
  - "grep def seed_ticks_only|MissingExtendedBounds|extended_open_utc IS NULL|has_extended_hours in /home/manta/source/repos/manta/trading-data"
  - "grep MissingExtended|extended bounds|NULL extended|silent|null.*extended in /home/manta/source/repos/manta/trading-data/project-documents/user/reviews/192-review.code.trading-calendar-endpoint.md"
  - "grep \"/api/v1/calendars|\"CalendarSessionsResponse\"|\"SessionDay\"|\"calendar\": \\{|\"SessionStatus\" in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep ^async def sessions_dated\\(|^async def seed_ticks_only\\(|^def client_for\\(|^def seed_ticks_only|^class ParityDb|window: |open_ns|^SESSION\\b in /home/manta/source/repos/manta/trading-data/test/tick_support"
  - "grep ^async def sessions_dated\\(|^    [a-z_]+: .*,?$ in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick/plan_sessions.py"
  - "grep CALENDARS_LIST_SQL|cli\\.commands\\.data import in /home/manta/source/repos/manta/trading-data"
  - "grep MT_RUN_LOAD_TESTS in /home/manta/source/repos/manta/trading-data/test/load"
turns: 36
promptTokens: 1447062
cachedTokens: 1255052
cacheWriteTokens: 191984
completionTokens: 68496
durationSeconds: 298.0
costUsd: 0.285751
runId: run-20261214-p6-075cbceb
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Extended-hours calendars can serve null extended bounds instead of failing"
    location: "src/manta_trading/market/calendar_days.py:120-121"
  - id: F002
    severity: note
    category: consistency-rot
    summary: "Two different types are named `Holiday`"
    location: "src/manta_trading/market/calendar_days.py:49"
  - id: F003
    severity: note
    category: architectural-decay
    summary: "Calendar row reads and the alias list are repeated"
    location: "src/manta_trading/market/calendar_days.py:26-37"
  - id: F004
    severity: pass
    category: error-handling-observability
    summary: "Route exception handling follows the rules"
    location: "src/manta_trading/api_server/routes/calendars.py:100-109"
  - id: F005
    severity: pass
    category: consistency-rot
    summary: "The moved SQL constant has no stale importers"
    location: "src/manta_trading/cli/commands/data.py:887"
  - id: F006
    severity: pass
    category: documentation-drift
    summary: "The committed OpenAPI artifact includes the new routes and schemas"
    location: "docs/api/openapi.json"
  - id: F007
    severity: note
    category: documentation-drift
    summary: "Fixture comment misplaces the weekend in the calendar-days test"
    location: "test/unit/market/test_calendar_days.py#_reads"
  - id: F008
    severity: note
    category: other
    summary: "`calendar.zone.key` depends on an attribute not visible in the diff"
    location: "src/manta_trading/api_server/routes/calendars.py#get_calendar_sessions"
---

# Review: code — slice 192

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 7 findings | $0.2755 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0103 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | test/load/test_192_calendar_sessions_nfr.py | The load test is opt-in, and no CI job runs tests |

## Findings

### [CONCERN] Extended-hours calendars can serve null extended bounds instead of failing

`project_day` copies `session.extended_open` and `session.extended_close` straight into the row. `calendar_days` reads them in `SessionMode.EXTENDED` (line 199) but never checks whether the calendar has extended hours. So a NYSE or NASDAQ `trading_sessions` row with a NULL extended bound comes back as `extended_open_time: null`. `SessionDay` documents null only "on a calendar without extended hours" (`models/calendars.py:47-50`), so the response breaks its own contract.

The bars path treats the same condition as broken data. `session_phases` raises `MissingExtendedBoundsError` in EXTENDED mode (`market/session_bars.py:93-103`). The slice's own commit `62401cf2` makes the parallel weekday case a logged 500.

Current writers always set these bounds, and `nyse_session_bounds.py:107` checks for NULLs, so this is latent rather than reachable today. The integration test `test_a_year_matches_the_stored_rows` compares against the stored rows, so it would pass on nulls and would not catch this.

Fix: select `has_extended_hours` in `calendar_by_id` (`calendar_days.py:139-141`) and raise `CalendarDataError` when an extended-hours calendar's row has a null extended bound. Add a unit test in `test/unit/market/test_calendar_days.py` for that case.

Reviewer: haiku-xhigh

### [NOTE] Two different types are named `Holiday`

`calendar_days.Holiday` is a NamedTuple of `(name, status)`. `manta_trading.data.base.trading_calendar.Holiday` is a dataclass with `holiday_date`, `holiday_name`, and `market_status`. Both are used in the calendar code. Importing the wrong one fails only at attribute access. Renaming the new type, for example to `StoredHoliday`, removes the ambiguity.

Reviewer: haiku-xhigh

### [NOTE] Calendar row reads and the alias list are repeated

`CALENDARS_LIST_SQL` repeats the column aliases of `TradingCalendar._ensure_loaded` (`data/base/trading_calendar.py:197-207`). `calendar_by_id` (`calendar_days.py:133-146`) is a third read of the same `trading_calendars` row, next to `symbol_calendar` (`data/base/symbol_calendar.py:31-52`). The duplication predates this diff, since the CLI already held the alias list. The move kept it and added an import: the CLI's `calendars list` now loads `market.calendar_days`, which imports `session_bars` and therefore pandas, only to get a SQL string. A shared column fragment in the data layer would give one place to change when a column is renamed.

Reviewer: haiku-xhigh

### [PASS] Route exception handling follows the rules

Only two specific exceptions are caught. Each is converted to a 404 or 422 with `from exc` chaining. `CalendarDataError` is not caught, so it reaches the app's `Exception` handler (`app.py:333-340`), which logs it with `logger.exception` and returns a sanitized 500.

Reviewer: haiku-xhigh

### [PASS] The moved SQL constant has no stale importers

`CALENDARS_LIST_SQL` moved to `market/calendar_days.py`. A search finds no import from the old location. The CLI and `test/unit/test_cli_data.py` both use the new one.

Reviewer: haiku-xhigh

### [PASS] The committed OpenAPI artifact includes the new routes and schemas

`/api/v1/calendars`, `/api/v1/calendars/{calendar_id}/sessions`, `CalendarSessionsResponse`, `SessionDay`, and `SessionStatus` are present, so the artifact was regenerated. I did not run `test_openapi_artifact.py`, so exact equality with the generated schema is unverified.

Reviewer: haiku-xhigh

### [NOTE] Fixture comment misplaces the weekend in the calendar-days test

The comment in `_reads` says "the 4th and 5th are a weekend". Counting from FIRST (2025-01-02, a Thursday) as the 1st, the weekend dates are the 3rd and 4th (Jan 4 and 5). The held sessions list (days 2, 3, 6) is correct, so only the comment is wrong. Fixing the wording avoids confusion when someone edits the fixture.

Reviewer: haiku

### [NOTE] `calendar.zone.key` depends on an attribute not visible in the diff

The route reads `calendar.zone.key`, while `calendar_by_id` constructs `SymbolCalendar(row[0], ZoneInfo(row[1]), row[2])`. This is consistent only if `SymbolCalendar` stores the `ZoneInfo` as `zone`, which the diff does not show. If the attribute has a different name, the sessions route fails with an `AttributeError` at runtime. The unit tests mock `calendar_by_id`, so they would not catch this. A quick check of `symbol_calendar.py` would confirm it.

Reviewer: haiku

### Run Digest

- Response length: 5122 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 36
- Tokens — prompt / cached / cache write / completion / reasoning: 1447062 / 1255052 / 191984 / 68496 / not computed
- Duration: 298.0 s
- Cost: $0.29
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
