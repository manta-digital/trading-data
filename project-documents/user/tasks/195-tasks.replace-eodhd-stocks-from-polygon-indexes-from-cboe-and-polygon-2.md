---
docType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
project: trading-data
lld: user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md
parent: user/architecture/140-slices.data-quality-operations.md
dependencies: [176, 178, 180]
projectState: >
  File 1 is done on the slice branch: stock bars come from Polygon by session, the
  stocks' daily state rows say polygon, and splits rescale volume. The indexes are
  still read one by one from EODHD. The minute migration track ends at 081.
dateCreated: 20261231
dateUpdated: 20261231
status: not_started
---

# Tasks: Replace EODHD (2 of 5: indexes and the hole check)

## Context Summary

- Part 2 of slice 195. Tasks 14 to 25 are stage 2, the indexes; Tasks 26 to 28 are stage 3, the hole check.
- The conventions and the rule for existing tests in file 1 apply here.
- Decisions implemented: D5 (every kept index names its source), D6 (breadth under new symbols), D12 (holes reported, then filled).
- Builds on file 1: `api/polygon.py`, `polygon_session`, `split_store`, `update_data_gaps(counts_attempt=False)`, `health_daily_sources.py`.
- Next: file 3, the symbol list.

**Decided during the breakdown** (the design is updated to match)

- *Provider names.* `ProviderType` gains `CBOE` (`cboe`), `TREASURY` (`treasury`) and `CALCULATED` (`calculated`). `sources.yaml` uses the same words, and an index's state row carries its source's name. Indexes from Polygon therefore share the name `polygon` with the stocks, so the session read of file 1 also selects by instrument type.
- *The cutover renames the index state rows,* not the migration. The mapping is in `sources.yaml`, which changes over time; a migration must not. `--undo` has them in one place too.
- *Breadth symbols* keep the codes EODHD uses, with the new ending: `ADVN`, `DECN`, `UNCN` (NYSE stocks up, down, unchanged), `AVVN`, `DVCN` (volume up, down), `TRIN`; for NASDAQ `ADVQ`, `DECQ`, `UNCQ`, `AVVQ`, `DVCQ`, `TRINQ`.
- *Breadth is calculated again* for the sessions the stock bars re-read, because a bar may have been revised.
- *An answer from trading-engine or mt-ui that comes later* is added to the note and to `sources.yaml` before the cutover. If none has come, the API's own log decides, which D5 records.

## Tasks

### Task 14: Real answers of the index sources (effort 2)

- [ ] **Add subcommands to `scripts/cut_195_fixtures.py`**
  - [ ] `indexes`: Polygon's indexes and currency rates of two sessions, cut to some 20 rows and all pairs `DXY` needs.
  - [ ] `cboe`: the last 30 lines of files with four prices (`VIX`), with only a close (`SPX`), and of a yield (`TNX`), with their real headers. Follow the redirect.
  - [ ] `treasury`: one year's file, cut to 30 days that hold a bond holiday on which the stock market was open.
- [ ] **Extend the README**

**Commit**: `test: add real answers of the index sources`

### Task 15: Migration 082 and the provider names (effort 2)

- [ ] **Add the three provider names** and accept them in `calendar_reconcile.py`
- [ ] **Write migration 082**
  - [ ] `instruments.close_only_from date`, nullable.
  - [ ] The 12 breadth rows by the table in D7: type `INDEX`, exchange and venue `CALC`, calendar NYSE, USD, symbol and `canonical_id` `{code}.CALC`. An existing row is left as it is.
- [ ] **Test it**: run twice, 12 rows, the columns of one row in full; the application role can read and write the column.

**Commit**: `feat: add breadth symbols and close_only_from`

### Task 16: `sources.yaml` (effort 2)

- [ ] **Write the loader** in `data/acquisition/index_bars/` (D5): per index our symbol, source, code at the source, scale, first date, whether only whole points are published, and the reason when it differs
  - [ ] It raises on an unknown source or field, a symbol named twice, and a scale of zero.
