---
docType: review
layer: project
reviewType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
targetKind: slice
rulesSource: project
conventionsSource: none
projectRules: []
project: trading-data
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 304a5723bbeefbeac75176e433ab0538ca0fde85
reviewedBlob: 674da48bdb220edccfd2be285885802a79328b36
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 66
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md"
    chars: 15017
    sha256: a28cd5bb592087d7ea84c48822dff03bd8315e14561b3ee1210c192eac1ad4e3
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 60178
    sha256: a566c60c938888b43a0cf1c8c3da144371af0f2d4be123a8917eb193ec2b32f3
    whole: true
filesRead:
  - ".git/worktrees/trading-data-api/HEAD"
  - ".git/worktrees/trading-data-par/HEAD"
  - ".git/worktrees/trading-data-api/gitdir"
  - ".git/worktrees/trading-data-par/gitdir"
  - "src/manta_trading/api_server/app.py"
  - "src/manta_trading/api_server/routes/operations.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/cli/rendering/overview.py"
  - "src/manta_trading/api_server/models/operations.py"
  - "src/manta_trading/logging.py"
  - "src/manta_trading/data/lists.py"
  - "config/symbol-lists.yaml"
  - "src/manta_trading/api/credit_report.py"
  - "test/integration/data/test_tick_overview.py"
  - "deploy/lib/env_add_keys.sh"
