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
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: 18801dbf8cfaa79b62f30efceb8bb4997a764b4b
reviewedBlob: 49444c8daec0165eb6d8598e9b32aa03174f71a0
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 77
injected:
  - key: input
    path: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md"
    chars: 18926
    sha256: a03ab78c572ded9c77d0be905a80ee38680dec0e95be0c494bddfdb2ad209176
    whole: true
  - key: against
    path: "project-documents/user/architecture/180-arch.data-serving.md"
    chars: 25398
    sha256: cf9495c3386b45a8d781cde3e2c2a685303ac905c8c0ecd4e6b59ce806dc0b53
    whole: true
filesRead:
  - "project-documents/user/architecture/180-slices.data-serving-api.md"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/market/schema/migrations/daily.py"
  - "src/manta_trading/data/adjustment/k_factor.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/api_server/latest_bars.py"
  - "src/manta_trading/api_server/queries.py"
  - "src/manta_trading/api_server/app.py"
  - "src/manta_trading/data/adjustment/_adjusted.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/api_server/serialization.py"
  - "test/unit/api_server/test_query_canceled.py"
  - "src/manta_trading/data/maintenance/auto_extend.py"
  - "scripts/run_tests.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "scripts/check_api_docs.py"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "src/manta_trading/data/universe/eodhd_classification.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/cli/commands/data.py"
