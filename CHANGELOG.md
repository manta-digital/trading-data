---
docType: changelog
scope: project-wide
---

# Changelog
All notable changes to manta-trading will be documented in this file. Entries are written from the user's perspective and answer:
* What can I do now that I couldn't do before?
* What specific bugs, if any, are fixed?
* Were any features removed?

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added

- **`scripts/check_195_daily_holes.py`** lists the sessions since 2016 on which a stock traded and has no daily bar here. `--fill FILE` stores those that belong to the same company. Before a stock's first bar that is at most its first ten sessions, because a company can take a ticker over from one day to the next.

## [0.32.13] - 2027-01-01

Migration 082. The release is followed by `scripts/cutover_195_indexes.py <tag>`, which gives each index its new source and ends 615 indexes that no free source has.

### Changed

- **Each index comes from a source of its own**, named in `index_bars/sources.yaml`: 238 from Polygon, 42 from Cboe, 9 yields from the US Treasury; `DXY` is calculated from currency rates. 615 others have ended: their bars stay and `active` is `false`. The yields are now points on the Treasury's curve; `US1M` moves by 0.11 to 0.15 points.
- The symbol list no longer looks at indexes, and `mt data pull 1d` refuses one.
- A record of Polygon that lacks a field costs only its own ticker, no longer the whole session, unless more than 1% lack one.

### Added

- **Market breadth from our own bars** since 2025-01-02: twelve series ending in `.CALC`, such as `ADVN.CALC` and `TRIN.CALC`, for NYSE and Nasdaq common stocks. EODHD's (`ADVN.INDX`) have ended.
- **`close_only_from`** in `GET /api/v1/symbols/{symbol}`: from that session on an index has only a close.
- **`mt data indexes check`** compares each index's source with the stored closes, and **`mt data health` has the row `indexes`**, which names every index more than one session late.

## [0.32.12] - 2027-01-01

Migration 081. The release is followed by `scripts/cutover_195_prices.py <tag>`, which replaces about 42,000 daily bars since 2021-12-22 whose prices EODHD had rounded.

### Changed

- **Daily stock bars come from Polygon.** One request returns a session for the whole market, final the same night. EODHD revised its volumes for days and rounded prices below $1 to the cent. The daily pass now needs `MT_POLYGON_API_KEY` (the free plan is enough) and does not start without it. Indexes, splits, dividends and the history of a new stock still come from EODHD.
- A failed step no longer ends the daily pass. The other steps run, and the pass is recorded as failed with the names of the steps that failed.
- Only one process at a time calls Polygon. A second one stops at once and names the first.

### Fixed

