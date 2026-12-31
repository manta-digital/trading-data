---
docType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
project: trading-data
lld: user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md
parent: user/architecture/140-slices.data-quality-operations.md
dependencies: [176, 178, 180]
projectState: >
  Files 1 to 3 are done on the slice branch: bars, indexes and the symbol list no
  longer come from EODHD. EODHD still gives splits, dividends and the history of a
  new stock. The minute migration track ends at 083.
dateCreated: 20261231
dateUpdated: 20261231
status: not_started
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
- *A morning is complete* when its folder has all seven answer files and each opens.
- *Causes are looked up for the mornings saved so far.* The cutover checks again in Phase 7, and the agent running it adds the causes of new differences. No task here waits for the tenth morning.

## Tasks

### Task 36: Real answers of splits, dividends and spin-offs (effort 1)

- [ ] **Add the subcommand `actions` to `scripts/cut_195_fixtures.py`**, from the saved folders in `/data/provider-compare`
  - [ ] Polygon: a forward and a reverse split; two dividends of one symbol on one ex-date; dividends in CAD and JPY; three pages with links.
  - [ ] Alpaca: spin-offs of CTVA, MSGK, ENVX and IP, and one whose new security has no ticker (`950CVR019`).
  - [ ] The daily bars around each spin-off, of parent and new security, and the currency rates of the needed sessions.
- [ ] **Extend the README**

**Commit**: `test: add real splits, dividends and spin-offs`

### Task 37: Reading splits and dividends from Polygon (effort 2)

- [ ] **Write `data/adjustment/providers/polygon.py`** (D8): by ex-date window, and the full history of one symbol, as `Split` and `Dividend` of `k_factor.py`
  - [ ] Dividends of one ex-date are added up after conversion. The rate is that of the session before the ex-date.
  - [ ] Only symbols we have are returned. An action under a ticker that changed goes to the company's present one, by the moves of the symbol-list run and the FIGI.
- [ ] **Test it**
  - [ ] Two dividends on one ex-date: one row with the sum.
  - [ ] A dividend in another currency is converted at the rate of the session before. A currency Polygon has no rate for is skipped and counted.
  - [ ] A dividend read whose third page fails stores nothing.
  - [ ] A split filed under the old ticker after a change is stored under the new one.

**Commit**: `feat: read splits and dividends from Polygon`

### Task 38: Storing them (effort 3)

- [ ] **Change `split_refresh.py` and `dividend_refresh.py`** to store what a window or a full history says, with source `polygon`. The rules on contradicting prices stay
  - [ ] The reading by symbol, the comparison with EODHD's daily lists and the monthly turns go.
  - [ ] Both reads finish before the first write.
- [ ] **Test it** (integration)
  - [ ] A split in the window that prices contradict is refused and counted. A stored one the window lacks goes only if prices contradict it or it moved.
  - [ ] A stored split from before the window is not touched, also when the window lacks it.
  - [ ] A dividend row from `alpaca` or `rescaled` stays; one from `eodhd` is replaced.
  - [ ] The same window stored twice changes nothing, volumes included.
- [ ] **Update the existing tests**: `test_split_refresh.py`, `test_price_check.py` and the dividend cases lose the monthly turns (D8).

**Commit**: `feat: store splits and dividends by ex-date window`

### Task 39: Spin-offs (effort 3)

- [ ] **Write `data/adjustment/providers/spin_offs.py`** (D8): read Alpaca's `/v1/corporate-actions` for the window with that client's present retry policy, and turn each event into a split with source `alpaca`
  - [ ] The ratio is the one of D8, times the number of shares handed out per share held.
  - [ ] An event without a price for the new security, or whose value is the parent's close or more, is reported and not stored.
- [ ] **Test it**
  - [ ] CTVA, MSGK, ENVX and IP: each ratio is one the stored prices do not contradict (`split_evidence.py`).
  - [ ] No price for the new security; a refused request; the same event read twice.

**Commit**: `feat: store spin-offs from Alpaca`

### Task 40: The history of a stock from Alpaca (effort 3)

- [ ] **Read a new stock's history from Alpaca's raw daily bars**, from 2016-01-04 on (D2, "New symbols"), through `TradedBarsClient`
  - [ ] Its full splits and dividends are read from Polygon and stored first, then the bars, volume by D3.
  - [ ] The per-symbol EODHD read in `daemon/daily.py` goes, with its URL, key and HTTP client.
