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
projectState: 'Slice design committed after four reviews (latest CONCERNS, 9d35bbf3).
  The API has no batch quote call; a watchlist needs one /api/v1/bars request per
  symbol and computes the change itself (issue #80). Release 0.28.2 is on production.
  The OpenAPI artifact has 27 paths.'
dateCreated: 20261129
dateUpdated: 20261129
status: not_started
turns: 26
promptTokens: 1604568
cachedTokens: 1516344
cacheWriteTokens: 88176
completionTokens: 23541
durationSeconds: 591.1
costUsd: 1.47999
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 1.4799897
    completionTokens: 23541
---

# Tasks: Batch Latest Quotes for Watchlists

## Context Summary

- Working on slice 191. It adds `GET /api/v1/quotes?symbols=…&realtime=…` for mt-ui's watchlist ([issue #80](https://github.com/manta-digital/trading-data/issues/80)).
- It delivers:
  - constants in `constants.py`: `AssetClass`, `QuoteStatus`, `QuoteBasis`, `API_MAX_QUOTE_SYMBOLS`, `QUOTE_LOOKBACK_DAYS`, `DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS`, `EXPECTED_SESSION_SEARCH_DAYS`. `data/universe/rebuild.py` switches to `AssetClass`;
  - `market/latest_quotes.py`: the three SQL statements (bars plus the known flag, splits, expected session);
  - `api_server/models/quotes.py`: `Quote`, `QuotesResponse`;
  - `api_server/quote_rows.py`: pure rules (status precedence, basis, split window, Decimal arithmetic, bad-data rows);
  - `api_server/routes/quotes.py`: parameters, symbol parsing, the `422` refusals, the executor call;
  - unit, integration and load tests; the OpenAPI artifact; `docs/api/reference.md` and `docs/api/agents.md` sections; four 180-arch amendments; the `queries.py` docstring sentence; a CHANGELOG entry.
- Design reference: the slice design (`lld` above). Decisions are cited by number with their subject, e.g. "D2 (split-only previous close)". The SQL in D1 and D8, the status table in D3, and the API Contract section are the contract. Do not restate them; implement them.
- No migration, no schema change. `daily_ohlcv`, `instruments`, `splits` and `trading_sessions` are read as they are.
- Effort: 2/5. One task file, one slice branch: `191-slice.batch-latest-quotes-for-watchlists`.
- Conventions:
  - Run pytest with `MT_TIMESCALE_TEST_URL` exported from `.env` (quotes stripped). Integration tests use `migrated_db` / `ephemeral_db` only. Tests never read the production URL variable.
  - Run mypy with the src, kalshi_support and test paths in **one** invocation (narrower runs give false errors).
  - Format and fix only the files you touched (`ruff format <files>`, `ruff check --fix <files>`), then check `git diff` for unrelated deletions before each commit.
  - Date arithmetic is UTC. Every SQL bound is an aware UTC `datetime`. Ad hoc production SQL needs `SET timezone = 'UTC'` (the session default is America/Denver).
  - No `try/except` in the route or the read (D9, failure modes). The app-level handlers turn `QueryCanceled` into `504` and anything else into a sanitized `500`.
- Known pre-existing failures (do not investigate unless they change; re-run a failure in isolation first):
  - integration tier flakes: the priority1 list mismatch, the rebuild_orchestrator INDX venue test, the "tuple concurrently deleted" race, and setup errors under concurrent database churn;
  - `test_policy_advances_head.py`: its two unaided tests always fail on the test cluster, which has no TimescaleDB scheduler;
  - migration 051/052 tests: `chain_ends_at_052` and the pre-167 cagg budget;
  - load tier: the 921 session-mass tests (3), the API status latency test, and the 188 Kalshi ceiling tests (2). Run only the 191 load test, not the full tier.
- After implementation (Phase 7, not tasks here): code review, then the release, the production check in the design's "Production check after release" section, and telling mt-ui the shape.
- Next planned slice: none left in `180-slices.data-serving-api.md`; 191 is its last entry.

## Tasks

### Task 0: Baseline (effort 1)

- [ ] **Record the pre-change state of the touched area**
  - [ ] Run `test/unit/api_server/`, the universe rebuild unit tests (`grep -rl rebuild test/unit` to find them), and `test/integration/test_api_docs_examples.py`.
  - [ ] Run `uv run python scripts/check_api_docs.py --check` and `uv run python scripts/dump_openapi.py --check`.
  - [ ] Write the pass/fail counts and both exit codes as a note under this task. Any failure here is pre-existing and must not be blamed on this slice.

### Task 1: Constants (effort 1)

- [ ] **Add the slice's constants to `constants.py`** (design Architecture table, Constants row)
  - [ ] `AssetClass` StrEnum with `EQUITY = "equity"` and `INDEX = "index"`, placed beside the existing enums.
  - [ ] `QuoteStatus` StrEnum: `ok`, `realtime_unavailable`, `no_recent_close`, `unknown_symbol` (D3).
  - [ ] `QuoteBasis` StrEnum with one member, `daily_close` (D3). Its docstring says "raw latest close, split-adjusted previous close" (D2, third price basis).
  - [ ] Plain `int` constants, each with a short docstring stating its unit:
    1. `API_MAX_QUOTE_SYMBOLS = 100` (D5).
    2. `QUOTE_LOOKBACK_DAYS = 31` (D1, D3 `no_recent_close`).
    3. `DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS = 9` (D8). Its docstring repeats the evidence in two lines: the 2026-11-19 production measurement (first rows 3.6 h after a 21:00 UTC close, complete by about 01:35 UTC), and that `MINUTE_PROVIDER_PUBLICATION_LAG` does not apply.
    4. `EXPECTED_SESSION_SEARCH_DAYS = 14` (D8).
  - [ ] None are `timedelta`. Callers wrap them in `timedelta(...)` at the point of use, so the doc gate's `<!-- from: -->` markers can match the plain values.
- [ ] **Switch `data/universe/rebuild.py` to `AssetClass`**
  - [ ] The `"equity"` / `"index"` literals at the `asset_class` assignment become `AssetClass.EQUITY` / `AssetClass.INDEX`. The written values do not change.
  - [ ] `grep -rn "asset_class" src` shows no other comparison against those literals. If one exists, switch it too.
- [ ] **Constants tests**
  - [ ] A unit test pins the wire values of `AssetClass`, `QuoteStatus` and `QuoteBasis` (they are API contract and stored data).
  - [ ] The universe rebuild unit tests from Task 0 pass with the same counts.

### Task 2: Calendar and allowance guard tests (effort 2)

These guard D8's assumptions. They need only Task 1's constants and the migrated test database.

- [ ] **Calendar identity and equity-calendar test** (D8, one calendar)
  - [ ] New integration test under `test/integration/api_server/` on `migrated_db`. It asserts, over the populated `trading_sessions` range:
    1. the NYSE and NASDAQ session rows (`session_date`, open, close) are identical;
    2. every `instruments` row with `asset_class = AssetClass.EQUITY` has a `trading_calendar_id` in `US_EQUITY_CALENDAR_IDS` (`market/schema/nyse_calendar_history.py`). Seed equity instruments the way the rebuild writes them if the migrated database has none, so the assertion is not vacuous.
  - [ ] It does not repeat `test_migration_nyse_session_bounds.py`, which checks bounds, not identity.
- [ ] **Allowance guard test** (D8, the guard test)
  - [ ] For every NYSE session in the test calendar: close + `DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS` is at or after the first `DAILY_PASS_FIRING_TIMES_UTC` firing after that close, plus one hour.
  - [ ] For every NYSE session: close + allowance is before the *second* firing after that close.
  - [ ] Firings are computed from `DAILY_PASS_FIRING_TIMES_UTC` itself, never from literal times, so a schedule change re-runs the check.
  - [ ] Sanity check, then revert: temporarily setting the allowance to 2 fails the first assertion, and setting it to 17 fails the second. Note both results under this task.
- [ ] Both tests pass.

**Commit**: `feat: add quote constants and calendar guard tests`

### Task 3: Read module `market/latest_quotes.py` (effort 3)

- [ ] **Implement `read_latest_quotes(conn, symbols, now)`** (design Architecture table, Read row; Data Flow step 2)
  - [ ] Returns a frozen dataclass of raw results with no presentation logic: per symbol in request order, the `known` flag and up to two bars (`session_date`, `close`, `volume`); the in-window split rows (`symbol`, `ex_date`, `ratio_to`, `ratio_from`); and `expected_session_date: date | None`. Prices and ratios stay `Decimal`, as psycopg returns them.
  - [ ] Bars statement exactly as D1 (bars and known symbols in one statement): `known` is an `EXISTS`, never a join; `asset_class` is bound as `AssetClass.EQUITY`; `since = now - timedelta(days=QUOTE_LOOKBACK_DAYS)` is bound as an aware UTC `datetime`; the session date uses `AT TIME ZONE 'UTC'`.
  - [ ] Splits statement as D2 runs only when at least one symbol has two bars. `earliest_previous` is the oldest previous-session date among those symbols, `latest` the newest session date. The read does no per-symbol window filtering; that is `quote_rows`' job.
  - [ ] Expected-session statement as D8, with `calendar = US_EQUITY_CALENDAR_ID`, `cutoff = now - timedelta(hours=DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS)` and `floor = now - timedelta(days=EXPECTED_SESSION_SEARCH_DAYS)`, both aware UTC.
  - [ ] All statements run on the one connection passed in. No `realtime` parameter, because it changes no SQL. No `try/except`.
  - [ ] `now` that is naive or not UTC raises `ValueError` (fail explicitly, never silently convert).
  - [ ] Module stays under ~300 lines; SQL strings are module constants with a one-line docstring each.
- [ ] **Read unit tests** (fake connection and cursor that record statements and parameters)
  - [ ] `since`, `cutoff` and `floor` are bound as aware UTC `datetime`s with the right offsets from `now`.
  - [ ] The splits statement is not issued when no symbol has two bars, and is issued once with the right `earliest_previous` and `latest` otherwise.
  - [ ] A naive `now` raises.
- [ ] **Read integration tests** on `migrated_db`, seeding `instruments`, `daily_ohlcv`, `splits` and `trading_sessions` directly:
  - [ ] Results come back in request order, with at most two bars per symbol, newest first.
  - [ ] A bar older than `QUOTE_LOOKBACK_DAYS` is excluded; one just inside is included.
  - [ ] An index instrument and an absent symbol both read `known = false`.
  - [ ] Session dates are correct with the connection's session timezone set to `America/Denver` (the `AT TIME ZONE 'UTC'` rule).
  - [ ] Splits outside the `earliest_previous`/`latest` span are not returned.
  - [ ] Expected session: a session that closed less than the allowance ago is not chosen; with no session closed in the window the value is `None`.

**Commit**: `feat: add batched latest quotes read`

### Task 4: Production measurement of the bars statement (effort 1)

- [ ] **Measure D1 on production, read-only** (D1, last bullet)
  - [ ] In one shell only, read the production URL with `sudo cat /etc/manta-trading.env` (an allowed sudo rule). Never write it to `.env` or any file.
  - [ ] Pick 100 real equity symbols with recent bars (`SELECT symbol FROM instruments WHERE asset_class = 'equity' ... LIMIT 100` joined to recent `daily_ohlcv`).
  - [ ] Run `SET timezone = 'UTC'`, then `EXPLAIN (ANALYZE, BUFFERS)` on the D1 statement with those symbols and `since` bound as in Task 3. Also time the D8 statement. Both are SELECTs only.
  - [ ] Record in the `latest_quotes.py` module docstring: the date, the symbol count, the execution time of each statement, and whether chunk pruning limited the scan to recent `daily_ohlcv` chunks.
  - [ ] If the bars statement takes more than 200 ms on production, write the plan under this task. It is a finding for the load-test bound in Task 8, not a reason to change the SQL in this task.

**Commit**: `docs: record production timing of the latest quotes statements`

### Task 5: Response models `api_server/models/quotes.py` (effort 1)

- [ ] **Implement `Quote` and `QuotesResponse`** (API Contract section)
  - [ ] `Quote` fields in contract order: `symbol`, `status` (`QuoteStatus`), `basis` (`QuoteBasis | None`), `session_date`, `previous_session_date`, `close`, `previous_close`, `change`, `change_pct` (`float | None`), `volume` (`int | None`).
  - [ ] Price fields are floats on the wire. The model accepts the quantized `Decimal`s from `quote_rows` and converts (D2, Decimal arithmetic: "The response model converts to float").
  - [ ] `QuotesResponse`: `expected_session_date: date | None`, `count: int`, `quotes: list[Quote]`.
  - [ ] Field descriptions name what each value means (e.g. `basis`: raw latest close against a split-adjusted previous close), so the published schema documents itself.
- [ ] **Model unit tests**
  - [ ] A null-price row serializes every nullable field as `null` (not omitted).
  - [ ] `Decimal("228.4100")` serializes as `228.41`.
  - [ ] The serialized key order of `Quote` matches the API Contract example.

### Task 6: Rules `api_server/quote_rows.py` (effort 3)

- [ ] **Implement the pure rules** (design Architecture table, Rules row). No database, no I/O beyond one WARNING log line per bad row.
  - [ ] One entry function takes Task 3's read result and `realtime: bool` and returns `list[Quote]` in request order.
  - [ ] Status precedence exactly as D3, first match wins: `unknown_symbol` → `no_recent_close` → `realtime_unavailable` → `ok`. `basis` is `QuoteBasis.DAILY_CLOSE` on filled rows, `None` on null-price rows.
  - [ ] Split window per symbol: keep splits with `previous_session_date < ex_date <= session_date` (D2). Pass only those to `compute_k_factor(symbol, previous_session_date, splits=<in-window>, dividends=(), prev_closes={})` (design Architecture table, Split factor row). Dividends are never applied.
  - [ ] Bad data stays on its row (D2): before calling `compute_k_factor`, check the previous close is positive and every in-window split ratio is positive. If not, serve the row with its own `close`, `session_date` and `volume`, null `previous_close`, `previous_session_date`, `change`, `change_pct`, and log one WARNING naming the symbol and the reason.
  - [ ] A one-bar symbol is an `ok` (or `realtime_unavailable`) row with the same four fields null.
  - [ ] Decimal arithmetic in the D2 order, each step quantized to `Decimal("0.0001")` with `ROUND_HALF_EVEN`: adjusted previous close, then `change` from the quantized previous close, then `change_pct`. The quantum and rounding mode are defined once (module constant), not repeated.
  - [ ] Functions stay under ~50 lines each.
- [ ] **Rules unit tests** (hand-built read results, no database)
  - [ ] Every status, and the precedence: an unknown symbol with `realtime=True` is `unknown_symbol`; a known symbol with no bar and `realtime=True` is `no_recent_close`.
  - [ ] Split window: a split inside is applied; one dated on or before the previous session is not; one dated after the latest session is not; two splits in one window multiply.
  - [ ] `compute_k_factor` is called with only the in-window splits (patch it and assert its `splits` argument), so a split after the latest session never reaches it.
  - [ ] Decimal rounding with a 3-for-1 split: expected `previous_close`, `change` and `change_pct` worked by hand and written as literal `Decimal`s in the test.
  - [ ] Bad-data rows: non-positive previous close, non-positive split ratio, and one bar. Each gives the null fields above, and the first two log one WARNING containing the symbol (`caplog`).
  - [ ] `basis` is set exactly on filled rows.

**Commit**: `feat: add quote models and row rules`

### Task 7: Route `api_server/routes/quotes.py` (effort 3)

- [ ] **Symbol parser** (Data Flow step 1, D5): a pure function in the route module. Split on commas, trim, drop empties and duplicates, keep request order, keep case. Returns the list; the route raises the `422`s.
- [ ] **Route `GET /api/v1/quotes`**
  - [ ] `symbols: str` is a required query parameter; `realtime: bool = False`. Both appear in the schema with descriptions.
  - [ ] More than one `symbols` key (from `request.query_params.getlist("symbols")`) → `422` `{"error": ...}`. Nothing left after parsing → `422`. More than `API_MAX_QUOTE_SYMBOLS` distinct symbols → `422` naming the cap and the count received. All before any database work. Use `HTTPException`, as the other routes' hand-written refusals do, so the body is `{"error": ...}`.
  - [ ] Take `now = datetime.now(UTC)` once. One `loop.run_in_executor` call on one pooled connection from `deps.get_db_pool` runs `read_latest_quotes`; follow the pattern in `routes/symbols.py`. Back on the loop, pass the result and `realtime` to `quote_rows`.
  - [ ] `response_model=QuotesResponse`; return the model instance (D6, response declarations).
  - [ ] Declare the `504` with the quotes-specific description "the database did not answer in time; retry later" (D6). Build it from `GATEWAY_TIMEOUT_RESPONSE` in `models/responses.py` with the description replaced; do not change the shared constant or `/bars`' description. The `422` declaration must match the other routes' (`test_openapi_error_contract.py` shows the expected `anyOf`).
  - [ ] Register the router in `app.py` beside the other `include_router` calls.
  - [ ] No `try/except` (D9).
- [ ] **`queries.py` docstring**: the sentence saying instrument SQL lives in the route layer names the exception (`market/latest_quotes.py`, per 180-arch's Thin Wrapper rule) and notes that `symbol_exists` counts any instrument row while quotes counts only equities.
- [ ] **OpenAPI artifact**: run `uv run python scripts/dump_openapi.py`; `EXPECTED_ARTIFACT_PATH_COUNT` in `test/unit/api_server/test_openapi_artifact.py` goes from 27 to 28; `dump_openapi.py --check` exits 0.
- [ ] **Route unit tests** (`TestClient`, `read_latest_quotes` patched)
  - [ ] Parser: whitespace, empties, duplicates, order, case kept (`aapl` stays `aapl`).
  - [ ] Every `422`: repeated `symbols` key, nothing left after trimming, 101 distinct symbols (message names 100 and 101), each with `{"error": ...}`; missing `symbols` key and `realtime=maybe` each with FastAPI's `{"detail": [...]}`.
  - [ ] Exactly 100 distinct symbols (with duplicates beyond that) is accepted.
  - [ ] No database call happens on any `422` (the patched read is not called).
  - [ ] A driven `psycopg.errors.QueryCanceled` from the read gives `504`; a driven non-database exception gives the sanitized `500`.
  - [ ] `realtime=true` reaches `quote_rows` (rows come back `realtime_unavailable`).
  - [ ] `/api/v1/quotes` added to the path list in `test_query_canceled.py::test_504_is_declared_on_every_data_route`.
  - [ ] The schema's `504` description for quotes is the quotes-specific one, and `/api/v1/bars/{symbol}`'s is unchanged.
- [ ] `test/unit/api_server/` passes, with only the new tests added to the Task 0 counts.

**Commit**: `feat: add GET /api/v1/quotes`

### Task 8: End-to-end integration tests (effort 2)

- [ ] **Quotes through `TestClient`** on `migrated_db` (`create_app(db_url=...)`), new file under `test/integration/api_server/`, seeding the four tables directly:
  - [ ] Seeded rows end to end: known equities return `ok` rows in request order with values equal to the seeded `daily_ohlcv`; `realtime=true` returns the same prices with `realtime_unavailable`.
  - [ ] An unknown symbol and an index symbol each return one `unknown_symbol` row; a known equity with no bar in 31 days returns `no_recent_close`, also with `realtime=true`.
  - [ ] A split ex-dated on the latest session puts the previous close on the post-split basis.
  - [ ] A symbol with two `instruments` rows returns exactly one row.
  - [ ] With no calendar session in the D8 window, `expected_session_date` is `null` and the rows are still served with `200`.
- [ ] **Envelope test** in `test/integration/test_api_docs_examples.py`, following its existing `test_*_shape` pattern: assert the quotes top-level keys (`expected_session_date`, `count`, `quotes`) and the row keys.
- [ ] Both files pass.

**Commit**: `test: add quotes integration and envelope tests`

### Task 9: Load test `test/load/test_191_quotes_nfr.py` (effort 2)

- [ ] **Fixture**: seeds 100 equities on an `ephemeral_db` (migrated as other load fixtures do), each with two recent daily bars, at least one split inside a window, and NYSE sessions around `now`. Put it in the test module, not `test/load/conftest.py`, unless another test needs it.
- [ ] The app is built with `create_app(db_url=...)` on that database, never the production URL.
- [ ] Repeated sequential 100-symbol requests; assert every response is `200` with 100 `ok` rows, and the median is under 500 ms (D9, latency target).
- [ ] Run with `MT_RUN_LOAD_TESTS=1 uv run python scripts/run_tests.py load -- test/load/test_191_quotes_nfr.py`. It passes on the dedicated test-database machine.
- [ ] Record the measured median in a comment beside the bound, with the date.

**Commit**: `test: add 100-symbol quotes load test`

### Task 10: Full validation (effort 1)

- [ ] `ruff format` and `ruff check` are clean on every touched file; `git diff main` shows no unrelated deletions.
- [ ] mypy (src, kalshi_support and test paths, one invocation) reports no new errors against Task 0's tree.
- [ ] `test/unit/` passes apart from the known pre-existing failures listed in the Context Summary.
- [ ] `test/integration/api_server/`, `test/integration/test_api_docs_examples.py`, and the Task 2 tests pass.
- [ ] `dump_openapi.py --check` exits 0.

### Task 11: Reference and agent docs (effort 3)

- [ ] **Capture real examples from production** (Docs section, "Capturing the examples"), in one shell:
  1. Read the production URL with `sudo cat /etc/manta-trading.env` and export `MT_TIMESCALE_DB_URL` for this shell only. Nothing is written to `.env`.
  2. `uv run mt serve --host 127.0.0.1 --port 8101` (loopback only; 8101 avoids the service's 8100).
  3. Capture each example with `curl`, stop the server, close the shell.
  - Every example in the docs is pasted from a captured response. If a capture fails, the example is not written; record the error under this task.
- [ ] **`docs/api/reference.md`**: a `<!-- endpoint: /api/v1/quotes -->` section covering every item in the design's Docs list:
  - [ ] the route, every status and the precedence order, and `basis`;
  - [ ] the split-only rule and how it differs from `/bars` `adjusted=true` and `adjusted=false`;
  - [ ] that quotes counts only equities as known, where `/bars` accepts any instrument row;
  - [ ] the difference from `/api/v1/status`'s `data_status` view (`LATE_BAR_GRACE_PERIOD`, D7) and that a watchlist uses `expected_session_date`;
  - [ ] what a `null` expected session means: "the server's trading calendar is damaged; the rows are still current as of their `session_date`" (D8), and that the repair is `populate_trading_sessions`, not `mt data extend`;
  - [ ] that the shared `504` body's advice to narrow a range or granularity does not apply to quotes;
  - [ ] both `422` shapes and which cases produce each.
- [ ] **`docs/api/agents.md`**: a matching `<!-- endpoint: /api/v1/quotes -->` section with the same facts, in that file's terser style.
- [ ] **Doc gate mechanics** in both files: the section lists parameters `symbols` and `realtime` and statuses `200`, `422`, `504` (not `500`; no route declares it). `API_MAX_QUOTE_SYMBOLS`, `QUOTE_LOOKBACK_DAYS` and `DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS` carry `<!-- from: manta_trading.constants.… -->` markers. Every `curl` block is followed by `*Captured YYYY-MM-DD` with the capture date.
- [ ] `uv run python scripts/check_api_docs.py --check` exits 0, and `test/integration/test_api_docs_examples.py` passes (its curl-block and capture-date tests read these files).

**Commit**: `docs: document GET /api/v1/quotes in the API reference and agent guide`

### Task 12: Architecture amendments and CHANGELOG (effort 1)

- [ ] **180-arch amendments** in `user/architecture/180-arch.data-serving.md`, text as given in the design's "180-arch amendments" section:
  - [ ] Error Handling, after the 404 line: the "Revised by slice 191" unknown-symbol-as-row paragraph.
  - [ ] What This Does NOT Include, appended to "Aggregation or computation": the slice 191 exception.
  - [ ] Why This Exists, after the adjustment paragraph: "A third basis (slice 191)".
  - [ ] Endpoints: a new `### Quotes` map entry following the Kalshi (188) entry's pattern.
  - [ ] Code Location tree: add `routes/quotes.py`, `models/quotes.py` and `quote_rows.py` under `api_server/`, and note `market/latest_quotes.py`.
- [ ] **CHANGELOG** `[Unreleased]`: an `### Added` entry, written from the user's side, saying a watchlist can now get last close, previous close, change and volume for up to 100 stocks and ETFs in one call, with a pointer to the reference section.
- [ ] `check_api_docs.py --check` still exits 0.

**Commit**: `docs: amend 180 architecture for quotes and add changelog entry`
