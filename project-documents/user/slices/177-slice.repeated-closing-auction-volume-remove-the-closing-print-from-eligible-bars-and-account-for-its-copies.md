---
docType: slice-design
slice: repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies
project: trading-data
parent: user/architecture/140-slices.data-quality-operations.md
dependencies:
- 171
- 172
- 173
- 174
- 193
interfaces: []
dateCreated: 20261215
dateUpdated: 20261215
status: not_started
turns: 27
promptTokens: 2390938
cachedTokens: 2229661
cacheWriteTokens: 161231
completionTokens: 45814
durationSeconds: 503.2
costUsd: 4.859115
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 4.8591147999999995
    completionTokens: 45814
---

# Slice Design: repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies

## Overview

For ETFs listed on NYSE Arca and Cboe BZX, and for NYSE stocks on early closes, the provider's minute bars hold one extra bar stamped at the extended close (20:00 ET, 17:00 ET on an early close). Slice 193 calls it the closing print and flags it `closing_print: true`. [Issue #88](https://github.com/manta-digital/trading-data/issues/88) established that its volume is a repeat of the closing auction, and the fourth copy of it in the minute bars.

Today `prints=eligible` serves the print on most days and drops it on the days the off-tape detector happens to mark it. This slice makes the print never tape-eligible: a calendar rule in the marking routine, a re-mark of stored history from 2020-01-02, and a refresh of the rollup buckets that hold it, run by a production cutover. It also replaces "what its volume counts is not established" in the API documents with the finding, including the three other copies, which stay in the data.

## Value

- trading-ui and trading-engine get eligible bars that never include the print. trading-engine already drops it by hand; trading-ui asked for it (PM decision relayed 2026-12-14).
- The `utc` `1h` rollup, and the `4h` rollup after a summer regular close, stop carrying a bar dated the next UTC day that is nothing but a repeat of the auction. On winter days and early closes the `4h` bar stays and loses the print.
- Clients learn that minute-summed volume after the close is overstated by about three times the print's volume on days with a print, and where the copies are.

## Technical Scope

Included:

1. **The rule.** A bar stamped at a session's extended close, for a symbol whose calendar holds that session, is marked with every price off-tape. Both insert paths and the history sweep apply it.
2. **The re-mark.** A command that sets the mark on every stored print from 2020-01-02, one chunk per transaction, resumable.
3. **The rollup refresh.** A command that refreshes, in each of the four eligible rollups, the one bucket per session that holds the print.
4. **Health.** `off-tape share` stops counting prints; one new row fails when a print on the judged day is not marked, and one when a rollup's policy job is left paused.
5. **Cutover script** `scripts/cutover_177_closing_print.py`, and the documents: architecture 140 (amended with this design), `docs/api/reference.md`, `docs/api/agents.md`, `user/notes/174-close-stamp-bar.md`, runbook 100, CHANGELOG.

Excluded:

- Changing the volume of the 16:00, 16:10 and 18:30 ET minutes, or flagging them (see the decision "The copies inside real bars are documented, not changed").
- Bars before 2020-01-02. The calendar holds no session there, `closing_print` is `null`, and the rule does not apply.
- The winter Friday gap found while measuring ([#92](https://github.com/manta-digital/trading-data/issues/92)): since 2026-11-06 the last extended hour of Friday sessions, print included, is not held. The rule is by calendar, so it is correct whether or not a print is held.
- Any change to the detector, to rollup definitions, to routes or to response fields.

## Dependencies

### Prerequisites

- 171: `minute_ohlcv.off_tape`, the marking routine (`off_tape_store.py`), the sweep's chunk transaction.
- 172 and 173: the eligible rollups, which leave out a minute whose mask is `OffTape.ALL`, and the read paths that drop it.
- 174: `trading_sessions.extended_close_utc` for the NYSE and NASDAQ calendars (2,261 sessions each, 2020-01-02 to 2028-12-29).
- 193: `market/closing_print.py`, the definition of the print.

### Interfaces Required

- `symbol_calendar_or_none` and `session_bounds` (calendar and session lookups).
- `sweep_chunk` and `list_chunks` (`off_tape_sweep.py`).
- `resolve_cagg_jobs` (`cagg_repair.py`) and `paused_coverage_jobs` and `coverage_job_state` (`coverage_jobs.py`).
- `cutover_common.py` and the 172 cutover's `_mt` and `_connect` pattern for the cutover script.

## Architecture

### Component Structure

| Component | Location | Role |
|---|---|---|
| Print definition | `market/closing_print.py` | One function gives the extended closes a calendar covers in a date range; one SQL fragment gives the same set as a join for bulk use. 193's flag and everything below use these two |
| Rule | `data/quality/off_tape_store.py` | One function, `apply_closing_prints`, sets a print's mask to `OffTape.ALL` in a frame of masks, given the extended closes. `mark_days` (same module) and the sweep's `chunk_masks` (`market/maintenance/off_tape_sweep.py`) both call it after the detector |
| Chunk transaction | `market/maintenance/off_tape_sweep.py` | `sweep_chunk`'s shell (timeouts, locks, checksum, decompress, write, checksum, compress) takes the write step as a parameter; the sweep passes its mask write, the re-mark its print update |
| Re-mark | `market/maintenance/closing_print_remark.py` | Chunks with an unmarked print, rewritten one per transaction |
| Rollup refresh | `market/maintenance/closing_print_rollups.py` | Per rollup, per stored chunk: decompress, refresh each print bucket, check, compress |
| Job pause | `market/maintenance/coverage_jobs.py` | `paused_coverage_jobs` takes the procedures to pause; the default stays both |
| CLI | `cli/commands/off_tape.py`, `cli/commands/data.py` | `mt data off-tape mark-closing-prints` and `mt data caggs refresh-closing-prints`, each with `--dry-run` |
| Health | `cli/commands/health_off_tape.py` | `off-tape share` excludes prints; new rows `off-tape closing print` and `rollup jobs` |
| Cutover | `scripts/cutover_177_closing_print.py` | calendar check → install → checks → re-mark → rollup refresh → verify → report |

`data/quality/off_tape_store.py` imports the print definition from `market/`, as `data/gaps/minute_coverage.py` already imports from `market.maintenance`.

### Data Flow

```
insert (daemon or CLI)
  └─ mark_days: detector masks ─► apply_closing_prints ─► write changed rows   (same transaction as the insert)

cutover, once:
  re-mark stored prints (2020-01-02 onward) ─► refresh the bucket holding each print in 4h, 1h, 15m, 5m
```

A print marked `OffTape.ALL` leaves the eligible reads and rollups through the existing 171 to 173 paths.

### State Management

No new table and no migration. Progress is read from the data:

- A chunk is pending for the re-mark while it holds a print whose mask `IS DISTINCT FROM` `OffTape.ALL` (an unevaluated `NULL` print is pending).
- A rollup bucket that is already refreshed has no recorded change left, so refreshing it again does nothing. A rerun of the rollup step repeats the decompress and compress of each chunk but rebuilds no bucket twice.

## Technical Decisions

### The print is marked in the existing `off_tape` mask, as every price off-tape
Status: decided

A print's mask is `OffTape.ALL` (15). The rollup definitions and both eligible read paths already leave out a minute with that mask, price and volume, and keep it in `minute_count`. Nothing else has to change for the print to leave every eligible read.

Rejected: a column of its own, or a new bit in the mask. The rollup definitions test `off_tape <> 15` and are fixed until the rollups are recreated, which is slice 163's rebuild of every rollup over all history. A read-time filter was also rejected: the `4h` rollup holds the print in a bucket with other minutes on winter days and early closes, so only the stored mark removes it there.

A print is told from a detector mark by its stamp, which the calendar gives. `prints=all` still serves the bar with `closing_print: true`; that route and flag are unchanged. After this slice `closing_print: true` appears only under `session=utc` with `prints=all`, which is served at `1m` only; session bars always report `false`.

Architecture 140 said a bar's mask depends on its symbol's ET day and nothing else. It is amended with this design: the detector's mask still does, and the print's mask comes from the calendar.

### The rule is the calendar's, the same one slice 193 uses
Status: decided

A bar is a print when its symbol's calendar holds a session whose `extended_close_utc` equals the bar's stamp, and that session's date is not past the calendar's `holidays_seeded_through`. This is exactly where 193 answers `closing_print: true`, so an eligible read can never return a bar flagged `true`.

- The rule does not look at prices or volume. On production, 4,207 of 4,208 bars at the extended close on 2026-11-10 were single-price; the rule marks all of them.
- No calendar, or a stamp outside the held sessions: no rule, as 193 answers `null`. Every instrument on production names a calendar (measured 2026-12-15), and the cutover's checks step fails if one that holds minute bars does not.
- A symbol whose instruments name different calendars raises, as it does in 193, and fails the write. Production has none (measured 2026-12-15).
- A session with no extended close, on a calendar that has extended hours, raises `MissingExtendedBoundsError`, as it does in 193, and fails the write.
- The detector is unchanged and still sees the print among a day's bars. Taking it out would change the marks of its neighbours across all history, for a single bar in a window of ten.

One definition, two forms, with the same holiday bound and the same error:

- **Per calendar, Python:** the extended closes in a date range. `mark_days` and 193's flag use it for one symbol. The sweep's `chunk_masks` uses it once per calendar per chunk, with one query mapping the chunk's symbols to calendars.
- **Bulk, SQL:** a join of `minute_ohlcv` to `instruments`, `trading_calendars` and `trading_sessions`. The re-mark, the health row, the rollup refresh's check and the cutover's verification use it. Each caller first runs one query for sessions in its range with a `NULL` extended close on a calendar that has extended hours, and raises `MissingExtendedBoundsError` if there is one.

### The copies inside real bars are documented, not changed
Status: decided

The 16:00, 16:10 and 18:30 ET minutes (13:00, 13:10 and 15:30 on an early close) keep the volume the provider gave. The documents state the finding and how to work around it. The measurements are in #88.

- The rollups sum the stored `volume` and their definitions are fixed. Serving a corrected volume means either overwriting the provider's volume, which `prints=all` also reads, or recreating every rollup.
- The correction would be an inference. We hold no equity tape. On 16 of the 57 sampled sessions the excess is not exactly three prints, and the 16:00 minute holds the real auction, one repeat and ordinary trades together.
- A flag on those minutes needs a new response field, which the slice plan rules out, and no client has asked for it.

This closes work item 2 of #88 as "documented". It reopens if an equity tape or a provider statement confirms the sale conditions.

### NYSE stocks on early closes are treated the same
Status: decided

Measured on production for the 2025-11-28 early close: IONQ and BLDR (NYSE stocks) and SPY and IWM show the same pattern as ETFs on regular days. The close minute (13:00 ET) holds about two prints, 13:10 and 15:30 hold one each and open at the print's price, the 17:00 stamp is the print alone, and the minute sum without the print exceeds daily volume by 2.995 to 3.015 prints. The calendar rule covers the 17:00 stamp with no special case. The documents record this as measured on two stocks and one day.

### The re-mark rewrites only chunks from 2020-01-02, in the sweep's chunk transaction
Status: decided

The re-mark does not run the detector. Per chunk, in one transaction, it runs `sweep_chunk`'s shell with its own write step: one `UPDATE` through the bulk join that sets `off_tape` to `OffTape.ALL` on every print whose mask differs. Its pending list is its own query (State Management), not the sweep's `NULL` test. The connection is autocommit with tuple rows, as the sweep's.

| Trigger | Handling |
|---|---|
| Chunk lock not granted within `OFF_TAPE_SWEEP_LOCK_TIMEOUT`, or a deadlock with an insert | Chunk skipped, retried once after the others; still locked: listed, exit 1 |
| A statement over `OFF_TAPE_SWEEP_STATEMENT_TIMEOUT`, a dropped connection, any other error | The chunk's transaction rolls back; logged and re-raised; exit non-zero; rerun |
| Raw checksum differs after the update | Chunk rolled back; the run stops, exit 1 |
| A minute pass is running | The newest chunk is held back and reported; the next run takes it |
| A session in range has no extended close | `MissingExtendedBoundsError` before any chunk is touched |

- **Size.** About 390 of the 1,225 `minute_ohlcv` chunks start on or after 2020-01-02. A chunk holds about 4,200 prints per session in late 2026 and about 3,100 in early 2025; 98% are not marked today. The cost per chunk is its decompress and compress. The 171 sweep, which also ran the detector and wrote every row, measured about 400 s for a production-sized chunk on the test cluster and took about 50 hours over all 1,216 chunks on production. The cutover is expected to outlast one session; it is rerun to resume, and the dry run prints the chunks left.
- **Order.** The release is installed and the services restarted first. Until then an insert that touches a day re-marks it with the old routine and would set a re-marked print back to the detector's mask.
- **Growth alarm.** The rewrites produce WAL far above the daily norm, so `GROWTH-ANOMALY` will be raised on `growth_wal` and probably `growth_db_size` while the cutover runs. The cutover report says so, with the start and end times.

Rejected: updating the compressed chunks in place. TimescaleDB decompresses every batch of every symbol that has a print (about 4,200 of 10,500 symbols), needs its per-statement decompression limit lifted, and leaves each chunk half compressed for the policy to redo. It would be a second rewrite path with no measured gain over the proven one.

### Rollups are refreshed one print bucket at a time, not rebuilt
Status: decided

`mt data caggs refresh-closing-prints [--granularity 5m|15m|1h|4h] [--dry-run]` joins the `caggs` group and resolves the maintenance URL the way `caggs refresh` does; its connection is autocommit, because a refresh cannot run in a transaction, with dict rows, which `resolve_cagg_jobs` reads. For each session from 2020-01-02 it calls `refresh_continuous_aggregate` over the one bucket of the rollup that contains the print. TimescaleDB recomputes that bucket from the minute bars with the rollup's own definition.

- **Size.** About 1,750 sessions and four rollups: about 7,000 one-bucket refreshes. Slice 163's job re-read every minute bar; this reads the minutes of one bucket per session. About 37 stored chunks per rollup (70 days each) cover 2020 onward.
- **Refuses to start** when the re-mark is not finished for its range (the bulk join finds a print not marked `OffTape.ALL`), when another run holds the rollup's advisory lock, or when free disk is below `caggs repair`'s required headroom, attested with `--assume-headroom-gb` as for `repair`.
- **Per stored chunk:** decompress it, refresh its print buckets, check them, compress it. The check counts rollup rows whose `time_bucket` is a covered extended close and whose `close` is not `NULL`; a non-zero count stops the run and names the rollup and chunk.
- **Jobs.** The rollup's columnstore job is paused for the run through `paused_coverage_jobs`, so it is resumed in a `finally` and read back. The refresh policy keeps running. The rule in `cagg_repair.py` that both must be paused guards a policy re-materializing a window whose chunks `repair` has just dropped. This command drops nothing: its refresh and the policy's are both TimescaleDB's own refresh of one rollup. The test-cluster run (Risk Assessment) refreshes the head from a second connection while the command runs, to confirm it.
- **Limits.** The session sets `lock_timeout` to `OFF_TAPE_SWEEP_LOCK_TIMEOUT` and `statement_timeout` to `OFF_TAPE_SWEEP_STATEMENT_TIMEOUT` (session-level, since a refresh cannot run in a transaction). Any error, a timeout included, stops the run and names the rollup, the stored chunk and the bucket; the job is resumed; exit non-zero. Nothing is skipped.
- **After a failure or a kill.** A stored chunk left decompressed is compressed by the rerun, or by the columnstore policy once it is scheduled again. A process killed before its `finally` leaves the job paused: the new health row `rollup jobs` fails on a rollup policy job that is not scheduled while no session holds the command's lock, and names this command. The rerun resumes the job when it ends.
- **Result.** In `5m`, `15m` and `1h` the print is alone in its bucket, so the row keeps `minute_count` and loses prices and volume, and eligible reads drop it. In `4h` the same holds for a summer regular close (00:00 UTC). On winter days (01:00 UTC) and early closes (21:00 or 22:00 UTC) the `4h` bar stays and loses the print's volume and price.
- **Left behind.** The re-mark records each week it touched as changed for the rollups; the refresh consumes only the print buckets. The rest stays recorded as changed although its values are the same, as after any historical write (slice 176 left the same). Only a later wide refresh reads it, and would rebuild those ranges needlessly but correctly.
- Coverage views read `minute_count`, which does not change, so they are not rebuilt.

Rejected: `caggs repair` over 2020 onward (slice 163's multi-day rebuild, for one bucket per day); writing the rollups' stored rows directly (the winter `4h` bucket needs a real recompute, and a hand-written aggregate would have to match the rollup's forever).

### Health: prints leave the share check and get their own row
Status: decided

`fetch_off_tape_counts` first reads the judged ET day's distinct extended closes from `trading_sessions`, then counts in one statement. `OffTapeCounts` keeps `day`, `bars` and `unevaluated`; `marked` now leaves out bars stamped at one of those closes; a new field `unmarked_prints` is the bulk join's count of prints on that day whose mask `IS DISTINCT FROM` `OffTape.ALL`.

- `off-tape share` is unchanged in code and bounds; it reads the new `marked`. Prints would add about 4,200 marked bars to a day's 3,400 to 5,400, enough to pass the floor with the detector not running.
- New row `off-tape closing print`: `unmarked_prints` must be zero. It fails with the count, and means an insert path skipped the rule. With no judged session it fails with the same reason as the other two rows.
- New row `rollup jobs`: described under the rollup decision.

### Patterns and Conventions

- The extended-close stamps come from `trading_sessions`; no time of day (20:00, 17:00) appears in code.
- `OffTape.ALL` is the only value written; no literal 15.

## Implementation Details

### Migration Plan

No schema migration. The data change is the cutover, run from the `trading-data` dev checkout root (where `cutover_common.preflight` requires `deploy/` and `.env`) at the pushed release tag. It reads `MT_TIMESCALE_MAINTENANCE_URL` from that checkout's `.env` and runs each maintenance command as an unprivileged `uv run mt` child with the variable set in the child's environment, as the 172 cutover's `_mt` does: `mark-closing-prints --maintenance-url-env MT_TIMESCALE_MAINTENANCE_URL`, and the `caggs` command with the maintenance URL as its database URL.

| Step | What | Rerun |
|---|---|---|
| calendar check | Per session date, how many bars at the extended close are not single-price. A date where more than half are not is a session the calendar wrongly holds as an early close; the cutover stops and names it. Runs before the install, so the rule is not live when it stops | Read-only |
| install | Install the release, restart services | Skipped when the installed commit is the release's, as the 176 script's `step_install` does |
| checks | No symbol has two calendars; no instrument holding minute bars lacks a calendar; `off-tape unevaluated` passes; dry runs of both commands print their counts | Read-only |
| re-mark | `mark-closing-prints` | Skips chunks with no unmarked print |
| rollups | `caggs refresh-closing-prints`, `4h` first, then `1h`, `15m`, `5m` | Refreshed buckets do nothing |
| verify | Walkthrough steps 3 to 8, each over every year from 2020 where it is a count | Read-only |
| report | `user/notes/<date>-<time>-177-cutover.md` with counts, start and end times, PASS or FAIL | — |

Acquisition timers are not held: the re-mark holds back the newest chunk during a minute pass and retries a locked chunk, and the rollup refresh is bounded by its lock timeout.

Behaviour that must not change: `prints=all` responses, `minute_count` in every rollup, coverage, `caggs verify` parity, session bars (which never held the print).

### API Contracts

No route, parameter or field changes. `prints=eligible` responses change:

| Granularity | Before | After |
|---|---|---|
| `1m` | The print is served on days the detector left it unmarked (about 98% of prints) | Never served |
| `5m`, `15m`, `1h` | A bar stamped at the extended close holding only the print | No such bar |
| `4h`, summer regular close | A bar stamped 00:00 UTC holding only the print, `closing_print: true` | No such bar |
| `4h`, winter and early closes | The bar's volume and prices include the print | The bar excludes it |

Document changes:

- `docs/api/reference.md` §2.9 and §3.2, `docs/api/agents.md`: the print is a repeat of the closing auction and is never in an eligible bar; the copies sit at the close minute, 10 minutes later and 2.5 hours later; minute-summed volume after the close exceeds the daily volume by about three prints on days with a print; use the `1d` bar for a day's volume and the print (`prints=all`, `1m`) for the auction's size; regular-session bars are not affected; the measurements and what remains unconfirmed (no tape; sessions where the multiple is not 3).
- `user/notes/174-close-stamp-bar.md`: the "Not established" paragraph is replaced by the finding, dated, with #88's tables and the early-close measurement.
- Runbook 100: the two commands, and the new health rows.

## Integration Points

### Provides to Other Slices

- Eligible bars and `utc` rollups without the closing print, for trading-ui and trading-engine. Both are told at release; trading-engine can remove its own filter.

### Consumes from Other Slices

- 174's session rows. A wrong early close in the calendar would mark a real 17:00 ET minute; the cutover's calendar check catches that in stored history. A real early close the calendar does not hold leaves that day's 17:00 print unmarked; nothing here detects it.
- 171's detector, unchanged. Its sweep now applies the rule after the detector.

## Success Criteria

### Functional Requirements

Each is proved by the walkthrough step named.

1. From 2020-01-02 no print in `minute_ohlcv` has a mask other than `OffTape.ALL`, `NULL` included (step 3).
2. No eligible read returns a bar with `closing_print: true`, at any intraday size (step 5).
3. `prints=all` at `1m` still returns the print (step 5).
4. No rollup row whose `time_bucket` is a covered extended close has a price, in any of the four rollups (step 4).
5. A `4h` bar that holds a print beside other minutes equals the eligible `1m` bars it covers (step 6).
6. A minute bar inserted at an extended close is marked in the insert's transaction, by both insert paths (integration tests).
7. Health passes with prints not counted in the share (step 7), and parity holds (step 8).
8. The reference, the agents document and the 174 note state the finding with its measurements (step 9).

### Technical Requirements

- Unit tests for the rule, the print definition's two forms, and the health verdicts. Integration tests on a throwaway database for the re-mark (compressed and uncompressed chunk, rerun, raw checksum) and the rollup refresh (all four rollups, compressed stored chunk, rerun).
- Fixtures hold real rows cut from production: one regular winter day, one summer day and the 2025-11-28 early close.
- A unit test of the cutover script with host calls mocked, as for 176.
- Format, lint and typecheck pass; new modules stay near 300 lines.

### Integration Requirements

- trading-ui and trading-engine read eligible bars with no print and no change to their requests.
- Issue #88 closes with the finding and one curl request that shows a session without the print.

### Verification Walkthrough

The agent runs the cutover as the release's deploy step, from the `trading-data` dev checkout root with the release tag pushed:

```
uv run python scripts/cutover_177_closing_print.py vX.Y.Z
```

It prints one `step:` line per step and ends `report written to project-documents/user/notes/<date>-<time>-177-cutover.md — PASS`. It stops at the first failing step and names it, and is safe to run again from the start. Neither command below exists yet. By hand they are run from the same checkout with `MT_TIMESCALE_MAINTENANCE_URL` exported from its `.env`.

1. **Dry runs.** `uv run mt data off-tape mark-closing-prints --dry-run --maintenance-url-env MT_TIMESCALE_MAINTENANCE_URL` prints the chunks pending and the prints to mark. Expect about 390 chunks and several million rows. `uv run mt data caggs refresh-closing-prints --dry-run` prints the sessions and stored chunks per rollup: about 1,750 sessions and 37 chunks each.
2. **Re-mark.** Run `mark-closing-prints`. Expect one log line per chunk and `marked N chunk(s)`. A second dry run prints `0 to mark`.
3. **Stored marks.** Expect 0:

   ```sql
   SELECT count(*) FROM minute_ohlcv m
   JOIN instruments i ON i.symbol = m.symbol
   JOIN trading_calendars c ON c.calendar_id = i.trading_calendar_id
   JOIN trading_sessions s ON s.calendar_id = c.calendar_id
                          AND s.extended_close_utc = m.time
                          AND s.session_date <= c.holidays_seeded_through
   WHERE m.time >= '2026-01-01' AND m.time < '2027-01-01'
     AND m.off_tape IS DISTINCT FROM 15;
   ```

   The cutover runs it for each year from 2020.
4. **Rollups.** Run `caggs refresh-closing-prints` for each rollup. Then, for each of the four rollups and each year from 2020, expect 0:

   ```sql
   SELECT count(*) FROM minute_hourly_ohlcv r
   JOIN instruments i ON i.symbol = r.symbol
   JOIN trading_calendars c ON c.calendar_id = i.trading_calendar_id
   JOIN trading_sessions s ON s.calendar_id = c.calendar_id
                          AND s.extended_close_utc = r.time_bucket
                          AND s.session_date <= c.holidays_seeded_through
   WHERE r.time_bucket >= '2026-01-01' AND r.time_bucket < '2027-01-01'
     AND r.close IS NOT NULL;
   ```
5. **API, the print is gone.** SPY's print for the 2026-12-03 session is at 2026-12-04T01:00:00Z, 739.18, volume 1,015,909:

   ```
   curl -s 'http://127.0.0.1:8100/api/v1/bars/SPY?granularity=1m&start=2026-12-03&end=2026-12-04&prints=all' | jq '[.bars[] | select(.closing_print == true)] | length'
   curl -s 'http://127.0.0.1:8100/api/v1/bars/SPY?granularity=1m&start=2026-12-03&end=2026-12-04' | jq '[.bars[] | select(.closing_print == true)] | length'
   ```

   Expect at least 1 from the first and 0 from the second. Repeat the second at `5m`, `15m`, `1h` and `4h`: 0 each, and at `1h` no bar stamped 2026-12-04T01:00:00Z.
6. **API, the `4h` bar.** For SPY, the `4h` bar stamped 2026-12-04T00:00:00Z (winter) and the one stamped 2025-11-28T20:00:00Z (early close) each have a volume equal to the sum of the eligible `1m` bars inside their four hours.
7. **Health.** `sudo mt-run data health` shows `off-tape closing print`, `off-tape share`, `rollup jobs` and `value parity` passing.
8. **Parity.** `uv run mt data caggs verify` exits 0; `uv run mt data caggs rebuild-coverage --family minute --verify` exits 0.
9. **Documents.** `grep -n "not established" docs/api/reference.md docs/api/agents.md` shows the phrase only beside the provider's sale conditions. `uv run python scripts/check_api_docs.py --check` and `test/integration/test_api_docs_examples.py` pass.

### Test Cases

- Regular winter day, ETF with a print at 01:00 UTC, detector mask 0 → mask `OffTape.ALL`.
- Print the detector already marked partly (mask 5) → `OffTape.ALL`.
- Early close, NYSE stock, bar at 17:00 ET → `OffTape.ALL`; the same symbol's 17:00 ET bar on a regular day → the detector's mask.
- Symbol with no bar at the extended close → nothing written, no error.
- Symbol with no calendar, or on a calendar without extended hours → the detector's mask.
- Bar at 20:00 ET before 2020-01-02 → the detector's mask.
- Session past the calendar's known holidays → the detector's mask, in both forms of the definition.
- Symbol whose instruments name two calendars → the write fails with an error naming the symbol.
- Session with a `NULL` extended close on a calendar with extended hours → the insert fails with `MissingExtendedBoundsError`; the re-mark, the health fetch and the rollup refresh raise the same before writing.
- The two forms of the definition over one fixture (regular day, early close, session past the holiday bound) → the same set of stamps.
- Insert of only the print into a day already marked → the print is marked, and only rows whose mask changes are written.
- Re-insert of a day whose print is already `OffTape.ALL` → no row written for the print.
- The 171 sweep over a chunk with a `NULL` print → `OffTape.ALL`.
- Existing `test_off_tape_sweep.py` and `test_off_tape_marking.py`: where a fixture symbol has a calendar (SPY 2026-01-07, print at 01:00 UTC) → the expected mask is the detector's with the print set to `OffTape.ALL`.
- Existing `test_closing_print_route.py`: the print stored as `OffTape.ALL` → absent from the default `1m` read; `closing_print: true` at 01:00 under `prints=all`.
- Re-mark of a compressed chunk → the chunk is compressed afterwards and the raw checksum is unchanged.
- Re-mark of a chunk whose only unmarked print is `NULL` → the chunk is pending and the print becomes `OffTape.ALL`.
- Re-mark run twice → the second run writes nothing.
- Re-mark with the chunk locked → skipped, retried once, reported if still locked.
- Rollup refresh before the re-mark has run → refuses, naming the count of unmarked prints.
- Rollup refresh, print alone in a `1h` bucket → the row has `minute_count` 1 and NULL prices and volume.
- Rollup refresh, winter `4h` bucket of 61 minutes → `minute_count` 61, volume the sum of the other 60.
- Rollup refresh where a print bucket still has a price after its refresh → the run stops and names the rollup and chunk.
- Rollup refresh that raises after decompress → the columnstore job is scheduled again; the rerun leaves the stored chunk compressed.
- Rollup refresh while another run holds the rollup's lock → refuses.
- Rollup refresh with the head refreshed from a second connection at the same time → both finish and the bucket values are right.
- `rollup jobs` with a rollup's columnstore job unscheduled and no lock held → fails naming the job; with the lock held → passes as in progress.
- `off-tape share` on a day with 4,000 prints and no detector mark → fails below the floor.
- `off-tape closing print` with one unmarked print → fails with the count 1.
- Existing `test_health_off_tape.py` and `test_data_health.py`: `OffTapeCounts` carries `unmarked_prints`; no judged session → all three off-tape rows fail; the fetch test's mocked row has the new column.
- Calendar check, a date where most bars at the extended close span several prices → the cutover stops and names the date, before the install step.

## Risk Assessment

### Technical Risks

- **One-bucket refreshes on compressed rollup chunks are untried here.** `caggs repair` drops and rebuilds whole windows; this decompresses a stored chunk and refreshes single buckets in it.
- **A calendar error marks a real minute.** Slice 174 found two such dates (2020-07-02 and 2026-07-02) and fixed them.

### Mitigation Strategies

- The rollup refresh is built and timed first on the test cluster against a production-sized stored chunk, before the cutover script is written around it. If a one-bucket refresh cannot run there, that changes this slice's scope: the work stops at that task with the measurement, since the other ways to do it are the ones rejected above.
- The cutover's calendar check runs before the install and stops when a date looks like a wrong early close.

## Implementation Notes

### Development Approach

1. Print definition in two forms, and 193's flag moved onto it, with the equality test.
2. `apply_closing_prints` in `mark_days` and `chunk_masks`, with fixtures cut from production.
3. Health: the counts change and the two new rows.
4. Re-mark command, on the sweep's chunk transaction.
5. Rollup refresh command; time it on the test cluster.
6. Cutover script and its unit test.
7. Documents and CHANGELOG.

### Special Considerations

- Develop in a clone, not the `trading-data` checkout: production cron runs from that checkout. The cutover alone runs from it, at the release tag.
- Importing a cutover script must not run it; check imports with `import`, never by running the script with `--help`.
- Destructive statements run only against throwaway databases on the test cluster until the cutover.
- The test cluster has no TimescaleDB scheduler, so policy behaviour during the rollup refresh is confirmed on production in the cutover, where the report records each paused and resumed job.
