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
reviewedBlob: 51f80508ec57fda1cfb5533d7a02190b53bbabda
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 71
injected:
  - key: input
    path: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md"
    chars: 21096
    sha256: 4d0bf763215cb3c6813b75a40d3c85ce703354093abb77a20bf4a07c71c68baf
    whole: true
  - key: against
    path: "project-documents/user/architecture/180-arch.data-serving.md"
    chars: 25398
    sha256: cf9495c3386b45a8d781cde3e2c2a685303ac905c8c0ecd4e6b59ce806dc0b53
    whole: true
filesRead:
  - "project-documents/user/architecture/180-slices.data-serving-api.md"
  - "src/manta_trading/api_server/app.py"
  - "src/manta_trading/api_server/deps.py"
  - "src/manta_trading/api_server/routes/bars.py"
  - "src/manta_trading/api_server/serialization.py"
  - "src/manta_trading/api_server/queries.py"
  - "src/manta_trading/data/adjustment/k_factor.py"
  - "src/manta_trading/data/adjustment/_adjusted.py"
  - "src/manta_trading/data/base/symbol_calendar.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/data/acquisition/daemon/cadence.py"
  - "test/integration/test_api_docs_examples.py"
  - "CHANGELOG.md"
  - "scripts/check_api_docs.py"
  - "test/unit/api_server/test_app.py"
  - "test/load/conftest.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
