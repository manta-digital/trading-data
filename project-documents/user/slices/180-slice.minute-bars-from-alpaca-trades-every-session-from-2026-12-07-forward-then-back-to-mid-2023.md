---
docType: slice-design
slice: minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023
project: trading-data
parent: user/architecture/140-slices.data-quality-operations.md
dependencies:
- 178
- 179
interfaces: []
dateCreated: 20261226
dateUpdated: 20261228
status: complete
turns: 128
promptTokens: 9484540
cachedTokens: 8735861
cacheWriteTokens: 748561
completionTokens: 135930
durationSeconds: 1512.6
costUsd: 10.748762
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-6:
    rounds: 2
    costUsd: 10.748762500000002
    completionTokens: 135930
revision_number: 1
---

# Slice Design: minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023

## Overview

EODHD's minute bars have been unusable since 2026-12-07, and from 2023-06-20 they count
the closing auction several times. This slice builds one-minute bars from Alpaca's trades
instead. It loads every session from 2026-12-07 on, keeps up each night, and then works
backward from 2026-12-04, replacing EODHD's sessions until it reaches 2023-06-20.

Figures below were measured on 2026-12-26 with Alpaca's free plan, on random symbols of three
sessions (2023-07-12, 2024-06-12, 2026-12-08), and on a throwaway cluster with production's
PostgreSQL and TimescaleDB versions.

## Value

