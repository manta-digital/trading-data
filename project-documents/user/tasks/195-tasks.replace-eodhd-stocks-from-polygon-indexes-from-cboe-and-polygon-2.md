---
docType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
project: trading-data
lld: user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md
parent: user/architecture/140-slices.data-quality-operations.md
dependencies:
- 176
- 178
- 180
projectState: 'State when this file starts, on the slice branch: file 1 is done. Stock
  bars come from Polygon by session, the stocks'' daily state rows say polygon, and
  splits rescale volume. The indexes are still read one by one from EODHD. File 1 has
  added 081 to the minute migration track, whose last entry it now is.

  '
dateCreated: 20261231
dateUpdated: 20261231
status: not_started
revision_number: 1
---

# Tasks: Replace EODHD (2 of 5: indexes and the hole check)

## Context Summary

- Part 2 of slice 195. Tasks 14 to 25 are stage 2, the indexes; Tasks 26 to 28 are stage 3, the hole check.
- The conventions and the rule for existing tests in file 1 apply here.
- Decisions implemented: D5 (every kept index names its source), D6 (breadth under new symbols), the breadth rows of D7's table, D12 (holes reported, then filled).
- Builds on file 1: `api/polygon.py`, `polygon_session`, `split_store`, `update_data_gaps(counts_attempt=False)`, the function that takes sessions out of gap rows (Task 8a), `health_daily_sources.py`, `scripts/cutover_195_common.py`.
- Next: file 3, the symbol list.

**Decided during the breakdown** (the design is updated to match)

- *Provider names.* `ProviderType` gains `CBOE` (`cboe`), `TREASURY` (`treasury`) and `CALCULATED` (`calculated`). `sources.yaml` uses the same words, and an index's state row carries its source's name. Indexes from Polygon therefore share the name `polygon` with the stocks, so the session read of file 1 also selects by instrument type.
- *The cutover renames the index state rows,* not the migration. The mapping is in `sources.yaml`, which changes over time; a migration must not. `--undo` has them in one place too.
- *Breadth symbols* keep the codes EODHD uses, with the new ending: `ADVN`, `DECN`, `UNCN` (NYSE stocks up, down, unchanged), `AVVN`, `DVCN` (volume up, down), `TRIN`; for NASDAQ `ADVQ`, `DECQ`, `UNCQ`, `AVVQ`, `DVCQ`, `TRINQ`.
- *Exchanges in breadth.* `eodhd_exchange` is exactly `NYSE` or `NASDAQ`. `NYSE ARCA`, `NYSE MKT` and `AMEX` are other exchanges. On 2026-12-28 that gives 882 NYSE stocks up. `trading_calendar_id` does not tell them apart.
- *The index step never writes older history.* It writes the sessions after an index's last stored bar, and the last `DAILY_REFRESH_TRAILING_SESSIONS` again. Otherwise a file with only closes would replace EODHD's open, high and low. So the file needs no first date per index.
- *Before the cutover the index step stops.* While a kept index's daily row still says `eodhd`, the step fails with a message that names the cutover script. Stock bars are stored all the same.
- *Breadth is calculated again* for the sessions the stock bars re-read, because a bar may have been revised.
- *A session without a value.* It is a hole only when the source has a later value for that index; then it gets `PROVIDER_HOLE`. Until then there is no gap row and the index is late. This holds for every source: a bond holiday at the Treasury, an index missing from Polygon's answer, a currency missing for `DXY`. *Late* counts the sessions after an index's last stored bar.
- *Cboe's file may end one session before our newest bar.* EODHD's bar can be the newer one at the first run. The file is broken only when it ends more than one session before it.
- *An answer from trading-engine or mt-ui that comes later* is added to the note and to `sources.yaml` before the cutover. If none has come, the API's own log decides, which D5 records.

## Tasks

### Task 14: Real answers of the index sources (effort 2)

- [ ] **Add subcommands to `scripts/cut_195_fixtures.py`**
  - [ ] `indexes`: Polygon's indexes and currency rates of two sessions, cut to some 20 rows and all pairs `DXY` needs.
  - [ ] `cboe`: the last 30 lines of files with four prices (`VIX`), with only a close (`SPX`, `DJX`), and of a yield (`TNX`), with their real headers. Follow the redirect.
  - [ ] `treasury`: one year's file, cut to 30 days that hold a bond holiday on which the stock market was open, and the last five days of the year before.
- [ ] **Write a README** in `test/fixtures/cboe/` and `treasury/`, and extend Polygon's

**Commit**: `test: add real answers of the index sources`

