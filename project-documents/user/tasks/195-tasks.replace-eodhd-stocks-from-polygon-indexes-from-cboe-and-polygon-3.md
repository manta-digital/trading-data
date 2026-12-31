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
projectState: 'State when this file starts, on the slice branch: files 1 and 2 are
  done. Stock bars and indexes no longer come from EODHD. EODHD still gives the symbol
  list, splits, dividends and the history of a new stock. The minute migration track
  ends at 082.

  '
dateCreated: 20261231
dateUpdated: 20261231
status: not_started
revision_number: 1
---

# Tasks: Replace EODHD (3 of 5: the symbol list)

## Context Summary

- Part 3 of slice 195, the first half of stage 4: the symbol list comes from Polygon, and a company is recognised by its FIGI (D7), the ID that stays with a listing across ticker changes.
- This is the part where a mistake mixes two companies' prices. So the decisions are pure functions over saved lists (Task 32), tested before anything writes.
- The conventions and the rule for existing tests in file 1 apply here.
- Stage 4 is released as a whole, after file 4. This file ends in a working state all the same.
- Next: file 4, splits and dividends.

**Decided during the breakdown** (the design is updated to match). Checked on 2026-12-31 against Polygon and the saved lists.

- *Ended listings.* Polygon gives them with FIGI, CIK and end date. Sorted by last change, one page of 1,000 reaches back half a year. So a night reads the active list and that one page. While no row of ours has a FIGI, the run reads the whole ended list. When another company holds one of our tickers and the old holder is not on the page, the run asks for the ended listings of that ticker, one call.
- *Polygon's end date is the first day the ticker no longer trades.* NXTC ends on 2026-12-14 and last traded on 12-11. The cutoff, and the `delisted_date` we store, is the last session before it.
- *What is asked for.* `market=stocks` holds the exchange-listed securities only; OTC is a market of its own at Polygon. The saved list has only NYSE, NASDAQ, ARCA, BATS and AMEX, and 32 rows without an exchange. So the OTC filter of `filter_v1_universe` has no successor.
- *All types are read, nine are added.* A stored row under any other type counts as listed and stays.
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
- [ ] **Extend Polygon's README**

**Commit**: `test: add real Polygon symbol lists`

### Task 30: Exchange codes move, FIGI and CIK are stored (effort 2)

- [ ] **Move `with_exchange`, `EODHD_INDEX_EXCHANGE` and `EODHD_US_EXCHANGE`** to `data/base/exchange_codes.py`. Update `move_history.py`, `rebuild.py`, `migrations/index_symbols.py` (its SQL text stays the same) and `test/quote_support/seed.py`. `eodhd_ticker.py` keeps the rest until file 4.
- [ ] **Write migration 083**: `instruments.figi text` and `cik text`, nullable, with an index on `figi`. No unique index: an ended company and a merged row may repeat it.
- [ ] **Carry both to the database**
  - [ ] `build_upsert_rows` (`universe/rebuild.py`) takes `figi` and `cik` from a listing and sets null where a listing has none.
  - [ ] `_INSERT_INSTRUMENT_SQL` in `data/base/instrument_registry.py` writes them. A function of its own there stores the IDs of existing rows, because `_REFRESH_SQL` runs only for a changed name.
  - [ ] `_MARK_DELISTED_SQL` there also writes the `delisted_date` it is given; without one it sets only the flag, as today.
- [ ] **Test it**: the migration run twice; a listing with both IDs through `build_upsert_rows` into the table; IDs stored on an existing row whose name did not change; a row marked delisted with and without a date; `with_exchange`, which has no test today, in a new `test_exchange_codes.py`.

**Commit**: `feat: store FIGI and CIK of each instrument`

### Task 31: Polygon's list in our row shape (effort 2)

- [ ] **Read `/v3/reference/tickers`** in `api/polygon.py`: a reader that follows the page links and returns all pages or raises. File 4 uses it for splits and dividends.
- [ ] **Write `data/universe/polygon_symbols.py`** (D7, "Types and exchanges"): the source with `fetch_active` and `fetch_ended`, and the rows with the keys `build_upsert_rows` reads, among them `figi`, `cik` and, for an ended listing, `delisted_date`
  - [ ] It asks for `market=stocks` and returns every type, each row marked whether its type may be added (the nine). Tickers go through `from_polygon_symbol`.
  - [ ] `delisted_date` is the last session before Polygon's end date.
  - [ ] It defines the provider errors that `symbol_list_outcome.py` and `symbol_list_report.py` name today from `eodhd_symbol_list_client.py`.
- [ ] **Test it**
  - [ ] Two pages; the second fails after its retries: nothing is returned. No key in the error.
  - [ ] Each exchange word, a missing exchange, the ending removed from a name. The request names the market. A type outside the nine is returned and marked.
  - [ ] NXTC's end date 2026-12-14 gives 2026-12-11, the Friday before.
  - [ ] The rows go through `build_upsert_rows` and give type, venue, calendar and `canonical_id` as D7's table says.

