---
docType: tasks
slice: minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard
project: trading-data
lld: user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md
parent: user/architecture/140-slices.data-quality-operations.md
dependencies: []
interfaces:
- 179
- 180
projectState: Release 0.31.0 is in production. Production holds no equity minute bars
  since 2026-12-15 and the minute timers are off. The backup of 2026-12-13, from before
  that deletion, runs read-only on port 5499 of this host. Nothing compares minute
  volume with daily volume yet.
dateCreated: 20261223
dateUpdated: 20261224
status: complete
turns: 38
promptTokens: 2251084
cachedTokens: 2006472
cacheWriteTokens: 244586
completionTokens: 46122
durationSeconds: 518.7
costUsd: 3.281055
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 3.2810553999999996
    completionTokens: 46122
---

# Tasks: Minute Volume Reconciliation

## Context Summary

- Working on slice 178 ([issue #93](https://github.com/manta-digital/trading-data/issues/93)). It delivers:
  - a `minute volume vs daily` row in `mt data health`;
  - `mt data minute-volume --from D [--to D]`, the same rule on any session or range;
  - `mt data minute-scorecard --source stored|alpaca`, a close look at five symbols on three sessions;
  - a read-only Alpaca trades client, two settings, fixtures and the script that cuts them.
- The design (`lld` above) is the contract: decisions D1 to D8, the Component Structure table, the example output under API Contracts, and the Test Cases. Implement them; this file does not repeat them in full.
- No migration, no database write, no new package, no HTTP route. Effort: 2/5. One slice branch, `178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard`, created from the target before Task 0 under the Git Rules (not a task).
- After implementation (Phase 7, not tasks here): code review, release, and walkthrough step 5 through `mt-run`.
- Next planned slice: 179, the restore of the deleted minute history.

**Conventions**

- Run pytest with `MT_TIMESCALE_TEST_URL` exported from `.env`, quotes stripped, and no other `MT_TIMESCALE_*` variable exported. No test reads a provider, the restored backup or the production URL.
- `RESTORE` below is `postgresql://postgres@/trading?host=/data/restore-20261213/conf/sock&port=5499`. If it does not answer, start it with `pg_ctl` and `/data/restore-20261213/conf/postgresql.conf`, as the design's Prerequisites say.
- Volumes are integers and the split factor is a `Decimal`. Keep ratios and thresholds in `Decimal`, so a ratio of exactly 0.95 or 1.05 is judged exactly.
- Every threshold, symbol list and session list lives in `constants.py` with a docstring saying where the number comes from, and is pinned in `test/unit/test_constants.py` like its neighbours. Add each in the task that first uses it.
- Print command output with `typer.echo`, not `print_result`: Rich wraps long lines at the terminal width, and these commands print line by line as they go.
- Run `uv run --extra dev mypy` on touched source files; no new errors. `cli/commands/data.py` has 14 on `main`.
- New files are fully formatted. `cli/commands/data.py` and `data/historical_minute/data_structures.py` are not `ruff format` clean on `main`: edit them by hand and do not run the formatter on them. Check `git diff` for unrelated changes before each commit.
- Existing tests: a mechanical update (a changed signature, a moved name, a pinned set, count or text, a new read that needs a stub) is made in the task that causes it. A test changes what it asserts only where a named design decision reverses it; note each such test under the task. Tests named below are the known ones, not a complete list.

## Tasks

### Task 0: Baseline (effort 1)

- [x] **Record the state of the touched area before any change**
  - [x] Run `test/unit/` and the integration files `test_health_coverage_parity.py`, `test_health_value_parity.py` and `test_cagg_repair_target_next.py`.
  - [x] Run `uv run mt data health` from this checkout (it reads production and records nothing). Save the output outside the repo for Task 15.
  - [x] Write the counts, failing test names and the health verdict line as a note under this task. A failure here is pre-existing.

Baseline, 2026-12-24 18:50 UTC, before any change:

- `test/unit/`: 6,253 passed, 5 skipped, 2 failed, 5 errors. The two failures (`test_cutover_267.py::TestVerifyMigrateTarget::test_same_database_passes_and_names_it` and `::test_missing_key_refuses`) came from an exported `MT_TIMESCALE_MAINTENANCE_URL`; both pass with only `MT_TIMESCALE_TEST_URL` exported. The errors are the known `tuple concurrently deleted/updated` race in fixture setup. It hit `test_state.py` (2), `test_equity_universe.py` (1) and `test_tracking.py` (2) here, and other tests of the first two files on a rerun.
- The three integration files: 10 passed.
- `mt data health`: `UNHEALTHY: 10 of 25 checks failing`. Failing: minute data, the four minute rollups, minute_coverage, minute session mass, off-tape share, value parity (all from the parked minutes) and backup (`MT_BACKUP_ROOTS` is not set in this checkout).

### Task 1: Alpaca settings (effort 1)

- [x] **Add `alpaca_api_key` and `alpaca_api_secret` to `Settings`** (`config/__init__.py`), both `str | None = None`, beside the other provider credentials
  - [x] `.env_sample` gains `MT_ALPACA_API_KEY` and `MT_ALPACA_API_SECRET`, commented out, under Optional, saying that the free plan is enough and what reads them.
  - [x] The README's environment table gains both variables.
  - [x] Do not add Alpaca to the provider registry (`providers/profiles.py`): design D7 rejects it.
- [x] **Tests** in `test/unit/test_settings.py`: both default to `None`, and both are read from their environment variables.

**Commit**: `feat: add Alpaca credentials to the settings`

### Task 2: Fixture script and fixtures (effort 2)

- [x] **Write `scripts/cut_minute_volume_fixtures.py`**, following `scripts/cut_off_tape_fixtures.py`, with required arguments `--db-url` and `--eodhd-dir`
  - [x] It opens the database read-only and uses its own SQL, so the fixtures do not depend on the code they test. It may call `compute_k_factor`.
  - [x] It checks that both Alpaca settings and the EODHD directory are present before it writes anything, and exits non-zero naming what is missing.
  - [x] It raises when a symbol, session or page set comes back empty.
  - [x] A rerun overwrites every file. It removes its own earlier Alpaca page files first, so a rerun with fewer pages leaves no old page behind. This also repairs a run killed partway.
- [x] **Market files**: `market_<session>.csv` with columns `symbol, minute_volume, daily_volume, splits`, ordered by symbol
  - [x] Faulty sessions 2020-06-01, 2026-12-01 and 2026-12-08, from the backup, over the span in D1. The script computes the span itself from the NYSE rows of `trading_sessions`: the ET calendar day before 2026-12-07, otherwise the previous session's `extended_close_utc` to the session's own. `minute_volume` is empty when the symbol has no minute bars.
  - [x] Rows: every symbol that has a row in `instruments` with an `eodhd_type` other than `EodhdType.INDEX`, and an as-traded daily volume of at least 1,000,000 shares. A daily bar whose symbol has no `instruments` row is left out; the design's counts leave out 30 such symbols on 2020-06-01.
  - [x] `splits` holds the splits with `ex_date` after the session, as `ex_date:ratio_to/ratio_from` joined by `;`, empty when there are none.
  - [x] Revisions-only session 2026-12-04: `daily_volume` is the backup's stored volume. `minute_volume` is the volume for that date in `<eodhd-dir>/<symbol>.json.gz`, and is empty when the backup has no minute bars for the symbol or the file has no such date. A missing or unreadable file raises; every symbol in this fixture has one. `splits` is always empty and the liquidity test uses the stored volume, because both numbers are daily volumes and neither is converted.
- [x] **Scorecard files, stored**: `bars_<symbol>_<session>.csv` with columns `time, open, volume` (UTC), for `JPM` and `IWM` on 2026-12-01, 2026-11-27 and 2026-12-08, over the span in D1.
- [x] **Scorecard files, Alpaca**: `alpaca_TC_2026-12-08_page<n>.json`, the unmodified response bodies for `TC` over the span of 2026-12-08, with `limit=100` and `feed=sip`
  - [x] The script fetches them itself with plain `httpx`, not with the client of Task 13, which these files test: `GET` on the trades endpoint in D7 with the headers `APCA-API-KEY-ID` and `APCA-API-SECRET-KEY`, `raise_for_status()` on every response, one request at a time, passing `next_page_token` back as `page_token` until it is null.
  - `TC` was checked on 2026-12-23: 166 trades, 45 of them overnight, two with condition `M` and two with `Q`, so a limit of 100 gives two pages.
- [x] **Run the script** with `--db-url "$RESTORE" --eodhd-dir /data/eodhd-final-pull/eod` and write `test/fixtures/minute_volume/README.md` (with front matter, like the one in `off_tape/`): the command, each file's source and columns, and that 2026-12-04 is constructed.
- [x] **Write `test/minute_volume_support.py`**, a loader both test tiers import: it reads a market file into plain rows with parsed splits, and a bars file into rows
- [x] **Success criteria**
  - [x] A second run leaves `git status` unchanged.
  - [x] Counting ratios outside 0.95 to 1.05 in the files by hand (a one-off script, not committed) gives:

| Session | With bars | Above | Below | No bars |
|---|---|---|---|---|
| 2020-06-01 | 1,169 | 21 | 636 | 611 |
| 2026-12-01 | 2,505 | 1,842 | 56 | 40 |
| 2026-12-04 | 2,247 | 152 | 29 | 36 |
| 2026-12-08 | 2,277 | 49 | 2,122 | 41 |

  - [x] No credential appears in any fixture file.

These counts were reproduced from the backup and the EODHD copy on 2026-12-23 with the rules above. A different count means the script is wrong.

**Commit**: `test: add minute volume fixtures and the script that cuts them`

### Task 3: `SessionWindow` and its reader (effort 2)

- [x] **Create `src/manta_trading/data/quality/minute_volume.py`** with `SessionWindow`
  - [x] Frozen dataclass: the session date, the span's start and end, the session close, and the extended open and close. The span is half-open: a bar at the end belongs to the next session.
  - [x] A pure constructor function applies the D1 span rule from the session's own bounds and the previous session's extended close: the ET calendar day (`et_day_start`) before `OVERNIGHT_VOLUME_FIRST_SESSION`, otherwise previous extended close to own extended close.
  - [x] It raises `SessionWindowError` naming the session when a bound it needs is missing.
  - [x] Add `OVERNIGHT_VOLUME_FIRST_SESSION` (2026-12-07) to `constants.py`.
- [x] **Reader** `read_session_windows(conn, first, last)`: the windows of every session of `HEALTH_MINUTE_SESSION_CALENDAR` dated `first` through `last`, oldest first
  - [x] The previous session is the one before it in `trading_sessions`, also when that one lies before `first`.
  - [x] An empty list when the range holds no session.
- [x] Nothing in this module imports from `cli/`.

### Task 4: `SessionWindow` tests (effort 1)

- [x] **Unit tests** in `test/unit/data/quality/test_minute_volume.py`
  - [x] 2026-12-04: the ET calendar day; a 20:00 ET bar is inside it.
  - [x] 2026-12-07: the span starts at Friday's extended close.
  - [x] Monday 2026-12-14: Sunday evening is inside the span.
  - [x] The session after an early close: the span of Monday 2027-11-29 starts at 17:00 ET on Friday 2027-11-26, the early-close session's extended close.
  - [x] A bar at the span's end is outside; a missing bound raises `SessionWindowError`.
- [x] **Integration tests** in `test/integration/test_minute_volume_query.py`, on `session_migrated_db` (its NYSE calendar runs from 2020-01-02 to 2028-12-29)
  - [x] One session read alone gives the same window as the same session inside a range.
  - [x] A weekend range gives an empty list, and 2020-01-02 (no previous session) gives its calendar day.

**Commit**: `feat: add the session window minute volume is summed over`

### Task 5: The rule (effort 2)

- [x] **`SymbolVolume`** in `minute_volume.py`: symbol, minute sum or `None`, as-traded daily volume as `Decimal`
- [x] **`judge_session_volume(volumes: Sequence[SymbolVolume]) -> SessionVerdict`**, pure, per D2 and D3
  - [x] `SessionVerdict` holds a status and the counts the detail line prints: liquid symbols with bars, above, below, without bars, and the median ratio (`None` when nothing has bars). The out-of-band share is derived from the counts, in one place.
  - [x] The status is a `StrEnum`: no daily bars, no minute bars, too few symbols, out of band, in band. The first that applies decides, in the order of the D4 table.
  - [x] No daily bars means `volumes` is empty. No minute bars means every minute sum is `None`, judged over all symbols before the liquidity test.
  - [x] The liquidity test uses the as-traded volume. A daily volume of 0 is never divided by.
  - [x] Add the constants: `MINUTE_VOLUME_LIQUID_MIN_SHARES`, `MINUTE_VOLUME_MIN_SYMBOLS`, the band and the 25% limit.
- [x] **Tests** in `test/unit/data/quality/test_minute_volume.py`
  - [x] The four market fixtures, through `compute_k_factor`, give the counts in Task 2. 2026-12-04 is in band; the other three are out of band.
  - [x] Ratio exactly 0.95 and exactly 1.05: in band. Exactly 25% out of band: passes; one symbol more fails.
  - [x] A liquid symbol without minute bars is counted as without bars and not judged.
  - [x] Daily volume 0: not liquid, no error.
  - [x] 499 liquid symbols with bars: too few symbols; 500: judged.
  - [x] No daily bars; no minute bars; neither (no daily bars wins).

**Commit**: `feat: judge a session's minute volume against its daily volume`

### Task 6: The market query (effort 2)

- [x] **`read_symbol_volumes(conn, window, *, today) -> list[SymbolVolume]`** in `minute_volume.py`
  - [x] One statement: the daily bars matched by equality on 00:00 UTC of the session date, left-joined to the minute sums over the window's span. The daily symbols are those with an `instruments` row whose type is not `EodhdType.INDEX`; use `EXISTS`, because `instruments.symbol` is not unique.
  - [x] All minute bars are summed, with no `off_tape` filter.
  - [x] A second statement reads the splits with `ex_date` after the session and up to `today`.
  - [x] The as-traded volume is the stored volume times `compute_k_factor(symbol, session, splits, [], {})`. No second split calculation.
  - [x] A one-symbol form for the scorecard, `read_daily_volume(conn, symbol, session, *, today) -> Decimal | None`, shares the split reading and the multiplication.
- [x] **`open_read_only(db_url)`** in the same module: `DB_CONNECT_TIMEOUT_SECONDS`, autocommit, and the options `default_transaction_read_only=on` and `statement_timeout` set to `HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT`

### Task 7: Market query tests (effort 2)

- [x] **Extend `test/integration/test_minute_volume_query.py`** with a throwaway database (`module_migrated_db`) loaded from the 2020-06-01 and 2026-12-08 market fixtures
  - [x] The loader goes in `test/minute_volume_support.py`, because Tasks 8 and 10 use it too. For one market file it writes, with `COPY`, the `instruments` rows, the daily bars, the splits, and one minute bar per symbol at the session open holding its minute sum. Loading a second file into the same database skips instruments and splits already there.
  - [x] The fixtures hold no type or price, so the loader writes fixed values for the other `NOT NULL` columns: `canonical_id` `<symbol>.US`, `asset_class` `equity`, `venue` `US`, `eodhd_type` `EodhdType.COMMON_STOCK`, `eodhd_exchange` `NYSE`, and 1 for every open, high, low and close.
  - [x] Both sessions give their fixture's counts through the reader and the rule.
  - [x] 4-for-1 split after the session: the as-traded volume is a quarter of the stored one (`AAPL` on 2020-06-01). A symbol seeded by hand with 2,000,000 stored shares and such a split has 500,000 as traded, and the rule does not count it as liquid.
  - [x] Seeded by hand: an index with daily and minute bars, and a daily bar with no `instruments` row. Neither is returned.
  - [x] Seeded by hand: a 1-for-10 reverse split after the session multiplies by 10; a split with `ex_date` on the session date and one after `today` change nothing.
  - [x] An `off_tape` mark on a bar does not remove its volume.
  - [x] `read_daily_volume` returns the same figure as the market query for one symbol, and `None` for a symbol without a daily bar.
  - [x] `open_read_only` refuses an `INSERT`, and `SHOW statement_timeout` gives the constant's value.
- [x] Rows seeded by hand use their own symbols and a session no other test counts.

Decision: the loader also takes a file's rows without their minute bars, and an instrument type, so Task 8 and the hand-seeded index can use it.

**Commit**: `feat: read each symbol's minute and as-traded daily volume`

### Task 8: The health row (effort 2)

- [x] **Create `cli/commands/health_minute_volume.py`** with `gather_minute_volume(conn, session: TradingSessionBounds | None, *, now: datetime) -> HealthCheck`, per D4
  - [x] `today` for `read_symbol_volumes` is `now.date()`. `gather` passes its own `at`.
  - [x] It converts the session to its ET date and reads the window for that date.
  - [x] The reads run in a savepoint with `SET LOCAL statement_timeout`; `QueryCanceled` becomes a failing row. Put the `try` outside the savepoint, as `health_coverage.py` does and explains.
  - [x] A `None` session is `FAIL` with the sibling rows' text. A `SessionWindowError` is `FAIL` with its message, so one bad calendar row does not end the health run.
  - [x] No minute bars is `CheckSeverity.INFORMATIONAL`, with `ok=False` so it prints `INFO`.
  - [x] One function renders a verdict as text starting with the session date, in the form shown under API Contracts. Task 9 prints the same text, except for the no-minute-bars case, whose "parked" wording belongs to the health row only.
- [x] **Call it from `gather`** in `cli/commands/health.py`, directly after the `minute session mass` row, with a function-level import like its siblings. Add the row to the module docstring's list.
- [x] **Existing tests that call `gather`**
  - [x] `test_data_health.py::test_gather_produces_a_session_mass_check_and_no_quota_check` passes a mocked connection: stub the new row there, and assert it received the judged session.
  - [x] `test/integration/test_cagg_repair_target_next.py` runs `gather` on a database migrated only through 062, which has no `extended_open_utc` or `extended_close_utc` column (migration 068 adds them). Stub the new row there, beside the `symbol list` stub, for the same reason.
- [x] **Unit tests** in `test/unit/cli/commands/test_health_minute_volume.py`
  - [x] Every state of the D4 table gives its status word (`OK`, `FAIL`, `INFO`) and detail, and only `OK` and `FAIL` are counted by `verdict_line`.
  - [x] The two example lines in the design are reproduced from the 2026-12-04 and 2026-12-08 fixtures.
- [x] **Integration tests** in `test/integration/test_health_minute_volume.py`, on a full-chain database with the Kalshi schema applied (as `test_health_coverage_parity.py` does) and `gather(..., now=lambda: datetime(2026, 12, 9, 17, tzinfo=UTC))`, when 2026-12-08 is the judged session
  - [x] Daily bars and no minute bars: the row is `INFO`, and the count of failing checks is the same as without it.
  - [x] The 2026-12-08 fixture loaded with the Task 7 loader: `FAIL` with the fixture's counts. Call `gather_minute_volume` directly here, with `now` on 2026-12-14: the fixture holds 21 splits dated 2026-12-09 to 2026-12-11, which a run on 2026-12-09 would rightly leave out.
  - [x] A read that exceeds a patched 100 ms timeout: the row is `FAIL` naming the timeout, and the off-tape and Kalshi rows are still there.

Decisions:

- The "no completed session to judge" text was written out in two sibling modules. It is now `NO_JUDGED_SESSION` in `minute_session_mass.py`, used by all of them.
- The parked and the timeout integration cases share one test, because each full-chain database with the Kalshi schema is slow to build.
- A judged session without a `trading_sessions` row raises `SessionWindowError`, so it is a failing row too.

**Commit**: `feat: add the minute volume vs daily row to mt data health`

### Task 9: `mt data minute-volume` (effort 2)

- [x] **Create `cli/commands/minute_volume.py`** with the `minute-volume` command, per D5
  - [x] `--from` (required) and `--to` (default `--from`) are typer dates in the form `calendar_sessions.py` uses; `--db-url` defaults to the configured application URL. The connection comes from `open_read_only`, and `today` is the run's UTC date.
  - [x] One line per session, oldest first, printed as each is judged: `OK` or `FAIL`, then the text from Task 8. No minute bars is `FAIL` here.
  - [x] Exit codes are `EXIT_HEALTHY`, `EXIT_UNHEALTHY` and `EXIT_UNAVAILABLE` from `health.py`.
  - [x] Exit 2 with a message on stderr for: no database URL, `--to` before `--from`, a range with no session (naming the range), a range holding a session whose span has not ended (naming the first one, before any is judged), a `SessionWindowError`, and any `psycopg.Error`, timeouts included. Lines already printed stay.
  - [x] A `--db-url` that cannot be parsed prints a fixed message, not the driver's: libpq's parse error can repeat the string, password included.
- [x] **Register it** in `cli/commands/data.py` beside `health`, and add `minute-volume` to the `Everyday` panel in `cli/help_layout.py`. `test_data_help_layout.py` fails when either is missing.

Note: `--db-url ""` is an error rather than the default, so a run meant for the backup cannot read production because a shell variable was unset. A URL whose host or port shows that the password holds a raw `@` or `/` gets the same fixed message as one that cannot be parsed, because the connection error would quote part of the password.

### Task 10: `minute-volume` tests (effort 1)

- [x] **Unit tests** in `test/unit/cli/commands/test_minute_volume_command.py`, with the readers patched
  - [x] All sessions pass: exit 0. One fails: exit 1, and the later sessions are still judged.
  - [x] No minute bars: `FAIL`, exit 1.
  - [x] Timeout on the third session: two lines printed, exit 2.
  - [x] The command opens its connection through `open_read_only`.
  - [x] A range from an ended session to one whose span has not ended: exit 2 naming the second, nothing judged.
  - [x] Weekend range: exit 2 naming the range. Reversed range and missing URL: exit 2.
  - [x] A malformed `--db-url` holding a password: exit 2, and the password is not in the output.
- [x] **Integration test** in `test/integration/test_health_minute_volume.py`: on a database loaded with the 2026-12-08 fixture the command's line holds the health row's detail, word for word
- [x] **On the backup**: walkthrough step 1 gives the design's table for 2020-06-01, 2026-12-01, 2026-12-07 and 2026-12-08, exit 1. Write the output as a note under this task.

Note: walkthrough step 1 on the backup, 2026-12-24. Exit 1 each time; the counts equal the design's table.

```
FAIL 2020-06-01: 56.2% of 1,169 liquid symbols off daily volume by more than 5% (limit 25%); 21 above, 636 below; median 0.94; 611 more without bars
FAIL 2026-12-01: 75.8% of 2,505 liquid symbols off daily volume by more than 5% (limit 25%); 1,842 above, 56 below; median 1.17; 40 more without bars
FAIL 2026-12-07: 96.0% of 2,331 liquid symbols off daily volume by more than 5% (limit 25%); 37 above, 2,201 below; median 0.63; 36 more without bars
FAIL 2026-12-08: 95.3% of 2,277 liquid symbols off daily volume by more than 5% (limit 25%); 49 above, 2,122 below; median 0.66; 41 more without bars
```

**Commit**: `feat: add mt data minute-volume`

### Task 11: Scorecard metrics (effort 2)

- [x] **`MinuteVolumeBar`** (minute, volume, first price) in `data/historical_minute/data_structures.py`, added to its `__all__`
- [x] **Create `data/quality/minute_scorecard.py`**, per D6
  - [x] `ScorecardRow` and one pure function that builds it from a `SessionWindow`, the as-traded daily volume and the list of bars.
  - [x] Hours: only minutes with volume count; a stored bar with volume 0 does not (`JPM` has 29 of them on 2026-12-01). Outside extended hours means before the extended open, or at or after the extended close.
  - [x] After close: the three largest minutes at or after the session close, largest first, the earlier one first on a tie.
  - [x] Repeated block, as D6 defines it: group the after-close minutes of at least `SCORECARD_REPEAT_MIN_DAILY_SHARE` of daily volume by first price. In each group, take each minute in turn as the largest and collect those no larger and within `SCORECARD_REPEAT_VOLUME_TOLERANCE` of it; two or more make a block. A larger real print at the same price does not hide the copies. The block with the most minutes is reported, then the one with the larger volume.
  - [x] Add the constants `SCORECARD_REPEAT_MIN_DAILY_SHARE` and `SCORECARD_REPEAT_VOLUME_TOLERANCE`.
- [x] **Unit tests** in `test/unit/data/quality/test_minute_scorecard.py`
  - [x] The six stored fixtures: `JPM` on 2026-12-01 gives the design's example block (ratio 1.927 when the test passes a daily volume of 5,735,172; 735 minutes; block of 3 at 16:10, 18:30 and 19:00). `IWM` that day has a block at 16:10, 18:30 and 20:00, and at 15:30 and 17:00 on 2026-11-27. On 2026-12-08 neither has a block, and `JPM` has 79 minutes outside extended hours.
  - [x] Equal volumes with different first prices: no block. Three equal minutes each under 0.5% of daily volume: no block. A larger print at the copies' price: the copies are still found.
  - [x] Early close: a minute at 13:10 ET is after the close; one at 17:30 ET is outside extended hours.

**Commit**: `feat: add the minute volume scorecard metrics`

### Task 12: `mt data minute-scorecard` on stored bars (effort 2)

- [x] **Add the stored source** to `data/quality/minute_scorecard.py`, per D7
  - [x] The stored-bars reader: one symbol's `minute_ohlcv` bars over the span, first price from `open`.
  - [x] The source `StrEnum`, with only `stored` for now, and the function that returns a source's reader. Task 14 adds `alpaca`, so no commit offers a source that does not work.
  - [x] Add the constants `SCORECARD_SYMBOLS` and `SCORECARD_SESSIONS`.
- [x] **Add the `minute-scorecard` command** to `cli/commands/minute_volume.py`: `--source` (required), `--sessions` (comma-separated dates replacing the default) and `--db-url`
  - [x] The connection comes from `open_read_only`.
  - [x] Before any output it checks that each date parses and is a session, otherwise exit 2 naming it.
  - [x] Symbols in the outer loop, sessions in the inner one; each block is printed when it is finished, in the design's form. A minute on another ET date than the session is printed with its date.
  - [x] Exit 2 naming symbol and session when there is no daily bar, a daily volume of 0, or no minutes from the source. The daily volume is read first, so no fetch is spent on a symbol without one.
  - [x] Database errors end the run as in Task 9; share that code.
  - [x] Register it in `data.py` and add `minute-scorecard` to the `Everyday` panel.
- [x] **Command tests** in `test/unit/cli/commands/test_minute_scorecard_command.py`: the printed block matches the design's example; no daily bar, and no minute bars, each give exit 2 naming symbol and session with no ratio; a non-session date gives exit 2 before any output; earlier blocks stay when a later one fails
- [x] **On the backup**: walkthrough step 3 shows the blocks the design lists for all five symbols, and the hours it lists for `JPM`. The design gives no hours for the other four; record them as printed. The ratios come from the backup's uncorrected daily volumes (`JPM` on 2026-12-01: 2.088). Write the output as a note under this task.

Note: walkthrough step 3 on the backup, 2026-12-24, exit 0. The blocks and the `JPM` hours are the ones the design lists.

```
JPM  2026-12-01  stored
  minute sum 11,051,922   daily 5,293,775   ratio 2.088
  735 minutes, 04:00 to 19:55 ET, 0 outside extended hours
  after close: 16:00 2,950,522 @324.30 | 18:30 1,329,038 @324.11 | 16:10 1,329,015 @324.11
  repeated block: 3 of about 1,329,038 @324.11 at 16:10, 18:30, 19:00
JPM  2026-11-27  stored
  minute sum 6,976,552   daily 3,537,289   ratio 1.972
  635 minutes, 04:00 to 16:59 ET, 0 outside extended hours
  after close: 13:00 1,769,616 @323.59 | 13:10 858,919 @322.96 | 16:00 858,884 @322.96
  repeated block: 3 of about 858,919 @322.96 at 13:10, 15:30, 16:00
JPM  2026-12-08  stored
  minute sum 5,547,175   daily 9,982,313   ratio 0.556
  742 minutes, 2026-12-07 21:00 to 19:56 ET, 79 outside extended hours
  after close: 16:00 285,338 @311.51 | 16:11 45,487 @311.53 | 16:42 30,690 @311.53
  repeated block: none
XOM  2026-12-01  stored
  minute sum 23,660,420   daily 13,226,272   ratio 1.789
  726 minutes, 04:00 to 19:57 ET, 0 outside extended hours
  after close: 16:02 5,565,112 @162.22 | 16:10 2,549,935 @162.11 | 18:30 2,549,822 @162.11
  repeated block: 3 of about 2,549,935 @162.11 at 16:10, 18:30, 19:00
XOM  2026-11-27  stored
  minute sum 14,104,667   daily 8,468,350   ratio 1.666
  620 minutes, 04:00 to 16:59 ET, 0 outside extended hours
  after close: 13:02 2,837,544 @160.43 | 13:10 1,409,536 @160.18 | 16:00 1,408,143 @160.18
  repeated block: 3 of about 1,409,536 @160.18 at 13:10, 15:30, 16:00
XOM  2026-12-08  stored
  minute sum 4,872,726   daily 9,473,392   ratio 0.514
  631 minutes, 2026-12-07 21:00 to 19:53 ET, 72 outside extended hours
  after close: 16:02 598,188 @162.76 | 16:04 315,879 @162.36 | 16:06 95,900 @163.16
  repeated block: none
IBM  2026-12-01  stored
  minute sum 6,008,951   daily 3,366,516   ratio 1.785
  693 minutes, 04:00 to 19:58 ET, 0 outside extended hours
  after close: 16:00 1,494,051 @246.69 | 16:10 634,603 @246.54 | 18:30 634,602 @246.54
  repeated block: 3 of about 634,603 @246.54 at 16:10, 18:30, 19:00
IBM  2026-11-27  stored
  minute sum 4,747,846   daily 3,021,899   ratio 1.571
  581 minutes, 04:00 to 16:59 ET, 0 outside extended hours
  after close: 13:00 884,437 @248.21 | 13:22 530,140 @248.00 | 16:00 431,524 @248.08
  repeated block: 3 of about 431,524 @248.08 at 13:10, 15:30, 16:00
IBM  2026-12-08  stored
  minute sum 5,022,403   daily 9,303,168   ratio 0.540
  885 minutes, 2026-12-07 21:00 to 19:58 ET, 110 outside extended hours
  after close: 16:00 104,321 @286.23 | 17:27 98,232 @285.23 | 16:02 54,563 @286.11
  repeated block: none
AAPL  2026-12-01  stored
  minute sum 46,241,120   daily 37,025,020   ratio 1.249
  958 minutes, 04:00 to 19:59 ET, 0 outside extended hours
  after close: 16:00 19,518,657 @351.24 | 17:35 854,353 @352.15 | 16:06 615,237 @351.30
  repeated block: none
AAPL  2026-11-27  stored
  minute sum 26,500,877   daily 22,683,910   ratio 1.168
  778 minutes, 04:00 to 16:59 ET, 0 outside extended hours
  after close: 13:00 8,571,950 @358.77 | 14:52 836,810 @358.47 | 14:48 160,166 @358.41
  repeated block: none
AAPL  2026-12-08  stored
  minute sum 39,511,763   daily 38,066,654   ratio 1.038
  1,297 minutes, 2026-12-07 21:00 to 19:59 ET, 361 outside extended hours
  after close: 16:00 19,798,625 @354.02 | 16:02 1,261,903 @352.97 | 17:24 674,825 @353.11
  repeated block: none
IWM  2026-12-01  stored
  minute sum 24,375,588   daily 20,357,937   ratio 1.197
  849 minutes, 04:00 to 20:00 ET, 1 outside extended hours
  after close: 16:00 1,133,015 @275.54 | 17:35 865,364 @275.52 | 17:25 865,360 @275.52
  repeated block: 3 of about 514,427 @275.52 at 16:10, 18:30, 20:00
IWM  2026-11-27  stored
  minute sum 18,161,097   daily 16,120,979   ratio 1.127
  699 minutes, 04:00 to 17:00 ET, 1 outside extended hours
  after close: 13:00 1,199,112 @273.80 | 13:10 563,343 @273.79 | 14:52 524,810 @273.79
  repeated block: 2 of about 510,037 @273.79 at 15:30, 17:00
IWM  2026-12-08  stored
  minute sum 8,135,701   daily 19,828,740   ratio 0.410
  776 minutes, 2026-12-07 21:00 to 19:59 ET, 112 outside extended hours
  after close: 16:03 183,143 @270.36 | 16:13 100,010 @270.44 | 16:41 100,008 @270.27
  repeated block: none
```

**Commit**: `feat: add mt data minute-scorecard for stored bars`

### Task 13: The Alpaca trades client (effort 2)

- [x] **Create `data/historical_minute/alpaca_trades.py`**, per D7
  - [x] A trade type with the fields used: time, price, size, conditions, update flag.
  - [x] `AlpacaTradesClient`, built from the two credentials, with an injectable `RetryPolicy` and httpx transport for tests. `fetch(symbol, start, end)` pages through one symbol's trades with `request_with_retry`, one request at a time, and opens its own `httpx.AsyncClient` for the call, as `EodhdSymbolListClient` does: the command starts one event loop per fetch, and a pooled client cannot be carried between loops.
  - [x] `raise_for_status()` on every response: `request_with_retry` returns 401, 403, 404 and 500 without raising.
  - [x] `AlpacaTradesError` for a body that is not JSON, a body without the `trades` key, a trade missing a field, and reaching `ALPACA_MAX_PAGES_PER_SYMBOL`. `"trades": null` is not an error: Alpaca sends it for a span or symbol with no trades (seen on 2026-12-23).
  - [x] `counts_toward_volume(trade)` as D7 defines it, with the condition codes and update flags named once.
  - [x] `volume_by_minute(trades)`: `MinuteVolumeBar` per minute from the counted trades, first price from the earliest. It is given only trades with `start <= time < end`; Alpaca's `end` is inclusive.
  - [x] Add the constants for the page limit, the page cap and the 15-minute delay.
- [x] **Client tests** in `test/unit/data/historical_minute/test_alpaca_trades.py`, with `httpx.MockTransport` and a policy without waits
  - [x] The two `TC` fixture pages: 166 trades from two requests, the second carrying the first page's token; 21,636 shares counted; overnight minutes present.
  - [x] Conditions `["@", "M"]`, `Q` and `9`: not counted. Flags `canceled` and `incorrect`: not counted. An ordinary trade: counted.
  - [x] One minute split over two pages: each trade summed once, first price from the first page.
  - [x] A trade exactly at the span's end is left out.
  - [x] 429 until the retries run out, 401, 403, 500, a connection error, a non-JSON body and a body without `trades` each raise. `null` trades give an empty list.
  - [x] A page token that never ends raises at the cap.
  - [x] Neither credential appears in any raised message or log record.

Note: a trade size that is not a whole number and a body without `next_page_token` are errors too, so that no volume is cut or taken from part of the pages. The client refuses a credential no header can carry (a trailing newline, for example): httpx quotes the value in its error.

**Commit**: `feat: add a read-only Alpaca trades client`

### Task 14: The Alpaca source (effort 2)

- [x] **Add `alpaca` to the source `StrEnum`** and its reader to `minute_scorecard.py`
- [x] **In the command**, for `--source alpaca`
  - [x] Before any request: exit 2 naming the environment variable when a credential is unset, and exit 2 naming the session when a span ended less than 15 minutes ago.
  - [x] `httpx.HTTPError` and `AlpacaTradesError` give exit 2 naming symbol and session, with no block for that symbol.
  - [x] Progress (symbol, session, trades so far) goes to stderr.
- [x] **Command tests** in `test_minute_scorecard_command.py`
  - [x] `MT_ALPACA_API_SECRET` unset: exit 2 naming it, and no request made. The same for the key.
  - [x] 429 and 403: exit 2 naming symbol and session, no ratio.
  - [x] A session that has not ended 15 minutes ago: exit 2 naming it, no request made.
  - [x] Progress is on stderr and not on stdout.
- [x] **Against Alpaca**: walkthrough step 4, in the background (about 350 requests on the free plan, about seven minutes). All 15 ratios are from 0.99 to 1.01, with no repeated block. Write the table as a note under this task.

Note: the command chooses the reader (`stored_reader` or `alpaca_reader`) instead of a function in `minute_scorecard.py`, because the credential and delay checks belong to the command. The design's file table says so now.

Note: walkthrough step 4 against Alpaca and production's daily volumes, 2026-12-24, exit 0, 345 requests in 97 seconds, no 429. All 15 ratios are from 1.000 to 1.006 and there is no repeated block. It ran in the foreground, because the pipeline step does not allow background shells. The run was faster than the design's 50 requests a minute; D7 now gives the reason that still needs no rate limiter.

```
JPM  2026-12-01  alpaca
  minute sum 5,742,200   daily 5,735,172   ratio 1.001
  764 minutes, 04:00 to 19:55 ET, 0 outside extended hours
  after close: 16:00 1,620,543 @324.30 | 16:24 155,136 @324.98 | 16:57 121,255 @324.11
  repeated block: none
JPM  2026-11-27  alpaca
  minute sum 3,545,592   daily 3,540,173   ratio 1.002
  649 minutes, 04:00 to 16:59 ET, 0 outside extended hours
  after close: 13:00 909,547 @323.59 | 14:51 15,025 @322.96 | 13:01 14,715 @322.96
  repeated block: none
JPM  2026-12-08  alpaca
  minute sum 9,991,402   daily 9,983,217   ratio 1.001
  867 minutes, 2026-12-07 21:00 to 19:59 ET, 113 outside extended hours
  after close: 16:00 1,489,430 @311.49 | 16:11 45,487 @311.53 | 16:42 30,691 @311.53
  repeated block: none
XOM  2026-12-01  alpaca
  minute sum 13,466,149   daily 13,456,500   ratio 1.001
  742 minutes, 04:00 to 19:57 ET, 0 outside extended hours
  after close: 16:02 3,015,296 @162.22 | 16:24 309,746 @162.34 | 17:23 222,049 @162.11
  repeated block: none
XOM  2026-11-27  alpaca
  minute sum 8,473,477   daily 8,469,400   ratio 1.000
  630 minutes, 04:00 to 16:59 ET, 0 outside extended hours
  after close: 13:02 1,429,402 @160.43 | 13:09 716,274 @161.79 | 13:03 571,016 @160.76
  repeated block: none
XOM  2026-12-08  alpaca
  minute sum 9,482,697   daily 9,478,100   ratio 1.000
  742 minutes, 2026-12-07 21:00 to 19:53 ET, 99 outside extended hours
  after close: 16:04 2,327,144 @162.36 | 16:02 598,317 @162.70 | 16:06 96,849 @162.41
  repeated block: none
IBM  2026-12-01  alpaca
  minute sum 3,475,778   daily 3,470,800   ratio 1.001
  711 minutes, 04:00 to 19:58 ET, 0 outside extended hours
  after close: 16:00 859,036 @246.69 | 17:23 98,232 @246.54 | 16:21 74,533 @246.89
  repeated block: none
IBM  2026-11-27  alpaca
  minute sum 3,025,639   daily 3,021,900   ratio 1.001
  594 minutes, 04:00 to 16:59 ET, 0 outside extended hours
  after close: 13:22 530,140 @248.00 | 13:00 452,161 @248.21 | 13:23 105,890 @247.48
  repeated block: none
IBM  2026-12-08  alpaca
  minute sum 9,431,742   daily 9,425,000   ratio 1.001
  994 minutes, 2026-12-07 21:00 to 19:59 ET, 154 outside extended hours
  after close: 16:00 1,209,379 @286.23 | 17:27 98,233 @285.23 | 16:02 54,578 @286.11
  repeated block: none
AAPL  2026-12-01  alpaca
  minute sum 38,634,306   daily 38,480,745   ratio 1.004
  960 minutes, 04:00 to 19:59 ET, 0 outside extended hours
  after close: 16:00 11,757,980 @351.24 | 17:35 854,356 @352.15 | 16:06 615,238 @351.30
  repeated block: none
AAPL  2026-11-27  alpaca
  minute sum 22,825,391   daily 22,683,910   ratio 1.006
  779 minutes, 04:00 to 16:59 ET, 0 outside extended hours
  after close: 13:00 4,754,785 @358.77 | 14:52 836,811 @358.47 | 14:48 160,167 @358.41
  repeated block: none
AAPL  2026-12-08  alpaca
  minute sum 38,221,037   daily 38,083,153   ratio 1.004
  1,352 minutes, 2026-12-07 21:00 to 19:59 ET, 397 outside extended hours
  after close: 16:00 10,645,582 @354.08 | 16:02 1,268,429 @352.91 | 17:24 674,832 @353.11
  repeated block: none
IWM  2026-12-01  alpaca
  minute sum 21,474,823   daily 21,473,150   ratio 1.000
  857 minutes, 04:00 to 19:57 ET, 0 outside extended hours
  after close: 17:35 865,364 @275.52 | 16:00 623,590 @275.54 | 16:13 159,584 @275.42
  repeated block: none
IWM  2026-11-27  alpaca
  minute sum 16,122,254   daily 16,120,980   ratio 1.000
  704 minutes, 04:00 to 16:59 ET, 0 outside extended hours
  after close: 13:00 689,002 @273.80 | 14:52 524,811 @273.79 | 14:26 332,733 @273.79
  repeated block: none
IWM  2026-12-08  alpaca
  minute sum 19,951,933   daily 19,950,490   ratio 1.000
  1,000 minutes, 2026-12-07 21:00 to 19:59 ET, 204 outside extended hours
  after close: 16:00 418,045 @270.49 | 16:03 192,152 @270.36 | 16:14 180,024 @270.41
  repeated block: none
```

**Commit**: `feat: add Alpaca trades as a minute-scorecard source`

### Task 15: Documents and full validation (effort 2)

- [x] **Runbook 100**: a section `minute volume vs daily (slice 178)` after the off-tape rows' section
  - [x] Each state of the row and what it means. `INFO` needs no action while equity minutes are parked.
  - [x] On `FAIL`: run `mt data minute-volume` on the session and its neighbours, then `mt data minute-scorecard --sessions <session> --source alpaca`. A ratio near 1 there clears the daily bar and leaves the minute bars as the fault.
  - [x] That daily volume is revised for several sessions, so a later run gives a slightly lower share.
  - [x] The row is named in the health check's introduction; the Revision Log and `dateUpdated` are updated.
- [x] **Architecture 140** (`user/architecture/140-arch.data-quality-operations.md`, not the slice plan): a section on the reconciliation rule (what is divided by what, the span and its change on 2026-12-07, who is judged, the band and the limit, and that a session without bars belongs to `minute session mass`). The amendment to its Scope section is already there.
- [x] **README**: the row in the `mt data health` comment, and an example of each command. **CHANGELOG**: under Unreleased, the row, the two commands and the two variables.
- [x] **Health on production data**: `uv run mt data health` from this checkout shows `INFO minute volume vs daily` with the "no minute bars to compare" text, and the same failing count as Task 0. If a failing count changed for another check, name it: production moves between runs.
- [x] **Validation**
  - [x] `ruff check` and mypy report nothing new on touched files; new files pass `ruff format --check`; `git diff` against the target shows no unrelated change.
  - [x] `test/unit/` passes, and so do the new integration files and the three of Task 0, apart from failures noted there. Independent parts may run at the same time.
  - [x] Walkthrough step 2, `uv run pytest -k minute_volume`, passes.
    - Run as the design's step 2 now reads (each tier separately, on the three test names): 129 and 22 passed.
  - [x] Each line of the design's Test Cases has a test.
  - [x] Check off the design's Success Criteria, each on the test, note or walkthrough step that shows it. Replace the walkthrough's opening "The commands do not exist yet".

Walkthrough step 5 uses the production install and runs after the release (Phase 7).

Validation, 2026-12-24:

- `uv run mt data health` on production's database: `INFO minute volume vs daily  2026-12-23: no minute bars to compare: equity minutes are parked, or the pass did not collect (see minute session mass)`, and `UNHEALTHY: 10 of 25 checks failing`. The same ten checks fail as in Task 0.
- `ruff check` reports the same number of findings as the branch's base for each touched file (99 in `data.py`, 1 in `health.py`, 2 in `minute_session_mass.py`, 4 in `data_structures.py`), and none in new files. mypy has the 14 known errors in `data.py` and no others. All new files pass `ruff format --check`.
- `test/unit/`: 6,381 passed, 5 skipped, 16 errors. The errors are the race Task 0 names, mostly in `test_equity_universe.py` and `test_tracking.py`; the files Task 0 names, run alone, gave 65 passed and 2 of the same error.
- New integration tests: 22 passed. The three files of Task 0: 9 passed and 1 failed, `test_health_coverage_parity.py::test_stranded_fails_then_passes_after_repair[daily]`, where `repair-coverage` refreshes the stranded window and finds it still pending. It is intermittent and not from this slice: in 14 alternating runs of the file each, 8 failed with the code of the branch's base and 8 with the branch. Filed as issue #95.
- Walkthrough step 2 could not run as written. `pytest -k` over the whole `test/` tree fails while collecting, because the unit and integration tiers have packages of the same name. The step now runs the tiers separately: 129 and 22 passed.
- Every line of the design's Test Cases has a test. The page cap is tested on the client, and the exit code for the error it raises on the command.

Close-out, 2026-12-24. Every item was compared with the branch's diff, and the items that leave nothing in it were run again:

- Fixture script: `git status` unchanged, and the four sessions give the counts in Task 2's table.
- Walkthrough steps 1, 3 and 4: the counts, ratios and blocks noted in Tasks 10, 12 and 14; Alpaca again 1.000 to 1.006 with no repeated block.
- `mt data health`: the `INFO` row, and the same ten checks failing.
- `test/unit/`: 6,390 passed, 5 skipped, 3 errors from the known fixture race, and 2 failures in `test_cutover_267.py` from an exported `MT_TIMESCALE_MAINTENANCE_URL`, as in Task 0 (12 of 12 pass without it). The three integration files of Task 0: 10 passed.
- ruff is clean on new files; mypy has the 14 known errors in `data.py` and no others.

**Commit**: `docs: document the minute volume check and the scorecard`
