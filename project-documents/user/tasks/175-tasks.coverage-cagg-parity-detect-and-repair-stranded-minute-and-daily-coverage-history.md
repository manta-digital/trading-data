---
docType: tasks
slice: coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history
project: trading-data
lld: user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md
parent: user/architecture/140-slices.data-quality-operations.md
dependencies:
- 163
- 168
- 169
- 172
- 173
- 919
interfaces:
- repair-coverage command
- coverage parity health lines
projectState: 'Slice design committed after three reviews (latest CONCERNS, answered
  in cbd7e4d7). `rebuild-coverage --verify` runs the edge-only `verify_coverage`.
  Production `minute_coverage` and `daily_coverage` are short for about 1,200 symbols
  each in buckets older than the 365-day policy window (issue #18). Nothing detects
  or repairs it.'
dateCreated: 20261123
dateUpdated: 20261125
status: complete
turns: 63
promptTokens: 7588952
cachedTokens: 7397768
cacheWriteTokens: 191056
completionTokens: 71946
durationSeconds: 681.4
costUsd: 4.447745
usageRounds: 3
pricedRounds: 3
usageByModel:
  claude-opus-5-5:
    rounds: 3
    costUsd: 4.447745000000001
    completionTokens: 71946
revision_number: 2
---

# Tasks: Coverage Cagg Parity

## Context Summary

- Working on slice 175. It detects and repairs coverage history that the 365-day coverage refresh policies no longer reach ([issue #18](https://github.com/manta-digital/trading-data/issues/18)).
- It delivers:
  - `market/maintenance/coverage_parity.py`: per-window coverage-vs-source totals over the judged range (history older than the policy boundary);
  - `market/maintenance/coverage_jobs.py`: the repair advisory lock, the pause/resume context manager, and the health job-state read;
  - `repair_coverage` in `coverage_rebuild.py`, and the lock in `rebuild_coverage`;
  - `mt data caggs repair-coverage`, and `rebuild-coverage --verify` rebuilt on parity, with `cli/commands/coverage_report.py` as the shared printer;
  - `coverage parity minute` and `coverage parity daily` lines in `mt data health` (`cli/commands/health_coverage.py`);
  - `scripts/cutover_175_coverage_parity.py` with unit tests;
  - the 140 architecture amendment, the standing-rule text, runbooks 300 and 310, README, docstrings, CHANGELOG.
- Design reference: the slice design (`lld` above). Decisions are cited by number with their subject, e.g. "D4 (repair pauses the jobs itself)". The exit-code table and the `repair-coverage` state list in the design are the contract for Tasks 6 and 7.
- No migration, no schema change, no policy change.
- Effort: 3/5. The plan entry says 2/5; the design grew through three reviews. One task file, one slice branch: `175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history`.
- Conventions:
  - Run pytest with `MT_TIMESCALE_TEST_URL` exported from `.env` (quotes stripped). Integration tests use the `ephemeral_db` fixture only. Tests never read the production URL variable.
  - Run mypy with the src, kalshi_support and test paths in **one** invocation (narrower runs give false errors).
  - Format and fix only the files you touched (`ruff format <files>`, `ruff check --fix <files>`), then check `git diff` for unrelated deletions before each commit.
  - Window arithmetic is UTC. Ad hoc production SQL needs `SET timezone = 'UTC'` (the session default is America/Denver).
- Known pre-existing failures (do not investigate unless they change; re-run a failure in isolation first):
  - integration tier flakes: the priority1 list mismatch, the "tuple concurrently deleted" race, and setup errors under concurrent database churn;
  - `test_policy_advances_head.py`: its two unaided tests always fail on the test cluster, which has no TimescaleDB scheduler;
  - migration 051/052 tests: `chain_ends_at_052` (stale with every new migration) and the pre-167 cagg budget (62 d vs the 31 d bound);
  - load tier: the 921 session-mass tests (3), the API status latency test, and the 188 Kalshi ceiling tests (2).
- Next planned slice: per `140-slices.data-quality-operations.md`.

## Tasks

### Task 0: Baseline (effort 1)

- [x] **Record the pre-change state of the touched area**
  - [x] Run `test/unit/market/test_coverage_rebuild.py`, `test/unit/market/test_cagg_parity.py`, `test/unit/cli/commands/test_data_health.py`, `test/unit/cli/commands/test_data_caggs.py`, `test/integration/test_coverage_rebuild_sweep.py`, `test/integration/test_cagg_repair_target_next.py` and `test/unit/test_cutover_172.py`.
  - [x] Write the pass/fail counts as a note under this task. Any failure here is pre-existing and must not be blamed on this slice.

    Baseline 2026-11-25: unit (test_coverage_rebuild, test_cagg_parity, test_data_health, test_data_caggs, test_cutover_172) 155 passed, 0 failed; integration (test_coverage_rebuild_sweep, test_cagg_repair_target_next) 15 passed, 0 failed.

### Task 1: Statement timeout plumbing (effort 1)

- [x] **Add `COVERAGE_PARITY_STATEMENT_TIMEOUT` and the `_TimeoutConnection` keyword**
  - [x] In `constants.py`, add `COVERAGE_PARITY_STATEMENT_TIMEOUT: str = "90s"` beside the coverage constants, with a docstring giving the basis: over 3× the measured 26 s daily parity cost on production (2026-11-22), D2 (both sides are cheap).
  - [x] In `cagg_parity._TimeoutConnection.__init__`, add keyword `statement_timeout: str = MINUTE_CAGG_MAINTENANCE_STATEMENT_TIMEOUT` and use it in `__enter__` in place of the constant. Update the class docstring.
  - [x] Existing callers are unchanged (no call site edits).
- [x] **Test the keyword**
  - [x] Unit test in `test/unit/market/test_cagg_parity.py`: with `psycopg.connect` patched, the `SET statement_timeout` statement carries the passed value, and the default still carries `MINUTE_CAGG_MAINTENANCE_STATEMENT_TIMEOUT`.
  - [x] `test_cagg_parity.py` passes in full.

**Commit**: `feat: add coverage parity timeout and TimeoutConnection keyword`

### Task 2: Shared coverage test fixtures (effort 1)

Test infrastructure first: Tasks 3 to 8 build their throwaway databases from these helpers.

- [x] **Extract the sweep module's helpers into `test/integration/coverage_fixtures.py`**
  - [x] Move `_apply_migrations`, `_seed`, `_pause_coverage_jobs`, `_connect` and `_rows` from `test/integration/test_coverage_rebuild_sweep.py` into the new module as public helpers (`apply_minute_migrations`, `seed_coverage_history`, `pause_coverage_jobs`, `connect`, `row_count`), plus the `SYMBOL`, `START`, `SPAN` and `SUBWINDOW` constants. Behaviour does not change.
  - [x] Add `job_states(conn, view_name) -> dict[str, bool]` (proc name to `scheduled`).
  - [x] Add `refresh_coverage(url)`: pause both coverage caggs' jobs, then `CALL refresh_continuous_aggregate(view, NULL, NULL)` on `minute_coverage` and `daily_coverage` (the seed already refreshed the 4h parent). The jobs stay paused. This is the "fully refreshed" starting state for Tasks 3–8.
  - [x] Add `strand_one_window(url, family) -> datetime`: after `refresh_coverage`, insert source rows for a second symbol into one bucket of the seeded 2015 span. For the minute family, insert raw `minute_ohlcv` rows and refresh `minute_4hour_ohlcv` over `NULL, NULL` so the rollup carries them. Do not refresh the coverage cagg. Return the bucket start. The 2015 span is older than any real `now − 365 d`, so CLI tests need no clock seam.
  - [x] `test_coverage_rebuild_sweep.py` imports the helpers from the new module.
- [x] **Verify the extraction**
  - [x] `test_coverage_rebuild_sweep.py` passes with the same counts as Task 0.
  - [x] One smoke test of the new helpers: after `refresh_coverage`, `job_states` reports every coverage job unscheduled; after `strand_one_window`, the source total of the returned bucket exceeds the coverage total for it.

**Commit**: `test: extract shared coverage cagg fixtures`

### Task 3: Parity check module (effort 3)

- [x] **Implement `market/maintenance/coverage_parity.py`** (read-only; no `CALL`, `INSERT`, `UPDATE`, `alter_job` or DDL anywhere in it)
  - [x] Dataclasses: `CoverageWindow(start, end, coverage_bars, source_bars)` with a `shortfall` property (`source_bars − coverage_bars`) and a `status` property returning `cagg_parity.WindowParity` (DONE or PENDING); `CoverageParity(family, view_name, source, boundary, judged_start, windows, pending: list[CoverageWindow], empty_reason: str | None)` with an `ok` property (no pending windows).
  - [x] Empty-case reasons are module constants (`SOURCE_EMPTY = "source empty"`, `NO_HISTORY = "no history older than the refresh policy window"`); printers and tests reference the constants, never the strings.
  - [x] `coverage_boundary(family, now) -> datetime`: start of the first coverage bucket (grid anchored at `COVERAGE_BUCKET_ORIGIN`, width `COVERAGE_BUCKET_INTERVAL`) that begins at or after `now − START_OFFSET`, where `START_OFFSET` is `MINUTE_COVERAGE_REFRESH_START_OFFSET` or `DAILY_COVERAGE_REFRESH_START_OFFSET`. Keep the family-to-offset map in one dict.
  - [x] `compute_coverage_parity(conn, family, target=CaggTarget.CURRENT, *, now: Callable[[], datetime] | None = None) -> CoverageParity` (the same clock seam as `rebuild_coverage`). The caller owns the statement timeout. Steps:
    1. Find the source's first row (`family_source`, and the time column from `coverage_rebuild._TIME_COLUMN`, renamed to public `FAMILY_TIME_COLUMN` with its existing callers updated; do not declare a second map). None → `SOURCE_EMPTY`.
    2. First row at or after the boundary → `NO_HISTORY`.
    3. Plan windows with `plan_windows(first_time, boundary, REBUILD_SUBWINDOW)`, where `first_time` is the first row's time value.
    4. Count both sides per window over `[window.start, min(window.end, boundary))` with one grouped query per side, not one query per window: daily is `SUM(bars)` of `daily_coverage` vs `COUNT(*)` of `daily_ohlcv`; minute is `SUM(bars)` of `minute_coverage` vs `SUM(minute_count)` of `minute_4hour_ohlcv` (design, Data Flow table).

       Implemented as one grouped scan per side by coverage bucket (time_bucket on the COVERAGE_BUCKET_ORIGIN grid), summed into windows in Python, so the query does not depend on the window layout.
    5. A window whose totals differ is added to `pending`. `CoverageWindow.end` is the planned window end, so the repair call derives `SubWindow(w.start, w.end)` from each pending window.
  - [x] Every query runs on `conn.cursor(row_factory=dict_row)`, never on `conn.execute`, so the function works on health's tuple-row connection (Task 8). For the same reason, do not call `_source_bounds`, which reads `conn.execute` rows by name.
  - [x] Module docstring: what is judged and why (the boundary rule), what is not detected (rollup stranding is slice 163's), and that it has no mutation path.
  - [x] Keep the module under about 300 lines.
- [x] **Unit tests: `test/unit/market/test_coverage_parity.py`**
  - [x] `coverage_boundary`: on 2026-11-23 it returns 2025-11-24 00:00 UTC for both families; a `now` exactly on a bucket start returns that bucket; the result always lies on the bucket grid. Parametrize.
  - [x] `CoverageWindow.shortfall` and `CoverageParity.ok` for equal, short and over counts.
  - [x] No mutation path: parse `coverage_parity.py` with `ast` and assert that no string literal other than a docstring contains `CALL`, `INSERT`, `UPDATE`, `DELETE`, `alter_job`, `CREATE`, `DROP`, `ALTER` or `TRUNCATE` (case-insensitive, whole word). It errs toward false positives: keep those words out of messages. It misses SQL split across literals, which is acceptable for a guard.
- [x] **Integration tests: `test/integration/test_coverage_parity.py`** (fixtures from Task 2)
  - [x] After `refresh_coverage`: both families `ok`, no pending windows.
  - [x] After `strand_one_window(family)`: exactly one pending window for that family, containing the returned bucket, with shortfall equal to the inserted bars; the other family stays `ok`. Run for both families.
  - [x] After `refresh_coverage`, insert one source row 7 days before real `now` and do not refresh the coverage cagg (for minute, refresh only `minute_4hour_ohlcv`). Assert `ok`, `empty_reason` is None, at least one judged window, and the new row's bucket starts at or after `boundary`, so no judged window contains it.
  - [x] Empty source → `SOURCE_EMPTY`; source with only rows newer than the boundary → `NO_HISTORY`.
  - [x] Fixtures use the real source shapes: `daily_ohlcv` rows and `minute_4hour_ohlcv` with `minute_count`.

**Commit**: `feat: add coverage cagg parity check`

### Task 4: Coverage jobs module (effort 2)

- [x] **Implement `market/maintenance/coverage_jobs.py`**
  - [x] `COVERAGE_REPAIR_LOCK_KEY = 175_000_001`, with a comment listing the other keys it is clear of (220_000_001, 220_000_002, 262_000_001).
  - [x] `class CoverageLockHeld(PreflightError)` (`PreflightError` from `rechunk`), so both commands' existing exit-2 handler covers it.
  - [x] `coverage_repair_lock(conn)`: context manager; `pg_try_advisory_lock(key)`, raise `CoverageLockHeld` naming the key and saying a repair or rebuild is running; `pg_advisory_unlock` in `finally`.
  - [x] `class CoverageResumeError(RuntimeError)`, defined here.
  - [x] `coverage_jobs.py` imports nothing from `coverage_rebuild` (which imports this module). Its functions take a view name; callers resolve it with `family_view`.
  - [x] `paused_coverage_jobs(conn, view_name)`: context manager.
    1. Resolve the jobs with `cagg_repair.resolve_cagg_jobs(conn, view_name)`.
    2. Open the `try` here, before the first pause, so a failed second `alter_job` still resumes the first. Pause each with `alter_job(job_id, scheduled => false)`.
    3. In `finally`, resume each with `scheduled => true`. Attempt every job even when one `alter_job` raises: catch `psycopg.Error` per job and collect it. Then read `timescaledb_information.jobs` back.
    4. Raise `CoverageResumeError` naming every job id, proc name and view that failed to resume or is not scheduled. A failed resume is therefore exit 4, not exit 5.
    5. A resume failure must not hide the exception that ended the body: chain it, and keep both messages.
  - [x] `coverage_job_state(conn, view_name) -> CoverageJobState(unscheduled: list[CaggJob], lock_held: bool)`: **one** statement, run on `conn.cursor(row_factory=dict_row)`, building `CaggJob` from its rows (not through `resolve_cagg_jobs`, which follows the connection's row factory). `lock_held` must not depend on job rows: select it as an `EXISTS` over `pg_locks` and `LEFT JOIN` the jobs to it, so a view with no jobs still returns one row. The lock test reads `pg_locks` with `locktype = 'advisory'`, `database = (SELECT oid FROM pg_database WHERE datname = current_database())`, `classid = 0`, `objid = COVERAGE_REPAIR_LOCK_KEY`, `objsubid = 1`.
  - [x] Module docstring records D4 (repair pauses the jobs itself): why this module pauses when `cagg_repair` and `rebuild_coverage` refuse, and what bounds a crash (the lock, the unconditional resume, the hourly health line).
- [x] **Integration tests: `test/integration/test_coverage_jobs.py`**
  - [x] Lock: a second connection gets `CoverageLockHeld` while the first holds it, and acquires it after release.
  - [x] `paused_coverage_jobs` for **both** coverage views: jobs unscheduled inside the block, scheduled after it, and scheduled after the body raises. The minute case is the R2b check: `alter_job` pauses `minute_coverage`'s refresh policy on the test cluster's TimescaleDB.
    Note: R2b confirmed 2026-11-25: alter_job pauses minute_coverage's refresh policy on the test cluster's TimescaleDB.
  - [x] A job already paused before entry is scheduled after exit (resume is unconditional).
  - [x] With the first job's resume `alter_job` patched to raise, the second job is still scheduled and `CoverageResumeError` names the first.
    Note: Each coverage view has a single job (its refresh policy), so the test widens job resolution to both views' real jobs to get two real resumes.
  - [x] `coverage_job_state`: reports a paused job with `lock_held` false; reports `lock_held` true while another session holds the key; does not report a lock held in a different database (take the key in a second `ephemeral_db`); reports `lock_held` true and no jobs for a view name with no jobs.

**Commit**: `feat: add coverage repair lock and job pause control`

### Task 5: Refresh loop extraction, `repair_coverage`, rebuild lock (effort 2)

- [x] **Edit `market/maintenance/coverage_rebuild.py`**
  - [x] Extract the loop body of `rebuild_coverage` as `_refresh_windows(conn, view_name, windows, *, force, dry_run, progress, on_progress)`. It keeps the skip check, per-window `statement_timeout`, and `CoverageRebuildError`. `rebuild_coverage` calls it.
  - [x] In `rebuild_coverage`, enter `coverage_repair_lock(conn)` after the pre-flight and only when not `dry_run`, around the sweep, then re-run the pre-flight inside the lock. Otherwise a repair that runs between the first pre-flight and the lock resumes the jobs, and the rebuild sweeps with them scheduled. Keep the first pre-flight before the lock: `test_rebuild_daily_next_raises_before_any_query` and `test_rebuild_checks_the_targets_parent` in `test/unit/market/test_coverage_rebuild.py` depend on this position and must pass unchanged.
  - [x] Add `repair_coverage(conn, family, windows: list[SubWindow], *, dry_run=False, on_progress=None) -> RebuildResult`. Like `rebuild_coverage`, it requires an autocommit connection, and its docstring says so: the refresh cannot run in a transaction, and `pg_advisory_unlock` in `finally` would fail inside an aborted one and hide the original error. It returns `RebuildResult` with `windows` and `refreshed` set to the window count (0 when empty), `skipped=0`, `rows_before`/`rows_after` from `_row_count`, `span_start`/`span_end` as the first window's start and the last window's end (None when empty), `subwindow=REBUILD_SUBWINDOW`, and `elapsed_seconds` from the clock.
    1. Return before any lock, pause or pre-flight when `dry_run` is set (a dry run reports the windows as planned).
    2. When `windows` is empty: take `coverage_repair_lock`, enter `paused_coverage_jobs` with an empty body, and return. That resumes any coverage job a killed or failed earlier repair left paused, which is what makes rerunning the command the recovery (design state 6). There is no pre-flight and no refresh.
    3. Otherwise: `coverage_repair_lock`, then `paused_coverage_jobs(conn, family_view(family, CaggTarget.CURRENT))`, then the pre-flight (`assert_policies_paused`, plus `assert_coverage_index_scheduled` for minute), then `_refresh_windows(..., force=True)`.
    4. Docstring explains why `force` is needed (`_window_is_materialized` treats any window with a row as done, and every stranded window has rows).
  - [x] The module is already 606 lines; the import direction (`coverage_jobs` must not import it) keeps `repair_coverage` here. Task 10 records the final count.
  - [x] Update the module docstring's "What this module does NOT do" paragraph: `rebuild_coverage` still refuses; `repair_coverage` pauses, per D4.
  - [x] Do not delete `verify_coverage` yet (Task 7 does, after its callers move).
- [x] **Tests**
  - [x] `test/unit/market/test_coverage_rebuild.py` passes unchanged.
  - [x] Integration, in a new `test/integration/test_coverage_repair.py`. These are the only tests of post-repair job state, the dry-run flags and the lock; Task 7 tests only the exit-code mapping:
    - after `strand_one_window`, `repair_coverage` with the parity check's pending windows leaves parity `ok`, and both jobs are scheduled afterwards. For the minute family, `minute_4hour_ohlcv`'s refresh job is scheduled before, during (read from the `on_progress` callback) and after the repair;
      Note: Each coverage view has one job (its refresh policy), so 'both jobs scheduled' is asserted as every job of the repaired family.
    - an injected refresh failure (patch `_refresh_windows` to raise `CoverageRebuildError`) raises `CoverageRebuildError` and both jobs are scheduled afterwards;
    - with the minute parent's refresh paused, `PreflightError` and both coverage jobs scheduled afterwards;
    - `dry_run=True` leaves every job's `scheduled` flag unchanged and takes no lock;
    - empty `windows` with a coverage job paused beforehand leaves both jobs scheduled;
    - `rebuild_coverage` (not dry run) raises `CoverageLockHeld` while another session holds the key.
  - [x] `test_coverage_rebuild_sweep.py` sweep, resume, force and dry-run tests pass.

**Commit**: `feat: add repair_coverage and lock coverage rebuilds`

### Task 6: Report printer and `--verify` on parity (effort 2)

- [x] **Add `cli/commands/coverage_report.py`** (printer only; imports nothing from `data.py`)
  - [x] `print_parity(parity, *, json_output)`: header (view, source, judged range, boundary), one row per window (start, end, coverage, source, shortfall, DONE/PENDING), and a summary line (`N of M windows DONE`, or the empty-case reason). JSON emits the same fields.
  - [x] DONE/PENDING come from the existing `cagg_parity.WindowParity`, which the `caggs verify` printer already uses. Do not declare a second pair.
- [x] **Rewire `rebuild-coverage` in `cli/commands/data.py`**
  - [x] Define the coverage exit codes as named constants beside the existing `_EXIT_*` ones: `_EXIT_COVERAGE_PENDING = 1`, `_EXIT_COVERAGE_REFUSED = 2`, `_EXIT_COVERAGE_REFRESH_FAILED = 3`, `_EXIT_COVERAGE_RESUME_FAILED = 4`, `_EXIT_COVERAGE_CANNOT_RUN = 5`. This command and `repair-coverage` (Task 7) use them, never literals.
    Note: a bad `--family` or `--target` exits `_EXIT_COVERAGE_CANNOT_RUN` (5), so a usage error never reads as exit 1, PENDING.
  - [x] `--verify` connects through `_TimeoutConnection(url, statement_timeout=COVERAGE_PARITY_STATEMENT_TIMEOUT)`, runs `compute_coverage_parity(conn, family, cagg_target)`, prints it, and exits 0 when `ok` (including empty cases) and 1 otherwise. It no longer judges the head.
  - [x] The post-rebuild report uses `compute_coverage_parity` and the printer instead of `verify_coverage` and `_print_coverage_verification`. The sweep leaves the connection at `REBUILD_STATEMENT_TIMEOUT`, so `SET statement_timeout` to `COVERAGE_PARITY_STATEMENT_TIMEOUT` before the report. A rebuild's exit code is unchanged (0 on success).
  - [x] Catch `psycopg.Error` at the command boundary → exit 5 with the error text.
  - [x] Missing `MT_TIMESCALE_DB_URL` exits 5 (was 1).
  - [x] `--target` help says `next` exists only on databases before migration 064 (test fixtures).
  - [x] `--verify` help states it compares per window against the source and that the head is judged by `mt data health`'s coverage freshness line.
  - [x] Command help lists exit codes 0/1/2/3/5 as in the design's table.
- [x] **Rewrite the `verify_coverage` tests in `test/integration/test_coverage_rebuild_sweep.py`**
  - [x] `test_materializes_the_full_span`: its `verify_coverage` call (line 184) becomes `CoverageParity.ok`.
  - [x] `test_reports_parity_after_a_full_rebuild`: `CoverageParity.ok` after a full rebuild.
  - [x] `test_detects_a_half_materialized_cagg`: pending windows after a partial refresh.
  - [x] `test_rebuilds_next_from_the_next_parent`: parity `ok` against the `_next` parent (pre-swap fixture).
  - [x] The module docstring's `verify_coverage` bullet describes per-window parity instead.
- [x] **CLI tests** (CliRunner, throwaway database, Task 2 fixtures). Set both `timescale_db_url` and `timescale_maintenance_url` on the patched settings, as `_cli` in `test/integration/test_cagg_repair_target_next.py` does.
  - [x] `--verify` on a stranded database exits 1 and its output names the stranded window's start.
  - [x] `--verify` on a matching database exits 0; on an empty source it exits 0 and its output contains the value of `SOURCE_EMPTY` (assert on the constant, not a literal).
  - [x] `--verify` with `psycopg.connect` patched to raise `OperationalError` exits 5; with no URL configured it exits 5.
  - [x] `test/integration/test_cagg_repair_target_next.py` passes, including its `rebuild-coverage --target next --verify` step.

**Commit**: `feat: verify coverage per window against its source`

### Task 7: `repair-coverage` command and `verify_coverage` removal (effort 3)

- [x] **Thread the exit code through URL resolution**
  - [x] `_resolve_url_or_exit` and `_get_maintenance_url` gain keyword `exit_code: int = 1`. No other call site changes.
- [x] **Add `repair-coverage` to `caggs_app` in `cli/commands/data.py`**, beside `rebuild-coverage`, as a thin command
  - [x] Options: `--family` (required, `CoverageFamily` value) and `--dry-run`. No `--json`: nothing reads it, and the cutover uses `--verify --json`. No `--target` (migration 064 removed `minute_coverage_next`).
  - [x] URL: `_get_maintenance_url(ctx, exit_code=5)`, for `--dry-run` too. That differs from `caggs repair`, whose dry run uses the application URL: the cutover's dry run then proves the owner credential resolves before the real run. Connect with `_TimeoutConnection(url, autocommit=True, statement_timeout=COVERAGE_PARITY_STATEMENT_TIMEOUT)`. Each refresh window runs at `REBUILD_STATEMENT_TIMEOUT`, because `_refresh_windows` sets it per window. Both parity computations run at `COVERAGE_PARITY_STATEMENT_TIMEOUT`.
  - [x] Flow:
    1. Compute parity and print it.
    2. Call `repair_coverage(conn, family, [SubWindow(w.start, w.end) for w in parity.pending], dry_run=...)`, printing each window as it refreshes. With nothing pending it only resumes the jobs (Task 5); print that and exit 0.
    3. In a dry run, print the windows and exit 0.
    4. `SET statement_timeout` back to `COVERAGE_PARITY_STATEMENT_TIMEOUT`, then recompute parity over the whole judged range and print it. Exit 0 if `ok`, 1 if any window is still pending.
  - [x] Error mapping, per the design's exit-code table, through Task 6's `_EXIT_COVERAGE_*` constants:
    - `PreflightError`, including `CoverageLockHeld`, exits 2;
    - `CoverageRebuildError` exits 3;
    - `CoverageResumeError` exits 4, and the message names the job and the view; when a refresh also failed, it names the failed window too;
    - `psycopg.Error` exits 5.
  - [x] Help text states the exit codes and that the command pauses and resumes the family's coverage jobs itself.
- [x] **Delete `verify_coverage` and `_print_coverage_verification`**, and remove `verify_coverage` from `__all__`. `grep -rn verify_coverage src test scripts` returns nothing.
- [x] **CLI tests** (CliRunner, throwaway database, both URLs set as in Task 6). Exit-code mapping only; job state and lock behaviour are Task 4 and 5 tests.
  - [x] Stranded database: `repair-coverage --family F` exits 0, and `rebuild-coverage --verify` then exits 0. Run for both families. Re-pause the jobs between steps, as the design's Success Criteria describe.
  - [x] Exit 3 on an injected refresh failure.
  - [x] Exit 2 while another session holds `COVERAGE_REPAIR_LOCK_KEY`, and `rebuild-coverage` exits 2 (not a traceback) under the same lock.
  - [x] `--dry-run` lists the pending windows and exits 0.
  - [x] Exit 4 when the resume read-back finds a job unscheduled (patch the read-back), message names the job. Then rerun unpatched: exit 0 and both jobs scheduled, even though nothing is pending.
    Note: The read-back failure is produced by making the resume `alter_job` a no-op, so the real read-back finds the job unscheduled.
  - [x] Exit 5 with no maintenance URL configured.
  - [x] An existing command that uses `_get_maintenance_url` still exits 1 on missing configuration.

**Commit**: `feat: add repair-coverage command and remove edge-only verify`

### Task 8: Health check (effort 3)

- [x] **Add `cli/commands/health_coverage.py`**
  - [x] Check names are constants: `coverage parity minute`, `coverage parity daily`.
  - [x] `judge_coverage(family, parity, job_state) -> HealthCheck`: a pure function.
    - Passes with the reason `repair in progress` (a constant) while `job_state.lock_held` is true, whatever the windows show: a repair is fixing them, and the recommended command would exit 2.
    - Otherwise fails on the first pending window, giving its start, end and shortfall.
    - Fails when `job_state.unscheduled` is non-empty while `job_state.lock_held` is false, naming each job id, proc name and the view.
    - Passes with the empty-case reason when there is one.
    - Every failure message ends with the fix: `run from the trading-data checkout: uv run mt data caggs repair-coverage --family F`. Nothing in `src` knows the checkout path, so the message names the checkout without a path; do not add a path setting or a placeholder.
  - [x] `check_coverage_parity(conn, family, *, now: Callable[[], datetime] | None = None) -> HealthCheck`, passing `now` to `compute_coverage_parity`. `conn` is `data_health`'s tuple-row connection; Tasks 3 and 4 make both readers use their own `dict_row` cursors.
    1. Open `try:` **around** `with conn.transaction():`, so the `except` runs after the savepoint has rolled back. A catch inside the block would release a savepoint on an aborted transaction and fail the whole health run.
    2. Inside the block, read the current value with `cagg_freshness._read_statement_timeout` (`status_coverage.py` already imports from there), then `SET LOCAL statement_timeout` to `COVERAGE_PARITY_STATEMENT_TIMEOUT`.
    3. Run `compute_coverage_parity` and `coverage_job_state` (view from `family_view`).
    4. Restore it with `cagg_freshness._restore_probe_timeout(conn, prior)` before the block exits. Its session-level `SET` back to the prior value is correct here too.
    5. `except QueryCanceled:` return a failing line that names the timeout. The savepoint rollback has already restored the setting; do not re-raise.
  - [x] Wire into `health.gather` with a lazy import inside `gather`, as value parity does (`health_coverage` imports `HealthCheck` from `health`): call `check_coverage_parity(conn, family, now=now)` for each family on the connection `gather` receives, passing `gather`'s clock, right after the coverage freshness verdicts.
- [x] **Widen `data_health`'s handler**: `except (psycopg.OperationalError, psycopg.errors.QueryCanceled)` becomes `except psycopg.Error`, still exit 2 with the message.
- [x] **Unit tests: `test/unit/cli/commands/test_health_coverage.py`**
  - [x] `judge_coverage`, parametrized:
    - pending window → fail naming family, start, end and shortfall;
    - paused job with no lock → fail naming the job;
    - paused job with the lock held → pass;
    - pending window with the lock held → pass with `repair in progress`;
    - both empty-case reasons → pass with the reason;
    - all DONE → pass.
  - [x] Every failure message contains the repair command for its family.
  - [x] `check_coverage_parity` with `compute_coverage_parity` patched to raise `QueryCanceled` → failing line, no exception.
- [x] **Existing tests**
  - [x] `test_gather_produces_a_session_mass_check_and_no_quota_check` in `test/unit/cli/commands/test_data_health.py` does not patch the parity check today. Add a patch of `manta_trading.cli.commands.health_coverage.check_coverage_parity` (the source module, because of the lazy import) so the real check never runs against its mock connection, and confirm the test passes.
  - [x] Add a `data_health` test: `gather` raising `psycopg.errors.ProgrammingError` exits 2 with the message, not a traceback.
  - [x] `test/integration/test_cagg_repair_target_next.py` passes; its real `gather` now runs the parity lines against its own throwaway database.
- [x] **Integration tests**, on a connection opened as `data_health` opens it (`psycopg.connect(url)`, no `row_factory`):
  Note: The throwaway database also gets the kalshi track (apply_kalshi_track), since the real gather reads the kalshi schema.
  - [x] On a stranded throwaway database, `gather` returns a failing `coverage parity <family>` line naming the window. After `repair-coverage`, it passes.
  - [x] Forced cancellation: patch `COVERAGE_PARITY_STATEMENT_TIMEOUT` in `health_coverage` to `100ms` and `compute_coverage_parity` there to a function that runs `SELECT pg_sleep(2)` on the connection. Both parity lines fail naming the timeout, and `gather` still returns the checks that follow them.

**Commit**: `feat: add coverage parity lines to data health`

### Task 9: Cutover script (effort 3)

- [x] **Write `scripts/cutover_175_coverage_parity.py`**
  - [x] Import `Context`, `Step`, `StepFailed`, `run_steps`, `_mt` and `_connect` from `cutover_172_eligible_rollups`, as `cutover_173_eligible_rollup_swap.py` does, and the guards from `cutover_common`. Call `_mt` without `as_owner`: `repair-coverage` reads the maintenance URL from the checkout's `.env`.
  - [x] New code is only: a `Context` subclass holding the before/after outputs and exit codes, the six step functions, a `_report` (173 keeps its own the same way), and `main` with the top-level handler.
  - [x] Reading output: `_mt` merges stderr into stdout. Read the rollup's JSON array with `cutover_172_build.json_list`, as `cutover_172`'s `step_verify` does. Read a parity object the same way: decode from the first `{` that parses (`json.JSONDecoder.raw_decode`).
  - [x] Exit-code meanings live in one dict in the script, keyed by code, copied from the design's table.
  - [x] Steps, in order. Each stop names the step, the exit code and its meaning:
    1. `guards`: `verify_migrate_target` with its default `PRIMARY_URL_KEYS` (the maintenance URL `repair-coverage` uses), and `verify_same_database` with key `MT_TIMESCALE_DB_URL` (the URL `rebuild-coverage --verify` uses), both from `cutover_common`. Read `cutover_common.ENV_FILE` directly, without sudo. `deploy/install-production.sh` step 4 sets it to `root:manta-trading` 0640 on every run, and the operator account's membership in `manta-trading` is an assumption: the production dry run below checks it. A `PermissionError` fails the step, naming the file.
    2. `rollup`: `verify --granularity 4h --json`. Exit 2 stops and names the out-of-parity windows, saying `caggs repair` comes first. Any other non-zero exit stops.
    3. `before`: `rebuild-coverage --verify --json` for minute, then daily. Record the code. Only 5 stops.
    4. `repair`: `repair-coverage --family minute`, then `--family daily`. Any non-zero exit stops.
    5. `after`: `rebuild-coverage --verify --json` for both families; anything but 0 stops. Then read `scheduled` for every job of both coverage views and for `minute_4hour_ohlcv`'s refresh job from `timescaledb_information.jobs`, through `_connect()`; any unscheduled job stops, naming it. The report lists each job's state.
    6. `api`: `GET {SERVE_URL}/api/v1/symbols/VIX.INDX` must have `available["1d"]["start"] == "1990-01-02"`, and `GET {SERVE_URL}/api/v1/bars/VIX.INDX?granularity=1d&limit=5` must have `len(bars) == 5` (`api_server/models/responses.py`: `AvailableRange.start`, `BarsResponse.bars`). No credentials are needed.
  - [x] Report: write the before/after tables, each step's outcome, and the note that coverage freshness reads stale while the repair holds the jobs paused, under `project-documents/user/notes/` (`NOTES_DIR`). Print the path.
  - [x] `--dry-run`: runs `guards`, `rollup` and `before`, passes `--dry-run` to `repair-coverage`, and skips `after` and `api`. It changes nothing.
  - [x] The top-level handler narrates any failure with its traceback and exits non-zero.
- [x] **Unit tests: `test/unit/test_cutover_175.py`** (`_mt` and the HTTP read stubbed, as `test_cutover_172.py` does)
  - [x] Order is guards, rollup, before, repair minute, repair daily, after, api.
  - [x] Rollup exit 2 stops before any repair.
  - [x] Before exit 1 continues; before exit 5 stops.
  - [x] Each repair exit from 1 to 5 stops, and the report names the code's meaning.
  - [x] After non-zero stops before the API checks; an unscheduled coverage job in `after` stops, naming the job.
  - [x] API: 4 bars, or an `available.1d` start other than 1990-01-02, stops.
  - [x] `--dry-run` passes `--dry-run` to both repairs and never calls after or api.
- [x] **Read-only production dry run**: from the checkout, `uv run python scripts/cutover_175_coverage_parity.py --dry-run`.
  - [x] It completes, which also confirms the `guards` step can read `ENV_FILE` without sudo. Expected results: the rollup guard passes, the before report shows PENDING windows in 2024 and 2025 for minute and in the windows holding November 2025 for daily, and every coverage job's `scheduled` flag is unchanged afterwards.
  - [x] Record the report path and the pending-window counts as a note under this task.

    Dry run 2026-11-25 13:25 UTC, report project-documents/user/notes/2026-11-25-175-cutover-dry-run.md (renamed from -175-cutover.md so the live run does not overwrite it). Guards read /etc/manta-trading.env without sudo; rollup guard passed (minute_4hour_ohlcv at parity).

    Minute: 1 of 22 windows PENDING, 2024-12-02 .. 2025-12-01, shortfall 390,100,152 bars (the window holding December 2024 and most of 2025).

    Daily: 99 of 99 windows PENDING, 1927-12-26 .. 2025-12-01, wider than the design expected. Checked by hand on production: every short symbol is a .INDX symbol whose history was backfilled after its buckets were last refreshed (1928: GSPC.INDX absent from daily_coverage; 2024-08-26 .. 2025-08-25: 1,009 symbols short, 938 entirely absent, none over, shortfall 232,909). The check is right; the repair refreshes all 99 windows.

    Every coverage job and minute_4hour_ohlcv's jobs still scheduled after the dry run (read from timescaledb_information.jobs).
  - If the rollup guard fails, write `BLOCKED:` under this task, naming the out-of-parity 4h windows. The fix is slice 163's `caggs repair`, which is outside this slice. Stop.

**Commit**: `feat: add slice 175 coverage parity cutover script`

### Task 10: Full validation (effort 1)

No commit marker here: the notes this task records ride in Task 11's commit, with any fixes it needs.

Load tests are manual in this repo: `.github/workflows/ci.yml` runs only on version tags and only publishes, with no test tier, and the load tier needs the test cluster, which CI cannot reach. This slice adds no CI gate, an exception to the rule that a load test needs one, recorded in the design's Technical Requirements. The residual risk is that the `data_status` NFR regresses between hand runs; running the integration and load tiers on a schedule is issue #32.

Release order (Phase 7, after the code review; not a task here): run `scripts/cutover_175_coverage_parity.py` from the checkout at the release tag first, then deploy, so the new health lines never see the pre-repair state (design, Cutover script, Order).

- [x] **Static checks on touched files**
  - [x] `ruff format` and `ruff check` are clean on every touched file, and `git diff main` shows no unrelated deletions.

    Ruff findings per touched file are identical to main (pre-existing only: data.py 337, health.py 3, test_data_caggs 3, test_data_health 2, test_cagg_parity 3); every new file is format- and lint-clean. git diff main deletions are the removed verify_coverage, the extracted refresh loop and the helpers moved to coverage_fixtures.py.
  - [x] mypy on the src, kalshi_support and test paths in one invocation reports no new errors.

    mypy over src/manta_trading, test/kalshi_support and every touched test file in one invocation: no errors in any file this slice added; data.py is down from 19 to 15 pre-existing errors.
  - [x] Every new module is under about 300 lines: `coverage_parity.py`, `coverage_jobs.py`, `coverage_report.py`, `health_coverage.py` and the cutover script. `coverage_rebuild.py` is already over the limit (606 lines before this slice); note its final line count under this task.

    Line counts: coverage_parity.py 246, coverage_jobs.py 230, coverage_report.py 80, health_coverage.py 141, cutover_175_coverage_parity.py 302. coverage_rebuild.py is 686 (606 before the slice).
- [x] **Tests**
  - [x] Unit tier passes, apart from the Task 0 baseline.

    Unit tier 2026-11-25: 5,962 passed, 5 skipped, 0 failed.
  - [x] Integration tier passes, apart from the Task 0 baseline and the known flakes; re-run any failure in isolation before investigating.

    Integration tier 2026-11-25 (40 min): 1,624 passed, 128 skipped, 7 failed. Six are the known list (priority1 list mismatch x2, migration 051/052 x2, test_policy_advances_head unaided x2). The seventh, test_rebuild_orchestrator.py::test_rebuild_indx_rows_have_indx_venue, also fails in isolation and fails on main (88673acf) in a clean worktree: pre-existing, outside this slice.
  - [x] `MT_RUN_LOAD_TESTS=1 uv run pytest test/load/test_167_data_status_nfr.py` passes under `_NFR_SECONDS` (3.9 s); without the variable the module skips. Record the measured number under this task. A skip is not a pass.

    Load: MT_RUN_LOAD_TESTS=1 test_167_data_status_nfr.py 3 passed; full-universe data_status median 1.936 s of the 3.9 s ceiling (samples 1.936, 1.976, 1.883); default status summary median 1.069 s.
- [x] **Confirm each criterion was checked where it was built**: every Success Criteria item in the design maps to a checked test in Tasks 3–9. Production items (verify exit 0 after the cutover, the VIX.INDX checks, health lines passing after the deploy) are Phase 7 release work, run by the cutover script's `after` and `api` steps.

  Each design Success Criterion maps to a test in Tasks 3-9 (parity fixtures and verdicts: test_coverage_parity; lock and job state: test_coverage_jobs, test_coverage_repair; CLI exits: test_coverage_cli; health: test_health_coverage, test_health_coverage_parity, test_data_health; cutover: test_cutover_175). Production items run in the Phase 7 cutover's after and api steps.

### Task 11: Documentation and text corrections (effort 2)

- [x] **Architecture amendment** in `140-arch.data-quality-operations.md`: a dated (2026-11-23 or the implementation date) amendment that:
  - [x] replaces the `ACCEPTED RESIDUAL:` comment in the `*_COVERAGE_REFRESH_START_OFFSET` block of the schema section (the paragraph that ends "the remedy after a deep backfill is an explicit bounded sub-window refresh over the affected range") with the parity check and `repair-coverage`;
  - [x] adds the coverage pair to the standing detector rule. The trigger is a backfill or restatement older than the coverage policy window, as well as raw chunk restructuring. The coverage repair (a refresh under a pause) is described separately from the rollup `repair` (drop, force-refresh, compress);
  - [x] records that the minute parity check stops at the 4h rollup, a deliberate departure from `COVERAGE_SOURCE_TABLE`'s whole-chain rule, and why;
  - [x] narrows the "`/api/v1/symbols` ranges stay exact regardless of coverage lag" claim to head lag;
  - [x] adds `repair-coverage` to the `mt data caggs` operator commands, the two parity lines to the health sections, and a paragraph on `COVERAGE_REPAIR_LOCK_KEY` (what holds it, and that rebuild and repair cannot overlap) to the Concurrency section.
- [x] **`_CAGG_MAINTENANCE_STANDING_RULE`** in `data.py`: add the coverage pair (`rebuild-coverage --verify`, `repair-coverage`) and the backfill/restatement trigger.
- [x] **Runbook 310** (`310-coverage-cagg-rebuild.md`):
  - [x] Step 6 and Step 7 verify with per-window parity. The head check moves to `mt data health`'s coverage freshness line.
  - [x] Add a note: `rebuild-coverage` now holds the repair lock, and a `repair-coverage` run in the gap between a manual pause and a rebuild resumes the jobs.
  - [x] Point to `repair-coverage` for a stranded-history repair.
- [x] **Runbook 300** (`300-cagg-maintenance-pausing.md`):
  - [x] Correct R2a's 365-day bucket description to the 7-day bucket.
  - [x] Correct R2b: `alter_job(..., scheduled => false)` pauses `minute_coverage` on TimescaleDB 2.29.1 (Task 4's test, 2026-11-23). Keep the 2.21.3 measurement as history.
- [x] **Docstrings** in `constants.py`: they name `rebuild-coverage --verify`, `repair-coverage` and the health lines instead of the missing tool.
  - [x] `MINUTE_COVERAGE_REFRESH_START_OFFSET`: replace the "There is currently no automated detection or remedy for this (issue #18)" paragraph and the "Until #18 lands" remedy paragraph.
  - [x] `DAILY_COVERAGE_REFRESH_START_OFFSET`: replace "no tool currently detects or repairs it" and "the manual remedy until #18 lands".
- [x] **README** `mt data caggs` command list: add `repair-coverage`, and describe `rebuild-coverage --verify` as the per-window parity check.
- [x] **Plan** `140-slices.data-quality-operations.md`: confirm the two follow-up candidates exist and add any that are missing:
  - an automatic coverage refresh after a backfill, triggered if a parity line fails on two separate days within 30 days of the cutover (D6, no automatic refresh in this slice);
  - an hourly rollup parity check.

  Both follow-up candidates were missing; added to Future work in 140-slices.
- [x] **CHANGELOG** `[Unreleased]`: the parity check, `repair-coverage`, the health lines, the `--verify` behaviour change, and the exit-code changes.
- [x] **Verify**: `grep -rnE "no tool currently detects|no automated detection or remedy|[Uu]ntil #18 lands" src` returns nothing, and `ruff check`, `ruff format --check` and the unit tests for `data.py` and `constants.py` still pass after the text edits.

  grep returns nothing; unit tier passed after the text edits.

**Commit**: `docs: document coverage parity, repair-coverage and runbook corrections`
