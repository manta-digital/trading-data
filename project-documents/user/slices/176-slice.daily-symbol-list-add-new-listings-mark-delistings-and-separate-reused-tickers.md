---
docType: slice-design
slice: daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers
project: trading-data
parent: user/architecture/140-slices.data-quality-operations.md
dependencies:
- 141
- 145
- 159
interfaces: []
dateCreated: 20261214
dateUpdated: 20261215
status: complete
turns: 55
promptTokens: 5639798
cachedTokens: 5291399
cacheWriteTokens: 348299
completionTokens: 119292
durationSeconds: 1357.5
costUsd: 11.404751
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-fable-5-2:
    rounds: 2
    costUsd: 11.404750400000001
    completionTokens: 119292
revision_number: 1
---

# Slice Design: daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers

## Overview

The `instruments` table was filled once, on 2026-08-04, and nothing has updated it since. New listings never arrive, delistings are never marked, and when a ticker is given to a new company the old company's row and prices keep answering for it. [Issue #87](https://github.com/manta-digital/trading-data/issues/87): `/api/v1/symbols/ANT` returns Anteon International (delisted 2006) instead of Anthropic.

This slice makes the symbol list follow EODHD every day, as the first step of the existing daily pass. Each run does three things in order:

1. **Separate reused tickers.** When EODHD has renamed a company we hold under `X` to `X_old` (or `X_old1`, `X_old2`, …), that company's row and stored data move to the new symbol.
2. **Add and mark.** Symbols EODHD lists and we lack are inserted. Symbols we hold as active that EODHD no longer lists as active are marked delisted. Symbols we hold as delisted that EODHD lists as active again are marked active.
3. **Record the run**, so `mt data health` can fail when the list goes stale.

Nothing is ever deleted from `instruments`. Bars for new symbols are fetched by the daily and minute passes that already exist.

## Value

- `/symbols`, `/symbols/{symbol}` and `/bars` return the company that trades under a ticker today. The previous holder stays readable under its `_old` symbol with all its history.
- A new listing is in the API the day after EODHD lists it, with no manual step.
- `mt data instruments rebuild`, which would overwrite reused tickers and delete rows, is removed.
- The first run clears the backlog. Measured read-only on 2026-12-14 against production and EODHD's filtered lists (12,856 active, 19,518 delisted); every other figure in this document comes from this table:

| Quantity | Count |
|---|---|
| Active at EODHD, no row here | 808 |
| Delisted at EODHD, no row here (183 of them `_old` twins) | 275 |
| Active here, not in EODHD's active list (455 in its delisted list, 716 in neither) | 1,171 |
| Delisted here, active at EODHD | 127 |
| Tickers separated by the rule of D2 (123 renamed, 12 split) | 135 |
| Tickers refused: two qualifying twins (CTX), or delisted here with bars after the twin's last bar (CMM, DCM, EMIS) | 4 |
| Renamed tickers that are active at EODHD, so the ticker is inserted again as a new row | 119 |
| Rows step 2 adds, active: 808 + 119 | 927 |
| Rows step 2 adds, delisted: 275 less the 123 renamed twins, the 12 split twins the move inserts, and the 5 twins of refused tickers | 135 |
| Rows marked active again: 127 less the 119 renamed and the 2 refused (DCM, EMIS) | 6 |

## Technical Scope

Included:

- Reused-ticker detection and the move of a company's row and stored data to its `_old` symbol.
- The daily symbol-list update: insert, mark delisted, mark active again, refresh name, type and exchange.
- Running it as the first step of the daily pass, and by hand as `mt data instruments update [--dry-run]`.
- A `symbol list` check in `mt data health`.
- Removal of `mt data instruments rebuild` (all modes except `--only-finnhub`) and of every `DELETE` on `instruments`.
- The first production run, by a cutover script, which clears the backlog.
- A dated amendment block in `140-arch.data-quality-operations.md`: the daily update replaces `instruments rebuild` as the mechanism that adds rows and marks delistings.

Excluded:

