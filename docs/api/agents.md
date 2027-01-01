---
docType: reference
title: Data Serving API — agent reference
project: trading-data
dateCreated: 20260916
dateUpdated: 20261226
status: complete
---

# Data Serving API — agent reference

For an LLM client choosing a route by the question it is trying to answer.

This document is **capability-indexed**: §2 lists questions, not routes. Each
entry names the route that answers it, the shape that comes back, and — the
part that matters most — the routes that look like they answer it and do not.
Every near-miss below returns `200` with a confidently wrong answer.

The **route-indexed** companion, with full field tables, units and executed
examples, is [`reference.md`](reference.md). This file does not repeat those
tables; it tells you which route to call and how to read what happens.

## 1. Orientation

- **Read-only.** Every route is `GET`. Nothing in this API mutates anything.
- **No authentication.** No API key, no token, no header.
- **Base URL**: all routes are prefixed `/api/v1`. The server default is
  `0.0.0.0:8100`.
- **Every response is JSON** unless you ask for msgpack with `format=msgpack`,
  which the time-series routes accept. It saves 13–34% (see
  [`reference.md` §7](reference.md#7-msgpack-what-it-actually-saves)); prefer
  JSON unless bandwidth is the constraint.
- **All timestamps are UTC**, RFC 3339 with a `Z` suffix. Naive input is read
  as UTC.
- **Fields ending `_dollars` or `_fp` are decimal strings**, not numbers:
  `"0.4900"`. Parse into a decimal type, never a float.
- **Date windows are inclusive at both ends**, with three exceptions:
  the Kalshi candlesticks and trades routes, half-open `[start, end)` (a bare
  `end` date still means through the end of that day); `/api/v1/gaps`, whose day end is exclusive at the next midnight, and every
  `/api/v1/futures/*` route, whose `start`/`end` are session dates with `end`
  exclusive (§3).
- **No pagination.** A request is answered completely or refused with `422`.

## 2. Capability index

### "Is the server up?"

`GET /api/v1/health` → `{status, db, coverage, tick_db}` (`tick_detail` when
`tick_db` is not `ok`).

<!-- endpoint: /api/v1/health
     params: -
     errors: 200 -->

**Not this:** `/api/v1/overview` will also tell you the server is up, but it
does real database work to do it. Use `/health` for liveness.

### "Is anything running right now, and how far along?"

`GET /api/v1/overview` → `{now, passes[], sources[], health, universe}`.

<!-- endpoint: /api/v1/overview
     params: -
     errors: 504 -->

Each entry in `passes[]` has `running[]` (empty when idle), `last_run` with its
`outcome`, `next_firing`, and `cadence`.

**Not this: `/api/v1/status`.** This is the most common wrong turn in this API.
`/api/v1/status` reports **per-symbol data health** — whether stored bars are
complete — not whether a process is running. It will answer `200` with rows
about symbols and tell you nothing about what is executing. "Is it running" is
`/api/v1/overview`.

**Note:** `running[]` rows carry **no `abandoned` field**. A run whose process
died still appears in `running[]`. The API cannot tell — the recorded pid may
belong to another host. Do not infer liveness from `running[]` alone; check
`next_firing` and `last_run` too, or run `mt data overview` on the owning host.

### "Is my data fresh / complete for this symbol?"

`GET /api/v1/status?symbol=SPY&all=true` → per-symbol, per-granularity health
rows plus a whole-registry `summary` and a `coverage` verdict.

<!-- endpoint: /api/v1/status
     params: symbol:string, health:string, granularity:daily|minute,
             all:boolean
     errors: 422, 504 -->

**Pass `all=true`** unless you specifically want unhealthy rows. The default
filter returns only `GAPS`, `STALE` and `FAILED` entries, so a healthy symbol
answers `count: 0` — see §4.

**Not this: `/api/v1/health`.** Its `coverage` field is a coarse whole-system
verdict. It says nothing about your symbol, and it will say `ok` while the
symbol you care about has a year missing.

**Note:** this route's `granularity` takes `daily` or `minute` — the storage
family — **not** a granularity token like `1m`. See §7.

### "What bars do you have for this symbol?"

`GET /api/v1/bars/{symbol}?granularity=1d&start=…&end=…` →
`{symbol, granularity, adjusted, prints, is_stale, stamp, applied, count, bars[]}`.
`applied` echoes every query parameter used, defaults included, so a parameter
you did not send still shows its value.

`timestamp` is each bar's start (`stamp: "period_start"`), and a bar covers one
`granularity` from it. A session bar (`session=regular|extended`) also carries
`period_end`, because the last bar of a phase is cut short. Each bar carries
`closing_print`. A bar is over once its end is past; check `is_stale` for
whether the server has all of it
([`reference.md` §2.9](reference.md#29-bar-periods)).

<!-- endpoint: /api/v1/bars/{symbol}
     params: granularity:Granularity, start:date, end:date, limit:integer,
             adjusted:boolean, prints:PrintMode, session:SessionMode,
             format:json|msgpack
     errors: 404, 422, 504 -->

`start` and `end` are inclusive dates. For "the latest N bars" pass `limit=N`
instead of `start` (with `end` to page back); a sparse symbol returns what it
has. Check `is_stale`: `true` means the
aggregate serving this grain is behind its source and the bars may be
incomplete. It is always `false` for `1m` and `1d`, which are raw — by
construction, not by luck.

**Spikes in minute bars.** EODHD's minute bars (see below) include off-tape trades
(late-reported, average-price, prior-reference) that appear as tall isolated
wicks, mostly outside 09:30–16:00 ET. The default, `prints=eligible`, clamps
them into each bar's eligible range and drops minutes whose four prices are
all off-tape, volume included; `5m` to `4h` bars are built from those
minutes, so a bucket of only off-tape minutes is absent too. `1d` and coarser
are end-of-day bars, served unchanged. **Changed in slice 173:** the default
was `prints=all`, and `5m`+ bars carried raw highs and lows. `prints=all`
(raw, stored bars) is served at `1m` only; at any other grain it is a `422`.
The response's `prints` says which you got. In minutes built from trades an
off-tape trade counts in the volume and sets no price; only a minute without any
other trade is marked. An off-exchange trade more than 0.5% from the exchanges'
prices around it is off-tape too: any between 04:00 and 09:30 ET and after the close,
odd lots in regular hours.

**Bars that start at the open: `session`.** By default intraday buckets are
UTC-aligned, so an equity `1h` bar straddles 09:30 ET. Pass `session=regular`
for bars anchored at the open, regular hours only, or `session=extended` for
pre (04:00-09:30), regular (09:30-16:00) and post (16:00-20:00 ET) phases, each
bucketed from its own start. No bar crosses a phase, so the last bar of a phase
can be short: regular `1h` is 7 bars, the last 15:30-16:00; extended `1h` is 6 +
7 + 4. `timestamp` is the bucket start. In session mode `start`/`end` are
session dates, each bar carries `session_date` and `phase`, and only `1m`-`4h`
are allowed (`1d`+ is a `422`, `reason: session_granularity`). Early closes
(13:00, late session to 17:00) come from the calendar. A range ending past the
calendar's known holidays is a `422` with `reason: calendar_horizon` and
`holidays_seeded_through`; one reading too many session minutes is a `422` with
`reason: minute_ceiling`, `limit` and `estimate` (narrow the window, or lower `limit`:
`limit` times the bar width in minutes counts against the same ceiling).

**Where the minute bars come from.** Equity `1m` to `4h` bars are current: every
night the session that has just ended is added. Sessions from 2026-12-07 on are
built from trades. Those from 2023-06-20 to 2026-12-04 are being replaced by
trade-built ones, newest first. Sessions not replaced yet, a few that stay as they
are, and everything before 2023-06-20 are EODHD's bars, whose volume is wrong. No
field says which source a bar has.

**Closing volume: use `1d` for a day's volume.** Do not add up a calendar day's
intraday bars for it: an evening's trades (from the extended close, 20:00 ET, on)
count toward the **next** session. From one session's extended close to the next
one's, trade-built `1m` bars with `prints=all` add up to `1d` volume;
`prints=eligible` and `5m` to `4h` leave out minutes without a real price, about
1-2% of the volume. In EODHD's bars the closing auction (16:00 ET, 13:00 on early
closes) is missing through about 2023-06-20 and counted several times after it: in
the 16:00 minute, and again at 16:10, 18:30 and 19:00 ET (20:00 for NYSE Arca
ETFs; all three hours earlier on early closes). UTC-aligned `5m` to `4h` bars
holding those minutes, and the post-market bars of `session=extended`, carry the
fault. `session=regular` bars end before the auction and leave it out in every
year and for every source.

**The close-stamp bar.** In EODHD's sessions some symbols (NYSE Arca and Cboe BZX
ETFs such as SPY; NYSE stocks on early closes) carry a single-price bar stamped at
the extended close (20:00 ET, 17:00 on early closes) at the official closing
price. Its volume is a copy of the closing auction's. It is in no session bar, and
`prints=eligible` serves it only when it is not marked off-tape.
`closing_print: true` identifies it (never in a session built from trades); `null`
means the calendar cannot say, not that it is not one.

**Adjustment dates.** Adjusted intraday bars take the factor of their New York
date, so post-market minutes after 19:00 ET (past midnight UTC in winter) are
adjusted with their own session. Changed in slice 174: they used to take the
next UTC day's factor on the evening before an ex-date.

### "Does this symbol exist? What range do you have?"

`GET /api/v1/symbols/{symbol}` → instrument metadata plus an `available` map of
granularity to `{start, end}`. `calendar` is the instrument's trading calendar
id (`null` when it has none), for the sessions route. `close_only_from` is the first
session from which an index has only a close (its `open`, `high` and `low` equal it), else
`null`.

<!-- endpoint: /api/v1/symbols/{symbol}
     params: -
     errors: 404, 422, 504 -->

This is the **existence check**: an unknown symbol is a `404` here. An empty
`available` means "known symbol, no bars".

A ticker names the company trading under it now. When a ticker was reused, an
earlier holder is the symbol with an `_old`, `_old1`, … suffix:
delisted, with its full history. `ANT` is Anthropic; `ANT_old` is Anteon
International Corp.

`end` is exact. `start` is as of the last coverage materialization and can be
later than the true first bar, never earlier — do not treat it as a hard floor
when deciding what to request.

**Not this: `/api/v1/gaps/{symbol}`.** A symbol with no recorded gaps and a
symbol with perfect data both answer `count: 0`. It cannot tell you whether a
symbol exists.

### "What symbols are there?"

`GET /api/v1/symbols?search=SPY` → `{symbols[]}`.

<!-- endpoint: /api/v1/symbols
     params: search:string
     errors: 422, 504 -->

`search` matches the start of the ticker or anywhere in the company name,
case-insensitive (`search=apple` finds AAPL); exact ticker first, then ticker
prefixes, then name matches. Each row carries `name` (null when unknown).
Indices are `{code}.INDX` (`/api/v1/bars/VIX.INDX`, `/api/v1/bars/GSPC.INDX`);
a bare code such as `DJT` is always the equity. Index volume is not meaningful. An index
with `active: false` gets no new bars. Market breadth is calculated here and ends in
`.CALC` (`ADVN.CALC`, `TRIN.CALC`); the table of index sources is in
[`reference.md` §3.4](reference.md#34-get-apiv1symbolssymbol). An unfiltered call is allowed and returns the whole
registry (about 32,000 rows, 3 MB); there is no row ceiling on this route.

### "What is this instrument, and what do you hold for it?"

`GET /api/v1/instruments/{instrument_id}?market=` answers in one shape for every
market: `{instrument_id, market, terms, lifecycle, continuous, fields,
served_from}`.

<!-- endpoint: /api/v1/instruments/{instrument_id}
     params: market:MarketId
     errors: 404, 422, 503, 504 -->

The id is the one the data routes take: an equity or index symbol, a futures
contract (`ESZ4`) or product (`ES`), or a Kalshi market ticker. Field tables and
examples are in
[`reference.md` §3.10](reference.md#310-get-apiv1instrumentsinstrument_id).

**Send `market` when you know it (§7).** The id alone can name two instruments:
`ES` is a futures product and Eversource Energy, and `GC` is a futures product
and a delisted equity. Without `market` those are a `422` with
`reason: ambiguous_instrument` and the candidates in `markets`; repeat the
request with one of them.

**Every key is always there; read `null` as "not known, or does not apply":**

| `null` in | Means |
|---|---|
| `market.calendar` | The market is always open (Kalshi). |
| any of `terms` | Not known, or this kind of instrument has none. Never treat it as zero or one. |
| `lifecycle.end_of_life` | It has no end, or none is known yet. |
| a `time` in `lifecycle` | It happened, or will, and the date is not known. The first bar held is **not** a listing date. |
| a token in `served_from` | Nothing is held at that granularity. |

`served_from` is a lower bound: nothing is held before the instant, and a bar at
it is not promised. For equities it is as of the last coverage refresh, so
history loaded since then can begin earlier.

**Failures**: `404` is an id no market holds, or not the `market` you asked for.
`503` and `504` are in §5. An id that can be a future needs the tick database
unless you name another market, so `market=us_equity` answers for `ES` while that
database is down.

**Not this: `/api/v1/symbols/{symbol}`.** It knows equities and indices only, so
`ES` there is Eversource Energy, with no warning. Use it for an equity's
coverage ranges with their ends, or `1w` `1mo` `1q`, which are not here.

### "Where is data missing for this symbol?"

`GET /api/v1/gaps/{symbol}?granularity=1m&start=…&end=…` → `{symbol, count, gaps[]}`.

<!-- endpoint: /api/v1/gaps/{symbol}
     params: granularity:Granularity, start:date, end:date
     errors: 422, 504 -->

Each gap carries `fetch_status`: `UNKNOWN` and `FAILED_RETRYABLE` are still
being retried; `PROVIDER_HOLE` (the provider says there is nothing there) and
`RETRY_EXHAUSTED` are terminal. A `PROVIDER_HOLE` is not a defect to wait out.

**Note:** this route's `end` is exclusive at the next midnight — the one
window-semantics exception in the API — and the response echoes the storage
**family** (`minute`), not the granularity you sent (`1m`).

### "What is the last price and the day's change for these symbols?"

`GET /api/v1/quotes?symbols=AAPL,SPY` → `{expected_session_date, count, quotes[]}`,
one row per distinct symbol in request order: `symbol, status, basis,
session_date, previous_session_date, close, previous_close, change, change_pct,
volume`. Stocks and ETFs only.

<!-- endpoint: /api/v1/quotes
     params: symbols:string, realtime:boolean
     errors: 200, 422, 504 -->

Up to 100 distinct symbols per call; use this instead of one `/bars` call per symbol.
<!-- from: manta_trading.constants.API_MAX_QUOTE_SYMBOLS -->
Trimmed, repeats dropped, case kept. **Every valid request is a `200`**; read
each row's `status`, checked in this order, first match wins:

| `status` | Meaning | Prices |
|---|---|---|
| `unknown_symbol` | Not a known stock or ETF. Indices (`GSPC.INDX`) land here, though `/bars` serves them. | `null` |
| `no_recent_close` | Known, but no daily bar in the lookback window (also with `realtime=true`). | `null` |
| `realtime_unavailable` | You sent `realtime=true`; none is held, so this is the latest daily close. | filled |
| `ok` | The latest daily close. | filled |

The lookback is 31 days.
<!-- from: manta_trading.constants.QUOTE_LOOKBACK_DAYS -->
A filled row with `previous_close: null` (one bar in the window, or bad stored
data) still has a valid `close`.

**The prices are a third basis** (`basis: daily_close`): `close` raw,
`previous_close` split-adjusted only, never dividend-adjusted, so `change`
matches a quote screen on ex-dividend days. Neither `/bars` `adjusted=true` nor
`adjusted=false` reproduces it.

**Behind or current?** Compare each row's `session_date` with
`expected_session_date`, the latest NYSE session that should be stored by now.
It advances 9 hours after each close.
<!-- from: manta_trading.constants.DAILY_CLOSE_PUBLICATION_ALLOWANCE_HOURS -->
Do not use `/api/v1/status` for this: its 30-minute grace
(`LATE_BAR_GRACE_PERIOD`) is a different rule. `expected_session_date: null`
means the server's trading calendar is damaged; the rows are still current as
of their `session_date`. Do not retry; an operator must regenerate the calendar
rows (`mt data extend` cannot).

**Failures.** `422` `{"error": …}`: `symbols` given twice, empty after trimming,
or over the cap (do not retry; fix the list). `422` `{"detail": [...]}`: no
`symbols` key or a non-boolean `realtime`. `504`: retry later; the shared
body's advice to narrow a range does not apply here. `500`: once, then stop.

### "Is this date a trading day, and when does its session open and close?"

`GET /api/v1/calendars/{calendar_id}/sessions?start=&end=` →
`{calendar_id, timezone, start, end, count, sessions[]}`, one row per date, both
ends inclusive, closed dates included: `session_date, status, open_time,
close_time, extended_open_time, extended_close_time, holiday_name`.

<!-- endpoint: /api/v1/calendars/{calendar_id}/sessions
     params: start:date, end:date
     errors: 404, 422, 504 -->

The status is one of `open`, `closed`, `early_close` or `late_open`.
<!-- from: manta_trading.market.calendar_days.SessionStatus -->

The calendar id comes from `GET /api/v1/calendars` →
`{calendars[{calendar_id, name, timezone, has_extended_hours,
holidays_seeded_through}], count}`, or from `calendar` on
`/api/v1/symbols/{symbol}` or `/api/v1/futures/products`.

<!-- endpoint: /api/v1/calendars
     params: -
     errors: 504 -->

- The instants are UTC and are the authority: a `late_open` date can also close
  early, so compute when a bar is complete from `close_time`, not from `status`.
- `session_date` is the calendar's own date. A CME session opens the previous
  calendar day, and its Sunday is `closed`.
- All four instants are `null` on a closed date; the extended pair is also
  `null` on the CME calendars.

**Failures.** `404`: unknown calendar id. `422`, none of them retryable:
`range_reversed`; `calendar_horizon` (`end` is past `holidays_seeded_through`);
or `calendar_span`, a range outside the sessions the calendar holds, which
the message names. A range is never shortened for you.

### "What prediction markets exist?"

Start with search if you have words ("fed rate", "bitcoin"); start at the
categories if you are browsing; start at the series if you already have a
ticker.

`GET /api/v1/kalshi/search?q=…&limit=…` → ranked series, events and open
markets whose titles match the words, grouped in that order; each hit carries
its parent tickers.

<!-- endpoint: /api/v1/kalshi/search
     params: q:string, limit:integer
     errors: 422, 504 -->

Search the words a title would use: it stems and tolerates a typo, but has **no
synonyms** ("rate cut" will not find "funds rate"). Only open markets are
searched; reach a closed one through its event. It returns at most `limit`
(default 10, maximum 50) hits per group, best first, and never `422`s for a
broad query: add a word or follow a hit down instead. An empty group means
nothing matched at that level. A `422` means `q` was blank or `limit` was out
of range, so fix the request rather than retry.

Then, in containment order:

`GET /api/v1/kalshi/categories` → every category with its series count.

<!-- endpoint: /api/v1/kalshi/categories
     params: -
     errors: 504 -->

**Start here.** Categories are free text Kalshi assigns, not a fixed
vocabulary, so this is the only way to learn what `category=` accepts below.
The counts double as a size map: a category with 390 series needs a `search`
filter, not a bare listing.

`GET /api/v1/kalshi/series?category=…&search=…` → series matching the filter.

<!-- endpoint: /api/v1/kalshi/series
     params: category:string, search:string
     errors: 422, 504 -->

14,092 series exist. An unfiltered call is close to the row ceiling; filter.

`GET /api/v1/kalshi/series/{ticker}` → one series.

<!-- endpoint: /api/v1/kalshi/series/{ticker}
     params: -
     errors: 404, 422, 504 -->

`GET /api/v1/kalshi/series/{ticker}/events?strike_from=…&strike_to=…` → that
series' events, optionally bounded by strike date (both bounds inclusive,
full timestamps accepted).

<!-- endpoint: /api/v1/kalshi/series/{ticker}/events
     params: strike_from:date-time, strike_to:date-time
     errors: 404, 422, 504 -->

`GET /api/v1/kalshi/events/{event_ticker}` → one event.

<!-- endpoint: /api/v1/kalshi/events/{event_ticker}
     params: -
     errors: 404, 422, 504 -->

`GET /api/v1/kalshi/events/{event_ticker}/markets?status=…` → that event's
markets, optionally filtered by a comma-separated list of status tokens (§7).

<!-- endpoint: /api/v1/kalshi/events/{event_ticker}/markets
     params: status:string
     errors: 404, 422, 504 -->

`GET /api/v1/kalshi/markets/{ticker}` → one market, with `lifecycle`,
`settlement` and `economics` groups.

<!-- endpoint: /api/v1/kalshi/markets/{ticker}
     params: -
     errors: 404, 422, 504 -->

`settlement` is present on **every** market, with all five fields `null` until
it settles. An absent object and an unsettled market would otherwise be
indistinguishable. Check `settlement.result` for `yes`/`no`/`null`, not for the
presence of the object.

### "How did this market trade?"

`GET /api/v1/kalshi/markets/{ticker}/candlesticks?period_minutes=…&start=…&end=…`
→ periodic bid/ask/price candles; `period_minutes` is `1`, `60` or `1440`.

<!-- endpoint: /api/v1/kalshi/markets/{ticker}/candlesticks
     params: period_minutes:CandlePeriod, start:date|date-time, end:date|date-time, format:json|msgpack
     errors: 404, 422, 504 -->

Hourly and daily candles are built from the stored minutes. The newest one is
partial if it ends after `complete_through` (no flag is served).

`end_period_ts` is each candle's end (`stamp: "period_end"`), and it covers the
`period_minutes` before it. A candle is complete when `end_period_ts` is at or
before `complete_through`.

**Check `collected` before reading `count`.** `collected: false` means this
market is not in the candle collection set at all — no candles are stored for
it, ever. That is a different fact from an empty window.

`GET /api/v1/kalshi/markets/{ticker}/trades?start=…&end=…` → the trade tape.

<!-- endpoint: /api/v1/kalshi/markets/{ticker}/trades
     params: start:date|date-time, end:date|date-time, format:json|msgpack
     errors: 404, 422, 504 -->

**Check `tape_filtered` before reading `count`.** `tape_filtered: true` means
this market's category is excluded from trade collection by policy, so an empty
window is expected rather than a gap.

### "How many provider credits are left?"

`GET /api/v1/credits` → `{credits: {used, daily_limit, extra, remaining}, error}`.

<!-- endpoint: /api/v1/credits
     params: -
     errors: - -->

**Always `200`.** An unset key or an unreachable provider arrives as `error`
text with `credits: null` — check `error` before reading `credits`. There is no
`504` and no error status: a provider that will not answer is a condition this
route reports, not a fault of the server.

**This is the one route that makes an outbound network call.** It is slower
than the rest and fails in ways a database read cannot. Do not poll it the way
you would poll `/api/v1/overview`.

### "What futures products and contracts are there, and which is active?"

`GET /api/v1/futures/products` → `{products[{product, name, calendar, active[]}]}`:
for each product, the contract each status rule (`v.0`, `c.0`) names for the
latest complete session, and the next roll when known.

<!-- endpoint: /api/v1/futures/products
     params: -
     errors: 503, 504 -->

`GET /api/v1/futures/products/{product}/contracts` → every defined instrument,
spreads included, with `held: {first_session, last_session}` or null.

<!-- endpoint: /api/v1/futures/products/{product}/contracts
     params: -
     errors: 404, 503, 504 -->

**Not this:** `/api/v1/symbols` lists the equity universe; futures are not in
it.

### "Which contract serves each session, and when does it roll?"

`GET /api/v1/futures/products/{product}/schedule?rule=&start=&end=` →
`{segments[], answers[], unresolved[]}`. Read `segments` for the runs and
`unresolved` for sessions the rule cannot answer. Each segment's `basis` names
the tier its roll was decided from (`tick_tier`, `bar_1m`, or `statistics` for
`n`; null for `c`).

<!-- endpoint: /api/v1/futures/products/{product}/schedule
     params: rule:string, start:date, end:date
     errors: 404, 422, 503, 504 -->

### "Give me futures ticks."

`GET /api/v1/futures/contracts/{symbol}/ticks` for one contract, or
`GET /api/v1/futures/products/{product}/ticks?rule=` for a product stitched by
a roll rule. The body is **columnar**: `blocks[]`, one per session and
contract, each with `session_date`, `raw_symbol`, `instrument_id` and `count`
once, and one array per field. To decode a block:

- time of tick `i` = `int(ts_base)` + `ts_event[0] + … + ts_event[i]`
  (`ts_base` is text; `ts_event` holds nanosecond deltas, the first 0). Use
  64-bit integers, never floats.
- price = integer × 10^−`price_scale` (`price_scale` is 9); `null` is an
  undefined price. Same for `bid_px`, `ask_px`.
- `side[i]` is one character: `B`, `A`, `N`.
- `(ts_event, sequence, sequence_ordinal)` is the stream key; ticks come in that
  order. Bid/ask columns are `null` on trades-tier ticks and never missing.
  Order counts (`bid_ct`, `ask_ct`) are not served.

<!-- endpoint: /api/v1/futures/contracts/{symbol}/ticks
     params: start:date, end:date, from:date-time, until:date-time,
             format:json|msgpack
     errors: 404, 422, 503, 504 -->

<!-- endpoint: /api/v1/futures/products/{product}/ticks
     params: rule:string, start:date, end:date, from:date-time,
             until:date-time, format:json|msgpack
     errors: 404, 422, 503, 504 -->

**A whole busy session is always refused** (up to ~690,000 ticks against a
75,000-row ceiling). Ask for a few minutes with `from`/`until` and page (§3).

### "Give me futures bars."

`GET /api/v1/futures/contracts/{symbol}/bars?granularity=` or
`GET /api/v1/futures/products/{product}/bars?granularity=&rule=`. Any whole
number of seconds, minutes or hours up to `24h` (`1s`, `15s`, `90m`, `4h`), or
`1d`. Each session comes from held provider bars that can make the size, else is
cut from its ticks; production holds no provider bars, so today every bar is cut
from ticks. `sources` lists each run of sessions and its source (`ticks` or
`ohlcv-1m`); `applied` echoes every parameter used, defaults included. Buckets
start at the session open (`4h` at 17:00, 21:00, 01:00, 05:00, 09:00, 13:00
Chicago time; the last is short), a bar never crosses a session, and `1d` is the
whole session. `from`/`until` select bars by start, each kept whole: a busy
session at `1s` is over the row ceiling, so page it. A tick cut is refused with
a `422` past `MT_API_MAX_TIME_BAR_TRADES` trades (default 2,000,000); narrow
`start`/`end`. On a regular session `5m`, `15m` and `1h` can end with a stub bar
stamped at the close; it is real data, not a fault. `time` is each bar's start
(`stamp: "period_start"`), and each bar carries `period_end`, cut at the session
close (equal to `time` for the stub); the session's last bar includes the close
instant. A bar is over once `period_end` is past; a session in `incomplete` may
not be fully held.

<!-- endpoint: /api/v1/futures/contracts/{symbol}/bars
     params: granularity:string, start:date, end:date, from:date-time,
             until:date-time, format:json|msgpack
     errors: 404, 422, 503, 504 -->

<!-- endpoint: /api/v1/futures/products/{product}/bars
     params: granularity:string, rule:string, start:date, end:date,
             from:date-time, until:date-time, format:json|msgpack
     errors: 404, 422, 503, 504 -->

**Not this:** `/api/v1/bars/{symbol}` is the equity store. It does not know
futures symbols, and its `end` is inclusive.

### "Give me futures tick bars."

`GET /api/v1/futures/contracts/{symbol}/tick-bars?ticks_per_bar=N` or
`GET /api/v1/futures/products/{product}/tick-bars?ticks_per_bar=N&rule=` → bars
of N trades, any `N` ≥ 1, cut from the stored ticks. Each bar has
`session_date`, `index` (0-based, restarting at every session open),
`open_time`/`close_time` (first and last trade), OHLC, `volume`, `trade_count`,
`buy_volume`/`sell_volume` (side `N` trades count in `volume` only), the
`bid_px`/`ask_px` of its last trade, and `partial`, true only for a session's
last bar with fewer than N trades. `(session_date, index)` is unique and
ascending. `from`/`until` select bars by `open_time` and never change a bar.
A bar covers `open_time` to `close_time`, closed at both ends. A bar with `partial: false` holds its N trades and is complete, unless its
session is in `incomplete`.

<!-- endpoint: /api/v1/futures/contracts/{symbol}/tick-bars
     params: ticks_per_bar:integer, start:date, end:date, from:date-time,
             until:date-time, format:json|msgpack
     errors: 404, 422, 503, 504 -->

<!-- endpoint: /api/v1/futures/products/{product}/tick-bars
     params: ticks_per_bar:integer, rule:string, start:date, end:date,
             from:date-time, until:date-time, format:json|msgpack
     errors: 404, 422, 503, 504 -->

**Two refusals, both `422`:** too many trades to scan (`the request scans …
trades, over the … trade limit; narrow start/end`: the server counts whole
sessions before reading anything, so narrow `start`/`end`), or too many bars
(`… row limit; raise ticks_per_bar, or narrow start/end or from/until`). A `500`
naming a session means the stored ticks are faulty: retrying will not help;
report it. An `incomplete` session's bars can change once it is completed.

**Not this:** `/bars` are time bars (fixed durations); tick bars are fixed
counts of trades.

**Before trusting a product read, check three arrays:** `segments` (which
contract served which sessions, and from which tier's data the roll was decided,
`basis`), `unresolved` (sessions with no rows at all),
and `incomplete` (sessions whose rows may be partial: for bars, sessions cut from
ticks that are not completely loaded, or holding neither ticks nor provider
bars). All three come with HTTP `200`.

## 3. Choosing a window

The ceiling is **75,000 rows**, shared by every list and time-series route.
<!-- from: manta_trading.constants.API_MAX_BARS_PER_REQUEST -->

It counts **rows, not bytes**, and there is no pagination: a request is
answered completely or refused with `422`. Exceeding it is not an error to
retry — it is an instruction to ask for less.

Maximum span per bars request, at the default ceiling:

| Granularity | Max span |
|---|---|
| `1m` | ~113 days |
| `5m` | ~565 days |
| `15m` | ~1,697 days |
| `1h` and coarser | effectively unbounded |

**Splitting a too-large request.** The `422` message names the estimate, the
ceiling and the maximum span for that granularity, so you can compute the split
without a second probe:

```
requested range spans about 3,167,495 1m bars, over the 75,000 bar limit;
at 1m request at most 113 days per call, or use a coarser granularity
```

Two valid responses: issue ⌈span ÷ 113 days⌉ sequential requests, or move to a
coarser granularity if you do not need minute resolution. A third — retrying
the same request — is never correct.

Equity bars are refused from an **estimate** computed before any database work.
Kalshi routes take an exact `count(*)` first and quote the real number.
Futures routes stop reading at the ceiling and quote no count.

**Futures windows are different.** `start` and `end` are session dates and
`end` is **exclusive**: `start=2024-09-16&end=2024-09-21` is five sessions,
09-16 through 09-20. Every futures series route also takes `from`/`until`,
UTC instants, half-open `[from, until)`. With no `start`/`end`, the sessions
`[from, until)` reaches are the ones planned, so `incomplete` and `unresolved`
describe only that window. Omit all four to get every held session. To read a
session larger than the ceiling, page: take a window, and use its `until` as
the next request's `from`; pages never overlap or skip. A refusal reads
`the request matches more than the 75,000 row limit; narrow start/end or
from/until`.

## 4. Reading a result

**A `200` with `count: 0` is the normal case, not an error.** Weekends,
holidays, pre-listing dates and quiet markets all produce it. Never retry a
`count: 0`; nothing about it will change on a second identical call.

**Telling "no data" from "wrong identifier":**

| Observation | Means |
|---|---|
| `404` | The identifier is unknown. **Only** that. |
| `200`, `count: 0`, on `/api/v1/status` | **Nothing is wrong.** The default filter returns only unhealthy rows. Pass `all=true` to see healthy ones. |
| `200`, `count: 0`, `collected: false` | This market has no candles stored, ever. Not an empty window. |
| `200`, `count: 0`, `tape_filtered: true` | Trades for this category are excluded by policy. Expected, not a gap. |
| `200`, `count: 0`, window outside `coverage_from` … `complete_through` | You asked outside the stored range. |
| `200`, `count: 0`, none of the above | Genuinely no activity in that window. |
| `200`, empty `available` on `/api/v1/symbols/{symbol}` | Known symbol, no bars. |

`complete_through` is what was **requested and stored through**, not the newest
stored row — a quiet market produces no candle for a period it was nonetheless
asked for, so the two differ. `tape_complete_through: null` means the trades
phase has never run, not that the tape is empty.

## 5. Failure modes and retry verdicts

Every status this API can return, with an explicit verdict and the parameter
change that resolves it.

| Status | Retry? | What to do |
|---|---|---|
| `200` with `count: 0` | **No.** Nothing is wrong. | Read §4 — the response tells you which of the five meanings applies. Do not re-request. |
| `404` | **No.** The identifier is unknown. | Check spelling; use `/api/v1/symbols/{symbol}`, `/api/v1/calendars` or the Kalshi catalog routes to find a valid one. On `/api/v1/instruments/{instrument_id}` it can also mean the `market` you sent does not hold the id: drop `market`, or send another. Retrying will never succeed. |
| `422` | **No. Retrying the same request cannot help.** | The request is malformed or asks for too much. **Narrow the window**, filter the list, fix the reversed range, or correct the invalid token. A calendar sessions range outside the dates the calendar holds needs moving inside the dates the message names; narrowing alone does not help. An instrument id that names several instruments needs `market`, set to one of the `markets` in the body. The message names what to change. |
| `500` | **Once, then stop.** | An unexpected server fault; the body is sanitized. If it repeats, the server needs attention — a client cannot fix it. |
| `503` | **Later, not now.** | Futures routes, and `/api/v1/instruments/{instrument_id}` for an id that can be a future: the tick database is down or unconfigured; equities routes are unaffected. If the id is not a future, sending its `market` avoids it. `not configured …` and `migrations pending …` need an operator, so do not retry those; `unreachable: …` may clear. `/api/v1/health`'s `tick_db` says which without failing. |
| `504` | **Yes, retry may help.** | The database cancelled the query at the statement timeout. The same request may succeed under lighter load, but **narrowing the window is more reliable** than retrying unchanged. |

### What a `504` does not mean

`statement_timeout` bounds **a single statement**, not a request. A route that
issues several statements can run far past the timeout budget without any one
statement being cancelled: slice 186 measured a **95-second request under a
20-second budget**
([`180-arch.data-serving.md:291`](../../project-documents/user/architecture/180-arch.data-serving.md)).
Request latency is not enforced anywhere in this API.

Two consequences, stated so you do not have to infer them:

1. **A slow request is not a hung one.** It may still return. Set your own
   client timeout deliberately; do not assume the server will cut it off.
2. **The absence of a `504` is no evidence a request was fast.** A response
   that arrives is not a response that arrived within any budget.

### The two `422` shapes

A `422` carries one of two bodies. FastAPI's own validation sends:

```json
{"detail":[{"type":"enum","loc":["query","granularity"],"msg":"Input should be '1m', '5m', …","input":"2d"}]}
```

A hand-written refusal sends `error`, with structured fields beside it:

```json
{"error":"requested range spans about 3,167,495 1m bars, over the 75,000 bar limit; at 1m request at most 113 days per call, or use a coarser granularity","reason":"row_ceiling","limit":75000,"estimate":3167495,"granularity":"1m","max_span_days":113}
```

Both come from the same route with the same status. Which you get:

| Condition | Shape |
|---|---|
| Unparseable date, unknown enum token, wrong scalar type | `{"detail": [...]}` — FastAPI's own validation |
| Reversed range, over the row ceiling, invalid status filter, a sessions range outside the dates a calendar holds, an id that names instruments in several markets | `{"error": "…"}` — a hand-written refusal |

**Parse by key.** `error` is a refusal; `detail` is a parameter that failed to
parse. `openapi.json` declares both on every `422` (`anyOf` `ErrorResponse`,
`HTTPValidationError`). A refusal you can act on also carries `reason`
(`row_ceiling`, `trade_ceiling`, `session_ceiling`, `range_reversed`,
`ambiguous_instrument`) and, where it applies, `limit`, `estimate`, `granularity`,
`max_span_days` and `markets`, so you can re-plan a request without reading the
prose. Every `404` is declared on the routes that
send it.

## 6. Determinism and freshness

**Safe to poll:**

- `/api/v1/health` — trivial.
- `/api/v1/overview` — a **pure database read**. No outbound calls. This is why
  credits live on their own route.
- `/api/v1/status`, `/api/v1/bars`, `/api/v1/symbols`, `/api/v1/gaps`, and the
  Kalshi catalog and time-series routes — all database reads, though the wider
  ones cost real work. Poll on the timescale the data actually changes.

**Not safe to poll:** `/api/v1/credits` makes an outbound HTTPS call to the
provider. Treat it as expensive and cache what it tells you.

**What can be stale, and how you are told:**

| Route | Signal | Meaning |
|---|---|---|
| `/api/v1/bars/{symbol}` | `is_stale` | The continuous aggregate for this grain is behind its source; bars may be incomplete. Always `false` for `1m` and `1d` — they are raw, so no aggregate exists that could lag. |
| `/api/v1/health` | `coverage` | Coarse whole-system verdict. Not about your symbol. |
| `/api/v1/status` | `coverage.verdicts[]` | Per-view freshness with `lag_seconds`. **`null` is not `0.0`** — it means the lag could not be measured. |
| `/api/v1/status` | `tick.products[].families[].caught_up` | Whether a futures family holds every session the provider has published (`source_edge`) for the range the product wants. **`null` is not `true`** — no dataset edge is known or no range is wanted. `load_complete_only: true` means its volume is not cross-checked against CME's cleared volume. |
| `/api/v1/kalshi/…/candlesticks` | `complete_through` | Requested and stored through this instant. |
| `/api/v1/kalshi/…/trades` | `tape_complete_through` | End of the last fully collected trades window (every earlier trade is stored); `null` means the phase never ran. |
| `/api/v1/overview` | `sources[].newest` | Newest row in each source table — the most direct freshness signal in the API. |

Nothing in this API is cached at the HTTP layer. Two identical requests one
second apart can legitimately differ if a pass wrote rows between them.

## 7. Vocabularies

Closed token sets. Those with a `from:` marker in this file's source are checked
against the code that defines them, so those lists cannot silently fall behind.

**Market id** — `market` on `/api/v1/instruments/{instrument_id}`, and
`market.market_id` in its response:
`us_equity` `index` `cme_futures` `kalshi`.
<!-- from: manta_trading.api_server.models.instruments.MarketId -->

An index has a market of its own because some indices are not in dollars.

**Bar granularity** — `/api/v1/bars` and `/api/v1/gaps`:
`1m` `5m` `15m` `1h` `4h` `1d` `1w` `1mo` `1q`.
<!-- from: manta_trading.constants.Granularity -->

**Data health** — `/api/v1/status` `health` filter and `rows[].health`:
`OK` `GAPS` `STALE` `FAILED`.
<!-- from: manta_trading.cli.rendering.status_table.HealthStatus -->

`STALE` means "not attempted in the last recorded universe walk". `gap_count`
on the same row counts **open** gaps only — terminal ones are excluded, so the
number can reach zero.

**Market status** — the `/api/v1/kalshi/events/{event_ticker}/markets` filter
and `status` on every market record:
`active` `amended` `closed` `determined` `finalized` `inactive` `initialized`.
<!-- from: manta_trading.data.kalshi.constants.MarketStatus -->

An invalid token is a `422` naming both what you sent and the valid set.

**Pass kind** — `passes[].pass` on `/api/v1/overview`:
`accounting` `daily` `health` `kalshi` `minute` `symbols` `tick`.
<!-- from: manta_trading.data.acquisition.pass_runs.PassKind -->

The field is serialized under the **alias** `pass` because `pass` is a Python
keyword. A generated Python client cannot expose it as an attribute; read it by
key.

**Run outcome** — `passes[].last_run.outcome` on `/api/v1/overview`:
`COMPLETE` `COMPLETE_QUOTA` `FAILED` `INCOMPLETE` `PROVIDER_UNAVAILABLE`.
<!-- from: manta_trading.data.acquisition.pass_runs.PassRunOutcome -->

`COMPLETE_QUOTA` means the pass finished by exhausting its provider quota, not
that it failed. `PROVIDER_UNAVAILABLE` means the provider did not answer.

**Futures bar size** — `/api/v1/futures/*/bars` `granularity`: any whole
number of seconds, minutes or hours up to `24h` (`1s`, `15s`, `90m`, `4h`), or
`1d`, one whole session.

**Roll method** — the first part of a futures `rule`, `{method}.{rank}[+{offset}s]`:
`v` `c` `n`.
<!-- from: manta_trading.data.tick.constants.RollMethod -->

`v` is by volume and `n` by open interest (each ranked on an earlier session,
never looking ahead), `c` by nearest expiration; rank `0` is the front
contract, and only `c` takes an offset (`c.0+2s` rolls two sessions early).
The default is `v.0`.

**Tick state** — `tick_db` on `/api/v1/health`, `tick.state` on
`/api/v1/status`:
`ok` `not_configured` `unreachable` `migrations_pending` `failed`.
<!-- from: manta_trading.data.tick.line_state.TickLineState -->

**Storage family** — the `/api/v1/status` `granularity` parameter and the
`granularity` echoed by `/api/v1/gaps`: `daily` or `minute`. This is **not**
the bar granularity vocabulary above, and the two are not interchangeable:

| Route | Takes | Note |
|---|---|---|
| `/api/v1/bars/{symbol}` | a bar granularity | used directly |
| `/api/v1/gaps/{symbol}` | a bar granularity | mapped to its family; the response echoes the **family** |
| `/api/v1/status` | `daily` or `minute` | the family directly |

## 8. Keeping this accurate

This document is hand-written and checked by `scripts/check_api_docs.py`, which
verifies that every path here exists in the schema, that every documented
parameter and status matches it, and that each `<!-- from: -->` marker still
agrees with the symbol it names.

```sh
uv run python scripts/check_api_docs.py --check
```

The conventions — `<!-- endpoint: -->` blocks and `<!-- from: -->` markers —
are specified in
[`reference.md` §9](reference.md#9-keeping-this-accurate). Every path
must appear in **both** documents; the gate enforces it, because two
descriptions of one surface that can disagree is the condition these files
exist to end.

**What the gate cannot check is whether any sentence here is true** — including
every retry verdict in §5. Those are the reviewer's responsibility and the
verification walkthrough's.
