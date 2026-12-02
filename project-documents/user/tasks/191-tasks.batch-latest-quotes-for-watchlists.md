---
docType: tasks
slice: batch-latest-quotes-for-watchlists
project: trading-data
lld: user/slices/191-slice.batch-latest-quotes-for-watchlists.md
parent: user/architecture/180-slices.data-serving-api.md
dependencies:
- 190
- 174
interfaces:
- GET /api/v1/quotes
projectState: 'Slice 191 implemented on branch 191-slice.batch-latest-quotes-for-watchlists:
  GET /api/v1/quotes, docs, integration and load tests (median 8.3 ms vs 500 ms bound).
  The OpenAPI artifact has 28 paths. Next: code review, release, production check (use
  NOT-A-TICKER for the unknown row), tell mt-ui.'
dateCreated: 20261129
dateUpdated: 20261202
status: complete
turns: 52
promptTokens: 4768984
cachedTokens: 4627816
cacheWriteTokens: 141072
completionTokens: 53488
durationSeconds: 907.6
costUsd: 3.124585
usageRounds: 3
pricedRounds: 3
usageByModel:
  claude-opus-5-5:
    rounds: 3
    costUsd: 3.1245840999999994
    completionTokens: 53488
revision_number: 2
---

# Tasks: Batch Latest Quotes for Watchlists

## Context Summary

