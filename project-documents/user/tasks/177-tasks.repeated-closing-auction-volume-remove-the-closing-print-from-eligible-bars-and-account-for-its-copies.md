---
docType: tasks
slice: repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies
project: trading-data
lld: user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md
dependencies:
- 171
- 172
- 173
- 174
- 193
projectState: v0.31.0 released; slice 176 cut over; the closing print is flagged by
  193 but served by prints=eligible on most days (issue 88); architecture 140 already
  amended for this slice (commit edb5346f)
dateCreated: 20261215
dateUpdated: 20261215
status: not_started
turns: 38
promptTokens: 3883848
cachedTokens: 3730816
cacheWriteTokens: 152954
completionTokens: 35164
durationSeconds: 307.9
costUsd: 2.673892
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 2.6738916000000006
    completionTokens: 35164
---

## Context Summary

- Working on slice 177, [issue #88](https://github.com/manta-digital/trading-data/issues/88): the bar stamped at a session's extended close (the closing print, `closing_print: true` since 193) repeats the closing auction's volume. This slice makes it never tape-eligible.
- Delivers: a calendar rule in the marking routine (`OffTape.ALL` on every print), `mt data off-tape mark-closing-prints` (re-mark stored history), `mt data caggs refresh-closing-prints` (refresh the one bucket per session that holds the print, in each of the four minute rollups), health changes (`off-tape share` stops counting prints; new rows `off-tape closing print` and `rollup jobs`), `scripts/cutover_177_closing_print.py`, and the documents.
- The design's decisions are named by title below ("The rule is the calendar's…"); read each in the slice design before its task. Each line of the design's `### Test Cases` is assigned to one test task below.
- No migration, no route or field change. The production run (the cutover and the Verification Walkthrough) is the release's deploy step in Phase 7, not a task here; each task below proves its own part on throwaway databases.
- Target branch: `main` (`git.integration_branch` is unset). Slice branch: `177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies`.
- Next planned work: issue #52.

### Working notes for every task

- **Work in a clone**, not the `trading-data` checkout: production cron runs from that checkout.
- **Existing tests rule.** Mechanical updates (a changed signature, a moved or renamed name, a pinned set, count or text) are made in the task that makes the change. A test may change what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. Tests named below are examples, not complete lists.
- **Test database.** Run DB tiers through `scripts/run_tests.py <tier>`, which passes only allowlisted variables (`MT_TIMESCALE_TEST_URL`) and strips the production URLs. Never source `.env` wholesale. The test cluster has no TimescaleDB scheduler: tests call refresh and compression directly.
- **Checks before each commit.** `ruff format` and `ruff check` on the touched files only (never a directory; check `git diff` for swept lines), `mypy` over the touched source and test files in one invocation, and the touched area's tests. A failure counts as pre-existing only when it also fails on `main`; re-run a failure in isolation before investigating.
- **No literals for the rule.** Extended-close stamps come from `trading_sessions`; no time of day (20:00, 17:00) and no literal 15 appear in code (`OffTape.ALL`). No date literal for 2020-01-02: the range is the calendars' held sessions.
- **New files** stay near 300 lines. `cli/commands/data.py` is ~4,230 lines: command bodies go in new modules, with thin registrations there.
- **Never run a script to check its imports** (`--help` on a cutover script runs it). Use `python -c "import ..."` or the unit tests.

## Tasks

### 1. Test infrastructure: the early-close fixture

- [ ] **1.1 Cut the 2025-11-28 early-close days from production** (effort 2)
  - [ ] Add `("IONQ", "2025-11-28")`, `("BLDR", "2025-11-28")` and `("SPY", "2025-11-28")` to `FIXTURES` in `scripts/cut_off_tape_fixtures.py` (read-only, developer-run, `--db-url` the production URL as for 171)
  - [ ] Run it. The three new CSVs land in `test/fixtures/off_tape/`; each holds a bar stamped 22:00 UTC (17:00 ET). If a rerun changes an existing fixture file, restore it with `git checkout` and keep only the new files
  - [ ] Add the three rows to `test/fixtures/off_tape/README.md` (why: the early close of "NYSE stocks on early closes are treated the same"), and note there that `SPY_2026-01-07.csv` (print at 01:00 UTC, winter) and `SPY_2026-09-08.csv` (print at 00:00 UTC, summer) are the slice's regular-day fixtures
  - [ ] Success: `git status` shows three new CSVs and the README change only

Without read access to the production URL, write `BLOCKED:` under this task and continue with the tasks that do not depend on it: only 3.4's early-close case and 7.5 need production rows.

**Commit**: `test: add the 2025-11-28 early-close fixtures`

### 2. The print definition in two forms

- [ ] **2.1 Python form in `market/closing_print.py`** (effort 2)
  - [ ] One public function gives the extended closes of one calendar in a date range: sessions up to the calendar's `holidays_seeded_through` only; empty for a calendar without extended hours; `MissingExtendedBoundsError` for a held session with a `NULL` extended close on a calendar with extended hours (the caller passes the label the message names, with the session date: 193's flag passes the symbol, so the existing match on `AAA.*2026-01-14` in `test/integration/test_closing_print.py` still holds; the sweep passes the calendar id)
  - [ ] Move 193's flag onto it: `_marks_from_calendar` / `_extended_closes` call the new function; `with_closing_print` output is unchanged, except that a `NULL` extended close past the holiday bound no longer raises (the design's shared holiday bound)
