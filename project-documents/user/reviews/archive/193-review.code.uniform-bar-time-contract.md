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
reviewedSha: 6f88158e10c6e38f0d02e8bf112d4fe1c1ea6fa0
reviewedBlob: f47215b3641cbd23f7a133e4ed8ba00bce8d0a69
reviewedBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/manta_trading/market/bar_periods.py"
  - "src/manta_trading/api_server/routes/bars.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/market/session_phases.py"
  - "src/manta_trading/market/session_bars_sql.py"
  - "src/manta_trading/data/base/symbol_calendar.py"
  - "src/manta_trading/api_server/models/futures.py"
  - "src/manta_trading/api_server/models/futures_tick_bars.py"
  - "src/manta_trading/data/tick/tick_reads.py"
  - "src/manta_trading/data/tick/bar_reads.py"
  - "src/manta_trading/data/tick/time_bar_size.py"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/data/adjustment/_adjusted.py"
  - "src/manta_trading/market/timescale_minute_db.py"
  - "project-documents/user/slices/193-slice.uniform-bar-time-contract.md"
  - "scripts/check_openapi_additive.py"
  - "src/manta_trading/api_server/routes/kalshi_timeseries.py"
  - "src/manta_trading/data/quality/off_tape.py"
searches:
  - "grep _has_extended_hours|\\bassign\\(|CandleRecord\\.from_row|from_row\\(|_records\\(|BarsResponse\\.from_dataframe|SessionBarsResponse\\.from_dataframe|with_periods|bar_values in /home/manta/source/repos/manta/trading-data"
  - "grep _has_extended_hours|\\bassign\\(|from_row\\(|_records\\(|with_periods|bar_values|import.*\\bassign\\b in /home/manta/source/repos/manta/trading-data/src /home/manta/source/repos/manta/trading-data/test"
  - "grep class (GetPlan|TickWindow|SegmentRecord)|segments:|close_ns|def parse_bar_size|width_ns|NS_PER_SECOND = in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick"
  - "grep ^[^\\n]{89,}$ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/bar_periods.py"
  - "grep .{89,} in src/manta_trading/data/base/symbol_calendar.py"
  - "grep _has_extended_hours|\\bassign\\b|from_row\\(|_records\\(|with_periods|bar_values|DENSE_BARS_PER_DAY|_BARS_BOUND_S|seed_tick_bar_sessions|CME_EQUITY_CALENDAR_ID|def session_migrated_db|timestamp=3 in test"
  - "grep \\bassign\\(|_has_extended_hours|CME_EQUITY_CALENDAR_ID\\b in src/manta_trading"
  - "grep period_end|closing_print|period_start in docs/api"
  - "grep ^from dataclasses import|^from datetime import|^import msgpack in test/unit/api_server/test_futures_models.py"
  - "grep \\[tool\\.ruff|select\\s*=|extend-select|\"TC\"|\"ANN\"|\"D\"|line-length in ."
  - "grep \"BarRecord\": \\{|\"FuturesBarRecord\": \\{|\"CandleRecord\": \\{ in docs/api/openapi.json"
  - "grep .{89,} in src/manta_trading"
  - "grep from_row\\(|BarRecord\\(|\\.from_dataframe\\(|read_session_bars\\(|get_session_bars\\(|SESSION_BAR_COLUMNS|session_span\\(|def session_bounds|CandlesResponse\\.build|_frame\\( in src/manta_trading"
  - "grep adjusted_fn|def without_unevaluated_flag|def adjust|def session_span|-> tuple\\[date, date\\] \\| None in src/manta_trading"
  - "grep check_openapi_additive|additions[- ]only|additive in project-documents"
  - "grep BAR_COLUMNS: |^BAR_COLUMNS in src/manta_trading/data/tick/tick_reads.py"
  - "grep D8|D4\\b|D3\\b|closing print|zero-length|zero length|half-open|close instant|period_end in project-documents/user/slices/193-slice.uniform-bar-time-contract.md"
  - "grep class MarketContext|candle_collected|candle_coverage_from|candle_complete_through|series_category in src/manta_trading/data/kalshi/serve_timeseries.py"
  - "grep def _fetch|def _at|^HOUR|^DAY|^SEP1|^SEP2|^TICKER|pytestmark|def minutes|asyncio_mode in test/integration/test_kalshi_candle_periods.py"
  - "grep \"requestBody\"|\"in\": \"query\" in docs/api/openapi.json"
  - "grep \"requestBody\" in docs/api/openapi.json"
  - "grep def _rows_to_dataframe|def _get_aggregated_data|utc=True|tz_localize|set_index\\( in src/manta_trading/market/timescale_minute_db.py"
  - "grep def (migrated_db|module_migrated_db|session_migrated_db|session_ephemeral_db)\\b|@pytest\\.fixture\\(scope= in test/conftest.py"
  - "grep \"(example|default|deprecated)\": in docs/api/openapi.json"
  - "grep #: A regular 23-hour session and an early-close one in test/unit/api_server/test_futures_models.py"
  - "grep def _calendar_rows|if not rows or \\(len|def symbol_calendar_or_none in src/manta_trading/data/base/symbol_calendar.py"
  - "grep \"(example|default|deprecated)\": in docs/api/openapi.json"
  - "grep ^MINUTE_COVERAGE_VIEW|^GRANULARITY_SOURCE|^def client_for in src"
  - "grep def client_for in test"
