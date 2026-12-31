---
docType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
project: trading-data
lld: user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md
parent: user/architecture/140-slices.data-quality-operations.md
dependencies: [176, 178, 180]
projectState: >
  Files 1 and 2 are done on the slice branch: stock bars and indexes no longer come
  from EODHD. EODHD still gives the symbol list, splits, dividends and the history of
  a new stock. The minute migration track ends at 082.
dateCreated: 20261231
dateUpdated: 20261231
status: not_started
---

# Tasks: Replace EODHD (3 of 5: the symbol list)

## Context Summary

- Part 3 of slice 195, the first half of stage 4: the symbol list comes from Polygon, and a company is recognised by its FIGI (D7), the ID that stays with a listing across ticker changes.
- This is the part where a mistake mixes two companies' prices. So the decisions are pure functions over saved lists (Task 31), tested before anything writes.
- The conventions and the rule for existing tests in file 1 apply here.
- Stage 4 is released as a whole, after file 4. This file ends in a working state all the same.
- Next: file 4, splits and dividends.

**Decided during the breakdown** (the design is updated to match). Checked on 2026-12-31 against Polygon and the saved lists.

- *Ended listings.* Polygon gives them with FIGI, CIK and end date. Sorted by last change, one page of 1,000 reaches back half a year. So a night reads the active list and that one page. The first run reads the whole ended list.
- *Polygon's end date is the first day the ticker no longer trades.* NXTC ends on 2026-12-14 and last traded on 12-11. The cutoff, and the `delisted_date` we store, is the last session before it.
- *A reused ticker* moves by one of the two present kinds. `RENAME` when every stored day is up to the cutoff, and the new company gets a new row. `SPLIT` when bars of the new company are stored already: Polygon's list is updated in the morning, after the first bars. A split also deletes the ticker's `daily` state row, so that the new company counts as a new stock.
- *The old company's name* is `X_old`, or the first free one of `X_old1`, `X_old2` and so on. 181 rows of that form exist.
- *Two rows for one company* (NXTC and AVRX) are merged by the update itself, whenever it finds them. The cutover is its first run and saves the list.
- *Exchange words.* Polygon's `XASE` becomes `AMEX`, not `NYSE MKT`: 237 active rows carry the first word and 19 the second. A row without an exchange at Polygon keeps its own.
- *Names and types of stored rows stay.* Polygon adds "Common Stock" and the like to names, and some 250 funds have another type there. The API would change for thousands of symbols and nobody gains. Polygon's name, without that ending, is used for a new row, an empty name and a ticker change.

## Tasks

### Task 29: Real lists as fixtures (effort 2)

- [ ] **Add the subcommand `symbols` to `scripts/cut_195_fixtures.py`**
  - [ ] From `/data/provider-compare/2026-12-31/polygon_symbols.json.gz`: some 60 rows, among them AVRX, a class share, a preferred share, an ETF, a row without a FIGI, one without FIGI and CIK, one without an exchange, a `CS` row that is a note, and each Polygon type that is added.
  - [ ] From Polygon, read once: two pages of the ended list with a page link, holding NXTC and an ended row without a FIGI.
- [ ] **Extend the README**

**Commit**: `test: add real Polygon symbol lists`

### Task 30: Exchange codes move, FIGI and CIK are stored (effort 2)

- [ ] **Move `with_exchange`, `EODHD_INDEX_EXCHANGE` and `EODHD_US_EXCHANGE`** to `data/base/exchange_codes.py`. Update `move_history.py`, `rebuild.py`, `migrations/index_symbols.py` (its SQL text stays the same) and `test/quote_support/seed.py`. `eodhd_ticker.py` keeps the rest until file 4.
- [ ] **Write migration 083**: `instruments.figi text` and `cik text`, nullable, with an index on `figi`. No unique index: an ended company and a merged row may repeat it.
- [ ] **Write both columns** through `instrument_registry.py`, on insert and on refresh
- [ ] **Test it**: the migration run twice; a row inserted with both and refreshed; the case of `with_exchange` moves from `test_eodhd_ticker.py`.

