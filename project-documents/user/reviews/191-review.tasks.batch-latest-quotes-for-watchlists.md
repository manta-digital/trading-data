---
docType: review
layer: project
reviewType: tasks
slice: batch-latest-quotes-for-watchlists
conventionsSource: none
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: 17e04dd7fecc0be96f184c46d6af3f6b32e84306
reviewedBlob: a096fc9213b9c0fcc642c150b274daff794bba25
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 69
injected:
  - key: input
    path: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md"
    chars: 25394
    sha256: 26aff9e0713be5e45e3f4110597d054f1b9890b3646a17240df159a8e827c285
    whole: true
  - key: against
    path: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md"
    chars: 23410
    sha256: 1fb152202a9aff6d8cbe9a4b426291796a05bd6cea032e274d635393f42cf69f
    whole: true
filesRead:
  - "src/manta_trading/data/adjustment/k_factor.py"
  - "src/manta_trading/api_server/routes/kalshi_timeseries.py"
  - "src/manta_trading/api_server/app.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/api_server/deps.py"
  - "scripts/check_api_docs.py"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "src/manta_trading/cli/commands/serve.py"
  - "test/integration/test_api_docs_examples.py"
  - "test/load/conftest.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/data/tick/tick_bar_reads.py"
  - "test/unit/api_server/test_health.py"
  - "test/unit/api_server/test_openapi_operations_schema.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