- [ ] **Change `mt data pull 1d`** (Operator commands) to the same reading. `--reset`, `--verify`, the skip of current symbols and the stop after a streak of refusals stay. `--reset` resets only gap rows from 2016-01-04 on: Alpaca cannot answer for earlier ones, and they would stay `UNKNOWN` for good.
- [ ] **`_validate_credentials` asks for the keys the command uses.** `scripts/` and tests that call it follow.
- [ ] **Test it**
  - [ ] A new symbol that split since 2016: its splits are stored first and its older volume is in today's shares.
  - [ ] A renamed company we never had gets its history from before the rename.
  - [ ] Alpaca has nothing for a symbol: an empty answer, and it is not read again next pass. Alpaca refuses: the stock stays new.
  - [ ] `pull --reset` on a stock with a `PROVIDER_HOLE` row in 2012 and one in 2020: the first is unchanged, the second is asked for again. Bars from before 2016 are unchanged.
- [ ] **Update the existing tests**: `test_data_pull.py`, `test_daily.py`, `test_daily_resume_behavior.py`, `test_daily_completion_flag.py` (D2).

**Commit**: `feat: read the history of a new stock from Alpaca`

### Task 41: Corporate actions as a step of the daily pass (effort 4)

- [ ] **Write migration 084** (stage 4 of the schema section): the state rows of the rounds `splits` and `dividends` deleted, `__bulk_ca__` to `polygon`, the default of `splits.source` and `dividends.source` dropped
- [ ] **Move the step** (D8, Data Flow): in the daily cycle after the symbol list and before the bars
  - [ ] It reads the ex-dates of the last `CORPORATE_ACTIONS_WINDOW` (30 days).
  - [ ] `ca_update_due` stays the gate. The mark advances when Polygon's splits and dividends are stored, whatever the spin-offs do. If it fails, the 12:35 firing reads again.
  - [ ] When the spin-offs last answered is stored as a state row of its own, with provider `alpaca` and a granularity that no other row has.
  - [ ] The `Runner` loses `run_ca_update` and `max_credits`; `mt data daemon run --max-credits` and its README line go.
- [ ] **Change `mt data ca update`**: the window from Polygon, set by `--since`; full histories for `--symbol` and `--list`. It runs inside `polygon_session`. What `adjustment/ingest.py` still does for EODHD goes; the pass and the command share one function.
- [ ] **Take the rounds `splits` and `dividends` out** of `refresh_queue.py` and `health_rounds.py`. `daily_prices` stays, and `PRICE_CHECK_SYMBOLS_PER_DAY` gets its own number.
- [ ] **Test it**
  - [ ] The corporate actions fail at 00:35: read again at 12:35, and `--stop-when-done` ends both processes.
  - [ ] Alpaca refuses the corporate actions: splits and dividends are stored, the day's mark advances, and only the spin-offs are open.
  - [ ] The order: a ticker change, a split and a bar for the same symbol in one pass give one company with volume in today's shares.
  - [ ] The migration run twice. A split written without a source is refused by the database.
- [ ] **Update the existing tests**: the runner tests of the design's table, `test_data_ca.py`, `test_ca_update.py`, `test_runner_ca_update.py`, and those that insert a split without a source.

**Commit**: `feat: read corporate actions within the daily pass`

### Task 42: Health rows for the actions (effort 1)

- [ ] **Add `corporate actions` and `spin-offs`** to `health_daily_sources.py` (Integration Requirements). The first fails after two nights without a complete read and shows refused events; the second after two days without an answer
- [ ] **Test it**
  - [ ] One missed night passes, two fail. Refused events are in the text and do not fail the row.
  - [ ] Alpaca refuses for two days: only the `spin-offs` row fails.
  - [ ] The rows `splits` and `dividends` of the rounds are gone.

**Commit**: `feat: watch splits, dividends and spin-offs`

### Task 43: Delete the EODHD readers and their settings (effort 2)

- [ ] **Delete by the design's table, stage 4**: `providers/bulk_ca.py`, `providers/eodhd.py`, `providers/_http.py`, `acquisition/daily/provider.py`, `daily/providers/`, `eodhd_ticker.py`, their tests, and the constants `SPLIT_REFRESH_*` and `DIVIDEND_REFRESH_*`. `providers/__init__.py` is emptied.
- [ ] **Remove the settings `MT_DAILY_PROVIDER` and `MT_CORPORATE_ACTIONS_PROVIDER`** by the design's rule: `REMOVED_SETTINGS`, `SERVICE_ENV_REMOVED_KEYS`, `.env_sample`, `deploy/manta-trading.env.example`, `README.md`
- [ ] **Update the existing tests**: `test_settings.py`, `test_install_production.py`
- [ ] **Success criteria**
  - [ ] `rg` for every deleted module, function, constant and setting over `src`, `test`, `scripts` and `deploy` finds only the two lists of removed settings and their tests.
  - [ ] What still names `eodhd_get`, `QuotaBucket` or the key is on the design's list for stage 5.