**Commit**: `feat: read the symbol list from Polygon`

### Task 32: Who holds a ticker now (effort 4)

- [ ] **Write `data/universe/ticker_changes.py`** (D7) as pure functions. In: our rows, the first and last stored bar of those concerned, all symbols in use, the session dates, Polygon's active and ended rows. Out: ticker changes, merges, reused tickers with kind (`RENAME` or `SPLIT`), new name and cutoff, new IDs to store, and tickers it could not decide with the reason
  - [ ] The types `PendingTicker`, `RefusedTicker` and `RefusalReason` move here from `reused_tickers.py`; `symbol_list_outcome.py` and `symbol_list_report.py` import them from here.
  - [ ] Match by FIGI. Without one on either side, the CIK decides if exactly one active common stock has it.
  - [ ] A row of ours without a stored FIGI and with the same ticker takes Polygon's IDs. That is the first run.
  - [ ] A row of ours that is not in the active list takes its FIGI from the ended list, by ticker. That is how NXTC is found to be AVRX.
  - [ ] A chain within one run (A to B, B to C) is ordered so that every target is free. A swap has no such order: both tickers are reported as undecided and nothing moves.
  - [ ] Tickers whose old holder is not among the ended rows are returned as a list of their own, so that the caller can ask for them and decide again.
  - [ ] Ticker changes come before reused tickers.
- [ ] **Test it** (unit, on the fixtures and on rows built from them)
  - [ ] Each line of D7's table. A FIGI changes but the CIK does not: nothing moves, the new FIGI is stored.
  - [ ] NXTC to AVRX, with AVRX stored and not stored.
  - [ ] A company changes ticker, and its old ticker is reused in the same run: the change comes first.
  - [ ] A chain of three, in order; two companies that swap tickers, undecided.
  - [ ] A reused ticker with its last bar on the cutoff: `RENAME`. With one bar after it: `SPLIT`. `X_old` in use: `X_old1`.
  - [ ] Without a FIGI: one candidate by CIK, two candidates (two share classes), none.
  - [ ] Another FIGI under our ticker while ours is not among the ended rows: asked for. Still not there: undecided, nothing moves.
  - [ ] The cutoff is the last session before the end date, also across a weekend.

**Commit**: `feat: decide who holds a ticker by FIGI`

### Task 33: Moving a renamed company (effort 4)

- [ ] **Add `MoveKind.TICKER_CHANGE` to `move_history.py`** (D7)
  - [ ] `TickerMove` requires a cutoff and a `twin_row` exactly for `SPLIT`; `twin_row` becomes optional.
  - [ ] The instrument row keeps its ID, takes the new symbol and `canonical_id` (after a Finnhub venue too), and stays active.
  - [ ] The guard that asks for EODHD's delisted list goes. For a split, the ticker's `daily` state row is deleted.
- [ ] **Add the merge**: under the locks of both symbols, in one transaction
  - [ ] Copy the days the kept symbol lacks (daily and minute bars, dividends, list memberships). Splits go through `split_store` on both sides, so volumes follow the kept symbol's splits.
  - [ ] Take the arrived days out of the kept symbol's gap rows, by the function of Task 8a, and set its `first_data_date`.
  - [ ] Delete the old symbol's rows in every table of `SYMBOL_MOVED_TABLES` but `instruments`: its bars, actions and memberships, and also its `data_gaps` and `acquisition_state`. Mark its instrument row delisted.
  - [ ] Record each rollup period that gained or lost a bar, for both symbols, with `record_pending_bucket`, as `_move_rollups` does.
- [ ] **Let `project_moves` in `symbol_list_diff.py` know both.** Today everything but `RENAME` takes the split branch, there and in `_move_instrument`. A ticker change renames and leaves the row active
- [ ] **Test it** (integration, helpers in `test/integration/symbol_list_support.py`)
  - [ ] NXTC becomes AVRX: bars, splits and minutes move, the weekly bars too, and the API shows AVRX active.
  - [ ] NXTC and AVRX are both stored already: one active row, no day lost, none doubled. The old symbol has no gap row and no state row left. A day that arrived has no gap row. The weekly bars of both are right after the pending periods were refreshed.
  - [ ] A ticker passes to a new company the day the old one is delisted: two rows, no mixed history. Once with no bar of the new company stored, once with one.
  - [ ] `X_old` exists: the old company becomes `X_old1`.
  - [ ] An error in the middle leaves both symbols as they were. A held lock makes the ticker pending.
  - [ ] What `project_moves` returns equals the rows after the real move, for each kind.

**Commit**: `feat: move a company's data when its ticker changes`

### Task 34a: The nightly update uses Polygon's list (effort 4)

