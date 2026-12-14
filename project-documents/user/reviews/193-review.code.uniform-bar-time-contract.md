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
reviewedSha: 7a17b7e305bbb4487c31c801f3734c7e38e3908c
reviewedBlob: 17bac8147a73a3fc42c402ea47577e3e8666f1e0
reviewedBlobCurrent: true
revision_number: 2
injected: []
filesRead:
  - "src/manta_trading/market/bar_periods.py"
  - "src/manta_trading/api_server/routes/bars.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/api_server/models/session_responses.py"
  - "scripts/check_openapi_additive.py"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/market/session_bars_sql.py"
  - "src/manta_trading/data/base/symbol_calendar.py"
  - "src/manta_trading/market/session_phases.py"
  - "src/manta_trading/api_server/models/kalshi_timeseries.py"
  - "test/conftest.py"
  - "src/manta_trading/api_server/models/futures_tick_bars.py"
  - "project-documents/user/slices/193-slice.uniform-bar-time-contract.md"
  - "src/manta_trading/api_server/models/futures.py"
  - "docs/api/reference.md"
searches:
  - "grep CandleRecord\\.from_row|from_row\\( in /home/manta/source/repos/manta/trading-data"
  - "grep \\bassign\\(|import.*\\bassign\\b|\\bassign,|_records\\(|_has_extended_hours in /home/manta/source/repos/manta/trading-data"
  - "grep period_start|period_end|closing_print in /home/manta/source/repos/manta/trading-data/docs"
  - "list_files docs/api/** in /home/manta/source/repos/manta/trading-data"
  - "grep DENSE_BARS_PER_DAY|def seed_tick_bar_sessions|CME_EQUITY_CALENDAR_ID\\s*[:=]|def session_migrated_db|def migrated_db\\b|def module_migrated_db|def migrated_tick_db in /home/manta/source/repos/manta/trading-data"
  - "grep \"period_start\"|\"period_end\"|\"closing_print\"|\"BarRecord\"|\"CandleRecord\"|\"FuturesBarRecord\"|\"FuturesTickBarRecord\" in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep CME_EQUITY_CALENDAR_ID in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick/constants.py"
  - "grep \"period_start\"|\"period_end\"|\"closing_print\" in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep openapi\\.json|openapi_json|app\\.openapi\\( in /home/manta/source/repos/manta/trading-data"
  - "grep def session_span|def has_extended_hours|def without_unevaluated_flag|def send_timeseries|_BARS_BOUND_S\\s*=|def tick_client|def _get\\b in /home/manta/source/repos/manta/trading-data"
  - "grep check_openapi_additive|additions[- ]only|D8 in /home/manta/source/repos/manta/trading-data/project-documents/user"
  - "grep additive|Request parameters|request parameters|openapi in /home/manta/source/repos/manta/trading-data/project-documents/user"
  - "grep ^def adjusted\\b|^def get_session_bars|def get_session_bars|return df\\b|\\.assign\\(|pd\\.DataFrame\\(|\\[\\[|columns= in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment.py"
  - "grep def get_session_bars in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/timescale_minute_db.py"
  - "grep ^def adjusted\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/data"
  - "grep calendar cannot say|closing print|closing_print in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep closing_print|with_grid_periods in /home/manta/source/repos/manta/trading-data/test"
  - "grep trading_calendar_id in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep disagree|two calendars|one calendar|expected one in /home/manta/source/repos/manta/trading-data/project-documents/user/slices/193-slice.uniform-bar-time-contract.md"
  - "grep daily|1d|null in /home/manta/source/repos/manta/trading-data/project-documents/user/slices/193-slice.uniform-bar-time-contract.md"
  - "grep def parse_bar_size|width_ns|class BarSize|NS_PER_SECOND\\s*= in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick/time_bar_size.py"
  - "grep \\[tool\\.ruff|select\\s*=|extend-select|runtime-evaluated|flake8-type-checking|\"TC\"|TC00|strict\\s*=|line-length in /home/manta/source/repos/manta/trading-data"
  - "grep 192\\.168\\.1\\.144 in /home/manta/source/repos/manta/trading-data"
  - "grep Bar periods|closing_print|period_end in /home/manta/source/repos/manta/trading-data/docs/api/reference.md"
  - "grep ^from dataclasses import|^from datetime import|^import msgpack|^from tick_support|^from manta_trading\\.data\\.tick\\.tick_reads import|^from manta_trading\\.market\\.session_bars import|^from manta_trading\\.market\\.session_phases import|^from manta_trading\\.constants import in /home/manta/source/repos/manta/trading-data/test"
  - "grep class TickWindow|^    (session_date|instrument_id|raw_symbol|open_ns|close_ns)\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick/tick_reads.py"
  - "grep \\bclip\\(|clipped in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep check_openapi_additive|dump_openapi|check_api_docs|openapi in /home/manta/source/repos/manta/trading-data"
  - "grep utc=True|tz=|tzinfo|set_index|index=|DatetimeIndex|to_datetime in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/timescale_daily_db.py"
  - "grep to_datetime\\(.*utc=True|tz_localize\\(\\\"UTC\\\"\\)|tz=UTC in /home/manta/source/repos/manta/trading-data/src/manta_trading/market"
  - "grep application/x-msgpack in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
