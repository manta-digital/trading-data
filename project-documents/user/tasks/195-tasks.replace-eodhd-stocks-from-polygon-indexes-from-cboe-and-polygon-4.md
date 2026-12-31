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
revision_number: 2
---

# Tasks: Replace EODHD (4 of 5: splits, dividends, history and the switch)

## Context Summary

- Part 4 of slice 195, the second half of stage 4. After it no nightly step needs EODHD.
- Decisions implemented: D8 (splits and dividends by date, prices decide), D9 (the switch checks its own evidence), the last part of D2 (new stocks from Alpaca), and the stage 4 column of "What Is Deleted, and When".
- The conventions and the rule for existing tests in file 1 apply here.
- Next: file 5, the removal.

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
- *Refused actions* go into the daily pass's row in `pass_runs`: the step always adds one line to `detail`, `corporate actions: {n} refused` with symbol, ex-date and reason of the first ten. One module writes and reads that line, as `symbol_list_report.py` does for its own.
- *Causes are looked up for the mornings saved so far.* The cutover checks again in Phase 7, and the agent running it adds the causes of new differences. No task here waits for the tenth morning.

## Tasks

### Task 36: Real answers of splits, dividends and spin-offs (effort 1)

- [ ] **Add the subcommand `actions` to `scripts/cut_195_fixtures.py`**, from the saved folders in `/data/provider-compare`
  - [ ] Polygon: a forward and a reverse split; two dividends of one symbol on one ex-date; dividends in CAD and JPY; three pages with links.
  - [ ] Alpaca, into `test/fixtures/alpaca_actions/`: spin-offs of CTVA, MSGK, ENVX and IP, and one whose new security has no ticker (`950CVR019`). They are in `alpaca_other.json.gz` of the folder `history-2026-10-01-2026-12-29`.
  - [ ] The daily bars around each spin-off, of parent and new security, and the currency rates of the needed sessions.
- [ ] **Write a README** in the new folder and extend Polygon's

**Commit**: `test: add real splits, dividends and spin-offs`

### Task 37: Reading splits and dividends from Polygon (effort 2)

- [ ] **Write `data/adjustment/providers/polygon.py`** (D8): by ex-date window, and the full history of one symbol, as `Split` and `Dividend` of `k_factor.py`
  - [ ] Dividends of one ex-date are added up after conversion. The rate is that of the session before the ex-date.
  - [ ] The caller says which dividends are stored. Rates are read only for the sessions of the others.
  - [ ] Only symbols we have are returned. An action under a ticker that changed goes to the company's present one, by the moves of the symbol-list run and the FIGI.
- [ ] **Test it**
  - [ ] Two dividends on one ex-date: one row with the sum.
  - [ ] A dividend in another currency is converted at the rate of the session before. A currency Polygon has no rate for: that dividend is returned as refused, the others as read. The next read asks for the rate again.
  - [ ] All dividends in another currency are stored already: no rate is asked for.
  - [ ] A dividend read whose third page fails stores nothing.
  - [ ] A split filed under the old ticker after a change is stored under the new one.

**Commit**: `feat: read splits and dividends from Polygon`

### Task 38: Storing them (effort 3)

- [ ] **Add to `split_refresh.py` and `dividend_refresh.py`** a function each that stores what a window or a full history says, with source `polygon`. Splits are written and removed only through `split_store` (Task 7). The rules on contradicting prices stay
  - [ ] `refresh_splits`, `refresh_dividends` and the runner's `_refresh_histories` keep reading EODHD until Task 41a, so that the pass works in between.
  - [ ] One constant names the dividend sources that may be replaced: `eodhd` and `polygon`. The upsert sets `source` as well; today it keeps the old word.
  - [ ] Both reads finish before the first write.
