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
projectState: 'State when this file starts, on the slice branch: files 1 to 3 are
  done. Bars, indexes and the symbol list no longer come from EODHD. EODHD still gives
  splits, dividends and the history of a new stock. The minute migration track ends
  at 083.

  '
dateCreated: 20261231
dateUpdated: 20261231
status: not_started
revision_number: 5
---

# Tasks: Replace EODHD (4 of 5: splits, dividends, history and the switch)

## Context Summary

- Part 4 of slice 195, the second half of stage 4. After it no nightly step needs EODHD.
- Decisions implemented: D8 (splits and dividends by date, prices decide), D9 (the switch checks its own evidence), the last part of D2 (new stocks from Alpaca), and the stage 4 column of "What Is Deleted, and When".
- The conventions and the rule for existing tests in file 1 apply here.
- Next: file 5, the removal.

**What file 3 has built and deleted when this file starts.** Stage 4 has two task files. File 3 (Tasks 29 to 35) is its first half and builds all of D7, the symbol list and the identity of a company. So nothing of D7 is a task here, and code on `main` that still reads EODHD's list is gone from the slice branch.

| Done in file 3 | Task |
|---|---|
| `data/base/exchange_codes.py`; `move_history.py`, `rebuild.py`, `migrations/index_symbols.py` and `test/quote_support/seed.py` import from it, no longer from `data/eodhd_ticker.py` | 30 |
| Migration 083: `instruments.figi` and `instruments.cik`; both are written | 30 |
| In `api/polygon.py`: the reader that follows page links, `to_polygon_symbol`. `data/universe/polygon_symbols.py`: `fetch_active`, `fetch_ended` | 31 |
| `MoveKind.TICKER_CHANGE` and `MERGE`; `data/universe/ticker_changes.py`; the moves; `merge_history.py` | 32a to 33b |
| `run_symbol_list_update` takes Polygon's source on a session its caller holds; the daily pass and `mt data instruments update` use it, and the command asks for Polygon's key, not through `_validate_credentials` | 34a to 34b-2 |
| Deleted with their tests: `eodhd_symbol_list_client.py`, `reused_tickers.py`, `populate_delisted_dates.py` with its command, `fetch_v1_universe`, `filter_v1_universe` | 34d |

What still imports `data/eodhd_ticker.py` when this file starts: `daemon/daily.py` (until Task 40) and the two `providers/eodhd.py`, which go with it in Task 43. What still calls `_validate_credentials`: `ca update` (until Task 41d) and `refresh-sp500` (file 5).

**Decided during the breakdown** (the design is updated to match)

- *A read by date judges only the days it covers.* Today's rules get a symbol's full history and may remove a stored split that is missing from it. With 30 days, only stored rows with an ex-date in that window can count as missing.
- *Which dividend rows may be overwritten:* those from `eodhd` and `polygon`. Rows from `alpaca` and `rescaled` were corrected by us and stay.
- *Currency rates* are read only for the ex-dates that have a dividend in another currency not stored yet. A later correction comes with `mt data ca update --symbol`.
- *What the switch compares.* The mornings show how the providers differ from day to day. Stored history is compared separately, from 2016-01-04, when Alpaca's prices begin. Where Alpaca has no answer, the stored row stays and is listed.
- *A morning is complete* when its folder has all seven answer files and each opens: `alpaca_all`, `eodhd_dividends`, `eodhd_splits`, `eodhd_symbols`, `polygon_dividends`, `polygon_splits` and `polygon_symbols`, each `.json.gz`.
- *When the spin-offs last answered* is the row `__spin_offs__` in `acquisition_state`, granularity `spin_offs`, provider `alpaca`. They are read right after splits and dividends, over the same window, when that row has no answer from today (UTC).
- *A converted dividend that is off* by more than `FOREIGN_DIVIDEND_AGREES` from EODHD's is a difference like any other and needs a cause. No switch leaves such rows out.
- *Alpaca's answer* on a split or a dividend is its event in `/v1/corporate-actions`, which reaches back to 2016 (checked on 2026-12-31). An event it does not list counts as no answer, since a gap in its list proves nothing. So no stored row goes by majority alone.
- *Two sources agree* on a split when ex-date and ratio are the same, the ratio within 0.1% (`SPLIT_RATIO_AGREES`). On a dividend when the ex-date is the same and the day's sum is within `DIVIDEND_AGREES` (0.5%, as in the daily comparison), or `FOREIGN_DIVIDEND_AGREES` (1%) if it was converted.
- *A dividend without a rate* is not stored in a wrong currency. It is reported as refused, and the nightly read asks for the rate again while the ex-date is in the window. The other actions of that read are stored. A row stored earlier stays.
- *Refused actions* go into the daily pass's row in `pass_runs`: a pass that read splits and dividends, or spin-offs, adds one line to `detail`, `corporate actions: {n} refused` with symbol, ex-date and reason of the first ten, also when n is 0. A pass that read neither adds none. The health row takes the lines of all daily passes of the newest UTC day that has one, so a second read that day, of the spin-offs alone, does not hide the first. One module, `data/adjustment/refused_actions.py`, writes and reads that line, as `symbol_list_report.py` does for its own.
- *Which company an action belongs to.* Polygon and Alpaca file it under a ticker, without a FIGI. It goes to the company that held the ticker on the ex-date, by the first of these that applies: the `X_old…` row whose `delisted_date` is on or after that day, the earliest if there are several; the ended listing of the ticker that ends after that day, if its FIGI is that of a row of ours (NXTC leads to AVRX); the ticker's present row; if we have none, the row with the FIGI of the ticker's newest ended listing. The last one is needed when a ticker changes on the ex-date itself: Alpaca files the spin-off of MSGK under MSGS, whose last session was the day before.
- *Alpaca refuses at the cutover.* That is no answer, as for an event it does not list: the stored rows stay and are listed with that reason. The switch goes on, because nothing wrong is written.
- *Causes are looked up for the mornings saved so far.* The cutover checks again in Phase 7, and the agent running it adds the causes of new differences. No task here waits for the tenth morning.

