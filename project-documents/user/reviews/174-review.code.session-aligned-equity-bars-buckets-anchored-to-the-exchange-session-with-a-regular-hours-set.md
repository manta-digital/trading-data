---
docType: review
layer: project
reviewType: code
slice: session-aligned-equity-bars-buckets-anchored-to-the-exchange-session-with-a-regular-hours-set
targetKind: slice
rulesSource: project
conventionsSource: none
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/174-slice.session-aligned-equity-bars-buckets-anchored-to-the-exchange-session-with-a-regular-hours-set.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261122
dateUpdated: 20261122
reviewedSha: 577435c41d38335dae060f0696f3d30261ec8d62
reviewedBlob: 5ee6814cdf788b25ef18b4bfc2e62cc693036933
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 44
injected: []
filesRead:
  - "scripts/cutover_174_calendar.py"
  - "scripts/cutover_common.py"
  - "scripts/upgrade_production.py"
  - "src/manta_trading/api_server/routes/bars.py"
  - "src/manta_trading/api_server/routes/bars_admission.py"
  - "src/manta_trading/data/base/session_extension.py"
  - "src/manta_trading/data/base/session_population.py"
  - "src/manta_trading/data/gaps/calendar_reconcile.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/market/timescale_daily_db.py"
  - "src/manta_trading/market/timescale_minute_db.py"
  - "src/manta_trading/data/adjustment/_adjusted.py"
  - "src/manta_trading/market/session_phases.py"
  - "src/manta_trading/data/gaps/update_data_gaps.py"
  - "src/manta_trading/data/gaps/compute_missing_ranges.py"
  - "src/manta_trading/data/base/session_eras.py"
  - "src/manta_trading/market/schema/runner.py"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/api_server/app.py"
  - "pyproject.toml"
  - "test/unit/api_server/test_app.py"
  - "src/manta_trading/api_server/serialization.py"
  - "src/manta_trading/cli/commands/data.py"
searches:
  - "grep has_extended_hours|extended_open|extended_close in /home/manta/source/repos/manta/trading-data/src"
  - "grep adjusted\\(|adjusted_fn\\(|timeseries_200\\(|check_request\\(|max_bars_per_request in /home/manta/source/repos/manta/trading-data"
  - "grep \\badjusted\\(|adjusted_fn\\(|timeseries_200\\(|check_request\\(|max_bars_per_request|symbol_calendar_zone in /home/manta/source/repos/manta/trading-data/src"
  - "grep \\badjusted\\(|adjusted_fn\\(|timeseries_200\\(|check_request\\(|max_bars_per_request in /home/manta/source/repos/manta/trading-data/test"
  - "grep set_index|DatetimeIndex|to_datetime|tz_localize|tz=|utc=True in /home/manta/source/repos/manta/trading-data/src/manta_trading/market"
  - "grep ^def (update_data_gaps|advisory_lock|clamp_to_lifecycle|fetch_session_bounds|is_dated|gap_rows_over|GapRange)|^class GapRange|python_fn in /home/manta/source/repos/manta/trading-data/src"
  - "grep def advisory_lock|def _lock_key|timeout in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/locking.py"
  - "grep exception_handler|OutOfHorizonError|MissingExtendedBoundsError|UnknownSymbolError in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep def read_latest|def bars_per_calendar_day|while |fetch\\(|lower|upper in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/latest_bars.py"
  - "grep ^.{89,}$ in /home/manta/source/repos/manta/trading-data"
  - "grep \"minute\"|\"daily\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/calendar_reconcile.py"
  - "grep line-length|E501|extend-select|\\[tool\\.ruff in /home/manta/source/repos/manta/trading-data"
  - "grep ^.{89,}$ in /home/manta/source/repos/manta/trading-data"
  - "list_files {test/fixtures/sql/eligible_rollup_select_pre_174.json,test/fixtures/calendar/nyse_nasdaq_sessions_pre_221.json,scripts/cutover_common.py,test/load/conftest.py,test/integration/conftest.py} in /home/manta/source/repos/manta/trading-data"
  - "grep bars_admission|max_bars|api_max_bars_per_request|MT_API_MAX in /home/manta/source/repos/manta/trading-data/test"
  - "grep MT_API_MAX_BARS_PER_REQUEST|api_max_bars_per_request|MT_API_MAX_TIME_BAR_TRADES in /home/manta/source/repos/manta/trading-data"
  - "grep MT_API_MAX_SESSION_MINUTES|MT_API_MAX_BARS_PER_REQUEST in /home/manta/source/repos/manta/trading-data"
  - "grep def _horizon|def check_horizon|def _read_calendar_row|def _plan_calendar|def plan_nyse_session_changes|def timeseries_200|Union\\[models\\]|def get_bars|symbol_calendar_zone|__all__|_ET = |def _admit_session|def admit_session_request|ceilings: tuple|reversed|is after end|def _read_calendar\\b|def _read\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep get_minute_data\\(|get_daily_data\\( in /home/manta/source/repos/manta/trading-data/src"
