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
revision_number: 4
---

# Tasks: Replace EODHD (3 of 5: the symbol list)

## Context Summary

- Part 3 of slice 195, the first half of stage 4: the symbol list comes from Polygon, and a company is recognised by its FIGI (D7), the ID that stays with a listing across ticker changes.
- This is the part where a mistake mixes two companies' prices. So the decisions are pure functions over saved lists (Task 32b), tested before anything writes.
- The conventions and the rule for existing tests in file 1 apply here.
- Stage 4 is released as a whole, after file 4. This file ends in a working state all the same.
- Next: file 4, splits and dividends.

**Decided during the breakdown** (the design is updated to match: D7 has the rules, this list the reasons). Checked on 2026-12-31 against Polygon and the saved lists.

- *Ended listings.* Polygon gives them with FIGI, CIK and end date. Sorted by last change, one page of 1,000 reaches back half a year. So a night reads the active list and that one page. While no row of ours has a FIGI, the run reads the whole ended list. When another company holds one of our tickers and the old holder is not on the page, the run asks for the ended listings of that ticker, one call.
- *Polygon's end date is the first day the ticker no longer trades.* NXTC ends on 2026-12-14 and last traded on 12-11. The cutoff, and the `delisted_date` we store, is the last session before it.
- *The first run and a ticker reused just before it.* A row without a FIGI takes the IDs of the active listing under its ticker. That would be wrong for a ticker reused so recently that EODHD has not renamed the old holder yet; the row would then hold two companies. So the last `FIRST_RUN_REUSE_DAYS` (30) are checked against the ended list. Older reuse was separated by today's nightly update. If a row `X_old…` of ours ends there, it was. "There" allows `LISTING_END_NEAR_SESSIONS` (5) sessions, because a stock that rarely trades can have its last bar some sessions before its listing ends. The end date alone does not prove a recent reuse: META's row holds Facebook's bars from before 2022, when the ticker was a fund's.
- *What is asked for.* `market=stocks` holds the exchange-listed securities only; OTC is a market of its own at Polygon. The saved list has only NYSE, NASDAQ, ARCA, BATS and AMEX, and 32 rows without an exchange. So the OTC filter of `filter_v1_universe` has no successor.
- *All types are read, nine are added.* A stored row under any other type counts as listed and stays.
- *The instrument row stays with its company.* When a ticker is reused, the stored row, with its FIGI, CIK, name, type and exchange, becomes `X_old`, for both kinds of move. The new company gets a new row from Polygon's active listing. So no field of one company is left on the other, and the next run finds our FIGI under the same ticker and does nothing. Today a `SPLIT` does it the other way round.
- *A reused ticker* moves by one of the two present kinds. `RENAME` when every stored day is up to the cutoff; the comparison after the moves adds the new company's row. `SPLIT` when bars of the new company are stored already: Polygon's list is updated in the morning, after the first bars. Then the row is added in the move itself, because those bars need one. A split also deletes the ticker's `daily` state row, so that the new company counts as a new stock.
- *A split whose new holder has a type we do not add,* a warrant for example, is reported as undecided and nothing moves: its row could not be stored.
- *The old company's name* is `X_old`, or the first free one of `X_old1`, `X_old2` and so on. 181 rows of that form exist.
- *Two rows for one company* (NXTC and AVRX) are merged by the update itself, whenever it finds them. The cutover is its first run and saves the list (Task 45b). A pair is done when the old row is delisted and has no daily bar; it is not found again.
- *The time limit of the run* stays: 20 minutes in the daily pass (`SYMBOL_LIST_UPDATE_DAEMON_BUDGET`). What is not asked or moved by then is pending, and the next run does it.
- *Exchange words.* Polygon's `XASE` becomes `AMEX`, not `NYSE MKT`: 237 active rows carry the first word and 19 the second. A row without an exchange at Polygon keeps its own.
- *Names and types of stored rows stay.* Polygon adds "Common Stock" and the like to names, and some 250 funds have another type there. The API would change for thousands of symbols and nobody gains. Polygon's name, without that ending, is used for a new row, an empty name and a ticker change.

