---
docType: tasks
slice: minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups
project: trading-data
lld: user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md
parent: user/architecture/140-slices.data-quality-operations.md
dependencies:
- 178
interfaces:
- 180
projectState: Release 0.32.1 is in production. Production holds no equity minute bars,
  so the 5m, 15m, 1h and 4h rollups and minute_coverage are empty; the minute timer
  is disabled. The backup of 2026-12-13 runs read-only on port 5499 of this host.
  The minute migration track ends at 072.
dateCreated: 20261226
dateUpdated: 20261226
status: complete
turns: 51
promptTokens: 3571151
cachedTokens: 3261207
cacheWriteTokens: 309910
completionTokens: 55097
durationSeconds: 585.2
costUsd: 4.233958
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 4.2339582
    completionTokens: 55097
---

# Tasks: Minute History Restore

## Context Summary

- Working on slice 179. It delivers:
  - migration 073, `minute_ohlcv.provider`, and both insert paths writing it;
  - `scripts/cutover_179_minute_restore.py`, one resumable command that releases, copies the bars back from the backup, rebuilds the rollups and coverage, writes the gap rows, verifies and reports;
  - API text on what the restored bars are, and the runbook.
- The design (`lld` above) is the contract: decisions D1 to D7, the steps table under Migration Plan, and the Test Cases. This file does not repeat them in full.
- Effort: 3/5. One slice branch, `179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups`, created from the target before Task 0 under the Git Rules (not a task).
- No task here writes to production. The release and the restore itself run after the code review (Phase 7), through the `/release` skill; they are listed at the end.
- Next planned slice: 180, minute bars from Alpaca trades.

**Decided during the breakdown** (the design is updated to match)

- The restore code is split into `minute_restore_map.py`, `minute_restore.py`, `minute_restore_gaps.py` and `cutover_179_checks.py`, to stay near 300 lines a file.
- The script has its own timer hold. The existing ones take a fixed list and restart only what the same run stopped.
- The gap step stops if any bar is stored after the cutoff, and then passes an empty coverage index.
- Five symbols have an `UNKNOWN` row from 2020 to 2026-12-11. It stays, and their new row starts after it.
- The coverage step passes on exit 1 (a window still pending) and leaves the window to the verify step's `repair-coverage`. A rerun of the rebuild would skip it.
- The gap step runs before the daily timer is released, so no ticker can move under it. It no longer reads a rollup, so it does not need to follow the rebuild.
- The rollup step refuses while a loaded bar has no off-tape mark.
- The checks that pass in `mt data health` before the first run are kept in a file, which a rerun reads.
- The API checks use `SATS_old`, `BCOM_old`, `NINE_old3` and `AAPL`. `ANT` never had minute bars and `SPY`'s start in 2013.
- The health comparison leaves out the backup growth flag, which the restore itself raises.

**Conventions**

- Run pytest with `MT_TIMESCALE_TEST_URL` exported from `.env`, quotes stripped, and no other `MT_TIMESCALE_*` variable exported. Run the unit and integration tiers separately. No test reads the backup or the production URL.
- Production's backup cron jobs run the scripts in the main checkout. Nothing here changes a backup script; keep it so.
- Never run the cutover script to see whether it imports: `--help` on an earlier one started a cutover. Import the module instead. This script parses its arguments with `argparse` before it does anything.
- Scripts are not a package. Tests load them by path, as `_load` in `test/unit/test_cutover_176.py` does. New unit tests go in `test/unit/`, database tests in `test/integration/`.
- Compare times in UTC. The load, count and checksum connections set `TimeZone` to UTC.
- Fixed values (paths, port, cutoff, first week, worker count, timeouts, limits) are named constants with a comment saying where the number comes from, each defined once.
- New files are fully formatted. For existing files, edit by hand and check `git diff` for unrelated changes before each commit. `ruff check` and `uv run --extra dev mypy` report nothing new on touched files.
- Existing tests: a mechanical update (a changed signature, a moved name, a pinned set, count or text, a column a statement must now name) is made in the task that causes it. A test changes what it asserts only where a named design decision reverses it; note each such test under the task. Tests named below are the known ones, not a complete list.

## Tasks

### Task 0: Baseline (effort 1)

- [x] **Record the state of the touched area before any change**
  - [x] Run `test/unit/`, and the integration files that insert minute bars (`grep -rlE "INSERT INTO +minute_ohlcv|COPY minute_ohlcv|write_minute_data_bulk\(|_insert_minute_bars\(" test --include='*.py'`), plus `test_coverage_parity.py`, `test_coverage_repair.py` and `test_minute_volume_query.py`. Independent parts may run at the same time.
  - [x] Write the counts and the failing test names as a note under this task. A failure here is pre-existing. Known ones: `tuple concurrently updated/deleted` errors in fixture setup, and `test_migration_051_052.py`.
