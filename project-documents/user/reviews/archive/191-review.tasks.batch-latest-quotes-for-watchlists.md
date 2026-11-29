---
docType: review
layer: project
reviewType: tasks
slice: batch-latest-quotes-for-watchlists
conventionsSource: none
projectRules: [general.md]
project: trading-data
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: a54f393bc53391b376cb254faed1f78eb968cc31
reviewedBlob: abfeeb8361595d1103357b3fa3b52108a8131a92
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 62
injected:
  - key: input
    path: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md"
    chars: 24316
    sha256: 4335cb97b3a8281ddf4e4ab4ad226b629eb9888f548d80ee82cadcbd968305d4
    whole: true
  - key: against
    path: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md"
    chars: 23410
    sha256: 1fb152202a9aff6d8cbe9a4b426291796a05bd6cea032e274d635393f42cf69f
    whole: true
filesRead:
  - "src/manta_trading/constants.py"
  - "src/manta_trading/data/adjustment/k_factor.py"
  - "src/manta_trading/api_server/app.py"
  - "test/conftest.py"
  - "src/manta_trading/api_server/routes/kalshi_timeseries.py"
  - "scripts/check_api_docs.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "test/unit/api_server/test_query_canceled.py"
  - "test/unit/api_server/test_status.py"
  - "test/unit/api_server/test_health.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/market/schema/migrations/index_symbols.py"
  - "src/manta_trading/cli/commands/serve.py"
  - "project-documents/user/architecture/180-arch.data-serving.md"
  - "src/manta_trading/api_server/deps.py"
  - "test/integration/test_api_docs_examples.py"
  - "scripts/run_tests.py"
  - "src/manta_trading/data/tick/tick_bar_reads.py"
  - "src/manta_trading/data/tick/tick_bars.py"
