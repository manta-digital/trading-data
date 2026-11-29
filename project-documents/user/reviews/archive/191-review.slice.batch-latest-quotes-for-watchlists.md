---
docType: review
layer: project
reviewType: slice
slice: batch-latest-quotes-for-watchlists
targetKind: slice
rulesSource: project
conventionsSource: none
projectRules: []
project: trading-data
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: 18801dbf8cfaa79b62f30efceb8bb4997a764b4b
reviewedBlob: b01e3efd2ec41b3f4f608994c8a70e5f766b9031
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 80
injected:
  - key: input
    path: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md"
    chars: 18631
    sha256: 81321964d7990aa539d6c29bfe78990bd1f85aff624a055a8b57c8a3547c5bfb
    whole: true
  - key: against
    path: "project-documents/user/architecture/180-arch.data-serving.md"
    chars: 25398
    sha256: cf9495c3386b45a8d781cde3e2c2a685303ac905c8c0ecd4e6b59ce806dc0b53
    whole: true
filesRead:
  - "src/manta_trading/api_server/app.py"
  - "src/manta_trading/api_server/deps.py"
  - "src/manta_trading/api_server/queries.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/market/schema/migrations/daily.py"
  - "src/manta_trading/data/adjustment/k_factor.py"
  - "src/manta_trading/api_server/routes/bars.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/api_server/routes/status.py"
  - "src/manta_trading/data/base/symbol_calendar.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "test/load/conftest.py"
  - "scripts/check_api_docs.py"
  - "test/integration/test_api_docs_examples.py"
  - "test/unit/api_server/test_app.py"
  - "src/manta_trading/data/adjustment/_adjusted.py"
  - "project-documents/user/architecture/180-slices.data-serving-api.md"
  - "deploy/systemd/mt-serve.service"
  - "src/manta_trading/market/schema/migrations/index_symbols.py"
  - "test/unit/api_server/test_query_canceled.py"
  - "test/unit/api_server/test_health.py"