- [ ] **Test it** (integration)
  - [ ] A split in the window that prices contradict is refused and counted. A stored one the window lacks goes only if prices contradict it or it moved.
  - [ ] A stored split from before the window is not touched, also when the window lacks it.
  - [ ] A dividend row from `alpaca` or `rescaled` stays. One from `eodhd` is replaced and then says `polygon`. One from `polygon` is replaced again.
  - [ ] A split of the window rescales the older volume. The same window stored twice changes nothing, volumes included.

**Commit**: `feat: store splits and dividends by ex-date window`

### Task 39: Spin-offs (effort 3)

- [ ] **Take the connection to Alpaca out of `TradedBarsClient`** into `api/alpaca_data.py`: headers, retry policy and the walk over the pages. A caller gives the address, the parameters and what reads a page. `TradedBarsClient` uses it and behaves as before; its tests stay as they are.
- [ ] **Write `data/adjustment/providers/spin_offs.py`** (D8): read Alpaca's `/v1/corporate-actions` for the window, and turn each event into a split with source `alpaca`
  - [ ] It reads through `api/alpaca_data.py`. The same function reads splits and dividends for Task 45a.
  - [ ] The ratio is C / (C − r × O): C the parent's close of the session before, O the new security's first open, r the shares handed out per share held, `new_rate` / `source_rate`.
  - [ ] Both prices come from `TradedBarsClient.fetch`. The splits are written through `split_store`.
  - [ ] An event whose new security has no ticker or no price, or whose value is the parent's close or more, is returned as refused, with its reason, and not stored.
- [ ] **Test it**
  - [ ] CTVA, MSGK, ENVX and IP: each ratio is one the stored prices do not contradict (`split_evidence.py`).
  - [ ] IP hands out 0.359357 and ENVX 0.25 of a share: r is in the ratio. One value calculated by hand.
  - [ ] No ticker and no price for the new security; a refused request; the same event read twice.

**Commit**: `feat: store spin-offs from Alpaca`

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

### Task 41a: Corporate actions as a step of the daily pass (effort 3)

- [ ] **Write migration 084** (stage 4 of the schema section): the state rows of the rounds `splits` and `dividends` deleted, `__bulk_ca__` to `polygon`, the default of `splits.source` and `dividends.source` dropped
- [ ] **Move the step** (D8, Data Flow): in the daily cycle after the symbol list and before the bars
  - [ ] It reads the ex-dates of the last `CORPORATE_ACTIONS_WINDOW` (30 days, a constant), and stores them with Task 38.
  - [ ] `ca_update_due` stays the gate. It and `_advance_ca_sentinel` name `'eodhd'` in their SQL; both now use `polygon`, from one constant. The mark advances when Polygon's splits and dividends are stored, whatever the spin-offs do. If it fails, the 12:35 firing reads again.
  - [ ] Then the spin-offs, with the state row of the Context Summary as their own gate.
  - [ ] Refused splits, dividends and spin-offs go into the pass's `detail`, as the Context Summary says.
  - [ ] The `Runner` loses `run_ca_update` and `max_credits`. `make_ca_update_fn` goes with its two uses in `daemon run` (`cli/commands/data.py`), and so do `mt data daemon run --max-credits` and its README line.
- [ ] **Take the rounds `splits` and `dividends` out of `health_rounds.py`**, because the migration deletes their state rows. `daily prices` stays.
- [ ] **Test it**
  - [ ] A database that ran before migration 084 and does so again after it: read once per UTC day, not at every firing.
  - [ ] The corporate actions fail at 00:35: the bars are stored, the pass is FAILED. Read again at 12:35, and `--stop-when-done` ends both processes.
  - [ ] Alpaca refuses the corporate actions: splits and dividends are stored, the day's mark advances, and only the spin-offs are open. They are read again at 12:35, the splits are not.
  - [ ] The order: a ticker change, a split and a bar for the same symbol in one pass give one company with volume in today's shares.
  - [ ] A whole pass without `MT_EODHD_API_KEY`: COMPLETE.
  - [ ] A refused split and a spin-off without a price are in `detail`, also when the pass is COMPLETE. A day without a refusal says 0.
  - [ ] The migration run twice. A split written without a source is refused by the database.
