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
projectState: 'Release 0.32.10 is in production. EODHD supplies the daily stock bars,
  splits, dividends, symbol list and indexes; the nightly checks against Alpaca and
  Polygon run since 0.32.6. The minute migration track ends at 080. The comparison
  of the providers has saved its first morning, 2026-12-31.

  '
dateCreated: 20261231
dateUpdated: 20261231
status: not_started
revision_number: 4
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
- *Which stocks a session read still has to do.* Never new ones: they are read one by one first. Those not stamped in this pass, and those with a `FAILED_RETRYABLE` gap in a session that is owed. So a killed pass resumes, and a session that failed at 00:35 is read again at 12:35.
- *Owed sessions* are those within `HISTORY`, the two years Polygon answers for. A new database therefore fills from there and never asks for a session that must fail.
- *A run limited to some symbols* stores their bars and writes no row to `daily_session_reads`.
- *`bars` in `daily_session_reads`* is the number of stored daily bars of that session whose instrument is not of type `INDEX`. One query counts them, for the migration, the pass and the health row alike. The migration counts only the last `DAILY_REFRESH_TRAILING_SESSIONS` sessions, because older chunks are compressed; the rows before hold null.
- *Gap rows of the sessions read.* One function takes these sessions out of a symbol's gap rows. The other days of each row keep its status, count and time. Then each session without a bar gets its new row. So `force_reset_terminal`, which drops the other days, is not used.
- *`UNKNOWN` gap rows.* Today they send a stock to the read one by one (some 400 active stocks). That ends. Reading a stock's whole history is an answer for each of its days, so the absent ones become `PROVIDER_HOLE`, not `UNKNOWN`. A day the calendar gains later has no `daily_session_reads` row and so is owed. The old rows get their verdict from the hole check of stage 3.
- *A new stock* is one whose history was never answered: no `daily` state row, or no bar and a last attempt that failed. The state row is written in the transaction that stores its bars, so a killed read leaves the stock new. An empty answer counts, so a stock that rarely trades is never read one by one again.
- *A new stock's splits are stored before its bars.* EODHD's volume is already in today's shares. Splits that arrive later would rescale it a second time.
- *Daily state rows without an instrument.* The migration deletes them, except `__bulk_ca__`: they say nothing about a stock we have, and a later listing under that symbol would look as if its history had been read. `AAPL` / `test_provider` goes too.
- *Volume is a whole number in the database.* Each rescale rounds, so a reverse split added and removed can leave a small volume off by up to half of `from/to` shares. The nightly price check corrects that since 2016.
- `mt data daily market-day DATE` without `--dry-run` stores that one session, by the same function as the pass.

**Conventions for all five files**

- Work in the slice's git worktree, `trading-data-195` beside the main checkout. It has an `.env` of its own, no link: the test database URL, the keys of EODHD, Polygon and Alpaca, and a production URL that can only read. Production's cron runs scripts from the main checkout, so the branch is never checked out there.
- Run pytest with `MT_TIMESCALE_TEST_URL` exported from `.env`, quotes stripped, and no other `MT_TIMESCALE_*` variable exported. `MT_TIMESCALE_DB_URL` there is production: read-only queries where a task says so, nothing else. Run the unit and integration tiers separately. Independent parts of a tier may run at the same time.
- Never run a cutover script to see whether it works. Import it (`test/script_loader.py`), or test its functions on a throwaway database. The `--dry-run` and `--check` runs that a task names are the only exceptions: they write nothing to production.
- No test calls a provider. Fixtures are saved real answers, bodies only, in one folder per source with a `README.md`: `test/fixtures/polygon/`, `cboe/`, `treasury/`, `alpaca_actions/`, `eodhd/`. No key in source, logs, errors, fixtures or reports.
- Thresholds are the constants the design names, defined once in `constants.py` with a comment saying where the number comes from.
- Files stay near 300 lines, functions near 50. New code goes into the design's new modules; `cli/commands/data.py` and `daemon/daily.py` only get smaller or call it.
- Migrations are idempotent. The four of this slice (081 to 084) go at the end of `MINUTE_MIGRATIONS` in `market/schema/migrations/minute.py`. `test/unit/test_schema_migrations.py` pins the number of migrations (83 today) and, in another test, the last ID: the task that adds one changes both. Each new one is also added to the other pinned counts and chain tests, and a new table also to `scripts/provision_roles.sql` and the table lists of `test_cold_start.py` and `test_role_privileges.py`.
- **Commit markers** stand where something is complete, working and tested, not after every task. A task without a marker is committed at the next one. At each marker the whole tree works: the pass runs and both tiers pass, also where a new module has no caller yet. Fixtures have a marker of their own. Code is deleted after the marker of what replaces it.
- CI runs only the unit tests, and only on tags. This is intended: the load tests need a database, which CI does not have. The agent runs them in the task that closes a stage (Tasks 13, 25b, 28, 35, 46 and 52), and that run is the gate. No task changes CI.
- The section "In Phase 7" of each file: releasing means tagging and pushing. The stage's cutover script is what installs the release, and nothing installs it before.
- "Note here" means under the task in the task file.
- New files are fully formatted. Edit existing files by hand and check `git diff` for unrelated changes before each commit. `ruff check` and `uv run --extra dev mypy` report nothing new on touched files.
- **Existing tests.** A mechanical update (changed signature, moved name, pinned count or text) is made in the task that causes it. A test changes what it asserts only where a named design decision reverses it, and each such test is noted under the task. The design's table of existing tests and the names below are examples, not a complete list.
- Names of cutover backups, and what a rerun or `--undo` does, are in the design's Migration Plan.