diffTruncated: false
effort: xhigh
turns: 45
promptTokens: 4052435
cachedTokens: 3808217
cacheWriteTokens: 244178
completionTokens: 87857
durationSeconds: 384.1
costUsd: 0.663208
costBasis: provider
squadronVersion: 0.24.37
categoriesNormalized: true
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "Timers stopped before a hold failure are never released"
    location: "scripts/cutover_174_calendar.py:224"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "Uncaught errors skip the FAILED narration and the held-timer report"
    location: "scripts/cutover_174_calendar.py:251"
  - id: F003
    severity: concern
    category: correctness
    summary: "Adjusted reads of a symbol with no instrument now crash the CLI"
    location: "src/manta_trading/cli/commands/data.py:2337"
  - id: F004
    severity: concern
    category: performance-resource
    summary: "Synchronous response build runs on the event loop in `get_bars`"
    location: "src/manta_trading/api_server/routes/bars.py:249"
  - id: F005
    severity: concern
    category: architectural-decay
    summary: "The session horizon rule is implemented twice with different errors"
    location: "src/manta_trading/api_server/routes/bars_session_admission.py:31"
  - id: F006
    severity: concern
    category: architectural-decay
    summary: "The reversed-range check is duplicated in `bars_admission`"
    location: "src/manta_trading/api_server/routes/bars_admission.py:131"
  - id: F007
    severity: concern
    category: architectural-decay
    summary: "Calendar population inputs are read by two functions"
    location: "src/manta_trading/market/schema/nyse_session_plan.py:94"
  - id: F008
    severity: concern
    category: architectural-decay
    summary: "`BarsResponse` and `SessionBarsResponse` duplicate the bar-building loop"
    location: "src/manta_trading/api_server/models/session_responses.py#SessionBarsResponse.from_dataframe"
  - id: F009
    severity: concern
    category: type-contract-debt
    summary: "The output shape of `populate_trading_sessions` switches on dict-key presence"
    location: "src/manta_trading/data/base/session_population.py:87"
  - id: F010
    severity: concern
    category: consistency-rot
    summary: "The gap granularity literal `\"minute\"` is repeated in `calendar_reconcile`"
    location: "src/manta_trading/data/gaps/calendar_reconcile.py:151"
  - id: F011
    severity: concern
    category: test-debt
    summary: "The load test is not gated in CI"
    location: "test/load/test_174_session_bars_nfr.py:1"
  - id: F012
    severity: note
    category: type-contract-debt
    summary: "The `(rows, minutes)` ceiling tuple is easy to transpose"
    location: "src/manta_trading/api_server/routes/bars_session_admission.py:59"
  - id: F013
    severity: note
    category: documentation-drift
    summary: "The README environment table omits `MT_API_MAX_SESSION_MINUTES`"
    location: "README.md:816"
  - id: F014
    severity: note
    category: error-handling-observability
    summary: "`OutOfHorizonError` has no HTTP mapping"
    location: "src/manta_trading/market/session_bars.py:70"
  - id: F015
    severity: note
    category: correctness
    summary: "Default reads of orphan symbols now return 404"
    location: "src/manta_trading/market/timescale_minute_db.py:302"
  - id: F016
    severity: note
    category: correctness
    summary: "The migration planner assumes NYSE and NASDAQ are not dated"
    location: "src/manta_trading/market/schema/nyse_session_plan.py:51"
  - id: F017
    severity: pass
    category: correctness
    summary: "Migration 068 is atomic with its bookkeeping row"
    location: "src/manta_trading/market/schema/runner.py:96"
  - id: F018
    severity: pass
    category: correctness
    summary: "The unconditional read of extended calendar columns is safe on older schemas"
    location: "src/manta_trading/data/base/session_extension.py:177"
  - id: F019
    severity: pass
    category: correctness
    summary: "Msgpack responses serialize session dates"
    location: "src/manta_trading/api_server/serialization.py:84"
