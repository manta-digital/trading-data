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
  splits rescale volume. The indexes are still read one by one from EODHD. File 1
  has added 081 to the minute migration track, whose last entry it now is.

  '
dateCreated: 20261231
dateUpdated: 20261231
status: not_started
revision_number: 4
---

# Tasks: Replace EODHD (2 of 5: indexes and the hole check)

## Context Summary

- Part 2 of slice 195. Tasks 14 to 25b are stage 2, the indexes; Tasks 26 to 28 are stage 3, the hole check.
- The conventions and the rule for existing tests in file 1 apply here.
- Decisions implemented: D5 (every kept index names its source), D6 (breadth under new symbols), the breadth rows of D7's table, D12 (holes reported, then filled).
- Builds on file 1: `api/polygon.py`, `polygon_session`, `split_store`, `update_data_gaps(counts_attempt=False)`, the function that takes sessions out of gap rows (Task 8a), `health_daily_sources.py`, `scripts/cutover_195_common.py`.
- Next: file 3, the symbol list.

**Decided during the breakdown** (the design is updated to match)

- *Provider names.* `ProviderType` gains `CBOE` (`cboe`), `TREASURY` (`treasury`) and `CALCULATED` (`calculated`). `sources.yaml` uses the same words, and an index's state row carries its source's name. Indexes from Polygon therefore share the name `polygon` with the stocks, so the session read of file 1 also selects by instrument type (Task 8b).
- *The cutover renames the index state rows,* not the migration. The mapping is in `sources.yaml`, which changes over time; a migration must not. `--undo` has them in one place too.
- *Breadth symbols* keep the codes EODHD uses, with the new ending: `ADVN`, `DECN`, `UNCN` (NYSE stocks up, down, unchanged), `AVVN`, `DVCN` (volume up, down), `TRIN`; for NASDAQ `ADVQ`, `DECQ`, `UNCQ`, `AVVQ`, `DVCQ`, `TRINQ`.
- *Exchanges in breadth.* `eodhd_exchange` is exactly `NYSE` or `NASDAQ`. `NYSE ARCA`, `NYSE MKT` and `AMEX` are other exchanges. On 2026-12-28 that gives 882 NYSE stocks up. `trading_calendar_id` does not tell them apart.
- *The index step never writes older history.* It writes the sessions after an index's last stored bar, and the last `DAILY_REFRESH_TRAILING_SESSIONS` again. Otherwise a file with only closes would replace EODHD's open, high and low. So the file needs no first date per index.
- *Before the cutover the index step stops.* While a kept index's daily row still says `eodhd`, the step fails with a message that names the cutover script. Stock bars are stored all the same.
- *The re-read sessions* are the last `DAILY_REFRESH_TRAILING_SESSIONS` completed ones. The index step works them out itself, by the function the stock walk uses (Task 8b); nothing is handed over between the two steps. Breadth is calculated again for them, because a stock's bar may have been revised. It is also calculated for every answered session since 2025-01-02 that has neither a value nor a gap row, so a session the stocks got late is not missed.
- *A session without a value.* It is a hole only when the source has a later value for that index; then it gets `PROVIDER_HOLE`. Until then there is no gap row and the index is late. This holds for every source: a bond holiday at the Treasury, an index missing from Polygon's answer, a currency missing for `DXY`. *Late* counts the sessions after an index's last stored bar.
- *Cboe's file may end one session before our newest bar.* EODHD's bar can be the newer one at the first run. The file is broken only when it ends more than one session before it.
- *`--undo` does not restore index bars.* The index step rewrites at most the last five sessions of an index. After an `--undo` the previous version reads each index's whole history from EODHD in its next pass and writes the bars of the last 14 days again (`DAILY_BAR_REVISION_DAYS`).
- *A calendar change.* `calendar_reconcile` removes an index's gap row on a day that is no session any more, under every provider. It gives an index no new gap row, because only the index step decides when an index has a hole.
- *An answer from trading-engine or mt-ui that comes later* is added to the note and to `sources.yaml` before the cutover. If none has come, the API's own log decides, which D5 records.

## Tasks

### Task 14: Real answers of the index sources (effort 2)

- [x] **Add subcommands to `scripts/cut_195_fixtures.py`**
  - [x] `indexes`: Polygon's indexes and currency rates of two sessions, cut to some 20 rows and all pairs `DXY` needs.
  - [x] `cboe`: the last 30 lines of files with four prices (`VIX`), with only a close (`SPX`, `DJX`), and of a yield (`TNX`), with their real headers. Follow the redirect.
  - [x] `treasury`: one year's file, cut to 30 days that hold a bond holiday on which the stock market was open, and the last five days of the year before.
