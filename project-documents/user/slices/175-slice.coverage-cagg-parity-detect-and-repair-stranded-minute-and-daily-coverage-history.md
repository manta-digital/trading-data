---
docType: slice-design
slice: coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history
project: trading-data
parent: user/architecture/140-slices.data-quality-operations.md
dependencies: [163, 168, 169, 172, 173, 919]
interfaces: [repair-coverage command, coverage parity health lines]
dateCreated: 20261122
dateUpdated: 20261125
status: complete
---

# Slice Design: Coverage Cagg Parity

## Overview

`minute_coverage` and `daily_coverage` hold one row per symbol per 7-day bucket: how many bars the symbol has in that week, plus the first and last bucket. `data_status`, the `available` ranges on `/api/v1/symbols`, and every `limit` read on `/api/v1/bars` are anchored on them.

Each is refreshed by a policy that looks back 365 days (`*_COVERAGE_REFRESH_START_OFFSET`). The policy refreshes only buckets that lie wholly inside that window, so once a bucket's start is older than `now − 365 d` it is never refreshed again. Rows written or restated there are never counted. Nothing notices. The policy reports Success, the cagg is non-empty, and `assert_cagg_fresh` compares only the newest edge, so a hole in the middle passes ([issue #18](https://github.com/manta-digital/trading-data/issues/18)).

This is live on production. Measured read-only on 2026-11-22:

- `minute_coverage` holds 4.21 billion minutes. The `minute_4hour_ohlcv` rollup it is built from holds 4.61 billion. 2025 is 80% short (88 M of 443 M) and 2024 is 9% short. Every earlier year matches. 1,168 symbols have coverage that starts later than their data. 2025 raw `minute_ohlcv` equals the 4h rollup exactly (442,759,926). 2024 has no raw comparison yet, so the cutover runs slice 163's `caggs verify` on the 4h rollup before it repairs anything.
- `daily_coverage` is short for 1,234 symbols, and 1,042 of them start later than their data. For those symbols `available.1d` is wrong and `limit` reads return too few bars. This is the VIX.INDX case from #18, where `limit=5` returned 4.

Per week around the policy boundary, measured read-only on 2026-11-23 with UTC week starts:

| Week of | `daily_coverage` | `daily_ohlcv` | `minute_coverage` | `minute_4hour_ohlcv` |
|---|---|---|---|---|
| 2025-10-20 | 57,362 | 62,000 | (none) | 9,357,890 |
| 2025-11-03 | 57,426 | 62,049 | 9,956,926 | 9,956,926 |
| 2025-11-17 | 57,742 | 62,368 | 9,809,506 | 9,809,506 |
| 2025-11-24 | 50,327 | 50,327 | 6,800,935 | 6,800,935 |
| 2025-12-01 | 62,603 | 62,603 | 9,345,025 | 9,345,025 |

The daily side is short in every week that starts before 2025-11-23 (`now − 365 d`) and matches from the first week that starts after it. That is the boundary rule above, observed. The minute side matches back to 2025-10-27 because its cagg was rebuilt more recently, and the week of 2025-10-20 is missing entirely.

The slice adds three things:

- a check that compares each coverage window the policy no longer reaches against its source;
- a repair that refreshes only the windows that disagree, pausing and resuming the coverage jobs itself;
- a line per family in the hourly `mt data health`.

A cutover repairs production.

## Value

trading-ui and trading-engine get correct `available` ranges and full `limit` reads for every symbol. The next time coverage strands history beyond its policy window, `mt-health.service` fails within the hour. For the minute family that guarantee is coverage against the 4h rollup; a stranding in the rollup itself is slice 163's (see "What this does not detect").

## Technical Scope

**Included**

