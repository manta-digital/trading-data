---
docType: tasks
slice: minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023
project: trading-data
lld: user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md
parent: user/architecture/140-slices.data-quality-operations.md
dependencies:
- 178
- 179
projectState: Release 0.32.2 is in production. Slice 179's restore of the EODHD minute
  history through 2026-12-04 is running there. No minute bar is stored from 2026-12-07
  on, those sessions have UNKNOWN gap rows, and the minute timer is disabled. The
  minute migration track ends at 073.
dateCreated: 20261226
dateUpdated: 20261226
status: complete
turns: 93
promptTokens: 4575825
cachedTokens: 3972344
cacheWriteTokens: 603419
completionTokens: 87564
durationSeconds: 764.5
costUsd: 7.72895
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 7.7289505
    completionTokens: 87564
---

# Tasks: Minute Bars From Alpaca Trades

## Context Summary

- Working on slice 180. It delivers:
  - one-minute bars built from Alpaca's trades, for every session from 2026-12-07 on and then back to 2023-06-20;
  - a nightly minute pass at 01:25 UTC that loads new sessions and works through the history;
  - migration 074, a health row, and the removal of the EODHD intraday fetch;
  - `scripts/cutover_180_alpaca_minutes.py`, one resumable command that releases it and loads the first sessions.
- The design (`lld` above) is the contract: decisions D1 to D12 and the Test Cases. This file names the decision a task implements and does not repeat it. Read that decision before starting the task.
- Depends on slice 178 (the volume check, merged) and slice 179 (the `provider` column and the restored history, merged). Building and testing need no production data.
- Effort: 4/5. One slice branch, created from the target before Task 0 under the Git Rules (not a task).
- No task here writes to production. The release and the loads run after the code review (Phase 7) and are listed at the end.
- Next planned slice: none in this plan (181 is deprecated).

**Decided during the breakdown** (where the design said otherwise, it is updated)

