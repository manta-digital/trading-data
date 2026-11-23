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
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/174-slice.session-aligned-equity-bars-buckets-anchored-to-the-exchange-session-with-a-regular-hours-set.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261122
dateUpdated: 20261122
reviewedSha: eeab08a33ceb83378a45a1f14f507769434709b5
reviewedBlob: 5ee6814cdf788b25ef18b4bfc2e62cc693036933
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 43
injected: []
filesRead:
  - "src/manta_trading/api_server/routes/bars.py"
  - "src/manta_trading/api_server/routes/bars_session_admission.py"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/api_server/routes/bars_admission.py"
  - "src/manta_trading/api_server/latest_bars.py"
  - "scripts/cutover_common.py"
  - "src/manta_trading/api_server/app.py"
  - "scripts/cutover_174_calendar.py"
  - "src/manta_trading/data/gaps/update_data_gaps.py"
  - "src/manta_trading/data/gaps/calendar_reconcile.py"
  - "src/manta_trading/data/gaps/compute_missing_ranges.py"
  - "src/manta_trading/market/timescale_daily_db.py"
  - "src/manta_trading/api_server/models/session_responses.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/market/timescale_minute_db.py"
  - "src/manta_trading/data/base/session_extension.py"
  - "src/manta_trading/api_server/serialization.py"
  - "src/manta_trading/data/base/session_population.py"
  - "test/unit/api_server/test_app.py"
  - "src/manta_trading/data/adjustment/__init__.py"
  - "src/manta_trading/market/schema/runner.py"
searches:
  - "grep check_request\\(|AppliedEquityBarParams\\(|adjusted\\(|timeseries_200\\(|check_horizon|_horizon\\(|get_session_bars|symbol_calendar_zone in /home/manta/source/repos/manta/trading-data"
  - "grep max_bars_per_request\\s*= in /home/manta/source/repos/manta/trading-data"
  - "list_files {scripts/cutover_common.py,scripts/upgrade_production.py,test/fixtures/sql/eligible_rollup_select_pre_174.json,test/fixtures/calendar/nyse_nasdaq_sessions_pre_221.json,src/manta_trading/data/gaps/update_data_gaps.py} in /home/manta/source/repos/manta/trading-data"
  - "grep OutOfHorizonError|SessionHorizonError|calendar_horizon|UnknownSymbolError|QueryCanceled|exception_handler in /home/manta/source/repos/manta/trading-data/src"
  - "grep env_file|model_config\\s*=|class Settings in /home/manta/source/repos/manta/trading-data/src/manta_trading/config/__init__.py"
  - "grep def (hold_timers|release_timers) in /home/manta/source/repos/manta/trading-data/scripts/upgrade_production.py"
  - "grep ^ENV_FILE|class OutOfHorizonError|horizon_end|self\\.date\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def |gap_start_utc=|gap_end_utc=|AT TIME ZONE|00:00|time\\(0|tzinfo in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/compute_missing_ranges.py"
  - "grep has_extended_hours|extended_open\\b|extended_close\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep adjusted_fn\\(|data\\.adjustment import|from manta_trading\\.data\\.adjustment\\b|adjustment\\._adjusted in /home/manta/source/repos/manta/trading-data"
  - "grep \"python_fn\"|\"sql\":|api_max_session_minutes|api_max_bars in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep python_fn in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep api_max_bars|api_max_session|MT_API_MAX in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/user/notes/174-session-minute-measurement.md in /home/manta/source/repos/manta/trading-data"
  - "grep \"calendars\"|\"sessions\"|add_typer\\(.*calendar|def sessions|\"--calendar\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep instruments.*symbol.*UNIQUE|UNIQUE.*\\(symbol\\)|CREATE UNIQUE INDEX.*instruments|idx_instruments_symbol|instruments_symbol in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep apply_migrations\\(|MINUTE_MIGRATIONS|migrate.*apply|auto_migrate|run_pending in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep CI runs no test job|skipif|def _extended_bounds|ext_close = holiday|_UPSERT_SESSIONS_EXTENDED_SQL = |^_UPSERT_SESSIONS_SQL = |def symbol_calendar_zone|def from_dataframe|bars: list\\[SessionBarRecord\\]|Union\\[models\\]|span \\*= 2|so that is the most the read needs|and nothing else|def test_policy_valu\u2026 in /home/manta/source/repos/manta/trading-data"