## Tasks

### Task 36: Real answers of splits, dividends and spin-offs (effort 1)

- [ ] **Add the subcommand `actions` to `scripts/cut_195_fixtures.py`**, from the saved folders in `/data/provider-compare`
  - [ ] Polygon: a forward and a reverse split; two dividends of one symbol on one ex-date; dividends in CAD and JPY, all from the folder `history-2026-10-01-2026-12-29`. The saved files hold the pages joined, so three linked pages are read once from Polygon with a small page limit.
  - [ ] Alpaca, into `test/fixtures/alpaca_actions/`: a reverse split and two cash dividends from `2026-12-31/alpaca_all.json.gz`, and a forward split from `history-2026-10-01-2026-12-29/alpaca_actions.json.gz`. Spin-offs of CTVA, MSGK (filed under `MSGS`), ENVX and IP, one that names the parent as the new security (`SGLY`), and one whose new security has no ticker (`950CVR019`). They are in `alpaca_other.json.gz` of the folder `history-2026-10-01-2026-12-29`, the last one in `2026-12-31/alpaca_all.json.gz`.
  - [ ] The daily bars around each spin-off, of parent and new security, and the currency rates of the needed sessions.
- [ ] **Write `test/fixtures/alpaca_actions/README.md`** and extend `test/fixtures/polygon/README.md`
- [ ] **Success criteria**
  - [ ] Each saved file parses, and the named cases are in it: both currencies, the three linked pages, the `950CVR019` event.

**Commit**: `test: add real splits, dividends and spin-offs`

### Task 37: Reading splits and dividends from Polygon (effort 2)

- [ ] **Write `data/adjustment/providers/polygon.py`** (D8): by ex-date window, and the full history of one symbol, as `Split` and `Dividend` of `k_factor.py`
  - [ ] Dividends of one ex-date are added up after conversion. The rate is that of the session before the ex-date.
  - [ ] The caller says which dividends are stored. Rates are read only for the sessions of the others.
  - [ ] Only symbols we have are returned, each action under the company that held the ticker, by the rule in the Context Summary. That rule is a function of its own. It takes the actions as filed, our rows (symbol, FIGI, `delisted_date`) and ended listings, and reads nothing itself. The nightly read and `ca update` pass it the first page of `fetch_ended` (Task 31), one call; the cutover passes the whole list.
  - [ ] One symbol's history is asked for by `to_polygon_symbol` (Task 31).
- [ ] **Test it**
  - [ ] Two dividends on one ex-date: one row with the sum.
  - [ ] A dividend in another currency is converted at the rate of the session before. A currency Polygon has no rate for: that dividend is returned as refused, the others as read. The next read asks for the rate again.
  - [ ] All dividends in another currency are stored already: no rate is asked for.
  - [ ] The third page of a dividend read fails: the reader raises and returns nothing.
  - [ ] A split filed under the old ticker after a change is stored under the new one.
  - [ ] A ticker that changed on the ex-date: an action filed under MSGS on 2026-10-27 goes to MSGK.
  - [ ] A reused ticker: a split from before the old holder's `delisted_date` goes to `X_old`, one after it to `X`.

