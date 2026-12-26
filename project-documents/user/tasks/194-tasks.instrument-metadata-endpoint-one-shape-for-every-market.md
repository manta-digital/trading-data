---
docType: tasks
slice: instrument-metadata-endpoint-one-shape-for-every-market
project: trading-data
lld: user/slices/194-slice.instrument-metadata-endpoint-one-shape-for-every-market.md
parent: user/architecture/180-slices.data-serving-api.md
dependencies:
- 187
- 188
- 190
- 192
- 193
- 231
interfaces:
- 179
projectState: Slices 187 to 193 and 231 are released (0.31.0 in production); slice
  178 is on main, unreleased. The OpenAPI artifact has 30 paths and matches the app.
  Production holds 32,355 equity and 907 index rows, all with a calendar, and ES and
  GC futures definitions. The equity minute tables are empty until slice 179.
dateCreated: 20261226
dateUpdated: 20261226
status: complete
turns: 55
promptTokens: 3078161
cachedTokens: 2804318
cacheWriteTokens: 273807
completionTokens: 37093
durationSeconds: 301.0
costUsd: 3.493677
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 3.4936768999999996
    completionTokens: 37093
---

# Tasks: Instrument Metadata Endpoint, One Shape for Every Market

## Context Summary

- Working on slice 194 ([issue #52](https://github.com/manta-digital/trading-data/issues/52), trading-engine). It delivers `GET /api/v1/instruments/{instrument_id}?market=`: one response shape for an equity or index symbol, a futures contract, a futures product and a Kalshi market.
- The design (`lld` above) is the contract: decisions D1 to D8, the Data Flow steps and the API Contracts. Implement them; this file does not repeat them in full.
- No migration, no write to any database, no new package, no change to an existing field. Effort: 2/5. One slice branch, `194-slice.instrument-metadata-endpoint-one-shape-for-every-market`, created from `main` before Task 0 under the Git Rules (not a task).
- After implementation (Phase 7, not tasks here): code review, release, walkthrough steps 1 to 5 on production, closing #52 and #11.
- Next planned work: slice 179, which loads the equity minute history; `served_from`'s minute tokens then fill with no change here.

**Decided in this breakdown**

- The fact reads (Data Flow steps 4 and 5) get their own module, `api_server/instrument_reads.py`. The design named no place for them.
- `resolve_contract` returns the existing `ContractTarget` (symbol, instrument id, product).
- `MarketId` lives in `models/instruments.py`; `ErrorResponse.markets` is `list[MarketId] | None`. `models/instruments.py` must not import `admission.py` or `models/responses.py`, which import it.
- `InstrumentDataError` (a `RuntimeError`, in `market/instrument_facts.py`) is the error for two rows of one symbol in one market.
- A repeated contract symbol keeps the message of the bars route, which advises a date range. The reference says that advice is for the bars route.

**Conventions**

- Run pytest with `MT_TIMESCALE_TEST_URL` exported from `.env`, quotes stripped, and no other `MT_TIMESCALE_*` variable exported. Tests never read the production URL variable. Run `test/integration/` files one at a time.
- `session_migrated_db` is shared by the whole run: tests on it only read. It has no `kalshi` schema, and this route reads `kalshi.markets` whenever `market` is absent, so route tests use the `instruments_db` fixture of Task 1.
- The test cluster's and production's session time zone is America/Denver. Convert every instant read from a database with `.astimezone(UTC)` before it goes into a response; the contract is UTC with `Z`.
- Run mypy as two invocations: **A** `uv run --extra dev mypy src/manta_trading test/unit/api_server` and **B** `uv run --extra dev mypy src/manta_trading test/integration/api_server test/integration/test_api_docs_examples.py`. "mypy passes" means no error that is not in the Task 0 baseline.
- New files are fully formatted. For an existing file, run `ruff format --check` first; if it is not clean on `main`, edit it by hand and do not format it. Check `git diff` for unrelated changes before each commit.
- Existing tests: a mechanical update (a changed signature, a moved name, a pinned set, count or text) is made in the task that causes it. A test changes what it asserts only where a named design decision reverses it; note each such test under the task. Tests named below are the known ones, not a complete list.
- Response-model, enum and route docstrings are published in `openapi.json`. Write them for API clients, with no slice or decision numbers.
- "Regenerate the artifact" means all of: `uv run python scripts/dump_openapi.py`; then `uv run python scripts/check_openapi_additive.py <before> docs/api/openapi.json` exits 0, where `<before>` is the file saved in Task 0; then `test_openapi_artifact.py` passes.

## Tasks

### Task 0: Baseline (effort 1)

- [x] **Record the state of the touched area before any change**
  - [x] Run `test/unit/api_server/`, `test/unit/data/tick/`, `test/unit/data/kalshi/`, `test/integration/api_server/`, `test/integration/test_kalshi_serving.py` and `test/integration/test_api_docs_examples.py`. List failing tests by name.
  - [x] Run mypy A and B. Run `scripts/dump_openapi.py --check` and `scripts/check_api_docs.py --check`; both exit 0.
  - [x] Save `git show main:docs/api/openapi.json` to a file outside the repo, as `<before>`.
  - [x] Write the counts and exit codes as a note under this task. A failure here is pre-existing.
  - Note: Unit: `api_server` 547, `data/tick` 863, `data/kalshi` 465 passed. Integration: `api_server/` 204 tests, `test_kalshi_serving.py` 68, `test_api_docs_examples.py` 18; the only failures are setup errors of the known migration race (`tuple concurrently deleted/updated`), on different tests each run: 2 in `api_server/`, 2 in `test_api_docs_examples.py`.
  - Note: mypy A and B: 84 errors in 16 files each, all in `src/`. `check_api_docs.py --check` exit 0. `dump_openapi.py --check` exit 1: the committed artifact says version 0.30.0 and the package is 0.31.0; that one line is the whole difference. Regenerating in Task 8 fixes it.

### Task 1: Test seeds (effort 2)

- [x] **Create `test/instrument_support/seed.py`**, a directory like `test/quote_support/`. It writes only into a database the caller's fixture created, with synchronous psycopg.
  - [x] Equities and indexes: reuse `seed_instrument` and `seed_bars` from `quote_support.seed`, then an `UPDATE` for columns `seed_instrument` does not take (`first_listing_date`, `delisted_at_eodhd`, `delisted_date`, `tick_size`, `lot_size`, `currency`) and to null the NYSE calendar it always sets.
  - [x] Minute bars: `TimescaleMinuteDataDB(url).write_minute_data_bulk`, closed afterwards, as `test_bars_latest.py` does; `seed_bars` writes daily bars only.
  - [x] Kalshi: a series with a category, an event and a market with given `status`, open, close and settlement values, and `raw` holding `price_ranges` in the recorded form (`MARKET_SAMPLE` in `test/kalshi_support/samples.py`); the status is a `MarketStatus` value, so a settled market is `finalized`; optionally a `market_candle_state` row at `COLLECTED_CANDLE_PERIOD`; and the `trades` row of `sync_state` with a watermark and coverage floor.
- [x] **Add the module-scoped fixture `instruments_db`** to `test/integration/api_server/conftest.py`: `apply_kalshi_track(module_migrated_db)`, then the shared rows below, then a full refresh, in this order, of the 5m, 15m, 1h and 4h rollups (`GRANULARITY_SOURCE`), `MINUTE_COVERAGE_VIEW` and `DAILY_COVERAGE_VIEW`.
  - [x] Equities: one with daily bars and a listing date; one with daily and a few minute bars; one with no bars; one delisted with a date, with symbol `GC`; one delisted without; one with symbol `ES` and daily bars; one with symbol `ESA1`; one with a null calendar; one symbol with two equity rows (different `canonical_id`).
  - [x] An index with symbol `^TNX`.
  - [x] Kalshi: an active, a `determined` and a `finalized` (settled) market; one with candle state and one without; one with two price steps; one in a category of its own, for the exclusion test.
- [x] **Add the function-scoped fixture `instruments_tick_db`** to the same conftest, on `migrated_tick_db`, from existing seeds
  - [x] `seed_september_roll` (ESU4, ESZ4, ESH5, the spread `ESU4-ESZ4` and their tick ledger), then an `UPDATE` of `tick_definition` for the terms it leaves null, as production stores them: outrights `0.25`, `IPNT`, `50`, `USD`; the spread `0.05`, `CTRCT`, no quantity, `USD`. Increment and quantity are stored multiplied by `TICK_PRICE_SCALE`.
  - [x] `seed_bar_sessions` (`tick_support/roll_bars.py`) with ESZ4 on 2024-08-30, so provider bars start before its first tick session, 2024-09-03.
  - [x] Through `insert_definition` on a `definition_unit` (`tick_support/api.py`), with `instrument_class` `OUTRIGHT_CLASS`: one GC outright (`0.1`, `TRYOZ`, `100`, `USD`) with nothing held, and the symbol `ESM5` on two instrument ids with different expirations and the ES terms.
- [x] **Smoke test** in a new `test/integration/api_server/test_instruments.py`: with a client on both fixtures (`client_for`), `/api/v1/symbols/{symbol}` returns the seeded daily and minute starts, `/api/v1/kalshi/markets/{ticker}` returns the settled market, and `/api/v1/futures/products/ES/contracts` returns the terms above.

**Commit**: `test: add seeds for the instrument metadata route`

### Task 2: Models and enums (effort 1)

- [x] **Create `api_server/models/instruments.py`**: the models of API Contracts and the enums, all `StrEnum`.
  - [x] `MarketId`, declared in this order, because the ambiguity refusal lists markets in it: `us_equity`, `index`, `cme_futures`, `kalshi`.
  - [x] `AdjustmentBasis` (`raw`, `split_dividend`), `Continuity` (`adjusted`, `rolling`, `expiring`), `EndKind` (`delisting`, `settlement`, `result`), `EventKind` (`listing`, `activation`, `expiry`, `trading_open`, `trading_close`), `ValueType` (`float64`).
  - [x] Models for the calendar, market, terms, end of life, event, lifecycle, field and the whole response. No field has a default, so every key is always present and required. `terms` and the end's `price` are `str | None`; `bar_stamping` is the existing `BarStamp`; `served_from` is `dict[str, datetime | None]`.
  - [x] Every field has a description that states what `null` means.
- [x] **Unit tests** in a new `test/unit/api_server/test_instrument_models.py`: a full response built by hand serializes to the SPY example of the design, key for key (with the five equity fields of D6, which the example shortens), with instants ending in `Z`; leaving out any field raises.

### Task 3: Market profiles (effort 1)

- [x] **Create `api_server/instrument_profiles.py`**: constants only.
  - [x] A frozen `MarketProfile` and one per `MarketId`: `BarStamp`, adjustment bases, continuity, bar tokens, whether it has `ticks`, and fields. Values are those of D3, D5 and D6. Bar tokens are `Granularity` members; the `ticks` token is one named constant.
  - [x] The map from `AssetClass` to `MarketId`, the units whose quantity is a money multiplier (`IPNT`, `TRYOZ`), and Kalshi's time zone (`UTC`) and currency (`USD`).
- [x] **Unit tests** in a new `test/unit/api_server/test_instrument_profiles.py`
  - [x] Every `MarketId` has a profile and every `AssetClass` a market.
  - [x] Each profile's stamp equals the `stamp` default of that market's bar response: `BarsResponse`, `FuturesBarsResponse`, `CandlesResponse`.
  - [x] For each market, the `served_from` tokens equal the D5 keys and the field names and price flags equal the D6 lists, both written out in the test. Equities have no `ticks`.
  - [x] Each Kalshi `yes_bid_` and `yes_ask_` field name plus `_dollars` is a name in `CANDLE_COLUMNS` (`data/kalshi/candle_repository.py`).

**Commit**: `feat: add the instrument metadata models and market profiles`

### Task 4: The equity read (effort 1)

- [x] **Create `market/instrument_facts.py`**: a frozen `InstrumentFacts` and `instrument_facts(conn, symbol) -> list[InstrumentFacts]`, one statement over `instruments` by `symbol`, ordered by `instrument_id`, returning every row found. Add `InstrumentDataError`.
  - [x] Columns: symbol, asset class (as `AssetClass`, so an unknown value raises), currency, tick size, lot size, calendar id, `first_listing_date`, `delisted_at_eodhd`, `delisted_date`.
- [x] **Integration tests** in `test_instruments.py`: no row, one row with every column, two rows, the index.

### Task 5: The Kalshi price steps (effort 1)

- [x] **`data/kalshi/serve_catalog.py`** gains `price_steps(conn, ticker)`: the distinct `step` texts in `raw -> 'price_ranges'`, ordered. A document whose key is missing, null or not an array gives an empty result, not an SQL error (check `jsonb_typeof` before expanding).
- [x] **Integration tests** in `test/integration/test_kalshi_serving.py`, on recorded markets: one step gives that text unchanged (`0.0010` stays `0.0010`); two ranges with one step give one; two steps give two; a missing key and a JSON `null` give none.

**Commit**: `feat: read instrument facts and Kalshi price steps`

### Task 6: Contract reads (effort 1)

- [x] **`data/tick/get_plan.py`**
  - [x] Rename `_held` to `held_sessions` (its only caller is `contract_plan`).
  - [x] Add `resolve_contract(conn, symbol) -> ContractTarget`, from `_candidates` with no range, `_one` and `_entry_for`. `contract_plan` keeps its behavior.
- [x] **Integration tests** in `test/integration/api_server/test_instruments.py`, on `instruments_tick_db`: an outright and a spread resolve with their product; an unknown symbol raises `ContractNotFound`; `ESM5` raises `ContractAmbiguous` naming both expirations; `held_sessions` returns the first and last session per family and `None` when nothing is held.
- [x] The existing tests of `contract_plan` pass unchanged.

### Task 7: The conditional tick checkout (effort 1)

- [x] **`api_server/tick_access.py`**: move the body of `tick_connection` into an async context manager `tick_checkout(app)`, add it to `__all__`, and let `tick_connection` use it. The connection goes back on every exit.
- [x] **Unit tests** in `test_tick_access.py`, with the existing `_Pool` and `tick_access.missing_migrations` patched, as the test beside it does: the connection is returned after a normal exit, after an exception in the body and after a cancellation.
- [x] `test_tick_pool.py` and the futures route tests pass unchanged.

**Commit**: `refactor: expose contract resolution and the tick checkout`

### Task 8: The ambiguity refusal (effort 1)

- [x] **`api_server/admission.py`**: `RefusalReason` gains `AMBIGUOUS_INSTRUMENT = "ambiguous_instrument"`, last; `ambiguous_instrument(instrument_id, markets)` returns the refusal with the message and the `markets` field of D1.
- [x] **`api_server/models/responses.py`**: `ErrorResponse` gains `markets: list[MarketId] | None = None` with a description; the `reason` description also names an id held by several markets.
- [x] **Tests**: `test_openapi_error_contract.py` pins `markets` in the `ErrorResponse` field set, and a new test there pins the refusal's status, message and fields.
- [x] Regenerate the artifact. The additions are `ErrorResponse.markets`, the reason and the `MarketId` schema.
- [x] **`docs/api/reference.md` §2.7**: the field table gains `markets` and the new reason; "those eight refusals" becomes nine. `scripts/check_api_docs.py --check` exits 0.

**Commit**: `feat: add the ambiguous-instrument refusal`

### Task 9: The equity and index builder (effort 2)

- [x] **Create `api_server/instrument_build.py`**. No I/O and no query; inputs are frozen dataclasses. Define the input types here, so `instrument_reads.py` (Task 13) imports them.
  - [x] Shared parts: the market block from a profile and calendar facts (calendar id, zone, extended hours, held span, holiday bound), with `held_through` the earlier of the last session and the holiday bound; the fields from the profile; decimal text without exponent form (`format(value, "f")`, trailing zeros kept).
  - [x] The equity or index builder: terms, lifecycle and `served_from` as D4 and D5 state. It takes the ranges by `CycleGranularity` and maps each token with `latest_bars.family_of`.
  - [x] `listing` is 00:00 UTC of the date. `delisting` is 00:00 of the next day in the calendar's zone, converted to UTC.
  - [x] No comparison against a literal market id, kind or token: use the enums and profiles.
- [x] **Unit tests** in a new `test/unit/api_server/test_instrument_build.py`
  - [x] Listing date stored: the instant; not stored: the event with `time` `null`.
  - [x] Delisted 2024-09-11 in New York: `2024-09-12T04:00:00Z`; a winter date: 05:00; no date: `delisting` with `time` `null`; not delisted: `end_of_life` `null`.
  - [x] No bars: all six tokens `null`. Minute and daily data: the five minute tokens share the minute start, `1d` keeps its own.
  - [x] A holiday bound before the last session: `held_through` is the bound; after it: the last session.
  - [x] An index gives `market_id` `index` and the equity profile.
  - [x] A tick size of `0.01000000` stays that text; `0E-8` never appears.

### Task 10: The futures builders (effort 2)

- [x] **Contract builder**: terms from its `CatalogContract` row and the multiplier rule of D4; `end_of_life` always `settlement` at the expiration; events `activation` and `expiry`. Prices through `price_text`, instants through `utc_from_ns`.
- [x] **Product builder**: each term is the value all outrights (`OUTRIGHT_CLASS`) share, else `null`; the multiplier rule applies per definition first. `end_of_life` `null`, no events, `continuous` `true`.
- [x] **`served_from` for both**: `ticks` from the tick family's first open instant, the six bar tokens from the earlier of the tick and provider-bar ones; `null` when none.
- [x] **Unit tests**
  - [x] An ES contract: `0.25`, `50`, `USD`; a GC contract: `0.1`, `100`. An unexpired contract still has `settlement` at its future expiration.
  - [x] A spread (`CTRCT`): tick size set, multiplier `null`. A unit outside the constant with a quantity: multiplier `null`.
  - [x] Never held: `served_from` all `null`, terms and lifecycle set.
  - [x] A product whose outrights disagree on one term: only that term `null`. Spreads do not count. No outrights: every term `null`.
  - [x] Provider bars held earlier than ticks: bar tokens earlier than `ticks`. Bars only: `ticks` `null`.

### Task 11: The Kalshi builder (effort 1)

- [x] **Kalshi builder** from the `MarketRow`, its price steps, `MarketContext`, `TapeFacts | None` and whether the category is excluded: calendar `null`, zone and currency from the profile constants, the rest as D4 and D5 state.
- [x] **Unit tests**
  - [x] One price step: that text; several or none: `null`.
  - [x] `determined` without `settlement_ts`: `end_of_life` `null`. Settled: `result` with the time in UTC and price `0.0000`.
  - [x] Events `trading_open` (also with a null open time) and `trading_close`, given in a non-UTC zone, come out in `Z`.
  - [x] Not collected: the three candle tokens `null`. Excluded category, and no tape: `ticks` `null`.
- [x] `test/unit/api_server/` and mypy A pass.

**Commit**: `feat: build instrument metadata for every kind of instrument`

### Task 12: The resolver (effort 2)

- [x] **Create `api_server/instrument_resolve.py`** (D1, D2)
  - [x] One frozen match type per kind, each stating its `MarketId`: an `InstrumentFacts` row, a `TickUniverseEntry`, a `ContractTarget`, a `MarketRow`.
  - [x] A primary lookup (synchronous, one connection) that reads only the tables the requested `market` needs. An `instruments` row whose market is not the requested one is dropped.
  - [x] Pure: the product entry for an id, and whether an id can be a contract (starts with a `TICK_UNIVERSE` product and contains a digit). Both answer no when `market` is given and is not `cme_futures`, so `market=us_equity` never reaches the tick database.
  - [x] An asynchronous contract lookup that turns `ContractNotFound` into "no match". It must catch it itself: `tick_errors` would turn it into a `404` first.
  - [x] Pure `pick(instrument_id, matches)`: `not_found("Instrument", id)` for none; `InstrumentDataError` for two in one market; the refusal of Task 8 for several markets, in `MarketId` order; else the match.
- [x] **Unit tests** in a new `test/unit/api_server/test_instrument_resolve.py`
  - [x] `pick`: none, one, two markets (given in reverse, listed in `MarketId` order), two rows in one market, an equity and an index row (ambiguous).
  - [x] Contract-shaped: `ESZ4`, `ESU4-ESZ4`, `ESA1`. Not: `ES`, `SPY`, `NOPE`, `KXCPI-26SEP`, nor `ESA1` or the product `ES` with `market` `us_equity`.
- [x] **Integration tests**: the primary lookup with and without `market`, on `instruments_db`.
  - Note: the null-calendar and no-connection checks of Task 13 share this task's unit test file.

### Task 13: The fact reads (effort 2)

- [x] **Create `api_server/instrument_reads.py`** (Data Flow steps 4 and 5)
  - [x] Asynchronous, on the caller's tick connection: the `contracts_for` rows, and the first held session per family of `TIME_BAR_RANGE`, from `held_sessions` for a contract and `held_session_bounds(conn, shape_of(entry), family)` for a product.
  - [x] Synchronous, on one pooled connection: the calendar facts from `calendar_by_id`, `has_extended_hours` and `session_span`. A null calendar id or no sessions raises `CalendarDataError`.
  - [x] Futures: the open instant of each first held session, from `session_bounds` in regular mode. A held session with no calendar row raises `CalendarDataError`.
  - [x] Equity and index: the ranges from `available_ranges`, called after the calendar connection is released, because it checks out its own.
  - [x] Kalshi: `price_steps`, `market_context` at `COLLECTED_CANDLE_PERIOD`, `tape_facts` and `tape_filtered`.
- [x] **Unit test**: a null calendar id raises `CalendarDataError` before any query.
- [x] **Integration tests** in `test_instruments.py`: a calendar row with no sessions raises `CalendarDataError`, and so does the open instant of a held session date the calendar has no row for (a Saturday).

**Commit**: `feat: resolve an instrument id and read its facts`

### Task 14: The route (effort 2)

- [x] **Create `api_server/routes/instruments.py`** and include its router in `app.py`, after the symbols router
  - [x] `GET /api/v1/instruments/{instrument_id}` with `market: MarketId | None = None`; the return type is the response model. It declares `404` with its own description, `503` and `504` (`422` is there already).
  - [x] Order: primary lookup in the executor. A product match needs no query. `tick_checkout` opens for a contract-shaped id only when `market` is absent or `cme_futures`. Pick, then for a futures match read the futures facts on the same checkout, and leave it before any further primary read.
  - [x] Each tick read is inside `tick_errors(app)` and no primary read is, so a primary failure is never reported as a tick `503`.
  - [x] A product id that is ambiguous is refused before the tick checkout, so bare `ES` answers `422` with the tick database down.
  - [x] Synchronous reads run in the executor. The handler stays under about 50 lines; per-kind work is in the reads and builders.
- [x] **What the new path breaks, in the same commit**
  - [x] `EXPECTED_ARTIFACT_PATH_COUNT` is 31; `NOT_FOUND_ROUTES` gains the path. Regenerate the artifact: one new path, the new schemas, nothing removed.
  - [x] The docs gate needs every path in both documents: add section 3.10 to `docs/api/reference.md`, after the calendar sessions route so no section number moves, and the entry "What is this instrument, and what do you hold for it?" to `docs/api/agents.md`. Each has the design's endpoint marker and one sentence; Tasks 17 and 18 write the rest.
- [x] **Integration tests** in a new `test/integration/api_server/test_instruments_tick_down.py`, on `instruments_db` with `closed_port_url()`
  - [x] `200` for an equity and a Kalshi ticker, `404` for an unknown id, `422` for bare `ES`, `503` for `ESZ4` and for `ES` with `market=cme_futures`, `200` for `ESA1` with `market=us_equity`.
- [x] `scripts/check_api_docs.py --check` reports 31 paths and exits 0; `test/unit/api_server/`, the new file, and mypy A and B pass.
  - Note: also covered with the tick database down: `ES` with `market=us_equity` answers `200`, `ESA1` without `market` answers `503`.

**Commit**: `feat: add GET /api/v1/instruments/{instrument_id}`

### Task 15: Route tests for every kind (effort 2)

- [x] **Create `test/integration/api_server/test_instruments_route.py`**, on `instruments_db` and `instruments_tick_db`
  - [x] Each kind returns every key of the contract, and exactly its market's `served_from` keys: the equity, `%5ETNX` (`index`), an outright, a spread, a product, an active and a settled Kalshi market.
  - [x] Values equal the existing routes', instants compared as instants: `calendar` and `available` on `/symbols`; `min_price_increment`, `expiration` and the open instant of `held.first_session` on the futures and calendar routes; `settlement_ts` on `/kalshi/markets`; `coverage_from` on `/candlesticks` and `/trades`. ESZ4's bar tokens start at the 2024-08-30 open, before `ticks`.
  - [x] `held_from` to `held_through` is a `200` on the calendar sessions route, and one day more at either end a `422`.
  - [x] Bare `ES` and bare `GC`: the `422` of D1 with both markets; with each `market`: that market's instrument. `GC` with `market=us_equity` has its `delisting`. A known id with a `market` that does not hold it: `404`.
  - [x] `ESA1` with the tick database up and no such definition: `us_equity`, `200`.
  - [x] `ESM5`: `422`, no `reason`, both expirations. `market=nyse`: FastAPI's `422` body.
  - [x] An excluded category: `ticks` `null`. Build the app in the test (`create_app(db_url=…, tick_db_url=…)`) and set `app.state.kalshi_trades_excluded` after its `TestClient` is entered, because the lifespan sets it from the settings.
  - [x] From an id to its bars with this response only, for an equity, a contract and a Kalshi market: `market_id` picks the bar route, `calendar_id` the sessions route (equity and contract), and a request starting at a `served_from` value answers `200`; the equity's returns bars.
- [x] The new file and mypy B pass.

### Task 16: Route tests for failing reads (effort 1)

- [x] **Create `test/integration/api_server/test_instruments_failures.py`**, on the same fixtures. Build the client in the test as `TestClient(create_app(…), raise_server_exceptions=False)`; `client_for` re-raises, so a `500` body is never seen through it.
  - [x] `500` with the sanitized body and the detail in the log: a null calendar; two rows in one market; a patched primary read raising `psycopg.OperationalError`, for an equity and, in a futures request, after the tick reads.
  - [x] A tick read patched to raise `OperationalError` after checkout: `503`, and the next request on the same client succeeds.
  - [x] A patched primary read raising `QueryCanceled`: `504`.
- [x] `test/integration/api_server/` and mypy B pass.
  - Note: every file of `test/integration/api_server/` passes, run one at a time.

**Commit**: `test: cover the instrument route for every kind and failure`

### Task 17: The API reference (effort 2)

- [x] **Capture examples** from a local server on this checkout, which reads the production databases named in `.env`; every request only reads.
  - [x] In a throwaway script outside the repo: start `.venv/bin/mt serve --host 127.0.0.1 --port 8137` in the background from the checkout root, `trap` its kill on exit, wait for `/api/v1/health` for at most 30 seconds, then request `SPY`, bare `ES`, `ES?market=cme_futures`, `ESZ4` and `KXSPOTIFYALBUMW-26JUN25-ICE`.
  - [x] Afterwards `ss -ltn 'sport = :8137'` shows no listener. If one remains, `ss -ltnp` names its PID; kill it.
- [x] **`docs/api/reference.md`**
  - [x] Section 3.10: the field table, the D3 to D6 tables, the captured examples with their dates, the errors.
  - [x] It says that `market_id` and `instrument_id` together identify an instrument, that `ES` and `GC` need `market`, and that `served_from` is a lower bound, for equities as of the last coverage refresh.
  - [x] The mapping from the canonical field names to each route's wire names, with each route's encoding, and which fields belong to `ticks`.
  - [x] The repeated-contract-symbol `422`: its date advice is for the bars route.
  - [x] §2.7: the `404`, `422` and `503` rows include this route (`503` no longer says "Futures routes only"), and the two-`422`-shapes table names the ambiguous id. §8 gains `served_from`.
- [x] `scripts/check_api_docs.py --check` exits 0; `test_api_docs.py` and `test_api_docs_examples.py` pass.
  - Note: `test_overview_shape` hit the known migration setup race in the full run and passes alone.
  - Note: the reference states the `503` rule as "an id that can be futures", with the form of a contract symbol, so a client can tell which ids need the tick database.

**Commit**: `docs: specify the instrument metadata route in the API reference`

### Task 18: The agents document, the shape test and the changelog (effort 1)

- [x] **`docs/api/agents.md`**
  - [x] The capability entry: the `market` requirement, the refusal reason and what a `null` means.
  - [x] §5: the `404`, `422` and `503` rows.
  - [x] §7: the market id vocabulary with a value marker on `MarketId`. Its first paragraph gives no count and says that the sets with a `from:` marker are checked against the code; two of the sets there have no marker today.
- [x] **`test/integration/test_api_docs_examples.py`**: a shape test for the route on `kalshi_documented_db` with one instrument seeded, checking the keys at every level.
- [x] **`CHANGELOG.md`**, under Unreleased, Added: what a client can do now, with #52.
- [x] `scripts/check_api_docs.py --check` exits 0; `test_api_docs.py` and `test_api_docs_examples.py` pass.

**Commit**: `docs: add the instrument metadata route to the agents document`

### Task 19: The architecture document (effort 1)

- [x] **`user/architecture/180-arch.data-serving.md`**, as the design's "Existing tests and text that change" lists
  - [x] An "Instruments" entry under Endpoints.
  - [x] `404`, `422` and `503` under Error Handling.
  - [x] The exception under "What This Does NOT Include", naming each derived value.
  - [x] The sentence on API-only fields under "Relationship to trading-engine".
  - [x] `dateUpdated`.

**Commit**: `docs: add the instrument metadata route to the API architecture`

### Task 20: Full validation (effort 1)

- [x] **Run the design's Verification Walkthrough**, steps 1 to 7, with the server started and stopped as in Task 17. Every step gives the output the design expects; write the results as a note under this task. Where a step's command or expected value needs a correction, correct it in the design.
- [x] **Validation**
  - [x] `ruff check` reports nothing new on touched files; new files pass `ruff format --check`; `git diff main` shows no unrelated change.
  - [x] mypy A and B report nothing beyond the Task 0 baseline.
  - [x] `test/unit/` passes. The integration files of Task 0 and the new ones have no failure that is not in the Task 0 list; re-run a setup error alone before investigating it (a known flake).
  - [x] `scripts/check_openapi_additive.py <before> docs/api/openapi.json`, `scripts/dump_openapi.py --check` and `scripts/check_api_docs.py --check` exit 0.
- [x] Each line of the design's Test Cases has a test; note the file for each group under this task.
- [x] Check off the design's Success Criteria, each on the test or walkthrough step that shows it, except the comment on issue #52 (Task 21).
  - [x] "No route or builder compares against a literal market id, kind or token" is a code read of `routes/instruments.py`, `instrument_build.py`, `instrument_reads.py` and `instrument_resolve.py`.
  - [x] "From an id to its bars using only this response" is the last case of Task 15.
  - Note: Walkthrough steps 1 to 7 ran on 2026-12-26 against the production databases and gave the expected output, with one correction: step 5 used `NOPE` as the unknown id, and that is a delisted ETF. The design now uses `NOT-A-TICKER`, states the actual values, and has a step 8 for an index, a spread and a product.
  - Note: Validation: `test/unit/` 6,492 passed, 5 skipped. All 22 files of `test/integration/api_server/`, `test_kalshi_serving.py` (76) and `test_api_docs_examples.py` (19) pass with no failure or setup error. mypy A and B at the baseline of 84. `ruff check` clean and `ruff format --check` clean on all 29 touched Python files. The additive, `dump_openapi.py --check` and `check_api_docs.py --check` gates exit 0.
  - Note: Test Cases, resolving (one market, two markets, `market` that does not hold the id, caret symbol, contract-shaped equity, repeated contract symbol, two rows in one market): `unit/api_server/test_instrument_resolve.py`, `integration/api_server/test_instruments_route.py`, `test_instruments.py`, `test_instruments_failures.py`.
  - Note: Test Cases, equity (listing, delisting with and without a date, no bars, minute tokens, holiday bound): `test_instrument_build.py`, `test_instruments_route.py`; the null calendar `500`: `test_instrument_resolve.py`, `test_instruments_failures.py`.
  - Note: Test Cases, futures (never held, unexpired, spread, unit outside the constant, disagreeing or missing outrights, earlier provider bars) and Kalshi (price steps, determined, no candles, excluded category): `test_instrument_build.py`, `test_instruments_route.py`.
  - Note: Test Cases, tick database: lost during a read, `test_instruments_failures.py`; unavailable, `test_instruments_tick_down.py`.
  - Note: Code read: the route, builders, reads and resolver contain no literal market id, kind or token; comparisons are against `MarketId` members, `OUTRIGHT_CLASS` and `MONEY_MULTIPLIER_UNITS`.

### Task 21: Tell trading-engine (effort 1)

- [x] **Post one comment on issue #52** with `gh issue comment 52 --body-file`. First read the issue's comments: if a run stopped after posting, the comment is there and is not posted again.
  - [x] It gives the differences from the proposal (the D3 table), the `market` requirement for `ES` and `GC` with the refusal body, the extra `served_from` tokens, and that the equity minute tokens are `null` until the minute history is loaded.
  - [x] It says the route is implemented and reaches production with the next release. The repository is public: no local paths, hosts or credentials, and no bare `@name`.
  - [x] Write the comment's URL as a note under this task.
- [x] Check off the design's criterion on the comment.
  - Note: Posted: https://github.com/manta-digital/trading-data/issues/52#issuecomment-8097773932

**Commit**: `docs: record the instrument metadata walkthrough`
