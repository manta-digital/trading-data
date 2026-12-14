---
docType: review
layer: project
reviewType: code
slice: uniform-bar-time-contract
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/193-slice.uniform-bar-time-contract.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: 8bb0eba2151d93ba3ac2190cf2981bc9d885a999
reviewedBlob: 94963a603af1b064848f0ad1d6990353715cd2cf
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/manta_trading/market/bar_periods.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/api_server/routes/bars.py"
  - "src/manta_trading/api_server/models/futures.py"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/data/tick/time_bar_size.py"
  - "scripts/check_openapi_additive.py"
  - "src/manta_trading/market/session_phases.py"
  - "src/manta_trading/market/session_bars_sql.py"
  - "src/manta_trading/api_server/models/kalshi_timeseries.py"
  - "src/manta_trading/api_server/models/futures_tick_bars.py"
  - "src/manta_trading/api_server/serialization.py"
  - "src/manta_trading/data/base/symbol_calendar.py"
searches:
  - "grep \\[tool\\.ruff|select\\s*=|extend-select|flake8-type-checking|line-length|strict\\s*= in /home/manta/source/repos/manta/trading-data"
  - "grep def parse_bar_size|class .*BarSize|width_ns|NS_PER_SECOND\\s*= in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick"
  - "grep class TickWindow|BAR_COLUMNS\\s*[:=]|def ts_text|def cell_value in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick"
  - "grep def session_span|def has_extended_hours|def _has_extended_hours|_has_extended_hours|has_extended_hours in /home/manta/source/repos/manta/trading-data"
  - "grep _records\\(|CandleRecord\\.from_row|from_row\\( in /home/manta/source/repos/manta/trading-data"
  - "grep def session_span|def has_extended_hours|_has_extended_hours|def without_unevaluated_flag in /home/manta/source/repos/manta/trading-data/src"
  - "grep def get_daily_data|def adjusted|index=|set_index|tz=|utc=True|DatetimeIndex in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep \"period_end\"|\"period_start\"|\"closing_print\" in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep \\bassign\\(|\\bassign,|import psycopg|^import msgpack|from manta_trading.market.session_bars import MissingExtendedBoundsError|_BARS_MODULE\\s*= in /home/manta/source/repos/manta/trading-data"
  - "grep _has_extended_hours in /home/manta/source/repos/manta/trading-data/src"
  - "grep _has_extended_hours in /home/manta/source/repos/manta/trading-data/test"
  - "grep \\bassign\\b|\\bassign_span\\b in /home/manta/source/repos/manta/trading-data"
  - "grep ^import psycopg|^import msgpack|MissingExtendedBoundsError|_BARS_MODULE = |^from manta_trading.market.bar_periods in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_bars.py"
  - "grep \\bassign\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def eligible_ohlcv_select|_RAW_OHLCV\\s*=|_ALIAS\\s*=|_INDENT\\s*= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files src/manta_trading/data/adjustment*.py in ."
  - "grep def adjusted\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep clipped|def clip\\(|\\.clip\\(|segments\\s*[:=]|class GetPlan|display\\s*[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick"
  - "grep def served_plan|FuturesBarsResponse\\.from_plan|def _served|replace\\(plan|segments= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep DENSE_BARS_PER_DAY\\s*=|_BARS_BOUND_S\\s*=|content-length|Content-Length|StreamingResponse|def send_timeseries in /home/manta/source/repos/manta/trading-data"
  - "grep \"(Granularity|PrintMode|SessionMode|SessionPhase)\": \\{ in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep cast\\(|\\bpd\\.|_records\\b|\\bSequence\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models"
  - "grep ^CME_EQUITY_CALENDAR_ID\\s*[:=]|^def seed_tick_bar_sessions\\b|^def client_for\\b|^def write_catalog\\b in /home/manta/source/repos/manta/trading-data"
  - "grep CME_EQUITY_CALENDAR_ID in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick"
  - "grep def (session_migrated_db|migrated_tick_db|module_migrated_db|migrated_db)\\b in /home/manta/source/repos/manta/trading-data/test"