searches:
  - "list_files src/**/constants.py in ."
  - "list_files src/**/k_factor.py in ."
  - "list_files src/**/nyse_calendar_history.py in ."
  - "list_files src/**/universe/rebuild.py in ."
  - "list_files src/**/api_server/**/*.py in ."
  - "list_files test/**/conftest.py in ."
  - "grep DAILY_PASS_FIRING_TIMES_UTC|MINUTE_PROVIDER_PUBLICATION_LAG|LATE_BAR_GRACE_PERIOD|US_EQUITY_CALENDAR_ID|US_EQUITY_CALENDAR_IDS|class AssetClass|class QuoteStatus|class QuoteBasis|API_MAX_QUOTE|QUOTE_LOOKBACK|EXPECTED_SESSION_SEARCH|DAILY_CLOSE_PUBLICATION in /home/manta/source/repos/manta/trading-data"
  - "grep \\((StrEnum|IntFlag|Enum)\\)|^class |EXPECTED_ARTIFACT_PATH_COUNT|def test_504_is_declared_on_every_data_route|def migrated_db|def ephemeral_db|def get_db_pool|GATEWAY_TIMEOUT_RESPONSE\\s*=|def timeseries_200|asset_class in /home/manta/source/repos/manta/trading-data"
  - "grep \"equity\"|'equity'|\"index\"|'index'|asset_class in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep GATEWAY_TIMEOUT|504 in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep route layer|instrument SQL|symbol_exists|Thin Wrapper in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/queries.py"
  - "grep ^def |^async def |MIGRATIONS|apply_migrations|schema|MT_RUN_LOAD|LAN|dedicated|ephemeral_db|statement_timeout|@pytest.fixture in /home/manta/source/repos/manta/trading-data/test/load/conftest.py"
  - "grep endpoint|params|errors|from:|Captured|from_marker|re\\.compile|def _parse|sh\\b in /home/manta/source/repos/manta/trading-data/scripts/check_api_docs.py"
  - "grep Captured|```sh|```bash|shape\\(|def test_.*shape|startswith\\(\"curl|re\\.compile in /home/manta/source/repos/manta/trading-data/test/integration/test_api_docs_examples.py"
  - "list_files test/load/**/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep GATEWAY_TIMEOUT|504|Narrow the requested|description\"\\]|\\[\"description\"\\]|app\\.routes|openapi\\(\\)|get_routes|\\.routes\\b in /home/manta/source/repos/manta/trading-data/test"
  - "grep ^#+ |Kalshi \\(188\\)|Revised by slice|A third basis|Aggregation or computation|Error Handling|What This Does NOT Include|Why This Exists|adjustment in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-arch.data-serving.md"
  - "grep GATEWAY_TIMEOUT|504|description|app\\.routes|\\.routes\\b|openapi in /home/manta/source/repos/manta/trading-data/test/unit/api_server"
  - "grep test_gate_passes_on_the_committed_tree|markers_checked|statuses_checked|params_checked|== \\d+|EXPECTED_|committed_tree in /home/manta/source/repos/manta/trading-data/test"
  - "grep US_EQUITY_CALENDAR_IDS|def populate_trading_sessions|idx_trading_sessions_close|UNIQUE|trading_calendar_id|class AssetClass|API_MAX_QUOTE|QUOTE_LOOKBACK|EXPECTED_SESSION_SEARCH in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files {src/**/latest_quotes.py,src/**/quote_rows.py,src/**/quotes.py,src/**/routes/quotes.py,docs/api/*.md,docs/api/*.json,test/integration/test_migration_nyse_session_bounds.py,scripts/run_tests.py,scripts/dump_openapi.py,.github/workflows/*.yml,test/integration/api_server/*.py} in /home/manta/source/repos/manta/trading-data"
  - "grep @app\\.command|def serve|--port|--host|\"serve\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep on:|push:|pull_request|run:|pytest|tier|uv run|tags in /home/manta/source/repos/manta/trading-data/.github/workflows/ci.yml"
  - "grep test_gate_passes_on_the_committed_tree in /home/manta/source/repos/manta/trading-data/test/unit/api_server"
  - "grep endpoint:|from:  in /home/manta/source/repos/manta/trading-data/docs/api"
  - "grep add_argument|typer\\.Option|def serve|host|port in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/serve.py"
  - "grep INDX|EODHD_INDEX_EXCHANGE|INSERT INTO instruments|INSERT INTO trading_calendars|INSERT INTO trading_sessions in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep CREATE TABLE IF NOT EXISTS (daily_ohlcv|splits|trading_sessions)\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep dependency_overrides|statement_timeout|TestClient\\(|def test_app|get_db_pool|raise_server_exceptions|with TestClient in /home/manta/source/repos/manta/trading-data/test/unit/api_server"
  - "grep AssetClass|QuoteStatus|QuoteBasis|QuotesResponse|\\bQuote\\b in /home/manta/source/repos/manta/trading-data"
  - "grep load|MT_RUN_LOAD_TESTS|\"--\"|argv in /home/manta/source/repos/manta/trading-data/scripts/run_tests.py"
  - "grep inspect\\.getmembers|vars\\(constants|dir\\(constants|from manta_trading import constants|import manta_trading\\.constants|route layer|Thin Wrapper|instrument SQL|StrEnum in /home/manta/source/repos/manta/trading-data/test"
  - "grep \\[tool\\.mypy\\]|files\\s*=|mypy_path|tick_support|kalshi_support|testpaths|pythonpath in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "grep \"068_|\"026_trading|TRADING_SESSIONS_EXTENSION_YEARS|populate_trading_sessions\\(|end_year|extension_years in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "list_files {tick_support,kalshi_support}/__init__.py in /home/manta/source/repos/manta/trading-data"
  - "list_files **/{kalshi_support,tick_support}/**/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep INTO\\s+instruments|def _seed\\w*instrument|INDX.*VALUES|index instruments in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "list_files project-documents/user/architecture/180-slices.data-serving-api.md in /home/manta/source/repos/manta/trading-data"
  - "grep ^\\[project\\.scripts\\]|^mt\\s*= in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "list_files .venv/bin/mt in /home/manta/source/repos/manta/trading-data"
  - "grep API_MAX_QUOTE|QUOTE_LOOKBACK|EXPECTED_SESSION_SEARCH|DAILY_CLOSE_PUBLICATION|class AssetClass|class QuoteStatus|class QuoteBasis|class QuotesResponse|latest_quotes|quote_rows in /home/manta/source/repos/manta/trading-data/src"
  - "grep API_MAX_QUOTE|QUOTE_LOOKBACK|EXPECTED_SESSION_SEARCH|DAILY_CLOSE_PUBLICATION|class AssetClass|class QuoteStatus|class QuoteBasis|latest_quotes|quote_rows|191 in /home/manta/source/repos/manta/trading-data/test"