- [ ] **Write a first file** with the design's mapping: 238 from Polygon, 38 and the two renamed ones from Cboe, nine yields, `DXY`, and the 12 breadth series. `^TNX` gets the source of `TNX`.
- [ ] **Test it**
  - [ ] Each error above. The shipped file loads and holds `VIX`, `NDX`, `GSPC`, `DJI`, `TNX`, `^TNX` and `DXY`.
  - [ ] The built wheel contains the file.

**Commit**: `feat: name the source of every kept index`

### Task 17: The Polygon index reader (effort 1)

- [ ] **Add reading of the grouped indexes and currency rates** to `api/polygon.py`, with the answers of Task 3
- [ ] **Write the reader**: rows of one session to our bars, by code and scale, volume 0
- [ ] **Test it**: the fixture; an index missing from the answer gives no bar and no error; an unpublished session gives "not published yet".

**Commit**: `feat: read indexes from Polygon`

### Task 18: The Cboe reader (effort 2)

- [ ] **Write the reader** (D5, table of failures): one file per index, whole, with redirects followed, three tries
  - [ ] A file with only a close gives open, high and low equal to it.
  - [ ] Match columns by name, whatever their case and order.
  - [ ] The result says whether the file is current, behind or broken.
- [ ] **Test it**
  - [ ] The three fixtures, with the scale of the yields and `DJI` as 100 times `DJX`.
  - [ ] One session behind: late, no error. It ends before our newest bar, has another header, or is an HTML page: an error for that index only.

**Commit**: `feat: read indexes from Cboe`

### Task 19: The Treasury reader (effort 1)

- [ ] **Write the reader**: the current year's file, and the year before when a wanted session lies in it; nine yields, close only
- [ ] **Test it**: the fixture; the first session of a year; a trading day without a yield because of a bond holiday is answered and empty, not late; a missing column is an error.

**Commit**: `feat: read Treasury yields`

### Task 20: The dollar index (effort 1)

- [ ] **Write `dollar_index.py`**: the published six-currency formula on one session's closes, close only. Weights and constant are named, with their source.
- [ ] **Test it**
  - [ ] A value calculated by hand from the fixture. Rates quoted the other way round are inverted.
  - [ ] One of the six currencies is missing: no `DXY` bar that day, and the day counts as late.

**Commit**: `feat: calculate the dollar index`

### Task 21: Breadth (effort 3)

- [ ] **Write `breadth.py`** (D6): the 12 series for a range of sessions, in one query over the daily bars
  - [ ] Common stocks by listing exchange, delisted ones on the days they traded. The close before is adjusted for a split on the day itself.
  - [ ] TRIN is (up / down) / (volume up / volume down). If a divisor is zero, that day has no TRIN.
  - [ ] It starts on 2025-01-02 and calculates a session only when its stock bars are answered (`daily_session_reads`).
- [ ] **Test it** (integration)
  - [ ] Up, down and unchanged on both exchanges; a split day that would look like a fall; a stock delisted the next day; a stock without a bar the day before; an ETF and an index are not counted.
  - [ ] No stock down: no TRIN, the other five are there.
  - [ ] A session not answered yet is not calculated.

**Commit**: `feat: calculate market breadth`

### Task 22: The index step (effort 4)

- [ ] **Write the step** that runs all sources (D5, Reading; Data Flow item 4)
  - [ ] It works when a kept index lacks a completed session, and at each daily pass for the re-read sessions.
  - [ ] Each source on its own: one that fails is logged and the others go on. The step raises at the end.
  - [ ] Per index one transaction under its lock: only missing or changed sessions are written; gaps with `counts_attempt=False`; the state row under the source's name; `close_only_from` when it is empty and the first close-only session is stored.
  - [ ] A session its source has not reached yet gets no gap row. One the source passed without a value gets `PROVIDER_HOLE`.
