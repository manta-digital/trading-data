---
docType: slice-design
slice: instrument-metadata-endpoint-one-shape-for-every-market
project: trading-data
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
dateCreated: 20261226
dateUpdated: 20261226
status: complete
turns: 42
promptTokens: 2345067
cachedTokens: 2081224
cacheWriteTokens: 263815
completionTokens: 45586
durationSeconds: 381.3
costUsd: 3.438957
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 3.4389571999999995
    completionTokens: 45586
---

# Slice Design: instrument-metadata-endpoint-one-shape-for-every-market

## Overview

One new read route, `GET /api/v1/instruments/{instrument_id}?market=`, returns the same metadata shape for every instrument the bar routes serve: an equity or index symbol, a futures contract, a futures product and a Kalshi market. It states the market and its calendar, the contract terms, the lifecycle, the fields served, and the instant before which nothing is held at each granularity.

It answers [issue #52](https://github.com/manta-digital/trading-data/issues/52) (trading-engine). Nothing is stored, migrated, scheduled or acquired. Relative effort: 2/5.

## Value

- **trading-engine can read real data.** Every pull it makes starts at this route, which is a 404 today. Its data-access code is finished and expects this shape.
- **A client handles every market with one parser.** Today the same facts are spread over `/symbols/{symbol}`, `/futures/products`, `/futures/products/{product}/contracts`, `/kalshi/markets/{ticker}` and `/calendars`, each with its own names, and some (the first and last session dates a calendar can answer) are only in the text of a refusal.
- **Unknown facts are stated.** A client can tell "not known" (`null`) from "not served" (documented) without a second call.

## Technical Scope

Included:

- The route, its response models, and the 404 and ambiguity refusals.
- The reads behind it, reusing the existing ones for calendars, coverage, futures definitions and Kalshi collection state.
- `docs/api/reference.md`, `docs/api/agents.md`, `docs/api/openapi.json` and `180-arch.data-serving.md` updated.

Excluded:

- Universe and index membership ([#41](https://github.com/manta-digital/trading-data/issues/41)), corporate actions ([#42](https://github.com/manta-digital/trading-data/issues/42)), watermarks ([#45](https://github.com/manta-digital/trading-data/issues/45)), crypto.
- Filling values we do not hold: equity tick and lot size, first listing dates ([#91](https://github.com/manta-digital/trading-data/issues/91)).
- A list or search route over instruments, and any change to an existing route.

## Dependencies

### Prerequisites

All complete: slice 187 (bounded coverage ranges), 188 (Kalshi reads), 190 (error body and documentation gate), 192 (calendar reads and `session_span`), 193 (`BarStamp` and the response-level `stamp`), 231 (futures catalog, tick pool and its error mapping).

### Interfaces Required

Primary database (synchronous, run in the executor):

- `deps.get_db_pool`, `deps.get_universe_edges`, `deps.get_kalshi_trades_excluded`.
- `api_server.latest_bars.available_ranges` and `family_of`: the merged coverage ranges and the token-to-family map, already shared outside the symbols route.
- `market.calendar_days`: `calendar_by_id`, `has_extended_hours`, `session_span`, `CalendarDataError`; `market.session_bars.session_bounds`.
- `data.kalshi.serve_catalog.fetch_market`; `data.kalshi.serve_timeseries.market_context` (with `COLLECTED_CANDLE_PERIOD`), `tape_facts`, `tape_filtered`.

Tick database (asynchronous, awaited on the event loop):

- `data.tick.get_plan`: the contract lookup the bars route uses, and the per-contract held-session read (both private today).
- `data.tick.catalog_reads.contracts_for`; `data.tick.roll_inputs.held_session_bounds` with `status_reads.shape_of(entry)`.
- `api_server.tick_access.tick_errors`; `data.tick.constants.calendar_for_product` and `OUTRIGHT_CLASS`.

## Architecture

### Component Structure

| Component | Location | Role |
|---|---|---|
| Route | `api_server/routes/instruments.py` (new) | Parses the path and `market`, calls the resolver, returns the model. |
| Resolver | `api_server/instrument_resolve.py` (new) | Finds which markets hold the id; returns the one match, or raises the 404 or the ambiguity refusal (D1). |
| Market profiles | `api_server/instrument_profiles.py` (new) | One frozen `MarketProfile` per `MarketId`: bar stamping, adjustment bases, continuity, granularity tokens, fields. Also the asset class to market map, the units whose quantity is a money multiplier, and Kalshi's time zone and currency, which no column stores. Constants only. |
| Fact reads | `api_server/instrument_reads.py` (new) | Steps 4 and 5 of the Data Flow: the futures facts on the tick connection and the primary facts per kind, as frozen dataclasses for the builders. |
| Builders | `api_server/instrument_build.py` (new) | One function per kind (equity or index, contract, product, Kalshi market): stored facts plus profile to the response model. No I/O, so every rule in D3 to D6 is unit-tested without a database. |
| Models | `api_server/models/instruments.py` (new) | The response models and the `MarketId`, `AdjustmentBasis`, `Continuity`, `EndKind` and `EventKind` enums. |
| Equity read | `market/instrument_facts.py` (new) | One statement over `instruments` by symbol: asset class, currency, tick and lot size, calendar id, listing and delisting columns. Also `InstrumentDataError`, raised for two rows of one symbol in one market. |
| Kalshi price step | `data/kalshi/serve_catalog.py` | Gains `price_steps(conn, ticker)`: the distinct `step` values in the stored `price_ranges`. |
| Contract reads | `data/tick/get_plan.py` | `_held` becomes public as `held_sessions`. `resolve_contract(conn, symbol)` wraps the existing `_candidates`, `_one` and `_entry_for` and returns a `ContractTarget`, so this route and the bars route resolve a symbol the same way. |
| Conditional tick checkout | `api_server/tick_access.py` | The body of `tick_connection` becomes an async context manager, `tick_checkout(app)`, which `tick_connection` then uses. The new route uses it only when it needs the tick database. |
| Refusal | `api_server/admission.py`, `api_server/models/responses.py` | `RefusalReason` gains `ambiguous_instrument`; `ErrorResponse` gains an optional `markets`, a list of `MarketId` (D7). |
| App wiring | `api_server/app.py` | Includes the router. |

### Data Flow

1. **Primary lookup**, on one pooled connection: the `instruments` rows and the `kalshi.markets` row for the id. With `market` given, only the row that market needs. The connection is released.
2. **Futures lookup.** An id equal to a `TICK_UNIVERSE` product is a product match, with no query. An id that starts with a product code and contains a digit may be a contract, and `resolve_contract` answers. Both apply only when `market` is absent or `cme_futures`. No other id touches the tick database (D2).
3. **Resolve** (D1): no match is a 404, several are the ambiguity refusal, one continues.
4. **Futures facts**, for a futures match, on the same tick checkout as step 2: the product's `contracts_for` rows (a contract's row is picked by `instrument_id`), and the first held session in each of the tick and provider-bar families, from `held_sessions` for a contract and `held_session_bounds` for a product. The tick connection is released here, before any further primary read.
5. **Primary facts**, on a new pooled connection: the calendar reads; for futures, the open instant of each first held session; for an equity or index, the coverage ranges; for Kalshi, price steps, `market_context` and `tape_facts`. `available_ranges` checks out its own connection, so it runs after this one is released.
6. The builder returns the model.

Every tick read runs inside `tick_errors(app)`, as on the futures routes. "No such contract" from `resolve_contract` is caught inside it and means "no futures match".

### State Management

None. The route is read-only and caches nothing of its own.

## Technical Decisions

### D1 — An id that names instruments in two markets is refused until the caller says which
Status: decided

The collision is real today. `ES` is a futures product and Eversource Energy (NYSE, active, bars through 2026-12-24). `GC` is a futures product and a delisted equity. Both equities are served by `/api/v1/bars/{symbol}`.

- The route takes an optional `market` query parameter, a `MarketId`. With it, only that market is searched.
- Without it, an id held by one market resolves. An id held by several is a `422` with `reason: ambiguous_instrument` and `markets`, the ids to choose from:

  ```json
  {"error": "'ES' names an instrument in more than one market (us_equity, cme_futures); pass market",
   "reason": "ambiguous_instrument", "markets": ["us_equity", "cme_futures"]}
  ```

- So `ES` for the future is `/api/v1/instruments/ES?market=cme_futures`. This differs from the engine's proposal, which has no parameter. A client that always sends `market` never sees the refusal.
- An instrument's identity is the pair `market.market_id` and `instrument_id`. The docs say so.

Rejected: futures win a collision. A caller asking for Eversource would get S&P 500 futures with a 200, and adding a product such as `CL` later would silently change what an existing equity id returns. Rejected: prefixed ids (`cme_futures:ES`), because `instrument_id` must be what the bar routes take.

### D2 — The tick database is asked only for ids that can be futures
Status: decided

- All 571 stored definitions have a `raw_symbol` that starts with their product code and contains a digit, spreads included. An id without that form cannot be a contract, so `SPY`, Kalshi tickers and unknown ids answer while the tick database is down.
- An id with that form, or a product under `market=cme_futures`, answers `503` when the tick database is unavailable, as the futures routes do. Without the tick database a collision cannot be ruled out; `market=us_equity` avoids the lookup.
- The product codes come from `TICK_UNIVERSE`, so a new product is covered with no change here.

### D3 — The shape is the engine's proposal; what differs is listed here
Status: decided

Names and layout are taken as proposed. Differences and additions:

| Point | What this route does | Why |
|---|---|---|
| `market` parameter | Added (D1) | `ES` and `GC` collide. |
| `market_id` | `us_equity`, `cme_futures`, `kalshi` as suggested, plus `index` | 907 index symbols are on the bars route. They are not US equities (36 are not in USD), so they get their own id with the equity profile. |
| `served_from` keys | More tokens than asked for (D5) | The routes serve them. |
| Equity `tick_size` | `null`, where the example shows `0.01` | `tick_size` and `lot_size` are null in all 33,262 `instruments` rows. |
| Kalshi `timezone` | `UTC` | Its calendar is `null` (always open), and the API cuts its hour and day candles in UTC. |

Constants per market:

| | `us_equity`, `index` | `cme_futures` | `kalshi` |
|---|---|---|---|
| `bar_stamping` | `period_start` | `period_start` | `period_end` |
| `adjustment_bases` | `raw`, `split_dividend` | `raw` | `raw` |
| `continuity` | `adjusted` | `rolling` | `expiring` |

- `bar_stamping` uses `BarStamp`. A test compares each profile's value with the `stamp` default of that market's bar response model.
- `continuous` is `true` only for a futures product. `continuity` describes the market, so a contract also says `rolling`.
- `market.calendar` is `null` only for Kalshi, where it states "always open". An equity whose `trading_calendar_id` is null would make that false, so it raises `CalendarDataError`, a logged `500`. No row is in that state today.
- `held_from` is the calendar's first session date. `held_through` is the earlier of its last session date and `holidays_seeded_through`. Together they are the widest range `/calendars/{id}/sessions` answers.

### D4 — Terms and lifecycle come from stored columns, with these rules
Status: decided

**Terms**

| | Equity, index | Futures contract | Futures product | Kalshi market |
|---|---|---|---|---|
| `tick_size` | `instruments.tick_size` | `min_price_increment` | the value its outrights share, else `null` | the one distinct `step` in `price_ranges`, else `null` |
| `lot_size` | `instruments.lot_size` | `null` | `null` | `null` |
| `multiplier` | `null` | see below | the value its outrights share, else `null` | `null` |
| `currency` | `instruments.currency` | `currency` | the value its outrights share, else `null` | `USD` |

- **Futures multiplier** is the definition's `unit_of_measure_qty` (ES `50`, GC `100`). The definition field named `contract_multiplier` is null in every row. The quantity is a money multiplier only when the price is quoted in the contract's currency per unit, which holds for the two units in store, index points (`IPNT`) and troy ounces (`TRYOZ`). Those two are an explicit constant; any other unit gives `null`. Grains, quoted in cents per bushel, would otherwise be wrong by 100.

**Lifecycle**

| | `end_of_life` | `events` |
|---|---|---|
| Equity, index | `null` unless `delisted_at_eodhd`; then `delisting`, `price` `null` | `listing` |
| Futures contract | always set: `settlement` at the definition's expiration, `price` `null` | `activation`, `expiry` |
| Futures product | `null` | empty |
| Kalshi market | `null` until `settlement_ts` is stored; then `result`, with `settlement_ts` as `time` and `settlement_value_dollars` as `price` | `trading_open`, `trading_close` |

- `end_of_life` is `null` or an object with exactly `kind`, `time` and `price`, for every market.
- An event kind listed for a market is always present. Its `time` is `null` when unknown, as `listing` is for 97% of equities.
- **`first_data_date` does not stand in for a missing listing date.** It is the first bar we hold, which can be years after the listing ([#91](https://github.com/manta-digital/trading-data/issues/91)); serving it as `listing` would be a guess. The code uses it as a floor for fetching, not as a listing date. A client that wants the first bar reads `served_from`.
- **Stored dates become instants that contain every bar of the date.** `listing` is `first_listing_date` at 00:00 UTC, the stamp of that day's daily bar. `delisting` is 00:00 of the day after `delisted_date` in the calendar's timezone, because `delisted_date` is the date of the last daily bar and that day's post-market can run past 00:00 UTC. Rejected: one rule for both ends, which would put the first daily bar before the listing or the last post-market bars after the delisting.

### D5 — `served_from` is a lower bound, per granularity token
Status: decided

`served_from[token]` is an instant before which nothing is held; for equities, as of the last coverage refresh (reference §3.4). It is not a promise of a bar at that instant. `null` means nothing is held.

| Market | Keys | Value |
|---|---|---|
| Equity, index | `1m`, `5m`, `15m`, `1h`, `4h`, `1d` | The `start` that `available` on `/symbols/{symbol}` gives for the token, at 00:00 UTC. |
| Futures | the same six, and `ticks` | The open instant of the first session held. `ticks` uses the tick ledger; the bar tokens use the earlier of the tick and provider-bar ledgers. The first held session is the one the futures routes' default range starts at, whatever its completeness verdict. |
| Kalshi | `1m`, `1h`, `1d`, and `ticks` | Candle tokens: `coverage_from` on `/candlesticks`, `null` when the market is not collected. `ticks`: `coverage_from` on `/trades`, `null` when the market's category is excluded from the tape or the tape has never run. |

- **`1d` is listed for equities.** It is served and the engine will need it.
- **Equity minute tokens are `null` today**, because the minute tables are empty. They fill from the coverage aggregates when slice 179 loads the history and refreshes coverage, with no change here.
- **`1w`, `1mo` and `1q` are left out.** Their first bar is stamped at the start of its week, month or quarter, before the first held day, so the shared value would be false for them. `/symbols/{symbol}` still gives their ranges.
- Equities have no `ticks` key: no equity tick route exists.
- Futures accept any bar size. The six tokens are the common ones; the bound is the same for every size.

### D6 — `fields` uses one vocabulary for every market
Status: decided

Field names are the engine's canonical ones, not each route's wire names, so a client reads `close` on every market. Prices have `is_price: true`; sizes, volumes and open interest `false`.

`value_type` is the type a client holds the value in, `float64` for every field, as the engine asked. It does not describe the wire: the same price is a number on equity bars, text on futures bars and a scaled integer on futures ticks. Each route's reference section states its encoding.

| Market | Fields of the bar tokens | Fields of `ticks` |
|---|---|---|
| Equity, index | `open`, `high`, `low`, `close`, `volume` | none |
| Futures | the same | `price`, `size`, `bid_price`, `ask_price`, `bid_size`, `ask_size` |
| Kalshi | the same, `open_interest`, and `yes_bid_` and `yes_ask_` `open`, `high`, `low`, `close` | `price`, `size` |

The list is flat, as the engine proposed: within a market no name is in both columns, and the docs state which token each belongs to. The mapping to wire names goes in the reference, not here.

### D7 — Errors
Status: decided

| Case | Status | Body |
|---|---|---|
| Id held by no searched market | `404` | `{"error": "Instrument 'X' not found"}` |
| Id held by several markets, no `market` | `422` | D1 |
| `market` not a `MarketId` | `422` | FastAPI's validation body |
| Contract symbol naming two instruments (a symbol repeats each decade) | `422` | `error` only, naming both expirations. The text is the one the bars route sends, so its advice to give a date range applies there, not here. |
| Tick database needed and unavailable, or lost during a read | `503` | the futures routes' body |
| Statement timeout | `504` | the existing body |
| Primary database failure, contradictory calendar data, or two `instruments` rows for one symbol in one market | `500` | sanitized; the detail is logged |

The schema allows two `instruments` rows for one symbol; no symbol has them today. The bars are keyed by symbol alone, so neither row could be called the right one, and picking either would be a guess. An equity row and an index row with one symbol are two markets, and D1 applies.

The new refusal reason and the `markets` field are additions to the published schema.

### D8 — What this closes
Status: decided

At release #52 closes, and #11 closes: its stored fields are served here, `adjustment_policy` is null in every row, and index membership is #41's scope. #41 and #91 stay open.

## Implementation Details

### API Contracts

No authentication, as on every route. `404`, `422`, `503` and `504` are declared.

`GET /api/v1/instruments/SPY`

```json
{
  "instrument_id": "SPY",
  "market": {
    "market_id": "us_equity",
    "timezone": "America/New_York",
    "calendar": {"calendar_id": "NYSE", "has_extended_hours": true,
                 "held_from": "2020-01-02", "held_through": "2028-12-29"},
    "bar_stamping": "period_start",
    "adjustment_bases": ["raw", "split_dividend"],
    "continuity": "adjusted"
  },
  "terms": {"tick_size": null, "lot_size": null, "multiplier": null, "currency": "USD"},
  "lifecycle": {"end_of_life": null, "events": [{"kind": "listing", "time": null}]},
  "continuous": false,
  "fields": [{"name": "open", "value_type": "float64", "is_price": true}],
  "served_from": {"1m": null, "5m": null, "15m": null, "1h": null, "4h": null,
                  "1d": "1993-01-29T00:00:00Z"}
}
```

(`fields` shortened to its first entry.) For `ESZ4`, the parts that differ in kind:

```json
{
  "terms": {"tick_size": "0.25", "lot_size": null, "multiplier": "50", "currency": "USD"},
  "lifecycle": {
    "end_of_life": {"kind": "settlement", "time": "2024-12-20T14:30:00Z", "price": null},
    "events": [{"kind": "activation", "time": "2021-06-04T21:30:00Z"},
               {"kind": "expiry", "time": "2024-12-20T14:30:00Z"}]}
}
```

- Every key is always present. Inside `served_from`, the keys are fixed per market (D5).
- `terms` and `end_of_life.price` are decimal text. Futures values drop trailing zeros, as on the futures routes; Kalshi and equity values are as stored.
- Instants are UTC with `Z`. `held_from` and `held_through` are the calendar's own dates.

Documentation gate marker, in both `reference.md` and the new `agents.md` capability entry (the gate requires each path in both):

```
<!-- endpoint: /api/v1/instruments/{instrument_id}
     params: market:MarketId
     errors: 404, 422, 503, 504 -->
```

### Existing tests and text that change

- `test_openapi_artifact.py`: `EXPECTED_ARTIFACT_PATH_COUNT` 30 → 31.
- `test_openapi_error_contract.py`: `NOT_FOUND_ROUTES` gains the path; the `ErrorResponse` field set gains `markets`.
- `NOT_FOUND_RESPONSE`'s description is unchanged; this route declares its own.
- `docs/api/reference.md`: a new endpoint section with the D3 to D6 tables, the mapping from canonical field names to each route's wire names, that `ES` and `GC` need `market`, §2.7's error field table (`markets`, `ambiguous_instrument`), and `served_from` in the glossary. `docs/api/agents.md`: a capability entry, "What is this instrument, and what do you hold for it?", with its endpoint marker, the `market` requirement and the new refusal reason.
- `180-arch.data-serving.md`:
  - an "Instruments" entry under Endpoints;
  - `404`, `422` and `503` under Error Handling, which names no `503` today;
  - under "What This Does NOT Include", an exception naming what this route derives: the futures multiplier from the unit quantity, a product's terms from its outrights, the Kalshi tick size from the price steps, `held_through` from two stored bounds, `served_from` from the coverage ranges and ledgers, and the listing and delisting instants from stored dates;
  - under "Relationship to trading-engine", these derived values join the fields that exist on the API path only.

## Integration Points

### Provides to Other Slices

- trading-engine's data access (issue #52). This slice posts the differences in D3 and the `market` requirement as a comment on that issue, once the docs are written.
- Slice 179: equity minute `served_from` fills once it loads the history **and refreshes the coverage aggregates**. Its own verification can read it here.

### Consumes from Other Slices

- The slices under Prerequisites, through the names under Interfaces Required. Values equal the existing routes' because they come from the same reads.

## Success Criteria

### Functional Requirements

- [x] `SPY`, `^TNX`, `ESZ4`, a held spread, `ES` and `GC` with `market=cme_futures`, `ES` with `market=us_equity`, and an open and a settled Kalshi market each return every key of the contract.
- [x] Bare `ES` and `GC` return the D1 refusal, and each listed market then answers.
- [x] Every value equals its existing route's (instants compared as instants, not text): `calendar`, `available`, `min_price_increment`, `expiration`, `held.first_session`'s open instant, `settlement_ts`, `coverage_from`.
- [x] A range of `held_from` to `held_through` is accepted by the calendar's sessions route, and one day more at either end is refused.
- [x] Every case in D7 returns the status and body listed.
- [x] With the tick database unavailable, `SPY`, a Kalshi ticker and an unknown id still answer.

### Technical Requirements

- [x] Per-market constants are defined once, in the profiles. No route or builder compares against a literal market id, kind or token.
- [x] Unit tests cover the builders and the resolver; integration tests run the route against the migrated throwaway databases for all four kinds.
- [x] `docs/api/openapi.json` is regenerated with `scripts/dump_openapi.py` and `scripts/check_openapi_additive.py` passes against `main`'s copy.
- [x] `scripts/check_api_docs.py --check` passes.
- [x] The comment for trading-engine is on issue #52.
- [x] Format, lint, typecheck and the `api_server` unit and integration tests pass.

### Integration Requirements

- [x] A client can go from an id to its bars using only this response: `market_id` picks the route, `calendar_id` the sessions, `served_from` the earliest useful start.

### Verification Walkthrough

Run on 2026-12-26 from the slice branch against the production databases, read only; every value below is what came back. The production service on port 8100 has the route only after release, so run a server from the checkout. It reads the databases named in `.env`; unset any exported `MT_*` variable first, because those win over `.env`.

```bash
uv run mt serve --host 127.0.0.1 --port 8137      # leave running, stop it when done
export API=http://127.0.0.1:8137/api/v1
curl -s $API/health | jq -c '{status, tick_db}'   # {"status":"ok","tick_db":"ok"}
```

1. An equity, compared with its existing route.
   ```bash
   curl -s $API/instruments/SPY | jq -c '.market.calendar, .terms, .lifecycle, .served_from'
   curl -s $API/symbols/SPY | jq -c '[.calendar, .available["1d"].start]'
   ```
   Expect the SPY body under API Contracts, and `["NYSE","1993-01-29"]`. The minute tokens are `null` until slice 179.

2. The collision.
   ```bash
   curl -s -w '\n%{http_code}\n' $API/instruments/ES
   curl -s "$API/instruments/ES?market=us_equity"   | jq -c '[.market.market_id, .continuous, .served_from["1d"]]'
   curl -s "$API/instruments/ES?market=cme_futures" | jq -c '[.market.market_id, .continuous, .terms]'
   ```
   Expect the D1 body with `422`; then `["us_equity",false,"1973-02-21T00:00:00Z"]`; then `cme_futures`, `true`, tick size `0.25`, multiplier `50`, currency `USD`.

3. A futures contract, compared with the catalog and the calendar.
   ```bash
   curl -s $API/instruments/ESZ4 | jq -c '.terms, .lifecycle, .served_from.ticks'
   curl -s $API/futures/products/ES/contracts \
     | jq -c '.contracts[] | select(.raw_symbol=="ESZ4") | [.min_price_increment, .expiration, .held.first_session]'
   curl -s "$API/calendars/CME_EQUITY/sessions?start=2024-08-30&end=2024-08-30" | jq -c '.sessions[0].open_time'
   ```
   Expect the ESZ4 parts under API Contracts and `"2024-08-29T22:00:00Z"`; `["0.25","2024-12-20T14:30:00+00:00","2024-08-30"]`; and the same open instant.

4. A settled and an open Kalshi market.
   ```bash
   curl -s $API/instruments/KXSPOTIFYALBUMW-26JUN25-ICE | jq -c '.market.calendar, .terms.tick_size, .lifecycle.end_of_life, .served_from'
   OPEN=$(curl -s "$API/kalshi/events/KXUKCABOUT-BURNN28JAN01/markets?status=active" | jq -r '.markets[0].ticker')
   curl -s $API/instruments/$OPEN | jq -c '.lifecycle, .served_from'
   curl -s $API/kalshi/markets/$OPEN | jq -c '[.lifecycle.open_time, .lifecycle.close_time]'
   ```
   Expect, for the first: `null`; `"0.0100"`; `result` at `2026-06-30T19:00:01.929017Z` with price `"0.0000"`; candle tokens `2026-06-25T03:59:00Z` and `ticks` `2026-01-01T00:00:00Z`. For the open market (23 are active in that event, closing 2028-01-01; the first is `KXUKCABOUT-BURNN28JAN01-ACAM`): `end_of_life` `null`; `trading_open` `2026-08-19T17:42:00Z` and `trading_close` `2028-01-01T04:59:00Z`, equal to the last command's two instants; candle tokens `null`, because its candles are not collected (`collected: false` on its candlesticks route), and `ticks` `2026-01-01T00:00:00Z`. If the event has closed by the time you run this, take any active market.

5. A delisted equity, an unknown id, a bad market.
   ```bash
   curl -s "$API/instruments/GC?market=us_equity" | jq -c .lifecycle.end_of_life
   curl -s -w '\n%{http_code}\n' $API/instruments/NOT-A-TICKER
   curl -s -o /dev/null -w '%{http_code}\n' "$API/instruments/SPY?market=nyse"
   ```
   Expect `delisting` at `2024-09-12T04:00:00Z`, price `null`; `{"error":"Instrument 'NOT-A-TICKER' not found"}` and `404`; `422`. Do not use `NOPE` as the unknown id: it is a delisted ETF and answers `200`.

6. The calendar bounds are the ones the sessions route enforces.
   ```bash
   for r in 'start=2020-01-02&end=2028-12-29' 'start=2020-01-01&end=2020-01-31' 'start=2028-12-01&end=2028-12-30'; do
     curl -s -o /dev/null -w '%{http_code}\n' "$API/calendars/NYSE/sessions?$r"; done
   ```
   Expect `200`, `422`, `422`.

7. The schema and docs gates.
   ```bash
   uv run python scripts/dump_openapi.py
   git show main:docs/api/openapi.json > /tmp/openapi-before.json
   uv run python scripts/check_openapi_additive.py /tmp/openapi-before.json docs/api/openapi.json
   uv run python scripts/check_api_docs.py --check
   ```
   Expect the new properties, then `additions only: 32 properties added`; then `checked 31 paths` and `docs/api documentation is consistent with openapi.json`.

8. Other kinds: an index, a spread and a product.
   ```bash
   curl -s "$API/instruments/%5ETNX" | jq -c '[(keys|length), .market.market_id, .terms.currency]'
   curl -s $API/instruments/ESU4-ESH5 | jq -c '[(keys|length), .terms, .served_from.ticks]'
   curl -s "$API/instruments/GC?market=cme_futures" | jq -c '[(keys|length), .terms, .served_from.ticks]'
   ```
   Expect seven keys each: `index` in `USD`; tick size `0.05`, multiplier `null`, `2024-08-29T22:00:00Z`; tick size `0.1`, multiplier `100`, `2024-11-03T23:00:00Z`. The caret must be sent as `%5E`.

After release, steps 1 to 5 run again on port 8100.

### Test Cases

- Id in one market, no `market`: resolves.
- Id in two markets, no `market`: `422` listing both, in `MarketId` order.
- Id in two markets with `market`: that market's instrument.
- Known id with a `market` that does not hold it: `404`.
- Equity with a stored first listing date: `listing` at 00:00 UTC of that date.
- Delisted equity with a date: `delisting` at 00:00 New York of the next day.
- Delisted equity without a date: `delisting` with `time: null`.
- Equity with a null calendar: logged `500`, never `calendar: null`.
- Equity with no bars at all: every `served_from` token `null`.
- Equity with minute data: the five minute tokens share the minute start and `1d` keeps its own.
- Calendar whose holiday bound is before its last session: `held_through` is the holiday bound.
- Contract defined but never held: `served_from` all `null`, terms and lifecycle set.
- Unexpired contract: `settlement` at its future expiration.
- Spread: resolves as a contract, tick size set, multiplier `null`.
- Definition with a unit of measure outside the constant: multiplier `null`.
- Contract symbol naming two instruments: `422` naming both expirations.
- Product whose outrights disagree on a term: that term `null`.
- Product with provider bars held earlier than ticks: bar tokens earlier than `ticks`.
- Kalshi market with one price step: that step. With several: `null`.
- Kalshi market `determined`, not settled: `end_of_life` `null`.
- Kalshi market not in the candle set: candle tokens `null`.
- Kalshi market in a category excluded from the tape: `ticks` `null`.
- Symbol with a caret (`%5ETNX`): `index`, resolves.
- Equity whose symbol looks like a contract (`ESA1`), tick database up, no such definition: `us_equity`, `200`.
- Two `instruments` rows for one symbol in one market: logged `500`, never an arbitrary row.
- Product with no outright definitions: every term `null`.
- Tick connection lost during a read, after checkout: `503`.
- Tick database unavailable: `200` for `SPY` and a Kalshi ticker, `404` for an unknown id, `503` for a contract-shaped id, `200` for the same id with `market=us_equity` when it is an equity.

## Risk Assessment

### Technical Risks

- Another project builds on this contract, so a later rename is a breaking change.

### Mitigation Strategies

- The engine's parser is not in use yet, and this slice tells it the differences on issue #52. After that the additive schema check guards the shape.

## Implementation Notes

### Development Approach

1. Models, enums and profiles, with the test that ties `bar_stamping` to the bar responses.
2. Reads: `instrument_facts`, `price_steps`, `held_sessions`, `resolve_contract`, `tick_checkout`. Existing tests stay green.
3. Builders, unit-tested against the Test Cases.
4. Resolver and route; `ambiguous_instrument` in `admission.py` and `markets` in `models/responses.py`; the router in `app.py`; integration tests per kind and for the tick database down.
5. `uv run python scripts/dump_openapi.py`, then the reference, agents and architecture text; the gates; the comment on issue #52.

### Special Considerations

- Read coverage through `available_ranges`. A new unbounded `MIN(time)` on `daily_ohlcv` costs seconds of planning (slice 187).
- `price_steps` reads one key of the stored `raw` document. The document itself stays unserved, as slice 188 decided.
- Measured on production (2026-12-26, warm): each read takes 20 ms or less, the held-session reads 5 ms or less over a 24,437-row ledger. The statement timeout (`504`) is the latency guard; no load test is needed.