- New API routes or fields. Listing and delisting dates in the API are [issue #41](https://github.com/manta-digital/trading-data/issues/41).
- Finnhub enrichment of new rows. New rows get venue `US` and canonical id `{symbol}.US`, like 30,251 of the 31,168 equity rows on production (97%, measured 2026-12-15). Only 26 of those have a first listing date; see [issue #91](https://github.com/manta-digital/trading-data/issues/91).
- A change to which rows the minute pass selects (D8).
- A command to force a move the rule did not make. A twin the rule does not match is reported and then handled as an ordinary new delisted symbol.
- The S&P 500 membership refresh. Its rows move with the ticker; its source is not touched.

## Dependencies

### Prerequisites

- Slice 141: the `instruments` lifecycle columns and the EODHD symbol-list client.
- Slice 145: the daily pass, which fetches full history for any symbol it has not fetched before and sets `first_data_date` and `delisted_date`.
- Slice 159: `delisted_date` semantics.
- EODHD endpoints `/exchange-symbol-list/{US,INDX}` and `/eod/{symbol}`, both already in use.

### Interfaces Required

- `fetch_v1_universe`, `filter_v1_universe` and `build_upsert_rows` (`data/universe/rebuild.py`, `eodhd_classification.py`): the filtered lists and the column values of a new row. Reused unchanged.
- `eodhd_get` with `CallType.EOD` (`api/eodhd_sync.py`, `data/acquisition/quota.py`): quota-counted daily-bar calls. It needs a `QuotaBucket` set in `QUOTA_BUCKET_VAR`; the runner sets one, and the CLI command sets one for both `--dry-run` and apply, as `populate-delisted-dates` does. It returns a non-429 4xx or a 5xx as an ordinary response, so the caller reads the status (D2).
- `PassRunRepository` and `PassKind` (`data/acquisition/pass_runs.py`): run records. `latest_ended` returns a run of any outcome, so this slice adds `latest_with_outcome(kind, outcome)`.
- `try_advisory_lock` (`data/locking.py`): the multi-lock path (D3).
- `HealthCheck` and `gather` (`cli/commands/health.py`).
- The application database role only. Production services deliberately carry no maintenance credential (slice 913), so nothing in a run may need one (D4).

## Architecture

### Component Structure

New modules under `src/manta_trading/data/universe/`:

| Module | Responsibility |
|---|---|
| `symbol_list_update.py` | Orchestrates one run: run lock, fetch lists, guard, the steps below, record the run. Returns a `SymbolListReport`. |
| `symbol_list_diff.py` | Pure function. Takes the EODHD rows and the current `instruments` rows, matched by `symbol`, and returns a `SymbolListDiff` of plain row lists: codes to insert, rows to mark delisted, rows to mark active, rows whose name, type or exchange changed, and new `_old` twins grouped by base ticker. No I/O. |
| `reused_tickers.py` | Two parts. `is_previous_holder(...)` is the rule of D2 as a pure function over bars already in hand. `find_moves(...)` fetches those bars from EODHD and from `daily_ohlcv`, calls the rule, and returns `TickerMove` records and the pending tickers. |
| `move_history.py` | Applies one `TickerMove` in one transaction (D3). SQL only. Calls the database function `rename_symbol_in_rollups` (D4) for the rollup views. |

Changed:

- `data/base/instrument_registry.py`: a new `apply_symbol_list_changes(inserts, delisted, relisted, refreshed)` is the writer for step 2 (D5). It takes plain row lists, so `data/base` imports nothing from `data/universe`. `upsert_eodhd_universe` and `update_names` are deleted.
- `data/acquisition/daemon/runner.py`: calls the update before the daily cycle (D1).
- `data/acquisition/pass_runs.py`, `firing_schedule.py`, a new migration: `PassKind.SYMBOLS`.
- `cli/commands/data.py`: adds `instruments update` and `caggs refresh --pending`; removes `instruments rebuild` except `--only-finnhub`.
- `cli/commands/health.py` plus a new `health_symbol_list.py`: the check.
- `data/universe/rebuild.py`: the EODHD upsert path and the orphan delete are deleted. `names.py` is deleted. `fetch_v1_universe`, `build_upsert_rows` and the Finnhub loop stay; the Finnhub loop's `DELETE` of rows on a non-US exchange is removed, and such a row is counted and left unchanged.
- `constants.py`: the symbol-keyed table and view lists (D3).

### Data Flow

Fetch the three EODHD lists, diff against `instruments`, apply the guard (D6), separate reused tickers (D2, D3), recompute the diff and apply it (D5), close the `pass_runs` row. The diff is computed twice because a move renames a row and so changes what is missing.

## Technical Decisions

### D1 — The update runs as the first step of the daily pass
Status: decided

`Runner` takes a new constructor argument `run_symbol_list_update: Callable[[], None] | None`, defaulting to a no-op. It calls it immediately before each daily cycle, ahead of `_open_daily_run`, only when the daily granularity is in the run. The daemon entry point passes the real function only for an all-active run; a run scoped by `--symbols` or `--list` does not update the list. The update writes its own `pass_runs` row of kind `symbols`.

- A ticker must be separated before the daily pass can write the new company's bars onto the old company's row. Running the update first gives that order. When the update does not run or fails, the order still holds: a delisted ticker is fetched again only after the update marks it active, and it does that only after the move (D5).
- No new systemd unit, timer or sudoers line.
- Every daily cycle repeats the update, including the 30-minute retries within one firing. With no upstream change it costs three list calls and writes only its run record.
- **The daily pass never makes the first run.** The function does nothing while `pass_runs` holds no `symbols` run with outcome `COMPLETE`. On production the first run is the cutover script's (walkthrough), after its dry run; a release that is merely installed changes nothing. On a fresh database the first run is `mt data instruments update` by hand (D7).
- **The update may delay the daily cycle by a bounded time.** The daily pass gives it `SYMBOL_LIST_UPDATE_DAEMON_BUDGET` (20 minutes, in `constants.py`). Once that has passed, no further ticker is checked or moved and the rest are pending (D2); step 2 still runs. The CLI sets no budget.
- **A failed update never stops the daily cycle.** A provider error on the list fetch (`EodhdAccessError`, `EodhdSchemaError`, `httpx.HTTPError`) closes the run as `PROVIDER_UNAVAILABLE`. A guard refusal (D6) and any other exception close it as `FAILED`; the runner logs the exception with `logger.exception`, as it does for the daily cycle. In every case the daily cycle then runs, and the health check reports the list.
- **One run at a time.** A run that writes takes the session advisory lock `SYMBOL_LIST_UPDATE_LOCK_KEY` (in `constants.py`, clear of the existing keys) with `pg_try_advisory_lock`, on a connection of its own that is held for the whole run and closed in a `finally`. The moves and every other statement of the run use a second connection, which therefore holds no advisory lock when a move starts (D3). When the lock is held, the daily pass logs it, skips the update and runs its cycle; the CLI exits 2. `--dry-run` takes no lock.
- Rejected: its own timer, which adds a unit, a sudoers line and a root step.

`PassKind.SYMBOLS` has the daily pass's firing times in `schedule_for`, so the operator overview shows it beside the other passes.

### D2 — A twin is the previous holder when EODHD serves our stored bar under the twin and no longer under the ticker
Status: decided

For a base ticker `X` that has a row here with stored daily bars, and a new twin `T` (a code matching `X_old` followed by optional digits, in EODHD's filtered delisted list, with no row here):

1. Fetch `T`'s full daily history from EODHD (1 credit). Let `L` be its last bar date.
2. Let `p` be the latest daily bar stored under `X` dated on or before `L`. If there is none, `T` is not the holder.
3. `T` matches when its history has a bar on `p` whose close equals the stored close, compared at four decimal places.
4. `X` no longer serves the bar when `/eod/X` for the single date `p` (1 credit) returns no bar or a different close. `X`'s absence from EODHD's lists is not accepted in place of this call.
5. `T` is the previous holder when 3 and 4 both hold.

Both calls build their URL with `eodhd_ticker`. `eodhd_get` returns error responses instead of raising, so `find_moves` classifies the status itself: 200 with rows is the bars; 200 with an empty list, or 404, is "no bar"; any other status is a failed call.

A twin is new when EODHD's delisted list has the code and `instruments` has no row for it.

A ticker is **refused** when more than one of its new twins qualifies, or when it is marked delisted here and holds bars dated after `L` (those belong to a holder between the twin and today, which the rule cannot name). A refused ticker is treated like a pending one below: nothing is moved, step 2 leaves it and its new twins untouched, and every later run examines it again. It does not make the run `INCOMPLETE`. Each run's report and `pass_runs.detail` list the refused tickers with their candidates, so the operator overview shows them.

A ticker is **pending** when its check or its move could not finish: a comparison call failed (a network error or a failed status), a lock was not available (D3), the move raised a database error or reached its statement timeout (D3), or the run's budget ran out (D1). The error is logged with `logger.exception`. Step 2 of the run then leaves `X` and all of `X`'s new twins untouched, with no insert and no mark, so the next run finds the same state and retries. A quota error from `eodhd_get` (`QuotaBucketMisconfiguredError`, `QuotaWaitAborted`) ends the checks, and every ticker not yet decided is pending. A run with any pending ticker closes as `INCOMPLETE`, and `detail` names each pending ticker with the type of its error. A ticker that stays pending run after run is a defect to fix, not a state to give up on: giving up would mark the ticker active and write the new company's bars onto the old company's row.

How much moves, where "later bars" are bars stored under `X` and dated after `L`:

- **Rename (no later bars):** everything stored under `X` moves, and the row itself is renamed to `T`.
- **Split (later bars, and the row is active here):** data through the cutoff day `L` moves and `X` keeps its row. The later bars are what the daily pass has been fetching under `X`, so they are the current holder's.
- **Later bars, and the row is delisted here:** refused, as above.

A renamed company is not a reused ticker: EODHD gives it a new code and no `_old` twin. The new code is inserted as a new row and gets its history from the daily pass; the old code's row is marked delisted and keeps its bars. The two are not joined.

A twin that is not the holder is not an error. It is inserted as an ordinary new delisted symbol and the daily pass fetches its history from EODHD.

The rule was run read-only on 2026-12-14 over the 176 new twins whose ticker has a row here. For the 5 tickers EODHD lists nowhere, the call of step 4 was made on 2026-12-15 and returned no bar for each, so the counts below are the rule as written.

| Outcome for a new twin | Twins |
|---|---|
| Previous holder, rename | 123 |
| Previous holder, split | 12 |
| Previous holder, ticker refused (CTX's two; CMM, DCM, EMIS) | 5 |
| Nothing stored on or before the twin's last bar | 23 |
| EODHD serves the bar under both, or still under the ticker, or under neither | 13 |

Rejected: treating any `_old` twin as reuse (96 active tickers have a twin older than our August fetch and already hold the right company); comparing names (`rebuild --only-names` wrote the new company's name onto old rows); comparing date ranges (wrong in both directions on the measured set).

A ticker that is delisted here and active at EODHD with no qualifying twin (MRIN, for example) has no previous holder EODHD can name. Its row is marked active again and keeps its history, which is what EODHD serves for that ticker.

### D3 — Stored data moves by renaming the symbol in place, in one transaction per ticker
Status: decided

`move_history` runs on the application connection. For a move of `X` to `T` with cutoff day `C` (the twin's last bar date, or none for a rename), one transaction:

1. Takes its locks. The move runs in its own transaction before the daily pass's per-symbol loop starts, on a connection that holds no other advisory lock. It takes the locks for `X` and for `T`, each at daily and minute granularity, in sorted `(symbol, granularity)` order; `T` is included because rows are written under `T`. It uses `try_advisory_lock`, never `advisory_lock`, whose single-lock assertion would raise on the second lock. If any lock is not available it rolls back, logs the ticker, and the ticker is pending (D2): it is left unmoved, the next daily run retries it, and the health check reports it like any other pending move (D9).
2. Sets `statement_timeout` to `SYMBOL_MOVE_STATEMENT_TIMEOUT` (10 minutes, in `constants.py`) and `timescaledb.max_tuples_decompressed_per_dml_transaction` to 0, both for the transaction. A statement that reaches the timeout rolls the move back and the ticker is pending. Both bar tables are compressed and segmented by `symbol`; one symbol's minute history exceeds the default limit of 100,000 rows.
3. Runs `UPDATE … SET symbol = T WHERE symbol = X` on each table of `SYMBOL_MOVED_TABLES`, limited to the moved span when there is a cutoff:
   - `daily_ohlcv`: bars whose UTC date is on or before `C`. Daily bars are stored at 00:00 UTC, so the comparison is made in UTC whatever the session's time zone.
   - `minute_ohlcv`: bars before `E`, the midnight that ends day `C` in the time zone of the instrument's trading calendar. The old company's last post-market session runs past 00:00 UTC.
   - `splits`, `dividends` (`ex_date`), `universe_members` (`added_date`): dates on or before `C`.
   - `data_gaps`: rows that end on or before the cutoff.
   - `acquisition_state`: rename only. `T` keeps the old company's fetch state, and a new company under `X` starts as never fetched. In a split `X` keeps its state, and `T`'s is written by the daily pass when it fetches `T` as a new delisted row.
4. Calls `rename_symbol_in_rollups(X, T, C, E)`, which makes the same change in the stored table of each rollup and coverage view (D4), and records the buckets it reports (D4).
5. Writes `instruments`, keyed by `instrument_id`.
   - Rename: `SET symbol = T, canonical_id = '{T}.{venue}', delisted_at_eodhd = true` on `X`'s row, keeping its `instrument_id`, `first_listing_date`, `first_data_date` and `delisted_date`. A row that was active has no `delisted_date`, so the daily pass makes its final fetch under `T` and sets it.
   - Split: inserts `T`'s row, with the values `build_upsert_rows` gives a new delisted row, so a run that dies after the move still finds `T` with a row and never examines it again. Sets `X`'s `first_data_date` to its earliest remaining daily bar and clears `first_listing_date`, which described the old company. Then, for `X`'s remaining `data_gaps` rows, deletes a row that ends before the new `first_data_date` and raises the start of a row that spans it to that date; the architecture stores no range before a symbol's start.

The move is atomic per ticker. It is not split into one transaction per granularity.

Apart from that clamp to `X`'s new start, `data_gaps` and `acquisition_state` rows are renamed, never computed, so `update_data_gaps` stays the only code that decides gap state. The index-symbol migration (`index_symbols.py`) renames `acquisition_state`, `data_gaps`, `dividends`, `splits` and `universe_members` by symbol in the same way. It refused any code that had bars, so it moved no bars and left no rollup to rename; the bar and rollup renames here are new with this slice.

**Ruling recorded (Project Manager, 20261215).** The first design had the move take two advisory locks through the daemon's single-lock path, which conflicts with `project-documents/user/architecture/140-arch.data-quality-operations.md` (Concurrency). The ruling: the design changes and the architecture stands unchanged. The architecture defines two lock disciplines: the daemon's per-symbol loop holds at most one `(symbol, granularity)` lock, and a caller that needs several locks at once takes them in sorted order. `move_history` is the second kind, not daemon scheduled work. Step 1 above is that ruling.

`constants.py` defines three lists once: `SYMBOL_MOVED_TABLES` (the tables of step 3 and `instruments`), `SYMBOL_KEYED_ROLLUP_VIEWS` (the seven views of `OHLCV_CAGG_VIEWS`, which moves there from `health.py`, plus `MINUTE_COVERAGE_VIEW` and `DAILY_COVERAGE_VIEW`), and `SYMBOL_TABLES_NOT_MOVED` (each entry with its reason). `move_history`, the migration of D4 and `health.py` import them. A test compares the three against every base table and continuous aggregate in the database that has a `symbol` column. A plain view such as `data_status` stores no rows and is not part of the comparison.

Rejected: deleting the old data and refetching both companies (minute history for an `_old` symbol may not be served, and the slice plan asks for the stored data to move); keying the bar tables by `instrument_id` (every reader, rollup and the API change).

### D4 — Rollups and coverage are renamed in their stored tables by a database function, not refreshed
Status: decided

A rename in a bar table marks the whole date span of that symbol as changed for every rollup. Refreshing that span would rebuild the minute rollups over most of their history, which is the multi-day job slice 163 ran once. Every rollup row is keyed by bucket and symbol, and the twin has no rows, so renaming the stored rollup rows gives exactly the result a refresh would.

The application role cannot write the rollups' stored tables, and the daily pass has no other credential. A migration therefore creates `rename_symbol_in_rollups(old_symbol, new_symbol, cutoff_day, cutoff_instant)`: a `SECURITY DEFINER` function owned by the migration role, with a fixed `search_path`, `EXECUTE` granted to the application role and revoked from `PUBLIC`. It:

- finds each view's stored table by view name in `timescaledb_information.continuous_aggregates` at call time, so it keeps working when a view is recreated;
- with no cutoff, renames every row of `old_symbol`;
- with a cutoff, renames a minute rollup's row when its bucket starts before `cutoff_instant` (these buckets are at most four hours, and no session crosses `cutoff_instant`, so none holds both companies), and renames a row of the three daily rollups or the two coverage views when its bucket ends on or before the cutoff;
- refuses, by raising, if `new_symbol` already has a row in any of the tables, or if a view in its list does not exist;
- returns one row per view: rows renamed, and the bucket that contains the cutoff if `old_symbol` has a row in it.

The bucket that contains the cutoff is not renamed. In a split a week, month, quarter or coverage week can hold both companies' bars (NINE: the old company ends 2026-01-30, the new one starts 2026-03-31, same quarter). Only a refresh of that bucket separates them.

`move_history` writes each such bucket to a new table, `rollup_refresh_pending` (`view_name`, `bucket_start`, `bucket_end`, `old_symbol`, `new_symbol`, `recorded_at`), in the move's transaction, when rows moved to `T` fall inside it. A row is deleted when the view has a row for `new_symbol` at `bucket_start`, which is true exactly when the bucket has been refreshed. One function applies that rule; each update run and `caggs refresh --pending` call it.

Two things refresh a pending bucket:

- The view's own refresh policy, when the bucket is inside its window (21 days for the weekly rollup, 120 for monthly, 270 for quarterly, 365 for coverage). A reuse EODHD records as it happens has a recent cutoff and clears this way.
- `mt data caggs refresh --pending`, a new option, for a bucket older than the window. It needs the maintenance credential like the rest of `caggs refresh`: it refreshes each row's view over `bucket_start`..`bucket_end`, then applies the delete rule. The cutover script runs it for the backlog's 12 splits. In daily operation the health check (D9) fails on a row older than 24 hours and names this command.

Renames leave nothing pending: every row is renamed, and the renamed coverage rows are exact. After the first run the cutover still applies the architecture's standing rule for a restatement older than the coverage window: `rebuild-coverage --verify` for each family and, on exit 1, `repair-coverage`. In daily operation the hourly coverage-parity health check (slice 175) is that verification.

Rejected: granting the application role `UPDATE` on the stored tables (they are replaced when a view is recreated, and the grant would silently lapse); giving the daily pass the maintenance credential (it undoes the separation slice 913 made).

### D5 — Add, mark, and never delete
Status: decided

After the moves, the diff is recomputed and applied by `InstrumentRegistry.apply_symbol_list_changes`. The diff matches an EODHD code to a row by `symbol`. Every `UPDATE` is keyed by `instrument_id`, and an `INSERT` is issued only for a code with no row, so an existing row whose `canonical_id` is not `{symbol}.US` cannot gain a second row.

- **Insert** every code in EODHD's filtered lists that has no row, with the column values `build_upsert_rows` gives a new row: venue `US`, canonical id `{symbol}.US` (symbol and canonical id `{code}.INDX` for an index), and the EODHD name, type, exchange and delisted flag.
- **Mark delisted** every row that is active here and not in EODHD's active list: `delisted_at_eodhd = true`. The flag means EODHD no longer lists the symbol as active, and the API and the named lists read it.
  - In EODHD's delisted list: `delisted_date` stays NULL, and the daily pass makes its final fetch and sets the date.
  - In neither list: EODHD would return nothing, so the update sets `delisted_date` to the row's last stored daily bar, which is the architecture's definition of the column.
  - No stored daily bar: `delisted_date` stays NULL and the row stays in the daily work list, as an active row with no bars does today.
- **Mark active** every row that is delisted here and in EODHD's active list: `delisted_at_eodhd = false`, `delisted_date = NULL`. The daily pass then fetches it again.
- **Refresh** `name`, `eodhd_type` and `eodhd_exchange` on rows where EODHD's value differs. `venue`, `canonical_id` and `trading_calendar_id` are never changed here.
- A run that finds no difference issues no `UPDATE` or `INSERT` on `instruments`. `updated_at` changes only on rows that changed.

The daily pass's final fetch changes in one respect: when EODHD returns no bars for a delisted row, `_update_delisted_date_if_needed` sets `delisted_date` to the last stored daily bar instead of leaving it NULL. Both call sites in `daily.py` call it only when bars came back (`if sym_bars:` and `if bars:`), and the function returns early on an empty list; all three change. The date is written before `update_data_gaps` runs in the same transaction, because the gap computation clamps to `delisted_date` only when it is already set. `instruments populate-delisted-dates` stays as it is; it writes the same value by the same definition.

### D6 — A collapsed list refuses the whole run
Status: decided

Marking is driven by absence, so a truncated response from EODHD would mark thousands of rows delisted. Before any write, the run compares the number of rows it would mark delisted with the number of active rows here. Above `SYMBOL_LIST_MAX_DELIST_FRACTION` (0.20, in `constants.py`) it writes nothing and closes as `FAILED` with both numbers in `detail`. The backlog run marks 1,171 of 13,092 (9%). The guard does not apply when there are no active rows.

### D7 — `instruments update` replaces `instruments rebuild`
Status: decided

- `mt data instruments update` runs the same function the daily pass calls, without the first-run condition of D1. `--dry-run` fetches the lists and the comparison bars, prints the report, and writes nothing, including no `pass_runs` row.
- `mt data instruments rebuild` keeps only `--only-finnhub`. Without that flag it exits non-zero with a message naming `instruments update`. `--only-names`, `--skip-finnhub`, the upsert that matched by ticker and the orphan delete are deleted from the code.
- On an empty `instruments` table `update` inserts the whole universe. The clean-start sequence in the README becomes: install, `mt data migrate apply`, `mt data instruments update`, then the daily pass. Before the update, `mt data health` shows `symbol list` FAIL with "no complete run", and the daily pass does not touch the list (D1).
- README, `.env_sample` and the three messages in `data.py` that tell the operator to run `rebuild` are changed to `update`.
- `scripts/cutover_0244_symbol_names.py` runs `rebuild --only-names`. Its work is now done by every update, so the script is deleted, and the release skill's pointer to it as the cutover pattern changes to this slice's cutover script.

Tests removed with the code: the `rebuild_orchestrator` integration tests, `test/integration/test_instrument_names_refresh.py`, and the `upsert_eodhd_universe` and `update_names` cases of `test_instrument_registry_integration.py`. `test/integration/api_server/test_symbols_search.py` seeds its rows through the new writer. `test/unit/universe/test_universe_upsert_rows.py` stays.

### D8 — The backfill uses the existing passes and their quota handling
Status: decided

No backfill code is added.

- **Daily.** The daily pass fetches full history, at 1 credit per symbol, for every row it has not fetched. The first run leaves about 1,500 such rows (backlog table), far inside the daily allowance of 100,000.
- **Minute.** The minute pass uses the same selector as the daily pass, so it also selects a delisted row until the daily pass has set its `delisted_date`. A new symbol's history starts at its `first_data_date`, which the daily pass sets. The backfill of the 927 new active symbols is bounded by 335 credits per symbol with full history, and takes several firings; nothing limits it by date.
- **Order within the quota day.** Each process keeps its own quota bucket, and the minute backfill is designed to use whatever allowance is left. Daily work is served first by the timers: EODHD's allowance resets at 00:00 UTC, the daily pass fires at 00:35 and 12:35, and the minute pass at 13:05. This slice changes none of that.

### D9 — The health check fails on a stale list, a pending ticker, or an unrefreshed bucket
Status: decided

`mt data health` gains a `symbol list` check. It fails when any of these holds:

- the newest `symbols` run with outcome `COMPLETE` (`latest_with_outcome`) ended more than `HEALTH_SYMBOL_LIST_STALE_AFTER` (36 hours: a day and a half, so one missed daily firing) ago, or there is none;
- the newest ended `symbols` run (`latest_ended`) is `INCOMPLETE`, which means it left a ticker pending; the detail line names the tickers;
- `rollup_refresh_pending` has a row older than `HEALTH_ROLLUP_REFRESH_PENDING_AFTER` (24 hours); the detail line names `mt data caggs refresh --pending`.

Otherwise the detail line gives the time of the last complete run and its counts.

### Patterns and Conventions

- The `_old` suffix pattern is one compiled expression in `symbol_list_diff.py`, used for detection only. Nothing else in the code treats `_old` symbols differently from any other delisted symbol.
- Step outcomes are counted, never dropped: every ticker with a new twin is moved, refused or pending, or else each of its twins is counted as not the holder; the report prints all four.

## Implementation Details

### API Contracts

No route or parameter changes. The `pass` enum in the operations and overview responses gains `symbols`. `docs/api/agents.md` gains one paragraph: a ticker names the company trading under it now; an earlier holder of the same ticker is the symbol with an `_old`, `_old1`, … suffix, delisted, with its full history.

Existing gates that must be updated with the change:

- `docs/api/openapi.json`, regenerated with `scripts/dump_openapi.py`.
- The pass-kind lists in `docs/api/reference.md` and `docs/api/agents.md` that the docs gate compares with `PassKind`.
- `test_pass_tokens_equal_pass_kind` (`test/unit/api_server/test_openapi_operations_schema.py`).
- The last-migration pin in `test/unit/test_schema_migrations.py`.
- `test/load/test_922_overview_nfr.py`, which needs a seeded `symbols` run.

CLI:

```
mt data instruments update [--dry-run]
mt data caggs refresh --pending
```

Report (also the `--dry-run` output). The layout is the contract. The last line is stored in `pass_runs.detail`, followed by the refused and pending tickers when there are any:

```
Symbol list update (dry run — nothing written)
  EODHD: 12,856 active, 19,518 delisted
  Reused tickers separated:   135   (123 renamed, 12 split at the old company's last bar)
    ANT  -> ANT_old    2002-03-12..2006-06-08   1,070 daily bars, 0 minute bars
    ...
  Rollup buckets awaiting refresh: n
    NINE  daily_quarterly_ohlcv  2026-01-01..2026-04-01
    ...
  Reused tickers refused:       4
    CTX  2 candidates: CTX_old1, CTX_old2
    DCM  delisted here, bars after DCM_old's last bar
    ...
  Reused tickers pending:       0
  New twins not the holder:    36
  Added:                    1,062   (927 active, 135 delisted)
  Marked delisted:          1,171
  Marked active again:          6
  Name/type/exchange changed:   n
added=1062 delisted=1171 relisted=6 moved=135 refused=4 pending=0
```

### Database / Storage Schema

Three migrations, next ids in the minute track:

1. Re-render the `pass_runs.pass` CHECK constraint from `PassKind`, which now includes `symbols`. The same pattern as the migration that added `tick`.
2. Create `rename_symbol_in_rollups` (D4) with its grant. Its view list is rendered from `SYMBOL_KEYED_ROLLUP_VIEWS`.
3. Create `rollup_refresh_pending` (D4). It is added to the write tables enumerated in `scripts/provision_roles.sql` and to the privilege test that mirrors that list.

## Integration Points

### Provides to Other Slices

- `instruments` that tracks EODHD daily. Issue #41 (listing and delisting dates in the API) and issue #52 can rely on new listings and delistings being present.

### Consumes from Other Slices

- The daily pass (145) for all history fetches. If it is not running, new rows exist with no bars; the existing `daily data` health check covers that.
- The pass-run records and overview (922) for visibility.

## Success Criteria

### Functional Requirements

- After the first production run, `/api/v1/symbols/ANT` returns Anthropic, active. After the following daily pass, `/api/v1/bars` for ANT has no bar before 2026-11-18 (EODHD's IPO pricing bar, flat with zero volume) and first trades on 2026-11-19.
- `/api/v1/symbols/ANT_old` returns Anteon International, inactive, and its daily bars run 2002-03-12 to 2006-06-08 with the same values stored under ANT before the run.
- A code added to EODHD's active list has a row after the next daily firing and daily bars after that firing's pass, with no manual step.
- A row whose code leaves EODHD's active list is marked delisted by the next run, reads `active: false` in the API, and is never deleted.
- A second run with no upstream change inserts and updates no `instruments` row and moves nothing.
- `mt data health` shows `symbol list` FAIL in each of the three cases of D9 and OK otherwise.
- `mt data instruments rebuild` without `--only-finnhub` exits non-zero and changes nothing.
- No code path issues `DELETE` on `instruments`, and its row count never decreases across a run.

### Technical Requirements

- `symbol_list_diff` and `is_previous_holder` are pure and unit-tested without a database or network. `find_moves` is tested with EODHD mocked at the HTTP boundary.
- `move_history` is integration-tested on the test cluster, connected as the application role, against compressed chunks of both bar tables and a compressed minute rollup: after a move, each bar table and each of the nine views returns for `T` exactly the rows it returned for `X` before, and none for `X` in the moved span.
- The application role cannot write a rollup's stored table directly; the test asserts the refusal.
- The table-inventory test of D3 passes.
- A fixture built from real EODHD list rows (ANT and ANT_old, CTX with both twins, NINE with three twins, MRIN with none) drives the diff tests.
- Existing runner tests pass unchanged: without the new argument the runner calls nothing.
- Format, lint, typecheck and the touched tiers pass. New files stay near 300 lines.

### Integration Requirements

- The daily pass after an update fetches the new rows without change to its selection.
- The operator overview lists the `symbols` pass with its last run and next firing.

### Verification Walkthrough

The first production run is `scripts/cutover_176_symbol_list.py`, on the pattern of the other cutover scripts (check-then-act, holds the acquisition timers and releases them in a `finally`, writes a report). The agent runs it as the release's deploy step, from the operator checkout at the release tag:

```
uv run python scripts/cutover_176_symbol_list.py vX.Y.Z
```

It prints one `step:` line per step and ends `report written to project-documents/user/notes/<date>-<time>-176-cutover.md — PASS`; exit 0 only when every step passed. It stops at the first step that fails, naming it. It is safe to re-run from the start.

1. **install** — installs the release and applies migrations 070-072 (`070_rename_symbol_in_rollups`, `071_rollup_refresh_pending`, `072_pass_kind_symbols`). Expect `minute track at 072_pass_kind_symbols`. The daily pass does not update the list yet (D1).
2. **dry run** — `sudo mt-run data instruments update --dry-run`. Expect the guard not to refuse (no `FAILED:` line), `Reused tickers pending: 0`, a line `ANT  -> ANT_old  2002-03-12..2006-06-08 ...`, and `Reused tickers separated:` between 120 and 150 (135 measured on 2026-12-14). When `pass_runs` already holds a `symbols` run that ended `COMPLETE` or `INCOMPLETE`, an earlier apply wrote changes, so only the guard and pending checks apply.
3. **apply** — `sudo mt-run data instruments update`. Expect its closing counts line (`added=… delisted=… relisted=… moved=… refused=… pending=0`) to equal the dry run's.
4. **pending** — `mt data caggs refresh --pending`, then `rollup_refresh_pending` is empty.
5. **parity** — `mt data caggs verify` (on exit 2 `caggs repair`, then `verify` again), then `mt data caggs rebuild-coverage --family F --verify` for `daily` and `minute` (on exit 1 `repair-coverage --family F`, then `--verify` again). Expect exit 0 from each.
6. **api** — `/api/v1/symbols/ANT` is `Anthropic`, `active: true`; `/api/v1/symbols/ANT_old` is `Anteon International Corp`, `active: false`; `/api/v1/bars/ANT_old?granularity=1d&start=2002-01-01&adjusted=false` runs 2002-03-12 to 2006-06-08; at `1w`, `1mo` and `1q` the bar count and each bucket's volume equal the `1d` bars grouped into the same buckets.
7. **again** — a second `sudo mt-run data instruments update` prints a counts line `added=0 delisted=0 relisted=0 moved=0 refused=N pending=0`.
8. **daily** — fires `mt-daily-pass.service`, then `/api/v1/bars/ANT?granularity=1d&start=2002-01-01&adjusted=false` has no bar before 2026-11-18 (EODHD's zero-volume IPO pricing bar) and first trades on 2026-11-19.
9. **health** — `sudo mt-run data health --json` has a check named `symbol list` with `ok: true`.

Checks outside the script:

```
sudo mt-run data instruments rebuild
```

10. The old command is gone. Expect exit 2 and `` `instruments rebuild` no longer rebuilds from EODHD and changed nothing; run `mt data instruments update`. `` (run on the dev checkout during implementation: exit 2, that message).
11. On the test cluster, the stale case: with the newest `symbols` run dated two days ago, `mt data health` shows `symbol list` FAIL. Covered by `test/unit/cli/commands/test_health_symbol_list.py` and `test/integration/data/test_symbol_list_cli.py`.

Caveats found during implementation:

- Steps 1-9 run against production only in the release's deploy step, which Phase 6 does not run. Their logic is pinned by `test/unit/test_cutover_176.py` (every pass and fail, with the host calls mocked, and the report layout taken from `render_report`) and the update's behaviour by the integration tests of tasks 3-13 on throwaway databases.
- The cutover reads the guard, pending and counts from the printed report, so a change to `render_report`'s layout must change `scripts/cutover_176_checks.py` with it (`test_parse_update_report_reads_the_real_report_layout` fails first).
- The separated count is a window (120-150), not an exact number: EODHD records new reuses.

### Test Cases

- Ticker delisted here, active at EODHD, one matching twin, no bars after the twin's last bar: row renamed; a new active row is inserted for the ticker.
- Ticker delisted here with stored bars after the matching twin's last bar (DCM): refused; nothing moves; the ticker is not marked active; the dry run counts it.
- Ticker active here, matching twin, no bars after the twin's last bar: row renamed to `T` with `delisted_at_eodhd` true, `delisted_date` NULL and `X`'s `acquisition_state`; a new active row is inserted for the ticker.
- Company renamed at EODHD (old code leaves the active list, new code appears, no `_old` twin): the new code is inserted; the old row is marked delisted and keeps its bars; nothing moves.
- Ticker active here and at EODHD, matching twin ends before our newest bars: bars through the twin's last date move; the ticker keeps the rest; the twin's row is inserted in the move's transaction.
- Ticker active here, in neither EODHD list, matching twin, `/eod/X` returns 200 with an empty list, or 404: row renamed; no new row for the ticker.
- Ticker absent from EODHD's active list, matching twin, but `/eod/X` returns the stored bar on `p`: no move.
- Two new twins both match (CTX): nothing moves; the ticker is reported as refused; its twins are not inserted, and the next run examines and reports it again.
- `/eod/T` returns 500: the ticker is pending.
- Three new twins, only the newest matches (NINE): only that one receives data.
- Twin matches and EODHD still serves the same close under the ticker (INHD): no move.
- Twin already has a row here: it is not a candidate.
- Ticker with a row and no stored daily bars: no move, no EODHD comparison call.
- Stored close 12.3400 against EODHD 12.34: equal.
- EODHD error on a twin's comparison call: the ticker is pending; neither it nor its twins are inserted or marked; the run closes `INCOMPLETE`; the twin is still new on the next run.
- Quota error during the checks: every ticker not yet decided is pending; step 2 still runs for the rest.
- One of the four locks is held by another connection: the move rolls back, the ticker is pending, and the next run moves it.
- `move_history` with the single-lock assertion enabled: no `AssertionError`.
- A move raises a unique violation in a bar table: the whole move rolls back, the ticker is pending, and other tickers still move.
- Daily bar stored at 00:00 UTC on the cutoff date, session time zone America/Denver: the bar moves. The daily bar of the next day stays.
- Minute bar at 16:00 UTC on the cutoff day: moves. Post-market minute bar at 00:30 UTC the next day, in winter: moves.
- A 4-hour bucket on the cutoff day: moves whole.
- Rename: `T` has the `acquisition_state` and `data_gaps` rows `X` had; `X` has none.
- Split: a `data_gaps` row ending before the cutoff moves; a row lying between the cutoff and `X`'s new `first_data_date` is deleted; a row spanning that date starts at it afterwards.
- A move statement reaches the statement timeout: the move rolls back and the ticker is pending.
- The daily pass's budget runs out during the checks: the remaining tickers are pending, step 2 runs, and the daily cycle starts.
- Split where the cutoff and the new company's first bar fall in the same quarter: that quarterly row is left under the ticker and written to `rollup_refresh_pending`; after a refresh of the bucket each symbol's row holds only its own bars and the pending row is deleted.
- `rename_symbol_in_rollups` called when the new symbol already has rollup rows: raises, and the whole move rolls back.
- A rollup view dropped and recreated before the move: the function finds the new stored table.
- Process killed right after a split commits: the next run finds `T` with a row, does not examine it, and moves nothing more.
- The run lock and a move: the connection that runs the move holds no advisory lock before the move's first lock.
- Second update started while one holds the run lock: the CLI exits 2; the daily pass skips the update and runs its cycle.
- No `COMPLETE` `symbols` run exists: the daily pass's hook writes nothing and opens no run.
- Runner scoped by `--symbols`: the update is not called.
- The update raises an unexpected exception: the run closes `FAILED` and the daily cycle still runs.
- Delisted here, active at EODHD, no twin: marked active, `delisted_date` cleared.
- Active here, in EODHD's delisted list: flag set, `delisted_date` NULL until the daily pass's final fetch.
- Active here, in neither EODHD list, has bars: flag set, `delisted_date` equal to the last stored bar; API `active` is false and a named list excludes it.
- Active here, in neither EODHD list, no bars: flag set, `delisted_date` NULL.
- Final daily fetch of a delisted row returns no bars and the row has stored bars, at each of the two call sites: `delisted_date` is the last stored bar, and no gap row after it is stored.
- Firing constants: both daily firings precede the minute firing within the UTC day.
- Existing row with canonical id `X.NYSE` and EODHD code `X`: refreshed in place; no second row.
- `rebuild --only-finnhub` on a row Finnhub places on a non-US exchange: the row is still there.
- EODHD active list missing a quarter of our active rows: run refuses, writes nothing, outcome `FAILED`; the daily cycle still runs.
- Empty `instruments` table: the whole universe is inserted; the guard does not fire.
- EODHD list call returns 403: run closes `PROVIDER_UNAVAILABLE`; the daily cycle still runs.
- Newest `symbols` run is `PROVIDER_UNAVAILABLE` and the last `COMPLETE` one is two days old: health FAIL.
- `rollup_refresh_pending` row two days old: health FAIL naming `caggs refresh --pending`.
- `instruments update --dry-run` with no quota bucket set by the caller: the comparison calls succeed.
- `--dry-run`: no row changes anywhere, no `pass_runs` row.
- Index code from the INDX list: inserted with symbol and canonical id `{code}.INDX`.

## Risk Assessment

### Technical Risks

- **Direct writes to the rollups' stored tables.** TimescaleDB treats these tables as internal. This slice is the first code here to write them, four of them are compressed, and the write happens inside a `SECURITY DEFINER` function. None of that has been run here yet. The `move_history` integration test of the Technical Requirements is therefore the first implementation task; if TimescaleDB refuses the write for any view, D4 is revised before other work builds on it.