- [ ] **Wire it into the runner** after the stock bars, inside `polygon_session`. At 12:35 UTC it runs when the stock bars are complete. A run limited to some symbols skips it.
- [ ] **Take the indexes out of the old ways** in the same commit
  - [ ] The per-symbol read and the stock session read no longer select type `INDEX`.
  - [ ] The symbol-list update no longer fetches EODHD's index list and compares no row of type `INDEX`.
  - [ ] `mt data pull 1d` refuses an index and says its source is read whole every day.
- [ ] **Test it** (integration)
  - [ ] Cboe's file ends before our newest bar: that source fails, the others are stored, nothing is stored from it.
  - [ ] A second run with the same answers writes nothing. A corrected value in a file is written.
  - [ ] A Treasury holiday that is a trading day: no yield for that day, a `PROVIDER_HOLE` row, and nothing to do afterwards.
  - [ ] Killed between two indexes and run again: all are stored once.
  - [ ] The symbol list runs after stage 2: ended indexes stay ended, `.CALC` rows stay active.
  - [ ] The index step fails: the stock bars are stored, the price check runs, the pass is FAILED.

**Commit**: `feat: read every index from its own source`

### Task 23: `mt data indexes check` and the final `sources.yaml` (effort 3)

- [ ] **Write the command** in its own module (D5, Entry rule): per index the closes of the last `INDEX_CHECK_SESSIONS` sessions against the stored ones, within `INDEX_CLOSE_AGREES` (yields: 0.02 points)
  - [ ] It prints per source the number compared, the number that differ, and the reason in the file for each. Exit code 1 while one differs without a reason.
  - [ ] It only reads the database and runs inside `polygon_session`.
- [ ] **Test it**: agreeing, differing with and without a reason, a yield 0.01 and one 0.03 points off, no stored bar.
- [ ] **Run it against production's stored closes and finish the file**
  - [ ] Find the cause of each difference and write it into the index's line. `US3M`, `NCI`, `NQROBO` and `NQEM` are known.
  - [ ] An index whose difference has no cause leaves the file, and so ends.
  - [ ] Note under this task: numbers per source, reasons written, indexes that left.
- [ ] **Success criteria**
  - [ ] The command exits 0 for the committed file.

**Commit**: `feat: add mt data indexes check`

### Task 24: Tell the readers, the API and the health check (effort 3)

- [ ] **Ask trading-engine and mt-ui which indexes they read** (Integration Points)
  - [ ] Send both: the list of indexes that end, `close_only_from`, and the `.CALC` series. Find the sessions with `ListAgents`; if none answers there, open an issue in their repository.
  - [ ] Record in `project-documents/user/notes/195-index-readers.md` what was sent, when, and what was answered. An index one of them needs gets a source or stays.
- [ ] **Add `close_only_from` to `GET /api/v1/symbols/{symbol}`** (API Contracts), and to `docs/api/reference.md`, `agents.md` and `openapi.json`. The reference gets the table of index sources and says what `.CALC` counts.
- [ ] **Add the health row `indexes`**: it names every index more than one session late; a failed source counts as late from the second session on
- [ ] **Test them**
  - [ ] The field for a close-only index, and null for a stock. An ended index has `active: false`, a `.CALC` symbol `active: true`.
  - [ ] An index missing from Polygon's answer for three sessions is named. One session late passes. `DXY` without a currency for two sessions is named.
  - [ ] The row stays green after a Treasury holiday that is a trading day.

**Commit**: `feat: serve and watch the new index sources`

### Task 25: The cutover of stage 2 (effort 3)

