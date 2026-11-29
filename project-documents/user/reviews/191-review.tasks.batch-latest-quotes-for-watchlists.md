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
reviewedSha: 9d35bbf3b94e977326f080affa710968b9386fd7
reviewedBlob: 8653f016c78277fdec2abbd052f50257c4cbbebd
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 61
injected:
  - key: input
    path: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md"
    chars: 25173
    sha256: bb6212d48b34590cc75ba47a483e185e9dbfc7ddc34d469f5f1912ac9a355dd7
    whole: true
  - key: against
    path: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md"
    chars: 23410
    sha256: 1fb152202a9aff6d8cbe9a4b426291796a05bd6cea032e274d635393f42cf69f
    whole: true
filesRead:
  - "src/manta_trading/api_server/routes/symbols.py"
  - "src/manta_trading/data/adjustment/k_factor.py"
  - "src/manta_trading/api_server/app.py"
  - "src/manta_trading/api_server/deps.py"
  - "src/manta_trading/api_server/routes/kalshi_timeseries.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "scripts/check_api_docs.py"
  - "test/unit/api_server/test_openapi_error_contract.py"
  - "test/unit/api_server/test_query_canceled.py"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "test/unit/api_server/test_api_docs.py"
  - ".github/workflows/ci.yml"
  - "test/conftest.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "project-documents/user/architecture/180-slices.data-serving-api.md"