searches:
  - "grep class .*\\(StrEnum\\)|class .*\\(str, Enum\\)|class .*\\(Enum\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep \"equity\"|\"index\"|'equity'|'index' in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def compute_k_factor|class Split|ratio_to|ratio_from|dividends|prev_closes in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/k_factor.py"
  - "grep US_EQUITY_CALENDAR|DAILY_PASS_FIRING_TIMES_UTC|MINUTE_PROVIDER_PUBLICATION_LAG|LATE_BAR_GRACE_PERIOD in /home/manta/source/repos/manta/trading-data/src"
  - "list_files src/manta_trading/{market/latest_quotes.py,api_server/quote_rows.py,api_server/models/quotes.py,api_server/routes/quotes.py,api_server/routes/kalshi_timeseries.py,data/base/session_population.py,data/base/symbol_calendar.py} in /home/manta/source/repos/manta/trading-data"
  - "grep GATEWAY_TIMEOUT_RESPONSE|def timeseries_200|def get_db_pool|run_in_executor|exception_handler|HTTPException|include_router in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep def test_app|db_pool|dependency_overrides|create_app|TestClient\\( in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_bars.py"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT|def test_504_is_declared_on_every_data_route|/api/v1/|def test_gate_passes_on_the_committed_tree in /home/manta/source/repos/manta/trading-data/test/unit/api_server"
  - "grep _client|def test_.*shape|sh\\b|Captured|captured|``` in /home/manta/source/repos/manta/trading-data/test/integration/test_api_docs_examples.py"
  - "list_files {scripts/check_api_docs.py,scripts/dump_openapi.py,scripts/run_tests.py,test/load/conftest.py,test/conftest.py,.github/workflows/ci.yml,test/integration/api_server,test/load,test/integration/test_migration_nyse_session_bounds.py,docs/api/reference.md,docs/api/agents.md} in /home/manta/source/repos/manta/trading-data"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT\\s*[:=]|test_504_is_declared_on_every_data_route|kalshi|\"/api/v1/symbols\"|/api/v1/futures in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_openapi_artifact.py"
  - "grep def test_504_is_declared_on_every_data_route in /home/manta/source/repos/manta/trading-data/test/unit/api_server"
  - "list_files test/integration/api_server/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep endpoint:|from:|params:|errors:|Captured in /home/manta/source/repos/manta/trading-data/scripts/check_api_docs.py"
  - "grep 500|responses=|HTTP_500 in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/bars.py"
  - "grep def artifact_statuses|def artifact_parameters|\"500\"|500 in /home/manta/source/repos/manta/trading-data/scripts/check_api_docs.py"
  - "grep \\b500\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep errors: .*500|<!-- endpoint: /api/v1/symbols|<!-- endpoint: /api/v1/status in /home/manta/source/repos/manta/trading-data/docs/api"
  - "grep def migrated_db|def ephemeral_db|scope=|CREATE DATABASE|DROP DATABASE|MT_TIMESCALE_TEST_URL|yield in /home/manta/source/repos/manta/trading-data/test/conftest.py"
  - "grep MT_RUN_LOAD_TESTS|LAN|def |fixture|MT_TIMESCALE|environ|skip in /home/manta/source/repos/manta/trading-data/test/load/conftest.py"
  - "grep load|MT_RUN_LOAD_TESTS|argparse|add_argument|tier|-- in /home/manta/source/repos/manta/trading-data/scripts/run_tests.py"
  - "grep on:|tags|pytest|run_tests|test in /home/manta/source/repos/manta/trading-data/.github/workflows/ci.yml"
  - "grep idx_trading_sessions_close|CREATE TABLE.*instruments|trading_calendar_id|asset_class in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep route layer|instrument SQL|symbol_exists|instrument in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/queries.py"
  - "grep def populate_trading_sessions|^def |^class  in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/session_population.py"
  - "grep def serve|add_argument\\(\\s*\"--(port|host)\"|\"--port\"|\"--host\" in /home/manta/source/repos/manta/trading-data/src"
  - "grep idx_trading_sessions_close in /home/manta/source/repos/manta/trading-data"
  - "grep create_app\\(|TestClient\\(|lifespan|db_url in /home/manta/source/repos/manta/trading-data/test/load"
  - "grep populate_trading_sessions|session_population in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep CREATE TABLE IF NOT EXISTS instruments|PRIMARY KEY|UNIQUE in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep . in /home/manta/source/repos/manta/trading-data/test/integration/api_server/conftest.py"
  - "grep extend|populate|sessions|repair in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep \"index\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick/tick_bars.py"
  - "list_files test/unit/api_server/test_openapi_error_contract.py in /home/manta/source/repos/manta/trading-data"
  - "grep paths_checked|markers_checked|== 27|== 26|len\\(.*routes|app\\.routes|routes\\)|__all__|getmembers|vars\\(constants|dir\\(constants|route layer|Instrument and gap SQL in /home/manta/source/repos/manta/trading-data/test"
  - "grep len\\(|endpoint|CURL_BLOCK|CAPTURE_DATE|Captured in /home/manta/source/repos/manta/trading-data/test/integration/test_api_docs_examples.py"
  - "grep GATEWAY_TIMEOUT_RESPONSE|Narrow the requested|narrow the|description.*504|504.*description|\"504\"\\]\\[\"description\"\\]|\\[504\\] in /home/manta/source/repos/manta/trading-data/test"
  - "grep \"\"\"|def test_|quotes|symbols in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_query_canceled.py"
  - "grep ^#+ |404|Aggregation or computation|What This Does NOT Include|Why This Exists|adjustment|188 in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-arch.data-serving.md"
  - "grep INSERT INTO instruments|UPDATE instruments|def |symbol_name|ALTER|RENAME in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/index_symbols.py"
  - "grep \"extend\"|def data_extend|name=\"extend\"|command\\(\"extend\"\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep MT_TIMESCALE_DB_URL in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep CREATE TABLE IF NOT EXISTS (trading_sessions|splits|daily_ohlcv)|session_open_utc|session_close_utc\\s|ratio_to\\s|ex_date\\s|session_date\\s in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "list_files {test/integration/test_policy_advances_head.py,test/integration/**/test_policy_advances_head.py,test/kalshi_support/**/__init__.py} in /home/manta/source/repos/manta/trading-data"
  - "grep 180-arch|data-serving\\.md|What This Does NOT|include_router|Revised by slice|architecture/ in /home/manta/source/repos/manta/trading-data/test"
  - "grep QUOTE_LOOKBACK|API_MAX_QUOTE|DAILY_CLOSE_|EXPECTED_SESSION_SEARCH|class AssetClass|class QuoteStatus|class QuoteBasis|QuoteStatus|QuoteBasis|\\bAssetClass\\b|API_MAX_ in /home/manta/source/repos/manta/trading-data/src/manta_trading"
sectionsInDocument: 12
sectionsCovered: 2
sectionsNotCovered:
  - "Task 0: Baseline (effort 1)"
  - "Task 1: Constants and calendar guard tests (effort 2)"
  - "Task 2: Read module `market/latest_quotes.py` (effort 3)"
  - "Task 3: Response models `api_server/models/quotes.py` (effort 1)"
  - "Task 4: Rules `api_server/quote_rows.py` (effort 3)"
  - "Task 5: Route `api_server/routes/quotes.py` (effort 3)"
  - "Task 6: Reference and agent docs (effort 3)"
  - "Task 7: End-to-end integration tests (effort 2)"
  - "Task 8: Load test `test/load/test_191_quotes_nfr.py` (effort 2)"
  - "Task 9: Full validation and architecture amendments (effort 1)"