sectionsInDocument: 14
sectionsCovered: 14
effort: xhigh
turns: 63
promptTokens: 3443666
cachedTokens: 3224035
cacheWriteTokens: 219585
completionTokens: 128644
durationSeconds: 539.3
costUsd: 0.590286
costBasis: provider
runId: run-20261129-p5-b76726bc
squadronVersion: 0.24.40
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "Task 8's index-symbol case relies on a row the migrated database does not have"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:209"
  - id: F002
    severity: concern
    category: test-setup
    summary: "Route, integration and load tests don't say how to build a working app"
    location: "src/manta_trading/api_server/deps.py:42"
  - id: F003
    severity: concern
    category: process
    summary: "The load test has no CI gate"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:225"
  - id: F004
    severity: concern
    category: scope
    summary: "The 200 ms contingency is not in the design and has no defined action"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:126"
  - id: F005
    severity: concern
    category: ops
    summary: "The server kill step and the failure path can leave a production-connected server running"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:184-187"
  - id: F006
    severity: concern
    category: correctness
    summary: "Step 1 says \"export,\" the Conventions say \"assign\""
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:183"
  - id: F007
    severity: concern
    category: tooling
    summary: "The mypy invocation names a path that does not exist"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:54"
  - id: F008
    severity: note
    category: docs
    summary: "Task 7 doesn't list which requests to capture"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:182"
  - id: F009
    severity: note
    category: test-setup
    summary: "\"As test/load/conftest.py does\" points to a private helper"
    location: "test/load/conftest.py:115"
  - id: F010
    severity: note
    category: process
    summary: "No step creates the slice branch"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:50"
  - id: F011
    severity: note
    category: proportionality
    summary: "Task 2 and Task 10 can fold into their neighbours"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:94"
  - id: F012
    severity: note
    category: docs
    summary: "The design says three 180-arch amendments but lists four"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:291"
  - id: F013
    severity: pass
    category: coverage
    summary: "Every success criterion has a task, and tests follow implementation"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:110"
  - id: F014
    severity: pass
    category: verification
    summary: "The code the plan names matches the repo"
    location: "src/manta_trading/data/adjustment/k_factor.py:119-198"
---

# Review: tasks — slice 191

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Task 8's index-symbol case relies on a row the migrated database does not have

Line 209 requires "an index symbol (one the index-symbols migration seeded)" to return `unknown_symbol`. Line 53 says the migrated test database already holds "the index instruments from the index-symbols migration." It does not. `index_symbols.py` only renames INDX rows that already exist: its `_MOVING` select reads `instruments` where `eodhd_exchange = 'INDX'` (lines 42-51), and the UPDATEs at lines 76-83 touch only those rows. No migration inserts into `instruments`; the inserts are in `data/base/instrument_registry.py:271` and `:355`. On a fresh `migrated_db` the migration is a no-op. A junior following the file will either use a symbol that is absent from the table, which returns `unknown_symbol` whether or not the asset-class filter works, or find no index row and stop. Fix: have Task 8 seed one test-only instrument with `asset_class = AssetClass.INDEX` (the rebuild writes index rows that way, `data/universe/rebuild.py:211`), and remove the migration claim from line 53.