## Tasks

### Task 1: Baseline (effort 1)

- [x] **Record the state before any change**
  - [x] Run the unit and the integration tier.
  - [x] Note the counts and the names of failing tests under this task. Known ones: `test_migration_051_052.py::test_chain_ends_at_052`, `test_cli_lists.py` (`priority1`), and `tuple concurrently updated/deleted` errors in fixture setup, which pass when run again.

*Note:* Baseline on c59d2486. Unit: 6,559 passed, 5 skipped. Integration (one pytest per file, two at a time, because five at a time exhaust the test cluster's 100 connections): 2,076 passed, 110 skipped, 7 failed: `test_cli_lists.py` (2, `priority1`), `test_migration_051_052.py` (`test_chain_ends_at_052`, `test_pre_167_cagg_keeps_the_generic_budget`), `test_policy_advances_head.py` (2, no scheduler advances the head) and `test_cagg_repair_target_next.py::test_readers_unchanged_by_063_and_a_partial_build` (`minute_session_loads` does not exist at that point of the chain).

### Task 2: Real Polygon answers as fixtures (effort 1)

- [x] **Write `scripts/cut_195_fixtures.py`** with one subcommand per source, so files 2 to 4 can add theirs. It writes to `test/fixtures/polygon/`
  - [x] `sessions`: two consecutive sessions from `/data/polygon-daily-snapshot`, cut to some 40 tickers: stocks, sector ETFs, a class share (`BRK.B`), a preferred share, a price below $1, a fractional volume, a ticker in only one of the two.
  - [x] `answers`: the bodies of an empty session (a holiday) and of a 403 (a session older than `HISTORY`), read once from Polygon with the key in the header.
- [x] **Add a README** to the folder: source, session and the command that cut each file
- [x] **Success criteria**
  - [x] Bodies are unchanged apart from being shortened, and hold no key or request header.

*Note:* Polygon serves this key further back than two years (2024-06-03 was answered on 2026-12-31), so the 403 is that of 2021-06-01. A session that is still trading is answered too, with the bars so far: the client therefore never asks before the session has closed (Task 3).

**Commit**: `test: add real Polygon answers as fixtures`

### Task 3: The Polygon client (effort 3)

- [x] **Let `RetryPolicy` name the errors it retries** (`api/http_retry.py`). The default is today's three; no other caller changes.
- [x] **Write `api/polygon.py`** (D1, one client)
  - [x] Move `HISTORY`, `MarketDays`, `MarketDayError`, `DailyBar`, `PolygonDays`, `read_market_day` and `from_polygon_symbol` from `data/quality/polygon_daily.py`, and delete that file. `DailyBar` gains `open`, which `read_market_day` takes from Polygon's `o`.
  - [x] Space the calls by `POLYGON_CALL_INTERVAL` (12.5 s), counted from the last call of the same client. Take the clock and the sleep as parameters.
  - [x] Retry by the table of D1. The key goes only into the header.
  - [x] A session's answer is one of three: bars, "not published yet" (403 or empty, closed less than `POLYGON_PUBLISH_DELAY` ago), or an error. The caller passes the session's close.
- [x] **Update the importers**: `daemon/runner.py`, `data/quality/accuracy.py`
  - [x] The rule that every 403 is an empty day goes from `PolygonDays.read`. The accuracy check gets the new answers: it skips a session that is not published yet, which stays due, and an error reaches its caller.
- [x] **Test it** (`test/unit/api/test_polygon.py`)
  - [x] A 429 is waited out: two of them, then the answer. Also a lost connection.
  - [x] Five refusals in a row raise an error that names path and status and not the key.
  - [x] 403 and an empty list, each for a session closed 23 h and one closed 25 h ago.
  - [x] Calls are spaced, also across two `asyncio.run`.
  - [x] A retry of the default policy does not cover a connection error, as today.
- [x] **Update the existing tests**: `test_polygon_daily.py` moves to the new module. Its `test_a_day_without_bars_or_outside_the_plan_is_empty` is reversed by D1: for a session older than `POLYGON_PUBLISH_DELAY` both answers are now errors. The `Days` fake in `test_accuracy_check.py` returns the new answers.
- [x] **Success criteria**
  - [x] `rg polygon_daily src test scripts deploy` finds nothing.

*Note:* The client is one class, `PolygonClient`; its `read` replaces `PolygonDays.read`, and `PolygonError` replaces `MarketDayError`, because the later stages read more than sessions with it. A session that has not closed counts as not published and is not asked for: Polygon answers it with the bars so far. In `test_accuracy_check.py` the case without daily bars became one that is not published and one that is refused (D1).

### Task 4: One process at a time (effort 1)

- [x] **Write `data/polygon_session.py`** (D1): `polygon_session(database_url, api_key)` opens a connection of its own, holds `POLYGON_LOCK_KEY` on it, yields the client and releases both, also after an error
  - [x] If the lock is taken it raises `PolygonLockHeldError`, naming the holder: process id and application name, from `pg_locks` joined to `pg_stat_activity`. No connection of ours sets an application name today, so this one sets the first words of its command line (`mt data daemon run`).
- [x] **Test it** (integration)
  - [x] A second process finds the lock taken and gets the message with the first one's name. After the first ends, or is killed, the second gets the lock.

**Commit**: `feat: add one Polygon client that one process at a time uses`

### Task 5: Daily state rows name their provider (effort 3)

After this task the stocks' rows say `polygon` while their bars still come from EODHD. Task 9b changes the reading.

- [x] **Add `ProviderType.POLYGON`** and one function that names the provider of a daily row: `polygon` for a stock, `eodhd` for an index until file 2
- [x] **Write migration 081** (Database / Storage Schema, stage 1), in its own SQL module like `session_accuracy_sql.py`. The rename of the stock state rows is a statement of its own there, with a name: Task 12c runs it again after an `--undo`, when the migration counts as applied
  - [x] Create `daily_session_reads` and grant it to the application role.
  - [x] Fill it with every NYSE session up to the newest one that has stock bars, `bars` as the Context Summary says. On an empty database it stays empty.
  - [x] Delete the leftover row `AAPL` / `daily` / `test_provider`, and the daily rows whose symbol has no instrument, except `__bulk_ca__`.
  - [x] Rename the daily rows of all instruments that are not of type `INDEX` to `polygon`, listed or delisted. `__bulk_ca__` stays as it is.
  - [x] Create the partial unique index on `symbol` for `daily` rows.
- [x] **Change every reader and writer of these rows in the same commit**
  - [x] `update_data_gaps` has no default provider; all callers pass one: both calls in `daemon/daily.py` (`_do_daily_symbol` and the bulk read) and `calendar_reconcile.py` for a daily row by the function above, `scripts/minute_restore_gaps.py` its minute provider.
  - [x] `pending_daily_symbols` and `iter_active_instruments` join the one daily row of a symbol without naming a provider. `iter_active_instruments` does so only for `daily`; for another granularity its join stays as it is, because a symbol can have several minute rows.
  - [x] `calendar_reconcile.py` accepts `polygon`.
  - [x] Look for others with `rg "'eodhd'|ProviderType.EODHD" src scripts`. Minute rows, the monthly rounds, the mark `__bulk_ca__` (`ca_update_due`, `_advance_ca_sentinel`) and the `source` of splits and dividends keep `eodhd` until stage 4.
- [x] **Test it** (integration)
  - [x] The migration on a database with stock, index, delisted, orphan, `__bulk_ca__` and `test_provider` rows, run twice. An index bar is not counted in `bars`; the sixth newest session has null.
  - [x] A second daily state row for a symbol is refused by the database.
  - [x] A stock's pass stamps its `polygon` row and creates no second one.
- [x] **Update the existing tests**: those that seed daily rows, such as `test_calendar_gap_reconcile.py` and `test_update_data_gaps.py`, and the pinned member count in `test_provider_types.py`. `test_chain_ends_at_052` in `test_migration_051_052.py` loses its last assertion, that 052 is the newest migration: `test_schema_migrations.py` pins the newest one.

*Note:* Decided: `calendar_reconcile.py` passes the provider of the row it read, for daily rows too. The unique index makes that the same as asking `daily_provider`, and it can never create a second row.

*Note:* Decided: on a table that already has rows the migration's fill does nothing, so running it again never marks an owed session as answered.

**Commit**: `feat: name the daily provider of each symbol`

### Task 7: The one writer of splits (effort 4)

- [x] **Write `data/adjustment/split_store.py`** (D3, volume in today's shares)
  - [x] A pure function gives the factor of a day: the product of `to/from` of the splits after it.
  - [x] The store function takes one symbol, the splits to add or change and the dates to remove, each split with its source. In one transaction under the `(symbol, daily)` lock it writes them and multiplies each stored volume by new factor over old, rounded. Days with a quotient of 1 are not touched.
  - [x] It raises for a split whose ex-date has not come (New York date). The callers leave such splits out first, so one of them does not stop the others.
  - [x] Compressed chunks are updated as in `price_check.py`, which lifts the decompression limit for its transaction.
- [x] **Write all splits through it**
  - [x] `ingest.upsert_splits`. It leaves out splits whose ex-date has not come, and so does not depend on what the provider announces.
  - [x] `split_refresh.store_split_history`. The rules for what is accepted and removed stay; the turn is stamped in the same transaction.
  - [x] `price_check.py` needs no change. Confirm that it still finds the symbols by `splits.fetched_at`.
- [x] **Test it** (unit for the factor, integration for the store)
  - [x] A split added, then read again, then corrected, then removed: the volumes end as they began. Use volumes the ratios divide.
  - [x] The same with a 1-for-20 reverse split and volumes it does not divide: the difference is within the stated rounding.
  - [x] Bars before 2016 and in a compressed chunk are rescaled. Bars from the ex-date on are not.
  - [x] An error after the split is written leaves split and volumes as they were.
  - [x] The minute volume rule gives the same verdict for a session before and after a later split.
- [x] **Update the existing tests**: `test_split_refresh.py` and `test_price_check.py` now see rescaled volumes (D3).
- [x] **Success criteria**
  - [x] `rg "INSERT INTO splits|DELETE FROM splits|UPDATE splits" src` finds only `split_store.py` and the migrations. The move of a ticker's rows builds its SQL from a table list and is not a match.

*Note:* Decided: `test_split_refresh.py` and `test_price_check.py` asserted no volume, so no assertion changed; the first got one case that follows the volume.

*Note:* Decided: the runner passes the New York date to the refresh, and a bulk split whose ratio is not positive is skipped like any other malformed entry.

**Commit**: `feat: rescale stored volume whenever a split changes`

### Task 8a: Store one stock's bars of the sessions read (effort 3)

Number 6 is not used: that task is the first item here.

- [x] **Add `counts_attempt` to `update_data_gaps`** (D2, "No attempt is counted"), true by default. When false, no attempt is added and no row becomes `RETRY_EXHAUSTED`
- [x] **Add the function that takes sessions out of a symbol's gap rows** to `data/gaps/daily_gap_reconcile.py`, whose `_replace` already writes a row's remaining ranges with the row's own state
- [x] **Write the per-stock part of `data/acquisition/daemon/market_days.py`** (D2, "What is written" and "Gaps"): one transaction under the stock's lock
  - [x] The bars of all sessions read, volume times the factor of Task 7, rounded; `first_data_date`; the delisted date as today.
  - [x] The sessions read leave the gap rows. Then one `update_data_gaps` call for each session without a bar, by the table of D2, with `counts_attempt=False`. A stock with a bar in every session gets one call for the newest, which stamps its state row.
- [x] **Test it** (integration)
  - [x] Ten failed calls with `counts_attempt=False` leave `FAILED_RETRYABLE` and the count unchanged; with true the fifth still exhausts the row.
  - [x] A stock absent from a session's answer gets a `PROVIDER_HOLE` gap. Absent from the same five sessions in six passes, it stays `PROVIDER_HOLE`.
  - [x] A bar for one day inside a `PROVIDER_HOLE` row and one inside a `RETRY_EXHAUSTED` row of five days: that day is gone, the other four keep status, count and time.
  - [x] A `FAILED_RETRYABLE` row of three days, one of them now answered without a bar: that day is `PROVIDER_HOLE`, the other two stay as they were.
  - [x] A bar of a day before a stored split is stored in today's shares.

*Note:* The helpers that write a symbol's bars and dates moved from `daemon/daily.py` to `daemon/daily_bars.py`, because `market_days.py` needs them and `daily.py` will import it.

*Note:* The call for the newest answered session always comes last, also when another session had no bar, so that the state row says how the newest one ended. Otherwise a stock absent on Monday and present on Friday would read `empty`.

### Task 8b: Read whole sessions (effort 3)

- [x] **Write the walk in `market_days.py`** (D2, "What is read")
  - [x] Which sessions to read: the last `DAILY_REFRESH_TRAILING_SESSIONS` completed NYSE sessions, and up to `DAILY_OWED_SESSIONS_PER_PASS` older owed ones, newest first.
  - [x] Which stocks still have to be done, by the rule in the Context Summary, never an instrument of type `INDEX`. New stocks are left out and counted.
  - [x] Read the sessions before the first write. If the newest is not published yet, write nothing and report the pass as incomplete.
  - [x] A session that fails does not stop the others. In its transaction (Task 8a) each stock also gets a `FAILED_RETRYABLE` gap for every failed session, by `update_data_gaps` with `counts_attempt=False`.
  - [x] When no stock is left to do, write the rows of `daily_session_reads`, with `bars` from the one counting query of the Context Summary (Task 5), not the number of bars Polygon sent. A new stock whose own read failed does not hold them back. Then raise if a session had failed, so that the step counts as failed.
- [x] **Test it** (integration, Polygon served from the fixtures)
  - [x] Polygon refuses or returns nothing for the newest session: no error, symbols not stamped, read at the next firing.
  - [x] The same for a session two days old: the step fails, its stocks get `FAILED_RETRYABLE`, and the next firing asks for it.
  - [x] That session fails ten passes in a row, then Polygon answers: it is read, and no gap was ever `RETRY_EXHAUSTED`.
  - [x] A pass killed half way resumes with the symbols left, and only then the session counts as answered. The same when one of its sessions had failed.
  - [x] A run limited to two symbols leaves the session owed.
  - [x] A stock without a state row is not touched, even if the answer has its bar.
  - [x] Polygon's answer has bars of symbols we do not have, and an index bar is stored for that day: `bars` counts neither.
  - [x] 25 owed sessions: 20 in the first pass, the rest in the next. A session older than `HISTORY` is not asked for.

*Note:* The queries for the remaining work are in `daemon/session_work.py`, the walk in `market_days.py`; both stay under 300 lines.

*Note:* When a repeated read of an answered session fails, the step fails but the stocks keep their verdicts: the first answer still holds, and after the session leaves the last five nobody would ask again.

*Note:* A stamp older than the newest `answered_at` does not count while a session is owed. Otherwise the sessions beyond the first 20 would be marked as answered at the second firing without being stored.

*Note:* The caller raises for failed sessions (`WalkReport.raise_if_failed`), so that `run_daily_cycle` can finish its report first.

**Commit**: `feat: store daily stock bars by whole sessions`

### Task 9a: The runner's steps, and one client for all of them (effort 3)

The bars still come from EODHD after this task.

- [x] **Change the runner's `_loop`** (Data Flow). `Runner` gets one new parameter, a factory for the Polygon session. Its default opens nothing, like the defaults of the price check and the symbol list, so the tests that build a `Runner` without it stay as they are; `daemon_run` always passes `polygon_session`
  - [x] The daily pass opens the session once around the cycle, the price check and the accuracy check, and hands the client to the price check function as an argument. `run_daily_cycle` gets it in Task 9b, where it first needs it. `make_price_check_fn` makes no `PolygonDays` of its own and no longer reads the key.
  - [x] Each step runs in its own `try`. A step that raises is logged and the later ones run. `_check_prices` no longer swallows the error. So the price check also runs after a failed cycle.
  - [x] The pass row is closed after the last step. It is FAILED if one raised, and `detail` names the step and the error's type (`daily cycle: RuntimeError`). It has no error text, which could hold an address with a key.
  - [x] The one exception is a taken lock: it closes the pass as FAILED with the lock error's own message, which names only the holder. The next firing tries again.
- [x] **Ask for the key in `daemon_run`** (`cli/commands/data.py`), beside its check of the database URL: a run with the daily granularity and without `MT_POLYGON_API_KEY` ends with a message and exit code 1
- [x] **Test it**
  - [x] The cycle raises: the price check still ran, the pass row says FAILED. The accuracy check raises: the same.
  - [x] The lock is taken: no step ran, the row says FAILED and names the holder.
  - [x] The price check and the accuracy check get the client of the pass. `daemon run --daily` without the key is refused; `--minute` is not.
- [x] **Update the existing tests**: `test_runner_pass_runs.py`, where the detail `RuntimeError` gets the step's name. `test_runner_histories.py`: its case without a Polygon key goes, because the pass now needs the key (D1); in its place the accuracy check gets the client it was given; its other call of the price check function gets the new argument. The `runner_class` fixture of `test_daemon_run_scope.py` sets `MT_POLYGON_API_KEY`, because `test_a_daily_run_takes_symbols` runs with `--daily` (D1), and so do the integration tests that start `mt data daemon run` with the daily granularity: `test_daemon_run.py`, `test_daemon_list_drains.py`, `test_auto_extend_daemon.py`, `test_runner_ca_update.py`, `test_daemon_concurrency.py`.

*Note:* The price check and the accuracy check stay one step, `price check`, as they are one function. Inside it an error in the first no longer stops the second. An error while the Polygon session opens that is not a taken lock also fails the pass, as `Polygon session: OperationalError`.

*Note:* The five integration tests set the key only when the environment has none, so a live run uses the real one.

**Commit**: `feat: run every daily step and record a failed one`

### Task 9b: The daily cycle reads by session (effort 3)

- [x] **Change `run_daily_cycle`** (`daemon/daily.py`). It gets the Polygon client as a required keyword argument, `polygon`, and the runner passes it. The choice between the two ways of reading is made per symbol, no longer once for the whole list
  - [x] First the new stocks and, until file 2, the indexes: the per-symbol read from EODHD. Then the stocks with an answered history: Task 8b.
  - [x] A new stock's splits are read and stored first, through `split_refresh`. Its bars, its gap rows and its state row, named `polygon`, follow in one transaction. Days EODHD does not have become `PROVIDER_HOLE`.
  - [x] An owed or failed session is work, also when every symbol is stamped: `nothing_actionable` is then false.
  - [x] An error in one way of reading does not stop the other. The cycle raises at the end.
  - [x] An unpublished newest session closes the pass as INCOMPLETE.
- [x] **Test it**
  - [x] A stock added in stage 1: its history comes from EODHD, it has one daily state row, `polygon`, and the next pass reads it from Polygon.
  - [x] A new stock with a split in its history: the volume before the split equals EODHD's, before and after the next split refresh.
  - [x] A new stock whose history read is killed, also between its splits and its bars, is read again as new. One with an empty answer is not.
  - [x] An index and a stock in the same cycle each use their own source.
  - [x] No new stock and no index, and an EODHD client that fails on every request: the pass is COMPLETE. An old `UNKNOWN` gap row does not change that.
  - [x] With `--stop-when-done` a pass with an unpublished session ends the process.
- [x] **Update the existing tests** (D2). After this task only `test_daily_mode_selection_sql.py` still uses a name that Task 9c deletes
  - [x] Every direct call of `run_daily_cycle` passes a client: `test_daily.py`, `test_daily_completion_flag.py`, `test_daily_cycle_work_gating.py`, `test_review_fixes_912.py`. The fakes of it accept the argument: `RecordingDailyCycle` in `_harness.py`, those in `test_runner_sigterm.py`, `load/test_146_part1_nfrs.py` and `load/test_146_part2_nfrs.py`, and any other that names its arguments.
  - [x] `test_daily_bulk_eod.py` goes: it reads in bulk through `run_daily_cycle`.
  - [x] `test_daily_completion_flag.py` keeps its cases and tests the session walk in place of `_run_steady_state_cycle`: a full walk is complete; a stop before the read, a failed read and a stop between symbols are not. Its import of `DailyMode`, its patch of `_select_daily_mode` and the text at its head that names the old function go.
  - [x] `test_steady_state_preserves_unactionable_counts` in `test_review_fixes_912.py` patches the session walk, no longer the mode, and its docstring says so. `test_warnings_name_the_right_cause` patches the query for owed sessions with none. The rest of that file stays.
  - [x] In `integration/`, `test_the_nightly_pass_rereads_the_trailing_sessions` (`test_daily_volume_refresh.py`) and the helper `_bulk` (`test_final_daily_fetch.py`) call the session walk with a fake client.
  - [x] `test_daily_cycle_work_gating.py` patches `_select_daily_mode` and `_run_steady_state_cycle`. It patches the session walk instead, and the query for owed sessions.
  - [x] D2 reverses two of its cases, `test_drained_scope_makes_no_provider_call` and `test_all_unactionable_scope_terminates_without_provider_call`: `nothing_actionable` is true only while no session is owed. Each keeps its assertion with no owed session and gets a second case with one, where it is false.

*Note:* `run_daily_cycle` was split into functions of its own while it changed. A verbose run now prints a line per stock of the session read too.

*Note:* A stock without a trading calendar and an unknown symbol are left out of the session read, as they are of the read one by one.

*Note:* Bars of a new stock are read one by one in the pass that finds it, so a session owed in that pass is counted without its Polygon bar. The re-read of the trailing sessions stores it in the next pass.

*Note:* In `test_daily_completion_flag.py` a failed read raises, so the pass is recorded as FAILED; the test says that. Its two cases of a helper that stopped or finished are now the same cases as those of the walk, because the whole of `run_daily_cycle` is driven.

**Commit**: `feat: read daily stock bars from Polygon`

### Task 9c: The bulk reading goes (effort 1)

- [x] **Delete the bulk reading of EODHD** from `daemon/daily.py` and what only it used: `_run_steady_state_cycle`, `_bulk_eod_url`, `_bars_by_symbol`, `_fetch_trailing_sessions`, `_trailing_session_dates`, `_select_daily_mode`, `_WARM_OUTCOMES`, `DailyMode` in `constants.py` with the words "same pattern as DailyMode above" in the docstring of `FetchEntryPoint`, and the imports left over. `EODHD_BULK_EOD_BASE_COST` stays for the bulk splits.
- [x] **Delete the last test of the deleted functions**, `integration/test_daily_mode_selection_sql.py`
- [x] **Success criteria**
  - [x] `rg` for each deleted name over `src`, `test`, `scripts` and `deploy` finds nothing.
  - [x] `rg "eodhd_get\(" src/manta_trading/data/acquisition` finds one call, the one in `_do_daily_symbol`. It serves new stocks, `mt data pull 1d` and, until file 2, the indexes.

**Commit**: `refactor: delete the bulk reading of EODHD`

### Task 10: `mt data daily market-day` (effort 1)

- [x] **Add the command** in `cli/commands/market_day.py`, in a new command group `mt data daily`, added to `data_app` with `add_typer` in `cli/commands/data.py`
  - [x] `--dry-run` reads one session and prints bars read, bars matching an active symbol, how many of those are not stored, active stocks absent, 0 written.
  - [x] Without it the session is stored through Task 8b.
  - [x] It runs inside `polygon_session`. A date that is no completed session, or is older than `HISTORY`, is refused before the call.
- [x] **Test it**: the five numbers from the fixture, one of them after a stored bar was deleted, no write in a dry run, a stored session, both refusals, and a taken lock ending with a message and exit code 1.

*Note:* Polygon is asked once, and its answer is stored by `store_answers`, split off from `store_sessions` of Task 8b. The dry run does not read `daily_session_reads`, so it also runs before migration 081. A new stock is left out and counted: the pass reads its history first.

### Task 11: Health row `stock bars` (effort 2)

- [x] **Write `cli/commands/health_daily_sources.py`** with the row `stock bars` and call it in `health.py`
  - [x] It fails when the last answered session has under `STOCK_BARS_MIN_SHARE` (90%) of the symbols of the one before, or when a session closed longer than `POLYGON_PUBLISH_DELAY` ago is still owed. The text names the session.
  - [x] It shows how many active stocks had no bar in the last session.
- [x] **Test it** (integration)
  - [x] A last session with 89% of the previous one's symbols fails; with 90% it passes.
  - [x] The stocks with a `PROVIDER_HOLE` gap are counted in the text.
  - [x] An owed session of two days ago fails. An unpublished newest one does not.

*Note:* The numbers of bars compared are those that `daily_session_reads` holds.

**Commit**: `feat: add mt data daily market-day and the stock bars health row`

### Task 12a: What the cutovers share (effort 2)

- [x] **Write `scripts/cutover_195_common.py`**, which the four cutovers of this slice share, on top of `cutover_common.py`
  - [x] Hold and release: `hold_timers` of `upgrade_production.py`, and `release_all` of `cutover_180_alpaca_minutes.py`. The second starts every enabled timer that is not active, so a rerun also starts what a killed run left stopped.
  - [x] Each cutover ends by writing its report `project-documents/user/notes/{stamp}-195-{name}-cutover.md`, as `cutover_180` does, with PASS or FAIL. The names are `prices`, `indexes`, `holes` (the filling of stage 3), `corporate-actions` and `remove`. An `--undo` writes one too, with UNDONE. `require_passed(name)` refuses unless the newest report of that name says PASS. That is how a later stage knows that an earlier one is done.
  - [x] One function gives a run its `{stamp}`, UTC as `%Y%m%dT%H%M%SZ`, for the report and for the backup files. The report's name begins with it, so the last name is the newest report.
  - [x] Backup files and folders: written under a temporary name and renamed when complete. One function finds *the backup in force* of a name: the oldest whose `{stamp}` is later than that of the cutover's newest UNDONE report, or the oldest of all if there is none. A run that finds one uses it and writes none, whether the run before was killed, failed or passed. So the values from before the first write are never replaced, and a cutover after an `--undo` saves them anew. `--undo` reads the backup in force; if there is none, it says that there is nothing to undo and changes nothing.
  - [x] Rollups: `CALL run_job` for the three jobs of migration 076, found by view name and empty `start_offset` as `cutover_069_coverage_history.py` does. They cover all of history and stop before the open period. Then `mt data caggs rebuild-coverage --family daily --verify`, and `repair-coverage --family daily` if that reports a difference.
- [x] **Test it** (host commands replaced)
  - [x] `require_passed`: no report, the newest says PASS, FAIL and UNDONE, and a PASS older than an UNDONE.
  - [x] A backup stopped while it was written leaves no file under the final name. A rerun uses the finished one, also after a FAIL and after a PASS. After an UNDONE a new one is written, and the next `--undo` reads that one.
  - [x] `release_all` starts a timer that a killed run left stopped, and not a disabled one.

*Note:* A run closes its Polygon session before the timers start again: a pass that is due starts at once and would find the lock taken.

### Task 12b: Which prices are repaired (effort 2)

- [x] **Write the repair rule** (D4, rounded closes) in `scripts/cutover_195_price_rule.py`, as pure functions over the stored, Polygon's and Alpaca's bars
  - [x] It covers 2021-12-22 to the last session. A bar is repaired when at least one of its four stored prices is below $1 and more than `ROUNDED_PRICE_OFF` from Polygon's, and Alpaca agrees with Polygon within `PRICE_SOURCES_AGREE` on every price of the bar that is off by that much.
  - [x] Then all four prices become Polygon's, so that they fit each other.
- [x] **Write the reading** in `scripts/cutover_195_prices.py`: Polygon's bars from `/data/polygon-daily-snapshot` (`{session}.json.gz`, one grouped answer each), later sessions from the API. Alpaca's come from `TradedBarsClient.fetch`, only for symbols with such a price, `ALPACA_SYMBOLS_PER_REQUEST` at a time
- [x] **Add `--dry-run`**: it prints the bars to repair by year. It needs no install and writes nothing. It reads the sessions after the snapshot from Polygon and so takes the Polygon lock: if a pass holds it, the dry run ends with the lock message. It does not look at `read_history_weeks`: the minute history may still be loading
- [x] **Test it**
  - [x] The three-way rule: Alpaca agrees, disagrees, has no bar. A bar with every price at $1 or more, and one with every price within 0.4%, stay. A bar with one price that is off gets all four of Polygon's; one with two that are off, of which Alpaca confirms one, stays.
  - [x] A bar from before 2021-12-22 is not looked at.
  - [x] `--dry-run` runs with a week of minute history left, but not while the lock is held, and leaves the database as it was.

*Note:* The reading is in `cutover_195_price_bars.py` beside the script, so that no file grows past 300 lines. `daily_ohlcv` keeps four decimals, so prices are compared rounded to four; without that a bar Polygon gives as 0.00015 would be repaired again on every run.

*Note:* The dry run against production on 2026-12-31: 2021: 203, 2022: 8,965, 2023: 10,884, 2024: 11,007, 2025: 9,136, 2026: 14,665, in all 54,860 bars; it took five minutes.

### Task 12c: The cutover of stage 1 (effort 3)

- [x] **Write the steps of `scripts/cutover_195_prices.py`** (Migration Plan). It takes the release tag
  - [x] Step 1: Refuse while `read_history_weeks` returns a week. Open one `polygon_session` for the whole run.
  - [x] Step 2: Hold the timers, install the release, apply migration 081. Then run its named rename of the stock state rows (Task 5) once more: after an `--undo` the migration counts as applied.
  - [x] Step 3: Find the bars to repair (Task 12b).
  - [x] Step 4: Write `195-prices-{stamp}.csv`, open it again and count it, unless one is in force.
  - [x] Step 5: Set the prices, one transaction per session, with the decompression limit lifted as in `price_check.py`. Volume is not touched.
  - [x] Step 6: The rollups.
  - [x] Step 7: Restart the services and release the timers, also after an error. Then write the report `prices`.
  - [x] `--undo PREVIOUS_TAG`: old prices back from the file in force, stock state rows to `eodhd`, then `install` with that tag, and the report with UNDONE.
- [x] **Test it** (throwaway database, host commands replaced)
  - [x] Killed after every step and run again: the end state is that of an undisturbed run.
  - [x] Repeating the repair changes nothing. `--undo` restores prices and state rows, also when it was killed half way and run again. After an UNDONE it changes nothing.
  - [x] It refuses with a week of minute history left, before touching anything.
  - [x] An `--undo`, then the cutover again: the state rows say `polygon`.
  - [x] A price in a compressed chunk is repaired.

*Note:* A bar that a rerun finds and the file in force does not hold stays as it is and is counted in the report: an undo could not bring it back.

*Note:* `--undo` refreshes the rollups too, before it installs the previous release.

**Commit**: `feat: add the cutover to Polygon's stock bars`

### Task 13: Close stage 1 (effort 1)

- [x] **Update the documents**: `reference/daily-price-quality.md` (source, volume rule, rounded prices), `runbooks/100-production-operations.md` (new command, health row, lock message; a session Polygon never answers keeps the step and the row `stock bars` on FAIL by intent, while all other sessions are stored), `.env_sample` and `README.md` (Polygon's key is required), `CHANGELOG.md`
- [x] **Run the checks**
  - [x] Unit tier, integration tier, format, lint, types. Compare with Task 1; nothing new fails.
  - [x] `test/load/test_167_data_status_nfr.py`: the status read stays under its 3.9 s. `test_146_part1_nfrs.py` and `test_146_part2_nfrs.py`, whose fakes Task 9b changed.
  - [x] Walkthrough step 1: `mt data daily market-day 2026-12-29 --dry-run` from the worktree against production, which reads only. Note the numbers here.
  - [x] Walkthrough step 2, first command: `cutover_195_prices.py --dry-run`. Note the bars by year.
- [x] **Success criteria**
  - [x] No code of this stage stores a stock's bar from EODHD, except the history of a new stock and `mt data pull 1d`. The symbol-list update still reads EODHD's closes to compare them when a ticker was reused (`reused_tickers.py`), until stage 4. The `rg` of Task 9c and the pass with a failing EODHD client (Task 9b) show it.

*Note:* Unit tier: 6,604 passed, 5 skipped after one test was updated: `mt data daily` is a group now (D2), so the old test that the name does not exist checks instead that `mt data daily SYMBOL` fails.

*Note:* Integration tier: 2,169 passed, and only failures of Task 1's baseline (`priority1` lists 2, budget of the pre-167 aggregate 1, partial build of 063 1, `policy_advances_head`). In the first run the test cluster ran out of shared memory segments near the end; the files concerned passed when rerun.

*Note:* Fault found by the tier and fixed here: `answered_at` came from the server's clock and the stamps from this host's. With the host 3 ms ahead, the next walk skipped the last stock and counted its owed sessions as read. `mark_answered` now writes a time later than every stamp; tested.

*Note:* Status read: median 1.94 s of 3.9 s. Both 146 load tests pass.

*Note:* Walkthrough step 1 against production, 2026-12-31: 12,630 bars read; 11,418 match an active stock, 2 of them not stored (ANTC, YANT); 622 active stocks absent; 0 written.

*Note:* Walkthrough step 2, dry run, 2026-12-31: 2021: 203, 2022: 8,965, 2023: 10,884, 2024: 11,007, 2025: 9,136, 2026: 14,665, in all 54,860 bars.

*Note:* `140-arch` also described the bulk reading as the steady state; amended here.

**Commit**: `docs: describe the Polygon stock bars`

## In Phase 7, After This Stage's Commit

Release, `scripts/cutover_195_prices.py`, then `sudo mt-run data health`. After the next 00:35 UTC pass, `sudo mt-run data daily market-day {last session} --dry-run` must say that 0 matching bars are not stored: every active stock that traded has its bar.