searches:
  - "grep credit_executor|CREDIT_EXECUTOR|make_credit_executor|from_usage|CreditUsage|CreditReport|CREDITS_NO_KEY|credits_unavailable|read_credits|credit_report|eodhd_account|NO_CREDITS|CreditsResponse|CreditsRecord|_credits_text|fetch_credits|credits_error|credits_text in /home/manta/source/repos/manta/trading-data"
  - "grep eodhd_api_key|eodhd_daily_limit|MT_EODHD_|REMOVED_SETTINGS|SERVICE_ENV_REMOVED_KEYS|env_remove_keys in /home/manta/source/repos/manta/trading-data"
  - "grep QuotaBucket|QUOTA_BUCKET_VAR|CallType|QuotaWaitAborted|eodhd_get|eodhd_sync|redact_token|migrate_cold_start|probe_eodhd|refresh.sp500|sp500-snapshot|api/quota|acquisition\\.quota|acquisition import quota in /home/manta/source/repos/manta/trading-data"
  - "grep EODHD_[A-Z_]+ in /home/manta/source/repos/manta/trading-data"
  - "grep credit_executor|CREDIT_EXECUTOR|make_credit_executor|from_usage|CreditUsage|CreditReport|CREDITS_NO_KEY|credits_unavailable|read_credits|credit_report|eodhd_account|NO_CREDITS|CreditsResponse|CreditsRecord|_credits_text|fetch_credits|credits_error|credits_text|eodhd_api_key|OVERVIEW_DB_CONNECT|EODHD\u2026 in /home/manta/source/repos/manta/trading-data/src"
  - "grep credit_executor|CREDIT_EXECUTOR|make_credit_executor|from_usage|CreditUsage|CreditReport|CREDITS_NO_KEY|credits_unavailable|read_credits|credit_report|eodhd_account|NO_CREDITS|CreditsResponse|CreditsRecord|_credits_text|fetch_credits|credits_text|eodhd_api_key|EODHD_USER_ENDPOINT|EODHD_ACCOUNT_TIMEO\u2026 in /home/manta/source/repos/manta/trading-data/test"
  - "grep EODHD_[A-Z_]+|eodhd_api_key|eodhd_daily_limit|MT_EODHD_|eodhd\\.com|api_token|redact_token|eodhd_get|sp500|refresh-sp500|QuotaBucket|QUOTA_BUCKET in /home/manta/source/repos/manta/trading-data/src"
  - "grep EODHD_[A-Z_]+|eodhd_api_key|eodhd_daily_limit|MT_EODHD_|eodhd\\.com|api_token|redact_token|eodhd_get|eodhd_sync|sp500-snapshot|refresh-sp500|migrate_cold_start|probe_eodhd|QuotaBucket|QUOTA_BUCKET in /home/manta/source/repos/manta/trading-data/scripts"
  - "list_files * in /home/manta/source/repos/manta"
  - "list_files .git/worktrees/*/HEAD in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/user/tasks/195-tasks* in /home/manta/source/repos/manta/trading-data"
  - "grep 195|replace-eodhd in /home/manta/source/repos/manta/trading-data/.git/packed-refs"
  - "list_files **/*195* in /home/manta/source/repos/manta/trading-data/.git/refs"
  - "list_files src/manta_trading/data/polygon_session.py in /home/manta/source/repos/manta/trading-data"
  - "list_files scripts/cutover_195* in /home/manta/source/repos/manta/trading-data"
  - "grep QuotaBucket|QUOTA_BUCKET_VAR|CallType|QuotaWaitAborted|eodhd_get|eodhd_sync|redact_token|migrate_cold_start|probe_eodhd|sp500-snapshot|refresh.sp500|_validate_credentials in /home/manta/source/repos/manta/trading-data/src"
  - "grep eodhd\\.com|api_token in /home/manta/source/repos/manta/trading-data/src"
  - "grep MT_EODHD_API_KEY|eodhd_api_key|MT_EODHD_DAILY_LIMIT|eodhd_daily_limit in /home/manta/source/repos/manta/trading-data/test"
  - "grep sp500|refresh-sp500|refresh_sp500 in /home/manta/source/repos/manta/trading-data/test"
  - "grep EODHD_USER_ENDPOINT|EODHD_ACCOUNT_TIMEOUT|OVERVIEW_DB_CONNECT|EODHD_DAILY_QUOTA|EODHD_PER_MINUTE|EODHD_EOD_CALL|EODHD_BULK_EOD|EODHD_[A-Z_]+  in /home/manta/source/repos/manta/trading-data/test"
  - "grep DAILY_BAR_REVISION_DAYS|EODHD|eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep REMOVED|removed setting|removed_settings|_REMOVED in /home/manta/source/repos/manta/trading-data/src/manta_trading/config"
  - "grep ^EODHD_[A-Z_]+\\s*[:=] in /home/manta/source/repos/manta/trading-data/src"
  - "grep read_history_weeks|require_passed|cut_195_fixtures|cutover_195_common in /home/manta/source/repos/manta/trading-data"
  - "grep require_passed|cutover_195_common|cut_195_fixtures|test/fixtures/eodhd|read_history_weeks in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep ^### Task (34d|45a|1|34)[:\\s]|^### Task 4[0-9][a-z]?:|^### Task [1-9][0-9]?[a-z]?: in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep Task 34d|Task 45a|\\*\\*Task 34d|### Task 34|### Task 45|### Task 1:|redact_token|redact in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep Settings|database_url|DB_URL|db_url|timescale_db_url in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep def read_history_weeks|def require_passed|def polygon_session|def env_remove_keys|^env_remove_keys\\(\\) in /home/manta/source/repos/manta/trading-data"
  - "list_files scripts/cutover* in /home/manta/source/repos/manta/trading-data"
  - "grep Settings|DB_URL|database_url|environ|dotenv|\\.env in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep credit|Credit in /home/manta/source/repos/manta/trading-data/test"
  - "grep cold_start|migrate_cold in /home/manta/source/repos/manta/trading-data/test"
  - "list_files {scripts/dump_openapi.py,docs/api/reference.md,docs/api/agents.md,docs/api/openapi.json,test/load/test_167_data_status_nfr.py,test/integration/test_migrations_046_047.py,test/unit/api_server/test_api_docs.py,test/unit/api_server/test_openapi_operations_schema.py,test/fixtures/eodhd,scripts/probe_eod\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep credit|Credit in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_openapi_operations_schema.py"
  - "grep credit|Credit in /home/manta/source/repos/manta/trading-data/test/integration/data/test_tick_overview.py"
  - "grep credit|Credit|migrate_cold_start in /home/manta/source/repos/manta/trading-data/test/integration"
  - "list_files test/fixtures/eodhd/* in /home/manta/source/repos/manta/trading-data"
  - "grep eodhd_daily_limit|delisted_at_eodhd|015 in /home/manta/source/repos/manta/trading-data/src"
  - "grep basicConfig|setup_logging|logging\\.(INFO|DEBUG) in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep credit|Credit in /home/manta/source/repos/manta/trading-data/README.md"
  - "grep instruments_lifecycle|lifecycle columns|eodhd_daily_limit in /home/manta/source/repos/manta/trading-data/src"
  - "list_files src/manta_trading/market/schema/migrations/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep app\\.state\\.settings|state\\.settings in /home/manta/source/repos/manta/trading-data/src"
  - "grep sp500 in /home/manta/source/repos/manta/trading-data/config"
  - "grep ^[A-Z0-9][A-Z0-9.\\-]*$ in /home/manta/source/repos/manta/trading-data/config/lists/sp500.txt"
  - "grep ^#+ .*(EODHD|Backfill|backfill|[Rr]efetch|[Cc]onstants|[Ll]imitations) in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-arch.data-quality-operations.md"
  - "grep MT_EODHD|ApiKeyAuthStrategy in /home/manta/source/repos/manta/trading-data/src"