searches:
  - "list_files src/manta_trading/api_server/**/*.py in ."
  - "list_files src/manta_trading/market/**/*.py in ."
  - "grep US_EQUITY_CALENDAR|asset_class|AssetClass|DAILY_PASS_FIRING|MINUTE_PROVIDER_PUBLICATION_LAG|LATE_BAR_GRACE_PERIOD|API_MAX_|QUOTE_ in src/manta_trading"
  - "list_files project-documents/user/architecture/180-slices*.md in ."
  - "grep CREATE TABLE IF NOT EXISTS (instruments|splits|trading_sessions|daily_ohlcv)|idx_trading_sessions_close|idx_instruments|instruments.*PRIMARY KEY|UNIQUE|PRIMARY KEY in src/manta_trading/market/schema"
  - "grep FROM instruments|JOIN instruments|splits|trading_sessions in src/manta_trading/market"
  - "grep daily_ohlcv in src/manta_trading/market/schema/migrations/minute.py"
  - "grep adjusted|adj_close|ratio_from|ratio_to|def get_daily_data|splits|dividends in src/manta_trading/market/timescale_daily_db.py"
  - "grep ^def adjusted|k_factor|adj_close|dividend in src/manta_trading/data/adjustment"
  - "grep GATEWAY_TIMEOUT_RESPONSE|NOT_FOUND_RESPONSE|TICK_UNAVAILABLE_RESPONSE|def timeseries_200|class ErrorResponse|UNAVAILABLE|minute bars should exist|LATE_BAR_GRACE_PERIOD in src/manta_trading/api_server"
  - "grep class TickServiceUnavailable|class SessionHorizonError|class ExpectedSessionUnavailable|class UnknownSymbolError|def tick_unavailable_body in src/manta_trading"
  - "grep LATE_BAR_GRACE|minute bars should|grace|session_complete|complete in src/manta_trading/api_server/routes/status.py"
  - "grep should exist|data_status|LATE_BAR_GRACE|session_complete|completed_close|target_end_ts in src/manta_trading"
  - "grep _LATE_BAR_GRACE_LITERAL|minute bars should exist|should exist in src/manta_trading/market/schema/migrations/minute.py"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT|MT_RUN_LOAD_TESTS|slice 917|917 in test"
  - "list_files test/load/**/*.py in ."
  - "list_files scripts/{check_api_docs,dump_openapi,run_tests}.py in ."
  - "list_files test/unit/deploy/**/*.py in ."
  - "grep EXPECTED_ARTIFACT_PATH_COUNT in /home/manta/source/repos/manta/trading-data"
  - "grep load|argv|\\\"--\\\"|'--' in scripts/run_tests.py"
  - "list_files test/unit/api_server/test_openapi_artifact*.py in ."
  - "grep EXPECTED_ARTIFACT_PATH_COUNT|def test_|Captured|<!-- from|from:|PUBLISHED_SCHEMA_TYPES|/api/v1/|startswith|dump_openapi in test/unit/api_server"
  - "grep importlinter|\\[tool\\.importlinter|forbidden|layers|no SQL|FROM instruments|\"instruments\"|routes/.*SELECT|from manta_trading.api_server|504|Captured in test"
  - "grep importlinter|import-linter|\\[tool\\.importlinter\\] in /home/manta/source/repos/manta/trading-data"
  - "grep DAILY_PASS_FIRING_TIMES_UTC|mt-daily-pass|OnCalendar in test/unit/deploy/test_units.py"
  - "grep def extend|command\\(.*extend|\"extend\" in src/manta_trading/cli/commands/data.py"
  - "grep Captured|curl|def test_|exception_handlers|app\\.routes|RequestValidationError|detail|504|503|GATEWAY|TICK_UNAVAILABLE in test/integration/test_api_docs_examples.py"
  - "grep exception_handlers|app\\.routes|RequestValidationError|def test_|\"/api/v1|503|504|statement_timeout|QueryCanceled in test/unit/api_server/test_app.py"
  - "grep def test_|Captured|curl|reference|agents|from: in test/unit/api_server/test_api_docs.py"
  - "grep ^    \"/api/v1/ in docs/api/openapi.json"
  - "list_files {docs/api/*,deploy/systemd/mt-serve*,deploy/systemd/*serve*} in ."
  - "grep 'etf'|\"etf\"|asset_class.*(index|INDX|equity)|'index'|\"index\" in src/manta_trading"
  - "grep 191|quotes|watchlist|index|Index in project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep 068|0\\.28\\.0|version =  in /home/manta/source/repos/manta/trading-data"
  - "grep psql \"\\$MT_TIMESCALE_DB_URL\"|psql \\\"\\$MT_TIMESCALE_DB_URL\\\"|\\$MT_TIMESCALE_DB_URL in project-documents/user"
  - "grep CHECK \\(|CHECK\\s*\\(close|close\\s*>\\s*0|> 0\\) in src/manta_trading/market/schema/migrations/minute.py"
  - "grep def test_|--check|check in scripts/dump_openapi.py"
  - "grep API_MAX_|startswith\\(\"API_|Final|__dict__|dir\\(constants|vars\\(constants|getmembers in test"
  - "grep API_MAX_[A-Z_]+|getmembers|vars\\(constants|dir\\(constants|startswith\\(\\\"API_ in test/unit"
  - "grep minute bars should exist in /home/manta/source/repos/manta/trading-data"
  - "grep (?i)bars should exist|should exist in /home/manta/source/repos/manta/trading-data"
  - "grep (?i)seventeen|twenty-seven|\\b2[0-9] (read-only )?(HTTP )?(routes|paths|endpoints)|\\broutes\\)|len\\(app\\.routes|len\\(paths\\) in /home/manta/source/repos/manta/trading-data"
  - "grep /api/v1/(bars|symbols|status|health) in /home/manta/source/repos/manta/trading-data"
  - "grep ALTER TABLE daily_ohlcv|daily_ohlcv.*CHECK|CHECK.*close|def ephemeral_db in /home/manta/source/repos/manta/trading-data"
  - "grep ^## \\[|Unreleased in CHANGELOG.md"
  - "grep adj_close in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep \\.routes\\b|openapi\\(\\)\\[.paths.\\]|for route in|route\\.path in test"
  - "grep timeout: float = 30|timeout: float = 30\\.0|timeout=30 in /home/manta/source/repos/manta/trading-data/.venv/lib"
  - "grep timeout: float|self\\.timeout\\b in /home/manta/source/repos/manta/trading-data/.venv/lib"
  - "list_files **/psycopg_pool/pool.py in /home/manta/source/repos/manta/trading-data"
  - "grep timeout: float = |timeout: float =|DEFAULT_TIMEOUT|timeout: Optional\\[float\\] in /home/manta/source/repos/manta/trading-data/.venv/lib/python3.12/site-packages/psycopg_pool/pool.py"