**Commit**: `refactor: delete the EODHD readers of the daily pass`

### Task 44: The evidence for the switch (effort 4)

- [ ] **Write the check in `scripts/cutover_195_corporate_actions.py`** (`--evidence DIR --check`, D9), the comparison in a module of its own beside it
  - [ ] Find the complete mornings.
  - [ ] Compare splits, dividends and symbols of EODHD and Polygon for the symbols we keep.
  - [ ] Give each difference its cause where the data tells it: ticker change, spin-off, rounding, currency, Alpaca's majority.
  - [ ] Write `project-documents/user/notes/195-provider-differences.csv`. A cause filled in by hand survives the next run.
  - [ ] Compare converted dividends with EODHD's amounts against `FOREIGN_DIVIDEND_AGREES`.
  - [ ] Exit code 0 only with `SWITCH_EVIDENCE_MORNINGS` mornings and no difference without a cause. It prints mornings, differences and those without a cause.
- [ ] **Test it**
  - [ ] With nine mornings saved, `--check` exits non-zero and says nine. A folder with a broken file and the `history-…` folder do not count.
  - [ ] One example of each cause. A cause written by hand is kept.
- [ ] **Run it on the mornings saved so far** and look up the differences without a cause
  - [ ] Fill in `cause`. If Polygon is wrong in a way that would reach our data, change the reading and add a test.
  - [ ] If converted dividends are not within the limit, such rows are skipped and counted instead (D8). Note the result here.
- [ ] **Success criteria**
  - [ ] Every difference of the mornings saved so far has a cause. The file is committed.

**Commit**: `feat: check the evidence for leaving EODHD`

### Task 45: The cutover of stage 4 (effort 4)

- [ ] **Write the rest of the script** (Migration Plan; D7, "Pairs that already exist"; D8, "Stored history"). Its steps:
  - [ ] Step 1: Refuse unless `--check` passes, `read_history_weeks` is empty and the index cutover is done.
  - [ ] Step 2: Hold the daily timer and take the Polygon lock.
  - [ ] Step 3: Read Polygon's splits and dividends since 2016-01-04 and Alpaca's answers for the differences into a folder. A rerun goes on after the last saved page.
  - [ ] Step 4: Save `splits`, `dividends`, `instruments` and `acquisition_state`, open the files and count them. Forward only: this step is what allows it.
  - [ ] Step 5: Remove the two settings from the checkout's `.env` with `env_remove_keys`, install the release, apply migrations 083 and 084.
  - [ ] Step 6: Run the symbol-list update and save `195-merged-tickers-{stamp}.csv` from its report before the first merge.
  - [ ] Step 7: Correct stored splits and dividends by majority, through `split_store` and the dividend store. Where all three differ, the row stays and is listed.
  - [ ] Step 8: Read the spin-offs once and print the answer.
  - [ ] Step 9: Refresh the rollups as in Task 12, release the timer, restart the services, print the new health rows.
  - [ ] Step 10: Copy the evidence to `/data/backup/195-provider-compare/`, compare the copy, then remove the cron line and `~/provider-compare`.
  - [ ] `--dry-run` prints merges, ticker changes, reused tickers, delisted rows and corrections, and writes only its own folder.
- [ ] **Test it**
  - [ ] Killed after every step and run again: the end state is that of an undisturbed run, with the first backup files.
  - [ ] The majority: Alpaca agrees with the stored row, with Polygon, with neither, has no answer.
  - [ ] Each refusal, before anything is touched. A backup that does not open or has another count stops it.
  - [ ] The other cron lines stay, and the cron line goes only after the copy is compared.
- [ ] **Note the dry run against production** under this task: the numbers of each kind, and each merge

**Commit**: `feat: add the cutover to Polygon's corporate actions`

### Task 46: Close stage 4 (effort 2)

- [ ] **Amend `140-arch`**: the daily symbol list, `mt data ca`, and the throttling by credits
- [ ] **Update** the runbook (commands, order of the pass, health rows), `reference/daily-price-quality.md`, `README.md`, `CHANGELOG.md`
- [ ] **Run the checks of Task 13**, `test_167_data_status_nfr.py`, and walkthrough step 4. Step 4 exits non-zero until ten mornings are saved; its numbers are noted here.
- [ ] **Success criteria**
  - [ ] A daily pass in an integration test runs through without `MT_EODHD_API_KEY`.

**Commit**: `docs: describe the sources without EODHD`

## In Phase 7, After This File's Commits

Release and `scripts/cutover_195_corporate_actions.py --evidence /data/provider-compare`. It refuses until ten weekday mornings are saved, counted from 2026-12-31. The agent running it first fills in the causes of new differences.
