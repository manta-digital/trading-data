---
docType: slice-design
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
project: trading-data
parent: user/architecture/140-slices.data-quality-operations.md
dependencies: [176, 178, 180]
interfaces: []
dateCreated: 20261230
dateUpdated: 20261231
status: not_started
---

# Slice Design: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon

## Overview

EODHD still supplies the daily stock bars, splits, dividends, symbol list and indexes. This
slice moves each of them to a free source and then removes EODHD. Stocks come from Polygon,
indexes from Polygon, Cboe, the US Treasury or our own calculation. Stored history stays.

Figures were measured on 2026-12-30 with the project's own keys and read-only queries on
production. The comparison of the providers is in the [slice plan](../architecture/140-slices.data-quality-operations.md),
entry 195.

## Value

Correct daily volume and sub-dollar prices, an index that ends says so, and no subscription or
code for a provider whose data we no longer trust.

## Technical Scope

Included, in this order. Each stage can be released alone.

1. **Stock bars.** Daily bars from Polygon, volume kept in today's shares by our own code, and
   a repair of stored closes that EODHD rounded.
2. **Indexes.** A source for every index we keep, our own breadth series, the others ended.
3. **Hole check.** Stored daily stock bars since 2016 against Alpaca's: a report, then the
   holes Alpaca can fill.
4. **Splits, dividends and symbol list.** From Polygon, spin-offs from Alpaca, switched once
   every difference to EODHD is explained.
5. **Removal.** A final copy of all EODHD indexes, then EODHD's clients, key and quota code.

Excluded:

- Older stock history or a paid index plan.
- Renaming the columns `eodhd_type`, `eodhd_exchange` and `delisted_at_eodhd`. 24 source files
  read them, and a rename changes no behavior. They get a comment.