sectionsInDocument: 21
sectionsCovered: 21
effort: xhigh
turns: 81
promptTokens: 6843388
cachedTokens: 6548657
cacheWriteTokens: 294655
completionTokens: 157339
durationSeconds: 681.1
costUsd: 0.872466
costBasis: provider
squadronVersion: 0.24.40
findings:
  - id: F001
    severity: fail
    category: api-contract
    summary: "The contract returns 200 for every valid request and also 503 for a valid request"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:186"
  - id: F002
    severity: concern
    category: documentation-drift
    summary: "`from:` markers on timedelta constants fail the docs gate"
    location: "scripts/check_api_docs.py:576"
  - id: F003
    severity: concern
    category: error-handling
    summary: "One zero close or non-positive split ratio fails the whole call"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:102"
  - id: F004
    severity: concern
    category: correctness
    summary: "The stored `adj_close` that D2 rules out no longer exists"
    location: "src/manta_trading/market/schema/migrations/minute.py:1780"
  - id: F005
    severity: concern
    category: under-specification
    summary: "The splits statement, its window and multi-split adjustment are unspecified"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:61"
  - id: F006
    severity: concern
    category: test-coverage
    summary: "The duplicate-instrument guarantee is listed as a unit test but is an SQL property"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:205"
  - id: F007
    severity: concern
    category: test-coverage
    summary: "No test covers the 504 or the sanitized 500 on this route"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:159"
  - id: F008
    severity: concern
    category: test-coverage
    summary: "The load test's data would not exercise the path it times"
    location: "test/load/conftest.py:120"
  - id: F009
    severity: concern
    category: api-contract
    summary: "The 504 body tells a quotes caller to narrow a range it never sent"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:134"
  - id: F010
    severity: concern
    category: architecture-alignment
    summary: "The 180 amendments omit the unknown-symbol and 503 departures"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:214"
  - id: F011
    severity: concern
    category: architecture-boundary
    summary: "The placement rationale omits the data-layer precedent and puts business rules in the DAL module"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:56"
  - id: F012
    severity: concern
    category: documentation-drift
    summary: "The quoted reason for the 30-minute grace is not in the code"
    location: "src/manta_trading/constants.py:440"
  - id: F013
    severity: concern
    category: under-specification
    summary: "The realtime branch is undefined and contradicts \"the shape doesn't change\""
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:117"
  - id: F014
    severity: concern
    category: proportionality
    summary: "Restated evidence and rules that belong in code docstrings"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:155"
  - id: F015
    severity: concern
    category: operability
    summary: "The operator steps cannot run as written on the production host"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:213"
  - id: F016
    severity: concern
    category: test-coverage
    summary: "No test pins the new route's documented envelope"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:213"
  - id: F017
    severity: concern
    category: error-handling
    summary: "The pool checkout wait is unbounded in the design, and 30 s in the library"
    location: "src/manta_trading/api_server/app.py:126"
  - id: F018
    severity: note
    category: under-specification
    summary: "Early-close flip times are not stated"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:155"
  - id: F019
    severity: note
    category: under-specification
    summary: "Some fields and columns are unnamed"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:200"
---

# Review: slice — slice 191

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] The contract returns 200 for every valid request and also 503 for a valid request