effort: xhigh
turns: 70
promptTokens: 3054193
cachedTokens: 2876574
cacheWriteTokens: 177569
completionTokens: 125067
durationSeconds: 526.0
costUsd: 0.477237
costBasis: provider
runId: run-20261129-p5-b76726bc
squadronVersion: 0.24.40
findings:
  - id: F001
    severity: concern
    category: verification
    summary: "Task 0 mypy baseline does not match the gate in Task 9"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:75"
  - id: F002
    severity: concern
    category: rule-compliance
    summary: "Load test has no CI task"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:222"
  - id: F003
    severity: concern
    category: operations
    summary: "Task 6 capture can leave a server listening"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:180-183"
  - id: F004
    severity: concern
    category: accuracy
    summary: "Reference names a repair no operator can run"
    location: "src/manta_trading/data/base/session_population.py:49"
  - id: F005
    severity: concern
    category: interface
    summary: "Cross-task interfaces are unnamed"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:110"
  - id: F006
    severity: concern
    category: verification
    summary: "Load-test median has no sample protocol"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:219"
  - id: F007
    severity: note
    category: accuracy
    summary: "Doc-gate `errors:` marker omits 200"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:195"
  - id: F008
    severity: note
    category: sizing
    summary: "Task 3 could fold into Task 4"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:126"
  - id: F009
    severity: note
    category: gap
    summary: "Seeded instruments need `canonical_id`"
    location: "src/manta_trading/market/schema/migrations/minute.py:1138"
  - id: F010
    severity: note
    category: gap
    summary: "Allowance guard names no file or database"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:99"
  - id: F011
    severity: note
    category: verification
    summary: "Capture-date lookahead is 2000 characters"
    location: "test/integration/test_api_docs_examples.py:251"
  - id: F012
    severity: note
    category: accuracy
    summary: "`_client` does not itself use `with`"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:56"
  - id: F013
    severity: pass
    category: accuracy
    summary: "`compute_k_factor` call matches its signature"
    location: "src/manta_trading/data/adjustment/k_factor.py:119"
  - id: F014
    severity: pass
    category: coverage
    summary: "No existing test is broken without being named"
    location: "test/unit/api_server/test_query_canceled.py:198"
  - id: F015
    severity: pass
    category: rule-compliance
    summary: "Trading-sessions delete is within the destructive-SQL rule"
    location: "test/conftest.py:255"
  - id: F016
    severity: pass
    category: accuracy
    summary: "Error bodies match the plan"
    location: "src/manta_trading/api_server/app.py:224"
---

# Review: tasks — slice 191

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 0 mypy baseline does not match the gate in Task 9

L75 narrows mypy to `test/unit/api_server/` and `test/integration/test_api_docs_examples.py`. The Conventions (L54) require one invocation over `src/manta_trading`, `test/kalshi_support` and every touched test file, because narrower runs give false errors. Task 9 (L229) then requires "no more errors than the count recorded in Task 0". Task 1 edits `src/manta_trading/data/universe/rebuild.py` (L90), which the baseline does not cover. The rebuild unit tests (L93) and the new paths (`test/integration/api_server/`, `test/load/test_191_quotes_nfr.py`) are missing too. The two counts measure different scopes. Make L75 the Conventions invocation verbatim and run it before Task 1.

### [CONCERN] Load test has no CI task

Task 8 adds a load test, and L222 defers the CI gate to issue #32. The deferral is explicit and accurate: `.github/workflows/ci.yml:3-5` triggers only on `v*` tags, so no test tier runs in CI. The rule still requires a CI wiring task whenever a load test exists. Add one, even if it can only be a `BLOCKED:` line (CI cannot reach the LAN test cluster described in `test/load/conftest.py:3-8`). Otherwise record the exception. I could not check issue #32 from here.

### [CONCERN] Task 6 capture can leave a server listening