- [ ] **Update the existing tests**: the runner tests of the design's table, `test_runner_ca_update.py`, and those that insert a split without a source. `test_health_fails_until_every_listed_symbol_is_read` in `test_split_refresh.py` goes with its health row (D8).

**Commit**: `feat: read corporate actions within the daily pass`

### Task 41b: The rounds through all symbols go (effort 2)

- [ ] **Delete what Task 41a replaced**: `_refresh_histories`, `refresh_splits` and `refresh_dividends` with the comparison with EODHD's daily lists and the monthly turns, and the rounds `SPLITS` and `DIVIDENDS` in `refresh_queue.py`. `DAILY_PRICES` stays, and `PRICE_CHECK_SYMBOLS_PER_DAY` gets its own number, 1,200 as now.
- [ ] **Update the existing tests** (D8)
  - [ ] `test_runner_histories.py`: the cases of `_refresh_histories` go.
  - [ ] `test_split_refresh.py` imports `SPLITS`. The cases about whose turn it is, about EODHD's daily lists and about a spent quota go. Those about which split is stored, refused or removed call the function of Task 38. The dividend cases likewise.
  - [ ] `test_price_check.py` calls the new storing functions and expects rows with source `polygon`; its verdicts on prices stay.
- [ ] **Success criteria**
  - [ ] `rg "_refresh_histories|refresh_splits|refresh_dividends|make_ca_update_fn" src test` finds nothing.

**Commit**: `refactor: delete the monthly rounds of splits and dividends`

### Task 41c: `mt data ca update` (effort 2)

- [ ] **Change the command**: the window from Polygon, set by `--since`; full histories for `--symbol` and `--list`. It runs inside `polygon_session` and shares its reading and storing with the pass. It prints the refused actions
- [ ] **It asks for `MT_POLYGON_API_KEY`**, no longer for EODHD's through `_validate_credentials`. That function has one caller left, `refresh-sp500`, and goes with it in file 5
- [ ] **Take EODHD out of `adjustment/ingest.py`**: `Split` and `Dividend` come from `k_factor.py`, and nothing is imported from `adjustment.providers`
- [ ] **Test it**
  - [ ] The default window, `--since`, `--symbol` and `--list` with two symbols each ask for what they should.
  - [ ] `--symbol` stores a correction to a split from three years ago.
  - [ ] With only Polygon's key set it runs; without it, it fails with a message.
- [ ] **Update the existing tests**: `test_data_ca.py`, `test_ca_update.py` (D8)
- [ ] **Correct `README.md`**, whose line on `ca update` counts EODHD credits

**Commit**: `feat: read corporate actions from Polygon on demand`

### Task 42: Health rows for the actions (effort 1)

- [ ] **Add `corporate actions` and `spin-offs`** to `health_daily_sources.py` (Integration Requirements). The first fails after two nights without a complete read, and shows the refused actions of the newest daily pass that has their line in `detail`; the second after two days without an answer
- [ ] **Test it**
  - [ ] One missed night passes, two fail. Refused actions are in the text and do not fail the row. The 12:35 pass, which reads no actions, does not hide those of 00:35.
  - [ ] Alpaca refuses for two days: only the `spin-offs` row fails.
  - [ ] The rows `splits` and `dividends` of the rounds are gone.

**Commit**: `feat: watch splits, dividends and spin-offs`

### Task 43: Delete the EODHD readers and their settings (effort 2)

