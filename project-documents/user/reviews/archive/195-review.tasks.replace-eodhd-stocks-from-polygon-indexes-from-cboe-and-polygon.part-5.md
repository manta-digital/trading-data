---
docType: review
layer: project
reviewType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
conventionsSource: none
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: c723cf8a9f0406755c4fa4febaf595d48d863e1f
reviewedBlob: ad20ff771827e54c407246e3c0c9915ac6bcb302
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 42
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md"
    chars: 13710
    sha256: c7cf8f98b72043525e13b68df76fa405093beec4467dbce1aefcaa6c891da5e1
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 57071
    sha256: 2a40dcb71c29248ebf25344b748e69dcb995a55bfe5a6a387f83255dcea2ceb0
    whole: true
filesRead:
  - ".git/HEAD"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/api_server/routes/operations.py"
  - "scripts/cutover_180_alpaca_minutes.py"
  - "src/manta_trading/cli/commands/data.py"
  - "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
searches:
  - "list_files **/{credit_report,eodhd_account,eodhd_sync,quota,migrate_cold_start,probe_eodhd_adjustment,cutover_195_common,cut_195_fixtures,service_env,env_add_keys}.{py,sh} in /home/manta/source/repos/manta/trading-data"
  - "grep credit_executor|CREDIT_EXECUTOR|make_credit_executor|eodhd_api_key|eodhd_daily_limit|from_usage|CreditUsage|CREDITS_NO_KEY|credits_unavailable|CreditReport|_redacted_stack|redact_token in /home/manta/source/repos/manta/trading-data/src"
  - "list_files project-documents/user/tasks/195-tasks.*.md in /home/manta/source/repos/manta/trading-data"
  - "grep 34d|45a|env_remove_keys|require_passed|read_history_weeks|cut_195_fixtures|cutover_195_common|test/fixtures/eodhd|CTVA|MSGK|ENVX in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep CreditUsage|from_usage|CREDITS_NO_KEY|credits_unavailable|eodhd_account|EODHD_USER_ENDPOINT|EODHD_ACCOUNT_TIMEOUT|credit_executor|make_credit_executor|CREDIT_EXECUTOR|read_credits|CreditsRecord|CreditReport in /home/manta/source/repos/manta/trading-data"
  - "grep QuotaBucket|QUOTA_BUCKET_VAR|CallType|eodhd_get|eodhd_sync|redact_token|migrate_cold_start|probe_eodhd|refresh.sp500|sp500-snapshot|EODHD_DAILY_QUOTA|EODHD_PER_MINUTE|EODHD_EOD_CALL|EODHD_BULK|EODHD_(USER|ACCOUNT|DAILY|PER|EOD|BULK) in /home/manta/source/repos/manta/trading-data"
  - "grep QuotaBucket|QUOTA_BUCKET_VAR|CallType|eodhd_get|eodhd_sync|redact_token|migrate_cold_start|probe_eodhd|refresh.sp500|sp500-snapshot|EODHD_(USER|ACCOUNT|DAILY|PER|EOD|BULK) in /home/manta/source/repos/manta/trading-data/src"
  - "grep _validate_credentials|QuotaWaitAborted|acquisition\\.quota|QuotaBucketMisconfiguredError|QuotaBucketUnsetError|CALL_COSTS|run_ca_update in /home/manta/source/repos/manta/trading-data"
  - "grep REMOVED_SETTINGS|SERVICE_ENV_REMOVED_KEYS|env_remove_keys|read_history_weeks|def require_passed in /home/manta/source/repos/manta/trading-data"
  - "grep _validate_credentials|QuotaBucket|QuotaWaitAborted|redact_token|test_split_refresh|test_price_check|test_daily_volume_refresh|test_final_daily_fetch|cli/commands/data.py in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep api_token|DAILY_BAR_REVISION_DAYS|eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/logging.py"
  - "grep DAILY_BAR_REVISION_DAYS|EODHD in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep eodhd_type|eodhd_exchange|delisted_at_eodhd|Migration 015|015 in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "list_files {test/fixtures/eodhd/*,scripts/dump_openapi.py,.github/workflows/*.yml,project-documents/user/architecture/140*,project-documents/user/runbooks/*,project-documents/user/reference/daily-price-quality.md,CHANGELOG.md,test/load/*.py} in /home/manta/source/repos/manta/trading-data"
  - "grep EODHD|eodhd|api_token|MT_EODHD in /home/manta/source/repos/manta/trading-data"
  - "grep MT_EODHD_DAILY_LIMIT|eodhd_daily_limit|MT_EODHD_API_KEY|eodhd_api_key in /home/manta/source/repos/manta/trading-data/test"
  - "grep load|pytest in /home/manta/source/repos/manta/trading-data/.github/workflows/ci.yml"
  - "grep QuotaBucket|QUOTA_BUCKET_VAR|CallType|eodhd_get|eodhd_sync|eodhd_account|redact_token|migrate_cold_start|probe_eodhd|refresh.sp500|sp500-snapshot|EODHD_(USER|ACCOUNT|DAILY|PER|EOD|BULK)|adjustment\\.providers\\.eodhd|eodhd_ticker|eodhd_symbol_list_client|acquisition\\.quota in /home/manta/source/repos/manta/trading-data"
  - "grep MT_EODHD|eodhd_api_key|eodhd_daily_limit|EODHD in /home/manta/source/repos/manta/trading-data/scripts/cutover_180_checks.py"
  - "grep (?i)existing tests|RETRY_EXHAUSTED|PROVIDER_HOLE|STOCK_BARS_MIN_SHARE|second process|X_old|nine mornings|dividends on one|AVRX|NXTC|CTVA|swap|CIK|filed under the old|half way|ten passes|six passes|DXY|holiday|refused by the database|Alpaca refuses in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep (?i)rule|existing test in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep ^- \\[.\\] \\*\\*|^### Task|^\\*\\*Commit\\*\\* in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md"
  - "grep (?i)RETRY_EXHAUSTED|PROVIDER_HOLE|STOCK_BARS_MIN_SHARE|second process|X_old|nine mornings|dividends on one|AVRX|NXTC|CTVA|swap|CIK|filed under the old|half way|ten passes|six passes|DXY|holiday|refused by the database|Alpaca refuses|Cboe.{0,40}session|one of the six|reused|ticker passes in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep Settings\\(|from manta_trading\\.config import|timescale_db_url|MT_TIMESCALE_DB_URL|def hold|def release_timers|timers in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep (?i)stamp|ended-indexes|checkout|worktree in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep ended-indexes|stamp in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md"
  - "grep Settings|DB_URL|db_url|timescale|strftime|def stamp|STAMP in /home/manta/source/repos/manta/trading-data/scripts"
  - "list_files {docs/api/reference.md,docs/api/agents.md,test/unit/api_server/test_api_docs.py,test/unit/api_server/test_app.py,test/fixtures/**/*,config/lists/sp500.txt,deploy/manta-trading.env.example,.env_sample,README.md} in /home/manta/source/repos/manta/trading-data"
  - "grep ^[A-Z][A-Z0-9.\\-]*\\s*$ in /home/manta/source/repos/manta/trading-data/config/lists/sp500.txt"
  - "grep (?i)eodhd\\.com|api_token in /home/manta/source/repos/manta/trading-data/src"
  - "grep _EODHD_BASE|api_token|eodhd_get|daily\\.py|eodhd\\.com|eodhd_api_key in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md"
  - "grep MT_EODHD_ in /home/manta/source/repos/manta/trading-data"
  - "grep sp500 in /home/manta/source/repos/manta/trading-data/test/load/test_146_part1_nfrs.py"
  - "grep symbol_list_update|redact in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md"