diffTruncated: false
effort: xhigh
turns: 44
promptTokens: 4656627
cachedTokens: 4377807
cacheWriteTokens: 278776
completionTokens: 107724
durationSeconds: 478.9
costUsd: 0.775955
costBasis: provider
squadronVersion: 0.24.37
categoriesNormalized: true
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Cutover target guard checks `.env`, but writes go through `Settings()`"
    location: "scripts/cutover_174_calendar.py:204"
  - id: F002
    severity: concern
    category: performance-resource
    summary: "Session `limit` reads can exceed the minute ceiling the docs promise"
    location: "src/manta_trading/api_server/latest_bars.py:114"
  - id: F003
    severity: concern
    category: test-debt
    summary: "Lifespan wiring and validation of `MT_API_MAX_SESSION_MINUTES` are untested"
    location: "test/unit/api_server/test_app.py:126"
  - id: F004
    severity: concern
    category: test-debt
    summary: "The cutover's `main()` control flow has no test"
    location: "scripts/cutover_174_calendar.py:196"
  - id: F005
    severity: concern
    category: test-debt
    summary: "Load-test gate is manual, but the project rule requires CI gating for these paths"
    location: "test/load/test_174_session_bars_nfr.py:40"
  - id: F006
    severity: concern
    category: architectural-decay
    summary: "`SessionBarsResponse` duplicates the envelope of `BarsResponse`"
    location: "src/manta_trading/api_server/models/session_responses.py:39"
  - id: F007
    severity: note
    category: correctness
    summary: "Behavior change: `adjusted=true` on orphan symbols now returns 404"
    location: "src/manta_trading/market/timescale_minute_db.py:302"
  - id: F008
    severity: note
    category: correctness
    summary: "Early-close holiday row with NULL extended close silently falls back to the calendar default"
    location: "src/manta_trading/data/base/session_population.py:174"
  - id: F009
    severity: note
    category: architectural-decay
    summary: "Near-duplicate upsert SQL"
    location: "src/manta_trading/data/base/session_extension.py:40"
  - id: F010
    severity: note
    category: type-contract-debt
    summary: "`# type: ignore[assignment]` on the `bars` override has no reason"
    location: "src/manta_trading/api_server/models/session_responses.py:36"
  - id: F011
    severity: note
    category: type-contract-debt
    summary: "`Union[models]` over a runtime tuple is unverified under pyright strict"
    location: "src/manta_trading/api_server/serialization.py:52"
  - id: F012
    severity: note
    category: documentation-drift
    summary: "`calendar_reconcile` docstring says it writes \"through the existing writer … and nothing else\""
    location: "src/manta_trading/data/gaps/calendar_reconcile.py:170"
  - id: F013
    severity: note
    category: architectural-decay
    summary: "Thin `symbol_calendar_zone` wrapper, and `__all__` is out of order"
    location: "src/manta_trading/data/adjustment/_adjusted.py:73"
---

# Review: code — slice 174

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5
**Evidence:** 42 successful tool call(s) of 43 made; 193821 of 193821 diff characters reached the model

## Findings

### [CONCERN] Cutover target guard checks `.env`, but writes go through `Settings()`

`Settings().timescale_db_url` takes `MT_TIMESCALE_DB_URL` from the process environment before `.env`, since environment variables take precedence over dotenv in pydantic-settings. The guard at lines 214–217 reads `Path(".env").read_text()` and compares that file to production's env file. If the operator's shell exports `MT_TIMESCALE_DB_URL` pointing at another database, the guard passes. `dry_check` then reads that database, and `apply_and_reconcile` (line 233) migrates and reconciles it. The `migrate` step's subprocess inherits the same environment. Step 8 would fail later, because production would lack 2021-12-31, but only after a non-production database had been changed. Verify the effective value the writes use, or refuse when the variable is set in `os.environ`. This matches the project rule "One value, one source."

### [CONCERN] Session `limit` reads can exceed the minute ceiling the docs promise

Admission bounds a `limit` read at `limit × width` minutes (`bars_session_admission.py:62-66`), and README line 168 says a `limit` read over that bound is a `422`. `read_latest` then calls `get_session_bars` for each window with no minute check, and doubles `span` (line 114) until it has `limit` bars or reaches the symbol's first date. On a sparse symbol, each doubled window reads every session minute inside it. The 20 s statement timeout limits each query, but not the number of queries, so one request can run several long successful reads in sequence. The admission docstring acknowledges the widening and cites #82, but its statement that `limit × width` "is the most the read needs" does not hold. Either pass a remaining minute budget into `read_latest`, or correct the README until #82 closes.

