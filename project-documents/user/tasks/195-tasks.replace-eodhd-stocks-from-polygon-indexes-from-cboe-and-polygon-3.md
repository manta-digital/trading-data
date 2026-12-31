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
- *The first run and a ticker reused just before it.* A row without a FIGI takes the IDs of the active listing under its ticker. That would be wrong for a ticker reused so recently that EODHD has not renamed the old holder yet; the row would then hold two companies. So the last `FIRST_RUN_REUSE_DAYS` (30) are checked against the ended list. Older reuse was separated by today's nightly update. The end date alone does not prove it: META's row holds Facebook's bars from before 2022, when the ticker was a fund's.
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
  - [ ] `build_upsert_rows` (`universe/rebuild.py`) takes `figi`, `cik` and `delisted_date` from a listing and sets null where a listing has none.
  - [ ] `_INSERT_INSTRUMENT_SQL` in `data/base/instrument_registry.py` writes all three. A function of its own there stores the IDs of existing rows, because `_REFRESH_SQL` runs only for a changed name.
  - [ ] `_MARK_DELISTED_SQL` there also writes the `delisted_date` it is given; without one it sets only the flag, as today. The `delisted` rows of `apply_symbol_list_changes` carry the date.
- [ ] **Test it**: the migration run twice; a listing with both IDs through `build_upsert_rows` into the table; an ended listing inserted with its date; IDs stored on an existing row whose name did not change; a row marked delisted with and without a date; `with_exchange`, which has no test today, in a new `test_exchange_codes.py`.
- [ ] **Update the existing tests**: the hand-built rows (`_row`) in `integration/api_server/test_apply_symbol_list_changes.py` and `test_symbols_search.py` get the three new keys, all null.

**Commit**: `feat: store FIGI and CIK of each instrument`

### Task 31: Polygon's list in our row shape (effort 2)

- [ ] **Read `/v3/reference/tickers`** in `api/polygon.py`: a reader that follows the page links and returns all pages or raises. The caller may set a page limit; then a further page is no error. File 4 uses it for splits and dividends.
- [ ] **Write `data/universe/polygon_symbols.py`** (D7, "Types and exchanges"): the source with `fetch_active` and `fetch_ended`, and the rows with the keys `build_upsert_rows` reads, among them `figi`, `cik` and, for an ended listing, `delisted_date`
  - [ ] `fetch_ended` has three forms: the whole list; its first page, newest change first; and the ended listings of one ticker.
  - [ ] It asks for `market=stocks` and returns every type, each row marked whether its type may be added (the nine). Tickers go through `from_polygon_symbol`.
  - [ ] `delisted_date` is the last session before Polygon's end date.
  - [ ] It defines the provider errors that take the place of those `symbol_list_outcome.py` imports from `eodhd_symbol_list_client.py`. Task 34a switches the import.
- [ ] **Test it**
  - [ ] Two pages; the second fails after its retries: nothing is returned. No key in the error. With a limit of one page: that page, one call, sorted as asked. One ticker: only its listings.
  - [ ] Each exchange word, a missing exchange, the ending removed from a name. The request names the market. A type outside the nine is returned and marked.
  - [ ] NXTC's end date 2026-12-14 gives 2026-12-11, the Friday before.
  - [ ] The rows go through `build_upsert_rows` and give type, venue, calendar and `canonical_id` as D7's table says.

**Commit**: `feat: read the symbol list from Polygon`

### Task 32: Who holds a ticker now (effort 4)