sectionsInDocument: 9
sectionsCovered: 9
effort: xhigh
turns: 43
promptTokens: 3140380
cachedTokens: 2903571
cacheWriteTokens: 236771
completionTokens: 161017
durationSeconds: 633.1
costUsd: 0.610645
costBasis: provider
runId: run-20261231-p5-1518ed2a
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: completeness
    summary: "Task 47 leaves the credits route and its callers unspecified"
    location: "src/manta_trading/api_server/routes/operations.py:159-180"
  - id: F002
    severity: concern
    category: ambiguity
    summary: "Task 51 Step 3 takes the switch date from a name that carries no date"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:101"
  - id: F003
    severity: concern
    category: sequencing
    summary: "Task 51 says the key is read up front, but its own test needs a rerun to work without it"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:96"
  - id: F004
    severity: concern
    category: completeness
    summary: "Task 51 names an `eodhd` subcommand that no task builds"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:106"
  - id: F005
    severity: concern
    category: completeness
    summary: "Task 49's `api_token` and `QuotaBucket` criteria have hits that no step names"
    location: "src/manta_trading/data/universe/symbol_list_update.py:173"
  - id: F006
    severity: concern
    category: completeness
    summary: "Task 52's test run omits two load tests this breakdown changes"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:125"
  - id: F007
    severity: concern
    category: ambiguity
    summary: "Task 52 says \"update the runbook\" without naming one"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:122"
  - id: F008
    severity: concern
    category: commit-hygiene
    summary: "Six commit markers, one after every task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:63"
  - id: F009
    severity: concern
    category: proportionality
    summary: "Task 49 bundles four jobs into one task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:65"
  - id: F010
    severity: note
    category: docs
    summary: "Task 47 leaves a stale docstring"
    location: "src/manta_trading/constants.py:279"
  - id: F011
    severity: note
    category: completeness
    summary: "`QuotaWaitAborted` is not in any criterion"
    location: "src/manta_trading/data/acquisition/daemon/daily.py:439"
  - id: F012
    severity: note
    category: sequencing
    summary: "A rerun of cutover_180 reinstalls rather than refusing"
    location: "scripts/cutover_180_alpaca_minutes.py:258"
  - id: F013
    severity: note
    category: ci
    summary: "CI does not run the load tests"
    location: ".github/workflows/ci.yml:21"
  - id: F014
    severity: note
    category: completeness
    summary: "Task 52 asks for test names it does not give"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:129"
  - id: F015
    severity: note
    category: scope
    summary: "Phase 7 item 3 is worded as an instruction"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:141"
  - id: F016
    severity: pass
    category: existing-code
    summary: "Task 48's `_validate_credentials` and S&P 500 claims hold"
    location: "src/manta_trading/cli/commands/data.py:370"
  - id: F017
    severity: pass
    category: existing-code
    summary: "Task 49's `redact_token` callers are all removed before it goes"
    location: "src/manta_trading/api/eodhd_sync.py:40"
  - id: F018
    severity: pass
    category: existing-code
    summary: "Task 49's column comment target is correct"
    location: "src/manta_trading/market/schema/migrations/minute.py:1459"