- Note: baseline 2026-12-26 at ee0c9652. Unit, no database URL: 6,450 passed, 5 skipped, 2 failed (`test_cutover_267.py::TestVerifyMigrateTarget::test_same_database_passes_and_names_it` and `::test_missing_key_refuses`), 40 errors in four files that need the test database; with its URL those files pass. Integration (26 files): 284 passed, 8 skipped, 3 failed, all in `test_migration_051_052.py` (`test_chain_ends_at_052`, `test_assert_cagg_fresh_resolves_the_per_view_budget[daily_coverage]`, `test_pre_167_cagg_keeps_the_generic_budget`).

### Task 1: Migration 073 (effort 1)

- [x] **Append `073_minute_ohlcv_provider` to `MINUTE_MIGRATIONS`** in `market/schema/migrations/minute.py`, with the two statements in the design's Database / Storage Schema section
  - [x] The default in the first statement comes from `MinuteProviderName.EODHD`, not a second spelling.
  - [x] Its description says why the default is added and then dropped (D1).
- [x] **Update the pins** in `test/unit/test_schema_migrations.py`: `test_chain_ends_at_072` is renamed and names 073, with its docstring's history extended, and the migration count goes from 75 to 76 with a line in its comment.
- [x] **Write `test/integration/test_migration_073_minute_provider.py`**, on the pattern of `test_migration_062_off_tape.py` (chain stopped before 073)
  - [x] On an empty table: the column is `text`, `NOT NULL`, and has no default.
  - [x] On a table with bars in a compressed chunk: every existing row reads `eodhd` and its other columns are unchanged.
  - [x] An `INSERT` that names no provider raises `NotNullViolation`; one that names it succeeds.
  - [x] Executing the migration's SQL a second time changes nothing.

No commit here: the insert paths fail until Task 2.

### Task 2: Both insert paths name the provider (effort 3)

- [x] **`TimescaleMinuteDataDB.write_minute_data_bulk`** takes a required keyword argument `provider: MinuteProviderName` and writes it for every row. Pass it as a parameter of the final `INSERT … SELECT`; the staging table does not need the column.
- [x] **`_insert_minute_bars`** (`data/acquisition/daemon/minute.py`) takes the same required keyword argument in the same way. Its one caller, in `_do_minute_symbol`, passes `settings.minute_provider`.
- [x] **`scripts/measure_off_tape_sweep_chunk.py`**: add `provider` to `_COLUMNS`, which both sides of its copy use.
- [x] **`test_timescale_performance_demo.py`** in the repo root, a manual script outside pytest's `testpaths`: pass a provider at its one call. It does not run today (it awaits a `bool`); do not repair the rest.
- [x] **Every test and helper that writes minute bars names a provider**
  - [x] The SQL inserts Task 0's `grep` finds (22 files).
  - [x] The four places that build the table name, which it does not find: the loop over both bar tables in `_seed_prod_shape` (`test/load/conftest.py`), on which `prod_shaped_db` depends, `test/integration/coverage_fixtures.py` (`_insert_bars` also writes `daily_ohlcv`, which has no such column), `test/minute_volume_support.py` and `test/load/test_169_coverage_freshness_probe_nfr.py`.
  - [x] The 27 calls of the two functions, in 10 files, `test/instrument_support/seed.py` and `test/performance/` included.
  - [x] A test whose migration chain stops before 073 (`test_migration_062_off_tape.py`, `test_migration_063_eligible_rollups_next.py`, `test_cagg_repair_target_next.py` and others) has no such column. Its plain SQL inserts stay as they are. Where it writes through one of the two functions, as `_write_fixtures` in the 063 test does, run migration 073's SQL on the stopped database first; applying it later again changes nothing.
  - `write_minute_data_bulk` catches every exception and returns `False`, so a missed fixture shows as a failed `assert`, not as a column error.
- [x] **New tests**
  - [x] Each path stores the provider it was given (integration, beside `test_off_tape_marking.py`), and calling it without one raises `TypeError` (unit).
  - [x] A bar that is already stored keeps its provider when the same bar is written again with another. `eodhd` is the only enum member, so give the stored row another text value by SQL.
  - [x] The daemon passes the configured provider (unit, in `test_minute.py`).
- [x] **Success criteria**
  - [x] The files of Task 0 give the same result as there, apart from the new tests.
  - [x] In each `test/load` and `test/performance` file changed here, one test that inserts minute bars passes. The whole tiers are not needed.