turns: 40
promptTokens: 3462529
cachedTokens: 3205777
cacheWriteTokens: 256708
completionTokens: 109747
durationSeconds: 457.1
costUsd: 0.499569
runId: run-20261214-p6-7952d3e4
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The additions-only check cannot see removed enum members"
    location: "scripts/check_openapi_additive.py:85-109"
  - id: F002
    severity: pass
    category: correctness
    summary: "Period cut agrees between the SQL statement and the Python rule"
    location: "src/manta_trading/market/session_bars_sql.py:76"
  - id: F003
    severity: pass
    category: correctness
    summary: "Futures bar periods end at the real session close"
    location: "src/manta_trading/api_server/models/futures.py:151-160"
  - id: F004
    severity: note
    category: documentation-drift
    summary: "The checker fails more than its docstring says, and labels every failure a type change"
    location: "scripts/check_openapi_additive.py:97-102"
  - id: F005
    severity: note
    category: error-handling-observability
    summary: "Intraday utc reads now fail if any session in range lacks extended bounds"
    location: "src/manta_trading/market/bar_periods.py:127-139"
  - id: F006
    severity: note
    category: documentation-drift
    summary: "The docstring's print-date rule is wrong for early closes"
    location: "src/manta_trading/market/bar_periods.py:125-126"
  - id: F007
    severity: note
    category: architectural-decay
    summary: "Granularity routing is decided in two places"
    location: "src/manta_trading/api_server/routes/bars.py:278-281"
  - id: F008
    severity: note
    category: architectural-decay
    summary: "`session_phases.assign` is kept only for tests"
    location: "src/manta_trading/market/session_phases.py:84-89"
  - id: F009
    severity: note
    category: documentation-drift
    summary: "The statement's docstring says it only buckets"
    location: "src/manta_trading/market/session_bars_sql.py:4"
  - id: F010
    severity: note
    category: architectural-decay
    summary: "The `_instrument` test helper is copied verbatim"
    location: "test/integration/test_bar_periods.py#_instrument"
  - id: F011
    severity: note
    category: architectural-decay
    summary: "`assign` may now be an unused import in the session-bars oracle test"
    location: "test/integration/test_session_bars.py"
---

# Review: code — slice 193

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.4701 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0295 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku | documentation-drift | CONCERN | test/unit/api_server/test_futures_models.py\#EARLY | Early-close comment says 13:00 New York, but the fixture value is 18:15 UTC, which is 13:15 Eastern |
| haiku | other | CONCERN | src/manta_trading/api_server/models/kalshi_timeseries.py:14 | Import of `datetime` loses its `noqa` while the identical annotation-only import on `Decimal` keeps it |
| haiku | test-debt | CONCERN | test/integration/test_bar_periods.py\#test_a_four_hour_bar_that_only_contains_the_print_is_not_it | Test name says the four-hour bar "only contains the print", but its first case is the print itself |

## Findings

### [CONCERN] The additions-only check cannot see removed enum members

`_compare_schemas` walks only `properties`. The component enums `Granularity`, `PrintMode`, `SessionMode` and `SessionPhase` (docs/api/openapi.json, for example `"Granularity"` at line 2641) have no `properties`. Dropping a member such as `"4h"` from `Granularity` therefore passes silently, and the script reports "additions only". That is the breaking change this gate exists to catch. No case in `test/unit/scripts/test_check_openapi_additive.py` covers an enum. Fix: compare each component schema's `enum` list, failing on removed members and passing added ones, and add a parametrized case.

Reviewer: haiku-xhigh

### [PASS] Period cut agrees between the SQL statement and the Python rule

The SQL `LEAST(bucket + width, p.phase_end)` matches `assign_span`'s `min(start + width, interval.end)` at src/manta_trading/market/session_phases.py:80. `phase_end` is added to the GROUP BY at line 82. The adjustment step copies the frame and changes only OHLC, so the new `period_end` and `closing_print` columns survive it.