---

# Review: tasks — slice 195

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 47 leaves the credits route and its callers unspecified

Task 47 says `read_credits` "returns the new text" and that `CreditReport` and `from_usage` go, but it does not say what replaces them. Today `read_credits` returns `CreditReport` (`api/credit_report.py:72`). The route runs it through `request.app.state.credit_executor` (lines 172-175) and builds `CreditsRecord.from_usage(report.credits)` (line 179). After the change the route must return `CreditsResponse(credits=None, error=<text>)`, as D10 and the API Contracts say. The task should name that return type and route body. Three more spots are not named: the overview calls `read_credits(settings, fetch=..., context=...)` at `cli/commands/overview.py:234`; `cli/overview_types.py:78` and `:139` type fields as `CreditUsage`, which the task removes only as an import; and the docstrings at `routes/operations.py:90-92` and `:137-158` describe the executor and the credit line.

### [CONCERN] Task 51 Step 3 takes the switch date from a name that carries no date

Step 3 compares each kept index with "the date in the name of `195-ended-indexes-{stamp}.csv`". `{stamp}` is defined nowhere in the design or files 1-4, and existing scripts format it differently: `scripts/cutover_180_alpaca_minutes.py:377` writes `%Y-%m-%d-%H%M%S` and `scripts/upgrade_production.py:142` writes `%Y%m%dT%H%M%SZ` in UTC. The name holds a time, so a cutover run just after midnight UTC could give a different date from the one the check needs. Name the source of the switch date: the stage 2 report under `project-documents/user/notes/` (file 1 line 287 says every cutover writes one), or a date stored in the saved files.

### [CONCERN] Task 51 says the key is read up front, but its own test needs a rerun to work without it

The first bullet reads the key "by one function" with no timing. Step 4 (line 102) removes both settings from the main `.env`. An implementation that reads the key at the start of every run will stop on a rerun after Step 4, which the test at line 109 forbids ("a rerun after that does not ask for it"). The task should say the key is read only when Step 2 makes a request, so a rerun with a checked copy reads no key.

### [CONCERN] Task 51 names an `eodhd` subcommand that no task builds

The fixtures are saved "by a subcommand `eodhd` of `cut_195_fixtures.py`". Files 2, 3 and 4 each have an explicit item to add their subcommand (file 2 line 50, file 3 line 50, file 4 line 51), and file 1 line 84 creates the script for them to extend. Task 51 has no such item. Add one, and say the subcommand imports the key and request functions from `scripts/cutover_195_remove.py`.

### [CONCERN] Task 49's `api_token` and `QuotaBucket` criteria have hits that no step names

Task 49 (line 75) and Task 52 (line 128) require `rg -i "eodhd\.com|api_token" src/` to find nothing. Task 34d (file 3 line 195) removes the `redact_token` import and its two calls, but not the comment `# api_token: redact before it reaches the log...` at line 173, directly above the call. No task in files 3-5 names that comment. Unless the stage 4 rewrite of this file removes it, the criterion fails. Task 49's `QuotaBucket` criterion (line 73) also hits `src/manta_trading/data/acquisition/outcomes.py:95`, a comment about "a fresh local QuotaBucket" that no text rule in Task 49 covers. Name both.