---

# Review: code — slice 174

**Verdict:** FAIL
**Model:** claude-haiku-5-5
**Evidence:** 44 successful tool call(s) of 44 made; 193821 of 193821 diff characters reached the model

## Findings

### [FAIL] Timers stopped before a hold failure are never released

`held` is assigned only from the return value of `hold_timers()`. `hold_timers` appends each timer to the list as it stops it, and its docstring (`scripts/upgrade_production.py:76-80`) says a caller that must release timers after a partial failure should pass its own `held` list. This script does not. If `systemctl stop` fails on the second timer, `held` is still `[]` (line 209) when the `finally` block runs. `release_timers([])` then restarts nothing, and the first timer stays stopped while the narration prints "9/9 release the timers". Fix: call `hold_timers(held)` at line 224, with `held` created before the `try`.

### [CONCERN] Uncaught errors skip the FAILED narration and the held-timer report

The `except` clause catches only `CutoverError`, `CalledProcessError`, `OSError` and `KeyError`. Steps in this path raise other types. `plan_nyse_session_changes` and `symbol_calendar` raise `ValueError`. `reconcile_calendar_gaps` raises `RuntimeError` on conflicting acquisition rows (`calendar_reconcile.py`, `_unique` and `_is_session`). psycopg raises `LockNotAvailable` or `OperationalError`. `verify_sessions` raises `json.JSONDecodeError` on unexpected CLI output. Those exceptions escape with a traceback. The narration file gets no `FAILED:` line, and the "timers left stopped" message prints only from the `except` branch. The `finally` still runs, so timers are not lost, but the record is incomplete. Fix: widen the handler to include these types, or make `main` a documented top-level handler that logs with `logger.exception`.

### [CONCERN] Adjusted reads of a symbol with no instrument now crash the CLI

`get_minute_data` now raises `UnknownSymbolError` for an adjusted read when the symbol has no instrument row (`timescale_minute_db.py:302`). The CLI calls it with `adjusted=not raw` (lines 2329-2334) and catches only `KeyError` (line 2337). `UnknownSymbolError` is a `ValueError`, so the user sees a traceback. The same read returned unadjusted bars before this change. The tests cover the API and DB layers but not this path. Fix: catch `UnknownSymbolError` beside `KeyError` and print a clean "unknown symbol" error.

### [CONCERN] Synchronous response build runs on the event loop in `get_bars`

`get_bars` is `async def`, and `model.from_dataframe(...)` runs directly on the loop. It builds one pydantic model per bar through `iterrows`, so a response near the 75,000-bar ceiling blocks every other request while it runs. The project rule for `async def` requires synchronous work to take under 1 ms in the worst case. The UTC path already did this before the diff. The session path reuses the call and adds fields per record. `send_timeseries` already moves encoding to the executor, so this step should move too. Fix: run `model.from_dataframe` through `run_in_executor`, as the read already is.

### [CONCERN] The session horizon rule is implemented twice with different errors

`_horizon` refuses with a 422 when `end > holidays_seeded_through`. `check_horizon` (`src/manta_trading/market/session_bars.py:70`) tests the same condition and raises `OutOfHorizonError`. Two copies of one rule can drift apart. Fix: have admission call `check_horizon` and translate `OutOfHorizonError` into the `Refusal`.

### [CONCERN] The reversed-range check is duplicated in `bars_admission`

The session branch of `check_request` repeats the reversed-range raise from `_admit_range` (line 62), including its message text. Fix: move the check into a small helper and call it from both branches.

### [CONCERN] Calendar population inputs are read by two functions

`_read_calendar_row` runs the same `trading_calendars` SELECT, and builds the same `populate_trading_sessions` input, as `_read_calendar` in `session_extension.py:171`. The two differ only in a column guard. A change to one, such as a new calendar column, will not reach the other. Fix: export one reader from `session_extension` and call it from the plan.

### [CONCERN] `BarsResponse` and `SessionBarsResponse` duplicate the bar-building loop