### [CONCERN] Lifespan wiring and validation of `MT_API_MAX_SESSION_MINUTES` are untested

Each sibling ceiling has a lifespan test (`test_policy_values_are_resolved_once_onto_app_state`) and settings tests (`test/unit/test_settings.py:174-203`). The new `api_max_session_minutes` has neither. The env-clearing list at lines 70–76 omits it, the state test neither sets nor asserts `app.state.max_session_minutes`, and nothing checks its `gt=0` validation. The route tests set `app.state` by hand, so removing the lifespan line at `app.py:106` would not fail any test. Each session request would then fail with an `AttributeError`.

### [CONCERN] The cutover's `main()` control flow has no test

`test/integration/test_cutover_174_calendar.py` covers `dry_check`, `apply_and_reconcile`, and `report_text`. The module docstring says host steps are not exercised, but `main()`'s own logic is not host work: when timers are released, what happens after a failed migrate, and the `release` flag at lines 209–259. Those are the paths that can leave acquisition stopped on production. Monkeypatching the host helpers would let these run without touching a host.

### [CONCERN] Load-test gate is manual, but the project rule requires CI gating for these paths

The rules require CI to gate load tests for slices touching these paths. This file skips unless `MT_RUN_LOAD_TESTS=1`. Its docstring (line 10) says CI runs no test job and defers to issue #32 and slice 907. The deferral is documented, but the requirement is unmet. Track it as explicit debt, or add the job.

### [CONCERN] `SessionBarsResponse` duplicates the envelope of `BarsResponse`

`from_dataframe` rebuilds the same `cls(symbol=…, granularity=…, adjusted=…, prints=…, is_stale=…, applied=…, count=…, bars=…)` as `BarsResponse.from_dataframe` (`responses.py:97-134`), including the `iterrows` conversion. Only the record class and two extra fields differ. A shared builder, or a record-type hook on `BarsResponse`, would keep one envelope.

### [NOTE] Behavior change: `adjusted=true` on orphan symbols now returns 404

`adjusted` defaults to true, so a default request for a symbol with bars but no instrument now returns 404 where it returned 200 before. `test_adjustment_local_date.py` documents this as intended, and the test docstring cites 468 such orphans in production. Confirm it is intended and that the CHANGELOG covers it.

### [NOTE] Early-close holiday row with NULL extended close silently falls back to the calendar default

`_extended_bounds` uses the holiday's `extended_close_time` only when it is non-null, and otherwise uses the calendar's 20:00. Migration 068 always sets 17:00 on early-close rows, so current data is fine. The project rule forbids silent fallbacks. The regular close path (`early_close_time or default_close`) has the same pattern. Either raise when an early-close row lacks the time, or document the fallback for both paths.

### [NOTE] Near-duplicate upsert SQL

`_UPSERT_SESSIONS_EXTENDED_SQL` repeats `_UPSERT_SESSIONS_SQL` (line 30) with two more columns. The choice between them is made at line 109. One statement built from a column list would remove the copy.

### [NOTE] `# type: ignore[assignment]` on the `bars` override has no reason

Narrowing `bars` from `list[BarRecord]` to `list[SessionBarRecord]` breaks list invariance, and the ignore hides that without saying why. Add a comment explaining why the override is safe, or make the base field a covariant `Sequence`.

### [NOTE] `Union[models]` over a runtime tuple is unverified under pyright strict

The `# noqa: UP007` suppresses the lint rule, not the type question. Pyright strict is a merge blocker under the Python rules and was not run here, so whether this type-checks is unknown. Separately, `timeseries_200()` with no arguments fails with an `IndexError` at `models[0]` rather than a clear error.

### [NOTE] `calendar_reconcile` docstring says it writes "through the existing writer … and nothing else"

`_rewrite` issues a direct `UPDATE acquisition_state` (lines 170–174) to restore `last_attempt_ts`. The restore is intentional and documented in `_rewrite`'s own docstring, so the behavior is right. The module docstring (line 6) overstates the contract. Narrow it to "through `update_data_gaps`, plus the `last_attempt_ts` restore."

### [NOTE] Thin `symbol_calendar_zone` wrapper, and `__all__` is out of order

`symbol_calendar_zone` is `symbol_calendar(conn, symbol).zone` and is re-exported from the adjustment package (`adjustment/__init__.py:9`). Its only caller is `timescale_minute_db.py:302`, which could call `symbol_calendar` directly. The new entry also breaks the sort order in `__all__` at `__init__.py:28`, between `adjusted` and `compute_k_factor`.