## Tasks

### Task 29: Real lists as fixtures (effort 2)

- [ ] **Add the subcommand `symbols` to `scripts/cut_195_fixtures.py`**
  - [ ] From `/data/provider-compare/2026-12-31/polygon_symbols.json.gz`: some 60 rows, among them AVRX, a class share, a preferred share, an ETF, a row without a FIGI, one without FIGI and CIK, one without an exchange, a debt note that Polygon lists as `CS` (`ADAMG`), and each Polygon type that is added.
  - [ ] From Polygon, read once: two pages of the ended list with a page link, holding NXTC and an ended row without a FIGI.
- [ ] **Extend `test/fixtures/polygon/README.md`**

**Commit**: `test: add real Polygon symbol lists`

### Task 30: Exchange codes move, FIGI and CIK are stored (effort 2)

- [ ] **Move `with_exchange`, `EODHD_INDEX_EXCHANGE` and `EODHD_US_EXCHANGE`** to `data/base/exchange_codes.py`. Update `move_history.py`, `rebuild.py`, `migrations/index_symbols.py` (its SQL text stays the same) and `test/quote_support/seed.py`. `eodhd_ticker.py` keeps the rest until file 4 and imports `with_exchange` from there.
- [ ] **Write migration 083**: `instruments.figi text` and `cik text`, nullable, with an index on `figi`. No unique index: an ended company and a merged row may repeat it.
- [ ] **Carry both to the database**
  - [ ] `build_upsert_rows` (`universe/rebuild.py`) takes `figi`, `cik` and `delisted_date` from a listing and sets null where a listing has none.
  - [ ] `_INSERT_INSTRUMENT_SQL` in `data/base/instrument_registry.py` writes all three. A function of its own there stores the IDs of existing rows, because `_REFRESH_SQL` runs only when name, type or exchange changed.
  - [ ] `_MARK_DELISTED_SQL` there also writes the `delisted_date` it is given; without one it sets only the flag, as today. The `delisted` rows of `apply_symbol_list_changes` carry it under the key `delisted_date`, null when unknown.
- [ ] **Test it**: the migration run twice; a listing with both IDs through `build_upsert_rows` into the table; an ended listing inserted with its date; IDs stored on an existing row whose name did not change; a row marked delisted with and without a date; `with_exchange`, which has no test today, in a new `test_exchange_codes.py`.
- [ ] **Update the existing tests**: the hand-built rows (`_row`) in `integration/api_server/test_apply_symbol_list_changes.py` and `test_symbols_search.py` get the three new keys, all null.

### Task 31: Polygon's list in our row shape (effort 2)

- [ ] **Read `/v3/reference/tickers`** in `api/polygon.py`: a reader that follows the page links and returns all pages or raises. The caller may set a page limit; then a further page is no error. File 4 uses it for splits and dividends.
- [ ] **Write `data/universe/polygon_symbols.py`** (D7, "Types and exchanges"): the source with `fetch_active` and `fetch_ended`, and the rows with the keys `build_upsert_rows` reads, among them `figi`, `cik` and, for an ended listing, `delisted_date`
  - [ ] `fetch_ended` has three forms: the whole list; its first page, newest change first; and the ended listings of one ticker.
  - [ ] It asks for `market=stocks` and returns every type, each row marked whether its type may be added (the nine). Tickers go through `from_polygon_symbol`. Its inverse, `to_polygon_symbol`, is new in `api/polygon.py` and spells the one ticker that is asked for: a final `-P`, alone or with one letter after it, becomes `p` and that letter; any other dash becomes a dot. File 4 uses it too.
  - [ ] `delisted_date` is the last NYSE session before Polygon's end date. The caller passes the sessions, read from `trading_sessions` by `TradingCalendar.sessions_between`, not weekdays. An end date before the first session we have gives null, and such a listing is matched to no row of ours: our bars begin later.
  - [ ] A name is cut where the kind of share begins: Common Stock, Common Share(s), Ordinary Share(s), American Depositary Share(s) or Depositary Share(s), whatever the case, with all that follows. "Class A" before it stays: it tells two listings apart.
  - [ ] It defines the provider errors that take the place of those `symbol_list_outcome.py` imports from `eodhd_symbol_list_client.py`. Task 34b switches the import.