- Serving splits and dividends in the API
  ([#42](https://github.com/manta-digital/trading-data/issues/42)).

## Dependencies

### Prerequisites

- Slice 176: the daily symbol-list run and `move_history`, which moves a ticker's stored data.
- Slice 178 and the nightly accuracy check, which already reads Polygon's grouped daily bars.
- Slice 180: the Alpaca client. The deploy, and anything heavy on the database, waits until its
  minute history reload is done: `read_history_weeks` in
  `data/acquisition/alpaca_minutes/plan.py` returns no week. Each cutover script checks this first. No implementation task waits for that.

### Interfaces Required

| Source | Endpoint | Used for |
|---|---|---|
| Polygon | `/v2/aggs/grouped/locale/us/market/stocks/{date}` | All stock bars of a session, one call |
| Polygon | `/v2/aggs/grouped/locale/us/market/indices/{date}` | All indexes of a session, one call |
| Polygon | `/v2/aggs/grouped/locale/global/market/fx/{date}` | Currency rates |
| Polygon | `/v3/reference/splits`, `/dividends`, `/tickers` | Splits, dividends, symbol list |
| Cboe | `cdn.cboe.com/api/global/us_indices/daily_prices/{code}_History.csv` (redirects) | Whole history of one index |
| US Treasury | `daily-treasury-rates.csv/{year}/all`, `type=daily_treasury_yield_curve` | Nine yields |
| Alpaca | `/v2/stocks/bars` (raw daily), `/v1/corporate-actions` | New symbols from stage 4, holes, spin-offs |

When a session is available: at 23:15 UTC on the day itself Polygon had its 12,646 stock bars
and the Treasury its yields. Polygon's indexes were still empty, and Cboe's files ended a
session earlier.

## Architecture

### Component Structure

New modules, all under `src/manta_trading/`:

| Module | Stage | Does |
|---|---|---|
| `api/polygon.py` | 1 | The one Polygon client (D1), `PolygonClient`, which replaces `PolygonDays`. `MarketDays`, `DailyBar` (with `open` added), `read_market_day`, `from_polygon_symbol` and `HISTORY` move here from `data/quality/polygon_daily.py`, which is deleted. Async; synchronous callers use `asyncio.run`, as `price_check.py` does. |
| `data/polygon_session.py` | 1 | The context manager that holds the lock and opens the client (D1) |
| `data/adjustment/split_store.py` | 1 | The only writer of `splits`; rescales volume with it (D3) |
| `data/acquisition/daemon/market_days.py` | 1 | Reads and stores the stock bars of whole sessions (D2) |
| `cli/commands/market_day.py`, `indexes.py` | 1, 2 | `mt data daily market-day`; `mt data indexes check` |
| `data/acquisition/index_bars/` | 2 | `sources.yaml`, a reader each for Polygon, Cboe and the Treasury, `dollar_index.py`, `breadth.py`, and the step that runs them |
| `api/alpaca_data.py` | 4 | The connection to Alpaca, taken out of `TradedBarsClient`: headers, retries, pages. Bars and corporate actions use it. |
| `data/adjustment/providers/polygon.py`, `providers/spin_offs.py` | 4 | Splits and dividends by ex-date window; spin-offs |
| `data/universe/polygon_symbols.py`, `ticker_changes.py` | 4 | The symbol list turned into the row shape `build_upsert_rows` reads (D7), and who holds a ticker now (D7) |
| `data/universe/merge_history.py` | 4 | Joins a company stored under two tickers (D7) |
| `data/adjustment/refused_actions.py` | 4 | Writes and reads the line of refused actions in `pass_runs` (D8) |
| `data/base/exchange_codes.py` | 4 | `with_exchange`, `EODHD_INDEX_EXCHANGE` and `EODHD_US_EXCHANGE`, moved from `data/eodhd_ticker.py` |
| `cli/commands/health_daily_sources.py` | 1, 2, 4 | Health rows `stock bars`, `indexes`, `corporate actions`, `spin-offs` |

Existing modules that change:

| Module | Stage | Change |
|---|---|---|
| `daemon/daily.py` | 1, 2, 4 | Bulk mode reads Polygon by session (D2). The per-symbol mode serves new stocks, `mt data pull 1d` and, until stage 2, the indexes. It reads EODHD until stage 4, then Alpaca. |
| `daemon/runner.py` | 1, 2, 4, 5 | 1: Polygon import, failure handling of the steps. 2: the index step. 4: `run_ca_update` reads Polygon and moves into the daily step (D8), so the `Runner` loses that parameter; `--max-credits` goes. 5: `QuotaBucket`, `CallType`, `QUOTA_BUCKET_VAR` go. |
| `acquisition/symbols.py`, `gaps/calendar_reconcile.py`, `providers/types.py` | 1, 2 | 1: provider `polygon` for the daily rows of stocks. 2: `cboe`, `treasury`, `calculated`; indexes are no longer selected with the stocks, and a calendar change gives an index no new gap row. |
| `gaps/update_data_gaps.py`, `gaps/daily_gap_reconcile.py` | 1 | No default provider; `counts_attempt`; taking sessions out of gap rows (D2) |
| `quality/accuracy.py` | 1 | Import, and the answers of D1 |
| `adjustment/price_level.py` | 3 | The company test as a public function (D12) |
| `base/instrument_registry.py` | 4 | Writes `figi`, `cik`, and `delisted_date` with the flag (D7) |
| `cli/commands/health.py` | 1, 2, 4 | Calls the new health rows |
| `api_server/routes/symbols.py` and its response model | 2 | `close_only_from`; `active` stays as it is computed |
| `adjustment/split_refresh.py` | 1, 4 | 1: writes splits through `split_store`, and so does `ingest.py`. 4: `Split` and `Dividend` come from `k_factor.py`; per-symbol reading goes, the storing rules stay. |
| `adjustment/dividend_refresh.py` | 4 | The same |
| `adjustment/providers/__init__.py` | 4 | Emptied: both protocols, factory and re-exports go |
| `adjustment/refresh_queue.py`, `cli/commands/health_rounds.py` | 4 | The rounds `splits` and `dividends` go, `daily_prices` stays |
| `universe/symbol_list_update.py`, `symbol_list_diff.py`, `symbol_list_daily.py` | 2, 4 | 2: indexes leave the symbol list (D5). 4: Polygon's list. |
| `universe/symbol_list_outcome.py`, `symbol_list_report.py` | 4 | The error and refusal types they name come from `polygon_symbols.py` and `ticker_changes.py` |
| `universe/rebuild.py` | 2, 4 | 2: no index list. 4: its EODHD list reading goes; `build_upsert_rows` and `--only-finnhub` stay. |
| `universe/move_history.py` | 4 | The new move kinds, and the row that goes with its company (D7) |
| `market/schema/migrations/index_symbols.py` | 4 | Import from `exchange_codes.py`; the SQL text stays the same |
| `cli/commands/symbol_list.py` | 4, 5 | 4: Polygon's client and key. 5: no quota bucket. |
| `cli/commands/data.py` | 4, 5 | See the commands below. Each command asks for the keys it uses, Polygon's or Alpaca's, from stage 4; `_validate_credentials`, which asks for EODHD's, goes with its last caller in stage 5. |
| `config/__init__.py` | 4, 5 | The settings named below |
| `api_server/models/operations.py`, `api_server/routes/operations.py`, `api_server/app.py`, `cli/commands/overview.py`, `cli/overview_types.py`, `cli/rendering/overview.py` | 5 | D10 |
| `logging.py` | 5 | The comment that names `api_token`; the pin of httpx stays |

`EodhdType` in `universe/eodhd_classification.py` stays: eight modules and a migration use it, and
its values are the column's CHECK. `ProviderType.EODHD` stays too, because 2,870 minute state rows and
older minute bars carry that name.

Operator commands:

| Command | Stage | Then |
|---|---|---|
| `mt data pull 1d` | 2, 4 | 2: an index that is named is refused: its source is read whole every day. `--universe` leaves indexes out. 4: reads each symbol's history from Alpaca, from 2016 on, instead of EODHD. `--reset`, `--verify`, the skip of current symbols and the stop after a streak of refusals stay. `--reset` resets gap rows from 2016 on only. |
| `mt data ca update` | 4 | Reads the ex-date window from Polygon; `--since` sets that window; `--symbol` and `--list` read full histories |
| `mt data daemon run --max-credits` | 4 | Removed, with its README line: no provider has credits |
| `mt data instruments update` | 4 | Polygon's list |
| `mt data instruments populate-delisted-dates` | 4 | Removed: Polygon's list carries the date |
| `mt data lists refresh-sp500` | 5 | Removed (D11) |

### What Is Deleted, and When

**Rule:** a module, constant or setting is deleted in the stage that removes its last importer. What is
still needed moves first, in that same stage. Each stage ends with `rg` for the deleted names over
`src`, `test`, `scripts` and `deploy`, which must find nothing.

| Deleted | Stage | Importers in `src`, all changed or deleted by then |
|---|---|---|
| `data/quality/polygon_daily.py` | 1 | `daemon/runner.py`, `quality/accuracy.py` |
| `adjustment/providers/bulk_ca.py` | 4 | `cli/commands/data.py`, `runner.py`, `split_refresh.py` |
| `adjustment/providers/eodhd.py` | 4 | `dividend_refresh.py`, `split_refresh.py`, `providers/__init__.py` |
| `adjustment/providers/_http.py` | 4 | Both `providers/eodhd.py` |
| `adjustment/ingest.py` | 4 | `cli/commands/data.py`, `runner.py`, `adjustment/__init__.py` |
| `acquisition/daily/provider.py`, `daily/providers/` | 4 | `config/__init__.py` (`DailyProviderName`) and each other |
| `universe/eodhd_symbol_list_client.py` | 4 | `cli/commands/symbol_list.py`, `rebuild.py`, `symbol_list_daily.py`, `symbol_list_outcome.py` |
| `universe/reused_tickers.py` | 4 | `symbol_list_outcome.py`, `symbol_list_report.py`, `symbol_list_update.py` |
| `universe/populate_delisted_dates.py` | 4 | `cli/commands/data.py` |
| `data/eodhd_ticker.py` | 4 | `daemon/daily.py`, both `providers/eodhd.py`, `populate_delisted_dates.py`, `reused_tickers.py`; and, after the move to `exchange_codes.py`, `move_history.py`, `rebuild.py`, `migrations/index_symbols.py` |
| `api/credit_report.py` | 5 | `routes/operations.py`, `cli/commands/overview.py`, `cli/overview_types.py` |
| `api/eodhd_account.py` | 5 | `credit_report.py`, `models/operations.py`, `cli/commands/overview.py`, `cli/overview_types.py` |
| `make_credit_executor` | 5 | `routes/operations.py`, `api_server/app.py` |
| `api/eodhd_sync.py` | 5 | After stage 4 only `credit_report.py`, `eodhd_account.py` |
| `acquisition/quota.py` | 5 | After stage 4 only `eodhd_sync.py`, `runner.py`, `cli/commands/data.py`, `cli/commands/symbol_list.py`, `daemon/daily.py` (the bucket, no longer filled) |
| `quality/migrate_cold_start.py` | 5 | None; only its tests import it |
| `scripts/probe_eodhd_adjustment.py` | 5 | None |
| `SPLIT_REFRESH_*`, `DIVIDEND_REFRESH_*` in `constants.py`; `PRICE_CHECK_SYMBOLS_PER_DAY` gets its own number | 4 | `split_refresh.py`, `dividend_refresh.py` |
| `EODHD_USER_ENDPOINT`, `EODHD_ACCOUNT_TIMEOUT_SECONDS`, `EODHD_DAILY_QUOTA`, `EODHD_PER_MINUTE_BURST`, `EODHD_EOD_CALL_COST`, `EODHD_BULK_EOD_BASE_COST` | 5 | `eodhd_account.py`, `quota.py` |
| Settings `MT_DAILY_PROVIDER`, `MT_CORPORATE_ACTIONS_PROVIDER` | 4 | `config/__init__.py`, both provider packages |
| Settings `MT_EODHD_API_KEY`, `MT_EODHD_DAILY_LIMIT` | 5 | After stage 4 only `credit_report.py`, `migrate_cold_start.py` |

The tests that import these are in the table under Technical Requirements.

**A removed setting** goes into `REMOVED_SETTINGS` and into `SERVICE_ENV_REMOVED_KEYS` in
`deploy/lib/service_env.sh`; a test holds the two equal. Then every place that still sets it must lose
it, because `mt` refuses to start with it:

- the production env file: the installer does it;
- the main checkout's `.env`, which the API worktree links to. The slice's own worktree has a separate one, which
  loses the key in stage 5; the cutover still needs the key in the main one, and reads that file as text. The cutover script of that stage runs
  `env_remove_keys .env "$USER" {keys}` from `deploy/lib/env_add_keys.sh` before it installs;
- `.env_sample`, `deploy/manta-trading.env.example` and `README.md`, in the same commit.

### Data Flow

The daily pass fires at 00:35 and 12:35 UTC. Today the once-a-day corporate actions run first,
then the symbol list, the bars and the price check. From stage 4 on:

1. Symbol list, so that a ticker change is handled before anything is stored for it.
2. Splits, dividends and spin-offs, so that new bars are stored in today's shares.
3. Stock bars.
4. Indexes and breadth. This step also runs at 12:35 UTC when the stock bars are complete,
   because the index sources publish overnight. Before stage 2's cutover it fails, naming that script.
5. The price check against Alpaca, then the accuracy check of the minute bars.

The symbol list is read at each firing, as today. Splits, dividends and spin-offs are read once per
UTC day (D8). The other steps derive their own remaining work, so a second run asks for nothing it
already has. All steps run inside the daily pass, so its retry interval also covers a failed one,
and `--stop-when-done` still ends the process: the next firing tries again. A step that raises is
logged, the later ones still run, and the pass is recorded as FAILED with the step's name. Today an error in the bars also
skips the price check; `_loop` changes for that.

A night needs about 45 Polygon calls, most of them pages of the ticker list and of 30 days of
dividends: some ten minutes at five a minute. The accuracy check keeps its own budget
(`ACCURACY_BUDGET`) after that.

### State Management

- **`acquisition_state.provider`** names who keeps a symbol's daily bars current. Each symbol
  has exactly one `daily` row, because the `data_status` view joins without the provider. So
  rows are renamed, never added: stage 1 renames those of stocks to `polygon`, stage 2 those of
  indexes to the source in `sources.yaml`. A stock added in stages 1 to 3 gets its row as
  `polygon` in the transaction that stores its bars, though its history was read from EODHD: Polygon keeps it current from then on,
  and the daily pass selects its stocks by that name. The row `__bulk_ca__`, the once-a-day mark of
  the corporate actions, is renamed in stage 4. A partial unique index on `symbol` for `daily` rows
  enforces this from stage 1 on. One leftover of a test stands in its way, `AAPL` with provider
  `test_provider`; the migration deletes that row, and daily rows of symbols without an instrument, except `__bulk_ca__`:
  a later listing under such a symbol must count as new.
- **Which source made a bar** follows from the date of the switch. The bars themselves carry no
  provider: a symbol has one daily source at a time, and the price check has replaced single
  bars with Alpaca's since #109.
- **`daily_session_reads`** (new, D2) says which sessions Polygon has answered for.
- **`data_gaps`** keeps its meaning and its mapping of outcomes (D2).
- **`instruments`** gets three nullable columns: `close_only_from` (D5), `figi` and `cik` (D7).

## Technical Decisions

### D1 — One Polygon client, and a refusal is always visible
Status: decided

- **Limit.** The free plan allows 5 calls a minute for the account. The client spaces its calls by
  `POLYGON_CALL_INTERVAL` (12.5 s).
- **Lock.** `polygon_session(database_url, api_key)` takes a session advisory lock on a connection of its own,
  `POLYGON_LOCK_KEY` (195_000_001), yields the client and releases both. That connection sets its application name,
  so a second process can say who has it, and exits. Everything that calls Polygon goes through it: the daily pass, once around all its steps
  and the accuracy check, and the commands `daily market-day`, `ca update`, `instruments update` and
  `indexes check`, and the cutover scripts.
- **The provider comparison** outside the repo does not take the lock. It starts at 13:20 UTC, 45 minutes
  after the second firing. That firing usually has little left to do, but after a failed night its steps
  and the accuracy check (`ACCURACY_BUDGET`, 45 minutes) can still be running. Then both get some 429s and
  wait them out. If the comparison gives up, that morning is incomplete and does not count (D9).
- **Answers.**

| Answer | Then |
|---|---|
| 429, 502 to 504, timeout, lost connection | Retried after 15, 30, 60 and 60 s (today's policy), then the step fails |
| Not asked: the session has not closed. Polygon answers a session that is still trading with the bars so far | Not published yet |
| 403 or an empty list for a session that closed less than `POLYGON_PUBLISH_DELAY` (24 h) ago | Not published yet. Not an error; asked again next firing |
| 403 or an empty list for an older session, 403 elsewhere, any other status | Error: the step fails and its health row turns FAIL. The session stays owed (D2) |
| A page of several fails | Nothing of that read is stored; it is repeated whole next pass |

- The accuracy check follows the same table. The present rule of `PolygonDays`, every 403 is an empty day,
  goes; the check asks only for sessions within `HISTORY`, so no session it judges today changes.
- `mt data daemon run` with the daily granularity ends at once without `MT_POLYGON_API_KEY`.
- **Connections.** The client opens a new one for each request: every synchronous caller has its own
  `asyncio.run`, and a kept connection fails there. `RetryPolicy` names the errors it retries, so that only
  Polygon's calls also retry a lost connection.
- The key now serves more than the free plan promises. Nothing here relies on that.

### D2 — Stock bars are read by session, not by symbol
Status: decided

- **What is read.** The last `DAILY_REFRESH_TRAILING_SESSIONS` (5) sessions, and up to
  `DAILY_OWED_SESSIONS_PER_PASS` (20) older ones that are owed, newest first.
- **A session is owed until Polygon has answered for it.** The new table `daily_session_reads`
  holds one row per answered session: date, time, number of stored stock bars. A trading session without a row is
  owed, back to the two years Polygon answers for (`HISTORY`). The row is written when the walk over all
  symbols has ended, so a killed pass repeats the session. A run limited to some symbols writes no row.
  The migration marks the sessions before the switch as answered; EODHD served them.
- **What is written.** As in today's bulk mode, one transaction per symbol under its one
  `(symbol, daily)` lock: the bars of all sessions read, `first_data_date`, the gap rows of each of
  those sessions, and `acquisition_state`. The pass opens its walk anchor as before. A killed pass
  resumes with the symbols not yet stamped. A stock with a `FAILED_RETRYABLE` gap in an owed session is
  also still to do, so a session that failed at 00:35 is asked for again at 12:35.
- **Gaps** follow the architecture's mapping, per stock and session:

| Session | Stock | Gap row |
|---|---|---|
| Answered | Has a bar | Removed |
| Answered | Absent | `PROVIDER_HOLE`. Usually it did not trade. |
| Not published yet | All | None; the session is not expected yet |
| Failed | All | `FAILED_RETRYABLE` |

- **A gap row of several days** loses only the sessions read. Its other days keep status, count and time.
  `force_reset_terminal` drops them, so it is not used here.
- **`UNKNOWN` rows** no longer send a stock to the read one by one. A whole history is an answer for each of its
  days: those it lacks become `PROVIDER_HOLE`. A day the calendar gains later has no row in
  `daily_session_reads`, so it is owed. Rows that are `UNKNOWN` today get their verdict in stage 3 (D12).
- **No attempt is counted.** `update_data_gaps` turns a daily gap into `RETRY_EXHAUSTED` at the fifth
  attempt. That fits a read per symbol. Here one refusal concerns every stock, and a stock that
  rarely trades is absent from five readings within a week. So the session read passes
  `counts_attempt=False`, and such a gap never becomes exhausted.
- **When the newest session is not published yet,** the firing writes nothing and closes as
  INCOMPLETE. The one at 12:35 UTC reads everything.
- **New symbols** cannot be read one by one from Polygon: 12,000 at 5 calls a minute take 40
  hours, and it reaches back two years. A stock is new until its history was answered once, also when the
  answer was empty. New stocks are read before the sessions. Until stage 4 new stocks get their history from EODHD, as today, their splits before
  their bars: EODHD's volume is already in today's shares, and a split stored later would rescale it twice.
  EODHD gives a renamed company its full history under the new ticker, so stages 1 to 3
  lose nothing on a ticker change. From stage 4, stored history moves with the company (D7),
  and a company we never had is filled from Alpaca's raw daily bars from 2016 on. Alpaca also
  follows renames: AVRX, renamed on 2026-12-14, returns bars from 2019-05-09.

### D3 — Volume stays in today's shares, and we rescale it
Status: decided

EODHD restates old volume after each split. Polygon does not, and the per-symbol read that
picked up EODHD's restatement goes. Two readers rely on the convention: the price check and the
minute volume rule.

- **Rule.** Stored volume is the traded volume times `to/from` of every stored split after that
  day whose ex-date has come.
- **New bars** are stored that way, rounded to whole shares because Polygon reports fractions.
- **When splits change,** `split_store` updates the symbol's splits and its volumes in one
  transaction under the `(symbol, daily)` lock. It computes the factor of each day from the
  splits before and after the change, and multiplies the volume by the quotient. Writing the
  same splits again gives a quotient of 1, so a repeat changes nothing. This covers a split
  added, corrected or removed, and all years.
- The column holds whole numbers, so each rescale rounds. A reverse split added and removed can leave a
  small volume off by up to half of `from/to` shares.
- `bulk_ca`, `split_refresh` and the spin-offs all write through it. A split is stored once its ex-date
  has come, as today.
- The nightly price check already compares the volume since 2016 of recently split symbols with
  Alpaca's. It stays as it is and catches rows that were wrong before stage 1.

### D4 — Repair of rounded closes
Status: decided

`scripts/cutover_195_prices.py` repairs a stored bar with a price below $1 that is more than
`ROUNDED_PRICE_OFF` (0.5%) from Polygon's, when Alpaca agrees with Polygon within
`PRICE_SOURCES_AGREE` (0.1%) on every price of that bar that is off. All four prices then become Polygon's, so that
they fit each other. It covers 2021-12-22 to the switch: the rounding is the same in
every year, 1.27 million stored bars below $1 lie in that window, and the prices are already
here in `/data/polygon-daily-snapshot` (one grouped answer per session). Later sessions come
from the API.

- `--dry-run` prints the number of bars by year and writes nothing.
- The old rows go to `/data/backup/195-prices-{stamp}.csv` before the first write.
- It runs with the timers held, as the cutover scripts do. Volume is not touched.
- For the weekly to quarterly bars the script runs the jobs of migration 076, which cover all of
  history. Then it runs `mt data caggs rebuild-coverage --verify` for the daily family,
  and `repair-coverage` if that says so.

### D5 — Every kept index names its source
Status: decided

`sources.yaml` lists each kept index with source, code at the source and scale. An
index that is not in the file is not collected. Of our 905 active indexes, 288 can be mapped:

| Source | Indexes |
|---|---|
| Polygon | 237 with the same code, and `IXIC` as `COMP` |
| Cboe | 38 with the same code, among them `OEX`, the VIX family, `SKEW` and the yields `TNX`, `FVX`, `TYX`, `IRX` (scale 0.1); `GSPC` as `SPX`; `DJI` as `DJX` × 100, whole points only |
| Treasury | `US1M`, `US3M`, `US6M`, `US1Y`, `US2Y`, `US5Y`, `US7Y`, `US10Y`, `US30Y` |
| Calculated | `DXY`, from Polygon's currency rates by the published six-currency formula |

- **Entry rule.** `mt data indexes check` compares a candidate with the stored closes of the last
  `INDEX_CHECK_SESSIONS` (10) sessions. It enters when all agree within `INDEX_CLOSE_AGREES`
  (0.05%; for yields 0.02 points), or when its line in the file says why it differs. The task
  that builds the file runs the check and writes the reasons. Known so far: `US3M` up to 0.08
  points, since the Treasury quotes another yield; `NCI`, `NQROBO` and `NQEM` at Polygon,
  0.09% to 0.84%, cause not found. A candidate with neither ends like any index without a source, unless a
  reader needs it: then its line gives the size of the difference and the reader.
- **Indexes leave the symbol list.** From stage 2 the nightly update neither reads EODHD's index list
  nor compares rows of type INDEX. Otherwise it would mark ended indexes active again and `.CALC` rows
  delisted. `sources.yaml` alone says which index is active.
- **An index without a source ends.** Its last bar becomes `delisted_date` and the delisted flag
  is set, so the API shows `active: false`. One without a bar gets the flag only. That is 617, mostly S&P sectors, bonds and
  commodities, and `MOVE`. The list goes to `/data/backup/195-ended-indexes-{stamp}.csv` first.
- **Sectors** are served by the eleven sector ETFs, all active in our list since 2018 or earlier:
  XLB, XLC, XLE, XLF, XLI, XLK, XLP, XLRE, XLU, XLV, XLY. They get their bars in stage 1.
- **Close-only indexes.** Cboe publishes just the close for `GSPC`, `DJI`, `OEX`, `VVIX`, `SKEW`
  and some 20 others, and so does the Treasury. Open, high and low are stored equal to the close,
  as for 53 of our indexes today. `close_only_from` holds the first such date.
- **State rows** carry the source's name: `polygon`, `cboe`, `treasury` or `calculated`. The cutover renames
  them from `sources.yaml`; a migration must not depend on a file that changes.
- **Volume** of an index is 0. No free source has it.
- **Reading.** Files are read whole. Written are the sessions after the last stored bar and the last
  `DAILY_REFRESH_TRAILING_SESSIONS`, when they changed; older bars keep EODHD's open, high and low. A source
  that fails stops only itself, and a broken Cboe file only its index:

| Source | Refused, 5xx or no connection | Answer is behind | Answer is broken |
|---|---|---|---|
| Cboe | 3 tries, then the file is skipped until the next firing | One session: late, which is usual in the evening. The `indexes` row names it from the second on. | Does not parse, a column is missing, or it ends more than one session before our newest bar (which can be EODHD's): error, nothing stored from it |
| Treasury | The same | The same; no yield on a bond holiday | The same |
| Polygon currency rates | As D1 | No `DXY` bar that day; late | A currency is missing: no `DXY` bar that day; late |
| Alpaca, raw bars and corporate actions | Its client's policy: 4 tries over about 2 minutes | Asked again next day | Nothing stored. For D12 the script stops and can be run again. |

- **Undo restores no index bars.** At most the last five sessions of an index were rewritten. The previous version reads the
  whole history from EODHD in its next pass and writes the last 14 days again (`DAILY_BAR_REVISION_DAYS`).
- **A session without a value** becomes `PROVIDER_HOLE` once a later one of that index is stored. Until then it has
  no gap row and the index is late, counted from its last stored bar.
- **Who reads what.** In the last 30 days the API was asked for `VIX`, `NDX`, `GSPC`, `DJI` and
  `^TNX` only. All have a source; `^TNX` gets the same one as `TNX`.

### D6 — Breadth is calculated under new symbols
Status: decided

EODHD counts another set of stocks: 809 NYSE stocks up on 2026-12-28 where our common stocks give
882. Continuing `ADVN.INDX` with our count would put a jump into it. Ours get their own symbols
ending in `.CALC`, venue `CALC`, calendar NYSE. EODHD's breadth series end and stay readable.

- For NYSE and for NASDAQ: stocks up, down and unchanged, volume up and down, and TRIN, which is a
  quotient of four of these. That is 12 series, close-only. They need only two days of bars. They keep
  EODHD's codes: `ADVN`, `DECN`, `UNCN`, `AVVN`, `DVCN`, `TRIN` and `ADVQ`, `DECQ`, `UNCQ`, `AVVQ`, `DVCQ`,
  `TRINQ`. The last five sessions, which the stock bars re-read, are calculated again, and so is every session the stocks got late.
- They count common stocks by listing exchange (`eodhd_exchange` is `NYSE` or `NASDAQ`, not `NYSE ARCA`,
  `NYSE MKT` or `AMEX`), delisted ones while they traded; the day before is adjusted for a split.
- They start on 2025-01-02 and are calculated forward from then. Earlier years are in EODHD's
  series; more can be added later from the same bars.
- New highs and lows and the shares above moving averages need a year of adjusted bars per day, and
  nobody reads them. They end, as do TICK, which needs live data, and the S&P 500 percentages, which
  need a member list we do not have.

### D7 — A company is recognised by its FIGI
Status: decided

EODHD named the former holder of a ticker `X_old`, and gave a renamed company its whole history
under the new ticker. Polygon does neither, but gives each listing an ID that stays with it: NXTC
and AVRX share one FIGI. No two of 11,547 active tickers share one, and 90% have one.

The first run stores FIGI and CIK (the company's SEC number) for every active row. A row of ours that
is no longer active at Polygon takes them from its list of ended tickers. Sorted by last change, one page
of that list reaches back half a year, so a night reads one; the first run reads it whole. If the old holder
of a reused ticker is not on that page, the run asks for that ticker's ended listings. The first run gives an
active row the IDs of the active listing under its ticker. One exception: another company's listing of that ticker
ended within `FIRST_RUN_REUSE_DAYS` (30) and no `X_old` row of ours has its last bar within
`LISTING_END_NEAR_SESSIONS` (5) of that end. Then the row is still the old holder's and takes that listing's IDs; if one of
the two CIKs is missing, the ticker is undecided. Of several ended listings of a ticker, a row takes the one whose last session is
nearest to its last stored bar, and none if that is more than `LISTING_END_NEAR_SESSIONS` away. The five sessions are
there because a stock that rarely trades can have its last bar some sessions before its listing ends. Older reuse was separated by today's nightly update. From then on:

| Polygon shows | Means | Action |
|---|---|---|
| Our FIGI under the same ticker | No change | None |
| Our FIGI active under another ticker | Ticker change | Move everything stored to the new ticker; the row stays active |
| Another FIGI under our ticker, the CIK also differs, and ours is listed as ended | Ticker reused | Move the old company to `X_old`, or the first free `X_old1`, `X_old2`; add a new row |
| Another FIGI, same CIK | Same company, new ID | Store the new FIGI |

- **The instrument row stays with its company.** The stored row, with its FIGI, CIK, name, type and exchange, moves to
  `X_old`, and the ticker gets a new row from Polygon's active listing. This holds for both kinds of move below, so no field of
  one company is left on the other, and the next run finds nothing to do. Today a `SPLIT` keeps the row at the ticker; that
  is reversed.
- **A reused ticker** moves by the present kinds: `RENAME` when nothing of the new company is stored,
  otherwise `SPLIT`, since its first bars arrive before Polygon's list is updated. The end date at Polygon is
  the first day without trades (NXTC: 2026-12-14, last traded on 12-11), so the cutoff and `delisted_date` are
  the session before, by our calendar. After a rename the comparison of the lists adds the new row; a split adds it itself, because
  bars of the new company are stored, and deletes the ticker's daily state row: the new company is a new stock.
  If the new holder has a type we do not add, a split is undecided.
- **`move_history`** gains `MoveKind.TICKER_CHANGE`. It moves everything, so it has no cutoff day:
  `TickerMove` then requires a cutoff and a `holder_row` exactly for `SPLIT`. That is the list row of the new holder; it
  takes the place of `twin_row`, the old one's. A rename and a split carry the `delisted_date`, a ticker change the new name. `_move_instrument` rewrites `symbol` and `canonical_id` as for `RENAME`, but leaves
  `delisted_at_eodhd` false. The guard that asks for EODHD's delisted list goes. `project_moves` learns
  the new kind.
- **Pairs that already exist.** EODHD's way left some companies stored twice, such as NXTC and
  AVRX. When the new ticker already has a row with the same FIGI, the symbol-list run merges them (`MoveKind.MERGE`, `merge_history.py`): it keeps
  the new one, moves over only days it lacks, deletes the old one's gap and state rows, and marks its row delisted with its last session. The cutover of stage 4 is the
  first such run. The list is in the
  dry run, and the cutover saves it to `/data/backup/195-merged-tickers-{stamp}.csv`.
- **Without a FIGI,** the CIK decides if exactly one active common stock has it. Otherwise
  nothing moves, and the report names the ticker.
- **Types and exchanges** keep our present words, because the API serves them. The list is asked for with
  `market=stocks`, which leaves out OTC. New rows are added
  for the Polygon types CS, ADRC, OS, GDR, NYRS (common stock) and ETF, ETN, ETV, ETS (ETF). A row we
  have stays whatever its type, and keeps its type and name: Polygon adds "Common Stock" and the like to
  names. Its name, without that ending, serves new rows, empty names and ticker changes. A new row holds:

| Row | `eodhd_type` | `eodhd_exchange` | `canonical_id` | `venue`, calendar, currency |
|---|---|---|---|---|
| Stock | `Common Stock` or `ETF` | XNYS `NYSE`, XNAS `NASDAQ`, ARCX `NYSE ARCA`, BATS `BATS`, XASE `AMEX` (237 active rows say so, 19 `NYSE MKT`), others `US`; a stored row keeps its word when Polygon names none | `{symbol}.US` | `US`, NYSE, USD, as today |
| Breadth | `INDEX` | `CALC` | the symbol, `{code}.CALC` | `CALC`, NYSE, USD; `asset_class` `index` |

  Stock rows go through `build_upsert_rows`: `polygon_symbols.py` gives it the keys it reads today
  (`Code`, `Name`, `Type`, `Exchange`, `Currency`, `delisted_at_eodhd`), and `figi`, `cik`, `delisted_date`. The migration of stage 2 inserts
  the breadth rows.
  No other index row is added: every index in `sources.yaml` exists.
- 379 of our 11,973 active stock rows are not in Polygon's list and are marked delisted. That is
  3%, below `SYMBOL_LIST_MAX_DELIST_FRACTION` (20%), at which the run refuses to write.

### D8 — Splits and dividends are read by date, and prices still decide
Status: decided

- **Once per UTC day** the pass reads the ex-dates of the last `CORPORATE_ACTIONS_WINDOW` (30 days),
  all pages, then writes. `ca_update_due` stays the gate and reads the row `__bulk_ca__`, now with
  provider `polygon`. The row advances when Polygon's splits and dividends are stored; if that fails,
  the read is repeated at the 12:35 firing. A newly added symbol gets
  its full list once, two calls, before its bars.
- **Not repeated:** the present round through all symbols (2,400 calls a night, 8 hours at this
  limit). So a correction Polygon makes more than 30 days after the ex-date is not picked up by
  itself; `mt data ca update --symbol` reads one full history when it is needed.
- **Present rules stay:** a split or a large dividend that prices contradict is refused, a stored
  one is removed only if prices contradict it or it moved, and a row corrected from another
  source is never overwritten. An action filed under a ticker that changed is stored under the
  company's present one.
- A window judges only its own days: a stored row from before it does not count as missing.
- Dividend rows from `eodhd` and `polygon` may be replaced; those from `alpaca` and `rescaled` were corrected
  by us and stay.
- Several dividends on one ex-date are added up.
- A dividend in another currency (3% of rows) is converted at the rate of the session before.
  Rates are read only for dividends not stored yet. Without a rate the dividend is refused and asked for again
  while its ex-date is in the window. In the cutover check, one more than
  `FOREIGN_DIVIDEND_AGREES` (1%) from EODHD's amount is a difference that needs a cause (D9).
- **Spin-offs** come from Alpaca, because Polygon has none. The ratio is C / (C − r × O):
  C the parent's previous close, O the new security's first open, r the shares handed out per share held
  (Alpaca's `new_rate` / `source_rate`). It is
  stored as a split with source `alpaca`, as EODHD's were, so it also scales volume as today. An
  event without a price for the new security, one that names the parent as the new security, and one the prices contradict are refused, not stored. They never hold back the
  day's mark or the switch: they have their own state row (`__spin_offs__`, granularity `spin_offs`, provider
  `alpaca`) and health row, `spin-offs`, which fails after two days without an answer. The cutover reads them once from 2026-10-01 on, the autumn the four known ones fall in, and reports the result; earlier ones and stored splits on the same day stay. Whether a free key is
  served can only be seen when the paid plan has ended; then that row tells.
- **Refused actions** are named in the daily pass's row in `pass_runs`, by each pass that read actions; the health row
  `corporate actions` shows those of all passes of the newest such day.
- **Whose action.** It is filed under a ticker, and goes to the company that held the ticker on the ex-date: an `X_old` row up to its
  `delisted_date`, then the row of ours whose FIGI is that of the listing that ended after that day, then the ticker's present row, then the row its newest
  ended listing leads to (MSGS became MSGK on the ex-date of its spin-off). This
  takes one page of ended tickers more.
- **Stored history changes only by majority.** At the cutover, where the stored row and Polygon
  differ, Alpaca's `/v1/corporate-actions` decides. Two sources agree on the same ex-date with the same ratio, or an
  amount within `DIVIDEND_AGREES` (0.5%; converted ones 1%). An event Alpaca does not list is no answer, so no
  stored row is removed this way. It covers 2016-01-04 on, when Alpaca's prices begin. If all three differ, or Alpaca
  has no answer or refuses, the stored row stays and is listed. So does every row we corrected (`alpaca`, `rescaled`) that differs.

### D9 — The switch of stage 4 checks its own evidence
Status: decided

`scripts/cutover_195_corporate_actions.py --evidence DIR` reads the daily comparison, which saves
the raw answers of all three providers each weekday from 2026-12-31 into
`/data/provider-compare/{date}/`. It is already installed: `~/provider-compare/compare.py`, by cron. It refuses to switch while

- fewer than `SWITCH_EVIDENCE_MORNINGS` (10) such dated folders are complete, with all seven answer files
  readable. The folder
  `history-2026-10-01-2026-12-29` is a single read and does not count; or
- a difference has no cause (a spin-off counts as one). `--check` writes every difference to
  `project-documents/user/notes/195-provider-differences.csv` with the causes it can tell itself
  (ticker change, spin-off, rounding, currency, Alpaca's majority). The agent doing the task
  looks up the rest and fills in the `cause` column.

`--dry-run` does not ask for this evidence: it switches nothing. This keeps the plan's two weeks without a task that waits for them. After the switch the script copies
the folders to `/data/backup/195-provider-compare/`, removes the cron line and deletes
`~/provider-compare`.

Rejected: a setting that chooses the provider. Two live paths would both need tests.

### D10 — `/api/v1/credits` stays and reports nothing
Status: decided

No provider we keep sells credits. The route already allows `credits: null` with a text in `error`,
so no client breaks. The route returns the new text and asks nobody; `api/credit_report.py` goes with its last provider. The
`CreditsRecord` model keeps its fields and loses `from_usage`. The credits line in
`mt data overview` goes.

### D11 — The S&P 500 snapshot list goes
Status: decided

`mt data lists refresh-sp500` reads EODHD's fundamentals. The file it writes,
`config/lists/sp500-snapshot.txt`, holds only comments. The command, that file and its functions in
`data/lists.py` are removed. The list `sp500` (`config/lists/sp500.txt`, 503 symbols) stays.

### D12 — Holes are reported first, then filled from Alpaca
Status: decided

`scripts/check_195_daily_holes.py` compares stored daily bars of stocks since 2016 with Alpaca's,
session by session, and writes `/data/backup/195-daily-holes-{stamp}.csv`: symbol, day, Alpaca's
bar, and whether both histories are the same company by the price check's test. `--fill FILE`
stores the listed bars that pass that test, volume rescaled by D3. That test judges stored days, so a hole
passes when the nearest stored day on each side does. Bars, gap rows and state change in one transaction per
symbol under its lock; the filled days leave their gap rows as in D2. Days neither source has stay as they
are, except that `UNKNOWN` ones Alpaca was asked for become `PROVIDER_HOLE`. The report is written batch by
batch into a folder and becomes the file when complete. It ends with the
rollup jobs and the two coverage commands of D4.

## Implementation Details

### Migration Plan

The cutover scripts are `scripts/cutover_195_{prices,indexes,corporate_actions,remove}.py`; stage 3 has its
hole script. Each step checks what is already done and then acts, so **a rerun after a kill completes the
work**; undo is never needed for that. A rerun keeps the first backup files, also after a run
that failed or passed; only a cutover after an `--undo` saves the values anew, and `--undo` reads the file of the cutover it takes back. They are in `/data/backup/`, named with the run's
`{stamp}` (UTC, `%Y%m%dT%H%M%SZ`), and a script opens and counts them before its first write. Each run leaves a report in
`project-documents/user/notes/`, and the next stage's script refuses unless the newest one says PASS. Stage 3's
filling leaves one too.
`--undo` takes the tag of the previous version. What the scripts share is in `scripts/cutover_195_common.py`.

| Stage | Switches | Saved first | Way back |
|---|---|---|---|
| 1 | Stock bars; state rows to `polygon` | `195-prices-{stamp}.csv`: symbol, day, old prices | `--undo`: state rows to `eodhd`, old prices back, previous version. Volume stays in today's shares in both. |
| 2 | Indexes, breadth; index state rows by source | `195-ended-indexes-{stamp}.csv`: old flag and end date of every index | `--undo`: index state rows, flags and dates back, `.CALC` rows marked ended with a date, previous version |
| 3 | Nothing; adds missing bars | `195-daily-holes-{stamp}.csv`: each bar added | Forward only |
| 4 | Splits, dividends, symbol list | `195-corporate-actions-{stamp}/`: all of `splits`, `dividends`, `instruments`, `acquisition_state`; `195-merged-tickers-{stamp}.csv` | Forward only: faults are fixed from these files |
| 5 | Removes EODHD | `eodhd-indexes-final-{date}/` | Forward only |

Each stage ends at a commit of its own on the slice branch. Phase 7 merges, releases and cuts over one
stage after the other. A release is tagged and pushed first; only the cutover script installs it. For stage 4 the installation is the
switch, so the script checks the evidence (D9) before it.

The subscription can be cancelled once one production pass has run without the key.

### API Contracts

- `GET /api/v1/symbols/{symbol}` gains `close_only_from: date | null`. From that date on, open, high
  and low equal the close.
- `GET /api/v1/symbols` shows ended indexes with `active: false`, and the 12 `.CALC` series.
- `GET /api/v1/credits` answers `{"credits": null, "error": "no provider with credits is in use"}`.
- `docs/api/reference.md`, `docs/api/agents.md` and `docs/api/openapi.json` are updated. The
  reference gets the table of index sources and says what `.CALC` counts.

### Database / Storage Schema

- Stage 1: table `daily_session_reads` (`session_date date` primary key, `answered_at timestamptz`,
  `bars integer`, null for all but the last five past sessions), filled for the past sessions; the unique index on daily state rows; stock state rows to `polygon`, by instrument type,
  without `__bulk_ca__`.
- Stage 2: `instruments.close_only_from date`; the 12 breadth rows.
- Stage 4: `instruments.figi text`, `instruments.cik text`; the state rows of the rounds `splits` and
  `dividends` deleted, `__bulk_ca__` to `polygon`; the default `'eodhd'` of `splits.source` and
  `dividends.source` dropped, so that every writer names its source.

## Integration Points

### Provides to Other Slices

- One Polygon client; `figi` and `cik`, which identify a company across ticker changes.

### Consumes from Other Slices

- `move_history` (176), the price check and the split evidence (#107, #109), the accuracy check.
- trading-engine and mt-ui: the task of stage 2 sends both sessions the list of ended indexes,
  those whose difference has no cause, `close_only_from` and `.CALC` by `SendMessage`, or as an issue in their repository when no session
  answers, and asks which indexes they read. An index one of them needs stays or gets a source before
  anything ends. If no free source has it, the reader is told so. The task records what was sent and answered in
  `project-documents/user/notes/195-index-readers.md`. The cutover of stage 2 refuses without that file, or
  while an index it lists as needed is not in `sources.yaml`.

## Success Criteria

### Functional Requirements

- After the 00:35 UTC pass, every active stock that traded in the last session has its bar.
- After the 12:35 UTC pass, every index in `sources.yaml` is at most one session behind, and `VIX`,
  `NDX`, `GSPC`, `DJI`, `TNX` and `DXY` are in it.
- Every active index row is in `sources.yaml`; every other index is marked as ended.
- After a split, the volumes of the days before it are in today's shares the same night, also those
  before 2016.
- A ticker change in Polygon's list moves the stored daily and minute bars, and the company stays
  active.
- The four spin-offs of autumn 2026 (CTVA, MSGK, ENVX, IP) get a ratio the prices do not contradict.
- After stage 5, `rg -i "eodhd\.com|api_token" src/` finds nothing, `mt` starts in the existing checkout
  and in a clean one from the shipped env files, and the services run without the key.

### Technical Requirements

- Tests use saved real answers of each source. No test calls a provider. The load tests need a database, which CI does not have:
  they are run by the task that closes each stage, and CI stays as it is.
- Format, lint, types and the touched tests pass. Thresholds are constants in `constants.py`.
- `test/load/test_167_data_status_nfr.py` still passes: the full status read stays under 3.9 s, half of
  the 7.8 s it once took. Ended indexes stay in that view.
- Updated: `project-documents/user/reference/daily-price-quality.md`,
  `project-documents/user/runbooks/100-production-operations.md`, `.env_sample`, `README.md`.

Existing tests that change (`unit/` and `integration/` as in `test/`; found by `rg` for the importers):

| Stage | Tests | Change |
|---|---|---|
| 1 | `unit/data/quality/test_polygon_daily.py`, `integration/test_accuracy_check.py` | New import; the answers of D1. `test_a_day_without_bars_or_outside_the_plan_is_empty` is reversed. |
| 1 | `unit/test_provider_types.py`, `integration/test_calendar_gap_reconcile.py` | `ProviderType.POLYGON` is new; daily rows are `polygon` |
| 2 | `unit/api_server/test_symbols.py`, `integration/api_server/test_symbols_search.py` | `close_only_from`; an ended index is inactive |
| 2 | `unit/universe/`: `test_symbol_list_diff.py`, `test_eodhd_symbol_list_client.py`, `conftest.py` | No index in the symbol list; `test_index_code_comes_out_as_code_dot_indx` goes |
| 1 | `unit/data/acquisition/daemon/`: `test_daily.py`, `test_daily_bulk_eod.py`, `test_daily_completion_flag.py`, `test_daily_cycle_work_gating.py`, `test_daily_resume_behavior.py`, `test_review_fixes_912.py`; `integration/`: `test_daily_volume_refresh.py`, `test_final_daily_fetch.py` | Bars by session from Polygon. `test_daily_bulk_eod.py` goes, and so does `integration/test_daily_mode_selection_sql.py`. |
| 1 | `unit/data/acquisition/daemon/`: `test_runner_pass_runs.py`, `test_runner_histories.py`; `unit/cli/commands/test_daemon_run_scope.py` | A failed step is named; the pass needs Polygon's key |
| 1 | `integration/test_split_refresh.py`, `test_price_check.py` | Volume rescaled with the split |
| 4 | `unit/test_corporate_actions_provider.py`, `unit/test_eodhd_corporate_actions_provider.py`, `unit/data/acquisition/daily/test_provider_eodhd.py`, `unit/universe/`: `test_reused_tickers.py`, `test_eodhd_symbol_list_client.py`, `test_populate_delisted_dates.py`; `unit/cli/commands/test_data_instruments_populate_delisted_dates.py`; `unit/data/test_eodhd_ticker.py` | Removed with their modules; `with_exchange` gets its first test |
| 4 | `unit/universe/`: `test_symbol_list_diff.py`, `test_symbol_list_report.py`, `test_universe_upsert_rows.py`; `integration/data/test_symbol_list_{cli,outcomes,run,update}.py`, `integration/symbol_list_support.py`; `unit/cli/commands/`: `test_data_ca.py`, `test_data_instruments_update.py`, `test_data_pull.py`, `test_symbol_list_hook.py`; `integration/test_ca_update.py`, `test_runner_ca_update.py`; `unit/data/acquisition/daemon/test_runner_histories.py` | Polygon's list, the date window, Alpaca for `pull` |
| 4 | `unit/data/acquisition/daemon/`: `test_runner.py`, `test_runner_idle_hook.py`, `test_runner_idle_reason.py`, `test_runner_pass_runs.py`, `test_runner_symbol_list.py`, `test_stop_when_done_invocations.py`, `test_daily_resume_behavior.py`, `test_daily.py`, `test_daily_completion_flag.py` | No `run_ca_update` parameter, no `max_credits`; new stocks from Alpaca |
| 4 | `test/quote_support/seed.py`, and `integration/`: `test_adjusted_rollup_bars.py`, `test_adjustment_local_date.py`, `test_eligible_minute_read.py`, `test_minute_volume_query.py`, `test_session_bars.py`, `test_migrations_029_036.py` | Name the source of a split or dividend; `seed.py` also imports `exchange_codes` |
| 4, 5 | `unit/test_settings.py`, `unit/deploy/test_install_production.py` | Two more removed settings each |
| 5 | `unit/api_server/`: `test_operations.py`, `test_operations_models.py`, `test_api_docs.py`, `test_openapi_operations_schema.py`; `unit/cli/commands/test_overview*.py`; `integration/test_operations_serving.py`, `test_overview_gather.py`; `load/test_189_operations_nfr.py`, `test_922_overview_nfr.py` | The new text; no EODHD call |
| 4 | `integration/data/test_move_history_rollups.py`, `test_move_history_tables.py`, `integration/rollup_move_support.py`, `test_minute_restore_run.py`; `unit/test_cutover_176.py` | A split renames the row and adds one for the ticker; the report's new lines |
| 5 | `unit/data/test_lists.py`, `integration/test_cli_lists.py` | The `refresh-sp500` cases go |
| 5 | `unit/api/test_credit_report.py`, `test_eodhd_account.py`, `unit/data/acquisition/test_eodhd_retry.py`, `test_quota.py`, `unit/data/quality/test_migrate_cold_start.py` | Removed; `integration/test_migrations_046_047.py` loses its cold-start case |
| 5 | The rest that builds a `QuotaBucket`: `unit/data/acquisition/daemon/test_runner*.py`, `test_stop_when_done_invocations.py`, the daemon tests of stage 1; `integration/test_minute_pass_runs.py`, `test_runner_sigterm.py`; `load/test_146_part1_nfrs.py`, `test_146_part2_nfrs.py` | No bucket |
| 5 | Those that set or ask for `MT_EODHD_API_KEY`: `unit/test_provider_auth.py`, `unit/cli/commands/`: `test_data_health.py`, `test_data_init.py`, `test_health_accounting_pass_runs.py`; `integration/`: `test_auto_extend_daemon.py`, `test_daemon_run.py`, `test_daemon_list_drains.py` | Another key, or none |

### Integration Requirements

- The minute pass is not touched, the accuracy check only by D1. The minute volume rule gives the
  same verdict for a session before and after a later split.
- `mt data health` has four new rows. `stock bars` fails when the last session has under
  `STOCK_BARS_MIN_SHARE` (90%) of the symbols of the one before, and shows how many active stocks had
  none. `indexes` names those of `sources.yaml` more than one session late. `corporate actions` fails after two nights
  without a complete read and shows refused events. `spin-offs` is its own row.

### Verification Walkthrough

Commands marked *new* do not exist yet. Production steps run in Phase 7, by the agent.

1. One session, nothing written (*new*):
   ```bash
   mt data daily market-day 2026-12-29 --dry-run
   ```
   Without `--dry-run` it stores that session as the daily pass would.
   Expected: about 12,600 bars read, how many match active symbols, how many of those are not stored (0
   after a pass), how many active stocks are absent, and 0 written.
2. The price repair and the hole report, nothing written (*new*):
   ```bash
   python scripts/cutover_195_prices.py --dry-run
   python scripts/check_195_daily_holes.py
   ```
   Expected: bars to repair by year; a file of holes and its number of lines.
3. The indexes against what is stored (*new*):
   ```bash
   mt data indexes check --sessions 10
   ```
   Expected: per source the number compared and the number that differ, each with its reason.
4. The evidence for the switch (*new*):
   ```bash
   python scripts/cutover_195_corporate_actions.py --evidence /data/provider-compare --check
   ```
   Expected: the mornings found, the differences, and how many have no cause. Exit code 0 only with
   ten mornings and none without a cause.
5. After each stage's release:
   ```bash
   sudo mt-run data health
   curl -s "http://127.0.0.1:8100/api/v1/bars/GSPC.INDX?granularity=1d&limit=1"
   ```
   Expected: the new rows pass, and the bar is at most one session old.
6. After stage 5, in the checkout, and again in an empty folder with `.env_sample` as `.env`:
   ```bash
   mt data migrate status; rg -i "eodhd\.com|api_token" src/
   ```
   Expected: the list of migrations, no complaint about a removed setting, and no match.
### Test Cases

Reading:

- Polygon refuses or returns nothing for the newest session: no error, symbols not stamped, read at
  the next firing.
- The same for a session two days old: the step fails, its stocks get `FAILED_RETRYABLE`, and the
  next pass asks for it.
- That session fails ten passes in a row, then Polygon answers: it is read, and no gap was ever
  `RETRY_EXHAUSTED`.
- A stock absent from the same five sessions in six passes stays `PROVIDER_HOLE`.
- A stock added in stage 1: its history comes from EODHD, it has one daily state row, `polygon`, and the
  next pass reads it from Polygon.
- The symbol list runs after stage 2: ended indexes stay ended, `.CALC` rows stay active.
- A stock absent from a session's answer gets a `PROVIDER_HOLE` gap, and the health row counts it.
- A last session with 89% of the previous one's symbols fails the `stock bars` row.
- A 429 is waited out. A dividend read whose third page fails stores nothing.
- One day of a gap row of five gets its bar: the other four keep status and count.
- A daily pass runs before stage 2's cutover: bars stored, the index step fails and names the script.
- A stored stock that Polygon lists under a type we do not add stays active.
- Two companies swap tickers: undecided, nothing moves.
- A second process finds the Polygon lock taken and exits with a message.
- A pass killed half way resumes with the symbols left.
- Cboe's file is one session behind: late, no error, also when our newest bar is EODHD's. It ends two sessions before our newest bar or has another header:
  that index fails, the other indexes go on, nothing is stored from the file.
- One of the six currencies is missing: no `DXY` bar and no gap row that day, and the `indexes` row counts it as late.
- A ticker was reused ten days before the first run and not separated yet: the old holder moves to `X_old`. One
  reused years ago: nothing moves.
- Alpaca refuses the corporate actions: splits and dividends are stored, the day's mark advances, and only
  the `spin-offs` row fails, after two days.
- A second daily state row for a symbol is refused by the database.
- Each cutover is killed after every step and run again: the end state is that of an undisturbed run.
- The corporate actions fail at 00:35: read again at 12:35, and `--stop-when-done` ends both processes.
- Repeating the price repair or the hole fill changes nothing. A filled hole has no gap row.
- An index missing from Polygon's answer for three sessions: the `indexes` row names it.
- A Treasury holiday that is a trading day: no yield for that day, and the row stays green.

Volume and actions:

- A split added, then read again, then corrected, then removed: the volumes end as they began.
- A new symbol that split since 2016: its splits are stored first and its older volume is in today's
  shares.
- Two dividends on one ex-date: one row with the sum.
- A dividend in another currency is converted at the rate of the session before.
- A split filed under the old ticker after a change is stored under the new one.
- With nine mornings saved, `--check` exits non-zero and says nine.

Companies (fixtures in `test/integration/symbol_list_support.py`):

- NXTC becomes AVRX: bars, splits and minutes move, and the API shows AVRX active.
- NXTC and AVRX are both stored already: one active row, no day lost, none doubled.
- A ticker passes to a new company the day the old one is delisted: two rows, no mixed history, each with its own company's
  FIGI, CIK, name and type. The next run moves nothing.
- A company changes ticker, and its old ticker is reused in the same run: the change comes first.
- A FIGI changes but the CIK does not: nothing moves.

## Risk Assessment

### Technical Risks

- **The free plans may shrink.** Alpaca's corporate actions have not been tried without the paid
  plan; they carry the spin-offs, about ten a month. If they are refused, only the spin-offs stop.
- **A wrong move mixes two companies' prices.** That is hard to see afterwards.

### Mitigation Strategies

- Each source has its own health row, so a refusal shows within a day.
- A move needs a matching FIGI, or a CIK with one candidate. The run reports every move, and the
  cutover's dry run lists the first ones.

## Implementation Notes

### Development Approach

- Build in the order of the stages. Only stage 4 needs the comparison files, so the mornings add up
  meanwhile.
- In stage 1 write `split_store.py` first; the bars depend on its rule.
- Run stage 3 while the paid Alpaca plan is active. The free one works too, only slower.
- Stage 4 is the hardest. Write `ticker_changes.py` first, as pure functions over saved lists.
- Before stage 5, `cutover_195_remove.py` saves all index histories from EODHD, by a request of its own, since
  the client is deleted in the same release and with the key from the checkout's `.env`, to
  `/data/backup/eodhd-indexes-final-{date}/` (one call for each stored index but `.CALC`, ended ones included) and checks that every file
  opens. An index EODHD does not know any more (404 or an empty answer) is listed in the folder and in the report.
- `140-arch` is amended with the stage that changes it: in stage 4 the sections on the daily symbol list,
  `mt data ca` and the throttling by credits; in stage 5 those on EODHD's backfill, refetch, constants and
  known data limitations.
- Relative effort: 4 of 5.

### Special Considerations

- Every URL that carries a key is kept out of logs and errors. Polygon and Alpaca take the key in a
  header; EODHD takes it in the URL until stage 5, so its errors are raised anew without the address and without the original error.