### Run Digest

- Response length: 14358 chars
- Response is newline-free: no
- Tool calls made: 43
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 44
- Tokens — prompt / cached / cache write / completion / reasoning: 4656627 / 4377807 / 278776 / 107724 / not computed
- Duration: 478.9 s
- Cost: $0.78 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 13
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 13
- Finding-shaped matches — surviving validation: 13

### Raw Response

I'll start by confirming the changed files exist and checking the call sites of the signatures this diff changed.
The working tree doesn't match the diff: `bars_session_admission.py` imports `check_horizon` from `session_bars`, but the diff shows a local `_horizon`. I need to pin down which revision I'm reviewing before going further.
Bash is unavailable in this session, so I can't run git to map the working tree to the diff range. I'll review the files as they are on disk, and note where they differ from the diff. Next I'll read the current route, admission, and session-bar modules.
The current code is a later revision than the diff. It already has `SessionHorizonError`, minute-bounded `limit` admission, and a `_minute_ceiling` helper, so I'll review what is on disk. Next I'll check the error mapping for the horizon error and the `limit` widening path, plus the cutover helpers.
Two things came out of that read. The `.env` check in `verify_same_database` reads the file text, while the script writes through `Settings()`. Also, the horizon error is now mapped through a dedicated handler. I'll check the settings source precedence, the timer helpers, and the horizon handler next.
Two confirmed problems so far. `hold_timers` takes a `held` list precisely so that a partial failure still releases timers, and the cutover script doesn't pass one. Next I'll check the current cutover script, the horizon error's attributes, and the `.env` path that `Settings` reads.
The cutover script already passes `held` into `hold_timers`, so the partial-failure bug is fixed in this revision. The `.env`-versus-`Settings()` source mismatch still stands. Next I'll check the gap writer's semantics, since the reconcile logic depends on them.
The gap writer confirms the reconcile design. One possible issue: `day_window` is America/New_York based, while daily bars and gap rows may be stamped at 00:00 UTC. If so, daily gap rows on a changed date would fall outside the window. I'll check how daily gap ranges are stamped.
Confirmed: daily gap rows are stamped at 00:00 UTC on the session date, and the reconcile windows are New York days that start at 05:00 UTC. Before I call this a defect, I'll trace the daily range code and the test fixture.
Confirmed: daily gap rows are stamped at session open, not 00:00 UTC, so the ET-day windows do contain them. That concern is refuted, and I'm dropping it. Next I'll check the daily and minute index timezones that `adjusted(dates_in=...)` now depends on, plus the response model.
The session response model duplicates the envelope construction in `BarsResponse.from_dataframe`, which I'll note. Next I'll check the minute DB read path, the adjustment dating, and the extension's column selection on the current revision.
The minute DB path looks right: `QueryCanceled` still reaches the 504 handler, and unknown symbols bypass the logging clause as intended. One thing to verify is that `_read_calendar` selects `has_extended_hours` unconditionally, which would break a replay on a schema where that column doesn't exist yet. I'll check where the column is added.
`has_extended_hours` is created by the early minute migration, so the unconditional select is safe on replay. Next I'll confirm every `adjusted` caller passes the new required `dates_in`, and check that the daily frame index is timezone-aware, because `_local_dates` now raises on naive indexes.
All `adjusted` callers pass `dates_in`, and the daily frame is UTC-aware, so the required keyword is safe. Next I'll check the migration dispatch key, the referenced measurement note, the CLI commands the cutover calls, and whether the settings test enumerates the new setting.
The migration dispatch key, the measurement note, the CLI commands the cutover calls, and the README and reference docs all check out. Next I'll read the serialization change and the population loop, since the diff only showed fragments of them.
The population loop and serialization match what I expected. Next I'll check one test-isolation detail: the env-var list in `test_app.py` omits the new setting, and I want to see what that list is for.
The lifespan wiring for `max_session_minutes` has no test that sets the environment variable and checks `app.state`. The other ceilings have one. I'll check three remaining points: whether `instruments.symbol` is unique (the reconcile raises on duplicate candidates), the shape of the HTTP 404 that the unknown-symbol handler claims to match, and the `__all__` ordering.
The unknown-symbol 404 has the same body shape as the existing `_raise_if_unknown` 404, so that claim holds. One more risk to rule out: migration 068 is not safe to apply without the gap reconcile that the cutover script runs afterward. I'll check whether anything applies migrations automatically.
No automatic path applies 068; the only callers are the operator migrate command and the cold-start and restore tools. The migration docstring claims atomicity ("the runner's transaction"), so I'll confirm the runner really wraps the Python callable in one.
The runner wraps each migration's Python callable and its ledger insert in one transaction, so the atomicity claim holds. I have enough to write the review. I'll pin exact line numbers for the findings I'm keeping, since the on-disk files are a later revision than the diff.
## Summary

