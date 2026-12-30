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
slice moves each of them to a free source and then removes EODHD. Stocks come from Polygon.
Indexes come from Polygon, Cboe, the US Treasury, or our own calculation. Stored history
stays.

This slice was entry 181 of the plan until 2026-12-30. That number already belongs to the
finished API slice "FastAPI skeleton", and the tools find a slice's files by number, so this
one took the next free number, 195.

Unless a line says otherwise, figures were measured on 2026-12-30 with the project's own keys
and read-only queries on production.

## Value

- Daily volume is right the next morning. EODHD's was more than 5% off for 6.55% of liquid
  stocks after one day, Polygon's for 0.90%, and for none after two days.
- Closes below $1 are no longer rounded to the cent.
- An index that stops being updated says so. Nothing goes stale silently.
- The EODHD subscription can end, and the code that exists only for it goes.

## Technical Scope

Included, in this order. Each stage can be released alone.

1. **Stock bars.** Daily bars from Polygon, new symbols filled from Alpaca, and a repair of
   stored closes that EODHD rounded.
2. **Indexes.** A source for every index we keep, our own breadth series, and the others
   marked as ended.
3. **Hole check.** Stored daily stock bars since 2016 compared with Alpaca's, and holes filled.
4. **Splits, dividends and symbol list.** Read from Polygon, with spin-offs from Alpaca, and
   switched over once every difference to EODHD is explained.
5. **Removal.** A final copy of all EODHD indexes, then the EODHD clients, key, quota code and
   health rows.

Excluded:

- Buying older stock history or a paid index plan.
- Renaming the columns `eodhd_type`, `eodhd_exchange` and `delisted_at_eodhd`. About 40 files
  read them, and a rename changes no behavior. They keep their names and get a comment.