searches:
  - "list_files project-documents/user/architecture/180-slices.data-serving-api.md in ."
  - "list_files src/manta_trading/api_server/**/*.py in ."
  - "list_files src/manta_trading/data/adjustment/**/*.py in ."
  - "list_files test/load/** in ."
  - "list_files docs/api/* in ."
  - "list_files scripts/check_api_docs.py in ."
  - "grep QuoteStatus|QuoteBasis|API_MAX_QUOTE|QUOTE_LOOKBACK|DAILY_CLOSE_PUBLICATION|MINUTE_PROVIDER_PUBLICATION_LAG|holidays_seeded_through|HOLIDAYS_SEEDED|API_MAX_SYMBOL|MAX_SYMBOLS|asset_class in /home/manta/source/repos/manta/trading-data/src"
  - "grep trading_sessions|idx_trading_sessions_close|session_close_utc in /home/manta/source/repos/manta/trading-data"
  - "grep session_close_utc|trading_calendar_id in /home/manta/source/repos/manta/trading-data/src"
  - "grep \"id\": \"0(6[0-9])_|00:35|35 0 |daily_pass|DAILY_PASS|DAILY_FIRING|daily_firing|00:35 in /home/manta/source/repos/manta/trading-data/src"
  - "grep asset_class|eodhd_type|'future'|\"future\"|FUTURE in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
  - "grep 2027|HOLIDAYS_SEEDED|holiday in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/nyse_calendar_history.py"
  - "grep 174|068_nyse|cutover_174|2027 holiday in /home/manta/source/repos/manta/trading-data/CHANGELOG.md"
  - "grep idx_trading_sessions_close|CREATE TABLE IF NOT EXISTS trading_sessions|CREATE TABLE IF NOT EXISTS daily_ohlcv|session_date\\s+DATE|session_close_utc\\s+TIMESTAMPTZ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep DAILY_CYCLE_START_OFFSET|DAILY_CLOSE|daily_close in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep \"\\$ref\": \"#/components/schemas/(BarsResponse|SessionBarsResponse|KalshiCandlesticks\\w*|KalshiTrades\\w*)\" in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep 174 in /home/manta/source/repos/manta/trading-data/CHANGELOG.md"
  - "grep timeseries_200|response_class|response_model|responses= in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes"
  - "grep 'future'|\"future\"|asset_class\\s*=\\s*'|FUTURES_ASSET|INDEX_SYMBOL|\\.INDX in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep HTTP_503|status_code=503|503|class Refusal|def not_found|class RefusalReason|CALENDAR_HORIZON in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep openapi|app\\.routes|\\[\"paths\"\\]|len\\(.*routes|/api/v1/ in /home/manta/source/repos/manta/trading-data/test"
  - "grep paths|routes|artifact|openapi.json|EXPECTED|expected_routes|== \\{|frozenset|_PATHS|exact in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_openapi_artifact.py"
  - "grep paths|routes|/api/v1/|422|ErrorResponse|HTTPValidationError|every|all_routes in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_openapi_error_contract.py"
  - "grep def test_|paths|routes\\b|len\\(|/api/v1/ in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_app.py"
  - "grep def test_|quotes|bars|paths|routes\\b in /home/manta/source/repos/manta/trading-data/test/integration/test_api_docs_examples.py"
  - "list_files scripts/*.py in ."
  - "grep ^status:|^dateUpdated:|holiday|2027|068|cutover in /home/manta/source/repos/manta/trading-data/project-documents/user/slices/174-slice.session-aligned-equity-bars-buckets-anchored-to-the-exchange-session-with-a-regular-hours-set.md"
  - "grep calendar_id.*'NYSE'|'NYSE'|\"NYSE\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/nyse_calendar_history.py"
  - "grep ^##  in /home/manta/source/repos/manta/trading-data/CHANGELOG.md"
  - "grep def test_|latency|MAX_|BOUND|create_app|db_url|manual|marker|skip in /home/manta/source/repos/manta/trading-data/test/load/conftest.py"
  - "grep def |OPERATION|marker|<!-- from|<!-- path|<!-- param|<!-- status|REQUIRED|unknown|ROUTE|paths\\b in /home/manta/source/repos/manta/trading-data/scripts/check_api_docs.py"
  - "grep GATEWAY_TIMEOUT_RESPONSE|NOT_FOUND_RESPONSE|HTTP_503|^class ErrorResponse|^[A-Z_]+_RESPONSE|^[A-Z_]+ =  in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/responses.py"
  - "grep ^ *(@router\\.get|async def|def )|symbol_exists|symbols=|tail|limit|split in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/symbols.py"
  - "grep class Quote\\b|class QuotesResponse|class QuoteStatus|class QuoteBasis|QUOTE_LOOKBACK|API_MAX_QUOTE in /home/manta/source/repos/manta/trading-data"
  - "grep ^interfaces: in /home/manta/source/repos/manta/trading-data/project-documents/user/slices"
  - "grep CAGG_BASE_GRANULARITY in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep INSERT INTO daily_ohlcv|tzinfo=UTC|tzinfo=timezone.utc|time\\.min|timezone|TimeZone|SET TIME ZONE in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/db_session.py"
  - "grep INSERT INTO daily_ohlcv|def _bar_time|time\\.min|tzinfo=UTC|tzinfo=timezone|pd\\.Timestamp\\(.*tz= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep @data_app\\.command\\(\\\"extend\\\"|command\\(.*extend|def extend\\b|def .*extend\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep US_EQUITY_CALENDAR_IDS|\"NASDAQ\"|'NASDAQ' in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files .venv/lib/python3*/site-packages/{starlette/datastructures.py,fastapi/dependencies/utils.py} in ."
  - "grep getlist\\(|query_params\\.get\\(|received_params\\.get\\(|def _get_multidict_value|is_sequence_field in /home/manta/source/repos/manta/trading-data/.venv/lib/python3.12/site-packages/fastapi/dependencies/utils.py"
  - "grep class ImmutableMultiDict|def __getitem__|self\\._dict = |_dict = \\{ in /home/manta/source/repos/manta/trading-data/.venv/lib/python3.12/site-packages/starlette/datastructures.py"
  - "grep \"--check\"|add_argument\\(\\s*\"--check|argv|def main in /home/manta/source/repos/manta/trading-data/scripts/check_api_docs.py"
  - "grep @app\\.command\\(\\\"serve\\\"|command\\(\\\"serve\\\"|name=\\\"serve\\\"|def serve\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep LATE_BAR_GRACE_PERIOD in /home/manta/source/repos/manta/trading-data/src"
  - "grep _LATE_BAR_GRACE_LITERAL|interval '30 minutes'|session_close_utc \\+|session_close_utc\\s*\\+ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep len\\(|== \\d+|EXPECTED|_PATHS\\s*=|PATHS\\s*=|count in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_api_docs.py"
  - "grep len\\(|EXPECTED|_PATHS\\s*=|== \\d+ in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_openapi_operations_schema.py"
  - "grep ^    \"/api/v1/ in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
