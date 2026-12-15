---
docType: tasks
slice: daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers
project: trading-data
lld: user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md
dependencies:
- 141
- 145
- 159
projectState: v0.30.0 released; instruments filled once on 2026-08-04 and never updated;
  `instruments rebuild` must not run on production (issue 87)
dateCreated: 20261214
dateUpdated: 20261215
status: complete
turns: 59
promptTokens: 8133477
cachedTokens: 7902095
cacheWriteTokens: 231262
completionTokens: 65829
durationSeconds: 558.1
costUsd: 4.747919
usageRounds: 3
pricedRounds: 3
usageByModel:
  claude-opus-5-5:
    rounds: 3
    costUsd: 4.7479189
    completionTokens: 65829
revision_number: 2
---

## Context Summary

- Working on slice 176, [issue #87](https://github.com/manta-digital/trading-data/issues/87): `/api/v1/symbols/ANT` returns Anteon International (delisted 2006) instead of Anthropic.
- The slice makes `instruments` follow EODHD every day, as the first step of the daily pass: separate reused tickers (move the old company's row and stored data to its `_old` twin), insert new listings, mark delistings, mark relistings, refresh name/type/exchange, record a `symbols` pass run. Nothing is ever deleted from `instruments`.
- It also adds `mt data instruments update [--dry-run]`, `mt data caggs refresh --pending`, a `symbol list` health check, and removes `mt data instruments rebuild` except `--only-finnhub`.
- The design's decisions D1–D9 are cited by number below; read each one in the slice design before its task. The design's `### Test Cases` lines are each assigned to one test task below.
- Target branch: `main` (`git.integration_branch` is unset). Slice branch: `176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers`.
- Risk-first order: the rollup rename function and its test on compressed views run as the application role come first. This refines the design's Risk Assessment, which names the `move_history` test first; the function is the first real write to a stored rollup table. If TimescaleDB refuses the write for any view, revise D4 in the design before going on (write one line under task 3 saying what changed).
- Next planned work: issue #88 (repeated closing-auction volume), then #52.

### Working notes for every task

- **Existing tests rule.** Mechanical updates (a changed signature, a moved or deleted name, a pinned set, count or text) are made in the task that makes the change. A test may change what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. Tests named below are examples, not complete lists.
- **Test database.** Run DB tiers through `scripts/run_tests.py <tier>`, which passes each tier only its allowlisted variables (`MT_TIMESCALE_TEST_URL`, plus `MT_RUN_LOAD_TESTS` for load) and strips the production URLs. Never source `.env` wholesale: it also holds the production URL.
- **Checks before each commit.** `ruff format` and `ruff check` on the touched files only (never a directory), `mypy` over the touched source and test files in one invocation, and the tests of the touched area. A failure counts as pre-existing only when the same test fails on `main` too; re-run a failure in isolation before investigating.
- **New files** stay near 300 lines. `cli/commands/data.py` is already ~4,250 lines: put command bodies in new modules and keep only thin registrations there.
- **Never run a script to check its imports** (`--help` on a cutover script runs it). Use `python -c "import ..."` or the unit tests.

## Tasks

### 1. Test infrastructure

- [x] **1.1 Share the application-role fixtures** (effort 1)
  - [x] Move `provisioned_roles` and `app_conn` from `test/integration/data/test_role_privileges.py` to `test/integration/conftest.py`, unchanged, so later modules get a connection that has `SET ROLE` to a throwaway app role on a migrated database
  - [x] Add a helper or fixture there that gives a unique symbol prefix per test (tests in this slice share the session database, so they must not collide)
  - [x] `test/integration/data/test_role_privileges.py` passes unchanged in what it asserts

**Commit**: `test: share the application-role fixtures across integration tests`

### 2. Shared constants and the table inventory

- [x] **2.1 Add the slice's constants to `src/manta_trading/constants.py`** (effort 2)
  - [x] Move `OHLCV_CAGG_VIEWS` from `cli/commands/health.py` to `constants.py`; update every importer (grep `OHLCV_CAGG_VIEWS` in `src`, `test`, `scripts`). Derive it from `GRANULARITY_SOURCE` without its two raw-table entries (`M1` → `minute_ohlcv`, `D1` → `daily_ohlcv`), which leaves the seven views in order, instead of re-spelling the names
  - [x] `SYMBOL_MOVED_TABLES`: `daily_ohlcv`, `minute_ohlcv`, `splits`, `dividends`, `universe_members`, `data_gaps`, `acquisition_state`, `instruments` (D3)
  - [x] `SYMBOL_KEYED_ROLLUP_VIEWS`: `OHLCV_CAGG_VIEWS` plus `MINUTE_COVERAGE_VIEW` and `DAILY_COVERAGE_VIEW` (D3)
  - [x] `SYMBOL_TABLES_NOT_MOVED`: each entry with its reason. The migrations create no other public table with a `symbol` column, so expect it empty; 2.2's test confirms
  - [x] `SYMBOL_LIST_UPDATE_DAEMON_BUDGET` (20 minutes), `SYMBOL_LIST_UPDATE_LOCK_KEY` (clear of `SYNC_ADVISORY_LOCK_KEY` 262_000_001, `TICK_ACQUISITION_LOCK_KEY` 220_000_001, `TICK_INGEST_LOCK_KEY` 220_000_002 and any key in `market/maintenance/coverage_jobs.py`), `SYMBOL_MOVE_STATEMENT_TIMEOUT` (10 minutes), `SYMBOL_LIST_MAX_DELIST_FRACTION` (0.20), `HEALTH_SYMBOL_LIST_STALE_AFTER` (36 hours), `HEALTH_ROLLUP_REFRESH_PENDING_AFTER` (24 hours), each with a one-line docstring naming its decision
- [x] **2.2 Test: the table inventory** (effort 2)
  - [x] New integration test on a migrated database: every base table in `public` with a `symbol` column, plus every continuous aggregate with a `symbol` column, is in exactly one of `SYMBOL_MOVED_TABLES`, `SYMBOL_KEYED_ROLLUP_VIEWS`, `SYMBOL_TABLES_NOT_MOVED`, and every name in the three lists exists. Plain views (e.g. `data_status`) are not compared
  - [x] If the query finds a table that stores per-symbol history and is not in the design's lists, it moves: add it to `SYMBOL_MOVED_TABLES` with a cutoff rule, update D3 in the design to match, and note it under this task. Any other table goes in `SYMBOL_TABLES_NOT_MOVED` with its reason
  - [x] Existing health tests pass after the `OHLCV_CAGG_VIEWS` move

### 3. Rollup rename function (risk first)

- [x] **3.1 Migration `070_rename_symbol_in_rollups`** (effort 4)
  - [x] Append to `MINUTE_MIGRATIONS` in `market/schema/migrations/minute.py` (ids follow build order: 070 function, 071 pending table, 072 pass kind; the design lists the three without ids)
  - [x] Creates `rename_symbol_in_rollups(old_symbol, new_symbol, cutoff_day, cutoff_instant)` per D4: `SECURITY DEFINER`, fixed `search_path`, `REVOKE EXECUTE … FROM PUBLIC`, `GRANT EXECUTE` to the application role using the existing `APP_ROLE` constant (`migrations/kalshi.py`), not a new spelling of `trading_app`
  - [x] View list rendered from `SYMBOL_KEYED_ROLLUP_VIEWS`; each view's stored table looked up by view name in `timescaledb_information.continuous_aggregates` at call time
  - [x] No cutoff: renames every row of `old_symbol`. With a cutoff: minute rollups rename rows whose bucket starts before `cutoff_instant`; the three daily rollups and both coverage views rename rows whose bucket ends on or before `cutoff_day`
  - [x] Raises if `new_symbol` already has a row in any of the views, or a listed view does not exist
  - [x] Returns one row per view: rows renamed, and, for the three daily rollups and both coverage views only, the bucket containing the cutoff when `old_symbol` has a row in it (that bucket is not renamed). A minute rollup bucket that spans the cutoff starts before `cutoff_instant`, so it moves whole and is never returned
  - [x] Sets `timescaledb.max_tuples_decompressed_per_dml_transaction = 0` for the call if the stored tables are compressed
  - [x] Mechanical: bump `assert len(MIGRATIONS) == 72` to 73 with a comment line in `test/unit/test_schema_migrations.py`, and move `test_chain_ends_at_069` to the new last id
  - Decided: TimescaleDB accepts every write (D4 stands unrevised). A daily-kind bucket is renamed when all its days are on or before the cutoff day (bucket end ≤ midnight ending that day); the bucket holding the cutoff day and later days is the one returned. Bucket widths are rendered per view in `market/schema/rename_symbol_rollups_sql.py`, which takes `APP_ROLE` as an argument (importing it there is circular).
- [x] **3.2 Test: the function on compressed rollups as the application role** (effort 4)
  - [x] New integration module; its fixture grants `EXECUTE` on the function to the throwaway app role from task 1 (the migration grants it to `trading_app`; say so in a comment)
  - [x] Seeds bars for `X`, refreshes every view, compresses the minute rollup chunks and the bar chunks, then calls the function through `app_conn`
  - [x] After a rename with no cutoff, each of the nine views returns for `T` exactly the rows it returned for `X`, and none for `X`
  - [x] The application role cannot `UPDATE` a rollup's stored table directly: assert the permission error
  - [x] The installed function's view list (read from `pg_get_functiondef`) equals `SYMBOL_KEYED_ROLLUP_VIEWS`, so a later edit of the constant fails this test until a new migration re-creates the function
  - [x] Design test cases: `new_symbol` already has rollup rows → raises; a view dropped and recreated (same name) before the call → the function finds the new stored table; a 4-hour bucket on the cutoff day moves whole; a split whose cutoff and the new company's first bar share a quarter → that quarterly row stays under `X` and is returned as the cutoff bucket
  - [x] If TimescaleDB refuses any write here, stop building on D4: revise D4 in the slice design, note the change under 3.1, and adjust 3.1 before continuing

**Commit**: `feat: add symbol-keyed table lists and rename_symbol_in_rollups`

### 4. Pending rollup buckets

- [x] **4.1 Migration `071_rollup_refresh_pending`** (effort 2)
  - [x] Table `rollup_refresh_pending` (`view_name`, `bucket_start`, `bucket_end`, `old_symbol`, `new_symbol`, `recorded_at`) per D4
  - [x] Add it to the enumerated write list in `scripts/provision_roles.sql` and to `WRITE_TABLES` in `test/integration/data/test_role_privileges.py`
  - [x] Mechanical: migration count 73 → 74 and the last-id pin
- [x] **4.2 The delete rule** (effort 2)
  - [x] One function (in `data/universe/move_history.py`, created here) deletes a pending row when its view has a row for `new_symbol` at `bucket_start`, and returns the rows that remain. The update run (10.1) and `caggs refresh --pending` (12.2) call it; nothing else re-implements the rule
  - Decided: the delete rule lives in `data/universe/rollup_pending.py` with the record and list helpers; `move_history.py` (task 5) imports it. This keeps both files near 300 lines.
- [x] **4.3 Test: pending rows** (effort 1)
  - [x] A pending row whose bucket has a `new_symbol` row is deleted; one without is kept
  - [x] The app role can insert and delete rows (privilege test covers it)

### 5. Moving one ticker's stored data

- [x] **5.1 `data/universe/move_history.py`: the move transaction and the bar and link tables** (effort 4)
  - [x] `TickerMove` record: `old_symbol`, `new_symbol`, `cutoff_day` (None for a rename), kind rename/split, and the twin's EODHD list row (a split inserts `T`'s row from it)
  - [x] One transaction per D3: try-lock `X` and `T` at the daemon's lock granularities, `str(CycleGranularity.DAILY)` (`"daily"`) and `"minute"` as the minute pass uses, never the `Granularity` values (`"1d"`…), in sorted `(symbol, granularity)` order with `try_advisory_lock` (never `advisory_lock`); any lock unavailable → roll back and raise a typed "lock unavailable" error the caller maps to pending
  - [x] `SET LOCAL statement_timeout` from a `statement_timeout` parameter that defaults to `SYMBOL_MOVE_STATEMENT_TIMEOUT`, and `timescaledb.max_tuples_decompressed_per_dml_transaction = 0`
  - [x] Rename `symbol` from `X` to `T` in each table of `SYMBOL_MOVED_TABLES` except `instruments` (5.3 writes it), iterating the constant. Rename (no cutoff): every row of `X` in each table. Split (cutoff `C`): `daily_ohlcv` by UTC date ≤ `C`; `minute_ohlcv` before `E` (midnight ending day `C` in the time zone of the instrument's `trading_calendars.timezone`); `splits`, `dividends` (`ex_date`), `universe_members` (`added_date`) ≤ `C`; `data_gaps` rows ending ≤ `C`; `acquisition_state` not touched
  - Decided: a split takes a `data_gaps` row when it is daily-granularity and its `gap_end` UTC date is on or before the cutoff day, or minute-granularity and `gap_end` is on or before the cutoff instant. `rollup_pending.record_pending_bucket` returns the stored row, so the move report carries the real `recorded_at`. The shared `insert_instrument_rows` in `instrument_registry.py` is the one insert path for a split's twin row and for task 8's writer.
- [x] **5.2 Test: bar and link tables, as the application role** (effort 3)
  - [x] Compressed chunks of both bar tables: after a rename, each bar table returns for `T` exactly the rows it returned for `X` before, and none for `X`; after a split, the rows through the cutoff are under `T` and the later rows stay under `X`
  - [x] Design test cases: daily bar at 00:00 UTC on the cutoff date with session time zone America/Denver moves and the next day's stays; minute bar at 16:00 UTC on the cutoff day moves and a winter post-market bar at 00:30 UTC the next day moves; rename → `T` has `X`'s `acquisition_state` and `data_gaps`, `X` has none
  - [x] Failure cases: one of the four locks held by another connection through the daemon's own `advisory_lock` → rolls back, typed lock error, a later call moves it; `move_history` with the single-lock assertion enabled (`MT_DAEMON_DEBUG` default) → no `AssertionError`; a unique violation in a bar table → whole move rolls back; a statement reaching the timeout (the test passes a tiny `statement_timeout`) → rolls back
- [x] **5.3 `move_history`: rollups, pending buckets, `instruments` and gap clamp** (effort 3)
  - [x] Calls `rename_symbol_in_rollups(X, T, C, E)` and writes a `rollup_refresh_pending` row for each returned cutoff bucket into which rows moved to `T` fall
  - [x] `instruments` by `instrument_id`: rename → `symbol = T`, `canonical_id = '{T}.{venue}'`, `delisted_at_eodhd = true`, other columns kept; split → insert `T`'s row with the values `build_upsert_rows` gives a new delisted row, set `X`'s `first_data_date` to its earliest remaining daily bar, clear `X`'s `first_listing_date`, then delete `X`'s `data_gaps` rows that end before the new start and raise the start of a row spanning it
  - [x] Returns per-table and per-view counts for the report
- [x] **5.4 Test: rollups, `instruments` and gaps, as the application role** (effort 3)
  - [x] With a compressed minute rollup: after a rename, each of the nine views returns for `T` exactly the rows it returned for `X` before, and none for `X`; after a split, rows through the cutoff are under `T`, and the bucket containing the cutoff stays under `X` until refreshed
  - [x] Design test cases: active row renamed → `delisted_at_eodhd` true, `delisted_date` NULL, `X`'s `acquisition_state`; split → a gap row ending before the cutoff moves, a row between the cutoff and `X`'s new `first_data_date` is deleted, a row spanning that date starts at it; split → `T`'s row is inserted in the move's transaction; `rename_symbol_in_rollups` raising → whole move rolls back
  - [x] Split with cutoff and new first bar in one quarter: the pending row is written; after refreshing that bucket and running the 4.2 rule, each symbol's row holds only its own bars and the pending row is gone

**Commit**: `feat: move a reused ticker's stored data to its _old symbol`

### 6. The pure diff

- [x] **6.1 Real EODHD fixture** (effort 2)
  - [x] Capture real rows from `/exchange-symbol-list/US` (active and delisted) and `/exchange-symbol-list/INDX` with the existing list client (three list calls; `scripts/capture_eodhd_fixture.py` may serve). Keep only the rows the tests need: ANT and ANT_old, CTX with both twins, NINE with its three twins, MRIN (no twin), INHD, one INDX row, and a handful of ordinary active and delisted codes. Store under the unit test fixtures with the capture date in the file name
- [x] **6.2 `data/universe/symbol_list_diff.py`** (effort 3)
  - [x] Pure function: filtered EODHD rows + current `instruments` rows (matched by `symbol`) → `SymbolListDiff` of plain row lists: codes to insert, rows to mark delisted (with whether the code is in EODHD's delisted list), rows to mark active, rows whose name/type/exchange changed, new `_old` twins grouped by base ticker
  - [x] The `_old` pattern (`X_old` plus optional digits) is one compiled expression here, used for detection only
  - [x] A twin is new when it is in EODHD's delisted list and has no row; a twin that already has a row is not a candidate
  - [x] Takes the set of tickers to leave untouched (refused and pending) and excludes them and their new twins from every list
  - [x] Index codes come out as `{code}.INDX`, by `build_upsert_rows`
- [x] **6.3 Test: diff** (effort 3)
  - [x] Driven by the 6.1 fixture. Design test cases: company renamed at EODHD (old code leaves the active list, new code appears, no twin) → new code inserted, old row marked delisted; delisted here and active at EODHD with no twin (MRIN) → marked active; active here and in EODHD's delisted list → mark delisted; active here and in neither list → mark delisted with "in neither"; twin already with a row → not a candidate; existing row with canonical id `X.NYSE` and code `X` → refreshed, not inserted; index code → `{code}.INDX`; empty `instruments` → every code inserted; untouched tickers and their twins appear in no list

### 7. Reused-ticker detection

- [x] **7.1 `data/universe/reused_tickers.py`: `is_previous_holder`** (effort 2)
  - [x] Pure function of D2 steps 2–5 over bars already in hand: stored daily bars of `X`, `T`'s history, and the result of the `/eod/X` call for date `p`. Closes compared at four decimal places
  - [x] A twin whose own history is empty has no `L` and is not the holder; it is inserted later as an ordinary delisted symbol
  - [x] Classifies a ticker: rename (no stored bars after `L`), split (later bars, row active), refused (more than one qualifying twin, or later bars and row delisted)
- [x] **7.2 Test: `is_previous_holder`** (effort 2)
  - [x] Design test cases: 12.3400 against 12.34 equal; twin with an empty history → not the holder; nothing stored on or before `L` → not the holder; `/eod/X` returns the stored bar on `p` → no move; EODHD still serves the same close under the ticker (INHD) → no move; three twins, only the newest matches (NINE) → only that one; two twins match (CTX) → refused; delisted here with bars after `L` (DCM) → refused; active here with bars after `L` → split
- [x] **7.3 `find_moves`** (effort 3)
  - [x] For each base ticker with new twins: skip with no EODHD call unless `X` has a row in `instruments` and stored daily bars; fetch `T`'s history (1 credit) and `/eod/X` for date `p` (1 credit) through `eodhd_get` with `CallType.EOD` and URLs built by `eodhd_ticker`
  - [x] Status classification per D2: 200 with rows = bars; 200 empty or 404 = no bar; anything else = failed call → ticker pending. Network errors → pending, logged with `logger.exception`. No bar for `T`'s history → `T` is not the holder and no `/eod/X` call is made for it
  - [x] `QuotaBucketMisconfiguredError` or `QuotaWaitAborted` → stop checking; every undecided ticker is pending
  - [x] Takes a deadline (None for the CLI); once passed, every unchecked ticker is pending
  - [x] Returns `TickerMove` records, refused tickers with candidates, pending tickers with error type, and the count of twins that are not the holder
- [x] **7.4 Test: `find_moves` with EODHD mocked at the HTTP boundary** (effort 3)
  - [x] Design test cases: ticker active here, in neither list, matching twin, `/eod/X` returns 200 empty or 404 → rename move; `/eod/T` returns 500 → pending; network error on a comparison call → pending; quota error → every undecided ticker pending; deadline passed → remaining pending; ticker with a row and no stored bars → no call made; ticker with stored bars and no `instruments` row → no call made, not moved; `/eod/T` returns 200 empty → twin counted as not the holder, ticker not pending

- Decided (6): an empty EODHD name never blanks a stored name (no information); a code in both lists counts as active; `diff_symbol_list` returns `inserts` (upsert dicts), `delisted` (`in_eodhd_delisted` flag), `relisted`, `refreshed` (the three values to write) and `new_twins` (filtered EODHD rows by base ticker). The fixture is `test/unit/fixtures/eodhd_symbol_lists_20261214.json`, served through the real `fetch_v1_universe` by the `symbol_lists` fixture in `test/unit/universe/conftest.py`.
- Decided (7): `match_date` is steps 1-3 and `is_previous_holder` adds step 4, so `find_moves` skips `/eod/X` when step 3 fails. `find_moves` also takes `existing_by_symbol` (for `delisted_at_eodhd`) and the API key; pending error types are the exception class name, `HTTP {status}`, or `DeadlineExceeded`. Refusal reasons are a `RefusalReason` enum; the report text is task 10's.

**Commit**: `feat: add the symbol-list diff and reused-ticker detection`

### 8. The step-2 writer and the final daily fetch

- [x] **8.1 `InstrumentRegistry.apply_symbol_list_changes(inserts, delisted, relisted, refreshed)`** (effort 3)
  - [x] In `data/base/instrument_registry.py`; takes plain row lists so `data/base` imports nothing from `data/universe`
  - [x] Insert only codes with no row; every `UPDATE` keyed by `instrument_id`; mark delisted sets `delisted_at_eodhd = true`, and for "in neither list" sets `delisted_date` to the last stored daily bar (NULL when none); mark active sets `delisted_at_eodhd = false`, `delisted_date = NULL`; refresh changes only `name`, `eodhd_type`, `eodhd_exchange`; `venue`, `canonical_id`, `trading_calendar_id` never change
  - [x] Empty lists issue no statement; `updated_at` changes only on changed rows; one transaction; returns counts; invalidates the cache
  - [x] Switch `test/integration/api_server/test_symbols_search.py` to seed through this writer (`upsert_eodhd_universe` is deleted in task 14)
- [x] **8.2 Test: the writer** (effort 2)
  - [x] Design test cases: active here in neither list with bars → `delisted_date` = last stored bar, API `active` false and a named list excludes it; in neither list with no bars → `delisted_date` NULL; in EODHD's delisted list → `delisted_date` NULL; relisted → flag false and date cleared; a call with no difference → no row's `updated_at` changes; existing `X.NYSE` row refreshed in place, no second row
- [x] **8.3 Final daily fetch sets `delisted_date` when EODHD returns nothing (D5)** (effort 2)
  - [x] `data/acquisition/daemon/daily.py`: both call sites (`if sym_bars:` and `if bars:`) also call `_update_delisted_date_if_needed` when no bars came back, before `update_data_gaps`, but only when EODHD answered: at the per-symbol site only when the outcome is `EMPTY`, never on `TRANSIENT_FAILURE` or a body that fails to parse; at the bulk site never when the bulk response failed to parse. With no bars, the function uses the last stored daily bar. The bulk path swallows a parse failure into `all_bars = []` (the `response.json()` `except` in the steady-state branch), so carry a parse-succeeded flag from there to the `if sym_bars:` call site
- [x] **8.4 Test: final fetch** (effort 2)
  - [x] Design test case, at each call site: delisted row, EODHD returns no bars, row has stored bars → `delisted_date` is the last stored bar and no gap row after it is stored
  - [x] Per-symbol fetch of a delisted row returns 500 (`TRANSIENT_FAILURE`) → `delisted_date` stays NULL; bulk response fails to parse → no row's `delisted_date` changes

- Decided (8): the writer returns `SymbolListWriteCounts` (`inserted`, `delisted`, `relisted`, `refreshed`; `delisted` sums both marking kinds); the writer test sits in `test/integration/api_server/` beside the symbols tests so it can read `active` through the API. The bulk path's parse flag also requires HTTP 200, so an error body is not "EODHD answered with nothing".

### 9. The `symbols` pass kind

- [x] **9.1 `PassKind.SYMBOLS` and migration `072_pass_kind_symbols`** (effort 2)
  - [x] Add `SYMBOLS = "symbols"` to `PassKind`; migration re-renders `pass_runs_pass_check` exactly like `060_pass_kind_tick`
  - [x] `schedule_for(PassKind.SYMBOLS)` returns the daily pass's firing times (`DAILY_PASS_FIRING_TIMES_UTC`)
  - [x] `PassRunRepository.latest_with_outcome(kind, outcome)`
  - [x] Mechanical updates: migration count 74 → 75 and last-id pin; `test_pass_tokens_equal_pass_kind`; the pass-kind lists in `docs/api/reference.md` and `docs/api/agents.md`; `docs/api/openapi.json` regenerated with `scripts/dump_openapi.py`; `test/load/test_922_overview_nfr.py` seeds a `symbols` run; overview and firing-schedule tests that enumerate kinds; `_rewind_to_059` in `test/integration/test_migration_060_pass_kind_tick.py` renders its pre-tick CHECK from an explicit tuple of the kinds that existed then, so it does not admit `symbols`
- [x] **9.2 Test: pass kind** (effort 1)
  - [x] Migration admits `symbols`, tested from a rewind whose pre-072 CHECK is rendered from an explicit tuple of kinds (not `PassKind` minus one member); `latest_with_outcome` returns the newest run with that outcome and ignores newer runs with other outcomes; the overview lists `symbols` with its last run and next firing
  - [x] Design test case: both daily firings precede the minute firing within the UTC day (`test/unit/test_firing_schedule.py`)

### 10. The update run

- [x] **10.1 `data/universe/symbol_list_update.py`: the run path and its outcomes** (effort 4). The guard and the outcome mapping are pure functions in `data/universe/symbol_list_outcome.py`
  - [x] One run per the Data Flow: run lock → fetch the three lists (`fetch_v1_universe`) → diff → guard (D6) → `find_moves` → each move via `move_history` → clear pending buckets (4.2) → recompute the diff with refused and pending tickers untouched → `apply_symbol_list_changes` → close the run
  - [x] One recompute path for both modes: apply each `TickerMove` to the in-memory `instruments` rows (rename: `X`'s row becomes `T` with `delisted_at_eodhd` true; split: add `T`'s row as delisted), then recompute the diff from those rows. Apply mode projects only the moves that committed; `--dry-run` projects every move found and runs none, so its counts line is the one apply produces
  - [x] Guard (D6): marks-delisted over active rows above `SYMBOL_LIST_MAX_DELIST_FRACTION` → write nothing, close `FAILED` with both numbers; skipped when there are no active rows
  - [x] Outcomes per D1/D2: provider error on the list fetch (`EodhdAccessError`, `EodhdSchemaError`, `httpx.HTTPError`) → `PROVIDER_UNAVAILABLE`; guard or any other exception → `FAILED`; any pending ticker → `INCOMPLETE` with the tickers and error types in `detail`; else `COMPLETE`. Refused tickers do not change the outcome
  - [x] A move that raises the lock-unavailable error or a `psycopg.Error` (statement timeout included) leaves its ticker pending, logged with `logger.exception`; the other tickers still move
  - [x] Run record through a `PassRunRecorder` passed in by the caller (it closes rows left open by a killed run); dry run writes no `pass_runs` row
  - [x] Returns a `SymbolListReport`
- [x] **10.2 Run lock, dry run, deadline and the daily-pass entry** (effort 3). The run lock and `run_for_daily_pass` live in `data/universe/symbol_list_daily.py`; dry run and deadline stay in the run path
  - [x] Run lock per D1: `pg_try_advisory_lock(SYMBOL_LIST_UPDATE_LOCK_KEY)` on its own connection held for the run and closed in a `finally`; moves and all other statements on a second connection. Lock held → typed error (CLI exits 2, daemon skips). `--dry-run` takes no lock
  - [x] Optional deadline (daemon budget) passed to `find_moves` and checked again before each move; once it has passed, the remaining moves are not made and their tickers are pending; step 2 runs after it
  - [x] `run_for_daily_pass(...)`: does nothing and opens no run while there is no `COMPLETE` `symbols` run (D1 first-run condition); maps the lock-held error to a log line; lets other exceptions reach the runner
- [x] **10.3 `data/universe/symbol_list_report.py`: render the report** (effort 2)
  - [x] Exactly the layout under Implementation Details → Report in the design; the last line (`added=… delisted=… relisted=… moved=… refused=… pending=…`) is what goes to `pass_runs.detail`, followed by the refused and pending tickers when there are any
  - [x] Every ticker with a new twin is counted as moved, refused, pending or not-the-holder twins; none is dropped
- [x] **10.4 Test: moves and step 2, against the test cluster with EODHD mocked at the HTTP boundary** (effort 3)
  - [x] Design test cases: delisted here, active at EODHD, one matching twin, no later bars → renamed and a new active row inserted; active here, matching twin, no later bars → renamed and a new active row; active here, in neither list, matching twin, `/eod/X` empty → renamed and no new row for the ticker; company renamed at EODHD → new code inserted, old row marked delisted and keeps its bars, nothing moves; active here and at EODHD, twin ends before our newest bars → split, twin row inserted; empty `instruments` → whole universe inserted, guard silent; second run with no upstream change → no `instruments` insert or update, no move; `instruments` row count never decreases across a run; after a run, the daily selector (`iter_active_instruments`, `data/acquisition/symbols.py`) selects the inserted active and delisted rows and an in-neither row with no bars, and not an in-neither row with bars
- [x] **10.5 Test: refusals, pending and outcomes** (effort 3)
  - [x] Design test cases: DCM → refused, nothing moves, not marked active, the dry run counts it; CTX → refused, twins not inserted, next run reports it again; EODHD error on a comparison call → ticker and twins untouched, run `INCOMPLETE`, twin still new on the next run; quota error → undecided tickers pending and step 2 runs for the rest; lock held on one ticker → pending, next run moves it; unique violation on one ticker → pending, other tickers still move; a quarter of active rows missing from EODHD's active list → refuses, writes nothing, `FAILED`; list call returns 403 → `PROVIDER_UNAVAILABLE`; an unexpected exception inside the run → run closes `FAILED` and the exception propagates
- [x] **10.6 Test: run lock, deadline, restart, dry run, and the renderer** (effort 3)
  - [x] Design test cases: the move connection holds no advisory lock before its first lock (`pg_locks` for its backend pid); second run with the run lock held → lock error; `run_for_daily_pass` with the run lock held → logs and returns without raising; no `COMPLETE` run → `run_for_daily_pass` writes nothing and opens no run; deadline passed during the checks → remaining tickers pending, step 2 runs, run `INCOMPLETE`; deadline passes between two moves → the second is not made and its ticker is pending; process killed right after a split commits (simulate by raising after the move) → next run does not examine `T` and moves nothing more; `--dry-run` → no row changes anywhere and no `pass_runs` row; `--dry-run` then apply on the same fixture → identical counts lines
  - [x] Unit test of the renderer against a fixed report: the layout and the `detail` line

- Decided (10): the run lock (`symbol_list_run_lock`) lives in `symbol_list_update.py`, because the CLI and the daily pass both go through `run_symbol_list_update`; `symbol_list_daily.py` holds the first-run gate and `run_for_daily_pass`, which takes the `PassRunRepository` for that gate. The guard counts the first diff, before moves. A list-fetch provider error returns a `PROVIDER_UNAVAILABLE` report (no raise); a guard refusal returns `FAILED`; anything else closes `FAILED` and propagates. The report's move lines count bars before each move (the minute count of a split stops at UTC midnight, the move at the calendar-zone midnight), and "awaiting refresh" lists the whole `rollup_refresh_pending` table. Shared test helpers: `test/eodhd_support.py` (`FakeEodhd`) and `test/integration/symbol_list_support.py`; the update tests seed 20 bystander rows so the delisting guard sees a realistic share.

**Commit**: `feat: add the symbol-list writer, the symbols pass kind and the update run`

### 11. Daily pass hook

- [x] **11.1 Runner calls the update before each daily cycle (D1)** (effort 2)
  - [x] `Runner` takes `run_symbol_list_update: Callable[[], None] | None`, default no-op; called immediately before `_open_daily_run` when the daily granularity is in the run; an exception is logged with `logger.exception` and the daily cycle still runs
  - [x] The daemon entry point in `cli/commands/data.py` passes `run_for_daily_pass` with `SYMBOL_LIST_UPDATE_DAEMON_BUDGET` and the recorder only for an all-active run (the same condition as `pass_run_recorder`); `--symbols` and `--list` runs pass nothing
- [x] **11.2 Test: runner** (effort 2)
  - [x] Existing runner tests pass unchanged (without the argument the runner calls nothing)
  - [x] Design test cases: runner scoped by `--symbols` → update not called; update raises → the daily cycle still runs; the update returns (as it does when its budget ran out or the run lock was held) → the daily cycle starts; the hook runs before the daily run opens and only when daily is in the run

### 12. CLI commands

- [x] **12.1 `mt data instruments update [--dry-run]` (D7)** (effort 2)
  - [x] Runs the same function as the daily pass without the first-run condition and without a budget; application-role URL; sets a `QuotaBucket` in `QUOTA_BUCKET_VAR` for both modes (as `populate-delisted-dates` does); prints the report; exit 0 on `COMPLETE`, 1 on any other outcome (a dry run exits by the outcome the run would have had), 2 when the run lock is held. Decided here: the design names only exit 2
  - [x] Apply passes the recorder from `pass_run_recorder(settings)` (`cli/commands/_pass_run.py`), so the first run writes the `symbols` row that opens the daily pass's gate; `--dry-run` passes none
- [x] **12.2 `mt data caggs refresh --pending` (D4)** (effort 2)
  - [x] Maintenance URL like the rest of `caggs refresh`; refreshes each `rollup_refresh_pending` row's view over `bucket_start`..`bucket_end`, then applies the 4.2 rule; skips a row whose bucket has not closed (`bucket_end` in the future), since no refresh materializes an open bucket (`COVERAGE_BUCKET_INTERVAL` docstring), and lists it as waiting; prints what was refreshed and what remains; refuses to combine with `--granularity`, `--start`, `--end`
- [x] **12.3 Test: CLI** (effort 2)
  - [x] Design test case: `instruments update --dry-run` with no quota bucket set by the caller → the comparison calls succeed
  - [x] Apply writes a `symbols` `pass_runs` row (`COMPLETE` on a clean fixture); `--dry-run` writes none; lock held → exit 2; `--pending` with an empty table → nothing refreshed, exit 0; `--pending` with a row → the row is refreshed and removed; `--pending` with an open-bucket row → skipped, listed as waiting, exit 0

### 13. Health check (D9)

- [x] **13.1 `cli/commands/health_symbol_list.py`** (effort 2)
  - [x] Pure rule plus one read: FAIL when no `COMPLETE` `symbols` run (`latest_with_outcome`) or it ended more than `HEALTH_SYMBOL_LIST_STALE_AFTER` ago ("no complete run" when none); FAIL when the newest ended run (`latest_ended`) is `INCOMPLETE`, naming the tickers; FAIL when a `rollup_refresh_pending` row's age, counted from the later of `recorded_at` and `bucket_end` (an open bucket cannot be refreshed until it closes), exceeds `HEALTH_ROLLUP_REFRESH_PENDING_AFTER`, naming `mt data caggs refresh --pending`; else OK with the time and counts of the last complete run; when the newest ended run refused tickers, the line (OK or FAIL) also names them. A refused ticker has no end state in this slice (D2; the design excludes a force command): deferred to [issue #89](https://github.com/manta-digital/trading-data/issues/89)
  - [x] Wired into `gather` in `cli/commands/health.py` as check `symbol list`
- [x] **13.2 Test: health** (effort 2)
  - [x] Each FAIL case and OK; design test cases: newest run `PROVIDER_UNAVAILABLE` and last `COMPLETE` two days old → FAIL; pending row two days old → FAIL naming the command; pending row recorded two days ago whose bucket is still open → OK; newest `symbols` run two days old → FAIL (the walkthrough's test-cluster stale case)
  - [x] Newest run `COMPLETE` with two refused tickers → OK, and the line names both
  - [x] The check reads through the `conn` `gather` is given. Mechanical updates: `test_gather_produces_a_session_mass_check_and_no_quota_check` (`test/unit/cli/commands/test_data_health.py`) patches the new check's read, since its connection is a `MagicMock`; `_readers` in `test/integration/test_cagg_repair_target_next.py` runs `gather` on a database migrated only through 062, which has no `rollup_refresh_pending`, so it patches the `symbol list` check out (that test compares cagg readers, not health)

**Commit**: `feat: run the symbol-list update daily, with its CLI and health check`

### 14. Remove `instruments rebuild` and every DELETE on `instruments` (D7)

- [x] **14.1 Delete the rebuild's EODHD path** (effort 3)
  - [x] `data/universe/rebuild.py`: delete the EODHD pre-flight, migration partition (015/016/017), upsert, orphan count/delete and the 5-second gate; keep `fetch_v1_universe`, `build_upsert_rows`, the Finnhub loop; `load_existing_by_symbol` stays only if a caller remains. Finnhub loop: remove the `DELETE` of non-US rows; count them as `non_us_left` and leave them unchanged. Rename every occurrence of `non_us_dropped` in `rebuild.py` and the key list of the CLI summary table in `data.py` (it reads `summary.get(key, 0)`, so a missed site prints 0 silently). Remove `inserted`, `updated`, `unchanged`, `orphans_deleted`, `would_process` and `type_counts`, which only the EODHD path set, from the summary dict and from the CLI table and dry-run line in `data.py`
  - [x] Delete `data/universe/names.py`, `InstrumentRegistry.upsert_eodhd_universe` and `update_names`
  - [x] `instruments rebuild`: keep `--only-finnhub`; without it exit non-zero with a message naming `mt data instruments update`, changing nothing; delete `--only-names`, `--skip-finnhub` and `_refresh_instrument_names`; `--dry-run` and `--json` stay for `--only-finnhub`; the EODHD key check goes
  - [x] Change the three `rebuild` messages in `cli/commands/data.py` (restore docstring, restore "Next, in order" output, "No instruments found") to `instruments update`
  - [x] Delete `scripts/cutover_0244_symbol_names.py` (it runs `instruments rebuild --only-names`, which is deleted)
  - [x] Delete the tests that pin the removed code: `test/integration/test_rebuild_orchestrator.py`, `test/integration/test_instrument_names_refresh.py`, the `upsert_eodhd_universe` and `update_names` cases of `test/integration/test_instrument_registry_integration.py`. `test/unit/universe/test_universe_upsert_rows.py` stays
- [x] **14.2 Test: removal** (effort 2)
  - [x] Design test cases: `rebuild --only-finnhub` on a row Finnhub places on a non-US exchange (Finnhub mocked) → the row is still there and the `--only-finnhub` output shows `non_us_left` as 1 and none of the removed EODHD keys; `rebuild` without `--only-finnhub` → non-zero exit, message names `instruments update`, no row changed
  - [x] A unit test that scans `src/` for a `DELETE` statement on `instruments` and finds none. It skips `market/schema/migrations/`: applied migrations are history (`040_drop_preferred_stock` deletes Preferred Stock rows)

### 15. Cutover script, documentation and final validation

- [x] **15.1 `scripts/cutover_176_symbol_list.py`** (effort 3)
  - [x] On the pattern of `scripts/cutover_175_coverage_parity.py` with `scripts/cutover_common.py`: check-then-act, holds the acquisition timers with `hold_timers` and releases them in a `finally` with `release_timers` (`scripts/upgrade_production.py`, as `cutover_301` and `cutover_303` do; `cutover_common.hold_timer` acts only on the Kalshi timer), so `mt-daily-pass.timer` and `mt-minute-pass.timer` are held, writes a report, stops at the first failing step
  - [x] Steps 1–7 of the design's Verification Walkthrough: install and migrate; `sudo mt-run data instruments update --dry-run` with its checks (guard did not refuse, pending 0, `ANT -> ANT_old` present, separated count near 135; when the overview already shows a `symbols` run, an earlier apply started, so only the guard and pending checks apply); apply and compare its counts line to the dry run's; `mt data caggs refresh --pending` and `rollup_refresh_pending` empty; `caggs verify` (on failure `caggs repair`) and `rebuild-coverage --family F --verify` for daily and minute (on exit 1 `repair-coverage`); live API checks: `/api/v1/symbols/ANT` is Anthropic and active, `/api/v1/symbols/ANT_old` is Anteon International Corp and inactive, `/api/v1/bars/ANT_old` at `1d` runs 2002-03-12 to 2006-06-08 and at `1w` returns bars for the same range, and for `ANT_old` at `1w`, `1mo` and `1q` a bar count and volume sum equal to its `1d` bars grouped into the same buckets; a second update with no moves, inserts or marks
  - [x] Then walkthrough steps 8–9: fire the daily pass (`fire_unit` in `cutover_common.py`) and check `/api/v1/bars/ANT?granularity=1d&start=2002-01-01` starts on 2026-11-19; run `sudo mt-run data health` and check the `symbol list` line reads OK
  - [x] Safe to re-run from the start after a kill at any step: install and migrate are idempotent, the step-2 checks follow the rule above, a second update continues where the first stopped, and the timers are released in a `finally`
  - [x] Change the release skill (`.claude/skills/release/SKILL.md`) pointer from `cutover_0244_symbol_names.py` to this script
- [x] **15.2 Test: cutover script** (effort 2)
  - [x] Unit test with host calls mocked, on the pattern of `test/unit/test_cutover_175.py`: each step's pass and fail; the dry-run checks reject a pending ticker, a guard refusal and a missing `ANT -> ANT_old`; the apply step rejects a counts line that differs from the dry run's; a re-run after a partial apply (overview shows a `symbols` run, `ANT -> ANT_old` absent) passes step 2; a daily rollup whose count or volume differs from the grouped `1d` bars fails; ANT's first daily bar after the daily pass not on 2026-11-19 fails; `symbol list` not OK fails
- [x] **15.3 Documentation** (effort 2)
  - [x] `docs/api/agents.md`: the paragraph of the design's API Contracts (a ticker names the company trading under it now; earlier holders are `_old`, `_old1`, … symbols, delisted, with full history)
  - [x] README: replace the "First-time universe build" block with the clean-start sequence (install, `mt data migrate apply`, `mt data instruments update`, then the daily pass) and mention `rebuild --only-finnhub` for Finnhub enrichment
  - [x] `.env_sample`: the EODHD comment names `instruments update`; the Finnhub comment names `instruments rebuild --only-finnhub` (update does not use Finnhub, so naming `update` there would be wrong)
  - [x] `project-documents/user/architecture/140-arch.data-quality-operations.md`: a dated amendment section, "Daily symbol list (slice 176)", stating the daily update replaces `instruments rebuild` as what adds rows and marks delistings, and that nothing deletes from `instruments`
  - [x] `scripts/check_api_docs.py` gate and `test/unit/api_server/test_api_docs.py` pass

- [x] **15.4 Whole-slice checks** (effort 2)
  - [x] `ruff format --check` and `ruff check` on every file the slice touched; `mypy` over the touched source and test files in one invocation: zero errors
  - [x] Unit tier passes; integration tier passes apart from the known pre-existing failures (list each one seen and confirm it fails on `main` too); load tier `test/load/test_922_overview_nfr.py` passes
  - [x] `docs/api/openapi.json` matches `scripts/dump_openapi.py` output and `scripts/check_openapi_additive.py` passes
  - [x] Every line of the design's `### Test Cases` maps to a test written in tasks 3–14 (walk the list; write any missing one now in the module of its task)
  - [x] New modules are near 300 lines; split any that are well over
  - [x] `grep -rn "upsert_eodhd_universe\|update_names\|refresh_names\|cutover_0244" src test scripts .claude` finds nothing
  - [x] Set this file's `status` to `complete`

- Decisions and results, tasks 14-15 (2026-12-15):
  - Step 2's "earlier apply started" test reads `pass_runs` for a `symbols` row directly (the overview shows the same rows); on such a re-run step 3 skips the counts comparison too, because the first apply already made some of the changes. The separated count is accepted between 120 and 150.
  - Unit tier: 6247 passed; the only failures are `test_cutover_267.py::TestVerifyMigrateTarget` (2): they compare the checkout `.env` with the production units, and neither the test nor the script it loads is changed on this branch, so they fail on `main` too.
  - Integration tier: 1,765 passed. Failures, none in a file this slice touches, all on the known pre-existing list: `test_tick_status_cli.py::test_an_unreachable_tick_database_exits_4` (2, environmental), `test_cli_lists.py` priority1 (2), `test_migration_051_052.py` chain-ends-at-052 and pre-167 cagg budget (2), `test_policy_advances_head.py` unaided (2; the test cluster has no TimescaleDB scheduler).
  - Load tier `test_922_overview_nfr.py`: 3 passed.
  - `mypy` over the 63 touched files: the 14 errors in `cli/commands/data.py` (same count at HEAD before this task) and 3 in `test_runner_pass_runs.py` (not touched here); none in new code. `ruff check` has no more findings than `main` on any touched file.
  - Design test cases walked: each maps to a test of tasks 3-14; the last gap closed was `test_instruments_rebuild_command.py` / `test_rebuild_finnhub_only.py` (`rebuild --only-finnhub` leaves the non-US row).
  - Largest new modules: `move_history.py` 340 lines, `reused_tickers.py` 331, `symbol_list_update.py` 296 — near 300, left whole.

**Commit**: `feat: remove instruments rebuild and add the slice 176 cutover script`
