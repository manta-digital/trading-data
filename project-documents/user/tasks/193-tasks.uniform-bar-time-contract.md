---
docType: tasks
slice: uniform-bar-time-contract
project: trading-data
lld: user/slices/193-slice.uniform-bar-time-contract.md
parent: user/architecture/180-slices.data-serving-api.md
dependencies:
- 174
- 192
interfaces: []
projectState: Slice 192 is merged to main and unreleased; release 0.29.2 is in production.
  The OpenAPI artifact has 30 paths and matches the app. The calendar tables hold
  NYSE and NASDAQ sessions 2020-01-02 to 2028-12-29, known through 2028-12-31, in
  production and in the migrated test database alike. No bar or candle row carries
  a period yet.
dateCreated: 20261213
dateUpdated: 20261214
status: not_started
turns: 48
promptTokens: 3122248
cachedTokens: 2796043
cacheWriteTokens: 326173
completionTokens: 38429
durationSeconds: 334.2
costUsd: 3.937634
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 3.9376339999999996
    completionTokens: 38429
---

# Tasks: Uniform Bar Time Contract

## Context Summary

- Working on slice 193 ([issue #49](https://github.com/manta-digital/trading-data/issues/49), and the closing-print item of [issue #78](https://github.com/manta-digital/trading-data/issues/78)). It delivers:
  - `period_start` and `period_end` on every bar and candle row of every bars route;
  - `closing_print` on every equity bar;
  - `scripts/check_openapi_additive.py`, which proves the new OpenAPI document only adds to the old one;
  - the reference, agents, architecture and OpenAPI documents.
- The design (`lld` above) is the contract: decisions D1 to D10 and the contract table under API Contracts. Implement them; this file does not repeat them in full.
- No migration, no write, no new package, no change to an existing field. Effort: 3/5. One slice branch, `193-slice.uniform-bar-time-contract`, created from `main` before Task 0 under the Git Rules (not a task).
- After implementation (Phase 7, not tasks here): code review, release, the walkthrough on production, telling trading-engine and trading-ui, closing #49 and #78.
- Next planned work: the release, then issue #52 (uniform metadata).

**Conventions**

- Run pytest with `MT_TIMESCALE_TEST_URL` exported from `.env`, quotes stripped, and no other `MT_TIMESCALE_*` variable exported (`test_cutover_267.py` fails when the production URLs are in the shell). Tests never read the production URL variable.
- `session_migrated_db` is shared by the whole run, so tests on it only read. A test that writes uses `migrated_db` (one per test) or `module_migrated_db` (one per file).
- The test cluster's and production's session time zone is America/Denver. Compare instants, never their printed form, and normalize any instant read from the database to UTC before it goes into a frame.
- Run mypy as two invocations: **A** `uv run --extra dev mypy src/manta_trading test/unit/api_server` and **B** `uv run --extra dev mypy src/manta_trading test/integration/api_server test/integration/test_api_docs_examples.py`.
- New files are fully formatted. `test/unit/api_server/test_query_canceled.py` is not `ruff format` clean on `main`: edit it by hand and do not run the formatter on it. Check any other touched file with `ruff format --check` before formatting it. Check `git diff` for unrelated changes before each commit.
- Existing tests: a mechanical update (a changed signature, a moved name, a pinned field set, count or text) is made in the task that causes it. A test changes what it asserts only where a named design decision reverses it; note each such test under the task. Tests named below are the known ones, not a complete list.
- Response-model and route docstrings are published in `openapi.json`. Write them for API clients, with no slice or decision numbers.
- "Regenerate the artifact" in a task means all of: `uv run python scripts/dump_openapi.py`; then `uv run python scripts/check_openapi_additive.py <before> docs/api/openapi.json` exits 0, where `<before>` is `git show 2c4c0e3a:docs/api/openapi.json` saved outside the repo; then `test_openapi_artifact.py` passes.
- The load tier runs by hand with `MT_RUN_LOAD_TESTS=1`, as every load test here does. This slice runs the load tests it touches in Tasks 1 and 11; running the tier in CI is slice 907's scope (`user/architecture/900-slices.foundation-cleanup.md`), not a task here.
- New model fields are declared after the existing ones, with no default, so they are always present and required in the schema.

## Tasks

### Task 0: Baseline (effort 1)

- [x] **Record the state of the touched area before any change**
  - [x] Run `test/unit/api_server/`, `test/unit/market/`, `test/unit/test_constants.py`, `test/unit/data/quality/test_off_tape.py` and the whole of `test/integration/`. List the tests that fail by name, for the comparison in Task 14.
  - [x] Run mypy A and B, `scripts/dump_openapi.py --check` and `scripts/check_api_docs.py --check` (both scripts exit 0 on `main`).
  - [x] Save two CLI reads to a directory outside the repo, for the byte comparison in Task 14: `mt data tick get 4h --product ES --start 2024-12-03 --end 2024-12-04 --json` and `mt data tick get ticks --product ES --start 2024-12-03 --end 2024-12-04 --csv`.
  - [x] Write the counts and exit codes as a note under this task. A failure here is pre-existing.

Baseline (2026-12-13, branch at `31bb703f`, equal to `main`):

- Unit areas: 1066 passed, 4 skipped, 0 failed.
- `test/integration/` (192 files, run one file at a time): 1655 passed, 9 failed, 128 skipped. Failures:
  - `data/test_tick_status_cli.py::test_an_unreachable_tick_database_exits_4[verb0]` and `[verb1]`
  - `test_cli_lists.py::test_lists_ls_includes_priority1`, `::test_lists_show_priority1_emits_ten_symbols`
  - `test_migration_051_052.py::TestChainAppliesOnColdStart::test_chain_ends_at_052`, `::TestCoverageFreshnessOnRealHistory::test_pre_167_cagg_keeps_the_generic_budget`
  - `test_policy_advances_head.py::TestPolicyAdvancesHeadUnaided::test_closed_bucket_is_materialized_by_the_policy_alone`, `::test_open_bucket_is_never_materialized_while_open`
  - `test_rebuild_orchestrator.py::test_rebuild_indx_rows_have_indx_venue`
- mypy A: exit 1, 84 errors in 16 files. mypy B: exit 1, 84 errors in 16 files.
- `dump_openapi.py --check` exit 0; `check_api_docs.py --check` exit 0.
- CLI reads saved: `bars-before.json` 1,772 bytes, `ticks-before.csv` 26,478,075 bytes (both exit 0).

The design asks for the comparison on "one time-bar and one tick-bar read". The CLI has no tick-bar read: `mt data tick get` takes `ticks` or a bar size, so those two are compared. `TICK_BAR_COLUMNS` staying unchanged is covered by the pin in Task 4.

### Task 1: Measure the ceiling-sized read before the change (effort 1)

- [x] **Add `test_ceiling_body_sizes` to `test/load/test_187_api_nfr.py`**, on `dense_minute_db`
  - [x] It reads `1m` bars over the window that gives the most rows not above the ceiling: `API_MAX_BARS_PER_REQUEST // DENSE_BARS_PER_DAY` days from `DENSE_START` (78 days, 74,880 bars).
  - [x] It prints the row count and, for each of JSON, gzip and msgpack, the body size in bytes and the wall time. Ask for JSON and msgpack with `Accept-Encoding: identity`. Take the gzip size from the `Content-Length` header, because httpx decompresses the body.
  - [x] It asserts that each response is a `200`, that the row count is as expected, and that each time is under `_BARS_BOUND_S`. It sets no bound on size.
- [x] Run `MT_RUN_LOAD_TESTS=1 uv run pytest test/load/test_187_api_nfr.py -s -k ceiling`. Everything passes; write the printed times and sizes as a note under this task. These are the "before" figures.

Before figures (2026-12-13, `1m`, 74,880 rows, `2024-01-01..2024-04-22`, dense fixture; all 5 selected tests passed):

| Body | Bytes | Wall time |
|---|---|---|
| JSON | 7,338,507 | 3.299 s |
| gzip | 236,904 | 3.229 s |
| msgpack | 7,188,684 | 3.027 s |

Latency tests at the ceiling: `1m` `prints=all` 4.726 s, `1m` `prints=eligible` 4.850 s, `5m` 4.736 s (bound 15 s).

**Commit**: `test: measure the ceiling-sized bars response in three encodings`

### Task 2: The additions-only check (effort 2)

- [x] **Create `scripts/check_openapi_additive.py OLD NEW`** (D8), in the style of `scripts/dump_openapi.py`: a `main(argv) -> int` and a pure comparison function over the two loaded documents.
  - [x] It reports as a failure: a path, an operation's method, a response status, a component schema or a schema property of `OLD` that is missing from `NEW`; and an existing property whose type or nullability differs.
  - [x] "Type" is the property's schema with annotation keys (`title`, `description`, `examples`) removed at every depth, so a changed `$ref`, `format`, `anyOf`, `items` or `enum` is a difference and a changed description is not.
  - [x] New paths, schemas and properties pass, and so does a property joining `required`.
  - [x] It prints each failure to stderr and exits 1, or lists the added properties as `Schema.property` and exits 0. A file that is missing or is not an OpenAPI document (no `paths`) is an error with a message, never a pass.
- [x] **Tests** in a new `test/unit/scripts/test_check_openapi_additive.py`, importing the script as `test_purchase_accounting.py` beside it does
  - [x] A removed path, a removed response, a removed schema, a removed property, a changed type and a property becoming nullable each fail, and the message names it.
  - [x] An added property passes and is listed, also when it joins `required`. A changed description passes.
  - [x] The committed `docs/api/openapi.json` compared with itself passes with nothing added; a copy of it with `BarRecord`'s `close` removed fails.
  - [x] A document without `paths` is refused.

**Commit**: `feat: add an additions-only check for the OpenAPI document`

### Task 3: Kalshi candles (effort 1)

- [x] **`api_server/models/kalshi_timeseries.py`** (D7)
  - [x] `CandleRecord` gains `period_start` and `period_end` (`datetime`). Its docstring tells a client that the candle covers `[period_start, period_end)` and that `period_end` equals `end_period_ts`.
  - [x] `CandleRecord.from_row(row, period_minutes)`: `period_end` is `row.end_period_ts`; `period_start` is that minus `period_minutes`. `CandlesResponse.build` passes the period it already receives.
- [x] **Tests**
  - [x] `test/unit/api_server/test_kalshi_models.py`: the existing `from_row` calls pass a period. `test_nested_field_set_is_exactly_what_candle_columns_describes` skips the two period keys as it skips `end_period_ts`.
  - [x] New in that file: for periods 1, 60 and 1440, `period_end` equals `end_period_ts` and the difference is the period.
  - [x] `test/integration/test_kalshi_candle_periods.py`, on the rows its `minutes` fixture stores: built through `CandlesResponse.build`, derived hourly candles start on the UTC hour and daily candles at 00:00 UTC; the partial hour ending 11:00 (four stored minutes) still has the whole hour as its period.
  - [x] `test/unit/api_server/test_kalshi_timeseries.py`: the msgpack test also finds both fields on a candle.
- [x] Regenerate the artifact; the added properties are exactly the two on `CandleRecord`.
- [x] The touched test files and mypy A pass.

**Commit**: `feat: add period_start and period_end to Kalshi candles`

### Task 4: Futures tick bars (effort 1)

- [x] **`api_server/models/futures_tick_bars.py`** (D6)
  - [x] `FuturesTickBarRecord` gains `period_start` and `period_end` (`str`). `from_row` sets them to the already formatted `open_time` and `close_time`. `TICK_BAR_COLUMNS` is not changed. The docstring tells a client that the period is the first trade to the last, closed at both ends.
- [x] **Tests**
  - [x] `test_row_order_is_the_record_field_order` in `test_futures_tick_bar_models.py` pins `(*TICK_BAR_COLUMNS, "period_start", "period_end")`.
  - [x] New there: a full bar and a partial bar have `period_start == open_time` and `period_end == close_time`; a bar of one trade (equal times) has a zero-length period.
  - [x] `FIELDS` in `test/integration/api_server/test_futures_tick_bars.py` gains the two names, and one request there with `format=msgpack` returns them.
- [x] Regenerate the artifact; the added properties are those of Task 3 and the two on `FuturesTickBarRecord`.
- [x] The touched test files and mypy A and B pass.

**Commit**: `feat: add period_start and period_end to futures tick bars`

### Task 5: Futures time bars (effort 2)

- [x] **`api_server/models/futures.py`** (D4)
  - [x] `FuturesBarRecord` gains `period_start` and `period_end` (`str`). Its docstring says the fields are `BAR_COLUMNS` and the period, and that a bar stamped at the session close has a zero-length period.
  - [x] `FuturesBarsResponse.from_plan` keeps its signature. It maps `(session_date, instrument_id)` to `close_ns` from `plan.segments`, and takes the width from `parse_bar_size(applied.granularity).width_ns`.
  - [x] Per row, working on the raw nanoseconds before formatting: `period_start` is `time`; `period_end` is the close when the width is `None` (`1d`), else the smaller of `time + width` and the close. Both go through `ts_text`.
  - [x] A row whose session and instrument are not in the plan raises (a plain dictionary lookup does). There is no fallback end.
  - [x] `BAR_COLUMNS` is not changed.
- [x] **Unit tests** in `test_futures_models.py`
  - [x] `test_bar_fields_are_the_read_columns_in_order` pins `(*BAR_COLUMNS, "period_start", "period_end")`.
  - [x] `test_no_integer_on_the_wire_reaches_2_to_the_53` builds one bar on a plan with no windows: give that plan the bar's `TickWindow`. Other tests there that pass rows need the same.
  - [x] New, on hand-built windows and rows:
    - [x] `4h`, 23-hour session: five 4-hour bars, then one of 3 hours ending at the close;
    - [x] `4h`, early-close session: the last bar ends at the early close;
    - [x] `1d`: open to close;
    - [x] `1h` with a row stamped at the close: a zero-length period at the close;
    - [x] `90m`: the session's last bar is short and ends at the close;
    - [x] two sessions of two contracts (a roll), with different closes: each bar uses its own session's close;
    - [x] a row with no matching window raises.
- [x] **Integration tests** in `test/integration/api_server/test_futures_time_bars.py`, on `ticks_only`
  - [x] `4h` and `1d`: every `period_end` equals the Python value from the seeded window's `open_ns` and `close_ns`.
  - [x] `5m` with `from`/`until` inside the session: each returned bar equals the same bar of the unbounded read, periods included, so the bounds never cut a period.
  - [x] One request with `format=msgpack` returns both fields.
  - [x] A product read across a roll, seeded with `seed_tick_bar_sessions` (`test/tick_support/tick_bar_seed.py`) in place of `ticks_only`: ES at `1d`, `start=2024-09-17`, `end=2024-09-20`, default rule. It returns one ESU4 bar and two ESZ4 bars, and each `period_end` is that session's own close, read from `trading_sessions`.
- [x] Regenerate the artifact; the new additions are the two properties on `FuturesBarRecord`.
- [x] The touched test files and mypy A and B pass.

Note: `test_contract_bars_equal_the_cli` and `test_product_bars_across_the_roll_equal_the_cli` (`test_futures_series.py`) now compare the CLI rows with the `BAR_COLUMNS` of the API bars; the CLI does not write the period (the design's exclusion of the CLI). mypy A and B: 84 errors, as in Task 0. (Commit `43be72c3` itself had three new mypy errors in the two touched test files; they are fixed in the Task 6 commit.)

**Commit**: `feat: add period_start and period_end to futures time bars`

### Task 6: The session bar frame carries its end (effort 2)

The response does not change yet: `SessionBarRecord` inherits from `BarRecord`, so both equity models change together in Task 9.

- [x] **`market/session_phases.py`** (D3): a pure `assign_span(ts, bounds, mode, width)` returns the phase, the bucket start and the bucket end cut to the phase end, or `None` outside the phases. `assign` keeps its signature and results; let it call `assign_span`, so the rule is written once.
- [x] **Unit tests** in `test_session_phases.py`
  - [x] On a full day, an early close and the sessions either side of both daylight-saving changes, for every phase: the end is never past the phase end, and is `start + width` whenever that fits.
  - [x] Extended `1h`: the last pre-market bucket is 30 minutes and ends at the open. Regular `4h`: 4 hours then 2.5 hours; on the early close, one bucket of 3.5 hours.
  - [x] The existing `assign` tests pass unchanged.
- [x] **`market/session_bars_sql.py`**
  - [x] The statement selects `LEAST(date_bin(width, time, phase_start) + width, phase_end) AS period_end` after `volume`, and `p.phase_end` joins the `GROUP BY`. Repeat the `date_bin` expression; an alias cannot be used in the same select list. (Checked on the test cluster, 2026-12-13: this form runs and gives 14:30 to 18:30 and 18:30 to 21:00 UTC for a regular day at `4h`.)
  - [x] `period_end` is appended to `SESSION_BAR_COLUMNS`. The eligible statement's `unevaluated` flag stays the very last column, because the reader drops it by position; today that flag is joined to the end of the price and volume text, so it has to move out of there.
- [x] **`market/session_bars.py`**: `_frame` converts `period_end` to UTC as it does `bucket`, and adds a `closing_print` column that is `False` on every row. Both columns exist on an empty frame too. Update the docstrings of `read_session_bars` and `TimescaleMinuteDataDB.get_session_bars` that list the frame's columns.
- [x] **Tests**
  - [x] `test_eligible_session_statement_ends_with_the_flag_and_raw_has_none` in `test_off_tape.py` also checks that `period_end` comes before the flag.
  - [x] `test/integration/test_session_bars.py`: the oracle takes the end from `assign_span`, and `test_bars_equal_the_eligible_minutes_they_cover` compares every bar's `period_end` with it, for all sizes, both modes and both symbols. Its sessions include an early close and both daylight-saving weeks.
  - [x] There too: `prints=all` and `prints=eligible` both carry `period_end`; every `closing_print` is `False`; the two-time-zone test still compares equal frames.
- [x] The touched test files, `test/integration/api_server/test_bars_session.py` and mypy A pass.

Note: `timescale_minute_db.py` (docstring change only) has four ruff errors and a format difference from before this slice; it was left unformatted.

**Commit**: `feat: carry the cut bucket end on session bar frames`

### Task 7: Equity `utc` periods, the pure rules (effort 2)

Nothing calls this module yet. It is committed with Task 8.

- [x] **`constants.py`** (D2): one mapping beside `GRANULARITY_BAR_MINUTES` with the calendar width of `1d`, `1w`, `1mo` and `1q` as whole months and days. A test in `test_constants.py` checks that the two mappings share no granularity and together cover every `Granularity`.
- [x] **`market/bar_periods.py`** (new), imports nothing from `api_server`
  - [x] Pure: the grid end of each stamp for all nine granularities, and `with_grid_periods(frame, granularity)`, which returns the frame with `period_end` at the grid end and `closing_print` false. The daily family uses only this.
  - [x] Pure: the three-valued mark of D5, from the stamps, the covered dates, the calendar's zone and the set of extended closes. A bar's date is its date in the calendar's zone, computed in Python.
  - [x] `closing_print` is an object column holding Python `True`, `False` and `None`. Never let it become NaN or a nullable-boolean `NA`.
  - [x] Work on whole columns: the frame can hold 75,000 rows.
- [x] **Unit tests** in a new `test/unit/market/test_bar_periods.py`, no database
  - [x] Grid ends: each intraday size; a `1d` bar is one UTC day; `1w` runs Monday to Monday; `1mo` for February 2024 is 29 days; `1q` runs to the next quarter's first day, over a year end too.
  - [x] `with_grid_periods` gives `False` on every row and leaves the input frame unchanged.
- [x] The touched test files and mypy A pass.

### Task 8: Equity `utc` periods, the calendar read (effort 3)

- [x] **`data/base/symbol_calendar.py`** (D5)
  - [x] `symbol_calendar_or_none(conn, symbol) -> SymbolCalendar | None`: `None` when the symbol has no instrument row, or when its instruments name no calendar; the existing `ValueError` when they disagree (two calendars, or one calendar and one row without).
  - [x] `symbol_calendar` keeps its behavior and messages: `UnknownSymbolError` with no instrument row, `ValueError` with no calendar or a disagreement. The two "none" cases raise different errors, so both functions share one private read of the rows; the query is not written twice.
- [x] **Tests** in a new `test/integration/test_symbol_calendar.py`, on `migrated_db`
  - [x] One calendar; no instrument row; an instrument with no calendar; two instruments of one symbol on NYSE and NASDAQ; one on NYSE and one with none. Assert both functions for each.
  - [x] `test_symbol_without_an_instrument_is_unknown` in `test_adjustment_local_date.py` passes unchanged.
- [x] **`market/calendar_days.py`**: rename `_has_extended_hours` to `has_extended_hours`, now that a second module uses it. Update the two patches in `test_calendar_days.py`.
- [x] **`with_periods(conn, symbol, granularity, frame)`** in `market/bar_periods.py` returns the frame with both columns. In this order:
  - [x] No query for an empty frame (returned as it is) or a daily-family granularity (`with_grid_periods`).
  - [x] `symbol_calendar_or_none`, then `session_span`. No calendar, or a calendar with no sessions: every mark is null.
  - [x] Covered dates run from the first held session to the earlier of the last held session and `holidays_seeded_through`.
  - [x] `has_extended_hours` false: every covered bar is `False`; session rows are not read.
  - [x] Otherwise `session_bounds` in `EXTENDED` mode, from one day before the frame's first UTC date through its last UTC date. A row with no extended close raises `MissingExtendedBoundsError` naming the symbol and the date.
  - [x] A `True` bar's `period_end` is its own stamp.
- [x] **Unit test** in `test/unit/market/test_bar_periods.py`
  - [x] `with_periods` with a connection that fails on any use: an empty frame and each daily-family size return without touching it.
- [x] **Integration tests** in a new `test/integration/test_bar_periods.py`: hand-made frames passed to `with_periods` on a migrated database. Minute rows are not needed. Real NYSE sessions: 2026-01-14 (winter, extended close 01:00 UTC on the 15th), 2026-07-09 (summer, 00:00 UTC on the 10th), 2025-11-28 (early close, 22:00 UTC).
  - [x] `1m` inside a session: one minute, `False`.
  - [x] `1m` stamped at the extended close, on the winter, summer and early-close days: zero length, `True`. The same for `5m`, `15m` and `1h` on the winter day.
  - [x] A frame holding only bars of 2026-01-15 UTC marks the 01:00 bar `True`: its session is the day before.
  - [x] `4h` stamped 00:00 UTC: summer `True` with zero length; winter `False` with four hours. `4h` stamped 20:00 UTC on the early-close day (the 22:00 UTC print is inside it): `False` with four hours.
  - [x] Dated before 2020-01-02: grid period, `None`. Dated 2028-12-30 (after the last held session) and 2029-01-02 (past the holiday bound): `None`. A frame that crosses from 2019 into 2020 holds both kinds.
  - [x] Saturday 2026-01-17: `False`.
  - [x] A test calendar with `has_extended_hours` false and a few sessions: `False` on every covered bar, `None` outside. The same calendar with `holidays_seeded_through` before its last session: `None` after the bound.
  - [x] No instrument row, and an instrument with no calendar: every mark `None`. Instruments on two calendars: `ValueError`.
  - [x] One session row in range with a null `extended_close_utc`: `MissingExtendedBoundsError`. A null outside the range does not raise.
  - [x] The result is the same on connections set to UTC and to America/Denver.
- [x] The touched test files and mypy A pass.

**Commit**: `feat: compute equity bar periods and the closing print`

### Task 9: Equity responses (effort 3)

The models and the route change together: a non-empty frame without the new columns fails. This task is committed with Task 10.

- [x] **Models**
  - [x] `BarRecord` gains `period_start`, `period_end` (`datetime`) and `closing_print` (`bool | None`). The docstring tells a client what the period is and what `true`, `false` and `null` mean. `SessionBarRecord` inherits them.
  - [x] Both `from_dataframe` methods keep their signatures and copy the frame's `period_end` and `closing_print`; `period_start` is the stamp. A non-empty frame without those columns fails; it is never filled in.
  - [x] The module docstring of `session_responses.py` says default bars do not pay for extra keys. Rewrite it: only `session_date` and `phase` are session-only now.
- [x] **`routes/bars.py`**: after the read (for a `limit` read, after its windows are resolved) and before the build, a `session=utc` frame with at least one row gets its two columns in the executor.
  - [x] Intraday sizes check out one connection from the route's pool, for that call only. Daily-family sizes use `with_grid_periods` and check out none.
  - [x] Nothing is caught: a statement timeout reaches the `504` handler and any other error the logged `500`.
- [x] **Existing tests**
  - [x] `test_bars.py`: the frames given directly to `from_dataframe` gain the two columns; the empty-frame test stays as it is. `test_app`'s stub connection cannot answer the calendar read, so a fixture there replaces `with_periods` at the bars module with a function that returns `with_grid_periods`. Daily requests run the real code.
  - [x] Connection counts: `test_cagg_granularity_checks_out_exactly_one_connection` and `test_non_empty_response_checkout_count_is_unchanged_by_this_slice` pin how many connections a request takes. The design's Data Flow (step 2) adds one for each non-empty intraday read: `1m` goes from 0 to 1, and `5m`, `15m`, `1h`, `4h` from 1 to 2. The daily family does not change. Change the pinned counts, rename both tests to fit, and note them here.
  - [x] `test_query_canceled.py`: `test_cancelled_bars_probe_returns_200_and_is_stale` returns a bar on a stub connection and needs the same replacement.
  - [x] `test_default_response_unchanged_apart_from_applied_session` in `test_bars_session.py` is renamed and pins the nine keys (D9 reverses the slice 174 decision it held). Note it here.
- [x] Regenerate the artifact; the new additions are the three properties on `BarRecord` and the three on `SessionBarRecord`.
- [x] `test/unit/api_server/`, `test/integration/api_server/` and mypy A and B pass.

Note: renamed `test_cagg_granularity_checks_out_exactly_one_connection` to `test_cagg_granularity_checks_out_a_probe_and_a_calendar_connection`, `test_non_empty_response_checkout_count_is_unchanged_by_this_slice` to `test_non_empty_response_checkout_count_by_granularity`, and `test_default_response_unchanged_apart_from_applied_session` to `test_default_bars_carry_the_period_and_no_session_keys`. Both equity models build their rows through one `bar_values` helper in `models/responses.py`. The formatter was not run on `test_query_canceled.py` (format differences from before).

### Task 10: New tests for the equity responses (effort 2)

- [x] **Unit tests**, new, in `test_bars.py`
  - [x] `with_periods` raising `QueryCanceled` gives `504`; raising `OperationalError`, `MissingExtendedBoundsError` or the disagreeing-calendars `ValueError` gives the sanitized `500`.
  - [x] A `limit` read calls `with_periods` once, also when the window had to widen. Use an intraday size.
  - [x] An empty result and a `session=regular` read do not call it.
  - [x] `True`, `False` and `None` in the frame arrive as `true`, `false` and `null`, in JSON and in msgpack.
- [x] **Integration tests**
  - [x] In `test_bars_session.py`: `4h` `regular` gives 14:30 to 18:30 and 18:30 to 21:00 UTC; `1h` `extended`'s last pre-market bar ends at the open; every `closing_print` is `false`.
  - [x] New `test/integration/api_server/test_bar_periods_route.py` on its own `module_migrated_db`, with a few minutes of an NYSE symbol around the 2026-01-14 extended close (the stamp bar included), one 2019 minute, and a symbol with bars but no instrument row. Refresh the rollups and minute coverage as `test_bars_latest.py` does.
    - [x] `1m` with `start = end = 2026-01-15` marks the 01:00 UTC bar `true` with a zero-length period, and the others `false`.
    - [x] `1h` marks the bar stamped 01:00 UTC `true`.
    - [x] The 2019 minute is `null`.
    - [x] A `limit` read returns the same rows, all nine fields, as the range read that covers them.
    - [x] The symbol without an instrument row, with `adjusted=false`: `200` and `null`. (With `adjusted=true` it stays a `404`, as today.)
- [x] `test/unit/api_server/`, `test/integration/api_server/`, and mypy A and B pass.

**Commit**: `feat: add period_start, period_end and closing_print to equity bars`

### Task 11: Measure after the change (effort 1)

- [x] Run the Task 1 load command again. Write the times and sizes beside the "before" figures, as a note under this task. `_BARS_BOUND_S` (15 s) holds for the `1m` reads in both print modes and the `5m` read.
- [x] Run `MT_RUN_LOAD_TESTS=1 uv run pytest -s test/load/test_187_api_nfr.py::test_latest_minute_bars_latency test/load/test_174_session_bars_nfr.py`. Both files' tests pass and none is skipped. The second covers the session statement Task 6 changed. Do not run the whole load tier.

If a bound fails, build the row dictionaries without validating each new field separately, as the design's Mitigation Strategies says. Do not drop a field and do not raise the bound. Commit that fix here with its own message, `fix: ...`.

After figures (2026-12-14, same command, data and window; all 5 selected tests passed):

| Body (`1m`, 74,880 rows) | Bytes before → after | Wall time before → after |
|---|---|---|
| JSON | 7,338,507 → 14,526,987 (1.98×) | 3.299 → 4.752 s |
| gzip | 236,904 → 675,168 (2.85×) | 3.229 → 4.820 s |
| msgpack | 7,188,684 → 13,253,964 (1.84×) | 3.027 → 4.681 s |

Ceiling latency, against the 15 s bound: `prints=all` 4.726 → 6.962 s, `prints=eligible` 4.850 → 7.106 s, `5m` 4.736 → 7.016 s. `test_latest_minute_bars_latency`: median 0.145 s (bound 1 s). Session bars (`test_174_session_bars_nfr.py`): read p95 0.754 s, health p95 0.076 s. Both passed, none skipped. Every bound holds, so no fix commit was needed. The growth is large and is the cost of D9 (the fields are on every row).

### Task 12: The contract in the reference and agents documents (effort 2)

- [x] **`docs/api/reference.md`**
  - [x] A new subsection in §2, "Bar periods", after the last existing one so no section number moves: the design's contract table; the half-open rule and its two exceptions; what `closing_print` `true`, `false` and `null` mean, and that minute bars reach back further than the calendar (2020-01-02), so older bars are `null`.
  - [x] It says where a `4h` bar hides the print, that is, where the extended close is not on a four-hour UTC boundary: a regular winter close (01:00 UTC, in the 00:00 bucket) and an early close in either season (21:00 or 22:00 UTC, in the 20:00 bucket). In each case the print can be told apart only at `1h` and below. It gives which symbols carry the print as D5 states it, and says the flag tells nothing about the bar's volume.
  - [x] The bar field tables of §3.2, §5.1, §6.6 and §6.9 gain their rows and link to it. §6.8 and §6.10 refer to those tables already.
  - [x] §3.2's close-stamp paragraph, and the stub-bar and short-`4h` text of §6.1, link to it. Their existing guidance stays.
  - [x] The shape-only futures examples (§6.6, §6.8, §6.9) show the two fields.
  - [x] §8 gains a row each for the period and `closing_print`.
- [x] **`docs/api/agents.md`**
  - [x] The four capability entries for equity bars, Kalshi candles, futures bars and futures tick bars name the fields and say how to tell when a bar is complete.
  - [x] "Closing volume" gains one line: `closing_print` identifies the print. The 16:00-minute guidance stays.
- [x] `scripts/check_api_docs.py --check` and `scripts/dump_openapi.py --check` exit 0; `test_api_docs.py` and `test/integration/test_api_docs_examples.py` pass.

**Commit**: `docs: state the bar period contract in the API documents`

### Task 13: Captured examples and measured sizes (effort 2)

- [x] **Capture** with a local server on this checkout. The checkout's `.env` points it at the production databases with the app roles, and every route only reads. Port 8100 on this host is the production service, which does not have the new fields.
  - [x] Write one throwaway shell script outside the repo. It does `cd` to the checkout root (`Settings` reads `.env` from the working directory), starts `.venv/bin/mt serve --host 127.0.0.1 --port 8137` in the background (not through `uv run`, so `$!` is the server), sets `trap 'kill $PID' EXIT`, polls `/api/v1/health` for at most 30 seconds, then runs the requests.
  - [x] Requests: the three pasted equity bars examples of §3.2 and the candlesticks example of §5.1, as their `curl` lines are written today. All four still return rows on production (2026-12-13).
  - [x] For §7, the body sizes as JSON and msgpack without gzip of: SPY `1m` over four days, four weeks and eight weeks, and one Kalshi market with a few hundred candles.
  - [x] Afterwards `ss -ltn 'sport = :8137'` shows no listener. If one remains (the script was killed), `ss -ltnp 'sport = :8137'` names its PID; kill it.
- [x] **`docs/api/reference.md`**
  - [x] The four examples are replaced with the captured output and new dates. The session example now shows real prices, so its caption no longer says it comes from a seeded database. A `*Captured` line must follow within 2,000 characters of its `curl` block.
  - [x] §7: the equity bars and Kalshi candlesticks savings, their date, and the "~36%" explanation below the table match the new figures. The trades figure is unchanged and keeps its own date.
- [x] **`docs/api/agents.md`**
  - [x] The "saves 14–36%" figure in §1 matches the new §7.
- [x] **`user/architecture/180-arch.data-serving.md`**. The derived-fields exception and the session-bars paragraph are already amended; only figures change.
  - [x] The msgpack savings under the bars endpoint and again under Serialization take the figures of §7 and date.
  - [x] "a ceiling-sized bars response measured 11.58 MB (slice 186)" takes the Task 11 JSON size, its row count and date, and the sentence that compares a bar's fields with a candle's still reads true.
- [x] `scripts/check_api_docs.py --check` and `scripts/dump_openapi.py --check` exit 0; `test_api_docs.py` and `test/integration/test_api_docs_examples.py` pass.

This task is committed with Task 14.

Done (2026-12-14). Sizes, JSON to msgpack, `Accept-Encoding: identity`:

- SPY `1m` starting 2026-09-08: four days 782,760 to 568,958 (27.3%), four weeks 3,813,919 to 3,084,916 (19.1%), eight weeks 7,464,945 to 6,278,055 (15.9%). The ratio moves because the window crosses the 2026-09-18 ex-dividend date: bars after it have short, unadjusted prices.
- SPY `1m` from 2024-06-10, `adjusted=true`: 27.4%, 27.4%, 27.3%. `adjusted=false`: 12.0%, 12.0%, 11.9%. Decided: §7 reports these two equity figures, which isolate the cause, instead of one.
- `KXGREENLAND-29-26MAY` candles: 207 rows 108,417 to 88,879 (18.0%); 635 rows 334,688 to 276,003 (17.5%).
- The captured `1m` example now carries `applied`, which the old one omitted.

### Task 14: Full validation (effort 1)

- [x] **Run the design's Verification Walkthrough**, steps 1 to 7, with `B=http://127.0.0.1:8137/api/v1` and the server started and stopped as in Task 13. For steps 5 and 6 use session 2024-12-03 (`end=2024-12-04`), which production holds.
  - [x] Every step gives the output the design expects. Write the results as a note under this task. Where the design's steps needed a correction, correct them there.
- [x] **CLI unchanged**: repeat the two reads of Task 0; `cmp` finds no difference. `git diff main` shows no change to `BAR_COLUMNS` or `TICK_BAR_COLUMNS`.
- [x] **Validation**
  - [x] `ruff check` reports nothing new on touched files; new files pass `ruff format --check`; `git diff main` shows no unrelated change.
  - [x] mypy A and B report no more errors than in Task 0.
  - [x] `test/unit/` passes. `test/integration/` has no failure that is not in the Task 0 list; re-run a setup error alone before investigating it (a known flake when databases are created concurrently).
  - [x] `scripts/check_openapi_additive.py` against the pre-slice document, `scripts/dump_openapi.py --check` and `scripts/check_api_docs.py --check` exit 0.
- [x] Each line of the design's Test Cases has a test. Note the test file for each route family under this task.
- [x] Check off the design's Functional and Technical Requirements, each on the test, measurement or walkthrough step that shows it. Its Integration Requirements need the release and stay open for Phase 7.

Done (2026-12-14):

- Walkthrough steps 1 to 7 pass against this checkout's server on production data; the design's walkthrough now holds the commands and output. Corrected: step 5 takes held sessions from `/futures/products/ES/contracts`, not `/futures/products`; step 7 needs `start`/`end`, because the market's whole 1-minute history is over the row ceiling (`422`).
- CLI: both reads byte-identical to Task 0 (`cmp`). `BAR_COLUMNS` and `TICK_BAR_COLUMNS` unchanged.
- Lint: the only findings on touched files are the four in `timescale_minute_db.py` that `main` has too. New files pass `ruff format --check`; `timescale_minute_db.py` and `test_query_canceled.py` differed from the formatter before this slice.
- mypy A and B: 84 errors in 16 files, as in Task 0.
- `test/unit/`: 6168 passed, 5 skipped. `test/integration/` (195 files): 1706 passed, 9 failed, 128 skipped; the 9 are the Task 0 list. `test_policy_advances_head.py` hit the batch runner's time limit once and was re-run whole.
- `check_openapi_additive.py` (12 properties added), `dump_openapi.py --check`, `check_api_docs.py --check`: exit 0.

Test files by route family:

| Route family | Tests |
|---|---|
| Equity `utc` | `test/unit/market/test_bar_periods.py`, `test/integration/test_bar_periods.py`, `test/integration/test_symbol_calendar.py`, `test/integration/api_server/test_bar_periods_route.py`, `test/unit/api_server/test_bars.py` |
| Equity session | `test/unit/market/test_session_phases.py`, `test/integration/test_session_bars.py`, `test/integration/api_server/test_bars_session.py` |
| Futures time bars | `test/unit/api_server/test_futures_models.py`, `test/integration/api_server/test_futures_time_bars.py` |
| Futures tick bars | `test/unit/api_server/test_futures_tick_bar_models.py`, `test/integration/api_server/test_futures_tick_bars.py` |
| Kalshi candles | `test/unit/api_server/test_kalshi_models.py`, `test/unit/api_server/test_kalshi_timeseries.py`, `test/integration/test_kalshi_candle_periods.py` |
| OpenAPI check | `test/unit/scripts/test_check_openapi_additive.py` |

**Commit**: `docs: refresh the captured examples and measured response sizes`
