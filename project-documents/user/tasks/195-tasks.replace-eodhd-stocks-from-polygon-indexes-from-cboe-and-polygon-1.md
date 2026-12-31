---
docType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
project: trading-data
lld: user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md
parent: user/architecture/140-slices.data-quality-operations.md
dependencies: [176, 178, 180]
projectState: >
  Release 0.32.10 is in production. EODHD supplies the daily stock bars, splits,
  dividends, symbol list and indexes; the nightly checks against Alpaca and Polygon
  run since 0.32.6. The minute migration track ends at 080. The comparison of the
  providers has saved its first morning, 2026-12-31.
dateCreated: 20261231
dateUpdated: 20261231
status: not_started
---

# Tasks: Replace EODHD (1 of 5: stock bars)

## Context Summary

- Working on slice 195: every daily source moves from EODHD to a free one, then EODHD goes. The design (`lld` above) is the contract. A task names the decision it implements (D1 to D12) and does not repeat it. Read that decision first.
- The five files follow the design's stages and are worked in order:

| File | Stage | Delivers |
|---|---|---|
| `-1` | 1 | Stock bars from Polygon, volume in today's shares, repair of rounded prices |
| `-2` | 2 and 3 | Indexes from their own sources, breadth; the hole check against Alpaca |
| `-3` | 4, first half | Symbol list from Polygon, companies recognised by FIGI |
| `-4` | 4, second half | Splits, dividends, spin-offs, history from Alpaca, the switch |
| `-5` | 5 | EODHD removed |

- **Each stage ends at a commit that can be released alone.** Phase 7 merges and releases up to that commit, runs the stage's cutover, then goes on to the next. No task here writes to production; what runs there is listed at the end of each file.
- Later stages build on earlier ones: file 2 on the Polygon client and the state rows by source, file 4 on `split_store`, file 5 on everything.
- Effort: 4 of 5 for the slice. One slice branch, created from the target under the Git Rules (not a task).
- Next planned slice: none; 195 is the last entry of `140-slices`.

**Decided during the breakdown** (the design is updated to match)

- *The client opens its HTTP connection anew for each request.* Every synchronous caller uses its own `asyncio.run`, and a connection kept from an earlier one fails. At one call in 12.5 s there is nothing to reuse. The spacing is kept on the client.
- *Lost connections.* `request_with_retry` retries refused statuses, timeouts and a broken protocol, but not a refused or broken connection. `RetryPolicy` gets a field naming the errors; its default stays as today, Polygon passes `httpx.TransportError`.
- *Which stocks a session read still has to do.* Those not stamped in this pass, and those with a `FAILED_RETRYABLE` gap in a session that is owed. So a killed pass resumes, and a session that failed at 00:35 is read again at 12:35.
- *Owed sessions* are those within `HISTORY`, the two years Polygon answers for. A new database therefore fills from there and never asks for a session that must fail.
- *A run limited to some symbols* stores their bars and writes no row to `daily_session_reads`.
- *A new stock* is one whose history was never answered: no `daily` state row, or no bar and a last attempt that failed. An empty answer counts, so a stock that rarely trades is never read one by one again.
- *A new stock's splits are stored before its bars.* EODHD's volume is already in today's shares. Splits that arrive later would rescale it a second time.
- *Volume is a whole number in the database.* Each rescale rounds, so a reverse split added and removed can leave a small volume off by up to half of `from/to` shares. The nightly price check corrects that since 2016.
- `mt data daily market-day DATE` without `--dry-run` stores that one session, by the same function as the pass.

**Conventions for all five files**

- Work in a separate clone or git worktree. Production's cron runs scripts from the main checkout, so the branch is never checked out there.
- Run pytest with `MT_TIMESCALE_TEST_URL` exported from `.env`, quotes stripped, and no other `MT_TIMESCALE_*` variable exported. The other database URLs in `.env` are production: read-only queries where a task says so, nothing else. Run the unit and integration tiers separately. Independent parts of a tier may run at the same time.
- Never run a cutover script to see whether it works. Import it (`test/script_loader.py`), or test its functions on a throwaway database.
- No test calls a provider. Fixtures are saved real answers, bodies only. No key in source, logs, errors, fixtures or reports.
- Thresholds are the constants the design names, defined once in `constants.py` with a comment saying where the number comes from.
- Files stay near 300 lines, functions near 50. New code goes into the design's new modules; `cli/commands/data.py` and `daemon/daily.py` only get smaller or call it.
- Migrations are idempotent. Each new one is added to the pinned counts and chain tests, and a new table also to `scripts/provision_roles.sql` and the table lists of `test_cold_start.py` and `test_role_privileges.py`.
- New files are fully formatted. Edit existing files by hand and check `git diff` for unrelated changes before each commit. `ruff check` and `uv run --extra dev mypy` report nothing new on touched files.
- **Existing tests.** A mechanical update (changed signature, moved name, pinned count or text) is made in the task that causes it. A test changes what it asserts only where a named design decision reverses it, and each such test is noted under the task. The design's table of existing tests and the names below are examples, not a complete list.
- Names of cutover backups, and what a rerun or `--undo` does, are in the design's Migration Plan.