D3 (line 119) says the status is 200 "for every valid request, even when every row is an error," because clients discard non-2xx bodies. The contract table (line 186) lists `200` as "Any valid request," and line 189 lists `503` for "No calendar session in the D8 window." D8 (line 151) calls that 503 "the only `503` condition." A calendar gap is server state, not a bad request, and the 503 discards every row for a condition unrelated to the symbols, which is the outcome D3 exists to prevent. Before implementation, the design must choose: keep `expected_session_date` non-null (line 142) and return 200 with an explicit unavailable signal, or keep the 503 and amend D3 and the table to name the valid-request case that may return 503.

### [CONCERN] `from:` markers on timedelta constants fail the docs gate

Line 213 requires `from:` markers for `DAILY_CLOSE_PUBLICATION_ALLOWANCE` (a 9-hour value, line 155) and `QUOTE_LOOKBACK_DAYS` (line 92). `check_value_markers` compares `str(symbol)` with the numbers in the sentence. `str(timedelta(hours=9))` is `'9:00:00'` and `str(timedelta(days=31))` is `'31 days, 0:00:00'`, so neither can match, and `test/unit/api_server/test_api_docs.py::test_gate_passes_on_the_committed_tree` would fail. The types also conflict: `now - QUOTE_LOOKBACK_DAYS` (line 92) and `now - EXPECTED_SESSION_SEARCH_DAYS` (line 148) need timedeltas, and an int would raise `TypeError`. Decide each constant's type. Integer day or hour counts with `timedelta(...)` at the use site would pass the gate as written.

### [CONCERN] One zero close or non-positive split ratio fails the whole call

The builder divides by `previous_close` (`change_pct = change / previous_close * 100`, line 102), and `Split.price_multiplier` divides by `ratio_to` (line 54). Neither is guarded. `daily_ohlcv.close` has no CHECK constraint (`src/manta_trading/market/schema/migrations/minute.py:1632-1647`), and the k-factor code rejects non-positive ratios with `ValueError` (`src/manta_trading/data/adjustment/k_factor.py:172`). `Decimal` division by zero raises, D9 has no try/except (line 159), so the exception reaches the sanitized 500 and the whole watchlist fails. That breaks the per-row isolation the Overview promises (line 19). State the row outcome for a zero previous close and for a bad ratio.

### [CONCERN] The stored `adj_close` that D2 rules out no longer exists

Line 100 says "The stored `adj_close` can't be used, because it includes dividends." Migration 030 drops `adj_open`, `adj_high`, `adj_low`, `adj_close`, `k_factor` and `adjusted_at` from `daily_ohlcv` (lines 1780–1786), and migration 031 does the same for `minute_ohlcv` (lines 1799–1805). Adjustment is computed on read from `splits` and `dividends` (`src/manta_trading/data/adjustment/_adjusted.py:163`). The conclusion holds, but the stated reason is wrong and points the implementer at a column that is not there. Say that no adjusted series is stored, and that the quote reads raw `close` and applies the split adjustment itself.

### [CONCERN] The splits statement, its window and multi-split adjustment are unspecified

Line 61 names "the splits statement (only when some symbol has two bars)" and gives no SQL, columns or bounds. Line 98 defines the window per symbol: ex-date after that symbol's previous session and on or before its latest session. Those session dates come only from the bars statement, so the design must say whether the window is applied in SQL or in the builder. Line 205 lists "the split window (inside, before, after)" as a unit test, which implies the builder, but a builder receiving unbounded splits needs them bounded in SQL. Line 98 also says "the previous close is multiplied by `Split.price_multiplier`" (singular), and two splits in one window need a product. The existing read, `_load_snapshot` (`_adjusted.py:163`), is deliberately unbounded above and works one symbol at a time, so say whether quotes reuses it or needs a batch variant.

### [CONCERN] The duplicate-instrument guarantee is listed as a unit test but is an SQL property