### Task 38: Storing them (effort 3)

- [ ] **Keep `store_split_history` and `store_dividend_history` as the one place of the storing rules** for one symbol, and change what they take
  - [ ] The source to write, and an optional first day. With it, only stored rows from that day on are judged; without it, all, as today.
  - [ ] The stamp of the monthly turn moves out to `refresh_splits` and `refresh_dividends`, which call function and stamp in one transaction and pass `eodhd`. So nothing that stays depends on the rounds `SPLITS` and `DIVIDENDS`; `_SOURCE` in `dividend_refresh.py`, which reads one at import, goes.
  - [ ] Splits are written and removed only through `split_store` (Task 7). The rules on contradicting prices stay.
- [ ] **Add `store_split_window` and `store_dividend_window`** to the two modules: they go over the symbols with an action or a stored row in the window and call the function above for each, with source `polygon`. A full history of one symbol calls it directly
  - [ ] `refresh_splits`, `refresh_dividends` and the runner's `_refresh_histories` keep reading EODHD until Task 41a, so that the pass works in between.
  - [ ] One constant names the dividend sources that may be replaced: `eodhd` and `polygon`. The upsert sets `source` as well; today it keeps the old word. `store_dividend_history` uses the constant too, where it now counts every row not from `eodhd` as corrected by us: until Task 41c it meets rows that say `polygon`.
  - [ ] Both reads finish before the first write.
- [ ] **Update the existing tests**: the calls of both functions in `test_split_refresh.py` and `test_price_check.py` pass a source
- [ ] **Test it** (integration)
  - [ ] A split in the window that prices contradict is refused and counted. A stored one the window lacks goes only if prices contradict it or it moved.
  - [ ] A stored split from before the window is not touched, also when the window lacks it.
  - [ ] A dividend row from `alpaca` or `rescaled` stays. One from `eodhd` is replaced and then says `polygon`. One from `polygon` is replaced again.
  - [ ] A dividend read fails on its third page: nothing of the window is stored.
  - [ ] Through `store_split_window`, one window after the other: a split is added, read again, comes with another ratio, and is missing while prices contradict it. The volumes end as they began. (Task 7 tests the same order on `split_store` alone.)
  - [ ] A split of the window rescales the older volume. The same window stored twice changes nothing, volumes included.

**Commit**: `feat: store splits and dividends by ex-date window`

### Task 39: Spin-offs (effort 3)

- [ ] **Take the connection to Alpaca out of `TradedBarsClient`** into `api/alpaca_data.py`: headers, retry policy and the walk over the pages. A caller gives the address, the parameters and what reads a page. `TradedBarsClient` uses it, keeps its parameters `policy` and `transport` and behaves as before; its tests stay as they are.
- [ ] **Write `data/adjustment/providers/spin_offs.py`** (D8): read Alpaca's `/v1/corporate-actions` for the window, and turn each event into a split with source `alpaca`
  - [ ] It reads through `api/alpaca_data.py`.
  - [ ] The ratio is C / (C − r × O): C the parent's close of the session before, O the new security's first open, r the shares handed out per share held, `new_rate` / `source_rate`.
  - [ ] Both prices come from `TradedBarsClient.fetch`. The splits are written through `split_store`, whose caller names the source, here `alpaca`: `Split` itself has none.
  - [ ] The event goes to the company that held the parent's ticker, by the function of Task 37.
  - [ ] An event is returned as refused, with its reason, and not stored: when its new security has no ticker or no price or is the parent itself (`SGLY` to `SGLY`), when its value is the parent's close or more, and when the stored prices contradict the ratio (`split_evidence.py`).
- [ ] **Read Alpaca's splits and dividends too**, from the same address, for some symbols and a window, as `Split` and `Dividend`: `forward_splits` and `reverse_splits` (`new_rate` to `old_rate`), `cash_dividends` (`rate`), those of one ex-date added up. Only the cutover uses it (Tasks 44a to 45c)
- [ ] **Test it**
  - [ ] A forward split, a reverse split and two dividends on one ex-date come out as Polygon's would. A refusal raises the client's error.
  - [ ] CTVA, MSGK (filed under MSGS), ENVX and IP: each ratio is one the stored prices do not contradict (`split_evidence.py`).
  - [ ] IP hands out 0.359357 and ENVX 0.25 of a share: r is in the ratio. One value calculated by hand.
  - [ ] No ticker and no price for the new security; the new security is the parent; a ratio the prices contradict; a refused request; the same event read twice.

**Commit**: `feat: read spin-offs, splits and dividends from Alpaca`