sectionsInDocument: 34
sectionsCovered: 26
sectionsNotCovered:
  - "D1 \u2014 One read over daily bars, bounded by a time window"
  - "D2 \u2014 The close is the real traded price; the previous close is split-adjusted only"
  - "D3 \u2014 A per-row status, and a 200 for every valid request"
  - "D4 \u2014 Say what kind of price each row is"
  - "D5 \u2014 Symbols are a comma list, matched as given, capped at 100"
  - "D6 \u2014 Publish the 200 schema"
  - "D7 \u2014 No freshness probe"
  - "D8 \u2014 Expected session date"
effort: xhigh
turns: 72
promptTokens: 3897984
cachedTokens: 3690938
cacheWriteTokens: 206994
completionTokens: 136738
durationSeconds: 590.0
costUsd: 0.601281
costBasis: provider
squadronVersion: 0.24.40
findings:
  - id: F001
    severity: fail
    category: architecture-boundary
    summary: "The route computes derived prices and an expected-session rule in the API layer, which the architecture excludes and the design does not acknowledge"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:127-131"
  - id: F002
    severity: concern
    category: architecture-boundary
    summary: "SQL is placed in `api_server` rather than the data access layer"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:75,202"
  - id: F003
    severity: concern
    category: consistency
    summary: "The previous close uses a different adjustment basis from `/api/v1/bars`"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:127-131"
  - id: F004
    severity: concern
    category: existing-code-mismatch
    summary: "The design relies on a multiplier in `Split` that does not exist, and `compute_k_factor` cannot express its window"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:66,127"
  - id: F005
    severity: concern
    category: existing-code-mismatch
    summary: "D6's premise is false: bars and Kalshi already publish their 200 bodies"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:170"
  - id: F006
    severity: concern
    category: stale-claim
    summary: "The 2027-holiday known gap is stale and cites the wrong migration"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:194"
  - id: F007
    severity: concern
    category: scope
    summary: "Scope includes indexes, which the plan excludes and D8 contradicts"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:38,180"
  - id: F008
    severity: concern
    category: contract
    summary: "Repeated `symbols` keys are silently accepted, not rejected"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:163"
  - id: F009
    severity: concern
    category: under-specification
    summary: "The 14-day bound and the empty-window 503 are missing from the rule and the SQL"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:182,192,299"
  - id: F010
    severity: concern
    category: under-specification
    summary: "Data Flow step 4 has no stated placement, and the calendar read may run on the event loop"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:84-89"
  - id: F011
    severity: concern
    category: doc-gate
    summary: "503 and 504 must be declared for the doc gate, and curl examples need capture dates"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:269-273"
  - id: F012
    severity: concern
    category: test-pin
    summary: "The artifact path-count pin fails when the route is added"
    location: "test/unit/api_server/test_openapi_artifact.py:126"
  - id: F013
    severity: concern
    category: error-handling
    summary: "Failure modes for the pooled read are implicit, and no request deadline is stated"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:65,205"
  - id: F014
    severity: concern
    category: nfr
    summary: "The latency NFR has no number, and the walkthrough omits the load test"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:306"
  - id: F015
    severity: concern
    category: hidden-dependency
    summary: "The allowance and its guard are tied to no schedule in code; the design omits the second daily firing and the DST shift"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:184-190"
  - id: F016
    severity: concern
    category: hidden-dependency
    summary: "D8 hard-codes `'NYSE'` where the codebase resolves the calendar per symbol"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:180-182"
  - id: F017
    severity: concern
    category: consistency
    summary: "Two definitions of \"completed session\" disagree for about 8.5 hours each evening"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:175"
  - id: F018
    severity: concern
    category: under-specification
    summary: "`change` and `change_pct` are called \"the day's change\" but span any two bars"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:129"
  - id: F019
    severity: concern
    category: under-specification
    summary: "Rounding of the split-adjusted previous close and of `change` is unspecified"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:127-129"
  - id: F020
    severity: concern
    category: proportionality
    summary: "Proportionality: the design's weight exceeds the plan's 2/5 effort"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:151-158"
  - id: F021
    severity: note
    category: contract
    summary: "A missing `symbols` parameter returns FastAPI's body shape, not the stated one"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:269"
  - id: F022
    severity: note
    category: operator-walk
    summary: "The walkthrough names the command `mt-serve`"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:326"
  - id: F023
    severity: pass
    category: existing-code-match
    summary: "The pool, error handlers, index and daily-bar type match the design"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:182"
  - id: F024
    severity: pass
    category: existing-code-match
    summary: "Case-sensitivity and the 1d no-probe claim hold"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:163"