Line 90 says "a unit test feeds a symbol with two instrument rows" to show that the `EXISTS` cannot double a row. Line 205 puts it in the unit list. The `known` flag comes from SQL against `instruments`, which has no unique constraint on `symbol` (`minute.py:1138-1158`, where only `canonical_id` is UNIQUE). A builder test receives `known` already computed and cannot show that the statement returns one row per requested symbol. The integration list (line 206) doesn't name the case. Move it to an integration test that seeds a second `instruments` row for a symbol.

### [CONCERN] No test covers the 504 or the sanitized 500 on this route

D9 defines two outcomes beyond the success path: a statement timeout gives 504, and a pool or connection failure gives a sanitized 500 (lines 157–159). The success criteria cover the 422s and the 503 (lines 201, 205–206) but not these. The existing pin `test_504_is_declared_on_every_data_route` (`test/unit/api_server/test_query_canceled.py:198`) lists its paths explicitly, so quotes is not in it. Add `/api/v1/quotes` to that list, and add a route-level test that drives `QueryCanceled` and a non-DB exception through the app.

### [CONCERN] The load test's data would not exercise the path it times

Line 207 requires a 100-symbol median under 500 ms and names no fixture. No existing fixture produces the response that bound is about. `prod_shaped_db` seeds daily bars from 2010 at 7-day spacing (`conftest.py:88`, `137–141`), so every symbol is `no_recent_close` and the `ok`, previous-close and split paths are never timed. `session_mass_db` (`conftest.py:435–448`) seeds minute bars, instruments and sessions but no daily bars, and `dense_minute_db` seeds a single symbol. Specify a fixture with 100 equities, two recent daily bars each, at least one split inside a window, and sessions around `now`.

### [CONCERN] The 504 body tells a quotes caller to narrow a range it never sent