- `market/maintenance/coverage_parity.py`: the parity check for both families over the judged range (see Data Flow).
- `mt data caggs rebuild-coverage --verify` is replaced by the parity check. It is read-only and prints a per-window table. The edge-only `verify_coverage` is deleted (D3).
- `mt data caggs repair-coverage --family F [--dry-run]`: takes the repair lock, pauses the family's coverage jobs, refreshes only the mismatched windows, re-checks them, and resumes the jobs.
- A `coverage parity minute` line and a `coverage parity daily` line in `mt data health`.
- `scripts/cutover_175_coverage_parity.py`: URL guards, a before report, `repair-coverage` for each family, an after report, and the API checks.
- A dated amendment to `140-arch.data-quality-operations.md`:
  - It replaces the coverage "accepted residual" paragraph.
  - It adds the coverage pair to the standing detector rule, describing the coverage repair (a refresh under a pause) separately from the rollup `repair` (drop, force-refresh, compress).
  - It names the standing rule's coverage trigger: a backfill or restatement older than the coverage policy window, not only raw chunk restructuring.
  - It records that the minute parity check stops at the 4h rollup, a deliberate departure from `COVERAGE_SOURCE_TABLE`'s whole-chain rule, because a raw count over 4.6 billion rows each hour is the scan slice 163 avoids.
  - It narrows the claim that `/api/v1/symbols` ranges "stay exact regardless of coverage lag": that holds for head lag, but a stranded coverage floor gives a wrong `available` start.
  - It adds `repair-coverage` to the `mt data caggs` operator commands, the two parity lines to the health sections, and `COVERAGE_REPAIR_LOCK_KEY` to the advisory-lock list in the concurrency section.
- Text corrections in these places:
  - `_CAGG_MAINTENANCE_STANDING_RULE`.
  - Runbook `310-coverage-cagg-rebuild.md`.
  - Runbook `300-cagg-maintenance-pausing.md` R2a, which still describes 365-day coverage buckets, and R2b, which says `alter_job` cannot pause `minute_coverage`. That was measured on TimescaleDB 2.21.3. On 2.29.1, which production and the test cluster run, `alter_job(..., scheduled => false)` pauses it: the slice 169 sweep fixture does exactly that, and its tests passed on 2026-11-23.
  - The `README.md` `mt data caggs` command list.
  - The `*_COVERAGE_REFRESH_START_OFFSET` docstrings, which say no tool detects or repairs it.
- The plan entry was amended on 2026-11-23 to match this design.

**Excluded**

- Refreshing coverage automatically after a backfill (D6).
- The four minute rollup caggs. Their `verify` and `repair` belong to slice 163 and do not change. The daily weekly, monthly and quarterly caggs are also excluded.
- Changing any policy `start_offset`.

## Dependencies

### Prerequisites

- Slice 163: `cagg_parity._TimeoutConnection`, plus `cagg_repair`'s job resolution by view name.
- Slice 168: `assert_cagg_fresh` and the coverage freshness check, which keeps owning the head.
- Slice 169: the 7-day coverage bucket, `rebuild_coverage`, `plan_windows`, and the pause pre-flight.
- Slices 172 and 173: `minute_coverage` is built over the eligible `minute_4hour_ohlcv`.
- Slice 919: `mt data health`, which `mt-health.timer` runs hourly at :50.

### Interfaces Required

- From `coverage_rebuild`: `plan_windows`, `SubWindow`, `CoverageFamily`, `family_view`, `family_source`, `assert_policies_paused`, `assert_coverage_index_scheduled`, `REBUILD_SUBWINDOW`, `REBUILD_STATEMENT_TIMEOUT`.
- `cagg_parity._TimeoutConnection` gains a `statement_timeout` keyword. Its default stays `MINUTE_CAGG_MAINTENANCE_STATEMENT_TIMEOUT`, so existing callers do not change. The two CLI commands use it; health does not (D5).

## Architecture

### Component Structure

- `market/maintenance/coverage_parity.py` (new, read-only, no mutation path):
  - `compute_coverage_parity(conn, family, target=CaggTarget.CURRENT, *, now=None) -> CoverageParity`. It takes a connection, and the caller owns the statement timeout: the CLI through `_TimeoutConnection`, health through `SET LOCAL` (D5).
  - `CoverageParity` holds the judged range, a list of `CoverageWindow(start, end, coverage_bars, source_bars)`, the `pending` windows as `list[CoverageWindow]` (the repair derives `SubWindow`s from them), and the empty-case reason if there is one. It has its own type rather than reusing `WindowCounts`, because `WindowCounts.raw_count` would hold a rollup total for the minute family.
  - `target` defaults to current and exists only so `rebuild-coverage --verify --target next` keeps working on pre-064 test fixtures. Migration 064 renamed the `_next` views, so on production `next` names no view.