- [ ] **2.2 Bulk SQL form in `market/closing_print.py`** (effort 3)
  - [ ] One fragment (a function returning `psycopg.sql.Composable`) that limits rows of a table alias to prints: the symbol's instrument → `trading_calendars` → `trading_sessions` with `extended_close_utc` equal to the given time column (`time` for `minute_ohlcv`, `time_bucket` for a rollup) and `session_date <= holidays_seeded_through`. Written as a semi-join (`EXISTS`), so a symbol with several instrument rows on one calendar counts once
  - [ ] One guard function: a single query for sessions in a time range, up to each calendar's `holidays_seeded_through`, with a `NULL` extended close on a calendar with extended hours; raises `MissingExtendedBoundsError` naming the first. Every bulk caller (tasks 5, 6, 7, 8) calls it before reading or writing
  - [ ] The guard and every query in the new modules of tasks 6 and 7 open their cursor with an explicit `row_factory`, as `list_chunks` does, so they work on tuple-row and dict-row connections alike
- [ ] **2.3 Tests: the two forms** (effort 3)
  - [ ] Integration, migrated throwaway database with the real NYSE and NASDAQ sessions and instrument rows inserted as `test/integration/test_closing_print.py` does
  - [ ] Design test cases: the two forms over one fixture (regular day, early close, session past the holiday bound) → the same set of stamps; session past the calendar's known holidays → not a print in both forms; session with a `NULL` extended close on a calendar with extended hours → both forms raise `MissingExtendedBoundsError`
  - [ ] Unit, in `test/unit/market/test_closing_print.py`: the 2.1 function with its session and calendar reads patched (a session past the holiday bound is left out; a `NULL` close raises naming the label; a calendar without extended hours gives none); the 2.2 fragment renders for `time` and for `time_bucket`
  - [ ] The guard on a dict-row connection gives the same result as on a tuple-row one
  - [ ] Existing `test/unit/market/test_closing_print.py` and `test/integration/test_closing_print.py` pass unchanged in what they assert

**Commit**: `feat: give the closing print a per-calendar and a bulk definition`

### 3. The rule in the marking routine

- [ ] **3.1 `apply_closing_prints` in `data/quality/off_tape_store.py`** (effort 2)
  - [ ] Pure: given a frame of `time` and `mask` and a set of extended-close stamps, sets `mask` to `OffTape.ALL` on rows stamped at one of them; other rows untouched. The detector still sees the print (it runs first, unchanged)
  - [ ] Import from `market.closing_print`; confirm with `python -c "import manta_trading.market.timescale_minute_db"` that no import cycle appears. If one does, import inside the function with a comment saying why