- The ledger holds each session's span (`span_start`, `span_end`), so the refresh job does not work the span out again in SQL. It has no `requests` column: after a stopped pass the figure would be wrong. The `pass_runs` detail gives the requests of each pass.
- A refetch also renews the ledger row's `published_at`. The refresh job stamps a row only if that value is still the one it read, so a refetch made while the job runs is not lost.
- `mt data refetch` and `pull` for `1m` fetch first, then stage and publish in one transaction. A killed one leaves nothing staged.
- The refresh job first runs 10 minutes after the migration. On the test cluster a job that starts at once collides with the setup of throwaway databases ([#96](https://github.com/manta-digital/trading-data/issues/96)).
- The job refreshes the current week's open `minute_coverage` bucket too. Probed on TimescaleDB 2.29.1: a refresh whose window covers the open bucket fills it, unlike the policy. Each later session refreshes that bucket again.
- Health judges a session after its minute firing (01:25 UTC) and the daily firing that follows it (12:35 UTC) have both finished. At the first daily firing after the close (00:35 UTC) the daily volume is not final, and the volume row would fail every night.
- The nightly metadata backup leaves out both staging tables, which can hold over ten million rows. It keeps the ledger.
- Without dates, `mt data refetch 1m` and `pull 1m` rebuild the sessions the ledger lists as `loaded` or `replaced`. With dates, a session in the range that is not listed so is refused by name before anything is fetched.
- `daemon run` with a symbol scope and without `--daily` runs both granularities today. It is refused as `--minute` is, and the message says to add `--daily`.
- A pass that ends on a provider failure, which is every client error except a refused key, records `PROVIDER_UNAVAILABLE`; one that could not get the publish lock `INCOMPLETE`; a refused key or an unexpected error `FAILED`. Each exits 3. One stopped by `SIGTERM` or its time limit records `INCOMPLETE` while a due session is left, and exits 0.
- What nothing else calls goes with the EODHD fetch: `gaps/actionable_gap_selector.py`, `scripts/probe_eodhd_chunk_size.py` and `scripts/capture_eodhd_fixture.py`. `compute_missing_minute_sessions` stays.
- The 10-day staleness and refresh windows keep their values; only their explanations change.

**Conventions**

- Run pytest with `MT_TIMESCALE_TEST_URL` exported from `.env`, quotes stripped, and no other `MT_TIMESCALE_*` variable exported. Run the unit and integration tiers separately. The other database URLs in the checkout's `.env` are production: never migrate, load or refetch against them here.
- Production's backup cron runs the scripts in the main checkout. Work in a separate clone or git worktree, so that the branch is never checked out there.
- Never run a cutover or install script to see whether it works. Import it, or test its functions.
- No key in source, logs, fixtures or reports. Fixtures hold response bodies and, where a test needs them, the `x-ratelimit-*` headers; never request headers.
- Scripts are not a package. Tests load them with `test/script_loader.py`. No new test file has the basename of one in another tier.
- Integration tests run the refresh job with `CALL run_job(<id>)` on a connection of their own. They do not wait for the scheduler.
- Fixed values are named constants with a comment saying where the number comes from, each defined once in `constants.py`. Files stay near 300 lines, functions near 50.
- New files are fully formatted. Edit existing files by hand and check `git diff` for unrelated changes before each commit. `ruff check` and `uv run --extra dev mypy` report nothing new on touched files.
- Existing tests: a mechanical update (a changed signature, a moved name, a pinned set, count or text) is made in the task that causes it. A test changes what it asserts only where a named design decision reverses it; note each such test under the task. Tests named below are examples, not a complete list.

## Tasks

### Task 0: Baseline (effort 1)

- [x] **Record the state before any change**
  - [x] Run the unit tier and the integration tier. Independent parts may run at the same time.
  - [x] Write the counts and the names of failing tests as a note under this task. Known ones: `test_cutover_267.py::TestVerifyMigrateTarget` (2) without a database URL, `test_migration_051_052.py` (3), and `tuple concurrently updated/deleted` errors in fixture setup, which pass when run again.

**Notes**

> Base 2e436327, run in a clone. Unit: 6602 passed, 5 skipped. Integration, one file at a time: 1933 passed, 128 skipped, 8 failed.
>
> Failing before any change: `data/test_tick_status_cli.py::test_an_unreachable_tick_database_exits_4` (2), `test_cli_lists.py` `priority1` (2), `test_migration_051_052.py` (`test_chain_ends_at_052`, `test_pre_167_cagg_keeps_the_generic_budget`), `test_policy_advances_head.py::TestPolicyAdvancesHeadUnaided` (2).

### Task 1: Real Alpaca responses as fixtures (effort 2)

- [x] **Extend `scripts/cut_minute_volume_fixtures.py`** to cut answers of the many-symbol endpoint, `GET /v2/stocks/trades`, into `test/fixtures/alpaca_trades/`. The free key from `.env` is enough.
  - [x] One batch of at least three symbols, in two or more pages, with a symbol whose trades cross a page boundary and one without trades.
  - [x] Whole minutes that hold: a round lot and an average-price trade outside its range; odd lots only; average-price trades only; an official close report only; a canceled or a corrected trade. Where the day has no such minute, take the trades from another session and say so in the README.
  - [x] The HTTP 400 body for a batch with a malformed ticker, and the `x-ratelimit-*` headers of a normal answer.
- [x] **Add the fixtures' README**: symbol, session, span and the command that cut each file
- [x] **Success criteria**
  - [x] Each body is valid JSON with the `trades` object by symbol and `next_page_token`, unchanged from Alpaca apart from being shortened.
  - [x] `grep -riE "apca|key-id|secret" test/fixtures/alpaca_trades` finds nothing.

**Notes**

> Decided: `--many-symbols` cuts only these files and needs no database, so the slice 178 fixtures are not touched. The day has no corrected trade; Task 2 builds one from a real trade.

**Commit**: `test: add real Alpaca many-symbol trade responses`

### Task 2: From trades to bars (effort 2)

- [x] **Add `MinuteProviderName.ALPACA`** (`alpaca`) in `data/historical_minute/provider.py`. `build_minute_provider` raises for it until Task 22 removes that function.
- [x] **Write `data/historical_minute/trade_bars.py`** (D2), pure
  - [x] The conditions that may not set a price, and the odd-lot condition, are constants. Volume uses `counts_toward_volume`.
  - [x] An accumulator takes trades page by page and keeps only per-minute state for each symbol. A minute keeps separate prices for the three kinds of trade, because a better kind can arrive later.
  - [x] The minute is the timestamp cut in UTC, not rounded.
  - [x] A bar whose prices come from the third kind has `OffTape.ALL`, every other bar 0.
- [x] **Test it** in `test/unit/data/historical_minute/test_trade_bars.py`, with Task 1's fixtures
  - [x] Round lot plus an average-price trade outside its range: prices from the round lot, volume from both, mark 0.
  - [x] Odd lots only: prices from them, mark 0. Average-price trades only: the bar is stored with all four prices marked.
  - [x] Only an official close report: no bar. Canceled or incorrect: not counted. Corrected: counted.
  - [x] An extended-hours trade (`T`) sets prices. A trade in the last nanoseconds of a minute stays in it.
  - [x] The same trades split over pages at any point give the same bars.

**Notes**

> `_parse_trade` is now `parse_trade`, so tests read the fixtures with the client's own parser (`test/alpaca_trades_support.py`).

**Commit**: `feat: build minute bars from trades`

### Task 3: Ticker spelling (effort 1)

- [x] **Write `data/historical_minute/alpaca_symbols.py`** (D8): one function from our ticker to Alpaca's, or `None` where there is no valid spelling
- [x] **Test it** in `test/unit/data/historical_minute/test_alpaca_symbols.py`
  - [x] Every row of D8's table, and a plain ticker, which is unchanged.
  - [x] A ticker with digits gives `None`; `X_old2` gives `X`.
  - [x] `ALUB-U` and `ALUB-UN` give the same spelling.

**Commit**: `feat: map tickers to Alpaca's spelling`

### Task 4: The client for many symbols (effort 3)

- [x] **Add `AlpacaTradesClient.fetch_batch(symbols, start, end, on_page)`** (D1) in `alpaca_trades.py`; `fetch` keeps working for the scorecard
  - [x] It hands each page over as trades per symbol, within `start <= time < end`, and returns the refused tickers and the number of requests.
  - [x] It polls a `should_continue` callable between requests and at least once a second in a 429 wait, and raises its own exception when told to stop. A plain `sleep` would outlast `SIGTERM`.
  - [x] HTTP 429 is out of this client's `RetryPolicy`; the shared default in `api/http_retry.py` does not change.
  - [x] HTTP 400 naming a ticker of the batch drops it and starts the batch again. A 400 that names none is an error.
  - [x] A repeated page token, or more than `ALPACA_MAX_PAGES_PER_BATCH` pages, is an error.
  - [x] A refused key (401, 403) has an exception type of its own. Every other failure is an `httpx.HTTPError` or an `AlpacaTradesError`, the 400 that names no ticker, the repeated token and the page limit included. No exception or log line holds a header.
  - [x] New constants: the symbols per request, the pages per batch, the 60-second wait and the ten 429 answers.
- [x] **Test it** in `test/unit/data/historical_minute/test_alpaca_trades_batch.py`, with `httpx.MockTransport`, the fixtures and an injected clock and sleep
  - [x] Two pages are followed to the end, and a symbol without trades is in no page.
  - [x] One malformed ticker: the other 99 are loaded and the ticker is reported.
  - [x] HTTP 429: the client waits for the reset time and repeats the same page; no trade is lost or counted twice. Without the header the wait is 60 seconds. Ten in a row raise.
  - [x] An answer that is not JSON, or has no page token key, raises. A repeated token and the page limit raise.
  - [x] A stop during a 429 wait ends it within a second of the injected clock.
  - [x] Timeouts and 502 to 504 are retried three times. The key appears in no exception text or log record.

**Notes**

> A 429 whose reset time is now or past is still waited out for one second, because the allowance comes back bit by bit and ten answers could otherwise pass in an instant. An unreadable reset time counts as missing (60 s).
>
> Only a batch's first page may drop a ticker and start again. An HTTP 400 on a later page is an error, because the pages handed over before it would count twice.
>
> The number of requests includes the retried ones.

**Commit**: `feat: fetch trades for many symbols at a time`

### Task 5: Migration 074, tables and status view (effort 3)

- [x] **Append `074_minute_session_loads` to `MINUTE_MIGRATIONS`** with the three tables of the design's Database / Storage Schema section
  - [x] Status and result values are `StrEnum`s in the new `data/acquisition/alpaca_minutes/ledger.py`, and are checked in SQL rendered from them, as `_fetch_status_check_sql` does. `minute_stage_symbols.result` has `bars`, `no_trades`, `no_spelling` and `refused`.
  - [x] `minute_stage_symbols` has the primary key (`session_date`, `instrument_id`), so a second loader on the same session fails and stages nothing twice. `minute_stage_bars` adds `time` to that key.
  - [x] Both staging tables are `UNLOGGED`.
- [x] **Reissue `data_status`** in the same migration (D10): a minute row of an index or a delisted symbol is never `STALE`. Extend `_build_data_status_view_sql` with a flag, as the earlier variants do, so that migrations 048 to 064 still render as before. The columns do not change. `_data_status_doc_comment` states the exemption, and that a minute pass writes an anchor only when a session is due.
- [x] **Cover what the tables touch**
  - [x] Both staging tables go in `SYMBOL_TABLES_NOT_MOVED` with the reason from D4; `test_symbol_table_inventory.py` passes.
  - [x] Both go in `EXCLUDED_RUNTIME_TABLES` in `scripts/backup_metadata.sh`, with a comment. `minute_session_loads` stays in the dump.
  - [x] Pins: `test_schema_migrations.py` (the count, and the test that names the end of the chain), `test_data_status_view_sql.py` (the older variants render as before; new assertions for the 074 variant and the comment), `test_cold_start.py`, `test_role_privileges.py`.
- [x] **Test it** in `test/integration/test_migration_074_session_loads.py`
  - [x] A chain stopped before 074 and then run: the tables exist, both staging tables are unlogged, a wrong status is refused.
  - [x] The application role can read and write all three.
  - [x] With an ended, anchored `pass_runs` row that the test inserts itself: index and delisted symbol, minutes not `STALE`. Active symbol last attempted before the anchor: `STALE`.
  - [x] In `test_backup_metadata.py`: the staging tables are not in the dump, the ledger is.
- [x] **Success criteria**
  - [x] `test_data_status_view.py`, `test_data_status_equivalence.py` and `test_migration_056_data_status.py` pass.
    > At close-out the first had never run: it read the production URL, which the suite removes, so it was always skipped, and its seed and `STALE` rule were out of date. It now uses a throwaway database, is off the guard's allowlist, and passes (5), as do the others (11 and 18).
  - [x] `test/load/test_167_data_status_nfr.py` passes with `MT_RUN_LOAD_TESTS=1`. Note the median it prints; it must be under 3.9 s. This stays a check by hand, like every load test here: CI runs only the unit tier.

**Notes**

> `minute_stage_bars` leaves out `created_at`, which `minute_ohlcv` sets itself when a session is published. Neither staging table has a foreign key to `instruments`.
>
> The three tables are also in the write list of `scripts/provision_roles.sql`. On production the default privileges already give them to the application role.
>
> `test/load/test_167_data_status_nfr.py`: 3 passed. Median 2.102 s for the whole universe and 1.044 s for the default summary, against the ceiling of 3.9 s.

**Commit**: `feat: add the minute session ledger and staging tables`

### Task 6: The span of 2026-12-04 (effort 1)

- [x] **Change `build_session_window`** in `data/quality/minute_volume.py` (D4)
  - [x] The session before `OVERNIGHT_VOLUME_FIRST_SESSION` (2026-12-04) ends at its extended close. Define that date once, beside the constant.
  - [x] `SessionWindow` gains `open`, the regular open, read by `read_session_windows`. Task 13 needs it. Update the tests that build a window by hand.
- [x] **Test it**: in `test_minute_volume.py`, `test_calendar_day_before_overnight_trading` now expects the extended close of 2026-12-04 (note it). Add:
  - [x] An early close: the span of a session from 2026-12-07 on ends at 17:00 ET.
  - [x] 2026-12-07 starts at the extended close of Friday 2026-12-04, and the two spans do not overlap.
  - [x] 2026-12-03 still ends at the next ET midnight.

**Notes**

> `test_calendar_day_before_overnight_trading` now uses 2026-12-03. A test of its own holds the changed rule: 2026-12-04 ends at its extended close, where 2026-12-07 starts.

**Commit**: `feat: end the span of 2026-12-04 at its extended close`

### Task 7: The publish lock (effort 2)

- [x] **Add `MINUTE_PUBLISH_LOCK_KEY`** (180_000_001) and take it (D4, "One lock")
  - [x] `data/locking.py`: `advisory_lock` and `try_advisory_lock` take it shared for granularity `minute`, before the symbol's lock and with a statement of their own. It is not added to the held symbol locks. `try_advisory_lock` yields `False` when a publish holds it. Daily locks do not take it.
  - [x] A helper `minute_publish_lock(conn)` takes it exclusively, waiting `DAEMON_LOCK_TIMEOUT`.
  - [x] `off_tape_sweep.sweep_chunk` takes it shared after its `SET LOCAL` statements and before `LOCK TABLE`.
- [x] **Test it** in `test_locking.py` (unit and integration), `test_off_tape_sweep_locks.py`, `test_off_tape_sweep.py` and `test_move_history_tables.py`
  - [x] Two symbol locks on two connections still work at the same time.
  - [x] A minute symbol lock with the one-lock assertion on: no error from the shared key.
  - [x] Ticker move while a publish holds the key: the move stays pending.
  - [x] Off-tape sweep while a publish holds the key: the chunk is skipped and retried at the end.
  - [x] The exclusive lock raises after its wait while another connection holds the key shared.

**Notes**

> The shared key has a helper of its own, `minute_writer_lock`, which the off-tape sweep uses too.
>
> `test/integration/…/test_locking.py` skips its older tests here, because they ask for `MT_TIMESCALE_DB_URL`. The new ones use the throwaway database and run.

**Commit**: `feat: let a minute publish exclude the other minute writers`

### Task 8: Pulling a session into staging (effort 3)

- [x] **Extend `data/acquisition/alpaca_minutes/ledger.py`** (Task 5) with the reads and writes of `minute_session_loads` and the staging writes: one transaction for a batch's bars and its symbols' marks, and one function that clears a session's staging without committing
- [x] **Write `alpaca_minutes/pull.py`** (D1, D4): `pull_session` takes a connection, the client, a window, the symbols in scope and `should_continue`
  - [x] It pulls only symbols that have no mark for the session, so a second call continues where the first stopped.
  - [x] Symbols without a spelling are marked `no_spelling` and never requested. Two of our symbols with one spelling are requested once and both get the bars.
  - [x] Bars carry provider `alpaca`, the marks of Task 2, and the `instrument_id` and ticker they were pulled under.
  - [x] No database transaction is open while a request is made.
  - [x] The stop exception and the client's errors pass through; nothing of the batch is staged.
- [x] **Test it** in `test/integration/test_alpaca_minutes_pull.py`, with a fake client that returns fixture trades
  - [x] Stopped inside the second batch: that batch has no staged rows and is pulled again; the first is not requested again.
  - [x] An answer that cannot be read: nothing of the batch is staged, and the error reaches the caller.
  - [x] All four results are marked as they should be, with counts.
  - [x] Both staging tables emptied together, as after a database crash: the session starts over.
  - [x] A second loader on the same batch fails and leaves one set of rows.

**Notes**

> `fetch_symbols` yields finished batches and `pull_session` stages them, so that a refetch (Task 19) can fetch first and stage later. `pull_session` refuses a connection that is not idle and in autocommit mode.

**Commit**: `feat: stage a session's bars from Alpaca trades`

### Task 9: Gap rows and acquisition state (effort 2)

- [x] **Write `alpaca_minutes/gap_rows.py`** (D6, "Gap rows")
  - [x] A pure function cuts one row against a list of spans and returns the parts outside them. A part that holds no session is dropped. Parts keep the row's status and attempt fields.
  - [x] A database function applies it to every minute row of the given symbols that touches the spans, whatever its status, and writes one `PROVIDER_HOLE` row per session for the symbols without bars. Its bounds are those `compute_missing_minute_sessions` gives for the session.
  - [x] Both work inside the caller's transaction, with statements over all symbols, not one per symbol.
- [x] **Add the `acquisition_state` write** (D6): the symbol's minute rows are replaced by one, provider `alpaca`, `last_attempt_outcome` `success` or `empty`
- [x] **Test it**: the pure part in `test/unit/data/acquisition/alpaca_minutes/test_gap_rows.py`, the writes in `test/integration/test_alpaca_minutes_gap_rows.py`
  - [x] `UNKNOWN` row from 2026-12-07 to 12-24, session 12-15 published: two rows are left, without 12-15.
  - [x] `PROVIDER_HOLE` and `FAILED_RETRYABLE` rows over a published session with bars: gone.
  - [x] A row that ends or starts inside the span, and a part that holds only a weekend: cut, and dropped.
  - [x] A symbol without bars: one `PROVIDER_HOLE` row for that session only. Daily gap rows and other symbols are untouched.
  - [x] Symbol with an `eodhd` minute row: one row afterwards, `alpaca`. `reconcile_calendar_gaps` and `data_status` still read one row per symbol.

**Notes**

> A part is narrowed to the sessions it holds, so cut rows start at an open and end at a close like every seeded row.
>
> `reconcile_calendar_gaps` read only `eodhd` rows, and `update_data_gaps` always wrote one. It would have passed over minute rows of provider `alpaca` or added a second row. It now reads both and writes back to the row it read (`update_data_gaps(provider=…)`, default unchanged).

**Commit**: `feat: cut minute gap rows around a published session`

### Task 10: Publishing a session (effort 3)

- [x] **Write `alpaca_minutes/publish.py`** with `publish_session` for sessions from 2026-12-07 on (D4, D6)
  - [x] One transaction: the publish lock first; stop if the ledger already lists the session; compare staged rows with `instruments`; delete the span's bars of every pulled symbol, named in an array; insert the staged bars; gap rows; `acquisition_state`; the ledger row; clear the staging.
  - [x] The rows of an instrument that now has another ticker are deleted for that session from both staging tables, its mark included, and committed; nothing is published. A mark left behind would make the next pull skip the symbol. The result says which symbols are missing.
  - [x] The per-transaction decompression limit is lifted with `SET LOCAL` for this transaction only.
  - [x] `published_at` is set on every ledger row, `rollups_refreshed_at` stays empty.
- [x] **Test it** in `test/integration/test_alpaca_minutes_publish.py`, on a compressed chunk and with the application role
  - [x] After publishing: the bars are the staged ones, the staging rows are gone, the ledger row has the span and counts.
  - [x] A lock that cannot be had in time: nothing is written, and the next call publishes from the staged bars.
  - [x] The statement cancelled from another thread: rolled back, no ledger row, readers see the old bars, and the next call publishes.
  - [x] Symbol renamed between staging and publishing: nothing published, its rows are gone, and after pulling it under the new ticker the session is published.
  - [x] Active symbol without trades, with digits, or refused: `PROVIDER_HOLE` for that session only, no open gap, minutes not `STALE`.
  - [x] An EODHD bar stamped 20:00 ET on 2026-12-04 is gone once 2026-12-07 is loaded.
  - [x] An index's rows and bars outside the span are unchanged.

**Notes**

> The statements a history week needs too are in `publish_steps.py`. A session the ledger already lists has its leftover staging cleared. A session with no staged symbols is an error, so an emptied staging can never be published as an empty session.

**Commit**: `feat: publish a staged session`

### Task 11: The refresh job (effort 3)

- [x] **Add the procedure and its job to migration 074** (D9). 074 is not released yet, so extend it.
  - [x] It takes the minute coverage repair lock without waiting, and does nothing when another session holds it or a refresh policy of one of the five views is paused.
  - [x] It takes the ledger rows `loaded` or `replaced` without a stamp, grouped by `published_at`. For each group it refreshes the four rollups, then `minute_coverage`, over the group's span widened to whole buckets of each view, and commits after each view.
  - [x] It stamps only rows whose `published_at` is still the one it read, then releases the lock.
  - [x] View names, bucket widths and the lock key are rendered from the existing constants. The job runs every 10 minutes, first 10 minutes after the migration; running the migration's SQL again does not add a second job.
- [x] **Correct the comment on `COVERAGE_BUCKET_INTERVAL`** in `constants.py`, which says nothing refreshes an open bucket: a policy does not, an explicit window that covers it does
- [x] **Test it** in `test/integration/test_minute_refresh_job.py`
  - [x] Session older than 10 days published: the rollups and `minute_coverage` match the minutes after the job has run, and the ledger is stamped. Marked minutes are left out of the hourly volume.
  - [x] Two sessions of the current week, with a run after each: coverage holds both.
  - [x] Coverage repair lock held, or one policy paused: nothing is refreshed, and the next run does it.
  - [x] `published_at` renewed between the read and the stamp: the row stays unstamped and the next run refreshes it.
  - [x] A `kept` row is ignored. The application role cannot alter the job.

**Notes**

> The SQL is in `market/schema/minute_rollup_refresh_sql.py`. The procedure is not executable by `PUBLIC`.
>
> Running `test/unit/test_schema_migrations.py` and an integration file in one process breaks migration 068's setup. The base commit does the same; the tiers are run separately.

**Commit**: `feat: refresh the rollups of loaded sessions by a database job`

### Task 12: Which session is next (effort 2)

- [x] **Write `alpaca_minutes/plan.py`** (D6, D7, D10)
  - [x] Constants `ALPACA_LIVE_FIRST_SESSION`, defined as `OVERNIGHT_VOLUME_FIRST_SESSION`, and `ALPACA_MINUTE_FIRST_SESSION` (2023-06-20), with the measurement behind each.
  - [x] Due sessions: from the first constant on, extended close at least `ALPACA_TRADES_DELAY` ago, not in the ledger; newest first.
  - [x] History: sessions between the two constants and not in the ledger, grouped by database week, newest week first. A week is one chunk of `minute_ohlcv`: it starts at 1970-01-01, a Thursday, plus a multiple of `MINUTE_OHLCV_CHUNK_INTERVAL`, the grid of `cagg_parity._window_start`. `COVERAGE_BUCKET_ORIGIN` is a Monday and does not apply.
  - [x] Symbols in scope: for a due session every active instrument that is not an index; for the history every instrument, active or delisted, with a daily bar for the session, except indexes.
- [x] **Test it**: choice in `test/unit/data/acquisition/alpaca_minutes/test_plan.py`, scopes in `test/integration/test_alpaca_minutes_plan.py`
  - [x] A session is due from exactly 15 minutes after its extended close; a weekend and a holiday add none; an early close is due earlier.
  - [x] The first history week is 2026-12-03 and 2026-12-04. A week's bounds equal the range of the chunk that a bar stored in it gets.
  - [x] For the week that contains 2023-06-20, no session before it is listed. A listed session is skipped, whatever its status.
  - [x] A symbol without a daily bar is not in a history scope, and a delisted one with a bar is.

**Notes**

> Active, for a due session, means `NOT delisted_at_eodhd` and not an index: exactly the symbols whose minute row `data_status` can call `STALE`.
>
> `instruments.symbol` is not unique but `minute_ohlcv` has one row per ticker and minute, so a scope holds one instrument per ticker: the listed one, else the newest.
>
> A week also says whether it is whole, that is, holds no session besides those left to do. `publish_week` needs it. `_window_start` in `rechunk.py` is now public as `window_start`.

**Commit**: `feat: choose the next session to load`

### Task 13: Same company, and better or not (effort 2)

- [x] **Write `alpaca_minutes/identity.py`** (D7)
  - [x] The regular-hours high and low of a symbol's staged bars, marked bars left out, must both be within 1% of the stored daily bar's. The 1% is a constant. A symbol without staged bars, or without an unmarked regular-hours bar, fails.
  - [x] The session's judgement: `read_symbol_volumes` and `judge_session_volume` on the stored volumes, then again with the staged sums for the symbols whose bars are taken. Replace only when the share out of band is lower. Too few symbols to judge means keep.
  - [x] It returns the symbols taken, the number kept, both shares and the decision, and writes nothing.
    > The number kept is not in the result: `publish.py` counts it as the symbols pulled less those taken, and the ledger stores it as `symbols_kept`.
- [x] **Test it**: the rules in `test/unit/data/acquisition/alpaca_minutes/test_identity.py`, the reads in `test/integration/test_alpaca_minutes_identity.py`
  - [x] A high 40% off the daily bar fails, as does one just over 1%; exactly 1% passes.
  - [x] `X_old` and `X_old1`, whose ticker now belongs to another company, fail.
  - [x] A share equal to the old one, or above it: keep. Below it: replace.
  - [x] A split after the session does not change the result, because `read_symbol_volumes` gives volume as traded.

**Notes**

> A session without a single stored minute has nothing to keep, so it is replaced as soon as its new bars can be judged. With some stored minutes but too few symbols to judge, on either side, it is kept.
>
> Daily bars store prices as traded, so a later split touches only the volume.

**Commit**: `feat: decide whether a history session is replaced`

### Task 14: Publishing a history week (effort 3)

- [x] **Add `publish_week` to the publish code** (D4, D7), sharing the lock, ticker comparison, insert, gap rows and ledger code with `publish_session`. Move shared parts to a file of their own if `publish.py` passes 300 lines.
  - [x] It runs only when every session of the week that is not in the ledger is fully staged.
  - [x] The judgement of each session is made under the lock, in the same transaction.
  - [x] Symbols replaced in all the week's sessions are deleted with one statement over the week, unless the week holds a session that is kept, already listed or before 2023-06-20; then, and for all other symbols, session by session.
  - [x] Gap rows change only for symbols whose bars are taken. `acquisition_state` is not written.
  - [x] All rows of the week share `published_at`. A kept session gets its ledger row and its staging is cleared.
- [x] **Test it** in `test/integration/test_alpaca_minutes_history.py`, on compressed chunks
  - [x] Stored bars of a symbol without a daily bar, and of one that fails the identity check: both keep their bars and marks.
  - [x] A kept session: no bar changed, staging gone, the ledger holds both shares.
  - [x] One kept and four replaced sessions: the kept session's bars are identical afterwards.
  - [x] 2026-12-04 replaced after 2026-12-07 is loaded: no bar of 2026-12-07 is deleted, and none after 20:00 ET is staged.
  - [x] The week of 2023-06-20: earlier sessions in it are untouched.
  - [x] A Wednesday whose last hour lies in the next chunk is replaced whole.

**Notes**

> A week in which a session has meanwhile been listed is refused like a listed session: its leftover staging is cleared, and the next plan has the week without it.
>
> A staged session cannot be told from a half staged one by its marks alone, so `publish_week` refuses only a session without any. The loader calls `pull_session` for each session right before, and that returns only when all symbols are staged.
>
> The one statement over a whole week also deletes stored bars between its sessions, such as a Saturday's. The refresh job covers them, because it treats the week as one span.

**Commit**: `feat: replace the history one week at a time`

### Task 15: The closing print (effort 1)

- [x] **Change `_extended_closes`** in `market/closing_print.py` (D5): the extended close of a session the ledger lists as `loaded` or `replaced` is left out. One more read, for the same dates; no import of the loader package's pull or publish code.
- [x] **Test it** in `test/integration/test_closing_print.py`
  - [x] A bar at 20:00 ET, in `1m` and `1h`: false in a loaded and in a replaced session, true in a kept one and in one the ledger does not have.

**Notes**

> The ledger is read with `read_session_statuses`. Its module imports neither the pull nor the publish code, so the API server loads nothing of the loader beyond it.

**Commit**: `feat: no closing print in sessions built from trades`

### Task 16: The off-tape sweep and share (effort 1)

- [x] **Leave provider `alpaca` out of the sweep** (D2), in `data/quality/off_tape_store.py`
  - [x] `write_masks` never updates a row with provider `alpaca`. It gets no new argument, so its callers `sweep_chunk` and `mark_days` stay as they are, and the insert path (`mark_inserted`) cannot mark a trade-built bar either.
  - [x] `iter_symbol_frames` gets a required argument that says whether trade-built bars are read. `off_tape_sweep.chunk_masks` leaves them out; `scripts/measure_off_tape_share.py` reads them, because a measurement must not go empty without saying so.
- [x] **Set the bounds** `OFF_TAPE_SHARE_FLOOR` 0.0017 and `OFF_TAPE_SHARE_CEILING` 0.0126, with the measurement in the comment
- [x] **Test it** in `test_off_tape_sweep.py`: a chunk with unmarked EODHD bars and trade-built bars. The EODHD bars get marks, the trade-built marks do not change, and the sweep reports the chunk as done. `mark_days` over both kinds changes only the EODHD bars.

**Notes**

> Runbook 100 states the old bounds; it is corrected in Task 31.

**Commit**: `feat: keep the off-tape sweep off trade-built bars`

### Task 17: The loader (effort 3)

- [x] **Write a stop request** in `data/acquisition/daemon/stop_request.py`: a flag, a deadline, and a context manager that registers a connection. `request()` sets the flag and cancels the registered connection's statement with psycopg's `Connection.cancel_safe`. It must be safe to call from a signal handler.
- [x] **Write `alpaca_minutes/loader.py`** (D10) with two entry points, `run_due_sessions` and `run_history`
  - [x] Pull a session or week, publish, and when publishing reports missing symbols pull those and publish again.
  - [x] Stop when nothing is left, at the deadline, or on request. The deadline is 30 minutes before the next minute firing, a constant. No publish starts after it.
  - [x] The result names the outcome, the sessions finished and left, and the requests made. The outcome is a new `StrEnum`, `MinuteLoadOutcome`, in `data/acquisition/state.py`: complete, stopped, provider unavailable, lock busy, key refused.
  - [x] A refused key becomes key refused, every other client error of Task 4 provider unavailable, a lock timeout lock busy. Anything else is raised. The staged batches stay in every case.
  - [x] `run_due_sessions` reports progress as sessions done and in scope.
  - [x] A missing Alpaca key is an error that names the setting, before anything is opened.
- [x] **Test it**: outcomes in `test/unit/data/acquisition/alpaca_minutes/test_loader.py`, a whole run in `test/integration/test_alpaca_minutes_loader.py`
  - [x] Three due sessions are published newest first, then a history week. A second run finds nothing and makes no request.
  - [x] Each error gives its outcome. Ten 429 answers, an unreadable page, a 400 that names no ticker, a repeated token and the page limit give provider unavailable.
  - [x] Running at the deadline: it stops, and the next run continues without repeating a finished batch.
  - [x] A stop requested during a publish: rolled back, and the next run publishes from the staged bars.

**Notes**

> `StopRequest.request()` only sets the flag. While a publish runs, a thread cancels its statement and goes on doing so until the publish has ended. A cancel sent once from the signal handler is lost if it arrives between two statements, and the next statement would run to its end.
>
> A symbol that has left a session's scope since it was staged is unstaged before the pull. Otherwise a ticker given to a new listing meanwhile would be staged twice and every publish would fail.
>
> The requests in the result are those of finished batches.
>
> `build_trades_client` in `alpaca_trades.py` names a missing key; `mt data minute-scorecard` uses it too.

**Commit**: `feat: add the Alpaca minute loader`

### Task 18: No symbol scope for the minute pass (effort 1)

- [x] **Change `daemon run`** in `cli/commands/data.py` (D10): a symbol scope (`--symbols`, `--list`) is refused unless `--daily` is given alone, before a connection is opened. The message says to add `--daily`, and the help says why.
- [x] **Test it** in `test_daemon_run.py`, `test_daemon_list_drains.py`, `test_stop_when_done_invocations.py` and the command's unit tests. Tests that run minutes for a symbol scope change what they assert; note them.
  - [x] `--minute --symbols AAPL`, `--minute --list x` and `--symbols AAPL` alone are refused. `--daily --symbols AAPL` runs as before.

**Notes**

> The refusal is tested in the new `test_daemon_run_scope.py`, with `Runner` and `psycopg.connect` replaced.
>
> Changed assertions: `test_stop_when_done_invocations.py` drops its row for minutes with a list, and its row for both passes now runs unscoped with `--stop-when-done`; `test_runner_idle_reason.py` guards the unscoped minute run. Four subprocess tests passed `--no-minute`, an option that does not exist; it is gone. Those tests are skipped here because they need the production database.
>
> The README's two scoped examples now name `--daily`.

**Commit**: `feat: refuse a symbol scope for the minute pass`

### Task 19: The runner runs the loader (effort 3)

- [x] **Write `data/acquisition/daemon/minute_exit.py`**: `MINUTE_EXIT_*` and exhaustive tables from `MinuteLoadOutcome` to the exit code and to `PassRunOutcome`, as decided in the Context Summary. `daemon/minute.py` keeps its own mapping until Task 22 deletes the file.
- [x] **Change `daemon/runner.py`** (D10)
  - [x] The minute cycle asks the ledger whether a session is due, opens the `pass_runs` row with a walk anchor only then, runs the due sessions, closes the row, and then runs the history.
  - [x] The history runs only after the due sessions are complete. A failure in it is logged and sets the exit code; the closed row does not change.
  - [x] The signal handler calls the stop request of Task 17.
  - [x] `clear_walk_anchor` goes from `runner.py`, `pass_run_recorder.py` and `pass_runs.py`. The firing days no longer decide anything here; the constructor argument goes, with its caller in `data.py`.
  - [x] The `pass_runs` detail names sessions finished and left, and requests.
  - [x] `daemon run --verbose` prints a line per session.
- [x] **Test it**: `test_runner.py`, `test_runner_pass_runs.py`, `test_pass_run_outcome_mappings.py`, `test_stop_when_done_invocations.py`, `test_state.py`, `test_runner_sigterm.py` and every other test that injects `run_minute_cycle`. Tests that assert the trailing fields or an anchor by weekday change what they assert (D10); note them.
  - [x] No session due: a row without an anchor, and the history still runs.
  - [x] `--stop-when-done` ends after one minute cycle, and `SIGTERM` in a real process ends it within seconds with exit code 0.
  - [x] A crash of the due part: `FAILED`, exit 3, and no history.

**Notes**

> The minute cycle is its own class, `MinutePass` in `daemon/minute_pass.py`: it opens the connection, writes its `pass_runs` row, runs the due sessions and then the history, and returns the exit code. The runner calls it with its `StopRequest` (`runner.stop`, which replaces the private exit flag) and keeps the worst code. `cli/commands/_minute_pass.py` builds it.
>
> The deadline is set at the start of each cycle, or a `--forever` run would stop for good. A missing Alpaca key ends `daemon run` with an error that names it, before anything is opened; a `--daily` run needs no key. The runner refuses minutes for a symbol scope too.
>
> Changed assertions (D10): `test_runner_pass_runs.py` loses the anchor by weekday, its withdrawal, the trailing and backfill detail and the quota outcomes, and now asserts that the runner writes no minute row; `test_runner.py` asserts the cycle's exit code instead of the report fields; `test_minute.py` loses the two classes about the runner. The new behaviour is in `test_minute_pass.py` and, with the real loader and a real process, in `test_minute_pass_runs.py`. `test_state.py` needed no change.

**Commit**: `feat: run the Alpaca loader as the minute pass`

### Task 20: Rebuilding one symbol (effort 2)

- [x] **Add `publish_symbol` to the publish code and `run_minute_refetch` to the loader package** (D11, last but one point)
  - [x] The sessions asked for are checked against the ledger before anything is fetched.
  - [x] For each session: fetch, then stage, replace and clear that one symbol's rows in one transaction under the publish lock. A history session passes the identity check first; a symbol that fails keeps its bars, and the result says so.
  - [x] The ledger row keeps its figures and status. `published_at` is renewed and `rollups_refreshed_at` cleared.
- [x] **Test it** in `test/integration/test_alpaca_minutes_refetch.py`
  - [x] Loaded session: that symbol's bars are rebuilt, all others are identical, and after the job has run the rollups match again.
  - [x] A session before 2023-06-20, a kept one and one not loaded yet: refused by name, with no request made.
  - [x] A process that ends between fetch and publish leaves nothing staged.
  - [x] Without dates: only listed sessions are fetched.

**Notes**

> `publish_symbol` is in the new `alpaca_minutes/rebuild.py` with `run_minute_refetch`: `publish.py` has no room left.
>
> A symbol for which Alpaca gives no bars keeps the stored ones, and the result says `no_bars`: a ticker that is no longer listed must not lose its past.
>
> The identity check applies to sessions before 2026-12-07 only, as D11 says.
>
> With one date given, an open end is the last session whose trades can be fetched, and an open start is 2023-06-20. Every session of the range that is not published is refused before any request; five are named per reason, the others counted.
>
> The code has no `mt data refetch`: `mt data pull` is the only command, and Task 21 changes that one.

**Commit**: `feat: rebuild one symbol's minutes from Alpaca`

### Task 21: `mt data pull` and `refetch` for 1m (effort 2)

- [x] **Point `_pull_fetch_inner`** in `cli/commands/data.py` at Task 20's `run_minute_refetch` for `1m`, with the report fields it reads. Provider errors must count as failures there, as `ProviderResponseError` does today.
- [x] **Bring the rest of the command in line**: the cold-symbol query, the 2004 floor and the texts of the dry run, `--reset`, which has no open minute gap to retry any more, and the help
- [x] **Test it** in `test_data_pull.py`
  - [x] A refused session is named in the error, and the exit code is 1.
  - [x] Consecutive provider errors still stop the run. A pull of `1d` is unchanged.

**Notes**

> The code of the 1m pull is in the new `cli/commands/_minute_pull.py`: it gives the loop its report fields and turns `AlpacaTradesError` and `httpx.HTTPError` into `ProviderResponseError`.
>
> `--reset` with `1m` is refused, since a 1m pull rebuilds every session asked for. The cold-symbol query, the reset helpers and the skip of current symbols are for `1d` only now.
>
> `--dry-run` with `1m` names the sessions that would be rebuilt, or refuses as the pull does.
>
> A symbol that has no minute bars (an index, an unknown ticker) counts as failed and the run goes on; a refused session or key ends it with exit code 1.
>
> There is no `mt data refetch`; the design's two mentions now say `mt data pull`, and the README's examples are updated.

**Commit**: `feat: pull and refetch 1m bars from Alpaca`

### Task 22: Remove the EODHD intraday fetch (effort 3)

The commit of Task 21 is the point to go back to.

- [x] **Check first** that nothing outside the files to be deleted calls them: `grep` for each module and public name in `src/`, `scripts/` and `test/`
- [x] **Delete under `src/`** what D11 lists
  - [x] `historical_minute/providers/` and `processor.py`; `daemon/minute.py`, `daemon/minute_sessions.py`, `gaps/repair_921.py`; `gaps/actionable_gap_selector.py` with its export in `gaps/__init__.py`.
  - [x] In `provider.py`, all that only these used. `MinuteProviderName` and `RateLimitInfo`, which daily code imports, stay.
  - [x] `CallType.INTRADAY`, the `EODHD_INTRADAY_*` constants, `MINUTE_PROVIDER_PUBLICATION_LAG`, `MinutePassOutcome`, `MinuteFailureKind`, the `minute_*` and phase fields of `CycleReport`, the members of `MinutePassPhase` that no code writes, and constants only this code read. `PassRunOutcome.COMPLETE_QUOTA` stays: stored rows and the check in the table have it.
  - [x] Functions in `gaps/minute_coverage.py` that nothing calls any more. A helper that daily, split, index or script code still uses stays.
- [x] **Delete under `scripts/`**: `repair_921_minute_sessions.py`, `cutover_921_minute_sessions.py`, `probe_eodhd_chunk_size.py`, `capture_eodhd_fixture.py`
- [x] **Delete the tests of removed code** that D11 lists, with `test_actionable_gap_selector.py`. In tests that stay, a helper from a deleted module is replaced: `test_off_tape_marking.py` uses `_insert_minute_bars`.
- [x] **Rewrite the comments** that explain values by the EODHD fetch, among them those on the 10-day windows. The values stay.
- [x] **Test it**
  - [x] `test_quota.py` and `test_eodhd_retry.py` pass without the intraday call type.
- [x] **Success criteria**
  - [x] `grep -ri eodhd_intraday src` is empty.
  - [x] `import` of every module in `src/` and `scripts/` works. Import only; do not run a script.
  - [x] Unit and integration tiers have no failure that Task 0 did not have.

**Notes**

> Integration tier on this state: no failure beyond Task 0's eight. It found three leftovers in tests (a stale entry in the production-URL allowlist, an import of the removed coverage index builder, a removed argument), fixed and passed again. Unit tier: 6366 passed.
>
> Also removed, because nothing calls them any more: `data/base/session_classifier.py`, three dataclasses of `data_structures.py`, `InstrumentRegistry.get_instrument`, `outcomes.response_carries_an_answer`, two arguments of `compute_missing_minute_sessions`, all of `MinutePassPhase`, and three helpers of slice 921's cutover in `cutover_common.py`.
>
> `scripts/probe_eodhd_adjustment.py` stays: it is not in D11's list. `market/csv_export_service.py` could not be imported before this slice either; nothing uses it (issue #101).

**Commit**: `refactor: remove the EODHD intraday fetch`

### Task 23: Remove the three settings (effort 2)

- [x] **Remove `minute_provider`, `minute_history_start` and `minute_firing_days`** with its validator from `config/__init__.py`
  - [x] A guard of its own beside `reject_renamed_settings`: an exact match against a table of the three removed names, in the environment and in the env file, and a message that names each one found and says to delete it. The Kalshi check matches a prefix and lists new names, so it stays as it is.
  - [x] The line in `deploy/manta-trading.env.example` goes.
- [x] **Remove the weekday rules**, following D10's table: `firing_schedule.py`, where `schedule_for` then takes only the pass kind, `minute_session_mass.py`, `health.py`, `overview.py`, `overview_types.py` and the comment in `api_server/app.py`
- [x] **Test it**: `test_settings.py`, `test_firing_schedule.py`, `test_data_health.py`, the overview and operations tests D11 names, and `test_921_minute_session_mass_nfr.py`, whose call has lacked the weekday argument since before this slice
  - [x] Each removed setting raises and is named, from the environment and from the env file. A normal environment loads, and a renamed Kalshi setting gives its old message.

**Notes**

> `gather_db_facts` no longer takes the settings, because nothing in it reads them.

**Commit**: `feat: remove the settings of the EODHD minute pass`

### Task 24: Firing time and the judged session (effort 2)

- [x] **Move the timer** to 01:25 UTC (D10): `mt-minute-pass.timer`, `MINUTE_PASS_FIRING_TIMES_UTC`, the comments of both units and of the other timers that mention 13:05. `TimeoutStartSec` and the command stay.
- [x] **Judge a session later** in `minute_session_mass.py`: after the first minute firing at or after the close, then the first daily firing after that, then `HEALTH_MINUTE_SESSION_COLLECTION_LAG`. The mass, volume, off-tape and value-parity rows share it.
- [x] **Test it**: `test_firing_schedule.py` (its daily-before-minute assertion goes), `test_units.py`, `test_constants.py` and `test_data_health.py`
  - [x] A Tuesday session is not judged at 15:34 UTC on Wednesday and is judged at 15:35. A Friday session is judged on Saturday. Summer time and an early close give the same firing.
  - [x] No other timer fires at the same minute.
  - [x] The next minute firing in `mt data overview` is 01:25 UTC.

**Notes**

> A session is judged from 15:35 UTC on the next day: the daily firing at 12:35 plus the three hours of `HEALTH_MINUTE_SESSION_COLLECTION_LAG`.

**Commit**: `feat: fire the minute pass every day at 01:25 UTC`

### Task 25: The health row (effort 2)

- [x] **Write `cli/commands/health_minute_loads.py`** and add the row `minute session loads` to `mt data health` (D10)
  - [x] It shows the history's `replaced`, `kept` and `left`.
  - [x] It fails when a loaded or replaced session is unstamped 24 hours after `published_at`, and when sessions are left and none has finished for three days. Both limits are constants.
  - [x] An empty ledger passes and says that no session is loaded yet; the mass row fails in that case.
- [x] **Test it** in `test/unit/cli/commands/test_health_minute_loads.py` and `test/integration/test_health_minute_loads_query.py`
  - [x] Each of the two failures, just inside and just outside its limit. A `kept` row without a stamp is no failure.
  - [x] All history finished: passes however old the last session is.
  - [x] The row count of `mt data health`, and `openapi.json` if the row is served, are updated.

**Notes**

> Until the first history session is finished, the three days count from the oldest load in the ledger. Sessions loaded every night do not hide a history that stands still.
>
> The row is not served by the API, so `openapi.json` does not change. The text of the `minute volume vs daily` row no longer calls the minutes parked.

**Commit**: `feat: watch the minute loads in mt data health`

### Task 26: Releases stop the pass (effort 2)

- [x] **Change `hold_timers` and `release_timers`** in `scripts/upgrade_production.py` (D10)
  - [x] After its timer, `mt-minute-pass.service` is stopped with `systemctl stop` if it runs. Other services are waited for as today.
  - [x] A stopped service joins the returned list, and `release_timers` starts it with `systemctl start --no-block`. Both signatures stay as they are, because many cutover scripts call them.
  - [x] When a release leaves the timers stopped, the message names the pass too.
- [x] **Test it** in `test/unit/test_upgrade_production.py`, with `run` replaced
  - [x] Pass running: stopped, then started again at the end, after the timers. Pass not running: neither.
  - [x] A failure in the middle: `held` names what was stopped. `test_cutover_176.py`, `test_cutover_301.py` and `test_cutover_304_first_purchase.py` pass.
  - [x] The commands used are those `deploy/sudoers.d/manta-ops` allows.

**Notes**

> `main` now passes its own list to `hold_timers`, so a failure while holding starts again what was already stopped. Before, it did not.
>
> The test of the 304 cutover is in `test/unit/scripts/`.

**Commit**: `feat: stop a running minute pass for a release`

### Task 27: The installer (effort 2)

- [x] **Add `env_remove_keys`** to `deploy/lib/env_add_keys.sh`, on the pattern of the existing editors and written through `_env_commit`
- [x] **Change `deploy/install-production.sh`** (D12)
  - [x] Copy `MT_ALPACA_API_KEY` and `MT_ALPACA_API_SECRET` from the `.env` of the checkout the script is in, with `env_value.sh` and `env_add_keys`. A key in neither place stops the install before the service's checkout changes. Only names are printed.
  - [x] Delete the three removed settings from the service's file.
  - [x] `--enable-timer <name>`, which may be given more than once, enables and starts a timer from the script's own unit list, after the reload. Any other name is refused before anything is changed. A timer that is already enabled passes.
  - [x] Header, usage and closing message no longer say that nothing is ever enabled.
- [x] **Add both keys** to `deploy/manta-trading.env.example`, without values
- [x] **Test it**: the editor in `test_provision_tick_lib.py`'s style, the script's parts in `test/unit/deploy/test_install_production.py`, against files in `tmp_path`
  - [x] A key already in the service's file keeps its value. A missing key is copied. A key in neither place: an error with its name.
  - [x] A removed setting's line goes; the other lines are byte for byte the same. A second run changes nothing.
  - [x] No output holds a key's value.
  - [x] `shellcheck` reports nothing new on either file.

**Notes**

> The parts are functions of the new `deploy/lib/service_env.sh`, so the tests never run the installer. The script loads them from its own checkout, because the check comes before the service's checkout changes.
>
> `env_set_key` writes the keys instead of `env_add_keys`, which would leave an empty `KEY=` line as it is. A key with a value keeps it.

**Commit**: `feat: install the Alpaca keys and enable a timer by name`

### Task 28: The cutover script, up to the first pass (effort 3)

- [x] **Write `scripts/cutover_180_alpaca_minutes.py`** with the first three steps of the design's Migration Plan, reusing `cutover_common.py` and the step runner of slice 172
  - [x] `argparse` runs before anything else. An installed release, an applied migration and an enabled timer are found and pass, so a rerun resumes.
  - [x] **Check:** the newest `*-179-cutover.md` in `user/notes/` says `PASS`; both keys are in the checkout's `.env`, and none of the three removed settings is: with one there, every `mt` command run from the checkout fails after the release, so the step names it and refuses; one Alpaca request succeeds; the maintenance URL is production's. The health checks that pass before the first run are kept in `180-health-baseline.json`, which a rerun reads.
  - [x] **Release:** `hold_timers`, install, migrate, restart the API. Then, also after a failure, `release_timers` and a start of every enabled acquisition timer that is not active: a killed run leaves them stopped, and the next run did not stop them itself.
  - [x] **Timer:** the installer with `--enable-timer mt-minute-pass.timer`, then `systemctl start --no-block mt-minute-pass.service`. The start is made in every run, also when the timer was enabled before; on a running pass it does nothing.
- [x] **Test it** in `test/unit/test_cutover_180.py`
  - [x] Each condition of the check step refuses with its own message.
  - [x] A failed install, and a run killed while the timers are held followed by a rerun: every enabled timer is started, a disabled one is not.
  - [x] Timer already enabled on a rerun: the step passes and still starts the pass.
  - [x] No output or report holds a key's value.

**Notes**

> An install counts as done only when the service's environment file is up to date too: the installer edits it after the checkout, and a run killed in between would otherwise be taken for complete.
>
> Alpaca is asked with the key the pass will use, which is the one already in the service's file if there is one.

**Commit**: `feat: add the cutover for minute bars from Alpaca`

### Task 29: The cutover's wait and checks (effort 3)

- [x] **Add the wait step.** It reads the ledger and the staging marks once a minute and prints the progress.
  - [x] It ends when every session due at the time is loaded and every session of the first history week is in the ledger, the `loaded` and `replaced` ones with their rollups stamped. A `kept` session never gets a stamp.
  - [x] It fails when the newest pass is `FAILED` and ended after this run started the pass, or when no batch has finished for an hour. A failed pass from before does not count.
- [x] **Add verify and report**, with the queries in `scripts/cutover_180_checks.py`; of `cutover_179_checks.py` only `judge_health`, `check_rollups` and `check_coverage` fit
  - [x] Every completed session from 2026-12-07 on is `loaded`, and its span holds bars with provider `alpaca` and, after its first minute, none with another. That first minute can hold the EODHD bar of 20:00 ET on 2026-12-04 of a symbol delisted since.
  - [x] The volume check of each loaded session whose daily volume is final, and the hourly rollup's volume against the unmarked minutes for one session.
  - [x] No gap row over a loaded session for a symbol with bars.
  - [x] Both `caggs` checks, with `repair-coverage` and a second check on exit 1.
  - [x] Both API reads of the walkthrough, the timer enabled for 01:25 UTC, and the health comparison. The report goes to `user/notes/`.
- [x] **Test it** in `test/unit/test_cutover_180.py` and `test/integration/test_cutover_180_checks.py`
  - [x] Wait: done; done with a first history week that is all `kept`; newest pass failed; the failed pass of an earlier run, which is ignored; an hour without a batch; a rerun when all is loaded.
  - [x] The SQL of each verification, on a database with one session loaded and one replaced, passing and failing.

**Notes**

> The wait is `scripts/cutover_180_wait.py`, its tests `test/unit/test_cutover_180_wait.py`; its SQL is tested in `test/integration/test_cutover_180_checks.py`.
>
> The timer check reads systemd's calendar line, not the next firing, which is empty while the pass runs.
>
> The health comparison also requires the new `minute session loads` row to pass.

**Commit**: `feat: wait for and verify the first Alpaca loads`

### Task 30: API references (effort 1)

- [x] **`docs/api/reference.md`** and **`docs/api/agents.md`** (D5)
  - [x] Minute history is current and updated every night. Sessions from 2026-12-07 on, and those already replaced, add up to daily volume; the history back to 2023-06-20 is being replaced, newest first; the sessions still on EODHD bars have the volume fault.
  - [x] An evening's minutes count toward the next session, so `1m` over a calendar day does not add up to `1d`. `prints=all` does over the session's span, `prints=eligible` leaves out minutes without a real price.
  - [x] `closing_print` is false in sessions built from trades.
  - [x] The operations example in `reference.md` shows the minute pass's cadence and next firing at 01:25, and a detail and outcome the new pass can have.
- [x] **Success criteria**
  - [x] `uv run python scripts/check_api_docs.py --check` and `test/integration/test_api_docs_examples.py` pass.

**Notes**

> No response field says whether a session comes from trades; the references say so. The minute line of the overview example is written by hand, and its caption says that.

**Commit**: `docs: describe the minute bars built from trades`

### Task 31: Runbook, architecture, README, CHANGELOG (effort 2)

- [x] **Runbook 100**, with its Revision Log
  - [x] The firing time and the stagger text; when a session is judged; the new bounds of the off-tape row; that the sweep leaves trade-built bars alone.
  - [x] A section on the loader: what a pass does, how it stops and resumes, how to read the ledger, the refresh job and its lock, the health row's two failures and what to do, how to rebuild one symbol, and what a release does to a running pass.
  - [x] The section on slice 921's repair goes, and `921-cutover.minute-acquisition-correctness.md` opens with a line saying that its scripts were removed. The restore section says the timer runs again.
- [x] **Runbook 200**: the metadata dump leaves out the staging tables. After a restore both are empty and the pass pulls those sessions again.
- [x] **`140-arch.data-quality-operations.md`**: the passages on `MT_MINUTE_HISTORY_START` (the history floor, and the comment in the gap SQL) and on `MT_MINUTE_FIRING_DAYS` (the `STALE` rule) say what holds now; minute bars come from Alpaca's trades; EODHD's bars remain before 2023-06-20 and where a session or symbol was kept. In `140-slices.data-quality-operations.md`, entry 180 names the first session and no longer expects a rule for double prints.
- [x] **README**: the settings table (three removed, the Alpaca keys now required for the minute pass), the sources, the `mt data overview` example, which shows 13:05 and a weekday, and where minute history ends
- [x] **CHANGELOG**, under Unreleased: what changed for API users, the three removed settings, and `Deploy with scripts/cutover_180_alpaca_minutes.py <tag>`
- [x] **Success criteria**
  - [x] `grep -rnE "13:05|MT_MINUTE_FIRING_DAYS|MT_MINUTE_PROVIDER|MT_MINUTE_HISTORY_START" README.md deploy docs project-documents/user/runbooks project-documents/user/architecture` finds only text about the past, such as slice plan entries and the runbook of slice 921, and what removes the settings.

No commit here: Task 32 checks these documents and shares its marker.

**Notes**

> The search finds only: `service_env.sh`, which deletes the settings; runbook 100's paragraph on their removal; runbook 921; and old slice plan entries. `user/reference/minute-fetch-code-paths.md` got a note that both of its paths are gone.
>
> At close-out one more line was found, which the search does not match: the row on the minute timer in runbook 100's restore table still said that the pass fetches from EODHD. Corrected.

### Task 32: Full validation (effort 2)

- [x] `ruff check` and mypy report nothing new on touched files, new files pass `ruff format --check`, and `git diff` against the target shows no unrelated change.
- [x] The unit and integration tiers have no failure that Task 0 did not have.
- [x] `test/load/test_167_data_status_nfr.py` passes with `MT_RUN_LOAD_TESTS=1`, and `grep -ri eodhd_intraday src` is empty.
- [x] Each line of the design's Test Cases has a test. List any that is covered in an unexpected place as a note here.
- [x] No key in the diff: search `git diff` against the target for the values of both Alpaca keys, without printing them.
- [x] Check off the design's Technical Requirements that a test or note already shows. Those about production stay open for Phase 7. Correct the walkthrough where a command or output differs, and remove "The script and the table do not exist yet".

**Notes**

> Unit: 6419 passed, 5 skipped. Integration, one file at a time: 2028 passed, 123 skipped, 10 failed. Eight are Task 0's. The other two, both in `test_minute_pass_runs.py`, were a fault of the loader: started exactly at 01:25:00 UTC, a pass took its own firing for the next one and stopped at once. `load_deadline` now looks past that instant, and both pass.
>
> Load test of `data_status`: 3 passed. ruff and mypy report nothing the base did not have, 54 new files are formatted, no Alpaca key is in the diff or in a commit, and `check_api_docs.py --check` passes.
>
> Test cases in unexpected places: the `kept` case of `closing_print` is in `test_closing_print.py`; the rerun with the timer enabled in `test/unit/test_cutover_180.py`; the release while a pass runs in `test/unit/test_upgrade_production.py`; index, delisted and `STALE` in `test_migration_074_session_loads.py`.
>
> The refresh job's tests had no compressed chunk, which the design asks for; `test_an_old_session_reaches_every_view` compresses it now.

**Commit**: `docs: document the minute bars from Alpaca trades`

## After the code review (Phase 7, not tasks)

Once the Project Manager has asked for the release, the `/release` skill merges, tags, and runs the cutover script the CHANGELOG names. Slice 179's cutover must have reported `PASS` by then; the script checks it. The agent that runs it then does steps 3 to 6 of the walkthrough, comments on #88, #92 and #93, commits the report, and checks off the design's remaining criteria.
