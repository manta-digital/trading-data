---
docType: slice-design
slice: minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard
project: trading-data
parent: user/architecture/140-slices.data-quality-operations.md
dependencies: []
interfaces:
- 179
- 180
dateCreated: 20261223
dateUpdated: 20261224
status: not_started
turns: 41
promptTokens: 3590932
cachedTokens: 3351748
cacheWriteTokens: 239142
completionTokens: 47459
durationSeconds: 602.7
costUsd: 3.533187
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 3.5331871
    completionTokens: 47459
---

# Slice Design: minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard

## Overview

For seven months nothing compared stored minute bars with an independent figure
([issue #93](https://github.com/manta-digital/trading-data/issues/93)). Two provider
faults went unseen: four extra copies of the closing auction per day since mid-2023,
and about 40% of volume missing from 2026-12-07. Both show at once when a session's
minute volume is divided by its daily volume.

This slice adds that division in three places:

1. A `minute volume vs daily` row in `mt data health`, over every liquid stock and ETF
   of the last collected session.
2. `mt data minute-volume`, the same rule on any session or range of sessions, in any
   database. Slice 179 needs it to report on the restored history.
3. `mt data minute-scorecard`, a close look at five symbols on three sessions, from
   stored bars or from Alpaca trades.

It replaces the design committed at `d17f15eb`, which was built around Polygon. Every
figure below was measured on 2026-12-23 against the daily volumes corrected on
2026-12-21, except where the text says otherwise.

## Value

- A fault of either measured kind fails `mt-health.service` at the first health run
  after the session is collected.
- Slice 179 can report, session by session, how far the restored bars are from daily
  volume.
- Slice 180 has its acceptance test, and the Alpaca trades client and volume rule it
  builds bars with, already checked against daily volume.

## Technical Scope

Included:

- The reconciliation rule, its query and the health row.
- `mt data minute-volume` and `mt data minute-scorecard`.
- A read-only Alpaca trades client for one symbol and time span, and the rule for which
  trades count toward volume. It is a comparison source: nothing it returns is stored.
  Architecture 140's scope is amended with this design to allow that.
- Settings `alpaca_api_key` and `alpaca_api_secret`, and both variables in `.env_sample`.
- Fixtures and the script that cuts them.
- Runbook 100, architecture 140, README and CHANGELOG entries.

Excluded:

- Any write to a database, and any provider column (179).
- Building or storing price bars from trades, a whole-market or resumable trades pull,
  and the `alpaca` minute provider (180).
- Changing `minute data`, `minute session mass` or the off-tape rows, which keep failing
  on production while it holds no minute bars.
- Starting the minute timers.
- An API route. The verdict already reaches `mt data overview` through the health run.

## Dependencies

### Prerequisites

- No slices.
- For the tests: `MT_TIMESCALE_TEST_URL`, the test cluster, as for every integration test.
- For fixtures and the walkthrough, not for tests:
  - the restored backup, `psql -h /data/restore-20261213/conf/sock -p 5499 -U postgres
    -d trading`, read-only, running on 2026-12-23. A reboot stops it; start it with
    `pg_ctl` and `/data/restore-20261213/conf/postgresql.conf`;
  - the EODHD daily copy of 2026-12-21, `/data/eodhd-final-pull/eod/<symbol>.json.gz`;
  - `MT_ALPACA_API_KEY` and `MT_ALPACA_API_SECRET` (free plan, both in `.env`).

### Interfaces Required

- `select_judged_session` and `fetch_candidate_sessions`
  (`cli/commands/minute_session_mass.py`), already called by `gather`.
- `HealthCheck` and `CheckSeverity` (`cli/commands/health.py`).
- `trading_sessions`: session and extended bounds, NYSE from 2020-01-02 to 2028-12-29.
- `splits`, `daily_ohlcv`, `minute_ohlcv`, `instruments`.
- `et_day_start` (`data/quality/off_tape_store.py`), `compute_k_factor`
  (`data/adjustment/k_factor.py`), `RetryPolicy` and `request_with_retry`
  (`api/http_retry.py`), `EodhdType` (`data/universe/eodhd_classification.py`).

## Architecture

### Component Structure

| File (under `src/manta_trading/`) | Holds |
|---|---|
| `data/quality/minute_volume.py` | `SessionWindow` and its reader; the market-wide query, returning one `SymbolVolume` (symbol, minute sum or none, as-traded daily volume) per symbol; the pure `judge_session_volume(volumes: Sequence[SymbolVolume]) -> SessionVerdict` (status, counts, median); the read-only connection both commands use |
| `cli/commands/health_minute_volume.py` | `gather_minute_volume(conn, session, *, now)` returning one `HealthCheck` |
| `cli/commands/minute_volume.py` | the `minute-volume` and `minute-scorecard` commands: arguments and rendering |
| `data/quality/minute_scorecard.py` | `ScorecardRow`, the pure metrics, the source `StrEnum` and one reader per source; the command chooses the reader, because the checks before an Alpaca run are its own |
| `data/historical_minute/data_structures.py` | `MinuteVolumeBar` (minute, volume, first price), added |
| `data/historical_minute/alpaca_trades.py` | `AlpacaTradesClient`, `counts_toward_volume`, `volume_by_minute` |
| `constants.py` | new constants: every threshold, the scorecard symbols and sessions, and `OVERNIGHT_VOLUME_FIRST_SESSION` (2026-12-07, the first session whose daily volume includes the evening before) |

Nothing under `data/` imports from `cli/`: the health row passes the session's date, not
its `TradingSessionBounds`.

### Data Flow

```
trading_sessions ─ SessionWindow ─┬─ market query ─ SymbolVolume ─ judge ─ health row / minute-volume
                                  │   (minute_ohlcv, daily_ohlcv, splits, instruments)
                                  └─ one symbol's minutes ─ ScorecardRow ─ minute-scorecard
                                      (minute_ohlcv, or Alpaca trades)
```

### State Management

None. The health run is recorded by the existing `--record` path.

## Technical Decisions

### D1 — What is divided by what
Status: decided

For one symbol and session:

    ratio = sum of minute volume over the session's span / as-traded daily volume

**As-traded daily volume** is the stored daily volume times
`compute_k_factor(symbol, session, splits, [], {})`, the project's one definition of the
split factor, called without dividends. The reader passes only splits with `ex_date` up to
today. EODHD restates daily volume in current shares; minute bars are as traded. On
2026-06-02, 182 liquid symbols had split since. With the factor, 146 of the 182 have a
ratio between 0.5 and 2; without it, only 38 of the 182 do. Most of those still outside
hold a daily volume stored before a later split and never restated; they count as out of
band, within the limit in D3.

**The span** depends on the session date, because the daily bar changed what it counts
when overnight trading began:

| Session | Span |
|---|---|
| before 2026-12-07 (`OVERNIGHT_VOLUME_FIRST_SESSION`) | the ET calendar day |
| from 2026-12-07 | from the previous session's extended close to this session's extended close |

- Checked with Alpaca trades on 30 random stocks of 1 to 8 million shares per session:
  the span from the previous extended close gives a ratio within 1% on 30 of 30 on
  2026-12-08 and 30 of 30 on Monday 2026-12-14. Leaving the overnight hours out gives
  28 of 30 on 2026-12-08, the worst at 0.54.
- The previous *session's* close, not the previous day's: Monday's span then starts on
  Friday evening and takes in Sunday night's trades.
- One rule for both periods was rejected. Before 2026-12-07 EODHD stamps a copy of the
  closing auction at 20:00 ET on ETFs, which the later span would give to the next day.
- All bars are summed, without the `off_tape` filter: the check judges what was stored.
- The daily row is matched by equality on its timestamp, 00:00 UTC on the session date.

### D2 — Which symbols are judged
Status: decided

Every symbol whose as-traded daily volume is at least 1,000,000 shares
(`MINUTE_VOLUME_LIQUID_MIN_SHARES`) and whose `eodhd_type` is not `EodhdType.INDEX`:
index bars carry a volume but have no trades of their own.

A liquid symbol with no minute bars is counted and shown in the detail, and is not part of
the verdict. Whether bars are there at all is judged by gap detection and
`minute session mass`; architecture 140 keeps completeness and quality apart.

A session with fewer than 500 liquid symbols that have minute bars
(`MINUTE_VOLUME_MIN_SYMBOLS`) fails as "too few symbols to judge". The lowest count
measured is 1,152 (2020-06-01).

### D3 — The band and the limit
Status: decided

A symbol is in band when its ratio is from 0.95 to 1.05. A session fails when more than
25% of its liquid symbols that have minute bars are out of band. The band is centred on 1
for every provider: minute volume matches daily volume or it is wrong.

Stored EODHD minutes against corrected daily volume:

| Session | With bars | Above | Below | Out of band | Median | No bars |
|---|---|---|---|---|---|---|
| 2020-06-01 | 1,152 | 18 | 601 | 53.7% | 0.945 | 641 |
| 2022-03-09 | 1,533 | 24 | 786 | 52.8% | 0.947 | 512 |
| 2024-06-12 | 1,537 | 1,102 | 57 | 75.4% | 1.137 | 276 |
| 2025-11-28 | 1,338 | 906 | 45 | 71.1% | 1.137 | 111 |
| 2026-12-01 | 2,499 | 1,821 | 10 | 73.3% | 1.167 | 130 |
| 2026-12-08 | 2,286 | 34 | 2,142 | 95.2% | 0.653 | 122 |

These use the ET calendar day for every session; with D1's span the last row changes
by less than one point.

No stored session is sound, so the other side of the limit is measured in two parts.

**The daily bar's own revisions.** A session is judged against the first daily bar EODHD
published, before its later revisions. The final volume divided by the volume first stored
is the out-of-band share that even perfect minute bars would show:

| Session | With bars | Above | Below | Out of band |
|---|---|---|---|---|
| 2026-10-19 | 2,199 | 104 | 67 | 7.8% |
| 2026-11-18 | 2,425 | 114 | 57 | 7.1% |
| 2026-12-01 | 2,480 | 89 | 45 | 5.4% |
| 2026-12-04 | 2,247 | 152 | 29 | 8.1% |
| 2026-12-08 | 2,271 | 106 | 24 | 5.7% |
| 2026-12-10 | 2,401 | 101 | 16 | 4.9% |

**The error of minutes built from trades.** Alpaca trades put 30 of 30 sampled stocks in
band on 2026-12-08 and on 2026-12-14, and 29 of 30 on 2026-12-21, where the daily bar was
not yet revised. This is a sample of stocks, not a whole session. Slice 180 loads the first
whole session of such bars.

- Revisions alone reach 8.1%; the least wrong faulty session is at 52.8%. The limit of 25%
  is three times the first and less than half the second.
- Rejected: a 2% band. Revisions alone put about twice as many symbols above it on
  2026-12-04 as above 5%, which leaves too little room under the limit.
- Restored EODHD history fails, before mid-2023 as well, where the closing auction is
  absent. That is the finding slice 179 reports, not a reason for a second band.
- Rejected: separate limits above and below. One limit separates every session measured;
  the detail line prints both counts, which names the fault.
- Rejected: a band per provider. It would pass a provider whose bars do not add up.

### D4 — The health row
Status: decided

The row judges the session `select_judged_session` already returns for
`minute session mass`. With a daily collecting pass that is within a day of the session.

| State | Row |
|---|---|
| no completed session | `FAIL`, as the sibling rows |
| no daily bars for the session | `FAIL` |
| no minute bars for any symbol | `INFO`, not counted |
| too few symbols to judge, or over the limit | `FAIL` |
| within the limit | `OK` |

The first line that applies decides.

The third line is the parked state. The row says "no minute bars to compare: equity
minutes are parked, or the pass did not collect (see `minute session mass`)", with
`CheckSeverity.INFORMATIONAL`.

- It starts judging on its own when slice 180 loads the judged session. No setting has to be
  turned back on.
- It hides nothing: `minute session mass` detects a session with no bars, and fails, now
  and after slice 180.
- Rejected: a "minutes parked" setting. It would have to be cleared by someone, and a
  forgotten one silences the check.

The query runs in a savepoint under `SET LOCAL statement_timeout` with
`HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT`. A timeout is a failing row and the remaining
checks still run, as `health_coverage.py` does for coverage parity. On the restored backup
one session takes about 0.3 seconds, query and rule together.

### D5 — `mt data minute-volume`
Status: decided

`--from D [--to D]` judges every NYSE session in the range, one line each, oldest first,
printed as each is judged. `--to` defaults to `--from`. `--db-url` reads another
database; the default is the configured one.

- Exit 0 when every session passes, 1 when any fails, 2 when it could not run. A session
  with no minute bars counts as failing here: the caller asked about it by name.
- A range with no session in `trading_sessions` is exit 2. The calendar starts on
  2020-01-02, so older sessions cannot be judged; the repeated auction volume starts in
  2023.
- A range holding a session whose span has not ended is exit 2 naming that session, before
  any is judged. The calendar runs two years ahead, and such a session has no volume yet.
- Both commands open their connection with `DB_CONNECT_TIMEOUT_SECONDS` and the options
  `default_transaction_read_only=on` and `statement_timeout` (the health row's value), so
  both hold in any transaction mode. A timeout or database error is exit 2; the lines
  already printed stay.
- Rejected: an option on `mt data health`. Health answers "does anything need a human
  now"; a date range would apply to one row of many.

### D6 — `mt data minute-scorecard`
Status: decided

Symbols (`SCORECARD_SYMBOLS`): NYSE `JPM`, `XOM`, `IBM`; NASDAQ `AAPL`; NYSE Arca ETF
`IWM`. Sessions (`SCORECARD_SESSIONS`): 2026-12-01 (regular), 2026-11-27 (early close),
2026-12-08 (overnight trading, EODHD volume missing). `--sessions` replaces the sessions
for one run, so the scorecard can be run on a session the health row failed.

For each symbol and session:

| Line | Definition |
|---|---|
| ratio | minute sum, as-traded daily volume and their ratio, by D1 |
| hours | count of minutes with volume, first and last minute in ET, and how many lie outside the session's extended hours |
| after close | the three largest minutes at or after the session close: time, volume, first price |
| repeated block | below; "none" when absent |

A repeated block is two or more minutes at or after the close with the same first price,
each at least 0.5% of daily volume (`SCORECARD_REPEAT_MIN_DAILY_SHARE`), whose volumes
are within 2% of the largest in the block (`SCORECARD_REPEAT_VOLUME_TOLERANCE`). A larger
minute at the same price that is outside the 2% is not part of the block and does not hide
it: compared with the largest minute at that price instead, `IWM`'s copies on 2026-12-01
and 2026-11-27 are missed. When several blocks qualify, the one with the most minutes is
reported, then the one with the larger volume. Measured copies differ by up to 1.96%; the
shared price separates a copy from two large real prints.

The scorecard reports and does not judge: exit 0 when it ran, 2 when it could not. A
symbol and session with no minutes from the source is exit 2 naming both. Blocks are
printed as each is finished, and those already printed stay.

### D7 — Two sources of minutes
Status: decided

`--source stored` reads `minute_ohlcv`. `--source alpaca` fetches trades and sums them by
minute. Each is a function from symbol and window to a list of `MinuteVolumeBar`, chosen by a
`StrEnum` that is also the option's type. The daily
volume comes from the database for both, so an Alpaca run compares two providers.

`AlpacaTradesClient`:

- `GET https://data.alpaca.markets/v2/stocks/{symbol}/trades` with `feed=sip`,
  `limit=10000` and `page_token`; the two credentials go in the request headers.
- One request at a time, one symbol after another. The default run is about 350 requests.
  It took about seven minutes on 2026-12-23 and 97 seconds on 2026-12-24, which is 213
  requests a minute. It still needs no rate limiter: by Alpaca's response headers the free
  plan allows a burst of 200 and gives back 200 a minute, so the run stays inside it, and a
  429 would be over within the first retry's wait. Progress goes to stderr.
- A symbol is finished when `next_page_token` is null. Reaching
  `ALPACA_MAX_PAGES_PER_SYMBOL` (500; the most measured is 71) is an error. The
  `RetryPolicy` timeouts bound each request.
- `request_with_retry` returns 401, 403, 404 and 500 responses without raising, so the
  client calls `raise_for_status()` on every response. `httpx.HTTPError`, a body that is
  not JSON and a body without `trades` all end the run with exit 2, naming the symbol and
  session. A partial sum is never printed.
- The span must have ended at least 15 minutes ago, the free plan's delay; otherwise
  exit 2 naming the session.

`counts_toward_volume(trade)`: false when the sale conditions include `M` (official
close), `Q` (official open) or `9` (corrected close), or when the update flag is
`canceled` or `incorrect`; true otherwise. With this rule the 15 default symbol-sessions
have ratios of 1.0001 to 1.0062. For JPM on 2026-12-01 it leaves out 5,422,540 shares.

- Rejected: Alpaca's ready-made minute bars. They leave out minutes with only odd lots
  and sum to 63% to 78% of daily volume on small stocks.
- Rejected: an entry in the provider registry. Its key check knows one key per provider,
  and slice 180 adds the provider itself. The command checks both settings before any
  call and names the missing variable.
- Slice 180 extends this module with the whole-market pull and the price rules.

### D8 — Fixtures
Status: decided

`scripts/cut_minute_volume_fixtures.py` writes to `test/fixtures/minute_volume/`. The
implementing agent runs it and commits the files. A rerun overwrites every file.

    uv run python scripts/cut_minute_volume_fixtures.py --db-url "$RESTORE" \
        --eodhd-dir /data/eodhd-final-pull/eod

- **Market, faulty:** one CSV per session of symbol, minute sum (empty when none), stored
  daily volume and splits since for all liquid symbols, from the restored backup:
  2020-06-01, 2026-12-01, 2026-12-08.
- **Market, revisions only:** the same columns for 2026-12-04, with EODHD's final volume (the
  2026-12-21 copy) as the minute sum and the backup's first-stored volume as the daily
  volume. It is constructed: it shows that revisions alone do not fail a session, not that
  a real session passes.
- **Scorecard, stored:** the bars of `JPM` and `IWM` on the three sessions.
- **Scorecard, Alpaca:** the unmodified response pages for one thinly traded stock on
  2026-12-08, chosen so that it has overnight trades and at least one trade with
  condition `M`, and fetched with a small page limit so that there are two or more pages.

## Implementation Details

### API Contracts

No HTTP route.

```
mt data minute-volume --from 2026-12-01 [--to 2026-12-04] [--db-url URL]
mt data minute-scorecard --source stored|alpaca [--sessions 2026-12-01] [--db-url URL]
```

Health rows (`OK` from the constructed fixture, `FAIL` from the restored backup):

```
OK   minute volume vs daily  2026-12-04: 8.1% of 2,247 liquid symbols off daily volume by more than 5% (limit 25%); 152 above, 29 below; median 1.00; 36 more without bars
FAIL minute volume vs daily  2026-12-08: 95.3% of 2,277 liquid symbols off daily volume by more than 5% (limit 25%); 49 above, 2,122 below; median 0.66; 41 more without bars
INFO minute volume vs daily  2026-12-21: no minute bars to compare: equity minutes are parked, or the pass did not collect (see minute session mass)
```

Scorecard block:

```
JPM  2026-12-01  stored
  minute sum 11,051,922   daily 5,735,172   ratio 1.927
  735 minutes, 04:00 to 19:55 ET, 0 outside extended hours
  after close: 16:00 2,950,522 @324.30 | 18:30 1,329,038 @324.11 | 16:10 1,329,015 @324.11
  repeated block: 3 of about 1,329,038 @324.11 at 16:10, 18:30, 19:00
```

## Integration Points

### Provides to Other Slices

- **179:** `mt data minute-volume --from … --to …` over the restored history. Its lines
  are the findings that slice reports.
- **180:** `judge_session_volume`, which takes `SymbolVolume` records from any source, to
  compare new bars with stored ones before replacing a session; `AlpacaTradesClient` and
  `counts_toward_volume`; `SessionWindow` for the overnight span; and the health row,
  which starts judging when its sessions load.

### Consumes from Other Slices

- 921: the judged session. 174: extended bounds in `trading_sessions`. 171:
  `et_day_start`. None of them changes.

## Success Criteria

### Functional Requirements

- [x] `mt data health` prints a `minute volume vs daily` row in every state of D4; only
  `OK` and `FAIL` count toward the verdict.
  Shown by `test_health_minute_volume.py::test_each_state` (unit).
- [x] The rule passes the revisions-only 2026-12-04 fixture and fails the 2020-06-01, 2026-12-01
  and 2026-12-08 fixtures.
  Shown by `test_minute_volume.py::TestJudgeFixtures`.
- [x] `mt data minute-volume` prints the same figures as the health row for the same
  session and database, run at the same time.
  Shown by the integration test `test_the_command_prints_the_rows_detail`.
- [x] `mt data minute-scorecard --source stored` on the restored backup shows the repeated
  blocks and hours in the walkthrough.
  Shown by walkthrough step 3; output under Task 12.
- [x] `mt data minute-scorecard --source alpaca` gives a ratio from 0.99 to 1.01 and no
  repeated block for all 15 default symbol-sessions.
  Shown by walkthrough step 4 on 2026-12-24: 1.000 to 1.006, no block.
- [x] On production, with no minute bars, the row reads `INFO` and the count of failing
  checks is unchanged.
  Shown by `uv run mt data health` on production's database: `INFO`, and 10 failing
  checks before and after (Tasks 0 and 15).

### Technical Requirements

- [x] Rules, metrics and the trade parser are unit-tested on the committed fixtures.
  Shown by `test_minute_volume.py`, `test_minute_scorecard.py` and `test_alpaca_trades.py`.
- [x] An integration test loads a throwaway database from a market fixture, one minute bar
  per symbol, and gets the fixture's verdict through the real query. It includes a symbol
  with a later split and an index.
  Shown by `test/integration/test_minute_volume_query.py`.
- [x] The span's edges are unit-tested on `SessionWindow`.
  Shown by `test_minute_volume.py::TestSessionWindow`.
- [x] No test reads a provider, the restored backup or the production URL.
  Shown by the test runs, which had only `MT_TIMESCALE_TEST_URL` set; the client's tests
  use `httpx.MockTransport`.
- [x] No credential appears in any log line or error message.
  Shown by the client's failure tests and the malformed-URL and bad-credential command
  tests, which search the output for the credential.
- [x] Runbook 100 explains the row's states and what to do on `FAIL`; architecture 140
  gains a section on the reconciliation rule; README and CHANGELOG list the row and the
  two commands.
  Shown by the documents.

### Verification Walkthrough

Run on 2026-12-24 with the results shown. Production holds no minute bars, so the stored
runs read the restored backup, as OS user `manta`. Run the commands from the checkout, whose
`.env` holds the database URL and the Alpaca credentials. Nothing here writes.

```bash
RESTORE='postgresql://postgres@/trading?host=/data/restore-20261213/conf/sock&port=5499'

# 1. The check on an old session, a four-copies session and a missing-volume session.
uv run mt data minute-volume --from 2020-06-01 --db-url "$RESTORE"
uv run mt data minute-volume --from 2026-12-01 --db-url "$RESTORE"
uv run mt data minute-volume --from 2026-12-07 --to 2026-12-08 --db-url "$RESTORE"
```

The third command prints:

```
FAIL 2026-12-07: 96.0% of 2,331 liquid symbols off daily volume by more than 5% (limit 25%); 37 above, 2,201 below; median 0.63; 36 more without bars
FAIL 2026-12-08: 95.3% of 2,277 liquid symbols off daily volume by more than 5% (limit 25%); 49 above, 2,122 below; median 0.66; 41 more without bars
```

Expected: every line `FAIL`, exit 1 from each command. The backup has its own daily bars,
from before the correction, and its own symbol list, so the counts differ a little from the
table in D3:

| Session | With bars | Above | Below | Out of band | Median | No bars |
|---|---|---|---|---|---|---|
| 2020-06-01 | 1,169 | 21 | 636 | 56.2% | 0.94 | 611 |
| 2026-12-01 | 2,505 | 1,842 | 56 | 75.8% | 1.17 | 40 |
| 2026-12-07 | 2,331 | 37 | 2,201 | 96.0% | 0.63 | 36 |
| 2026-12-08 | 2,277 | 49 | 2,122 | 95.3% | 0.66 | 41 |

```bash
# 2. The fixtures through the rule and the real query. Only MT_TIMESCALE_TEST_URL is
#    exported, from .env with its quotes stripped. The two tiers run separately: they
#    hold packages of the same name, which pytest cannot collect together.
K="minute_volume or minute_scorecard or alpaca_trades"
uv run pytest test/unit -k "$K"
uv run pytest test/integration -k "$K"

# 3. The scorecard on stored bars.
uv run mt data minute-scorecard --source stored --db-url "$RESTORE"
```

Expected for 2: 129 and 22 passed.

Expected for 3: 15 blocks and exit 0. `JPM`, `XOM` and `IBM` on 2026-12-01 show a block at
16:10, 18:30 and 19:00, and `IWM` at 16:10, 18:30 and 20:00. On 2026-11-27 the blocks come three hours
earlier, and `IWM` shows two (15:30 and 17:00). `AAPL` shows none: its copies are inside
the 16:00 minute. On 2026-12-08 there are no blocks, and bars start at 21:00 ET the evening
before (79 outside extended hours for `JPM`). The backup's daily volumes predate the
correction, so its ratios differ from the example above: `JPM` on 2026-12-01 reads 2.088.

```bash
# 4. The same symbols from Alpaca trades, against production's daily volume.
uv run mt data minute-scorecard --source alpaca
```

Expected for 4: 15 blocks and exit 0, `repeated block: none` in each, and these ratios. The
trades so far are printed on stderr after each of the 345 pages; the run took 97 seconds.

| Symbol | 2026-12-01 | 2026-11-27 | 2026-12-08 |
|---|---|---|---|
| JPM | 1.001 | 1.002 | 1.001 |
| XOM | 1.001 | 1.000 | 1.000 |
| IBM | 1.001 | 1.001 | 1.001 |
| AAPL | 1.004 | 1.006 | 1.004 |
| IWM | 1.000 | 1.000 | 1.000 |

The first block reads:

```
JPM  2026-12-01  alpaca
  minute sum 5,742,200   daily 5,735,172   ratio 1.001
  764 minutes, 04:00 to 19:55 ET, 0 outside extended hours
  after close: 16:00 1,620,543 @324.30 | 16:24 155,136 @324.98 | 16:57 121,255 @324.11
  repeated block: none
```

```bash
# 5. The health row on production, after the release that carries this slice.
mt-run data health
```

Expected: `INFO minute volume vs daily  <session>: no minute bars to compare: …`, until
slice 180 loads the judged session. Before the release the same line comes from
`uv run mt data health` in the checkout. On 2026-12-24 it read:

```
INFO minute volume vs daily      2026-12-23: no minute bars to compare: equity minutes are parked, or the pass did not collect (see minute session mass)
```

### Test Cases

- Ratio of exactly 0.95 or 1.05: in band. Exactly 25% out of band: passes.
- Liquid symbol with a daily bar and no minute bars: not judged, counted as "without bars".
- Daily bar with volume 0: not liquid, never divided by.
- 4-for-1 split after the session: daily volume divided by 4 before the comparison and
  before the liquidity test.
- Split with `ex_date` on the session date: no factor.
- 1-for-10 reverse split after the session: daily volume multiplied by 10.
- Monday 2026-12-14: minutes from Sunday evening count toward Monday.
- 2026-12-07, the first overnight session: the span starts at Friday's extended close.
- The session after an early close: the span starts at that session's 17:00 ET close.
- ET-calendar-day session with a 20:00 ET bar: the bar counts toward that day.
- No minute bars at all: health row `INFO`; `minute-volume` prints `FAIL` and exits 1.
- No daily bars for the session: `FAIL`, "no daily bars to compare with".
- Neither daily nor minute bars: `FAIL`, "no daily bars to compare with".
- 499 liquid symbols with bars: `FAIL`, "too few symbols to judge".
- Health query times out: the row is `FAIL` and the later checks still run.
- `minute-volume` times out on the third session of a range: two lines printed, exit 2.
- `--from` and `--to` on a weekend: exit 2, naming the range.
- `--to` on a session whose span has not ended: exit 2 naming it, nothing judged.
- Two after-close minutes with equal volume and different first prices: no block.
- Three equal after-close minutes each under 0.5% of daily volume: no block.
- Copies and one larger after-close minute at the same price: the copies are the block.
- Early close: a minute at 13:10 ET is after the close; one at 17:30 ET is outside
  extended hours.
- Trade with conditions `["@", "M"]`: not counted. Trade marked `canceled`: not counted.
- Trades split over two pages in the same minute: summed once each; first price from the
  first page.
- Alpaca returns 429 until the retries run out: exit 2 naming symbol and session, and no
  block for that symbol.
- Alpaca returns 403: exit 2 naming symbol and session, no ratio.
- Alpaca keeps returning a page token: exit 2 at the page cap.
- `--source stored` on a database with no minute bars: exit 2 naming symbol and session.
- `MT_ALPACA_API_SECRET` unset with `--source alpaca`: exit 2 naming it, before any call.
- Scorecard symbol with no daily bar that session: exit 2, no ratio.

## Implementation Notes

### Development Approach

1. Fixtures script and fixtures.
2. `SessionWindow`, the query and the rule, then the health row and `minute-volume`.
3. Scorecard metrics and the stored source.
4. Alpaca settings, client and source.
5. Documents, then the walkthrough.

Effort: 2/5.

### Special Considerations

- The daily volume is revised for several sessions after it is first stored. Running
  `minute-volume` on a session a week later gives a slightly lower out-of-band share than
  the health row did that morning.
- A failing row means the minute bars or the daily bars are wrong. The scorecard on that
  session with `--source alpaca` tells which: a ratio near 1 there clears the daily bar.