### Task 40: The history of a stock from Alpaca (effort 3)

- [ ] **Read a new stock's history from Alpaca's raw daily bars**, from 2016-01-04 on (D2, "New symbols"), through `TradedBarsClient`
  - [ ] Its full splits and dividends are read from Polygon and stored first, then the bars, volume by D3.
  - [ ] The per-symbol EODHD read in `daemon/daily.py` goes, with its URL, key and HTTP client.
- [ ] **Change `mt data pull 1d`** (Operator commands) to the same reading. `--reset`, `--verify`, the skip of current symbols and the stop after a streak of refusals stay. `--reset` resets only gap rows from 2016-01-04 on: Alpaca cannot answer for earlier ones, and they would stay `UNKNOWN` for good. It runs inside `polygon_session`, for the splits and dividends.
- [ ] **The checks for EODHD's key** in `run_daily_cycle` and `run_daily_refetch` go with the read. In their place both ask for Alpaca's and Polygon's keys. `pull 1d` has no other check.
- [ ] **Test it**
  - [ ] A new symbol that split since 2016: its splits are stored first and its older volume is in today's shares.
  - [ ] A renamed company we never had gets its history from before the rename.
  - [ ] Alpaca has nothing for a symbol: an empty answer, and it is not read again next pass. Alpaca refuses: the stock stays new.
  - [ ] `pull --reset` on a stock with a `PROVIDER_HOLE` row in 2012 and one in 2020: the first is unchanged, the second is asked for again. Bars from before 2016 are unchanged.
- [ ] **Update the existing tests**: `test_data_pull.py`, `test_daily.py`, `test_daily_resume_behavior.py`, `test_daily_completion_flag.py` (D2).

**Commit**: `feat: read the history of a new stock from Alpaca`

### Task 41a: Splits and dividends as a step of the daily pass (effort 3)

Tasks 41a and 41b are one commit: the migration, the move and the state row belong together.

- [ ] **Write migration 084**, the second of stage 4; the first, 083 with `figi` and `cik`, is in Task 30: the state rows of the rounds `splits` and `dividends` deleted, `__bulk_ca__` to `polygon`, the default of `splits.source` and `dividends.source` dropped
- [ ] **Move the step into `run_daily_cycle`** (D8, Data Flow), before the work list is made. The cycle returns early when no stock is left to do, and after a failed read at 00:35 that is the case at 12:35
  - [ ] `ca_update_due` stays the gate, and is asked there; the block at the head of the runner's `_loop` goes. It and `_advance_ca_sentinel` name `'eodhd'` in their SQL; both now use `polygon`, from one constant.
  - [ ] The client is the one `run_daily_cycle` has had since Task 9b.
  - [ ] It reads the ex-dates of the last `CORPORATE_ACTIONS_WINDOW` (30 days, a constant), and stores them with Task 38. The mark advances when both are stored. If it fails, the bars are read all the same, the cycle raises at the end, and the 12:35 firing reads again.
  - [ ] A run limited to some symbols skips it.
  - [ ] The `Runner` loses `run_ca_update`. `make_ca_update_fn` goes with its two uses in `daemon run` (`cli/commands/data.py`).
- [ ] **Take the rounds `splits` and `dividends` out of `health_rounds.py`**, because the migration deletes their state rows. `daily prices` stays.
- [ ] **Test it**
  - [ ] A database that ran before migration 084 and does so again after it: read once per UTC day, not at every firing.
  - [ ] The corporate actions fail at 00:35: the bars are stored, the pass is FAILED. At 12:35 no stock is left to do: the actions are read again all the same. `--stop-when-done` ends both processes.
  - [ ] The order: a ticker change, a split and a bar for the same symbol in one pass give one company with volume in today's shares.
  - [ ] A whole pass without `MT_EODHD_API_KEY`: COMPLETE.
  - [ ] The migration run twice. A split written without a source is refused by the database.
- [ ] **Update the existing tests**: the runner tests of the design's table, `test_runner_ca_update.py`, `test_schema_migrations.py`, and those that insert a split without a source. `test_health_fails_until_every_listed_symbol_is_read` in `test_split_refresh.py` goes with its health row (D8).

### Task 41b: Spin-offs, and what was refused (effort 2)

