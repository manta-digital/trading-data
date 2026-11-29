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
reviewedBlob: a585c749c1062a47d9323813088625a350bfce20
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 58
injected:
  - key: input
    path: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md"
    chars: 26849
    sha256: e583b30cad3f844ec65ae0cd87daf359c42a3f60169cfccf3f548de9c8c81db3
    whole: true
  - key: against
    path: "project-documents/user/architecture/180-arch.data-serving.md"
    chars: 25398
    sha256: cf9495c3386b45a8d781cde3e2c2a685303ac905c8c0ecd4e6b59ce806dc0b53
    whole: true
filesRead:
  - "src/manta_trading/constants.py"
  - "src/manta_trading/data/adjustment/k_factor.py"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/api_server/app.py"
  - "src/manta_trading/api_server/deps.py"
  - "src/manta_trading/api_server/latest_bars.py"
  - "src/manta_trading/api_server/queries.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/api_server/routes/health.py"
  - "src/manta_trading/api_server/serialization.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/market/schema/nyse_calendar_history.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "test/load/conftest.py"
  - "test/load/test_231_futures_api_nfr.py"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "project-documents/user/architecture/180-slices.data-serving-api.md"
  - "src/manta_trading/market/schema/migrations/index_symbols.py"
  - "test/unit/api_server/test_health.py"
  - "test/unit/api_server/test_api_docs.py"