- `$!` is the PID of `uv run`, not necessarily the uvicorn process. `kill $PID` reaches the server only if uv forwards the signal, and the task does not check that. Starting `.venv/bin/mt serve` directly would make `$!` the server (`src/manta_trading/cli/commands/serve.py:9`).
- An `EXIT` trap does not run on SIGKILL, so "for any reason" (L180) overstates it.
- There is no readiness wait between start (L180) and the first curl (L181). A slow start would record spurious capture errors (L184).
- If the `ss -ltn` check at L183 still shows 8101, no step says how to find and stop the process.

The primary lifespan only opens pools (`src/manta_trading/api_server/app.py:124-134`), so the risk is a stray listener, not a data write. Add a readiness poll and a recovery step.

### [CONCERN] Reference names a repair no operator can run

L190 requires the reference to say the repair is `populate_trading_sessions`. The design (L160) calls running it a manual repair. No CLI command wraps it: `src/manta_trading/cli/commands/data.py` has no session-population command. It has `data extend` (L1287), which the design says only writes forward, and the read-only `calendars sessions` view. The doc would name a Python function with no documented way to call it. Either name an entry point, or have the reference say this is a developer step and give the call.

### [CONCERN] Cross-task interfaces are unnamed

Task 2 (L110) says "a frozen dataclass of raw results" and names no class or fields. Task 4 (L139) says "one entry function" and names none. Task 5 (L160) passes "the result" to `quote_rows` without naming a function. Task 4's patch test (L148) and Task 5's route tests depend on these names. Each task should be completable on its own, but a fresh agent doing Task 5 cannot match Task 4 without guessing. Name the dataclass, its fields and the rules entry function once. The design names only `read_latest_quotes`.

### [CONCERN] Load-test median has no sample protocol

L219 requires "the median of repeated 100-symbol requests" under 500 ms, and L221 records it. The task does not give the request count, a warm-up, or whether timing is in-process through `TestClient` or over HTTP. Without a fixed sample, the slice's only latency gate can be met by an arbitrary run. The design (L267) has the same gap; state the protocol in the task.

### [NOTE] Doc-gate `errors:` marker omits 200

Design L282 says the section lists statuses 200, 422 and 504. L195 writes `errors: 422, 504`. The gate checks subsets only (`scripts/check_api_docs.py`, `check_statuses`), so both pass, and the `/api/v1/symbols` marker (`docs/api/reference.md:603`) uses the shorter form. Pick one and say so.

### [NOTE] Task 3 could fold into Task 4

Task 3 is two small models and two tests at effort 1, with no commit marker. Its only commit is Task 4's (L152). Merging them removes a task without changing what is committed. Otherwise the file (10 tasks, effort 2/5) is proportionate to the design's contract.

### [NOTE] Seeded instruments need `canonical_id`

`instruments.canonical_id` is `NOT NULL UNIQUE` (L1140), and `venue` and `asset_class` are `NOT NULL` too. Task 7's "a symbol with two `instruments` rows" (L208) needs two distinct `canonical_id` values. Neither Task 7 (L204) nor Task 8 (L217) says so. Task 1 (L97) points to "the way the rebuild writes them", which is clear. A junior agent will hit an integrity error on Tasks 7 and 8.

### [NOTE] Allowance guard names no file or database

L99-102 require a test "over every NYSE session in the test calendar" but name neither a file nor a fixture, unlike the calendar test (L95). It presumably needs `migrated_db` and a read of `trading_sessions`. Name them.

### [NOTE] Capture-date lookahead is 2000 characters

The capture-date test accepts a `*Captured` line only within 2000 characters after each curl block. Full pretty-printed JSON could exceed that and fail `test_every_curl_block_is_followed_by_a_capture_date`. Keep captured output compact, or place the date line closer to the block.

### [NOTE] `_client` does not itself use `with`

L56 says tests use `with TestClient(create_app(db_url=...)) as client:`, "as `_client` ... does". `_client` (`test/integration/test_api_docs_examples.py:44-46`) returns an unentered `TestClient`. The `with` sits at each call site (e.g. L72). The pattern is right, but the attribution is not.

### [PASS] `compute_k_factor` call matches its signature

The call at L141 works: `splits`, `dividends` and `prev_closes` are keyword-accepted, and `()` and `{}` pass the `is None` check at line 156. The function returns `Decimal`, so the arithmetic in L144 holds. Its non-positive-ratio `ValueError` (line 172) is what the bad-data check at L142 must prevent, and the task orders it correctly.

### [PASS] No existing test is broken without being named

