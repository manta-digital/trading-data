---
docType: slice-design
slice: minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups
project: trading-data
parent: user/architecture/140-slices.data-quality-operations.md
dependencies:
- 178
interfaces:
- 180
dateCreated: 20261226
dateUpdated: 20261226
status: in_progress
turns: 57
promptTokens: 4008511
cachedTokens: 3718324
cacheWriteTokens: 290145
completionTokens: 47739
durationSeconds: 693.8
costUsd: 4.020135
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 4.0201345
    completionTokens: 47739
---

# Slice Design: minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups

## Overview

Production has held no equity minute bars since 2026-12-15, so the 5m, 15m, 1h and 4h
rollups are empty too. The deleted history is in the backup of 2026-12-13, which runs as
a separate read-only database on the same host. This slice copies the bars back through
the session of 2026-12-04, rebuilds the four rollups and `minute_coverage`, and records
on every bar which provider it came from.

The bars go back as they were stored, with their known volume faults. Slice 180 replaces
the affected sessions.

Figures below were measured on 2026-12-26 on production (read-only), on the backup, and
on a throwaway cluster with production's PostgreSQL 17.12 and TimescaleDB 2.32.3.

## Value

- Hourly and other intraday bars from January 2004 to 2026-12-04 are served again. The
  hourly bars are the ones used most.
- Regular-hours prices and volume are usable for research at once: they were within 0.4%
  of Polygon on 14 of 15 symbols (2024-06-12 and 2026-12-01).
- Slice 180 can tell its own bars from EODHD's, and has bars to compare its own against.

## Technical Scope

Included:

- Migration 073: `minute_ohlcv.provider`, set on every row, and both minute insert paths
  writing it.
- `scripts/cutover_179_minute_restore.py`: one resumable command that releases, loads,
  rebuilds, fixes the gap rows, verifies and writes a report.
- The ticker moves made since the backup, applied to the bars as they are copied.
- Slice 178's check over every restored session the calendar covers, and its findings.
- API references, runbook 100, architecture 140, README and CHANGELOG.

Excluded:

- EODHD's bars from 2026-12-07 on, and any other source for those sessions (180).
- Any correction of volume, and the Friday-evening gap of
  [#92](https://github.com/manta-digital/trading-data/issues/92) (180).
- Starting the minute timers or fetching from EODHD.
- A provider field on API responses (D7).
- Deleting the backup or its copies.

## Dependencies

### Prerequisites

- Slice 178 (complete): `mt data minute-volume`.
- The backup database: `psql -h /data/restore-20261213/conf/sock -p 5499 -U postgres
  -d trading`, as OS user `manta`. It runs with TimescaleDB 2.29.1. Its socket,
  data directory (`/data/restore-20261213/pgdata`) and config
  (`/data/restore-20261213/conf/postgresql.conf`) are constants of the script. A reboot
  stops it; the script starts it with `pg_ctl` when it is down.
- `MT_TIMESCALE_MAINTENANCE_URL`. The migration role is a member of `postgres`, which owns
  the table, and may execute `create_chunk`.
- Disk: in the backup the bars take 138 GB and the rollups about 61 GB. The database
  volume has 1.1 TB free.

### Interfaces Required

- `caggs repair`, `caggs verify`, `caggs rebuild-coverage` and `caggs repair-coverage`
  (slices 163, 169, 172, 175).
- `cutover_common.py`, the job pausing and free-space measurement in
  `cutover_172_build.py`, and the step runner and one-view repair in
  `cutover_172_eligible_rollups.py`; the repair gains a `target` argument. The
  existing timer holds do not fit: each takes a fixed list and restarts only what the same
  run stopped. The script has its own (D3).
- `update_data_gaps` and `compute_missing_minute_sessions`.

## Architecture

### Component Structure

| File | Holds |
|---|---|
| `src/manta_trading/market/schema/migrations/minute.py` | migration `073_minute_ohlcv_provider` |
| `src/manta_trading/market/timescale_minute_db.py`, `data/acquisition/daemon/minute.py` | the two insert paths, `write_minute_data_bulk` and `_insert_minute_bars`, each with a required `provider` argument; the daemon passes `settings.minute_provider` |
| `scripts/minute_restore_map.py` | the symbol map and its refusals (D3) |
| `scripts/minute_restore.py` | the load: one week, and all weeks by four workers (D2) |
| `scripts/minute_restore_gaps.py` | the gap rows (D5) |
| `scripts/cutover_179_checks.py` | the verify step's checks |
| `scripts/cutover_179_report.py` | the volume report (D6) and the cutover report |
| `scripts/cutover_179_minute_restore.py` | the steps, in order |

The restore code runs once, so it stays in `scripts/` and adds no `mt` command.

### Data Flow

```
backup minute_ohlcv ─ COPY OUT, symbol mapped, provider added ─ COPY IN ─ minute_ohlcv
      (1,197 weeks, 4 at a time, newest first)                               │
minute_ohlcv ─ 4h, 1h, 15m, 5m rollups (one after another) ─ minute_coverage ┘
trading_sessions after 2026-12-04 ─ data_gaps (right after the load)
```

### State Management

No progress file. Each step reads the database to see what is left, so a rerun resumes:

- a week is done when production holds as many bars in it as the backup will supply;
- a rollup window is done when its bar count equals the raw count (existing rule);
- the gap step writes the same rows again.

The one file kept is the list of `mt data health` checks that passed before the first run
(`user/notes/179-health-baseline.json`). It is written once and never replaced, because a
rerun's own reading would accept what the first run broke.

## Technical Decisions

### D1 — The provider column
Status: decided

`minute_ohlcv.provider text NOT NULL`, with no default. Values come from
`MinuteProviderName`; `eodhd` is the only one today and slice 180 adds its own.

- The migration adds the column with `DEFAULT 'eodhd'`, then drops the default. TimescaleDB
  refuses a `NOT NULL` column without a default on a compressed hypertable. Existing rows,
  in a test database or a restored one, become `eodhd`, which is what they are. Verified
  on 2.32.3 with a compressed chunk.
- With no default, a writer that names no provider fails instead of being recorded as
  EODHD.
- These must name a provider in the same change: 22 test files that insert minute bars in
  SQL, four that build the table name (`coverage_fixtures.py`, `minute_volume_support.py`,
  `test_169_coverage_freshness_probe_nfr.py`, the seed loop in `test/load/conftest.py`), the
  root's `test_timescale_performance_demo.py`, 27 calls of the two insert functions in 10 test files (some are the same files), and
  the `COPY` in `scripts/measure_off_tape_sweep_chunk.py`. `test_schema_migrations.py` pins
  the last migration id and moves to 073.
- The rollups do not carry it. Slice 180 replaces sessions whole and can read the source
  from the raw bars.
- Rejected: a number code. The column compresses to almost nothing as text and reads
  without a lookup.

### D2 — The copy
Status: decided

One week at a time, by four workers, newest first. A week is one 7-day chunk of
production's own grid, from 2004-01-01 to the one starting 2026-12-03: 1,197. The backup's
chunks are not followed, because 28 of them, from July 2026, are only four hours long.
For each week:

1. Create the empty chunk with `_timescaledb_functions.create_chunk`, in its own short
   transaction, unless production already has it.
2. Read the week from the backup in one read-only query with the map applied, ordered by
   symbol and time, as a binary `COPY` stream. In one transaction on production: `COPY` the
   stream in; compare the row count and an order-independent checksum of every column with
   the same mapped query on the backup; compress the chunk; commit.

In production a week is therefore either complete, checked and compressed, or empty.

- **Cutoff:** bars before 2026-12-05 00:00 ET, 4,630,313,226 rows. `created_at` and
  `off_tape` are copied, so the off-tape sweep is not run again.
- **Four workers.** One loads about 120,000 rows/s and four about 375,000. Step 1 is what
  makes them parallel: a chunk created inside the load transaction locks the table until
  the commit, and four workers then ran one after another.
- **Newest first**, so an interrupted run leaves the most useful years in place.
- The raw table's compression job is paused during the load, so it cannot take a chunk
  between steps 1 and 2. It is resumed when the step ends or fails, and at the start of a
  rerun.
- Any database error stops the run after the other workers finish their week.
- **Weekly backup.** Loading writes about 2.8 GB of write-ahead log per recent week, and a
  running base backup stores all of it on `/data`. Before each week a worker waits while
  `pg_stat_progress_basebackup` has a row, for at most six hours; then the run stops. The
  backup is never blocked. The last one took 51 minutes.
- A week that holds some bars but not the expected number stops the run. Something else
  wrote to it.
- Rejected: TimescaleDB's direct compression during `COPY`. It turns itself off on a table
  with a unique index.
- Rejected: dropping the indexes for the load. The unique index is what stops duplicates.
- Rejected: moving the backup's compressed chunks as files or internal tables. The two
  databases run different TimescaleDB versions.

### D3 — The ticker moves
Status: decided

Since the backup, slice 176's daily update has moved the bars of reused tickers to `_old`
symbols. The first moves were made on 2026-12-15 and it still makes them. The map is
therefore computed when the script runs, from the two `instruments` tables:

- **Rename:** the same `instrument_id` has a different symbol in production. All its bars
  take the production symbol. 133 today.
- **Split:** the same id and symbol, but a later `first_data_date` in production. Bars
  before the midnight ET that ends the twin's `delisted_date` take the twin's symbol; the
  rest stay. The twin is the `<symbol>_old*` row that is new in production and whose
  `delisted_date` lies between the two `first_data_date` values. 15 today, each with
  exactly one twin.

The script stops before writing anything when a renamed symbol is not `<symbol>_old*`,
when a split does not have exactly one twin, or when a backup symbol has no instrument in
the backup but has one in production whose dates do not contain its bars. 19 symbols are
of that last kind today; all 19 pass on the dates.

A move made during the load would miss the weeks not yet copied. `mt-daily-pass.timer`,
whose pass makes the moves, is therefore stopped at the start of the run and any running
minute, daily or Kalshi pass is waited out before the migration. Kalshi's timer is released once
the release is installed, the daily one after the gap rows are written. Both are
persistent, so a firing missed meanwhile runs on release.

The timers' normal state is "enabled means active". At release the script starts each of
the two that is enabled, whether or not this run stopped it, so a rerun after a kill
restores them. A timer meant to stay off is disabled, as the minute timers are.

A rerun computes the map again, and it may differ if the daily pass ran in between. That
is correct: the pass also moved the bars already loaded, and the new map covers the rest.
The verify step compares the bar count of every symbol with the backup's under the map of
that moment.

- Rejected: copying under the old symbols and calling `move_history` again. The
  `instruments` rows have already moved, so it would refuse.

471 symbols, 12.3 million bars (0.3%), have no `instruments` row in the backup, mostly
warrants and units whose rows were removed earlier. Their bars are copied like the rest;
production holds their daily bars in the same way.

### D4 — The rollups
Status: decided

`caggs repair --order newest-first` for 4h, 1h, 15m, 5m, then `rebuild-coverage --family
minute`. Each view's jobs are paused for its own rebuild and resumed before the next one
starts. This is the sequence slice 172 used on the same history.

- **Off-tape marks first.** The step refuses while any loaded bar has no `off_tape` mark
  (`require_sweep_complete`, as slice 172 did): the parity checks compare counts, not values.
  The backup has no unmarked bar (checked 2026-12-26, all chunks).
- **One at a time.** A 14-day refresh is built in memory, and a 70-day one passed 119 GB
  on this host. Several at once could exhaust it.
- **4h first**, because `minute_coverage` reads it and `repair` requires its refresh to be
  scheduled while another view is rebuilt. Then 1h, the one used most.
- They are not copied from the backup. A rebuild reads the bars under their mapped
  symbols and is checked against them.

### D5 — Gap and acquisition rows
Status: decided

The minute rows in `data_gaps` and `acquisition_state` were left in place when the bars
were deleted, and slice 176 moved them with their tickers. For sessions through 2026-12-04
they therefore already describe the restored bars, and nothing changes. Compared on
2026-12-26 with the backup's rows after the renames, the 94,718 rows differ only on split
tickers, whose rows the move cut at the split. The verify step repeats this comparison for
rows that end by 2026-12-04.

Later sessions are now missing and mostly unrecorded. The script records them as `UNKNOWN`
from 2026-12-07 to the last completed one, for every instrument with `eodhd_type` other than
`INDEX`, no `delisted_date`, and a minute `acquisition_state` row that has an outcome:
10,983 today.

- The step runs before the daily timer is released. The daily pass moves tickers and their
  gap rows, and could do so between the reading of the symbols and the write.
- It then checks that every session of every symbol it names is under a gap row.
- The step stops if any bar is stored after the cutoff. Every later session is then
  missing, so `compute_missing_minute_sessions` gets an empty coverage index and does not
  depend on the freshness of the 4h rollup.
- For each symbol, `compute_missing_minute_sessions` gives the missing ranges and
  `update_data_gaps` writes them as `precomputed_ranges`, in one transaction under the
  symbol's advisory lock, as `calendar_reconcile` does.
- Sessions already under a `PROVIDER_HOLE` or `RETRY_EXHAUSTED` row keep it.
- Five symbols have an `UNKNOWN` row from 2020-01-02 to 2026-12-11. The writer replaces only
  rows inside its window, so for a symbol with an open row across the cutoff the window
  starts at that row's end. The row stays as it is and no session is recorded twice.
- `last_attempt_ts` and the outcome are put back afterwards: no fetch was made.
- The minute pass would fetch these rows from EODHD, so `mt-minute-pass.timer` must stay
  disabled until slice 180. The script never starts it, and stops if it is enabled, at the
  start and again before this step.
- `mt data status` then shows these symbols as `GAPS` or `FAILED`, not `OK`.

### D6 — Reporting the volume check
Status: decided

After the rebuild the report step judges every session from 2020-01-02 to 2026-12-04 with
slice 178's functions (`read_symbol_volumes`, `judge_session_volume`), the ones behind
`mt data minute-volume`. It writes one line per session and a summary by year to
`user/notes/<date>-179-minute-volume.md`. Every session is expected to fail; that is the
finding, not a failure of the restore, and does not affect the script's exit code. The
calendar starts on 2020-01-02, so earlier sessions cannot be judged.

The agent that runs the restore posts the summary on the project's own issue:
`gh issue comment 93 --body-file <summary>`.

On the backup the repeated closing auction appears between 2023-06-20 and 2023-06-22: the
symbols above the band go from 25 on 2023-06-16 to 177, 542 and 930 on the three sessions.

### D7 — What the API says
Status: decided

No new field. `reference.md` and `agents.md` state, next to the existing text on closing
volume:

- Equity minute and intraday bars end at the session of 2026-12-04 for now.
- Through about 2023-06-20 the closing auction is missing from minute volume. From then to
  2026-12-04 it is counted several times, in the 16:00 minute and again at 16:10, 18:30 and
  19:00 ET (20:00 for NYSE Arca ETFs; three hours earlier on early closes).
- UTC-aligned `1h` and `4h` bars that contain those minutes carry the fault.
  `session=regular` bars do not contain them. Use `1d` for a day's volume.

The existing sentences that call the 20:00 bar's volume "not established" are replaced:
it is a copy of the closing auction.

- Rejected: a provider or quality field on bars. The fault ends at 16:00 ET on known
  dates, which text can say; slice 180 removes it; and serving provenance is already asked
  for in [#45](https://github.com/manta-digital/trading-data/issues/45) with a wider scope.

## Implementation Details

### Migration Plan

- **Source and destination:** the backup's `minute_ohlcv` to production's. The backup is
  only read.
- **Consumers:** none change. The API, `data_status`, health and the rollups read the same
  tables and views.
- **The system keeps working throughout.** Production holds no minute bars now, so each
  step only adds. During the load the API returns 1m bars for the loaded weeks; the rollups
  fill as they are rebuilt. Daily bars and the symbol list are not updated until the
  load ends. Futures data is not affected.
- **Undo:** none is needed before slice 180 writes. A failed run is rerun.

Steps of `cutover_179_minute_restore.py <ref>`, each skipped when already done:

| Step | Does |
|---|---|
| preflight | ref on origin (not checked by `--dry-run`); backup reachable, started if down; at least 300 GB free; minute timer disabled |
| hold | the daily and Kalshi timers stopped, running passes waited out (D3) |
| install, migrate, serve | the release and migration 073, as earlier cutovers; Kalshi timer released |
| map | D3, with its checks |
| load | D2 |
| gaps | D5; daily timer released |
| rollups, coverage | D4 |
| verify | below |
| report | D6 |

The verify step:

- total rows, and bars per symbol against the backup (D3); gap rows (D5);
- `mt data caggs verify --granularity all`; on failure `caggs repair` for the views it
  names, then `verify` once more;
- `mt data caggs rebuild-coverage --family minute --verify`; on exit 1 `mt data caggs
  repair-coverage --family minute`, then `--verify` once more. The coverage step itself
  passes on exit 1 (a window still pending) and leaves it to this repair: a rebuild skips
  windows that hold rows, so a rerun of it could not finish them;
- the time of the two reads behind `mt data status`, and of the coverage freshness probe;
- through the API: `SATS_old` and `BCOM_old`, the only two renamed tickers that had minute
  bars, `NINE_old3`, a split one, and `AAPL` at 5m, 15m, 1h and 4h on 2004-01-05 and
  2026-12-04 (`SPY`'s minute bars start in 2013);
- `mt data health`: no check in the baseline (State Management) fails now. The growth flag
  of a `backup` row is left out: the restore writes far more than the alarm's 5 GiB a day,
  so it is raised, correctly, and clears a day after the writing ends.

A check that still fails fails the run.

`--dry-run` runs preflight and map, prints both and the number of weeks left, and writes
nothing.

### Database / Storage Schema

```sql
ALTER TABLE minute_ohlcv ADD COLUMN IF NOT EXISTS provider text NOT NULL DEFAULT 'eodhd';
ALTER TABLE minute_ohlcv ALTER COLUMN provider DROP DEFAULT;
```

## Integration Points

### Provides to Other Slices

- **180:** the `provider` column and a required provider argument on the insert paths;
  restored sessions to compare against; the first sessions with repeated auction volume (D6);
  `UNKNOWN` gap rows for the sessions it loads first.

### Consumes from Other Slices

- 178: `mt data minute-volume`, unchanged.
- 176: the `_old` symbols already in production's `instruments`.
- 163, 169, 172, 175: the repair, verify and coverage commands, unchanged.

## Success Criteria

### Functional Requirements

- [ ] Production's `minute_ohlcv` holds 4,630,313,226 rows, none after the session of
  2026-12-04, every one with provider `eodhd`.
- [ ] Every week's count and checksum equal the backup's, with the map applied.
- [ ] No bars remain under a renamed ticker's old symbol unless the ticker's present
  holder had them; `SATS_old`, `BCOM_old` and `NINE_old3` are checked through the API.
- [ ] `caggs verify --granularity all` and `rebuild-coverage --family minute --verify` exit 0.
- [ ] Minute gap rows through 2026-12-04 equal the backup's, apart from split tickers.
- [ ] `/api/v1/bars` returns 5m, 15m, 1h and 4h bars for 2004 and for 2026-12-04.
- [ ] Every session after 2026-12-04 has a gap row for each symbol D5 names.
- [ ] The volume check's findings are in `user/notes` and on #93.

### Technical Requirements

- [x] An insert that names no provider fails.
- [x] The migration is tested on an empty table and on one with compressed chunks.
- [x] The map's rules and refusals are unit-tested without a database.
- [x] Load, resume and refusal are tested between two throwaway databases on the test
  cluster. No test reads the backup or the production URL.
- [x] A killed run, started again, finishes and loads no week twice.
- [x] After success or a handled failure no job is left paused and the daily and Kalshi
  timers are active. After a kill, the rerun restores both.
- [ ] `mt-minute-pass.timer` is still disabled at the end.
- [ ] On the restored database the two reads behind `mt data status` take less than the 7.8 s
  scan slice 167 removed (2.6 s when last recorded), and the coverage freshness probe less
  than 2.5 s, a quarter of its 10 s limit. These are architecture 140's bounds.
- [ ] No check in `mt data health` that passed before the run fails after it, apart from the
  backup growth flag the restore itself raises.
- [x] Both API references, runbook 100, architecture 140, README and CHANGELOG are updated.

### Integration Requirements

- [x] Slice 180 can write bars with its own provider name without a schema change.

### Verification Walkthrough

Run from the checkout root as OS user `manta`. Step 1 can be run at any time and was run on
2026-12-26. Steps 2 to 5 run in the `/release` skill once the Project Manager has asked for
the release: the skill creates and pushes the tag and runs the cutover script the CHANGELOG
names.

```bash
# 1. The plan, without writing. Exit 0.
uv run python scripts/cutover_179_minute_restore.py HEAD --dry-run
```

It counts every week on both sides, so it is quiet for about two minutes. Seen on
2026-12-26 (blank lines and most of the moves left out):

```text
==> step: conditions
==>   the maintenance URL is the production database (trading)
==>   mt-minute-pass.timer is off
==>   the backup answers
==>   1116.3 GB free on the database volume
==> step: map
==>   AAAB -> AAAB_old
==>   NINE -> NINE_old3, bars before 2026-01-31T00:00:00-05:00
==>   133 renames and 15 splits since the backup
==> step: weeks left
==>   1,197 weeks left, 4,630,313,226 rows
```

Renames and splits grow as tickers move. Rows and weeks do not change until the restore has
loaded some. If the backup is down, the script starts it and says so. Afterwards production
is as before: `systemctl is-active mt-daily-pass.timer mt-kalshi-pass.timer` says `active`
twice, and `git status --short` shows no new file.

```bash
# 2. The restore. Rerun the same command after any failure.
uv run python scripts/cutover_179_minute_restore.py vX.Y.Z
```

Expected: every one of the 12 steps `PASS`, then `PASS` and exit 0. The report is
`project-documents/user/notes/<date-time>-179-cutover.md`, the volume note
`<date>-179-minute-volume.md` beside it, with the body for #93 in
`<date>-179-minute-volume-summary.txt`.

```bash
# 3. Rows and provider. Reads the whole table. The subshell keeps .env out of yours.
( set -a; . ./.env; set +a
  psql "$MT_TIMESCALE_DB_URL" -c "SELECT provider, count(*) FROM minute_ohlcv GROUP BY 1" )

# 4. Bars through the API.
curl -s 'http://127.0.0.1:8100/api/v1/bars/AAPL?granularity=1h&start=2026-12-04&end=2026-12-04'
curl -s 'http://127.0.0.1:8100/api/v1/bars/AAPL?granularity=1h&start=2004-01-05&end=2004-01-05'

# 5. The volume check on one known session.
uv run mt data minute-volume --from 2026-12-01
```

Expected for 3: one line, `eodhd`, 4,630,313,226. For 4: `count` above 0 for both dates
(before the restore it is `0`). For 5: `FAIL` and exit 1, near slice 178's figures for that
session against corrected daily volume: 2,499 symbols with bars, 73.3% out of band, median
1.17. Before the restore it prints `FAIL 2026-12-01: no minute bars to compare`.

The same check can be run on the backup now, whose daily volume is not corrected:

```bash
uv run mt data minute-volume --from 2026-12-01 \
  --db-url 'postgresql://postgres@/trading?host=/data/restore-20261213/conf/sock&port=5499'
```

```text
FAIL 2026-12-01: 75.8% of 2,505 liquid symbols off daily volume by more than 5% (limit 25%); 1,842 above, 56 below; median 1.17; 40 more without bars
```

### Test Cases

- Bar at 2026-12-04 19:00 ET (00:00 UTC on the 5th): copied. Bar on 2026-12-07: not copied.
- Renamed ticker whose old symbol now belongs to a new company: all bars go to the `_old`
  symbol and the new company gets none.
- Split: the bar at 19:59 ET on the cutoff day goes to the twin; the next session's stays.
- Split with no twin, or with two: the run stops before writing.
- Renamed symbol that is not `<symbol>_old*`: the run stops before writing.
- Backup symbol without an instrument, now an instrument in production with later dates:
  the run stops before writing.
- Run killed during a week's `COPY`: the chunk exists and is empty; the rerun does not
  create it again and loads it.
- Week already complete: skipped. Week with a different number of bars: the run stops.
- Week the backup holds in four-hour chunks: one 7-day chunk in production.
- Checksum differs: production's transaction rolls back and the run stops, naming the week.
- Backup stops during a `COPY`: the week stays empty, the run stops naming it, and the rerun
  starts the backup and loads it.
- Production error or timeout in the `COPY`, the checksum or the compression: the week rolls
  back to empty and the run stops, naming it.
- Base backup starts during the load: workers finish their week and wait. Still running
  after six hours: the run stops.
- Run killed with jobs paused and timers held: the rerun resumes the jobs, holds the timers
  until its own release points, then starts them.
- Daily timer disabled before the run: it is not started at release.
- Minute timer enabled: the run stops before writing.
- Ticker moved between a failed run and its rerun: no bars are left under its old symbol and
  the counts per symbol match the backup's.
- `caggs verify` fails once: the named views are repaired and verified again.
- Symbol with a `PROVIDER_HOLE` row over 2026-12-07 to 12-11: no second row over them.
- Symbol with an `UNKNOWN` row from 2020 to 2026-12-11: the row is unchanged and the new row
  starts at the next session.
- Delisted symbol, or one never fetched: no gap row added.
- Insert of a bar that already exists: the stored bar keeps its provider.

## Risk Assessment

### Technical Risks

- The rebuild of the rollups is the longest step and shares the host with production. In
  October the same build ran beside the daily passes without a failure.
- The rebuild runs for more than a day, so it can overlap the Sunday base backup. It
  writes far less log than the load, and `/data` has 1.1 TB free.

### Mitigation Strategies

- Every step resumes from the state of the data, so it can be stopped at any time.
- The copies of the backup stay until slice 180 is done.

## Implementation Notes

### Development Approach

1. Migration, insert paths and the tests that insert bars.
2. The symbol map, then the load, then the gap rows, each with its tests.
3. The cutover script and its dry run.
4. Documentation.
5. After the release: the restore, the volume check and the report.

Effort: 3/5.

### Special Considerations

- Compare times in UTC. A week boundary written without a zone is read in the host's local
  time and matches nothing.
- Both connections set `TimeZone` to UTC, because the checksum is taken over text.