Reviewer: haiku-xhigh

### [PASS] Futures bar periods end at the real session close

`_bar_records` takes each bar's close from `plan.segments`. Time-bar windows arrive unclipped (the `time_bar_reads` module docstring says so, and `from`/`until` apply by bar start), and `served_plan` changes only `incomplete`. A bounded read therefore still ends each bar at its session close. A row with no planned window raises KeyError, which the unit test pins.

Reviewer: haiku-xhigh

### [NOTE] The checker fails more than its docstring says, and labels every failure a type change

The module docstring (lines 3-6) lists removals and type or nullability changes as the failures. The code fails on any difference in a property's definition other than `title`, `description` and `examples`. That includes a new member of an inline enum or a changed `default` or constraint, and each is reported as "changed type or nullability". Either narrow the comparison to what the docstring promises, or update the docstring and the message.

Reviewer: haiku-xhigh

### [NOTE] Intraday utc reads now fail if any session in range lacks extended bounds

Before this slice a utc read never touched the calendar. `_extended_closes` now reads every session in `[min - 1 day, max]` on an extended-hours calendar and raises `MissingExtendedBoundsError` on the first session with a NULL extended close. That becomes a 500 for the whole read (`test_bars.py:877` pins the 500), so one broken session row makes every utc intraday read that covers it fail, where those reads succeeded before. The design accepts this as an explicit failure, and `test_bar_periods.py` pins it. The slice notes should record that the blast radius of a session-data fault has grown.

Reviewer: haiku-xhigh

### [NOTE] The docstring's print-date rule is wrong for early closes

The docstring says a session's print "is stamped on the next UTC date". The integration test's early close (`EARLY_CLOSE`, 2025-11-28 22:00 UTC) is stamped on the same UTC date as its session. The read range `[min - 1 day, max]` already covers both cases, so the code is right and only the stated reason is wrong. Reword it to "on the same or the next UTC date".

Reviewer: haiku-xhigh

### [NOTE] Granularity routing is decided in two places

`_add_periods` sends daily-family grains to `with_grid_periods`, and `with_periods` (src/manta_trading/market/bar_periods.py:94-95) makes the same decision. The route-level branch exists to skip a connection checkout; the function-level one keeps `with_periods` correct when called directly. Letting `with_periods` take a connection factory would keep the decision in one place. Low priority.

Reviewer: haiku-xhigh

### [NOTE] `session_phases.assign` is kept only for tests

No production code calls `assign` now; `assign_span` does the work. The remaining callers are tests (`test/integration/test_session_bars.py:292`, `test/unit/market/test_session_phases.py:104-135`). The module docstring (lines 10-11) still names `assign` as the oracle the SQL is checked against. Either move the wrapper into the tests or repoint the docstring at `assign_span`.

Reviewer: haiku-xhigh

### [NOTE] The statement's docstring says it only buckets

The module docstring says "The statement only buckets", but the statement now also computes `period_end` (line 76). Update the sentence.

Reviewer: haiku-xhigh

### [NOTE] The `_instrument` test helper is copied verbatim

`test/integration/test_symbol_calendar.py` defines the same `_instrument` helper with the same INSERT. Move it into the shared test support so the instrument insert lives in one place.

Reviewer: haiku-xhigh

### [NOTE] `assign` may now be an unused import in the session-bars oracle test

The import block now includes both `assign` and `assign_span`. The hunk for `_oracle` switches its call from `assign` to `assign_span`. If `assign` is not used elsewhere in this file, ruff will flag F401. I could not confirm this because the rest of the file is not in the diff.

Reviewer: haiku

### Run Digest

- Response length: 6248 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 40
- Tokens — prompt / cached / cache write / completion / reasoning: 3462529 / 3205777 / 256708 / 109747 / not computed
- Duration: 457.1 s
- Cost: $0.50
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