searches:
  - "grep 191|quote|watchlist in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "list_files src/manta_trading/{market,api_server}/**/*.py in /home/manta/source/repos/manta/trading-data"
  - "list_files {test/load/**/*.py,scripts/check_api_docs.py,scripts/dump_openapi.py,scripts/run_tests.py,src/manta_trading/constants.py,src/manta_trading/data/adjustment/k_factor.py,src/manta_trading/data/base/symbol_calendar.py,src/manta_trading/data/maintenance/auto_extend.py,src/manta_trading/data/universe/rebu\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep CREATE TABLE.*(daily_ohlcv|splits|trading_sessions|instruments)|idx_trading_sessions_close|CREATE .*VIEW data_status|DROP COLUMN.*adj_close|ALTER TABLE.*(instruments|splits|daily_ohlcv|trading_sessions) in /home/manta/source/repos/manta/trading-data"
  - "grep AssetClass|US_EQUITY_CALENDAR|LATE_BAR_GRACE_PERIOD|DAILY_PASS_FIRING_TIMES_UTC|class QuoteStatus|class QuoteBasis|API_MAX_|QUOTE_|DAILY_CLOSE|EXPECTED_SESSION|MAX_SYMBOLS|class Granularity|timedelta in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep asset_class|'equity'|'index'|\"equity\"|\"index\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/rebuild.py"
  - "grep AssetClass|US_EQUITY_CALENDAR|LATE_BAR_GRACE|DAILY_PASS_FIRING|QuoteStatus|QuoteBasis|API_MAX_QUOTE|QUOTE_LOOKBACK|DAILY_CLOSE_PUBLICATION|EXPECTED_SESSION_SEARCH|class Granularity|API_MAX_BARS|CAGG_FRESHNESS in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep DAILY_PASS_FIRING_TIMES_UTC|LATE_BAR_GRACE_PERIOD|US_EQUITY_CALENDAR_ID|US_EQUITY_CALENDAR_IDS in /home/manta/source/repos/manta/trading-data"
  - "grep US_EQUITY_CALENDAR_IDS|DAILY_CYCLE_START_OFFSET\\b.*=|AssetClass|def timeseries_200|QueryCanceled|GATEWAY_TIMEOUT|class ErrorResponse|def create_app|ConnectionPool\\(|statement_timeout in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep import-linter|importlinter|\\[tool\\.importlinter|forbidden|layers?\\b|must not import in /home/manta/source/repos/manta/trading-data"
  - "grep prints rule|PRINTS|def _prints|prints_rule|volume\\s*>\\s*0|adjusted\\s*:\\s*bool|def get_daily_data|def adjusted\\(|def get_minute_data in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep US_EQUITY_CALENDAR_IDS in /home/manta/source/repos/manta/trading-data"
  - "grep read_latest\\b|latest_bars|\\blimit\\b.*Query|def get_bars|limit: int in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep from manta_trading\\.data|import manta_trading\\.data in /home/manta/source/repos/manta/trading-data/src/manta_trading/market"
  - "grep FROM instruments|JOIN instruments|from manta_trading\\.api_server|import manta_trading\\.api_server in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^def |^async def  in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/deps.py"
  - "grep 504|GATEWAY|test_504_is_declared|path_list|DATA_ROUTES|/api/v1/ in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_query_canceled.py"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT|from:|Captured|def _resolve|def main|argparse|typer in /home/manta/source/repos/manta/trading-data"
  - "grep def maybe_extend_trading_sessions|maybe_extend_trading_sessions\\(|\"extend\"|def extend\\b|@.*command\\(\\s*\"extend\"|name=\"extend\" in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def test_|^class Test in /home/manta/source/repos/manta/trading-data/test/integration/test_cutover_174_calendar.py"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT|ARTIFACT_PATH|openapi\\.json in /home/manta/source/repos/manta/trading-data"
  - "grep def test_|^[A-Z_]+ *(:|=)|CAPTURE|curl|def _ in /home/manta/source/repos/manta/trading-data/test/integration/test_api_docs_examples.py"
  - "grep DAILY_PASS_FIRING_TIMES_UTC|OnCalendar|mt-daily-pass in /home/manta/source/repos/manta/trading-data/test"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT in /home/manta/source/repos/manta/trading-data"
  - "grep ^    \"/api/ in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep MT_RUN_LOAD_TESTS|create_app\\(|dedicated|917 in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/user/slices/917*.md in /home/manta/source/repos/manta/trading-data"
  - "grep NASDAQ in /home/manta/source/repos/manta/trading-data/test"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT\\s*=|def test_|assert .*(sessions|identical|equal) in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_openapi_artifact.py"
  - "grep NASDAQ|NYSE|identical|same|sessions_for|session_close_utc in /home/manta/source/repos/manta/trading-data/test/integration/test_cutover_174_calendar.py"
  - "grep def test_.*(nasdaq|identical|equal|same|calendar_identity|nyse) in /home/manta/source/repos/manta/trading-data/test"
  - "grep PUBLICATION|PROVIDER_LAG|publication_lag|INSERT INTO daily_ohlcv|INTO daily_ohlcv|daily_ohlcv\\s*\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep auto_result|maybe_extend_trading_sessions|mt data extend|notice in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep DAILY_CYCLE_START_OFFSET\\s*[:=]|DAILY_CYCLE_START_OFFSET:|publish|fetch_daily_ohlcv\\(|previous session|trailing in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep exception_handler\\(|async def _.*exc|sanitized|\"An internal|internal server error|status_code=500|HTTP_500 in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/app.py"
  - "grep <!-- *(endpoint|param|status|path|route)|marker|ENDPOINT|PARAM_|STATUS_ in /home/manta/source/repos/manta/trading-data/scripts/check_api_docs.py"
  - "grep class PoolTimeout|class PoolError in /home/manta/source/repos/manta/trading-data"
  - "grep \\\"limit\\\"|limit: |Query\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/bars.py"
  - "list_files .venv/lib/*/site-packages/psycopg_pool/pool.py in /home/manta/source/repos/manta/trading-data"
  - "grep timeout: float = |class PoolTimeout|class PoolError in /home/manta/source/repos/manta/trading-data/.venv/lib/python3.12/site-packages/psycopg_pool"
  - "grep <!-- endpoint: /api/v1/(bars|symbols)|<!-- endpoint: /api/v1/status in /home/manta/source/repos/manta/trading-data/docs/api"
  - "grep class EodhdType|trading_calendar_id|asset_class|EodhdType\\.\\w+ *[:=]|\"Fund\"|\"ETF\"|\"Common Stock\"|\"Mutual Fund\"|\"Preferred in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
  - "grep \"--version\"|def version|upgrade_production in /home/manta/source/repos/manta/trading-data"
  - "grep \"--version\"|version_option|def _version|callback in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep mt-serve|restart|systemctl in /home/manta/source/repos/manta/trading-data/scripts/upgrade_production.py"
  - "grep DEFAULT_TIMEOUT|timeout: |timeout= in /home/manta/source/repos/manta/trading-data/.venv/lib/python3.12/site-packages/psycopg_pool/pool.py"
  - "grep is_stale|freshness|probe|cagg_freshness in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/bars.py"
  - "grep is_stale in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/responses.py"
  - "grep tzinfo=UTC|time\\.min|datetime\\.combine|fromisoformat\\(.*date|bar\\[\\\"date\\\"\\]|\\\"date\\\"\\] in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep \"NYSE\"|\"NASDAQ\"|\"[A-Z]{2,6}\"\\s*\\)|_MAP|: \\(\"[A-Z]+\", \"[A-Z]+\"\\)|calendar in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/venue_mapping.py"
  - "grep def serve\\(|\"--host\"|default=\"0\\.0\\.0\\.0\"|MT_TIMESCALE_DB_URL in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep command\\(\\s*\"serve\"|def serve|host: str|uvicorn\\.run in /home/manta/source/repos/manta/trading-data/src/manta_trading"