searches:
  - "list_files src/manta_trading/**/{latest_quotes,quotes,k_factor,constants,session_bars,queries,deps,app,responses}.py in ."
  - "list_files project-documents/user/architecture/180-*.md in ."
  - "list_files src/manta_trading/api_server/**/*.py in ."
  - "grep DAILY_CLOSE_PUBLICATION_ALLOWANCE|DAILY_PASS_FIRING_TIMES_UTC|MINUTE_PROVIDER_PUBLICATION_LAG|LATE_BAR_GRACE_PERIOD|EXPECTED_SESSION_SEARCH_DAYS|QUOTE_LOOKBACK_DAYS|API_MAX_QUOTE_SYMBOLS|QuoteStatus|US_EQUITY_CALENDAR_IDS|NYSE_HOLIDAYS_SEEDED_THROUGH in ."
  - "grep 191|batch-latest|quotes in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep 191 in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "list_files src/manta_trading/market/**/*.py in ."
  - "grep asset_class|INDX|calendar_id in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep GATEWAY_TIMEOUT_RESPONSE|TICK_UNAVAILABLE_RESPONSE|def timeseries_200|response_model=|def symbol_exists|class ErrorResponse|class Quote|class .*Response\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep LATE_BAR_GRACE|complete|session_close|data_status in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/status.py"
  - "grep idx_trading_sessions_close|CREATE TABLE.*(daily_ohlcv|splits|instruments|trading_sessions)|NUMERIC\\(12,\\s*4\\)|trading_calendar_id.*(NOT NULL|DEFAULT)|ex_date|create_hypertable.*daily in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep timeseries_200\\(|GATEWAY_TIMEOUT_RESPONSE|response_model= in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/bars.py"
  - "grep instruments.*\\(symbol|ON instruments|UNIQUE.*symbol|US_EQUITY_CALENDAR_IDS\\s*[:=]|NYSE_CALENDAR|CALENDAR_ID\\s*[:=]|trading_calendar_id\\s*= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep INDX in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/index_symbols.py"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT|def test_.*quotes|manta9000|test_api_docs_examples|Captured in /home/manta/source/repos/manta/trading-data"
  - "list_files {test/load/**/*.py,scripts/check_api_docs.py,scripts/dump_openapi.py,docs/api/*,deploy/systemd/mt-serve*} in /home/manta/source/repos/manta/trading-data"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT\\s*=|test_api_docs_examples|def test_.*captured|Captured \\{|\\*Captured in /home/manta/source/repos/manta/trading-data"
  - "grep \"--extend\"|\\\"extend\\\"|command\\(\\\"extend|@app.command|def extend|typer.Option\\(.*extend in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep stale|freshness|probe|is_stale in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/bars.py"
  - "grep second|latency|NFR|bound|ms\\b|median in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep INSERT INTO daily_ohlcv|FROM daily_ohlcv|daily_ohlcv.*future|asset_class\\s*=\\s*'(future|index|equity|etf)'|asset_class IN|'future' in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^def |^    def |splits|dividends|adj_close|k_factor in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/_adjusted.py"
  - "grep adj_close|k_factor|adjusted_at in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files scripts/run_tests.py in /home/manta/source/repos/manta/trading-data"
  - "grep ^    \"/ in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT|def test_.*path_count|len\\(.*paths in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_openapi_artifact.py"
  - "grep <!-- from:|<!-- route|<!-- path|marker in /home/manta/source/repos/manta/trading-data/scripts/check_api_docs.py"
  - "grep PUBLISHED_SCHEMA_TYPES\\s*=|app\\.routes|GATEWAY_TIMEOUT|import-linter|importlinter|forbidden|no SQL|routes/.*SELECT|api_server.*import|from manta_trading.api_server in /home/manta/source/repos/manta/trading-data/test"
  - "grep --check in /home/manta/source/repos/manta/trading-data/scripts/dump_openapi.py"
  - "grep importlinter|\\[tool.importlinter|forbidden_modules|layers|contracts in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "grep exception_handlers|app\\.routes|routes\\)|len\\(.*routes|sorted\\(.*path in /home/manta/source/repos/manta/trading-data/test"
  - "grep ratio_to\\s+NUMERIC|ratio_from\\s+NUMERIC|ratio_to\\s+\\S+|ratio_from\\s+\\S+ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep adjusted in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/timescale_daily_db.py"
  - "grep ^## \\[?0\\.28\\.0|068|NYSE_HOLIDAYS_SEEDED_THROUGH in /home/manta/source/repos/manta/trading-data/CHANGELOG.md"
  - "grep timeseries_200\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes"
  - "grep active in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/symbols.py"
sectionsInDocument: 36
sectionsCovered: 27
sectionsNotCovered:
  - "D1 \u2014 One read over daily bars, bounded by a time window"
  - "D2 \u2014 The close is the real traded price; the previous close is split-adjusted only"
  - "D3 \u2014 A per-row status, and a 200 for every valid request"
  - "D4 \u2014 Each row says which two sessions it compares"
  - "D5 \u2014 Symbols are one comma list, matched as given, capped at 100"
  - "D6 \u2014 Publish the 200 schema with `response_model`"
  - "D7 \u2014 No freshness probe"
  - "D8 \u2014 Expected session date"
  - "D9 \u2014 Failure modes and the request bound"
effort: xhigh
turns: 59
promptTokens: 2569481
cachedTokens: 2384136
cacheWriteTokens: 185301
completionTokens: 124974
durationSeconds: 544.5
costUsd: 0.48795
costBasis: provider
squadronVersion: 0.24.40
findings:
  - id: F001
    severity: fail
    category: data-integrity
    summary: "Known-symbol join can emit more than one row per requested symbol"
    location: "src/manta_trading/data/acquisition/daemon/daily.py:236-239"
  - id: F002
    severity: concern
    category: error-handling
    summary: "503 path contradicts the no-try/except rule and has no handler"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:188"
  - id: F003
    severity: concern
    category: correctness
    summary: "`adjusted=false` pointer is wrong on split days"
    location: "src/manta_trading/market/timescale_daily_db.py:114-119"
  - id: F004
    severity: concern
    category: correctness
    summary: "Float values clash with Decimal inputs; rounding order is unspecified"
    location: "src/manta_trading/data/adjustment/k_factor.py:143-145"
  - id: F005
    severity: concern
    category: accuracy
    summary: "D6 cites `health.py` as returning the model; it returns a `JSONResponse`"
    location: "src/manta_trading/api_server/routes/health.py:25-54"
  - id: F006
    severity: concern
    category: error-handling
    summary: "Shared 504 text and handler body give advice that does not apply to quotes"
    location: "src/manta_trading/api_server/models/responses.py:347-355"
  - id: F007
    severity: concern
    category: under-specification
    summary: "Read statement is specified in two incompatible shapes"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:102-113"
  - id: F008
    severity: concern
    category: under-specification
    summary: "`session_date` derivation is not specified"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:151"
  - id: F009
    severity: concern
    category: verification
    summary: "Load-test walkthrough command is silently skipped"
    location: "test/load/test_231_futures_api_nfr.py:58-61"
  - id: F010
    severity: concern
    category: nfr
    summary: "Latency target, host and source are misattributed"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:301"
  - id: F011
    severity: concern
    category: architecture-boundary
    summary: "Quote arithmetic conflicts with the architecture's computation exclusion"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:81"
  - id: F012
    severity: concern
    category: contract
    summary: "`ok` does not say the price is a daily close, which the plan requires"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:139"
  - id: F013
    severity: concern
    category: under-specification
    summary: "Status precedence under `realtime=true` is undefined, and \"active\" is undefined"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:137-142"
  - id: F014
    severity: concern
    category: scope
    summary: "The futures and non-equity exclusion is enforced by data, not by the query"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:40"
  - id: F015
    severity: concern
    category: proportionality
    summary: "Design is overweight for a 2/5 slice; several sections are not design content"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md#review-resolution-2026-11-29"
  - id: F016
    severity: concern
    category: documentation
    summary: "Reference values that must track code are not marked for the doc gate"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:308"
  - id: F017
    severity: note
    category: under-specification
    summary: "`symbols` must also be declared as a parameter"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:85"
  - id: F018
    severity: note
    category: architecture-boundary
    summary: "Instrument SQL placement departs from a stated repository convention"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:213"
  - id: F019
    severity: note
    category: under-specification
    summary: "Stored adjustment columns are not addressed"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:126"
  - id: F020
    severity: note
    category: reuse
    summary: "The calendar constant already exists"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:190"
  - id: F021
    severity: note
    category: hidden-dependency
    summary: "Serving layer now depends on acquisition's firing schedule"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:192"
  - id: F022
    severity: note
    category: scope
    summary: "Index scope amends the plan; shared index codes will return `no_recent_close`"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:40"
  - id: F023
    severity: pass
    category: verified
    summary: "Path-count pin is correct"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:302"
  - id: F024
    severity: pass
    category: verified
    summary: "Expected-session index matches the predicate"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:179-186"
  - id: F025
    severity: pass
    category: verified
    summary: "Daily bars run no freshness probe"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:170"
  - id: F026
    severity: pass
    category: verified
    summary: "Split multiplier direction and window match the k-factor rule"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:126"
  - id: F027
    severity: pass
    category: verified
    summary: "Existing error handlers match D9"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:67"
---

# Review: slice — slice 191

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Known-symbol join can emit more than one row per requested symbol

The Data Flow (slice line 87) LEFT JOINs the requested list to `instruments` on `symbol`. The design then promises one row per requested symbol, with `count` equal to distinct symbols (slice lines 90, 263). `instruments.symbol` is not unique: `minute.py:1138-1156` gives it only a non-unique index, and `daily.py:236-239` documents that joining on symbol emits one row per instrument row. A symbol with two instrument rows would come back twice, and the builder as specified has no dedupe rule. `index_symbols.py:5-7` shows shared codes existed before the index migration, so this is a live risk, not a theoretical one. The fix is small (one instrument row per symbol, for example `DISTINCT ON` or a lateral `LIMIT 1`), but the design must state it and test it. No test in Technical Requirements covers a duplicated symbol.

### [CONCERN] 503 path contradicts the no-try/except rule and has no handler

D8 says `read_latest_quotes` raises `ExpectedSessionUnavailable` and "the route maps it to a 503". D9 (line 201) says there is no try/except in the route or the read. The codebase's pattern for mapping a domain exception to a status is an app-level handler (`app.py:285-327`, for `TickServiceUnavailable` and `SessionHorizonError`). The component table and Development Approach never list one. As written, the exception reaches the catch-all at `app.py:329-336` and returns a sanitized 500 logged at ERROR, so the 503 declared in the contract (line 267) and the OpenAPI requirement (line 307) never appear. Line 294 requires the 503, but no test in Technical Requirements covers it.

### [CONCERN] `adjusted=false` pointer is wrong on split days

Line 128 tells the reference to point callers to `adjusted=false` for "a chart that matches the watchlist". `adjusted=false` skips all adjustment: adjustment runs only `if adjusted`. The watchlist's previous close is split-adjusted whenever a split falls in (previous session, latest session] (line 126). On a split day, an `adjusted=false` chart shows the raw pre-split bar and does not match. `adjusted=true` matches the split basis but also dividend-adjusts the previous bar, so it does not match on ex-dividend days. No `/bars` setting matches on every day. The reference must say that, or the pointer must go.

### [CONCERN] Float values clash with Decimal inputs; rounding order is unspecified

Line 130 says "values are floats" and specifies rounding of the previous close, then change, then change percent. The inputs are not floats: `close` is `NUMERIC(12,4)` (`minute.py:1638`), split ratios are `NUMERIC(20,8)` (`minute.py:1754-1755`), and psycopg returns both as `Decimal`. `Split.price_multiplier` (line 68) would therefore be a `Decimal`. `compute_k_factor` is Decimal-only and explicitly does not coerce floats. Multiplying a float previous close by a `Decimal` multiplier raises `TypeError`, so the first split in a window would fail. The design should say: compute in `Decimal`, quantize to 0.0001 with a stated rounding mode, and convert to float only at the response model.

### [CONCERN] D6 cites `health.py` as returning the model; it returns a `JSONResponse`

Line 165 says the route "returns the model, as `routes/health.py` does". `health.py:25` declares `response_model=HealthResponse`, but the handler returns a `JSONResponse` built from `body.model_dump(exclude_none=True)` (lines 52-54). The example's `null` fields are correct for returning the model directly, so only the cited precedent is wrong. The Review Resolution (line 387) says F005 was fixed, but the same false sentence remains in D6.

### [CONCERN] Shared 504 text and handler body give advice that does not apply to quotes

D6 (line 165) and Interfaces (line 67) reuse `GATEWAY_TIMEOUT_RESPONSE` and the `QueryCanceled` handler. The shared description says "Narrow the requested range or use a coarser granularity" (`responses.py:352-353`), and the handler body says the same (`app.py:278-281`). A quotes request has no range or granularity. The global handler body cannot vary by route, so the design should either accept the wording or describe how this route gets its own 504 description. No test in Technical Requirements covers the 504 either.

### [CONCERN] Read statement is specified in two incompatible shapes

The D1 SQL (lines 104-113) is a subquery over `daily_ohlcv` with `symbol = ANY(%s)`, and the text calls it "a CTE joined to the requested list". It has no `instruments` join and no `unnest`. Data Flow step 1.1 (line 87) describes another statement: unnest the list, LEFT JOIN `instruments`, then LEFT JOIN the last two bars. The 3.4 ms planning measurement (line 117) was taken on the D1 shape. The implementer must write one statement, the one measured must be the one shipped, and the time bound must stay inside the bars side of the join for the planner to prune. Name the final SQL and measure that.

### [CONCERN] `session_date` derivation is not specified

D4 defines `session_date` as the trading day a bar belongs to. The design never says how `daily_ohlcv.time` (`TIMESTAMPTZ`, `minute.py:1633`) becomes a date. `queries.py:89-96` documents the trap: a bare `::date` moves a midnight-UTC bar to the previous day under a non-UTC session, and the fix is `AT TIME ZONE 'UTC'`. The unit tests (line 299) pin the bounds but not this conversion. Specify `(time AT TIME ZONE 'UTC')::date` and add a test under a non-UTC session.

### [CONCERN] Load-test walkthrough command is silently skipped

Line 318 runs `uv run pytest test/load/test_191_quotes_nfr.py -q`, and line 321 says "All pass". Load tests are skipped unless `MT_RUN_LOAD_TESTS=1`, and the convention runs them through `scripts/run_tests.py load`. As written, the command reports "skipped", so the walkthrough's pass claim cannot be verified. Give the gated command, as the 231 test header does.

### [CONCERN] Latency target, host and source are misattributed

Line 301 sets a 200 ms median "on manta9000". `test/load/conftest.py:3-13` says the load tier's bounds were set on manta9000 before slice 917 moved the test databases to a separate machine, and that they were not re-derived. The design runs against the test database, so the host named is wrong. The plan (`180-slices` line 46) sets the production target at "well under a second", and the walkthrough (line 345) restates it without a number. Line 205 says 180-arch "requires" a load test for each new surface. The 180 architecture has no such rule; its latency text (`180-arch` line 323) says request-level latency is not enforced anywhere. The design should name the host it measures on, state one numeric target that matches the plan, and cite the real source.

### [CONCERN] Quote arithmetic conflicts with the architecture's computation exclusion

`180-arch` "What This Does NOT Include" (line 356) says "Aggregation or computation — the API serves stored data." The design computes `change`, `change_pct`, a split-adjusted previous close, and a derived expected session (lines 126-130, 177-188). Line 81 argues this is computation over stored values in the data access layer, and asks for a one-line Thin Wrapper note. That note adds a permission but leaves the exclusion unchanged, so the architecture now contradicts itself. Amend the exclusion to carve out quote arithmetic and say which computations are in, or move change arithmetic to the client.

### [CONCERN] `ok` does not say the price is a daily close, which the plan requires

The plan (`180-slices` line 46) requires that "every row is the last settled daily close and says so." Here `ok` means only "served, and the caller did not ask for realtime" (line 139). The one field that would name the price's source, `basis`, was cut (line 55). Line 33 also says realtime work will "add a source and a status value, not a new shape", yet line 55 has the realtime slice add a `basis` field. Adding a field is additive, but it contradicts the Value claim. Either keep a row-level source marker (for example `basis: "daily_close"`), or record the plan deviation and move the promise to the reference.

### [CONCERN] Status precedence under `realtime=true` is undefined, and "active" is undefined

The status table gives `realtime_unavailable` filled prices and the other statuses null prices. Success criteria (line 289) say `realtime=true` returns `realtime_unavailable`. A row can match two statuses: an unknown symbol, a no-recent-close symbol, or a one-bar symbol, each with `realtime=true`. No precedence is set. Line 288 also says "Known, active symbols", but nothing defines "active". `instruments` has an `active` column (`minute.py:1149`), while the existing `/symbols` route derives `active` as `NOT delisted_at_eodhd` (`symbols.py:48`). The quotes SQL filters nothing. Specify the precedence (for example: unknown, then no-recent-close, then the realtime status) and which meaning of `active` applies.

### [CONCERN] The futures and non-equity exclusion is enforced by data, not by the query

Scope covers "every symbol in `instruments` that has daily bars" (line 40), with futures excluded (line 49). No predicate filters asset class, and no test asserts that the served population is equity. Line 190 says every served symbol is NYSE or NASDAQ, and the single-calendar read depends on that. The exclusion holds only if no out-of-scope instrument has `daily_ohlcv` rows, which the design does not check. Add an asset-class predicate for the in-scope classes, or add a population assertion to the calendar identity test (line 300).

### [CONCERN] Design is overweight for a 2/5 slice; several sections are not design content

The plan entry gives Effort 2/5 and Risk Low (`180-slices` line 46). The design is much larger. Cut or move:
- `## Review Resolution (2026-11-29)` (lines 377-404) is a finding-by-finding log that repeats the review file. The revision paragraph at line 27 restates it too.
- The Verification Walkthrough (lines 311-358) repeats the commands in Technical Requirements (lines 299-307). Keep one list.
- Patterns and Conventions (lines 211-215) and Special Considerations (lines 371-375) repeat D1 and the Component Structure.
- Development Approach (lines 364-369) is a task plan, not design.
- Changing `compute_k_factor` (line 68) edits the adjustment writer's arithmetic (`k_factor.py:21-23`) so that one expression is shared with a read. A `price_multiplier` property that `compute_k_factor` does not call still meets F004 if a test pins the two equal. Take the lighter option unless the shared call is needed.

### [CONCERN] Reference values that must track code are not marked for the doc gate

Line 308 requires the reference to state the cap, the window and the allowance. The design states them in prose only. `check_api_docs.py` resolves `<!-- from: -->` value markers by import so a documented ceiling cannot fall behind the code (`check_api_docs.py:39-42`; `180-slices` line 44). Without markers on `API_MAX_QUOTE_SYMBOLS`, `QUOTE_LOOKBACK_DAYS` and `DAILY_CLOSE_PUBLICATION_ALLOWANCE`, a change to any of them leaves the reference stale and still passes `--check`.

### [NOTE] `symbols` must also be declared as a parameter

Data Flow says the route reads `symbols` with `request.query_params.getlist`. The contract (line 225) and D5 (line 156) also say a missing key gets FastAPI's own body and that the parameter appears in OpenAPI. Both require `symbols` to be declared as a required query parameter as well. Say so, so the schema lists it and the missing-key body comes from FastAPI.

### [NOTE] Instrument SQL placement departs from a stated repository convention

`queries.py:1-6` says instrument SQL lives in the route layer by convention (slices 183/184). The design puts the `instruments` join in `market/latest_quotes.py`. The 180 Thin Wrapper rule (`180-arch` line 43) supports the market layer, so the choice is defensible. The design should say it chose over the local convention, so the next reader does not move it back.

### [NOTE] Stored adjustment columns are not addressed

`daily_ohlcv` already stores `adj_close`, `k_factor` and `adjusted_at` (`minute.py:1643-1645`). D2 derives a split-only previous close from `splits` at read time and never says why the stored values are unusable. The reason is that `adj_close` includes dividends, so it cannot give the split-only basis. One sentence would settle it.

### [NOTE] The calendar constant already exists

Line 190 says "the calendar id is one constant" without naming it. `US_EQUITY_CALENDAR_ID = "NYSE"` already exists (`src/manta_trading/constants.py:129`). Reuse it and say so, rather than adding a second constant in the Constants row (line 79).

### [NOTE] Serving layer now depends on acquisition's firing schedule

The 9-hour allowance is derived from the daily pass firing times (`DAILY_PASS_FIRING_TIMES_UTC`, `constants.py:249`), which belong to acquisition. The guard test (line 194) catches drift, so the coupling is controlled. Record it in the design as a coupling, not only as a guard.

### [NOTE] Index scope amends the plan; shared index codes will return `no_recent_close`

The plan says "stocks and ETFs" (`180-slices` line 46). The design adds `.INDX` rows and amends the plan, which is a documented choice. The amendment should also say that 24 index codes share a symbol with an equity, and that their `.INDX` symbol appears to have no bars of its own (`index_symbols.py:5-7`, `15-16`). Those will return `no_recent_close`. The success criterion (line 293) tests only an unshared index.

### [PASS] Path-count pin is correct

`test_openapi_artifact.py:126` pins 27, and the committed `docs/api/openapi.json` declares 27 paths, so one new path makes 28.

### [PASS] Expected-session index matches the predicate

`idx_trading_sessions_close` is on `(calendar_id, session_close_utc)` (`minute.py:1700-1701`), which matches the equality-plus-range predicate. The columns in the SQL exist.

### [PASS] Daily bars run no freshness probe

`bars.py:203-205` confirms that raw-table granularities issue no probe, so D7 holds.

### [PASS] Split multiplier direction and window match the k-factor rule

`k_factor.py:42-43` defines the multiplier as `ratio_from / ratio_to`, which `compute_k_factor` applies at line 177. The strict-after rule matches `ex_date > target_date` (`k_factor.py:9-10, 170`).

### [PASS] Existing error handlers match D9

`app.py:244-283` maps `QueryCanceled` to 504, and `app.py:329-336` returns a sanitized 500 for other errors. Both match D9 and Interfaces Required.

### Run Digest

- Response length: 26124 chars
- Response is newline-free: no
- Tool calls made: 58
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 59
- Tokens — prompt / cached / cache write / completion / reasoning: 2569481 / 2384136 / 185301 / 124974 / not computed
- Duration: 544.5 s
- Cost: $0.49 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 27
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 27
- Finding-shaped matches — surviving validation: 27