- [ ] **Test it**
  - [ ] Two pages; the second fails after its retries: nothing is returned. No key in the error. With a limit of one page: that page, one call, sorted as asked. One ticker: only its listings. `BRK-B` is asked for as `BRK.B`, and for every ticker of the fixture `to_polygon_symbol(from_polygon_symbol(ticker))` is the ticker again. (True for all 13,262 of the saved list; none has a share class P, which the rule would misspell.)
  - [ ] Each exchange word, a missing exchange, the ending removed from a name. The request names the market. A type outside the nine is returned and marked.
  - [ ] NXTC's end date 2026-12-14 gives 2026-12-11, the Friday before. An end date of 2026-12-28 gives 2026-12-24: the 25th is a holiday on a weekday. An end date before the calendar begins gives null and no error.
  - [ ] The rows go through `build_upsert_rows` and give type, venue, calendar and `canonical_id` as D7's table says.

**Commit**: `feat: read Polygon's symbol list and store FIGI and CIK`

### Task 32a: What a move can say (effort 1)

Tasks 32a to 33b are one commit. `move_history` applies the changed type from Task 33a on.

- [ ] **Change `TickerMove` and `MoveKind` in `move_history.py`** (D7), so that Task 32b can return every kind
  - [ ] Two new kinds, `TICKER_CHANGE` and `MERGE`. The check in `__post_init__` becomes: a cutoff and a `holder_row` exactly for `SPLIT`.
  - [ ] `holder_row` takes the place of `twin_row`: the list row of the ticker's new holder, no longer of the old one.
  - [ ] Two more fields: `delisted_date`, for `RENAME`, `SPLIT` and `MERGE`, and the new name, for `TICKER_CHANGE`. The date may be null: then only the flag is set.
- [ ] **Keep `reused_tickers.py` working until Task 34d**: it fills `holder_row` from the stored row (code, name, type, exchange) and leaves `delisted_date` null. The refresh after the move then puts both names right, as today
- [ ] **Test it**: each kind with and without a cutoff and a `holder_row`

### Task 32b: Who holds a ticker now (effort 4)