- **Stored volume follows every split.** It is rescaled when a split is added, changed or removed, so that old volumes no longer stay in old shares until the next check finds them.
- **Reused tickers stay apart.** Days of a ticker's former holder are no longer stored under the present one, EODHD's splits and dividends of the later company no longer reach the former one, and a split corrected from another source stays (#123).
- **Minute bars of delisted stocks and reused tickers** are asked for as of the day the listing ended, so `mt data pull 1m` gets the former company's trades and not those of the company that has the ticker today (#124).
- A minute load no longer keeps a stock's old bars because one odd trade set its high or low: one of the two must be within 1% of the daily bar, the other within 10% (#124).
- Nasdaq's closing auction counts once when Alpaca sends it under both of Nasdaq's exchange letters, as on 2023-07-31 (#124).
- A trade made before the open but stamped 9:30:00 no longer sets a price of the first regular minute (#124).

### Added

- **`mt data daily market-day DATE`** reads one session's stock bars from Polygon again and stores them; `--dry-run` only compares them with ours.
- **`mt data health` has the row `stock bars`**: whether the last session was read, how many bars it has, and how many active stocks have none.

## [0.32.11] - 2026-12-31

### Added

- **`GET /api/v1/instruments/{instrument_id}`** serves `terms.multiplier` as `"1"` for equities and Kalshi markets, so profit can be computed the same way in every market (#121). It stays `null` for an index, which is not traded.

## [0.32.10] - 2026-12-30

Deploy with `scripts/upgrade_production.py <tag>`; no migration.

### Changed
- The nightly accuracy check judges minute bars by Polygon's daily bars, not EODHD's, which are revised for days and rounded to the cent below $1. It needs `MT_POLYGON_API_KEY` (the free plan is enough); `deploy/install-production.sh` copies it from the checkout's `.env`. `minute prices vs daily` now fails above 4%, before 6%.

### Added
- `mt data health` has the line `minute volume vs Polygon`: it fails when more than 3% of liquid stocks are off by more than 5%.

## [0.32.9] - 2026-12-30

Deploy with `scripts/cutover_1_accuracy_check.py <tag>`.

### Added
- Every night the daily pass checks how accurate the newly loaded minute bars are: volume and regular-hours highs and lows against the daily bars, and 3,000 random bars before the open and after the close against the bid and ask. Results are kept per session in `session_accuracy` (migration 080), and `mt data health` has three new lines: `accuracy check`, `minute prices vs daily` and `extended-hours prices`. They fail when more prices are off than a sound session has, and name the worst stocks (#1).
- The Claude Code session alert for backups now also shows every failing line of the last hourly `mt data health`.

### Changed
- `minute volume vs daily` fails when more than 12% of liquid stocks are off, before 25%. Sessions built from trades are at 0% to 6%.

## [0.32.8] - 2026-12-30

Deploy with `scripts/cutover_114_regular_hours.py <tag>`.

### Fixed
- Regular-hours minute bars, and the hourly and other bars built from them, could have a false high or low from a single off-exchange trade of a few shares: 10 shares gave DASH a low 7% under the market on 2026-12-29. An off-exchange trade of fewer than 100 shares now sets a price only within 0.5% of the exchanges' prices around it, as every off-exchange trade already does before the open and after the close. In random samples of the whole market, symbols whose minute bars pass the day's official high or low by more than 2% fall from 101 to 56 of about 2,000. The cost is regular-hours minutes without a price, which are only in `prints=all`: 1% to 2% of them, and 0.04% to 0.3% for stocks that trade a million shares a day. Migration 079 has the minute pass build every session since 2023-06-20 once more, newest first (#114).
- The `off-tape share` line of `mt data health` has new bounds for it, 0.95% and 5.3%.

## [0.32.7] - 2026-12-29

Deploy with `scripts/cutover_114_off_exchange_prices.py <tag>`.

### Fixed
- Minute bars before the open and after the close had false highs and lows, often several percent off, because off-exchange trades are reported there at old prices. Such a trade now sets a price only within 0.5% of the exchanges' prices around it. In a sample of 84,964 bars, those with a price more than 2% outside the bid and ask fall from 282 to 27, and those more than 0.5% outside from 604 to 142. The cost is bars without a price, which are only in `prints=all`: 8% to 10% of all bars at those hours, mostly of thinly traded stocks, and 2.6% in the sample, which leans to larger ones. Migration 078 has the minute pass build every session since 2023-06-20 again, newest first; until a session's turn has come it keeps its old bars, and its bar at the extended close can say `closing_print: true` (#114).
- The `off-tape share` line of `mt data health` has new bounds for it, 0.55% and 2.9%.

## [0.32.6] - 2026-12-29

Deploy with `scripts/cutover_109_daily_prices.py <tag>`.

### Fixed
- Adjusted prices were wrong for symbols whose splits were missing or stored twice (XLE, TQQQ, CVNA and many others). The nightly pass now compares the last 30 days of splits with EODHD, re-reads the full split history of every symbol about once a month, and uses the daily prices to refuse splits that never happened and keep real ones EODHD has lost (#107).
- Some daily bars were at the wrong price level, because EODHD's "raw" prices are rebuilt after splits and spin-offs. After each nightly pull the last 60 days of every symbol are now held against Alpaca's prices as traded, and the whole history since 2016 of every symbol about once a month. Wrong bars take the traded price, and volumes that missed a split are rescaled (#109). `project-documents/user/reference/daily-price-quality.md` has the findings and the rules.
- Dividend histories were missing for symbols added after April 2026: SPY had 3. The nightly pass now re-reads every symbol's full history about once a month (#109).
- An announced split or dividend changed today's adjusted prices before its ex-date (#109).
- A corrected old daily bar now reaches the weekly, monthly and quarterly bars within a day (#109, migration 076).
- Adjusted weekly, monthly and quarterly bars were wrong when a split or dividend took effect inside the period: AAPL's August 2020 close was a quarter of the right value. They now equal the adjusted daily bars they cover (#28).
- Minute volume lacked the closing auction for hundreds of stocks on a few days (2025-09-05 and 2026-08-20 above all), because Alpaca's trades do not hold it. Where the exchange's official close report has it, the bars now take it from there. Migration 077 has the minute pass load the five sessions it helps again. For some stocks, mostly NASDAQ's, neither exists, and those days stay short (#88).

### Added
- `mt data health` has the checks `splits`, `dividends` and `daily prices`. Each fails when a listed symbol has not had its turn in that monthly round for 45 days, or never.

## [0.32.5] - 2026-12-28

Deploy with `scripts/cutover_103_quarterly_window.py <tag>`.

### Fixed
- The job that refreshes the quarterly bars failed for a few days near the end of some quarters, because its window held no whole quarter (#103, migration 075). No bars were missing, but `mt data health` called the quarterly bars stale on those days.

## [0.32.4] - 2026-12-27

### Changed
- **The minute history loads faster on a paid Alpaca plan.** The minute pass asks Alpaca how many requests a minute the key's plan allows and pulls in as many processes as that needs: 1 on the free plan (200 a minute), 35 on the paid one (10,000). A plan that changes takes effect with the next session or history week, without a setting or a restart.

## [0.32.3] - 2026-12-27

Deploy with `scripts/cutover_180_alpaca_minutes.py <tag>`.

### Added
- **Equity minute bars are current again, and their volume adds up** (#88, #92, #93). A nightly pass builds `1m` bars from the trades of all exchanges (Alpaca, free plan) for each session from 2026-12-07 on, a few hours after the close. Then it replaces the older sessions back to 2023-06-20, newest first, whose EODHD bars counted the closing auction several times. A session is replaced only if its new bars fit daily volume better. The `5m` to `4h` bars follow within minutes.
- **Overnight trades** (20:00 to 04:00 ET) are in `1m` and in `session=utc` bars. An evening's trades count toward the next session, so a session's minutes add up to `1d` volume from one extended close to the next, not over a calendar day. The API references have the rule.
- **A `minute session loads` line in `mt data health`** shows how many history sessions are replaced, kept and left. It fails when published sessions do not reach the rollups within 24 hours, or when the history stands still for three days.
- **`install-production.sh --enable-timer <name>`** enables and starts one of the timers it installs. The script also copies the two Alpaca keys from the checkout's `.env` when the service's file has none.

### Changed
- **The minute pass needs `MT_ALPACA_API_KEY` and `MT_ALPACA_API_SECRET`**, fires every day at 01:25 UTC and loads whole sessions: `mt data daemon run` takes `--symbols` or `--list` only together with `--daily`.
- **`mt data pull 1m` rebuilds** a symbol's bars from trades, in sessions the pass has loaded. It refuses other sessions by name, and `--reset` applies to `1d` only.
- `closing_print` is `false` in sessions built from trades. They have no single print at the extended close.
- `mt data health` judges a session at 15:35 UTC on the next day, when its daily volume is final, and Friday's on Saturday.
- A release stops a running minute pass and starts it again, instead of waiting for it.

### Removed
- **The settings `MT_MINUTE_PROVIDER`, `MT_MINUTE_HISTORY_START` and `MT_MINUTE_FIRING_DAYS`.** Every command refuses to run while one is set, and names it; delete the line. The install script deletes them from the service's file.
- The EODHD minute fetch, with the repair and cutover scripts of slice 921.

### Fixed
- The backup growth alarm (`growth_wal`) measures the size of the `pg_wal` folder, not the WAL written in a day. With WAL archiving off, written WAL is recycled, so a large load raised the alarm while the folder stayed at 1 GiB.
- Kalshi markets created before 2025-12-30 that settled from January to about June 2026 were missing, with their trades and candles. The one-time walk of Kalshi's archive took its order for settlement order, but it is in order of creation, so it stopped too early. The walk now goes to the archive's end and leaves out markets settled before 2025-12-31. `scripts/backfill_kalshi_archive.py` stores what production missed; the hourly pass then fetches the candles.

## [0.32.2] - 2026-12-26

Deploy with `scripts/cutover_179_minute_restore.py <tag>`.

### Added
- **The equity minute history is back**, from 2004 through the session of 2026-12-04, with its `5m`, `15m`, `1h` and `4h` rollups. It had been deleted on 2026-12-15. Bars of a ticker that changed hands since are under its `_old` symbol. Later sessions follow from another provider.
- **Each stored minute bar names its provider** (`minute_ohlcv.provider`, migration 073), so bars of more than one provider can be told apart. The API does not serve it.

### Known issues
- **Minute volume does not add up to daily volume** (#93). Through about 2023-06-20 the closing auction is missing from the minute bars; from then on it is counted several times, at 16:00, 16:10, 18:30 and 19:00 ET. `5m` to `4h` bars that hold those minutes carry the fault; `session=regular` bars do not contain them. Use `1d` for a day's volume. The API references say so now, and no longer advise counting closing volume from the 16:00 minute.

## [0.32.1] - 2026-12-26

0.32.0 was tagged but never published: its tests failed on GitHub over colored help output, a test problem only (#98). This is the same release.

### Added
- **`GET /api/v1/instruments/{instrument_id}`** says what an instrument is and what is held for it, in one shape for equities, indices, futures and Kalshi markets (#52): the trading calendar and time zone, which end of a bar its stamp is, tick size, multiplier and currency, listing, expiry or settlement, the values served, and the earliest instant held at each granularity. A client can go from an id to its bars without rules of its own per market. `ES` and `GC` each name a futures product and an equity, so they need `?market=cme_futures` or `?market=us_equity`; without it the answer is a `422` that lists both.
- **Minute volume is checked against daily volume** (#93). A `minute volume vs daily` line in `mt data health` fails when more than 25% of liquid stocks and ETFs in the last collected session are off their daily volume by more than 5%. A repeated closing auction or missing volume now shows at the first health run after the session is collected. While no minute bars are stored for the session the line is `INFO` and does not count.
- **`mt data minute-volume --from D [--to D]`** gives the same verdict for any session or range of sessions, one line each, and `--db-url` reads another database.
- **`mt data minute-scorecard --source stored|alpaca`** shows five symbols closely: the ratio to daily volume, the hours covered, the largest minutes after the close and any volume repeated there. `alpaca` sums Alpaca's trades instead of stored bars, to compare providers; nothing it fetches is stored.
- **`MT_ALPACA_API_KEY` and `MT_ALPACA_API_SECRET`**, needed only for `--source alpaca`. The free plan is enough.

### Fixed
- **Recent daily bars are corrected after the provider finalizes them.** A bar was stored once, a few hours after the close, and never changed, so volume on many large stocks stayed too low and some prices were early values. The nightly pass now re-reads the last five completed sessions and rewrites a stored bar within 14 days of the newest one when the provider's values changed. Older bars stay as stored.
- **`mt data caggs repair-coverage` and `rebuild-coverage` restore every missing row** (#95). They refreshed only what TimescaleDB still had marked as changed, so a window whose rows went missing after that could be reported as refreshed and still be `PENDING`.

## [0.31.0] - 2026-12-15

### Added
- **The symbol list follows EODHD every day** (#87). The first step of the daily pass adds new listings, marks delistings and relistings, and refreshes names, types and exchanges in `instruments`. `mt data instruments update [--dry-run]` runs the same update by hand and prints what it did. Nothing is ever deleted from `instruments`.
- **A reused ticker names the company trading under it now.** When EODHD has given a ticker to a new company, the old company's row and stored bars move to the symbol `X_old` (`_old1`, … for more), delisted, with its full history; the ticker gets a new row. `/api/v1/symbols/ANT` is Anthropic and `/api/v1/symbols/ANT_old` is Anteon International Corp. A ticker whose data cannot be separated safely is refused and reported, not changed.
- **`symbols` pass kind** in the operations and overview responses (migrations 070-072), and a `symbol list` line in `mt data health` (the newest complete run, pending tickers, and rollup buckets waiting for a refresh).
- **`mt data caggs refresh --pending`** refreshes the rollup buckets a split left waiting.
- Deploy with `scripts/cutover_176_symbol_list.py <tag>`.

### Changed
- **`mt data instruments rebuild` is gone** except `--only-finnhub` (the Finnhub IPO-date enrichment). Without that flag it exits non-zero and changes nothing. `--only-names` and `--skip-finnhub` are removed.
- The Finnhub enrichment no longer deletes a row Finnhub places on a non-US exchange; it leaves the row and counts it as `non_us_left`.
- The daily pass's final fetch of a delisted symbol that EODHD returns nothing for now sets `delisted_date` from the last stored bar.

### Removed
- `scripts/cutover_0244_symbol_names.py` and the orphan delete of the old rebuild.

## [0.30.0] - 2026-12-14

### Added
- **Trading calendars over HTTP** (#39). `GET /api/v1/calendars` lists the calendars. `GET /api/v1/calendars/{calendar_id}/sessions?start=&end=` returns one row per date, closed dates included, with the status (`open`, `closed`, `early_close`, `late_open`), the session instants in UTC and the holiday name. A range past the known holidays is refused with the `calendar_horizon` `422`, and one outside the held sessions with `calendar_span`.
- **`calendar` on `GET /api/v1/symbols/{symbol}`**: the calendar id to pass to the sessions route, `null` when the instrument has none.
- **Every bar and candle response says how its rows are stamped** (#49). Equity bars, futures bars and Kalshi candlesticks responses carry a top-level `stamp`: `period_start` or `period_end`, the end of its period a row's stamp is. Bars that can be cut short by a session or phase close or an early close (equity session bars, futures time bars) report their real end in `period_end`. Existing fields are unchanged. See "Bar periods" (§2.9) in `docs/api/reference.md`.
- **`closing_print` on equity bars** (#78): `true` for the print stamped at the extended close (a single instant), `false` otherwise, `null` where the calendar cannot say.

### Changed
- **Equity bars responses are larger**, by `closing_print` on each bar. Measured at 74,880 one-minute equity bars: JSON grew from 7.3 MB to 9.0 MB, gzip from 237 KB to 245 KB, msgpack from 7.2 MB to 8.3 MB, and the response took about 4.3 s instead of 3.3 s (the limit is 15 s).

## [0.29.2] - 2026-12-11

### Fixed
- **The off-tape sweep no longer puts the migration password on the command line** (#35). `mt data off-tape sweep` takes `--maintenance-url-env NAME`, the name of the variable holding the maintenance URL, instead of the URL, which any user on the host could read from the process list. `--maintenance-url` is gone.
- **An unevaluated bar is never served as clean** (#36). An eligible 1m or session-aligned read that meets a bar with no off-tape mark now fails as a logged 500 instead of serving it as eligible. Production holds none: the history sweep finished and both insert paths mark in their own transaction.
- **The off-tape sweep can no longer leave a stale mark at a chunk edge** (#36). It now also locks the neighbouring chunks its whole-day read touches, sets a per-chunk statement timeout and uses TCP keepalives.

## [0.29.1] - 2026-12-07

### Fixed
- **Old daily bars no longer leave coverage out of date.** The daily pass picks up bars EODHD adds years back, but the coverage summary only refreshed the last 365 days, so `available` ranges and `limit` reads could miss them until someone ran `repair-coverage`. A second hourly refresh policy now covers the older history (migration 069; deploy with `scripts/cutover_069_coverage_history.py`).

## [0.29.0] - 2026-12-02

### Added
- **`GET /api/v1/quotes`: batch latest quotes for watchlists** (issue #80). One call returns, for up to 100 stocks and ETFs, the last daily close, the previous close put on the same share basis (splits applied, dividends never), the change and change %, volume and both session dates, plus `expected_session_date`, the latest NYSE session whose close should be stored by now. Every valid request is a `200`: each row carries a `status` (`unknown_symbol`, `no_recent_close`, `realtime_unavailable`, `ok`), so one bad symbol never fails the call. `realtime=true` says no realtime data is held and still returns the latest close. Documented in `docs/api/reference.md` §3.7 and `docs/api/agents.md`.

### Fixed
- The weekly backup's `OFFSITE-VERIFIED` marker upload skips rclone's bucket check, which B2 refuses for the bucket-scoped key (403 "not entitled"); every weekly run would have failed at the marker.

## [0.28.3] - 2026-11-30

### Added
- **Daily growth alarm.** The half-hourly backup health check now records WAL written, database size, and (for `17/main`) used space on `/` and on the backup disk outside the backup root. When any of them grows in 24 hours by more than 3x the median of the prior days and more than 5 GiB, it raises `GROWTH-ANOMALY` in that cluster's backup root; Claude sessions and `mt data health` report it. A failed sample raises it too. It needs three days of history before it judges.
- `scripts/cutover_925_no_wal_archive.sh`: one root run, right after the release is deployed, that turns archiving off, restarts both clusters with the passes held, deletes the local and B2 WAL archives, and rotates both maintenance passwords. Rerunnable from any step.

### Changed
- **Backups are one verified weekly base per cluster**, kept locally and on B2. After the checksum check the B2 copy gets an `OFFSITE-VERIFIED` marker, and older bases are removed only then, so a failed run keeps the previous one. A restore uses the newest marked base. A rerun on the same day verifies the base it already has and goes on to the upload. Uploads use 16 parts of 64 MiB.
- `backup_prod.sh` and `backup_metadata.sh` take `--env-file` and `--url-key` in place of `--db-url` (`backup_prod.sh` also `--replication-host`, and no longer `--remote`). The URL is handed to PostgreSQL in the environment, so no backup job shows a password in the process list (issue #85; closed once the cutover has rotated the passwords).
- The quarterly tick restore drill restores from the base alone and compares row counts per archive unit for the units that base holds. It no longer takes the tick locks.
- `BACKUP-STALE` now also covers low free space on the `pg_wal` filesystem and a health check that cannot run.

### Removed
- **WAL archiving and point-in-time recovery.** A restore goes to the newest weekly base; up to 7 days of data has to be fetched again after a total loss. The hourly WAL push, the WAL prune and offsite reconcile, `RECONCILE-ARMED`, the `ARCHIVE-BROKEN` flag and the one-shot slice 227 cutover are gone. Requires the cutover script above; until it runs, production keeps archiving.

## [0.28.2] - 2026-11-29

### Added
- **Coverage parity check and repair** (issue #18). `mt data caggs rebuild-coverage --family daily|minute --verify` now compares `daily_coverage` / `minute_coverage` per window with their source (`daily_ohlcv` rows; `minute_4hour_ohlcv` minute counts) over the history older than the 365-day refresh window, which is the only place coverage can strand. It prints every window as DONE or PENDING with its shortfall. New `mt data caggs repair-coverage --family F [--dry-run]` refreshes only the PENDING windows, pausing and resuming that family's coverage jobs itself under that family's advisory lock (`rebuild-coverage` takes the same lock, so the two cannot overlap on one family), then re-checks. Rerunning it with nothing pending resumes any coverage job a killed run left paused. Run it from the checkout; it needs `MT_TIMESCALE_MAINTENANCE_URL`.
- **`mt data health` judges coverage history**: new `coverage parity minute` and `coverage parity daily` lines fail on a stranded window (naming it and its shortfall) or on a coverage job left paused with no repair running, and give the `repair-coverage` command. While a repair runs they pass with `repair in progress`. A parity timeout (90 s) fails the line rather than passing it.
- `scripts/cutover_175_coverage_parity.py [--dry-run]`: URL guards, a 4h rollup parity guard, before report, `repair-coverage` for both families, after report with every coverage job confirmed scheduled, and the VIX.INDX API checks (`available.1d` from 1990-01-02, 5 bars for `limit=5`). The production dry run on 2026-11-25 found minute coverage short by 390 M bars in the window ending 2025-12-01, and daily coverage short in every window back to 1927 for the index symbols.

### Changed
- `rebuild-coverage --verify` no longer judges the head (the coverage freshness line in `mt data health` does). Its exit 1 now means a PENDING window. A rebuild's post-sweep report is the same per-window table.
- `rebuild-coverage` exit codes: a database error, statement timeout, missing `MT_TIMESCALE_DB_URL`, or a bad `--family`/`--target` now exits 5 (was 1 or a traceback); a held repair lock exits 2; a PENDING window in the post-sweep parity table exits 1.
- `mt data health` exits 2 ("could not run") on any database error, not only a connection failure or timeout.

### Removed
- The edge-only coverage check (`verify_coverage`: span floor, symbol count, head within one bucket), replaced by the per-window parity check.

## [0.28.1] - 2026-11-21

### Fixed
- **Daily gap detection no longer reports every session as missing** (issue #83). A daily bar is stamped 00:00Z on its session date, but detection compared it with the session's open (14:30Z or 13:30Z), so a fully held window came back as one long gap. It now compares by session date. Production's 15,941 existing daily gap rows are shrunk in place to the sessions that really lack a bar, keeping each row's status and attempt count: `scripts/cutover_083_daily_gaps.py` does this (no migration, no provider calls). Expect the row count to rise, because long ranges split into the single-session holes they hid.

## [0.28.0] - 2026-11-20

### Added
- **Session-aligned equity bars** (issue #38). `GET /api/v1/bars/{symbol}?session=regular` returns intraday bars anchored at the 09:30 ET open, regular hours only: `1h` is 7 bars a day, the last 15:30-16:00. `session=extended` adds pre-market (04:00-09:30) and post-market (16:00-20:00) phases, each bucketed from its own start, so no bar crosses the open or the close (`1h`: 6 + 7 + 4). Early closes come from the calendar (2025-11-28: 4 regular `1h` bars). In session mode `start`/`end` are session dates, each bar carries `session_date` and `phase`, `prints=all` works at every intraday size, and `1d` and longer are a `422` (`session_granularity`). A range past the calendar's known holidays is a `422` (`calendar_horizon`, with `holidays_seeded_through`), and one reading more than 195,000 session minutes is a `422` (`minute_ceiling`; `MT_API_MAX_SESSION_MINUTES`, measured on production). The default `session=utc` is unchanged apart from `applied.session`.
- **The equity close-stamp bar is documented** (issue #78). The single-price bar some symbols carry at 20:00 ET (17:00 on early closes) is the official closing price; it is in no session bar. The closing auction's volume is in the 16:00 ET minute, so regular-session volume summed from session bars excludes it. See `docs/api/reference.md`.

### Changed
- **Adjusted intraday prices use the exchange date** (issue #28, client-visible). A winter post-market minute after 19:00 ET on the evening before an ex-date (00:00-01:00 UTC the next day), and the `utc` `1h`/`4h` buckets that hold it, now take that evening's split/dividend factor instead of the ex-date's. Daily bars are unchanged.
- **Adjusted bars of a symbol with no instrument are a `404`.** Production holds minute bars under 468 symbols with no instrument row (mostly delisted units and warrants); their adjusted reads can no longer be dated by a calendar and answer the unknown-symbol `404`. `adjusted=false` still serves them.

### Fixed
- **NYSE/NASDAQ holidays are correct through 2028** (issue #26). Holidays and early closes for 2020-2028 are explicit rows from NYSE's published schedule: 2021-12-31 is a trading day, 2025-01-09 (National Day of Mourning) is closed, 2020-07-02 and 2026-07-02 are full days rather than 13:00 early closes, and the 2027-2028 holidays exist (before, every 2027 holiday was a trading day). Sessions also carry their extended-hours bounds. Migration 068 is applied by `scripts/cutover_174_calendar.py`, which reconciles the gap rows on the changed dates.

## [0.27.6] - 2026-11-19

### Fixed
- **Indices have their own symbols and data** (issues #46, #4). The 904 US indices from EODHD are now `{code}.INDX` (`VIX.INDX`, `GSPC.INDX`), get a trading calendar, and are fetched from EODHD's index exchange; before, they were requested as US stocks and had no data. A bare code is always the equity: `DJT`, `MID`, `DWS` and the other 21 codes an index shares were always the equity's bars, and only the index rows' first-data dates were borrowed from them. Migration 067 moves the rows (`scripts/cutover_046_index_symbols.py`); daily bars fill on the next daily pass and minute bars (from 2020 for the major indices; many thin indices have none) through the minute passes.

## [0.27.5] - 2026-11-19

### Added
- **`limit` on equity bars: the latest N bars** (issue #13). `GET /api/v1/bars/{symbol}?granularity=5m&limit=100` returns the 100 most recent bars without `start`/`end`; add `end` to page back. The read anchors on the symbol's held range and widens a bounded window only for a sparse symbol, which returns what it has with a `200`. `limit` beside `start`, or over the row ceiling, is a `422`.
- **Equity bars echo every applied parameter** (issue #77). `/api/v1/bars` responses gain `applied` (`granularity`, `start`, `end`, `limit`, `adjusted`, `prints`, `format`), defaults included, as the futures bars routes already do. A test pins it to the route's parameters, so a parameter added later cannot go unechoed.
- **`max_sessions` on `GET /api/v1/futures/products`** (issue #79): the 1,300-session cap on product reads, so a client sizes its windows from the server's value.

### Changed
- **Structured `422` refusals** (issue #23). Ceiling and reversed-range refusals keep their prose and add `reason` (`row_ceiling`, `trade_ceiling`, `session_ceiling`, `range_reversed`), `limit`, and where known `estimate`, `granularity` and `max_span_days`.
- **The published error contract is complete** (issue #51). `openapi.json` declares both `422` bodies (`ErrorResponse` or `HTTPValidationError`) on every route and the `404` on the 17 routes that send it; `BarsResponse.granularity` is the `Granularity` enum. A test walks the committed schema for the `200`, `422` and `404` promises.

### Fixed
- **Kalshi `result` and `expiration_value` are `null` when unset** (issue #67). Production stored Kalshi's `""` verbatim and served it; the reference documents `null`.
- **`tape_complete_through` is described correctly**: the end of the last fully collected trades window, not the newest trade's time.

## [0.27.4] - 2026-11-18

### Changed
- **`from`/`until` also choose the futures sessions** (issue #81). On every futures series route (ticks, tick bars and time bars, by contract or by product), a request with no `start`/`end` now plans only the sessions `[from, until)` reaches: those opening before `until` and closing at or after `from`. `segments`, `unresolved` and `incomplete` describe that window, and `applied.start`/`applied.end` echo the sessions chosen. Before, the plan covered everything held, so a three-day window reported on the whole held range. A given `start` or `end` still wins on its side; a window reaching no session, such as a Saturday, returns an empty plan.

## [0.27.3] - 2026-11-16

### Changed
- **Futures time bars at any size, from held provider bars or ticks** (slice 309). `GET /api/v1/futures/{contracts/{symbol} | products/{product}}/bars` and `mt data tick get <size>` take any whole number of seconds, minutes or hours up to `24h` (`1s`, `15s`, `90m`, `4h`), or `1d`; any other size is a `422` (a preflight refusal on the CLI) naming the accepted form. Each session comes from held provider bars that can make the size, else is cut from its ticks, buckets anchored at the session open. The bars routes gain `from`/`until`, selecting bars by start and keeping each bar whole, so a busy session at `1s` can be read in pieces under the row ceiling. A missing `start`/`end` defaults over everything held in ticks or provider bars.
- **`source` becomes `sources`, and the bars response gains `applied`** (slice 309, issue #77). `sources` lists each run of consecutive sessions and where its bars came from (`ticks` or `ohlcv-1m`); `applied` echoes every parameter used, defaults included. No version change: the routes returned nothing in production before this, so no consumer had coded against `source`. `mt data tick get` prints the runs after the rows (a text footer, CSV on stderr, a JSON `sources` member).
- **`MT_API_MAX_TIME_BAR_TRADES`** (slice 309, default `2000000`, measured on production: seven ES sessions cut in about 1.1 s). A time-bar request is refused with a `422` before any tick is read when the trades of the sessions it cuts from ticks exceed it. `mt data tick get` has no such limit.

### Fixed
- **Futures time bars are served again** (slice 309). Since 0.27.0 the bars routes and `mt data tick get <size>` read provider bars only, and production holds none, so they returned no bars for ES and GC although 27.7 million ES and 4.0 million GC trades are held.

### Removed
- **`mt data tick parity`** (slice 309). The tick-versus-provider minute comparison stays in code; running it automatically is planned for when provider bars are held.
- **The production history wants** (slice 309). ES and GC no longer want `definition`, `statistics` and `ohlcv-1m` back to 2010; nothing is bought without a named use, so the status, health and overview rows for those families are gone. The history mechanism and the purchase path stay.

## [0.27.2] - 2026-11-14

### Fixed
- **The tick pass asks Databento about every wanted day, history wants included** (slice 307). The availability capture took its span from the tier ranges only, so a history want older than the tier (2010 to 2024) was never checked, stayed `pending` and was never bought: the 307 plan held 26 requests instead of the history. The span now covers the history wants too.

## [0.27.1] - 2026-11-14

### Changed
- **The purchase cutover no longer waits for an invoice** (slice 307). `scripts/cutover_304_first_purchase.py` drops `--gate-issue`; issue #69 (November's invoice against 304's reconciliation) becomes a later audit, since `reconcile_tick_spend.py` already checks each request against Databento's own charge.
- **Futures history wants end 2026-11-10, not 2026-12-01** (slice 307). The old end could not be reached by the dataset until December, so the purchase would have waited on the calendar. Later days are one edit of `_HISTORY_END`.

## [0.27.0] - 2026-11-12

### Added
- **Futures tick bars at any N** (slice 308). `GET /api/v1/futures/contracts/{symbol}/tick-bars?ticks_per_bar=N` and `GET /api/v1/futures/products/{product}/tick-bars?ticks_per_bar=N&rule=` serve bars of N trades, any `N` ≥ 1, cut from the stored ticks by one module (`data/tick/tick_bars.py`, standard library only, so the live stream and trading-engine can run the same code). Each bar has `session_date` and an `index` restarting at every session open, `open_time`/`close_time`, OHLC, `volume`, `trade_count`, `buy_volume`/`sell_volume` by aggressor side, the quote at its last trade and `partial` (only a session's last bar with fewer than N trades). `from`/`until` select bars by `open_time` and never change a bar. Stored ticks that break the rule are a logged `500` naming the session.
- **`MT_API_MAX_TICK_BAR_TRADES`** (slice 308, default `2000000`). A tick-bar request is refused with a `422` before any tick is read when the ingest ledger's trades over the sessions it overlaps exceed it; the bars returned still count against `MT_API_MAX_BARS_PER_REQUEST`.
- **Tick-bar measurement at the trade limit** (slice 308). `scripts/measure_tick_bars.py --base-url URL --product P --rule R --start D --end D --ticks-per-bar N --limit L` picks the run of consecutive sessions whose ledger trades sum to 95-100% of the limit, times the product tick-bar request while probing `/api/v1/futures/products`, checks each session's trade count, volume and bar count against the ledger, and writes `user/notes/308-tick-bar-measurement.md`. It exits `1` on any failed check. `test/load/test_308_tick_bars_nfr.py` holds the load bounds: 5 s for one busiest session (median 2.45 s), and the catalog within 250 ms of idle while bars are cut.
- **Futures history wants through 2026-12-01** (slice 307). `TICK_UNIVERSE` now wants ES and GC `definition`, `statistics` and `ohlcv-1m` over 2010-06-08 to 2026-12-01, one range for all three. Nothing is bought until the purchase cutover runs; the planner drops what 304 already bought.
- **Purchase cutover for any purchase slice** (slice 307). `scripts/cutover_304_first_purchase.py` now takes `--slice` (names its state files and log), a required `--gate-issue` (stops unless that issue is closed), and `--estimate` (preflight and the free estimate only; prints the one root ceiling command with values rounded up to the next 5). It also stops before any spend if the dataset edge has not reached the universe's latest want end, and takes products, coverage reads and per-product session calendars from the universe. A resubmit is accepted only for a request made since the cutover started; a retry-exhausted request is listed as `acquisition failed` and does not fail the exit rule.
- **Whole-range evidence in the cutover** (slice 307). Per-family health and accounting rows, every not-caught-up session by name with its bucket and reason, `traded_vs_cleared` counts with any `over` session failing the run, and ledger record totals before and after.
- **`mt data tick parity`** (slice 306). Sets the minutes built from ticks against the provider's `ohlcv-1m` minutes for the sessions complete in both tiers, classes each minute (`agree`, `differ` with the differing fields named, `provider_only`, `tick_only`), marks the minute stamped at the session close (issue #70), and lists sessions it skipped with both statuses. Exit `0` when every compared minute agrees, `3` on a finished comparison with a finding, `4` on a database failure with no report. `--json` adds each session's listed minutes.
- **Every futures bars response and `mt data tick get` bar output names its `source`** (slice 306): the provider schema the bars were built from, today `ohlcv-1m`. `FuturesBarsResponse` gains `source`; `get --json` gains `"source"` and the text and CSV header line names it.
- **The first real purchase is configured** (slice 304). `TICK_UNIVERSE` now wants `definition` and `statistics` for ES and GC from 2010-06-08 to 2026-11-01, and ES `ohlcv-1m` for 2024, all with fixed ends so a later pass buys nothing more. `deploy/set-tick-spend-ceilings.sh --per-pass USD --cap-30d USD` (root) replaces the two spend ceilings in the production env file. `scripts/reconcile_tick_spend.py --since <UTC instant> --cap-usd <amount>` lists every request's estimate, manifest actual and Databento's own charge, read-only. `scripts/cutover_304_first_purchase.py <tag>` installs the release, estimates, buys, ingests and collects the evidence. Runbook 100 has a "Purchase slices" section.
- **Every futures family is judged in health, accounting, overview and the API** (slice 305). `mt data health` prints one row per product and wanted family (`futures ES tbbo`, `futures ES ohlcv-1m`, `futures GC statistics`): `FAIL` (counted) for a `failed` or `retry_exhausted` unit or a traded-over-cleared volume, `INFO` for work not yet done (not caught up, content findings, `no_trades`, no dataset edge), `OK` otherwise; a read that fails partway is one counted `FAIL` row, `futures completeness`, naming the product, family and step. `mt data accounting` prints a `futures universe:` section with a line per product and family (sessions, records, caught up, source edge, cross-tier counts), and its JSON keeps each product's tick-tier fields and adds `families`. `mt data overview` adds `futures ohlcv-1m` and `futures statistics` lines. `/api/v1/status` adds `tick.products[].families[]` (`caught_up`, `source_edge`, `load_complete_only`; `caught_up: null` means no dataset edge or no wanted range, never "assume yes"), documented in `reference.md` and `agents.md`.
- **Source edge per family** (slice 305). Each family has its own last publishable instant (`FAMILY_PUBLICATION_LAG`, `source_edge`): the tick tier and bars end at the dataset's available end, statistics lag one session. `caught_up` is judged over the sessions closing by that edge, using each family's own want end.
- **Traded versus cleared volume in health and accounting** (slice 305). `traded_vs_cleared` runs over every session complete in statistics and a wanted volume family, once per family, and its counts appear in `mt data tick status`, accounting and health; the same counts as `mt data tick coverage --schema statistics`. A product that wants a volume family but not statistics is labelled `load-complete only`. The `ohlcv-1s` summed-to-minutes check is listed as `not active` (issue #71).
- **Manifest-scale measurement** (slice 305). `test/load/test_305_manifest_scale_nfr.py` seeds a throwaway tick database at the shape slice 307 will make (about 30,700 units, 19.5 M compressed statistics rows) and times each surface; `user/notes/305-manifest-scale-measurement.md` records the figures.

### Changed
- **Breaking: `/api/v1/futures/{contracts,products}/.../ticks` bodies are columnar** (slice 308). `ticks[]` row records are replaced by `blocks[]`, one per session and contract, with the session, symbol and instrument once per block, `ts_base` (first `ts_event`, epoch ns as text) and nanosecond deltas in `ts_event`, integer fixed-point prices with `price_scale: 9`, `side` as one string, and `sequence_ordinal` on every tick so `(ts_event, sequence, sequence_ordinal)` is the stream key. Parameters, paging, the row ceiling and error mapping are unchanged.
- **Removed from the `/ticks` wire: `bid_ct` and `ask_ct`** (slice 308). They stay stored and in `mt data tick get ticks`, which keeps its row output and gains a `sequence_ordinal` column.
- **Behaviour change: futures bars come from provider `ohlcv-1m` only** (slice 306). `/api/v1/futures/{contracts,products}/.../bars` and `mt data tick get <size>` read `tick_ohlcv_1m`: `1m` as stored, `5m` `15m` `1h` `4h` `1d` rolled up per session from it. Ticks never make bars, so a session with ticks and no provider bars returns **no bars** and is listed in `incomplete` with its provider-bar status (GC has ticks from 2024-11-04 and no bars until slice 307 buys them). `incomplete` carries the load verdict only: a session that is loaded completely but fails the traded-versus-cleared check is served and not listed. The read-time tick bars are removed.
- **Behaviour change: intraday buckets are anchored at the session open** (slice 306, closes #47). `4h` bars now start at 17:00, 21:00, 01:00, 05:00, 09:00 and 13:00 Chicago time (the last is short, and an early close cuts it); `1m`, `5m`, `15m` and `1h` fall where they did.
- **A one-minute stub bar can close a regular session at `5m`, `15m` and `1h`** (slice 306). A provider bar stamped exactly at the session close lands alone in a bucket at the close. It is real data; `reference.md` §6.1 says so, and whether the closed-interval rule is right is issue #70, measured by `mt data tick parity`.
- Statistics (open interest, settlement, cleared volume) are not served over the API yet (slice 306; routes drafted in issue #73).
- **Behaviour change: a statistics session whose publication window is still open is `pending` and no longer counts against `caught_up`** (slice 305). Before, the newest statistics session kept `caught_up` false until the next session's statistics arrived.
- `mt data accounting`'s futures section is titled `futures universe:` (was `futures tick universe:`) and prints one line per product and family.
- **Every tick read connection sets `jit = off`** (slice 305). A statement over the compressed statistics table plans across about 800 chunks, so PostgreSQL JIT-compiled thousands of functions for a 0.1 s scan: cleared volume over the full range took 37.4 s with JIT and 0.42 s without. The content findings and the per-session outright listing are now set-based statements (about 6 s of Python before).
- **Known limit:** at 307's scale the cross-tier read takes about 7.5 s and the `/api/v1/status` tick block about 3.9 s, over their 5 s and 0.25 s bounds; no single statement is slow. Fixing it needs stored per-family summaries; tracked in issue #74, marked as a strict `xfail` in the load test.

## [0.26.0] - 2026-11-06

### Added
- **Hourly and daily Kalshi candles** (#61). `GET /api/v1/kalshi/markets/{ticker}/candlesticks` takes `period_minutes` (`1`, `60` or `1440`; anything else is a `422`; omitted means `1`) and echoes it. 1h and 1d candles are built on read from the stored minutes, UTC-aligned, with `end_period_ts` the period end: open and `previous` from the first minute, close and open interest from the last, high/low as max/min, volume summed, and `mean` as the volume-weighted mean of the minute means (exact: Kalshi's minute mean is the volume-weighted price, checked against the trades tape). A period with no stored minute has no row. The 75,000-row ceiling counts the candles returned, not the minutes read. The newest hour or day is served from the minutes stored so far with no partial flag, so any period ending after `complete_through` is partial; `complete_through` stays the minute-collection instant.
- **The tick archive stores Databento `statistics`** (slice 303). A verified `statistics` unit loads into its own hypertable and ledger in the same one-transaction ingest (migration `tick_010_statistics`; apply with `mt data migrate apply --track tick`, which also applies `tick_009_ohlcv_1m`). `HistoryWant` accepts `statistics`; `mt data tick status` shows a statistics section with its publication window and content findings, `mt data tick coverage --schema statistics` proves the ledger against the stored rows, and `mt data tick estimate` prices statistics in its own row.
- **Roll rule `n.0`, the open-interest rule** (slice 303). The roll resolver picks the front contract from statistics open interest, and the volume rule now chooses its basis (tick, then bar) per session. The answer says which: the roll segments, the schedule segments, the contract answer and the active line carry `basis` or `basis_family` in the CLI and the API.
- **The tick archive stores Databento `ohlcv-1m` bars** (slice 302). A verified `ohlcv-1m` unit loads into the new `tick_ohlcv_1m` hypertable (one provider bar per contract and minute, columnstore after 14 days) with its own ledger `tick_bar_ledger`, in the same one-transaction ingest and with the same checks plus `unit_day:` (every bar lies in the unit's UTC day). Bars are their own schema family, so a bar unit and a tick unit of one day never supersede each other. Migration `tick_009_ohlcv_1m` adds the tables; apply it with `mt data migrate apply --track tick`, and `provision_tick_roles.sql` already lists both tables. Bars from before 2020 place into the CME calendars slice 301 filled; a definition with an undefined window still fails its unit, naming the instrument, and that day's bars wait.
- **A universe entry can want history** (slice 302). `TickUniverseEntry.history` takes `HistoryWant(schema, start, end)` for `ohlcv-1m` and `definition`, validated at import (start not before 2010-06-06, an explicit tier, bars inside a definition want), and the purchase planner plans them beside the tier. Production configures none, so today's plan is unchanged.
- `mt data tick status` shows a separate `ohlcv-1m` section headed `load-complete only` for a product that wants bars, and `--json` gains a `families` list. `mt data tick coverage --schema ohlcv-1m` proves the ledger's bar count and volume against the stored bars. `mt data tick estimate` prices `ohlcv-1m` in its own row, judged alone against the ceiling.
- The restore drill fingerprints `tick_ohlcv_1m` and compares `tick_bar_ledger` beside the trade tables.

### Changed
- **Breaking: Kalshi candlestick and trade windows are half-open `[start, end)`** (#61, #68). A bare date range `D..E` is `[D 00:00 UTC, E+1 00:00 UTC)`, so `end=E` still reads through the end of day E and `start=D` no longer pulls in the previous day's last candle, but the 23:59–00:00 candle (ending D+1 00:00) is now included. A candle is returned when it opens inside the window. Explicit date-time bounds are used as given: an `end` that used to be inclusive is now exclusive, on the trades route as well as candlesticks. Stock bars, gaps and futures windows are unchanged (stock bars follow in #68).

## [0.25.0] - 2026-11-03

### Added
- **Search Kalshi by plain-language title** (#63). `GET /api/v1/kalshi/search?q=fed rate` returns the best matches at each level, grouped series, then events, then open markets, and every hit names its parents. Words are stemmed ("rates" finds "rate"), all words must appear, a close misspelling still matches ("bitcon"), and a series is also found by the start of its ticker. `limit` (1 to 50, default 10) applies per group. Only open markets are searched; there are no synonyms ("rate cut" does not find "funds rate"). Migration `kalshi_009_search` installs `pg_trgm` and builds the indexes; production gets it through `scripts/cutover_063_kalshi_search.py`.
- **Futures products have a display name** (#64). `/api/v1/futures/products` returns `name` per product (ES "E-mini S&P 500", GC "Gold"), so a client can find ES by typing "S&P". A configured product with no name fails at startup.
- **CME calendars reach back to 2010** (slice 301). `CME_EQUITY` (ES) and `CME_METALS` (GC) now have sessions from 2010-06-07, the first session of Databento's CME dataset, so a 2010-2019 instant places in a session instead of raising `OutOfPopulatedRangeError`. Regular hours are dated in a new `trading_calendar_hours` table, because the Globex day moved twice: ES ran 15:30 (17:00 Sunday) to 15:15 until 2012-11-18, then 17:00 to 16:15, and both ES and GC moved to a 16:00 close on 2015-09-21. Every pre-2020 holiday, early close, late open and unscheduled closure (Hurricane Sandy, the 2018-12-05 day of mourning) is a row citing a dated CME document. Migration `066_cme_calendar_history` applies it and aborts unless every session from 2020 on is unchanged; production gets it through `scripts/cutover_301_calendar_history.py`.
- `scripts/check_cme_history_counts.py`, a free Databento metadata check of each session against `ohlcv-1m` record counts. Its pre-2020 findings (bars at the close minute, provider gaps on 2012-2014 holidays and a few 2014 weekdays) are listed in `project-documents/user/notes/301-count-check-findings.md`.

## [0.24.4] - 2026-11-01

### Added
- **Find a stock by company name** (#60). `/api/v1/symbols?search=` now matches the start of the ticker or any part of the company name, case-insensitive: `search=apple` finds AAPL. An exact ticker comes first, then other ticker-prefix matches, then name matches. Both symbol routes return a new `name` field (null when unknown). Migration `065_instruments_name` adds the column. `mt data instruments rebuild --only-names` writes names from EODHD's symbol lists and touches nothing else (no insert, no orphan delete, no migration).
- **API responses are gzipped** when the client sends `Accept-Encoding: gzip`, which browsers do. A day of ES ticks shrinks about tenfold. Time-series bodies are compressed off the event loop.
- **Plan-included requests no longer count against the tick spend caps** (slice 300). Set `MT_TICK_DATABENTO_PLAN=standard` to tell the tick pass that your Databento Standard plan includes the last 365 days of `trades`, `tbbo` and `mbp-1` and all `definition` history on `GLBX.MDP3`. The per-pass ceiling and the 30-day cap then sum only the spend the plan does not cover. `mt data tick estimate` adds an `is_plan_included` field per schema (and an "In plan" column) and judges the marginal bundle against the ceiling; `cost_usd` stays at list price. Unset keeps today's behaviour. An unknown value is refused at startup, naming the variable and `standard`. Each new request records the answer in `tick_request.is_plan_included` (migration `tick_008_plan_inclusion`; apply with `mt data migrate apply --track tick`).

### Changed
- The tick archive no longer assumes every schema is a tick tier: supersession is scoped to a schema family, and ingest writes through a per-schema projector registry. No behaviour change on the held files; a rebuild at the base and head commits gives identical `tick_trade`, `tick_definition` and `tick_ingest_ledger` contents.
- The pass's guard line now reads "marginal spend (plan-included excluded)".

### Fixed
- `%` and `_` in `/api/v1/symbols?search=` now match literally instead of acting as wildcards.

## [0.24.3] - 2026-10-27

### Added
- **A broken backup now fails the hourly health check** (slice 924). `mt data health` prints one `backup <root>` row per backup cluster. It fails, and `mt-health.service` with it, when `ARCHIVE-BROKEN` or `BACKUP-STALE` sits under the root (the detail names the failing checks and their numbers), when the backup checker has not run for 2 hours, or when the root cannot be read. The rows still print when the database is down. `install-production.sh` writes the roots into `/etc/manta-trading.env` as `MT_BACKUP_ROOTS` from the cluster table; it is the one key the script manages.

### Changed
- **Bars default to tape-eligible prints at every granularity; client-visible** (slice 173). `/api/v1/bars` and `mt data get` now default to `prints=eligible`: off-tape prints (late-reported, average-price and prior-reference trades) no longer spike the highs and lows of 5m, 15m, 1h and 4h bars, and a bucket whose minutes are all off-tape is absent. Raw prints are still served at 1m with `prints=all`; at any other granularity `prints=all` is now a `422` ("roll up the 1m bars"). A client that relied on raw 5m-and-up highs and lows sees different values.
- **The eligible rollups replace the raw ones** (slice 173). Migration 064 swaps the eligible 5m–4h rollups and their coverage in under the existing names in one transaction and drops the raw set, freeing the space it held. It is applied by `scripts/cutover_173_eligible_rollup_swap.py`, which refuses unless slice 172's build verified, holds the acquisition timers, and leaves them held on any failure past the swap's start. `mt data health` gains a `value parity` row: the most-marked symbol's 5m rollup rows must equal its eligible 1m bars rolled up again.

### Fixed
- **`mt data overview` shows only the hourly health check's verdict** (#55). A health run from the dev checkout used to record its own verdict, judged with the dev `.env`'s settings, and the overview showed it as production's until the next hourly run. Now only `mt-health.service` records (`mt data health --record`); any other run prints its report and exit code and writes nothing. Takes effect when the release is installed (`install-production.sh` copies the updated unit).

## [0.24.2] - 2026-10-22

### Fixed
- **Daily ingest no longer writes 0 prices** (#37). A missing price from the provider used to be stored as `0`; it now fails explicitly. Minute reads that hit an error log it and raise instead of returning a silent fallback, and a dead `adj_*` branch is gone.
- **The hourly offsite WAL push finishes.** It was killed at 59 minutes every hour and uploaded almost nothing; it now runs without a wall-clock cap (the lock skips an overlapping run) and uses `--no-traverse --s3-no-check-bucket`. A full pass over the archive takes minutes.
- **Base backups keep one copy.** Retention is 6 days instead of 7, so the weekly base replaces the previous one. A base that fails verification is deleted instead of kept, and `backup_prod.sh` refuses to start unless the disk holds the dump plus the verification tree.
- **Cutover scripts call the installer by its sudo-allowed path** when run from a git worktree.

## [0.24.1] - 2026-10-17

### Added
- **Eligible rollups are built beside the current ones** (slice 172). Migration 063 adds `minute_5min_ohlcv_next`, `minute_15min_ohlcv_next`, `minute_hourly_ohlcv_next`, `minute_4hour_ohlcv_next` and `minute_coverage_next`, whose prices and volume leave out off-tape prints. They start empty; `scripts/cutover_172_eligible_rollups.py <ref>` releases 063 and fills them once the off-tape history sweep has finished. Nothing that is served changes yet: slice 173 swaps them in and makes `prints=eligible` the default. Until then `mt data caggs status` lists the five `_next` views.
- **`--target current|next`** on `mt data caggs repair`, `verify` and `rebuild-coverage`, and **`--order oldest-first|newest-first`** on `repair`. The defaults keep every existing command's meaning.

## [0.24.0] - 2026-10-16

### Added
- **Tape-eligible 1m bars: `prints=eligible`** (slice 171). EODHD's minute bars include off-tape trades (late-reported, average-price, prior-reference) that showed up as the same tall spikes on every timeframe. `GET /api/v1/bars/{symbol}?granularity=1m&prints=eligible` and `mt data get SYMBOL 1m --prints eligible` serve each off-tape price clamped into the bar's eligible range, and leave out minutes whose four prices are all off-tape (price and volume). The default stays `prints=all` (raw, unchanged); the response's new `prints` field says which was served. `prints=eligible` above 1m is a `422` until slice 172 builds eligible rollups.
- **Off-tape marks on every minute bar.** Migration 062 adds `minute_ohlcv.off_tape`, a bitmask of which of open, high, low and close are off-tape. Raw prices are never changed. Both minute insert paths mark bars in the insert transaction.
- **`mt data off-tape sweep --maintenance-url URL [--dry-run]`** marks existing history once, chunk by chunk, resumable by rerunning. About 50 h for current history in one process; passes stay live.
- **Two `mt data health` lines:** `off-tape unevaluated` fails when the last collected session's ET day holds unmarked bars; `off-tape share` fails when its marked share leaves 0.13%–0.69%.

## [0.23.2] - 2026-10-15

### Fixed
- 5m, 15m, 1h and 4h bars no longer drop Monday, Tuesday and early Wednesday of every week. Under the weekly minute firing a Saturday pass lands the whole week, but the minute caggs only refreshed the last 3 days. Migration 061 widens the refresh window to 10 days and moves compression to 14 days. The existing holes (2026-05-13/14, 2026-08-28 to 09-05, and every Mon-Wed from 2026-09-14) were re-materialized by hand on 2026-10-15.

## [0.23.1] - 2026-10-15

### Changed
- `manta-acquisition.slice` `MemoryMax` is now a fixed 256G (above host RAM, so effectively unbounded). The derived bound, `scripts/acquisition_memory_bound.py` and its re-derive step are removed.

## [0.23.0] - 2026-10-15

### Added
- **Tick pass in production: `sudo mt-run tick`** (slice 234). One command
  runs the tick acquisition pass over the full universe, then ingest, as the
  `mt-tick-pass.service` oneshot unit under `manta-acquisition.slice`. There
  is no timer; tick runs only when started by hand. The underlying verb is
  `mt data tick run`, and its exit code is the worse of the two passes'
  outcomes.
- **Tick runs on every operator surface.** A run is recorded as one
  `pass_runs` row of kind `tick` (migration 060), with its phase and an
  ingest row-count heartbeat while it runs. `mt-run data overview`,
  `mt-run status` and `/api/v1/overview` show it, with cadence
  "manual (no timer)".
- **Tick health checks.** `mt data health` adds `tick database` (informational,
  never fails the check) and `tick retention`, which fails when a submitted
  download is within 7 days of its deadline and names `mt-run tick` as the fix.
- **`deploy/add-tick-env.sh`**: adds the five tick settings to
  `/etc/manta-trading.env` by name, printing no values.
- **Memory bound on acquisition passes** (slice 233). `manta-acquisition.slice`
  declares `MemoryMax=14G`, derived from 30-day journal peaks by
  `scripts/acquisition_memory_bound.py`. A runaway acquisition pass is then
  killed inside its own slice instead of the host's OOM killer choosing
  among PostgreSQL backends. In force since the 234 cutover (2026-10-15):
  the slice cgroup's `memory.max` reads 15032385536.
- **COMEX gold (GC) futures ticks** (slice 232). GC is the second product in
  the tick universe: tbbo for 2024-11-02 → 2025-01-01 (Thanksgiving closes and
  the December → February roll), on every tick surface (`status`,
  `coverage`, `active`, `get`, `/api/v1/futures/*`) with no new commands.
- **`CME_METALS` trading calendar** (slice 232, migration 059): metals hours
  and every holiday close from 2020 through 2027, each sourced from CME and
  checked against traded data. GC's sessions come from it, not from ES's
  equity calendar (metals close at 13:30 CT on US holidays, 13:45 CT the day
  after Thanksgiving since 2024, 12:45 CT on Christmas Eve).
- **Runbook: "Adding a futures product"** — the steps from calendar to
  verified data for the next product.
- **Futures ticks over the API: `/api/v1/futures/*`** (slice 231).
  - Catalog: `products` (each product's active contract per status rule and
    the next roll), `products/{product}/contracts` (every definition, spreads
    included, with the sessions held), and `products/{product}/schedule`
    (which contract serves each session under a roll rule).
  - Time series: ticks and session-bounded bars (`1m 5m 15m 1h 4h 1d`), by
    contract (`contracts/{symbol}/…`) or by product under a roll rule
    (`products/{product}/…?rule=`), in JSON or msgpack.
  - Prices are exact decimal strings and times are UTC strings to the
    nanosecond. Each response names its `segments`, `unresolved` sessions and
    `incomplete` sessions.
  - Windows are session dates with `end` exclusive, like `mt data tick get`.
    Tick routes add `from`/`until` instants to page through a session larger
    than the 75,000-row ceiling.
  - When the tick database is not configured, down, or behind on
    migrations, the futures routes answer `503` saying which, and every
    equity and Kalshi route carries on.
- **Tick lines in `/api/v1/health`, `/api/v1/status` and `/api/v1/overview`**
  (slice 231): `tick_db` (`ok`, `not_configured`, `unreachable`,
  `migrations_pending`, `failed`), a `tick` accounting block equal to
  `mt data accounting`'s, and a `futures ticks` source with a new
  `sources[].unavailable` field. None of them can fail the route.
- **`mt data tick get`: ES ticks and bars from the command line** (slice
  230).
  - `get ticks` or a bar size (`1m 5m 15m 1h 4h 1d`, where `1d` is the whole
    session), for one contract (`--contract ESZ4`) or for the continuous
    front month under a roll rule (`--product ES [--rule c.0]`, default
    `v.0`).
  - A product read serves one contract per session, never merges two, and
    names each segment. Bars never cross a session boundary.
  - Sessions the rule cannot resolve are listed as `unresolved`, and
    sessions not fully held are served and listed as `incomplete`; either
    one exits 3.
  - Prices are exact decimals (strings in JSON) and times are UTC to the
    nanosecond.
  - Output is text, `--csv` (stdout holds only the header and rows) or
    `--json`, streamed so memory stays flat however long the range.
  - A read that drops partway says `PARTIAL` and exits 4; `| head` exits 0
    quietly.
  - `--end` is exclusive, in session dates, like every tick verb, and unlike
    `mt data get`.
- **`mt data tick debug {requests, units, definitions}`** (slice 230): the
  tick manifest and contract definitions without SQL. Filter by product,
  dates, unit state, fetch status, symbol, or `--as-of` a session.
  Definitions hide spreads unless `--spreads`.
- **Tick lines in `mt data accounting` and `mt data overview`** (slice 230).
  - Accounting ends with `futures tick universe:`, one line per product,
    using the same session buckets as `mt data tick status`, plus the
    record count.
  - The overview gains a `futures ticks` source with the newest stored
    tick.
  - When the tick database is unset, unreachable or awaiting a migration,
    the line says so, and the command's exit code does not change.
  - `/api/v1/overview` is unchanged.
- **Runbook: "Operating the tick tier"** (slice 230): reading state, `get`,
  `debug`, running passes by hand, backfill as a universe edit followed by
  `pass`, and the exit codes.
- **`mt data tick active`: which ES contract counts on a session** (slice
  229). Roll rules are written `c.0` (calendar: nearest expiry), `v.0`
  (volume: most traded, ranked by the session two before, as Databento's
  `ES.v.0` is), a rank (`v.1`, `c.1`), and for calendar an offset in sessions
  (`c.0+5s`). The default is `v.0`. With no range it names the contract for
  the latest complete session, the session's inputs, the expiry and the next
  roll; with `--start/--end` it prints the schedule's segments. A session
  whose ranking session is not held is listed as unresolved with the reason,
  never guessed (exit 3). `mt data tick status` shows the same lines for
  `v.0` and `c.0`, and `--json` gains `rolls`. Checked against Databento's
  `ES.c.0/c.1/v.0/v.1` on both held rolls (September and December 2024).
- **The tick database restore is proven** (slice 228): `scripts/drill_tick_restore.py`
  restores the tick archive from restic and `trading_tick` from base backup
  plus WAL into a scratch server, then rebuilds a second database from the
  restored archive. It checks all three against production (row counts, a
  per-day `tick_trade` fingerprint, bookkeeping checksums) and cleans up
  after itself. First run on 2026-10-09: all match, about 10 minutes, rebuild
  about 6. Runbook 200 has the restore procedures and the drill record; the
  next drill is due 2026-11-17.
- **The tick database is backed up like production** (slice 227, live once
  cutover ran 2026-10-05): weekly base backup,
  continuous compressed WAL archiving, a nightly metadata dump, all pushed to
  `b2:<bucket>/17-tick/`, with its own health check and alarm flags under
  `/data/backup/17-tick`. The clusters the backup tier covers are one
  checked-in table, `deploy/backup-clusters.conf`; `setup-backup.sh` and the
  cron file are rendered from it. `setup-backup.sh --check` now also reports
  whether the B2 lifecycle rules cover each cluster's prefixes.
  The 30-day B2 lifecycle rules for `17-tick/base/` and `17-tick/wal/` are
  in place.
- **`mt data tick ingest`** loads the tick files you hold into the tick
  database. Each trading day loads completely or not at all, after three
  checks: the record counts agree, every trade belongs to a known contract,
  and every trade falls in a trading session. A day that fails is marked with
  the reason (fix it, then `mt data tick reset`); a day still waiting for its
  contract definitions, or covered by a higher tier, is skipped and loads on
  a later run. A `tbbo` day loaded over a `trades` day replaces it. The
  largest adopted day (511,965 trades) loads in about 1.2 s.
- **`mt data tick status`** shows, per product, how many sessions are held
  and their state (complete, awaiting ingest, in flight, missing, failed and
  so on), the dataset's edge and the contracts held.
- **`mt data tick coverage --start --end`** proves a date range: it counts
  the stored trades per contract and session against the ingest ledger and
  exits `3` naming any mismatch.
- None of the three needs a Databento API key; `status` and `coverage` need
  no archive directory either.
- **The production tick database exists.** `sudo
  scripts/provision_tick_cluster.sh` creates the tick cluster (`17/tick`,
  port 5433, data on `/data`), its two databases and roles, and adds the tick
  URLs to `.env`; re-running it changes only what drifted. The held ES data
  (78 days, 27.7 M records) is loaded and verified in it.
- **Tick data is compressed.** `tick_trade` keeps chunks older than 14 days
  in columnstore form, about 25 bytes per row (8.7x smaller); one session's
  ticks, its one-minute bars, per-contract counts and a contract's latest
  tick all read in under 260 ms on the production host.
- **ES is configured at the `tbbo` tier** for the range already held, so a
  pass buys nothing and `mt data tick status` reads caught up.

### Fixed
- `mt data tick coverage` counts only the product's own instruments. With
  more than one product stored, each product's coverage used to report the
  other product's trades as mismatches and exit 3 (slice 232).
- An unreachable calendar database no longer stalls `mt data tick active`,
  `get --product` or the futures API for 30 s: the roll path's calendar read
  gives up within the 10 s connect timeout.
- A tick file with a bad header (an unexpected schema, symbology or record
  framing) no longer stops `mt data tick pass`, `adopt` or `ingest`: that
  day fails, naming the file, and the rest of the run carries on.
- `mt data tick status` judges *caught up* over the wanted range only.
  Sessions loaded at the other tier are still listed but no longer keep it
  at "no".

### Changed
- `deploy/setup-backup.sh` no longer takes `--cluster`: it covers every
  cluster in the table, and `--backup-root` is now the host root only.
- `scripts/provision_tick_cluster.sh` creates only `trading_tick` (the
  226 proof database is no longer admitted) and grants `tick_migrate`
  REPLICATION for the base backup.

## [0.22.0] - 2026-09-30

### Added
- **`mt data tick pass`** is the first command that can buy tick data. It
  reconciles earlier purchases, records Databento's availability, plans and
  buys within your spend limits, waits for delivery, and stores contract
  definitions. Today it buys the definitions for the trading days already in
  the manifest (about $0.004 for the two adopted jobs). `--estimate-only`
  plans and prices without buying; `--start`/`--end` narrow a run.
- Buying needs **both** `MT_TICK_SPEND_CEILING_USD` (per pass) and
  `MT_TICK_SPEND_30D_CEILING_USD` (rolling 30 days). Without either, the pass
  buys nothing and exits `5`, naming both. A refused plan buys nothing at all.
  The 30-day total includes jobs Databento lists that the manifest does not
  hold, such as a portal purchase not yet adopted.
- A purchase whose result is unknown (a timeout, a crash) is matched against
  Databento's job list on the next run and never bought twice; an unmatched
  one is exhausted after an hour and re-bought only after `mt data tick
  reset`. Finished jobs are downloaded, earliest retention deadline first,
  before anything new is bought, and a job with no `manifest.json` gets one
  written beside its files.
- Days Databento marks `missing` are recorded and not bought; a changed day
  condition reopens that day's holes, and a day whose retention expired is
  bought again with its provenance linked to the old unit.
- Contract definitions are stored with their validity windows enforced: an
  undefined window, a changed definition or an overlapping window fails the
  unit with the instrument and fields named, instead of being merged.
- New exit codes `5` (a spend guard refused) and `6` (jobs still processing
  when the wait budget ended) for `mt data tick pass`.

### Fixed
- `mt data tick estimate` (and the pass) no longer fail on a date range that
  contains a Saturday: Databento omits Saturdays from its per-day data
  conditions, and any other missing or repeated day is still refused.

## [0.21.0] - 2026-09-29

### Added
- **`mt data tick adopt`** records a Databento batch job you already have on
  disk (its directory or zip). Every file is checked against the job's
  `manifest.json`, copied into the tick archive (`MT_TICK_ARCHIVE_DIR`), and
  each trading day's file is verified against its header and Databento's free
  record count. The cost and times come from Databento's own job record. A
  bad byte refuses the whole job; a unit that fails verification exits `3`;
  adopting again changes nothing but verifies any units a provider error left
  unverified; adopting the archive into an empty tick database rebuilds its
  records. A malformed `manifest.json` entry is refused, not a crash.
- **`mt data tick reset`** returns exhausted tick units to be retried and
  reopens days a job delivered no file for; it asks you to type `reset`
  unless `--yes` or `--json` is given.
- The tick commands that write the manifest refuse to start, naming what to
  fix, on a misspelt `MT_TICK_*` setting (in the environment or `.env`, with
  the closest real name), a missing key, database URL or archive directory, a
  pending tick migration, or another run already in progress.
- New settings `MT_TICK_ARCHIVE_DIR` and `MT_TICK_SPEND_30D_CEILING_USD`.
- The tick archive (`/data/tick-archive`) is in the nightly restic backup,
  and `scripts/verify_tick_archive_backup.sh` proves a one-file restore.
- Migration `tick_006_availability`: tables for Databento's dataset range
  and per-day data condition, and a marker for units whose day must be bought
  again.
- **The tick database's tables.** `mt data init --database tick` now creates
  the storage for CME futures tick data: the request and archive-unit
  manifest, contract definitions whose validity windows cannot overlap, a
  trades hypertable holding both the `trades` and `tbbo` tiers at nanosecond
  precision, and the per-session ingest ledger. Two fills that share an event
  time and sequence number are both kept. Nothing writes these tables yet;
  acquisition and ingest come next.
- `scripts/provision_tick_roles.sql` grants the tick application role read
  and write access to the seven tick tables (never TRUNCATE or DDL).

### Removed
- The unused `TickEventType` enum (`manta_trading.data.base.tick_schema`),
  superseded by the Databento schema names in `data/tick/constants.py`.

## [0.20.0] - 2026-09-28

### Added
- **A CME futures calendar for ES.** `CME_EQUITY` (CME Globex equity,
  17:00 → 16:00 America/Chicago, each session dated by the day it closes)
  holds every ES holiday and early close from 2020 through 2027. Each one is
  sourced from CME's published schedules, and its sessions are populated by
  migrations 057/058. On the 2024 Databento ES files, all 27.7 M trades and
  quotes fall inside a session.
- **`mt data calendars sessions --calendar X --from D --to D [--json]`** lists
  a calendar's sessions: open and close in local time and UTC, length, and the
  holiday that shaped the session.
- **Session lookup for code:** `TradingCalendar.sessions_between`,
  `session_containing` and `populated_span`, with a vectorized
  `SessionIndex.locate_ns` for bulk timestamp assignment. A timestamp outside
  the populated range raises `OutOfPopulatedRangeError` rather than answering
  "no session".
- **`scripts/verify_cme_sessions.py`** runs local Databento jobs through a
  calendar's sessions. It checks every file's size and SHA-256 against the
  job's manifest, and exits 1 on any record outside a session.
- **Holiday bound per calendar** (`trading_calendars.holidays_seeded_through`).
  Session extension never writes past it. `mt data extend` and the
  `mt data status` auto-extend notice say when the bound is what stops the
  horizon, and name the fix: seed the next year's schedule.
- The data-correctness contract adds invariants I11–I14 for futures tick, the
  I7 tick exception, and the tick vocabulary rules.

### Fixed
- `mt data calendars list` failed on nonexistent columns. It now runs and
  shows each calendar's holiday bound.

## [0.19.0] - 2026-09-28

### Added
- **Migrations now know which database each track belongs to.** A new `tick`
  track targets the tick database, never `trading`.
  `mt data migrate apply|status --track tick` uses `MT_TICK_MAINTENANCE_URL` /
  `MT_TICK_DB_URL`, and `mt data init --database tick` initializes a bare tick
  database. The tick variables never fall back to each other or to the
  `MT_TIMESCALE_*` pair: an unset one fails and names itself.
- **`apply` refuses to migrate the wrong database.** If the target's ledger
  holds another database's migrations (for example a tick URL that points at
  `trading`), it exits `1` naming the foreign ids and the variable to check,
  before any DDL runs.
- **`scripts/provision_tick_roles.sql`** creates the tick database, owned by a
  new `tick_migrate` role, with a DML-only `tick_app` role and no reach into
  `trading`. Runbook: *Provisioning a tick database*. No production tick
  database is created yet; its placement is still to be decided.

### Changed
- A migrate or init command that cannot reach its database now prints one line
  naming the variable (`could not connect to the <database> database
  (<VAR>): …`) and exits `1`, instead of printing a traceback. Output on the
  primary database is otherwise unchanged.
- The test suite treats `MT_TICK_DB_URL` and `MT_TICK_MAINTENANCE_URL` as
  production URLs: they are scrubbed from test environments, dropped by
  `scripts/run_tests.py`, and no test may read them.

### Removed
- The obsolete slice 105 test `test/integration/test_tick_schema_integration.py`,
  which applied DDL to whatever `MT_TICK_DB_URL` named.

## [0.18.0] - 2026-09-27

### Added
- **You can price futures tick data before buying any.**
  `mt data tick estimate --symbols ES.FUT --stype parent --start 2026-03-27
  --end 2026-09-27` reports records, billable size, and cost for each
  Databento tier (`trades`, `tbbo`, `mbp-1`) and the `definition` schema for
  the same instruments and range. It also shows the dataset's available range
  and each day's data condition. It calls only Databento's free metadata
  endpoints and cannot make a billable request. `--end` is exclusive, and
  `--json` carries exact decimal costs.
- **A spend ceiling for tick purchases, `MT_TICK_SPEND_CEILING_USD`.** The
  preflight judges each stored tier's bundle (tier + definitions) against it:
  `within`, `over`, or `no ceiling configured`. `0` or a negative value fails
  at startup. Unset means the future acquisition pass will refuse to buy.
- **`MT_DATABENTO_API_KEY` is now used.** Without it the preflight exits `1`
  and names the variable. The SDK's own `DATABENTO_API_KEY` is never read.
- The `databento` SDK (0.87.0) and a DBN file reader that decodes Databento
  archive files in memory-bounded batches, groundwork for storing and
  ingesting tick data in the next slices.

## [0.17.0] - 2026-09-18

### Added
- **The API has a consumer-facing reference.** Two hand-written documents
  covering all seventeen routes: [`docs/api/reference.md`](docs/api/reference.md)
  is route-indexed, with per-field tables giving each field's type,
  nullability and **unit or time base**, plus executed `curl` examples with
  capture dates; [`docs/api/agents.md`](docs/api/agents.md) is
  capability-indexed for LLM clients, listing questions rather than routes and
  naming the near-miss route for each — the ones that answer `200` with a
  confidently wrong answer. Facts that previously lived only in Python
  docstrings are now on the page: that `gap_count` counts open gaps only, that
  `lag_seconds: null` is not `0.0`, that raw grains are never stale *by
  construction*, and that `count: 0` on `/api/v1/status` means nothing is
  wrong rather than "no such symbol".
- **Both documents are mechanically checked.** `scripts/check_api_docs.py`
  fails the build when a documented path, query parameter or error status
  stops matching the committed `openapi.json`, and when a documented enum or
  ceiling stops matching the code that defines it — the ceiling and five
  vocabularies are resolved by import rather than retyped. It runs in the unit
  tier and needs no database.
- **`agents.md` states a retry verdict for every failure mode**, including
  what a `504` does *not* mean: `statement_timeout` bounds a single statement,
  not a request, so a slow request is not a hung one and the absence of a
  `504` is no evidence a request was fast.

### Changed
- **The README points at the reference instead of competing with it.** The
  seventeen-line endpoint list and five essays moved to `docs/api/reference.md`
  in full. `mt serve`, the `MT_API_*` environment table and the auth/CORS
  paragraph stay.

### Fixed
- **`/api/v1/symbols` documents its `count` field.** It was absent from the
  field table and the example; an integration test asserting the documented
  shape caught it.

### Known gaps
- Two mismatches between what the API sends and what `openapi.json` declares
  are **documented rather than fixed**, because changing either alters a
  published schema: the `422` body shape (the schema declares
  `HTTPValidationError`, but eight hand-written refusals send
  `{"error": "…"}`), and the `404` — four route modules raise one and no path
  declares it. Both are recorded as Future Work in the data-serving plan.

## [0.16.1] - 2026-09-15

Slice 188's Kalshi routes were complete and tested but never merged, so
`0.16.0` shipped without them. This release is that merge — nothing about the
routes themselves changed. `/openapi.json` goes from 8 paths to 17.

### Added
- **The Kalshi prediction-market track is now readable over HTTP.** Nine routes
  under `/api/v1/kalshi` serve the catalog (`categories`, `series`, `events`,
  `markets`, each as a scoped list and a seek) and both time series
  (`candlesticks`, `trades`). Before this, 585M+ stored rows — 345M trades,
  240M candles, 11M markets — were reachable only through `mt data kalshi
  status` or raw SQL, while equity bars of the same era were served. Any
  non-Python consumer can now read them.

  Start at `GET /api/v1/kalshi/categories`: Kalshi assigns categories as free
  text rather than from a fixed list, so this is the only way to learn what the
  `category=` filter accepts, and its per-category series counts tell you how
  large a list to expect before you ask for it.

- **An empty Kalshi result now says why it is empty.** `count: 0` has four
  distinct meanings, and every response carries the facts to tell them apart
  without a second call: `collected: false` (this market's candles are not
  collected at all), `tape_filtered: true` (its category is excluded from trade
  collection by policy), a `coverage_from` / `complete_through` /
  `tape_complete_through` window that does not overlap your request, or
  genuinely no activity. `complete_through` means "requested and stored
  through", not "newest stored row" — a quiet market produces no candle for a
  period it was nonetheless asked for.

- **Kalshi prices are served as exact strings.** Prices, sizes and volumes
  serialize as `"0.4900"` rather than `0.49`, in both JSON and msgpack, so
  fixed-point dollars never round-trip through a float. Equity bars are
  unchanged and still use floats.

### Changed
- **`MT_API_MAX_BARS_PER_REQUEST` now bounds rows for the whole API**, not just
  equity bars: Kalshi candles, trades and scoped catalog lists share the same
  ceiling and the same default of 75,000. The environment variable keeps its
  historical `BARS` name and is not renamed. The Kalshi routes enforce it with
  an exact count taken before any rows are read, and the `422` quotes the real
  number of matching rows — so you know exactly how far to narrow the window.
  (Equity bars still estimate from the window, because their row density
  follows it and Kalshi's does not.) There is no pagination and no truncation
  on either path: a response is complete or it is refused.

- **msgpack timestamps are now ISO-8601.** A bars response requested with
  `format=msgpack` previously carried timestamps as
  `"2026-01-02 15:30:00+00:00"` — space-separated, which is not ISO-8601 and
  which the JSON branch never emitted. They are now `"2026-01-02T15:30:00Z"`,
  matching JSON. A client that parsed the old form with a tolerant parser is
  unaffected; one that pattern-matched the space is not. JSON timestamps also
  moved from `+00:00` to the equivalent `Z`.

- The API's own description and the README no longer claim it serves equity
  data only.

## [0.16.0] - 2026-09-15

### Added
- **Operations and freshness over HTTP: `GET /api/v1/overview` and
  `GET /api/v1/credits`.** What `mt data overview` shows on a terminal is now
  readable by a program. `/api/v1/overview` answers, in one request and with
  no parameters: which passes are running (with phase, progress, host and
  pid), how each last ended (with outcome, exit code and detail), when each
  fires next and on what cadence, how fresh each source table is, the health
  verdict, and the universe accounting line. `/api/v1/credits` answers the
  day's EODHD position.

  Both reuse the CLI's own reader rather than recomputing anything, so the
  screen and the endpoint cannot come to disagree — a test fails if they
  drift.

  **`/api/v1/overview` is not a strict superset of `mt data overview
  --json`,** and both differences are deliberate:
  - *Credits are on their own route.* They reach a third party over HTTPS,
    where a failure means one missing line rather than nothing being true. Kept
    separate, `/api/v1/overview` is pure database and safe to poll.
  - *`abandoned` is CLI-only.* The screen decides it by testing a recorded pid
    against the local process table, which says nothing over HTTP when the pid
    was recorded on another host. The API omits the field rather than publish
    one that would be false for every row. Use `mt data overview` on the host
    that owns the run.

  `/api/v1/credits` is always `200`: an unset key or an unreachable provider
  arrives as `error` text with `credits: null`, since a provider that will not
  answer is a condition to report, not a fault of this server. An API key can
  never appear in a response body or in the log.

  A database predating the `pass_runs` table answers `200` with empty pass
  state and its source freshness intact, rather than failing.

### Fixed
- **A slow EODHD can no longer delay the data endpoints.** The credit lookup
  now runs on its own small thread pool. Previously it shared the default
  executor with every database route, so a provider that stopped answering
  could hold threads that `/api/v1/bars` and `/api/v1/overview` needed:
  measured at 4.6 s for an overview request while the credit endpoint was
  saturated and stuck.

## [0.15.1] - 2026-09-12

### Fixed
- **A minute gap that splits on every pass now counts its attempt, so it can
  terminate.** `_advance_minute_gap` re-inserts the older remainder after
  fetching a gap's trailing chunk; both split paths carried the *pre-attempt*
  `attempt_count` forward, so such a gap never reached `MAX_RETRY_COUNT`.
  48,605 rows on production sat at `attempt_count = 0` having been
  re-attempted daily — spending EODHD credits every day and never
  terminating. The remaining minute backlog was not draining slowly; it was
  not draining at all, and `SC3` could never reach zero.

  Ten unit tests covered that function and all passed: each asserted a
  single call in isolation, and two asserted the defect outright ("original
  attempt count preserved"). They are replaced by the invariant that
  matters — a repeatedly-splitting gap reaches the cap. Slice 921 fixed the
  opposite over-increment defect and did not check this direction.

## [0.15.0] - 2026-09-12

### Added
- `mt data overview`: one screen answering what is running, what ran, and
  what is fresh. Per pass — minute, daily, kalshi, health, accounting — its
  cadence, whether it is running now (with phase and progress), how the last
  run ended, and when it fires next. Then source freshness, the day's EODHD
  credit usage, and the minute universe coverage line. Database reads plus
  one HTTPS call; it never shells out, so `systemctl` and `journalctl` are
  where you go *after* the screen tells you where to look. `--json` emits the
  same facts.
- Pass runs are now recorded. Every all-active pass writes a `pass_runs` row
  when it starts and closes it with an outcome: `COMPLETE`,
  `COMPLETE_QUOTA`, `INCOMPLETE`, `PROVIDER_UNAVAILABLE` or `FAILED`. Quota
  is a *result*, not a failure — a pass that collected the session and spent
  the rest of the allowance on backfill is the designed steady state, and
  now says so. A row whose process has died is closed as abandoned by the
  next pass on that host, and a row this process itself left open — a close
  that never reached the database — is closed as superseded, so "running" on
  the overview means running.
- `mt-accounting-pass` systemd unit pair, firing daily at 16:30 UTC after
  the day's collecting passes. It records the universe line the overview
  prints, so that number stays current without anyone running the command.
- `mt data status` footer now breaks the gap table down per granularity:
  still asking, holes, exhausted.

### Changed
- **`mt data status` summarises by default.** It prints source freshness and
  the health footer; the per-symbol table moved behind `--detail`. Any
  filter (`--symbol`, `--health`, `--daily`, `--minute`, `--all`, `--json`)
  still prints the table. Twelve thousand rows were what you got for asking
  the simplest question, and they did not answer it. The summary reads the
  health counts directly rather than fetching rows it would discard.
- **`STALE` now means "not attempted in the last recorded universe walk"**
  rather than "not attempted within a fixed interval" (migration 056). Under
  the weekly minute cadence introduced in 0.14.x, the old one-day threshold
  marked every minute symbol STALE six days out of seven, so the column
  stopped carrying information. A pass that aborted part-way still leaves
  the symbols it never reached STALE; before any walk is recorded, only
  never-attempted symbols are STALE.
- **`gap_count` counts open gaps only** — `UNKNOWN` and `FAILED_RETRYABLE`,
  the ones still being asked about (migration 056). `PROVIDER_HOLE` is the
  provider's terminal answer and `RETRY_EXHAUSTED` a terminal failure
  already shown as `FAILED`, so counting them made a number that could never
  reach zero. Affects `mt data status` and the API's `/api/v1/status` and
  `/api/v1/health`.

### Fixed
Found by the slice's code review, before release:
- The EODHD API key could reach the overview screen and the journal. httpx
  renders the full request URL — token included — into `HTTPStatusError`,
  and the overview prints that text on a screen meant for pasting into an
  issue. Redacted at the raise site and again where it is displayed.
- `mt data status` reported "No instruments found" on a fully healthy
  database: the default summary filters to non-OK rows, and finding none was
  read as an empty registry. It also exited before printing the summary.
- The Kalshi pass recorded itself with synchronous database calls inside the
  async pass, blocking the event loop — and the client's rate-limit
  scheduling — for up to the connect timeout, once per phase.
- A daily pass interrupted by a shutdown or a failed bulk call recorded
  `COMPLETE` instead of `INCOMPLETE`.
- `mt data accounting` exited with a traceback rather than 2 when its
  statement was cancelled, leaving its `pass_runs` row open to be reported
  later as an abandoned failure with no cause.
- A minute cycle that did no trailing work no longer anchors the staleness
  clock for the whole universe just because it ran on a firing day.

### Removed
- `DAILY_STALENESS_THRESHOLD` and `MINUTE_STALENESS_THRESHOLD`. The STALE
  rule they governed now reads the last recorded walk instead.

### Migrations
- `055_create_pass_runs` — **position-critical**: it is inserted before
  `021_data_status_view`, because the `data_status` builder now references
  `pass_runs` and every historical re-issue of that view renders from the
  builder. A fresh database or a restore replay must create the table first.
- `056_data_status_open_gaps_and_walk_anchor` — `CREATE OR REPLACE VIEW`
  with no column change, so the column contract holds and nothing dependent
  is dropped.

### Performance
Measured at production shape (12,000 symbols x 2 granularities):

| path | median | budget |
|---|---|---|
| `mt data overview` database reads | 0.057 s | 5 s |
| `mt data status` default summary | 1.019 s | 3.9 s |

The overview's other 5 s is the EODHD credit call, bounded by its request
timeout rather than measured: one GET, no retry. A credit endpoint that does
not answer becomes a line on the screen; the command still exits 0.

### Deployed
manta9000, 2026-09-12 23:00 UTC, from `scripts/cutover_922_overview.py`
(13/13 checks passed; report in `user/notes/922-cutover-20260912T230015Z.md`).
Migrations 055 and 056 applied to `trading`; `mt-serve` restarted; the new
`mt-accounting-pass.timer` enabled, first firing 2026-09-13 16:30 UTC.

The screen renders and every pass kind reads "never run", which is correct
on a fresh `pass_runs` — recording starts with each pass's next firing. Its
first real reading was a useful one: EODHD stood at 99,998/100,000 credits
with no extras, an hour before the 00:00 UTC reset.

## [0.14.9] - 2026-09-11

### Fixed
- On a day `MT_MINUTE_FIRING_DAYS` does not name, the minute pass now runs
  the backfill phase with the whole daily allowance instead of exiting.
  0.14.7 skipped the pass entirely, leaving six days of credits unused.
  Quota exhaustion on such a day exits 0; the trailing phase and seeding
  still run only on firing days.

## [0.14.8] - 2026-09-11

### Added
- `mt data accounting`: the minute universe from the calendar — for every
  active non-index symbol and every closed session since its listing, how
  many symbol-sessions hold bars and how the rest splits between untraded
  sessions and the gap table's word on the traded ones (hole, exhausted,
  unknown, untracked). Independent of the gap table, so the remaining work
  is one number that does not move when rows are deleted or reseeded.
  `repair_921_minute_sessions.py --verify` prints the same table.

### Fixed
- A bar-less provider answer (empty body or 404) for a session closed beyond
  the publication lag is recorded as PROVIDER_HOLE on the first attempt,
  like "bars but none inside the session" already was. Before, it climbed
  the five-attempt ladder to RETRY_EXHAUSTED at five times the credits
  (2026-09-11: 500k such answers on 2020–2025 sessions). A session still
  inside the lag keeps its row and is asked again.

## [0.14.7] - 2026-09-11

### Added
- `MT_MINUTE_FIRING_DAYS` (in `/etc/manta-trading.env`): which of the daily
  13:05 UTC minute firings actually run. `daily` (the default) or weekday
  names such as `Sat`. On a non-firing day the pass exits at once, having
  made no request. A week of missed sessions is one gap row and one request
  per symbol, so `Sat` spends the ~65k-credit trailing phase once a week and
  leaves the other six days' allowance to backfill. Read at every firing and
  by `mt data health`: changing cadence is that one line — no rebuild, no
  restart, effective at the next 13:05.

### Changed
- `HEALTH_MINUTE_RAW_STALE_AFTER` is 10 days (was 4) so a weekly cadence does
  not report healthy data as stale.

## [0.14.6] - 2026-09-11

### Fixed
- The minute pass fires once a day at 13:05 UTC. The 04:05 firing asked
  before EODHD had published the previous session for 7,719 symbols and,
  with the six-hour publication lag taken from the documentation, recorded
  those sessions as holes; the lag is now sixteen hours (measured), the
  wrongly recorded 2026-09-10 holes were reverted, and the health check
  judges a session from 16:05 UTC the next day.

---

## [0.14.5] - 2026-09-10

### Fixed
- The minute pass scans 60 days for truncated sessions before seeding, so
  the repair's rows are fetched instead of erased by the next walk.

---

## [0.14.4] - 2026-09-10

### Fixed
- A minute session the provider answers with no bars, once its publication
  lag (6 h) has passed, is recorded as `PROVIDER_HOLE` and never re-asked:
  reseeds keep terminal rows and skip the sessions they cover, and the
  truncated-day measurement excludes them and any session closed within the
  lag. Illiquid names' quiet sessions no longer read as permanently truncated.

---

## [0.14.3] - 2026-09-10

### Fixed
- A minute session whose only bar is the prior day's after-hours spillover
  (00:00 UTC) now counts as truncated, so the repair resets it and the
  trailing seed re-fetches it; previously it was invisible to both while the
  coarse coverage index reported the day covered (59,276 symbol-days since
  2026-07-16).
- The repair reads the coverage index in UTC, matching the daemon.

---

## [0.14.2] - 2026-09-10

### Fixed
- The minute pass logs `trailing phase complete` only when the trailing
  phase actually completed; an aborted or stopped phase says so, and the
  cutover's stop trigger shares that line's text with the daemon.
- A minute pass whose cycle raised now exits `PASS_INCOMPLETE` instead of 0.
- The 921 cutover log carries the repair and `--verify` output, and a
  preflight that cannot read the EODHD balance refuses in plain words.

---

## [0.14.1] - 2026-09-10

### Fixed
- Minute acquisition no longer closes a session's gap row on a response that
  holds no bar inside the session. The 2026-09-10 cutover (issue #22) showed
  EODHD's 20:00 ET after-hours bar, dated 00:00 UTC the next day, satisfying
  the date-level check for a session the provider had not published yet;
  4,278 symbols were left with one bar for 2026-09-09. A chunk is now judged
  per session (a bar strictly after the open, at or before the close), which
  also retires the four-day "trailing weekend" tolerance that let a one-day
  shortfall count as success.
- The trailing walk re-seeds sessions the coarse coverage index reports as
  covered but the truncated-day index reports as truncated, so a one-bar
  session is re-fetched on the next pass instead of needing the repair script.
- The first minute firing moved from 01:05 to 04:05 UTC: EODHD publishes US
  1-minute data 2-3 hours after after-hours close (00:00 UTC), so the 01:05
  firing could never collect the day just closed. The health check's judged
  session follows: a regular close is judged from 07:05 UTC the next day.
- The minute session-mass line labels session bounds in UTC regardless of the
  connection's timezone.

---

## [0.14.0] - 2026-09-09

### Fixed

- **Minute bars were being collected one per session instead of a full day.**
  Since 2026-07-16 every minute gap range ended at the trading session's
  *open* rather than its close, and EODHD honors that bound exactly — so each
  nightly session was requested as a one-minute window and stored a single
  bar. The universe was collecting ~45,000 bars a day against ~2,000,000
  before the defect. Ranges now end at the session close, and the provider
  request reaches the end of the day so extended-hours bars keep landing.
  A repair script re-seeds the six weeks of truncated sessions
  (52,700 symbol-days across 10,119 symbols, measured 2026-09-09).

- **Retries were consumed without the provider ever being asked.** Re-seeding
  a symbol incremented its `attempt_count` and could promote a live gap to
  `RETRY_EXHAUSTED` with no provider call in the transaction — 7,755 rows were
  retired this way on 2026-09-07. Separately, an HTTP 429, a 5xx, an
  unreadable body, or EODHD's 200-with-`{"error": …}` quirk also moved the
  accounting. Gap accounting now moves only on a real provider answer.

- **A nightly pass could spend its whole run on backfill and never collect the
  current session.** The minute pass now walks the universe in two phases:
  every symbol's current session first (one chunk each), then deep history.
  A pass that runs out of quota or wall clock has already collected the day
  that matters.

- **A spent EODHD allowance no longer costs a full run of wasted requests.**
  The pass stops on HTTP 402, and on five consecutive provider failures,
  instead of walking the remaining ~13,000 symbols one failure at a time. The
  process exit code distinguishes "ran out of allowance after collecting the
  session" (success) from "never collected the session" (failure), so the
  systemd unit fails only when something actually needs a human.

### Added

- **`mt data health` now judges how much data the last completed trading
  session holds**, not just how old the newest bar is. The 2026-09-07 collapse
  was invisible to an age-based check: every session still had bars, one per
  symbol. The new `minute session mass` line reports bars per session-minute
  and how many symbols reached a usable bar count, against floors derived from
  a measured healthy session.

- **`scripts/repair_921_minute_sessions.py`** — `--check` (read-only),
  `--apply`, and `--verify`. Standing diagnostics for this failure class; see
  runbook 100.

### Removed

- **The `eodhd quota` health check.** Normal operation is designed to consume
  the whole daily allowance on backfill, so no headroom floor was right — it
  reported FAIL in 65 of 71 runs over three days while nothing was wrong. What
  mattered about a starved night was its consequence, which the new session
  mass check measures directly. `mt data health` no longer requires an EODHD
  API key.

## [0.13.0] — 2026-09-07

Slice 920: backup hardening and host bootstrap. Cut over on manta9000
2026-09-06 (cron.d, compressed atomic archive, hourly WAL offsite, restic);
alarm, PITR (mixed archive and B2-only), reconcile, and restic drills
recorded in runbook 200.

### Added
- `deploy/setup-backup.sh` — one root-run, check-then-act provisioner for the
  backup tier with `--check` drift mode (restic package, archive directories
  and ACL, PostgreSQL settings via `ALTER SYSTEM`, `/etc/cron.d`, timeshift
  managed keys, restic repository). Step libraries under `deploy/lib/`.
- `scripts/check_backup_health.sh` + `scripts/backup_health_cron.sh` — six
  new named failures on two flags (`ARCHIVE-BROKEN` gates the weekly base;
  `BACKUP-STALE` is alarm-only); `scripts/wal_segment_name.py` holds the
  segment-name arithmetic once.
- Atomic, zstd-compressed `archive_command` (measured 1.88×); prune passes
  `-x .zst` and prints `PRUNED wal=n base=m`.
- WAL offsite: `scripts/sync_wal_offsite.sh` (hourly push), `scripts/reconcile_guards.sh`,
  `scripts/cron_weekly_backup.sh` (guarded weekly mirror, armed by
  `RECONCILE-ARMED` only).
- restic system backup tier: `scripts/cron_system_backup.sh`,
  `deploy/restic-excludes.txt`, new `MT_BACKUP_RESTIC_PASSWORD` in the dev
  checkout `.env`.

---

Slice 268: a write-path category filter on the Kalshi trades tape.

### Added
- **`MT_KALSHI_TRADES_EXCLUDED_CATEGORIES`** — name `series.category` values
  (production intent: `Crypto`, ~90% of stored tape volume) whose trades are
  classified and counted but **not stored**; candles for the same categories
  keep collecting under the unchanged `MT_KALSHI_COLLECTION_*` rule. Empty
  (the default) means no filtering — behavior is bit-for-bit unchanged.
- A fifth accounting bucket, `excluded_by_trades_filter`, flows through page
  counts, window log lines (`filtered N`), phase totals, `phase_finished`
  events, and both the live and historical drains (which share the one
  write statement).
- `mt data kalshi status` shows a `trades filter` line (and, when set, the
  tape-filtered closed-market count); `--json` gains `trades.filter` with
  `excluded_categories` and `tape_filtered_markets`. The four closed-market
  buckets re-scope to unfiltered markets and the partition check extends.
- **Loud typo validation**: a configured category present in no
  `kalshi.series` row aborts the trades and historical phases pre-drain with
  `UnknownTradesFilterCategoryError` — a typo (`crypto` for `Crypto`) can
  never become a silent no-op. Retired-but-once-real categories keep working.
- `scripts/cutover_268_trades_filter.py` — the production cutover: enforces
  the historical-floor precondition, sets the variable, fires one supervised
  pass, and reports the three walkthrough checks.

## [0.12.1] — 2026-09-02

Post-release remediation of the slice 267 code review, plus a rewritten README.

### Fixed
- **The historical trade drain's unknown-markets log line now names its
  surface** — `historical unknown markets: …` instead of appearing as the
  live trades phase. Each `TradeSync` surface labels its own line, so the
  two drains are distinguishable in the journal.
- **The archive walk counts a rejected page request before aborting**, so
  request telemetry adds up on the abort path.
- **Cutover scripts refuse `migrate` when the maintenance URL does not
  target production's database** (operator scripts under `scripts/`, not
  part of the installed package): `cutover_common.migrate()` compares the
  host/port/dbname identity of `MT_TIMESCALE_MAINTENANCE_URL` against
  production's `MT_TIMESCALE_DB_URL` and stops before any DDL on a mismatch.

### Changed
- **README rewritten for the current system**: capability overview, the
  Kalshi pipeline, the production systemd/`mt-run` operations model, the
  DML/DDL credential split, and the full environment-variable reference.
  The old README predated all of Kalshi.
- Internal: `mt data kalshi status` rendering extracted to its own module;
  trade-count summary lines and test failure-injection fakes deduplicated.
  No behavior change.

## [0.12.0] — 2026-09-01

### Added (slice 267 — historical backfill phase)
- **The Kalshi pass has a fourth phase, `historical`.** After catalog,
  candlesticks and trades, each hourly firing backfills what Kalshi serves
  only from its archive: candles for the finalized markets that fell behind
  the historical cutoff (`/historical/markets/{ticker}/candlesticks`, up to
  1,000 markets per firing while the tape is still descending, then as many
  as the budget allows) and the public trade tape **backward** from the live
  tape's floor toward `HISTORICAL_TRADES_FLOOR` (2026-01-01T00:00Z) through
  `/historical/trades`, one-hour windows under one request cap. The cap is
  thirty minutes of the client's rate budget (30,000 requests authenticated,
  9,000 public), so the phase bounds itself; the pass runs up to ~40 minutes
  while the drain lasts (~15 authenticated firings), then returns to minutes.
- **The archive walk.** Before any archived trade is stored, the phase walks
  `GET /historical/markets` newest-first into the catalog (millions of
  settled markets the live catalog never saw), resuming from a saved cursor
  across firings. **The first firing after install runs hours**, not
  minutes; a timer firing that overlaps it exits 1 on the run lock — expected.
- **`mt data kalshi status` gains a historical line** — the tape range
  walking down, the floor, the behind-cutoff candles remaining, the last
  phase — and the trades block's `coverage from` / `before coverage` now
  measure against the **effective floor** (the lower of the live floor and
  the historical watermark), so `before coverage` shrinks as the backfill
  descends. JSON gains `historical`.
- **Three client methods** — `get_historical_markets`,
  `get_historical_trades`, `get_historical_market_candlesticks` — with
  recorded fixtures. The historical candle endpoint serves legacy key
  names (`volume`, `open`, …); the client maps them to the live shape.
- `scripts/kalshi_endpoint_costs.py` prints `GET /account/endpoint_costs`.

### Fixed
- **Kalshi's new market status `amended` no longer fails the hourly pass.**
  From 2026-09-01 Kalshi serves `status: "amended"` (a closed market with a
  result and no settlement yet); the catalog phase rejected those rows on
  the `markets_status_check` constraint and reported `partial` (exit 3)
  every hour. `MarketStatus.AMENDED` and migration `kalshi_008_amended_status`
  admit it.

### Changed
- **Migration `kalshi_007_historical_surface`** widens
  `sync_state_surface_check` to the `historical` surface; apply it during the
  update (a firing between install and apply exits 1 naming it).
- An archived market whose candles Kalshi will not serve makes the phase
  `partial` (exit 3, unit failed) with the ticker in the journal; it is
  retried every firing rather than aborting the drain.

## [0.11.3] — 2026-08-31

### Added (slice 919 — health check)
- **`mt data health` and `mt-health.timer`.** One read-only command checks
  raw minute/daily data freshness, every continuous aggregate's
  materialization lag, EODHD quota headroom (extra calls included), and
  Kalshi catalog/candles/trades phase recency against named thresholds, one
  line each, and exits non-zero on any breach. The hourly timer turns a
  breach into a failed unit, shown by `mt-run status` as `== health:
  FAILING …`. `OK` means nothing needs a human. Enable with
  `sudo systemctl enable --now mt-health.timer` after installing (the installer
  must run twice to pick up new units).

### Fixed
- **`daily_monthly_ohlcv` refresh policy failed on month boundaries**
  (SQLSTATE 22023 "refresh window too small": a 60-day window is shorter than
  two 31-day buckets). Migration `054` widens `start_offset` to 120 days from
  one constant; 035 renders the same value.
- **Cagg freshness budget now includes one bucket width.** A policy
  materializes only complete buckets, so the newest complete bucket trails the
  raw edge by up to `end_offset + width`; the old budget flagged
  `daily_weekly_ohlcv` stale six days out of seven (and `/bars` at 1w as
  `is_stale`). Coverage caggs keep their own budgets.

## [0.11.2] — 2026-08-31

### Fixed
- **5m/15m continuous aggregates stopped materializing on 2026-08-07 while
  their refresh policies reported Success** ([#20](https://github.com/manta-digital/trading-data/issues/20)).
  Their 2-hour refresh window never contained the nightly, hours-old minute
  bars; migration 037 had widened it, but a restore replay of 035 recreated
  the 2-hour policies afterwards. Migration `053` sets every minute cagg's
  `start_offset` from one constant (`MINUTE_CAGG_REFRESH_START_OFFSET`,
  3 days), guarded so it converges any ledger that replayed 035; 035 now
  renders the same constant. The frozen range still needs one operator
  catch-up: `mt data caggs refresh --granularity 5m,15m,1h,4h --start 2026-06-01`.
- **`mt data pull` no longer dies on one bad provider response.** A
  non-retriable 4xx for a symbol is skipped and counted (as the daemon
  cycles do); a streak of five aborts the run with the reason. EODHD HTTP
  402 is now reported as "daily API quota exhausted … resets at 00:00 UTC"
  instead of "investigate provider contract".

## [0.11.1] — 2026-08-31

### Fixed
- **The minute pass silently stopped fetching symbols whose gap rows were all
  terminal** ([#19](https://github.com/manta-digital/trading-data/issues/19)).
  A symbol with bars, at least one `PROVIDER_HOLE`/`RETRY_EXHAUSTED` gap row,
  and no `UNKNOWN` row was never re-seeded with new trading sessions, so its
  minute data froze at the last fetch while the nightly pass still logged a
  `minute fetch:` line for it — ~7,300 of 13,083 active symbols were frozen by
  2026-08-31, growing weekly. The seed gate now also fires when sessions exist
  past the symbol's gap frontier (`MAX(gap_end)`), seeding only that trailing
  window so terminal markers behind the frontier are preserved. Spans already
  marked `PROVIDER_HOLE` during the freeze are not refetched automatically —
  recover them once with
  `mt data pull 1m --universe --reset --start <date>`.

## [0.11.0] — 2026-08-30

### Added (slice 265 — Kalshi public trades collection)
- **The Kalshi pass now has three phases: catalog, candlesticks, then
  trades.** The trades phase walks the exchange-wide public trade tape in
  one-hour windows, oldest first, under a single watermark, and stores every
  trade whose market the catalog knows and the collection rule selects into
  the new `kalshi.trades` hypertable. Each 1,000-trade page is classified
  against the catalog in one SQL statement and committed on its own; the
  watermark moves only after a window is fully walked, so an interrupted
  phase re-walks at most one window and never writes a row twice. The first
  run starts at Kalshi's trades cutoff (~60 days back) and drains forward at
  3,000 requests per pass — about ten days of hourly firings, each ~15
  minutes, with `status` showing the lag falling — then settles to ~3
  minutes a pass. A trade for a market the catalog does not know (the
  multi-leg MVE tape) is counted and dropped, never stored and never an
  error; the phase logs the unknown ticker prefixes once per run. No new
  unit, timer, or command; exit codes are unchanged. A watermark that falls
  behind the cutoff aborts the phase loudly (slice 266's historical backfill
  is the remedy) rather than skipping tape.
- **`mt data kalshi status` gains a trades block** — last phase, tape
  through (the watermark) with its lag and a *behind* flag past two hours,
  coverage from, and four counts over the selected closed markets: complete
  through close, partial history, short of close, before coverage (slice
  266's input) — from persisted state alone, never by counting trade rows;
  `--json` nests it under `trades` (`null` until the phase has run).
- **Migration `kalshi_006_trades`** (track `kalshi`): the `kalshi.trades`
  hypertable keyed `(market_ticker, created_time, trade_id)` with
  `trade_id` as UUID (7-day chunks, compression enabled, policy at 14 days),
  `sync_state.coverage_from_ts`, and the trades clauses of the `sync_state`
  comments. Apply it with the release; a firing before it is applied exits 1
  naming the migration.
- Three recorded fixtures for the windowed tape (`trades_window`,
  `trades_window_last`, `trades_empty`) and their recorders.

### Changed
- **Breaking — the collection rule settings are renamed.** The five
  `MT_KALSHI_CANDLE_*` settings are now `MT_KALSHI_COLLECTION_*`
  (`MT_KALSHI_COLLECTION_TRADED_ONLY`, `_CATEGORIES`, `_EXCLUDED_CATEGORIES`,
  `_EXCLUDED_SERIES_PATTERN`, `_EXCLUDED_TITLE_PATTERN`), because one rule
  now governs candles **and** trades. Operators who set any of the five in
  `/etc/manta-trading.env` must rename them before the first firing on this
  release: every `mt` command fails at start while an `MT_KALSHI_CANDLE_*`
  variable is set (in the environment or a `.env` file), naming the new
  variable, instead of silently reverting the rule to its defaults. Lines
  left commented out at their defaults need no change. `TRADED_ONLY` keeps
  its meaning for candles and does not apply to trades — a trade is proof
  of trading. Settings' `candle_rule()` is `collection_rule()`,
  `CandleRule` is `CollectionRule` (in `data/kalshi/selection.py`), and the
  `status` rule line now reads `(MT_KALSHI_COLLECTION_*)`.

## [0.10.0] — 2026-08-27

### Added (slice 264 — Kalshi candlestick collection, code complete 2026-08-27; host cutover pending)
- **The Kalshi pass now has two phases: catalog, then candlesticks.** The
  candle phase collects 1-minute candles for every market the **collection
  rule** selects — by default markets traded in the last 24 hours, minus the
  Sports and Mentions categories and mention/say-titled series — into the new
  `kalshi.candlesticks` hypertable, driven by a per-market watermark so each
  hourly firing brings every selected market up to the last complete minute
  (or through its close). First sight of a market buys 24 hours of history;
  the finalized backlog still served by Kalshi drains at 1,000 requests per
  pass, oldest settlement first. No new unit, timer, or command: the timer
  that already runs picks the phase up, and exit codes are unchanged.
- **The rule is configuration.** Five `MT_KALSHI_CANDLE_*` settings
  (`TRADED_ONLY`, `CATEGORIES` allow-list, `EXCLUDED_CATEGORIES`,
  `EXCLUDED_SERIES_PATTERN`, `EXCLUDED_TITLE_PATTERN`) with the defaults
  above, so another operator can collect a different universe.
- **`mt data kalshi status` gains a candle block** — the rule in force,
  markets selected/tracked, complete through close, lagging, short of close,
  backlog remaining, behind the historical cutoff (uncollected), excluded by
  rule, partial history — from persisted state alone; `--json` nests it under
  `candles` (`null` until the phase has run).
- **Migration `kalshi_005_candlesticks`** (track `kalshi`): the
  `kalshi.candlesticks` hypertable (7-day chunks, compression enabled,
  policy at 14 days), `market_candle_state.coverage_from_ts`, and corrected
  watermark comments. Apply it with the release.

### Changed
- **Pass preflight verifies the whole kalshi migration ledger** rather than
  one table: a firing on a release whose migration was not yet applied exits
  1 naming the pending migration (`kalshi track has pending migrations: …`)
  instead of failing mid-phase.

## [0.9.0] — 2026-08-25

### Added (slice 263 — Kalshi collection pass and supervised install, complete 2026-08-25)
- **`mt data kalshi pass`.** One bounded collection pass: every registered
  Kalshi phase, in order, over one shared client, connection, and event sink.
  This is the command the timer runs, so it takes only `--events-file` and
  `--json` — no phase or replay options. `mt data kalshi sync` is unchanged
  and remains the replay/repair tool with its `--settled-since` lever; both
  share one preflight, so automated and manual operation cannot diverge.
  Exit codes are 262's, unchanged: 0 ok · 1 preflight · 2 provider abort ·
  3 partial · 4 storage abort. A phase that aborts stops the pass and the
  remaining phases report `skipped`; a partial phase does not.
- **Hourly supervised Kalshi collection.** `mt-kalshi-pass.service` and
  `.timer` fire one pass hourly at :20 UTC (`Persistent=true`, so a schedule
  missed while the host was down runs at boot). The install script installs
  the pair and, as always, **enables nothing** — cutover stays one explicit
  `sudo systemctl enable --now mt-kalshi-pass.timer`. Stopping a running pass
  needs no grace period: it dies on SIGTERM and the next firing re-walks at
  most one page or window, so `code=killed, status=15/TERM` in the journal is
  a clean stop.
- **`mt-run kalshi`.** The operator front-end gained the Kalshi verb —
  `sudo mt-run kalshi` (live output, Ctrl-C detaches), `mt-run follow kalshi`,
  and a `kalshi` row in `mt-run status`. The wrapper's pass kinds are now a
  single list, so a future source is one line.
- **A progress line per settled window.** Under the timer the journal is the
  only sink, so `mt data kalshi sync`/`pass` now logs
  `settled window {start}→{end} fetched N written M (k windows)` after each
  completed window's watermark write. A steady-state pass logs one; a
  catch-up after a pause logs one per window it walks.
- **Kalshi environment variables documented** in
  `deploy/manta-trading.env.example` (all commented out): the optional
  `MT_KALSHI_REQUESTS_PER_MINUTE` budget lever and the authenticated pair
  `MT_KALSHI_API_KEY_ID` / `MT_KALSHI_PRIVATE_KEY_PATH`, with the placement
  rule the units impose — the PEM must live outside `/home`
  (`/etc/manta-trading-kalshi.pem`, `0640 root:manta-trading`), because the
  units set `ProtectHome=true`.

### Fixed (slice 263)
- **`mt-run` as root no longer drops most of the environment file.** Running
  `sudo mt-run <mt args>` forwarded exactly two variables
  (`MT_TIMESCALE_DB_URL`, `MT_EODHD_API_KEY`) to the service account, so
  anything else the environment file defined — `MT_KALSHI_*`, `MT_LOG_LEVEL`
  — was silently lost on that path. It now forwards every `MT_*` variable the
  file names. **Behavior change:** commands run through the root path now see
  configuration they previously did not, which is the point; a command that
  depended on `MT_LOG_LEVEL` being absent there will now honour it.

### Added (slice 262 — Kalshi catalog sync with settlement capture, complete 2026-08-25)
- **`mt data kalshi sync`.** One pass over the Kalshi catalog: every series,
  a full walk of the live non-MVE markets (parents resolved per page), an
  events refresh, the settled stream drained in 6-hour windows from a
  persisted watermark (first run: from the historical cutoff, or
  `--settled-since ISO`), and the awaiting-settlement guarantee (a market
  enters when its stored close time passes, leaves only when a finalized
  row with its result is stored; vanished markets are looked up by ticker).
  Write-on-change upserts keep an unchanged catalog free. Exit codes: 0 ok ·
  1 preflight (config, database, kalshi track not applied, another sync
  holds the lock) · 2 provider abort · 3 completed with item errors ·
  4 storage abort. `--events-file` appends structured JSONL events;
  `--json` prints the summary as JSON. `MT_KALSHI_REQUESTS_PER_MINUTE`
  overrides the mode's rate budget.
- **`mt data kalshi status`.** Last full sync, settled watermark, series /
  events counts, markets by status, and the awaiting set with an age
  histogram, the count past the 7-day stuck threshold, the oldest ticker,
  and how many were looked up directly. Reports before any sync has run.
- **Migration `kalshi_004`** (comments only) fixes the `kalshi.sync_state`
  column semantics; apply with `mt data migrate apply --track kalshi`.


### Added (slice 261 — Kalshi provider foundation, complete 2026-08-24)
- **Kalshi is a registered provider.** `mt provider list` shows `kalshi`
  (auth: none — market data is public). New package
  `manta_trading.data.kalshi`: an async `trade-api/v2` client covering series,
  events, markets, candlesticks, trades and the historical cutoff, with
  cursor-following iterators, one shared rate budget, bounded retry, and a
  transient/permanent error taxonomy that is complete over every httpx
  failure mode. Responses are typed Pydantic models; fixed-point money fields
  parse to `Decimal`.
- **Optional authenticated mode.** Set `MT_KALSHI_API_KEY_ID` and
  `MT_KALSHI_PRIVATE_KEY_PATH` (a PEM file path — never key material) and the
  client signs requests (RSA-PSS) and runs on the documented authenticated
  budget; set neither for public mode; setting only one is a construction-time
  error. New direct dependency: `cryptography`.
- **`kalshi` migration track.** `mt data migrate apply|status --track kalshi`
  creates PostgreSQL schema `kalshi` on the trading database: catalog tables
  (`series`, `events`, `markets` with an enum-derived status CHECK and the raw
  payload) and collection-state tables (`sync_state`, `awaiting_settlement`,
  `market_candle_state`). `--track` defaults to `minute`, so existing
  `mt data migrate` behaviour is unchanged. Not yet applied to production.
- **Recorded real-response fixtures** under `test/fixtures/kalshi/` and the
  developer recorder `scripts/record_kalshi_fixtures.py` (`--only`, `--dry-run`).

### Changed
- Runbook 100 (production operations): the migrations step now shows the real
  per-track commands (`mt data migrate apply [--track kalshi]`, `status` as
  pre-flight) — the previous `--db all` form was never a valid option — plus
  the test-cluster rehearsal and the no-down-migrations note.
- Discovery finding recorded in the 261 design: Kalshi *serves* market status
  as `initialized`/`active`/`inactive`/`closed`/`determined`/`finalized`; the
  documented `unopened`/`open`/`paused`/`closed`/`settled` vocabulary is the
  query filter only. Slice 266 (historical backfill) is confirmed viable —
  public `/historical/*` data exists behind a discoverable cutoff.

## [0.8.0] — 2026-08-23

### Added (slice 916 — supervised production, complete 2026-08-23)
- **Production now runs itself.** The daily and minute acquisition passes fire
  from systemd timers (00:35/12:35 and 01:05/13:05 UTC), `mt serve` runs as a
  supervised service, and a reboot or crash needs no operator action: services
  restart, timers return, and `Persistent=true` catches up any schedule missed
  while the host was down. Production is a dedicated pinned checkout at
  `/opt/manta-trading` under a `nologin` service account — the dev checkout is
  development-only and no longer what production means.
- **`mt-run` — one front door for operating production.** `mt-run daily|minute`
  runs a pass with live terminal output (Ctrl-C detaches; the pass keeps
  running), `mt-run status` shows what's running with its latest output,
  `mt-run follow` re-attaches, and `mt-run <anything>` runs any production
  `mt` command (e.g. `mt-run data caggs status`) from any directory.
- **One-command install/update:** `deploy/install-production.sh --ref <tag>`,
  idempotent and check-then-act; deploys use readable tags (e.g.
  `prod-20260823`), never raw SHAs. Enables nothing by itself — cutover is an
  explicit `systemctl enable --now`.
- **Runbooks are indexed:** `__readme.md` lists every runbook with a
  when-to-open line; files renamed to `100-production-operations.md`,
  `200-backup-and-restore.md`, `3xx` cagg maintenance, `400` test cluster.

### Fixed (slice 916)
- **EODHD API token no longer leaks into logs.** Retry/error paths in
  `eodhd_sync` logged full request URLs including `api_token` into journald;
  now redacted at every log and exception site.
- `mt serve --help` no longer cites dead slice 155; it names the `mt-serve`
  systemd unit.

### Changed (slice 169, part 1 — schema and thresholds; not yet applied to production)
- **The coverage aggregates behind `mt data status` now bucket at 7 days instead of a year.** A TimescaleDB refresh policy only re-materializes buckets *fully contained* in its window, so the **current (open) bucket is never written while it is open**. With a year-wide bucket that meant coverage was materialized once, at creation, and then not again until the year rolled over: on 2026-08-11 both aggregates sat at **2025-12-26** while raw data ran to 2026-08-07, and each hourly refresh had reported success 205 times running. Narrowing does not make the engine refresh an open bucket — nothing does — but it cuts the worst-case invisible window from **up to a year to 7 days 4 hours**. Migrations 051/052 carry the change; **production still has the old width until the rebuild in part 2 runs**, so `mt data status` continues to report stale coverage until then.
- **The staleness threshold now describes a bound the system can actually meet.** `COVERAGE_CONTENT_STALENESS` was 1 day 4 hours — unreachable at any bucket width compatible with a fast `data_status` read, so it fired permanently, and a signal that always fires teaches operators to ignore it. It is now derived from the bucket width (7 days 4 hours) rather than chosen. A genuine stall still exceeds one bucket width and still fires.
- **`\d+ data_status` no longer understates the lag by months.** The in-database doc comment derived its "CAGG LAG" bound from the refresh *schedule intervals* alone — "2 hours total" — which bounds only how promptly *closed* buckets are rewritten. It now includes the bucket-width term, and says why.
- **`mt data status` full-universe reads are slower at the new width** — 2.6 s versus 0.5 s before, on a production-shaped database. This is the direct cost of the narrower bucket, and about **37 % of it is a summary of all 12,040 symbols that is computed even when you asked about one symbol** (tracked as issue #16, which would take the single-symbol case to roughly 0.01 s). `/api/v1/health` and the acquisition daemon do not read this view at all and are unaffected.

### Fixed (slice 170)
- **Daily-bar queries are no longer slow before they read anything.** `daily_ohlcv` had been split into **3,372 chunks** by a 7-day chunk interval set at creation and never revisited — the same over-chunking pathology fixed for `minute_ohlcv` (slice 166) and the minute aggregates (slice 163). Planning, not execution, was the cost: a bare `SELECT MAX(time)` took **4.92 s**, and asking for the latest bar across the full 31k-symbol universe could not finish *planning* in two minutes, which is what wedged the daemon for 15 hours on 2026-08-05. The table is now rewritten into 70-day chunks — **341 chunks**, a 10x reduction — and the same probes take **0.157 s** and **7.70 s**. Row counts and per-symbol volume sums are byte-identical before and after; nothing was lost.
- **The daily continuous aggregates were roughly half-empty, and are now complete.** `daily_weekly_ohlcv`, `daily_monthly_ohlcv`, `daily_quarterly_ohlcv`, and `daily_coverage` were missing large spans of history — their refresh policies look back at most 270 days, so a scheduled run could never repair anything older, and the gaps sat there indefinitely while every run reported success. A forced full-span rebuild added **+6.6 M**, **+1.5 M**, **+530 k**, and **+148 k** rows respectively. All three rollups now match their source exactly (closed-window parity of 0). Note this does **not** fix coverage staleness: the 365-day coverage bucket is still never refreshed while it is open, so `mt data status` continues to report data ending 2025-12-26 until slice 169 lands.

### Added (slice 170)
- **`mt data rechunk` now takes `--table minute|daily`.** The maintenance command was hardcoded to the minute table; it now targets either hypertable through a small registry that carries each table's chunk interval, dependent aggregates, and interval migration, so a pre-flight failure names the migration that actually fixes it. The default invocation is unchanged and still plans `minute_ohlcv`.

## [0.7.7] - 2026-08-09

### Removed (slice 914)
- **The non-functional AlphaVantage-era news subsystem is gone.** Slice 152 deleted AlphaVantage but left `src/manta_trading/news/` and `src/manta_trading/agents/newsagent.py` behind as a stub whose every entry point raised unconditionally — no code path through it could ever succeed. AlphaVantage's news value was pre-sentiment-analyzed articles, which realtime feeds don't provide, so this is not a deferral of a news capability; a future news feature would use a different provider and shape entirely, and the deleted code is preserved in git history if ever wanted. Removing it also drops the **`pymongo`** and **`motor`** dependencies, which nothing else in the tree used, and eliminates 4 permanently-failing integration tests plus the `pymongo` server-RTT background thread that intermittently tripped the 30-second pytest timeout and took unrelated tests down with it.

### Security (slice 913)
- **A leaked production credential can no longer destroy anything.** On 2026-08-04 a test fixture received the production URL and ran `TRUNCATE ... CASCADE`, emptying six metadata tables. Every control added afterward was *procedural* — the static ratchet guards, the runtime environment scrub, the additive-allowlist test runner — and each stops a class of caller from *obtaining* the URL without limiting what the URL can *do*. Production connected as `postgres`, so the credential that inserts bars could also drop the database. It now connects as **`trading_app`**, which holds DML only: no `TRUNCATE` (a separately grantable privilege in PostgreSQL, and withholding it is precisely what makes the incident statement fail), no DDL, no ownership, and `SELECT`-only on the migration ledger. The same leak now dies on `permission denied`. This closes the one `sql.md` "Production Database Protection" rule — *Split connection roles* — that was not enforced by the server itself.
- **Schema and maintenance commands take a separate credential.** `mt data migrate apply`, `mt data init`, `mt data restore run`, `mt data rechunk`, `mt data caggs repair`, and `mt data caggs refresh` now resolve **`MT_TIMESCALE_MAINTENANCE_URL`** and **fail loudly when it is unset — they never fall back to the application URL.** A fallback would restore exactly the single-credential coupling this removes, and would turn a clear configuration error into a confusing privilege failure partway through a migration. Read-only variants are deliberately unaffected: `migrate status`, `restore assess`, `init --validate-only`, and the `--dry-run` forms keep working with only the application credential, so an operator can always inspect state.
- **The test tier no longer holds a superuser credential.** `MT_TIMESCALE_TEST_URL` was `postgres` on production's host, and the fixtures' own `swap_dbname` helper will build a URL for any database on that cluster — so a fixture could reach production by changing one path component, prevented only by the convention that fixtures generate `mt_test_*` names. It now points at **`trading_test_admin`**, which holds `CREATEDB`, `CREATEROLE`, and `pg_signal_backend` and nothing else. Measured before and after: as `postgres` that credential held **80,108 table grants** on the production database; it now holds **zero** and cannot read it.
- **Operator note:** provisioning is a one-time administrator action. `scripts/provision_roles.sql` is idempotent and re-runnable but must be applied *as a superuser* — the maintenance role deliberately cannot grant roles, including to itself. New tables are covered automatically by default privileges, so the artifact is re-run only when roles or grants change. Anyone relying on an interactive superuser connection (for example a database IDE) is using the credential that the rollback line in `.env` provides.

### Fixed
- **Ctrl-C / SIGTERM now stops the daemon promptly, even mid-backfill or mid-quota-wait.** The shutdown flag was only polled between symbols — a deep minute backfill walks ~69 chunks per symbol (observed: 13 minutes), and a quota wait re-slept after every signal, so a daily-window wait could ignore shutdown for hours (observed 2026-08-07: five signals logged, zero effect, SIGKILL required). The minute chunk loop now checks the flag at every chunk, and per-chunk commits keep the remaining gaps resumable, so nothing already fetched is lost; a flagged quota wait aborts cleanly instead of deducting and sleeping on.

## [0.7.6] - 2026-08-06

### Fixed
- **The daemon no longer wedges for hours while choosing daily-cycle mode.** The cold-symbol probe was a `COUNT(DISTINCT symbol)` with a ~31k-element `ANY` against the raw `daily_ohlcv` hypertable — unplannable across its 3,371 chunks (planning alone exceeds 120 s) — and daemon sessions carried no statement timeout, so it ran until killed the first time `data_gaps` stopped short-circuiting it (a 15.5-hour stuck backend, 2026-08-05). The probe is now an anti-join on `acquisition_state`, bounded regardless of hypertable chunk count, and all four daemon connection pools set session timeouts so no future query can hang a cycle indefinitely. The underlying over-chunking is tracked as slice 170.

## [0.7.5] - 2026-08-05

### Added
- **`--stop-when-done` waits now report progress.** A wait for the daily gate announced itself once and then went silent for up to thirty minutes — indistinguishable from a hung process. The wait now restates itself with the remaining time every five minutes.

### Changed (slice 187)
- **`GET /api/v1/symbols/{symbol}` went from ~2.7–4.0 s to 16–35 ms.** The endpoint the UI calls to decide what it may request was the slowest thing in the API. It computed `available` with two live `MIN/MAX` queries, and the daily one cost 2.5–4.0 s on production — **96% of it planning**, across `daily_ohlcv`'s 3,371 chunks, before reading a single row. The two queries were also dispatched through `asyncio.gather` on one pooled connection, which psycopg serializes, so the endpoint paid their sum rather than their maximum. `available` is now read from the coverage aggregates for the historical floor merged with a *bounded* probe for the leading edge, all three statements bounded so the planner can exclude chunks. **The response shape is unchanged** — same fields, same 404 contract, same omit-empty-granularity rule, and the committed OpenAPI document shows no diff for this route. Verified against a direct `MIN/MAX` scan across 28 production symbols spanning dense, delisted, daily-only, and no-data instruments: identical answers for every one.
- **Coverage freshness now reports the truth, which means production reports coverage as STALE until the refresh repair lands.** `mt data status`, `GET /api/v1/health` (`coverage`), and `GET /api/v1/status` (`coverage.is_stale`) have been reporting healthy coverage while the daily branch understated the leading edge by 52 days. The freshness check aligns the raw edge onto the aggregate's own bucket grid before comparing — correct for narrow buckets, but the coverage aggregates bucket at 365 days, so no lag under a year was observable and the check returned `is_fresh=True, lag=0` over a 52-day staleness. A content-edge check now compares the aggregate's newest *content* timestamp against its source with no bucket alignment, and raises `CONTENT_EDGE_TOO_OLD`. **This is a visible operator-facing change and it is correct**: nothing starts failing (coverage is reported, not refused), and the underlying staleness was already there. It is tracked as **slice 169**; when that repair lands, these surfaces go green on their own. `GET /api/v1/symbols/{symbol}` is deliberately unaffected — it consults no freshness verdict, which is why its answer is right despite the staleness.

### Added (slice 187)
- **The serving API has a load-test tier.** `test/load/test_187_api_nfr.py` asserts four bounds the unit and integration tiers structurally cannot: symbol-detail latency, full-universe `/api/v1/status` latency, 16-way concurrency against the 8-connection pool, and — the one that motivated the tier — **request** latency for a bars request at the admission ceiling. `statement_timeout` bounds a statement, not a request, so a request can be admitted, issue only fast statements, and still take far longer than any configured timeout. Run it with `MT_RUN_LOAD_TESTS=1 uv run pytest test/load/` and `MT_TIMESCALE_TEST_URL` exported; CI gating for the tier is slice 907's.
- **`create_app(db_url=...)`** lets a test point the API at a specific database without setting `MT_TIMESCALE_DB_URL`. Production behavior is unchanged when the argument is omitted.

### Fixed (slice 187)
- **Available-range dates could be off by one day under a non-UTC database session.** The coverage reads cast their timestamps to `date` without pinning the timezone, so a bar at midnight UTC rendered as the previous day whenever the session timezone was behind UTC. Production was unaffected (its pool sets UTC), but the answer depended on that setting staying put rather than on the query being correct.

### Changed — BREAKING (slice 186)
- **A known symbol with no bars in the requested window now returns `200` with `count: 0`, not `404`.** Until now `GET /api/v1/bars/{symbol}` raised one `404` for two unrelated conditions — the symbol does not exist, and the symbol exists but the window is empty — so a weekend was indistinguishable from a typo, and a client had no way to tell "retry with a different range" from "fix the symbol". `404` now means exactly one thing: the symbol is not in `instruments`. The existence check runs only when the frame comes back empty, so a normal response costs nothing for it, and `is_stale` is still populated on the empty `200` — "no bars *and* the aggregate is stale" is precisely the case that must not look like "no bars because the market was closed". **Clients treating any `404` as "no data for this window" must be updated.**
- **Every error the server raises now uses one body shape, `{"error": "<message>"}`.** Three shapes were in circulation: `{"error": …}` from the 404 and 500 handlers, `{"detail": "…"}` from the status route's two 422s, and FastAPI's `{"detail": [...]}` for request validation. The first two are unified. FastAPI's request-validation body is the one deliberate, documented exception — it carries per-field `loc`/`msg` that a flattened string would lose, and it is what FastAPI-aware clients and code generators expect. **Clients reading `detail` from a non-validation error must be updated to read `error`.**

### Added (slice 186)
- **An over-large bars request now fails immediately with an actionable `422` instead of running until something gives.** A bare 20-year `1m` request was previously admitted and serialized unbounded rows through a single executor thread. Requests are now admitted or rejected before any database work, from an estimate computed from the window alone; the rejection names the estimated bar count, the ceiling, and the maximum span for that granularity. A rejected request checks out no connection. Because the store covers extended hours (measured: ~960 one-minute bars on a dense day, not the 390-minute regular session), the cap binds only intraday — roughly 113 days at `1m`, 565 at `5m`, 1,697 at `15m`, and never at `1d` or coarser. A reversed range (`start > end`), which used to return a misleading `404`, is now a `422` as well.
- **A query cancelled by the server's statement timeout now returns `504` with guidance, not a bare `500`.** The client previously waited the full timeout only to be told "internal server error". The message quotes the *configured* budget, so an operator who raises it is not told the default. A cancelled *freshness* probe still returns `200` with a stale verdict — a `504` always means a data query was cancelled, which is what makes "narrow the requested range" correct advice.
- **Two serving-API ceilings are now operator-settable**: `MT_API_MAX_BARS_PER_REQUEST` (default 75,000) and `MT_API_STATEMENT_TIMEOUT` (default `20s`). Both are validated at startup — a bad value fails the server's launch rather than the first request — and both are read once, so changing either requires a restart. They interact: raising the bar ceiling without room in the timeout trades a fast `422` for a slow `504`.
- **The API's OpenAPI schema is committed at `docs/api/openapi.json`** and regenerated with `uv run python scripts/dump_openapi.py` (no database required). A test fails the build if the committed document drifts from the app.

### Fixed (slice 186)
- **The API's OpenAPI document reported version `0.1.0` while the distribution was at 0.7.3.** Both the CLI's `--version` and the schema's `info.version` now resolve from installed package metadata through one shared function, so the two can no longer disagree.
- **`GET /api/v1/gaps/{symbol}` returned "no gaps" whenever only one of `start`/`end` was supplied.** Passing a single bound routed the request into the two-bound query with the other bound left as SQL `NULL`, and a comparison against `NULL` is never true — so `?start=2024-01-01` on a symbol with 31 known gaps returned `count: 0`, with no error. On the endpoint whose entire purpose is reporting data-integrity holes, that reads as a clean bill of health, which is the most dangerous form the wrong answer could take. One-sided windows now mean what they say: an absent bound is unbounded.
- **`GET /api/v1/gaps/{symbol}` excluded any gap beginning on the `end` date.** Same root cause as the bars fix below — `end` was treated as midnight of that day. `end` is now inclusive here too, so the two endpoints agree on what a date window means.
- **A minute-grain bars request was silently dropping the last day of the requested window.** `end` is inclusive at daily granularities, but the minute path converted it to midnight UTC, making it effectively exclusive — so `start=2024-06-10&end=2024-06-14` at `1m` returned Monday through *Thursday*, 2,975 bars ending 06-13 23:59, with nothing in the response indicating the truncation. `start=end` returned zero bars at every minute granularity, which slice 186's `404`→`200` split then dressed up as a plausible "market was closed" answer. `end` is now inclusive at every granularity: the same request returns 3,764 bars ending 06-14 23:59, and a single-day request returns that day. Requests that worked around this by passing `end + 1` will now receive one extra day.
- **A bars request for a symbol with dividends was taking ~92 seconds; it now takes under 5.** Adjusted-on-read loaded a symbol's *entire* corporate-action history regardless of the window requested, then issued one `SELECT … ORDER BY time DESC LIMIT 1` per dividend to find each ex-date's prior close — ~94 queries for AAPL. Because `daily_ohlcv` spans thousands of chunks, each of those queries cost ~1.8 s in query *planning* against ~110 ms of execution, so nearly all of the 92 s was the planner rebuilding the same plan. The snapshot is now bounded to actions that can affect the requested window (only actions after a bar's date change its price), and the prior closes come from one indexed range scan. Measured on prod: AAPL `1m` over 112 days, 95 s → 5.2 s end-to-end; output is bit-identical across six windows spanning the 2020 4-for-1 split and 1998. This also means the request was never bounded by `MT_API_STATEMENT_TIMEOUT` — that limit applies per statement, and no single one of the 94 exceeded it.
- **A minute query cancelled by the statement timeout no longer reports "no data".** `TimescaleMinuteDataDB.get_minute_data` caught every exception and returned an empty DataFrame, so a cancelled query was indistinguishable from an empty window — and with the `404`/`200` split above, it reached clients as `200 {"count": 0}`, i.e. "the market was closed". Cancellation now propagates and becomes a `504`. Every other failure keeps the previous log-and-return-empty behavior the CLI and daemon rely on.
- **Serving queries no longer run with bulk-import session settings.** The API opens three connection pools, and only one of them was reachable from the server's own configuration — the two that actually serve bars are owned by the data-access classes and ran at `statement_timeout = 300s`, `work_mem = 512MB`, values chosen for bulk COPY and universe-wide aggregation. All three now run at `20s`/`64MB`. CLI and daemon paths keep the bulk values unchanged.

## [0.7.4] - 2026-08-03

### Fixed (slice 912)
- **An interrupted daily pass is now retried the same day, and resumes where it stopped.** Previously the daemon decided whether it had daily work from an in-memory timestamp that recorded when a pass *started*, stamped before the pass ran. A pass that died partway — SIGTERM between symbols, an exception, a stopped session — had therefore already marked the UTC day complete, and nothing retried it: every symbol it had not yet reached went unfetched until the next day. Because that timestamp also lived only in memory, restarting the daemon re-ran the entire alphabet unconditionally, which looked like recovery and hid the underlying fault. The daily cycle now derives its remaining work from `acquisition_state`, which both fetch paths already write, so an interrupted pass is retried within the same UTC day and picks up at exactly the symbols it never reached. A restart changes nothing, because there is no longer any in-memory state to lose.
- **`--stop-when-done` no longer reports a drained scope when it merely hit a closed gate.** A scoped daily run started before the post-midnight grace window exited immediately, logging that its scope was drained, having fetched nothing. Such a run now waits for the gate to open, runs its pass, and then exits. The two idle reasons — "no cycle is due yet" and "no work remains" — are reported distinctly, and the message names the next due time. Unscoped runs and `--forever` are unaffected, and `mt data daemon run --minute --list <name>` still performs exactly one pass and exits.

### Added (slice 912)
- **The daily retry cadence is now tunable without a code change**, via `MT_DAILY_CYCLE_RETRY_MINUTES` or `--daily-retry-minutes` on `mt data daemon run` (default 30 minutes, accepted range 1–1440). This matters during a provider outage: every retry re-issues the bulk EOD call, so the interval is a direct trade between how quickly an interrupted pass resumes and how many credits a sustained outage costs.
- **Scope members the daily cycle cannot act on are now counted and reported rather than silently skipped.** Symbols whose trading calendar has no completed session, and symbols absent from `instruments` entirely, are logged once per cycle with a count and examples — never once per symbol, which is how the condition stayed invisible. The two causes are reported separately, so a mistyped `--symbols` argument is no longer attributed to the known missing-calendar issue.

### Added (slice 185)
- **API clients can now tell "market closed" from "the data pipeline stalled".** Until now a stale continuous aggregate looked identical to a quiet market — a `200 OK` with the same or slightly fewer bars, and a passing health check — even while `mt data status` was already showing an OUT OF DATE banner. Three additive surfaces close that gap, all reusing the freshness machinery `mt data status` already relies on:
  - **`GET /api/v1/status`** (new) returns the same `data_status` health rows the CLI shows, plus a `coverage` block carrying one freshness verdict per coverage aggregate. Filters mirror the CLI flags: `?symbol=`, `?health=OK,GAPS,STALE,FAILED`, `?granularity=daily|minute`, and `?all=true`. Defaults match too — non-`OK` rows only. A symbol with no matching rows is a `200` with `rows: []`, not a `404`. Health values are matched leniently for case and spacing, but a `health` parameter that is present and empty (an unset `?health={filter}` template, say) is rejected with a `422` naming the valid values rather than quietly matching nothing.
  - **`GET /api/v1/health`** gains a `coverage` field (`"ok"` / `"stale"`), a cheap pipeline-liveness signal. It is omitted entirely when the database itself is unreachable, so an outage does not get reported as staleness.
  - **`GET /api/v1/bars/{symbol}`** gains `is_stale` on every response, in both JSON and msgpack. For the seven aggregate-served granularities (`5m`/`15m`/`1h`/`4h`/`1w`/`1mo`/`1q`) it is probed against the exact view that served the request; `1m` and `1d` read raw tables, so they are never probed and always report `false`.

  Stale data is still returned, never withheld — the fields report the condition and leave the decision to the client. Measured cost on production: no measurable latency in steady state (verdicts are cached for 60s process-wide), and ~0.3s–1.3s on a cold cache, within the 2.5s budget the design set.

- No existing response field changed shape or meaning, and `mt data status` is byte-for-byte unchanged — this slice only adds callers.

## [0.7.3] - 2026-08-02

### Fixed (slice 909, code review)
- **`mt update` told pipx users to run `pip`.** Install-method detection resolved the interpreter path before inspecting it, and in every virtualenv `bin/python` is a symlink to the base interpreter — so the `pipx/venvs` and `uv/tools` markers in the path were thrown away before they could be matched. A pipx install was therefore classified as a plain pip install and offered `pip install --upgrade manta-trading-data`, which is the wrong command to run inside a pipx-managed environment. Detection now inspects the unresolved paths and recognises pipx's own `pipx_metadata.json` marker, so pipx installs are identified correctly regardless of where `PIPX_HOME` points. Affects `0.7.0`–`0.7.2`. uv tool installs were unaffected in practice.
- **A malformed version from PyPI could produce a traceback.** `mt update` validated that `info.version` was a non-empty string but not that it was a real version number, so a non-PEP-440 value reached the comparison step and raised. It is now validated at the point of fetch and treated like any other unusable registry response: a clean "could not reach PyPI" message and exit 1.

### Changed
- Failure paths in `mt update` now emit debug-level detail identifying *which* failure occurred (registry unreachable vs. malformed response, probe timeout vs. no database), so a support report can distinguish them. User-facing output is unchanged.

## [0.7.2] - 2026-08-02

### Fixed (slice 909)
- **`mt update` no longer skips an upgrade because uv's cache has not noticed the release yet.** `mt update` asks PyPI directly and sees a new version immediately, but the `uv` command it runs resolves against cached index metadata — so if your cache was populated shortly before a release, the upgrade would run, succeed, and change nothing. It now refreshes this package's metadata as part of the upgrade. (Introduced in `0.7.1`, the version check added there reports this situation honestly rather than claiming a false success, so `0.7.1` never lies about it — it just may need a second run.)

## [0.7.1] - 2026-08-02

### Fixed (slice 909)
- **`mt update` could report a successful upgrade that never happened.** After upgrading, it now re-reads the version from the installed binary and, if the version did not actually move, reports that plainly and exits 1 instead of printing "Updated manta-trading-data to X". Observed on the `0.7.0` release: `mt update` correctly announced `0.6.1 → 0.7.0`, the upgrade exited successfully, and `mt --version` still reported `0.6.1`.

## [0.7.0] - 2026-08-02

### Added (slice 909)
- **`mt update` — check for and install a newer release without leaving the tool.** It asks PyPI what the latest published version is, compares it with the version you are running, and — if you installed with `uv tool install` — upgrades in place after asking for confirmation. `mt update --yes` skips the prompt for scripted use; `mt update --json` is a pure query that reports `current`, `latest`, `update_available`, and `install_method` and changes nothing. When stdin is not a terminal and `--yes` was not passed, it reports what an update would do and takes no action.
- **On pipx and pip installs, `mt update` prints the correct upgrade command for your environment rather than running it**, and in a development (editable/source) checkout it refuses with `git pull && uv sync` — without making any network call.
- **After a successful upgrade, `mt update` reports how many database migrations are pending** so a code upgrade never silently leaves the schema behind. This check runs against the newly installed version and is strictly best-effort: a database that is down, unconfigured, or absent prints a generic "run `mt data migrate status`" pointer and cannot fail the update.
- Registry problems are reported as one clean line, never a traceback: an unreachable PyPI, a non-200 response, or a malformed reply produces `Could not reach PyPI — check your network connection.` and exit code 1. No command other than `mt update` ever contacts PyPI, and `mt --help` still works offline.

## [0.6.1] - 2026-08-01

### Fixed (slice 908)
- **A clean `uv tool install manta-trading-data` crashed immediately on import — `v0.6.0` never actually worked for a new install.** `pyproject.toml` declared `requires-python = ">=3.10,<3.13"`, but the codebase uses `enum.StrEnum` throughout, which does not exist before Python 3.11. `uv tool install` resolves against the declared lower bound in a fresh environment, picked Python 3.10, and every invocation of `mt` failed with `ImportError: cannot import name 'StrEnum' from 'enum'`. The floor is now `>=3.12,<3.13`, matching the project's actual target Python version. `v0.6.0` cannot be corrected in place — a published PyPI version is immutable — so it should be treated as broken; install `0.6.1` or later.

## [0.6.0] - 2026-08-01

### Changed (slice 908)
- **This is the first version published to PyPI, and it is published under a new name: `manta-trading-data`, not `manta-trading`.** `manta-trading` was already reserved on PyPI as a placeholder for a future, unrelated product, so this package needed its own name. Install it with `uv tool install manta-trading-data`; upgrade with `uv tool install --upgrade manta-trading-data`. A source checkout (`git clone` + `uv sync`) still works exactly as before and remains the recommended setup for development.
- **`mt --version` now reports the version PyPI has installed, instead of always printing `dev`** — the version lookup previously checked for a distribution named `manta-trading`, which has never been published, so every install (including source checkouts) reported `dev` regardless of the actual code version. It now checks the published name and reports the real installed version; a source checkout with no installed distribution metadata still correctly reports `dev`.
- **Nothing else changes.** The import package is still `manta_trading` (`import manta_trading`, `from manta_trading... import ...`), the `mt` command name is unchanged, and config file locations (`~/.config/manta-trading/config.toml`, `.manta-trading.toml`) are unchanged.

## [0.5.0] - 2026-07-28

### Fixed (slice 165)
- **`mt data pull 1m --symbol X` is now safe for routine backfill/repair — it seeds coverage-aware, exactly like the daemon** — previously it always fell back to the legacy full-window `[history_start, today]` single-span seed, which could silently re-seed decades of already-present data and burn provider credits; this caused two independent production-verification mistakes during slice 162 and an interim "use `daemon run`, not `pull 1m`" operator workaround (`user/reference/minute-fetch-code-paths.md`, now superseded). `pull 1m` builds a per-symbol coverage index (`WHERE symbol = X` against the 4h cagg — near-instant, no universe scan) and seeds only genuinely-missing sessions. Verified against production: a window containing the 2025-01-09 market-closure hole produced a gap row confined to that single session, not the window span, and `force_reset_terminal` (clearing `PROVIDER_HOLE`/`RETRY_EXHAUSTED` rows) still works unchanged as an orthogonal flag.
- **Every minute/daily fetch now logs which entry point drove it** — a `via=refetch|cycle` field on an entry INFO line (`minute fetch: ADP window=[…] via=refetch`) and on all warning/error lines, so log output alone identifies the code path; nothing observable distinguished them before.
- **The daemon's universe coverage scan no longer times out at current data scale** — the 30s statement timeout was calibrated when the scan produced 2.4M symbol-day pairs (slice 162); continuous backfill grew that 9.4× to 22.7M and the measured end-to-end build is now 152s (row transfer dominates — `statement_timeout` counts streaming, not just aggregation). The timeout is now 300s, sized from measurement with plateau headroom; growth converges, so this holds. Long-term restructuring options are tracked in issue #3, and the full audit lives in `user/reference/prod-scale-and-coverage-scan-baseline.md`.

### Changed (slice 167)
- **`mt data status` full-universe reads are now sub-second instead of ~8 seconds** — the `data_status` view scanned raw `minute_ohlcv` and `daily_ohlcv` to compute each symbol's first/last bar and stored-bar count, so the cost grew with total bar volume: 7.8 s for the full universe even after slice 166's rechunk, and 117 s before it. Coverage is now maintained incrementally by two continuous aggregates (`minute_coverage`, `daily_coverage`, migrations `046`–`049`) bucketed at one year per symbol, and the view reads those instead of raw. The full-universe read measured **170 ms** (count) / **364 ms** (all 63,224 rows) against production, and a load test asserts the sub-second bound on a production-shaped 12,000-symbol database (median 0.744 s).
- **Column output, formatting, and row counts are unchanged** — verified by capturing `mt data status` (full and `--symbol`) before and after against the same production database; the only differences were relative ages that had genuinely advanced. `bars_stored` is exact on both branches and daily timestamps stay exact, because `daily_coverage` reads raw `daily_ohlcv` rather than a parent aggregate. Minute first/last timestamps are truncated to the 4-hour parent-aggregate bucket start and so may read up to 4 hours earlier than the true first/last bar; the view's own doc comment states this bound and the refresh lag alongside it.

### Fixed (slice 167)
- **`mt data status` now tells you when its numbers are out of date instead of quietly serving stale ones** — because coverage is precomputed, a stalled or paused refresh policy would leave the table silently reporting old counts as current. Every reader goes through a guarded accessor that checks both coverage aggregates for freshness first, and prints an `OUT OF DATE` banner (and sets `coverage.is_stale` in `--json`) when a refresh is lagging, paused, failing, or has not succeeded within its budget. Rows are still returned — the command stays usable — and it exits 0, so scripts do not break. Proven by inducing each failure mode against a throwaway database and confirming the banner appears and clears.
- **Pausing a coverage aggregate's refresh policy could not be done with `alter_job`** — TimescaleDB rejects `alter_job(..., scheduled => ...)` on a hierarchical continuous aggregate ("multiple refresh policies are not supported"), which is exactly what `minute_coverage` is. `user/runbooks/cagg-maintenance-pausing.md` now documents the working pause/resume path and the catch-up refresh that must follow it.

### Fixed (slice 168)
- **The minute daemon could silently re-pull data it already had, and only maintenance tooling would notice** — slice 163 stopped `mt data caggs repair` from running against a paused coverage-index cagg, but that guard only covered the maintenance path. A refresh policy that crashed, failed on every fire, or was paused out-of-band with `alter_job` never passed through it, so the daemon kept reading a frozen cagg, kept seeing recent sessions as missing, and kept re-seeding them — burning provider quota with nothing to show for it and no error anywhere. The coverage-index build now asserts its source cagg is actually fresh before trusting it, and on failure logs an ERROR naming the cagg, the measured lag, and exactly which checks tripped, then skips coverage-aware seeding for that cycle. It never falls back to a full-history re-seed and never silently repairs the cagg behind your back — remediation stays an explicit operator action (`user/runbooks/cagg-maintenance-pausing.md`). Four independent checks catch the failure: the cagg lagging its raw source, a paused policy, a policy that has not succeeded within its budget, and a policy whose last run failed. A cagg with no refresh policy at all, or a freshness check that cannot complete, is treated as stale rather than trusted.

### Fixed (slice 163)
- **Minute continuous aggregates were ~79% under-materialized and 36× over-chunked** — the four minute caggs (`minute_5min_ohlcv`, `minute_15min_ohlcv`, `minute_hourly_ohlcv`, `minute_4hour_ohlcv`) each carried ~4,239 chunks at ~1.67 days and were missing most of their history, so anything reading them returned *silently incomplete* data. All four have been rebuilt window-by-window against raw and verified digit-for-digit against `minute_ohlcv`. A single-symbol `minute_4hour_ohlcv` read went from ~5.2 s to ~95 ms (~55× faster: 12,721 plan nodes → 238, planning 1,434–3,201 ms → 66–74 ms), and the four caggs are now fully compressed columnstore. Migrations `044`/`045` keep new chunks at 70 days with compression enabled, so a cold-start database never reaches this state.
- **Minute daemon re-pulled data it already had, indefinitely** — the daemon's coverage index reads the 4h cagg, so whenever that cagg's refresh policy was paused (as during maintenance) recent sessions looked missing and gap rows were re-seeded every cycle, burning provider calls with nothing to show for it. Bars were never duplicated (`ON CONFLICT DO NOTHING`), so the only cost was wasted API quota — and nothing alarmed. `mt data caggs repair` now refuses to run while the coverage-index cagg's refresh policy is paused, and `user/runbooks/cagg-maintenance-pausing.md` documents the catch-up refresh that a resumed policy alone does *not* perform.

### Added (slice 163)
- **`mt data caggs verify`** — reports per-year and per-window parity between each minute cagg and raw `minute_ohlcv`, with `--granularity`, `--detail`, and `--json`. Exits non-zero on any shortfall. Read-only. Note that a shortfall confined to the newest, still-filling window is normal trailing refresh lag rather than data loss; the runbook's closed-window parity query tells the two apart.
- **`mt data caggs repair`** — rebuilds under-materialized cagg windows in place, oldest to newest, over 70-day windows. Resumable: progress is derived from parity rather than bookkeeping, so an interrupted run re-derives its position and skips completed windows on the next invocation. Pre-flight refuses (never warns) unless the target cagg's refresh and columnstore policies are paused, migration 044 is applied, the coverage-index cagg is still refreshing, and disk headroom is attested via `--assume-headroom-gb`. Supports `--dry-run`.

### Fixed (previous)
- **Pathological `minute_ohlcv` query latency** (slice 166) — a trivial single-symbol `MIN(time)/MAX(time)` took 10m47s and a universe-wide existence probe 8m8s, because the hypertable had accumulated 25,256 four-hour chunks and query *planning* alone (846 s, 176k locks) dominated. The table has been rewritten in place to 1,203 seven-day chunks (`mt data rechunk`, resumable, verified zero data loss against pre-rewrite baselines): single-symbol MIN/MAX now ~0.7 s, the universe probe 37.7 s, `mt data status` full-universe 7.8 s (was 117 s), and storage dropped 126 GB → 78 GB. Migration `043` keeps future chunks at 7 days (`MINUTE_OHLCV_CHUNK_INTERVAL`), including on cold-start databases.

### Added (slice 166)
- **`mt data rechunk`** — one-shot, resumable maintenance command that rewrites `minute_ohlcv`'s legacy small chunks into 7-day chunks, one atomic window per transaction, with `--dry-run` planning and a pre-flight that refuses to run unless migration 043 is applied and the minute-family background jobs are paused (Phase A rehearsal proved a concurrent cagg refresh can silently lose materialized rows).

### Added
- **Coverage-aware minute gap-seeding** (slice 162) — the minute daemon now seeds `data_gaps` only for trading sessions genuinely missing from `minute_ohlcv`, instead of a single full-history span. A restart on a mostly-complete universe now produces near-zero chunks per already-covered symbol instead of ~69 (the credit-burning behavior that had the production minute daemon stopped). Adds seed-phase progress logging (`minute seed: N/<total> symbols scanned, M gap rows seeded`) so the daemon no longer runs silent during a universe-wide seed pass.
- **TimescaleDB columnar compression** (slice 160) — migration `042_enable_columnar_compression` enables compression on `minute_ohlcv` and `daily_ohlcv` (segmentby=symbol, orderby=time DESC), installs 7-day compress-after policies, and backfills all existing eligible chunks. Production `minute_ohlcv` achieved 87.7% space savings (10× ratio). All queries return identical results post-compression; cagg refresh policies are unaffected.

### Fixed
- **Minute coverage-index date/datetime type mismatch** (slice 162) — `build_minute_coverage_index` stored the coverage day as a `timestamptz` instead of a plain date, so the session-diff comparison never matched and every symbol was treated as fully uncovered. Fixed before the daemon was restarted in production.

### Changed
- **`MINUTE_HISTORY_MONTHS` NFR removed from architecture docs** (slice 162) — the documented 24-month minute-history cap was a dead AlphaVantage-era workaround, never implemented in code. Minute history is, and remains, full-to-`EODHD_INTRADAY_HORIZON` (2004-01-01) by default, narrowable via `MT_MINUTE_HISTORY_START`.

### Added (previous)
- **`mt serve`** — new CLI command that starts the Data Serving API
  (FastAPI + uvicorn). Defaults: `--host 0.0.0.0 --port 8100`; pass
  `--reload` for dev mode. The server exposes `GET /api/v1/health`,
  which returns `{"status":"ok","db":"ok"}` (HTTP 200) when the
  TimescaleDB connection is live and `{"status":"ok","db":"error",
  "detail":"..."}` when the DB is unreachable (still HTTP 200 — DB
  state is reported in the body, not the status code). Swagger UI is
  available at `/docs`. Requires `MT_TIMESCALE_DB_URL` to be set;
  startup fails fast with `RuntimeError` otherwise. First slice of
  initiative 180 (Data Serving API); bar / symbol / gap endpoints
  land in slices 182–184. (slice 181)
- **`manta_trading.api_server`** Python package — FastAPI app
  factory, lifespan-managed `ConnectionPool` (min=2, max=8), and the
  `get_db()` dependency. Distinct from the existing
  `manta_trading.api` package, which holds outbound provider HTTP
  utilities.
- **`GET /api/v1/bars/{symbol}`** — OHLCV bar endpoint on the Data
  Serving API. Query parameters: `granularity` (any `Granularity`
  value, e.g. `1m`, `1d`), `start`, `end` (ISO dates), `adjusted`
  (bool, default `true`), `format` (`json` or `msgpack`). Minute
  granularities (`1m`, `5m`, `15m`, `1h`, `4h`) route to the minute
  DB; all others route to the daily DB. Returns `{"symbol", "granularity",
  "adjusted", "count", "bars": [...]}`. Unknown symbol or empty range
  returns `404 {"error": "..."}`. (slice 182)
- **`GET /api/v1/symbols`** — list instruments. Optional `?search=<prefix>`
  for case-insensitive prefix match. Returns `{"symbols": [...], "count": N}`
  where each symbol entry includes `symbol`, `exchange`, `type`,
  `asset_class`, and `active` (derived from `NOT delisted_at_eodhd`).
  No pagination — full universe is ~36k rows of small metadata. (slice 183)
- **`GET /api/v1/symbols/{symbol}`** — full instrument metadata plus
  available data ranges per granularity. `available` is a dict keyed by
  granularity string (e.g. `"1d"`, `"1m"`) with `{"start": "YYYY-MM-DD",
  "end": "YYYY-MM-DD"}` values. Ranges are computed lazily via two indexed
  queries (`minute_5min_ohlcv` for all minute granularities; `daily_ohlcv`
  for all daily granularities) — sub-millisecond at single-symbol scope,
  no materialized view needed. Granularities with no data are omitted from
  `available`. Unknown symbol returns `404 {"error": "..."}`. (slice 183)
- **`GET /api/v1/gaps/{symbol}`** — read data gaps from the `data_gaps`
  table. Optional `?granularity=` (any `Granularity` token; `1m`/`5m`/etc.
  map to DB family `"minute"`, `"1d"`/etc. map to `"daily"`), `?start=` and
  `?end=` (ISO dates) for overlapping-interval window filtering. Returns
  `{"symbol", "count", "gaps": [...]}` with each gap carrying `gap_start`,
  `gap_end`, `granularity`, `fetch_status`, `attempt_count`,
  `last_attempt_ts`. Unknown symbol or symbol with no gaps returns
  `200 {"count": 0, "gaps": []}` — not 404. (slice 184)
- **Global 500 exception handler** — unhandled exceptions in any API route
  now return `500 {"error": "internal server error"}` with a sanitized body.
  Full traceback is logged server-side via `logger.exception`. Covers all
  existing routes without per-route changes. (slice 184)
- **`mt serve --workers N`** — new option on `mt serve` to specify the
  number of uvicorn worker processes (default 1). (slice 184)
- **OpenAPI description** — `GET /docs` now shows the API description
  "Data serving API for OHLCV bars, symbol metadata, and gap status."
  alongside the existing title and version. (slice 184)

- **`manta_trading.data.equity_universe`** — new module providing
  `equity_universe(conn, as_of_date, universe=None) -> list[str]`, a
  survivorship-bias-free symbol filter for backtesting. Active-on-date
  semantics use `COALESCE(first_listing_date, first_data_date)` as the
  lower bound and `delisted_date` as the upper bound. When `universe`
  is given (e.g. `'sp500'`), the result is intersected with
  `universe_members` membership as of `as_of_date`, honouring
  `added_date`/`removed_date`. Raises `UniverseQueryError` for unknown
  universe names. Both DB query paths use index scans and complete in
  <10ms on prod (~31k instruments, ~2700 SP500 change rows). (slice 130)

- **`mt data pull --include-delisted`** — new flag that expands `--universe`
  to include delisted instruments in addition to active ones. Requires
  `--universe`; passing it without `--universe` exits 1 with a clear error.
  Default `--universe` behaviour is now tightened to active-only
  (`delisted_at_eodhd = FALSE AND delisted_date IS NULL`), excluding
  in-flight delisted symbols that the daemon's `iter_active_instruments`
  previously included. (slice 158)

## [0.4.0] - 2026-05-09

### Added
- **`mt data init`** — single-command cold-start for a fresh TimescaleDB
  database. Applies all pending schema migrations and prints a status
  summary. Idempotent. Replaces the deleted
  `python -m manta_trading.market.timescale_init` invocation. Flags:
  `--validate-only` (inspect without applying), `--yes` (reserved),
  `--json`. (slice 156)
- **Cold-start integration test** at `test/integration/test_cold_start.py`.
  Spins up an ephemeral UUID-named database for each test, applies the
  full migration chain, and asserts every expected table, cagg, and
  refresh policy exists. A negative test removes
  `038_create_acquisition_state` and asserts that the chain fails with a
  clear error on `019_slim_acquisition_state` — guarding against the
  exact regression class that issue #16 reported. Requires
  `MT_TIMESCALE_TEST_URL` (admin connection); see README. (slice 156)

### Fixed
- **Cold-start regression (issue #16).** A fresh `trading` database
  could not be migrated: migration `019_slim_acquisition_state` failed
  with `UndefinedTable: relation "acquisition_state" does not exist`
  because slice 152's demolition deleted the original CREATE without
  replacement. Migration `038_create_acquisition_state` (idempotent
  CREATE TABLE IF NOT EXISTS, post-030 column shape, inserted by
  list-position immediately before 019) restores the table on fresh
  DBs and is a no-op on existing ones. (slice 156)
- **`daemon_heartbeat` table missing on cold-start DBs.** Surfaced as
  a follow-up to issue #16: `HeartbeatStore` references
  `daemon_heartbeat` but no migration created it; `trading_test` had
  it from an ad-hoc creation predating the chain. New migration
  `039_create_daemon_heartbeat` (idempotent CREATE TABLE IF NOT
  EXISTS) folds it in. The cold-start integration test's expected-
  tables manifest now includes `daemon_heartbeat` so the regression
  class cannot recur silently. (slice 156)
- **Migration 036 used `Connection.executemany` (psycopg2 API).**
  Latent psycopg3-port bug: `_copy_splits_dividends_from_marketdb`
  called `executemany` on a `Connection` object, which raises
  `AttributeError` in psycopg3 (the method only exists on `Cursor`).
  Never triggered in production because cold-start runs typically had
  `MT_MARKET_DB_URL` unset (the no-op path). Fix wraps the inserts
  in a `with conn.cursor() as cur:` block. The cold-start integration
  test now (a) forcibly unsets `MT_MARKET_DB_URL` so it stays
  hermetic regardless of the developer's environment, and (b) gains
  an opt-in test gated on `MT_MARKET_DB_URL_FOR_COLD_START_TEST` that
  exercises the live-MarketDB code path so this bug class is caught
  next time. (slice 156)
- **`mt data caggs status` no longer crashes on never-materialized
  caggs.** `_timescaledb_functions.cagg_watermark()` returns a
  microsecond sentinel (e.g. `-210866803200000000` = `4714-11-24 BC`)
  for empty caggs; the previous code piped that into `to_timestamp()`
  and crashed psycopg's TimestamptzLoader. The status command now
  detects pre-AD-1 watermarks and reports `mat_latest = —`. (slice 156)

### Changed
- **`timescale_init.py` deleted; migration list is the sole source of
  schema truth.** Four new front-of-list migrations
  (`001a_create_timescaledb_extension`,
  `001b_create_minute_ohlcv`,
  `001c_create_minute_ohlcv_hypertable` with 4-hour chunks,
  `001d_create_minute_ohlcv_indexes`) replace the standalone init
  module. Each is idempotent against existing databases. Verified
  byte-identical schema parity with `trading_test` for all 13 tables
  the chain creates. (slice 156)

## [0.3.3] - prior

### Added
- **`mt data get <symbol> <granularity>`** — read OHLCV bars for any supported granularity token (`1m 5m 15m 1h 4h 1d 1w 1mo 1q`). Routes to `TimescaleDailyDataDB` for daily/coarser tokens and `TimescaleMinuteDataDB` for sub-daily. Adjusted by default; use `--raw` for unadjusted prices. Output: Rich table (default), `--json`, or `--csv`. (slice 154)
- **`mt data pull <granularity>`** — fetch or verify data gaps for a set of symbols. Granularity accepts `1d` or `1m` only. Symbol selection: `--symbol`, `--symbols`, `--list NAME`, or `--universe`. Modes: default (fetch UNKNOWN gaps), `--verify` (report only), `--reset` (reset terminal gaps before fetch), `--dry-run` (preview without changes). Replaces `mt data daily update*`, `mt data minute update*`, and `mt data refetch`. (slice 154)
- **`mt data caggs refresh / status`** — manage continuous aggregates manually. `caggs refresh` calls `CALL refresh_continuous_aggregate(...)` for all 7 caggs (or a `--granularity` subset). `caggs status` shows last refresh time, policy schedule, and row counts. (slice 154)
- **`DailyMode` StrEnum** in `manta_trading.constants` — `BACKFILL` vs `STEADY_STATE` for daemon daily-cycle mode selection. (slice 154)
- **Daemon bulk-EOD steady-state path** — when all scope members are caught up (no UNKNOWN daily gaps), the daemon issues one `/eod-bulk-last-day/US` call instead of per-symbol `/eod` calls, reducing credit usage. Falls back to per-symbol BACKFILL mode if any symbol has UNKNOWN gaps. (slice 154)

### Removed
- **`mt data daily *` commands removed** — `daily update`, `daily update-all`, `daily update-file`, `daily verify`, `daily coverage`, `daily migrate`, `daily symbols`. Use `mt data pull 1d` instead. (slice 154)
- **`mt data minute *` commands removed** — `minute update`, `minute update-all`, `minute backfill`, `minute status`, `minute metrics`. Use `mt data pull 1m` instead. (slice 154)
- **`mt data refetch` removed** — use `mt data pull --reset` instead. (slice 154)

### Added
- **Adjusted prices on read.** `TimescaleDailyDataDB.get_daily_data(adjusted=True)` and `TimescaleMinuteDataDB.get_minute_data(adjusted=True)` (both default) return split- and dividend-adjusted OHLC bars. Volume is unchanged. Pass `adjusted=False` for raw prices. The `adjusted()` function is also importable directly from `manta_trading.data.adjustment`. (slice 153)
- **`Granularity` StrEnum** in `manta_trading.constants` — canonical single-source tokens `M1`, `M5`, `M15`, `H1`, `H4`, `D1`, `W1`, `MO1`, `Q1` with a `GRANULARITY_SOURCE` mapping to the backing table or cagg name. (slice 153)
- **`TimescaleDailyDataDB`** at `manta_trading.market.timescale_daily_db` — reads daily and coarser (weekly, monthly, quarterly) OHLCV bars from `daily_ohlcv` and the daily caggs. Minute-grain tokens raise `ValueError`. (slice 153)
- **Splits and dividends now in TimescaleDB.** Corporate-action tables migrated out of MarketDB. One database, one connection URL (`MT_TIMESCALE_DB_URL`). (slice 152)
- **4 new minute caggs (raw projection).** `minute_5min_ohlcv`, `minute_15min_ohlcv`, `minute_hourly_ohlcv`, `minute_4hour_ohlcv` replace the old 11 legacy caggs (including `_v2` variants). Raw OHLCV projection; no adjusted columns. Refresh policies installed. (slice 152)
- **3 new daily caggs.** `daily_weekly_ohlcv`, `daily_monthly_ohlcv`, `daily_quarterly_ohlcv` over `daily_ohlcv`. (slice 152)

### Changed
- **Adjusted-on-read (architecture change).** `adj_open`, `adj_high`, `adj_low`, `adj_close`, `k_factor`, `adjusted_at` columns dropped from `daily_ohlcv` and `minute_ohlcv`. Adjusted prices are computed on read in slice 153. The daemon no longer writes adjusted columns or performs CA-drift recomputes. (slice 152)

### Removed
- **MarketDB removed.** `MT_MARKET_DB_URL` is no longer used. The `marketdb.py`, `symbol_list_manager.py`, and `instrument_seed.py` modules are deleted. `mt data daily migrate`, `mt data daily symbols`, `mt data daily coverage`, `mt data daily verify`, `mt data daily update*` commands no longer function (replaced in slice 154 by `mt data pull`). (slice 152)
- **AlphaVantage removed.** All AV code, config fields (`alphavantage_api_key`), provider profiles, and tests deleted. EODHD is the sole OHLCV provider. (slice 152)
- **Backtest scaffold removed.** `src/manta_trading/backtest/` deleted entirely. (slice 152)
- **Adjustment audit/drift machinery removed.** `band_writer.py`, `verify.py`, `verify_eod.py`, `audit.py`, `context.py`, `ca_drift.py` deleted. `ADJUSTMENT_DRIFT_EPSILON` constant removed. (slice 152)

### Added
- **`mt data refetch --symbol X`** — operator escape valve for re-fetching a symbol's data window directly from EODHD. Resets terminal gap rows (`PROVIDER_HOLE` / `RETRY_EXHAUSTED`) to `UNKNOWN` so the daemon can retry them. Use `--daily` / `--minute` to scope by granularity; `--from` / `--to` to narrow the date window. Preview what would change with `--dry-run` (no provider calls, no DB writes). Skip the confirmation prompt with `--yes` or `--json`. (slice 148)
- **`mt data status`** — see the health of every symbol in one table. Colored by status (`OK` / `GAPS` / `STALE` / `FAILED`); footer always shows full-universe counts. Drill into a specific symbol with `--symbol X` to see a detail panel and its full gap listing. Get machine-readable output with `--json` for scripting, alerting, or piping into `jq`. (slice 147)
- **Trading calendar horizon stays current automatically** — running `mt data status` or the long-running daemon extends the `trading_sessions` horizon when needed, so you no longer have to remember `mt data extend` for day-to-day operation. The manual command stays for CI and explicit control. (slice 147)
- **`mt data daemon run`** — keep the daemon running continuously. Run it once and it handles daily bars, minute bars, and corporate-action updates on its own schedule. Use `--symbols X,Y` or `--list NAME` to scope it to specific symbols; add `--stop-when-done` to exit when the scope is fully up to date. (slice 146)
- **Named symbol lists** — define groups of symbols in `config/symbol-lists.yaml` and reference them by name in any command that accepts `--list NAME`. Ships with `priority1` (10 core symbols) and `priority2` (S&P 500). Manage with `mt data lists ls / show / refresh-sp500`. (slice 146)
- **`mt data ca update`** — fetch and store splits and dividends. Without flags: pulls yesterday's full US market in one bulk request (200 credits). With `--symbol X` or `--list NAME`: full history per symbol (2 credits each). With `--since N` or `--since YYYY-MM-DD`: trailing window bulk fetch. (slice 146)
- **`mt data ca show --symbol X`** and **`mt data ca list`** — view stored splits and dividends. `show` scopes to one symbol; `list` shows all (capped at 1000 rows). Both accept `--from` / `--to` date filters. (slice 146)
- **Adjusted prices stay correct automatically** — when EODHD's corporate-action data changes for a symbol, the daemon detects the change and recomputes adjusted prices in the background without any manual intervention. (slice 146)
- **EODHD API rate limiting** — all outbound EODHD calls are automatically throttled to stay within your plan limits (1000 calls/min burst, 100k calls/day). The daemon will slow down or pause rather than trip the upstream rate limit. (slice 146)
- **`mt data daemon daily [--symbols X,Y,Z]`** — fetch the latest daily bars for one or all symbols and exit. (slice 145)
- **`mt data daemon minute [--symbols X,Y,Z]`** — fetch missing minute bars for one or all symbols and exit. (slice 145)
- **Automatic gap detection** — the daemon tracks exactly which date ranges are missing or failed and retries them. Each symbol's backfill state is visible in `data_gaps`. (slice 145)
- **`mt data extend [--calendar X] [--strict]`** — extend the trading-sessions horizon so the daemon can correctly identify trading days up to two years out. (slice 144)

### Removed
- **`mt data daemon daily`** and **`mt data daemon minute`** — use `mt data daemon run` instead. It does everything both commands did, plus CA updates, plus it keeps running. (slice 146)
- **`mt data adjustment ingest/verify/verify-against-eodhd-eod`** — use `mt data ca update` / `mt data ca show` instead. (slice 146)
- **`mt data daily daemon`** and **`mt data minute daemon`** (long-running foreground daemons) — superseded by `mt data daemon daily/minute`. (slice 145)

### Added
- **`trading_sessions` table** (migration `025_trading_sessions_table`) — materializes per-(`calendar_id`, `session_date`) RTH session bounds (`session_open_utc`, `session_close_utc`). One row per trading day (weekends and `market_status='closed'` holidays absent by construction). Primary key on `(calendar_id, session_date)`; supporting index on `(calendar_id, session_close_utc)` for the new view CTE. Single source of truth for both the rewritten SQL view and the Python `TradingCalendar` class — eliminates the dual-implementation risk that existed when SQL and Python independently computed session bounds. (slice 144)
- **Initial trading_sessions population** (migration `026_trading_sessions_initial_population`) — populates rows for every calendar in `trading_calendars` from the earliest seeded holiday year through `current_year + TRADING_SESSIONS_EXTENSION_YEARS` (default 2 years forward). Idempotent via `ON CONFLICT (calendar_id, session_date) DO UPDATE`. Migration runner now supports a `python_fn` callable in addition to `sql` strings, so the population can call `populate_trading_sessions` directly rather than reimplementing weekend/holiday/timezone logic in SQL. (slice 144)
- **`mt data extend [--calendar X] [--strict]`** — operator command extending the `trading_sessions` horizon for one or all calendars. Idempotent (re-running a fully extended calendar reports `0 sessions inserted`). With `--strict`, exits non-zero (code 4) if any calendar's `MAX(session_date)` is within `TRADING_SESSIONS_HORIZON_WARN_DAYS` (default 90) of today — wire it to a CI / cron alert to catch horizon exhaustion before the daemon does. (slice 144)
- **`populate_trading_sessions(calendar_id, start_date, end_date, calendars_row, holidays_rows) -> list[dict]`** — pure function in `manta_trading.data.base.session_population` that generates the row set for a given range. Same algorithm as `TradingCalendar._build_trading_hours` (skip weekends, skip closed holidays, apply `early_close_time` / `late_open_time` overrides, convert to UTC) — both consumers (migration 026 / `mt data extend` / `_build_trading_hours` RTH path) call this single implementation. (slice 144)
- **`OutOfHorizonError`** — raised by `TradingCalendar.is_trading_day` and `get_trading_hours(date, RTH)` when the requested date is past the populated horizon. Carries `calendar_id`, `date`, and `horizon_end`; the message names the maintenance command (`mt data extend`). Fail-loud rather than silent fallback to inline computation. (slice 144)
- **`TRADING_SESSIONS_EXTENSION_YEARS`** (default 2) and **`TRADING_SESSIONS_HORIZON_WARN_DAYS`** (default 90) — new constants in `manta_trading.constants`. (slice 144)
- **`daily_ohlcv` hypertable** (migration `023_daily_ohlcv`) — TimescaleDB hypertable mirroring `minute_ohlcv`'s column shape (OHLCV + `adj_*`, `k_factor`, `adjusted_at`, `created_at`), `chunk_time_interval = '7 days'`, unique index on `(symbol, time)` plus covering indexes for symbol-range and time-range scans. Prerequisite for slice 144's bulk daily-history backfill. After migration `024_data_status_view_refresh`, the `data_status` view automatically picks up both the daily and minute branches. (slice 143)
- **`compute_snapshot_id(splits, dividends) -> str`** — stable SHA256 hex digest over canonicalized split/dividend corporate-action identity `(ex_date, ratio_to, ratio_from)` / `(ex_date, amount)`. Cross-process deterministic; `fetched_at` intentionally excluded (the ingest path bumps it on every upsert regardless of CA change). Used by slice 144's daemon to detect when adjustments are stale without spurious recomputes. (slice 143)
- **`CaSnapshot` dataclass** — frozen bundle of `(symbol, splits, dividends, prev_closes, snapshot_id)` returned by `current_ca_snapshot`. `frozen=True` prevents field reassignment; `dict` field makes instances non-hashable by design (no caller uses `CaSnapshot` as a dict key). (slice 143)
- **`current_ca_snapshot(symbol, *, settings) -> CaSnapshot`** — loads splits, dividends, and per-dividend `prev_close` from the daily DB, computes `snapshot_id` at construction time, returns a ready-to-use `CaSnapshot`. Drop-in replacement for the old `load_adjustment_context`. (slice 143)

### Changed
- **`data_status` view** (migration `028_data_status_view_target_end_ts`) — `target_end_ts` now projects from a real `exchange_completed_close` CTE (`MAX(session_close_utc) WHERE session_close_utc + LATE_BAR_GRACE_PERIOD < NOW()` per calendar), replacing the slice-142 `NULL::TIMESTAMPTZ` stub. `LEFT JOIN` on `instruments.trading_calendar_id` so symbols on a calendar with no rows in `trading_sessions` still appear with `target_end_ts = NULL`. Migration 028 branches on `to_regclass('trading_sessions')` so it is safe to apply on a DB where 025/026 didn't land for any reason. (slice 144)
- **`TradingCalendar.is_trading_day(date)`** — now reads `EXISTS(SELECT 1 FROM trading_sessions WHERE calendar_id=? AND session_date=?)` instead of querying `trading_holidays` for `market_status='closed'`. Weekend dates resolve to false via the same EXISTS query (they are absent from `trading_sessions`). Per-instance dict cache preserved. Raises `OutOfHorizonError` for dates past the populated horizon. (slice 144)
- **`TradingCalendar.get_trading_hours(date, RTH)`** — RTH path now reads `session_open_utc`/`session_close_utc` directly from `trading_sessions` and returns a `TradingHours` with timezone-converted local times. ETH / ALL paths unchanged (still derive from calendar metadata + `trading_holidays` overrides — extended hours are not stored in `trading_sessions`). Raises `OutOfHorizonError` for dates past the populated horizon. (slice 144)
- **`compute_k_factor`** — renamed from `k_factor`; accepts either the original positional form `(symbol, target_date, splits, dividends, prev_closes)` or the new `ca_snapshot=` keyword form. All in-tree call sites (minute writer, verify, verify_eod, orchestrator) migrated to `ca_snapshot=`. (slice 143)
- **`data_status` view** (migration `024_data_status_view_refresh`) — re-executes the same branching `DO $$` block as migration 021; on DBs that ran 021 before 023 applied, flips the `bars_summary` CTE to include both `daily_ohlcv` and `minute_ohlcv`. On fresh DBs the re-execution is a safe no-op. (slice 143)

### Removed
- **`k_factor`, `AdjustmentContext`, `load_adjustment_context` deprecated aliases** — removed from `manta_trading.data.adjustment` and its `__init__`. Use `compute_k_factor`, `CaSnapshot`, and `current_ca_snapshot` (the canonical names from slice 143) instead. (slice 144)

---

- **`mt data migrate-cold-start` — schema migration + cold-start command** — single irreversible operation that applies migrations 018-022 (introducing the slimmed `acquisition_state`, the `data_gaps` table, and the `data_status` view) and TRUNCATEs the AV-era bar tables (`minute_ohlcv`, `daily_ohlcv`, `acquisition_state`) in one transaction. Pre-flight verifies slice 141 has run (migrations 015/016/017 present, every `instruments` row has `eodhd_type`, `instruments` count in `[30k, 80k]`, `instruments.active` is gone) and probes EODHD `/eod` for liveness. Operator-friendly gates: 5-second wait + `truncate` confirmation prompt (skipped under `--yes`), `--dry-run` for pre-flight only, `--skip-probe` to bypass EODHD liveness, `--json` for machine-readable output, `-v` for verbose logging. Exit codes: 0 success, 1 pre-flight failed, 2 operator declined, 3 migration/TRUNCATE failed (transaction rolled back). (slice 142)
- **`data_gaps` table** (migration `018_data_gaps`) — `(symbol, granularity, gap_start, gap_end, fetch_status, last_attempt_ts, attempt_count)` with PK on the first four columns and CHECK constraints on `fetch_status` (derived from the new `FetchStatus` StrEnum: `UNKNOWN`, `PROVIDER_HOLE`, `FAILED_RETRYABLE`, `RETRY_EXHAUSTED`), `granularity IN ('daily','minute')`, `gap_end >= gap_start`, `attempt_count >= 0`. Indexes on `(symbol, granularity)` and `fetch_status`. Writers land in slice 144. (slice 142)
- **`data_status` view** (migration `021_data_status_view`) — per-(symbol, granularity) health summary joining `instruments`, `trading_calendar`, bar tables, `data_gaps`, and `acquisition_state`. CASE expression yields `OK`/`STALE`/`GAPS`/`FAILED` from `last_attempt_ts` staleness, `gap_count`, and `BOOL_OR(fetch_status = 'RETRY_EXHAUSTED')`. `LEFT JOIN exchange_completed_close` so unknown-calendar symbols surface as STALE rather than disappear. Stale thresholds rendered from `DAILY_STALENESS_THRESHOLD` (2 days) and `MINUTE_STALENESS_THRESHOLD` (1 day) at migration build time. (slice 142)
- **`manta_trading.constants` module** — single source of truth for `ADJUSTMENT_DRIFT_EPSILON`, `MAX_RETRY_COUNT`, `DAILY_STALENESS_THRESHOLD`, `MINUTE_STALENESS_THRESHOLD`, `DAILY_HISTORY_MONTHS` (None = unbounded), `MINUTE_HISTORY_MONTHS` (24), `LATE_BAR_GRACE_PERIOD` (30 min), `MAX_GAP_STALENESS` (5 min). The freshness helpers and migration view DDL now consume these constants instead of repeating the literals. (slice 142)
- **`LastAttemptOutcome` StrEnum** — `success`, `partial`, `empty`, `transient_failure`. Replaces the legacy `AcquisitionStatus` field on `acquisition_state` rows. CHECK constraint on the new column derived from the enum (migration `022`). (slice 142)
- **`FetchStatus` StrEnum** + **`DataGap` read DTO** — typed read access to the new `data_gaps` table; writers are deferred to slice 144. (slice 142)

### Changed
- **`acquisition_state` table — slimmed shape (migration `019_slim_acquisition_state`)** — drops `last_success_ts`, `retry_count`, `error_message`, `run_id`, `status`; adds `last_attempt_outcome` and `last_adjusted_ca_snapshot_id`. The watermark for "what bars do we have?" now comes from the bar tables themselves; the state row records only the outcome of the last attempt. The orchestrator core, daily/minute orchestrators, the daemon work-queue logic (both daily and minute), and `mt data state` / `mt data daily status` / `mt data minute status` all updated to read the new shape. (slice 142)
- **`AcquisitionResult.final_status`** now uses a new `RunStatus` enum (`OK`/`FAILED`) defined in `data/acquisition/orchestrator.py` instead of the dropped `AcquisitionStatus`. (slice 142)
- **Daemon work-queue retry policy** — the old `retry_count`-driven exponential backoff is replaced by a flat 30-minute time-since-last-attempt window keyed on `last_attempt_outcome == TRANSIENT_FAILURE`. Slice 144 will replace this with `data_gaps.attempt_count`-driven backoff. The `max_retries` parameter is retained as a no-op for backward-compatible callers. (slice 142)

### Removed
- **`mt data minute coverage` command** — its `coverage_gaps` table is dropped by migration `020`. Empirical gap detection moves to slice 144's daemon-driven `data_gaps` workflow; per-symbol gap inspection becomes part of slice 145's `mt data status --symbol X`. (slice 142)
- **`coverage_gaps` table** (migration `020_drop_coverage_gaps`) — including the NVDA inaugural seed row from migration `014`. Slice 144's first NVDA fetch over the 2024-06-07 → 2024-07-25 window will re-derive the row as a `PROVIDER_HOLE`. (slice 142)
- **`src/manta_trading/data/coverage/` package** — `CoverageGapStatus`, `CoverageRow`, `scan_coverage`, `persist_coverage_gaps`, etc. The four `CoverageGapStatus` string values used by historic migrations 012 and 014 are inlined as module-level constants in `migrations/minute.py`. (slice 142)

### Added
- **`mt data instruments rebuild` — universe rebuild from EODHD bulk symbol-list** — populates the instruments table with ~57k US equities + USA indices in three EODHD calls (active US, delisted US, INDX). Idempotent upsert preserves AV-seeded venues (NASDAQ/NYSE/NYSE_ARCA/BATS/NYSE_MKT) and canonical_ids; new rows get a transient `venue='US'` until Finnhub `/stock/profile2` enrichment promotes them to the authoritative exchange. Adds lifecycle columns (`first_listing_date`, `first_data_date`, `delisted_date`, `eodhd_type`, `eodhd_exchange`, `delisted_at_eodhd`) via migration 015; tightens NOT NULL + CHECK in 016; drops the legacy `active` column in 017. The orchestrator runs migrations in two phases (015 before upsert; 016/017 after upsert + orphan delete) so `eodhd_type` is populated before the NOT NULL constraint applies. Orphans (DB rows absent from current EODHD payload) are deleted after a 5-second confirmation gate. `--dry-run`, `--skip-finnhub`, and `--json` flags supported. (slice 141)
- **EODHD daily-OHLCV provider** — `EODHDDailyProvider` implementing `IDailyDataProvider`, fetching from `/eod/{ticker}`. Replaces AlphaVantage as the production daily source after the AV account was cancelled (2026-04-27). Per-row `dividend_amount`/`split_coefficient` columns are written `0.0` (the authoritative values live in the splits/dividends tables — slice 127). 11K+ row history retrieved in one call. Same provider for minute and daily by default; project guidance is "same provider unless a strong reason to differ." (slice 128)
- **`DailyProviderName` StrEnum + `build_daily_provider(settings)`** — daily-provider seam at `data/acquisition/daily/providers/__init__.py`. Mirrors the slice-127 minute-provider seam. Selected via `MT_DAILY_PROVIDER` env var (default `eodhd`; `alphavantage` selectable but not the default). (slice 128)
- **`MT_DAILY_PROVIDER` setting** — default `"eodhd"`. Pydantic-validated against `DailyProviderName`; unknown values fail-fast at config load. (slice 128)
- **Daemon-owned corporate-action ingest** — `mt data daily daemon` (and `mt data daily update`) now ingests splits and dividends per symbol as part of each cycle (OHLCV → splits → dividends → checkpoint). Failures of either CA step are logged and emitted as `ca_ingest_failed` events but do **not** block the OHLCV checkpoint advance; CA staleness is recoverable on the next cycle. Per-step consecutive-failure counter escalates to ERROR-level logging at 3. Replaces the slice-127 manual `mt data adjustment ingest` workflow as the production path; the manual command remains for ad-hoc operator use. (slice 128)
- **`ICorporateActionsProvider` protocol seam** — `src/manta_trading/data/adjustment/providers/__init__.py` introduces the protocol, `CorporateActionsProviderName` StrEnum, and `build_corporate_actions_provider(settings)` helper. Mirrors the slice-127 minute-provider seam. `EODHDCorporateActionsProvider` (extracted from the slice-127 ingest module) is the first implementation; selected by `MT_CORPORATE_ACTIONS_PROVIDER=eodhd` (default). Adding a future Polygon/AlphaVantage CA provider is a 3-line dispatch change. (slice 128)
- **Provider-error classification** — `ProviderTransientError` and `ProviderPermanentError` added to `manta_trading.providers.errors`. The shared HTTP retry helper at `data/adjustment/providers/_http.py` classifies failures and applies exponential backoff (1s/2s/4s, capped 60s, max 3 retries) for transient cases; honors `Retry-After` on 429. Used by both `EODHDCorporateActionsProvider` and the Stage B verifier. (slice 128)
- **`mt data minute coverage --symbol|--all --from --to [--threshold N] [--json] [--persist]`** — per-day coverage scan against the trading calendar. For each `(symbol, trading_date)` in scope compares stored bar count on `minute_ohlcv` against the calendar's expected count (early-close aware via `TradingCalendar.get_expected_bar_count`). Default threshold = 80% of expected; `--threshold` overrides. With `--persist` (always with `--all`) replaces gap-range entries in `coverage_gaps` for the scanned (symbol, source, date-range) using DELETE-then-INSERT — handles gap shrink, split, and merge correctly. Exit 0 if all-present, 1 if any gap or partial. Provider-agnostic (operates on stored data only). (slice 128)
- **`coverage_gaps` table** on the TimescaleDB host (migration `012_coverage_gaps`) — schema `(symbol, gap_start, gap_end, source, detected_at, resolution_status, notes)` with PK `(symbol, gap_start, source)` and CHECK constraint enumerating valid `resolution_status` values from the `CoverageGapStatus` StrEnum. Indexes on `symbol` and `resolution_status`. (slice 128)
- **NVDA inaugural `coverage_gaps` row** (migration `014_nvda_inaugural_gap`) — documents the EODHD-acknowledged 2024-06-07 → 2024-07-25 gap (`provider_confirmed_unfillable`). Idempotent via `ON CONFLICT DO NOTHING`. (slice 128)
- **`mt data adjustment verify-against-eodhd-eod --symbol --from --to [--tolerance F] [--json]`** — Stage B verifier. Fetches EODHD `/eod/{symbol}` once for the range, computes `published_k = adjusted_close / close` per day, compares against the stored `k_factor` from `minute_ohlcv`. Tolerance default 0.0001 absolute. Exit 0 = all pass, 1 = any FAIL, 2 = provider error. Quota cost: 1 EODHD call per invocation. Provider-coupled by design — recorded in the adjustment ADR. (slice 128)
- **`mt data minute backfill --universe NAME --since DATE [--max-symbols N] [--quota-fraction F]`** — universe-scale minute backfill. Resumes from `backfill_state.cursor_symbol`. Drives the steady-state minute-update path so `acquisition_state` watermarks advance (the regular minute daemon resumes cleanly afterward). Soft daily-quota guard (default 80% of `MT_EODHD_DAILY_LIMIT = 100K`); when the cap is hit, sleeps until the next UTC midnight and emits `quota_sleep` + `quota_window_advance` events. SIGINT/SIGTERM stops cleanly after the current symbol. **Operationally exclusive with the minute daemon** (Decision 18) — runbook stops the daemon before invoking. (slice 128)
- **`backfill_state` table** on the TimescaleDB host (migration `013_backfill_state`) — universe-iteration cursor and per-day quota window: `(universe PK, cursor_symbol, since_date, started_at, last_progress_at, daily_calls_used, daily_calls_window_start)`. (slice 128)
- **Backfill section on `mt data minute status`** — when one or more `backfill_state` rows exist, the status command renders a "Backfill:" section showing per-universe cursor, since_date, last_progress timestamp, and `quota=used/cap (pct%)`. JSON output gains a top-level `backfill` array; empty when no rows. (slice 128)
- **New event types** in `AcquisitionEventType`: `CA_INGEST_SPLITS`, `CA_INGEST_DIVIDENDS`, `CA_INGEST_FAILED`, `VERIFY_EOD`, `BACKFILL_SYMBOL`, `QUOTA_SLEEP`, `QUOTA_WINDOW_ADVANCE`. Flow through the existing `JsonlEventSink` (slice 121). (slice 128)
- **systemd unit templates** at `deploy/systemd/mt-daily-daemon.service.tmpl` and `mt-minute-daemon.service.tmpl` — `User=Group=${MANTA_TRADING_SERVICE_USER}` (envsubst-rendered at install), `EnvironmentFile=/etc/manta-trading.env`, `Restart=on-failure`, `StartLimitBurst=5/300s`, hardening flags (`NoNewPrivileges`, `ProtectSystem=full`, `ProtectHome`, `PrivateTmp`). (slice 128)
- **journald drop-in** at `deploy/systemd/journald-manta-trading.conf` — `SystemMaxUse=2G`, `SystemMaxFileSize=200M`. (slice 128)
- **Production runbook** at `project-documents/user/runbooks/production-deploy.md` — gated by Phase 0 (PM-confirmed minute-data backup, explicit timestamp recorded) and Phase 1 (≥24h test-environment dry-run evidence). Covers install, gated daily/minute service start, failure-recovery sanity check, 24h log-volume check, and optional gated backfill phase with the explicit `systemctl stop mt-minute-daemon` prerequisite. (slice 128)
- **`MT_EODHD_DAILY_LIMIT`** setting (default `100_000`) — drives the slice-128 backfill quota guard. (slice 128)
- **EODHD minute data provider** — replaces AlphaVantage as the source of historical 1-minute bars. Single 120-day chunk per fetch (76,000+ bars in ~1.3s on the paid tier), 22-year history depth. Plan ceilings: 1,000 req/min burst, 100,000 credits/day; intraday call costs 5 credits. Selected via `MT_MINUTE_PROVIDER=eodhd` (default) and `MT_EODHD_API_KEY`. (slice 127)
- **Split/dividend adjustment layer** — `minute_ohlcv` gains six new columns (`adj_open`, `adj_high`, `adj_low`, `adj_close` `NUMERIC(20,8)`; `k_factor` `NUMERIC(20,12)`; `adjusted_at TIMESTAMPTZ`) populated atomically with raw OHLCV in the same writer transaction. Adjusted prices are recomputable from the persisted corporate-actions ground truth, never trusted blindly from a provider. (slice 127)
- **Splits and dividends tables** on the daily DB (`splits`, `dividends`) with PK `(symbol, ex_date)` and provenance columns (`source`, `fetched_at`). Hold the corporate-action history that drives the k-factor formula. (slice 127)
- **`mt data adjustment ingest --symbol SYMBOL [--since DATE]`** — fetch and upsert splits and dividends for a symbol from EODHD. One API call to `/splits/{ticker}` plus one to `/div/{ticker}`. Idempotent: re-running upserts in place via `ON CONFLICT (symbol, ex_date) DO UPDATE`. (slice 127)
- **`mt data adjustment verify --symbol [--from] [--to] [--tolerance] [--json]`** — operator's confidence signal that the adjustment layer is internally consistent. Recomputes the expected k-factor from the current corporate-actions tables and compares to the stored `adj_close`; per-day rollup with PASS/FAIL status; non-zero exit code if any day exceeds tolerance. Default tolerance `0.0001` absolute price units. (slice 127)
- **`mt data minute update SYMBOL --from DATE --to DATE`** — ad-hoc backfill mode on the existing update command. Fetches the explicit window without touching `acquisition_state`, leaving the production resumable path unaffected. Useful for filling specific historical windows for tests, strategy backfill, or one-off catch-up. (slice 127)
- **`UNIQUE (symbol, time)` index on `minute_ohlcv`** — migration `011_minute_ohlcv_unique_symbol_time` deduplicates existing rows (latest `created_at` wins) and adds the unique index; the writer's COPY-into-staging-then-`INSERT...ON CONFLICT (symbol, time) DO NOTHING` path now silently skips duplicates rather than producing them. Brings the minute path in line with the daily path's long-standing dedup behavior. (slice 127)
- **`AdjustmentContext` + `load_adjustment_context`** — pure data structure bundling a symbol's splits, dividends, and prev_closes; the orchestrator pre-loads it once per symbol-update job and hands it to the writer. (slice 127)
- **`k_factor(symbol, target_date, splits, dividends, prev_closes)`** — pure deterministic Decimal function computing the cumulative price-adjustment multiplier; matches EODHD's published `adjusted_close / close` ratio to ~5e-9 in practice. (slice 127)
- **ADR `120-arch-adjustment-policy.md`** — durable record of the storage / ground-truth / k-factor / verification design decisions and alternatives considered. (slice 127)
- **`mt data migrate apply [--db minute|daily|all] [--json]`** — apply pending schema migrations to one or both databases. Default `--db all` runs both tracks; if one URL is unconfigured it is skipped with a warning; requesting a specific unconfigured track exits non-zero. Prints per-track applied IDs and a summary line. `--json` emits `{"tracks": {"minute": {"applied": [...]}, "daily": {"applied": [...]}}}`. (slice 150)
- **`mt data migrate status [--db minute|daily|all] [--json]`** — show applied and pending migrations per database track as a Rich table (`ID | Status | Description | Applied At`). `--json` includes `connected` flag per track so callers can distinguish a connection failure from an empty-but-reachable DB. (slice 150)
- **`mt data daily verify`** — verify the daily OHLCV database schema is accessible (previous behavior of `mt data daily migrate`; renamed for clarity). (slice 150)
- **Daily-DB migration track** — `MarketDB` now participates in the unified migration framework with a 2-entry daily track (`001_schema_migrations` + `002_reconcile_existing_schema`). Running `mt data migrate apply --db daily` once brings an existing daily DB under managed migration tracking without touching any data. (slice 150)
- **`src/manta_trading/market/schema/runner.py`** — standalone `apply_migrations(pool, migrations)` and `list_migration_state(pool, migrations)` functions. Both DB classes now delegate to this shared runner rather than duplicating logic. (slice 150)
- **`src/manta_trading/market/schema/migrations/`** package — minute track promoted to `minute.py` (`MINUTE_MIGRATIONS`), daily track added as `daily.py` (`DAILY_MIGRATIONS`), `__init__.py` exposes `TRACKS` dict plus backward-compat `MIGRATIONS` alias. `README.md` states the single-source-of-truth rule. (slice 150)

### Changed
- **AlphaVantage no longer the daily provider in production.** `_create_daily_orchestrator` now dispatches via `build_daily_provider(settings)`. `_validate_credentials` validates the EODHD key when the daily provider is EODHD (the default), the AV key when it's AlphaVantage. `MT_ALPHAVANTAGE_API_KEY` becomes optional. `acquisition_state` rows for the daily granularity are now keyed by `provider="eodhd"`; existing AV-keyed rows from prior installs are orphaned (harmless — operator may run a one-line SQL UPDATE if reuse is desired). The runbook env-file template drops the AV key. (slice 128)
- **`mt data minute coverage` retired the slice-101 fleet-summary shape.** The command now requires `--from`/`--to` and produces per-day classification + `coverage_gaps` persistence. The previous read-only fleet/per-symbol inventory (with the >3-day calendar-gap heuristic and TimescaleDB compression info) is removed; if the inventory or compression view is wanted back, ship as a distinct command (`mt data minute compression` is reserved). (slice 128)
- **`TradingCalendar` schema-column mismatch fixed.** The class queried `calendar_name`/`market_open_time`/`market_close_time` against a schema that uses `exchange_name`/`market_open`/`market_close`. The select now aliases the actual columns to the historical attribute names so existing callers are unchanged. Surfaced because slice 128 is the first consumer that calls `is_trading_day()` against a real DB. (slice 128)
- **Adjustment ADR** (`120-arch-adjustment-policy.md`) updated with three new sections: provider compatibility contract (which capabilities a provider stack must supply), outlier-handling Non-Goal (no smoothing/ffill/Z-score deletion at storage time, ever), and Stage B coupling rationale (the verifier is named after its source by design). (slice 128)
- **Initiative 140 architecture doc** (`140-arch.data-quality-operations.md`) gains a "Slice 128 handoff" section enumerating the operational baseline 140 inherits (coverage scanner, Stage B verifier, event types) and the analytical extensions explicitly out of scope for slice 128. (slice 128)
- **Slice 126 marked `superseded` by 128.** The systemd template and runbook structure are reused; the rest is rewritten for the post-127 EODHD reality. (slice 128)
- **`IMinuteDataProvider` protocol** — gains `max_days_per_request: int` so each provider declares its own window. The orchestrator's chunk-range computation reads this and emits per-provider chunks (EODHD: 120 days, AV: 30 days). Replaces the calendar-month-only `_compute_month_ranges`. (slice 127)
- **Minute writer transaction shape** — was a single bare `COPY` into `minute_ohlcv`; now COPYs into a per-connection TEMP staging table (carrying both raw and adjusted columns) and INSERTs into the live hypertable with `ON CONFLICT (symbol, time) DO NOTHING`. Single transaction; raw + adjusted writes are atomic. (slice 127)
- **Third-party logger levels** — `httpx` and `httpcore` loggers are pinned to WARNING in `setup_logging` so their default URL-emitting INFO output cannot leak `api_token=…` query parameters. Affects every httpx caller in the project. (slice 127)
- **`mt data daily migrate`** — repurposed from a no-op `verifyDatabase()` wrapper to a real migration runner. Now calls `MarketDB.apply_schema_migrations()` (same as `mt data migrate apply --db daily`). Use `mt data daily verify` for the old schema-check behavior. (slice 150)
- **`mt data migrate`** is now a sub-app with `apply` and `status` subcommands. The old `mt data migrate` (which ran only the minute track) is replaced by `mt data migrate apply` (defaults to `--db all`). (slice 150)

### Fixed
- **EODHD null-volume bars no longer crash the minute fetch** — EODHD emits `volume: null` on indicative pre-market bars (windows where no trades occurred but a quote-update / imbalance produced a synthesized OHLC observation). The provider now coerces `null → 0` and logs the count at INFO so the rate is observable. Volume = 0 is semantically accurate; strategy backtests that need executable bars should filter `volume > 0`. (slice 127)

### Removed
- **`instruments.active` column** — replaced by the lifecycle pair `delisted_at_eodhd = FALSE AND delisted_date IS NULL`. `Instrument.active` removed from the dataclass; query predicates and the `mt data instruments list` "Active" column updated to "Listed" derived from the new boolean. Migration 017 drops the column after consumer code is updated. (slice 141)
- **`MinuteCoverageAnalyzer` and `src/manta_trading/market/timescale_minute_coverage.py`** — slice-101 module deleted along with the old `mt data minute coverage` shape. Superseded by `data/coverage/scanner.py` which is calendar-aware, threshold-configurable, and persists to `coverage_gaps`. The deleted unit-test file is replaced by `test/unit/test_coverage_scanner.py` and `test/integration/test_coverage_persistence.py`. The `TimescaleMinuteDataDB.get_fleet_summary`/`detect_gaps`/`get_daily_bar_counts` methods remain (used only by tests) and are candidates for cleanup in a future slice. (slice 128)
- **AlphaVantage minute provider unwired from runtime** — `mt data minute update` and the minute daemon now dispatch through `build_minute_provider` to EODHD. The `AlphaVantageMinuteProvider` file is preserved on disk as 'dormant' (not deleted) per implementer choice; AV-minute unit tests still pass standalone. `MT_ALPHAVANTAGE_API_KEY` remains required — the daily AV provider continues to ship and is unrelated. (slice 127)
- **`database/migrations/*.sql`** and **`sql/01_setup_database.sql`** / **`sql/02_setup_verification.sql`** — orphaned SQL files from archived Slice 750 work, not referenced by any runner or tracked in any DB. Git history preserves them. (slice 150)

### Added
- **`mt data minute daemon [--poll-interval N] [--max-retries N] [--requests-per-minute N]`** — long-running foreground daemon that continuously cycles through active instruments, keeping minute OHLCV data current. Supports graceful SIGTERM/SIGINT shutdown, exponential backoff for failed symbols, interruptible sleep when caught up. `UNFILLABLE` symbols (AV 24-month cutoff) are permanently excluded from the work queue and never retried. `--requests-per-minute` caps the AV rate below 30 so operators can run the daily and minute daemons concurrently with headroom. (slice 125)
- **`mt data minute status [--verbose] [--json]`** — reports minute daemon health (alive/dead, last heartbeat, cycle count, current symbol) and per-symbol freshness (total/fresh/stale/failed/unfillable counts, work-queue size, stalest symbols, failed symbols). Supports `--verbose` (per-symbol table with watermark column) and `--json`. (slice 125)
- **`InstrumentRegistrySymbolSource`** (internal) — adapter that wraps `InstrumentRegistry.list_instruments(active_only=True)` to implement the `SymbolSource` protocol. Ensures preferred shares and test artifacts absent from the instrument registry do not appear in the minute work queue and burn AV API quota. (slice 125)
- **`MINUTE_DAEMON_ID`** constant — added to `daemon/types.py` alongside `DAILY_DAEMON_ID`. Both daemons coexist in the shared `daemon_heartbeat` table via distinct primary keys. (slice 125)
- **`mt data minute update SYMBOL [--months N]`** — fetch historical minute OHLCV data for a single symbol with per-month checkpointing. A crash after month 12 of 24 resumes at month 13 on the next invocation (uses the `acquisition_state` table with `granularity=minute`). `--months N` caps the fetch to the N most recent months for quick refreshes. (slice 124)
- **`mt data minute update-all [--months N] [--skip-recent/--no-skip-recent]`** — batch minute acquisition across all tracked symbols. Fail-fast semantics: the first failing symbol stops the batch so state rows accurately reflect a partial run; the next invocation skips freshly-OK symbols and retries failures. (slice 124)
- **`MinuteAcquisitionOrchestrator`** (internal) — composes the fixed `AlphaVantageMinuteProvider` + `TimescaleMinuteWriter` + slice 121's `run_acquisition_unit` with a per-month `ChunkProvider` adapter. Yields one checkpoint per calendar month. Foundation for the minute acquisition daemon (slice 125). (slice 124)
- **`mt data daily daemon`** — long-running foreground daemon that continuously cycles through the equity symbol universe, keeping daily OHLCV data current. Supports graceful SIGTERM/SIGINT shutdown (finishes current symbol, writes `STOPPED` heartbeat, exits 0), exponential backoff for failed symbols (`min(2^retry_count, 60)` minutes, excluded after `max_retries`), and interruptible sleep when caught up. (slice 123)
- **`mt data daily status`** — reports daemon health (alive/dead, last heartbeat, cycle count, current symbol) and per-symbol freshness (total/fresh/stale/failed counts, stalest symbols, failed symbols with error context). Supports `--verbose` (per-symbol table) and `--json`. (slice 123)
- **Daemon heartbeat table** — `daemon_heartbeat` migration (780) tracks daemon liveness without IPC; the CLI reads this row to determine alive/dead status. (slice 123)

### Removed
- **`marketservice.py`** — dead code removed. `daily_symbols` now calls `AlphavantageAPI.getSymbolListing()` directly; `newsagent.py` calls `MarketDB.readDailyOHLCVAdjusted()` directly; `bt.py` calls `MarketDB` directly. (slice 123)

- **Resumable daily acquisition** — `mt data daily update`, `update-all`, and `update-file` now resume correctly after a failure. If a run is interrupted, the next invocation skips symbols that already succeeded and retries only those that failed or were never reached. (slice 122)
- **`mt data state`** — new command to inspect acquisition state for all tracked symbols. Supports `--symbol`, `--granularity`, `--provider`, `--status`, and `--json` filters. Prints a clear message when no state has been recorded yet. (slice 121)
- **Acquisition state tracking** — the system now records per-symbol acquisition progress (last successful fetch, last attempt, error context, retry count) to a `acquisition_state` table on the TimescaleDB host. This is the foundation for resumable data acquisition in Initiative 120. (slice 121)
- **Tick event schema** — `tick_events` table ready to receive raw trade and quote ticks on a dedicated TimescaleDB instance (`MT_TICK_DB_URL`). Application-level ingestion comes in a later slice. (slice 105)
- **`mt data calendars list`** — list all registered trading calendars. (slice 104)
- **`mt data calendars holidays --calendar NYSE [--year 2026]`** — show holidays for a trading calendar with market status (full close / early close / late open). (slice 104)
- **`mt data instruments list`** — list instruments in the registry with optional `--venue`, `--asset-class`, `--inactive` filters. (slice 103)
- **`mt data instruments seed`** — populate the instrument registry from the MarketDB symbol list (`--dry-run` to preview). (slice 103)
- **`mt data migrate`** — apply pending schema migrations to TimescaleDB. (slice 102)
- **`mt data minute coverage [--symbol X]`** — show minute OHLCV data coverage fleet-wide or for a single symbol, including gap detection. (slice 101)
- **`mt data minute metrics`** — show TimescaleDB health: chunk count, size, compression ratio. (slice 101)
- **`mt data daily coverage`** — show daily OHLCV data coverage summary across all tracked symbols. (slice 101)
- **`mt data daily update/update-all/update-file/symbols/migrate`** — daily data acquisition commands. (slice 903)
- **`mt provider list/status/test`** — inspect configured providers and test connectivity. (slice 902)
- **`mt status`** — system health check: provider auth validity, DB connectivity. (slice 902)
- **`mt config list/get/set/path`** — manage persistent configuration (project/user/default precedence). (slice 900)

### Fixed
- **`AlphaVantageMinuteProvider._fetch_month`** — now sends the `month=YYYY-MM` and `extended_hours=true` query parameters to the API. Previously these were computed but never included in the request, so every call returned the same most-recent trailing data regardless of which month was requested. This is what unlocks true month-based pagination for minute data. (slice 124)
- **`RateLimiter.__aenter__`** — releases its internal lock before `asyncio.sleep`, so a second coroutine entering the rate limiter can independently check capacity and wait on the rate limit rather than blocking on the lock for the full sleep duration of the first. Required for concurrent coroutine fan-out (slice 125's minute daemon). (slice 124)
- **`InstrumentRegistry.get_instrument(symbol)`** — added; aliases `get_by_symbol`. `DataProcessor.classify_sessions` relied on this method but it had never been implemented, causing any caller of `DataProcessor.process()` to crash. (slice 124)
- **`AlphaVantageMinuteProvider.convert_to_standard_format`** — timestamps are now localized from US/Eastern (AlphaVantage's returned timezone) to UTC. Previously returned tz-naive timestamps that crashed downstream session classification. (slice 124)
- **`DataProcessor.classify_sessions`** — now skips gracefully when `_calendar` or `_registry` is None (logs at DEBUG, returns DataFrame unchanged). The `session_type` column is not persisted by `write_minute_data_bulk` anyway, so skipping is lossless; classification can be derived later when a `TradingCalendar` is wired. (slice 124)
- `mt data daily update-all` now correctly reads the least-recently-updated symbol list from the database. A pre-existing query bug caused it to fail silently when first exercised by this slice. (slice 122)
- `mt data minute coverage` previously crashed due to a broken async implementation; replaced with a working sync analyzer. (slice 101)
- `mt data daily update` error output was missing the `json_mode` parameter, causing a crash when `MT_MARKET_DB_URL` was unset. (slice 101)

### Removed
- `psycopg2`, `sqlalchemy`, `loguru`, `aiohttp` dependencies — replaced by psycopg3, psycopg_pool, stdlib logging, and httpx respectively. (slices 100, 901, 903)
- Deprecated CLI entry points (`market/ohlc.py`, `market/ohlcoptions.py`, `news/newsoptions.py`) and ~2,600 lines of deprecated minute data code. (slice 903)
