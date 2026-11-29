---
docType: slice-design
slice: batch-latest-quotes-for-watchlists
project: trading-data
parent: user/architecture/180-slices.data-serving-api.md
dependencies: [190]
interfaces: []
dateCreated: 20261118
dateUpdated: 20261129
status: not_started
---

# Slice Design: batch-latest-quotes-for-watchlists

## Overview

mt-ui is building a watchlist: a list of symbols, each showing a last price and its change. The API has no call for that. A client has to make one `/api/v1/bars` request per symbol and work out the change itself, so 50 symbols means 50 requests.

This slice adds `GET /api/v1/quotes?symbols=AAPL,SPY,...`. One call returns one row per symbol with the last close, the previous close, both session dates, the change and the volume. Each row carries a status, so one bad symbol never fails the call, and a `basis` that says the price is a daily close.

There is no realtime data today. The PM's rule (2026-11-18): when a caller asks for realtime and we don't have it, we say so and still send the best price we hold.

trading-ui also asked for an expected session date, so a watchlist can mark rows that are behind (D8). Tracked as [issue #80](https://github.com/manta-digital/trading-data/issues/80).

## Technical Scope

Included:

- `GET /api/v1/quotes` with a `symbols` list and a `realtime` flag.
- Stocks and ETFs: `instruments` rows with `asset_class = 'equity'`, the class the universe rebuild gives both. The read filters on it, so an index or any other class comes back as `unknown_symbol`.
- A previous close adjusted for any splits between the two sessions.
- A published schema and docs that pass `scripts/check_api_docs.py --check`.
- One load test for a 100-symbol request.

Excluded: futures (the prices held are years old), Kalshi (its last-price fields aren't checked yet), indexes (not in the 180 plan entry), realtime prices (none exist), intraday prices from minute bars (on production they land on Saturdays only), MessagePack, and an environment override for the symbol cap.

## Dependencies

- Slice 190: the human and agent references and the doc gate. Complete.
- Slice 174: NYSE and NASDAQ sessions correct through 2028 (migration 068, in 0.28.0). Complete.
- `daily_ohlcv`, `instruments`, `splits`, `trading_sessions`. No migration. No adjusted series is stored: migration 030 dropped `adj_close` and its siblings, and adjustment is computed on read.
- The API pool (`deps.get_db_pool`) and the app-level handlers: `QueryCanceled` becomes a `504`, and anything else becomes a sanitized `500`.

## Architecture

| Piece | Where | What it does |
|---|---|---|
| Read | `market/latest_quotes.py` | The three SQL statements. `read_latest_quotes(conn, symbols, now)` returns the raw rows: bars, known flags, splits, and the expected session. No `realtime`, because it changes no SQL. |
| Rules | `api_server/quote_rows.py` | Pure functions the route calls: status precedence (which takes `realtime`), `basis`, the split window, the Decimal arithmetic. No database. |
| Route | `api_server/routes/quotes.py` | Declares the parameters, refuses bad requests with `422`, runs the read in the executor, passes the result and `realtime` to `quote_rows`, and returns the model. |
| Models | `api_server/models/quotes.py` | `Quote`, `QuotesResponse`. |
| Constants | `constants.py` | `AssetClass` (`equity`, `index`; `data/universe/rebuild.py` switches its literals to it), `QuoteStatus`, `QuoteBasis`, `API_MAX_QUOTE_SYMBOLS = 100`, `QUOTE_LOOKBACK_DAYS = 31`, `DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS = 9`, `EXPECTED_SESSION_SEARCH_DAYS = 14`. All are plain ints, wrapped in `timedelta(...)` where they're used, so the doc gate's value markers can match them. The calendar is the existing `US_EQUITY_CALENDAR_ID`. |
| Split factor | `data/adjustment/k_factor.py`, unchanged | `quote_rows` calls `compute_k_factor(symbol, previous_session_date, splits=<that symbol's in-window splits>, dividends=(), prev_closes={})`. It multiplies `ratio_from / ratio_to` for every split after the target date, so there is still one formula. |

**Where the SQL goes.** The SQL goes in the data layer because 180-arch's Thin Wrapper rule puts new query capability there first. The data layer already reads `instruments` (`data/base/symbol_calendar.py`). The presentation rules (status, basis, arithmetic) stay on the API side, in `quote_rows.py`. `api_server/queries.py`'s docstring says instrument SQL lives in the route layer. This slice changes that sentence to name the exception and point to 180-arch. Its `symbol_exists` answers "known" for any instrument row, including indexes. Quotes answers only for equities, and the reference states the difference.

**Why not the existing latest-bars read.** `api_server/latest_bars.read_latest` (what `/bars?limit=N` uses) issues one fetch per symbol through the adjusted readers. For 100 symbols that's 100 round trips, and the result is fully adjusted (splits and dividends), which is not the basis D2 wants. One batched raw statement serves both needs.

### Data Flow

1. `symbols` is a required `str` query parameter, so it appears in the schema and a missing key gets FastAPI's own `{"detail": [...]}`. The route also refuses more than one `symbols` value from `request.query_params.getlist("symbols")` with a `422`, because FastAPI would otherwise keep the last one silently. The route splits the value on commas, trims each piece, and drops empties and duplicates, keeping request order. Nothing left, or more than `API_MAX_QUOTE_SYMBOLS`, is a `422`. All of this happens before any database work.
2. The route takes `now` (aware UTC) once. It then makes one executor call on one pooled connection, in which `read_latest_quotes` runs the bars statement, the splits statement (only when a symbol has two bars), and the expected-session statement. Back on the loop, the route passes the raw result and `realtime` to `quote_rows`. That is pure arithmetic over at most 200 rows: microseconds.
3. The route returns `QuotesResponse` with a `200`. Every valid request gets a `200`.

## Technical Decisions

### D1 — Bars and known symbols in one statement

```sql
WITH req AS (
    SELECT symbol, ord FROM unnest(%(symbols)s::text[]) WITH ORDINALITY AS r(symbol, ord)
),
bars AS (
    SELECT symbol, time, close, volume,
           row_number() OVER (PARTITION BY symbol ORDER BY time DESC) AS rn
    FROM daily_ohlcv
    WHERE symbol = ANY(%(symbols)s) AND time > %(since)s
)
SELECT req.symbol,
       EXISTS (SELECT 1 FROM instruments i
               WHERE i.symbol = req.symbol AND i.asset_class = %(asset_class)s) AS known,
       (b.time AT TIME ZONE 'UTC')::date AS session_date,
       b.close, b.volume
FROM req
LEFT JOIN bars b ON b.symbol = req.symbol AND b.rn <= 2
ORDER BY req.ord, b.time DESC
```

- `instruments.symbol` isn't unique, so `known` is an `EXISTS`, never a join. That way a symbol can't come back twice.
- `since = now - timedelta(days=QUOTE_LOOKBACK_DAYS)`, bound as an aware UTC `datetime` inside `bars` so chunk pruning works. This is slice 187's planning lesson.
- The session date uses `AT TIME ZONE 'UTC'`, as `queries.py` does. A bare `::date` shifts under a non-UTC session timezone.
- The implementing task measures this statement on production, read-only, and records the result in the module docstring.

### D2 — The close is the traded price; the previous close is split-adjusted only

`close` is the latest session's raw close. `previous_close` is the previous session's raw close, put on the same share basis.

```sql
SELECT symbol, ex_date, ratio_to, ratio_from FROM splits
WHERE symbol = ANY(%(two_bar_symbols)s)
  AND ex_date >  %(earliest_previous)s
  AND ex_date <= %(latest)s
```

`earliest_previous` is the oldest previous-session date among those symbols, and `latest` is the newest session date. `quote_rows` then keeps, per symbol, the splits with `previous_session_date < ex_date <= session_date`. It multiplies the previous close by `compute_k_factor` over those splits, which handles any number of them. Dividends are never applied: a stock that goes ex-dividend opens lower, and quote screens show that drop as part of the change.

**Decimal arithmetic.** psycopg returns `close` and the ratios as `Decimal`, and `quote_rows` computes in `Decimal`. Every value is quantized to `Decimal("0.0001")` with `ROUND_HALF_EVEN`, in this order:
1. The adjusted previous close.
2. `change = close - previous_close`, using the quantized previous close.
3. `change_pct = change / previous_close * 100`.

The response model converts to float.

**Bad data stays on its row.** If the previous close is not positive, or any split in the window has a non-positive ratio, `quote_rows` checks that before it calls `compute_k_factor` (which would raise). The row is still served with its own `close`. Its `previous_close`, `previous_session_date`, `change` and `change_pct` are null, and one WARNING line names the symbol and the reason. The rest of the watchlist is unaffected.

**A third price basis.** 180-arch defines two: `/bars` `adjusted=true` (splits and dividends, the default) and `adjusted=false` (raw). The quote's previous close is a third, split-only. No `/bars` setting matches it on every day. The 180-arch amendment and the reference name it, and `basis: "daily_close"` is documented as "raw latest close, split-adjusted previous close".

### D3 — Status and basis

| `status` | When | Price fields |
|---|---|---|
| `unknown_symbol` | Not a known equity. | null |
| `no_recent_close` | Known equity, no daily bar in the last 31 days. | null |
| `realtime_unavailable` | Has a close, and the caller asked for realtime. | filled |
| `ok` | Has a close, and realtime wasn't asked for. | filled |

The rows are checked top to bottom, and the first match wins. Every filled row carries `basis: "daily_close"` (`QuoteBasis`); rows with null prices have a null `basis`. The HTTP status is `200` for every valid request, even when every row is an error. Most clients drop data on a non-2xx response, so the signal goes on the row.

### D4 — Each row names both sessions

`session_date` is the trading day `close` belongs to, and `previous_session_date` is the day `previous_close` belongs to. The change covers the span between them. That's usually one session. After a halt or a missing bar it covers more, and the two dates show it.

### D5 — Symbols

`symbols` is a comma list. Whitespace is trimmed, and case is kept: `aapl` is unknown, as on `/api/v1/bars`. The cap is 100 distinct symbols, and the over-cap `422` names the cap and the count received.

### D6 — Response declarations

The route sets `response_model=QuotesResponse` and returns the model instance, so null fields serialize as `null`. Bars and Kalshi use `timeseries_200(...)` only because they also serve MessagePack.

The `504` is declared on the route with its own description: "the database did not answer in time; retry later". The body comes from the shared `QueryCanceled` handler and suggests narrowing a range or granularity. That advice doesn't apply here, and both references say so for quotes, without changing `/bars`' wire body.

### D7 — No freshness probe

`daily_ohlcv` is a raw table, and `/api/v1/bars` serves `1d` with no probe. A row's `session_date` compared with `expected_session_date` is the freshness answer. The reference also notes that `/api/v1/status`'s `data_status` view counts a day complete 30 minutes after its close (`LATE_BAR_GRACE_PERIOD`). That is a different rule, and a watchlist should use `expected_session_date`.

### D8 — Expected session date

`expected_session_date` is the latest `US_EQUITY_CALENDAR_ID` session whose daily close should be stored at the moment the response is built:

```sql
SELECT max(session_date) FROM trading_sessions
WHERE calendar_id = %(calendar)s
  AND session_close_utc <= %(cutoff)s   -- now - DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS
  AND session_close_utc >  %(floor)s    -- now - EXPECTED_SESSION_SEARCH_DAYS
```

Both bounds are aware `timestamptz`, which `idx_trading_sessions_close` serves.

When no session closed in that window, the field is `null`. That means the calendar's past rows for those 14 days are missing. Extension only writes forward from `MAX(session_date) + 1`, so a stopped extension cannot cause it, and `mt data extend` cannot repair it. The writer that fills past sessions is `populate_trading_sessions` (`data/base/session_population.py`, the one migration 026 uses), and running it is a manual repair. The reference says `null` means "the server's trading calendar is damaged; the rows are still current as of their `session_date`". The rows are still served. There is no `503`.

**One calendar.** An integration test asserts two things over the populated range: the NYSE and NASDAQ sessions are identical, and every equity instrument's `instruments.trading_calendar_id` is one of `US_EQUITY_CALENDAR_IDS`. The writers make this true by construction: the venue map emits only those two, and the rebuild assigns NYSE. The test guards future writes against breaking it. `test_migration_nyse_session_bounds.py` loops over the same calendars but checks bounds, not identity, so the two tests don't overlap.

**The allowance.** `DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS = 9`: the expected session is the latest one that closed at least 9 hours ago.
- **Evidence** (production, read-only, 2026-11-19, the twelve sessions 2026-11-02 to 2026-11-17): the daily pass at 00:35 UTC wrote each session's `daily_ohlcv` rows, about 11,400 per session. The first row landed 3.6 hours after a 21:00 UTC close, and the rows were complete by about 01:35 UTC. The constant's docstring repeats this in two lines.
- **Why not the minute-bar lag.** `MINUTE_PROVIDER_PUBLICATION_LAG` (16 hours) measures the provider's *intraday* endpoint, which publishes far later. It does not apply to the end-of-day close.
- **The trade-off.** A shorter allowance marks every row "behind" for hours after each close. A longer one keeps a failed daily pass hidden for longer. 9 hours sits just past the latest completion seen after the latest close (01:35 after a 21:00 close is 4.6 hours; 9 leaves margin for one slow run).
- **The guard test** derives the lower bound from the schedule. For every NYSE session in the test calendar, the close plus the allowance must be at or after the first `DAILY_PASS_FIRING_TIMES_UTC` firing after that close, plus one hour. It also requires the close plus the allowance to fall before the *second* firing after the close (the 12:35 retry). So an allowance long enough to hide a missed 00:35 pass until the retry fails the test.

The expected session therefore flips 9 hours after each close: 02:00 to 06:00 UTC, depending on early closes and daylight saving. That is after the 00:35 pass has stored the rows. A row reads "behind" only when that pass failed or ran late.

### D9 — Failure modes

There is no `try/except` in the route or the read.

- A statement timeout is a `504`.
- A pool checkout timeout or a dropped connection gets the sanitized `500`, like every pooled route. Checkout waits up to psycopg_pool's default 30 seconds, because the lifespan pool sets no timeout. That default is accepted for this route. A pool-wide bound is an API-wide change, not this slice's.
- At most three short statements run on one connection.

**The latency target** is the 180 plan's: a 100-symbol request returns well under a second on production. The load test is its regression signal. It runs on the dedicated test-database machine, where the bound is a 500 ms median. That machine is slower than production and reached over the LAN (`test/load/conftest.py`). Requests run sequentially, so pool saturation is not exercised. A saturated pool stalls a quotes request for up to 30 seconds before the `500`, and that is a known gap with no guard, shared with every pooled route.

## API Contract

`GET /api/v1/quotes?symbols=<comma list>&realtime=<bool, default false>`

```json
{
  "expected_session_date": "2026-11-17",
  "count": 2,
  "quotes": [
    {"symbol": "AAPL", "status": "ok", "basis": "daily_close",
     "session_date": "2026-11-17", "previous_session_date": "2026-11-16",
     "close": 228.41, "previous_close": 226.9, "change": 1.51, "change_pct": 0.6655,
     "volume": 41233118},
    {"symbol": "NOPE", "status": "unknown_symbol", "basis": null,
     "session_date": null, "previous_session_date": null,
     "close": null, "previous_close": null, "change": null, "change_pct": null,
     "volume": null}
  ]
}
```

These values are made up to show the shape. `count` is the number of rows, which equals the number of distinct symbols requested.

| Status | When |
|---|---|
| `200` | Any valid request. |
| `422` `{"error": ...}` | A repeated `symbols` key, nothing left after trimming, or more than 100 distinct symbols. |
| `422` `{"detail": [...]}` | No `symbols` key, or a `realtime` value that isn't a boolean (FastAPI's own validation). |
| `504` | Statement timeout. |
| `500` | Any other database failure. |

### 180-arch amendments (made in this slice)

Under **Error Handling**, after the 404 line:

> **Revised by slice 191:** `/api/v1/quotes` takes a list, so an unknown symbol is a row with `status: unknown_symbol` inside a `200`, not a `404`. One bad symbol must not fail a watchlist.

Under **What This Does NOT Include**, appended to "Aggregation or computation":

> Exception (slice 191): `/api/v1/quotes` returns a split-adjusted previous close and the change from it (`change`, `change_pct`), computed in `api_server/quote_rows.py` from rows `market/latest_quotes.py` reads. Indicators and other derived series stay out.

Under **Why This Exists**, after the adjustment paragraph:

> **A third basis (slice 191).** Besides `adjusted=true` (splits and dividends) and `adjusted=false` (raw), `/api/v1/quotes` serves a raw latest close against a split-only previous close, so its change matches a quote screen on ex-dividend days.

Under **Endpoints**, a new map entry following the 188 pattern:

> ### Quotes
>
> **Added by slice 191.** `GET /api/v1/quotes?symbols=…&realtime=…`: the last daily close, the split-adjusted previous close and the change for up to 100 equities, plus the expected NYSE session. Specification: `user/slices/191-slice.batch-latest-quotes-for-watchlists.md`.

## Success Criteria

### Functional

- Known equities return `ok` rows in request order, with values equal to `daily_ohlcv`. `realtime=true` returns the same prices with status `realtime_unavailable`.
- An unknown symbol and an index symbol each return one `unknown_symbol` row. A known equity with no bar in 31 days returns `no_recent_close`, also when `realtime=true`.
- A split ex-dated on the latest session puts the previous close on the post-split basis. Two splits in one window multiply. A split dated after the latest session is not applied.
- A one-bar symbol, a non-positive previous close, and a non-positive split ratio each return `ok` with `previous_close`, `previous_session_date`, `change` and `change_pct` null.
- With no calendar session in the D8 window, `expected_session_date` is `null` and the rows are served.
- Each `422` case returns its documented body.

### Technical

- **Unit tests** (`quote_rows`, the parser, and the route through `TestClient` with the read mocked):
  - every status and the precedence order;
  - the split window (inside, before, after, two splits);
  - Decimal rounding with a 3-for-1 split;
  - the bad-data rows;
  - every `422`;
  - the bounds bound as aware datetimes;
  - `compute_k_factor` called with only the in-window splits, so a split after the latest session never reaches it;
  - a driven `QueryCanceled` gives `504` and a driven non-database exception gives the sanitized `500`.
- **The existing 504 pin:** `/api/v1/quotes` is added to the path list in `test_query_canceled.py::test_504_is_declared_on_every_data_route`.
- **Integration tests** (test cluster, through `TestClient`):
  - seeded rows end to end;
  - a symbol with two `instruments` rows returns exactly one row;
  - the `null` expected session;
  - the calendar identity and equity-calendar test;
  - the allowance guard.
- **An envelope test** in `test/integration/test_api_docs_examples.py`, following its pattern: it asserts the quotes top-level keys and the row keys.
- **The load test** `test/load/test_191_quotes_nfr.py`:
  - a new fixture seeds 100 equities, each with two recent daily bars, at least one split inside a window, and NYSE sessions around `now`;
  - the app is built with `create_app(db_url=...)` on that database, never the production URL;
  - it runs with `MT_RUN_LOAD_TESTS=1 uv run python scripts/run_tests.py load -- test/load/test_191_quotes_nfr.py`;
  - the median of repeated 100-symbol requests must be under 500 ms on the dedicated test-database machine (slice 917), with the measured median recorded beside the bound.
- **The OpenAPI artifact:** `uv run python scripts/dump_openapi.py` regenerates it, `--check` exits 0, and `EXPECTED_ARTIFACT_PATH_COUNT` goes from 27 to 28.
- **Lint and types:** ruff format and ruff check are clean on touched files, and mypy reports no new errors.

### Docs

`reference.md` and `agents.md` describe:
- the route, every status and the precedence order, and `basis`;
- the split-only rule and how it differs from `/bars`;
- that quotes counts only equities as known, where `/bars` accepts any instrument row;
- the difference from `/status`;
- what a `null` expected session means;
- the 504 advice that doesn't apply to quotes;
- both `422` shapes.

**Doc gate mechanics.** Both files get a `<!-- endpoint: /api/v1/quotes -->` section. It lists the parameters `symbols` and `realtime` and the statuses `200`, `422` and `504`. `500` is left out because no route declares it. `API_MAX_QUOTE_SYMBOLS`, `QUOTE_LOOKBACK_DAYS` and `DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS` carry `<!-- from: -->` markers. Every `curl` block is followed by `*Captured YYYY-MM-DD`. `check_api_docs.py --check` exits 0.

**Capturing the examples.** From the checkout on manta9000:
1. Read the production URL into the shell only, with `sudo cat /etc/manta-trading.env` (an allowed sudo rule), and export `MT_TIMESCALE_DB_URL` for this one shell.
2. Run `uv run mt serve --host 127.0.0.1 --port 8101`. This binds loopback only, because the app allows CORS `*`, and 8101 avoids the service's 8100.
3. Capture the examples, stop the server, and close the shell. Nothing is written to `.env`.

The route is read-only.

**Architecture landed.** The three 180-arch amendments above are in the file, and the `queries.py` docstring sentence is updated to name the exception.

### Production check after release

After the release deploys (`scripts/upgrade_production.py`, which restarts `mt-serve.service`), confirm `/opt/manta-trading/.venv/bin/mt --version` shows the release, then run:

```bash
curl -s 'http://localhost:8100/api/v1/quotes?symbols=AAPL,SPY,NOPE' | jq
curl -s 'http://localhost:8100/api/v1/quotes?symbols=AAPL,SPY&realtime=true' | jq '.quotes[].status'
curl -s -o /dev/null -w '%{http_code}\n' 'http://localhost:8100/api/v1/quotes?symbols=AAPL&symbols=SPY'
```

Expect:
- two `ok` rows and one `unknown_symbol`;
- `realtime_unavailable` twice, with the same prices;
- `422`.

A 100-equity request must return `200` in under a second; that's the 180 plan's bound.

Then tell mt-ui the shape, with a pointer to the reference section.