- [ ] **Change `symbol_list_diff.py` and `symbol_list_update.py`**
  - [ ] Read the lists, with the ended ones as the Context Summary says; if one page fails, nothing is written and the run is `PROVIDER_UNAVAILABLE`.
  - [ ] Decide (Task 32) and make the moves, each in its own transaction. Then compare the lists again with the rows as they are now, as today.
  - [ ] New rows of the nine types are added, missing ones marked delisted with the `delisted_date` of Polygon's row, IDs stored. All through `apply_symbol_list_changes`. A stored row that Polygon lists as active under any type stays.
  - [ ] A stored name, type and exchange stays; only an empty name is filled. `_COMPARED` and the refresh change to that.
  - [ ] The guard of `SYMBOL_LIST_MAX_DELIST_FRACTION` stays, and runs before the first move.
  - [ ] A stock in neither list ends at its last bar, as today.
  - [ ] On a database without migration 083 a dry run takes every FIGI and CIK as empty, as the first run finds them. Task 35 needs that.
- [ ] **Change the callers**: `symbol_list_daily.py`, `symbol_list_hook` and `run_instruments_update` use the Polygon client and `settings.polygon_api_key`. `instruments update` no longer calls `_validate_credentials`, which asks for EODHD's key, but fails without Polygon's. In the daily pass the update runs inside the pass's `polygon_session`; the command opens its own. Its exit codes stay.
- [ ] **Test it** (integration, `symbol_list_support.py` now serves Polygon's lists)
  - [ ] The first run on rows without FIGI: IDs stored, NXTC and AVRX merged, stocks missing at Polygon marked delisted with their date, names, types and exchanges unchanged.
  - [ ] The first run asks for the whole ended list, the second for one page. A reused ticker whose old holder is not on that page causes one more call.
  - [ ] A stored row that Polygon lists under a type outside the nine stays active. The same listing without a stored row is not added.
  - [ ] A second run changes nothing. A dry run writes nothing and reports the same.
  - [ ] Killed after each move and run again: the end state is that of an undisturbed run.
  - [ ] 21% of the active rows missing: refused, nothing moved.
  - [ ] Ended indexes and `.CALC` rows are not touched.
  - [ ] A new listing gets one row, and the pass that follows treats it as a new stock.
  - [ ] The command with only Polygon's key set runs; without it, it fails with a message. The lock held: it names the holder.
- [ ] **Update the existing tests**: `test_symbol_list_{cli,run,update}.py`, `test_symbol_list_{diff,hook}.py`, `test_data_instruments_update.py`, `test_universe_upsert_rows.py`, `rollup_move_support.py`, `unit/universe/conftest.py`. D7 reverses two: `test_existing_row_with_a_foreign_canonical_id_is_refreshed_not_inserted` and `test_type_and_exchange_changes_are_refreshed`; both rows now stay as stored.

**Commit**: `feat: take the symbol list from Polygon`

### Task 34b: Its report (effort 1)

- [ ] **Change the report and the outcome**: counts of Polygon's rows, one line per change, reuse and merge (`symbol_list_report.py` counts only `RENAME` today), and each undecided ticker with its reason. `parse_detail` still reads the stored details of earlier runs.
- [ ] **Test it**
  - [ ] The report's text for one of each kind, and for an undecided ticker. A stored detail from an EODHD run is still read.
- [ ] **Update the existing tests**: `test_symbol_list_outcomes.py`, `test_symbol_list_report.py` (D7).

**Commit**: `feat: report ticker changes, reuse and merges`

### Task 34c: The EODHD list reading goes (effort 1)

- [ ] **Delete what lost its last importer**, each with its tests
  - [ ] `universe/eodhd_symbol_list_client.py`, `universe/reused_tickers.py`, and `universe/populate_delisted_dates.py` with its command and its line in `README.md`.
  - [ ] `fetch_v1_universe` in `universe/rebuild.py`; `build_upsert_rows` stays. `filter_v1_universe` in `universe/eodhd_classification.py`, with `TestFilterV1Universe` in `test_eodhd_classification.py`; `EodhdType` and `TestEodhdType` stay.
  - [ ] The import of `redact_token` in `symbol_list_update.py`.
- [ ] **Success criteria**
  - [ ] `rg "eodhd_symbol_list_client|reused_tickers|populate.delisted.dates|fetch_v1_universe|filter_v1_universe" src test scripts deploy README.md` finds nothing.

**Commit**: `refactor: delete the reading of EODHD's symbol list`

### Task 35: The symbol list against production (effort 1)

- [ ] **Run `mt data instruments update --dry-run`** from the worktree against production, which reads only. Note under this task: new rows, delisted rows, merges, ticker changes, reused and undecided tickers.
  - [ ] Look at every merge and every reused ticker: both rows' names, first and last bar. A wrong one is a bug in Task 32 and gets a test there.
  - [ ] Look at 20 of the rows to be marked delisted, chosen at random: Polygon lists none of them as active under any type.
- [ ] **Describe it in the runbook**: what the report's lines mean, and what to do with an undecided ticker
- [ ] **Run the closing checks**: unit tier, integration tier, format, lint, types and `test/load/test_167_data_status_nfr.py`. Compare with Task 1; nothing new fails

**Commit**: `docs: describe Polygon's symbol list`

## In Phase 7

Nothing is released after this file. Stage 4 goes out after file 4.