searches:
  - "list_files src/manta_trading/{constants.py,data/universe/rebuild.py,market/latest_quotes.py,api_server/quote_rows.py,api_server/routes/quotes.py,api_server/models/quotes.py,api_server/routes/symbols.py,api_server/models/responses.py,api_server/queries.py,api_server/latest_bars.py,api_server/app.py,api_server/d\u2026 in /home/manta/source/repos/manta/trading-data"
  - "list_files {test/unit/api_server/test_openapi_artifact.py,test/unit/api_server/test_query_canceled.py,test/unit/api_server/test_openapi_error_contract.py,test/integration/test_api_docs_examples.py,test/integration/test_migration_nyse_session_bounds.py,test/load/conftest.py,scripts/check_api_docs.py,scripts/dum\u2026 in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/user/architecture/180-arch.data-serving.md in /home/manta/source/repos/manta/trading-data"
  - "grep asset_class|AssetClass in /home/manta/source/repos/manta/trading-data/src"
  - "grep def compute_k_factor|class .*Split|ratio_to|ratio_from|raise |prev_closes in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/k_factor.py"
  - "grep US_EQUITY_CALENDAR|DAILY_PASS_FIRING_TIMES_UTC|LATE_BAR_GRACE_PERIOD|MINUTE_PROVIDER_PUBLICATION_LAG|NASDAQ_CALENDAR|NYSE_CALENDAR in /home/manta/source/repos/manta/trading-data/src"
  - "grep GATEWAY_TIMEOUT_RESPONSE|timeseries_200|anyOf|def create_app|include_router|QueryCanceled|HTTPException|exception_handler|run_in_executor|get_db_pool in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep EXPECTED_ARTIFACT_PATH_COUNT|def test_504_is_declared_on_every_data_route|raise_server_exceptions|/api/v1/bars|def test_.*_shape in /home/manta/source/repos/manta/trading-data/test"
  - "grep from:|endpoint:|Captured|def main|argparse|add_argument|EXPECTED|ENDPOINT|marker|_MARK|re\\.compile in /home/manta/source/repos/manta/trading-data/scripts/check_api_docs.py"
  - "grep ^\\s*(\\d+\\.|-|#).*|^(##|###) |Unreleased|### Added in /home/manta/source/repos/manta/trading-data/CHANGELOG.md"
  - "grep check_api_docs|DOCUMENT_PATHS =|dump_openapi|openapi\\.json in /home/manta/source/repos/manta/trading-data"
  - "grep def test_|run_checks\\(|DOCUMENT_PATHS|REFERENCE_PATH|AGENTS_PATH|REPO_ROOT in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_api_docs.py"
  - "grep ^    \"/api/ in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep Captured|captured|curl|capture-date|Captured \\d|\\*Captured|endpoint: /api/v1/bars/\\{symbol\\}|<!-- from: in /home/manta/source/repos/manta/trading-data/test/integration/test_api_docs_examples.py"
  - "grep MT_RUN_LOAD_TESTS|def ephemeral_db|def migrated_db|LAN|dedicated|load in /home/manta/source/repos/manta/trading-data"
  - "list_files {.github/workflows/*.yml,.github/workflows/*.yaml,.pre-commit-config.yaml,.gitlab-ci.yml,Makefile} in /home/manta/source/repos/manta/trading-data"
  - "list_files test/integration/api_server/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep run:|load|run_tests|pytest|mypy|ruff|check_api_docs|dump_openapi|on:|branches|paths in /home/manta/source/repos/manta/trading-data/.github/workflows/ci.yml"
  - "grep load|tier|NFR|nfr in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep 191|quote|Quote|watchlist|NFR|latency|500 ms|one second in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep ^class \\w+\\((StrEnum|Enum|IntEnum)\\)|^[A-Z_]+: (int|timedelta)|API_MAX_|QUOTE_|EXPECTED_SESSION|DAILY_CLOSE in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep class (Quote|QuotesResponse|QuoteStatus|QuoteBasis|AssetClass)\\b|def (read_latest_quotes|read_latest|symbol_exists|populate_trading_sessions)\\b|route layer|instrument SQL in /home/manta/source/repos/manta/trading-data/src"
  - "grep MT_TIMESCALE_DB_URL|timescale_db_url in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep idx_trading_sessions_close|populate_trading_sessions in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^#{1,4} |404|Aggregation or computation|adjustment|\\(188\\)|188|Code Location|routes/|latest_bars|adjusted= in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-arch.data-serving.md"
  - "grep \"serve\"|--host|--port|def serve in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep CREATE TABLE (IF NOT EXISTS )?(trading_sessions|instruments|splits|daily_ohlcv)\\b[^;]*|PRIMARY KEY[^,)]*|UNIQUE[^,)]* in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep trading_sessions in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep def test_policy_advances_head|chain_ends_at_052|def test_.*(cagg|budget).*|921|test_kalshi.*ceiling|def test_.*ceiling|priority1|INDX|def test_session_mass|session_mass in /home/manta/source/repos/manta/trading-data/test"
  - "grep host|port|timescale|def serve in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/serve.py"
  - "grep ^\\s*(#|-|\\*|\\d+\\.)?.{0,20}(191|190|Slice 191|slice 191) in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep chain_ends_at_052|test_policy_advances_head|advances_head|def test_.*921|priority1 in /home/manta/source/repos/manta/trading-data/test"
  - "grep ^\\d+\\. \\[.\\] \\*\\*\\( in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "list_files **/test_policy_advances_head*.py in /home/manta/source/repos/manta/trading-data"
  - "grep policy_advances|advances_head|unaided in /home/manta/source/repos/manta/trading-data"
  - "grep argv|\"--\"|sys\\.argv|extra|passthrough|pytest_args in /home/manta/source/repos/manta/trading-data/scripts/run_tests.py"
  - "list_files kalshi_support/**/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep kalshi_support in /home/manta/source/repos/manta/trading-data"
  - "grep mypy in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "grep 504|GATEWAY_TIMEOUT|description|len\\(.*routes|routes\\)|include_router|operationId|summary in /home/manta/source/repos/manta/trading-data/test/unit/api_server"
  - "grep Unreleased|180-arch|Code Location|What This Does NOT Include|Why This Exists in /home/manta/source/repos/manta/trading-data/test"
  - "grep [Rr]etry verdict|[Rr]etry:|retry in /home/manta/source/repos/manta/trading-data/docs/api/agents.md"