- [ ] **Read the spin-offs** after splits and dividends, with the state row of the Context Summary as their own gate. Their failure does not touch the mark of the splits
- [ ] **Write `data/adjustment/refused_actions.py`**: one function makes the line of refused actions, one reads it back (Context Summary)
- [ ] **Bring the line into the pass's `detail`**, which is written once, when the row closes
  - [ ] `CycleReport` carries the line, or nothing if the pass read no actions.
  - [ ] When a part of the cycle has failed, `run_daily_cycle` raises `DailyCycleError` at its end. It holds the report and is raised from the first error.
  - [ ] The runner puts the line on a line of its own after what it writes today, in both cases: after the text of `_daily_detail`, and after the failed steps. For a `DailyCycleError` the step's text names the type of the first error (`daily cycle: RuntimeError`), as before.
- [ ] **Test it**
  - [ ] Alpaca refuses the corporate actions: splits and dividends are stored, the day's mark advances, and only the spin-offs are open. They are read again at 12:35, the splits are not.
  - [ ] A refused split and a spin-off without a price are in `detail` when the pass is COMPLETE, when the bars fail in the same cycle, and when only the price check fails. In each case the text about the pass is there too. A read without a refusal says 0. A pass that read nothing has no such line. What the module writes it reads back.

**Commit**: `feat: read corporate actions within the daily pass`

### Task 41c: The rounds through all symbols go (effort 2)

- [ ] **Delete what Tasks 41a and 41b replaced**: `_refresh_histories`, and the rounds `SPLITS` and `DIVIDENDS` in `refresh_queue.py`. `DAILY_PRICES` stays, and `PRICE_CHECK_SYMBOLS_PER_DAY` gets its own number, 1,200 as now.
- [ ] **Take EODHD out of `split_refresh.py` and `dividend_refresh.py`**
  - [ ] `refresh_splits`, `refresh_dividends`, `read_changed_symbols` and both `_fetch_history` go, with their entries in `__all__`, the field `failed` of both reports, and the imports of `eodhd_get`, `CallType`, `providers.bulk_ca`, `providers.eodhd`, `refresh_queue` and the `*_REFRESH_*` constants. The constants go too.
  - [ ] `store_split_history`, `store_dividend_history` and the two window functions stay. The module docstrings describe them, and Polygon as the source.
- [ ] **Remove `max_credits`** from the runner's configuration, with `_max_credits_exhausted` and its call in the loop, with `mt data daemon run --max-credits` and its README line
- [ ] **Update the existing tests** (D8)
  - [ ] `test_runner_histories.py`: the cases of `_refresh_histories` go.
  - [ ] `test_split_refresh.py` imports `SPLITS`. The cases about whose turn it is, about EODHD's daily lists and about a spent quota go. Those about which split is stored, refused or removed call the functions of Task 38. The dividend cases likewise.
  - [ ] `test_price_check.py` calls the new storing functions and expects rows with source `polygon`; its verdicts on prices stay.
  - [ ] The runner tests that set `max_credits` leave it out.
- [ ] **Success criteria**
  - [ ] `rg "_refresh_histories|refresh_splits|refresh_dividends|read_changed_symbols|make_ca_update_fn|max.credits|(SPLIT|DIVIDEND)_REFRESH" src test README.md` finds nothing, and `rg "eodhd_get|adjustment.providers" src/manta_trading/data/adjustment/{split,dividend}_refresh.py` only `providers.polygon`, if anything.

**Commit**: `refactor: delete the monthly rounds of splits and dividends`

### Task 41d: `mt data ca update` (effort 2)

- [ ] **Change the command**: the window from Polygon, set by `--since`; full histories for `--symbol` and `--list`. It runs inside `polygon_session` and shares its reading and storing with the pass. It prints the refused actions
- [ ] **It asks for `MT_POLYGON_API_KEY`**, no longer for EODHD's through `_validate_credentials`. That function has one caller left, `refresh-sp500`, and goes with it in file 5. The two others it has on `main` went in file 3: `instruments update` in Task 34b-2, `populate-delisted-dates` in Task 34d
- [ ] **Delete `adjustment/ingest.py`**, which no caller needs any more: `ingest_corporate_actions`, `IngestResult`, `upsert_splits` and `upsert_dividends`, which writes the source `eodhd` over any row. Their re-exports in `adjustment/__init__.py` go too. `Split` and `Dividend` come from `k_factor.py`
- [ ] **Test it**
  - [ ] The default window, `--since`, `--symbol` and `--list` with two symbols each ask for what they should.
  - [ ] `--symbol` stores a correction to a split from three years ago.
  - [ ] `--symbol` leaves a dividend from `alpaca` or `rescaled` as it is.
  - [ ] With only Polygon's key set it runs; without it, it fails with a message.