**Verdict: CONCERNS**

No finding blocks the change. The highest-risk item is the cutover's target guard, which checks a different value than the one it writes to.

**Scope and limits.** Bash was unavailable, so I could not run git, pytest, ruff, or pyright. The working tree is also ahead of the diff range `cab79cde..bf9a04e2`. Several issues visible in the diff are already fixed on disk: horizon errors now go through `check_horizon`/`SessionHorizonError`, `limit` admission is bounded in minutes, the cutover passes `held` into `hold_timers`, and the cutover uses the `_MINUTE` constant. I reviewed the files on disk, not the diff text.

**Checked and found sound:**
- Migration 068 is atomic. The runner wraps the Python callable and its ledger insert in one transaction.
- Daily gap rows are stamped at session open, not 00:00 UTC, so the New York day windows in `calendar_reconcile` do contain them.
- Every `adjusted()` caller passes `dates_in`, and the daily frame index is UTC-aware.
- The SQL is parameterized. The f-strings interpolate only constants.
- The unknown-symbol 404 has the same body shape as the existing `_raise_if_unknown` 404.

I did not fetch the NYSE source pages cited in `nyse_calendar_history.py`. I spot-checked its 2020–2028 closures and early closes against the NYSE schedule from memory and found no mismatch.

## Findings

### [CONCERN] Cutover target guard checks `.env`, but writes go through `Settings()`
category: correctness
location: scripts/cutover_174_calendar.py:204

`Settings().timescale_db_url` takes `MT_TIMESCALE_DB_URL` from the process environment before `.env`, since environment variables take precedence over dotenv in pydantic-settings. The guard at lines 214–217 reads `Path(".env").read_text()` and compares that file to production's env file. If the operator's shell exports `MT_TIMESCALE_DB_URL` pointing at another database, the guard passes. `dry_check` then reads that database, and `apply_and_reconcile` (line 233) migrates and reconciles it. The `migrate` step's subprocess inherits the same environment. Step 8 would fail later, because production would lack 2021-12-31, but only after a non-production database had been changed. Verify the effective value the writes use, or refuse when the variable is set in `os.environ`. This matches the project rule "One value, one source."

### [CONCERN] Session `limit` reads can exceed the minute ceiling the docs promise
category: performance-resource
location: src/manta_trading/api_server/latest_bars.py:114

Admission bounds a `limit` read at `limit × width` minutes (`bars_session_admission.py:62-66`), and README line 168 says a `limit` read over that bound is a `422`. `read_latest` then calls `get_session_bars` for each window with no minute check, and doubles `span` (line 114) until it has `limit` bars or reaches the symbol's first date. On a sparse symbol, each doubled window reads every session minute inside it. The 20 s statement timeout limits each query, but not the number of queries, so one request can run several long successful reads in sequence. The admission docstring acknowledges the widening and cites #82, but its statement that `limit × width` "is the most the read needs" does not hold. Either pass a remaining minute budget into `read_latest`, or correct the README until #82 closes.

### [CONCERN] Lifespan wiring and validation of `MT_API_MAX_SESSION_MINUTES` are untested
category: test-debt
location: test/unit/api_server/test_app.py:126

Each sibling ceiling has a lifespan test (`test_policy_values_are_resolved_once_onto_app_state`) and settings tests (`test/unit/test_settings.py:174-203`). The new `api_max_session_minutes` has neither. The env-clearing list at lines 70–76 omits it, the state test neither sets nor asserts `app.state.max_session_minutes`, and nothing checks its `gt=0` validation. The route tests set `app.state` by hand, so removing the lifespan line at `app.py:106` would not fail any test. Each session request would then fail with an `AttributeError`.

### [CONCERN] The cutover's `main()` control flow has no test
category: test-debt
location: scripts/cutover_174_calendar.py:196