- [ ] **Write `data/universe/ticker_changes.py`** (D7) as pure functions. In: our rows with FIGI and CIK, the first and last stored bar of those concerned, all symbols in use, the session dates, Polygon's active and ended rows. Out: ticker changes, merges, reused tickers with kind (`RENAME` or `SPLIT`), new name and cutoff, new IDs to store, and tickers it could not decide with the reason
  - [ ] The types `PendingTicker`, `RefusedTicker` and `RefusalReason` and the constant `DEADLINE_ERROR_TYPE` move here from `reused_tickers.py`. All who import them take them from here: `reused_tickers.py`, `symbol_list_outcome.py`, `symbol_list_report.py`, `symbol_list_update.py`, and the tests `test_symbol_list_report.py`, `test_symbol_list_outcomes.py` and `test_reused_tickers.py`.
  - [ ] Match by FIGI. Without one on either side, the CIK decides if exactly one active common stock has it.
  - [ ] A row of ours without a stored FIGI takes the IDs of the active listing under its ticker. That is the first run.
  - [ ] The exception of the Context Summary: the ended list has the ticker under another FIGI and another CIK, ended within `FIRST_RUN_REUSE_DAYS`, and no `X_old…` row of ours has its last bar within `LISTING_END_NEAR_SESSIONS` of that end. Both are new constants in `constants.py`, 30 days and 5 sessions. Then the row is the old holder's and takes the ended listing's IDs, and the table's line for a reused ticker moves it. If a CIK is missing, the ticker is undecided.
  - [ ] A row of ours that is not in the active list takes its IDs from the ended list, by ticker. That is how NXTC is found to be AVRX. Of several entries it is the one whose last session is nearest to our last stored bar. If that is more than `LISTING_END_NEAR_SESSIONS` away, no ID is stored.
  - [ ] A chain within one run (A to B, B to C) is ordered so that every target is free. An old holder leaves its ticker before another company moves to it. A swap has no such order: both tickers are reported as undecided and nothing moves.
  - [ ] Tickers whose old holder is not among the ended rows are returned as a list of their own, so that the caller can ask for them and decide again.
  - [ ] Ticker changes come before reused tickers, except where one needs the other's ticker. A company that moves to a ticker whose old holder needs a `SPLIT` finds its new row there after the split, so it is a merge and not a ticker change.
  - [ ] Each reused ticker that is a `SPLIT` carries Polygon's active listing, the new row. If its type is not one of the nine, the ticker is undecided.
  - [ ] A delisted row without a daily bar takes part in no merge.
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
  - [ ] The cutoff is the last session before the end date, also across a weekend and a holiday.
  - [ ] The rows as they are after a `RENAME`, a `SPLIT`, a ticker change and a merge, given to the functions again with the same lists: no move.
  - [ ] A split whose new holder is a warrant: undecided. A company of ours takes a ticker whose old holder needs a split: the split, then a merge.

### Task 33a: The row goes with its company (effort 4)

- [ ] **Change `_move_instrument`**
  - [ ] For `RENAME` and `SPLIT` the stored row keeps its ID and everything that describes the company. It gets the new symbol, the `canonical_id` built from its stored venue, the delisted flag and `delisted_date`.
  - [ ] For `SPLIT` it then inserts the new holder's row for the ticker, from `holder_row` through `build_upsert_rows`: active, with its own FIGI, CIK, name, type and exchange.
    - The statements that follow today work on the ID of the stored row, which is now `X_old`. They move to the ID of the new row: `first_data_date` is set there, from the bars that stayed, and the clamp of the ticker's gap rows reads it there. `first_listing_date` of the new row is null. The stored row's two dates are not written.
    - The ticker's `daily` state row is deleted.
  - [ ] For `TICKER_CHANGE` the row keeps its ID, takes the new symbol, the `canonical_id` as above and Polygon's name without its ending. It stays active.
  - [ ] The guard that asks for EODHD's delisted list goes.
- [ ] **Let `project_moves` in `symbol_list_diff.py` do the same.** Today everything but `RENAME` takes the split branch, there and in `_move_instrument`. A split renames the row and adds an active one for the ticker; a ticker change renames and leaves the row active
- [ ] **Test it** (integration, helpers in `test/integration/symbol_list_support.py`)
  - [ ] NXTC becomes AVRX: bars, splits and minutes move, the weekly bars too, and the API shows AVRX active under its new name.
  - [ ] A ticker passes to a new company the day the old one is delisted: two rows, no mixed history, and the old one's `delisted_date` is its last session. Once with no bar of the new company stored, once with one.
  - [ ] After that `SPLIT`, `X_old` has the old ID, FIGI, CIK, name, type and exchange, and `X` has a new ID and the new company's values in each of them. `first_data_date` of `X` is its first bar, that of `X_old` is unchanged, and so is its `first_listing_date`. A gap row of `X` that spans its first bar begins there.
  - [ ] `X_old` exists: the old company becomes `X_old1`.
  - [ ] An error in the middle leaves both symbols as they were. A held lock makes the ticker pending.
  - [ ] What `project_moves` returns equals the rows after the real move, for each kind.