Line 134 calls the handler's advice "harmless." The body the global handler sends (`src/manta_trading/api_server/app.py:275–283`) and the declared description (`src/manta_trading/api_server/models/responses.py:347–353`) both say "narrow the requested range or use a coarser granularity." Quotes has no range or granularity. `agents.md` is written for an LLM caller that will follow that instruction, while the design also says the reference tells callers to "retry later." The published contract would contradict itself. Either make the handler's text generic (a wire change to `/bars`' 504 body, which must be recorded) or state in both documents that the advice does not apply to quotes.

### [CONCERN] The 180 amendments omit the unknown-symbol and 503 departures

The 180 error table says an unknown symbol is `404` (`project-documents/user/architecture/180-arch.data-serving.md:320`), and `/bars` does that (`src/manta_trading/api_server/routes/bars.py:295–311`). The quotes contract returns 200 with `unknown_symbol` for the same input (line 110). The 180 slice plan's 191 entry does ask for a row status inside a 200, so the departure is intended, but the architecture is not amended for it, and the new 503 (line 189) is not listed either. Line 214 amends only the "Aggregation or computation" exclusion (`180-arch.data-serving.md:356`), and its carve-out exists only as prose (line 56), not as drafted text. Add both departures with reasons, and draft the carve-out.

### [CONCERN] The placement rationale omits the data-layer precedent and puts business rules in the DAL module

Line 56 says instrument SQL stays in the route layer "by its own convention" (`src/manta_trading/api_server/queries.py:3–5`). That docstring also says the OHLCV DB classes are not the place for it, and the data layer already reads instruments: `symbol_calendar()` (`src/manta_trading/data/base/symbol_calendar.py:31–52`). The design never mentions it, so a reader cannot tell why the known-equity check belongs in `market/`. Line 49 also puts the SQL, the status precedence, the change arithmetic, the split window and the expected-session rule in one module. Thin Wrapper (`180-arch.data-serving.md:43`) keeps logic out of the API, and this moves the logic into the DAL, which the line-214 amendment then has to approve. Keep the SQL in the DAL module, move the pure rules to a separate module, and cite the `symbol_calendar()` precedent.

### [CONCERN] The quoted reason for the 30-minute grace is not in the code

Line 138 quotes `LATE_BAR_GRACE_PERIOD` as meaning "minute bars should exist." That phrase does not appear anywhere in the repository except this slice. The constant's docstring says it is the "grace period after session_close_utc before a day is considered completed," used by the `data_status` view (`constants.py:440–447`), and the view takes the latest close more than 30 minutes past as `target_end_ts` (`minute.py:538–546`). The mechanism D7 describes is correct. Replace the quote with the view's rule.

### [CONCERN] The realtime branch is undefined and contradicts "the shape doesn't change"

Line 117 says "When realtime data exists, a `realtime` value is added. The shape doesn't change." Adding a field changes the shape, and the design gives the value no name, type or source. Line 21 says no realtime data exists. The PM rule needs only the flag and the `realtime_unavailable` status (line 112). Delete the sentence about the future field and add it in the slice that adds a source.

### [CONCERN] Restated evidence and rules that belong in code docstrings

Line 155 restates the allowance's evidence (the firing times, the 2026-11-02 to 2026-11-17 check, the one-hour completion point) and also says the constant's docstring "carries the evidence." That leaves two copies to keep in step. Line 94 restates the measurement the implementing task records in the module docstring, and line 56 restates the Thin Wrapper and `queries.py` convention in full. Reduce each to a pointer. The guard test and the timer coupling in line 155 do real work and should stay.

### [CONCERN] The operator steps cannot run as written on the production host

Line 213 captures examples from "`mt serve` run from the checkout against production." The production unit runs `/opt/manta-trading/.venv/bin/mt serve` with no port (`deploy/systemd/mt-serve.service:18`), which binds 8100 by default (`180-arch.data-serving.md:252`). A checkout `mt serve` on that host fails to bind unless the step passes a different `--port`, and the design does not say so. Lines 216–223 then query `localhost:8100` after release, but no step redeploys or restarts `mt-serve.service`, so the check can reach the pre-release process. Line 208 also says "regenerating" `openapi.json` without naming the command (`scripts/dump_openapi.py`). Add the port, the restart step and the command.

### [CONCERN] No test pins the new route's documented envelope

Slice 190's example test asserts the top-level keys and types of each documented response, and for new curl blocks it checks only capture dates (`test/integration/test_api_docs_examples.py:63–224` and `242–256`). The quotes examples would carry a date but no shape assertion, so a change to the envelope or the row keys would pass every gate. Add a quotes envelope and row-key test to that file, following its pattern.

### [CONCERN] The pool checkout wait is unbounded in the design, and 30 s in the library

Line 159 says a pool checkout timeout "gets the sanitized 500" and states no wait. The lifespan pool sets no `timeout` (`app.py:126–132`), so psycopg_pool's default applies: `timeout: float = 30.0` with `max_waiting: int = 0`, meaning the waiter queue is unbounded (`.venv/lib/python3.12/site-packages/psycopg_pool/pool.py:57–58`). A saturated pool holds a quotes request for up to 30 s before the 500, and the 500 NFR cannot see that. State the bound for this route, and say whether a saturated pool should be a 503 rather than a 500, or accept the default in writing.

### [NOTE] Early-close flip times are not stated

Line 155 gives flip times for normal closes only. The guard passes a 17:00 UTC summer early close, which flips at 02:00 UTC, 25 minutes after the one-hour completion point (00:35 plus one hour, 01:35). A winter 18:00 UTC early close flips at 03:00, 85 minutes after. The margin is a defensible choice, but rows on those nights will read "behind" before their closes are published. State the early-close flip times.

### [NOTE] Some fields and columns are unnamed

Line 200 says "the four previous-session fields null" without naming them, and line 102 says "previous-close fields." Line 153 maps instruments to calendars without naming the column, which `symbol_calendar()` reads as `instruments.trading_calendar_id` (`symbol_calendar.py:40–43`). Lines 187–188 list two 422 shapes, but an invalid `realtime` value also returns FastAPI's `detail` body, which the table does not show.

### Run Digest

- Response length: 27846 chars
- Response is newline-free: no
- Tool calls made: 80
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 81
- Tokens — prompt / cached / cache write / completion / reasoning: 6843388 / 6548657 / 294655 / 157339 / not computed
- Duration: 681.1 s
- Cost: $0.87 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 19
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 19
- Finding-shaped matches — surviving validation: 19
