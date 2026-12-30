---
docType: slice-design
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
project: trading-data
parent: user/architecture/140-slices.data-quality-operations.md
dependencies: [176, 178, 180]
interfaces: []
dateCreated: 20261230
dateUpdated: 20261230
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

- Daily volume is right the next morning. EODHD's was more than 5% off for 6.55% of liquid
  stocks after one day, Polygon's for 0.90%, and for none after two days.
- Closes below $1 are no longer rounded to the cent.
- An index that stops being updated says so. Nothing goes stale silently.
- The EODHD subscription can end, and the code that exists only for it goes.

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
  minute history reload shows 0 sessions left. No implementation task waits for that.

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

| Module | Does |
|---|---|
| `api/polygon.py` | The one Polygon client (D1): async, like `api/http_retry.py`. Synchronous callers use `asyncio.run`, as `price_check.py` does. |
| `data/acquisition/daily/market_day.py` | Turns a grouped answer into bars by our symbol. |
| `data/adjustment/split_store.py` | The only writer of `splits`; rescales volume with it (D3). |
| `data/acquisition/index_bars/` | `sources.yaml`, a reader each for Polygon, Cboe and the Treasury, `dollar_index.py`, `breadth.py`, and the step that runs them. |
| `data/adjustment/providers/polygon.py`, `spin_offs.py` | Splits and dividends by ex-date window; spin-offs. |
| `data/universe/polygon_symbols.py`, `ticker_changes.py` | The symbol list, and who holds a ticker now (D7). |
| `cli/commands/health_daily_sources.py` | Health rows `stock bars`, `indexes`, `corporate actions`. |

Existing modules:

| Module | Stage | Change |
|---|---|---|
| `daemon/daily.py` | 1, 4 | Bulk mode reads Polygon by session (D2). The per-symbol mode serves new symbols only: EODHD until stage 4, then Alpaca. |
| `daemon/runner.py` | 1, 2, 4 | Order and failure handling of the steps; the index step; `run_ca_update` and its `__bulk_ca__` state row go in stage 4 |
| `quality/polygon_daily.py` | 1 | Uses the new client; `DailyBar` gains `open` |
| `acquisition/symbols.py`, `gaps/update_data_gaps.py`, `gaps/calendar_reconcile.py`, `providers/types.py` | 1 | Provider `polygon` for stock days; `update_data_gaps` loses its default provider |
| `adjustment/split_refresh.py`, `ingest.py` | 1 | Write splits through `split_store` |
| `split_refresh.py`, `dividend_refresh.py` | 4 | Keep the storing rules, lose the per-symbol reading |
| `refresh_queue.py`, `health_rounds.py` | 4 | The rounds `splits` and `dividends` go; `daily_prices` stays |
| `universe/symbol_list_update.py`, `symbol_list_diff.py`, `rebuild.py`, `move_history.py` | 4 | Read Polygon's list; the new move kind (D7) |
| `adjustment/providers/{bulk_ca,eodhd}.py`, `universe/{eodhd_symbol_list_client,reused_tickers,populate_delisted_dates}.py` | 4 | Deleted; `ticker_changes.py` replaces `reused_tickers.py` |
| `daily/provider.py`, `daily/providers/`, `adjustment/providers/__init__.py` (both provider protocols and their factories) | 4 | Deleted. One source each needs no selection. |
| `api/eodhd_sync.py`, `api/eodhd_account.py`, `acquisition/quota.py`, `eodhd_ticker.py` | 5 | Deleted; the index suffix `.INDX` moves to `constants.py` |
| `api/credit_report.py`, `cli/rendering/overview.py` | 5 | See D10 |

Operator commands:

| Command | From | Then |
|---|---|---|
| `mt data pull 1d` | 1 | Reads the asked symbols from Polygon by session, at most `DAILY_OWED_SESSIONS_PER_PASS` sessions; a longer range is refused with the limit |
| `mt data ca update` | 4 | Reads the ex-date window from Polygon; `--symbol` reads one full history |
| `mt data ca show`, `list` | – | Unchanged; they read the tables |
| `mt data instruments update`, `rebuild` | 4 | Polygon's list; `populate-delisted-dates` goes, since Polygon's list carries the date |
| `mt data lists refresh-sp500` | 5 | Removed (D11) |