- [x] **Write a README** in `test/fixtures/cboe/` and `treasury/`, and extend Polygon's

*Note:* Cboe has 41 of the codes tried: the 38, `SPX`, `DJX` and `MGTN`, which we also hold as `^MGTN`.

**Commit**: `test: add real answers of the index sources`

### Task 15: Migration 082 and the provider names (effort 2)

- [x] **Add the three provider names**
- [x] **Let `calendar_reconcile.py` know them**: they join `_PROVIDERS`, and `_opened_candidates` leaves out instruments of type `INDEX`
- [x] **Write migration 082**
  - [x] `instruments.close_only_from date`, nullable.
  - [x] The 12 breadth rows by the table in D7: type `INDEX`, `asset_class` `index`, exchange and venue `CALC`, calendar NYSE, USD, symbol and `canonical_id` `{code}.CALC`. An existing row is left as it is.
- [x] **Test it**
  - [x] The migration run twice, 12 rows, the columns of one row in full; the application role can read and write the column.
  - [x] A day becomes a session: an index gets no gap row, a stock does. A day is no session any more: the gap rows of a `cboe` and of a `polygon` index on it go.
- [x] **Update the existing test** `test_has_four_members` in `test_provider_types.py`: it gets the new count and a name without a number

*Note:* The migration adds rows of type `INDEX`, which the nightly symbol-list update would have ended at once. So its part of Task 22d (no index list, no index row compared) is done here, with its tests.

*Note:* EODHD's US list also holds `^TNX`, `^MGTN` and `^W5000`. They are left out of it too, or they would be inserted as new.

*Note:* `instruments rebuild --only-finnhub` leaves indexes out: it would have looked the breadth series up as companies.

*Note:* Tests that counted all instruments of an empty database now leave the 12 series out.

### Task 16: `sources.yaml` (effort 2)

- [x] **Write the loader** in `data/acquisition/index_bars/` (D5): per index our symbol as stored (`GSPC.INDX`, `ADVN.CALC`, `^TNX`), source, code at the source, scale, whether only whole points are published, and `differs`, a text for an index whose closes differ from the stored ones: the cause, or, for one a reader needs, "cause unknown" with the size of the difference and the reader
  - [x] Asked for a symbol that is not in the file, it raises. There is no default source.
  - [x] It raises on an unknown source or field, a symbol named twice, and a scale of zero.
- [x] **Write a first file** with the design's mapping: 238 from Polygon, 38 and the two renamed ones from Cboe, nine yields, `DXY`, and the 12 breadth series. `^TNX` gets the source of `TNX`.
- [x] **Test it**
  - [x] Each error above. The shipped file loads and holds the stored symbols of `VIX`, `NDX`, `GSPC`, `DJI`, `TNX`, `^TNX` and `DXY`.
  - [x] The built wheel contains the file.

*Note:* Of the yields only `IRX` and `^TNX` are stored at a tenth of Cboe's value (4.303, 5.056); `TNX`, `FVX` and `TYX` are stored as Cboe has them. So the scale 0.1 is on those two.

*Note:* `^MGTN` is Cboe's `MGTN` and has a line too: 302 lines, 238 from Polygon, 42 from Cboe, nine yields, `DXY`, 12 breadth series.

*Note:* The wheel test builds with `uv build` (half a second) and is skipped without uv.

**Commit**: `feat: add breadth symbols and name the source of every kept index`

### Task 17: The Polygon index reader (effort 1)

- [x] **Add reading of the grouped indexes and currency rates** to `api/polygon.py`, with the answers of Task 14
- [x] **Write the reader**: rows of one session to our bars, by code and scale, volume 0
- [x] **Test it**: the fixture; an index missing from the answer gives no bar and no error; an unpublished session gives "not published yet".

### Task 18: The Cboe reader (effort 2)

- [x] **Write the reader** (D5, table of failures): one file per index, whole, three tries, `follow_redirects=True` (httpx follows none by default)
  - [x] A file with only a close gives open, high and low equal to it. The volume is 0, whatever the file has.
  - [x] Match columns by name, whatever their case and order.
  - [x] The result says whether the file is current, behind or broken.