### Task 15: Migration 082 and the provider names (effort 2)

- [ ] **Add the three provider names** and accept them in `calendar_reconcile.py`
- [ ] **Write migration 082**
  - [ ] `instruments.close_only_from date`, nullable.
  - [ ] The 12 breadth rows by the table in D7: type `INDEX`, `asset_class` `index`, exchange and venue `CALC`, calendar NYSE, USD, symbol and `canonical_id` `{code}.CALC`. An existing row is left as it is.
- [ ] **Test it**: run twice, 12 rows, the columns of one row in full; the application role can read and write the column.

**Commit**: `feat: add breadth symbols and close_only_from`

### Task 16: `sources.yaml` (effort 2)

- [ ] **Write the loader** in `data/acquisition/index_bars/` (D5): per index our symbol as stored (`GSPC.INDX`, `ADVN.CALC`, `^TNX`), source, code at the source, scale, whether only whole points are published, and the reason when it differs
  - [ ] It raises on an unknown source or field, a symbol named twice, and a scale of zero.
- [ ] **Write a first file** with the design's mapping: 238 from Polygon, 38 and the two renamed ones from Cboe, nine yields, `DXY`, and the 12 breadth series. `^TNX` gets the source of `TNX`.
- [ ] **Test it**
  - [ ] Each error above. The shipped file loads and holds the stored symbols of `VIX`, `NDX`, `GSPC`, `DJI`, `TNX`, `^TNX` and `DXY`.
  - [ ] The built wheel contains the file.

**Commit**: `feat: name the source of every kept index`

### Task 17: The Polygon index reader (effort 1)

- [ ] **Add reading of the grouped indexes and currency rates** to `api/polygon.py`, with the answers of Task 14
- [ ] **Write the reader**: rows of one session to our bars, by code and scale, volume 0
- [ ] **Test it**: the fixture; an index missing from the answer gives no bar and no error; an unpublished session gives "not published yet".

**Commit**: `feat: read indexes from Polygon`

### Task 18: The Cboe reader (effort 2)

- [ ] **Write the reader** (D5, table of failures): one file per index, whole, three tries, `follow_redirects=True` (httpx follows none by default)
  - [ ] A file with only a close gives open, high and low equal to it.
  - [ ] Match columns by name, whatever their case and order.
  - [ ] The result says whether the file is current, behind or broken.
- [ ] **Test it**
  - [ ] The three fixtures, with the scale of the yields and `DJI` as 100 times `DJX`.
  - [ ] One session behind: late, no error, also when our newest bar is EODHD's of the session after. It ends two sessions before our newest bar, has another header, or is an HTML page: an error for that index only.
  - [ ] A 301 to the file is followed.

**Commit**: `feat: read indexes from Cboe`

### Task 19: The Treasury reader (effort 1)

- [ ] **Write the reader**: the current year's file, and the year before when a wanted session lies in it; nine yields, close only. Refused or no connection: three tries, then an error, and the next firing asks again
- [ ] **Test it**: the fixture; the first session of a year; a trading day without a yield because of a bond holiday gives no bar and no error; a missing column is an error; refused three times is an error of this source.

**Commit**: `feat: read Treasury yields`

### Task 20: The dollar index (effort 1)

- [ ] **Write `dollar_index.py`**: the published six-currency formula on one session's closes, close only. Weights and constant are named, with their source.
- [ ] **Test it**
  - [ ] A value calculated by hand from the fixture. Rates quoted the other way round are inverted.
  - [ ] One of the six currencies is missing: no `DXY` bar that day, and no error.

**Commit**: `feat: calculate the dollar index`

### Task 21: Breadth (effort 3)

- [ ] **Write `breadth.py`** (D6): the 12 series for a range of sessions, in one query over the daily bars
  - [ ] Common stocks by listing exchange, as the Context Summary says, delisted ones on the days they traded. The close before is adjusted for a split on the day itself.
  - [ ] TRIN is (up / down) / (volume up / volume down). If a divisor is zero, that day has no TRIN.
  - [ ] It starts on 2025-01-02 and calculates a session only when its stock bars are answered (`daily_session_reads`).
- [ ] **Test it** (integration)
  - [ ] Up, down and unchanged on both exchanges; a split day that would look like a fall; a stock delisted the next day; a stock without a bar the day before; an ETF and an index are not counted.
  - [ ] One stock each on `NYSE ARCA`, `NYSE MKT`, `AMEX` and `BATS`: counted in neither.
  - [ ] No stock down: no TRIN, the other five are there.
  - [ ] A session not answered yet is not calculated.

**Commit**: `feat: calculate market breadth`