- Serving splits and dividends in the API
  ([#42](https://github.com/manta-digital/trading-data/issues/42)).

## Dependencies

### Prerequisites

- Slice 176: the daily symbol-list run and `move_history`, which moves a ticker's stored data.
- Slice 178 and the nightly accuracy check, which already read Polygon's grouped daily bars.
- Slice 180: the Alpaca client. The deploy, and anything heavy on the database, waits until its
  minute history reload shows 0 sessions left. No implementation task waits for that.

### Interfaces Required

| Source | Endpoint | Used for |
|---|---|---|
| Polygon | `/v2/aggs/grouped/locale/us/market/stocks/{date}` | All stock bars of one session, one call |
| Polygon | `/v2/aggs/grouped/locale/us/market/indices/{date}` | 10,422 indexes of one session, one call |
| Polygon | `/v2/aggs/grouped/locale/global/market/fx/{date}` | Currency rates for the dollar index |
| Polygon | `/v3/reference/splits`, `/dividends`, `/tickers` | Splits, dividends, symbol list with delistings |
| Cboe | `cdn.cboe.com/api/global/us_indices/daily_prices/{code}_History.csv` | 38 of our indexes, whole history per file |
| US Treasury | `daily-treasury-rates.csv/{year}/all`, type `daily_treasury_yield_curve` | Nine yields |
| Alpaca | `/v2/stocks/bars` (raw daily), `/v1/corporate-actions` | New symbols, holes, spin-offs |

Polygon's free plan allows 5 calls a minute. Cboe answers with a redirect, which the client
must follow.

## Architecture

### Component Structure

| New or changed | Does |
|---|---|
| `api/polygon.py` | The one Polygon client: key, 5 calls a minute across the process, paging, errors without the key in them. `quality/polygon_daily.py` uses it too. |
| `data/acquisition/daily/market_day.py` | Turns one grouped answer into rows for our active symbols. |
| `data/acquisition/daemon/daily.py` | Works by session instead of by symbol (D2). |
| `data/acquisition/index_bars/` | `sources.yaml` (the index registry), one small reader each for Polygon, Cboe and the Treasury, `dollar_index.py`, `breadth.py`, and the pass that runs them. |
| `data/adjustment/providers/polygon.py`, `spin_offs.py` | Splits and dividends by ex-date window; spin-offs from Alpaca. |
| `data/universe/polygon_symbols.py`, `ticker_changes.py` | The symbol list, and who holds a ticker now (D6). |
| `cli/commands/health_daily_sources.py` | Health rows for stock bars, indexes and corporate actions. |

### Data Flow

The daily pass keeps its two firings (05:35 and 17:35 local time) and its order:

1. Symbol list, so that a ticker change is handled before new bars arrive.
2. Stock bars for the last five sessions and any older session still missing.
3. Index bars: Polygon's one call, then Cboe, the Treasury, the dollar index and breadth.
4. Splits, dividends and spin-offs.
5. The existing price check against Alpaca, and the accuracy check of the minute bars.

Steps 1 to 4 need 70 to 80 Polygon calls, so about 15 minutes at 5 a minute. Dividends are
most of it: 14,000 to 25,000 rows a month at 1,000 a page. Each step fails on its own: an
error is logged, the later steps run, and the health row for that step fails.

### State Management

- `acquisition_state` rows with provider `eodhd` for daily bars, splits and dividends move to
  their new provider's name in the migration of the stage that switches them.
- `instruments` gets three nullable columns: `figi`, `cik` (D6) and `close_only_from` (D4).
- `data_gaps` keeps its meaning. A symbol Polygon does not list for a session did not trade
  that day.

## Technical Decisions

### D1 — One Polygon client, and a refusal is always visible
Status: decided

All Polygon calls share one limiter, because the daily pass and the accuracy check run in the
same process. A 403 for a session that is not over yet means "ask again next pass". A 403 for
an older session or another endpoint is an error and fails the health row.

The key currently answers for more than the free plan promises: stocks back to 2021-12-31 and
three years of `I:NDX`, while S&P and Cboe indexes are refused. Nothing in this design relies on
that. Every nightly call asks for recent sessions only.

### D2 — Stock bars are read by session, not by symbol
Status: decided

- Each pass reads the last `DAILY_REFRESH_TRAILING_SESSIONS` (5) sessions, plus sessions with
  an open daily gap that Polygon still serves. One call returns the whole market.
- This replaces today's two modes. The per-symbol mode cannot survive: 12,000 symbols at 5
  calls a minute take 40 hours.
- A new symbol gets its past from Alpaca's raw daily bars, back to 2016 at 100 symbols a
  request, with volume rescaled by the splits table. The client exists (`traded_bars.py`).
- Prices are stored as traded. Volume is rounded to whole shares, because Polygon reports
  fractions and the column holds integers.
- Rejected: Polygon's per-symbol endpoint for new symbols. It is slower and reaches back less.

### D3 — Repair of rounded closes
Status: decided

A stored price below $1 is replaced when it is more than 0.5% off Polygon's and Alpaca agrees
with Polygon within 0.1%. Sessions from 2021-12-22 to 2026-12-18 come from the copy in
`/data/polygon-daily-snapshot`, later ones from the API. Volume is not touched. Every changed
row is saved to `/data/backup/` first. Weekly to quarterly bars follow through their existing
refresh job.

### D4 — Every kept index names its source
Status: decided

`sources.yaml` lists each kept index with its source, the source's code and a scale. An index
that is not in the file is not collected. Coverage of our 905 active index rows:

| Source | Indexes | Agreement with stored closes |
|---|---|---|
| Polygon | 237 with the same code, plus `IXIC` as `COMP` | 234 of 237 within 0.05% on 2026-12-28 |
| Cboe | 38 with the same code, among them `OEX`, the VIX family, `SKEW`, `TNX`, `FVX`, `TYX`, `IRX` (scale 0.1); plus `GSPC` as `SPX` | The 38 to the cent on all sessions compared (9 or 10 each); `GSPC` on the one compared, 2026-12-29 |
| Cboe `DJX` × 100 | `DJI` | Exact to the point; Cboe rounds the Dow to whole points |
| Treasury | `US1M`, `US3M`, `US6M`, `US1Y`, `US2Y`, `US5Y`, `US7Y`, `US10Y`, `US30Y` | `US2Y`, `US7Y`, `US10Y`, `US30Y` within 0.013 points; `US3M` up to 0.08 off, because the Treasury quotes another yield; the other four not compared yet |
| Calculated | `DXY`, by the published six-currency formula | 106.38 against 106.40 |
| Our own bars | Breadth (D5) | A different count, see D5 |

- **An index with no source ends.** It gets the same marks as a delisted stock: the flag, and
  its last bar as end date. The API then shows `active: false`. That is about 615 indexes,
  mostly S&P sector, bond and commodity ones. `MOVE` is among them, as the Project Manager
  decided.
- **Three Polygon indexes differ** (`NCI` 0.09%, `NQROBO` 0.13%, `NQEM` 0.84%). An index enters
  the file only if ten sessions agree within 0.05%, or the cause is found and written beside it.
- **Close-only indexes.** Cboe publishes just the close for `GSPC`, `OEX`, `DJI`, `VVIX` and
  about 20 others, and so does the Treasury. Their open, high and low are stored equal to the
  close. The columns and the API do not allow empty values, and 53 of our indexes, `SKEW` among
  them, are already stored this way. `close_only_from` holds the first such date.
- **Index volume** is stored as 0. No free source has it.
- **Who reads what.** In the last 30 days the API was asked for `VIX`, `NDX`, `GSPC`, `DJI` and
  `^TNX` only. All have a source; `^TNX` gets the same one as `TNX`. trading-engine and
  trading-ui are still asked before the others end.

### D5 — Breadth is calculated under new symbols
Status: decided

EODHD's breadth counts another set of stocks than ours. On 2026-12-28 it had 809 NYSE stocks
up and 987 down; our common stocks give 884 and 1,106. Continuing `ADVN.INDX` with our count
would put a jump of about 10% into the series. So ours get their own symbols, ending in
`.CALC`, and EODHD's end like any index without a source.

- For NYSE and for NASDAQ: stocks up, down and unchanged, volume of each of the first two, new
  52-week highs and lows. For both together: the share of stocks above their 20, 50 and 200 day
  average. That is 17 series, close-only.
- They count common stocks by listing exchange, delisted ones included while they traded, on
  prices adjusted for splits.
- They are calculated back to 2016-01-04, where prices have been checked against a second
  source. TICK, TRIN and the S&P 500 percentages are not rebuilt: the first needs live data,
  the second follows from the series above, the third needs a member list we do not have.

### D6 — A company is recognised by its FIGI
Status: decided

EODHD named the former holder of a ticker `X_old`, and gave a renamed company its whole history
under the new ticker. Polygon does neither, so a ticker change would now cut the history in two.
Polygon does give each listing an ID that stays with it: NXTC and AVRX, one company before and
after 2026-12-14, share FIGI `BBG00BTH5153`. No two of 11,547 active tickers share one, and 90%
have one.

The first run stores FIGI and CIK (the company's SEC number) for every active row. From then on:

| Polygon shows | Means | Action |
|---|---|---|
| Our FIGI under the same ticker | No change | None |
| Our FIGI active under another ticker | Ticker change | Move everything stored to the new ticker; the row stays active |
| Another FIGI under our ticker, the CIK also differs, and ours is listed as ended | Ticker reused | Move the old company to `X_old`, add a new row |
| Another FIGI, same CIK | Same company, new ID | Store the new FIGI |

- `move_history` does the moving, as today. It gains a rename that leaves the row active.
- Without a FIGI, the CIK decides if exactly one active common stock has it. Otherwise nothing
  moves, and the report names the ticker.
- **Types and exchanges** keep our present words, because the API serves them. New rows are
  added for the Polygon types CS, ADRC, OS, GDR, NYRS (common stock) and ETF, ETN, ETV, ETS
  (ETF). A row we already have stays whatever its type: 181 active rows are funds, rights or
  units to Polygon.
- 379 of our 11,973 active rows are not in Polygon's list. They are marked delisted. That is 3%,
  below the 20% at which the run refuses to write.

### D7 — Splits and dividends are read by date, and prices still decide
Status: decided

- Each night reads the ex-dates of the last 30 days, and one older month in turn, so all months
  since 2016 are re-read about every 130 days. The present way, 1,200 symbols a night one by
  one, would take 4 hours at 5 calls a minute.
- A newly added symbol gets its full list once, with one call each for splits and dividends.
- The present rules stay: a split the prices contradict is refused, a stored one is removed
  only if prices contradict it or it moved, and a row corrected from another source is never
  overwritten.
- Several dividends on one ex-date are added up. EODHD often left out a special one.
- A dividend in another currency (1,433 of 52,946 rows in three months) is converted at the rate
  of the session before. If a comparison with EODHD's amounts does not agree within 1%, such
  rows are skipped and counted instead.
- **Spin-offs** come from Alpaca, because Polygon has none. The ratio is the parent's previous
  close divided by that close less the value of the shares handed out, at their first open.
  It is stored as a split, as EODHD's were. An event without a price for the new security is
  reported, not stored.
- **Stored history changes only by majority.** Where the stored row and Polygon differ, Alpaca
  decides. If all three differ, the stored row stays and is listed in the report.

### D8 — The switch of splits, dividends and symbols checks its own evidence
Status: decided

The comparison outside the repo saves both providers' answers every weekday morning from
2026-12-31, and already holds October to December. The cutover script of stage 4 reads those
files. It refuses to switch while fewer than ten mornings are saved, or while a difference has
no recorded cause. This keeps the two weeks the plan asks for without an implementation task
that waits for them.

Rejected: a setting that chooses the provider. Two live paths would both need tests, and going
back is a release of the previous version.

### D9 — `/api/v1/credits` stays and reports nothing
Status: decided

No provider we keep sells credits. The route already allows `credits: null` with a text in
`error`, so it answers that way and no client breaks.

### D10 — The S&P 500 list command goes
Status: decided

`mt data lists refresh-sp500` reads EODHD's fundamentals. The file it writes still holds no
symbols, so nothing depends on it. The command and the empty list are removed.

## Implementation Details

### Migration Plan

| Stage | Switches | Going back |
|---|---|---|
| 1 | Daily stock bars, state rows to `polygon` | Release the previous version; repaired prices from the saved rows |
| 2 | Indexes, breadth | Clear the end marks from the saved list; EODHD's key still works |
| 3 | Nothing; adds missing bars | Delete by the saved list of added bars |
| 4 | Splits, dividends, symbol list | Release the previous version; rows from the saved tables |
| 5 | Removes EODHD | The final copy of the indexes stays in `/data/backup/` |

Stages 1 to 4 leave the EODHD code of the later stages working. In stage 5 `MT_EODHD_API_KEY`,
`MT_EODHD_DAILY_LIMIT`, `MT_DAILY_PROVIDER` and `MT_CORPORATE_ACTIONS_PROVIDER` join
`REMOVED_SETTINGS`, so the installer deletes them and a leftover one stops the start with a
clear message.

Cancelling the subscription needs EODHD's website and the account's login. It happens after
stage 5 has run in production for one pass.

### API Contracts

- `GET /api/v1/symbols/{symbol}` gains `close_only_from: date | null`. From that date on, open,
  high and low equal the close.
- `GET /api/v1/symbols` shows ended indexes with `active: false`, and the 17 `.CALC` series.
- `GET /api/v1/credits` answers `{"credits": null, "error": "no provider with credits is in use"}`.
- `docs/api/reference.md`, `docs/api/agents.md` and `openapi.json` are updated. The reference
  gets the table of index sources and says what `.CALC` counts.

### Database / Storage Schema

One migration per stage that needs one:

- Stage 1: state rows of daily bars to `polygon`.
- Stage 2: `instruments.close_only_from date`.
- Stage 4: `instruments.figi text`, `instruments.cik text`; state rows of splits and dividends;
  the default `'eodhd'` of `splits.source` and `dividends.source` dropped, so that every writer
  names its source.

## Integration Points

### Provides to Other Slices

- One Polygon client for later work.
- `figi` and `cik`, which identify a company across ticker changes.
- Breadth series back to 2016.

### Consumes from Other Slices

- `move_history` (176), the price check and the split evidence (#107, #109), the accuracy check.
- trading-engine and trading-ui are told of the ended indexes, `close_only_from` and `.CALC`
  before stage 2 is released.

## Success Criteria

### Functional Requirements

- After one pass, every active stock that traded in the last session has its bar from Polygon.
- `GSPC`, `DJI`, `NDX`, `VIX`, `TNX` and `DXY` have the last session's close by the 05:35 pass,
  and every index in `sources.yaml` is no more than one session behind.
- Every active index row is in `sources.yaml`; every other index is marked as ended.
- A ticker change in Polygon's list moves the stored daily and minute bars to the new ticker.
- The four spin-offs of autumn 2026 (CTVA, MSGK, ENVX, IP) get a ratio the prices do not
  contradict.
- After stage 5, `rg -i "eodhd\.com|api_token"` finds nothing in `src/`, and the services run
  without the key.

### Technical Requirements

- Tests use saved real answers of each source, including Cboe's two file shapes, a 403 from
  Polygon and a grouped answer with fractional volume.
- Format, lint, types and the touched tests pass. No test calls a provider.
- `reference/daily-price-quality.md`, `.env_sample` and the runbook name the new sources.

### Integration Requirements

- The accuracy check, the price check and the minute pass give the same results as before.
- `mt data health` has rows `stock bars`, `indexes` and `corporate actions`. `stock bars` fails
  when the last session has under 90% of the symbols of the one before. `indexes` names the late
  ones. The existing `daily data` row alone would stay green while either half was missing.

### Verification Walkthrough

The commands marked *new* do not exist yet. Production steps run in Phase 7.

1. One session, nothing written (*new*):
   ```bash
   mt data daily market-day 2026-12-29 --dry-run
   ```
   Expected: about 12,000 bars read, the number that match active symbols, and 0 written.
2. The indexes, compared with what is stored (*new*):
   ```bash
   mt data indexes check --sessions 10
   ```
   Expected: one line per source with the number compared and the number off by more than
   0.05%, and a cause beside each index that is off.
3. Ticker changes, nothing written:
   ```bash
   mt data instruments update --dry-run
   ```
   Expected: added, ended and moved tickers. Run against a test database seeded with NXTC, it
   shows `NXTC -> AVRX` as a rename.
4. The evidence for the switch (*new*):
   ```bash
   python scripts/cutover_195_corporate_actions.py --check
   ```
   Expected: the mornings found, the differences, and how many have no cause. Exit code 0 only
   if there are ten mornings and none without a cause.
5. After each stage's release:
   ```bash
   sudo mt-run data health
   curl -s "$MT_API/api/v1/bars/GSPC.INDX?granularity=1d&limit=1"
   ```
   Expected: the three new rows pass, and the bar is the last session's.
6. After stage 5:
   ```bash
   rg -i "eodhd\.com|api_token" src/ ; systemctl start mt-daily-pass && systemctl status mt-daily-pass
   ```
   Expected: no match, and a pass that ends without an error while the key is unset.

### Test Cases

- Polygon refuses today's session because it is not over: no error, asked again next pass.
- Polygon returns an empty list for a past session: nothing is written and the pass reports it.
- A session missed for a week is read once Polygon answers again.
- Cboe's file ends a session early: the index is late, and no bar is invented.
- An index missing from Polygon's answer for three sessions: the `indexes` row names it.
- A new symbol that split since 2016: its older volume is stored in today's shares.
- A ticker passes to a new company the day the old one is delisted: two rows, no mixed history.
- A company changes ticker, and its old ticker is reused within the same run: both are handled,
  the change first.
- A FIGI changes but the CIK does not: nothing moves.
- Two dividends on one ex-date: one row with the sum.
- A split filed under the old ticker after a change is stored under the new one.
- A Treasury holiday that is a trading day: no yield for that day, and the row stays green.

## Risk Assessment

### Technical Risks

- **The free plans may shrink.** The key now serves more than the free plan promises, and
  Alpaca's corporate actions have not been tried without the paid plan.
- **A wrong move mixes two companies' prices.** That is hard to see afterwards.

### Mitigation Strategies

- Each source has its own health row, so a refusal shows within a day. Spin-offs are the only
  data that rests on Alpaca's untested endpoint, and there are about 10 a month.
- A move needs a matching FIGI, or a CIK with one candidate. The run reports every move, and a
  dry run lists them before the first real one.

## Implementation Notes

### Development Approach

- Build in the order of the stages. Stages 1 to 3 do not depend on the comparison files, so the
  mornings add up meanwhile.
- Start stage 3 while the paid Alpaca plan is active. The free one works too, only slower.
- Stage 4 is the hardest. Write `ticker_changes.py` first, as pure functions over saved lists.
- Before stage 5, save all index histories from EODHD to
  `/data/backup/eodhd-indexes-final-{date}/` (905 calls of the 100,000 a day) and check that
  every file opens.
- Delete the comparison outside the repo (`~/provider-compare` and its cron line) after stage 4
  is proven.
- Relative effort: 4 of 5. If the task files grow past what one session can hold, stages 1 to 3
  and stages 4 to 5 are the natural halves.

### Special Considerations

- The daily rollups refresh only with a closed window. A refresh without an end date would store
  the unfinished month.
- Every URL that carries a key is kept out of logs and errors. Polygon and Alpaca take the key in
  a header; EODHD takes it in the URL until stage 5.