- Note: same results as the baseline plus the new tests. Setup errors with the known `tuple concurrently updated/deleted` passed when run again.
- Note: `test_coverage_rebuild_sweep.py` also stops its chain at 063 and seeds through `coverage_fixtures.py`. Both it and the 063 test add the column with `add_provider_column` there.
- Note: load: a test passed in each changed file. In `conftest.py` the session-mass seed loads, but the tests on it fail with `select_judged_session() missing firing_weekdays`, a call this slice does not touch. `test/performance` and `testtimescaleminutedatadbintegration.py` skip every test, as before: their setup reads an attribute the class no longer has. Their calls are changed but not exercised.
- Note (close-out): run again: `test_174_session_bars_nfr.py` 1 passed; the four probe tests of `test_169_coverage_freshness_probe_nfr.py` passed, which also load the changed seed in `conftest.py`. As committed, `test/performance` still skips all 6. With its setup replaced by a throwaway database, in a scratch script, its bulk write test passes and stores 85,300 bars as `eodhd`.

**Commit**: `feat: record the provider of every minute bar`

### Task 3: Two databases for the restore tests (effort 1)

- [x] **Add a fixture `restore_source_db` to `test/conftest.py`**, beside `second_migrated_tick_db`: a second throwaway database made with `_throwaway_database`, with `MINUTE_MIGRATIONS` applied up to but not including 073, as the backup has it
  - [x] Add its name to `DATABASE_FIXTURES`, so CI leaves its tests out by marker.
  - [x] `migrated_db` plays production.
- [x] **Write `test/integration/minute_restore_support.py`**: insert instruments (id, symbol, first and last data dates) and minute bars, with `off_tape` and `created_at` set to values that are not the defaults, into either database, and read a database's bars back as rows

**Commit**: `test: add a second minute database for the restore tests`

### Task 4: The symbol map (effort 2)

- [x] **Write `scripts/minute_restore_map.py`** (D3)
  - [x] `MinuteRestoreRefused`, a subclass of `cutover_172_build.BuildRefused`, so that `run_steps` in `cutover_172_eligible_rollups.py` records it as a failed step. The other restore modules use it too.
  - [x] A pure function takes both databases' instruments (id, symbol, `first_data_date`, `delisted_date`) and the bar dates of backup symbols without an instrument, and returns the renames and the splits. A split carries its boundary: the midnight ET that ends the twin's `delisted_date`.
  - [x] It raises `MinuteRestoreRefused`, naming every offending symbol, in the three cases D3 lists. Recognise the twin's symbol with the helper in `data/universe/symbol_list_diff.py`, not a second pattern.
  - [x] A reader for its inputs. The bar dates of symbols without an instrument come from the backup's `minute_coverage`, which holds all 471; do not scan the raw table for them.
  - [x] A function that turns the map into the SQL expression and join that give each backup bar its production symbol. The load, the counts and the gap comparison all use this one.
- [x] **Unit tests** in `test/unit/test_minute_restore_map.py`, without a database
  - [x] Rename, split, and a symbol that needs neither.
  - [x] Split with no twin, and with two: refused.
  - [x] A renamed symbol that is not `<symbol>_old*`: refused.
  - [x] A backup symbol without an instrument that has one in production: refused when the dates do not contain its bars, accepted when they do. One with no instrument in either: accepted.
  - [x] A twin that was already in the backup is not taken as a split's twin.
- [x] **Integration tests** of the SQL in `test/integration/test_minute_restore_map.py`
  - [x] Every bar of a renamed ticker takes the `_old` symbol, and the new holder of the ticker gets none.
  - [x] Split: the bar at 19:59 ET on the cutoff day goes to the twin, and the next session's stays.

- Note: read on production and the backup (read-only): 133 renames, 15 splits, no refusal, 471 symbols without an instrument, in 0.5 s.
- Note: a fourth refusal, not in D3: a backup instrument that is gone from production. None is today; without it such bars would keep a symbol another company may hold.
- Note: the scripts are loaded through a shared `test/script_loader.py`, because both test tiers use them.
- Note (close-out): the gap comparison does not use the SQL form. `judge_gap_rows` applies the same map's renames in Python and leaves the splits out (Task 11), so no gap row needs a boundary date. Accepted as it is.

**Commit**: `feat: map the backup's symbols to production's`

### Task 5: Load one week (effort 3)

- [x] **Write `scripts/minute_restore.py`** with the weeks and the load of one (D2)
  - [x] The list of weeks: 7-day steps of `MINUTE_OHLCV_CHUNK_INTERVAL` from 2004-01-01 00:00 UTC to the one starting 2026-12-03, 1,197 in all, newest first. The last ends at the cutoff, 2026-12-05 00:00 ET, for reading; its chunk is a full week.
  - [x] One explicit list of the columns copied: `time`, `symbol`, the four prices, `volume`, `created_at`, `instrument_id`, `off_tape`, and `provider`, which the source query supplies as `eodhd`.
  - [x] State of a week, from a `count(*)` with the week's bounds on each side: empty in production is to load, equal is done, anything else raises `MinuteRestoreRefused` naming the week and both counts. A week's count takes under 0.3 s on the backup; grouping the whole table by week takes over a minute, so do not do that.
  - [x] Step 1, the chunk: in its own transaction, skipped when `timescaledb_information.chunks` already has the week's range. The slices argument is `{"time": [start, end]}` in microseconds since 1970 UTC. This works on the test cluster's 2.29.1 as well as on 2.32.3.
  - [x] Step 2, one transaction on production: binary `COPY` from the mapped source query, count and checksum against the same query on the backup, `compress_chunk`, commit. `COPY (query)` takes no bind parameters, so compose the bounds as literals with `psycopg.sql`, as `measure_off_tape_sweep_chunk.py` does.
  - [x] The checksum is a sum over `hashtextextended` of the row as text, so it does not depend on order. Both sides use one expression over the one column list, in its order.
  - [x] A named `statement_timeout` for the load connections, 30 minutes. The largest week, near 10 million rows, takes about two.