- `market/maintenance/coverage_jobs.py` (new):
  - `COVERAGE_REPAIR_LOCK_KEY = 175_000_001`, which is clear of the existing keys 220_000_001, 220_000_002 and 262_000_001.
  - `coverage_repair_lock(conn)` is a context manager around `pg_try_advisory_lock`. It raises `CoverageLockHeld` when another session holds the key. `CoverageLockHeld` subclasses `PreflightError`, so both commands' existing exit-2 handler covers a lock refusal.
  - `coverage_jobs.py` imports nothing from `coverage_rebuild`, which imports it; its functions take a view name, and callers resolve it with `family_view`.
  - `paused_coverage_jobs(conn, view_name)` is a context manager. It resolves the family's refresh and columnstore jobs from the catalog by view name (`cagg_repair.resolve_cagg_jobs`) and pauses each with `alter_job(job_id, scheduled => false)`. On exit, in a `finally`, it resumes each with `scheduled => true` and reads the catalog back to confirm each one is scheduled.
  - `coverage_job_state(conn, view_name) -> CoverageJobState` is for health. One statement returns the family's unscheduled jobs and whether the lock is held, so a repair that starts or ends between two reads cannot give a false failure. The lock test reads `pg_locks` for `locktype = 'advisory'`, `database` = the current database's oid, `classid = 0`, `objid = COVERAGE_REPAIR_LOCK_KEY`, `objsubid = 1`. That is the single-bigint form for a key below 2³², and advisory keys are per database.
- `market/maintenance/coverage_rebuild.py`:
  - The sub-window refresh loop is extracted as `_refresh_windows(conn, view_name, windows, *, force, dry_run, progress, on_progress)`.
  - `rebuild_coverage` calls the loop and now also takes `coverage_repair_lock` after its pre-flight and only when not a dry run, then re-runs the pre-flight inside the lock, so a rebuild and a repair can never overlap. That position keeps the two `_FakeConn` unit tests in `test/unit/market/test_coverage_rebuild.py` valid: one raises before any query, the other raises in the pre-flight. Otherwise its behaviour does not change: the operator still pauses the jobs per runbook 310.
  - `repair_coverage(conn, family, windows: list[SubWindow], *, dry_run) -> RebuildResult`:
    - If `dry_run` is set, it returns before any lock, pause or pre-flight. A dry run never touches a job.
    - If `windows` is empty, it takes the lock and enters `paused_coverage_jobs` with an empty body, which resumes any job an earlier killed or failed repair left paused. It runs no pre-flight, so a repair with nothing pending cannot refuse on the parent.
    - Otherwise it takes `coverage_repair_lock`, enters `paused_coverage_jobs`, runs the pre-flight (`assert_policies_paused`, plus `assert_coverage_index_scheduled` for the minute family), and calls the loop with `force=True`.
    - Force is needed because the loop's resume shortcut, `_window_is_materialized`, treats any window with one row as done, and every stranded window has rows.
    - The lock is taken in this function, not in the CLI, so every caller holds it.
    - It returns `RebuildResult`. The re-check is the command's: `repair-coverage` recomputes parity over the whole judged range after the refresh (seconds, per D2) and exits 1 if any window is still PENDING.
  - `verify_coverage` is deleted.
- `cli/commands/coverage_report.py` (new, printer only, imports nothing from `data.py`): the per-window table and the summary line, used by both commands. It is a module of its own because `data.py` is already 4,086 lines.
- `cli/commands/data.py`: `repair-coverage` sits beside `rebuild-coverage` as a thin command. It resolves `_get_maintenance_url(ctx, exit_code=5)` (the job owner is needed for `alter_job`) and connects through `_TimeoutConnection(autocommit=True, statement_timeout=COVERAGE_PARITY_STATEMENT_TIMEOUT)`, so an interrupt cancels the server-side refresh. Each refresh window runs at `REBUILD_STATEMENT_TIMEOUT`, which the loop sets per window, and the command sets the parity timeout back before its re-check. Putting it here avoids an import cycle with a separate command module. Splitting `data.py` stays with issues #25 and #59.
- `cli/commands/health_coverage.py` (new): `check_coverage_parity(conn, family) -> HealthCheck`, wired into `gather` on the connection `gather` receives (D5).

### Data Flow

Per window, on the coverage bucket grid:

| Family | Coverage side | Source side |
|---|---|---|
| daily | `SUM(bars)` of `daily_coverage` | `COUNT(*)` of `daily_ohlcv` |
| minute | `SUM(bars)` of `minute_coverage` | `SUM(minute_count)` of `minute_4hour_ohlcv` |

**Judged range.** The range runs from the bucket that holds the source's first row up to `boundary`. `boundary` is the start of the first bucket that begins at or after `now − START_OFFSET`, where `START_OFFSET` is that family's `*_COVERAGE_REFRESH_START_OFFSET`. On 2026-11-23 that is 2025-11-24.