- Minute, hourly and other intraday bars are current again, and are updated every night.
- A day's minute volume matches its daily volume, closing auction included.
- Prices do not change where EODHD was right.
- The last extended hour of winter Fridays is filled
  ([#92](https://github.com/manta-digital/trading-data/issues/92)).

## Technical Scope

Included:

- A client for many symbols at a time, within the free plan's limits.
- The rules that turn trades into bars, and the off-tape marks taken from sale conditions.
- One loader for sessions from 2026-12-07 on and for the history, resumable at any point.
- Replacing sessions, with their gap rows and rollups kept consistent.
- The nightly pass and its timer, and the health rows that watch it.
- Removal of the EODHD intraday fetch.
- A cutover script, API references, runbook 100, architecture 140, README and CHANGELOG.

Excluded:

- Sessions before 2023-06-20. They keep EODHD's bars.
- Keeping the trades (D3), and any paid Alpaca plan.
- New API fields or endpoints.
- The accounting timer (`mt-accounting-pass.timer`). It stays off, as the Project Manager
  left it.
- Deleting the backup of the old minute data.

## Dependencies

### Prerequisites

- Slice 178 (complete): the volume check, the daily-volume reader and the counting rule.
- Slice 179: `minute_ohlcv.provider`, the restored history and the `UNKNOWN` gap rows. Its
  production restore must have finished before this slice's cutover. Building and testing do
  not need it.
- `MT_ALPACA_API_KEY` and `MT_ALPACA_API_SECRET`, both in the checkout's `.env`.

### Interfaces Required

- `SessionWindow`, `read_session_windows`, `read_symbol_volumes`, `judge_session_volume` and
  `counts_toward_volume` (178).
- `data/locking.py`, whose minute locks gain one shared key (D4).
- `cutover_common.py`, `upgrade_production.py` and `deploy/lib/env_add_keys.sh`.

## Architecture

### Component Structure

| Part | Holds |
|---|---|
| `data/historical_minute/alpaca_trades.py` | the client; gains `fetch_batch(symbols, start, end, on_page)`, which hands each page over as trades per symbol |
| `data/historical_minute/alpaca_symbols.py` | our ticker spelling to Alpaca's (D8) |
| `data/historical_minute/trade_bars.py` | trades to bars, pure (D2) |
| `data/historical_minute/provider.py` | gains `MinuteProviderName.ALPACA` |
| `data/acquisition/alpaca_minutes/` | the loader: `plan.py` (which session is next), `pull.py` (trades to staged bars), `identity.py` (D7), `publish.py` (staged bars to `minute_ohlcv`), `ledger.py` |
| `data/acquisition/daemon/runner.py` | runs the loader as the minute pass |
| `market/schema/migrations/minute.py` | migration 074: three tables, the refresh procedure and its job, the status view (D10) |
| `cli/commands/health_minute_loads.py` | the new health row (D10) |
| `scripts/cutover_180_alpaca_minutes.py` | release, first loads, timer and checks |

`data/acquisition/daemon/minute.py`, with its trailing and backfill phases, is removed.

### Data Flow

Trades are staged as bars per symbol batch (D1, D2), published per session or week (D4, D6),
and the rollups follow by a database job (D9).

### State Management

The ledger `minute_session_loads` decides what is left to do: a session with a row is not
loaded again. Two staging tables hold the sessions being built (D4).

## Technical Decisions

### D1 — Pulling the trades
Status: decided

- `GET /v2/stocks/trades` with `feed=sip` (the consolidated tape, as `fetch` sends today and
  slice 178 measured), 100 symbols per request and 10,000 trades per page, following
  `next_page_token` to the end. The present limit of 500 pages is per symbol and too low for
  a batch. A batch gets its own, `ALPACA_MAX_PAGES_PER_BATCH` = 20,000, which is more than a
  whole session needs. Reaching it is an error, as today.
- One request at a time. Measured, that already runs above the free plan's 200 requests a
  minute, so the limit is met all the time.
  **Changed 2026-12-27:** on a plan that allows more, batches are pulled by several processes
  at once. Before each pull the pass asks Alpaca for the plan's limit (`x-ratelimit-limit`) and
  starts one process per 280 requests a minute, at most 40: one on the free plan, 35 on the
  paid one. There is no setting. A history week is pulled as one pool of batches.
- **HTTP 429** is taken out of this client's `RetryPolicy`, and the shared helper stays as it
  is. The client waits until `x-ratelimit-reset` (epoch seconds), or 60 seconds without that
  header, and repeats the page. Ten 429 answers in a row to one page end the pass as a
  provider failure (D10). `SIGTERM` interrupts the wait.
- **Other failures** keep the policy's values: 10 seconds to connect, 30 to read, and three
  retries after 1, 2 and 4 seconds for timeouts and 502 to 504. Then the pass ends as a
  provider failure and the next one resumes. So it does after an answer that cannot be read,
  a repeated page token, the page limit, or an HTTP 400 that names no ticker. A refused key
  (401, 403) ends the pass as failed.
- One malformed ticker makes Alpaca refuse the whole batch (HTTP 400, `invalid symbol: X`).
  The client drops the ticker it names, reports it, and repeats the batch.
- A session takes about 8,500 to 13,200 requests. The free plan allows about 280,000 in a
  day, so the history advances by some 20 sessions a day after the nightly one.

Rejected: one symbol per request, which wastes a request on each of thousands of quiet
symbols; and parallel requests, which cannot pass the limit.

### D2 — From trades to bars
Status: decided

**Volume** is the sum of all counted trades: slice 178's rule, which leaves out the
official open and close reports (`M`, `Q`, `9`) and trades canceled or marked incorrect.

**Prices** come from the best trades a minute has:

1. counted trades with none of the conditions `B W 4 7 C H L N P R U V Z G`, and not an odd
   lot (`I`);
2. otherwise odd lots with none of those conditions;
3. otherwise whatever counted trades there are.

Extended-hours trades (`T`) may set prices.
**Changed 2026-12-29 (issue #114):** before the open and after the close, an off-exchange
trade (exchange `D`) may set a price only within 0.5% of the exchanges' prices around it.
Otherwise it counts as the third kind, which marks 1.1% to 1.4% of all minutes; the bounds
below are now 0.0055 and 0.029. A reloaded session whose volume share is unchanged
is replaced, where D7 kept the stored bars.
**Changed 2026-12-30 (issue #114):** in regular hours the same goes for off-exchange odd
lots. A 10-share trade at 161.35 had given DASH a false low 7% under the market on
2026-12-29. That marks 1.9% to 2.6% of all minutes; the bounds are now 0.0095 and 0.053.

**Off-tape marks.** A bar of the third kind is marked on all four prices
(`OffTape.ALL`); every other bar gets 0. So `prints=all` adds up to daily volume, and
`prints=eligible` and the rollups leave out a minute that has no real price. That was 0.35%
to 0.63% of minutes and 0.8% to 1.7% of volume in the three sessions.

The statistical detector of slice 171 no longer runs on new bars: on trade-built bars it
marked real exchange trades. EODHD bars keep the marks they have. `mt data off-tape sweep`
leaves bars with provider `alpaca` out of both its read and its write.

The `off-tape share` health row judges the newest session, so its bounds are set for
trade-built bars by slice 171's own rule, half the lowest and twice the highest share
measured: `OFF_TAPE_SHARE_FLOOR` 0.0017 and `OFF_TAPE_SHARE_CEILING` 0.0126.

**Closing auction.** No rule for double prints is needed. The slice plan expected them for
NASDAQ listings until about 2023-10. Measured for this design, they end on 2022-11-04, and
from 2023-06-21 on every sampled symbol had one print. The plan entry is corrected.
**Changed 2026-12-29 (issue #88):** on a few days Alpaca lacks the print for hundreds of
symbols. If the exchange that reports an official close (`M`) has no closing print and no
counted trade has the report's size, the report counts as the auction, in the closing minute.

**Provider.** `MinuteProviderName.ALPACA`, stored as `alpaca`.

### D3 — Trades are not kept
Status: decided

They are dropped once their bars are staged. Alpaca serves them free back to 2016, so a
later need can fetch them again. Keeping about 870 sessions at 85 to 132 million trades each
would take between 0.5 and 0.9 TB of the 1.1 TB free.

### D4 — Staging and publishing
Status: decided

- **Staging:** a batch's bars and the mark that its symbols are finished are written in one
  transaction, after its last page. A stopped batch leaves nothing, and the next run starts
  with it. A session's staging rows are deleted in the transaction that writes its ledger
  row, whether it is published or kept. Both tables are `UNLOGGED`, so a database crash
  empties both together and the pull starts over.
- Nothing reaches `minute_ohlcv` until every batch of a session is finished. Its readers see
  the old session or the new one, never a mixture. The rollups follow within minutes (D9).
- **A session's span** is slice 178's: from 2026-12-07 on, the previous extended close to
  this one; before that, the ET calendar day. The two overlap in the evening of 2026-12-04,
  which belongs to 2026-12-07. **This slice changes `build_session_window` for that one
  date:** it ends at the extended close instead of the next midnight. The pull, the check,
  the delete and the insert all use that window. `mt data minute-volume` for 2026-12-04 then
  leaves out that evening's bars; the health row judges the newest session and does not change.
- **Publishing** deletes the span's bars of the symbols it replaces and inserts the staged
  ones, in one transaction that also writes the gap rows, `acquisition_state` and the ledger,
  and clears the staging. It replaces every symbol it pulled for a session from 2026-12-07
  on, with or without trades, and in the history those whose new bars are taken (D7). No
  other symbol's bars are touched.
- The delete names its symbols in an array. Measured on a compressed week, that costs no more
  time or database log than deleting the whole span; a subquery costs twice the log. In a
  history week, symbols replaced in all its sessions are deleted with one statement over the
  whole week, the others session by session. If the week holds a session that is kept, already
  in the ledger or before 2023-06-20, every symbol is deleted session by session.
- The application's role can do this on compressed chunks once the per-transaction
  decompression limit is lifted for that transaction. `SIGTERM` cancels the running statement
  and rolls the publish back; the staged bars stay and the next pass publishes them.
- **One lock.** Publishing takes a single transaction lock, `MINUTE_PUBLISH_LOCK_KEY`
  (180_000_001), exclusively, before anything else. The other minute writers take the same
  key shared, before their own locks:
  - `advisory_lock` and `try_advisory_lock` in `data/locking.py`, for granularity `minute`.
    They take it with a statement of their own and do not count it as a held symbol lock, so
    the one-lock assertion stays as it is. `try_advisory_lock` tries it and yields `False` when
    a publish holds it. This covers ticker moves, which use it, and the gap reconcilers.
  - `off_tape_sweep.sweep_chunk`, which takes no symbol lock today. A chunk that meets a
    publish is skipped and retried at the end, like any locked chunk.

  `write_minute_data_bulk` takes no lock and needs none: only tests call it. So publishing
  excludes every other minute writer without holding 12,000 locks. It waits
  `DAEMON_LOCK_TIMEOUT` (30 seconds); after that the pass ends as incomplete. A ticker move
  that meets a running publish stays pending, as it does today for a locked symbol.
- **From 2026-12-07 on, one session is published at a time. The history is published one
  database week (one chunk, Thursday to Wednesday in UTC, counted from 1970-01-01) at a
  time**, because replacing single sessions in a compressed week writes three to four times as much database log and
  would trip slice 925's growth alarm.
- **Ticker moves.** Staged rows carry the `instrument_id` and the ticker they were pulled
  under. Under the lock, publishing first compares them with `instruments`. Rows whose
  instrument now has another ticker are deleted from both staging tables and nothing is published;
  the loader pulls the symbols that are missing and tries again. `move_history` does not know the staging
  tables. They are listed in `SYMBOL_TABLES_NOT_MOVED` with this reason.
- Compression is left to the existing policy, which repacks a partly unpacked chunk by
  itself (measured).

Rejected: rewriting history with the maintenance credential from the checkout, which would
make a nightly job depend on a developer's directory.

### D5 — Overnight trades
Status: decided

They are stored in `minute_ohlcv` at their real times, like any other minute.

- `1m` bars and `session=utc` rollups include them. `session=regular` and
  `session=extended` are unchanged (04:00 to 20:00 ET).
- An evening's trades count toward the next session, as the daily bar counts them. So the
  span of D4 adds up to `1d` volume and a calendar day does not. The API references say so.
- `closing_print` is computed from the calendar, and is true today for any bar stamped at an
  extended close. On trade-built bars that minute holds ordinary overnight trades. So the
  extended close of a session the ledger lists as `loaded` or `replaced` no longer counts.
  The rule needs no provider column and holds for `1m` and the rollups alike. In a replaced
  session it also covers the few symbols that kept their EODHD bars. The change is in
  `market/closing_print.py`: `_extended_closes` reads `minute_session_loads` for the same few
  dates it reads from the calendar. It is one more table read, not an import of the loader. Its
  only caller, `api_server/routes/bars.py`, does not change.

### D6 — Sessions from 2026-12-07 on
Status: decided

- **Order:** newest first, so the current session is served soonest.
- **Symbols:** every active instrument that is not an index. The daily bar is not waited for.
- **No judging before publishing.** There is nothing better to keep. Slice 178's health row
  judges the session once its daily volume is in.
- **Gap rows** are written by publishing itself, not by `update_data_gaps`, which spares rows
  that reach beyond its window and terminal rows. For each symbol that gets new bars, every
  minute row that touches the span, whatever its status, is cut back to the parts outside
  it. A part that holds no session is dropped. A symbol without trades gets the same cut and
  one `PROVIDER_HOLE` row for the session. So does a symbol that cannot be requested (D8) or
  that Alpaca refused (D1). That status is final, so its gap does not stay open. A symbol
  that keeps its EODHD bars (D7) keeps its rows.
- **`acquisition_state`:** the symbol's one minute row is replaced by one with provider
  `alpaca` and outcome `success` or `empty`; symbols that could not be requested or were
  refused get `empty`, so they are not `STALE`. There is never a second row, so the readers
  that join on symbol and granularity need no change. The history does not write it.

### D7 — The history: what is replaced
Status: decided

From 2026-12-04 back to `ALPACA_MINUTE_FIRST_SESSION` (2023-06-20), newest first: 870
sessions. 2023-06-20 is the first session with widespread repeated auction volume; the one
before it, 2023-06-16, had 25 symbols out of band against 177 and rising.

**Symbols:** every instrument, active or delisted, with a stored daily bar for the session,
except indexes. All other stored minute bars stay as they are.

**Per symbol: is it the same company?** Tickers are reused. A symbol's new bars are taken
only when their regular-hours high and low are both within 1% of the stored daily bar's.

- All symbols are requested under today's name (D8), and Alpaca follows a ticker's history
  from it.
- A symbol that fails the check, or that Alpaca does not have, keeps its EODHD bars for that
  session, untouched. No symbol's session mixes two providers.

Rejected: asking for delisted symbols with Alpaca's `asof` date. Of 180 such symbols in two
sessions it found 140 instead of 131, for a second way of batching and up to 800 more
requests a session.

**Per session: is it better?** `read_symbol_volumes` gives the stored volumes, and
`judge_session_volume` judges them. Then the staged sum replaces `minute_volume` for each
symbol whose new bars are taken, and the same function judges again. The session is
replaced only when the new share of symbols out of band is lower. Otherwise its stored bars
stay, the ledger says `kept`, and it is not tried again.

### D8 — Ticker spelling
Status: decided

One function maps ours to Alpaca's; the reverse is a lookup within the batch.

| Ours | Alpaca | Ours | Alpaca |
|---|---|---|---|
| `BRK-B` | `BRK.B` | `-UN`, `-U` | `.U` |
| `X-PA`, `X-P-A` | `X.PRA` | `-R`, `-RT` | `.RT` |
| `X-P` | `X.PR` | `-WI` | `.WI` |
| `-WS`, `-WT` | `.WS` | `X_old`, `X_old1`, `X_old2`, … | `X` |

The few symbols with digits have no valid spelling. They are not requested, and are
reported. Two of our symbols may map to one of Alpaca's (`ALUB-U` and
`ALUB-UN`). It is requested once and both get the bars, subject to D7's check in the history.

### D9 — Rollups for older sessions
Status: decided

The rollups' own policies look back 10 days, so older sessions need a refresh of their own.

- Migration 074 adds a procedure and a TimescaleDB job owned by the migration role. The job
  runs every 10 minutes, first 10 minutes after the migration, so that it does not collide
  with the setup of throwaway test databases (#96). It reads the ledger for
  published sessions whose rollups are not refreshed. It refreshes the four rollups and then
  `minute_coverage` over their span, widened to whole buckets, and stamps the ledger rows
  whose `published_at` is still the one it read. It commits after each view. The span may
  reach into the current week: a refresh whose window covers that open coverage bucket fills
  it (probed on TimescaleDB 2.29.1), and each later session refreshes it again.
- **Repairs come first.** The job holds the minute coverage repair lock
  (`COVERAGE_REPAIR_LOCK_KEYS`) while it works. It does nothing in a run where that lock is
  taken or a refresh policy of one of the five views is paused, and tries again 10 minutes
  later. So `caggs repair`, `repair-coverage` and `rebuild-coverage` need no change.
- The application's role only writes ledger rows. It gets no right to refresh anything.
- Until the refresh, the rollups still show the old session.
- **The architecture's standing rule** (`caggs verify`, then `rebuild-coverage --verify`) is
  run by the cutover on the first history week. After that the ledger's stamps and the hourly
  `coverage parity minute` health row watch each further week.

Rejected: a wider window on the existing policies. Every ticker move marks a symbol's whole
span as changed, so each would rebuild years of rollups.

### D10 — The nightly pass
Status: decided

- `mt-minute-pass.timer` fires daily at **01:25 UTC**: after the winter extended close
  (01:00 UTC) and the free plan's 15-minute delay, and clear of the hourly job at :20.
  `MINUTE_PASS_FIRING_TIMES_UTC` changes with it. It no longer has to follow the daily pass:
  that order protected the EODHD allowance.
- **A session is due** once its extended close is `ALPACA_TRADES_DELAY` (15 minutes) past.
  `plan.py` applies this. `MINUTE_PROVIDER_PUBLICATION_LAG` goes.
- **One process does both jobs.** The unit's command stays
  `mt data daemon run --minute --stop-when-done`, and the loader is the runner's one minute
  cycle. It loads the due sessions from 2026-12-07 on and closes its `pass_runs` row. Then it
  works on the history. The process ends when nothing is left, 30 minutes before the next
  firing, or on `SIGTERM`. It stops between two requests, or by cancelling a running publish
  (D4), so it needs seconds of the unit's `TimeoutStopSec=300`. `TimeoutStartSec` stays
  `infinity`. A run that includes the minute pass is refused with `--symbols` or `--list`,
  because a session is loaded whole; `--daily` alone takes them as before.
- **How a pass ends.** Provider failure (D1): `PROVIDER_UNAVAILABLE`. No publish lock:
  `INCOMPLETE`. Refused key or unexpected error: `FAILED`. Each exits 3. A pass
  stopped by `SIGTERM` or its time limit with a due session left is `INCOMPLETE` and exits 0.
- **Status.** The `pass_runs` row carries a walk anchor only when a session is due, which the
  ledger says before the run opens. So a weekend does not make symbols stale, and
  `clear_walk_anchor` goes. Indexes and delisted symbols are never due: migration 074
  reissues `data_status` so that their minute rows are not `STALE`. Its columns stay.
- **`MT_MINUTE_FIRING_DAYS` is removed.** It existed to save EODHD requests. `Settings` raises
  an error that names the variable while it, `MT_MINUTE_HISTORY_START` or `MT_MINUTE_PROVIDER`
  is still set, as `reject_renamed_settings` does for slice 265's names. Its readers:

  | Where | Becomes |
  |---|---|
  | `config/__init__.py`, `deploy/manta-trading.env.example` | field, validator and example line go |
  | `firing_schedule.py` | the weekday rules go, the firing times stay |
  | `daemon/runner.py`, `daemon/daily.py` | the trailing fields go; the loader's result gives anchor and exit status |
  | `cli/commands/health.py`, `minute_session_mass.py` | a session is judged once its minute firing (01:25 UTC) and the daily firing after that (12:35 UTC), which reads the final volume, have finished |
  | `cli/commands/overview.py`, `overview_types.py`, `data.py`, `api_server/app.py` | the argument goes |

- **Releases do not wait for it.** `hold_timers` in `upgrade_production.py`, which the cutover
  uses too, runs `systemctl stop mt-minute-pass.service` after stopping the timer, instead of
  waiting for the pass. `release_timers` starts it again with `systemctl start --no-block` if
  it was running. Both commands are already allowed to the agent. A stopped pass leaves its
  finished batches staged and no ledger row for the session, so the next run continues there.
  A release that leaves the timers stopped leaves the pass stopped too, and names it.
- **Health.** A new row, `minute session loads`, reports the history's progress (`replaced`,
  `kept`, `left`). It fails when a published session's rollups are not refreshed after 24
  hours (144 runs of the job), or when sessions are left and none has finished for three
  days. The floors of `minute session mass` stay: they are lower bounds at about half a
  healthy session.

### D11 — The EODHD intraday fetch goes
Status: decided

- Removed under `src/manta_trading/`:
  - `data/historical_minute/providers/` (the package, with `build_minute_provider`) and
    `data/historical_minute/processor.py`. The `providers/eodhd.py` files under
    `data/acquisition/daily/` and `data/adjustment/` stay;
  - `data/acquisition/daemon/minute.py`, `daemon/minute_sessions.py` and
    `data/gaps/repair_921.py`;
  - the settings `minute_provider` and `minute_history_start` (`MT_MINUTE_HISTORY_START`), the
    `EODHD_INTRADAY_*` constants, `CallType.INTRADAY`, and the constants only these read.
  - what then has no caller, such as `data/gaps/actionable_gap_selector.py`.
- Removed under `scripts/`: slice 921's repair and cutover scripts, `probe_eodhd_chunk_size.py`
  and `capture_eodhd_fixture.py`.
- A helper that daily, split or index code still uses stays.
- Tests of removed code are deleted with it: `test_minute.py`, `test_minute_sessions.py`,
  `test_advance_minute_gap.py`, `test_minute_progress_callback.py`,
  `test_resolve_minute_history_start.py`, `test_minute_daemon_integration.py`,
  `test_data_processor.py`, `test_eodhd_provider.py`, `test_provider_seam.py`,
  `test_repair_921.py`, `test_cutover_921.py`, `test_repair_921_live.py` and
  `test_actionable_gap_selector.py`.
  `test_921_minute_session_mass_nfr.py` stays: it guards a check that stays.
- Tests that pin what changes are rewritten:
  - schedule and settings: `test_firing_schedule.py` (its daily-before-minute assertion goes),
    `test_units.py`, `test_constants.py`, `test_settings.py`;
  - migration 074: `test_schema_migrations.py` (the count and the end of the chain),
    `test_data_status_view_sql.py`;
  - the span of 2026-12-04: `test/unit/data/quality/test_minute_volume.py`;
  - the pass: `test_runner.py`, `test_runner_pass_runs.py`, `test_pass_run_outcome_mappings.py`,
    `test_stop_when_done_invocations.py`, `test_state.py`, `test_quota.py`,
    `test_eodhd_retry.py`;
  - commands and API: `test_data_pull.py`, `test_data_health.py`, `test_overview.py`,
    `test_overview_command.py`, `test_overview_tick.py`, `test_overview_gather.py`,
    `test_operations.py`, `test_operations_serving.py`, `test_189_operations_nfr.py`,
    `test_922_overview_nfr.py`;
  - bars: `test_off_tape_marking.py`, `test_closing_print.py`.
- `mt data pull` for `1m` rebuilds one symbol's sessions from Alpaca, each with a
  publish whose only symbol is that one. It stages, replaces and clears only that symbol's
  rows, and applies D7's check to a session of the history. The session's ledger row keeps its
  figures; its `published_at` is renewed and its refresh stamp cleared, so that the job runs
  again. A session the ledger
  does not list as loaded or replaced is refused with an error that says why, before anything is
  fetched. Without dates, the command rebuilds every session the ledger lists so. It fetches
  first, then stages and publishes in one transaction, so a killed run leaves nothing staged.
- EODHD stays for daily bars, splits, dividends, the symbol list and indexes. Indexes have no
  stored minute bars, so nothing is lost there.

### D12 — Installing it
Status: decided

- `install-production.sh` manages one key today. It gains the two Alpaca keys: it copies them
  from the checkout's `.env` to the service's environment file with `env_add_keys`, which
  leaves a key that is already there as it is. A key found in neither place stops the
  install. It prints names only. It also deletes the three removed settings (D10) from that
  file, so that the services start.
- It gains `--enable-timer <name>` for timers it installed. The cutover needs this because
  `systemctl enable` for this timer is not among the commands the agent may run as root, and
  the installer is. Its header and closing message, which say it enables nothing, change.

## Implementation Details

### Migration Plan

`scripts/cutover_180_alpaca_minutes.py vX.Y.Z` does all of it, and a rerun resumes. The
CHANGELOG names it, so the `/release` skill runs it.

1. **Check:** slice 179's cutover reported `PASS`, both keys are set, the checkout's `.env`
   holds none of the three removed settings (D10), one Alpaca request succeeds.
2. **Release:** hold the timers, install, migrate, restart the API, release the timers. They
   are released when a step fails, too: the other passes do not need migration 074.
3. **Timer:** enable it, and start the pass with
   `sudo systemctl start --no-block mt-minute-pass.service`, also in a rerun that finds the
   timer enabled.
4. **Wait:** read the ledger and the finished marks once a minute, and print the progress,
   until every completed session from 2026-12-07 on is loaded and each session of the first
   history week is replaced, with its rollups refreshed, or kept. The step fails when the newest
   pass failed after this run started it, or when no batch has finished for an hour. There is no
   other time limit. On 2026-12-26 that is 14 sessions and the history week, about a day at D1's
   rate. The script holds nothing meanwhile: the pass and its timer go on without it, and a rerun continues from the ledger.
5. **Verify and report:** the checks of the walkthrough, `mt data caggs verify` and
   `mt data caggs rebuild-coverage --family minute --verify` (on exit 1, `repair-coverage`,
   then the check again), written to `user/notes/`.

The slice is done when this passes. The rest of the history runs unattended, and the health
row watches it.

### Database / Storage Schema

Migration 074:

| Table | Columns |
|---|---|
| `minute_session_loads` | `session_date` (key), `status` (`loaded`, `replaced`, `kept`), `provider`, `span_start`, `span_end`, `symbols`, `symbols_kept`, `bars`, `out_of_band_before`, `out_of_band_after`, `published_at`, `rollups_refreshed_at` |
| `minute_stage_bars` (unlogged) | `session_date`, `instrument_id` and the columns of `minute_ohlcv` |
| `minute_stage_symbols` (unlogged) | `session_date`, `instrument_id`, `symbol`, `result` |

Sessions published in one transaction share `published_at`; the refresh job treats them as
one span, from the first `span_start` to the last `span_end`. A `kept` session needs no
refresh; its `published_at` is when it was decided. The nightly metadata backup leaves out both
staging tables, which can hold over ten million rows, and keeps the ledger.

## Integration Points

### Provides to Other Slices

- Minute bars that add up to daily volume, for the sessions `minute_session_loads` lists as
  `loaded` or `replaced`. In a replaced session this leaves out the symbols that kept their
  EODHD bars; `symbols_kept` counts them.

### Consumes from Other Slices

- 178's check decides whether a history session is replaced. With too few symbols to judge,
  the session is kept.
- 179's `provider` column is written by publishing, and its gap rows are filled session by
  session.
- 176's ticker moves are handled as in D4.

## Success Criteria

### Functional Requirements

- [x] Every completed session from 2026-12-07 on has bars with provider `alpaca`.
- [x] `mt data minute-volume` passes for each of those sessions that has final daily volume.
- [x] The timer is enabled and fires daily at 01:25 UTC.
- [x] Each session of the first history week is `replaced`, or `kept` with the figures that
      decided it.
- [x] The hourly rollup's volume for a replaced session equals its unmarked minutes' volume.
- [x] A pass stopped inside a session continues without repeating a finished batch.
- [x] No minute gap row covers a loaded session for a symbol that has bars in it.
- [x] After the first history week, `mt data caggs verify` and
      `mt data caggs rebuild-coverage --family minute --verify` exit 0.
- [x] After the cutover's `PASS`, the agent that ran it has commented on #88, #92 and #93 with
      `gh issue comment`: which sessions are rebuilt, and that the rest runs unattended.

### Technical Requirements

- [x] Unit tests for the bar rules, spelling, identity, session choice and gap splitting, with
      real Alpaca responses as fixtures.
- [x] Integration tests for publishing, resuming and the refresh job on a compressed chunk.
- [x] The full unit and integration suites have no failure that the slice's base did not have.
- [x] `test/load/test_167_data_status_nfr.py` passes with `MT_RUN_LOAD_TESTS=1`: the median
      full-universe `data_status` read stays under 3.9 s, half the 7.8 s raw scan, on the test's
      production-shaped database.
- [x] No code that fetches EODHD intraday bars is left: `grep -ri eodhd_intraday src` is empty,
      comments and docstrings included.
- [x] No key in source, logs or reports.
- [x] `docs/api/reference.md` and `docs/api/agents.md` say that minute history is current,
      which sessions still have the volume fault, and how overnight minutes are dated.
- [x] Runbook 100, architecture 140, README and CHANGELOG are updated.

### Integration Requirements

- [x] `mt data health` has no failure that was not there before the cutover.
- [x] A release made while the history is running finishes, and the pass resumes after it.

### Verification Walkthrough

Production, 2026-12-28: the walkthrough's steps 3 to 6 gave what is expected below. All 14
sessions from 2026-12-07 to 2026-12-24 pass the volume check with 0.0% to 4.7% of the liquid
symbols off. The 4.7% is 2026-12-17: Alpaca's own archive lacks the closing auction of the
tickers from about IBM to KORU that day, and a second download gives the same trades.

Run from the checkout root as OS user `manta`. Step 1 needs only the test database. Steps 2
to 6 run in the `/release` skill once the Project Manager has asked for the release.

```bash
# 1. All tests, and the status view's load test.
# The tests read the test database's address from the environment, not from .env.
export MT_TIMESCALE_TEST_URL="$(grep '^MT_TIMESCALE_TEST_URL=' .env | cut -d= -f2- | tr -d '"')"
uv run --extra dev pytest test/unit -q
find test/integration -name 'test*.py' | sort |
  while read -r f; do uv run --extra dev pytest "$f" -q </dev/null | tail -n 1; done
MT_RUN_LOAD_TESTS=1 uv run --extra dev pytest test/load/test_167_data_status_nfr.py -q

# 2. The cutover. Rerun the same command after any failure.
uv run python scripts/cutover_180_alpaca_minutes.py vX.Y.Z
```

Expected for 1, as run on 2026-12-26:

```
6419 passed, 5 skipped, 5 warnings, 21 subtests passed in 242.21s (0:04:02)    # unit
2030 passed, 123 skipped, 8 failed                                  # integration, summed
3 passed in 413.68s (0:06:53)                                               # load
```

The integration tier takes about an hour. It ran file by file, with nothing else on the test
database: file by file, a crash of the test server ends one file, not the run. The sum
includes the two tests that failed at first and passed after a fix (task 32's note). The eight
failures are the base's: `test_tick_status_cli.py` (2), the two `priority1` tests of
`test_cli_lists.py`, `test_migration_051_052.py` (2) and `test_policy_advances_head.py` (2). An
error `tuple concurrently updated` or `deleted` in a fixture's setup is known (#96): run that
file again.

Expected for 2: every cutover step `PASS`, exit 0, and the path of its report, which holds the
output of both `caggs` checks.

```bash
# 3. The ledger. The subshell keeps .env out of yours.
( set -a; . ./.env; set +a
  psql "$MT_TIMESCALE_DB_URL" -c "SELECT session_date, status, bars, out_of_band_before,
    out_of_band_after, rollups_refreshed_at IS NOT NULL AS rollups
    FROM minute_session_loads ORDER BY 1 DESC LIMIT 25" )

# 4. The volume check on a session EODHD had wrong, and on one of the first history week.
uv run mt data minute-volume --from 2026-12-08
uv run mt data minute-volume --from 2026-12-03
```

Expected for 3: `loaded` for sessions from 2026-12-07 on. Below them `replaced`, with the
second share under the first, or `kept`, with the second share equal or above and
`rollups` false. For 4: 2026-12-08, whose daily volume is final by then, gives `PASS` and exit 0. 2026-12-03 shows
the share out of band that the ledger holds: `out_of_band_after` if it was replaced,
`out_of_band_before` if it was kept.

```bash
# 5. Bars through the API: both counts were 0 or wrong before.
curl -s 'http://127.0.0.1:8100/api/v1/bars/AAPL?granularity=1m&end=2026-12-08&limit=5'
curl -s 'http://127.0.0.1:8100/api/v1/bars/AAPL?granularity=1h&start=2026-12-03&end=2026-12-03'

# 6. The timer and health.
systemctl is-enabled mt-minute-pass.timer
systemctl list-timers mt-minute-pass.timer --no-pager
sudo mt-run data health
```

Expected for 5: `count` above 0 both times. For 6: `enabled`; a next firing at 01:25 UTC;
`minute volume vs daily`, `minute session mass` and `off-tape share` pass, and
`minute session loads` shows how many history sessions are replaced, kept and left.

### Test Cases

- Minute with a round lot and an average-price trade outside its range: prices from the round
  lot, volume from both, mark 0.
- Minute with odd lots only: prices from them, mark 0.
- Minute with average-price trades only: bar stored, all four prices marked.
- Minute with only an official close report: no bar.
- Trade marked canceled or incorrect: not counted. Trade marked corrected: counted.
- Batch refused for one malformed ticker: the other 99 are loaded and the ticker is reported.
- HTTP 429: the client waits and repeats the same page; no trade is lost or counted twice.
- HTTP 429 without a reset header: the wait is 60 seconds. Ten in a row: the pass ends as
  a provider failure.
- Answer that is not JSON or has no page token key: the pass ends as a provider
  failure, nothing of the batch is staged.
- A page token that repeats, or a batch over its page limit: the pull stops with an error.
- Pass stopped inside a batch: that batch has no staged rows and is pulled again, finished
  ones are not.
- Session published, or kept: its staging rows are gone.
- Publish that cannot get its lock in time: nothing is written, and the next pass publishes
  from the staged bars.
- `SIGTERM` during a publish: rolled back, no ledger row, readers see the old session, and the
  next run publishes it from the staged bars.
- Ticker move while a publish runs: the move stays pending.
- Off-tape sweep while a publish runs: the chunk is skipped and retried at the end.
- Minute symbol lock taken with the one-lock assertion on: no error from the shared key.
- History publish with stored bars of a symbol that has no daily bar, and of one that failed
  D7's check: both keep their bars.
- Database crash while staging: both staging tables are empty and the session starts over.
- Symbol renamed between staging and publishing: pulled again under the new ticker.
- Session on an early close: the span ends at 17:00 ET.
- 2026-12-07: the span starts at the extended close of Friday 2026-12-04.
- Replacing 2026-12-04 after 2026-12-07 is loaded: no bar of 2026-12-07 is deleted, and none
  after 20:00 ET is staged.
- EODHD bar stamped 20:00 ET on 2026-12-04: gone once 2026-12-07 is loaded.
- Active symbol without trades, with digits in its ticker, or refused by Alpaca:
  `PROVIDER_HOLE` for that session only, no open gap, minutes not `STALE`.
- `UNKNOWN` row from 2026-12-07 to 12-24, session 12-15 published: two rows are left, without
  12-15.
- `PROVIDER_HOLE` and `FAILED_RETRYABLE` rows over a published session with bars: gone.
- Symbol with an `eodhd` minute row in `acquisition_state`, session loaded: one row, `alpaca`.
- Index and delisted symbol after an anchored pass: minutes not `STALE`. Active symbol the pass
  did not reach: `STALE`.
- Off-tape sweep over a chunk with unmarked EODHD bars and trade-built bars: the trade-built
  marks do not change.
- History symbol whose high is 40% off its daily bar: keeps its EODHD bars and their marks.
- `X_old`, and `X_old1`, whose ticker now belongs to another company: its EODHD bars kept.
- History session where the new share out of band is equal to or above the old: `kept`, no
  bar changed.
- Week with one kept and four replaced sessions: the kept session's bars are identical after
  publishing.
- Week that contains 2023-06-20: earlier sessions in it are untouched.
- `closing_print` at 20:00 ET, in `1m` and `1h`: false in a loaded or replaced session, true in
  a kept one.
- Session older than 10 days published: rollups and `minute_coverage` match the minutes after
  the job has run.
- Refresh job while the coverage repair lock is held or a policy is paused: it refreshes
  nothing, and does so in a later run.
- Install with an Alpaca key already in the service's file: its value does not change.
- Pass running at the time of the next firing's limit: it stops, and the timer starts a new one.
- Release while the pass runs: the pass is stopped, and started again at the end.
- `mt data pull` for `1m` on a loaded session: that symbol's bars are rebuilt, all others
  are identical, and the rollups are refreshed again. On a session before 2023-06-20: refused
  with an error.
- A removed setting still in the environment or the env file: `Settings` raises and names it.
  Install with one in the service's file: the line is gone, the others are unchanged.
- Minute timer already enabled when the cutover is rerun: the step passes.

## Risk Assessment

### Technical Risks

- The sample was 60 to 220 symbols a session. Rare sale conditions or spellings may appear in
  the whole market.
- While the history runs, the host writes roughly 30 GB more database log a day than now.
  Nothing archives that log since slice 925, and it stays below the growth alarm.

### Mitigation Strategies

- The volume check judges every session, and a history session that is not better is kept.
- The copies of the backup stay, so any session can be restored.

## Implementation Notes

### Development Approach

1. The bar rules and spelling, pure, with fixtures.
2. The client for many symbols.
3. Migration 074 and the shared minute lock, then staging and publishing, then the refresh
   job.
4. Session choice, identity and the replace-or-keep rule.
5. The pass, its timer, health rows and the release scripts.
6. Removal of the EODHD intraday code, after nothing calls it.
7. Cutover script and documentation.

Effort: 4/5.

### Special Considerations

- Alpaca's timestamps have nanoseconds. Cut them to the minute in UTC, not by rounding.
- Alpaca's prices are as traded, as `minute_ohlcv` stores them. Adjustment stays on read.
- Aggregate each page as it arrives. A whole session's trades do not belong in memory.
- Fixtures must contain no request headers, which carry the key.