- [x] **Test it**
  - [x] The four fixtures of Task 14, with the scale of the yields and `DJI` as 100 times `DJX`.
  - [x] One session behind: late, no error, also when our newest bar is EODHD's of the session after. It ends two sessions before our newest bar, has another header, or is an HTML page: an error for that index only.
  - [x] A 301 to the file is followed.
  - [x] A header in lower case and another order of columns: read all the same.

*Note:* The files are fetched eight at once. If Cboe does not answer at all, 41 files that time out three times each would otherwise take half an hour.

*Note:* A refusal (403) is also tried three times, here and at the Treasury.

### Task 19: The Treasury reader (effort 1)

- [x] **Write the reader**: the current year's file, and the year before when a wanted session lies in it; nine yields, close only, volume 0. Refused or no connection: three tries, then an error, and the next firing asks again
- [x] **Test it**: the fixture; the first session of a year; a trading day without a yield because of a bond holiday gives no bar and no error; a missing column is an error; refused three times is an error of this source.

*Note:* A new year has no file (404) until its first yields are out. That is no error if the file of the year before was read.

### Task 20: The dollar index (effort 1)

- [x] **Write `dollar_index.py`**: the published six-currency formula on one session's closes, close only, volume 0. Weights and constant are named, with their source.
- [x] **Test it**
  - [x] A value calculated by hand from the fixture. Rates quoted the other way round are inverted.
  - [x] One of the six currencies is missing: no `DXY` bar that day, and no error.

*Note:* On 2026-12-17 the formula gives 106.032 where EODHD has 106.045; on 12-18 106.454 against 106.292. Polygon's currency day ends at midnight UTC. Task 23b judges it.

**Commit**: `feat: read indexes from Polygon, Cboe and the Treasury`

### Task 21: Breadth (effort 3)

- [x] **Write `breadth.py`** (D6): the 12 series for a range of sessions, in one query over the daily bars
  - [x] Common stocks (`eodhd_type` is `Common Stock`) by listing exchange, as the Context Summary says, delisted ones on the days they traded. The close before is adjusted for a split on the day itself.
  - [x] TRIN is (up / down) / (volume up / volume down). If a divisor is zero, that day has no TRIN.
  - [x] It starts on 2025-01-02 (`BREADTH_FIRST_SESSION`) and calculates a session only when its stock bars are answered (`daily_session_reads`).
- [x] **Test it** (integration)
  - [x] Up, down and unchanged on both exchanges; a split day that would look like a fall; a stock delisted the next day; a stock without a bar the day before; an ETF and an index are not counted.
  - [x] One stock each on `NYSE ARCA`, `NYSE MKT`, `AMEX` and `BATS`: counted in neither.
  - [x] No stock down: no TRIN, the other five are there.
  - [x] A session not answered yet is not calculated.

*Note:* Volumes are in millions of shares, as in EODHD's series: `daily_ohlcv` has eight digits before the point, and NYSE alone trades some four billion shares a day. The names of those four series say so.

*Note:* Volume is counted as traded: a split after the day is taken out of the stored one.

*Note:* A session is calculated once the one before it is answered too, because the close before comes from there.

*Note:* Measured on production: 882 NYSE stocks up on 2026-12-28, as in the design. All 500 sessions since 2025-01-02 take 20 seconds, the last six 1 second.

### Task 22a: Store one index (effort 3)

- [x] **Write the function that stores what a source says about one index** (D5, Reading): one transaction under the index's lock, with the decompression limit lifted as in `price_check.py`, because the first breadth run writes two years
  - [x] The sessions after its last stored bar and the re-read ones are written, if missing or changed. For a series without any bar, which only breadth has, the start is `BREADTH_FIRST_SESSION`.
  - [x] Gap rows as in Task 8a. A session without a value gets `PROVIDER_HOLE` only once a later one of that index is stored, by the rule in the Context Summary.
  - [x] The state row under the source's name from `sources.yaml`; `close_only_from` when it is empty and the first close-only session is stored.
- [x] **Test it** (integration)
  - [x] The same answer twice writes nothing the second time. A corrected value of one of the last five sessions is written; one from last year is not.
  - [x] A Treasury holiday that is a trading day: no yield for that day. After the next day's yields it has a `PROVIDER_HOLE` row, and nothing is left to do.
  - [x] A currency is missing: no gap row for `DXY`. The next session has all six: the day before becomes `PROVIDER_HOLE`.
  - [x] `close_only_from` is the first close-only session, and a later run does not change it.