sectionsInDocument: 15
sectionsCovered: 15
effort: xhigh
turns: 62
promptTokens: 3344643
cachedTokens: 3156111
cacheWriteTokens: 188480
completionTokens: 122502
durationSeconds: 517.2
costUsd: 0.507524
costBasis: provider
runId: run-20261129-p5-b76726bc
squadronVersion: 0.24.40
findings:
  - id: F001
    severity: fail
    category: sequencing
    summary: "Task 7's route commit leaves the unit suite red until Task 11"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:199"
  - id: F002
    severity: fail
    category: process
    summary: "The load test has no CI wiring task"
    location: ".github/workflows/ci.yml:3"
  - id: F003
    severity: concern
    category: existing-code
    summary: "Task 7 points at the wrong dependency pattern"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:183"
  - id: F004
    severity: concern
    category: clarity
    summary: "Task 4 points the >200 ms finding at the wrong task, and has no rule for fewer than 100 symbols"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:141"
  - id: F005
    severity: concern
    category: commit-cadence
    summary: "Task 4's commit only adds a docstring note"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:143"
  - id: F006
    severity: concern
    category: sequencing
    summary: "Task 10 compares against a mypy baseline that is never recorded"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:229"
  - id: F007
    severity: concern
    category: test-design
    summary: "The \"no session in window\" cases cannot be built as written, and the seeding collides"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:124"
  - id: F008
    severity: concern
    category: test-design
    summary: "Task 2's equity-calendar assertion passes NULL silently"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:99"
  - id: F009
    severity: concern
    category: safety
    summary: "Task 11's capture steps handle production credentials and the shell loosely"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:237"
  - id: F010
    severity: concern
    category: test-design
    summary: "The curl fence in Task 11 can silently skip the capture-date check"
    location: "test/integration/test_api_docs_examples.py:41"
  - id: F011
    severity: concern
    category: traceability
    summary: "Task 12 adds a Code Location amendment the design does not contain"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:262"
  - id: F012
    severity: concern
    category: proportionality
    summary: "The file is heavier than a 2/5 slice needs"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:64"
  - id: F013
    severity: note
    category: clarity
    summary: "Task 1 names the `QuoteBasis` member two ways"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:78"
  - id: F014
    severity: note
    category: clarity
    summary: "Task 6 does not name the type `compute_k_factor` takes"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:162"
  - id: F015
    severity: note
    category: clarity
    summary: "The sanitized-500 test needs `raise_server_exceptions=False`"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:195"
  - id: F016
    severity: note
    category: clarity
    summary: "Task 11's endpoint markers need `name:type` parameters"
    location: "scripts/check_api_docs.py:298"
  - id: F017
    severity: note
    category: process
    summary: "Task 2's sanity check edits `constants.py` in the working tree"
    location: "project-documents/user/tasks/191-tasks.batch-latest-quotes-for-watchlists.md:105"
  - id: F018
    severity: note
    category: scope
    summary: "The CHANGELOG bullet has no design criterion"
    location: "CHANGELOG.md:17"
  - id: F019
    severity: note
    category: consistency
    summary: "The consumer's name differs between design and tasks"
    location: "project-documents/user/slices/191-slice.batch-latest-quotes-for-watchlists.md:23"
---

# Review: tasks — slice 191

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Task 7's route commit leaves the unit suite red until Task 11

Task 7 regenerates the OpenAPI artifact and adds `/api/v1/quotes` (lines 189, 199, 201). `test/unit/api_server/test_api_docs.py:51-58` runs the real gate on the committed tree and asserts `report.ok`. `scripts/check_api_docs.py:407-421` requires every declared path to appear in both `reference.md` and `agents.md`. The quotes sections are written only in Task 11 (lines 241-251), which comes after the Task 7 commit (line 201) and after Task 10 (lines 226-232). Task 10's `test/unit/` run includes the same gate test. So the criterion at line 199 cannot pass in the order given, and the commit at line 201 is not a working point. Fix: put a minimal endpoint section in each document into Task 7's commit, and move Task 10 after Task 12.

### [FAIL] The load test has no CI wiring task