sectionsInDocument: 22
sectionsCovered: 13
sectionsNotCovered:
  - "D1 \u2014 Bars and known symbols in one statement"
  - "D2 \u2014 The close is the traded price; the previous close is split-adjusted only"
  - "D3 \u2014 Status and basis"
  - "D4 \u2014 Each row names both sessions"
  - "D5 \u2014 Symbols"
  - "D6 \u2014 Response declarations"
  - "D7 \u2014 No freshness probe"
  - "D8 \u2014 Expected session date"
  - "D9 \u2014 Failure modes"
effort: xhigh
turns: 78
promptTokens: 4138465
cachedTokens: 3914211
cacheWriteTokens: 224198
completionTokens: 145819
durationSeconds: 627.5
costUsd: 0.65014
costBasis: provider
squadronVersion: 0.24.40
findings:
  - id: F001
    severity: concern
    category: boundary
    summary: "Presentation logic placed in the data layer by misreading the Thin Wrapper rule; amendment wider than needed"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:46-55"
  - id: F002
    severity: concern
    category: consistency
    summary: "An undefined third price basis, and incomplete architecture amendments"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:211-219"
  - id: F003
    severity: concern
    category: duplication
    summary: "Existing \"latest N bars\" read not acknowledged"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:54-55"
  - id: F004
    severity: concern
    category: consistency
    summary: "Instrument SQL placed against a documented convention, leaving two \"known\" rules"
    location: "src/manta_trading/api_server/queries.py:1-6"
  - id: F005
    severity: concern
    category: error-handling
    summary: "The 504 body advice does not fit quotes, and the declaration breaks the shared-constant rule"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:132-134"
  - id: F006
    severity: concern
    category: operability
    summary: "Null `expected_session_date` cause and remedy are wrong, and no repair is named"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:153"
  - id: F007
    severity: concern
    category: under-specification
    summary: "The 9-hour allowance has no cited evidence, and its guard catches only one direction"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:157"
  - id: F008
    severity: concern
    category: correctness
    summary: "Early-close sentence contradicts the flip table"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:168"
  - id: F009
    severity: concern
    category: under-specification
    summary: "Quanta for `change` and `change_pct` are not stated"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:105"
  - id: F010
    severity: concern
    category: proportionality
    summary: "`Split.price_multiplier` and a `k_factor.py` edit duplicate `compute_k_factor`"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:53"
  - id: F011
    severity: concern
    category: nfr
    summary: "Two latency targets, a sequential load test, and no request-level bound"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:251-255"
  - id: F012
    severity: note
    category: testing
    summary: "The calendar-identity test guards fixtures, not production"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:155"
  - id: F013
    severity: concern
    category: proportionality
    summary: "Proportionality: several parts can be cut without losing plan scope"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md"
  - id: F014
    severity: concern
    category: operability
    summary: "Capture step names neither its production URL nor its bind address"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:269"
  - id: F015
    severity: note
    category: documentation
    summary: "Doc-gate mechanics are not named"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:259-269"
  - id: F016
    severity: pass
    category: verification
    summary: "Schema, existing-code and test-pin claims match the code"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md#dependencies"
---