## Tasks

### Task 1: Baseline (effort 1)

- [ ] **Record the state before any change**
  - [ ] Run the unit and the integration tier.
  - [ ] Note the counts and the names of failing tests under this task. Known ones: `test_migration_051_052.py::test_chain_ends_at_052`, `test_cli_lists.py` (`priority1`), and `tuple concurrently updated/deleted` errors in fixture setup, which pass when run again.

### Task 2: Real Polygon answers as fixtures (effort 1)

- [ ] **Write `scripts/cut_195_fixtures.py`** with one subcommand per source, so files 2 to 4 can add theirs. It writes to `test/fixtures/polygon/`
  - [ ] `sessions`: two consecutive sessions from `/data/polygon-daily-snapshot`, cut to some 40 tickers: stocks, sector ETFs, a class share (`BRK.B`), a preferred share, a price below $1, a fractional volume, a ticker in only one of the two.
  - [ ] `answers`: the bodies of an empty session (a holiday) and of a 403 (a session older than `HISTORY`), read once from Polygon with the key in the header.
- [ ] **Add a README** to the folder: source, session and the command that cut each file
- [ ] **Success criteria**
  - [ ] Bodies are unchanged apart from being shortened, and hold no key or request header.

**Commit**: `test: add real Polygon answers as fixtures`

### Task 3: The Polygon client (effort 3)

- [ ] **Let `RetryPolicy` name the errors it retries** (`api/http_retry.py`). The default is today's three; no other caller changes.
- [ ] **Write `api/polygon.py`** (D1, one client)
  - [ ] Move `HISTORY`, `MarketDays`, `DailyBar`, `PolygonDays`, `read_market_day` and `from_polygon_symbol` from `data/quality/polygon_daily.py`, and delete that file. `DailyBar` gains `open`.
  - [ ] Space the calls by `POLYGON_CALL_INTERVAL` (12.5 s), counted from the last call of the same client. Take the clock and the sleep as parameters.
  - [ ] Retry by the table of D1. The key goes only into the header.
  - [ ] A session's answer is one of three: bars, "not published yet" (403 or empty, closed less than `POLYGON_PUBLISH_DELAY` ago), or an error. The caller passes the session's close.
- [ ] **Update the importers**: `daemon/runner.py`, `data/quality/accuracy.py`
  - [ ] The accuracy check follows the same table. Its rule that every 403 is an empty day goes.
- [ ] **Test it** (`test/unit/api/test_polygon.py`)
  - [ ] A 429 is waited out: two of them, then the answer. Also a lost connection.
  - [ ] Five refusals in a row raise an error that names path and status and not the key.
  - [ ] 403 and an empty list, each for a session closed 23 h and one closed 25 h ago.
  - [ ] Calls are spaced, also across two `asyncio.run`.
  - [ ] A retry of the default policy does not cover a connection error, as today.
- [ ] **Update the existing tests**: `test_polygon_daily.py` moves to the new module; `test_accuracy_check.py` changes its 403 case (D1).
- [ ] **Success criteria**
  - [ ] `rg polygon_daily src test scripts deploy` finds nothing.

**Commit**: `feat: add one Polygon client with spacing and visible refusals`

### Task 4: One process at a time (effort 1)

- [ ] **Write `data/polygon_session.py`** (D1): `polygon_session` holds `POLYGON_LOCK_KEY` on a connection of its own, yields the client and releases both, also after an error
  - [ ] If the lock is taken it raises an error naming the holder (process id and application name from `pg_stat_activity`).
- [ ] **Test it** (integration)
  - [ ] A second process finds the lock taken and gets the message. After the first ends, or is killed, the second gets the lock.

**Commit**: `feat: allow one process at a time to call Polygon`

### Task 5: Daily state rows name their provider (effort 3)

After this task the stocks' rows say `polygon` while their bars still come from EODHD. Task 9 changes the reading.

