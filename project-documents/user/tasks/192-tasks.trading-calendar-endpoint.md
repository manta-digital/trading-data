---
docType: tasks
slice: trading-calendar-endpoint
project: trading-data
lld: user/slices/192-slice.trading-calendar-endpoint.md
parent: user/architecture/180-slices.data-serving-api.md
dependencies:
- 174
- 190
- 301
interfaces:
- 193
projectState: Slice 192 is implemented on its branch, unmerged and unreleased. Release
  0.29.2 is in production. The OpenAPI artifact has 30 paths. The calendar tables hold NYSE and NASDAQ sessions
  2020-01-02 to 2028-12-29 and CME_EQUITY and CME_METALS sessions 2010-06-07 to 2027-12-31,
  in production and in the migrated test database alike.
dateCreated: 20261213
dateUpdated: 20261213
status: complete
turns: 43
promptTokens: 2755381
cachedTokens: 2500035
cacheWriteTokens: 255314
completionTokens: 30339
durationSeconds: 293.8
costUsd: 3.149761
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 3.1497609000000004
    completionTokens: 30339
---

# Tasks: Trading Calendar Endpoint

## Context Summary

- Working on slice 192 ([issue #39](https://github.com/manta-digital/trading-data/issues/39), trading-engine). It delivers:
  - `GET /api/v1/calendars`: every calendar with its time zone and seeded horizon;
  - `GET /api/v1/calendars/{calendar_id}/sessions?start=&end=`: one row per calendar date, closed dates included;
  - a `calendar` field on `GET /api/v1/symbols/{symbol}`;
  - the reference, agents and OpenAPI documents, and the 180 architecture entry.
- The design (`lld` above) is the contract: the Component Structure table, decisions D1 (one row per date), D2 (which dates are served), D3 (status table), D4 (field names) and D5 (errors), and the API Contracts section. Implement them; this file does not repeat them in full.
- No migration, no schema change, no write. Effort: 2/5. One slice branch, `192-slice.trading-calendar-endpoint`, created from `main` before Task 0 under the Git Rules (not a task).
- After implementation (Phase 7, not tasks here): code review, release, telling trading-engine and mt-ui, closing issue #39.
- Next planned slice: 193, uniform bar time contract.

**Conventions**

- Run pytest with `MT_TIMESCALE_TEST_URL` exported from `.env`, quotes stripped. Tests never read the production URL variable.
- Test databases: `session_migrated_db` is shared by the whole run, so tests on it only read. A test that inserts uses the function-scoped `migrated_db`. Both hold the four real calendars, their holidays and sessions, and no `instruments` rows. No test inserts a row under `NYSE`, `NASDAQ`, `CME_EQUITY` or `CME_METALS`.
- The test cluster's and production's session time zone is America/Denver, so psycopg returns instants with that offset. Integration tests therefore catch a missing UTC conversion.
- Run mypy as two invocations (one fails with a duplicate `api_server` module): **A** `uv run --extra dev mypy src/manta_trading test/unit/api_server` and **B** `uv run --extra dev mypy src/manta_trading test/integration/api_server test/integration/test_api_docs_examples.py`.
- Format and fix only lines this slice writes. `cli/commands/data.py`, `test/unit/test_cli_data.py` and `test/unit/api_server/test_query_canceled.py` are not `ruff format` clean on `main`: edit them by hand and do not run the formatter on them. New files are fully formatted. Check `git diff` for unrelated changes before each commit.
- Existing tests: a mechanical update (a moved name, a new column in a mocked row, a pinned count or set) is made in the task that causes it. A test changes what it asserts only where a named design decision reverses it; note each such test under the task. Tests named below are the known ones, not a complete list.
- Response-model and route docstrings are published in `openapi.json`. Write them for API clients, with no slice or decision numbers.

## Tasks

### Task 0: Baseline (effort 1)

- [x] **Record the state of the touched area before any change**
  - [x] Run `test/unit/api_server/`, `test/unit/market/`, `test/unit/test_cli_data.py`, `test/integration/api_server/` and `test/integration/test_api_docs_examples.py`.
  - [x] Run `uv run python scripts/check_api_docs.py --check` and `uv run python scripts/dump_openapi.py --check`. The second exits 1 on `main`: the artifact's `info.version` is `0.28.3` and the package is `0.29.2`. Nothing else differs.
  - [x] Run mypy A and B (84 errors each on 2026-12-13, none in `api_server/` or `market/session_bars.py`).
  - [x] Write the counts and exit codes as a note under this task. A failure here is pre-existing.
  - Result (2026-12-13): unit (`api_server`, `market`, `test_cli_data.py`) 952 passed, 4 skipped; integration (`api_server`, docs examples) 183 passed; `check_api_docs.py --check` exit 0 (28 paths); `dump_openapi.py --check` exit 1 (only `info.version` differs); mypy A 84 errors, B 84 errors.

### Task 1: Move the calendar list statement (effort 1)

- [x] **Create `src/manta_trading/market/calendar_days.py` holding `CALENDARS_LIST_SQL`**
  - [x] Move the constant and the comment above it from `cli/commands/data.py`, text unchanged. No FastAPI import in this module.
  - [x] Add `list_calendars(conn) -> list[dict[str, Any]]`: runs the statement with a `dict_row` cursor and returns the rows.
  - [x] `calendars_list` in `cli/commands/data.py` imports the constant from the new module, inside the function beside its `psycopg` imports (that file's convention). Its output does not change.
- [x] **Tests**
  - [x] `test_sql_selects_only_real_columns` in `test/unit/test_cli_data.py` imports the constant from its new home.
  - [x] `test/unit/test_cli_data.py` passes, and so do the two integration tests that run `mt data calendars list --json` (in `test_migration_057_058_cme_calendar.py` and `test_migration_059_cme_metals_calendar.py`).
  - [x] `grep -rn CALENDARS_LIST_SQL src test` shows one definition.

**Commit**: `refactor: move the calendar list statement beside the calendar reads`

### Task 2: Calendar reads and the day projection (effort 2)

- [x] **Types in `calendar_days.py`**
  - [x] `SessionStatus(StrEnum)`: `OPEN = "open"`, and `CLOSED`, `EARLY_CLOSE`, `LATE_OPEN` taking their values from `MarketStatus` (`data/base/trading_calendar.py`). These values are not written as literals anywhere else in the slice's source.
  - [x] `CalendarDay`: frozen dataclass with the seven fields of the response row (`session_date`, `status`, `open_time`, `close_time`, `extended_open_time`, `extended_close_time`, `holiday_name`).
  - [x] `CalendarSpanError(ValueError)` and `CalendarDataError(RuntimeError)`, each with a docstring saying which HTTP answer it becomes.
- [x] **Projection**: a pure function that takes a date, its `SessionBounds` or none, and its holiday (name and status) or none, and returns the `CalendarDay`, following the D3 status table row by row.
  - [x] The four instants come from the session row, converted with `astimezone(UTC)`. The extended pair stays null when the row has none. All four are null on a closed date.
  - [x] `holiday_name` is the stored name for any date with a holiday row, otherwise null (D4).
  - [x] The two contradictory combinations in D3 raise `CalendarDataError` naming the date and both stored facts.
- [x] **Reads**
  - [x] `calendar_by_id(conn, calendar_id) -> SymbolCalendar`: one statement on `trading_calendars`; no row raises the existing `CalendarNotFoundError`. The `SymbolCalendar` dataclass is not changed.
  - [x] `session_span(conn, calendar_id) -> tuple[date, date] | None`: the first and last `session_date`, or `None` when there are no sessions.
  - [x] One private statement for the holiday rows in the range (`holiday_date`, `holiday_name`, `market_status`).
- [x] **`calendar_days(conn, calendar, start, end) -> list[CalendarDay]`**, in this order:
  1. `check_horizon(calendar, end)` from `market/session_bars.py`, so a date past the holiday bound is always `calendar_horizon`.
  2. `session_span`. `None` raises `CalendarSpanError("{id} holds no sessions")`. A range outside the span raises it with the D2 message, which names both held dates and the requested range.
  3. `session_bounds(conn, calendar_id, start, end, SessionMode.EXTENDED)` from `market/session_bars.py`, and the holiday rows. Both come back as lists; build a dict keyed by date from each.
  4. One projected row per date from `start` to `end` inclusive, in order.
  - On a calendar with no sessions, an `end` past the holiday bound gives the `calendar_horizon` refusal and any other range gives `holds no sessions` (D2).
- [x] **Unit tests** in a new `test/unit/market/test_calendar_days.py`, no database
  - [x] `SessionStatus` wire values are pinned: `open`, `closed`, `early_close`, `late_open`.
  - [x] Projection, one test per D3 row and these Test Cases: open weekday; weekend; closed holiday; early close; late open; a late open that also closes early (`late_open`, with the early `close_time`); a calendar without extended hours; a session row with a `closed` holiday (`CalendarDataError`); an `early_close` and a `late_open` holiday with no session row (`CalendarDataError`).
  - [x] Instants given in America/Denver come back equal and with a zero UTC offset.
  - [x] `calendar_days` with the module's read functions patched: `start == end` gives one row; `start` on the first and `end` on the last session date is served; one day before the first, and after the last but inside the holiday bound, raise `CalendarSpanError` naming both held dates; one day past the holiday bound raises `SessionHorizonError`; no sessions raises `CalendarSpanError`, and no sessions with an `end` past the holiday bound raises `SessionHorizonError`. On every refusal, `session_bounds` and the holiday read are not called.
- [x] `test/unit/market/` passes; ruff and mypy A report nothing in the new files.

**Commit**: `feat: add calendar day reads`

### Task 3: Response models and routes (effort 2)

No commit until Task 7: a new route without its artifact and documents turns the unit suite red.

- [x] **`api_server/models/calendars.py`**: `CalendarSummary`, `CalendarsResponse`, `SessionDay`, `CalendarSessionsResponse`, with exactly the fields and order of the API Contracts examples. `status` is `SessionStatus`; nullable fields are required-but-nullable (no defaults), as `SymbolDetail`'s are.
- [x] **`api_server/routes/calendars.py`**: two handlers that run their read in the executor on the `get_db` connection, as `routes/symbols.py` does.
  - [x] `GET /api/v1/calendars`: `list_calendars`, projected to five of its nine columns; the row's `calendar_name` becomes `name`. Declares `GATEWAY_TIMEOUT_RESPONSE`.
  - [x] `GET /api/v1/calendars/{calendar_id}/sessions`: `start` and `end` are required `date` query parameters, described as inclusive.
    1. `start > end` raises `range_reversed(...)`, worded as `routes/bars_admission.py` words it, before any read.
    2. One executor call runs `calendar_by_id`, then `calendar_days`.
    3. `CalendarNotFoundError` becomes `not_found("Trading calendar", exc.calendar_id)` from `api_server/admission.py`, which gives the D5 message. `CalendarSpanError` becomes a `422` whose body is `error` only. Catch these two classes by name and nothing wider: both are `ValueError`s, and any other `ValueError` must stay a logged `500`.
    4. `SessionHorizonError`, `QueryCanceled` and `CalendarDataError` are not caught; `app.py`'s handlers already answer `422`, `504` and `500`.
  - [x] It declares `GATEWAY_TIMEOUT_RESPONSE` and its own `404` (`ErrorResponse`, "The calendar named in the path does not exist."). `NOT_FOUND_RESPONSE` and `ErrorResponse` are not changed.
- [x] **`app.py`** includes the router. No new exception handler.
- [x] **Unit tests** in a new `test/unit/api_server/test_calendars_route.py`: `create_app()` with `get_db` overridden, the read functions patched in the route module, and `app.state.statement_timeout` set (the `504` handler reads it; see the fixture in `test_quotes_route.py`)
  - [x] Both success shapes: exact key sets, instants ending in `Z`, `count` equal to the number of rows.
  - [x] Unknown calendar: `404` with exactly `{"error": "Trading calendar 'X' not found"}`.
  - [x] `start > end`: `422` with keys `error` and `reason` (`range_reversed`), and no read function called.
  - [x] Past the horizon: `422` with `reason: calendar_horizon` and `holidays_seeded_through`.
  - [x] `CalendarSpanError`: `422` with exactly the key `error`.
  - [x] Missing `start`, missing `end`, and an unparseable date: `422` with FastAPI's `detail` list.
  - [x] `psycopg.errors.QueryCanceled` on each route: `504`.
  - [x] `CalendarDataError`: the sanitized `500`, with the detail in the log and not in the body (`TestClient(app, raise_server_exceptions=False)`).
- [x] Add both paths to the list in `test_504_is_declared_on_every_data_route` (`test_query_canceled.py`).
- [x] The new file and `test_query_canceled.py` pass. In `test/unit/api_server/`, the artifact tests fail until Task 5 and the document gate test until Task 7.

### Task 4: Integration tests for both routes (effort 2)

- [x] **New `test/integration/api_server/test_calendars.py`**, through `client_for` (`test/tick_support/api.py`), which enters the real lifespan. Read-only tests use `session_migrated_db`.
  - [x] The list equals a direct `SELECT` of the five columns from `trading_calendars` ordered by `calendar_id`, and contains the four real calendars.
  - [x] For each of the four calendars over one year: exactly one row per date, in order, `count` equal to the number of dates; the non-closed rows' dates and four instants equal the `trading_sessions` rows read by direct SQL; the named rows equal the `trading_holidays` rows.
  - [x] NYSE 2025-07-03 to 2025-07-05 equals the design's example response in full.
  - [x] CME_EQUITY Monday 2024-09-16: `open_time` is 2024-09-15T22:00Z, `close_time` 21:00Z, extended pair null; Sunday 2024-09-15 is `closed`.
  - [x] CME_EQUITY 2012-10-30: `late_open`, `close_time` 2012-10-30T13:15Z, "Hurricane Sandy".
  - [x] The whole held span of NYSE (2020-01-02 to 2028-12-29) is served.
  - [x] NYSE refusals: `start` 2020-01-01 is the span `422` naming both held dates; 2028-12-30 to 2028-12-31 is the span `422`, not `closed` rows; `end` 2029-01-01 is `calendar_horizon` with `2028-12-31`. No refusal body has a `sessions` key.
  - [x] Unknown calendar: `404`.
  - [x] On `migrated_db`, a calendar inserted under its own id (e.g. `T192`) with no sessions is listed, and a request inside its holiday bound is the `holds no sessions` `422`, and one past it is the `calendar_horizon` `422`.
- [x] **Futures products and bars** (Integration Requirements), in the same file
  - [x] Each `calendar` from `GET /api/v1/futures/products` answers `200` on the sessions route.
  - [x] With `seed_ticks_only` (`test/tick_support/parity_seed.py`, session 2024-12-03): the sessions row's `open_time` and `close_time` equal the seeded window's `open_ns` and `close_ns`, and the `granularity=1d`, `rule=c.0` bar's `time` equals `open_time`. Compare as instants: futures bars print nine fraction digits.
  - [x] For every product in `TICK_UNIVERSE` (ES on CME_EQUITY, GC on CME_METALS) over 2024-12-02 to 2024-12-06: the non-closed rows' `session_date`, `open_time` and `close_time` equal the sessions `sessions_dated` (`data/tick/plan_sessions.py`) returns for that product (its `end` is exclusive). The bars routes cut on those sessions, so this covers GC without GC ticks.
- [x] **Load test** in a new `test/load/test_192_calendar_sessions_nfr.py`, built as `test_191_quotes_nfr.py` is, on `migrated_db` with nothing seeded: the median of ten sequential requests for NYSE 2025-01-01 to 2025-12-31 is under 500 ms, each with `count` 365. This is the slice plan's "a year of sessions returns in well under a second". Run this file alone, not the load tier; CI gating of the tier stays with slice 907.
- [x] `test_calendars.py` passes alone and with the rest of `test/integration/api_server/`.
  - Result: `test/integration/api_server/` 185 passed (includes the 18 new tests); load test median 9.7 ms over 10 runs.

### Task 5: OpenAPI artifact and envelope tests (effort 1)

- [x] **Artifact**: run `uv run python scripts/dump_openapi.py`.
  - [x] `git diff main -- docs/api/openapi.json` has only added lines, apart from the one `info.version` line recorded in Task 0.
  - [x] `EXPECTED_ARTIFACT_PATH_COUNT` in `test_openapi_artifact.py` goes from 28 to 30.
  - [x] `NOT_FOUND_ROUTES` in `test_openapi_error_contract.py` gains the sessions path, and the comment above it adds "calendar". The `ErrorResponse` field set it pins stays as it is.
- [x] **Envelope tests** in `test/integration/test_api_docs_examples.py`: the documented key sets of both responses and of one session row, on `migrated_db`.
- [x] `uv run python scripts/dump_openapi.py --check` exits 0, and the two edited unit test files and the envelope tests pass. The document gate test stays red until Task 7.

### Task 6: Reference document (effort 2)

- [x] **Capture the examples** with a local server on this checkout. The checkout's `.env` points it at the production databases with the app roles, and every route only reads. Port 8100 on this host is the production service, which does not have the new routes.
  1. Write one throwaway shell script outside the repo. It first does `cd` to the checkout root, because `Settings` reads `.env` from the working directory, then: start `.venv/bin/mt serve --host 127.0.0.1 --port 8137` in the background (not through `uv run`, so `$!` is the server), set `trap 'kill $PID' EXIT`, poll `/api/v1/health` for at most 30 seconds, then run the `curl` requests below.
  2. Requests: the calendar list; NYSE 2025-07-03 to 2025-07-05; NYSE ending past 2028-12-31; NYSE starting before 2020-01-02; an unknown calendar.
  - [x] Afterwards `ss -ltn 'sport = :8137'` shows no listener. If one remains (the script was killed), `ss -ltnp 'sport = :8137'` names its PID; kill it.
- [x] **`docs/api/reference.md`**: new §3.8 `GET /api/v1/calendars` and §3.9 `GET /api/v1/calendars/{calendar_id}/sessions`, after §3.7
  - [x] Each has the design's `<!-- endpoint: … -->` marker, a field table, its errors, and executed examples in ```` ```sh ```` fences that start with `curl ` and are followed within 2,000 characters by `*Captured YYYY-MM-DD.*`.
  - [x] §3.9 says: both dates are inclusive; closed dates are rows; `session_date` is the calendar's own date, so a CME session opens on the previous calendar day and a Sunday is `closed`; the instants are the authority, because a `late_open` day can also close early; the extended pair is null on the CME calendars; which ranges are refused and why; the held span caps the answer, so the §2.5 row ceiling does not apply.
  - [x] The four status tokens stand in one sentence closed by `<!-- from: manta_trading.market.calendar_days.SessionStatus -->`, with no other backticked word in that sentence.
  - [x] §2.1 gains the sentence that `session_date` is the calendar's own date, not a UTC date.
  - [x] §2.7: the `holidays_seeded_through` row says the calendar sessions route sends it too; the `404` row adds "calendar" to what it names.
  - [x] §2.7: the `422` row, and the refusal row of the "two `422` shapes" table, add a sessions range outside the dates the calendar holds (`error` only).

### Task 7: Agents document and gates (effort 1)

- [x] **`docs/api/agents.md`**: one capability entry in that file's style ("Is this date a trading day, and when does its session open and close?") with the same facts in short form. It carries one `<!-- endpoint: … -->` marker for each of the two paths, with the same `params` and `errors` as in the reference (the gate requires every path in both documents), and the status-token sentence with its `<!-- from: … SessionStatus -->` marker, written in full as in Task 6. Say where a calendar id comes from: `/api/v1/calendars` or `calendar` on `/api/v1/futures/products`. Add `/api/v1/calendars` to the places the §5 `404` row lists for finding a valid identifier.
  - [x] §5: the `422` row, and the refusal row of its "two `422` shapes" table, add a sessions range outside the dates the calendar holds. The advice for it is to move the range inside the dates the message names; narrowing alone does not help.
- [x] `uv run python scripts/check_api_docs.py --check` and `uv run python scripts/dump_openapi.py --check` exit 0.
- [x] `test/unit/api_server/`, `test/integration/api_server/` and `test/integration/test_api_docs_examples.py` pass.

**Commit**: `feat: add trading calendar list and session routes`

### Task 8: `calendar` on the symbol detail read (effort 1)

- [x] **Field**
  - [x] `_INSTRUMENT_SQL` in `routes/symbols.py` also selects `trading_calendar_id`, as its last column. The two list statements are not changed.
  - [x] `SymbolDetail` gains `calendar: str | None` with no default, declared between `name` and `available`, so the artifact's `required` list changes by an added line only. `get_symbol` fills it.
- [x] **Unit tests** in `test_symbols.py`
  - [x] `_INSTRUMENT` gains the calendar column, and `test_symbol_detail_available_empty` passes `calendar=None`.
  - [x] A detail read returns the calendar; a null column returns `calendar: null`; an unknown symbol is still `404`.
- [x] **Integration tests**
  - [x] In `test_symbols_search.py`, whose seeded rows are on NYSE: the detail read carries `calendar: "NYSE"`, and the sessions route answers `200` for that value.
- [x] **Documents**
  - [x] Regenerate the artifact. The diff against the previous commit is additions only.
  - [x] Reference §3.4: the field table gains `calendar` (the id the sessions route accepts; null when the instrument has none), and the SPY example is captured again as in Task 6, with its new date.
  - [x] `agents.md`: the "Does this symbol exist?" entry mentions `calendar`, and the Task 7 entry adds it to where a calendar id comes from.
- [x] Both `--check` scripts exit 0; `test/unit/api_server/` and the files this task touched pass.

**Commit**: `feat: add calendar to symbol detail`

### Task 9: Architecture entry and full validation (effort 1)

- [x] **`user/architecture/180-arch.data-serving.md`**, the changes the design lists under "Existing tests and text that change"
  - [x] Endpoints: a "Calendars" entry after "Quotes", in that entry's form, naming the two routes and the reused horizon refusal.
  - [x] Symbol Detail: `calendar` in the example.
  - [x] Error Handling: `404` also means an unknown calendar; `422` also means a sessions range outside the held sessions.
  - [x] "What This Does NOT Include", the "Aggregation or computation" line: the slice 192 exception, that `status` is derived from the presence of a session row and the stored holiday status.
- [x] **Run the design's Verification Walkthrough**, steps 1 to 7, with `API=http://127.0.0.1:8137` and the server started and stopped as in Task 6
  - [x] Every step gives the output the design expects. Write the results, with the step 6 time, as a note under this task.
  - [x] Step 3 reads the tick database; `/api/v1/health` on the local server shows `tick_db: ok`.
- [x] **Validation**
  - [x] `ruff check` reports nothing new on touched files; new files pass `ruff format --check`; `git diff main` shows no unrelated change.
  - [x] mypy A and B report no more errors than in Task 0.
  - [x] `test/unit/` passes. `test/integration/api_server/` and `test/integration/test_api_docs_examples.py` pass; re-run a setup error alone before investigating it (a known flake when databases are created concurrently).
  - [x] Both `--check` scripts exit 0.
- [x] Check off the design's Success Criteria, each on the test or walkthrough step that shows it.

Note (2026-12-13), walkthrough against a local server on port 8137, `tick_db: ok`: steps 1 to 7 gave the expected output. Step 6: 0.0055 s, `count: 365`, `trading: 250`. Step 7: the docs gate passes (30 paths); against `main` the artifact changes by additions plus one line, `info.version` 0.28.3 to 0.29.2 (`main`'s copy carried a stale version). Also checked GC: its bars for 2024-12-30 start at the CME_METALS `open_time` and end before `close_time`.

Note (2026-12-13), validation: ruff findings on touched files are identical to `main`'s; mypy A and B 84 each, as in Task 0; `test/unit/` 6069 passed, 5 skipped, 2 failed in `test_cutover_267.py` because this shell carries the production `MT_TIMESCALE_*` URLs, and all 12 tests in that file pass with them unset (untouched by this slice); integration 204 passed.

**Commit**: `docs: add calendars to the 180 architecture`