### Data Flow

The daily pass fires at 00:35 and 12:35 UTC. Today the once-a-day corporate actions run first,
then the symbol list, the bars and the price check. From stage 4 on:

1. Symbol list, so that a ticker change is handled before anything is stored for it.
2. Splits, dividends and spin-offs, so that new bars are stored in today's shares.
3. Stock bars.
4. Indexes and breadth. This step also runs at 12:35 UTC when the stock bars are complete,
   because the index sources publish overnight.
5. The price check against Alpaca, then the accuracy check of the minute bars.

Each step derives its own remaining work, so a second run asks for nothing it already has. A
step that raises is logged, the later ones still run, and the pass is recorded as FAILED. Today
an error in the bars also skips the price check; `_loop` changes for that.

A night needs about 45 Polygon calls, most of them pages of the ticker list and of 30 days of
dividends: some ten minutes at five a minute. The accuracy check keeps its own budget
(`ACCURACY_BUDGET`) after that.

### State Management

- **`acquisition_state.provider`** names who keeps a symbol's daily bars current. Each symbol
  has exactly one `daily` row, because the `data_status` view joins without the provider. So
  rows are renamed, never added: stage 1 renames those of stocks to `polygon`, stage 2 those of
  indexes to the source in `sources.yaml`. The row `__bulk_ca__` keeps `eodhd` until stage 4
  deletes it.
- **Which source made a bar** follows from the date of the switch. The bars themselves carry no
  provider: a symbol has one daily source at a time, and the price check has replaced single
  bars with Alpaca's since #109.
- **`data_gaps`** keeps its meaning and its mapping of outcomes (D2).
- **`instruments`** gets three nullable columns: `close_only_from` (D5), `figi` and `cik` (D7).

## Technical Decisions

### D1 — One Polygon client, and a refusal is always visible
Status: decided

- **Limit.** The free plan allows 5 calls a minute for the account. The client spaces its calls
  by `POLYGON_CALL_INTERVAL` (12.5 s) and holds a session advisory lock,
  `POLYGON_LOCK_KEY`, while it is open. A second process says who has it and exits. The symbol
  list run already locks this way. No shared counter is needed.
- **Answers.**