- [x] **Integration tests** in `test/integration/test_minute_restore_load.py`
  - [x] A week arrives with every column equal, provider `eodhd`, mapped symbols, and its chunk compressed.
  - [x] The bar at 2026-12-04 19:00 ET is copied; one on 2026-12-07 is not.
  - [x] A week the source holds in four-hour chunks becomes one 7-day chunk.
  - [x] An empty chunk left by a kill during the `COPY`: not created again, and loaded. Make that state by running step 1 alone.
  - [x] A complete week is skipped. A week with a different count is refused and left as it was.
  - [x] A checksum that differs, a source connection closed during the `COPY`, and an error or timeout in the `COPY`, the checksum and the compression: each leaves the week empty and raises an error that names it, and a second call loads it.

- Note: the connection cut during the `COPY` is made by ending the backup session after the first block of a stream made long enough not to have been sent whole.

**Commit**: `feat: load one week of minute bars from the backup`

### Task 6: Load every week (effort 3)

- [x] **Add the run over all weeks to `scripts/minute_restore.py`**
  - [x] Four worker threads, each with its own two connections, take weeks from one newest-first list.
  - [x] A failure in one worker stops the others after the week they are on, then the first error is raised with the week's name.
  - [x] Before each week a worker waits while `pg_stat_progress_basebackup` has a row, polling every 30 seconds, and raises `MinuteRestoreRefused` after six hours. The clock and the sleep are arguments, for the tests.
  - [x] Pause the raw table's compression job for the run and resume it in a `finally`: `jobs` and `set_scheduled` in `cutover_172_build.py`, with `MINUTE_OHLCV_TABLE` as the name.
  - [x] One progress line per finished week: the week, its rows, weeks and rows done, and the rate.
- [x] **Integration tests** in `test/integration/test_minute_restore_run.py`
  - [x] Six weeks load with four workers. Two transactions are open at once: hold two workers inside their `COPY` with a barrier, and show both reach it.
  - [x] The order in which weeks are taken is newest first.
  - [x] One worker fails: the weeks the others were on are complete, no further week starts, and a second run finishes without loading any week twice.
  - [x] A base backup starts while a worker is inside its `COPY`: that week completes, and the next does not start until the backup is gone. Make the backup's row with a patched query.
  - [x] The compression job is paused during the load and scheduled after it, on success and on failure.
- [x] **Unit tests** of the base-backup wait in `test/unit/test_minute_restore.py`: no row, a row that goes away, and a row that is still there after six hours.

- Note: Task 4's integration file is renamed `test_minute_restore_map_sql.py`: two test files of one name cannot be collected in one run.

**Commit**: `feat: load the minute history with four workers`

### Task 7: The gap rows (effort 2)

- [x] **Write `scripts/minute_restore_gaps.py`** (D5)
  - [x] Raise `MinuteRestoreRefused` when `minute_ohlcv` holds a bar at or after the cutoff.
  - [x] Candidates: symbols with `eodhd_type` other than `INDEX`, no `delisted_date`, and a minute `acquisition_state` row of provider `eodhd` that has an outcome.
  - [x] The window runs from the cutoff to the close of the last completed session: the newest one whose close plus `LATE_BAR_GRACE_PERIOD` has passed. Where the symbol has an `UNKNOWN` or `FAILED_RETRYABLE` row across the cutoff, it starts after that row's end.
  - [x] Ranges from `compute_missing_minute_sessions` with an empty coverage index, written with `update_data_gaps` as `UNKNOWN` and `precomputed_ranges`, then `last_attempt_ts` put back. One transaction per symbol under its advisory lock, outcome passed through unchanged: see `_rewrite` in `data/gaps/calendar_reconcile.py`.
  - [x] A check after the write: every session from 2026-12-07 to the end of the window, inside each candidate's lifecycle (`clamp_to_lifecycle`), is under a gap row of any status. It reads `trading_sessions` and `data_gaps` with its own query and raises `MinuteRestoreRefused` with the count and the first symbols that are not covered.
  - [x] Return how many symbols and rows were written, and print progress every 1,000 symbols.