turns: 52
promptTokens: 3905089
cachedTokens: 3646196
cacheWriteTokens: 258845
completionTokens: 126493
durationSeconds: 529.3
costUsd: 0.545448
runId: run-20261214-p6-7952d3e4
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The additions-only check passes a property leaving `required`, and passes parameter changes"
    location: "scripts/check_openapi_additive.py:86-110"
  - id: F002
    severity: note
    category: architectural-decay
    summary: "`session_phases.assign` has no production caller"
    location: "src/manta_trading/market/session_phases.py:84"
  - id: F003
    severity: note
    category: architectural-decay
    summary: "The intraday/daily dispatch is written twice"
    location: "src/manta_trading/api_server/routes/bars.py:270-281"
  - id: F004
    severity: note
    category: documentation-drift
    summary: "The early-close comment disagrees with its fixture"
    location: "test/unit/api_server/test_futures_models.py:325"
  - id: F005
    severity: pass
    category: correctness
    summary: "Period arithmetic agrees across the SQL and Python layers"
    location: "src/manta_trading/market/session_bars_sql.py:76"
  - id: F006
    severity: note
    category: consistency-rot
    summary: "Renamed `_has_extended_hours` and removed `_records` may leave callers outside the diff"
    location: "unverified"
  - id: F007
    severity: note
    category: other
    summary: "`replace` is used in `test_futures_models.py` without an import visible in the diff"
    location: "unverified"
---

# Review: code — slice 193

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 6 findings | $0.5175 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0279 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/manta_trading/api_server/models/responses.py:58-61 | A symbol with no calendar gets `closing_print: null` only when `adjusted=false` |

## Findings

### [CONCERN] The additions-only check passes a property leaving `required`, and passes parameter changes

`_compare_schemas` reads only `enum` and `properties`. It never reads a schema's `required` list, so a response property that goes from required to optional passes silently. `_compare_paths` (lines 66-83) reads only `responses`, so a removed query parameter, or one that becomes required, also passes. The slice says the check "proves a new OpenAPI document only adds to the old one" (`project-documents/user/slices/193-slice.uniform-bar-time-contract.md:74`). D8 (lines 308-312) covers growth of `required` and says nothing about shrinkage. The script's docstring also says "when a property joins required" without D8's "response schema" limit. `docs/api/openapi.json` has no `requestBody`, so that difference is latent today. Either fail on a property leaving a response schema's `required` and on parameter removal or a newly required parameter, with a test for each, or narrow the claim in the docstring and the slice.

Reviewer: haiku-xhigh

### [NOTE] `session_phases.assign` has no production caller

`assign` is now a wrapper over `assign_span`. Its only callers are `test/unit/market/test_session_phases.py` and `test/integration/test_session_bars.py:292`. Either delete it and point those tests at `assign_span`, or say in its docstring that it exists as a test oracle.

Reviewer: haiku-xhigh

### [NOTE] The intraday/daily dispatch is written twice

`_add_periods` chooses between `with_grid_periods` and `with_periods` on `GRANULARITY_BAR_MINUTES`, and `with_periods` repeats the same branch (`src/manta_trading/market/bar_periods.py:94-95`). The route's check is needed so daily reads skip the connection checkout. The duplicate inside `with_periods` only matters to direct callers. Pick one owner for the dispatch.

Reviewer: haiku-xhigh

### [NOTE] The early-close comment disagrees with its fixture

The comment says "(13:00 New York)". The `EARLY` fixture closes at 18:15 UTC on 2024-11-29, which is 13:15 EST. Correct the comment.

Reviewer: haiku-xhigh

### [PASS] Period arithmetic agrees across the SQL and Python layers

`LEAST({bucket} + width, p.phase_end)` and `assign_span`'s `min(start + width, interval.end)` both cut at the phase end, and the GROUP BY includes `p.phase_end`. The unevaluated flag still comes last, and `without_unevaluated_flag` drops the last column by position (`src/manta_trading/data/quality/off_tape.py:195-202`), so the column ordering the unit test pins is load-bearing. In `with_periods`, `closing_print` is `True` only on an exact match to an extended close (`src/manta_trading/market/bar_periods.py:57-64`), and `where(~is_print, stamps)` keeps the grid end for every other bar. `adjusted_fn` copies the frame, so the new columns survive. The callers of the changed signatures (`CandleRecord.from_row`, `BarRecord(...)`, `has_extended_hours`) all match their definitions, and no stale `_has_extended_hours` references remain. This is verified by reading only. The integration oracles in `test_session_bars.py` and `test_bar_periods.py` are the runtime check.

Reviewer: haiku-xhigh

### [NOTE] Renamed `_has_extended_hours` and removed `_records` may leave callers outside the diff

`calendar_days.py` renames `_has_extended_hours` to `has_extended_hours`, and `futures.py` removes the generic `_records` helper. The diff updates every caller it shows (`calendar_days.py`, `bar_periods.py`, `test_calendar_days.py`, `futures.py`). Any other module that imports or patches the old names would now fail at import or patch time. Confirm with a repo-wide search for both old names.

Reviewer: haiku

### [NOTE] `replace` is used in `test_futures_models.py` without an import visible in the diff

The new `replace(_plan(), segments=...)` calls in `test_futures_models.py` need `dataclasses.replace`. The import hunk shown does not add it, and the file header was not included. If it is not already imported, the module fails with a `NameError`.

Reviewer: haiku

### Run Digest

- Response length: 4720 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 52
- Tokens — prompt / cached / cache write / completion / reasoning: 3905089 / 3646196 / 258845 / 126493 / not computed
- Duration: 529.3 s
- Cost: $0.55
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