- [ ] **Write `data/universe/ticker_changes.py`** (D7) as pure functions. In: our rows, the first and last stored bar of those concerned, all symbols in use, the session dates, Polygon's active and ended rows. Out: ticker changes, merges, reused tickers with kind (`RENAME` or `SPLIT`), new name and cutoff, new IDs to store, and tickers it could not decide with the reason
  - [ ] The types `PendingTicker`, `RefusedTicker` and `RefusalReason` move here from `reused_tickers.py`; `symbol_list_outcome.py` and `symbol_list_report.py` import them from here.
  - [ ] Match by FIGI. Without one on either side, the CIK decides if exactly one active common stock has it.
  - [ ] A row of ours without a stored FIGI takes the IDs of the active listing under its ticker. That is the first run.
  - [ ] The exception of the Context Summary: the ended list has the ticker under another FIGI and another CIK, ended within `FIRST_RUN_REUSE_DAYS`, and no `X_old…` row of ours has its last bar within five sessions of that end. Then the row is the old holder's and takes the ended listing's IDs, and the table's line for a reused ticker moves it. If a CIK is missing, the ticker is undecided.
  - [ ] A row of ours that is not in the active list takes its IDs from the ended list, by ticker. That is how NXTC is found to be AVRX. Of several entries it is the one whose last session is nearest to our last stored bar. If that is more than five sessions away, no ID is stored.
  - [ ] A chain within one run (A to B, B to C) is ordered so that every target is free. An old holder leaves its ticker before another company moves to it. A swap has no such order: both tickers are reported as undecided and nothing moves.
  - [ ] Tickers whose old holder is not among the ended rows are returned as a list of their own, so that the caller can ask for them and decide again.
  - [ ] Ticker changes come before reused tickers.
- [ ] **Test it** (unit, on the fixtures and on rows built from them)
  - [ ] Each line of D7's table. A FIGI changes but the CIK does not: nothing moves, the new FIGI is stored.
  - [ ] NXTC to AVRX, with AVRX stored and not stored.
  - [ ] A company changes ticker, and its old ticker is reused in the same run: the change comes first.
  - [ ] A chain of three, in order; two companies that swap tickers, undecided.
  - [ ] A reused ticker with its last bar on the cutoff: `RENAME`. With one bar after it: `SPLIT`. `X_old` in use: `X_old1`.
  - [ ] The first run: a ticker reused ten days ago, not separated yet (`SPLIT`), already separated (active IDs), and with a missing CIK (undecided). One reused four years ago, like META: active IDs, nothing moves.
  - [ ] Two ended listings of one ticker: the one near our last bar is taken. One ended in 2010 and our last bar of this year: no ID.
  - [ ] Without a FIGI: one candidate by CIK, two candidates (two share classes), none.
  - [ ] Another FIGI under our ticker while ours is not among the ended rows: asked for. Still not there: undecided, nothing moves.
  - [ ] The cutoff is the last session before the end date, also across a weekend.

**Commit**: `feat: decide who holds a ticker by FIGI`

### Task 33a: Moving a renamed company (effort 3)

- [ ] **Add `MoveKind.TICKER_CHANGE` to `move_history.py`** (D7)
  - [ ] `TickerMove` requires a cutoff and a `twin_row` exactly for `SPLIT`; `twin_row` becomes optional. It gains the new name, for a ticker change, and `delisted_date`, for a rename.
  - [ ] The instrument row of a ticker change keeps its ID, takes the new symbol, the `canonical_id` built from its stored venue as for `RENAME`, and Polygon's name without its ending. It stays active.
  - [ ] The old holder of a reused ticker gets its end: `RENAME` writes `delisted_date` with the flag, and for `SPLIT` it comes with the `twin_row` through `build_upsert_rows`.
  - [ ] The guard that asks for EODHD's delisted list goes. For a split, the ticker's `daily` state row is deleted.
- [ ] **Let `project_moves` in `symbol_list_diff.py` know the kind.** Today everything but `RENAME` takes the split branch, there and in `_move_instrument`. A ticker change renames and leaves the row active
- [ ] **Test it** (integration, helpers in `test/integration/symbol_list_support.py`)
  - [ ] NXTC becomes AVRX: bars, splits and minutes move, the weekly bars too, and the API shows AVRX active under its new name.
  - [ ] A ticker passes to a new company the day the old one is delisted: two rows, no mixed history, and the old one's `delisted_date` is its last session. Once with no bar of the new company stored, once with one.
  - [ ] `X_old` exists: the old company becomes `X_old1`.
  - [ ] An error in the middle leaves both symbols as they were. A held lock makes the ticker pending.
  - [ ] What `project_moves` returns equals the rows after the real move, for each kind.

**Commit**: `feat: move a company's data when its ticker changes`

