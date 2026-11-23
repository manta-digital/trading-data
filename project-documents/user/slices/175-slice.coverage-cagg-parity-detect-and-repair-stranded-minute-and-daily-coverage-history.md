---
docType: slice-design
slice: coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history
project: trading-data
parent: user/architecture/140-slices.data-quality-operations.md
dependencies: [169, 172, 173, 919]
interfaces: []
dateCreated: 20261122
dateUpdated: 20261122
status: not_started
---

# Slice Design: Coverage Cagg Parity

## Overview

`minute_coverage` and `daily_coverage` hold one row per symbol per 7-day bucket: how many bars the symbol has in that week, and the first and last bucket. `data_status`, the `available` ranges on `/api/v1/symbols`, and every `limit` read on `/api/v1/bars` anchor on them.

Both are refreshed by a policy that looks back 365 days and no further. Data written or restated older than that is never counted. Nothing notices: the policy reports Success, the cagg is non-empty, and `assert_cagg_fresh` compares only the newest edge, so a hole in the middle passes ([issue #18](https://github.com/manta-digital/trading-data/issues/18)).

This is live on production. Measured read-only on 2026-11-22:

- `minute_coverage` holds 4.21 billion minutes against 4.61 billion in the `minute_4hour_ohlcv` rollup it is built from. 2025 is 80% short (88 M of 443 M), 2024 is 9% short, every earlier year matches. 1,168 symbols have coverage that starts later than their data.
- `daily_coverage` is short for 1,234 symbols, and 1,042 of them start later than their data. For those, `available.1d` is wrong and `limit` reads return too few bars. This is the VIX.INDX case from #18: `limit=5` returned 4.

The slice adds a check that compares each coverage window against its source, a command to repair only the windows that disagree, a line in the hourly `mt data health` so a future hole fails a unit instead of waiting to be noticed, and a cutover that repairs production.

## Value

- trading-ui and trading-engine get correct `available` ranges and full `limit` reads for every symbol, including the 904 index symbols backfilled on 2026-11-19.
- `data_status` coverage counts become true again.
- The next stranding fails `mt-health.service` the same hour, instead of being found by a client.

## Technical Scope

**Included**

- A coverage parity check (`coverage_parity.py`) for both families, over the same 365-day, bucket-aligned windows `rebuild_coverage` already sweeps.
- `mt data caggs verify-coverage`: read-only, per-window table, exit 1 on any mismatch.
- `mt data caggs repair-coverage`: refreshes only the mismatched windows, re-checks, exit 1 if anything still disagrees.
- `mt data caggs rebuild-coverage --verify` switches from its edge-only check to the same parity check.
- A coverage-parity check in `mt data health`.
- `scripts/cutover_175_coverage_parity.py`: repairs production end to end, pausing and resuming the coverage jobs itself, and writes a before/after report.
- Runbook `310-coverage-cagg-rebuild.md` and the `COVERAGE_*_START_OFFSET` docstrings state what is detected and how it is repaired.

**Excluded**

- Refreshing coverage automatically after a backfill. See D6.
- The four minute rollup caggs (their `verify`/`repair` is slice 163 and unchanged) and the daily weekly/monthly/quarterly caggs.
- Changing the policy `start_offset`.

## Dependencies

### Prerequisites

- Slice 169 (coverage caggs at the 7-day bucket, `rebuild_coverage`, `plan_windows`, the pause pre-flight).
- Slices 172 and 173 (`minute_coverage` is built over the eligible `minute_4hour_ohlcv`).
- Slice 919 (`mt data health`, run hourly at :50 by `mt-health.timer`).

### Interfaces Required

- `coverage_rebuild`: `plan_windows`, `SubWindow`, `CoverageFamily`, `family_view`, `family_source`, `assert_policies_paused`, `assert_coverage_index_scheduled`.
- `cagg_parity._TimeoutConnection`: statement timeout and cancel the server-side backend on interrupt.
- `health.py` check pattern: pure measurement function, one-line verdict, named threshold in `constants.py`.

## Architecture

### Component Structure

- `market/maintenance/coverage_parity.py` (new): `compute_coverage_parity(conninfo, family, target)` returns per-window `WindowCounts` (the existing dataclass). It is read-only and has no mutation path, like `cagg_parity`.
- `market/maintenance/coverage_rebuild.py`: gains `repair_coverage(conn, family, windows)`, the existing sub-window refresh loop pointed at a given list of windows instead of every window. `rebuild_coverage` is refactored to call the same loop; no behaviour change.
- `cli/commands/data.py`: `verify-coverage` and `repair-coverage` beside `rebuild-coverage`. The file is already over 4,000 lines (issues #25 and #59), so the new commands go in a new module registered on the same `caggs_app`.
- `cli/commands/health_coverage.py` (new): the health check, one function per rule, like `health_backup.py`.

### Data Flow

Per window `[start, end)` on the coverage bucket grid:

| Family | Coverage side | Source side |
|---|---|---|
| daily | `SUM(bars)` of `daily_coverage` | `COUNT(*)` of `daily_ohlcv` |
| minute | `SUM(bars)` of `minute_coverage` | `SUM(minute_count)` of `minute_4hour_ohlcv` |

A window is DONE when the two are equal and PENDING otherwise. The judged range ends at the start of the last bucket that closed at least `COVERAGE_PARITY_SETTLE` ago; the trailing open bucket is never judged, because the engine does not materialize it.

Repair refreshes each PENDING window with `refresh_continuous_aggregate`, which is idempotent, then recomputes parity for those windows only.

### State Management

None added. Parity is derived from content each run; nothing is recorded between runs. The cutover report is a committed note under `user/notes/`, as for #83 and 174.

## Technical Decisions

### D1 — Compare windows, not edges
Status: decided
- Per-window totals catch a hole in the middle, which edge comparison cannot (the 2025 gap above has a correct head and a correct tail).
- Windows are the 365-day, bucket-aligned windows `plan_windows` already produces, so what `verify-coverage` prints is exactly what `repair-coverage` refreshes. Rejected: the 70-day grid `cagg_parity` uses, which does not align to the 7-day coverage bucket and would make windows disagree by partial buckets.

### D2 — Both sides are cheap, so no sampling
Status: decided
- Measured on production: the minute comparison took 3 s over 12,163 symbols; the daily comparison, which counts 71 M raw rows, took 26 s. Neither needs sampling or an incremental scheme.
- Every query runs under a named statement timeout. A timeout is reported as the check failing with the reason, never as a pass.

### D3 — New commands, not new flags on the rollup `verify`/`repair`
Status: decided
- `caggs verify`/`repair` take `--granularity` and compare against the raw minute table over a 70-day grid. The coverage caggs share neither the unit nor the source, so the flags would mean different things per cagg. `verify-coverage` and `repair-coverage` sit beside `rebuild-coverage`, which already takes `--family`. #18 asks that the coverage caggs be reachable by verify and repair; this does that, under names that say what they cover.
- `rebuild-coverage --verify` is changed to call the parity check, so the repo does not keep a second, weaker verification.

### D4 — Repair needs the policies paused, and the script does it
Status: decided
- `repair-coverage` uses the same pre-flight as `rebuild-coverage`: it refuses unless the target cagg's jobs are paused, and for the minute family unless `minute_4hour_ohlcv`'s refresh is scheduled. A refresh racing a policy refresh is the slice 163 failure.
- The cutover script pauses the two coverage jobs (resolved from the catalog by name, never by id), repairs, and resumes them in a `finally`, then checks the resumed state from the catalog. It uses the maintenance URL from `.env`. No step is left for a person.
- Rejected: repairing without pausing because the stranded windows are older than the policy window. The policy only skips a bucket once it is older than `start_offset`; a window near that boundary can be refreshed by both.

### D5 — The health check judges parity, with the trailing bucket left out
Status: decided
- `mt data health` gains one line per family, `coverage parity minute` and `coverage parity daily`, failing with the first mismatching window and its shortfall. The existing coverage freshness check is unchanged. It judges the head, which is a different failure.
- The health unit runs hourly. The check costs about 30 s per run on production. The health command already runs under a statement timeout; the two coverage checks get their own named one in `constants.py`.

### D6 — No automatic refresh after a backfill in this slice
Status: decided
- The root cause is that a backfill writes rows the policy will never revisit. The fix at the source is for the backfill to refresh the range it wrote. That puts a refresh inside the acquisition pass, racing the policy and needing the pause discipline D4 describes. That is a larger change with its own risk, and the daily pass is where it would live.
- This slice makes the failure loud (health) and the repair one command. If health fires repeatedly after the cutover, the backfill-refresh is the next slice. The plan records it as a candidate, not a commitment.

## Implementation Details

### Database / Storage Schema

No schema change and no migration. The caggs and policies are untouched; repair calls `refresh_continuous_aggregate` over existing windows.

## Integration Points

### Provides to Other Slices

- `compute_coverage_parity` and `repair_coverage` for any later slice that changes coverage caggs. 169-style migrations that recreate a coverage cagg empty can finish with `repair-coverage` instead of a hand-driven sweep.

### Consumes from Other Slices

- `rebuild_coverage`'s window planning and pre-flight. A change to the bucket width changes `plan_windows`, and both commands follow it.

## Success Criteria

### Functional Requirements

- On a test database with a cagg whose older window was left unrefreshed, `verify-coverage` exits 1 and names the window; after `repair-coverage` it exits 0.
- A database whose coverage matches its source exits 0 from `verify-coverage`, including with the trailing open bucket unmaterialized.
- `repair-coverage` refuses with a named reason when the target's jobs are scheduled.
- `mt data health` fails with the family and window named when parity fails, and passes otherwise.
- Production: after the cutover, `verify-coverage` exits 0 for both families.

### Technical Requirements

- The parity check has no mutation path.
- Tests build a throwaway database with real caggs and refresh only part of the range. The test cluster has no TimescaleDB scheduler, so the staleness is deterministic. A parity fixture uses the real shape of both source tables.
- Ruff and mypy are clean on touched files. No new module over about 300 lines.

### Integration Requirements

- `/api/v1/symbols/VIX.INDX` reports `available.1d` from 1990-01-02 and `/api/v1/bars/VIX.INDX?granularity=1d&limit=5` returns 5 bars.
- Both coverage jobs are scheduled again after the cutover, and `minute_4hour_ohlcv`'s was never paused.

### Verification Walkthrough

1. `mt data caggs verify-coverage --family minute` on production before the cutover prints the 2024–2025 windows as PENDING and exits 1. Likewise for `--family daily`.
2. `uv run python scripts/cutover_175_coverage_parity.py` runs the whole repair and prints its report path. `--dry-run` prints the windows it would refresh and changes nothing.
3. `mt data caggs verify-coverage --family minute` and `--family daily` both exit 0.
4. `curl .../api/v1/bars/VIX.INDX?granularity=1d&limit=5` returns 5 bars; `.../symbols/VIX.INDX` shows the full `available.1d`.
5. `sudo mt-run data health` shows both coverage parity lines passing.

## Risk Assessment

### Technical Risks

- A repair refresh over a 365-day window is a large read of a rollup. `rebuild_coverage` measured about half a second per window for the same shape; the minute family reads the 4h rollup, not raw minutes.
- A script that pauses jobs can leave them paused if it dies.

### Mitigation Strategies

- The windows are the ones the slice 169 sweep already ran on production, with the same sub-window size and timeout.
- Resume is in a `finally`, and the next run's first step resolves the jobs from the catalog and resumes any it finds paused. The health check on `minute_coverage` freshness (slice 168) would also fail if the minute job stayed paused.

## Implementation Notes

### Development Approach

1. `coverage_parity.py` with its integration test (partial refresh on a throwaway database).
2. `repair_coverage` and the `rebuild_coverage` refactor.
3. The two commands and `rebuild-coverage --verify`.
4. The health check and its pure-function unit tests.
5. The cutover script, a dry run on production, then the run.
6. Runbook and docstring corrections; both API references need nothing.

### Special Considerations

- Production reads for the check are read-only; the cutover is the only writer.
- DB session timezone is America/Denver. Window arithmetic is in UTC throughout, as `plan_windows` documents.