**Commit**: `feat: store FIGI and CIK of each instrument`

### Task 31: Who holds a ticker now (effort 4)

- [ ] **Write `data/universe/ticker_changes.py`** (D7) as pure functions. In: our rows, Polygon's active and ended rows. Out: ticker changes, reused tickers with their cutoff, merges, new IDs to store, and tickers it could not decide with the reason
  - [ ] Match by FIGI. Without one on either side, the CIK decides if exactly one active common stock has it.
  - [ ] A row of ours without a stored FIGI and with the same ticker takes Polygon's IDs. That is the first run.
  - [ ] A row of ours that is not in the active list takes its FIGI from the ended list, by ticker. That is how NXTC is found to be AVRX.
  - [ ] A chain or a swap within one run (A to B, B to C) is ordered so that every target is free, or reported as undecided if no order exists.
  - [ ] Ticker changes come before reused tickers.
- [ ] **Test it** (unit, on the fixtures and on rows built from them)
  - [ ] Each line of D7's table. A FIGI changes but the CIK does not: nothing moves, the new FIGI is stored.
  - [ ] NXTC to AVRX, with AVRX stored and not stored.
  - [ ] A company changes ticker, and its old ticker is reused in the same run: the change comes first.
  - [ ] A chain of three; two companies that swap tickers.
  - [ ] Without a FIGI: one candidate by CIK, two candidates (two share classes), none.
  - [ ] Another FIGI under our ticker while ours is not listed as ended: undecided, nothing moves.
  - [ ] The cutoff is the last session before the end date, also across a weekend.

**Commit**: `feat: decide who holds a ticker by FIGI`

### Task 32: Polygon's list in our row shape (effort 2)

- [ ] **Read `/v3/reference/tickers`** in `api/polygon.py`: a reader that follows the page links and returns all pages or raises. File 4 uses it for splits and dividends.
- [ ] **Write `data/universe/polygon_symbols.py`** (D7, "Types and exchanges"): the source with `fetch_active` and `fetch_ended`, and the rows with the keys `build_upsert_rows` reads
  - [ ] Only the nine types are added. Tickers go through `from_polygon_symbol`.
  - [ ] It defines the provider errors and refusal types that `symbol_list_outcome.py` and `symbol_list_report.py` name today from the EODHD modules.
- [ ] **Test it**
  - [ ] Two pages; the second fails after its retries: nothing is returned. No key in the error.
  - [ ] Each exchange word, a missing exchange, the ending removed from a name.
  - [ ] The rows go through `build_upsert_rows` and give type, venue, calendar and `canonical_id` as D7's table says.

**Commit**: `feat: read the symbol list from Polygon`

### Task 33: Moving a renamed company (effort 4)

- [ ] **Add `MoveKind.TICKER_CHANGE` to `move_history.py`** (D7)
  - [ ] `TickerMove` requires a cutoff and a `twin_row` exactly for `SPLIT`; `twin_row` becomes optional.
  - [ ] The instrument row keeps its ID, takes the new symbol and `canonical_id` (after a Finnhub venue too), and stays active.
  - [ ] The guard that asks for EODHD's delisted list goes. For a split, the ticker's `daily` state row is deleted.
- [ ] **Add the merge**: under the locks of both symbols, in one transaction, copy the days the kept symbol lacks (daily and minute bars, splits, dividends, list memberships), delete the old symbol's rows of these, and mark the old row delisted. Volumes follow the kept symbol's splits, through `split_store`.
- [ ] **Let `project_moves` know both**
- [ ] **Test it** (integration, helpers in `test/integration/symbol_list_support.py`)
  - [ ] NXTC becomes AVRX: bars, splits and minutes move, the weekly bars too, and the API shows AVRX active.
  - [ ] NXTC and AVRX are both stored already: one active row, no day lost, none doubled.
  - [ ] A ticker passes to a new company the day the old one is delisted: two rows, no mixed history. Once with no bar of the new company stored, once with one.
  - [ ] `X_old` exists: the old company becomes `X_old1`.
  - [ ] An error in the middle leaves both symbols as they were. A held lock makes the ticker pending.
  - [ ] What `project_moves` returns equals the rows after the real move, for each kind.