| Answer | Then |
|---|---|
| 429, 502 to 504, timeout, lost connection | Retried after 15, 30, 60 and 60 s (today's policy), then the step fails |
| 403 or an empty list for a session younger than `POLYGON_PUBLISH_DELAY` (24 h after its close) | Not published yet; asked again next pass |
| 403 or an empty list for an older session, 403 elsewhere, any other status | Error: the step fails and its health row turns FAIL |
| A page of several fails | Nothing of that read is stored; it is repeated whole next pass |

- The accuracy check follows the same table. Its present rule, every 403 is an empty day, goes;
  it asks only for sessions within `HISTORY`, so no session it judges today changes.
- The key now serves more than the free plan promises. Nothing here relies on that.

### D2 — Stock bars are read by session, not by symbol
Status: decided

- **What is read.** The last `DAILY_REFRESH_TRAILING_SESSIONS` (5) sessions, and up to
  `DAILY_OWED_SESSIONS_PER_PASS` (20) older ones, newest first. An older session is owed when an
  active stock has an `UNKNOWN` or `FAILED_RETRYABLE` daily gap in it and it lies within
  `DAILY_OWED_WINDOW` (60 days). One call returns the whole market.
- **What is written.** As in today's bulk mode, one transaction per symbol under its one
  `(symbol, daily)` lock: the bars of all sessions read, `first_data_date`, the gap rows of
  those sessions, and `acquisition_state`. The pass opens its walk anchor as before. A killed
  pass resumes with the symbols not yet stamped.
- **Gaps.** A stock absent from a session's answer has zero bars there, so it is a gap. The
  architecture's mapping applies: outcome `empty`, status `PROVIDER_HOLE`. Usually it did not
  trade. A session that failed or was not published leaves `FAILED_RETRYABLE` for every active
  stock, which is what makes it owed later. A session the host slept through is `UNKNOWN` and
  owed the same way.
- **When the newest session is not published yet**, symbols are not stamped, so the firing at
  12:35 UTC asks again.
- **New symbols** cannot be read one by one from Polygon: 12,000 at 5 calls a minute take 40
  hours, and it reaches back two years. Until stage 4 they get their history from EODHD, as
  today. EODHD gives a renamed company its full history under the new ticker, so stages 1 to 3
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
- `bulk_ca`, `split_refresh` and the spin-offs all write through it.
- The nightly price check already compares the volume since 2016 of recently split symbols with
  Alpaca's. It stays as it is and catches rows that were wrong before stage 1.

### D4 — Repair of rounded closes
Status: decided

`scripts/cutover_195_prices.py` replaces a stored price below $1 that is more than
`ROUNDED_PRICE_OFF` (0.5%) from Polygon's when Alpaca agrees with Polygon within
`PRICE_SOURCES_AGREE` (0.1%). It covers 2021-12-22 to the switch: the rounding is the same in
every year, 1.27 million stored bars below $1 lie in that window, and the prices are already
here in `/data/polygon-daily-snapshot` (one grouped answer per session). Later sessions come
from the API.

- `--dry-run` prints the number of bars by year and writes nothing.
- The old rows go to `/data/backup/195-prices-{stamp}.csv` before the first write. A re-run
  finds repaired prices equal and skips them.
- It runs with the daily timer held, as the cutover scripts do. Volume is not touched.
- Weekly to quarterly bars follow by the nightly jobs of migration 076, which cover all of
  history. The script then runs `mt data caggs rebuild-coverage --verify` for the daily family,
  and `repair-coverage` if that says so.

### D5 — Every kept index names its source
Status: decided

`sources.yaml` lists each kept index with source, code at the source, scale and first date. An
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
  0.09% to 0.84%, cause not found. A candidate with neither ends like any index without a source.
- **An index without a source ends.** Its last bar becomes `delisted_date` and the delisted flag
  is set, so the API shows `active: false`. That is about 617, mostly S&P sectors, bonds and
  commodities, and `MOVE`. The list goes to `/data/backup/195-ended-indexes-{stamp}.csv` first.
- **Sectors** are served by the eleven sector ETFs, all active in our list since 2018 or earlier:
  XLB, XLC, XLE, XLF, XLI, XLK, XLP, XLRE, XLU, XLV, XLY. They get their bars in stage 1.
- **Close-only indexes.** Cboe publishes just the close for `GSPC`, `DJI`, `OEX`, `VVIX`, `SKEW`
  and some 20 others, and so does the Treasury. Open, high and low are stored equal to the close,
  as for 53 of our indexes today. `close_only_from` holds the first such date.
- **Volume** of an index is 0. No free source has it.
- **Reading.** Files are read whole and only missing or changed sessions are written. A file that
  does not parse, lacks an expected column or ends before our newest bar is an error for that
  source; the others go on.
- **Who reads what.** In the last 30 days the API was asked for `VIX`, `NDX`, `GSPC`, `DJI` and
  `^TNX` only. All have a source; `^TNX` gets the same one as `TNX`.

### D6 — Breadth is calculated under new symbols
Status: decided

EODHD counts another set of stocks: 809 NYSE stocks up on 2026-12-28 where our common stocks give
884. Continuing `ADVN.INDX` with our count would put a jump into it. Ours get their own symbols
ending in `.CALC`, venue `CALC`, calendar NYSE. EODHD's breadth series end and stay readable.

- For NYSE and for NASDAQ: stocks up, down and unchanged, volume up and down, new 52-week highs
  and lows, and TRIN, which follows from the first five. For both together: the share of stocks
  above their 20, 50 and 200 day average. That is 19 series, close-only.
- They count common stocks by listing exchange, delisted ones while they traded, on prices
  adjusted for splits.
- They start on 2025-01-02 and are calculated forward from then. Earlier years are in EODHD's
  series; more can be added later from the same bars.
- TICK needs live data and the S&P 500 percentages need a member list we do not have. They end.

### D7 — A company is recognised by its FIGI
Status: decided

EODHD named the former holder of a ticker `X_old`, and gave a renamed company its whole history
under the new ticker. Polygon does neither, but gives each listing an ID that stays with it: NXTC
and AVRX share one FIGI. No two of 11,547 active tickers share one, and 90% have one.

The first run stores FIGI and CIK (the company's SEC number) for every active row, in one
transaction per batch; a re-run fills what is missing. From then on:

| Polygon shows | Means | Action |
|---|---|---|
| Our FIGI under the same ticker | No change | None |
| Our FIGI active under another ticker | Ticker change | Move everything stored to the new ticker; the row stays active |
| Another FIGI under our ticker, the CIK also differs, and ours is listed as ended | Ticker reused | Move the old company to `X_old`, add a new row |
| Another FIGI, same CIK | Same company, new ID | Store the new FIGI |

- **`move_history`** gains `MoveKind.TICKER_CHANGE`: like `RENAME` without a cutoff, but the row
  stays active. `RENAME` keeps marking the row delisted. The twin row becomes provider-neutral,
  and the guard that asks for EODHD's delisted list goes.
- **Pairs that already exist.** EODHD's way left some companies stored twice, such as NXTC and
  AVRX. When the new ticker already has a row with the same FIGI, the cutover of stage 4 keeps
  the new one, moves over only days it lacks, and marks the old row delisted. The list is in the
  dry run and is saved to `/data/backup/195-merged-tickers-{stamp}.csv`.
- **Without a FIGI,** the CIK decides if exactly one active common stock has it. Otherwise
  nothing moves, and the report names the ticker.
- **Types and exchanges** keep our present words, because the API serves them. New rows are added
  for the Polygon types CS, ADRC, OS, GDR, NYRS (common stock) and ETF, ETN, ETV, ETS (ETF), with
  Polygon's exchange translated by `venue_mapping.py`. A row we have stays whatever its type.
- 379 of our 11,973 active stock rows are not in Polygon's list and are marked delisted. That is
  3%, below `SYMBOL_LIST_MAX_DELIST_FRACTION` (20%), at which the run refuses to write.

### D8 — Splits and dividends are read by date, and prices still decide
Status: decided

- **Each night** reads the ex-dates of the last `CORPORATE_ACTIONS_WINDOW` (30 days), all pages,
  then writes. There is no cursor: the window is the same every night. A newly added symbol gets
  its full list once, two calls, before its bars.
- **Not repeated:** the present round through all symbols (2,400 calls a night, 8 hours at this
  limit). So a correction Polygon makes more than 30 days after the ex-date is not picked up by
  itself; `mt data ca update --symbol` reads one full history when it is needed.
- **Present rules stay:** a split or a large dividend that prices contradict is refused, a stored
  one is removed only if prices contradict it or it moved, and a row corrected from another
  source is never overwritten. An action filed under a ticker that changed is stored under the
  company's present one.
- Several dividends on one ex-date are added up. EODHD often left out a special one.
- A dividend in another currency (3% of rows) is converted at the rate of the session before.
  The cutover check compares these with EODHD's amounts. If they are not within
  `FOREIGN_DIVIDEND_AGREES` (1%), such rows are skipped and counted instead.
- **Spin-offs** come from Alpaca, because Polygon has none. The ratio is the parent's previous
  close divided by that close less the value of the shares handed out, at their first open. It is
  stored as a split with source `alpaca`, as EODHD's were, so it also scales volume as today. An
  event without a price for the new security is reported, not stored.
- **Stored history changes only by majority.** At the cutover, where the stored row and Polygon
  differ, Alpaca decides. If all three differ, the stored row stays and is listed.

### D9 — The switch of stage 4 checks its own evidence
Status: decided

`scripts/cutover_195_corporate_actions.py --evidence DIR` reads the daily comparison, which saves
the raw answers of all three providers each weekday from 2026-12-31 into
`/data/provider-compare/{date}/`. It refuses to switch while

- fewer than `SWITCH_EVIDENCE_MORNINGS` (10) such dated folders are complete. The folder
  `history-2026-10-01-2026-12-29` is a single read and does not count; or
- a difference has no cause. `--check` writes every difference to
  `project-documents/user/notes/195-provider-differences.csv` with the causes it can tell itself
  (ticker change, spin-off, rounding, currency, Alpaca's majority). The agent doing the task
  looks up the rest and fills in the `cause` column.

This keeps the plan's two weeks without a task that waits for them. The old `splits`, `dividends`
and `instruments` rows go to `/data/backup/195-corporate-actions-{stamp}/` before the switch, and
the comparison folders are copied there too.

Rejected: a setting that chooses the provider. Two live paths would both need tests.

### D10 — `/api/v1/credits` stays and reports nothing
Status: decided

No provider we keep sells credits. The route already allows `credits: null` with a text in
`error`, so `read_credits` answers that way with a new text and no client breaks. The credits line
in `mt data overview` goes.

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
stores the listed bars that pass that test, volume rescaled by D3, and removes their gap rows. Days
neither source has stay as they are. It skips bars already there, so it can be run again, and ends
with the two coverage commands of D4.

## Implementation Details

### Migration Plan

| Stage | Switches | Saved first | Going back |
|---|---|---|---|
| 1 | Stock bars; state rows to `polygon` | `195-prices` | Run the migration's stated reverse (state rows to `eodhd`), then install the previous version; load the saved prices |
| 2 | Indexes, breadth; state rows by source | `195-ended-indexes` | The same reverse for indexes; clear the end marks of the saved list |
| 3 | Nothing; adds missing bars | `195-daily-holes` | Delete the listed bars |
| 4 | Splits, dividends, symbol list | `195-corporate-actions`, `195-merged-tickers` | Load the saved rows, then install the previous version |
| 5 | Removes EODHD | Final copy of the indexes | None needed: EODHD is unused since stage 4 |

Every saved file is in `/data/backup/`, and each script opens and counts it before its first write.
The reverse statements stand in the migration's description.

**Stage 5** adds `MT_EODHD_API_KEY`, `MT_EODHD_DAILY_LIMIT`, `MT_DAILY_PROVIDER` and
`MT_CORPORATE_ACTIONS_PROVIDER` to `REMOVED_SETTINGS` and to `SERVICE_ENV_REMOVED_KEYS` in
`deploy/lib/service_env.sh`; a test holds the two equal. It removes the active lines from
`.env_sample` and `deploy/manta-trading.env.example`, which would otherwise stop a clean start, and
the rows from `README.md`. The subscription can be cancelled once one production pass has run
without the key.

### API Contracts

- `GET /api/v1/symbols/{symbol}` gains `close_only_from: date | null`. From that date on, open, high
  and low equal the close.
- `GET /api/v1/symbols` shows ended indexes with `active: false`, and the 19 `.CALC` series.
- `GET /api/v1/credits` answers `{"credits": null, "error": "no provider with credits is in use"}`.
- `docs/api/reference.md`, `docs/api/agents.md` and `docs/api/openapi.json` are updated. The
  reference gets the table of index sources and says what `.CALC` counts.

### Database / Storage Schema

- Stage 1: stock state rows to `polygon`, by instrument type, without `__bulk_ca__`.
- Stage 2: `instruments.close_only_from date`; index state rows to their source.
- Stage 4: `instruments.figi text`, `instruments.cik text`; the state rows of the rounds `splits` and
  `dividends` and `__bulk_ca__` deleted; the default `'eodhd'` of `splits.source` and
  `dividends.source` dropped, so that every writer names its source.

## Integration Points

### Provides to Other Slices

- One Polygon client; `figi` and `cik`, which identify a company across ticker changes.

### Consumes from Other Slices

- `move_history` (176), the price check and the split evidence (#107, #109), the accuracy check.
- trading-engine and trading-ui: before the release of stage 2, its task sends both agents the list
  of ended indexes, `close_only_from` and `.CALC`, and asks which indexes they read. An index one of
  them needs is kept or named in the report before anything ends.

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
- After stage 5, `rg -i "eodhd\.com|api_token" src/` finds nothing, a clean start from the shipped
  env files works, and the services run without the key.

### Technical Requirements

- Tests use saved real answers of each source. No test calls a provider.
- Format, lint, types and the touched tests pass. Thresholds are constants in `constants.py`.
- `test/load/test_167_data_status_nfr.py` still passes: ended indexes stay in the status view.
- Updated: `project-documents/user/reference/daily-price-quality.md`,
  `project-documents/user/runbooks/100-production-operations.md`, `.env_sample`, `README.md`.

Existing tests that change:

| Stage | Tests | Change |
|---|---|---|
| 1 | `quality/test_polygon_daily.py` (403) | New rule of D1 |
| 1 | `daemon/test_daily*.py`, `test_review_fixes_912.py`, integration `test_daily_mode_selection_sql.py`, `test_daily_volume_refresh.py`, `test_final_daily_fetch.py`, `cli/commands/test_data_pull.py` | Bulk reading from Polygon |
| 1 | integration `test_split_refresh.py` | Volume rescaled with the split |
| 4 | `test_corporate_actions_provider.py`, `test_eodhd_corporate_actions_provider.py`, `daily/test_provider_eodhd.py`, `universe/test_reused_tickers.py`, `test_eodhd_symbol_list_client.py`, `test_populate_delisted_dates.py` | Removed with their modules |
| 4 | `universe/test_symbol_list_diff.py`, integration `test_symbol_list_*.py`, `test_runner_ca_update.py`, `cli/commands/test_data_ca.py`, `test_data_instruments_update.py` | Rewritten for Polygon's list and the date window |
| 4 | `test/quote_support/seed.py` and the integration tests that insert splits or dividends without a source | Name the source |
| 5 | `api/test_credit_report.py`, `api_server/test_operations*.py`, `test_api_docs.py`, `test_openapi_operations_schema.py`, `cli/commands/test_overview*.py`, integration `test_operations_serving.py`, `test_overview_gather.py`, load `test_189_operations_nfr.py` | The new text; no EODHD call to measure |
| 5 | `data/test_lists.py`, integration `test_cli_lists.py` | The `refresh-sp500` cases go |
| 5 | `test_settings.py`, `deploy/test_install_production.py` | Four more removed settings |
| 5 | `test_eodhd_account.py`, `test_eodhd_retry.py`, `test_quota.py` | Removed |

### Integration Requirements

- The minute pass and the accuracy check are not touched beyond D1. The minute volume rule gives the
  same verdict for a session before and after a later split.
- `mt data health` has three new rows. `stock bars` fails when the last session has under
  `STOCK_BARS_MIN_SHARE` (90%) of the symbols of the one before, and shows how many active stocks had
  none. `indexes` names those more than one session late. `corporate actions` fails after two nights
  without a complete read and shows refused and unmatched events.

### Verification Walkthrough

Commands marked *new* do not exist yet. Production steps run in Phase 7, by the agent.

1. One session, nothing written (*new*):
   ```bash
   mt data daily market-day 2026-12-29 --dry-run
   ```
   Expected: about 12,600 bars read, how many match active symbols, how many active stocks are
   absent, and 0 written.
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
6. After stage 5, a clean start in an empty folder with `.env_sample` as `.env`:
   ```bash
   mt --version && rg -i "eodhd\.com|api_token" src/
   ```
   Expected: the version, no complaint about a removed setting, and no match.

### Test Cases

Reading:

- Polygon refuses or returns nothing for the newest session: no error, symbols not stamped, read at
  the next firing.
- The same for a session two days old: the step fails, its stocks get `FAILED_RETRYABLE`, and the
  next pass asks for it.
- A session missed for a week is read once Polygon answers again.
- A stock absent from a session's answer gets a `PROVIDER_HOLE` gap, and the health row counts it.
- A last session with 89% of the previous one's symbols fails the `stock bars` row.
- A 429 is waited out. A dividend read whose third page fails stores nothing.
- A second process finds the Polygon lock taken and exits with a message.
- A pass killed half way resumes with the symbols left.
- Cboe's file ends a session early, is cut off, or has another header: the first is late, the others
  fail that source only, and no bar is invented.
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
- A ticker passes to a new company the day the old one is delisted: two rows, no mixed history.
- A company changes ticker, and its old ticker is reused in the same run: the change comes first.
- A FIGI changes but the CIK does not: nothing moves.

## Risk Assessment

### Technical Risks

- **The free plans may shrink.** Alpaca's corporate actions have not been tried without the paid
  plan; they carry the spin-offs, about ten a month.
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
- Before stage 5, save all index histories from EODHD to
  `/data/backup/eodhd-indexes-final-{date}/` (907 calls of the 100,000 a day) and check that every
  file opens.
- The daily comparison (`~/provider-compare` and its cron line, 12:50 UTC) shares the Polygon limit
  without the lock. The daily pass and it sit out each other's 429s. The release of stage 4 removes it,
  after D9 has copied its files.
- Relative effort: 4 of 5.

### Special Considerations

- Every URL that carries a key is kept out of logs and errors. Polygon and Alpaca take the key in a
  header; EODHD takes it in the URL until stage 5.