- [ ] **Update the existing tests.** D7 reverses which row a split keeps, in `test_split_moves_the_instrument_row_state_and_gaps` (`test_move_history_rollups.py`): the old row's values are now under the new symbol, and the ticker's daily state row is gone. The others only build a `TickerMove` and get `holder_row` for `twin_row`: `test_move_history_tables.py`, `rollup_move_support.py`, `test_minute_restore_run.py`, `test_symbol_list_report.py`, `test_reused_tickers.py`

### Task 33b: Merging a company stored twice (effort 3)

- [ ] **Add the merge**, for moves of the kind `MERGE`, in a module of its own, `data/universe/merge_history.py`. `old_symbol` is the row that ends, `new_symbol` the one that is kept. It runs in one transaction, under the locks of both symbols and with the limits that `move_history` sets (`_take_locks`, `_set_transaction_limits`): the bar tables are compressed, and one symbol's minutes exceed the default limit
  - [ ] First add the splits the kept symbol lacks, through `split_store`. Then copy the days it lacks (daily and minute bars, dividends, list memberships). A copied daily volume is multiplied by the kept symbol's factor for that day over the old one's (Task 7).
  - [ ] Take the arrived days out of the kept symbol's gap rows, by the function of Task 8a, and set its `first_data_date`.
  - [ ] Delete the old symbol's rows in every table of `SYMBOL_MOVED_TABLES` but `instruments` and `splits`: its bars, dividends and memberships, and also its `data_gaps` and `acquisition_state`. Then remove its splits through `split_store`, the only writer of that table; with the bars gone there is no volume left to rescale.
  - [ ] Mark its instrument row delisted, with the last session before Polygon's end date of the old ticker as `delisted_date`.
  - [ ] Record each rollup period that gained or lost a bar, for both symbols, with `record_pending_bucket`, as `_move_rollups` does.
- [ ] **Let `project_moves` know the merge**: the old row is delisted, the kept one stays
- [ ] **Call it in `_make_moves`** (`symbol_list_update.py`), which picks the function by kind. A merge that fails or finds a lock held leaves the old ticker pending, as a move does
- [ ] **Test it** (integration)
  - [ ] NXTC and AVRX are both stored already: one active row, no day lost, none doubled. The old symbol has no gap row, no state row and no split left, and its row has a `delisted_date`. A day that arrived has no gap row. The weekly bars of both are right after the pending periods were refreshed.
  - [ ] Bars of both symbols lie in compressed chunks: they are copied and deleted.
  - [ ] The old symbol has a split the kept one lacks: the volumes of its own and of the copied days are in today's shares, none scaled twice.
  - [ ] An error in the middle leaves both symbols as they were. A held lock makes the ticker pending.
  - [ ] What `project_moves` returns equals the rows after the real merge.

**Commit**: `feat: move and merge a company's data by FIGI`

### Task 34a: What the comparison writes (effort 3)

Tasks 34a to 34b-2 are one commit: the new rules need Polygon's list, and no call to it may run outside `polygon_session`.

- [ ] **Change `symbol_list_diff.py` and what writes its result**
  - [ ] New rows of the nine types are added, missing ones marked delisted, IDs stored. The IDs are those Task 32b decided on, never read from the active list here, and a ticker that is undecided or pending gets none. All through `apply_symbol_list_changes`; `_mark` passes on the `delisted_date` of Polygon's ended row. A stored row that Polygon lists as active under any type stays.
  - [ ] A stored name, type and exchange stays; only an empty name is filled. The one name that changes is that of a ticker change, in Task 33a. `_COMPARED` and the refresh change to that.
  - [ ] A stock in neither list ends at its last bar, as today.
- [ ] **Test it**
  - [ ] A stored row that Polygon lists under a type outside the nine stays active. The same listing without a stored row is not added.
  - [ ] Names, types and exchanges of stored rows are unchanged; an empty name is filled; IDs are stored.
- [ ] **Update the existing tests**: `test_symbol_list_diff.py`, `test_universe_upsert_rows.py`, `unit/universe/conftest.py`. D7 reverses two: `test_existing_row_with_a_foreign_canonical_id_is_refreshed_not_inserted` and `test_type_and_exchange_changes_are_refreshed`; both rows now stay as stored.