### [CONCERN] Route, integration and load tests don't say how to build a working app

`get_db_pool` returns `request.app.state.db_pool`, and the 504 handler reads `request.app.state.statement_timeout` (`app.py:266`). Both are set only in lifespan (`app.py:109`, `:124-134`). Task 6's route unit tests (lines 170-177) say only "TestClient, `read_latest_quotes` patched." A bare `TestClient(create_app())` fails inside the pool dependency. FastAPI resolves sub-dependencies before it validates the route's own parameters, so the 422 cases also return 500. The existing pattern is `test_query_canceled.py:66-75`, which overrides `get_db_pool` and sets `statement_timeout`. Tasks 8 (line 207) and 9 (line 221) say `create_app(db_url=...)` without saying to enter the client with `with TestClient(app) as client`. That is how `test_api_docs_examples.py:44-46` and `:72` get lifespan to open the pool. Name the fixture to copy.

### [CONCERN] The load test has no CI gate

Line 225 says the load test is "Not wired into CI" and points to issue #32. This file's own rule requires a CI wiring task whenever a load test task exists. The deferral is written down rather than implicit, but nothing gates the 500 ms bound. `.github/workflows/ci.yml` runs only on `v*` tags (lines 3-5) and runs no test tier. Either add a CI task that says where the job runs (the test database is a dedicated LAN machine, `test/load/conftest.py:6`), or record the deferral as an accepted gap.

### [CONCERN] The 200 ms contingency is not in the design and has no defined action

Design D1 says to measure the statement on production and record the result. Line 126 adds a 200 ms threshold and says to "write the plan under this task and cite it beside the recorded median in Task 9." The design has no threshold, "the plan" is not defined, and Task 9 (line 224) records the API median against the 500 ms bound, not statement timing, so the citation has no place to go. The production run (lines 121-126) is also ops work inside an implementation task, so the Task 3 commit (line 128) waits on production access. Either drop the threshold, or define the action and split the measurement out.

### [CONCERN] The server kill step and the failure path can leave a production-connected server running

`$!` after `uv run mt serve ... &` is the PID of the uv launcher. The plan never checks that the Python child serving port 8101 has exited or released the port when that PID is killed. `mt serve` runs uvicorn in-process, with reload and workers off (`src/manta_trading/cli/commands/serve.py:9-34`). `.venv/bin/mt` exists as a console script (`pyproject.toml:47-48`), so `.venv/bin/mt serve ... &` would make `$!` the server itself. Line 187 says a failed capture is recorded "under this task," with no instruction to stop the server first. The server would then keep the production URL in its environment and stay bound to loopback until someone clears it by hand. The general rules call for `BLOCKED:` and a stop instead. Specify that the server is killed and port 8101 confirmed free (for example with `ss -ltn`) on every exit path.

### [CONCERN] Step 1 says "export," the Conventions say "assign"

Conventions line 57 say to "assign `MT_TIMESCALE_DB_URL` ... inside a single command substitution." Line 183 says "Export the production URL as the Conventions describe," but the Conventions never say export. A plain shell assignment does not reach the `uv run mt serve` child process. The lifespan then raises `RuntimeError` when the URL is missing (`app.py:98-100`), so every capture fails. Use `export` in both places, and keep the command substitution so the URL is never printed.

### [CONCERN] The mypy invocation names a path that does not exist

Line 54, and Task 0 at line 74, say to run mypy over "src, kalshi_support and test." `kalshi_support` is not at the repo root. It lives at `test/kalshi_support`, as does `tick_support`. `mypy src kalshi_support test` names a missing path, so Task 0 cannot record a usable baseline, and the count comparison in Task 10 (line 232) is meaningless. Use `test` alone, which covers both packages. Also, `pyproject.toml:75` sets `files = ["src/manta_trading"]`, so a bare `uv run mypy` checks only the source.

### [NOTE] Task 7 doesn't list which requests to capture