- [x] **Integration tests** in `test/integration/test_minute_restore_gaps.py`
  - [x] A plain symbol gets one row from the 2026-12-07 open to the last completed session's close. `last_attempt_ts` and the outcome are unchanged.
  - [x] A `PROVIDER_HOLE` row over 2026-12-07 to 12-11: it stays, and the new row starts on the 14th.
  - [x] An `UNKNOWN` row from 2020 to 2026-12-11: unchanged, and the new row starts on the 14th.
  - [x] A delisted symbol, an index, and a symbol with no outcome: nothing written.
  - [x] A second run leaves the same rows. After one more session completes, the row ends at that session.
  - [x] A bar after the cutoff: refused, nothing written.
  - [x] The check passes on all of the above, and fails when one written row is deleted.

- Note: 12 of the 10,983 candidates have no first date in `instruments`. No lifecycle can be made for them, so the writer and the check both leave them out, as the minute pass does.
- Note (close-out): the check states the lifecycle rule in its own SQL and does not call `clamp_to_lifecycle`, so that it does not share a fault with the writer. The start date is the same one.

**Commit**: `feat: record the sessions after the restored history as gaps`

### Task 8: The cutover script: preflight, timers, release (effort 3)

- [x] **Write `scripts/cutover_179_minute_restore.py`** on the pattern of `cutover_176_symbol_list.py`, using `Context`, `Step`, `run_steps`, `_connect`, `_maintenance_url` and `_installed_commit` from `cutover_172_eligible_rollups.py` and the host helpers in `cutover_common.py`
  - [x] One argument here, `ref`; Task 9 adds `--dry-run`.
  - [x] **preflight**
    - [x] The ref with `cutover_common.preflight`; the checkout's maintenance URL is production's database (`verify_migrate_target`).
    - [x] The backup answers. If not, start it as `manta` with `/usr/lib/postgresql/17/bin/pg_ctl -w`, its data directory, and `config_file` set to `/data/restore-20261213/conf/postgresql.conf` through `-o`, then try once more.
    - [x] Free space, measured with `headroom_gb` in `cutover_172_build.py`, is at least 300 GB, a new constant of this script; and `mt-minute-pass.timer` is neither enabled nor active.
    - [x] Write the names of the `mt data health` checks that pass now to `user/notes/179-health-baseline.json`, for Task 12, unless the file exists. Write it under another name and rename it, so a kill leaves no partial file.
    - [x] Resume any paused job of `minute_ohlcv`, the four rollups and `minute_coverage`, which an earlier killed run can have left. This is new code: `paused_next_jobs` in `cutover_172_build.py` looks only at the removed `_next` views.
  - [x] **hold**: stop the daily and Kalshi timers, then wait until no minute, daily or Kalshi pass runs.
  - [x] **install, migrate, serve**: as the 172 and 176 scripts, with migration 073 and `wait_for_serve`; then release the Kalshi timer.
  - [x] Releasing a timer starts it when `systemctl is-enabled` says it is enabled, whether or not this run stopped it.
  - [x] A `finally` around all the steps releases both timers, also after an unexpected error or Ctrl-C. Task 13 adds the report to it.
  - Later tasks add their steps to the same list. Until Task 16 the script is not named in the CHANGELOG, so no release can run it.
- [x] **Unit tests** in `test/unit/test_cutover_179.py`, every host and database seam patched, as in `test_cutover_176.py`
  - [x] The order of the steps, and that Kalshi is released after serve.
  - [x] Minute timer enabled, too little space, a maintenance URL for another database: each stops the run before anything is held.
  - [x] The backup is down: started once. Still down: the run stops.
  - [x] The health baseline is written on the first run and left alone on the second.
  - [x] A failure in each step releases both timers and exits non-zero. A disabled daily timer is not started.
  - [x] A rerun after a kill, with both timers inactive but enabled and jobs paused, resumes the jobs and starts the timers.
  - [x] `--help` calls no seam at all.

- Note: the serve step always restarts mt-serve. The 172 and 176 scripts restart it only when the same run installed, so a run that failed at the migration left it on the old code.
- Note: `health_checks` is taken out of `check_health` in `cutover_176_checks.py`, so both scripts read the health output with one parser.

**Commit**: `feat: add the minute restore cutover's release steps`

### Task 9: The map, load and gap steps, and the dry run (effort 2)

- [x] **Add the steps to the cutover script**
  - [x] **map**: Task 4, printing the renames, the splits and their counts.
  - [x] **load**: Task 6, skipped when no week is left.
  - [x] **gaps**: check again that the minute timer is not enabled, then Task 7; then release the daily timer.
  - [x] `--dry-run` runs only the reading parts of preflight (starting the backup if it is down) and the map, and prints both, the weeks left and their rows. It does not call `cutover_common.preflight`, which always asks whether the ref is on origin. It holds no timer, resumes no job, and writes no baseline and no report.
- [x] **Unit tests** in `test_cutover_179.py`
  - [x] The daily timer is released after the gap step, not before.
  - [x] Minute timer enabled at the gap step: the run stops and writes no gap row.
  - [x] A dry run calls no writing seam, and works for a ref that is not on origin.