*Note:* An index may have the value 0: a yield, or the number of falling stocks. `insert_daily_bars` takes it when asked to; a stock's price of 0 stays unusable.

*Note:* A session the source has not answered for (Polygon refused it, or the stock bars for breadth are owed) is no hole, also when a later one is stored.

*Note:* If `sources.yaml` names another source for an index later, the next run renames its state row.

### Task 22b: The step that runs all sources (effort 3)

- [x] **Write the step** (D5, table of failures; Data Flow item 4). It gets the Polygon client from its caller and opens no session of its own
  - [x] It works when a kept index lacks a completed session, and at each daily pass for the re-read sessions. For those breadth is calculated again too, after the stock bars.
  - [x] Each source on its own: one that fails is logged and the others go on. A broken Cboe file stops that index only. The step raises at the end and names what failed.
  - [x] A kept index whose daily row still says `eodhd` stops the whole step before it reads anything, with a message that names `scripts/cutover_195_indexes.py`.
- [x] **Test it** (integration)
  - [x] One Cboe file ends two sessions before our newest bar: nothing is stored for that index, the other Cboe files and the other sources are, and the step fails.
  - [x] Cboe does not answer at all: Polygon, Treasury and breadth are stored. The same with the Treasury refusing: only the yields are missing.
  - [x] A stock's bar of a re-read session is corrected from up to down: `ADVN` and `DECN` of that day change.
  - [x] Killed between two indexes and run again: all are stored once.
  - [x] A kept index still on `eodhd`: the message, and nothing read or written. An ended one on `eodhd` does not matter.

*Note:* Polygon's sessions are read oldest first. The first refusal of one we do not hold ends the reading, or a later one would be stored and nothing would ask for it again.

*Note:* An index that lacks more than `DAILY_OWED_SESSIONS_PER_PASS` of the sessions the source's other indexes have is taken as gone from it. Otherwise each pass would ask Polygon for all of them again. The health row names it.

**Commit**: `feat: read every index from its own source`

### Task 22c: The daily pass runs the index step (effort 2)

Tasks 22c and 22d are one commit: with only one of them an index would be read twice or not at all.

- [x] **Wire it into the runner** as the steps of Task 9a are: a new parameter `run_index_step` of `Runner`, whose default does nothing, so the tests that build a `Runner` without it stay as they are. `daemon_run` passes the real step, but not in a run limited to some symbols
  - [x] `_loop` calls it with the client of the pass, in its own `try`, after the daily cycle and before the price check. The pass row is closed after both.
  - [x] It runs at both firings, also when the cycle reports that no stock was left to do (`nothing_actionable`).
- [x] **The function of Task 5 that names the provider of a daily row** takes an index's from `sources.yaml` and no longer says `eodhd`. For an index that is not in the file it raises
- [x] **Test it** (integration)
  - [x] A whole pass with an EODHD client that fails on every index symbol: COMPLETE, all indexes stored.
  - [x] No stock is left to do at 12:35 UTC: the index step runs all the same, and `--stop-when-done` ends the process after it.
  - [x] The index step fails: the stock bars are stored, the price check runs, the pass is FAILED. The same before the cutover.

*Note:* Decided: the step gets the time at which the pass began, like the anchor of the pass row, and has its own connections (`daemon/index_pass.py`). The provider names in `test_migration_081_daily_sources.py` follow `sources.yaml`.

### Task 22d: The old ways leave the indexes alone (effort 3)

- [x] **The per-symbol read and the stock session read** no longer select type `INDEX`: `iter_active_instruments` in `data/acquisition/symbols.py` and `pending_daily_symbols` in `daemon/daily.py`. The session read leaves them out since Task 8b
- [x] **The symbol-list update** no longer fetches EODHD's index list and compares no row of type `INDEX`: `fetch_v1_universe` in `universe/rebuild.py`, the `SymbolListSource` protocol in `universe/symbol_list_update.py`, and `fetch_indx` of the client
  - [x] `_load_instruments` in `symbol_list_update.py` leaves out the rows of type `INDEX`. Otherwise `diff_symbol_list` would mark every index delisted, because the list no longer holds it. The number of active rows for the delist guard then counts stocks only.