- [ ] **Add `ProviderType.POLYGON`** and one function that names the provider of a daily row: `polygon` for a stock, `eodhd` for an index until file 2
- [ ] **Write migration 081** (Database / Storage Schema, stage 1), in its own SQL module like `session_accuracy_sql.py`
  - [ ] Create `daily_session_reads` and grant it to the application role.
  - [ ] Fill it with every NYSE session up to the newest one that has stock bars, `bars` counted. On an empty database it stays empty.
  - [ ] Delete the leftover row `AAPL` / `daily` / `test_provider`.
  - [ ] Rename the daily rows of all instruments that are not of type `INDEX` to `polygon`, listed or delisted. Rows without an instrument, such as `__bulk_ca__`, stay.
  - [ ] Create the partial unique index on `symbol` for `daily` rows.
- [ ] **Change every reader and writer of these rows in the same commit**
  - [ ] `update_data_gaps` has no default provider; all callers pass one, also `scripts/minute_restore_gaps.py`.
  - [ ] `pending_daily_symbols` and `iter_active_instruments` join the one daily row of a symbol without naming a provider.
  - [ ] `calendar_reconcile.py` accepts `polygon`.
  - [ ] Look for others with `rg "'eodhd'|ProviderType.EODHD" src scripts`. Minute rows and the monthly rounds keep their names.
- [ ] **Test it** (integration)
  - [ ] The migration on a database with stock, index, delisted, orphan and `test_provider` rows, run twice.
  - [ ] A second daily state row for a symbol is refused by the database.
  - [ ] A stock's pass stamps its `polygon` row and creates no second one.
- [ ] **Update the existing tests** that seed daily rows: `test_calendar_gap_reconcile.py`, `test_provider_types.py`, `test_update_data_gaps.py` and others found by running both tiers.

**Commit**: `feat: name the daily provider of each symbol`

### Task 6: Gaps that count no attempt (effort 1)

- [ ] **Add `counts_attempt` to `update_data_gaps`** (D2, "No attempt is counted"), true by default. When false, no attempt is added and no row becomes `RETRY_EXHAUSTED`
- [ ] **Test it**
  - [ ] Ten failed calls with false leave `FAILED_RETRYABLE` and the count unchanged; with true the fifth still exhausts the row.

**Commit**: `feat: let a gap update count no attempt`

### Task 7: The one writer of splits (effort 4)