- [x] **A ticker moved between a failed run and its rerun**, in `test/integration/test_minute_restore_run.py`: load some weeks, move the ticker's loaded bars and its instrument as the daily pass does (`move_history`), compute the map again and load the rest. No bars are left under the old symbol, and the counts per symbol match the source's under the new map.

- Note: the load step counts every week on both sides first (about a minute a side) and passes only the missing ones to the loader. The dry run prints the same count.

**Commit**: `feat: load the minute history from the cutover script`

### Task 10: The rollups and coverage steps (effort 2)

- [x] **Give `_repair_one` in `cutover_172_eligible_rollups.py` a `target` argument**, default `next`, so that script behaves as before. It already pauses one view's jobs, repairs newest first and resumes in a `finally`; the 179 script calls it with `current` instead of copying it.
- [x] **Add the steps to the cutover script**
  - [x] **rollups**: first `require_sweep_complete` (`cutover_172_build.py`), then `_repair_one` for each granularity of `REPAIR_RUN_ORDER` (4h, 1h, 15m, 5m), with the measured free space. The views are the current ones, from `GRANULARITY_SOURCE`; `BUILD_ORDER` names the removed `_next` ones.
  - [x] **coverage**: pause the jobs of `MINUTE_COVERAGE_VIEW`, run `rebuild-coverage --family minute` as the owner (`as_owner=True`), and resume them in a `finally`. Exit 0 and exit 1 pass; any other exit fails the step. `step_coverage` of the 172 script does not fit: it targets `next` and fails on exit 1.
- [x] **Unit tests** in `test_cutover_179.py`
  - [x] The order of the views, and that every command targets the current ones; each pause is followed by its resume before the next pause, also when the repair fails or the pause itself fails partway.
  - [x] A loaded bar without an off-tape mark: the run stops before any repair.
  - [x] Coverage exit 1 goes on to the next step; exit 3 stops the run.
  - [x] `test_cutover_172.py` passes unchanged.

- Note: a coverage command that crashes also exits 1. The step goes on, and the verify step finds the coverage missing.

**Commit**: `feat: rebuild the rollups and coverage after the restore`

### Task 11: Verify the bars and the gap rows (effort 2)

- [x] **Write the two comparisons in `scripts/cutover_179_checks.py`** and add the verify step. The judging functions are pure; their inputs are read in the script. The step runs every check, then fails naming all that failed.
  - [x] **Bars**: the count per symbol equals the backup's under the map, the total equals the backup's, none is at or after the cutoff, and every provider is `eodhd`. Read production's instruments, for the map, and its counts in one `REPEATABLE READ` transaction, because the daily pass is running again and may move a ticker.
  - [x] **Gap rows**: minute rows of `data_gaps` that end by the cutoff equal the backup's, with the map applied, on symbol, start, end, status and attempt count. Split tickers and their twins are left out. This held on 2026-12-26. Same transaction rule. Later rows are checked by the gap step itself (Task 7).
- [x] **Integration tests** in `test/integration/test_minute_restore_verify.py`: equal; one bar missing; one bar under the wrong symbol; a gap row changed on a plain ticker; and on a split one, which passes.
- [x] **Unit test** in `test/unit/test_cutover_179_checks.py`: two failing checks are both named.

- Note: the readers sit beside the judging functions in `cutover_179_checks.py`; the script supplies the two connections. On the real databases the gap comparison passes (91,114 rows, 2 s) and the count per symbol on the backup takes 5 minutes.

**Commit**: `feat: compare the restored bars and gap rows with the backup`

### Task 12: Verify the rollups, coverage, times, API and health (effort 2)

- [x] **Add the other checks** to `scripts/cutover_179_checks.py` and the verify step
  - [x] **Rollups**: `caggs verify --granularity all --json`; on exit 2 (out of parity) run Task 10's repair for each view it names, then verify once more. Read the names with `json_list` in `cutover_172_build.py`.
  - [x] **Coverage**: `rebuild-coverage --family minute --verify`; on exit 1 `repair-coverage --family minute`, then `--verify` once more.
  - [x] **Times**: `fetch_status_rows_with_freshness` with the command's default health filter plus `fetch_all_health_counts_with_freshness` take under 7.8 s together; `max(last_bucket)` on `minute_coverage` and `max(time)` on `minute_ohlcv` each take under 2.5 s. Each is the median of three.
  - [x] **API**: 1m bars exist for `SATS_old`, `BCOM_old` and `NINE_old3` on the day of their last stored bar, and none for `BCOM` and `NINE` on the same days. `AAPL` has bars at 5m, 15m, 1h and 4h on 2004-01-05 and 2026-12-04.
  - [x] **Health**: no check named in the baseline file of Task 8 fails now. Leave out a `backup` row whose only problem is `GROWTH-ANOMALY`, and say so in the output.