- Every bucket before `boundary` starts before the policy window, so the policy will never refresh it again. That is the zone that can strand, and the weekly table above shows this rule matches production.
- A bucket that has just crossed the boundary was last refreshed at most an hour earlier, so judging it does not flap.
- Inside the boundary, the policy re-materializes every invalidated bucket each hour. A policy that stops running is caught by the freshness check (a stalled head or an unscheduled refresh job) and by D5's job-state case. A policy that runs but skips one window while the head advances is caught by neither until that window crosses `boundary`, at most 365 days later. That residual is accepted.

`plan_windows` cuts the range into `REBUILD_SUBWINDOW` windows, which come out as 52 buckets (364 days) after snapping. It absorbs a short trailing remainder into the previous window, and widens only when the whole span is under two buckets, so only that case refreshes past `boundary`. Refreshing extra buckets is idempotent and harmless. Each window's totals are counted over `[window.start, min(window.end, boundary))`, so nothing inside the policy window is judged.

A window is DONE when the two totals are equal, and PENDING otherwise. Repair refreshes each PENDING window with `refresh_continuous_aggregate`, then recomputes parity for those windows only.

**Empty cases (explicit verdicts, not vacuous passes).**

- If the source is empty, the result is a pass with the reason `source empty`. A fresh install is legitimately empty.
- If the source is non-empty but none of it is older than `boundary`, the result is a pass with the reason `no history older than the refresh policy window`.

Both reasons are printed on the health line and in the table.

**What this does not detect.** The minute check compares coverage with its own parent, the 4h rollup. The rollups have their own policy, which looks back 10 days (`MINUTE_CAGG_REFRESH_START_OFFSET`). So a minute backfill older than 10 days strands in the rollup first, and coverage built from that rollup then matches it. That stranding is slice 163's: `caggs verify` detects it and `caggs repair` fixes it, and the standing rule requires them after minute restructuring. It is not checked hourly, because a raw `COUNT` over 4.6 billion minute rows every hour is the scan slice 163 avoids.

This stays as an open residual. An hourly rollup parity check is a follow-up candidate in the plan, with the same trigger as D6. On 2026-11-22 the rollup matched raw exactly for 2025.

`COVERAGE_SOURCE_TABLE` is unchanged. It names the source for the freshness edge, which is a different question.

### Exit codes

| Code | `rebuild-coverage --verify` | `repair-coverage` |
|---|---|---|
| 0 | every judged window DONE, or an empty-case pass | nothing pending (jobs resumed), or every window DONE after the refresh |
| 1 | at least one window PENDING | at least one window still PENDING after the refresh |
| 2 | a rebuild (not `--verify`) refused: pre-flight, or another session holds the repair lock | refused: the minute parent's refresh is paused, or another session holds the repair lock |
| 3 | — | a window's refresh failed (`CoverageRebuildError`). The jobs are still resumed. |
| 4 | — | a job could not be resumed or confirmed. The message names the job and the view. 4 takes precedence over 3: when both happen, the message names the failed window and the job left paused. |
| 5 | could not run: a database error, a statement timeout, or missing configuration | same |

Both commands catch `psycopg.Error` (which includes `QueryCanceled`) at the command boundary and exit 5. Missing configuration exits 5 too: `_resolve_url_or_exit` and `_get_maintenance_url` gain an `exit_code` keyword, default 1, so other commands are unchanged, and `rebuild-coverage`'s own missing-URL check moves from 1 to 5.

`--verify` no longer judges the head, so its exit 1 now means a PENDING window, not head lag. The head stays with the coverage freshness line in `mt data health` (slice 168), and runbook 310's post-rebuild step checks it there.

`caggs verify` (slice 163) exits 2 on a parity failure. That is a different command family and keeps its own code. Each command's help text states its codes.

### State Management

Parity is derived from content on every run, and nothing is recorded between runs. The only shared state is the repair lock, held for a whole `repair-coverage` or `rebuild-coverage` session.

`repair-coverage` states and what happens next in each:

0. Nothing PENDING: take the lock, resume every coverage job of the family, exit 0. No pre-flight and no refresh. This is what clears a job left paused by states 5 and 6.
1. Lock not acquired (a repair or a rebuild is running): exit 2, nothing paused.
2. Pausing either job fails: the `finally` resumes every job it resolved. Resuming a job that was never paused is a no-op. Exit 5.
3. Pre-flight fails (the minute parent is paused): the `finally` resumes the coverage jobs. Exit 2.
4. A refresh fails: the `finally` resumes both jobs. Exit 3.
5. Resume or read-back fails: exit 4, naming the job. The health line fails within the hour (D5).
6. The process is killed with SIGKILL or SIGTERM (Python's default SIGTERM handler does not unwind, so `finally` does not run): the jobs stay paused, and the lock is released when the session dies. The next hourly health run fails, naming the paused job and the command. Rerunning `repair-coverage` pauses (a no-op), repairs, and resumes.
7. Overlap: a second invocation cannot take the lock and exits 2.

**Resume is unconditional.** On exit, `repair-coverage` resumes every coverage job of the family, including one that was already paused when it started. That is what makes state 6 recoverable by rerunning.

- The only other reason to pause a coverage job is a `rebuild-coverage`, and that now holds the same lock, so a repair cannot run under it.
- An operator who pauses a coverage job by hand and has not started a rebuild yet would have it resumed by a repair that runs in the gap. Runbook 310 is updated to say so.

## Technical Decisions

### D1: Compare windows, not edges
Status: decided
- Per-window totals catch a hole in the middle, which an edge comparison cannot. The 2025 gap has a correct head and a correct tail.
- The windows come from `plan_windows`, so what `--verify` prints is exactly what `repair-coverage` refreshes. Rejected: the 70-day grid `cagg_parity` uses. It is anchored at 1970 rather than at `COVERAGE_BUCKET_ORIGIN`, so its windows would disagree by partial buckets.

### D2: Both sides are cheap, so no sampling
Status: decided
- Measured on production on 2026-11-22: the minute comparison took 3 s over 12,163 symbols (today's universe; the architecture's 5,871 is a 2026-08 count), and the daily comparison, which counts 71 M raw rows, took 26 s.
- Statement timeouts:

  | Constant | Value | Where it applies | Basis |
  |---|---|---|---|
  | `COVERAGE_PARITY_STATEMENT_TIMEOUT` | 90 s | the parity check, per family | over 3× the measured daily cost |
  | `REBUILD_STATEMENT_TIMEOUT` (existing) | 600 s | each repair window | the rebuild's existing per-window limit |

- Health budget: today's full run took 22.6 s on production (`sudo mt-run data health`, 2026-11-23). The two parity checks add about 30 s, so the run is about 53 s of `mt-health.service`'s `TimeoutStartSec=600`. Even with both parity checks at their 90 s ceiling, the run stays under 210 s.
- A timeout is reported as the check failing with the reason, never as a pass. In health, `check_coverage_parity` catches `QueryCanceled` on its own connection and returns a failing line.
- `data_health`'s handler is widened from `OperationalError | QueryCanceled` to `psycopg.Error`, so any other database error exits 2 ("could not run") instead of escaping as a traceback.

### D3: One check, two verbs
Status: decided
- `rebuild-coverage --verify` already exists, already takes `--family` and `--target`, and is already used by `test_cagg_repair_target_next.py` and runbook 310. It becomes the parity check. There is no separate `verify-coverage` command, and the plan entry was amended to match.
- `verify_coverage` is deleted. Its callers in `data.py`, the `--verify` path, the post-rebuild report and `_print_coverage_verification`, move to `compute_coverage_parity` and `coverage_report.py`.
- In `test/integration/test_coverage_rebuild_sweep.py`, the import and the four `verify_coverage` assertions are rewritten against `CoverageParity`. The sweep, resume, force and dry-run tests in the same module are kept and must still pass.
- `repair-coverage` is the new verb. It has no `--target`: migration 064 removed `minute_coverage_next`, so there is nothing to repair there.
- Rejected: adding `--granularity` values to the rollup `caggs verify`/`repair`. Those commands compare against raw minutes over a 70-day grid, and the coverage caggs share neither the unit nor the source.

### D4: Repair pauses the policies itself
Status: decided
- Refreshing a window while a policy also refreshes it is the slice 163 failure. So `repair_coverage` takes the lock, pauses the family's jobs, runs the pre-flight against the paused state, refreshes, and resumes the jobs, all in one function. No caller can skip the lock.
- Rejected: an opt-in `--pause-jobs` flag. A plain repair would pass the pre-flight under someone else's pause and outlive their resume.
- Rejected: repairing without pausing on the grounds that the stranded windows are older than the policy window. The boundary bucket can be refreshed by both.
- This supersedes, for `repair_coverage` only, the "refuse rather than pause" discipline in the `coverage_rebuild` module docstring and `cagg_repair.preflight`. That discipline exists because a pause buried in a tool is easy to leave behind after a crash. Here the lock, the unconditional resume, and D5's hourly job-state line bound that to one hour. `rebuild_coverage` and `cagg_repair` keep refusing, and the module docstring says which function pauses and why.

### D5: Health judges parity and coverage job state
Status: decided
- `mt data health` gains `coverage parity minute` and `coverage parity daily`.
- While the repair lock is held, each line passes with the reason `repair in progress`: a repair is fixing the windows, and the recommended command would exit 2.
- Otherwise each line fails, naming the reason and `repair-coverage --family F` as the fix, in either of two cases:
  - the first PENDING window, with its start, end and shortfall;
  - a refresh or columnstore job of that cagg is unscheduled while no session holds the repair lock (`coverage_job_state`).
- The existing freshness check already fails on an unscheduled refresh job (`NOT_SCHEDULED`) and keeps judging the head. The job-state case adds the columnstore job, which freshness does not read, and a message that names the repair command. The freshness line also fails while a repair legitimately holds the jobs paused; the job-state case does not.
- The message gives the command and where to run it: `run from the trading-data checkout: uv run mt data caggs repair-coverage --family F`, because the maintenance URL lives only in the checkout's `.env` (D6). Nothing in `src` knows the checkout path, so the message gives none.
- Wiring: `gather` calls `check_coverage_parity(conn, family)` for each family on the connection `gather` received, so it reads whatever database `gather` was given. Each check runs inside a savepoint (`conn.transaction()`) with `SET LOCAL statement_timeout = COVERAGE_PARITY_STATEMENT_TIMEOUT`, the pattern value parity uses, and sets the previous value back before the savepoint is released so later checks keep their own timeout. A `QueryCanceled` rolls the savepoint back (and the setting with it), the check returns a failing line, and the rest of `gather` runs. `test_gather_produces_a_session_mass_check_and_no_quota_check` patches it, the same way it patches value parity, and `test_cagg_repair_target_next.py`'s real `gather` runs it against its own throwaway database.

### D6: No automatic refresh after a backfill in this slice
Status: decided
- The root cause is that a backfill writes rows the policy will never revisit. The fix at the source is for the backfill to refresh the range it wrote. That puts a refresh inside the acquisition pass, where it races the policy and needs D4's pause discipline. That is a larger change, and it would live in the daily pass.
- This slice makes the failure loud and the repair one command: `uv run mt data caggs repair-coverage --family F`, run from the checkout because the maintenance URL lives only in the checkout's `.env`.
- Trigger for the follow-up: if a parity line fails on two separate days within 30 days of the cutover, the backfill refresh becomes the next slice. The plan records it as a candidate.

## Implementation Details

### Database / Storage Schema

No schema change and no migration. The caggs and policies are untouched. Repair calls `refresh_continuous_aggregate` over existing windows. `COVERAGE_PARITY_STATEMENT_TIMEOUT` is a new constant in `constants.py`, and `COVERAGE_REPAIR_LOCK_KEY` lives in `coverage_jobs.py`.

### Cutover script

`scripts/cutover_175_coverage_parity.py` takes its guards from `scripts/cutover_common.py` and follows the step-runner and top-level handler of `cutover_172_eligible_rollups.py`. It runs `mt` from the checkout, so `repair-coverage` reads the maintenance URL from the checkout's `.env`:

1. Guards: `verify_migrate_target` and `verify_same_database` refuse when the checkout's `.env` and `/etc/manta-trading.env` name different databases.
2. Rollup guard: `mt data caggs verify --granularity 4h --json`. Exit 2 (out of parity) stops the script and names the windows, because repairing coverage over a wrong rollup copies the error; `caggs repair` comes first. This is also the 2024 raw comparison the Overview lacks.
3. Before report: `rebuild-coverage --verify` for both families. Its exit code is recorded, not acted on. Exit 1 is expected here, and only 5 stops the script.
4. Repair: `repair-coverage --family minute`, then `--family daily`. Any non-zero exit stops the script, which reports the code and its meaning from the table above.
5. After report: `--verify` for both families. Anything but 0 stops the script. Then the two VIX.INDX API checks against `cutover_common.SERVE_URL`, which needs no credentials.
6. The report is written as a note under `user/notes/`.

The stop rules are unit-tested with `_mt` and the HTTP read stubbed, as `test/unit/test_cutover_172.py` does.

A top-level handler narrates any failure with its traceback. `--dry-run` runs the guards and the before report, passes `--dry-run` to `repair-coverage`, and changes nothing. It takes no lock and pauses no job.

**Order.** There is no migration, and the script runs from the checkout at the release tag. So the release runs the cutover first and deploys the health change second, with `deploy/install-production.sh --ref <tag>` as the `/release` skill does. The new health line never sees the pre-repair state on production.

## Integration Points

### Provides to Other Slices

- `repair-coverage` is the one-command repair when coverage strands beyond its policy window, including a coverage cagg recreated empty. A stranding in the minute rollups needs slice 163's `caggs repair` first.

### Consumes from Other Slices

- `rebuild_coverage`'s window planning and pre-flight. If the bucket width changes, `plan_windows` changes, and both commands follow it.

## Success Criteria

### Functional Requirements

- Test database setup:
  - The fixture writes source rows older than the judged boundary and leaves one of those windows unrefreshed.
  - Between steps it holds both coverage jobs paused, so no scheduler can refresh the stale window. `repair-coverage` resumes them as part of its contract, and the test re-pauses them before the next check.
  - With that setup, `rebuild-coverage --verify` exits 1 and names the window. `repair-coverage` exits 0, and `--verify` then exits 0.
- A database whose coverage matches its source exits 0, including when the buckets inside the policy window are unmaterialized.
- An empty source and a source with nothing older than the boundary each pass with their named reason.
- `repair-coverage` exits 2 while another session holds `COVERAGE_REPAIR_LOCK_KEY`, and also while `rebuild-coverage` runs.
- After a successful repair, and after an injected refresh failure (exit 3), both jobs are scheduled.
- `repair-coverage --dry-run` lists the PENDING windows and leaves every job's `scheduled` flag unchanged.
- `mt data health`:
  - It fails with the family and window named when parity fails.
  - It fails naming the job when a coverage job is paused and no session holds the lock, and it passes while the lock is held.
  - A parity statement timeout gives a failing line, and a `ProgrammingError` exits 2, not a traceback.
- Production: after the cutover, `rebuild-coverage --verify` exits 0 for both families.

### Technical Requirements

- The parity module has no mutation path.
- Parity fixtures use the real shape of both sources: `daily_ohlcv` rows, and `minute_4hour_ohlcv` with `minute_count`.
- `test_cagg_repair_target_next.py` and runbook 310's `next` step keep working against parity.
- `test/load/test_167_data_status_nfr.py`, the `data_status` NFR test, is run in the slice's test pass. The repair adds back the stranded weekly rows for about 1,200 symbols per family, a small fraction of each cagg. Its recorded number must stay under that test's `_NFR_SECONDS`, 3.9 s (half the 7.8 s pre-167 raw scan). The test is run by hand: CI runs no test tier, so the NFR can regress between hand runs. This is a recorded exception to the rule that a load test needs a CI gate: `.github/workflows/ci.yml` has no test job, and the load tier needs the test cluster, which CI cannot reach. Scheduled integration and load runs are issue #32.
- Ruff and mypy are clean on touched files. No new module is over about 300 lines.

### Integration Requirements

- `/api/v1/symbols/VIX.INDX` reports `available.1d` from 1990-01-02, and `/api/v1/bars/VIX.INDX?granularity=1d&limit=5` returns 5 bars.
- Both coverage jobs are scheduled again after the cutover, and `minute_4hour_ohlcv`'s refresh was never paused.

### Verification Walkthrough

Run from the trading-data checkout (`~/source/repos/manta/trading-data`) on manta9000, as `manta`. Steps 1 and 2a are read-only and were run on 2026-11-25 against production from the slice branch. Steps 2b to 5 are the Phase 7 release.

1. **Before state, read-only.**

   ```bash
   uv run mt data caggs rebuild-coverage --family minute --verify; echo "exit $?"
   uv run mt data caggs rebuild-coverage --family daily --verify; echo "exit $?"
   ```

   Each prints a table headed `Coverage parity: <view> vs <source>`, one row per window (`start end coverage source shortfall status`), then a summary line. Both exit 1. Measured on 2026-11-25:
   - minute: `minute_coverage: 21 of 22 windows DONE`. The one PENDING window is `2024-12-02 .. 2025-12-01`, shortfall 390,100,152 bars. It holds December 2024 and most of 2025, which is the design's "2025 is 80% short, 2024 is 9% short".
   - daily: `daily_coverage: 0 of 99 windows DONE`, every window from `1927-12-26` to `2025-12-01`. **Correction to this design's expectation** (only the windows holding November 2025): the short symbols are the `.INDX` symbols, whose history was backfilled after their buckets were last refreshed. Checked by hand: in 1928 the only difference is `GSPC.INDX`, absent from `daily_coverage`; in `2024-08-26 .. 2025-08-25`, 1,009 symbols are short (938 absent entirely), none are over, and the shortfall is 232,909. The repair refreshes all 99 windows.

2. **Cutover.**
   a. `uv run python scripts/cutover_175_coverage_parity.py --dry-run` runs the guards (it reads `/etc/manta-trading.env` without sudo), the 4h rollup guard, the before reports and `repair-coverage --dry-run` for both families. It exits 0, prints `report written to project-documents/user/notes/<date>-175-cutover.md — PASS`, and changes nothing: every coverage job's `scheduled` flag is unchanged (`SELECT hypertable_name, proc_name, scheduled FROM timescaledb_information.jobs WHERE hypertable_name IN ('minute_coverage','daily_coverage','minute_4hour_ohlcv')` all `t`). The 2026-11-25 dry-run report is kept as `2026-11-25-175-cutover-dry-run.md`.
   b. From the checkout at the release tag, before the deploy: `uv run python scripts/cutover_175_coverage_parity.py`. Each `repair-coverage` prints the before table, one `[i/N] [start .. end) refreshed` line per window, then `Refreshed N window(s) of <view> ... jobs resumed. Re-check:` and the after table. Coverage freshness reads stale while a repair holds the jobs paused. The script exits 0 with PASS and the report lists every job `scheduled`.
3. `uv run mt data caggs rebuild-coverage --family minute --verify` and `--family daily --verify` each exit 0, with the summary `N of N windows DONE`.
4. `curl -s http://127.0.0.1:8100/api/v1/bars/VIX.INDX?granularity=1d\&limit=5 | jq '.bars | length'` prints `5`, and `curl -s http://127.0.0.1:8100/api/v1/symbols/VIX.INDX | jq -r '.available["1d"].start'` prints `1990-01-02`. The cutover's `api` step makes the same two checks.
5. After the deploy, `sudo mt-run data health` shows `coverage parity minute` and `coverage parity daily` passing, each with `N window(s) before <boundary> match <source>`.

Caveats:
- `repair-coverage` needs `MT_TIMESCALE_MAINTENANCE_URL` (the job owner) from the checkout's `.env`; without it the command exits 5.
- A `repair-coverage` killed by SIGKILL or SIGTERM leaves the family's coverage jobs paused. The next hourly health run fails on it, naming the job; rerunning `repair-coverage --family F` resumes them even when nothing is pending.
- Rich wraps long error lines at the terminal width, so grep the command's output with the wrapping in mind.

## Risk Assessment

- A repair refresh over a 364-day window is a large read of a rollup. `rebuild_coverage` measured about half a second per window for the same shape. The minute family reads the 4h rollup, not raw minutes, under the existing 600 s per-window timeout.
- A killed repair leaves jobs paused. The lock releases with the session, health names the paused job within the hour, and rerunning the same command restores the jobs.

## Implementation Notes

### Development Approach

1. `coverage_parity.py` and the `_TimeoutConnection` timeout keyword, with the integration test (partial refresh on a throwaway database, jobs paused).
2. `coverage_jobs.py`, extract the refresh loop, add `repair_coverage`, and add the lock to `rebuild_coverage`.
3. `repair-coverage`, `rebuild-coverage --verify` on parity, `coverage_report.py`, delete `verify_coverage`, rewrite the sweep tests, and the exit-5 path.
4. The health check, its pure-function unit tests, the `gather` test patch, and the widened handler.
5. The cutover script, then a dry run on production.
6. The architecture amendment, the standing rule text, runbooks 300 and 310, and the docstrings. `docs/api/reference.md` and `agents.md` do not change, because no response shape changes.

### Special Considerations

- Production reads for the check are read-only. The repair is the only writer.
- While a repair holds the jobs paused, `cagg_freshness` reads the paused job as stale. So `mt data status`, `/api/v1/status`, `/api/v1/health`, and the existing health freshness line report the coverage caggs stale until the jobs resume. The repair takes minutes, and the cutover report notes the window.
- The DB session timezone is America/Denver. Window arithmetic is in UTC throughout, as `plan_windows` documents, and ad hoc production checks need `timezone=UTC` (a Denver-session `generate_series` drifts an hour at each DST change).