### Task 34b: The update reads Polygon (effort 3)

- [ ] **Change `run_symbol_list_update`.** It takes the source of Task 31, built on a Polygon client whose session the caller holds, in place of the EODHD source, the `httpx.Client` and the key. `dry_run`, `recorder` and `deadline` stay
  - [ ] Read the lists, with the ended ones as the Context Summary says; if one page fails, nothing is written and the run is `PROVIDER_UNAVAILABLE`. For that `PROVIDER_ERRORS` in `symbol_list_outcome.py` names the errors of Task 31, in place of those of `eodhd_symbol_list_client.py`.
  - [ ] Decide (Task 32b) and make the moves, each in its own transaction. Then compare the lists again with the rows as they are now, as today.
  - [ ] After the `deadline` no more ended listings are asked for and no move is made; those tickers are pending with `DEADLINE_ERROR_TYPE`.
  - [ ] The guard of `SYMBOL_LIST_MAX_DELIST_FRACTION` stays, and runs before the first move.
  - [ ] On a database without migration 083, as Task 35 meets it, a dry run takes every FIGI and CIK as empty. `_load_instruments` asks `information_schema.columns` for the two columns and selects null in their place. A real run without them stops and names the migration.
- [ ] **Test it** (integration, `symbol_list_support.py` now serves Polygon's lists)
  - [ ] The first run on rows without FIGI: IDs stored, NXTC and AVRX merged, stocks missing at Polygon marked delisted with their date.
  - [ ] The first run asks for the whole ended list, the second for one page. A reused ticker whose old holder is not on that page causes one more call.
  - [ ] A second run changes nothing, also after a run that split a reused ticker: no move, and `X` still has the new company's FIGI. A dry run writes nothing and reports the same.
  - [ ] Killed after each move and run again: the end state is that of an undisturbed run.
  - [ ] The deadline passes after the first of two moves: the second is pending, and the next run makes it.
  - [ ] 21% of the active rows missing: refused, nothing moved.
  - [ ] Ended indexes and `.CALC` rows are not touched.
  - [ ] A new listing gets one row, and the pass that follows treats it as a new stock.
  - [ ] On a database that ends at migration 082: the dry run reports, a real run stops with the message.
- [ ] **Update the existing tests**: `test_symbol_list_{run,update}.py`, `rollup_move_support.py`

### Task 34b-2: The pass and the command share the Polygon session (effort 3)

- [ ] **The daily pass**
  - [ ] The runner opens its session before the symbol list, no longer after it (Task 9a). If the lock is taken, the list is not read either, and the pass row says so.
  - [ ] The callable `run_symbol_list_update` of `Runner` gets the client as its argument, as the price check does; its no-op default takes it too. `symbol_list_hook` and `run_for_daily_pass` (`symbol_list_daily.py`) pass it on and open no session of their own: the lock is held by the pass, and a second session would find it taken.
  - [ ] `symbol_list_hook` returns None without the database URL or `MT_POLYGON_API_KEY`, and its warning names them. Today it asks for EODHD's key.
- [ ] **The command**: `run_instruments_update` opens a session of its own. It asks for Polygon's key and no longer calls `_validate_credentials`, which asks for EODHD's. The exit codes stay: `PolygonLockHeldError` (Task 4) gives `EXIT_LOCK_HELD`, as `SymbolListLockHeldError` does, with a message that names the holder
- [ ] **Test it**
  - [ ] The command with only Polygon's key set runs; without it, it fails with a message. The Polygon lock held: exit code 2 and the holder's name, no traceback.
  - [ ] The daily pass opens one session for the update and the later steps. With only Polygon's key set the hook is there; without it, it is not.
- [ ] **Update the existing tests**: `test_symbol_list_cli.py`, `test_symbol_list_hook.py`, `test_runner_symbol_list.py`, `test_data_instruments_update.py`

**Commit**: `feat: take the symbol list from Polygon`

### Task 34c: Its report (effort 1)

- [ ] **Change the report and the outcome**: counts of Polygon's rows, one line per change, reuse and merge (`symbol_list_report.py` counts only `RENAME` today and calls the rest splits), and each undecided ticker with its reason. The counts line at the head of `detail` keeps its form, so `parse_detail` still reads the stored details of earlier runs and `test_health_symbol_list.py` stays as it is.
- [ ] **Test it**
  - [ ] The report's text for one of each kind, and for an undecided ticker. A stored detail from an EODHD run is still read.
- [ ] **Update the existing tests**: `test_symbol_list_outcomes.py`, `test_symbol_list_report.py` (D7), and `test_parse_update_report_reads_the_real_report_layout` in `test_cutover_176.py`, whose script reads the report's text: lines it reads keep their form, or script and test change together.

### Task 34d: The EODHD list reading goes (effort 1)

- [ ] **Delete what lost its last importer**, each with its tests
  - [ ] In `symbol_list_diff.py`: `new_twins` and `twin_base`, with their uses in `diff_symbol_list` and `_left_alone_symbols`. What is left alone is then just the tickers in `untouched`: Polygon lists no `X_old`, so there is no twin to hold back. `test_symbol_list_diff.py` loses its cases on twins.
  - [ ] `universe/eodhd_symbol_list_client.py`, `universe/reused_tickers.py`, and `universe/populate_delisted_dates.py` with its command, `populate-delisted-dates` in `cli/commands/data.py`, and its line in `README.md`.
  - [ ] `fetch_v1_universe` in `universe/rebuild.py`; `build_upsert_rows` stays. `filter_v1_universe` in `universe/eodhd_classification.py`, with `TestFilterV1Universe` in `test_eodhd_classification.py`; `EodhdType` and `TestEodhdType` stay.
  - [ ] `redact_token` in `symbol_list_update.py`: the import, both calls and the comment above the second that names `api_token`. Polygon's key is only in the header, so no error text holds it.
  - [ ] The imports of the deleted names in `rebuild.py`, and the docstrings there and in `symbol_list_diff.py` that name them; they describe Polygon's list now.
- [ ] **Success criteria**
  - [ ] `rg "eodhd_symbol_list_client|reused_tickers|populate.delisted.dates|fetch_v1_universe|filter_v1_universe" src test scripts deploy README.md` finds nothing.

**Commit**: `refactor: report every kind of move, delete EODHD's symbol list`

### Task 35: The symbol list against production (effort 1)

- [ ] **Run `mt data instruments update --dry-run`** from the worktree against production, which reads only. It takes the Polygon lock; if a pass holds it, the command says so: run it again when that pass has ended. Note under this task: new rows, delisted rows, merges, ticker changes, reused and undecided tickers.
  - [ ] Check them with read-only queries. A failure is a bug in Task 32b and gets a test there.
    - Each merge: on the days both rows store, up to the last 20 of them, the closes agree within `ROUNDED_PRICE_OFF`. If they share no day, one ends before the other begins.
    - Each reused ticker: our last bar up to the cutoff lies within `LISTING_END_NEAR_SESSIONS` of the ended listing's last session, and the stored name and the ended listing's name begin with the same word. Where the names differ, look up the CIK's former names at the SEC.
    - Each row to be marked delisted: its symbol is not in the active list that `fetch_active` returned, under any type.
- [ ] **Describe it in `runbooks/100-production-operations.md`**: what the report's lines mean, and what to do with an undecided ticker
- [ ] **Run the closing checks**: unit tier, integration tier, format, lint, types and `test/load/test_167_data_status_nfr.py`. Compare with Task 1 of file 1; nothing new fails

**Commit**: `docs: describe Polygon's symbol list`

## In Phase 7

Nothing is released after this file. Stage 4 goes out after file 4.