- [ ] **Update the existing tests** (D8)
  - [ ] `test_data_ca.py`: every case of `ca update` that fetches or stores is written anew, because all patch `providers.bulk_ca` or `adjustment.ingest`. They patch Polygon's reader (Task 37) and the storing functions (Task 38), and `polygon_session`. These are the classes `TestCaUpdateBulkPath`, `TestCaUpdateSymbolPath` and `TestCaUpdateListPath`. `TestSC6TwoHundredCreditVerification` goes: nothing costs credits.
  - [ ] The cases on help and on `--symbol` with `--list`, and all of `ca show` and `ca list`, stay. The helper `_settings` sets `polygon_api_key` and loses `daily_provider`.
  - [ ] `test_ca_update.py`, which stores AAPL twice, is served from the fixtures.
- [ ] **Correct `README.md`**, whose line on `ca update` counts EODHD credits
- [ ] **Success criteria**
  - [ ] `rg "adjustment.ingest|ingest_corporate_actions|IngestResult|upsert_(splits|dividends)" src test scripts` finds only docstrings in `adjustment/providers/`, which Task 43 deletes or empties.

### Task 42: Health rows for the actions (effort 1)

- [ ] **Add `corporate actions` and `spin-offs`** to `health_daily_sources.py` (Integration Requirements). The first fails after two nights without a complete read, and shows the refused actions, by the rule in the Context Summary; the second after two days without an answer
- [ ] **Test it**
  - [ ] One missed night passes, two fail. Refused actions are in the text and do not fail the row. The 12:35 pass does not hide those of 00:35, neither when it reads nothing nor when it reads the spin-offs alone.
  - [ ] Alpaca refuses for two days: only the `spin-offs` row fails.
  - [ ] The rows `splits` and `dividends` of the rounds are gone.

**Commit**: `feat: read corporate actions on demand and watch them`

### Task 43: Delete the EODHD readers and their settings (effort 2)

- [ ] **Delete by the design's table, stage 4**, what file 3 has not deleted yet (the table at the top; Task 34d took the three modules in `universe/`): `providers/bulk_ca.py`, `providers/eodhd.py`, `providers/_http.py`, `acquisition/daily/provider.py`, `daily/providers/`, `data/eodhd_ticker.py`, whose last importers are in this list, and their tests. `providers/__init__.py` is emptied. The other importers went before: `split_refresh.py` and `dividend_refresh.py` in Task 41c, the runner in 41a, `cli/commands/data.py` and `ingest.py` in 41d. `rg` for the modules confirms that before the first deletion
- [ ] **Remove the settings `MT_DAILY_PROVIDER` and `MT_CORPORATE_ACTIONS_PROVIDER`** by the design's rule: in `config/__init__.py` the fields `daily_provider` and `corporate_actions_provider`, the import of `DailyProviderName`, and an entry with its reason in `REMOVED_SETTINGS`; `SERVICE_ENV_REMOVED_KEYS`, `.env_sample`, `README.md`. `deploy/manta-trading.env.example` holds neither, and nor does the `.env` of the slice's worktree or of the main checkout, so `mt` and the tests go on without a change there
- [ ] **Correct the comment in `data/kalshi/constants.py`** that names `providers/_http.fetch_with_retry`
- [ ] **Update the existing tests**: `test_settings.py`, `test_install_production.py`, and the line that sets `daily_provider` in `test_data_instruments_update.py`
- [ ] **Success criteria**
  - [ ] `rg` for every deleted module (`providers._http`, `bulk_ca` and so on), function, constant and setting over `src`, `test`, `scripts` and `deploy` finds only the two lists of removed settings and their tests.
  - [ ] What still names `eodhd_get`, `QuotaBucket` or the key is on the design's list for stage 5.

**Commit**: `refactor: delete the EODHD readers of the daily pass`

### Task 44a: The evidence for the switch (effort 3)

- [ ] **Write the check in `scripts/cutover_195_corporate_actions.py`** (`--evidence DIR --check`, D9), the comparison in a module of its own beside it
  - [ ] Find the complete mornings.
  - [ ] Compare splits, dividends and symbols of EODHD and Polygon for the symbols we keep.
  - [ ] Give each difference its cause where the data tells it: ticker change, spin-off, rounding, currency, Alpaca's majority.
  - [ ] Write `project-documents/user/notes/195-provider-differences.csv`. A cause filled in by hand survives the next run.
  - [ ] What agrees is defined in the Context Summary. One function decides it here and in Task 45c.
  - [ ] Exit code 0 only with `SWITCH_EVIDENCE_MORNINGS` (10) mornings and no difference without a cause. It prints mornings, differences and those without a cause.