---

# Review: slice — slice 191

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] The route computes derived prices and an expected-session rule in the API layer, which the architecture excludes and the design does not acknowledge

The parent architecture says "The API does not contain business logic" (`180-arch.data-serving.md:36`), that new query capability "gets added to the data access layer first" (`:43`), and that "Aggregation or computation — the API serves stored data" is out of scope (`:356`). The design computes `change` and `change_pct` (line 129), a split-adjusted `previous_close` (line 127), a status classification (lines 136-143), and an expected session from calendar, clock and a publication constant (lines 180-184), all in `api_server`. It proposes no architecture amendment, although `180-arch.data-serving.md:353-355` requires each new data surface to answer the API question in its design, and earlier surfaces (188, 231) recorded that decision in the architecture. Before build, either amend `180-arch` with a named exception and its rationale, move the derived fields and the expected-session rule into a DAL function testable without HTTP, or return raw closes and leave `change` to the client.

### [CONCERN] SQL is placed in `api_server` rather than the data access layer

The design puts three statements and the pure builder in `api_server/quotes_read.py` and justifies this by precedent (`queries.py`, `futures_read.py`). The precedent exists, but `180-arch.data-serving.md:43` requires new query capability to go to the data access layer first. The design repeats the drift without naming it. Either place the reads under `manta_trading/market/`, where the DB classes live, or state the exception.

### [CONCERN] The previous close uses a different adjustment basis from `/api/v1/bars`

`/api/v1/bars` defaults to `adjusted=true` (`src/manta_trading/api_server/routes/bars.py:187`). `adjusted()` applies splits and dividends in one place (`src/manta_trading/data/adjustment/_adjusted.py:24-70`), which `180-arch.data-serving.md:27-32` names as the single adjustment source. D2 adds a second, split-only rule in the API. On an ex-dividend day, the watchlist's change and the chart's last-day change for the same symbol will disagree, and the design never mentions the bars default. Choose one basis, or label the basis in the response and state the divergence.

### [CONCERN] The design relies on a multiplier in `Split` that does not exist, and `compute_k_factor` cannot express its window

`Split` (`src/manta_trading/data/adjustment/k_factor.py:36-49`) has fields only. The ratio arithmetic is inline in `compute_k_factor` at `k_factor.py:177`, and that function skips only `ex_date <= target_date` (`k_factor.py:170`), with no upper bound. The design's window ("after the previous session and on or before the latest session") is therefore not what the existing function computes. Calling it with the whole splits table would apply future-dated splits to the previous close. Specify the call, for example `compute_k_factor(symbol, previous_session, splits=<filtered to (previous, latest]>, dividends=(), prev_closes={})`, or extract a helper in `k_factor.py`. Do not reimplement the arithmetic in `quotes_read`.

### [CONCERN] D6's premise is false: bars and Kalshi already publish their 200 bodies

The design says bars and Kalshi time series "return a raw Response, and their 200 body is missing from the published schema." Bars declares both bodies with `timeseries_200(BarsResponse, SessionBarsResponse)` (`src/manta_trading/api_server/routes/bars.py:170-171`). Kalshi does the same (`routes/kalshi_timeseries.py:118-119`, `:174-175`). `docs/api/openapi.json` references both bars models (lines 4901-4917). The `response_model` choice is still reasonable, since `routes/health.py:25` uses it, but the justification has to change.

### [CONCERN] The 2027-holiday known gap is stale and cites the wrong migration