- [x] **Unit tests** in `test/unit/test_cutover_179_checks.py`: each check passing and failing
  - [x] `caggs verify` fails once: only the named views are repaired, then it is verified again. It fails twice: the step fails.
  - [x] Coverage the same way.
  - [x] Health: a new failure fails; an old one does not; the growth flag alone does not; `GROWTH-ANOMALY` with `BACKUP-STALE` does. Use the real detail text from `summarise_flag` in `health_backup.py`.

- Note: a check that is in the baseline and is no longer reported fails too. Run read-only against production, which holds no minute bars yet, the times and health checks work; the API check fails there as it should.

**Commit**: `feat: verify the restored rollups, coverage and serving`

### Task 13: The report step (effort 2)

- [x] **Add the volume report to `scripts/cutover_179_checks.py`** and the step (D6)
  - [x] Every session from 2020-01-02 to 2026-12-04 with `read_session_windows`, `read_symbol_volumes`, `judge_session_volume` and `describe_verdict`, on an `open_read_only` connection.
  - [x] One line per session in `user/notes/<date>-179-minute-volume.md`, with front matter like the other notes, after a summary by year: sessions, how many pass and fail, and the range of the median ratio and of the share out of band.
  - [x] The summary also goes to `<date>-179-minute-volume-summary.txt` beside it, the body for the comment on #93. The script prints its path and does not post it.
  - [x] A session that fails the band does not fail the step. A session that cannot be read does.
- [x] **The cutover report** (`user/notes/<date-time>-179-cutover.md`): every step's outcome and notes, the map's counts, rows and weeks loaded, and the measured times. The time is in the name, so a rerun does not overwrite it. Write it in the script's `finally`, after the timers are released.
- [x] **Unit tests**: the summary from a few verdicts in two years; the exit code stays 0 with failing sessions; the cutover report is written when a step fails.
- [x] **Integration test**: two sessions seeded with `test/minute_volume_support.py` give the lines `mt data minute-volume` gives for them.

- Note: the reports are in their own module, `scripts/cutover_179_report.py`; `cutover_179_checks.py` is already about 400 lines. The label and text of a session are `verdict_line`, which `mt data minute-volume` now prints too.
- Note: judged on the backup, all 1,741 sessions read (9 minutes) and none passes, as D6 expects.

**Commit**: `feat: report the minute volume of the restored sessions`

### Task 14: Dry run and two real weeks (effort 2)

- [x] **Run `uv run python scripts/cutover_179_minute_restore.py HEAD --dry-run`** as `manta` from the checkout. It reads production and the backup and writes nothing.
  - [x] It shows about 133 renames and 15 splits (more if tickers have moved since 2026-12-26), no refusal, 1,197 weeks and 4,630,313,226 rows.
  - [x] Production is unchanged: no minute chunk exists, both timers are active, no job is paused.
- [x] **Load two real weeks into a throwaway database** on the test cluster, with a scratch script that is not committed: the week of 2026-12-03, which ends at the cutoff, and that of 2004-01-01. The database is created and dropped by the script.
  - [x] Both load with equal count and checksum; the first has 4,083,287 rows. A second run skips both.
- [x] Write the output of both as a note under this task, and correct the walkthrough's step 1 if the output differs.

- Note: dry run (2026-12-26, exit 0): every condition holds, 1,116 GB free; "133 renames and 15 splits since the backup"; "1,197 weeks left, 4,630,313,226 rows". No minute chunk in production after it, both timers active, no job paused.
- Note: two real weeks with the real map into a throwaway database: 2004-01-01 with 1,028,854 rows and 2026-12-03 with 4,083,287, last bar 2026-12-05 00:00 UTC (19:00 ET on 2026-12-04), 64 s; both chunks compressed, provider `eodhd`. The second run found both "already there".
- Note: the start of a stopped backup was tried for real: stopped with `pg_ctl`, started by the script, and it answered.
- Note (close-out): both run again on the finished branch. Dry run: 133 renames, 15 splits, 1,197 weeks, 4,630,313,226 rows; production still has no minute chunk and no paused job. Two weeks: 1,028,854 and 4,083,287 rows in 70 s, both compressed; the second run found both already there.

If a check here fails, fix the code and its test and commit that at once as `fix: {what}`. The note itself goes in the next task's commit.

### Task 15: API references (effort 1)

- [x] **`docs/api/reference.md`** and **`docs/api/agents.md`** state the three points of D7 beside the text on closing volume: where the minute history ends; the closing auction, missing through about 2023-06-20 and counted several times after; and the UTC-aligned `1h` and `4h` bars that carry the fault, while `session=regular` bars do not
  - [x] Replace the sentences that call the 20:00 bar's volume "not established": three in `reference.md` (§2.9 and two in §3.2) and one in `agents.md`. It is a copy of the closing auction.
  - [x] Remove the advice to count closing volume from the 16:00 minute, and to read the stamp bar separately, from both files. The advice is now `1d` for a day's volume.
