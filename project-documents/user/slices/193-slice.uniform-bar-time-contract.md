---
docType: slice-design
slice: uniform-bar-time-contract
project: trading-data
parent: user/architecture/180-slices.data-serving-api.md
dependencies:
- 174
- 192
interfaces: []
dateCreated: 20261213
dateUpdated: 20261214
status: complete
turns: 25
promptTokens: 2023449
cachedTokens: 1882922
cacheWriteTokens: 140483
completionTokens: 32864
durationSeconds: 347.5
costUsd: 3.939562
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 3.9395618999999997
    completionTokens: 32864
---

# Slice Design: uniform-bar-time-contract

## Overview

Every bar and candle row the API serves gains two fields, `period_start` and
`period_end`, that state the span of time the row covers. Equity bars also gain
`closing_print`, which marks the bar stamped at the session's extended close
(issue #78). Every existing field keeps its name, type and value.

Today a client has to know three conventions (issue #49): equity bars stamp the
bucket start in `timestamp`; futures bars stamp a session-anchored bucket start
in `time`; Kalshi candles stamp the bucket end in `end_period_ts`. None of them
says where a bar that the calendar cuts short really ends.

## Amendment (2026-12-14, before release)

The Project Manager cut the period fields back to where they carry information.
As designed, the pair on every row grew a ceiling-sized equity response from
7.34 MB to 14.53 MB of JSON, and on most rows it repeated the stamp or the
stamp plus the bar width. What is built now, and where this document's text
below no longer holds:

- `period_start` is on no row. It always equalled the row's existing stamp.
- `period_end` is only on equity session bars and futures time bars, the two
  rows a session or phase close can cut short (D3, D4 stand).
- Default equity bars, futures tick bars and Kalshi candles carry no period
  field (D2, D6, D7 and D9's "every default row" no longer hold). Their period
  is the stamp and the bar width, as `docs/api/reference.md` §2.9 states.
- `closing_print` is unchanged (D5), except that the print's zero-length period
  is no longer a field: `closing_print: true` says it.
- The equity bars, futures bars and Kalshi candlesticks responses gain a
  top-level `stamp`, `period_start` or `period_end`: which end of its period a
  row's stamp is. D1 rejected a response-level statement because it cannot
  express a per-row cut; the two cut rows keep their per-row `period_end`.
- Ceiling-sized equity response after the amendment: JSON 8.99 MB, gzip
  245 KB, msgpack 8.31 MB.

trading-engine, the requester of issue #49, agreed (2026-12-14).

## Value

- **API clients read one pair of fields on every market.** trading-engine (the
  requester) can drop its per-market stamp rules on its API path and tell when
  a bar is complete from `period_end`. Its direct-database path does not get
  these fields (see Integration Points).
- **The closing print is identified, not inferred.** A client finds the bar
  stamped at the extended close by reading `closing_print`, not by comparing a
  stamp to 20:00 or 17:00 New York time and knowing which days close early. The
  flag identifies the bar. It says nothing about what the bar's volume counts,
  and the guidance that closing-auction volume is in the 16:00 minute stays.
- **Short bars are visible.** The last `4h` bar of a session, the bar an early
  close cuts, and a bar that is a single print at the close all report their
  real span.
- Closes issue #49 and the last open item of issue #78 (work item 3).

## Technical Scope

Included, one row model each:

| Route | Row model | Gains |
|---|---|---|
| `GET /api/v1/bars/{symbol}`, `session=utc` | `BarRecord` | `period_start`, `period_end`, `closing_print` |
| `GET /api/v1/bars/{symbol}`, `session=regular\|extended` | `SessionBarRecord` | the same three (inherited) |
| `GET /api/v1/futures/contracts/{symbol}/bars`, `.../products/{product}/bars` | `FuturesBarRecord` | `period_start`, `period_end` |
| `GET /api/v1/futures/contracts/{symbol}/tick-bars`, `.../products/{product}/tick-bars` | `FuturesTickBarRecord` | `period_start`, `period_end` |
| `GET /api/v1/kalshi/markets/{ticker}/candlesticks` | `CandleRecord` | `period_start`, `period_end` |

Also included:

- The docs changes listed under Documentation.
- `scripts/check_openapi_additive.py`, which proves the responses of a new
  OpenAPI document only add to an old one (D8).

Excluded:

- Any change to an existing field, to what bars are served, or to bucketing.
- The CLI: `BAR_COLUMNS` and `TICK_BAR_COLUMNS` are shared with the CLI writers
  and stay as they are.
- `/api/v1/quotes`, futures ticks and Kalshi trades: none of them returns bars.
- Whether a futures trade stamped exactly at the session close belongs in its
  own stub bar (issue #70).
- Extending the NYSE and NASDAQ session history earlier than 2020-01-02.
- The uniform metadata contract (issue #52).

## Dependencies

### Prerequisites

- Slice 192 (trading calendar endpoint), merged: clients read the session
  instants that explain a short `period_end` from
  `/api/v1/calendars/{calendar_id}/sessions`.
- Slice 174 (session bars): the phase intervals and the rule that the bar at the
  extended close is in no session bar (174 D4).
- No new package.

### Interfaces Required

- `market.session_bars.session_bounds` (session rows with their extended
  bounds), `market.calendar_days.session_span` (first and last held session
  date) and the calendar's `has_extended_hours`.
- The symbol's calendar (`data.base.symbol_calendar`), with the new
  no-calendar result of D5.
- The phase arrays already passed to the session bar statement.
- `GetPlan.segments` (`TickWindow`: `session_date`, `instrument_id`,
  `close_ns`) for the futures session close.
- `GRANULARITY_BAR_MINUTES` for intraday equity widths; `BarSize.width_ns` for
  futures widths other than `1d`; `period_minutes` for Kalshi.

## Architecture

### Component Structure

- **`market/bar_periods.py` (new).** The equity `utc` rules. Pure functions:
  the grid period of a stamp (D2) and the three-valued mark (D5). One function
  with database access, `with_periods(conn, symbol, granularity, frame)`,
  returns the frame with `period_end` and `closing_print` columns added; it
  reads the calendar only through the existing reads named above.
- **`market/session_bars_sql.py`, `market/session_bars.py`.** The statement
  gains one output column, the bucket end cut to its phase (D3). The frame
  carries it as `period_end`, and a constant `closing_print` of false.
- **`market/session_phases.py`.** A new pure `assign_span` returns the phase,
  bucket start and cut end; `assign` is unchanged.
- **`data/base/symbol_calendar.py`.** A new `symbol_calendar_or_none` (D5);
  `symbol_calendar` keeps its behavior and errors.
- **`api_server/models/*`.** The five row models gain the fields. The equity
  models copy the frame's columns; `from_dataframe` keeps its signature. The
  futures time-bar builder computes each row's end from the plan's windows
  (D4). `CandleRecord.from_row` takes `period_minutes` (D7).

### Data Flow

Equity, `session=utc`, in this order:

1. The read returns the frame as today (for a `limit` read, after the latest-N
   windows are resolved, so the next step runs once).
2. In the executor, `with_periods` adds the two columns. For an intraday
   granularity with at least one bar it checks out one connection from the
   route's pool (`app.state.db_pool`), scoped to its queries (185 D8a).
   Daily-family reads and empty frames make no query.
3. `BarsResponse.from_dataframe` copies the columns into the rows.

A failure of the calendar read fails the request through the existing handlers:
a statement timeout is a `504`, anything else a logged `500`. No error becomes
`closing_print: null`; null is a value with its own meaning (D5).

Equity, session mode: the statement returns the cut end and
`SessionBarsResponse.from_dataframe` copies it.

Futures time bars: rows arrive as `BAR_COLUMNS` tuples. The response builder
maps `(session_date, instrument_id)` to `close_ns` from the served plan's
windows and computes each row's end. Windows reach the time-bar reader
unclipped, so `close_ns` is the session's own close.

Futures tick bars and Kalshi candles: the model copies or subtracts values the
row already has (D6, D7).

### State Management

None. No table, column, view or cache changes.

## Technical Decisions

The contract itself is the table under API Contracts. Each decision below gives
only the choice and its reason.

### D1 — One pair of names, each route's own time format
Status: decided

- Every bar and candle row carries `period_start` and `period_end`, top level in
  the row, beside the existing stamp.
- Values use the format the route already uses for its stamp: RFC 3339 UTC
  `datetime` on equity and Kalshi rows; nine-digit nanosecond text on futures
  rows (231 TD5), which also parses as RFC 3339.
- One interval rule: a period is half-open, `[period_start, period_end)`. When
  `period_start == period_end` the row is the single instant. Two routes add a
  stated exception: a futures session's last time bar includes the close
  instant (D4), and a tick bar is closed at both ends (D6).
- Rejected: start plus width (cannot express a cut bar); versioning the API
  (the change is additive); a response-level statement (cannot express per-row
  cuts).

### D2 — Equity `utc` bars: the UTC grid bucket
Status: decided

- Intraday: `timestamp` to `timestamp + width`. These buckets are UTC-aligned
  and are not session-anchored, so the calendar does not cut them: a `1h`
  bucket that spans the 09:30 open holds pre-market and regular minutes, and
  that is what the row is. The plan's "bar cut short by a session open" is read
  as applying to session-anchored bars (D3, D4); the plan entry now says so.
  The one exception on this route is the bar stamped at the extended close (D5).
- Daily family (`1d` `1w` `1mo` `1q`): the UTC calendar bucket the bar is
  labelled with (the day, Monday to Monday, the calendar month or quarter). It
  is a bound, not the trading hours; the session instants are on the calendar
  route.
- Rejected: daily periods from the calendar. `trading_sessions` holds NYSE and
  NASDAQ sessions from 2020-01-02 (production, 2026-12-13) and daily bars reach
  back to 1990, so most daily history would have no period.
- The daily-family widths are defined once, beside `GRANULARITY_BAR_MINUTES`.

### D3 — Equity session bars: the bucket cut to its phase
Status: decided

- `period_end = min(timestamp + width, phase end)`, computed in the statement
  that already joins each minute to its phase.
- The statement repeats the `date_bin(...)` expression (an output alias cannot
  be referenced in the same select list):
  `LEAST(date_bin(width, m.time, p.phase_start) + width, p.phase_end)`, and
  `p.phase_end` joins the `GROUP BY`.
- The column is appended to `SESSION_BAR_COLUMNS`. The eligible statement's
  `unevaluated` flag stays the last column, because `without_unevaluated_flag`
  drops it by position.
- `session_phases.assign` is unchanged. A new `assign_span` returns the end
  too, and the integration oracle in `test/integration/test_session_bars.py`
  checks every bar's end against it.

### D4 — Futures time bars: the bucket cut to the session close
Status: decided

- `period_end = min(time + width, session close)`, where the close is the
  row's window `close_ns`. For `1d`, `BarSize.width_ns` is `None` and no width
  is used: `period_end` is the session close.
- A CME session is a closed interval, so a session's last bar includes its end
  instant.
- A record stamped exactly at the close can land alone in a bucket stamped at
  the close (reference §6.1; issue #70). That bar reports a zero-length period.
  If issue #70 later folds it into the preceding bar, this contract does not
  change.
- Computed in the response builder, one expression, from the plan's windows.
  `BAR_COLUMNS` is shared with the CLI writers and stays as it is.

### D5 — The equity closing print: `closing_print` plus a zero-length period
Status: decided

This settles issue #78 work item 3.

- A bar is **covered** when its date in the calendar's zone lies between the
  calendar's first held session date and the earlier of its last held session
  date and `holidays_seeded_through`.
- `closing_print` is:
  - `true`: the bar is covered and stamped at the extended close of a held
    session. Phases are half-open, so no minute of trading carries that stamp.
  - `false`: the bar is covered and is not stamped at an extended close. This
    includes every bar of a calendar whose `has_extended_hours` is false: it
    has no extended close for a bar to sit on.
  - `null`: the bar is not covered (today, any bar before 2020-01-02, while
    minute bars reach back to 2013), or the symbol has no calendar.
- A `closing_print: true` bar reports `period_start = period_end = timestamp`,
  as the futures stub at the close does (D4).
- The same test applies at every intraday `utc` granularity. A `5m`, `15m` or
  `1h` bucket stamped at the extended close holds nothing but the print, and so
  does the summer `4h` bucket (00:00 UTC). In winter the print (01:00 UTC)
  falls inside the `4h` bucket stamped 00:00 UTC with the 19:00 to 19:59 New
  York minutes, and an early close's print (21:00 UTC in summer, 22:00 UTC in
  winter) falls inside the bucket stamped 20:00 UTC. Each such bar is `false`
  with a four-hour period, and the docs name both cases and say the print is
  separable only at `1h` and below.
- Daily-family and session bars are always `false`.
- **The session rows read.** A session's print is stamped on the next UTC date
  (00:00 or 01:00 UTC) on a regular day. The read uses `session_bounds` over
  session dates from one day before the frame's first UTC date through its last
  UTC date.
- **Damaged calendar data is an error, never a mark.** On a calendar with
  extended hours, a session row in that range without an extended close raises
  `MissingExtendedBoundsError` (the logged `500` session reads already give).
- **The symbol's calendar.** `symbol_calendar_or_none` returns `None` when the
  symbol has no instrument row or its instruments name no calendar, and raises
  the existing `ValueError` when they disagree. `symbol_calendar` is rebuilt on
  it and keeps raising as it does today. A `utc` read of a symbol with bars and
  no instrument row is therefore still a `200`, with `closing_print: null`.
- What the docs say about the print comes from the 174 note
  (`project-documents/user/notes/174-close-stamp-bar.md`): 454 of 483 such bars
  carry the daily close price; it appears every day for NYSE Arca and Cboe BZX
  products, on early closes for NYSE-listed stocks, and never for NASDAQ
  stocks, though one ETF the provider lists as NASDAQ carries it every day;
  what its volume counts is not established.
- Rejected: omitting the field when false (absent would mean both "no" and
  "unknown"); a response-level list of print stamps (the client joins it back);
  a zero-length period with no flag (cannot carry `null`); a fixed 20:00 New
  York rule before 2020 (early closes need holiday rows that are not held).

### D6 — Futures tick bars: first trade to last trade
Status: decided

- `period_start = open_time`, `period_end = close_time`. A tick bar has no
  clock width. The interval is closed at both ends, and consecutive bars can
  share a nanosecond; `(session_date, index)` still orders them.
- The fields repeat `open_time` and `close_time` so a client needs no tick-bar
  branch.
- The plan entry was edited with this design to say the granularity check does
  not apply to tick bars.

### D7 — Kalshi candles: arithmetic on the stored end
Status: decided

- `period_end = end_period_ts`; `period_start = end_period_ts − period_minutes`,
  for stored and derived candles. The interval is half-open, as reference §5.1
  already states.
- `CandleRecord.from_row` takes `period_minutes` from `CandlesResponse.build`.
- The newest derived candle can hold fewer minutes than its period; its period
  is still the whole bucket, and `complete_through` already marks it partial.

### D8 — Additions only, proved from the published schema
Status: decided

- `scripts/check_openapi_additive.py OLD NEW` fails when a path, response,
  schema, property or component enum member of `OLD` is missing from `NEW`, or
  when an existing property leaves its schema's `required` list or its
  definition differs, annotations aside. New properties and enum members, and a
  property's joining a response schema's `required` list, pass. Request
  parameters are not compared.
- The tests that pin row shapes change with the models, in the same step:
  - `test/unit/api_server/test_futures_models.py:94`: the model's fields are
    `BAR_COLUMNS` plus `period_start`, `period_end`.
  - `test/unit/api_server/test_futures_tick_bar_models.py:40`: the same for
    `TICK_BAR_COLUMNS`.
  - `test/unit/api_server/test_kalshi_models.py:211-226`: the `CANDLE_COLUMNS`
    walk skips the two period keys, as it skips `end_period_ts`.
  - `test/unit/api_server/test_bars.py:146`, `156`, `564`: the frames passed to
    `from_dataframe` gain `period_end` and `closing_print`.
  - `test/integration/api_server/test_bars_session.py`
    `test_default_response_unchanged_apart_from_applied_session`: see D9.
- No assertion on an existing value changes.

### D9 — Default equity bars gain three keys; the 174 size decision is reversed
Status: decided

- Slice 174 (D9) kept default bars free of extra keys "so default bars do not
  pay for two extra keys each", and the architecture said a default request
  keeps `BarsResponse` unchanged. The plan entry for this slice requires the
  period on every row of every route, so that decision is reversed here.
- The cost is response size: three keys roughly double the uncompressed size of
  a ceiling-sized equity response. It is accepted because a contract that
  holds on session bars and not on default bars is the per-route knowledge
  issue #49 asks to remove. The size is measured (Technical Requirements).
- The architecture's session-bars paragraph is amended with this design. The
  named test is renamed and pins the nine default keys.

### D10 — Architecture exception for derived period fields
Status: decided

- The architecture says the API does no computation and lists per-slice
  exceptions. This slice adds one, recorded in the architecture with this
  design: `period_start`, `period_end` and `closing_print` are derived per row
  from the row's stamp, its width and stored calendar instants. The equity and
  session rules live in `market/`; the futures and Kalshi ends are one
  expression each in the response builder.

## Implementation Details

### API Contracts

Request parameters are unchanged on every route. New row fields:

| Row | Field | Type | Nullable |
|---|---|---|---|
| Equity bar (`utc` and session) | `period_start`, `period_end` | RFC 3339 UTC datetime | no |
| | `closing_print` | boolean | yes |
| Futures time bar, futures tick bar | `period_start`, `period_end` | nine-digit nanosecond UTC text | no |
| Kalshi candle | `period_start`, `period_end` | RFC 3339 UTC datetime | no |

The contract:

| Rows | `period_start` | `period_end` |
|---|---|---|
| Equity `utc`, intraday | `timestamp` | `timestamp` + granularity |
| Equity `utc`, closing print | `timestamp` | `timestamp` |
| Equity `utc`, daily family | `timestamp` | start of the next UTC day, week, month or quarter |
| Equity session bars | `timestamp` | `timestamp` + granularity, cut at the phase end |
| Futures time bars | `time` | `time` + granularity, cut at the session close; the session's last bar includes the close instant |
| Futures tick bars | `open_time` | `close_time`; closed at both ends |
| Kalshi candles | `end_period_ts` − period | `end_period_ts` |

An equity bar after the change (SPY, the early close of 2026-11-27, `1m`,
`prints=all`; existing fields as production served them on 2026-12-13):

```json
{"timestamp": "2026-11-27T22:00:00Z", "open": 728.32, "high": 728.32,
 "low": 728.32, "close": 728.32, "volume": 1371056,
 "period_start": "2026-11-27T22:00:00Z", "period_end": "2026-11-27T22:00:00Z",
 "closing_print": true}
```

Both `json` and `msgpack` carry the fields; they come from the same model dump.

### Documentation

- `docs/api/reference.md`:
  - A new section under §2 Conventions, "Bar periods": the contract table, the
    interval rule of D1 and the meaning of `closing_print`, including `null`.
  - Each bars endpoint's field table gains its rows and links to that section.
    §3.2's close-stamp text and §6.1 link to it; their existing guidance stays.
  - The pasted bars examples (§3.2, three) and the candlesticks example (§5.1)
    are re-captured with new capture dates.
  - §7's measured msgpack savings for equity bars and Kalshi candlesticks are
    re-measured and replaced.
- `docs/api/agents.md`: the bars and candles capability entries name the
  fields. The closing-volume guidance (the 16:00 minute) stays; it gains one
  line saying `closing_print` identifies the print.
- `docs/api/openapi.json` regenerated with
  `uv run python scripts/dump_openapi.py`; `scripts/check_api_docs.py` passes.
- `180-arch.data-serving.md`: the measured msgpack saving and the ceiling-sized
  bars response size are replaced with the new measurements.

## Integration Points

### Provides to Other Slices

- `period_start` and `period_end` on every bar row: the time half of the
  uniform contract. Issue #52 (uniform metadata) can rely on it.

### Consumes from Other Slices

- 192 and 174: `trading_sessions` bounds and the phase rule. A session read
  past the calendar horizon already fails with `422` before any bar is built.
- 309 and 308: the futures plan windows and the tick-bar rows, unchanged.
- 188: Kalshi candle rows and `period_minutes`, unchanged.

Consumers to tell when the slice ships: trading-engine (closes #49, #78) and
trading-ui. Nothing they read today changes. To use the contract,
trading-engine reads the new fields on its API path. Its direct-database path
reads the tables and gets no derived fields; the architecture's "both paths
return the same data" is amended with this design to say so.

## Success Criteria

### Functional Requirements

- [x] Every row of every route in Technical Scope carries `period_start` and
  `period_end` as the contract table states, in `json` and `msgpack`, including
  `limit` reads and product reads that cross a roll.
- [x] `closing_print` is `true`, `false` or `null` exactly as D5 defines, and a
  `true` bar has a zero-length period.
- [x] A damaged calendar (a missing extended close, disagreeing instruments) or
  a failed calendar read fails the request; it never yields a mark.

### Technical Requirements

- [x] `scripts/check_openapi_additive.py` passes between the pre-slice and
  post-slice `docs/api/openapi.json`.
- [x] Every line of Test Cases is a test.
- [x] `BAR_COLUMNS` and `TICK_BAR_COLUMNS` are unchanged, and CLI output is
  byte-identical for one time-bar and one tick-bar read.
- [x] A ceiling-sized `1m` equity read (75,000 bars) is measured before and
  after: wall time, and body size as JSON, gzip and msgpack, recorded under the
  task. The load tier's bars bound (15 s at the ceiling,
  `test/load/test_187_api_nfr.py`) still passes.
- [x] Format, lint, typecheck and the API, market and tick test areas pass.
- [x] The Documentation list is done; `scripts/check_api_docs.py` and the
  OpenAPI drift test pass.

### Integration Requirements

- [ ] On production after release, the walkthrough below passes on all five
  route families.
- [ ] trading-engine and trading-ui are told; issues #49 and #78 are closed with
  a pointer to the docs section.

### Verification Walkthrough

Run in Phase 6 on 2026-12-14 against this checkout's server on the production
databases (`B=http://127.0.0.1:8137/api/v1`; start it with
`mt serve --host 127.0.0.1 --port 8137` from the checkout root). After release,
run the same steps against production, `B=http://127.0.0.1:8100/api/v1` on
manta9000. Before the release, port 8100 returns none of the new fields. Every
request only reads.

1. **Additions only.** (Needs no server.)

   ```sh
   git show 2c4c0e3a:docs/api/openapi.json > /tmp/openapi-before.json
   uv run python scripts/check_openapi_additive.py /tmp/openapi-before.json docs/api/openapi.json
   ```

   Exits 0, lists twelve properties and ends
   `additions only: 12 properties added`: `period_start` and `period_end` on
   `BarRecord`, `SessionBarRecord`, `CandleRecord`, `FuturesBarRecord` and
   `FuturesTickBarRecord`, and `closing_print` on `BarRecord` and
   `SessionBarRecord`.

2. **Equity `utc`, intraday, and the closing print.** 2026-11-27 was an early
   close (13:00 New York, extended close 17:00 = 22:00 UTC).

   ```sh
   curl -s "$B/bars/SPY?granularity=1m&start=2026-11-27&end=2026-11-27&prints=all" \
     | jq '.bars[-2:], ([.bars[] | select(.closing_print)] | length)'
   ```

   The 21:59 bar has a one-minute period and `closing_print: false`. The 22:00
   bar (close 728.32, volume 1,371,056) has
   `period_start == period_end == "2026-11-27T22:00:00Z"` and
   `closing_print: true`. The count is `1`.

   A print stamped on the UTC day after its session (2026-11-26 was a holiday;
   the 2026-11-25 session's extended close is 01:00 UTC on 2026-11-26):

   ```sh
   curl -s "$B/bars/SPY?granularity=1m&start=2026-11-26&end=2026-11-26&prints=all" \
     | jq '.bars[-1] | [.timestamp, .period_end, .closing_print]'
   ```

   `["2026-11-26T01:00:00Z", "2026-11-26T01:00:00Z", true]`.

   A day before the calendar's first held session:

   ```sh
   curl -s "$B/bars/SPY?granularity=1m&start=2019-12-30&end=2019-12-30" \
     | jq '[.bars[].closing_print] | unique'                # [null]
   ```

3. **Equity `utc`, daily family.**

   ```sh
   curl -s "$B/bars/SPY?granularity=1w&start=2026-11-01&end=2026-12-01" \
     | jq -c '.bars[] | [.timestamp, .period_start, .period_end, .closing_print]'
   ```

   Five bars, stamped 2026-11-02 to 2026-11-30. Each `period_end` is the
   following Monday 00:00 UTC (the last is `2026-12-07T00:00:00Z`);
   `closing_print` is `false`.

4. **Equity session bars cut by the calendar.**

   ```sh
   curl -s "$B/bars/SPY?granularity=4h&session=regular&start=2026-11-25&end=2026-11-27" \
     | jq -c '.bars[] | [.session_date, .period_start, .period_end]'
   ```

   ```
   ["2026-11-25","2026-11-25T14:30:00Z","2026-11-25T18:30:00Z"]
   ["2026-11-25","2026-11-25T18:30:00Z","2026-11-25T21:00:00Z"]
   ["2026-11-27","2026-11-27T14:30:00Z","2026-11-27T18:00:00Z"]
   ```

   The second bar is cut at the close and the third at the early close. The ends
   agree with `close_time` in
   `GET $B/calendars/NYSE/sessions?start=2026-11-25&end=2026-11-27`
   (`21:00:00Z`, then `18:00:00Z`).

5. **Futures time bars.** Use session 2024-12-03 (ESZ4).
   `GET $B/futures/products/ES/contracts` gives each contract's held sessions
   (`held`); `/futures/products` does not.

   ```sh
   curl -s "$B/futures/products/ES/bars?granularity=4h&start=2024-12-03&end=2024-12-04" \
     | jq -c '.bars[] | [.time, .period_start, .period_end]'
   ```

   Six bars: five of four hours from `2024-12-02T23:00:00.000000000Z`, then one
   of three hours ending `2024-12-03T22:00:00.000000000Z`, the `close_time` of
   `GET $B/calendars/CME_EQUITY/sessions?start=2024-12-03&end=2024-12-03`.
   With `granularity=1d` there is one bar, `23:00:00` to `22:00:00`, open to
   close.

6. **Futures tick bars.**

   ```sh
   curl -s "$B/futures/products/ES/tick-bars?ticks_per_bar=1000&start=2024-12-03&end=2024-12-04" \
     | jq '(.bars|length), ([.bars[] | select(.period_start != .open_time or .period_end != .close_time)] | length)'
   ```

   `263`, then `0`.

7. **Kalshi candles.** Market `KXGREENLAND-29-26MAY`, for `period_minutes` 1,
   60 and 1440:

   ```sh
   curl -s "$B/kalshi/markets/KXGREENLAND-29-26MAY/candlesticks?period_minutes=60&start=2026-04-25T00:00:00Z&end=2026-05-01T14:05:00Z" \
     | jq -c '.collected, .count, ([.candlesticks[] | select(.period_end != .end_period_ts)] | length), ([.candlesticks[] | (.period_end|fromdateiso8601) - (.period_start|fromdateiso8601)] | unique)'
   ```

   `collected` is `true`. Counts are 207, 66 and 7; the mismatch count is `0`;
   the period lengths are `[60]`, `[3600]` and `[86400]`. Keep the window: the
   market's whole 1-minute history is over the 75,000 row limit and returns
   `422`.

### Test Cases

- Equity `utc` `1m` bar inside a session: one-minute period, `closing_print` false.
- Equity `utc` `1m` bar stamped at the extended close of a regular day (20:00 New York): zero-length period, `closing_print` true.
- The same on an early close (17:00 New York): zero-length period, `closing_print` true.
- Equity `utc` `1m` read with `start = end` = the UTC day after a regular session: the 00:00 or 01:00 UTC print of the previous session is `closing_print` true.
- Equity `utc` `1h` bar stamped at the extended close: zero-length period, `closing_print` true.
- Equity `utc` `4h` bar stamped 00:00 UTC in summer (equals the extended close): zero-length period, `closing_print` true.
- Equity `utc` `4h` bar stamped 00:00 UTC in winter (extended close at 01:00 UTC inside it): four-hour period, `closing_print` false.
- Equity `utc` intraday bar dated before the first held session: grid period, `closing_print` null.
- Equity `utc` intraday bar dated after the last held session or after `holidays_seeded_through`: `closing_print` null.
- Equity `utc` intraday bar on a covered non-session date (a weekend): `closing_print` false.
- Equity symbol whose calendar has `has_extended_hours` false: `closing_print` false on every covered bar.
- Equity symbol with bars and no calendar, or no instrument row: `200`, `closing_print` null.
- Equity symbol whose instruments name two calendars: the read fails with the existing `ValueError` (logged `500`).
- Held session row with no extended close on a calendar with extended hours: `MissingExtendedBoundsError` (logged `500`), not a mark.
- Calendar read hits the statement timeout: `504`; any other database error: `500`.
- `symbol_calendar` on a symbol with no calendar still raises `ValueError`.
- Equity `1d` bar: one UTC day, `closing_print` false.
- Equity `1w` bar: Monday to Monday.
- Equity `1mo` bar for February in a leap year: 29 days.
- Equity `1q` bar: quarter start to the next quarter start.
- Daily-family read: no calendar query is made.
- Session `regular` `4h`, normal day: 4 hours, then 2.5 hours ending at the close.
- Session `regular` `4h`, early close: one bar of 3.5 hours ending at the close.
- Session `extended` `1h`: the last pre-market bar ends at the regular open (5.5-hour phase, last bar 30 minutes).
- Session `extended` on a daylight-saving change week: ends follow the stored UTC instants, not a fixed offset.
- Session bars, `prints=eligible`: `period_end` is present and the `unevaluated` flag is still read and dropped.
- Any session bar: `closing_print` false.
- Equity `limit` read: the same fields as a range read.
- Default `session=utc` response: each bar has exactly the six existing keys plus the three new ones.
- Futures `4h`, regular 23-hour session: five 4-hour bars, last bar 3 hours ending at the close.
- Futures `4h`, early-close session: the last bar ends at the early close.
- Futures `1d`: open to close.
- Futures `1h` with a record stamped at the close: a bar with a zero-length period at the close.
- Futures product read across a roll: each bar's end uses its own session's close.
- Futures `90m`: a session not divisible by the width ends with a short bar at the close.
- Futures bars with `from`/`until`: periods are the whole bars', not clipped to the bounds.
- Tick bar, full and partial: `period_start` equals `open_time`, `period_end` equals `close_time`.
- Tick bar of one trade: zero-length period.
- Kalshi stored 1-minute candle: start is one minute before `end_period_ts`.
- Kalshi derived 60 and 1440 minute candles: start is on the UTC hour or day.
- Kalshi newest partial derived candle: period is the whole bucket.
- msgpack response of each route family: the new fields are present.
- OpenAPI check: a removed property, a changed type, a removed path, a removed component enum member and a property leaving `required` each fail; an added property, and its addition to `required`, pass.

## Risk Assessment

### Technical Risks

- **Payload growth at the row ceiling** (D9). The encode already runs off the
  event loop and gzip compresses repeated stamps well, but the cost is not yet
  measured.
- **Touching every bars route in one slice.** A mistake in a shared row model
  reaches every consumer.

### Mitigation Strategies

- Measure the ceiling-sized read before and after (Technical Requirements). If
  the load-tier bound fails, the fix is inside the slice: build the row dicts
  without per-row model validation for the new fields, not dropping a field.
- The additive check (D8) guards the fields consumers read today. Each route
  family is its own task group with its own commit.

## Implementation Notes

### Development Approach

Suggested order. Every step that changes a response model also updates the
pins D8 names for that model and regenerates `docs/api/openapi.json`
(`uv run python scripts/dump_openapi.py`) in the same commit, so the drift test
and the pins pass at every commit:

1. `scripts/check_openapi_additive.py` with its tests.
2. Kalshi candles.
3. Futures tick bars, then futures time bars.
4. Equity session bars (statement column, `assign_span`, frame, model).
5. Equity `utc` bars (`symbol_calendar_or_none`, `bar_periods`, the route
   step, the model, D9's test).
6. Docs (the Documentation list), the ceiling measurement.

### Special Considerations

- `scan_params` narrows `close_ns` for `from`/`until` reads. The period must
  use the window's own `close_ns`, never the narrowed scan bound.
- Production runs with session time zone America/Denver: every comparison of a
  bar stamp to a session instant is on `timestamptz` values, and a bar's date
  in the calendar's zone is computed in Python from the calendar's zone, never
  by a database cast.