sectionsInDocument: 10
sectionsCovered: 3
sectionsNotCovered:
  - "Task 47: The credits report nothing (effort 2)"
  - "Task 48: The S&P 500 snapshot goes (effort 1)"
  - "Task 49a: Nothing takes a quota bucket any more (effort 2)"
  - "Task 49b: The quota code and the client go (effort 2)"
  - "Task 50: The key and the last settings go (effort 2)"
  - "Task 51: The last copy and the cutover (effort 3)"
  - "Task 52: Close the slice (effort 2)"
effort: xhigh
turns: 67
promptTokens: 3604417
cachedTokens: 3367823
cacheWriteTokens: 236548
completionTokens: 162675
durationSeconds: 638.9
costUsd: 0.628725
costBasis: provider
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: spec-gap
    summary: "Unknown-index rule in Step 3 contradicts Step 2 and has no classification"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:110"
  - id: F002
    severity: concern
    category: spec-gap
    summary: "Step 3's switch-date rule points at a name with no date"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:110"
  - id: F003
    severity: concern
    category: security
    summary: "No guard stops the key leaking through a traceback"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:113"
  - id: F004
    severity: concern
    category: coverage
    summary: "The cutover writes no report"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:106"
  - id: F005
    severity: concern
    category: sizing
    summary: "Task 51 is too large for one task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:103"
  - id: F006
    severity: concern
    category: test-coverage
    summary: "Steps 4 and 5 have no tests of their own"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:111"
  - id: F007
    severity: concern
    category: test-coverage
    summary: "An overview test breaks under Task 47 and no rule names it"
    location: "test/integration/data/test_tick_overview.py:94"
  - id: F008
    severity: note
    category: cleanup
    summary: "Task 47 leaves dead state and stale text the task doesn't name"
    location: "src/manta_trading/api_server/app.py:116"
  - id: F009
    severity: note
    category: accuracy
    summary: "Task 50 gives no call form for `env_remove_keys`"
    location: "deploy/lib/env_add_keys.sh:13"
  - id: F010
    severity: note
    category: accuracy
    summary: "Task 48's \"last caller\" claim holds only after file 4"
    location: "src/manta_trading/cli/commands/data.py:370"
  - id: F011
    severity: note
    category: accuracy
    summary: "Task 49b's list of `redact_token` callers is incomplete"
    location: "src/manta_trading/api/eodhd_sync.py:40"
  - id: F012
    severity: note
    category: test-coverage
    summary: "A test the rg criterion forces to change is named by no rule"
    location: "test/unit/cli/commands/test_data_ca.py:312"
  - id: F013
    severity: note
    category: clarity
    summary: "Task 49a's conditional on `QuotaWaitAborted` clauses"
    location: "src/manta_trading/data/acquisition/daemon/daily.py:439"
  - id: F014
    severity: note
    category: accuracy
    summary: "The cutover script must not call `Settings()` before Step 4"
    location: "src/manta_trading/config/__init__.py:109"
  - id: F015
    severity: note
    category: scope
    summary: "CHANGELOG.md is not in the design's list of documents to update"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:131"
  - id: F016
    severity: note
    category: coverage
    summary: "Phase 7 evidence omits six index checks the design names"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:146"
  - id: F017
    severity: note
    category: scope
    summary: "Subscription cancellation is an action for a person"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:150"
  - id: F018
    severity: pass
    category: accuracy
    summary: "Task 47 and 48 targets match the code"
    location: "src/manta_trading/api_server/routes/operations.py:55"
  - id: F019
    severity: pass
    category: accuracy
    summary: "Cross-file references resolve"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:202"
  - id: F020
    severity: pass
    category: sequencing
    summary: "Task order holds"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:66"
---

# Review: tasks — slice 195

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Unknown-index rule in Step 3 contradicts Step 2 and has no classification

Step 2 (line 108) saves one file per index. Step 3 (line 110) requires "a file for every index", then says an index EODHD "no longer knows" goes to a list instead. The task never says what that answer looks like (status, body), or how it differs from a refused request, which must stop the script (line 123). The test (line 121) and fixture (line 115) assume a shape nobody defines. The ticker rule (line 109) sends `.INDX` symbols as stored and everything else as `{symbol}.US`, with `^TNX.US` as the example. The task does not say whether stored index symbols without `.INDX` exist. If one does, its request asks EODHD for a ticker it does not know, Step 3 lists it and passes, and the "final" copy silently lacks that index before EODHD is removed. The design (line 806) gives one call per stored index and does not define the mapping either.