- [ ] **Test it**
  - [ ] With nine mornings saved, `--check` exits non-zero and says nine. A folder with a broken file and the `history-…` folder do not count.
  - [ ] One example of each cause. A cause written by hand is kept. A converted dividend 0.5% off agrees, one 2% off is a difference.

**Commit**: `feat: check the evidence for leaving EODHD`

### Task 44b: The causes of the mornings saved so far (effort 2)

- [ ] **Run the check on them** and look up the differences without a cause
  - [ ] Fill in `cause`. If Polygon is wrong in a way that would reach our data, change the reading and add a test.
  - [ ] Note here how far the converted dividends are off.
- [ ] **Success criteria**
  - [ ] Every difference of the mornings saved when this task began has a cause, and the run counts none without one. The file is committed.

**Commit**: `docs: name the causes of the provider differences`

### Task 45a: The cutover of stage 4, up to the installation (effort 3)

- [ ] **Write Steps 1 to 5 of the script** (Migration Plan; D7, "Pairs that already exist"; D8, "Stored history"). Neither these steps nor `--check` build `Settings`, which refuses a removed setting that is still in the `.env`: database URL and keys are read from the checkout's `.env` as text (`checkout_value` in `cutover_common.py`). Its steps:
  - [ ] Step 1: Refuse unless `--check` passes, `read_history_weeks` is empty and `require_passed("holes")`, the report of stage 3.
  - [ ] Step 2: Hold the timers and open one `polygon_session` for the whole run.
  - [ ] Step 3: Read Polygon's splits and dividends since 2016-01-04 and, for the symbols with a difference from the stored rows, Alpaca's events from `/v1/corporate-actions` (Task 39) into `/data/backup/195-corporate-actions-{stamp}/answers/`, with Polygon's whole list of ended tickers. One file per page, written under a temporary name and renamed. A rerun finds the folder in force (Task 12a) and goes on after the last saved page. The answers are saved as filed, under Polygon's tickers. If Alpaca refuses after its client's retries, that is saved as "refused" for those symbols, and the script goes on.
  - [ ] Step 4: Save `splits`, `dividends`, `instruments` and `acquisition_state` into the same folder, unless they are there; open the files and count them. Forward only: this step is what allows it.
  - [ ] Step 5: Remove the two settings from the checkout's `.env`, if they are there. Install the release and apply migrations 083 and 084. `env_remove_keys` is a shell function: call it by `bash -c '. deploy/lib/env_add_keys.sh && env_remove_keys …'`, in `cutover_195_common.py`, because stage 5 needs it too.
- [ ] **Test it**
  - [ ] Killed after every step and run again: the first backup files are kept, and Step 3 asks for no page twice.
  - [ ] Alpaca refuses in Step 3: the script goes on, and the symbols are marked.
  - [ ] Each refusal, before anything is touched. A backup that does not open or has another count stops it.
  - [ ] An `.env` with both settings: Steps 1 to 4 run, and Step 5 removes them.
  - [ ] The two settings leave a copy of an `.env`, every other line stays, also when run twice.

**Commit**: `feat: save and install for the switch of corporate actions`

### Task 45b: The cutover of stage 4, companies (effort 3)

- [ ] **Write Steps 6 and 8 and the dry run**
  - [ ] Step 6: Run the symbol-list update as a dry run and save its merges to `/data/backup/195-merged-tickers-{stamp}.csv`: old symbol, kept symbol, FIGI or CIK, and first and last bar of both. Then run it. Both are calls of `run_symbol_list_update` in the script's own process, with the client whose lock Step 2 took. The command would find the lock taken.
  - [ ] Step 8: Read the spin-offs with an ex-date from 2026-10-01 (`CUTOVER_SPIN_OFFS_FROM`) once and store them as the nightly step does (Task 41b), whose 30 days would miss three of the four of that autumn. Earlier ones stay as EODHD gave them. A split already stored on the same ex-date stays unless the prices contradict it. Then print the answer, and for CTVA, MSGK, ENVX and IP whether a split on the ex-date is stored that the prices do not contradict; a missing one is named in the report. A refusal does not stop the script.
  - [ ] `--dry-run` prints merges, ticker changes, reused tickers and delisted rows, and writes only its own folder. It skips Step 1, so it runs before the ten mornings are there, and holds no timer. It takes the Polygon lock.
- [ ] **Test it**
  - [ ] Step 6 runs while the script holds the Polygon lock. Killed between the dry run and the run: the rerun keeps the first list.
  - [ ] Step 8 stores a spin-off of 2026-10-01, leaves a stored `eodhd` split on that day and one of an earlier day alone, and names a missing one of the four.
  - [ ] `--dry-run` with one morning saved runs, prints each kind of line, and leaves database, timers and `.env` as they were.