# Review: slice — slice 191

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Presentation logic placed in the data layer by misreading the Thin Wrapper rule; amendment wider than needed

Line 55 justifies `market/` by 180-arch's "new query capability … added to the data access layer first" (`project-documents/user/architecture/180-arch.data-serving.md:43`). That rule concerns SQL capability. The slice applies it to status precedence, `basis`, and Decimal change arithmetic in `quote_rows.py` (line 49), which is presentation logic. The read also takes the request's `realtime` flag (line 48), though `realtime` changes only the status (lines 117–118), not any SQL. To make this legal, the slice amends 180-arch's "Aggregation or computation" exclusion (`180-arch.data-serving.md:356`; amendment at lines 217–219) with a category: "quote change arithmetic … and the expected session date." That is broader than what the database forces, which is split adjustment of the previous close. 180-arch already covers that as "adjustment on read" (Why This Exists, lines 27–32). Fix: keep `realtime`, status and basis in the route or a pure module the route calls. Keep the read to rows and sessions. Scope the amendment to the split-adjusted previous close, and name change arithmetic if it stays.

### [CONCERN] An undefined third price basis, and incomplete architecture amendments

180-arch defines two price bases. `/bars` `adjusted=true` (the default) applies the full k-factor, dividends included (`src/manta_trading/data/adjustment/_adjusted.py:24-70`; `k_factor.py:179-196`). `adjusted=false` is raw. Quotes adds a split-only previous close (D2, lines 92–109). A dividend payer's `previous_close` therefore differs from the `/bars` default, and `basis: "daily_close"` (line 120) doesn't say so. The amendments record the computation exception but not this basis. They also omit the 180-arch endpoint map. Slice 188 added its own "Added by slice 188" map (`180-arch.data-serving.md:203-209`), which is the precedent to follow. Nothing in Included (lines 27–35) or Success Criteria (221–270) checks that the amendments land, although the slice says they are "made in this slice." Fix: name the basis in the amendment and in the response docs, add the endpoint entry, and add a success criterion.

### [CONCERN] Existing "latest N bars" read not acknowledged

`src/manta_trading/api_server/latest_bars.py:94` (`read_latest`) already returns the N most recent bars through the existing readers, with adjustment. It is built on `fetch_symbol_coverage` and `fetch_symbol_head` (`queries.py:241-304`). `/bars` exposes it as `limit` (`routes/bars.py:157`). D1 writes a second latest-bar read and never mentions the first. A single batched statement may still be right for 100 symbols, since `read_latest` issues one fetch per symbol. The slice must say so, and must say why `limit=2` on `/bars` cannot serve the previous-close need. Fix: add an Architecture paragraph recording the reuse decision.

### [CONCERN] Instrument SQL placed against a documented convention, leaving two "known" rules

The module docstring says "Instrument and gap SQL lives in the route layer by convention (slices 183/184)… The OHLCV DB classes are not the place for it — instruments is not their table." The slice (line 55) calls this an "older local convention" and puts `known` in `market/latest_quotes.py`, without updating the docstring. Two rules now answer "is this symbol known." `symbol_exists` (`queries.py:32-42`) has no asset-class filter, so `/bars` answers 200 for any `instruments` row, index rows included. Quotes answers `unknown_symbol` (D3, line 115) for the same rows. The reference should state this difference, and the docstring should change in this slice.

### [CONCERN] The 504 body advice does not fit quotes, and the declaration breaks the shared-constant rule

The `QueryCanceled` handler always returns "narrow the requested range or use a coarser granularity" (`src/manta_trading/api_server/app.py:275-283`). Line 134 keeps that body for quotes and relies on the docs to say the advice doesn't apply. Clients read the error body, not the docs. Separately, `GATEWAY_TIMEOUT_RESPONSE` is "defined once — a per-route literal would drift" (`src/manta_trading/api_server/models/responses.py:347-358`), while line 134 adds a per-route description. Fix: raise a route-specific exception from the quotes read, or have the route translate it, so its body is correct. Reuse the shared 504 declaration, or document why it differs. This changes the wire body for quotes only, not `/bars`.

### [CONCERN] Null `expected_session_date` cause and remedy are wrong, and no repair is named