- [ ] **3.2 `mark_days` applies the rule** (effort 2)
  - [ ] Once per call, and only when a read returned bars: `symbol_calendar_or_none` for the symbol (two calendars → its `ValueError`, which names the symbol, fails the write), then the 2.1 closes for the ET days read, then `apply_closing_prints` after `mark_symbol_days`, before the changed-row filter. No calendar → detector masks only
  - [ ] Mechanical, if they still fail: the `MagicMock`-connection insert tests `test_insert_filters_bad_bars_keeps_good` (`test/unit/data/acquisition/daemon/test_minute.py`) and `test_write_success` (`test/unit/testtimescaleminutedatadb.py`) patch `mark_inserted` or give the mock an empty calendar read
  - [ ] Both insert paths (`market/timescale_minute_db.py`, `data/acquisition/daemon/minute.py`) reach it through `mark_inserted`; no change there
- [ ] **3.3 The sweep's `chunk_masks` applies the rule** (effort 2)
  - [ ] One query maps the chunk's symbols to calendars (a symbol with two calendars raises naming it); the 2.1 closes are read once per calendar per chunk; `apply_closing_prints` runs per symbol frame after the detector
- [ ] **3.4 Tests: the rule** (effort 3)
  - [ ] Unit: `apply_closing_prints` on hand frames (mask 0 → `OffTape.ALL`; mask 5 → `OffTape.ALL`; no stamp matches → unchanged)
  - [ ] Integration, with instrument rows for the fixture symbols on `NYSE`. Design test cases: regular winter day, ETF print at 01:00 UTC, detector mask 0 → `OffTape.ALL` (`SPY_2026-01-07`); print the detector already marked partly (mask 5) → `OffTape.ALL`; early close, NYSE stock, bar at 17:00 ET → `OffTape.ALL` and the same symbol's 17:00 ET bar on a regular day → the detector's mask (task 1 fixtures); symbol with no bar at the extended close → nothing written, no error; symbol with no calendar, or on a calendar without extended hours → the detector's mask; bar at 20:00 ET before 2020-01-02 → the detector's mask; symbol whose instruments name two calendars → the write fails with an error naming the symbol; session with a `NULL` extended close → the insert fails with `MissingExtendedBoundsError`; insert of only the print into a day already marked → the print is marked, and only rows whose mask changes are written; re-insert of a day whose print is already `OffTape.ALL` → no row written for the print; the 171 sweep over a chunk with a `NULL` print → `OffTape.ALL`
  - [ ] Functional requirement 6: a minute bar inserted at an extended close is marked in the insert's transaction, by both insert paths (`PATHS` in `test_off_tape_marking.py`)
  - [ ] Existing `test/integration/api_server/test_closing_print_route.py`: seed the print as `OffTape.ALL` (as stored after this slice). It is absent from the default `1m` read; `closing_print: true` at 01:00 under `prints=all`; the `1h` read has no bar at 01:00; the default `5m`, `15m` and `4h` reads return no bar with `closing_print: true` (functional requirement 2). These reverse what the tests pin (same decision); note each under this task

**Commit**: `feat: mark the closing print off-tape on insert and in the sweep`

### 4. Job control and locks for the rollups

- [ ] **4.1 Constants and job control** (effort 2)
  - [ ] `CLOSING_PRINT_REFRESH_LOCK_KEYS` in `constants.py`: one advisory key per minute rollup view (`GRANULARITY_SOURCE` of each `MINUTE_CAGG_GRANULARITIES` entry), `177_000_001`–`177_000_004`; docstring lists the keys it is clear of (`175_000_001/2`, `176_000_001`, `220_000_001/2`, `262_000_001`)
  - [ ] `paused_coverage_jobs` (`market/maintenance/coverage_jobs.py`) takes the procedures to pause; default both (`PROC_REFRESH`, `PROC_COLUMNSTORE`), so existing callers are unchanged. Resume and read-back cover only the paused jobs
  - [ ] `coverage_job_state` takes the lock key to test; default the coverage repair key for the view, so `health_coverage.py` is unchanged
  - [ ] A try-lock context manager for a rollup's refresh lock, sharing one helper with `coverage_repair_lock` (no second copy of the try/unlock code); refusal raises a `PreflightError` subclass naming the view and the command
  - [ ] `cagg_repair.preflight` also refuses while the rollup's closing-print lock is held (tested through the same helper), so `caggs repair` and `refresh-closing-prints` never run on one rollup together
  - [ ] Rename `cagg_repair._REQUIRED_HEADROOM_GB` to a public name and update every reference (`grep -rn _REQUIRED_HEADROOM_GB src test scripts`); the value is unchanged