- [x] **Success criteria**
  - [x] `grep -rn "not established" docs/api` finds nothing about this bar.
  - [x] `uv run python scripts/check_api_docs.py --check` passes, and so does `test/integration/test_api_docs_examples.py`.

- Note: the text also names what D7 does not: UTC-aligned `5m` and `15m` bars and the post-market bars of `session=extended` are built from the same minutes, so they carry the fault too.
- Note (close-out): `check_api_docs.py --check` run again: consistent with `openapi.json`. `grep "not established" docs/api` finds nothing. `test_api_docs_examples.py` passes.

**Commit**: `docs: say what the restored minute volume holds`

### Task 16: Runbook, architecture, README, CHANGELOG (effort 1)

- [x] **Runbook 100**: a section on the restore after the rollup swap's (slice 173)
  - [x] The command, its steps, that a rerun resumes, and what each kind of stop means: a refusal of the map, a week with a different count, a base backup that did not end, the minute timer enabled.
  - [x] `mt-minute-pass.timer` stays disabled until slice 180, and `mt data status` shows these symbols as `GAPS` or `FAILED`.
  - [x] The backup growth flag rises during the restore and clears by itself.
  - [x] How to start the backup database after a reboot, and that it is kept until slice 180 is done.
  - [x] The Revision Log and `dateUpdated`.
- [x] **Architecture 140**: the section "Minute bar provider (slice 179)" and the Scope amendment are already there. Check them against the code, and add that sessions after 2026-12-04 are recorded as `UNKNOWN` gaps until slice 180 loads them.
- [x] **README**: equity minute bars end at 2026-12-04 for now, where the data is introduced; `MT_MINUTE_PROVIDER`'s row says that its value is stored on each bar.
- [x] **CHANGELOG**, under Unreleased: the minute history and rollups are back through 2026-12-04, each bar names its provider, the known volume faults, and `Deploy with scripts/cutover_179_minute_restore.py <tag>`.

- Note (close-out): `GAPS` or `FAILED` checked read-only against production: of the 10,971 symbols that get a gap row, 10,966 are `OK` now and turn to `GAPS`, 5 are `FAILED` already, none is `STALE`. The growth check looks at the last 24 hours only (`growth_tsv.py`), so its flag clears a day after the load.

No commit here: Task 17 checks these documents and shares its marker.

### Task 17: Full validation (effort 1)

- [x] `ruff check` and mypy report nothing new on touched files, new files pass `ruff format --check`, and `git diff` against the target shows no unrelated change.
- [x] `test/unit/` passes, and so do the new integration files and the files of Task 0, apart from failures noted there. Independent parts may run at the same time.
- [x] Each line of the design's Test Cases has a test. List any that is covered in an unexpected place as a note here.
- [x] Check off the design's Technical Requirements that a test or note already shows. Those about production stay open for Phase 7.
- [x] Replace the walkthrough's opening "Draft; the script does not exist yet".

- Note: ruff and mypy: the same findings as at the base (261 ruff lines, 12 mypy errors in the legacy files); the 20 new files are formatted.
- Note: unit tier without a test database: 6,558 passed, 2 failed and 40 errors, all of them in the notes of Task 0; the 40 pass with the test database. Files of Task 0: 289 passed, 8 skipped, 2 failed (`test_migration_051_052.py`, in the baseline). New integration files: 54 passed.
- Note: `test_minute_restore_map.py` had a test that failed in the full unit tier only, because older cutover tests load `cutover_172_build` a second time. It is now a test of the behavior it stood for, in `test_cutover_179.py`: a refused map stops the run.
- Note: test cases in unexpected places: "stored bar keeps its provider" is in `test_off_tape_marking.py`; "backup stops during a `COPY`" is `end_the_backup` in `test_minute_restore_load.py`, and the restart of the backup by the rerun is in `test_cutover_179.py`; "`caggs verify` fails once" is in `test_cutover_179_checks.py`.
- Note: open in the design: the functional criteria, the disabled minute timer, the read times and the health comparison. They need the production run.
- Note (close-out): run again on the finished branch. Unit tier: 6,558 passed, 2 failed, 40 errors, the same names as in Task 0; the 40 pass with the test database. Files of Task 0: 289 passed, 8 skipped, 2 failed (`test_migration_051_052.py`, in the baseline). New integration files and the API examples: 70 passed. Ruff and mypy on the changed files: the same findings as on `main`; the 20 new files are clean and formatted.

**Commit**: `docs: document the minute history restore`

## After the code review (Phase 7, not tasks)

The `/release` skill merges, tags, and runs the cutover script the CHANGELOG names, once the Project Manager has asked for the release. The agent that runs it then does the walkthrough's steps 3 to 5, posts the volume summary on #93, commits the reports, and checks off the design's remaining criteria.