### Task 22a: The index step (effort 3)

- [ ] **Write the step** that runs all sources (D5, Reading; Data Flow item 4)
  - [ ] It works when a kept index lacks a completed session, and at each daily pass for the re-read sessions. For those breadth is calculated again too, after the stock bars.
  - [ ] Each source on its own: one that fails is logged and the others go on. A broken Cboe file stops that index only. The step raises at the end and names what failed.
  - [ ] A kept index whose daily row still says `eodhd` stops the whole step before it reads anything, with a message that names `scripts/cutover_195_indexes.py`.
  - [ ] Per index one transaction under its lock: the sessions after its last stored bar and the re-read ones are written, if missing or changed; gap rows as in Task 8a; the state row under the source's name; `close_only_from` when it is empty and the first close-only session is stored.
  - [ ] A session without a value gets `PROVIDER_HOLE` only once a later one of that index is stored, by the rule in the Context Summary.
- [ ] **Name the provider of an index's daily row** from `sources.yaml` in the function of Task 5 that names the provider of a stock's
- [ ] **Test it** (integration)
  - [ ] One Cboe file ends two sessions before our newest bar: nothing is stored for that index, the other Cboe files and the other sources are, and the step fails.
  - [ ] Cboe does not answer at all: Polygon, Treasury and breadth are stored. The same with the Treasury refusing: only the yields are missing.
  - [ ] A second run with the same answers writes nothing. A corrected value of one of the last five sessions is written; one from last year is not.
  - [ ] A stock's bar of a re-read session is corrected from up to down: `ADVN` and `DECN` of that day change.
  - [ ] A Treasury holiday that is a trading day: no yield for that day. After the next day's yields it has a `PROVIDER_HOLE` row, and nothing is left to do.
  - [ ] A currency is missing: no gap row for `DXY`. The next session has all six: the day before becomes `PROVIDER_HOLE`.
  - [ ] Killed between two indexes and run again: all are stored once.
  - [ ] A kept index still on `eodhd`: the message, and nothing read or written. An ended one on `eodhd` does not matter.

**Commit**: `feat: read every index from its own source`

### Task 22b: The daily pass uses it (effort 3)

- [ ] **Wire it into the runner** after the stock bars, inside `polygon_session`. It runs at both firings, at 12:35 UTC also when the stock bars are already complete. A run limited to some symbols skips it.
- [ ] **Take the indexes out of the old ways** in the same commit
  - [ ] The per-symbol read and the stock session read no longer select type `INDEX`: `iter_active_instruments` in `data/acquisition/symbols.py` and `pending_daily_symbols` in `daemon/daily.py`.
  - [ ] The symbol-list update no longer fetches EODHD's index list and compares no row of type `INDEX`: `fetch_v1_universe` in `universe/rebuild.py`, the `SymbolListSource` protocol in `universe/symbol_list_update.py`, and `fetch_indx` of the client.
  - [ ] `_load_instruments` in `symbol_list_update.py` leaves out the rows of type `INDEX`. Otherwise `diff_symbol_list` would mark every index delisted, because the list no longer holds it. The number of active rows for the delist guard then counts stocks only.
  - [ ] `mt data pull 1d` refuses an index and says its source is read whole every day.
- [ ] **Test it** (integration)
  - [ ] An index whose row says `polygon` is not read as a stock.
  - [ ] A whole pass with an EODHD client that fails on every index symbol: COMPLETE, all indexes stored.
  - [ ] The symbol list runs after stage 2: ended indexes stay ended, kept ones and `.CALC` rows stay active, and the count of active rows holds no index.
  - [ ] The index step fails: the stock bars are stored, the price check runs, the pass is FAILED. The same before the cutover.
- [ ] **Update the existing tests.** D5 reverses `test_index_code_comes_out_as_code_dot_indx` in `test_symbol_list_diff.py`: the symbol list inserts no index any more, so it goes. `test_fetch_indx_returns_list` goes with its method, and so does the `fetch_indx` of the fakes in `unit/universe/conftest.py` and `integration/symbol_list_support.py`.
- [ ] **Success criteria**
  - [ ] `rg "fetch_indx" src test` finds nothing.

**Commit**: `feat: move the indexes off EODHD`

### Task 23a: `mt data indexes check` (effort 2)