Line 187 requires every example to be "pasted from a captured response," but the file names no requests. Name them: the `AAPL,SPY,NOPE` call and the `realtime=true` variant from the design's production check (design lines 298-299), and the two 422 requests. The null `expected_session_date` case cannot be captured from production, because the design says it appears only when the calendar is damaged. The file should say that case is described in prose and not shown. Otherwise a hand-made example could slip in.

### [NOTE] "As test/load/conftest.py does" points to a private helper

`_apply_schema` is a private helper (`test/load/conftest.py:115-117`), and test modules should not import from conftest. Line 220 should name the call instead: a `ConnectionPool` plus `apply_migrations(pool, MINUTE_MIGRATIONS)`, as `test/conftest.py:262-268` does for `migrated_db`.

### [NOTE] No step creates the slice branch

Line 50 says "one slice branch: `191-slice.batch-latest-quotes-for-watchlists`," but no task creates or checks it out, and `git status` shows `main`. Add the step to Task 0, or say where commits go.

### [NOTE] Task 2 and Task 10 can fold into their neighbours

Task 2 already shares its commit with Task 1 (line 108), so it can be a sub-step of Task 1. Task 10 repeats the per-task gates (ruff, mypy, unit suite) and can be the last step of Task 11. The file is otherwise a reasonable size for this slice.

### [NOTE] The design says three 180-arch amendments but lists four

Line 291 says "The three 180-arch amendments above are in the file," but the section at lines 213-231 lists four. The Context Summary (line 47) and Task 11 (lines 239-243) follow the four. Fix the design sentence.

### [PASS] Every success criterion has a task, and tests follow implementation

Each functional, technical and docs criterion maps to a task: statuses and precedence and the bad-data rows (Task 5, Task 8), the split window and Decimal rounding (Task 5), the 422 and 504 cases (Task 6), the null expected session and the calendar tests (Tasks 2 and 8), the envelope test (Task 8), the load test (Task 9), the OpenAPI count (Task 6), and the doc gate (Task 7). The index case is covered in form only; see the FAIL above. Each implementation task is followed by its unit tests. The commit markers sit at green points. Task 6 is deliberately uncommitted and is the only red state, and it is red only until Task 7.

### [PASS] The code the plan names matches the repo

These match what the tasks assume: the `Split` fields (`k_factor.py:36-49`); `compute_k_factor`'s signature and Decimal return, which raises `ValueError` on a non-positive split ratio (so Task 5's bad-data check is needed); `US_EQUITY_CALENDAR_ID = "NYSE"` (`constants.py:129`); `DAILY_PASS_FIRING_TIMES_UTC` (`constants.py:249`); `US_EQUITY_CALENDAR_IDS` (`nyse_calendar_history.py:42`); `idx_trading_sessions_close` (`minute.py:1700`); `daily_ohlcv.time` as `TIMESTAMPTZ` (`minute.py:1633`); `instruments.symbol` with no unique constraint (`minute.py:1138-1147`); `populate_trading_sessions` (`session_population.py:49`); `EXPECTED_ARTIFACT_PATH_COUNT = 27` (`test_openapi_artifact.py:126`); the 504 pin test (`test_query_canceled.py:198-208`); `GATEWAY_TIMEOUT_RESPONSE` as a dict (`responses.py:347`); the `queries.py` sentence (`queries.py:3-5`); the router registrations (`app.py:210-222`); and the `run_tests.py` argument forwarding (`run_tests.py:92-123`). No new name collides with existing source. The rebuild literal at `rebuild.py:211` is the only `asset_class` literal to switch.

### Run Digest

- Response length: 18166 chars
- Response is newline-free: no
- Tool calls made: 62
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 63
- Tokens — prompt / cached / cache write / completion / reasoning: 3443666 / 3224035 / 219585 / 128644 / not computed
- Duration: 539.3 s
- Cost: $0.59 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 14
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 14
- Finding-shaped matches — surviving validation: 14