Line 153 says null "only happens when the calendar stopped being extended," and sends the operator to `mt data extend`. The window is 14 days in the past (line 148). Extension only writes forward. `maybe_extend_trading_sessions` starts at `MAX(session_date)+1` (`src/manta_trading/data/maintenance/auto_extend.py:100-104`), and `mt data extend` documents the same (`src/manta_trading/cli/commands/data.py:1307-1313`). Stopped extension does not delete past sessions, so it cannot empty the window. A null means past rows for the calendar are missing, and `mt data extend` cannot write them. The state has no repair the design names. Name the real cause, and the writer that repairs past rows (`populate_trading_sessions` in `src/manta_trading/data/base/session_population.py`, which migration 026 uses). Otherwise state that the operator needs a manual repair.

### [CONCERN] The 9-hour allowance has no cited evidence, and its guard catches only one direction

Line 157 says the allowance "docstring carries the production evidence." No such docstring exists, and the repo's nearest evidence points the other way. `MINUTE_PROVIDER_PUBLICATION_LAG` (`src/manta_trading/constants.py:190-204`) records passes at 01:21 and 04:05–05:35 UTC that returned no previous day, a full day only at 11:27 UTC, and sets a 16-hour window. That evidence is for minute bars. The 00:35 daily store that D8 depends on needs its own evidence. The daily cycle's 30-minute wait after midnight (`constants.py:449-461`) is a stated assumption, not a measurement. The guard checks only that the allowance isn't too short. Any longer value passes, and it keeps a stale watchlist reading current for longer. Fix: cite daily-bar evidence, reconcile with the 16-hour minute constant, and add an upper bound or state the trade-off.

### [CONCERN] Early-close sentence contradicts the flip table

Line 168 says rows "may read 'behind' for a short while before the 00:35 pass has stored them" on early-close nights. The table at lines 163–166 puts every flip at 02:00–06:00 UTC. The 00:35 pass always comes before the flip, so expected session and stored rows agree unless the pass fails or runs past the flip. Rewrite the sentence as a failure-case statement, or remove it.

### [CONCERN] Quanta for `change` and `change_pct` are not stated

Line 105 quantizes the adjusted previous close to `0.0001`, then "quantizes" `change` and `change_pct` with no quantum given. The example (lines 191–192) fits 0.0001 once trailing zeros drop in the float conversion, but the doc doesn't say that. Criterion line 237 ("Decimal rounding with a 3-for-1 split") can't be pinned without the quanta and the rounding mode. State the quantum and mode for each field.

### [CONCERN] `Split.price_multiplier` and a `k_factor.py` edit duplicate `compute_k_factor`

Line 53 adds a property to a shared module, and line 241 adds a test pinning it to `compute_k_factor`. `compute_k_factor` already produces the product. Called with the window's splits, `dividends=()`, `prev_closes={}` and `target_date=previous_session_date`, it multiplies `ratio_from / ratio_to` for each split with `ex_date > target_date` (`src/manta_trading/data/adjustment/k_factor.py:165-177`). The caller already applies the upper bound and rejects non-positive ratios. `compute_k_factor` raises `ValueError` for the same case. That keeps one formula, leaves `k_factor.py` unchanged, and removes the pin test.

### [CONCERN] Two latency targets, a sequential load test, and no request-level bound

Line 255 gates the median under 500 ms on the dedicated test machine. Line 286 gates one production request under one second. The 180 plan says "well under a second" (`project-documents/user/architecture/180-slices.data-serving-api.md:46`). These are three statements of one target, with different statistics and environments. The load test repeats requests one at a time (251–255), so the 30-second pool checkout wait the design accepts (line 175) is never exercised under concurrency. The design also states no worst-case request time, though `180-arch.data-serving.md:323` says `statement_timeout` bounds a statement, not a request. Fix: state one target with its statistic and environment. Then either add a concurrent case or record the checkout wait as an unguarded failure mode.

### [NOTE] The calendar-identity test guards fixtures, not production

The test runs against the seeded test cluster (lines 244–249), so "the single-calendar read is right exactly while that test passes" is a claim about fixtures. The invariant holds structurally for rows the code writes. The venue map emits only NYSE and NASDAQ (`src/manta_trading/data/universe/venue_mapping.py:18-34`), and the rebuild assigns NYSE to new rows (`src/manta_trading/data/universe/rebuild.py:199-206`). Say the test guards future writes, and drop "exactly."