`test/integration/test_cutover_174_calendar.py` covers `dry_check`, `apply_and_reconcile`, and `report_text`. The module docstring says host steps are not exercised, but `main()`'s own logic is not host work: when timers are released, what happens after a failed migrate, and the `release` flag at lines 209–259. Those are the paths that can leave acquisition stopped on production. Monkeypatching the host helpers would let these run without touching a host.

### [CONCERN] Load-test gate is manual, but the project rule requires CI gating for these paths
category: test-debt
location: test/load/test_174_session_bars_nfr.py:40

The rules require CI to gate load tests for slices touching these paths. This file skips unless `MT_RUN_LOAD_TESTS=1`. Its docstring (line 10) says CI runs no test job and defers to issue #32 and slice 907. The deferral is documented, but the requirement is unmet. Track it as explicit debt, or add the job.

### [CONCERN] `SessionBarsResponse` duplicates the envelope of `BarsResponse`
category: architectural-decay
location: src/manta_trading/api_server/models/session_responses.py:39

`from_dataframe` rebuilds the same `cls(symbol=…, granularity=…, adjusted=…, prints=…, is_stale=…, applied=…, count=…, bars=…)` as `BarsResponse.from_dataframe` (`responses.py:97-134`), including the `iterrows` conversion. Only the record class and two extra fields differ. A shared builder, or a record-type hook on `BarsResponse`, would keep one envelope.

### [NOTE] Behavior change: `adjusted=true` on orphan symbols now returns 404
category: correctness
location: src/manta_trading/market/timescale_minute_db.py:302

`adjusted` defaults to true, so a default request for a symbol with bars but no instrument now returns 404 where it returned 200 before. `test_adjustment_local_date.py` documents this as intended, and the test docstring cites 468 such orphans in production. Confirm it is intended and that the CHANGELOG covers it.

### [NOTE] Early-close holiday row with NULL extended close silently falls back to the calendar default
category: correctness
location: src/manta_trading/data/base/session_population.py:174

`_extended_bounds` uses the holiday's `extended_close_time` only when it is non-null, and otherwise uses the calendar's 20:00. Migration 068 always sets 17:00 on early-close rows, so current data is fine. The project rule forbids silent fallbacks. The regular close path (`early_close_time or default_close`) has the same pattern. Either raise when an early-close row lacks the time, or document the fallback for both paths.

### [NOTE] Near-duplicate upsert SQL
category: architectural-decay
location: src/manta_trading/data/base/session_extension.py:40

`_UPSERT_SESSIONS_EXTENDED_SQL` repeats `_UPSERT_SESSIONS_SQL` (line 30) with two more columns. The choice between them is made at line 109. One statement built from a column list would remove the copy.

### [NOTE] `# type: ignore[assignment]` on the `bars` override has no reason
category: type-contract-debt
location: src/manta_trading/api_server/models/session_responses.py:36

Narrowing `bars` from `list[BarRecord]` to `list[SessionBarRecord]` breaks list invariance, and the ignore hides that without saying why. Add a comment explaining why the override is safe, or make the base field a covariant `Sequence`.

### [NOTE] `Union[models]` over a runtime tuple is unverified under pyright strict
category: type-contract-debt
location: src/manta_trading/api_server/serialization.py:52

The `# noqa: UP007` suppresses the lint rule, not the type question. Pyright strict is a merge blocker under the Python rules and was not run here, so whether this type-checks is unknown. Separately, `timeseries_200()` with no arguments fails with an `IndexError` at `models[0]` rather than a clear error.

### [NOTE] `calendar_reconcile` docstring says it writes "through the existing writer … and nothing else"
category: documentation-drift
location: src/manta_trading/data/gaps/calendar_reconcile.py:170

`_rewrite` issues a direct `UPDATE acquisition_state` (lines 170–174) to restore `last_attempt_ts`. The restore is intentional and documented in `_rewrite`'s own docstring, so the behavior is right. The module docstring (line 6) overstates the contract. Narrow it to "through `update_data_gaps`, plus the `last_attempt_ts` restore."

### [NOTE] Thin `symbol_calendar_zone` wrapper, and `__all__` is out of order
category: architectural-decay
location: src/manta_trading/data/adjustment/_adjusted.py:73

`symbol_calendar_zone` is `symbol_calendar(conn, symbol).zone` and is re-exported from the adjustment package (`adjustment/__init__.py:9`). Its only caller is `timescale_minute_db.py:302`, which could call `symbol_calendar` directly. The new entry also breaks the sort order in `__all__` at `__init__.py:28`, between `adjusted` and `compute_k_factor`.