turns: 53
promptTokens: 5321239
cachedTokens: 5032380
cacheWriteTokens: 288799
completionTokens: 119465
durationSeconds: 529.9
costUsd: 0.664051
runId: run-20261214-p6-7952d3e4
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The additions-only check does not compare response media types or schemas"
    location: "scripts/check_openapi_additive.py:67-84"
  - id: F002
    severity: note
    category: architectural-decay
    summary: "Two files are now past the ~300-line guide"
    location: "src/manta_trading/api_server/models/responses.py"
  - id: F003
    severity: note
    category: architectural-decay
    summary: "The intraday check is duplicated in two places"
    location: "src/manta_trading/api_server/routes/bars.py:278"
  - id: F004
    severity: note
    category: other
    summary: "Parametrized test name contradicts its first case"
    location: "test/integration/test_bar_periods.py#test_a_four_hour_bar_that_only_contains_the_print_is_not_it"
---

# Review: code — slice 193

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 5 findings | $0.6411 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0229 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/responses.py:54-62 | Published BarRecord text says closing_print is null for daily bars too |
| haiku-xhigh | test-debt | CONCERN | test/unit/scripts/test_check_openapi_additive.py\#test_the_committed_document_against_itself_adds_nothing | Nothing runs the additions-only check automatically |

## Findings

### [CONCERN] The additions-only check does not compare response media types or schemas

`_compare_paths` checks response status codes only. It never looks at a response's `content`. Removing a media type passes with exit 0. The committed document declares `application/x-msgpack` in nine places, and the msgpack clients depend on them. Re-pointing a response's schema reference also passes. The slice describes this script as proving "the responses of a new OpenAPI document only add to an old one" (`project-documents/user/slices/193-slice.uniform-bar-time-contract.md:74-75`), so the guard is weaker than the slice states. Compare each status's `content` keys, and compare each media type's `schema` with the same `_type_of` comparison used for properties. Add a test that drops `application/x-msgpack` from a 200 and expects failure.

Reviewer: haiku-xhigh

### [NOTE] Two files are now past the ~300-line guide

`responses.py` is now 394 lines, and `routes/bars.py` is 332. This slice added to both. Moving `bar_values` and the period-field models out of `responses.py` would help. This does not block the merge.

Reviewer: haiku-xhigh

### [NOTE] The intraday check is duplicated in two places

`_add_periods` tests `granularity not in GRANULARITY_BAR_MINUTES` before it checks out a connection. `with_periods` repeats the same test at `market/bar_periods.py:94`. The two can drift apart. Define one predicate beside `GRANULARITY_BAR_MINUTES` and use it in both places.

Reviewer: haiku-xhigh

### [NOTE] Parametrized test name contradicts its first case

The test is titled "a four-hour bar that only contains the print is not it", but its first parameter (`SUMMER_CLOSE`, `ZERO`, `True`) expects the bar stamped exactly at the print to be the print. The other two cases do match the title. The name should say that a bar stamped at the print is the print, and that a bar which only contains it is not.

Reviewer: haiku

### Run Digest

- Response length: 2818 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 53
- Tokens — prompt / cached / cache write / completion / reasoning: 5321239 / 5032380 / 288799 / 119465 / not computed
- Duration: 529.9 s
- Cost: $0.66
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