### Task 45c: The cutover of stage 4, stored history (effort 3)

- [ ] **Write Step 7**: compare each stored split and dividend since 2016-01-04 with Polygon's, and let Alpaca's answer decide a difference. Step 6 has moved tickers since Step 3 saved the answers, so both are first given to the company that held the ticker, by the function of Task 37 with the ended listings saved in Step 3. Write through `split_store` and the dividend store of Task 38

| Stored | Polygon | Alpaca agrees with | Then |
|---|---|---|---|
| Has it, corrected by us (`alpaca`, `rescaled`) | Has another value or date, or not at all | Any | Stays, listed |
| Has it | Has another value or date | Polygon | Take Polygon's |
| Has it | Has another value or date | The stored row, neither, or no answer | Stays, listed |
| Has it | Does not have it | Any | Stays, listed |
| Does not have it | Has it | Polygon | Add Polygon's |
| Does not have it | Has it | Not Polygon, or no answer | Not added, listed |

- [ ] **Add the corrections to `--dry-run`**: how many splits and dividends would be taken, added and listed. It makes no moves, so it compares by the rows as they are and says so
- [ ] **Write the list** `kept-differences.csv` in the folder `195-corporate-actions-{stamp}/`: symbol, ex-date, the three values, and why the row was kept
- [ ] **Test it**
  - [ ] Each line of the table, for a split and for a dividend, and `kept-differences.csv` with its lines.
  - [ ] A reused ticker: a split of the old company, filed under `X`, is compared with the rows of `X_old` and not added to `X`. A ticker that changed: its old splits are compared with the new ticker's.
  - [ ] Alpaca refused: no stored row changes, and each difference is listed with that reason.
  - [ ] Run twice: the second time writes nothing. `--dry-run` prints the three numbers and writes no row.

### Task 45d: The cutover of stage 4, its end (effort 2)

- [ ] **Write the last steps**
  - [ ] Step 9: The rollups, by the function of `cutover_195_common.py` (Task 12a): the merges of Step 6 moved bars. Restart the services and release the timers, also after an error. Print the new health rows.
  - [ ] Step 10: Copy the evidence to `/data/backup/195-provider-compare/`, compare the copy, then remove the cron line and `~/provider-compare`.
  - [ ] Step 11: Write the report `corporate-actions` with PASS. Stage 5's cutover asks for it. If a step failed, it says FAIL.
- [ ] **Test it**
  - [ ] Killed after every step and run again: the end state is that of an undisturbed run, with the first backup files.
  - [ ] After a full run `require_passed("corporate-actions")` passes; after one killed in Step 9 it does not.
  - [ ] An error in Step 7: the timers run again, and the report says FAIL.
  - [ ] The other cron lines stay, and the cron line goes only after the copy is compared.
- [ ] **Run `--dry-run` against production** and note under this task the numbers of each kind, and each merge

**Commit**: `feat: add the cutover to Polygon's corporate actions`

### Task 46: Close stage 4 (effort 2)

- [ ] **Amend `140-arch`**: the daily symbol list, `mt data ca`, and the throttling by credits
- [ ] **Update** `runbooks/100-production-operations.md` (commands, order of the pass, health rows), `reference/daily-price-quality.md`, `README.md`, `CHANGELOG.md`
- [ ] **Run the closing checks**: unit tier, integration tier, format, lint, types, `test/load/test_167_data_status_nfr.py`, and `test_146_part1_nfrs.py` and `test_146_part2_nfrs.py`, which build a `Runner`. Compare with Task 1 of file 1; nothing new fails
- [ ] **Run walkthrough step 4.** It exits non-zero until ten mornings are saved, which is no failure of this task. Note its numbers here.
- [ ] **Success criteria**
  - [ ] The pass without `MT_EODHD_API_KEY` (Task 41a) is green, and `rg "import.*eodhd_get|eodhd_get\(" src` finds only `api/eodhd_sync.py`.

**Commit**: `docs: describe the sources without EODHD`

## In Phase 7, After This File's Commits

Installing this stage is the switch, so it comes last:

1. Release up to the tag and the push. Do not deploy it: `upgrade_production.py` is not run for this release.
2. `python scripts/cutover_195_corporate_actions.py --evidence /data/provider-compare --check`. It passes once ten weekday mornings are saved, counted from 2026-12-31. The agent running it fills in the causes of new differences.
3. `python scripts/cutover_195_corporate_actions.py {tag} --evidence /data/provider-compare`. It checks the evidence again and installs the release in its Step 5.