`SessionBarsResponse.from_dataframe` repeats the loop and `cls(...)` return of `BarsResponse.from_dataframe` (`src/manta_trading/api_server/models/responses.py:97`), adding two fields per record. Fix: have the base method accept a record factory, or extract the shared fields into a helper.

### [CONCERN] The output shape of `populate_trading_sessions` switches on dict-key presence

`with_extended = "has_extended_hours" in calendars_row` decides whether the returned rows carry `extended_*` keys. The input is an untyped `dict[str, Any]`, so an added or missing key silently changes the output schema. Both upsert paths depend on this. Fix: add an explicit `with_extended: bool` parameter and pass the extended inputs as a typed value.

### [CONCERN] The gap granularity literal `"minute"` is repeated in `calendar_reconcile`

The literal appears at lines 151, 185 and 238, and `GRANULARITIES` (line 55) spells it again. `update_data_gaps.py:35` already defines `_MINUTE_GRANULARITY` for the same purpose, and `compute_missing_ranges` has `_DAILY_GRANULARITY`. The project rules say a comparison value should be defined once. Fix: export the existing constants and use them here.

### [CONCERN] The load test is not gated in CI

The project rules require CI to gate load tests for slices on the API read path. This test runs only when `MT_RUN_LOAD_TESTS=1` is set, and its docstring says CI runs no test job (issue #32). Its p95 bounds are not enforced on any merge. The gap is tracked, but the finding stands until #32 lands.

### [NOTE] The `(rows, minutes)` ceiling tuple is easy to transpose

`ceilings: tuple[int, int]` is passed positionally from `bars.py:273-285` and unpacked as `max_rows, max_minutes`. Both are `int`, so a swapped call type-checks, and only the unit tests would catch it. A small named type would make the order explicit.

### [NOTE] The README environment table omits `MT_API_MAX_SESSION_MINUTES`

The table lists `MT_API_MAX_BARS_PER_REQUEST` and `MT_API_MAX_TICK_BAR_TRADES` but not the new ceiling (default 195,000). `docs/api/reference.md:450` documents it. Add a row next to the other ceilings.

### [NOTE] `OutOfHorizonError` has no HTTP mapping

Admission checks the horizon only when `end` is given. A `limit` read with no `end` anchors on the latest held date, and if that date were past `holidays_seeded_through`, `read_session_bars` would raise `OutOfHorizonError`. No handler maps it, so it would become a logged 500. Current data does not reach the bound, so this is latent. Map it to a 422 with the same body as `calendar_horizon`.

### [NOTE] Default reads of orphan symbols now return 404

The default `adjusted=true` read now refuses a symbol that has bars but no instrument. The test docstring says production has 468 such symbols. Callers that relied on the default now get an error rather than bars. This looks deliberate. Confirm that the CHANGELOG or release notes say so.

### [NOTE] The migration planner assumes NYSE and NASDAQ are not dated

`_plan_calendar` populates the full range without era splitting. Migration 068 goes through `extend_calendar_sessions`, which does split dated calendars. The two agree only while neither calendar is dated, and `is_dated` is never checked here. If one becomes dated, the dry check could pass while the migration writes different rows. Add a guard that raises when either calendar is dated.

### [PASS] Migration 068 is atomic with its bookkeeping row

For a non-autocommit migration, the runner runs `python_fn`, the DDL, and the `schema_migrations` insert in one transaction (lines 96-106). The migration's rollback claim holds.

### [PASS] The unconditional read of extended calendar columns is safe on older schemas

`has_extended_hours`, `extended_open` and `extended_close` exist on `trading_calendars` from migration 004 (`minute.py:1195-1197`). `_read_calendar` can select them unconditionally without breaking the replay of migrations 058 or 066.

### [PASS] Msgpack responses serialize session dates

`timeseries_response` dumps with `mode="json"` before either encoder runs, so `session_date` is an ISO string on both formats.

### Run Digest

- Response length: 14934 chars
- Response is newline-free: no
- Tool calls made: 44
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 45
- Tokens — prompt / cached / cache write / completion / reasoning: 4052435 / 3808217 / 244178 / 87857 / not computed
- Duration: 384.1 s
- Cost: $0.66 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 19
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 19
- Finding-shaped matches — surviving validation: 19