- [ ] **Write the command** in `cli/commands/indexes.py` (D5, Entry rule): per index the closes of the last `INDEX_CHECK_SESSIONS` sessions against the stored ones, within `INDEX_CLOSE_AGREES` (yields: `INDEX_YIELD_AGREES`, 0.02 points)
  - [ ] It prints per source the number compared, the number that differ, and the reason in the file for each. Exit code 1 while one differs without a reason.
  - [ ] `--sessions N` replaces the default `INDEX_CHECK_SESSIONS`.
  - [ ] It reads the sources itself, through the readers of Tasks 17 to 20, inside `polygon_session`. The database is only read. The calculated breadth has nothing to be compared with and is left out.
  - [ ] It also lists the active indexes that are not in the file. Those end at the cutover.
- [ ] **Test it**: agreeing, differing with and without a reason, a yield 0.01 and one 0.03 points off, no stored bar, an active index without a line.

**Commit**: `feat: add mt data indexes check`

### Task 23b: Which indexes stay (effort 2)

- [ ] **Run the command against production's stored closes** and look for the cause of each difference. Write it into the index's line. The cause is known for `US3M`; for `NCI`, `NQROBO` and `NQEM` only the size of the difference is.
- [ ] **Then ask trading-engine and mt-ui which indexes they read** (Integration Points), before any index leaves the file
  - [ ] Send both: the active indexes without a line, those whose difference has no cause, `close_only_from`, and the `.CALC` series. Find the sessions with `ListAgents`; if none answers there, open an issue in their repository.
  - [ ] Record in `project-documents/user/notes/195-index-readers.md` what was sent, when, and what was answered. The note has a list `needed`, one stored symbol per line, which may be empty.
- [ ] **Finish the file**
  - [ ] A needed index gets a source and a line. If its difference has no cause, it stays all the same, and its line gives the size of the difference and who reads it. If no free source has it, the reader is told so, with the nearest index we keep, and it leaves `needed`.
  - [ ] Any other index whose difference has no cause leaves the file, and so ends.
  - [ ] Note under this task: numbers per source, reasons written, indexes that left.
- [ ] **Success criteria**
  - [ ] The command exits 0 for the committed file, and every symbol of `needed` is in it.

**Commit**: `feat: settle which indexes stay`

### Task 24: Serve and watch the indexes (effort 2)

- [ ] **Add `close_only_from` to `GET /api/v1/symbols/{symbol}`** (API Contracts): at the end of `_INSTRUMENT_SQL`, which is read by position, and in `SymbolDetail`. Correct the comment in `get_symbol` that says the schema must not change
- [ ] **Update `docs/api/reference.md` and `agents.md`, and write `openapi.json` with `scripts/dump_openapi.py`.** The reference gets the table of index sources and says what `.CALC` counts.
- [ ] **Add the health row `indexes`**: it names every index of `sources.yaml` that is more than one session late, and no ended one; a failed source counts as late from the second session on
- [ ] **Test them**
  - [ ] The field for a close-only index, and null for a stock. An ended index has `active: false`, a `.CALC` symbol `active: true`.
  - [ ] An index missing from Polygon's answer for three sessions is named. One session late passes. `DXY` without a currency for two sessions is named.
  - [ ] The row stays green after a Treasury holiday that is a trading day, and with an ended index whose last bar is a year old.

**Commit**: `feat: serve and watch the new index sources`

### Task 25: The cutover of stage 2 (effort 3)

- [ ] **Write `scripts/cutover_195_indexes.py`** (Migration Plan). Its steps:
  - [ ] Step 1: Refuse while `read_history_weeks` returns a week, unless `require_passed("prices")`, without `195-index-readers.md`, or while an index of its list `needed` is not in `sources.yaml`. Take the Polygon lock.
  - [ ] Step 2: Hold the timers. Write `195-ended-indexes-{stamp}.csv` with the flag and end date of every index row, open it and count it. If one exists, use it: after Step 5 the old values are only there.
  - [ ] Step 3: Install the release, apply migration 082. The file is written before, so it holds no `.CALC` row.
  - [ ] Step 4: Rename the state rows of the kept indexes to their source.
  - [ ] Step 5: End every other index: the flag, and its last bar as `delisted_date`.
  - [ ] Step 6: Run the index step once, breadth from 2025-01-02 included. Then the rollups, by `cutover_195_common.py`.
  - [ ] Step 7: Restart the services, release the timers, print the `indexes` health row.
  - [ ] `--dry-run` prints how many indexes stay and end, and writes nothing.
  - [ ] `--undo PREVIOUS_TAG` as the Migration Plan says: flags and dates from the file, the daily state rows of type `INDEX` back to `eodhd`, `.CALC` rows marked ended, then `install` with that tag. The daily rows of stocks keep `polygon`.