- [x] **`mt data pull 1d`**: an index named by `--symbol`, `--symbols` or `--list` refuses the whole run before anything is read, names the index and says its source is read whole every day. `--universe` leaves the indexes out, also with `--include-delisted`
- [x] **Test it** (integration)
  - [x] An index whose row says `polygon` is not read as a stock.
  - [x] The symbol list runs after stage 2: ended indexes stay ended, kept ones and `.CALC` rows stay active, and the count of active rows holds no index.
  - [x] `pull 1d` with a stock and an index in `--symbols`, and in a list: refused, nothing read. With `--universe` and an active index row: the stocks are read, the index is not.
- [x] **Update the existing tests.** D5 reverses `test_index_code_comes_out_as_code_dot_indx` in `test_symbol_list_diff.py`: the symbol list inserts no index any more, so it goes. `test_fetch_indx_returns_list` goes with its method, and so does the `fetch_indx` of the fakes in `unit/universe/conftest.py` and `integration/symbol_list_support.py`, with the fixture `eodhd_indx_response` and the `INDX` branch in `test_no_difference_yields_no_changes`.
- [x] **Success criteria**
  - [x] `rg "fetch_indx" src test` finds nothing.

*Note:* Decided: an index named in `mt data daemon run --symbols` is counted and logged with the symbols that are no known stock. `one_by_one` is gone, because only new stocks are read one by one. `mt data pull 1d` refuses a named index also with `--verify` and `--dry-run`; `--universe` leaves the indexes out for `1m` too, which have no minute bars. The symbol-list test exists since Task 15.

**Commit**: `feat: move the indexes off EODHD`

### Task 23a: `mt data indexes check` (effort 2)

- [x] **Write the command** in `cli/commands/indexes.py` (D5, Entry rule): per index the closes of the last `INDEX_CHECK_SESSIONS` sessions against the stored ones, within `INDEX_CLOSE_AGREES` (0.05% of the stored close; yields: `INDEX_YIELD_AGREES`, 0.02 percentage points). The comment of each constant names its unit
  - [x] It prints per source the number compared, the number that differ, and the text of `differs` for each. Exit code 1 while one differs and has none.
  - [x] `--sessions N` replaces the default `INDEX_CHECK_SESSIONS`.
  - [x] It reads the sources itself, through the readers of Tasks 17 to 20, inside `polygon_session`. The database is only read. The calculated breadth has nothing to be compared with and is left out.
  - [x] It also lists the active indexes that are not in the file. Those end at the cutover.
- [x] **Test it**: agreeing, differing with and without a reason, a yield 0.01 and one 0.03 points off, no stored bar, an active index without a line, `--sessions 3`, no breadth series in the output, the database unchanged.

*Note:* Decided: a source that fails, or that has no value of an index in all the sessions compared, also makes the exit code 1. An index without a stored close has nothing to compare and is named; it does not fail the check. The `yields` tolerance is for the Treasury only; `^TNX` and `IRX.INDX` come from Cboe and are compared like the other indexes.

**Commit**: `feat: add mt data indexes check`

### Task 23b: Which indexes stay (effort 2)

- [x] **Run the command against production's stored closes** and look for the cause of each difference. Write it into the index's line. The cause is known for `US3M`; for `NCI`, `NQROBO` and `NQEM` only the size of the difference is.
- [x] **Then ask trading-engine and mt-ui which indexes they read** (Integration Points), before any index leaves the file
  - [x] Send both: the active indexes without a line, those whose difference has no cause, `close_only_from`, and the `.CALC` series. Find the sessions with `ListAgents`; if none answers there, open an issue in their repository.
  - [x] Record in `project-documents/user/notes/195-index-readers.md` what was sent, when, and what was answered. The note ends with a heading `## needed` and one code block below it, one stored symbol per line and nothing else. The block may be empty. The cutover reads it. If no answer has come when the rest of this task is done, `needed` holds the five indexes that D5 names from the API's log, and the note says so.
- [x] **Finish the file**
  - [x] A needed index gets a source and a line. If its difference has no cause, it stays all the same, and its `differs` says "cause unknown", the size and who reads it, which the command accepts. If no free source has it, the reader is told so, with the nearest index we keep, and it leaves `needed`.
  - [x] Any other index whose difference has no cause leaves the file, and so ends.
  - [x] Note under this task: numbers per source, reasons written, indexes that left.
- [x] **Success criteria**
  - [x] The command exits 0 for the committed file, and every symbol of `needed` is in it.

*Note:* The check failed on production, which has no table `daily_session_reads` yet. It now takes its sessions from the calendar alone.

*Note:* Ten sessions, 2026-12-17 to 12-31. Polygon: 238 compared, 3 with a reason. Cboe: 42, none. Treasury: 9, all with one (`US30Y` stays within the tolerance, but moves for the same cause). Calculated: `DXY`, with a reason. No index left the file, because every difference has a cause; 615 active ones have no source.