### Task 33b: Merging a company stored twice (effort 3)

- [ ] **Add the merge** to `data/universe/`, in a module of its own: under the locks of both symbols, in one transaction
  - [ ] First add the splits the kept symbol lacks, through `split_store`. Then copy the days it lacks (daily and minute bars, dividends, list memberships). A copied daily volume is multiplied by the kept symbol's factor for that day over the old one's (Task 7).
  - [ ] Take the arrived days out of the kept symbol's gap rows, by the function of Task 8a, and set its `first_data_date`.
  - [ ] Delete the old symbol's rows in every table of `SYMBOL_MOVED_TABLES` but `instruments` and `splits`: its bars, dividends and memberships, and also its `data_gaps` and `acquisition_state`. Then remove its splits through `split_store`, the only writer of that table; with the bars gone there is no volume left to rescale.
  - [ ] Mark its instrument row delisted, with the last session before Polygon's end date of the old ticker as `delisted_date`.
  - [ ] Record each rollup period that gained or lost a bar, for both symbols, with `record_pending_bucket`, as `_move_rollups` does.
- [ ] **Let `project_moves` know the merge**: the old row is delisted, the kept one stays
- [ ] **Test it** (integration)
  - [ ] NXTC and AVRX are both stored already: one active row, no day lost, none doubled. The old symbol has no gap row, no state row and no split left, and its row has a `delisted_date`. A day that arrived has no gap row. The weekly bars of both are right after the pending periods were refreshed.
  - [ ] The old symbol has a split the kept one lacks: the volumes of its own and of the copied days are in today's shares, none scaled twice.
  - [ ] An error in the middle leaves both symbols as they were. A held lock makes the ticker pending.
  - [ ] What `project_moves` returns equals the rows after the real merge.

**Commit**: `feat: merge a company stored under two tickers`

### Task 34a: The nightly update uses Polygon's list (effort 3)

- [ ] **Change `symbol_list_diff.py` and `symbol_list_update.py`**
  - [ ] Read the lists, with the ended ones as the Context Summary says; if one page fails, nothing is written and the run is `PROVIDER_UNAVAILABLE`. For that `PROVIDER_ERRORS` in `symbol_list_outcome.py` names the errors of Task 31 in this same commit.
  - [ ] Decide (Task 32) and make the moves, each in its own transaction. Then compare the lists again with the rows as they are now, as today.
  - [ ] New rows of the nine types are added, missing ones marked delisted, IDs stored. All through `apply_symbol_list_changes`; `_mark` passes on the `delisted_date` of Polygon's ended row. A stored row that Polygon lists as active under any type stays.
  - [ ] A stored name, type and exchange stays; only an empty name is filled. The one name that changes is that of a ticker change, in Task 33a. `_COMPARED` and the refresh change to that.
  - [ ] The guard of `SYMBOL_LIST_MAX_DELIST_FRACTION` stays, and runs before the first move.
  - [ ] A stock in neither list ends at its last bar, as today.
  - [ ] On a database without migration 083, as Task 35 meets it, a dry run takes every FIGI and CIK as empty. `_load_instruments` asks `information_schema.columns` for the two columns and selects null in their place. A real run without them stops and names the migration.