- [ ] **Test it**
  - [ ] Killed after every step and run again: the end state is that of an undisturbed run.
  - [ ] Afterwards the active index rows are exactly the symbols of `sources.yaml`. Every other index has the flag and a `delisted_date`.
  - [ ] `--undo` restores flags, dates and state rows, also when run twice, and after a run that was killed after Step 5 and run again. A stock's state row is untouched.
  - [ ] Each refusal, before anything is touched.
- [ ] **Update the documents**: runbook, `CHANGELOG.md`, `README.md`, `reference/daily-price-quality.md`
- [ ] **Run the closing checks**: unit tier, integration tier, format, lint, types and `test/load/test_167_data_status_nfr.py`. Compare with Task 1 of file 1; nothing new fails

**Commit**: `feat: add the cutover to the new index sources`

### Task 26: The hole report (effort 3)

- [ ] **Write the report part of `scripts/check_195_daily_holes.py`** (D12): stored daily bars of stocks since 2016-01-04 against Alpaca's, session by session, through `TradedBarsClient.fetch` with `ALPACA_SYMBOLS_PER_REQUEST` symbols at a time
  - [ ] The file has symbol, day, Alpaca's bar, and whether both histories are the same company by the price check's test.
  - [ ] That test is `_same_company` in `price_level.py`, and it judges only days with a stored bar. Add a public function there that builds level and factor and gives the verdict per stored day; `correct_daily_bars` uses it too. A hole passes when the nearest stored day before it and the nearest after it, as far as they exist, both pass.
  - [ ] Each finished batch is a file of its own in `/data/backup/195-daily-holes-{stamp}/`, written under a temporary name and renamed. A rerun continues the newest folder that has no end result. After the last batch they become `195-daily-holes-{stamp}.csv`, renamed into place last, so that this file is always complete.
  - [ ] A refusal by Alpaca stops it with a message. A symbol whose name Alpaca cannot know (`_old`) is left out and counted.
- [ ] **Test it**
  - [ ] A hole, a bar both have, a day neither has, a day before the first stored bar, a ticker that belonged to another company before the hole, and one that did after it.
  - [ ] Stopped after the first batch, and stopped while writing the second, then run again: the same file as in one run.

**Commit**: `feat: report missing daily bars against Alpaca`

### Task 27: Filling the holes (effort 3)

- [ ] **Add `--fill FILE`** (D12)
  - [ ] Refuse while `read_history_weeks` returns a week, and unless `require_passed("indexes")`. Take only a finished `.csv`, not a folder.
  - [ ] Per symbol one transaction under its lock: the bars that pass the test, volume by the splits after the day; `first_data_date`; the filled days taken out of the gap rows by the function of Task 8a, the other days keep their status; the decompression limit lifted.
  - [ ] Give the old `UNKNOWN` rows of all stocks, delisted ones too, their verdict: the days since 2016-01-04 that the report compared and that are still empty become `PROVIDER_HOLE`.
  - [ ] Then the rollups and the report `holes`, by `cutover_195_common.py`. Stage 4's cutover asks for that report.
- [ ] **Test it**
  - [ ] Without a PASS of the index cutover it refuses, and nothing is written.
  - [ ] Repeating the fill changes nothing. A filled hole has no gap row.
  - [ ] One day filled inside a gap row of five: four days remain as they were. The same row as `UNKNOWN`: those four are `PROVIDER_HOLE`, also for a delisted stock.
  - [ ] A symbol of a batch Alpaca refused keeps its `UNKNOWN` row.
  - [ ] A split after the hole: the volume is in today's shares.
  - [ ] Killed between two symbols and run again. An existing bar is never changed.
  - [ ] A line that fails the company test is not stored, and is counted.

**Commit**: `feat: fill missing daily bars from Alpaca`

### Task 28: Close stages 2 and 3 (effort 1)

- [ ] **Describe the hole script** in the runbook and in `reference/daily-price-quality.md`
- [ ] **Run the closing checks**, as in Task 25, and walkthrough step 3 (`mt data indexes check --sessions 10`). Note the numbers here.
- [ ] **Success criteria**
  - [ ] `rg "eodhd" src/manta_trading/data/acquisition/index_bars` finds only the check for rows not renamed yet. The pass of Task 22b with an EODHD client that refuses indexes shows that none is asked for.

**Commit**: `docs: describe the hole check`

## In Phase 7, After This File's Commits

1. After Task 25's commit: release, `scripts/cutover_195_indexes.py --dry-run`, then without it, `sudo mt-run data health`. The API returns `GSPC.INDX` at most one session old.
2. After Task 28's commit: release, the hole report, then the fill, while the paid Alpaca plan is active if possible.