D8 says 2027 holidays are wrong "until slice 174 ships (migration 067 and the 2027 holiday fix, #26)." The code says otherwise. Slice 174 is `status: complete` (`project-documents/user/slices/174-slice.session-aligned-equity-bars-buckets-anchored-to-the-exchange-session-with-a-regular-hours-set.md:10`). The `[0.28.0]` Fixed entry (`CHANGELOG.md:50`, dated 2026-11-20) says holidays are correct through 2028 and migration 068 is applied by `scripts/cutover_174_calendar.py`. `nyse_calendar_history.py:39` sets `NYSE_HOLIDAYS_SEEDED_THROUGH = 2028-12-31`, and lines 174-185 hold explicit 2027 rows. Migration 067 is index symbols (`src/manta_trading/market/schema/migrations/minute.py:2820`). Lines 61 and 286 repeat the claim, and the sequencing question at line 194 depends on it. Confirm on production whether the cutover ran, then remove the gap and the "PM decides" question if it did. The D8 evidence (2026-11-19) also predates the 0.28.0 release.

### [CONCERN] Scope includes indexes, which the plan excludes and D8 contradicts

Technical Scope (line 38) includes indexes. D8 (line 180) says "Stocks and ETFs are the only instruments served." The plan entry for 191 scopes the slice to "stocks and ETFs" (`project-documents/user/architecture/180-slices.data-serving-api.md:46`). Index instruments are real: they are stored as `{code}.INDX` rows on the equity calendar (`src/manta_trading/data/eodhd_ticker.py:5`). They would be served, and the design needs tests and a documented symbol form for them. Either cut indexes to match the plan or amend the plan and add index cases.

### [CONCERN] Repeated `symbols` keys are silently accepted, not rejected

D5 says repeated parameters "are not accepted." `symbols` is a scalar `str`, so FastAPI reads `values.get(alias)` (`.venv/lib/python3.12/site-packages/fastapi/dependencies/utils.py:764`), and Starlette's multidict keeps the last value (`.venv/lib/python3.12/site-packages/starlette/datastructures.py:283`). `symbols=AAPL&symbols=SPY` therefore returns a 200 with SPY alone, and AAPL is dropped without an error. Add a check that rejects more than one `symbols` value with a 422 before any database work.

### [CONCERN] The 14-day bound and the empty-window 503 are missing from the rule and the SQL

The D8 rule (line 182) is "latest `session_date` where `calendar_id = 'NYSE'` and `session_close_utc <= cutoff`," with no lower bound. Line 192 returns 503 when no session closed "within 14 days," and line 299 returns 503 for an "empty calendar window." Without a lower bound the rule returns a session years old, and the 503 fires only on an empty table. Write the SQL with the bound and pick one 503 condition. The design also does not say how the 503 is raised: the pure builder cannot return an HTTP status, and the 503 needs a declared OpenAPI response (see the doc-gate finding below).

### [CONCERN] Data Flow step 4 has no stated placement, and the calendar read may run on the event loop

Step 2 is "one executor call with one pooled connection." Step 4, "one bounded read of `trading_sessions` … on the same connection," is listed after the builder, outside that call. If it runs in the route, synchronous psycopg blocks the event loop, which line 374 rules out. If it runs as a separate call, it is a second checkout and not "the same connection." Put it inside the executor call and say whether it runs before or after the data reads.

### [CONCERN] 503 and 504 must be declared for the doc gate, and curl examples need capture dates

`scripts/check_api_docs.py:486-498` fails when a documented status is not declared in the artifact. The design documents 503 and 504 but does not attach `GATEWAY_TIMEOUT_RESPONSE` (`src/manta_trading/api_server/models/responses.py:347`) or declare a 503. `TICK_UNAVAILABLE_RESPONSE` (`responses.py:360`) is tick-specific and should not be reused. Separately, `test/integration/test_api_docs_examples.py:241-256` requires every `sh` curl block in `reference.md` and `agents.md` to be followed by a `*Captured YYYY-MM-DD` line. The example JSON is marked "illustrative" (line 263), so it cannot appear as a documented curl block without a capture.

### [CONCERN] The artifact path-count pin fails when the route is added