- [ ] **Write `scripts/cutover_195_indexes.py`** (Migration Plan). Its steps:
  - [ ] Step 1: Refuse while `read_history_weeks` returns a week, while the stock cutover is not done, or without `195-index-readers.md`.
  - [ ] Step 2: Hold the daily timer, install the release, apply migration 082.
  - [ ] Step 3: Write `195-ended-indexes-{stamp}.csv` (symbol, old flag, old end date), open it and count it.
  - [ ] Step 4: Rename the state rows of the kept indexes to their source.
  - [ ] Step 5: End every other index: the flag, and its last bar as `delisted_date`.
  - [ ] Step 6: Run the index step once, breadth from 2025-01-02 included. Refresh the daily rollups as in Task 12.
  - [ ] Step 7: Release the timer, restart the services, print the `indexes` health row.
  - [ ] `--dry-run` prints how many indexes stay and end, and writes nothing.
  - [ ] `--undo` as the Migration Plan says; `.CALC` rows are marked ended.
- [ ] **Test it**
  - [ ] Killed after every step and run again: the end state is that of an undisturbed run.
  - [ ] `--undo` restores flags, dates and state rows, also when run twice.
  - [ ] Each refusal, before anything is touched.
- [ ] **Update the documents**: runbook, `CHANGELOG.md`, `README.md`, `reference/daily-price-quality.md`
- [ ] **Run the checks of Task 13**, and `test/load/test_167_data_status_nfr.py`

**Commit**: `feat: add the cutover to the new index sources`

### Task 26: The hole report (effort 3)

- [ ] **Write the report part of `scripts/check_195_daily_holes.py`** (D12): stored daily bars of stocks since 2016-01-04 against Alpaca's, session by session, through `TradedBarsClient`
  - [ ] The file has symbol, day, Alpaca's bar, and whether both histories are the same company by the price check's test. Reuse that test; move it into a function of its own if needed.
  - [ ] It works in batches and appends to the file, so a stopped run continues after the last finished batch.
  - [ ] A refusal by Alpaca stops it with a message. A symbol whose name Alpaca cannot know (`_old`) is left out and counted.
- [ ] **Test it**
  - [ ] A hole, a bar both have, a day neither has, a day before the first stored bar, a ticker that belonged to another company.
  - [ ] Stopped after the first batch and run again: the same file as in one run.

**Commit**: `feat: report missing daily bars against Alpaca`

### Task 27: Filling the holes (effort 3)

- [ ] **Add `--fill FILE`** (D12)
  - [ ] Refuse while `read_history_weeks` returns a week. Check that the file is complete.
  - [ ] Per symbol one transaction under its lock: the bars that pass the test, volume by the splits after the day; `first_data_date`; the gap rows with `force_reset_terminal`, the window widened to the whole gap row; the state row.
  - [ ] The days of a widened row that stay empty keep their status.
  - [ ] Then the rollups and the two coverage commands, as in Task 12.
- [ ] **Test it**
  - [ ] Repeating the fill changes nothing. A filled hole has no gap row.
  - [ ] One day filled inside a gap row of five: four days remain as they were.
  - [ ] A split after the hole: the volume is in today's shares.
  - [ ] Killed between two symbols and run again. An existing bar is never changed.
  - [ ] A line that fails the company test is not stored, and is counted.

**Commit**: `feat: fill missing daily bars from Alpaca`

### Task 28: Close stages 2 and 3 (effort 1)

- [ ] **Describe the hole script** in the runbook and in `reference/daily-price-quality.md`
- [ ] **Run the checks of Task 13**, and walkthrough step 3 (`mt data indexes check --sessions 10`). Note the numbers here.
- [ ] **Success criteria**
  - [ ] `rg "eodhd" src/manta_trading/data/acquisition/index_bars` finds nothing, and no pass asks EODHD for an index.

**Commit**: `docs: describe the hole check`

## In Phase 7, After This File's Commits

1. After Task 25's commit: release, `scripts/cutover_195_indexes.py`, `sudo mt-run data health`. The API returns `GSPC.INDX` at most one session old.
2. After Task 28's commit: release, the hole report, then the fill, while the paid Alpaca plan is active if possible.