- [ ] **4.2 Tests: job control** (effort 1)
  - [ ] In `test/integration/test_coverage_jobs.py`: pausing only `PROC_COLUMNSTORE` leaves the refresh job scheduled and resumes the columnstore job on exit, including after the block raises; `coverage_job_state` with a rollup lock key reports the lock held while the context manager holds it; `cagg_repair.preflight` refuses while that lock is held
  - [ ] Existing coverage job and health coverage tests pass unchanged

**Commit**: `refactor: let coverage job control pause chosen procedures under any lock`

### 5. Health

- [ ] **5.1 Counts and the `off-tape closing print` row (`cli/commands/health_off_tape.py`)** (effort 3)
  - [ ] `fetch_off_tape_counts`: calls the 2.2 guard for the judged ET day, reads the day's distinct extended closes from `trading_sessions`, then counts in one statement: `bars`, `unevaluated`, `marked` (non-zero masks, leaving out bars stamped at one of those closes) and new field `unmarked_prints` (the 2.2 fragment: prints on that day whose mask `IS DISTINCT FROM` `OffTape.ALL`)
  - [ ] `check_closing_print`: fails when `unmarked_prints` is non-zero, with the count and "an insert path skipped the rule"; fails with the shared no-session reason when there is no judged session. `gather_off_tape` returns three rows
  - [ ] `check_share` unchanged in code and bounds (it reads the new `marked`)
  - Decided: a `MissingExtendedBoundsError` from the fetch fails all three off-tape rows (`off-tape unevaluated`, `off-tape share`, `off-tape closing print`) with its message, caught by type in `gather_off_tape` with a comment, so the rest of `mt data health` still prints. The design is updated in 9.2
- [ ] **5.2 The `rollup jobs` row (new `cli/commands/health_rollup_jobs.py`)** (effort 2)
  - [ ] For each minute rollup view, `coverage_job_state` with its `CLOSING_PRINT_REFRESH_LOCK_KEYS` key. The row fails when the columnstore job is unscheduled, the refresh job is scheduled and the lock is not held: that is the pause a killed `refresh-closing-prints` leaves, and the detail names the job and the command (rerunning it resumes the job). Columnstore unscheduled with the lock held passes as in progress. Both jobs unscheduled is an operator's `caggs repair` pause, which this command never makes; the row passes and says so
  - Decided: the row judges only the pause this command makes (design "Rollups are refreshed one print bucket at a time": it pauses only the columnstore job). The design is updated in 9.2
  - [ ] Wired into `health.gather` with a lazy import, as the other split modules are
- [ ] **5.3 Tests: health** (effort 2)
  - [ ] Unit (pure verdicts). Design test cases: `off-tape closing print` with one unmarked print → fails with the count 1; `rollup jobs` with a rollup's columnstore job unscheduled, its refresh job scheduled and no lock held → fails naming the job; with the lock held → passes as in progress; with both jobs unscheduled → passes as an operator pause
  - [ ] Integration (throwaway database). Design test cases: `off-tape share` on a day with 4,000 prints and no detector mark → fails below the floor (prints seeded as `OffTape.ALL` on instruments with the NYSE calendar); a session with a `NULL` extended close → the fetch raises `MissingExtendedBoundsError` and `gather_off_tape` fails all three off-tape rows with its message
  - [ ] Existing `test_health_off_tape.py` and `test_data_health.py`: `OffTapeCounts` carries `unmarked_prints`; no judged session → all three off-tape rows fail; the fetch test's mocked row has the new column; the row-name set at `test_data_health.py` includes the two new rows (mechanical)

**Commit**: `feat: add closing-print and rollup-job health rows; drop prints from the share`

### 6. The re-mark