- [ ] **Hand it Polygon's source** in its callers, `symbol_list_daily.py`, `symbol_list_hook` and `run_instruments_update`, from `settings.polygon_api_key`
- [ ] **Test it** (integration, `symbol_list_support.py` now serves Polygon's lists)
  - [ ] The first run on rows without FIGI: IDs stored, NXTC and AVRX merged, stocks missing at Polygon marked delisted with their date, names, types and exchanges unchanged.
  - [ ] The first run asks for the whole ended list, the second for one page. A reused ticker whose old holder is not on that page causes one more call.
  - [ ] A stored row that Polygon lists under a type outside the nine stays active. The same listing without a stored row is not added.
  - [ ] A second run changes nothing. A dry run writes nothing and reports the same.
  - [ ] Killed after each move and run again: the end state is that of an undisturbed run.
  - [ ] 21% of the active rows missing: refused, nothing moved.
  - [ ] Ended indexes and `.CALC` rows are not touched.
  - [ ] A new listing gets one row, and the pass that follows treats it as a new stock.
  - [ ] On a database that ends at migration 082: the dry run reports, a real run stops with the message.
- [ ] **Update the existing tests**: `test_symbol_list_{run,update}.py`, `test_symbol_list_{diff,hook}.py`, `test_universe_upsert_rows.py`, `rollup_move_support.py`, `unit/universe/conftest.py`. D7 reverses two: `test_existing_row_with_a_foreign_canonical_id_is_refreshed_not_inserted` and `test_type_and_exchange_changes_are_refreshed`; both rows now stay as stored.

**Commit**: `feat: take the symbol list from Polygon`

### Task 34b: The command and the pass share one Polygon session (effort 2)

- [ ] **Run the update inside `polygon_session`**: in the daily pass inside the pass's own, with its client; the command opens one. The exit codes of the command stay.
- [ ] **`instruments update` asks for Polygon's key.** It no longer calls `_validate_credentials`, which asks for EODHD's
- [ ] **Test it**
  - [ ] The command with only Polygon's key set runs; without it, it fails with a message. The lock held: it names the holder.
  - [ ] The daily pass opens one session for the update and the later steps.
- [ ] **Update the existing tests**: `test_symbol_list_cli.py`, `test_data_instruments_update.py`

**Commit**: `feat: run the symbol list within the pass's Polygon session`

### Task 34c: Its report (effort 1)

- [ ] **Change the report and the outcome**: counts of Polygon's rows, one line per change, reuse and merge (`symbol_list_report.py` counts only `RENAME` today), and each undecided ticker with its reason. `parse_detail` still reads the stored details of earlier runs.
- [ ] **Test it**
  - [ ] The report's text for one of each kind, and for an undecided ticker. A stored detail from an EODHD run is still read.
- [ ] **Update the existing tests**: `test_symbol_list_outcomes.py`, `test_symbol_list_report.py` (D7).

**Commit**: `feat: report ticker changes, reuse and merges`

### Task 34d: The EODHD list reading goes (effort 1)

- [ ] **Delete what lost its last importer**, each with its tests
  - [ ] `universe/eodhd_symbol_list_client.py`, `universe/reused_tickers.py`, and `universe/populate_delisted_dates.py` with its command and its line in `README.md`.
  - [ ] `fetch_v1_universe` in `universe/rebuild.py`; `build_upsert_rows` stays. `filter_v1_universe` in `universe/eodhd_classification.py`, with `TestFilterV1Universe` in `test_eodhd_classification.py`; `EodhdType` and `TestEodhdType` stay.
  - [ ] `redact_token` in `symbol_list_update.py`: the import and both calls. Polygon's key is only in the header, so no error text holds it.
  - [ ] The imports of the deleted names in `rebuild.py`, and the docstrings there and in `symbol_list_diff.py` that name them; they describe Polygon's list now.
- [ ] **Success criteria**
  - [ ] `rg "eodhd_symbol_list_client|reused_tickers|populate.delisted.dates|fetch_v1_universe|filter_v1_universe" src test scripts deploy README.md` finds nothing.

**Commit**: `refactor: delete the reading of EODHD's symbol list`

### Task 35: The symbol list against production (effort 1)

- [ ] **Run `mt data instruments update --dry-run`** from the worktree against production, which reads only. Note under this task: new rows, delisted rows, merges, ticker changes, reused and undecided tickers.
  - [ ] Look at every merge and every reused ticker: both rows' names, first and last bar. A wrong one is a bug in Task 32 and gets a test there.
  - [ ] Look at 20 of the rows to be marked delisted, chosen at random: Polygon lists none of them as active under any type.
- [ ] **Describe it in the runbook**: what the report's lines mean, and what to do with an undecided ticker
- [ ] **Run the closing checks**: unit tier, integration tier, format, lint, types and `test/load/test_167_data_status_nfr.py`. Compare with Task 1 of file 1; nothing new fails

**Commit**: `docs: describe Polygon's symbol list`

## In Phase 7

Nothing is released after this file. Stage 4 goes out after file 4.