`EXPECTED_ARTIFACT_PATH_COUNT = 27`. The committed `docs/api/openapi.json` currently has 27 `/api/v1/` paths. Adding `/api/v1/quotes` makes 28, and the test fails. The design's Integration Requirements (lines 309-312) do not mention updating the pin. Step 6 (line 369) says "regenerate `openapi.json`" without the command, which is `uv run python scripts/dump_openapi.py` (named in the test's own failure message at `test_openapi_artifact.py:63`).

### [CONCERN] Failure modes for the pooled read are implicit, and no request deadline is stated

The design maps a statement timeout to 504 and everything else to a sanitized 500 (lines 65, 205). Two cases are unstated. First, a pool-checkout timeout or a dropped connection reaches the catch-all, which returns 500 `internal server error` and logs at ERROR (`src/manta_trading/api_server/app.py:329-336`). Pool exhaustion is a retryable overload, so the design should pick a status or accept the 500 explicitly. Second, the route issues up to four sequential statements. `180-arch.data-serving.md:323` says `statement_timeout` bounds one statement, not the request, and that request latency is enforced nowhere. The quotes route inherits that gap with no stated request bound.

### [CONCERN] The latency NFR has no number, and the walkthrough omits the load test

The plan entry (`180-slices.data-serving-api.md:46`) requires a 100-symbol request on production to return "in well under a second." The design restates it as "a latency bound set from a measured run" (line 306) and "well under a second" (line 346), with no target. The architecture says request latency is enforced nowhere (`180-arch.data-serving.md:323`), so the load test is the only guard, and it has no number. `test/load/conftest.py:3-13` says load bounds are machine-specific and a breach must be checked against the hardware. The Verification Walkthrough (lines 314-358) does not include the load-tier command. State a numeric target on a named machine, build the test app with the `create_app(db_url=...)` seam (`src/manta_trading/api_server/app.py:86-92`) so it never reads the production URL, and add the command.

### [CONCERN] The allowance and its guard are tied to no schedule in code; the design omits the second daily firing and the DST shift

The 9-hour allowance and the 01:35 UTC guard are literals in the design. The daily-pass schedule is `DAILY_PASS_FIRING_TIMES_UTC = (00:35, 12:35)` (`src/manta_trading/constants.py:249`), drift-tested against `deploy/systemd/mt-daily-pass.timer` (`constants.py:252-253`). The design mentions only the 00:35 firing (line 186), and its guard does not derive from the constant, so a moved timer silently breaks the relation. The evidence and the 06:00 UTC flip (line 188) are November values. In EDT the normal close is 20:00 UTC, so the flip is 05:00 UTC. The walkthrough's "before 06:00 UTC" expectation (line 358) is then wrong for an hour each morning in summer. Derive the guard from `DAILY_PASS_FIRING_TIMES_UTC` and state the DST dependence.

### [CONCERN] D8 hard-codes `'NYSE'` where the codebase resolves the calendar per symbol

NASDAQ-venue instruments map to the NASDAQ calendar (`src/manta_trading/data/universe/venue_mapping.py:26`). The codebase resolves each symbol's calendar through `symbol_calendar()` (`src/manta_trading/data/base/symbol_calendar.py:31-52`) and treats both as `US_EQUITY_CALENDAR_IDS = ("NYSE", "NASDAQ")` (`src/manta_trading/market/schema/nyse_calendar_history.py:42`). The "one calendar is correct" claim (line 180) holds only while the two calendars stay identical, and nothing guards that. Either reuse `symbol_calendar()` for the zone and horizon, or state the NYSE = NASDAQ identity as a guarded invariant.

### [CONCERN] Two definitions of "completed session" disagree for about 8.5 hours each evening

D7 directs clients to `/api/v1/status` for the system-wide verdict. The `data_status` view counts a session complete at `session_close_utc + INTERVAL '30 minutes'` (`src/manta_trading/market/schema/migrations/minute.py:540-543`; `LATE_BAR_GRACE_PERIOD` in `src/manta_trading/constants.py:440-447`). D8 counts a session as expected only at close + 9 h (line 184). In EST, between about 21:30 and 06:00 UTC, status treats the session as complete while `expected_session_date` still names the prior one. Share one definition, or state the disagreement and what clients should do with it.