The parent slice restates the latency bound ("well under a second", `project-documents/user/architecture/180-slices.data-serving-api.md:46`), so Task 9 is required. The rules require a CI-wiring task to gate it. None exists. Task 9 says to run the test by hand (line 221). The only workflow runs a publish job on version tags (lines 3-5) and runs no tests, so nothing gates the 500 ms median. Add a task that chooses and wires the gate, with its command and failure behaviour, or state explicitly what replaces CI gating.

### [CONCERN] Task 7 points at the wrong dependency pattern

"Follow the pattern in `routes/symbols.py`" is wrong for the connection. `symbols.py` injects `Depends(get_db)` (line 98, also 133), which holds one connection for the whole request. It also makes two executor calls (lines 123, 164/168). The pool pattern the task asks for is `Depends(get_db_pool)` with `with pool.connection()` inside the executor function, as in `src/manta_trading/api_server/routes/kalshi_timeseries.py:124,155`. `deps.py:17-42` documents the choice. Name `kalshi_timeseries.py` instead.

### [CONCERN] Task 4 points the >200 ms finding at the wrong task, and has no rule for fewer than 100 symbols

Line 141 sends the finding to "the load-test bound in Task 8". Task 8 is the end-to-end test. The bound is in Task 9 (line 220). Line 138 says "Pick 100 real equity symbols", with a `...` placeholder in the SQL and no rule for fewer than 100 qualifying symbols. The recorded symbol count could then be silently below 100. Say to stop with an error in that case.

### [CONCERN] Task 4's commit only adds a docstring note

The general rules say never to make a commit that only adds notes. Task 4's commit (line 143) would contain only timing notes in the module docstring. Run the measurement before the Task 3 commit (line 132) and record it in the same docstring, so it lands in the read commit.

### [CONCERN] Task 10 compares against a mypy baseline that is never recorded

Line 229 says "no new errors against Task 0's tree", but Task 0 (lines 66-71) never runs mypy. The project's bar is "zero errors on files touched by a slice" (`pyproject.toml:71-72`). Change Task 10 to require zero mypy errors on touched files. `kalshi_support` is `test/kalshi_support`, so the root-level path named in the context summary (line 52) does not exist. Use `test/kalshi_support` or drop it.

### [CONCERN] The "no session in window" cases cannot be built as written, and the seeding collides

Migration 026 fills `trading_sessions` for every calendar, from the earliest seeded year through the current year plus `TRADING_SESSIONS_EXTENSION_YEARS` (`src/manta_trading/market/schema/migrations/minute.py:725-800`, `constants.py:505`). The primary key is `(calendar_id, session_date)` (`minute.py:1697`). On `migrated_db` (`test/conftest.py:255-269`):
- Task 3's seeding of `trading_sessions` (line 124) fails on any populated date. It needs `ON CONFLICT`, or dates past the populated horizon.
- Task 3's "no session closed in the window → None" (line 130) needs a `now` past that horizon. Say so.
- Task 8 (line 210) cannot produce a null at the route's real clock, because the route calls `datetime.now` (line 183). The test has to delete the window's NYSE rows in its own throwaway database, which the rules allow. Say so.
- Task 9 (line 218) says `ephemeral_db` is "migrated", but `ephemeral_db` is an empty database (`test/conftest.py:246-248`). Name the migration call, and do not re-seed sessions the migrations created.

### [CONCERN] Task 2's equity-calendar assertion passes NULL silently

`instruments.trading_calendar_id` is nullable (`src/manta_trading/market/schema/migrations/minute.py:1147`). A `NOT IN` check returns no failure for a NULL value. State that an equity row with a NULL `trading_calendar_id` fails the test (`IS NULL OR NOT IN (...)`).

### [CONCERN] Task 11's capture steps handle production credentials and the shell loosely

Four problems:
1. `sudo cat /etc/manta-trading.env` prints the whole file, including the production URL, into tool output and the transcript. Extract only that one variable inside the same command, without echoing it.
2. "In one shell" and "close the shell" are not guaranteed in an agent shell, so the export can survive into later commands. Run the export, the server, the curl calls and the kill in one subshell.
3. `mt serve` (`src/manta_trading/cli/commands/serve.py`) blocks. The task must say to background it, wait for readiness, and kill it on every path.
4. Line 240 says a failed capture means the example is not written, yet line 241 still expects a section that covers every item. That commits partial docs. Stop and record `BLOCKED:` instead. Also split the capture into its own task, since it is the only production-touching step.