*Note:* Causes, measured: `NCI`, `NQEM` and `NQROBO` are calculated outside the trading day; EODHD's bars of Friday 12-18, the last before a weekend, equal Polygon's, those of the other days cover other hours. EODHD's `US1M` to `US1Y` are the yields of the current bills (4.195 against 4.20 for the 4-week bill on 12-29). The `DXY` formula is within 0.03% on most days, 0.15% on one Friday of nine.

*Note:* Neither reader had an open session. Asked in trading-engine#42 and trading-ui#57; no answer yet, so `needed` holds the five of D5.

**Commit**: `feat: settle which indexes stay`

### Task 24: Serve and watch the indexes (effort 2)

- [x] **Add `close_only_from` to `GET /api/v1/symbols/{symbol}`** (API Contracts): at the end of `_INSTRUMENT_SQL`, which is read by position, and in `SymbolDetail`. The field is `close_only_from: date | None = None`, so `test_symbol_detail_available_empty` stays as it is. In `get_symbol`, the comment's sentence "The response shape is unchanged … no diff for this route." goes, and "for exactly that reason:" after it becomes "because"
- [x] **Update `docs/api/reference.md` and `agents.md`, and write `openapi.json` with `scripts/dump_openapi.py`.** The reference gets the table of index sources and says what `.CALC` counts.
- [x] **Add the health row `indexes`** to `health_daily_sources.py` and call it in `health.py`: it names every index of `sources.yaml` that is more than one session late, and no ended one; a failed source counts as late from the second session on
- [x] **Test them**
  - [x] The field for a close-only index, and null for a stock. An ended index has `active: false`, a `.CALC` symbol `active: true`.
  - [x] An index missing from Polygon's answer for three sessions is named. One session late passes. `DXY` without a currency for two sessions is named.
  - [x] The row stays green after a Treasury holiday that is a trading day, and with an ended index whose last bar is a year old.

*Note:* A session counts six hours after its close (`INDEX_PASS_ALLOWANCE`), when the 00:35 UTC pass has read it. Otherwise the hourly health run would fail on every evening after a bond holiday.

**Commit**: `feat: serve and watch the new index sources`

### Task 25a: The cutover of stage 2 (effort 3)

- [x] **Write `scripts/cutover_195_indexes.py`** (Migration Plan). Its steps:
  - [x] Step 1: Refuse while `read_history_weeks` returns a week, unless `require_passed("prices")`, without `195-index-readers.md`, or while an index of its list `needed` is not in `sources.yaml`. Open one `polygon_session` for the whole run: it holds the lock.
  - [x] Step 2: Hold the timers. Write `195-ended-indexes-{stamp}.csv` with the flag and end date of every index row, open it and count it, unless one is in force (Task 12a): after Step 5 the old values are only there.
  - [x] Step 3: Install the release, apply migration 082. The file is written before, so it holds no `.CALC` row.
  - [x] Step 4: Rename the state rows of the kept indexes to their source. Mark the `.CALC` rows active: an `--undo` has ended them.
  - [x] Step 5: End every other index: the flag, and its last bar as `delisted_date`. One without any bar gets the flag only.
  - [x] Step 6: Run the index step once by a call in the script's own process, with the client of Step 1; a second session would find the lock taken. It calculates breadth from 2025-01-02. Then the rollups, by `cutover_195_common.py`.
  - [x] Step 7: Restart the services and release the timers, also after an error such as a source that does not answer. Print the `indexes` health row.
  - [x] Step 8: Write the report `indexes`, PASS only when every step went through. The hole fill asks for it, and stage 4 for the fill's. After a FAIL the script is run again.
  - [x] `--dry-run` prints how many indexes stay and end, and writes nothing.
- [x] **Test it**
  - [x] Killed after every step and run again: the end state is that of an undisturbed run.
  - [x] Afterwards the active index rows are exactly the symbols of `sources.yaml`. Every other index has the flag, and a `delisted_date` if it has a bar.
  - [x] Each refusal, before anything is touched.
  - [x] Step 6 runs while the script holds the Polygon lock.
  - [x] Cboe does not answer in Step 6: the timers run again, the report says FAIL, and `require_passed("indexes")` refuses. The next run completes the work and says PASS.
  - [x] `--dry-run` prints both numbers, and database, files and timers are as before.