### [CONCERN] Step 3's switch-date rule points at a name with no date

Line 110 checks a kept index against "the last session before the date in the name of `195-ended-indexes-{stamp}.csv`". That file's name carries the run's UTC stamp (`%Y%m%dT%H%M%SZ`, design lines 367 and 583), not the switch date. The file holds each index's end date, not the switch. The task needs to name where the switch date comes from, such as the stage-2 report or a date the script records.

### [CONCERN] No guard stops the key leaking through a traceback

Line 113 says errors "name the symbol and the status, never the address". Nothing stops the key leaving through an exception chain. httpx's status error message carries the full URL with `api_token`, and a `raise ... from exc` or an uncaught traceback prints it. This repo has already hit that: `src/manta_trading/api/credit_report.py:109-114` documents a traceback whose last line showed the raw `api_token`, and `_redacted_stack` was written to fix it. Task 47 deletes that code, so the lesson goes with it. Task 51 should say how the request's exception is caught and re-raised (for example `from None`, or only the status and symbol kept), and its test should check the traceback text as well as stdout.

### [CONCERN] The cutover writes no report

The design says "Each run leaves a report in `project-documents/user/notes/`" (design lines 575–577). File 1 defines the shared report writer, with `remove` as this stage's name (`195-tasks...-1.md:283`). Task 51 never writes `{stamp}-195-remove-cutover.md` with PASS or FAIL, and no test checks for one. It should call the shared writer at the end of each run, including the failure path.

### [CONCERN] Task 51 is too large for one task

One task holds the key reader, a five-step script (a copy, checks, a `.env` edit and a service restart), a dry run, a new subcommand in another script, three live fixtures with a README, and eleven test bullets. It also has no success-criteria block. Split it: 51a covers the key function, Steps 1–3, the fixtures and their tests, all testable from fixtures. 51b covers Steps 4–5 with their tests and the report. File 4 already splits its cutover this way (45a–45d).

### [CONCERN] Steps 4 and 5 have no tests of their own

The test list (lines 116–124) covers Steps 1–3 and the key-order rule. Nothing tests Step 4's edit of the main `.env` (both settings removed, other lines kept, release installed) or Step 5 (timers released, `mt data migrate status` and `mt-run data health` run, rows printed). Step 4 removes the only key, so it needs a test that reads the `.env` afterwards and a rerun that releases the timers after a kill in Step 5.

### [CONCERN] An overview test breaks under Task 47 and no rule names it

Line 94 asserts `"EODHD credits" in text.stdout`. Task 47 removes that line (task file lines 46 and 54). The glob on task file line 55 (`test_overview*.py`) does not match `test_tick_overview.py`, and the rg criteria (line 57) do not search for "EODHD credits". Add this file to the rule, with the assertion changed to "no EODHD credits line", as Task 47's own "Test it" asks.

### [NOTE] Task 47 leaves dead state and stale text the task doesn't name

`app.state.settings` has one reader, `routes/operations.py:159` in `get_credits`, which Task 47 rewrites, so the assignment becomes dead. Task 47 removes the comment on it but not the assignment. Also stale: the `OverviewResponse.from_overview` docstring (`api_server/models/operations.py:137-139`) still says the model carries `credits` and `credits_text`; the docstring at `cli/commands/overview.py:187`; and imports that go unused in `routes/operations.py:17` (ThreadPoolExecutor), `:23` (read_credits) and `:26` (CreditsRecord). Task 52's lint catches the imports.

### [NOTE] Task 50 gives no call form for `env_remove_keys`

Task 50 (line 91) says "with `env_remove_keys` (Task 45a)". It is a shell function with signature `env_remove_keys <file> <owner> KEY [KEY ...]` (lines 13 and 121). The owner is `$USER` (design line 180). File 4's Task 45a calls it as `bash -c '. deploy/lib/env_add_keys.sh && env_remove_keys …'`. Task 50 should give the same form.

### [NOTE] Task 48's "last caller" claim holds only after file 4

`_validate_credentials` has four callers on `main`: data.py:604, 804, 1793 (the refresh-sp500 command) and 1917. The claim that refresh-sp500 is the last caller holds only once file 4 moves the other three commands to Polygon's or Alpaca's keys (design line 121). I could not check that here.

### [NOTE] Task 49b's list of `redact_token` callers is incomplete

Line 78 names two callers. `api/eodhd_account.py:20,86,99` also imports it (that module goes in Task 47), and `data/universe/reused_tickers.py:25,55` (goes in file 4). The rg criterion on line 82 would still catch any leftover, so only the wording is off.