**Commit**: `feat: move a company's data when its ticker changes`

### Task 34: The nightly update uses Polygon's list (effort 4)

- [ ] **Change `symbol_list_update.py`, `symbol_list_diff.py` and `symbol_list_daily.py`**
  - [ ] Read the lists; if one page fails, nothing is written and the run is `PROVIDER_UNAVAILABLE`.
  - [ ] Decide (Task 31) and make the moves, each in its own transaction. Then compare the lists again with the rows as they are now, as today.
  - [ ] New rows are added, missing ones marked delisted with their end date, IDs stored. The guard of `SYMBOL_LIST_MAX_DELIST_FRACTION` stays, and runs before the first move.
  - [ ] A stock in neither list ends at its last bar, as today.
- [ ] **Change the report and the outcome**: counts of Polygon's rows, one line per change, reuse and merge, and each undecided ticker with its reason. `parse_detail` still reads the stored details of earlier runs.
- [ ] **Change the callers**: `symbol_list_hook` and `run_instruments_update` use the Polygon client and key. In the daily pass the update runs inside the pass's `polygon_session`; the command opens its own. Its exit codes stay.
- [ ] **Delete what lost its last importer**: `eodhd_symbol_list_client.py`, `reused_tickers.py`, `populate_delisted_dates.py` with its command, `fetch_v1_universe` and `filter_v1_universe`, and their tests. Whatever a remaining module still needs of them moves first.
- [ ] **Test it** (integration, `symbol_list_support.py` now serves Polygon's lists)
  - [ ] The first run on rows without FIGI: IDs stored, NXTC and AVRX merged, stocks missing at Polygon marked delisted, names and types unchanged.
  - [ ] A second run changes nothing. A dry run writes nothing and reports the same.
  - [ ] Killed after each move and run again: the end state is that of an undisturbed run.
  - [ ] 21% of the active rows missing: refused, nothing moved.
  - [ ] Ended indexes and `.CALC` rows are not touched.
  - [ ] A new listing gets one row, and the pass that follows treats it as a new stock.
- [ ] **Update the existing tests**: `test_symbol_list_{cli,outcomes,run,update}.py`, `test_symbol_list_{diff,report,hook}.py`, `test_universe_upsert_rows.py`, `test_data_instruments_update.py`, `rollup_move_support.py`, `unit/universe/conftest.py` (D7).
- [ ] **Success criteria**
  - [ ] `rg "eodhd_symbol_list_client|reused_tickers|populate_delisted_dates|fetch_v1_universe" src test scripts deploy` finds nothing.

**Commit**: `feat: take the symbol list from Polygon`

### Task 35: The symbol list against production (effort 1)

- [ ] **Run `mt data instruments update --dry-run`** from the worktree against production, which reads only. Note under this task: new rows, delisted rows, merges, ticker changes, reused and undecided tickers.
  - [ ] Look at every merge and every reused ticker: both rows' names, first and last bar. A wrong one is a bug in Task 31 and gets a test there.
  - [ ] Look at 20 of the rows to be marked delisted, chosen at random: they no longer trade, or Polygon lists them under a type we do not add. The latter are marked by mistake; correct the rule so that a stored row stays whatever its type.
- [ ] **Describe it in the runbook**: what the report's lines mean, and what to do with an undecided ticker
- [ ] **Run the checks of Task 13**

**Commit**: `docs: describe Polygon's symbol list`

## In Phase 7

Nothing is released after this file. Stage 4 goes out after file 4.