*Note:* The health row is read as the last step, before the timers start, so it is in the report. It is not judged: a source may be a session late.

*Note:* The kept indexes all become active, not only `.CALC`: a line added to the file after the cutover must begin again, and the script then only needs another run.

*Note:* Opening the Polygon session and the connection moved from the prices' script to `cutover_195_common.py`. Dry run on production, 2026-12-31: 302 stay, 615 end.

### Task 25b: Its way back, and the close of stage 2 (effort 2)

- [x] **Add `--undo PREVIOUS_TAG`** as the Migration Plan says: flags and dates from the file in force, the daily state rows of type `INDEX` back to `eodhd`, except those of `.CALC`. The `.CALC` rows are marked ended, with the last bar as `delisted_date`, or the day of the undo if there is none: a row that is flagged but has no date would be read once more by the previous version, from EODHD. Then `install` with that tag, and the report with UNDONE. The daily rows of stocks keep `polygon`
- [x] **Test it**
  - [x] It restores flags, dates and state rows, also after a cutover that was killed after Step 5 and run again, and when it was itself killed half way. After an UNDONE it changes nothing. A stock's state row is untouched.
  - [x] Afterwards no `.CALC` row is among those the previous version selects: flag and date are set.
  - [x] An `--undo`, then the cutover again: the end state is that of one cutover.
- [x] **Update the documents**: `runbooks/100-production-operations.md`, `CHANGELOG.md`, `README.md`, `reference/daily-price-quality.md`
- [x] **Run the closing checks**: unit tier, integration tier, format, lint, types and `test/load/test_167_data_status_nfr.py`. Compare with Task 1 of file 1; nothing new fails

*Note:* Unit: 6,662 passed, 5 skipped. Integration: the six failures of Task 1's baseline. New were the setups of `test_minute_restore_map_sql.py` and `test_167_data_status_nfr.py`, which met the twelve breadth rows of migration 082; both now delete them first and pass. Load: 1.79 s of 3.9 s.

**Commit**: `feat: add the cutover to the new index sources`

### Task 26: The hole report (effort 3)

- [x] **Write the report part of `scripts/check_195_daily_holes.py`** (D12): stored daily bars of stocks since 2016-01-04 against Alpaca's, session by session, through `TradedBarsClient.fetch` with `ALPACA_SYMBOLS_PER_REQUEST` symbols at a time
  - [x] The file has symbol, day, Alpaca's bar, and whether both histories are the same company by the price check's test.
  - [x] That test is `_same_company` in `price_level.py`, and it judges only days with a stored bar. Add a public function there that builds level and factor and gives the verdict per stored day; `correct_daily_bars` uses it too. A hole passes when the nearest stored day before it and the nearest after it, as far as they exist, both pass.
  - [x] Each finished batch is a file of its own in `/data/backup/195-daily-holes-{stamp}/`, written under a temporary name and renamed. A rerun continues the newest folder that has no end result. After the last batch they become `195-daily-holes-{stamp}.csv`, renamed into place last, so that this file is always complete.
  - [x] It refuses while `read_history_weeks` returns a week: it reads all daily bars since 2016.
  - [x] A refusal by Alpaca stops it with a message. A symbol whose name Alpaca cannot know (`_old`) or that `to_alpaca_symbol` cannot spell is left out and counted by the script itself, because `TradedBarsClient.fetch` drops both without a word. No hole is reported for it.
- [x] **Test it**
  - [x] A hole, a bar both have, a day neither has, a day before the first stored bar, a ticker that belonged to another company before the hole, and one that did after it.
  - [x] `X_old` and a symbol without a spelling at Alpaca: no line in the file, both in the count.
  - [x] Alpaca refuses the second batch: a message, no end result, and the next run goes on there. A week of minute history left: refused.
  - [x] Stopped after the first batch, and stopped while writing the second, then run again: the same file as in one run.

*Note:* Run on production 2026-12-31 (read-only, 6 of 238 batches), the rule needed two additions. Alpaca fills a day without a trade with a bar of volume 0: that day is no hole. And Alpaca joins all that ever traded under a ticker (`GOGL` was a shipping company, `ADT` an earlier company), so before the first stored day and after the last one the trades must also go on without a pause longer than 90 days. Of 200 stocks with trades before our first bar, the longest pause in one company's history was 62 days, and with a former holder the shortest was 136. The rule is in `scripts/cutover_195_hole_rule.py`. The design's D12 gets it in the completion steps.

