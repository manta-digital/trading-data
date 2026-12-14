---
docType: slice-design
slice: trading-calendar-endpoint
project: trading-data
parent: user/architecture/180-slices.data-serving-api.md
dependencies:
- 174
- 190
- 301
interfaces:
- 193
dateCreated: 20261213
dateUpdated: 20261213
status: complete
turns: 25
promptTokens: 1627152
cachedTokens: 1471163
cacheWriteTokens: 155953
completionTokens: 40414
durationSeconds: 386.5
costUsd: 4.406667
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-fable-5-2:
    rounds: 2
    costUsd: 4.4066666
    completionTokens: 40414
revision_number: 1
---

# Slice Design: trading-calendar-endpoint

## Overview

Two read routes expose the trading calendars the database already holds, and the symbol detail read names the symbol's calendar:

- `GET /api/v1/calendars` lists every calendar with its time zone and seeded horizon.
- `GET /api/v1/calendars/{calendar_id}/sessions?start=&end=` returns one row per calendar date in the range: status, open and close instants, the extended bounds where held, and the holiday name.
- `GET /api/v1/symbols/{symbol}` gains a `calendar` field. `GET /api/v1/futures/products` already has one.

Nothing is stored, migrated or scheduled. It answers [issue #39](https://github.com/manta-digital/trading-data/issues/39) (trading-engine, its priority 2). Relative effort: 2/5.

## Value

trading-engine has to know when a bar becomes available: whether a date trades, when the session closes, and whether the close is early. Today that is reachable only through the `mt data calendars` CLI on the data host. After this slice any API client can go from a symbol or futures product to its calendar and read the same session rows the session-aligned bars (slice 174) and the futures bars are built from. Slice 193 reports each bar's real end "from the calendar"; this is where a client checks it.

## Technical Scope

Included:

- The two routes, their response models and refusals.
- `calendar` on the `GET /api/v1/symbols/{symbol}` response.
- `docs/api/reference.md`, `docs/api/agents.md`, `docs/api/openapi.json` and the parent architecture's endpoint list updated.

Excluded:

- Any change to the calendar tables, seeds, or the session extension job.
- `calendar` on the `GET /api/v1/symbols` list rows. Every equity and index instrument is on NYSE or NASDAQ (32,075 rows, none without a calendar, production 2026-12-13); the detail read is enough.
- A change to `GET /api/v1/futures/products`. Its `calendar` field already carries the id these routes accept.
- Kalshi (no trading calendar), "is the market open now" and "next session" reads, and the dated regular-hours history (`trading_calendar_hours`).

## Dependencies

### Prerequisites

- Slice 174: the extended session columns, `session_bounds`, `check_horizon`, `SessionHorizonError` and its `calendar_horizon` `422`. Complete.
- Slice 190: the `{"error": …}` body, `Refusal`, the documentation gate. Complete.
- Slice 301: the CME calendars' 2010–2027 sessions. Complete.
- Issues #26 (holiday seeds) and #4 (instruments without a calendar): closed.

### Interfaces Required

- The primary database pool through `deps.get_db`. The calendar tables and `instruments` are in the primary database.
- `market.session_bars.session_bounds` and `check_horizon`; `data.base.symbol_calendar.SymbolCalendar`.
- `api_server.admission.range_reversed()` for the reversed-range refusal.
- `data.base.trading_calendar.CalendarNotFoundError` and `MarketStatus`.

## Architecture

### Component Structure

| Component | Location | Role |
|---|---|---|
| Calendar reads | `src/manta_trading/market/calendar_days.py` (new, beside `session_bars.py`, whose reader it calls) | Plain functions over a psycopg connection, no FastAPI imports: `list_calendars(conn) -> list[dict]`; `calendar_by_id(conn, calendar_id) -> SymbolCalendar` (the existing dataclass, unchanged); `session_span(conn, calendar_id) -> tuple[date, date] \| None`, the first and last `session_date`; `calendar_days(conn, calendar, start, end) -> list[CalendarDay]`. Also defined here: `CalendarDay`, a frozen dataclass with the seven fields of the response row; `SessionStatus`; `CalendarSpanError(ValueError)`; and `CalendarDataError(RuntimeError)`, as `MissingExtendedBoundsError` is. |
| Response models | `src/manta_trading/api_server/models/calendars.py` (new) | `CalendarSummary`, `CalendarsResponse`, `SessionDay`, `CalendarSessionsResponse`. |
| Routes | `src/manta_trading/api_server/routes/calendars.py` (new) | The two handlers, run in the executor on the request's pooled connection as `routes/symbols.py` does. The sessions handler turns `CalendarNotFoundError` into the `404` and `CalendarSpanError` into its `422`. |
| App wiring | `src/manta_trading/api_server/app.py` | Includes the router. No new exception handler. |
| Symbol detail | `routes/symbols.py`, `models/responses.py` | `_INSTRUMENT_SQL` selects `trading_calendar_id`; `SymbolDetail` gains `calendar`. |

What is reused instead of written again:

- **Session rows**: `session_bounds(conn, calendar_id, start, end, SessionMode.EXTENDED)`, the reader the session bars use. It returns each session's four instants; the extended pair is `None` where the calendar holds none.
- **Horizon refusal**: `check_horizon(calendar, end)` raises `SessionHorizonError`, which `app.py` already maps to the `calendar_horizon` `422`.
- **Calendar list**: `CALENDARS_LIST_SQL` moves from `cli/commands/data.py` into `calendar_days.py`; `mt data calendars list` imports it from there. The route serves five of its nine columns.

New SQL is three small statements: the holiday rows in the range (`holiday_date`, `holiday_name`, `market_status`), the calendar row by id, and the calendar's first and last `session_date`.

### Data Flow

Sessions request:

1. FastAPI parses `start` and `end` as dates. `start > end` is refused before any read.
2. `calendar_by_id` loads the calendar. No row: `CalendarNotFoundError`. `check_horizon` refuses an `end` past `holidays_seeded_through`. A range that starts before the first session date or ends after the last raises `CalendarSpanError` (D2).
3. `session_bounds` and the holiday statement each return the range's rows, which Python keys by date.
4. Python walks the dates from `start` to `end` and projects each to a row (D3). A date whose two rows contradict each other raises `CalendarDataError`.

Calendar list: the one moved statement. Symbol detail: the existing instrument statement returns one more column.

### State Management

None. The routes are read-only and nothing is cached.

## Technical Decisions

### D1 — One row per calendar date, closed dates included
Status: decided

The sessions read returns a row for every date from `start` to `end` inclusive. A closed date is a row with `status: closed` and null instants; a weekend has `holiday_name: null`, a holiday closure carries its name.

`trading_sessions` stores only trading days. Returning only those rows would make the client infer closures from gaps and would hide the holiday name. Rejected: separate `sessions` and `holidays` lists the client must merge by date.

### D2 — The horizon is the seeded horizon the session bars already use
Status: decided

- An `end` past `trading_calendars.holidays_seeded_through` is refused by the existing `check_horizon`, with the existing `calendar_horizon` `422` and its existing body. The reason keeps its one meaning, the body gains no field, and the list route reports the same `holidays_seeded_through` per calendar. This is what slice plan entry 12 specifies.
- The dates served are the calendar's held sessions: a range that starts before its first `session_date` or ends after its last is a `422` whose `error` names both (`NYSE sessions are held from 2020-01-02 through 2028-12-29; the requested range 2019-12-01..2020-01-31 is outside them`). It has no `reason` and no extra field. Outside the held sessions a missing row means "not held", not "closed": 2019 on NYSE must not read as a year of closures, and neither must a year the holidays are seeded for but the session extension has not reached. The session extension never populates past the holiday bound, so the horizon check runs first and this one catches only the gap between the two (on production today, NYSE 2028-12-30 and 12-31).
- A calendar with no sessions refuses every request inside its holiday bound with `X holds no sessions`. Past the bound the horizon check, which runs first, refuses it as on any other calendar.
- These two bounds cap every answer at the held span (6,417 dates for the longest calendar, CME_EQUITY), so the route takes no row ceiling of its own.
- Rejected: clamping the range and returning fewer rows ("never with silently short data").

### D3 — Status is the stored status
Status: decided

`status` is derived from stored rows: it is `trading_holidays.market_status` where the date has a holiday row, `open` for a session row with no holiday row, and `closed` for a Saturday or Sunday with neither. A weekday with neither is damaged data: the session population writes a row for every weekday that is not a `closed` holiday.

| `trading_sessions` row | `trading_holidays` row | `status` |
|---|---|---|
| present | none | `open` |
| present | `early_close` or `late_open` | that value |
| absent | `closed`, or none on a weekend | `closed` |
| absent | none on a weekday | `CalendarDataError` |
| present | `closed` | `CalendarDataError` |
| absent | `early_close` or `late_open` | `CalendarDataError` |

- The three error combinations do not occur today (production: all 623 holiday rows agree with the sessions, and no weekday in a held span lacks both rows). If one appears the calendar is damaged and the request fails as a logged `500`, as `MissingExtendedBoundsError` does for the session bars.
- The values are defined once: a `SessionStatus` enum in `calendar_days.py` whose three exception members take their values from `MarketStatus`, plus `OPEN`.
- The instants are the authority. Three CME_EQUITY dates (2010-11-26, 2011-11-25, 2012-10-30) are stored as `late_open` and also close early; their status is `late_open` and their `close_time` is the real early close. The docs say a client computing bar availability reads the instants.

### D4 — Field names and shapes
Status: decided

- Instants are `open_time`, `close_time`, `extended_open_time`, `extended_close_time`. The `*_time` names fall under reference §2.1 as written (UTC, RFC 3339, `Z`), so §2.1's timestamp rule holds as written. All four are null on a closed date; the extended pair is null where the calendar holds none (the CME calendars today).
- `session_date` is the calendar's own date for the session, as on the session bars. A CME session is dated by its close, so its `open_time` is on the previous calendar day and a Sunday is a `closed` row. The docs say so.
- `holiday_name` is the stored name for any date with a holiday row, and null otherwise.
- The calendar's id is `calendar_id` inside a calendar object and in the path. On an instrument it is `calendar`, the field `/api/v1/futures/products` already publishes.
- `SymbolDetail.calendar` is `string | null`: the column is nullable, and a null is reported as null.

### D5 — Errors
Status: decided

| Case | Status | Body |
|---|---|---|
| Unknown `calendar_id` | `404` | `{"error": "Trading calendar 'X' not found"}`, written by the route from the exception's `calendar_id` |
| `start > end` | `422` | `error`, `reason: range_reversed` |
| `end` past the seeded horizon | `422` | the existing `calendar_horizon` body with `holidays_seeded_through` |
| Range outside the held sessions, or a calendar with none | `422` | `error` only |
| Missing or unparseable `start` / `end` | `422` | FastAPI's own validation body |
| Contradictory or missing calendar rows | `500` | the app's sanitized body; the detail is logged |

## Implementation Details

### API Contracts

No authentication, as on every route. Both routes declare `504`; the sessions route also declares `404` and the `422` `anyOf` shape. `ErrorResponse` is unchanged.

`GET /api/v1/calendars`

```json
{"calendars": [
  {"calendar_id": "CME_EQUITY", "name": "CME Globex Equity Index", "timezone": "America/Chicago",
   "has_extended_hours": false, "holidays_seeded_through": "2027-12-31"},
  {"calendar_id": "NYSE", "name": "New York Stock Exchange", "timezone": "America/New_York",
   "has_extended_hours": true, "holidays_seeded_through": "2028-12-31"}
 ],
 "count": 4}
```

Ordered by `calendar_id`. `name` is `trading_calendars.exchange_name`.

`GET /api/v1/calendars/{calendar_id}/sessions?start=YYYY-MM-DD&end=YYYY-MM-DD`

```json
{"calendar_id": "NYSE", "timezone": "America/New_York",
 "start": "2025-07-03", "end": "2025-07-05", "count": 3,
 "sessions": [
  {"session_date": "2025-07-03", "status": "early_close",
   "open_time": "2025-07-03T13:30:00Z", "close_time": "2025-07-03T17:00:00Z",
   "extended_open_time": "2025-07-03T08:00:00Z", "extended_close_time": "2025-07-03T21:00:00Z",
   "holiday_name": "Day before Independence Day"},
  {"session_date": "2025-07-04", "status": "closed", "open_time": null, "close_time": null,
   "extended_open_time": null, "extended_close_time": null, "holiday_name": "Independence Day"},
  {"session_date": "2025-07-05", "status": "closed", "open_time": null, "close_time": null,
   "extended_open_time": null, "extended_close_time": null, "holiday_name": null}
 ]}
```

Rows are in date order; `count` equals the number of dates in the range.

`GET /api/v1/symbols/{symbol}`: one added field, `"calendar": "NYSE"`. Every existing field is unchanged.

Documentation gate markers for the two new reference sections:

```
<!-- endpoint: /api/v1/calendars
     params: -
     errors: 504 -->
<!-- endpoint: /api/v1/calendars/{calendar_id}/sessions
     params: start:date, end:date
     errors: 404, 422, 504 -->
```

Each section's `curl` example is executed and carries a `*Captured YYYY-MM-DD.*` line, as the existing sections do.

### Existing tests and text that change

- `test/unit/api_server/test_openapi_artifact.py`: `EXPECTED_ARTIFACT_PATH_COUNT` 28 → 30.
- `test/unit/api_server/test_openapi_error_contract.py`: `NOT_FOUND_ROUTES` gains the sessions path. Its `ErrorResponse` field set stays as it is.
- `test/unit/api_server/test_symbols.py`: the mocked instrument rows (`_INSTRUMENT` and its siblings) gain the calendar column, the detail assertions gain `calendar`, and `test_symbol_detail_available_empty` passes `calendar=None` to the `SymbolDetail` it builds (the field has no default).
- The sessions route declares its `404` with its own description ("the calendar named in the path does not exist"), so the shared `NOT_FOUND_RESPONSE` and the 17 paths that use it are untouched. Reference §2.7's `404` row and the comment above `NOT_FOUND_ROUTES` add "calendar" to what a `404` names.
- Reference §2.7's field table: the `holidays_seeded_through` row says the calendar sessions route sends it too. §2.1 gains a sentence that `session_date` is the calendar's own date, not a UTC date. §3.4 gains the `calendar` field.
- `project-documents/user/architecture/180-arch.data-serving.md`:
  - a "Calendars" entry under Endpoints (the two routes and the reused horizon refusal), and `calendar` in the Symbol Detail example;
  - Error Handling: `404` also means an unknown calendar, and `422` also means a sessions range outside the held sessions;
  - "What This Does NOT Include", the "Aggregation or computation" line: an exception for this slice, as slice 191 has, saying the sessions route derives `status` from the presence of a session row and the stored holiday status.

## Integration Points

### Provides to Other Slices

- Slice 193's verification compares each bar's `period_end` against these session rows.
- trading-engine (issue #39) and mt-ui read sessions over HTTP.

### Consumes from Other Slices

- Slice 174's session reader and horizon refusal; slice 190's error and documentation conventions; slice 301's CME sessions.

## Success Criteria

### Functional Requirements

- [x] `GET /api/v1/calendars` returns every `trading_calendars` row with the five fields of the contract, ordered by id.
- [x] `GET /api/v1/calendars/{calendar_id}/sessions` returns exactly one row per date in `[start, end]`, in order, with the status of D3, the fields of D4, and instants equal to the `trading_sessions` row's.
- [x] Every case in D5 returns the status and body listed there, and no rows.
- [x] `GET /api/v1/symbols/{symbol}` carries `calendar`, and that value is accepted by the sessions route.

### Technical Requirements

- [x] Session rows come from `session_bounds`, the horizon refusal from `check_horizon`, and the calendar list from the one `CALENDARS_LIST_SQL` the CLI also uses.
- [x] Unit tests cover the D3 table row by row and every case in Test Cases. An integration test runs both routes against `migrated_db`, reading the calendars, sessions and holidays the migration chain creates there; it inserts no row under those four calendar ids.
- [x] `docs/api/openapi.json` is regenerated (`scripts/dump_openapi.py`); its diff is additions only.
- [x] The reference sections, markers, capture dates, `agents.md` entry and the changes listed under "Existing tests and text that change" are made; `uv run python scripts/check_api_docs.py --check` passes.
- [x] Format, lint, typecheck and the unit and integration tiers for `api_server` pass.

### Integration Requirements

- [x] From `GET /api/v1/futures/products`, each product's `calendar` resolves on the sessions route, and the session instants for a date equal the bounds the futures bars for that date were cut on.
- [x] From `GET /api/v1/symbols/SPY`, `calendar` resolves on the sessions route.

### Verification Walkthrough

Run on 2026-12-13 from the slice branch; steps 1 to 7 gave the output below. `$API` is the server base. Before release, start a server from the checkout; port 8100 is the production service and does not have these routes until release.

```bash
uv run mt serve --host 127.0.0.1 --port 8137     # reads .env; leave running, stop it when done
export API=http://127.0.0.1:8137
curl -s $API/api/v1/health                       # {"status":"ok","db":"ok","coverage":"ok","tick_db":"ok"}
```

Step 3 reads the tick database, so `tick_db` must be `ok`.

1. List the calendars.
   ```bash
   curl -s $API/api/v1/calendars | jq '.calendars[] | {calendar_id, timezone, holidays_seeded_through}'
   ```
   Expect four rows: CME_EQUITY and CME_METALS (America/Chicago, 2027-12-31), NASDAQ and NYSE (America/New_York, 2028-12-31).

2. Go from a symbol to its calendar, then read the Independence Day week.
   ```bash
   CAL=$(curl -s $API/api/v1/symbols/SPY | jq -r .calendar)      # NYSE
   curl -s "$API/api/v1/calendars/$CAL/sessions?start=2025-07-01&end=2025-07-07" \
     | jq -c '.sessions[] | [.session_date, .status, .close_time, .extended_close_time, .holiday_name]'
   ```
   Expect seven rows. 07-01 and 07-02 `open`, closing 20:00 UTC. 07-03 `early_close`, closing 17:00 UTC, extended close 21:00 UTC, "Day before Independence Day". 07-04 `closed`, "Independence Day", null instants. 07-05 and 07-06 `closed` with no holiday name. 07-07 `open`.

3. Go from a futures product to its sessions, and compare a session with its bars.
   ```bash
   curl -s $API/api/v1/futures/products | jq -r '.products[] | [.product, .calendar] | @tsv'
   curl -s "$API/api/v1/calendars/CME_EQUITY/sessions?start=2025-07-03&end=2025-07-06" | jq -c '.sessions[]'
   curl -s "$API/api/v1/calendars/CME_EQUITY/sessions?start=2024-09-16&end=2024-09-16" \
     | jq -c '.sessions[] | [.open_time, .close_time]'
   curl -s "$API/api/v1/futures/products/ES/bars?granularity=1h&start=2024-09-16&end=2024-09-17" \
     | jq -c '{count, first: .bars[0].time, last: .bars[-1].time}'
   ```
   The first command prints `ES	CME_EQUITY` and `GC	CME_METALS`. The second command: 07-03 `early_close` (open 2025-07-02T22:00Z, close 17:15Z), 07-04 `early_close` (close 17:00Z), 07-05 and 07-06 `closed`, extended fields null throughout, `holiday_name` "Independence Day eve" on 07-03 and "Independence Day" on 07-04. The third: open 2024-09-15T22:00Z, close 2024-09-16T21:00Z. The fourth (futures `end` is exclusive, so this is the one session): 23 bars, the first at 2024-09-15T22:00Z, which is the session's `open_time`, and the last at 2024-09-16T20:00Z, before its `close_time`. The bar times are printed with nanoseconds (`2024-09-15T22:00:00.000000000Z`), the session instants without.

   The same comparison for GC needs another date: 2024-09-16 holds no GC bars (`count: 0`).
   ```bash
   curl -s "$API/api/v1/calendars/CME_METALS/sessions?start=2024-12-30&end=2024-12-30" \
     | jq -c '.sessions[] | [.status, .open_time, .close_time]'
   curl -s "$API/api/v1/futures/products/GC/bars?granularity=1h&start=2024-12-30&end=2024-12-31" \
     | jq -c '{count, first: .bars[0].time, last: .bars[-1].time}'
   ```
   `open`, 2024-12-29T23:00Z to 2024-12-30T22:00Z; 23 bars, the first at the open and the last at 21:00Z.

4. Ask past the horizon and before the start.
   ```bash
   curl -s -w '\n%{http_code}\n' "$API/api/v1/calendars/NYSE/sessions?start=2028-12-01&end=2029-01-31"
   curl -s -w '\n%{http_code}\n' "$API/api/v1/calendars/NYSE/sessions?start=2019-12-01&end=2020-01-31"
   ```
   Expect `422` both times and no `sessions` key:
   ```
   {"error":"NYSE sessions are known through 2028-12-31; end 2029-01-31 is past them","reason":"calendar_horizon","holidays_seeded_through":"2028-12-31"}
   {"error":"NYSE sessions are held from 2020-01-02 through 2028-12-29; the requested range 2019-12-01..2020-01-31 is outside them"}
   ```

5. The other refusals.
   ```bash
   curl -s -w '\n%{http_code}\n' "$API/api/v1/calendars/LSE/sessions?start=2025-01-01&end=2025-01-31"   # 404
   curl -s -w '\n%{http_code}\n' "$API/api/v1/calendars/NYSE/sessions?start=2025-02-01&end=2025-01-01"  # 422 range_reversed
   ```
   ```
   {"error":"Trading calendar 'LSE' not found"}
   {"error":"start (2025-02-01) is after end (2025-01-01); the requested range is empty","reason":"range_reversed"}
   ```

6. A year of sessions, timed.
   ```bash
   curl -s -o /dev/null -w '%{time_total}s\n' "$API/api/v1/calendars/NYSE/sessions?start=2025-01-01&end=2025-12-31"
   curl -s "$API/api/v1/calendars/NYSE/sessions?start=2025-01-01&end=2025-12-31" \
     | jq '{count, trading: ([.sessions[] | select(.status != "closed")] | length)}'
   ```
   Expect well under a second (measured: 0.0055 s), `count: 365`, `trading: 250`.

7. The docs gate and the schema diff.
   ```bash
   uv run python scripts/check_api_docs.py --check
   uv run python scripts/dump_openapi.py --check
   git diff main -- docs/api/openapi.json | grep '^-'
   ```
   The docs gate reports 30 paths and `docs/api documentation is consistent with openapi.json`; the artifact is up to date. Against `main` as it was at implementation, the only removed line is `info.version` (0.28.3, which `main`'s copy still carried); everything else is additions. After the merge the diff is empty.

Caveat: `test/unit/test_cutover_267.py` fails two tests in a shell that has the production `MT_TIMESCALE_DB_URL` or `MT_TIMESCALE_MAINTENANCE_URL` exported; run it with both unset. This slice does not touch it.

### Test Cases

- Open weekday with no holiday row: `open`, four instants set (NYSE), `holiday_name` null.
- Weekend date: `closed`, all instants null, `holiday_name` null.
- Closed holiday: `closed`, instants null, name set.
- Early close: `early_close`, `close_time` equals the session row's close, name set.
- Late open: `late_open`, `open_time` equals the session row's open.
- Late open that also closes early (CME_EQUITY 2012-10-30 shape): `late_open`, `close_time` is the early instant.
- Calendar without extended hours: both extended instants null on trading dates.
- Calendar with extended hours whose session row lacks an extended bound: `CalendarDataError`, `500`.
- Session dated by close (CME_EQUITY Monday): `open_time` falls on the previous calendar day; the Sunday row is `closed`.
- `start == end`: one row.
- `start` equal to the first session date and `end` equal to the last: served.
- `end` one day past `holidays_seeded_through`: the `calendar_horizon` `422`.
- `start` one day before the first session date: `422` naming the held span.
- `end` after the last session date but not past `holidays_seeded_through`: `422` naming the held span, not rows marked `closed`.
- Calendar with no session rows (inserted under its own id): listed; a sessions request inside its holiday bound is the `holds no sessions` `422`, and one past it the `calendar_horizon` `422`.
- Session row present with a `closed` holiday row: `CalendarDataError`, `500`.
- No session row with an `early_close` holiday row: `CalendarDataError`, `500`.
- Weekday inside the held span with no session row and no holiday row: `CalendarDataError`, `500`.
- `start > end`: `422` `range_reversed`, no database read.
- Unknown calendar id: `404` with the D5 body.
- Missing `start` or `end`, or an unparseable date: FastAPI's validation `422`.
- Statement timeout on either route: `504`.
- Symbol whose instrument has a null calendar: `calendar: null` on the detail read.
- Unknown symbol on the detail read: `404`, unchanged.

## Implementation Notes

### Development Approach

1. `calendar_days.py`: move `CALENDARS_LIST_SQL`, add `calendar_by_id`, `session_span`, the holiday statement, `SessionStatus` and the projection, with unit tests.
2. Models and routes, router registration; integration tests against `migrated_db`.
3. `SymbolDetail.calendar` and the existing tests listed above.
4. Regenerate `openapi.json`; write the reference and agents sections and the architecture entry; run the docs gate.

### Special Considerations

- psycopg returns `timestamptz` in the session's zone; the instants are converted to UTC before the model sees them.
- After release, trading-engine and mt-ui are told the routes exist and issue #39 is closed; that is release work, not a task of this slice.