- [ ] **Delete by the design's table, stage 4**: `providers/bulk_ca.py`, `providers/eodhd.py`, `providers/_http.py`, `acquisition/daily/provider.py`, `daily/providers/`, `eodhd_ticker.py`, their tests, and the constants `SPLIT_REFRESH_*` and `DIVIDEND_REFRESH_*`. `providers/__init__.py` is emptied.
- [ ] **Remove the settings `MT_DAILY_PROVIDER` and `MT_CORPORATE_ACTIONS_PROVIDER`** by the design's rule: in `config/__init__.py` the fields `daily_provider` and `corporate_actions_provider`, the import of `DailyProviderName`, and an entry with its reason in `REMOVED_SETTINGS`; `SERVICE_ENV_REMOVED_KEYS`, `.env_sample`, `README.md`. `deploy/manta-trading.env.example` holds neither
- [ ] **Correct the comment in `data/kalshi/constants.py`** that names `providers/_http.fetch_with_retry`
- [ ] **Update the existing tests**: `test_settings.py`, `test_install_production.py`
- [ ] **Success criteria**
  - [ ] `rg` for every deleted module (`providers._http`, `bulk_ca` and so on), function, constant and setting over `src`, `test`, `scripts` and `deploy` finds only the two lists of removed settings and their tests.
  - [ ] What still names `eodhd_get`, `QuotaBucket` or the key is on the design's list for stage 5.

**Commit**: `refactor: delete the EODHD readers of the daily pass`

### Task 44: The evidence for the switch (effort 4)

- [ ] **Write the check in `scripts/cutover_195_corporate_actions.py`** (`--evidence DIR --check`, D9), the comparison in a module of its own beside it
  - [ ] Find the complete mornings.
  - [ ] Compare splits, dividends and symbols of EODHD and Polygon for the symbols we keep.
  - [ ] Give each difference its cause where the data tells it: ticker change, spin-off, rounding, currency, Alpaca's majority.
  - [ ] Write `project-documents/user/notes/195-provider-differences.csv`. A cause filled in by hand survives the next run.
  - [ ] What agrees is defined in the Context Summary. One function decides it here and in Task 45b.
  - [ ] Exit code 0 only with `SWITCH_EVIDENCE_MORNINGS` (10) mornings and no difference without a cause. It prints mornings, differences and those without a cause.
- [ ] **Test it**
  - [ ] With nine mornings saved, `--check` exits non-zero and says nine. A folder with a broken file and the `history-…` folder do not count.
  - [ ] One example of each cause. A cause written by hand is kept. A converted dividend 0.5% off agrees, one 2% off is a difference.
- [ ] **Run it on the mornings saved so far** and look up the differences without a cause
  - [ ] Fill in `cause`. If Polygon is wrong in a way that would reach our data, change the reading and add a test.
  - [ ] Note here how far the converted dividends are off.
- [ ] **Success criteria**
  - [ ] Every difference of the mornings saved so far has a cause. The file is committed.

**Commit**: `feat: check the evidence for leaving EODHD`

### Task 45a: The cutover of stage 4, up to the installation (effort 3)

- [ ] **Write Steps 1 to 5 of the script** (Migration Plan; D7, "Pairs that already exist"; D8, "Stored history"). Its steps:
  - [ ] Step 1: Refuse unless `--check` passes, `read_history_weeks` is empty and `require_passed("holes")`, the report of stage 3.
  - [ ] Step 2: Hold the timers and take the Polygon lock.
  - [ ] Step 3: Read Polygon's splits and dividends since 2016-01-04 and, for the symbols with a difference from the stored rows, Alpaca's events from `/v1/corporate-actions` (Task 39) into a folder. A rerun goes on after the last saved page.
  - [ ] Step 4: Save `splits`, `dividends`, `instruments` and `acquisition_state`, open the files and count them. Forward only: this step is what allows it.
  - [ ] Step 5: Remove the two settings from the checkout's `.env`, install the release, apply migrations 083 and 084. `env_remove_keys` is a shell function: call it by `bash -c '. deploy/lib/env_add_keys.sh && env_remove_keys …'`, in `cutover_195_common.py`, because stage 5 needs it too.
