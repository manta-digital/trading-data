---
docType: slice-design
slice: coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history
project: trading-data
parent: user/architecture/140-slices.data-quality-operations.md
dependencies: [163, 168, 169, 172, 173, 919]
interfaces: []
dateCreated: 20261122
dateUpdated: 20261123
status: not_started
---

# Slice Design: Coverage Cagg Parity

## Overview

`minute_coverage` and `daily_coverage` hold one row per symbol per 7-day bucket: how many bars the symbol has in that week, plus the first and last bucket. `data_status`, the `available` ranges on `/api/v1/symbols`, and every `limit` read on `/api/v1/bars` are anchored on them.

Each is refreshed by a policy that looks back 365 days (`*_COVERAGE_REFRESH_START_OFFSET`) and no further. Rows written or restated before that boundary are never counted. Nothing notices. The policy reports Success, the cagg is non-empty, and `assert_cagg_fresh` compares only the newest edge, so a hole in the middle passes ([issue #18](https://github.com/manta-digital/trading-data/issues/18)).

This is live on production. Measured read-only on 2026-11-22:

- `minute_coverage` holds 4.21 billion minutes. The `minute_4hour_ohlcv` rollup it is built from holds 4.61 billion. 2025 is 80% short (88 M of 443 M) and 2024 is 9% short. Every earlier year matches. 1,168 symbols have coverage that starts later than their data. The bars themselves are intact: 2025 raw `minute_ohlcv` equals the 4h rollup exactly (442,759,926).
- `daily_coverage` is short for 1,234 symbols, and 1,042 of them start later than their data. For those symbols `available.1d` is wrong and `limit` reads return too few bars. This is the VIX.INDX case from #18, where `limit=5` returned 4.

The slice adds three things:

- a check that compares each coverage window older than the policy boundary against its source;
- a repair that refreshes only the windows that disagree, with the job pausing built in;
- a line per family in the hourly `mt data health`, so the next stranding fails a unit instead of being found by a client.

A cutover repairs production.

## Value

trading-ui and trading-engine get correct `available` ranges and full `limit` reads for every symbol. The next stranding fails `mt-health.service` within the hour.

## Technical Scope

**Included**

- `market/maintenance/coverage_parity.py`: the parity check for both families over the judged range (see Data Flow).
- `mt data caggs rebuild-coverage --verify` is replaced by the parity check. It is read-only and prints a per-window table. The edge-only `verify_coverage` is deleted (D3).
- `mt data caggs repair-coverage --family F [--target current|next] [--dry-run] [--pause-jobs]`: refreshes only the mismatched windows, then re-checks them.
- A `coverage parity minute` line and a `coverage parity daily` line in `mt data health`.
- `scripts/cutover_175_coverage_parity.py`: a thin wrapper that runs the URL guards, writes a before report, runs `repair-coverage --pause-jobs` for each family, writes an after report, and checks the API.
- Text corrections in these places:
  - A dated architecture amendment to `140-arch.data-quality-operations.md`. It replaces the "accepted residual" paragraph and adds the coverage pair to the standing detector rule.
  - `_CAGG_MAINTENANCE_STANDING_RULE`.
  - Runbook `310-coverage-cagg-rebuild.md`.
  - The `*_COVERAGE_REFRESH_START_OFFSET` docstrings, which currently say "no tool detects or repairs it".

**Excluded**

- Refreshing coverage automatically after a backfill (D6).
- The four minute rollup caggs. Their `verify` and `repair` belong to slice 163 and do not change. The daily weekly, monthly and quarterly caggs are also excluded.
- Changing any policy `start_offset`.

## Dependencies

### Prerequisites

- Slice 163: `cagg_parity._TimeoutConnection` and `WindowCounts`, plus `cagg_repair`'s job resolution by view name.
- Slice 168: `assert_cagg_fresh` and the coverage freshness check, which keeps owning the head.
- Slice 169: the 7-day coverage bucket, `rebuild_coverage`, `plan_windows`, and the pause pre-flight.
- Slices 172 and 173: `minute_coverage` is built over the eligible `minute_4hour_ohlcv`.
- Slice 919: `mt data health`, which `mt-health.timer` runs hourly at :50.

### Interfaces Required

- From `coverage_rebuild`: `plan_windows`, `SubWindow`, `CoverageFamily`, `family_view`, `family_source`, `assert_policies_paused`, `assert_coverage_index_scheduled`, `REBUILD_SUBWINDOW`, `REBUILD_STATEMENT_TIMEOUT`.
- `cagg_parity._TimeoutConnection` gains a `statement_timeout` keyword. Its default stays `MINUTE_CAGG_MAINTENANCE_STATEMENT_TIMEOUT`, so existing callers do not change.

## Architecture

### Component Structure

- `market/maintenance/coverage_parity.py` (new, read-only, no mutation path):
  - `compute_coverage_parity(conninfo, family, target, *, statement_timeout) -> CoverageParity`.
  - `CoverageParity` holds the judged range, a list of per-window `WindowCounts`, and the `pending` windows as `list[SubWindow]`.
  - It opens its own `_TimeoutConnection`. The `WindowCounts` field that holds the source total is filled from the family's source as given in the Data Flow table. For the minute family that is the 4h rollup, and the printed table labels it `source`, not `raw`.
- `market/maintenance/coverage_rebuild.py`:
  - The sub-window refresh loop is extracted as `_refresh_windows(conn, view_name, windows, *, force, dry_run, on_progress)`. `rebuild_coverage` calls it with no behaviour change.
  - `repair_coverage(conn, family, target, windows: list[SubWindow], *, dry_run) -> RebuildResult` calls the pre-flight itself (`assert_policies_paused`, plus `assert_coverage_index_scheduled` for the minute family). It then calls the loop with `force=True`. Force is needed because the loop's resume shortcut, `_window_is_materialized`, treats any window with one row as done, and every stranded window has rows.
  - `verify_coverage` is deleted.
- `market/maintenance/coverage_jobs.py` (new): `paused_coverage_jobs(conn, family, target)` is a context manager. In order, it:
  1. takes the repair lock;
  2. resolves the family's refresh and columnstore jobs from the catalog by view name;
  3. pauses them;
  4. on exit, in a `finally`, resumes every job it resolved and reads the catalog back to confirm each one is scheduled.
- `cli/commands/caggs_coverage.py` (new, registered on `caggs_app`): `repair-coverage`. It connects with `_get_maintenance_url`, through `_TimeoutConnection(autocommit=True, statement_timeout=REBUILD_STATEMENT_TIMEOUT)`, so an interrupt cancels the server-side refresh. `rebuild-coverage --verify` in `data.py` calls `compute_coverage_parity` and the same printer, which lives in this module.
- `cli/commands/health_coverage.py` (new): `check_coverage_parity(settings, family) -> HealthCheck`, wired into `gather`.

### Data Flow

Per window, on the coverage bucket grid:

| Family | Coverage side | Source side |
|---|---|---|
| daily | `SUM(bars)` of `daily_coverage` | `COUNT(*)` of `daily_ohlcv` |
| minute | `SUM(bars)` of `minute_coverage` | `SUM(minute_count)` of `minute_4hour_ohlcv` |

**Judged range.** It runs from the bucket that holds the source's first row to `boundary`. `boundary` is the start of the last whole bucket that ends at or before `now − START_OFFSET − COVERAGE_BUCKET_INTERVAL`, where `START_OFFSET` is that family's existing `*_COVERAGE_REFRESH_START_OFFSET`. The range is cut by `plan_windows` into `REBUILD_SUBWINDOW` sub-windows, which come out as 52 buckets (364 days) after snapping. The last window is cut at `boundary`.

The check judges only history older than the policy boundary, because that is the only place stranding can happen.

- Inside the boundary, the policy re-materializes every invalidated bucket each hour. A gap there means the policy is failing, which the freshness check (slice 168) and the job state owned by `paused_coverage_jobs` catch.
- The extra bucket of margin keeps the boundary bucket out of the judged range. The policy is still reaching that bucket, so judging it could flap.

So the check needs no settle constant, and late writes into recent buckets cannot make it flap. The 2024 and 2025 holes are both inside the judged range: on 2026-11-23 the boundary falls in early November 2025.

A window is DONE when the two totals are equal, and PENDING otherwise. Repair refreshes each PENDING window with `refresh_continuous_aggregate`, which is idempotent, then recomputes parity for those windows only.

**Empty cases (explicit verdicts, not vacuous passes).**

- If the source is empty, the result is a pass with the reason `source empty`. A fresh install is legitimately empty.
- If the source is non-empty but none of it is older than `boundary`, the result is a pass with the reason `no history older than the refresh policy window`. All of that data is in the policy's range.

Both reasons are printed on the health line and in the table, so a pass with nothing judged is visible.

**Minute source.** The minute check compares coverage against its own parent, the 4h rollup. It cannot see a hole in the rollup itself, because that hole is copied into coverage. The rollup is checked against raw minutes by slice 163's `caggs verify`, which is not run hourly. That stays as it is. A raw `COUNT` over 4.6 billion minute rows every hour is the expensive scan 163 already avoids. On 2026-11-22 the rollup matched raw exactly for 2025.

`COVERAGE_SOURCE_TABLE` is unchanged. It names the source for the freshness edge, which is a different question.

### Exit codes

`repair-coverage` and `rebuild-coverage --verify` use the codes `rebuild-coverage` already has, which the cutover scripts branch on:

| Code | `rebuild-coverage --verify` | `repair-coverage` |
|---|---|---|
| 0 | every judged window DONE, or an empty-case pass | every refreshed window now DONE |
| 1 | at least one window PENDING | at least one window still PENDING after its refresh |
| 2 | — | refused: pre-flight failed (jobs scheduled without `--pause-jobs`, or the minute parent's refresh paused), or another repair holds the lock |
| 3 | — | a window's refresh failed (`CoverageRebuildError`). Jobs paused by `--pause-jobs` are still resumed. |
| 4 | — | `--pause-jobs` could not resume or confirm a job. The message names the job and the view. |

`caggs verify` (slice 163) exits 2 on a parity failure. That is a different command family and keeps its own code. Its help text and the coverage commands' help text each state their codes.

### State Management

Parity is derived from content on every run, and nothing is recorded between runs. The only shared state is the repair lock: `pg_try_advisory_lock(COVERAGE_REPAIR_LOCK_KEY)`, held for the whole repair session.

Cutover states and what happens next in each:

1. Lock not acquired: exit 2, nothing paused.
2. Pausing the first job fails: the `finally` resumes every job it resolved, which is a no-op for the job that was never paused. Exit 2.
3. Pausing the second job fails: same as 2. The first job is resumed.
4. A refresh fails: the `finally` resumes both jobs. Exit 3.
5. Resume or read-back fails: exit 4, naming the job. The health line fails within the hour (D5).
6. The process is killed (SIGKILL): the jobs stay paused and the lock is released when the session dies. The next hourly health run fails, naming the paused job (D5). Rerunning `repair-coverage --pause-jobs` pauses (a no-op), repairs, and resumes.
7. Overlap: the second invocation cannot take the lock and exits 2, so the first run's `finally` never resumes jobs under a running refresh.

## Technical Decisions

### D1: Compare windows, not edges
Status: decided
- Per-window totals catch a hole in the middle, which an edge comparison cannot. The 2025 gap has a correct head and a correct tail.
- The windows come from `plan_windows`, so what `--verify` prints is exactly what `repair-coverage` refreshes. Rejected: the 70-day grid `cagg_parity` uses. It is anchored at 1970 rather than at `COVERAGE_BUCKET_ORIGIN`, so its windows would disagree by partial buckets.

### D2: Both sides are cheap, so no sampling
Status: decided
- Measured on production on 2026-11-22: the minute comparison took 3 s over 12,163 symbols (today's universe; the architecture's 5,871 is a 2026-08 count), and the daily comparison, which counts 71 M raw rows, took 26 s. Neither needs sampling or an incremental scheme.
- Statement timeouts:

  | Constant | Value | Where it applies | Basis |
  |---|---|---|---|
  | `COVERAGE_PARITY_STATEMENT_TIMEOUT` | 90 s | the parity check, per family | over 3× the measured daily cost |
  | `REBUILD_STATEMENT_TIMEOUT` (existing) | 600 s | each repair window | the rebuild's existing per-window limit |

  Both families together stay under 180 s, inside `mt-health.service`'s `TimeoutStartSec=600`.
- A timeout is reported as the check failing with the reason, never as a pass. In health, `check_coverage_parity` catches `QueryCanceled` on its own connection and returns a failing line. Other psycopg errors propagate to the existing handler and exit 2 ("could not run"). That is an honest outcome for an unexpected database error.

### D3: One check, two verbs
Status: decided
- `rebuild-coverage --verify` already exists, already takes `--family` and `--target`, and is already used by the `next` test and runbook 310. It becomes the parity check. The edge-only `verify_coverage` is deleted, and its tests are rewritten against parity. The post-rebuild report prints the parity table instead of edges. There is no separate `verify-coverage` command.
- `repair-coverage` is the new verb. #18 asks for the coverage caggs to be reachable by a verify and a repair, and this gives them both, under names that say what they cover.
- Rejected: adding `--granularity` values to the rollup `caggs verify`/`repair`. Those commands compare against raw minutes over a 70-day grid, and the coverage caggs share neither the unit nor the source.

### D4: Repair needs the policies paused, and the command can do the pausing
Status: decided
- `repair-coverage` runs the same pre-flight as `rebuild-coverage`. It refuses unless the target cagg's jobs are paused. For the minute family it also refuses unless `minute_4hour_ohlcv`'s refresh is scheduled. A refresh racing a policy refresh is the slice 163 failure.
- `--pause-jobs` wraps the repair in `paused_coverage_jobs`: lock, pause, repair, resume in a `finally`, then read back. This is the single path for every repair, both the cutover and the next stranding. The cutover script is a thin wrapper around it.
- Rejected: repairing without pausing on the grounds that the stranded windows are older than the policy window. A window near the boundary can be refreshed by both.

### D5: Health judges parity and coverage job state
Status: decided
- `mt data health` gains `coverage parity minute` and `coverage parity daily`.
- Each line fails, naming the reason, in either of two cases:
  - the first PENDING window, with its start, end and shortfall;
  - a refresh or columnstore job of that cagg is unscheduled while nobody holds `COVERAGE_REPAIR_LOCK_KEY` (checked in `pg_locks`).
- The second case catches a job left paused by a killed repair within the hour. The freshness check would take about 7 days to trip on it, because `COVERAGE_CONTENT_STALENESS` is 7 d 4 h. The existing freshness check is unchanged and keeps judging the head.
- Wiring: `gather` calls `check_coverage_parity(settings, family)` for each family. Each call opens its own `_TimeoutConnection` from `settings.timescale_db_url`, which is read-only work. `test_gather_produces_a_session_mass_check_and_no_quota_check` patches it, the same way it patches value parity.
- Hourly load: two read-only scans, about 30 s of one backend per hour, alongside the daemon. That is accepted. The architecture states no NFR for this path.

### D6: No automatic refresh after a backfill in this slice
Status: decided
- The root cause is that a backfill writes rows the policy will never revisit. The fix at the source is for the backfill to refresh the range it wrote. That puts a refresh inside the acquisition pass, where it races the policy and needs D4's pause discipline. That is a larger change, and it would live in the daily pass.
- This slice makes the failure loud (health) and the repair one command: `uv run mt data caggs repair-coverage --family F --pause-jobs`, run from the checkout because the maintenance URL lives only in the checkout's `.env`. Health names the command in its failure line.
- Trigger for the follow-up: if the parity line fails on two separate days within 30 days of the cutover, the backfill refresh becomes the next slice. The plan records it as a candidate.

## Implementation Details

### Database / Storage Schema

No schema change and no migration. The caggs and policies are untouched. Repair calls `refresh_continuous_aggregate` over existing windows. `COVERAGE_REPAIR_LOCK_KEY` and `COVERAGE_PARITY_STATEMENT_TIMEOUT` are new constants in `constants.py`.

### Cutover script

`scripts/cutover_175_coverage_parity.py` follows `cutover_174_calendar.py`:

1. Guards: `verify_migrate_target` and `verify_same_database` refuse when the checkout's `.env` and `/etc/manta-trading.env` name different databases.
2. Before report: `rebuild-coverage --verify` for both families.
3. Repair: `repair-coverage --family minute --pause-jobs`, then the same for `daily`. Each runs as the owner through `_mt(..., as_owner=True)`. The script stops at the first non-zero exit code and reports it.
4. After report: `--verify` for both families, then the two VIX.INDX API checks.
5. The report is written as a note under `user/notes/`.

A top-level handler narrates any failure with its traceback. `--dry-run` passes through to `repair-coverage` and changes nothing.

**Order.** There is no migration, and the script runs from the checkout at the release tag. So the release runs the cutover first and deploys the health change second. The new health line never sees the pre-repair state on production.

## Integration Points

### Provides to Other Slices

- `repair-coverage --pause-jobs` is the one-command repair for any later stranding, including a coverage cagg recreated empty.

### Consumes from Other Slices

- `rebuild_coverage`'s window planning and pre-flight. If the bucket width changes, `plan_windows` changes, and both commands follow it.

## Success Criteria

### Functional Requirements

- Test database setup:
  - The fixture pauses both coverage jobs, so no scheduler can refresh the stale window mid-test.
  - It writes source rows older than the judged boundary and leaves one older window unrefreshed.
  - With that setup, `rebuild-coverage --verify` exits 1 and names the window. `repair-coverage` exits 0, and `--verify` then exits 0.
- A database whose coverage matches its source exits 0, including when the buckets inside the policy window are unmaterialized.
- An empty source and a source with nothing older than the boundary each pass with their named reason.
- `repair-coverage` without `--pause-jobs` exits 2 with a named reason when the target's jobs are scheduled. It also exits 2 when another session holds the lock.
- `--pause-jobs` leaves both jobs scheduled after a successful repair and after a failed refresh (exit 3).
- `mt data health` fails with the family and window named when parity fails. It fails naming the job when a coverage job is paused and no repair holds the lock. It passes otherwise. A parity statement timeout gives a failing line, not an aborted run.
- Production: after the cutover, `rebuild-coverage --verify` exits 0 for both families.

### Technical Requirements

- The parity module has no mutation path.
- Parity fixtures use the real shape of both sources: `daily_ohlcv` rows, and `minute_4hour_ohlcv` with `minute_count`.
- The `rebuild-coverage --verify --target next` test (`test_cagg_repair_target_next.py`) and runbook 310's `next` step keep working against parity.
- Ruff and mypy are clean on touched files. No new module is over about 300 lines.

### Integration Requirements

- `/api/v1/symbols/VIX.INDX` reports `available.1d` from 1990-01-02, and `/api/v1/bars/VIX.INDX?granularity=1d&limit=5` returns 5 bars.
- Both coverage jobs are scheduled again after the cutover, and `minute_4hour_ohlcv`'s refresh was never paused.

### Verification Walkthrough

1. On production before the cutover, `uv run mt data caggs rebuild-coverage --family minute --verify` prints the 2024 and 2025 windows as PENDING and exits 1. Likewise for `--family daily`.
2. `uv run python scripts/cutover_175_coverage_parity.py --dry-run` prints the windows it would refresh and changes nothing. Without `--dry-run` it repairs and prints its report path.
3. `--verify` exits 0 for both families.
4. `curl .../api/v1/bars/VIX.INDX?granularity=1d&limit=5` returns 5 bars, and `.../symbols/VIX.INDX` shows `available.1d` from 1990-01-02.
5. After the deploy, `sudo mt-run data health` shows both coverage parity lines passing.

## Risk Assessment

- A repair refresh over a 364-day window is a large read of a rollup. `rebuild_coverage` measured about half a second per window for the same shape. The minute family reads the 4h rollup, not raw minutes, under the existing 600 s per-window timeout.
- A killed repair leaves jobs paused. The lock releases with the session, health names the paused job within the hour, and rerunning the same command restores the jobs.

## Implementation Notes

### Development Approach

1. `coverage_parity.py` and the `_TimeoutConnection` timeout keyword, with the integration test (partial refresh on a throwaway database, jobs paused).
2. Extract the refresh loop, add `repair_coverage`, add `coverage_jobs.py`.
3. `repair-coverage`, `rebuild-coverage --verify` on parity, delete `verify_coverage` and rewrite its tests.
4. The health check, its pure-function unit tests, and the `gather` test patch.
5. The cutover script, then a dry run on production.
6. The architecture amendment, the standing rule text, runbook 310, and the docstrings. `docs/api/reference.md` and `agents.md` do not change, because no response shape changes.

### Special Considerations

- Production reads for the check are read-only. The repair is the only writer.
- The DB session timezone is America/Denver. Window arithmetic is in UTC throughout, as `plan_windows` documents.