- [ ] **Write `data/adjustment/split_store.py`** (D3, volume in today's shares)
  - [ ] A pure function gives the factor of a day: the product of `to/from` of the splits after it.
  - [ ] The store function takes one symbol, the splits to add or change and the dates to remove, each split with its source. In one transaction under the `(symbol, daily)` lock it writes them and multiplies each stored volume by new factor over old, rounded. Days with a quotient of 1 are not touched.
  - [ ] It refuses a split whose ex-date has not come (New York date).
  - [ ] Compressed chunks are updated as in `price_check.py`, which lifts the decompression limit for its transaction.
- [ ] **Write all splits through it**
  - [ ] `ingest.upsert_splits`. It skips splits whose ex-date has not come, and so does not depend on what the provider announces.
  - [ ] `split_refresh.store_split_history`. The rules for what is accepted and removed stay; the turn is stamped in the same transaction.
  - [ ] `price_check.py` needs no change. Confirm that it still finds the symbols by `splits.fetched_at`.
- [ ] **Test it** (unit for the factor, integration for the store)
  - [ ] A split added, then read again, then corrected, then removed: the volumes end as they began. Use volumes the ratios divide.
  - [ ] The same with a 1-for-20 reverse split and volumes it does not divide: the difference is within the stated rounding.
  - [ ] Bars before 2016 and in a compressed chunk are rescaled. Bars from the ex-date on are not.
  - [ ] An error after the split is written leaves split and volumes as they were.
  - [ ] The minute volume rule gives the same verdict for a session before and after a later split.
- [ ] **Update the existing tests**: `test_split_refresh.py` and `test_price_check.py` now see rescaled volumes (D3).
- [ ] **Success criteria**
  - [ ] `rg "INSERT INTO splits|DELETE FROM splits|UPDATE splits" src` finds only `split_store.py` and the migrations. The move of a ticker's rows builds its SQL from a table list and is not a match.

**Commit**: `feat: rescale stored volume whenever a split changes`

### Task 8: Read and store whole sessions (effort 4)

- [ ] **Write `data/acquisition/daemon/market_days.py`** (D2, bars by session)
  - [ ] Which sessions to read: the last `DAILY_REFRESH_TRAILING_SESSIONS` completed NYSE sessions, and up to `DAILY_OWED_SESSIONS_PER_PASS` older owed ones, newest first.
  - [ ] Which stocks still have to be done, by the rule in the Context Summary.
  - [ ] Read the sessions before the first write. If the newest is not published yet, write nothing and report the pass as incomplete.
  - [ ] Per stock, one transaction under its lock: the bars of all sessions read, volume times the factor of Task 7, rounded; `first_data_date`; the delisted date as today; one `update_data_gaps` call per session by the table of D2, with `counts_attempt=False`; the state row.
  - [ ] A bar that arrives also clears an old `PROVIDER_HOLE` or `RETRY_EXHAUSTED` row of its session. Where that row spans more days, the window is widened to it and the other days keep their status.
  - [ ] After the walk over all active stocks, write the rows of `daily_session_reads`. Then raise if a session had failed, so that the step counts as failed.
- [ ] **Test it** (integration, Polygon served from the fixtures)
  - [ ] Polygon refuses or returns nothing for the newest session: no error, symbols not stamped, read at the next firing.
  - [ ] The same for a session two days old: the step fails, its stocks get `FAILED_RETRYABLE`, and the next firing asks for it.
  - [ ] That session fails ten passes in a row, then Polygon answers: it is read, and no gap was ever `RETRY_EXHAUSTED`.
  - [ ] A stock absent from a session's answer gets a `PROVIDER_HOLE` gap. Absent from the same five sessions in six passes, it stays `PROVIDER_HOLE`.
  - [ ] A stock in the answer after two days of absence: its gap row for that day is gone, those of the other days remain.
  - [ ] A pass killed half way resumes with the symbols left, and only then the session counts as answered. The same when one of its sessions had failed.
  - [ ] A run limited to two symbols leaves the session owed.
  - [ ] 25 owed sessions: 20 in the first pass, the rest in the next. A session older than `HISTORY` is not asked for.
  - [ ] A bar of a day before a stored split is stored in today's shares.

**Commit**: `feat: store daily stock bars by whole sessions`

### Task 9: The daily cycle uses it (effort 4)

- [ ] **Change `run_daily_cycle`** (`daemon/daily.py`): the choice between the two ways of reading is made per symbol, no longer once for the whole list
  - [ ] Stocks with an answered history: Task 8. New stocks and, until file 2, indexes: the per-symbol read from EODHD.
  - [ ] A new stock's splits are read and stored first, through `split_refresh`, then its bars. Its state row is `polygon` at once.
  - [ ] An owed or failed session is work, also when every symbol is stamped: `nothing_actionable` is then false.
  - [ ] An error in one way of reading does not stop the other. The cycle raises at the end.
- [ ] **Delete the bulk reading of EODHD** and what only it used: `_run_steady_state_cycle`, `_bulk_eod_url`, `_bars_by_symbol`, `_fetch_trailing_sessions`, `_select_daily_mode`, `DailyMode` if nothing else reads it. `EODHD_BULK_EOD_BASE_COST` stays for the bulk splits.
- [ ] **Change the runner's `_loop`** (Data Flow)
  - [ ] The daily pass opens `polygon_session` once around all steps and the accuracy check. A taken lock closes the pass as FAILED with the holder's name; the next firing tries again.
  - [ ] A step that raises is logged, the later steps run, and the pass is recorded as FAILED. An error in the bars no longer skips the price check.
  - [ ] An unpublished newest session closes the pass as INCOMPLETE.
  - [ ] `_validate_credentials` asks `mt data daemon run` for Polygon's key as well as EODHD's.
- [ ] **Test it**
  - [ ] A stock added in stage 1: its history comes from EODHD, it has one daily state row, `polygon`, and the next pass reads it from Polygon.
  - [ ] A new stock with a split in its history: the volume before the split equals EODHD's, before and after the next split refresh.
  - [ ] A new stock whose history read is killed is read again as new. One with an empty answer is not.
  - [ ] An index and a stock in the same cycle each use their own source.
  - [ ] The bars raise: the price check still ran, and the pass row says FAILED.
  - [ ] With `--stop-when-done` a pass with an unpublished session ends the process.
- [ ] **Update the existing tests** of the bulk mode in `test/unit/data/acquisition/daemon/`, `test_daily_mode_selection_sql.py`, `test_daily_volume_refresh.py`, `test_final_daily_fetch.py` (D2).

**Commit**: `feat: read daily stock bars from Polygon`

### Task 10: `mt data daily market-day` (effort 1)

- [ ] **Add the command** in its own module, registered under `mt data daily`
  - [ ] `--dry-run` reads one session and prints bars read, bars matching an active symbol, active stocks absent, 0 written.
  - [ ] Without it the session is stored through Task 8.
  - [ ] It runs inside `polygon_session`. A date that is no completed session, or is older than `HISTORY`, is refused before the call.
- [ ] **Test it**: the four numbers from the fixture, no write in a dry run, a stored session, both refusals, and a taken lock ending with a message and exit code 1.

**Commit**: `feat: add mt data daily market-day`

### Task 11: Health row `stock bars` (effort 2)

- [ ] **Write `cli/commands/health_daily_sources.py`** with the row `stock bars` and call it in `health.py`
  - [ ] It fails when the last answered session has under `STOCK_BARS_MIN_SHARE` (90%) of the symbols of the one before, or when a session closed longer than `POLYGON_PUBLISH_DELAY` ago is still owed. The text names the session.
  - [ ] It shows how many active stocks had no bar in the last session.
- [ ] **Test it** (integration)
  - [ ] A last session with 89% of the previous one's symbols fails; with 90% it passes.
  - [ ] The stocks with a `PROVIDER_HOLE` gap are counted in the text.
  - [ ] An owed session of two days ago fails. An unpublished newest one does not.

**Commit**: `feat: add the stock bars health row`

### Task 12: The cutover of stage 1 (effort 4)

- [ ] **Write `scripts/cutover_195_prices.py`** (D4, rounded closes; Migration Plan) with the helpers of `cutover_common.py` and `hold_timers`/`release_timers`. Its steps:
  - [ ] Step 1: Refuse while `read_history_weeks` returns a week. Take the Polygon lock.
  - [ ] Step 2: Hold the daily timer, install the release, apply migration 081.
  - [ ] Step 3: Find the bars to repair: prices below $1 more than `ROUNDED_PRICE_OFF` from Polygon's, where Alpaca agrees with Polygon within `PRICE_SOURCES_AGREE`. Polygon's come from `/data/polygon-daily-snapshot`, later sessions from the API.
  - [ ] Step 4: Write `195-prices-{stamp}.csv`, open it again and count it. A rerun uses the first file.
  - [ ] Step 5: Update the four prices, one transaction per session. Volume is not touched.
  - [ ] Step 6: Run the jobs of migration 076 for the rollups, then `mt data caggs rebuild-coverage --verify` for the daily family, and `repair-coverage` if that says so.
  - [ ] Step 7: Release the timer and restart the services.
  - [ ] `--dry-run` prints the bars to repair by year, needs no install, and writes nothing.
  - [ ] `--undo`: old prices back from the file, stock state rows to `eodhd`, the previous version.
- [ ] **Test it** (throwaway database, host commands replaced)
  - [ ] The three-way rule: Alpaca agrees, disagrees, has no bar. A price of $1 or more, and one 0.4% off, stay.
  - [ ] Killed after every step and run again: the end state is that of an undisturbed run.
  - [ ] Repeating the repair changes nothing. `--undo` restores prices and state rows, also when run twice.
  - [ ] It refuses with a week of minute history left, before touching anything.

**Commit**: `feat: add the cutover to Polygon's stock bars`

### Task 13: Close stage 1 (effort 1)

- [ ] **Update the documents**: `reference/daily-price-quality.md` (source, volume rule, rounded prices), `runbooks/100-production-operations.md` (new command, health row, lock message), `.env_sample` and `README.md` (Polygon's key is required), `CHANGELOG.md`
- [ ] **Run the checks**
  - [ ] Unit tier, integration tier, format, lint, types. Compare with Task 1; nothing new fails.
  - [ ] Walkthrough step 1: `mt data daily market-day 2026-12-29 --dry-run` from the worktree against production, which reads only. Note the numbers here.
  - [ ] Walkthrough step 2, first command: `cutover_195_prices.py --dry-run`. Note the bars by year.
- [ ] **Success criteria**
  - [ ] No code of this stage reads a stock's bar from EODHD, except the history of a new stock and `mt data pull 1d`.

**Commit**: `docs: describe the Polygon stock bars`

## In Phase 7, After This Stage's Commit

Release, `scripts/cutover_195_prices.py`, then `sudo mt-run data health`. After the next 00:35 UTC pass every active stock that traded has its bar.