- [ ] **Test it**
  - [ ] Killed after every step and run again: the first backup files are kept, and Step 3 asks for no page twice.
  - [ ] Each refusal, before anything is touched. A backup that does not open or has another count stops it.
  - [ ] The two settings leave a copy of an `.env`, every other line stays, also when run twice.

**Commit**: `feat: save and install for the switch of corporate actions`

### Task 45b: The cutover of stage 4, the switch (effort 4)

- [ ] **Write the remaining steps**
  - [ ] Step 6: Run the symbol-list update as a dry run and save its merges to `/data/backup/195-merged-tickers-{stamp}.csv`. Then run it. Both are calls of `run_symbol_list_update` in the script's own process, with the client whose lock Step 2 took. The command would find the lock taken.
  - [ ] Step 7: Compare each stored split and dividend since 2016-01-04 with Polygon's, and let Alpaca's answer decide a difference. Write through `split_store` and the dividend store of Task 38, whose rule for rows we corrected holds.

| Stored | Polygon | Alpaca agrees with | Then |
|---|---|---|---|
| Has it | Has another value or date | Polygon | Take Polygon's |
| Has it | Has another value or date | The stored row, neither, or no answer | Stays, listed |
| Has it | Does not have it | Any | Stays, listed |
| Does not have it | Has it | Polygon | Add Polygon's |
| Does not have it | Has it | Not Polygon, or no answer | Not added, listed |

  - [ ] The list is `kept-differences.csv` in the folder `195-corporate-actions-{stamp}/`: symbol, ex-date and the three values.
  - [ ] Step 8: Read the spin-offs once and print the answer.
  - [ ] Step 9: The rollups, by `cutover_195_common.py`. Restart the services, release the timers, print the new health rows.
  - [ ] Step 10: Copy the evidence to `/data/backup/195-provider-compare/`, compare the copy, then remove the cron line and `~/provider-compare`.
  - [ ] Step 11: Write the report `corporate-actions` with PASS. Stage 5's cutover asks for it. If a step failed, it says FAIL.
  - [ ] `--dry-run` prints merges, ticker changes, reused tickers, delisted rows and corrections, and writes only its own folder.
- [ ] **Test it**
  - [ ] Killed after every step and run again: the end state is that of an undisturbed run, with the first backup files.
  - [ ] Each line of the table, for a split and for a dividend, and `kept-differences.csv` with its lines.
  - [ ] Step 6 runs while the script holds the Polygon lock.
  - [ ] After a full run `require_passed("corporate-actions")` passes; after one killed in Step 9 it does not.
  - [ ] The other cron lines stay, and the cron line goes only after the copy is compared.
- [ ] **Note the dry run against production** under this task: the numbers of each kind, and each merge

**Commit**: `feat: add the cutover to Polygon's corporate actions`

### Task 46: Close stage 4 (effort 2)

- [ ] **Amend `140-arch`**: the daily symbol list, `mt data ca`, and the throttling by credits
- [ ] **Update** the runbook (commands, order of the pass, health rows), `reference/daily-price-quality.md`, `README.md`, `CHANGELOG.md`
- [ ] **Run the closing checks**: unit tier, integration tier, format, lint, types and `test/load/test_167_data_status_nfr.py`. Compare with Task 1 of file 1; nothing new fails
- [ ] **Run walkthrough step 4.** It exits non-zero until ten mornings are saved, which is no failure of this task. Note its numbers here.
- [ ] **Success criteria**
  - [ ] The pass without `MT_EODHD_API_KEY` (Task 41a) is green, and `rg "import.*eodhd_get|eodhd_get\(" src` finds only `api/eodhd_sync.py`.

**Commit**: `docs: describe the sources without EODHD`

## In Phase 7, After This File's Commits

Release, then `scripts/cutover_195_corporate_actions.py --evidence /data/provider-compare`. It refuses until ten weekday mornings are saved, counted from 2026-12-31. The agent running it first fills in the causes of new differences.