*Note:* Nothing is reported after a delisted stock's last day: the ticker may be the next holder's. A stock without any stored bar since 2016 gets `no` on every line. Our calendar begins in 2020; before it, a day with trades was a session.

*Note:* 200 pairs of our symbols have one spelling at Alpaca (`BA-PA` and `BA-P-A`), and `fetch` would answer for one of them only. They go into different batches. The batches and the last session are fixed in the folder's `plan.json`, so a rerun gives the same file. The last session is the newest one read from Polygon.

*Note:* The public function is `compare_bars`. `alpaca_client` moved from the prices cutover to `cutover_195_common.py`.

### Task 27: Filling the holes (effort 3)

- [x] **Add `--fill FILE`** (D12)
  - [x] Refuse while `read_history_weeks` returns a week, and unless `require_passed("indexes")`. Take only a finished `.csv`, not a folder.
  - [x] Per symbol one transaction under its lock: the bars that pass the test, volume by the splits after the day; `first_data_date`; the filled days taken out of the gap rows by the function of Task 8a, the other days keep their status; the decompression limit lifted.
  - [x] Give the old `UNKNOWN` rows of all stocks, delisted ones too, their verdict: the days since 2016-01-04 that the report compared and that are still empty become `PROVIDER_HOLE`.
  - [x] Then the rollups and the report `holes`, by `cutover_195_common.py`. Stage 4's cutover asks for that report.
- [x] **Test it**
  - [x] Without a PASS of the index cutover it refuses, and nothing is written.
  - [x] Repeating the fill changes nothing. A filled hole has no gap row.
  - [x] One day filled inside a gap row of five: four days remain as they were. The same row as `UNKNOWN`: those four are `PROVIDER_HOLE`, also for a delisted stock.
  - [x] A symbol of a batch Alpaca refused keeps its `UNKNOWN` row.
  - [x] A split after the hole: the volume is in today's shares.
  - [x] Killed between two symbols and run again. An existing bar is never changed.
  - [x] A line that fails the company test is not stored, and is counted.

*Note:* The fill is in `scripts/cutover_195_hole_fill.py`. It holds the acquisition timers like a cutover, because the coverage check compares with bars a pass could be writing. It installs nothing.

*Note:* Which symbols and sessions were compared comes from `plan.json` in the folder beside the file; the file itself has holes only. `settle_unknown` in `daily_gap_reconcile.py` gives the verdict.

*Note:* Gap rows begin in 2020 with our calendar, so the test for a session outside the compared span uses one after the last session read.

**Commit**: `feat: report missing daily bars and fill them from Alpaca`

### Task 28: Close stages 2 and 3 (effort 1)

- [x] **Describe the hole script** in `runbooks/100-production-operations.md` and in `reference/daily-price-quality.md`
- [x] **Run the closing checks**, as in Task 25b, and walkthrough step 3 (`mt data indexes check --sessions 10`). Note the numbers here.
- [x] **Success criteria**
  - [x] `rg "eodhd" src/manta_trading/data/acquisition/index_bars` finds only the check for rows not renamed yet. The pass of Task 22c with an EODHD client that refuses indexes shows that none is asked for.

*Note:* Unit tier: 6,667 passed, 5 skipped. Integration tier: 256 files, only the six baseline failures; `test_instruments_tick_down.py` failed once because the test server had no connection slot left, and passes alone. Load: `test_167` median 1.83 s of 3.9 s, 3 passed. Lint and types show nothing new.

*Note:* `mt data indexes check --sessions 10` on production, 2026-12-17 to 2026-12-31: exit 0. Polygon 238 compared, 3 differ with a reason; Cboe 42, none; Treasury 9, 7 with a reason; `DXY` with a reason; 615 end.

*Note:* `rg eodhd` in `index_bars` finds only the columns `eodhd_type`, `eodhd_exchange` and `delisted_at_eodhd`. The check for rows not renamed is in `index_step.py` and uses `ProviderType.EODHD`.

**Commit**: `docs: describe the hole check`

## In Phase 7, After This File's Commits

1. After Task 25b's commit, on the production host:
   1. Release.
   2. `python scripts/cutover_195_indexes.py {tag} --dry-run`
   3. `python scripts/cutover_195_indexes.py {tag}`
   4. `sudo mt-run data health`. The API returns `GSPC.INDX` at most one session old.
2. After Task 28's commit: release, the hole report, then the fill, while the paid Alpaca plan is active if possible.