`EXPECTED_ARTIFACT_PATH_COUNT` is 27 at `test_openapi_artifact.py:126` (covered by L165). The 504 path list (lines 201-208) is covered by L172. `test_health.py:142` checks membership only. `test_openapi_operations_schema.py:72-87` pins only credits. No test pins the shared 504 description, so L162 and L173 are safe. `test_api_docs.py` derives `paths_checked` from the artifact. No test pins 180-arch text.

### [PASS] Trading-sessions delete is within the destructive-SQL rule

Task 7's DELETE on `trading_sessions` (L209) runs on `migrated_db`, which is built on the function-scoped `ephemeral_db` (lines 242-269). The fixture creates and drops that database, which the Conventions allow.

### [PASS] Error bodies match the plan

`HTTPException` becomes `{"error": ...}` (224-242), so the 422 bodies at L159 are right. FastAPI's `RequestValidationError` keeps `{"detail": [...]}` (L168 is right). `QueryCanceled` becomes a 504 that reads `app.state.statement_timeout` (244-283), so the unit fixture must set it, and `test_app` does (`test/unit/api_server/test_bars.py:125`). The sanitized 500 is at 329-336.

### Run Digest

- Response length: 16645 chars
- Response is newline-free: no
- Tool calls made: 69
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 70
- Tokens — prompt / cached / cache write / completion / reasoning: 3054193 / 2876574 / 177569 / 125067 / not computed
- Duration: 526.0 s
- Cost: $0.48 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 16
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 16
- Finding-shaped matches — surviving validation: 16

## Resolution

- [CONCERN] Task 0 mypy baseline vs Task 9 gate: changed. Conventions now hold one full mypy path list (src, kalshi_support, api_server unit tests, rebuild unit tests, integration api_server, docs examples, test/load); Task 0 runs it verbatim before Task 1 and the validation task compares against that count.
- [CONCERN] Load test has no CI task: recorded as an exception in the load-test task, not a task: CI runs no test tiers (tag-only publish) and GitHub runners cannot reach the LAN test cluster; scheduled tier runs are existing issue #32.
- [CONCERN] Task 6 capture can leave a server listening: changed. Server starts as `.venv/bin/mt serve` so `$!` is its PID; a 30 s readiness poll on `/api/v1/health` precedes the first capture; the trap is stated as covering normal exit and errors, not SIGKILL; a recovery step finds a leftover listener with `ss -ltnp 'sport = :8101'` and kills it.
- [CONCERN] Reference names a repair no operator can run: changed. The reference now calls it a developer step: regenerate rows with `populate_trading_sessions` (which returns rows; the caller inserts them, as migration 026 does), and `mt data extend` cannot repair it.
- [CONCERN] Cross-task interfaces are unnamed: changed. Task 2 names `RawBar`, `SymbolRead` and `LatestQuotesRead` with fields; the rules entry is `build_quotes(read, realtime) -> list[Quote]`; the route calls it by name.
- [CONCERN] Load-test median has no sample protocol: changed. One discarded warm-up, then 10 sequential timed 100-symbol requests, in-process via `lifespan_context` + `httpx.ASGITransport` as `test_187_api_nfr.py` does, `time.perf_counter`, `statistics.median`.
- [NOTE] Doc-gate `errors:` marker omits 200: changed to `errors: 200, 422, 504`, as the design lists.
- [NOTE] Task 3 could fold into Task 4: changed. Models and rules are one task; later tasks renumbered (now 0–8).
- [NOTE] Seeded instruments need `canonical_id`: changed. Conventions state `canonical_id` (unique), `venue` and `asset_class` are required and every seeded row, including two sharing a symbol, gets its own `canonical_id`.
- [NOTE] Allowance guard names no file or database: changed. Both calendar tests live in `test/integration/api_server/test_quotes_calendar.py` on `migrated_db`, reading NYSE `trading_sessions`.
- [NOTE] Capture-date lookahead is 2000 characters: changed. The doc task requires the `*Captured` line within 2000 characters and compact captured output.
- [NOTE] `_client` does not itself use `with`: changed. The attribution now points at `_client`'s call sites (`with _client(migrated_db) as client:`).
- [PASS] `compute_k_factor` call matches its signature: no change needed.
- [PASS] No existing test is broken without being named: no change needed.
- [PASS] Trading-sessions delete is within the destructive-SQL rule: no change needed.
- [PASS] Error bodies match the plan: no change needed.