### [CONCERN] Proportionality: several parts can be cut without losing plan scope

Plan entry 191 (`180-slices.data-serving-api.md:46`) asks for the route, the rows, the status, `realtime`, `expected_session_date`, the 100-symbol cap, and the latency bound. Lighter options meet all of those.
- (a) The `Split.price_multiplier` property and its pin test (lines 53, 241). See the finding above.
- (b) The `AssetClass` switch in `data/universe/rebuild.py` (line 52) edits a write path the plan never mentions. Keep the read on a module constant with a drift test, or defer the rebuild change.
- (c) The four-row flip table (lines 159–166) restates arithmetic from two constants. One sentence, "close plus 9 hours," carries the rule.
- (d) D7 (lines 136–138) explains an absence that the reference and D8 already cover. Fold it into one sentence.
- (e) The 422 rules appear in Data Flow step 1 (line 59), D5 (line 128) and the API Contract table (lines 206–207). Keep one.
- (f) Before adding the calendar-identity integration test (lines 155, 248), check `test/integration/test_migration_nyse_session_bounds.py`, which already loops over `US_EQUITY_CALENDAR_IDS`, for overlap.

### [CONCERN] Capture step names neither its production URL nor its bind address

The captures come from `uv run mt serve --port 8101` "against production." The step names no source for the production URL. `scripts/run_tests.py` strips `MT_TIMESCALE_DB_URL` from the test tiers (lines 38–59), so the checkout's `.env` must hold it by hand. `mt serve` also binds `0.0.0.0` by default (`src/manta_trading/cli/commands/serve.py:10`), and the app allows CORS `*` (`src/manta_trading/api_server/app.py:203-208`). As written, the step either captures from the wrong database or serves production on every interface. Name where the URL comes from, and pass `--host 127.0.0.1`.

### [NOTE] Doc-gate mechanics are not named

`check_api_docs.py --check` requires a `<!-- endpoint: /api/v1/quotes -->` section for every artifact path (`scripts/check_api_docs.py:410-426`). That section must list every declared parameter and every documented status (`:440-498`), and statuses are subset-checked against the artifact. The docs criterion names prose only. Name the marker and its params (`symbols`, `realtime`). Note that 500 cannot appear in a marker, because no route declares it.

### [PASS] Schema, existing-code and test-pin claims match the code

Verified as described. `daily_ohlcv.close` is `NUMERIC(12,4)`, so psycopg returns `Decimal` (`src/manta_trading/market/schema/migrations/minute.py:1632-1647`). `splits` ratios are `NUMERIC(20,8)` (`:1751-1759`). `instruments.symbol` is not unique (`:1138-1153`). `trading_sessions` has PK `(calendar_id, session_date)` and index `(calendar_id, session_close_utc)` (`:1691-1701`). `adj_close` was dropped (`:1780-1786`). `adjusted()` applies dividends, and `/bars` `1d` issues no probe. `deps.get_db_pool` exists (`src/manta_trading/api_server/deps.py:33`). The HTTPException handler emits `{"error": ...}` (`app.py:224-242`). The vendored pool's default checkout timeout is 30 s (`.venv/lib/python3.12/site-packages/psycopg_pool/pool.py:57`). `EXPECTED_ARTIFACT_PATH_COUNT = 27` and the committed artifact has 27 paths (`test/unit/api_server/test_openapi_artifact.py:126`). `test_504_is_declared_on_every_data_route` uses an explicit list (`test/unit/api_server/test_query_canceled.py:198-208`). The `run_tests.py load -- <file>` form works, and `mt --version` and the `mt-serve` restart exist. The route writes nothing, so it leaves no partial state to continue or undo.

### Run Digest

- Response length: 25302 chars
- Response is newline-free: no
- Tool calls made: 77
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 78
- Tokens — prompt / cached / cache write / completion / reasoning: 4138465 / 3914211 / 224198 / 145819 / not computed
- Duration: 627.5 s
- Cost: $0.65 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 16
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 16
- Finding-shaped matches — surviving validation: 16