### [CONCERN] Task 52's test run omits two load tests this breakdown changes

Line 125 runs `test_167`, `test_189` and `test_922`. The design's stage 5 table (design line 653) changes `test/load/test_146_part1_nfrs.py` and `test_146_part2_nfrs.py`. Part 1 imports `QuotaBucket` at lines 36 and 133 and names `sp500-snapshot.txt` at lines 82 and 90, which Task 48 renames. Part 2 imports `QuotaBucket` at line 70. Task 49's rule covers the edits, but nothing runs these two files. Add them to the run.

### [CONCERN] Task 52 says "update the runbook" without naming one

`project-documents/user/runbooks/` holds runbooks 100 through 921. The design's list of documents to update (design lines 631-632) names `runbooks/100-production-operations.md`. Name that file here.

### [CONCERN] Six commit markers, one after every task

The markers at lines 56, 63, 77, 92, 117 and 132 follow each task. Markers belong at working, tested points, not after every task. Tasks 47 and 48 are small removals in one stage, and their test runs overlap. Merge them under one marker (line 63 goes, and line 56 covers both).

### [CONCERN] Task 49 bundles four jobs into one task

Task 49 removes the bucket from four callers (`cli/commands/data.py` alone has five separate blocks: lines 794-832, 1542-1655, 1909-1921, 1983-2005 and 3018-3038), deletes four modules and their constants, rewrites texts across `src/`, adds a column comment, and updates the stage 5 test sweep, which the design lists at about 20 files and the task covers by a rule. Split it: one task takes the bucket out of the callers and their tests, and a second deletes the client, the modules, the constants and the texts. Each leaves a tree that passes.

### [NOTE] Task 47 leaves a stale docstring

The docstring of `OVERVIEW_DB_CONNECT_TIMEOUT_SECONDS` calls the database "the database half of the overview's ten-second budget", a split that ends when the credit line goes. Task 47 deletes the account constant (line 271) but not this text.

### [NOTE] `QuotaWaitAborted` is not in any criterion

Three `except QuotaWaitAborted:` clauses (lines 439, 461 and 806) guard the bulk and per-symbol readers. Files 1 and 4 replace those readers, so the clauses should be gone by Task 49. Add `QuotaWaitAborted` to the criterion to confirm it.

### [NOTE] A rerun of cutover_180 reinstalls rather than refusing

Task 50 and the design say older cutovers "do not work" once the removed settings are in `REMOVED_SETTINGS`. `_is_installed` (lines 258-266) reads that list, so a rerun falls through to `step_install` → `install()` (lines 269-273). The installer then strips the production key before the stage 5 copy check. Before this slice, a later install commit already sends a rerun down that path, so the change adds little. Say what a rerun does, or exclude `MT_EODHD_API_KEY` from this check.

### [NOTE] CI does not run the load tests

CI runs `pytest test/unit -m "not database"` only. The 3.9 s status NFR (design lines 629-630) and the overview and operations tests are checked once here and not gated afterwards. This breakdown adds no load test, so the gating rule does not apply. Recorded for the PM.

### [NOTE] Task 52 asks for test names it does not give

Line 129 asks for passing tests for "volume after a split, a ticker change, the four spin-offs" to be "noted here by name", but names none. The spin-off test is in file 4 (line 97, CTVA, MSGK, ENVX, IP; fixtures at line 53). The agent should write the names it finds.

### [NOTE] Phase 7 item 3 is worded as an instruction

"EODHD's subscription has no use once that pass has run" is a fact, not a step. Cancelling a paid subscription is outside the agent's access, so the line should stay a note with no action attached.

### [PASS] Task 48's `_validate_credentials` and S&P 500 claims hold

The function has callers at lines 604, 804, 1793 and 1917. File 4 line 156 says that after stage 4 its only caller is `refresh-sp500`, so "whose last caller it is" holds. `config/lists/sp500.txt` has 503 symbols, as Task 48 expects.

### [PASS] Task 49's `redact_token` callers are all removed before it goes

The other callers are `symbol_list_update.py` (file 3 line 195), `credit_report.py` and `eodhd_account.py` (Task 47), and `reused_tickers.py` (stage 4). The claim holds.

### [PASS] Task 49's column comment target is correct

Migration 015 declares `eodhd_type`, `eodhd_exchange` and `delisted_at_eodhd` there, as Task 49 says.

### Run Digest

- Response length: 17731 chars
- Response is newline-free: no
- Tool calls made: 42
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 43
- Tokens — prompt / cached / cache write / completion / reasoning: 3140380 / 2903571 / 236771 / 161017 / not computed
- Duration: 633.1 s
- Cost: $0.61 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 18
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 18
- Finding-shaped matches — surviving validation: 18