- [ ] **6.1 The chunk transaction takes its write step (`market/maintenance/off_tape_sweep.py`)** (effort 2)
  - [ ] `sweep_chunk`'s shell (timeouts, `LOCK`, checksum, decompress, write, checksum, compress) takes the write step as a parameter; the sweep passes its mask computation and `write_masks`. The step returns rows written and rows marked for the log line
  - [ ] Pending selection and the newest-chunk hold-back during a minute pass take the pending test as a parameter, so `plan` serves both commands
  - [ ] The pass loop (`_attempt` and `run_sweep`'s skip, single retry and stop) takes the chunk step too, so the re-mark runs through the same loop and none of it is copied
  - [ ] Mechanical: `scripts/measure_off_tape_sweep_chunk.py` and `test/unit/market/test_off_tape_sweep_locks.py` call the new signature; the sweep's behavior and tests are otherwise unchanged
- [ ] **6.2 `market/maintenance/closing_print_remark.py`** (effort 3)
  - [ ] Pending: a chunk holding a print (2.2 fragment, bounded to the chunk's range) whose mask `IS DISTINCT FROM` `OffTape.ALL`; `NULL` counts as pending
  - [ ] Write step: one `UPDATE minute_ohlcv SET off_tape = OffTape.ALL` over the chunk's range through the 2.2 fragment, where the mask differs. No detector run, no context chunks (the update touches only the chunk's rows)
  - [ ] Before any chunk: the 2.2 guard over the pending range. Then the 6.1 pass loop, which gives the design's failure table: locked or deadlocked chunk skipped and retried once after the others, still locked → listed; checksum mismatch → stop; any other error → rolled back, logged with `logger.exception`, re-raised. Needs an autocommit connection (raise `ValueError` otherwise, as `run_sweep` does); its reads set their row factory (2.2)
  - [ ] Dry run: chunks pending (compressed/uncompressed), prints to mark, chunks held back
- [ ] **6.3 `mt data off-tape mark-closing-prints [--dry-run] --maintenance-url-env NAME`** (effort 1)
  - [ ] In `cli/commands/off_tape.py`, sharing `_url_from_env` and `_connect`; output `marked N chunk(s)`, and the dry run ends `N to mark`; exit codes as `sweep` (1 still locked or checksum stop, 2 bad variable); module docstring lists the command
- [ ] **6.4 Tests: the re-mark** (effort 3)
  - [ ] Integration (throwaway database, compressed and uncompressed chunks). Design test cases: re-mark of a compressed chunk → compressed afterwards and the raw checksum unchanged; a chunk whose only unmarked print is `NULL` → pending and the print becomes `OffTape.ALL`; run twice → the second run writes nothing; chunk locked → skipped, retried once, reported if still locked; session with a `NULL` extended close → `MissingExtendedBoundsError` before any chunk is touched
  - [ ] Functional requirement 1 on the test data: after the run, the design's walkthrough step 3 query returns 0
  - [ ] Unit, `test_off_tape_cli.py`: the new command's dry-run output and exit codes

**Commit**: `feat: add mt data off-tape mark-closing-prints`

### 7. The rollup refresh

- [ ] **7.1 `market/maintenance/closing_print_rollups.py`: plan, refusals, dry run** (effort 3)
  - [ ] Plan per rollup: the print buckets, computed in SQL with the rollup's own `time_bucket` width (`MINUTE_CAGG_BUCKET_WIDTH`) over the held sessions' extended closes, grouped by the stored chunk of the rollup's materialization hypertable that holds each (resolved by view name, as `cagg_repair._compress_window` does). A bucket in no stored chunk is refreshed without decompress
  - [ ] Refusals before any write: the 2.2 guard; unmarked prints anywhere in range (2.2 fragment) → refuse naming the count; the rollup's lock held (4.1); the rollup's refresh-policy job unscheduled → refuse naming it (an operator's `caggs repair` pause: this command never pauses that job, and resuming it would end the repair's pause); `assume_headroom_gb` missing or below the 4.1 headroom value
  - [ ] The check, one function used by 7.2, 7.4 and 8.1 check 3, over the planned print buckets (not over rows stamped at a close, which would miss the `4h` buckets of winter days and early closes): a bucket starting at the extended close has a `NULL` `close`; a bucket holding the print beside other minutes has the volume of the eligible `1m` bars it covers. Returns the failing buckets
  - [ ] Dry run: per rollup, sessions and stored chunks; no lock, no pause, no write
- [ ] **7.2 The refresh loop** (effort 3)
  - [ ] Session settings: `lock_timeout` `OFF_TAPE_SWEEP_LOCK_TIMEOUT`, `statement_timeout` `OFF_TAPE_SWEEP_STATEMENT_TIMEOUT` (session-level). Needs an autocommit connection (raise `ValueError` otherwise)
  - [ ] Under the lock and `paused_coverage_jobs(..., procs=(PROC_COLUMNSTORE,))` (refresh policy keeps running), printing each job it pauses and resumes with its job id and proc name: per stored chunk, decompress if compressed, `CALL refresh_continuous_aggregate` over each print bucket, then the 7.1 check on the chunk's buckets (any failure → stop naming the rollup and chunk), then compress
  - [ ] Any error stops the run naming rollup, stored chunk and bucket; logged with `logger.exception` and re-raised; the job is resumed by the context manager. A rerun compresses a chunk left decompressed (compress with `if_not_compressed`)
  - [ ] Reruns: every run repeats each stored chunk's decompress, refresh calls and compress; a refresh of a bucket with no recorded change does nothing in TimescaleDB, so no bucket is rebuilt twice (design "State Management")
- [ ] **7.3 `mt data caggs refresh-closing-prints [--granularity 5m|15m|1h|4h] [--dry-run] [--assume-headroom-gb N]`** (effort 2)
  - [ ] Thin registration in `cli/commands/data.py` on `caggs_app`; body in a new `cli/commands/closing_print_caggs.py`. URL from `_get_maintenance_url` (`MT_TIMESCALE_MAINTENANCE_URL`) for the run and the dry run alike. No `--granularity` → the four rollups, `4h` first, then `1h`, `15m`, `5m`; a non-minute granularity is refused
  - [ ] Exit 0 done; 1 refused or failed, with the reason on stderr
- [ ] **7.4 Tests: the rollup refresh** (effort 4)
  - [ ] Integration on a throwaway database with all four rollups refreshed and their stored chunks compressed. Design test cases: before the re-mark has run → refuses naming the count of unmarked prints; print alone in a `1h` bucket → the row has `minute_count` 1 and `NULL` prices and volume; winter `4h` bucket of 61 minutes → `minute_count` 61, volume the sum of the other 60; a print bucket that still has a price after its refresh (patched refresh) → stops naming rollup and chunk; raises after decompress → the columnstore job is scheduled again, and the rerun leaves the stored chunk compressed; another session holds the rollup's lock → refuses; the head refreshed from a second connection at the same time → both finish and the bucket values are right; a session with a `NULL` extended close → `MissingExtendedBoundsError` before any write
  - [ ] Also: the refresh job unscheduled → refuses naming it, and leaves it unscheduled; a winter and an early-close `4h` bucket whose refresh is skipped (patched) → the 7.1 check reports it; the output names each paused and resumed job
  - [ ] Functional requirements 4 and 5 on the test data: the 7.1 check reports no failing bucket in any of the four rollups, winter and early-close `4h` buckets included
  - [ ] `minute_count` in every rollup and the coverage view is unchanged by the refresh
  - [ ] Unit: the CLI's argument handling (granularity order, refusal of `1d`, `--dry-run` writes nothing)

**Commit**: `feat: add mt data caggs refresh-closing-prints`

- [ ] **7.5 Time it on a production-sized stored chunk** (effort 3)
  - [ ] New `scripts/measure_closing_print_refresh.py`, on the pattern of `scripts/measure_off_tape_sweep_chunk.py`: copies one 70-day range (`MINUTE_CAGG_CHUNK_INTERVAL`) of `minute_ohlcv` and the matching `instruments` rows from production read-only into a throwaway database it creates on the test cluster (dropped on exit), refreshes the four rollups over the range, compresses the minute and rollup chunks, runs the re-mark, then times `refresh-closing-prints` per rollup while a second connection refreshes the head. If 70 days do not fit on the test cluster, use the largest range that does and record it
  - [ ] Record in `user/notes/177-closing-print-refresh-measurement.md` (with frontmatter): range, rows, seconds per bucket and per stored chunk for each rollup, re-mark seconds per chunk, projection for about 37 stored chunks per rollup and about 390 minute chunks
  - [ ] Success: the note exists and each rollup's refresh finished with the 7.1 check passing

If a one-bucket refresh cannot run on the test cluster, write `BLOCKED:` under this task with the measurement and stop: the design's mitigation makes that a change of scope. Without read access to the production URL, write `BLOCKED:` under this task; task 8 does not depend on the measurement and continues.

**Commit**: `chore: add the closing-print refresh measurement and its note`

### 8. Cutover script

- [ ] **8.1 `scripts/cutover_177_checks.py`** (effort 3)
  - [ ] Pure judgements and their SQL, on the 176 pattern (`cutover_176_checks.py`), each raising a `CheckFailed` naming what failed:
    1. calendar check: per session date, bars at the extended close that are not single-price; a date where more than half are not names a wrong early close
    2. no symbol has two calendars; no instrument holding minute bars lacks a calendar
    3. walkthrough step 3 (minute marks, through the 2.2 fragment) and step 4 (each of the four rollups, through the 7.1 check), per year from the first held session, after the 2.2 guard
    4. walkthrough step 6, judged on bars the script reads from the API: a `4h` bar's volume equals the sum of the eligible `1m` bars in its four hours (SPY at 2026-12-04T00:00Z and 2025-11-28T20:00Z)
- [ ] **8.2 `scripts/cutover_177_closing_print.py`** (effort 3)
  - [ ] Usage `uv run python scripts/cutover_177_closing_print.py vX.Y.Z` from the dev checkout root; `cutover_common` (`preflight`, `install`, `verify_same_database`, `restart_serve_if_active`, `wait_for_serve`, `say`, `Step`, `start_log`). Each maintenance command runs as an unprivileged `uv run mt data …` child with `MT_TIMESCALE_MAINTENANCE_URL` (from the checkout's `.env`) set in the child's environment only: `mark-closing-prints` names it with `--maintenance-url-env`, and `refresh-closing-prints` reads it through `_get_maintenance_url` (7.3). The one child-runner helper takes the whole `mt data` argument list; the 172, 173 and 175 `_mt` copies are fixed to `mt data caggs` and stay as they are
  - [ ] Steps, each printing `step: <name>` and stopping at the first failure:
    1. calendar check (8.1 check 1), before the install
    2. install: `verify_same_database`, then install unless the installed commit is the release's (176 `step_install`), `restart_serve_if_active`, `wait_for_serve`; then wait for a `mt-minute-pass.service` run that started before the install to end, so no insert runs the old routine during the re-mark
    3. checks: 8.1 check 2; `off-tape unevaluated` passes in `mt-run data health` output; both commands' dry runs, counts recorded
    4. re-mark: `mark-closing-prints`
    5. rollups: `caggs refresh-closing-prints` for `4h`, `1h`, `15m`, `5m`, with `--assume-headroom-gb` from `headroom_gb` in `cutover_172_build.py` (imported as the 172 script does; it finds the data directory through `pg_lsclusters`)
    6. verify: 8.1 checks 3 and 4; walkthrough step 5 through the API (`prints=all` has the SPY 2026-12-03 print; the default read has none at `1m`, `5m`, `15m`, `1h`, `4h`); walkthrough step 7 health rows (`off-tape closing print`, `off-tape share`, `rollup jobs`, `value parity`) pass; step 8 `caggs verify` and `caggs rebuild-coverage --family minute --verify` exit 0
    7. report: `user/notes/<date>-<time>-177-cutover.md` with counts, start and end times, each paused and resumed job from the command output, the note that `GROWTH-ANOMALY` on `growth_wal` (and likely `growth_db_size`) is expected over those times, and PASS or FAIL
  - [ ] Safe to rerun from the start: install skips; the re-mark skips finished chunks; the rollup refresh repeats each stored chunk's decompress and compress but rebuilds no bucket twice (7.2); every other step is read-only. Acquisition timers are not held
- [ ] **8.3 Test: the cutover script** (effort 2)
  - [ ] New `test/unit/test_cutover_177.py` on the `test_cutover_176.py` pattern, host calls mocked. Design test case: calendar check, a date where most bars at the extended close span several prices → stops and names the date, and the install is never called
  - [ ] Also: a failing step stops the run and the report says FAIL naming it; a rerun with the commit installed skips the install; the child environment gets the maintenance URL and the parent's does not change; each 8.1 judgement passes and fails on hand rows
  - [ ] Importing the script (as the test does) runs nothing

**Commit**: `feat: add the slice 177 closing-print cutover script`

### 9. Documents

- [ ] **9.1 API documents** (effort 2)
  - [ ] Replace every "not established" about the print's volume with the finding: `docs/api/reference.md` §2.9 ("what that volume counts is not established") and §3.2 ("What its volume counts (1-3% of daily volume) is not established"; "(whether its volume overlaps the 16:00 minute is not established)"), and `docs/api/agents.md` ("what its volume counts is not established"). The finding, per the design's API Contracts: the print repeats the closing auction and is never in an eligible bar; the copies sit at the close minute, 10 minutes later and 2.5 hours later; minute-summed volume after the close exceeds daily volume by about three prints on days with a print; use the `1d` bar for a day's volume and the print (`prints=all`, `1m`) for the auction's size; regular-session bars are not affected; what remains unconfirmed (no tape, so the provider's sale conditions for the copies are not established; sessions where the multiple is not 3); the `prints=eligible` before/after table
  - [ ] Success (walkthrough step 9): `grep -n "not established" docs/api/reference.md docs/api/agents.md` shows the phrase only in the new sentence about the provider's sale conditions, none of the four sentences above remains; `uv run python scripts/check_api_docs.py --check` and `test/integration/test_api_docs_examples.py` pass
- [ ] **9.2 Note, runbook, CHANGELOG** (effort 2)
  - [ ] `user/notes/174-close-stamp-bar.md`: the "Not established" paragraph replaced by the finding, dated, with #88's tables and the 2025-11-28 early-close measurement (two stocks, one day)
  - [ ] Runbook 100 (`user/runbooks/100-production-operations.md`): both commands (dry run, run, rerun to resume, what a kill leaves and how the rerun ends it); the `off-tape share` change; the `off-tape closing print` and `rollup jobs` rows with what a FAIL means and the command that clears it
  - [ ] `CHANGELOG.md` `[Unreleased]`: the rule, both commands, the health rows, the changed eligible responses
  - [ ] Slice design: update the decisions recorded under 5.1 (a broken calendar fails the three off-tape rows), 5.2 (`rollup jobs` judges only the columnstore pause), 7.1 (refusal on a paused refresh job; the check over the planned buckets, which also replaces walkthrough step 4's query), 7.3 and 8.2 (`MT_TIMESCALE_MAINTENANCE_URL` for the `caggs` child) and 4.1 (`caggs repair` refuses under the closing-print lock), and the matching Test Cases lines
  - [ ] `user/architecture/140-arch.data-quality-operations.md` already carries this design's amendment (commit edb5346f); confirm it matches the final design and change it only if a task above changed a decision
  - [ ] Draft #88's closing comment at the end of the 174 note under "Closing #88": the finding in brief, links to reference §2.9 and the note, and walkthrough step 5's second curl request (SPY 2026-12-03, default `1m` read, expected `0`). Phase 7 posts it and closes the issue once the cutover passes

- [ ] **9.3 Final validation** (effort 1)
  - [ ] `ruff format --check` and `ruff check` on every file the slice touched; `mypy` over the touched source and test files in one invocation: zero errors
  - [ ] Unit tier and integration tier through `scripts/run_tests.py`, run separately; any failure is either fixed or shown to fail on `main` too, and noted here
  - [ ] Each design Test Case and functional requirement 1–8 is covered by a test or check above that passed (requirements 2 and 3 by 3.4's route tests at every intraday size; 4 and 5 by 7.4; 7 by 5.3 and 8.2; 8 by 9.1)
  - [ ] Slice design `status` and this file's `status` set to `complete`; check-offs current

**Commit**: `docs: document the closing print as a repeat of the closing auction`