- Working on slice 191. It adds `GET /api/v1/quotes?symbols=…&realtime=…` for the watchlist in mt-ui (the trading-ui project; the design uses both names) ([issue #80](https://github.com/manta-digital/trading-data/issues/80)).
- It delivers:
  - constants in `constants.py`: `AssetClass`, `QuoteStatus`, `QuoteBasis`, `API_MAX_QUOTE_SYMBOLS`, `QUOTE_LOOKBACK_DAYS`, `DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS`, `EXPECTED_SESSION_SEARCH_DAYS`. `data/universe/rebuild.py` switches to `AssetClass`;
  - `market/latest_quotes.py`: the three SQL statements (bars plus the known flag, splits, expected session);
  - `api_server/models/quotes.py`: `Quote`, `QuotesResponse`;
  - `api_server/quote_rows.py`: pure rules (status precedence, basis, split window, Decimal arithmetic, bad-data rows);
  - `api_server/routes/quotes.py`: parameters, symbol parsing, the `422` refusals, the executor call;
  - unit, integration and load tests; the OpenAPI artifact; `docs/api/reference.md` and `docs/api/agents.md` sections; four 180-arch amendments; the `queries.py` docstring sentence.
- Design reference: the slice design (`lld` above). Decisions are cited by number with their subject, e.g. "D2 (split-only previous close)". The SQL in D1 and D8, the status table in D3, and the API Contract section are the contract. Implement them; do not restate them.
- No migration, no schema change. `daily_ohlcv`, `instruments`, `splits` and `trading_sessions` are read as they are.
- Effort: 2/5. One task file, one slice branch: `191-slice.batch-latest-quotes-for-watchlists`, created from `main` before Task 0 (Git Rules, slice implementation steps; not a task).
- Conventions:
  - Run pytest with `MT_TIMESCALE_TEST_URL` exported from `.env` (quotes stripped). Integration tests use `migrated_db` / `ephemeral_db` only. Tests never read the production URL variable.
  - The migrated test database already holds NYSE and NASDAQ `trading_sessions` through 2028 and no `instruments` rows (the index-symbols migration only renames existing rows). Tests never insert `trading_sessions` rows (they collide), and seed every instrument they need, equity or index, under test-only symbols (e.g. a `Q191` prefix). `instruments` requires `canonical_id` (unique), `venue` and `asset_class`; give every seeded row its own `canonical_id`, including two rows that share a symbol.
  - Run mypy in **one** invocation over `src/manta_trading`, `test/kalshi_support`, `test/unit/api_server/`, the universe rebuild unit tests, `test/integration/api_server/`, `test/integration/test_api_docs_examples.py` and `test/load/` (narrower runs give false errors). Task 0 and Task 8 use this same path list.
  - Format and fix only the files you touched (`ruff format <files>`, `ruff check --fix <files>`), then check `git diff` for unrelated deletions before each commit.
  - Building the app in tests: unit tests use a fixture like `test_app` in `test/unit/api_server/test_bars.py` (`create_app()`, a sentinel `app.state.db_pool`, `dependency_overrides[get_db_pool]`); the lifespan is not entered. Integration tests use `with TestClient(create_app(db_url=...)) as client:`, as the call sites of `_client` in `test/integration/test_api_docs_examples.py` do (`with _client(migrated_db) as client:`), so the lifespan opens the pool. The load test builds its client as Task 7 says. A bare `TestClient(...)` without `with` has no pool and fails in `get_db_pool`.
  - Every SQL bound is an aware UTC `datetime`. Ad hoc production SQL needs `SET timezone = 'UTC'` (the session default is America/Denver).
  - Production URL, for the read-only work in Tasks 2 and 5 only: in one shell, `export MT_TIMESCALE_DB_URL` from the `MT_TIMESCALE_DB_URL=` line of `sudo cat /etc/manta-trading.env` (quotes stripped) inside a single command substitution, so neither the file nor the URL is printed. Never `echo` it, write it to `.env` or any file, or paste it into a note. `unset` it and close the shell when done.
  - No `try/except` in the route or the read (D9, failure modes). The app-level handlers turn `QueryCanceled` into `504` and anything else into a sanitized `500`.
- Known pre-existing failures (do not investigate unless they change; re-run a failure in isolation first):
  - integration tier flakes: the priority1 list mismatch, the rebuild_orchestrator INDX venue test, the "tuple concurrently deleted" race, and setup errors under concurrent database churn;
  - `test_policy_advances_head.py`: its two unaided tests always fail on the test cluster, which has no TimescaleDB scheduler;
  - migration 051/052 tests: `chain_ends_at_052` and the pre-167 cagg budget;
  - load tier: the 921 session-mass tests (3), the API status latency test, and the 188 Kalshi ceiling tests (2). Run only the 191 load test, not the full tier.
- After implementation (Phase 7, not tasks here): code review, the release, the design's "Production check after release", and telling mt-ui the shape.
- Next planned slice: none left in `180-slices.data-serving-api.md`; 191 is its last entry.

## Tasks

### Task 0: Baseline (effort 1)

- [x] **Record the pre-change state of the touched area**
  - [x] Run `test/unit/api_server/`, the universe rebuild unit tests (`grep -rl rebuild test/unit` to find them), and `test/integration/test_api_docs_examples.py`.
  - [x] Run `uv run python scripts/check_api_docs.py --check` and `uv run python scripts/dump_openapi.py --check`.
  - [x] Run mypy exactly as the Conventions describe (the full path list), before Task 1 changes anything.
  - [x] Write the pass/fail counts, both exit codes and the mypy error count as a note under this task. Any failure here is pre-existing and must not be blamed on this slice.

> **Baseline (2026-12-02, main at a76c7501).** Unit (`test/unit/api_server/`, `test/unit/universe/`, `test_data_instruments_populate_delisted_dates.py`): 580 passed. `test_api_docs_examples.py`: 15 passed, 1 setup error (`test_hand_written_422_uses_the_other_shape`; passes alone, the known concurrent-DB-churn flake). `check_api_docs.py --check`: exit 0. `dump_openapi.py --check`: exit 1, pre-existing: the committed artifact's `info.version` is `0.27.6`, the package is `0.28.3`; nothing else differs. Task 4 regenerates it. mypy: the single invocation in the Conventions cannot run (`Duplicate module named "api_server"`: `test/unit/api_server` and `test/integration/api_server` both have `__init__.py`), so it runs as two, each with `src/manta_trading` and `test/kalshi_support`: **A** (+ unit paths + `test/load/`) 89 errors in 17 files; **B** (+ integration paths) 84 errors in 16 files.

### Task 1: Constants and calendar guard tests (effort 2)

- [x] **Add the slice's constants to `constants.py`** (design Architecture table, Constants row)
  - [x] `AssetClass` StrEnum with `EQUITY = "equity"` and `INDEX = "index"`, beside the existing enums.
  - [x] `QuoteStatus` StrEnum: `OK = "ok"`, `REALTIME_UNAVAILABLE = "realtime_unavailable"`, `NO_RECENT_CLOSE = "no_recent_close"`, `UNKNOWN_SYMBOL = "unknown_symbol"` (D3).
  - [x] `QuoteBasis` StrEnum with one member, `DAILY_CLOSE = "daily_close"` (D3). Its docstring says "raw latest close, split-adjusted previous close" (D2, third price basis).
  - [x] Plain `int` constants, each with a short docstring stating its unit:
    1. `API_MAX_QUOTE_SYMBOLS = 100` (D5).
    2. `QUOTE_LOOKBACK_DAYS = 31` (D1, D3 `no_recent_close`).
    3. `DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS = 9` (D8). Its docstring repeats the evidence in two lines: the 2026-11-19 production measurement (first rows 3.6 h after a 21:00 UTC close, complete by about 01:35 UTC), and that `MINUTE_PROVIDER_PUBLICATION_LAG` does not apply.
    4. `EXPECTED_SESSION_SEARCH_DAYS = 14` (D8).
  - [x] None are `timedelta`. Callers wrap them in `timedelta(...)` where they are used, so the doc gate's `<!-- from: -->` markers can match the plain values.
- [x] **Switch `data/universe/rebuild.py` to `AssetClass`**: the `"equity"` / `"index"` literals at the `asset_class` assignment become `AssetClass.EQUITY` / `AssetClass.INDEX`. The written values do not change.
- [x] **Constants tests**
  - [x] A unit test pins the wire values of `AssetClass`, `QuoteStatus` and `QuoteBasis` (they are API contract and stored data).
  - [x] The universe rebuild unit tests from Task 0 pass with the same counts.

- [x] **Calendar identity and equity-calendar test** (D8, one calendar): in a new `test/integration/api_server/test_quotes_calendar.py` on `migrated_db`. Over the populated `trading_sessions` range it asserts:
  1. the NYSE and NASDAQ session rows (`session_date`, open, close) are identical;
  2. every `instruments` row with `asset_class = AssetClass.EQUITY` has a non-null `trading_calendar_id` in `US_EQUITY_CALENDAR_IDS` (`market/schema/nyse_calendar_history.py`). A NULL counts as a failure; write the check so NULL cannot slip through `IN`/`NOT IN`. Seed two test-only equity instruments the way the rebuild writes them, so the assertion is not vacuous.
  - It does not repeat `test_migration_nyse_session_bounds.py`, which checks bounds, not identity.
- [x] **Allowance guard test** (D8, the guard test), in the same file on `migrated_db`, reading every NYSE `trading_sessions` row:
  - [x] close + `DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS` is at or after the first `DAILY_PASS_FIRING_TIMES_UTC` firing after that close, plus one hour;
  - [x] close + allowance is before the *second* firing after that close;
  - [x] firings are computed from `DAILY_PASS_FIRING_TIMES_UTC` itself, never from literal times.
- [x] Both tests pass.

**Commit**: `feat: add quote constants and calendar guard tests`

### Task 2: Read module `market/latest_quotes.py` (effort 3)

- [x] **Implement `read_latest_quotes(conn, symbols, now)`** (design Architecture table, Read row; Data Flow step 2)
  - [x] Returns frozen dataclasses of raw results with no presentation logic, defined in this module:
    1. `RawBar(session_date: date, close: Decimal, volume: int)`;
    2. `SymbolRead(symbol: str, known: bool, bars: tuple[RawBar, ...])`, with at most two bars, newest first;
    3. `LatestQuotesRead(symbols: tuple[SymbolRead, ...], splits: tuple[Split, ...], expected_session_date: date | None)`, `symbols` in request order, `splits` as `Split` from `data/adjustment/k_factor.py`.
  - [x] Prices and ratios stay `Decimal`, as psycopg returns them.
  - [x] Bars statement exactly as D1 (bars and known symbols in one statement): `known` is an `EXISTS`, never a join; `asset_class` is bound as `AssetClass.EQUITY`; `since = now - timedelta(days=QUOTE_LOOKBACK_DAYS)`; the session date uses `AT TIME ZONE 'UTC'`.
  - [x] Splits statement as D2 runs only when at least one symbol has two bars, with `earliest_previous` the oldest previous-session date among those symbols and `latest` the newest session date. Per-symbol window filtering is `quote_rows`' job.
  - [x] Expected-session statement as D8, with `calendar = US_EQUITY_CALENDAR_ID`, `cutoff = now - timedelta(hours=DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS)`, `floor = now - timedelta(days=EXPECTED_SESSION_SEARCH_DAYS)`.
  - [x] All statements run on the one connection passed in. No `realtime` parameter. No `try/except`.
- [x] **Read unit tests** (fake connection and cursor that record statements and parameters)
  - [x] `since`, `cutoff` and `floor` are bound as aware UTC `datetime`s at the right offsets from `now`.
  - [x] The splits statement is not issued when no symbol has two bars, and is issued once with the right `earliest_previous` and `latest` otherwise.
- [x] **Measure D1 on production, read-only** (D1, last bullet)
  - [x] Connect with the production URL as the Conventions describe.
  - [x] Take 100 equity symbols that have a `daily_ohlcv` bar in the last 31 days. If fewer than 100 qualify, use all that do and record the count.
  - [x] `SET timezone = 'UTC'`, then `EXPLAIN (ANALYZE, BUFFERS)` the D1 statement with those symbols and `since` bound as above, and time the D8 statement. SELECTs only.
  - [x] Record in the `latest_quotes.py` module docstring: the date, the symbol count, each statement's execution time, and whether chunk pruning limited the scan to recent `daily_ohlcv` chunks.

**Commit**: `feat: add batched latest quotes read`

### Task 3: Response models and rules (effort 3)

- [x] **Implement `Quote` and `QuotesResponse` in `api_server/models/quotes.py`** (API Contract section)
  - [x] `Quote` fields in contract order: `symbol`, `status` (`QuoteStatus`), `basis` (`QuoteBasis | None`), `session_date`, `previous_session_date`, `close`, `previous_close`, `change`, `change_pct` (`float | None`), `volume` (`int | None`).
  - [x] Price fields are floats on the wire; the model accepts the quantized `Decimal`s from `quote_rows` and converts (D2, Decimal arithmetic).
    > quote_rows converts each quantized Decimal to float as it builds the row (float(Decimal("228.4100")) == 228.41), which keeps the model's float fields typed without type-ignores; the wire value is the same.
  - [x] `QuotesResponse`: `expected_session_date: date | None`, `count: int`, `quotes: list[Quote]`.
- [x] **Model unit tests**
  - [x] A null-price row serializes every nullable field as `null` (not omitted).
  - [x] `Decimal("228.4100")` serializes as `228.41`.

- [x] **Implement the pure rules in `api_server/quote_rows.py`** (design Architecture table, Rules row). No database, no I/O beyond one WARNING log line per bad row.
  - [x] Entry function `build_quotes(read: LatestQuotesRead, realtime: bool) -> list[Quote]`, in request order.
  - [x] Status precedence exactly as D3, first match wins: `UNKNOWN_SYMBOL` → `NO_RECENT_CLOSE` → `REALTIME_UNAVAILABLE` → `OK`. `basis` is `QuoteBasis.DAILY_CLOSE` on filled rows, `None` on null-price rows.
  - [x] Split window per symbol: keep the `Split`s with `previous_session_date < ex_date <= session_date` (D2). Pass only those to `compute_k_factor(symbol, previous_session_date, splits=<in-window Splits>, dividends=(), prev_closes={})` (design Architecture table, Split factor row). Dividends are never applied.
  - [x] Bad data stays on its row (D2): before calling `compute_k_factor`, check the previous close is positive and every in-window split ratio is positive. If not, serve the row with its own `close`, `session_date` and `volume`, null `previous_close`, `previous_session_date`, `change`, `change_pct`, and log one WARNING naming the symbol and the reason.
  - [x] A one-bar symbol is a filled row with the same four fields null.
  - [x] Decimal arithmetic in the D2 order, each step quantized to `Decimal("0.0001")` with `ROUND_HALF_EVEN`: adjusted previous close, then `change` from the quantized previous close, then `change_pct`. The quantum and rounding mode are defined once (module constant).
- [x] **Rules unit tests** (hand-built read results, no database)
  - [x] Every status and the precedence: an unknown symbol with `realtime=True` is `unknown_symbol`; a known symbol with no bar and `realtime=True` is `no_recent_close`.
  - [x] Split window: a split inside is applied; one dated on or before the previous session is not; one dated after the latest session is not; two splits in one window multiply.
  - [x] `compute_k_factor` is called with only the in-window splits (patch it and assert its `splits` argument).
  - [x] Decimal rounding with a 3-for-1 split: expected `previous_close`, `change` and `change_pct` worked by hand and written as literal `Decimal`s.
  - [x] Bad-data rows: non-positive previous close, non-positive split ratio, one bar. Each gives the null fields above; the first two log one WARNING containing the symbol (`caplog`).

**Commit**: `feat: add quote models and row rules`

### Task 4: Route `api_server/routes/quotes.py` (effort 3)

- [x] **Symbol parser** (Data Flow step 1, D5): a pure function in the route module. Split on commas, trim, drop empties and duplicates, keep request order, keep case.
- [x] **Route `GET /api/v1/quotes`**
  - [x] `symbols: str` is a required query parameter; `realtime: bool = False`. Both appear in the schema with descriptions.
  - [x] More than one `symbols` key (from `request.query_params.getlist("symbols")`), nothing left after parsing, or more than `API_MAX_QUOTE_SYMBOLS` distinct symbols → `422` via `HTTPException`, so the body is `{"error": ...}`. The over-cap message names the cap and the count received. All before any database work.
  - [x] Depend on `get_db_pool` as `routes/kalshi_timeseries.py` does (`pool: Annotated[ConnectionPool[...], Depends(get_db_pool)]`), so no connection is held during parsing. Take `now = datetime.now(UTC)` once. One `loop.run_in_executor` call checks out one connection with `pool.connection()` and runs `read_latest_quotes`. Back on the loop, call `build_quotes(read, realtime)`.
  - [x] `response_model=QuotesResponse`; return the model instance (D6, response declarations).
  - [x] Declare the `504` with the quotes-specific description "the database did not answer in time; retry later" (D6): a copy of `GATEWAY_TIMEOUT_RESPONSE` (`models/responses.py`) with the description replaced. The shared constant and `/bars`' description do not change. The `422` declaration matches the other routes' (`test_openapi_error_contract.py` shows the expected `anyOf`).
  - [x] Register the router in `app.py` beside the other `include_router` calls. No `try/except` (D9).
- [x] **`queries.py` docstring**: the sentence saying instrument SQL lives in the route layer names the exception (`market/latest_quotes.py`, per 180-arch's Thin Wrapper rule) and notes that `symbol_exists` counts any instrument row while quotes counts only equities.
- [x] **OpenAPI artifact**: run `uv run python scripts/dump_openapi.py`; `EXPECTED_ARTIFACT_PATH_COUNT` in `test/unit/api_server/test_openapi_artifact.py` goes from 27 to 28; `dump_openapi.py --check` exits 0.
- [x] **Route unit tests** (`TestClient`, `read_latest_quotes` patched)
  - [x] Parser: whitespace, empties, duplicates, order, case kept (`aapl` stays `aapl`).
  - [x] Every `422`: repeated `symbols` key, nothing left after trimming, 101 distinct symbols (message names 100 and 101), each with `{"error": ...}`; missing `symbols` key and `realtime=maybe` each with FastAPI's `{"detail": [...]}`. The patched read is not called on any of them.
  - [x] Exactly 100 distinct symbols (with duplicates beyond that) is accepted.
  - [x] A driven `psycopg.errors.QueryCanceled` gives `504`. A driven non-database exception gives the sanitized `500`; that test builds `TestClient(app, raise_server_exceptions=False)`, otherwise the exception propagates into the test.
  - [x] `realtime=true` reaches `quote_rows` (rows come back `realtime_unavailable`).
  - [x] `/api/v1/quotes` added to the path list in `test_query_canceled.py::test_504_is_declared_on_every_data_route`.
  - [x] The schema's `504` description for quotes is the quotes-specific one; `/api/v1/bars/{symbol}`'s is unchanged.
- [x] `test/unit/api_server/` passes except `test_api_docs.py::test_gate_passes_on_the_committed_tree`, which runs the doc gate and fails until Task 5 documents the route. No commit here, so no commit leaves the unit suite red.

### Task 5: Reference and agent docs (effort 3)

- [x] **Capture real examples from production** (design Docs section, "Capturing the examples"), as one small shell script run once, outside the repo:
  1. `export MT_TIMESCALE_DB_URL` as the Conventions describe.
  2. Start `.venv/bin/mt serve --host 127.0.0.1 --port 8101` in the background (directly, not through `uv run`, so `$!` is the server's own PID) and keep its PID (loopback only, because the app allows CORS `*`; 8101 avoids the service's 8100). Set `trap 'kill $PID' EXIT` right after, so the server stops when the script exits normally or on an error. It does not run on SIGKILL; step 5 covers that.
  3. Poll `http://127.0.0.1:8101/api/v1/health` until it answers `200`, giving up after 30 seconds with an error, before the first capture.
  4. Capture these requests against `127.0.0.1:8101`: `symbols=AAPL,SPY,NOPE` (`ok` and `unknown_symbol` rows); `symbols=AAPL,SPY&realtime=true` (`realtime_unavailable`); `symbols=AAPL&symbols=SPY` (the `{"error": ...}` `422`); no `symbols` key (the `{"detail": [...]}` `422`).
  5. The script exits; the trap kills the server and the variable dies with the script's shell.
  - [x] Afterwards, `ss -ltn 'sport = :8101'` shows no listener. If one remains, `ss -ltnp 'sport = :8101'` names its PID; `kill` it and check again.
  - Every example in the docs is pasted from a captured response. If a capture fails, the example is not written; record the error under this task.
> Captured 2026-12-02. `NOPE` is a real ETF in the production registry with no bar in 31 days, so it returns `no_recent_close`, not `unknown_symbol`. The example uses `symbols=AAPL,NOPE,NOT-A-TICKER`, which shows all three row kinds. The design's "Production check after release" expects `NOPE` to be `unknown_symbol`; run that check with `NOT-A-TICKER` instead.
- [x] **`docs/api/reference.md`**: a quotes section covering every item in the design's Docs list:
  - [x] the route, every status and the precedence order, and `basis`;
  - [x] the split-only rule and how it differs from `/bars` `adjusted=true` and `adjusted=false`;
  - [x] that quotes counts only equities as known, where `/bars` accepts any instrument row;
  - [x] the difference from `/api/v1/status`'s `data_status` view (`LATE_BAR_GRACE_PERIOD`, D7), and that a watchlist uses `expected_session_date`;
  - [x] what a `null` expected session means: "the server's trading calendar is damaged; the rows are still current as of their `session_date`" (D8); the repair is a developer step, not an operator command: regenerate the missing rows with `populate_trading_sessions` (`data/base/session_population.py`; it returns rows and the caller inserts them, as migration 026 does). `mt data extend` cannot repair it;
  - [x] that the shared `504` body's advice to narrow a range or granularity does not apply to quotes;
  - [x] both `422` shapes and which cases produce each.
- [x] **`docs/api/agents.md`**: a matching quotes section with the same facts, in that file's terser style.
- [x] **Doc gate mechanics**, both files:
  - [x] the marker is `<!-- endpoint: /api/v1/quotes` with `params: symbols:string, realtime:boolean` and `errors: 200, 422, 504`, as the design lists (the gate requires `name:type`; `500` is left out because no route declares it), following the `/api/v1/symbols` marker's layout;
  - [x] `API_MAX_QUOTE_SYMBOLS`, `QUOTE_LOOKBACK_DAYS` and `DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS` carry `<!-- from: manta_trading.constants.… -->` markers;
  - [x] every example sits in a ```` ```sh ```` fence whose first line starts with `curl ` and is followed by `*Captured YYYY-MM-DD` within 2000 characters (the capture-date test's lookahead); keep captured output compact, e.g. a two-row response, so the date line stays inside it. Another fence tag (`bash`, `shell`) is not seen by the capture-date test in `test_api_docs_examples.py`, which matches only `sh` fences.
- [x] `uv run python scripts/check_api_docs.py --check` exits 0, and all of `test/unit/api_server/` passes.

**Commit**: `feat: add GET /api/v1/quotes with reference and agent docs`

### Task 6: End-to-end integration tests (effort 2)

- [x] **Quotes through `TestClient`** on `migrated_db` (app built as the Conventions describe), new file under `test/integration/api_server/`. Seed `instruments`, `daily_ohlcv` and `splits` under test-only symbols, with bars dated on recent sessions from the migrated calendar:
  - [x] known equities return `ok` rows in request order with values equal to the seeded `daily_ohlcv`; `realtime=true` returns the same prices with `realtime_unavailable`;
  - [x] an unknown symbol and an index symbol (a test-only `instruments` row seeded with `asset_class = AssetClass.INDEX`; the migrated database has none) each return one `unknown_symbol` row; a known equity with no bar in 31 days returns `no_recent_close`, also with `realtime=true`;
  - [x] a split ex-dated on the latest session puts the previous close on the post-split basis;
  - [x] a symbol with two `instruments` rows returns exactly one row;
  - [x] no session in the D8 window: in this throwaway database, delete the NYSE `trading_sessions` rows whose `session_close_utc` falls in the last `EXPECTED_SESSION_SEARCH_DAYS` days (allowed: the fixture created the database). The response has `expected_session_date: null` and still serves the rows with `200`.
- [x] **Envelope test** in `test/integration/test_api_docs_examples.py`, following its `test_*_shape` pattern: the quotes top-level keys (`expected_session_date`, `count`, `quotes`) and the row keys.
- [x] Both files pass.

**Commit**: `test: add quotes integration and envelope tests`

### Task 7: Load test `test/load/test_191_quotes_nfr.py` (effort 2)

- [x] **Fixture** in the test module: `migrated_db` (`test/conftest.py`), seeded with 100 test-only equities, each with two daily bars on the two latest closed sessions of the migrated calendar and at least one split inside its window. No `trading_sessions` inserts.
- [x] Client and timing as `test/load/test_187_api_nfr.py` builds them: `create_app(db_url=...)` on that database (never the production URL), entered with `app.router.lifespan_context(app)`, driven in-process through `httpx.ASGITransport`, each GET timed with `time.perf_counter()`.
- [x] Protocol: one warm-up 100-symbol request, discarded; then 10 sequential timed 100-symbol requests. Every response is `200` with 100 `ok` rows, and `statistics.median` of the 10 is under 500 ms (D9, latency target).
- [x] Run with `MT_RUN_LOAD_TESTS=1 uv run python scripts/run_tests.py load -- test/load/test_191_quotes_nfr.py`. It passes on the dedicated test-database machine.
- [x] Record the measured median and date in a comment beside the bound.
- Exception, no CI wiring task: CI runs no test tiers today (`.github/workflows/ci.yml` only publishes on tags), and GitHub runners cannot reach the LAN test cluster the load tier needs (`test/load/conftest.py`). Running the integration and load tiers against that cluster is [issue #32](https://github.com/manta-digital/trading-data/issues/32). This slice's gate is the run above.

**Commit**: `test: add 100-symbol quotes load test`

### Task 8: Full validation and architecture amendments (effort 1)

- [x] `ruff format` and `ruff check` are clean on every touched file; `git diff main` shows no unrelated deletions.
- [x] mypy, run as the Conventions describe, reports no more errors than the count recorded in Task 0.
> Two invocations (Task 0 note): A 89 errors, B 84 errors, both equal to the baseline.
- [x] `test/unit/` passes apart from the known pre-existing failures in the Context Summary.
- [x] `test/integration/api_server/` and `test/integration/test_api_docs_examples.py` pass.
- [x] `dump_openapi.py --check` and `check_api_docs.py --check` exit 0.
- [x] **180-arch amendments** in `user/architecture/180-arch.data-serving.md`, all four blocks in the design's "180-arch amendments" section (its "Architecture landed" line says three; four are listed and all four land):
  - [x] Error Handling, after the 404 line: the "Revised by slice 191" unknown-symbol-as-row paragraph.
  - [x] What This Does NOT Include, appended to "Aggregation or computation": the slice 191 exception.
  - [x] Why This Exists, after the adjustment paragraph: "A third basis (slice 191)".
  - [x] Endpoints: a new `### Quotes` map entry following the Kalshi (188) entry's pattern.

**Commit**: `docs: amend 180 architecture for quotes`