### [NOTE] A test the rg criterion forces to change is named by no rule

This test imports `EODHD_BULK_EOD_BASE_COST`, which Task 49b deletes. The criterion on line 83 requires no `EODHD_BULK` match in `test/`, so the test must change. No rule names it, and the design gives it to stage 4 (design line 665). Name it, or confirm file 4 removes it.

### [NOTE] Task 49a's conditional on `QuotaWaitAborted` clauses

Line 68 says the `except QuotaWaitAborted` clauses in `daily.py` go "if stage 4 has left one". On `main` there are three (lines 439, 461, 806). The rg criterion on line 71 enforces removal, so the conditional adds nothing. List them, or say all of them go.

### [NOTE] The cutover script must not call `Settings()` before Step 4

`reject_removed_settings` runs inside `Settings.__init__` (line 149). While the main `.env` still holds `MT_EODHD_API_KEY`, which it does until Step 4, any `Settings()` call fails. Step 1 needs the database URL for `read_history_weeks`. The shared helper reads `.env` as text (`scripts/cutover_common.py`), but the cutovers `cutover_083` and `cutover_174` call `Settings()` and predate the refusal. Task 51 should say the script gets the URL through `cutover_195_common`'s text read.

### [NOTE] CHANGELOG.md is not in the design's list of documents to update

The design's update list (design lines 651–652) has four documents, not `CHANGELOG.md`. Keep it only if the slice convention requires an entry.

### [NOTE] Phase 7 evidence omits six index checks the design names

The design's success criterion (design lines 633–634) names `VIX`, `NDX`, `GSPC`, `DJI`, `TNX` and `DXY` as indexes that must be in `sources.yaml`. Phase 7 checks only "no active index without a line" (line 149), which covers them only if they are active. Name them.

### [NOTE] Subscription cancellation is an action for a person

Line 150 says the subscription "has no use" once the pass has run. Cancelling a paid subscription is an action outside the repo that the plan doesn't need in order to finish. It is informational, so this is a note rather than a step.

### [PASS] Task 47 and 48 targets match the code

The following exist as the tasks describe: `make_credit_executor` (line 55), `CREDIT_EXECUTOR_THREADS` (44), `get_credits` (136–180), `api/credit_report.py`, `api/eodhd_account.py`, and the importers listed in design lines 159–161. `CreditsRecord.from_usage` (`models/operations.py:213`) and `CreditsResponse`'s `error` field exist. The overview JSON has both `credits` and `credits_text` keys (`cli/rendering/overview.py:362`, `:372`). The constants (`constants.py:249`, `:271`, `:279`) and `refresh-sp500` (`cli/commands/data.py:1778`) match. `config/lists/sp500.txt` has 503 entries. `test_146_part1_nfrs.py` names `sp500-snapshot.txt` (lines 82 and 90).

### [PASS] Cross-file references resolve

Task 34d exists in file 3 (line 202) and removes `redact_token` from `symbol_list_update.py` (line 208). Task 45a exists in file 4 (line 225). `cut_195_fixtures.py` and `cutover_195_common.py` with `require_passed` are created in file 1 (lines 85, 281, 288). `read_history_weeks` exists (`src/manta_trading/data/acquisition/alpaca_minutes/plan.py:106`). `REMOVED_SETTINGS` (`config/__init__.py:46`), `SERVICE_ENV_REMOVED_KEYS` (`deploy/lib/service_env.sh:30`) and `env_remove_keys` (`deploy/lib/env_add_keys.sh:121`) exist. Migration 015 is in `market/schema/migrations/minute.py:1448`, as Task 49b says.

### [PASS] Task order holds

49a precedes 49b, and `QUOTA_BUCKET_VAR` stays until the client goes. Tasks 47 and 48 remove the `redact_token` and `eodhd_api_key` readers that 49b and 50 need gone. The `eodhd_api_key` settings field (`config/__init__.py:158`) goes in 50, after its readers in 47, 48 and 49b. The remaining readers are stage-4 files. No circular dependency. The commit markers sit at 48, 49a, 49b, 50, 51 and 52, each after a state the task's tests cover.

### Run Digest

- Response length: 20407 chars
- Response is newline-free: no
- Tool calls made: 66
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 67
- Tokens — prompt / cached / cache write / completion / reasoning: 3604417 / 3367823 / 236548 / 162675 / not computed
- Duration: 638.9 s
- Cost: $0.63 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 20
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 20
- Finding-shaped matches — surviving validation: 20