### [CONCERN] `change` and `change_pct` are called "the day's change" but span any two bars

The Overview promises "the day's change" (line 17). The rule (line 129) takes the two latest bars in the window, whatever the gap between them. A halted symbol, or a missing bar in the middle of the window, yields a multi-session change with status `ok`. `trading_sessions` can say whether the previous bar is the immediately preceding session. Either null `previous_close` unless it is the prior session, or rename the field to what it measures.

### [CONCERN] Rounding of the split-adjusted previous close and of `change` is unspecified

Only `change_pct` is rounded to four places (line 129). The split factor `ratio_from / ratio_to` (for example 1/3 on a 3-for-1) yields non-terminating decimals. The design also states `change = close - previous_close`, which fails unless `previous_close` is quantized before `change` is computed. The value type (float or string, given `NUMERIC(12,4)` storage) is unspecified.

### [CONCERN] Proportionality: the design's weight exceeds the plan's 2/5 effort

The plan entry for 191 is Effort 2/5, Risk Low. The design has eight decisions, four SQL statements, split arithmetic, two enums, a 503 path, a 9-hour constant with evidence and a guard test, and a known-gap section. Cuts that keep the plan's scope:
- `basis` and `QuoteBasis` (line 154, and the `basis` field in the example at line 229): one value today, and no realtime data exists. Add them with the realtime slice. `realtime_requested` (line 158) is also not in the plan.
- The "known symbols" statement (step 2, line 87): fold unknown-versus-no-close into the first query with a LEFT JOIN from the requested list to `instruments`, or follow the existing `symbol_exists` pattern (`src/manta_trading/api_server/queries.py:32-42`). That reduces four statements to three.
- The D8 evidence bullets (lines 184-188) belong in the constant's docstring, as `constants.py` does elsewhere.
- The 14-day clause and the known-gap section (line 194) go once the 174 status is verified.

Keep the plan-assigned pieces: `expected_session_date`, the `realtime` status, the 422/200 split, and the load test.

### [NOTE] A missing `symbols` parameter returns FastAPI's body shape, not the stated one

Line 269 says no symbols gives `{"error": ...}`. If `symbols` is absent altogether, FastAPI raises its own validation error, `{"detail": [...]}`, which `180-arch.data-serving.md:325` documents as the deliberate exception. The walkthrough only tests `symbols=`. State both shapes.

### [NOTE] The walkthrough names the command `mt-serve`

The CLI command is `mt serve` (`src/manta_trading/cli/app.py:27`). Make the walkthrough copy-paste accurate.

### [PASS] The pool, error handlers, index and daily-bar type match the design

Verified: `deps.get_db_pool` exists (`src/manta_trading/api_server/deps.py:33`). A `QueryCanceled` becomes 504 and other exceptions a sanitized 500 (`app.py:244-283`, `329-336`). `idx_trading_sessions_close` is on `(calendar_id, session_close_utc)` (`minute.py:1700`). `daily_ohlcv.time` is TIMESTAMPTZ (`minute.py:1633`), so D1's aware-datetime bound is the right type. `mt data extend` exists (`src/manta_trading/cli/commands/data.py:1287`). `MINUTE_PROVIDER_PUBLICATION_LAG` sits where the new constant is to go (`constants.py:190`). No migration is needed.

### [PASS] Case-sensitivity and the 1d no-probe claim hold

Verified: `symbol_exists` matches `WHERE symbol = %s` (`queries.py:27`), and bars uses it for unknown symbols (`routes/bars.py:304`), so "`aapl` is unknown, as on bars" holds. For D7 (line 175), `CAGG_BASE_GRANULARITY[D1] == D1` (`constants.py:1242`), so bars serves 1d with no freshness probe.

### Run Digest

- Response length: 29446 chars
- Response is newline-free: no
- Tool calls made: 71
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 72
- Tokens — prompt / cached / cache write / completion / reasoning: 3897984 / 3690938 / 206994 / 136738 / not computed
- Duration: 590.0 s
- Cost: $0.60 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 24
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 24
- Finding-shaped matches — surviving validation: 24