### [CONCERN] The curl fence in Task 11 can silently skip the capture-date check

`CURL_BLOCK` matches only ```` ```sh ```` fences. A block written as ```` ```bash ```` is skipped, so `test_every_curl_block_is_followed_by_a_capture_date` (line 242) never sees it. Line 250 should require ```` ```sh ````.

### [CONCERN] Task 12 adds a Code Location amendment the design does not contain

Line 257 says the amendment text is "as given in the design's '180-arch amendments' section". That section has four amendments (design lines 215-231), and none covers the Code Location tree. The design's "Architecture landed" line says "three" (design line 291). The context summary says "four" (line 46), while Task 12 has five bullets (lines 258-262). Add the Code Location text to the design or drop the bullet. The `## Code Location` section exists (`180-arch.data-serving.md:258`), so the edit is possible.

### [CONCERN] The file is heavier than a 2/5 slice needs

There are 13 tasks and about 140 checkboxes, for a slice with no migration. Cuts:
- Fold Task 4 into Task 3 (see above).
- Fold Task 10 into Task 12 as the last gate.
- Merge Task 5 into Task 6. They already share one commit (line 175).
- Drop the key-order assertion (line 155); no success criterion asks for it.
Task 11 (effort 3) also bundles capture and two documents; see the capture finding.

### [NOTE] Task 1 names the `QuoteBasis` member two ways

Line 78 says the member is `daily_close`. Line 161 uses `QuoteBasis.DAILY_CLOSE`. Pin `DAILY_CLOSE = "daily_close"` in Task 1.

### [NOTE] Task 6 does not name the type `compute_k_factor` takes

`compute_k_factor` reads `.symbol`, `.ex_date`, `.ratio_to` and `.ratio_from` from each split (`src/manta_trading/data/adjustment/k_factor.py:37-49, 167-177`). Passing the read's row tuples fails. Name `data.adjustment.k_factor.Split` with `Decimal` ratios. The bad-data check on line 163 should cover both `ratio_to` and `ratio_from`, because `k_factor.py:172` checks both.

### [NOTE] The sanitized-500 test needs `raise_server_exceptions=False`

The `Exception` handler (`src/manta_trading/api_server/app.py:329-336`) answers 500. TestClient re-raises unhandled errors by default. Existing tests pass `raise_server_exceptions=False` (`test/unit/api_server/test_app.py:223`). Say so on line 195.

### [NOTE] Task 11's endpoint markers need `name:type` parameters

Line 250 says the section "lists parameters `symbols` and `realtime`". The gate parses `params:` as `name:type` (line 298) and compares canonical types (lines 451-471). Write the types, for example `realtime:boolean`.

### [NOTE] Task 2's sanity check edits `constants.py` in the working tree

"Temporarily setting the allowance to 2 … then revert" edits a source constant. A forgotten revert gets committed. Use `monkeypatch` on the constant in the test, or check `git diff` before the commit.

### [NOTE] The CHANGELOG bullet has no design criterion

Task 12's CHANGELOG bullet (line 263) is not in the design's success criteria or architecture list. Keep it if the release process requires it, and record that in the design.

### [NOTE] The consumer's name differs between design and tasks

The design says "trading-ui also asked" (line 23) and "mt-ui is building a watchlist" (line 17). The task file uses only "mt-ui" (lines 39, 61). Confirm the consumer's name, since Phase 7 notifies it.

### Run Digest

- Response length: 18527 chars
- Response is newline-free: no
- Tool calls made: 61
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 62
- Tokens — prompt / cached / cache write / completion / reasoning: 3344643 / 3156111 / 188480 / 122502 / not computed
- Duration: 517.2 s
- Cost: $0.51 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 19
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 19
- Finding-shaped matches — surviving validation: 19
