---
docType: review
layer: project
reviewType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
conventionsSource: none
projectRules: [general.md]
project: trading-data
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 9dbfc20282fbe1b2cb728f8d33c918b67697bc91
reviewedBlob: 372f371b50c87d37953f8a5961cca5b84d3ddab5
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 45
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md"
    chars: 11054
    sha256: b9bd485ed410ca7014db3c4b88fc4c7196745e65209622c2be35ecce51d1ea51
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 54782
    sha256: 311d091faf6d312dbf88136cb6372636959076c08442784a052a3f8a032299f3
    whole: true
filesRead:
  - ".git/HEAD"
  - ".git/worktrees/trading-data-api/HEAD"
  - ".git/worktrees/trading-data-par/HEAD"
  - "src/manta_trading/api/credit_report.py"
  - "src/manta_trading/api_server/routes/operations.py"
  - "src/manta_trading/api_server/models/operations.py"
  - "scripts/cutover_180_alpaca_minutes.py"
  - "test/unit/test_cutover_180.py"
  - "src/manta_trading/config/__init__.py"
  - "test/load/test_146_part1_nfrs.py"
  - "test/unit/api_server/test_app.py"
  - "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md"
searches:
  - "grep make_credit_executor|credit_executor|from_usage|read_credits|CreditsRecord in /home/manta/source/repos/manta/trading-data"
  - "grep EODHD_USER_ENDPOINT|EODHD_ACCOUNT_TIMEOUT_SECONDS|EODHD_DAILY_QUOTA|EODHD_PER_MINUTE_BURST|EODHD_EOD_CALL_COST|EODHD_BULK_EOD_BASE_COST|DAILY_BAR_REVISION_DAYS in /home/manta/source/repos/manta/trading-data"
  - "grep refresh.sp500|sp500-snapshot|refresh_sp500|sp500_snapshot in /home/manta/source/repos/manta/trading-data"
  - "grep redact_token|migrate_cold_start|probe_eodhd|eodhd_sync|eodhd_get|eodhd_account in /home/manta/source/repos/manta/trading-data"
  - "grep redact_token|migrate_cold_start|probe_eodhd|eodhd_sync|eodhd_get|eodhd_account|QUOTA_BUCKET_VAR|QuotaBucket|CallType in /home/manta/source/repos/manta/trading-data"
  - "grep MT_EODHD_|eodhd_api_key|eodhd_daily_limit|EODHD_API_KEY|SERVICE_ENV_REMOVED_KEYS|REMOVED_SETTINGS|env_remove_keys in /home/manta/source/repos/manta/trading-data"
  - "grep api_token|eodhd\\.com|eodhd_daily_limit|DAILY_BAR_REVISION_DAYS in /home/manta/source/repos/manta/trading-data/src"
  - "list_files .git/refs/heads/** in /home/manta/source/repos/manta/trading-data"
  - "list_files .git/worktrees/*/* in /home/manta/source/repos/manta/trading-data"
  - "list_files .env* in /home/manta/source/repos/manta/trading-data"
  - "list_files .git/packed-refs in /home/manta/source/repos/manta/trading-data"
  - "grep def read_history_weeks|def require_passed|def env_remove_keys|def redact_token|def make_credit_executor|def read_credits|def with_exchange|EODHD_ACCOUNT_TIMEOUT_SECONDS|EODHD_INDEX_EXCHANGE|EODHD_US_EXCHANGE in /home/manta/source/repos/manta/trading-data"
  - "grep 195|replace-eodhd|slice in /home/manta/source/repos/manta/trading-data/.git/packed-refs"
  - "grep credit|Credit|eodhd_account|eodhd_sync in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep SAFE|REMOVED|eodhd|EODHD|MT_|def test_|REMOVED_SETTINGS in /home/manta/source/repos/manta/trading-data/test/unit/test_cutover_180.py"
  - "list_files {src/manta_trading/api/polygon.py,src/manta_trading/data/polygon_session.py,src/manta_trading/data/acquisition/daemon/market_days.py,src/manta_trading/data/adjustment/providers/bulk_ca.py,scripts/cutover_195*.py,scripts/cutover_195_common.py,test/fixtures/eodhd,test/load/test_167_data_status_nfr.py,\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep CallType in /home/manta/source/repos/manta/trading-data"
  - "grep \\^[A-Z]|\"\\^|'\\^ in /home/manta/source/repos/manta/trading-data/src"
  - "list_files {test/unit/api_server/test_openapi_operations_schema.py,test/unit/api_server/test_api_docs.py,test/unit/api_server/test_operations_models.py,test/integration/test_operations_serving.py,test/integration/test_overview_gather.py,test/unit/api/test_credit_report.py,test/unit/api/test_eodhd_account.py,te\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep eodhd_type|eodhd_exchange|delisted_at_eodhd|def upgrade|015|MIGRATION_ID|^[A-Z_]+ =  in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep Task 1\\b|baseline|Baseline in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep CTVA|MSGK|ENVX|spin-off|spin_off|spin-offs in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep ^[A-Z] in /home/manta/source/repos/manta/trading-data/config/lists/sp500.txt"
  - "grep from manta_trading[.\\w]*\\.(eodhd_sync|quota|migrate_cold_start|eodhd_account|eodhd_ticker)\\b|manta_trading\\.(api\\.eodhd_sync|api\\.eodhd_account|data\\.acquisition\\.quota|data\\.quality\\.migrate_cold_start)|scripts/probe_eodhd|migrate_cold_start in /home/manta/source/repos/manta/trading-data"
  - "grep credit|Credit|eodhd|EODHD in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_openapi_operations_schema.py"
  - "grep 45a|corporate-actions\"|require_passed|\"\\{stamp\\}`|stamp.*=|\\{stamp\\} is|stamp is in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep existing test|Existing test|existing tests in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "list_files project-documents/user/runbooks/*.md in /home/manta/source/repos/manta/trading-data"
  - "list_files .github/workflows/*.{yml,yaml} in /home/manta/source/repos/manta/trading-data"
  - "grep \"084_|084_|^\\s*\"id\": \"08[0-9]_ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep load|pytest|ruff|mypy in /home/manta/source/repos/manta/trading-data/.github/workflows/ci.yml"
sectionsInDocument: 9
sectionsCovered: 9
effort: xhigh
turns: 46
promptTokens: 2043158
cachedTokens: 1845157
cacheWriteTokens: 197973
completionTokens: 149365
durationSeconds: 589.5
costUsd: 0.511211
costBasis: provider
runId: run-20261231-p5-1518ed2a
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: fail
    category: dependency-break
    summary: "Task 47 and Task 49 leave `credit_report.py` importing modules they delete"
    location: "src/manta_trading/api/credit_report.py:30"
  - id: F002
    severity: fail
    category: dependency-break
    summary: "Task 47 removes the executor that `api_server/app.py` imports, and doesn't name that file"
    location: "src/manta_trading/api_server/app.py:48"
  - id: F003
    severity: concern
    category: sequencing
    summary: "Commit markers after every task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:53"
  - id: F004
    severity: concern
    category: process
    summary: "The worktree `.env` decision has no step, and the design still describes the old setup"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:36"
  - id: F005
    severity: concern
    category: clarity
    summary: "Task 51 doesn't say which checkout supplies the key, or how the fixture step gets it"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:98"
  - id: F006
    severity: concern
    category: sequencing
    summary: "Phase 7 order and Step 5's health check contradict each other"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:97"
  - id: F007
    severity: concern
    category: sequencing
    summary: "Task 52's last success criterion can't pass inside this file"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:120"
  - id: F008
    severity: concern
    category: testing
    summary: "Task 51's tests leave the key gate and the ended-index path untested"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:101"
  - id: F009
    severity: concern
    category: coverage
    summary: "`sp500-snapshot` in `test_146_part1_nfrs.py` fails Task 49's rg"
    location: "test/load/test_146_part1_nfrs.py:82"
  - id: F010
    severity: note
    category: clarity
    summary: "Step 2's ticker rule uses `^TNX.US`, which no stored symbol has"
    location: "src/manta_trading/data/universe/rebuild.py:165"
  - id: F011
    severity: note
    category: clarity
    summary: "Step 3 reads the switch date from a file-name stamp whose format isn't given"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:95"
  - id: F012
    severity: note
    category: completeness
    summary: "Task 51 writes no run report"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:93"
  - id: F013
    severity: note
    category: clarity
    summary: "\"The runbook\" in Task 52 has eight candidates"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:113"
  - id: F014
    severity: note
    category: consistency
    summary: "The `projectState` claim can't be checked on this checkout"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:11"
  - id: F015
    severity: note
    category: consistency
    summary: "Task 47 says two constants are used only by `eodhd_account.py`, but the load tests use them too"
    location: "test/load/test_189_operations_nfr.py:49"
  - id: F016
    severity: note
    category: coverage
    summary: "The NFR is checked by one run, and CI runs no load tests"
    location: ".github/workflows/ci.yml:21"
  - id: F017
    severity: pass
    category: verification
    summary: "Claims checked and matching the code"
    location: "src/manta_trading/config/__init__.py:46"
---

# Review: tasks — slice 195

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Task 47 and Task 49 leave `credit_report.py` importing modules they delete

- Line 46 of the task deletes `api/eodhd_account.py`. `credit_report.py:30` imports `CreditUsage` and `fetch_credit_usage` from it. Unless the rewrite drops that import, the module fails to import at the Task 47 commit. The task doesn't require dropping it.
- `credit_report.py:31` imports `redact_token` from `api/eodhd_sync.py`. Task 49 deletes that module (line 65). Task 49's caller list (line 64) doesn't include `credit_report.py`, so at Task 49 `routes/operations.py:23` and `cli/commands/overview.py:25` fail on import.
- Task 47 says only that `read_credits` "reads no key, makes no call and returns the new text" (line 43). It doesn't say the helpers that use those imports go: `CREDITS_NO_KEY` (:43), `credits_unavailable` (:47), `CreditReport` (:52), `_redacted_stack` (:129), and the `redact_token` calls at :108 and :139.
- The leftovers also fail the file's own checks. The comments at :111–114 contain `api_token`, which Task 49's `rg -i "eodhd\.com|api_token" src/` (line 72) finds. The `"unavailable (MT_EODHD_API_KEY not configured)"` string at :43 matches Task 50's `rg "MT_EODHD_" src ...` (line 85).
- `cli/overview_types.py:20–22` and `:41` re-export `CREDITS_NO_KEY` and `credits_unavailable`. Task 47 names that file but not the re-exports.

Fix: Task 47 removes the two imports, the helpers above and the re-exports, and says so. Task 49 names `credit_report.py` as a caller it clears.

### [FAIL] Task 47 removes the executor that `api_server/app.py` imports, and doesn't name that file

- `app.py:48` imports `make_credit_executor`. `:147` creates `app.state.credit_executor` and `:176` shuts it down. Task 47 (line 44) removes both, but its file list (lines 42–46) omits `app.py`. The design names the file for stage 5 (design line 121). After the Task 47 commit, `app.py` fails to import and the API doesn't start.
- `app.py:113` comments on `eodhd_api_key`, which Task 50's `rg "eodhd_api_key|eodhd_daily_limit" src` (line 85) would find.
- The design's stage-end rule (design lines 141–143) requires an rg for deleted names. No rg line in the file covers `make_credit_executor`, `credit_executor`, `from_usage` or `CREDIT_EXECUTOR_THREADS` (`routes/operations.py:44`).
- `test/unit/api_server/test_app.py:348–409` also needs a change in Task 47. File 1's rule for existing tests (file 1 line 71) covers that, so it is not a separate finding.

Fix: add `app.py` to Task 47, and add an rg for the removed executor names to Task 47 or Task 52.

### [CONCERN] Commit markers after every task

Each of Tasks 47–52 ends with a `**Commit**:` line (lines 53, 60, 74, 87, 108, 123), which makes six commits. The markers belong at working, tested points, not after every task. The design says "Each stage ends at a commit of its own on the slice branch" (design line 554), which for this file means one commit. Keep the marker at Task 52, or at Task 49 and Task 52. Task 47's commit isn't a working point while the import finding above stands.

### [CONCERN] The worktree `.env` decision has no step, and the design still describes the old setup

- Line 36 decides that "the slice's worktree has an `.env` of its own, without the two settings." No task creates it. Task 50 is silent on the worktree.
- Task 52 requires `mt data migrate status` to start "in the worktree" (lines 117, 119). Design lines 172–174 say the checkout's `.env` is the one "the other worktree links to". If the worktree still links to it, the key is present and `mt` refuses to start (line 80).
- The decided note says "(the design is updated to match)", but the design still says "in the checkout" (design lines 683–684) and "in the existing checkout" (lines 607–608). It has no worktree `.env` text.

Fix: add a step that writes a worktree `.env` by value, with the two keys removed, before Task 50's tests. Do not edit through a link. Update design lines 172–174 and 683–684.

### [CONCERN] Task 51 doesn't say which checkout supplies the key, or how the fixture step gets it

The decided note (line 35) says the script reads the key "from the checkout's `.env`". Step 2 (line 93) and the key rule (line 98) don't say that. "The checkout" has no path, and the design doesn't give one either (design lines 765–766). The worktree has no key (line 36), so the script and the fixture step (line 100, live EODHD calls) must name the path they read. Name the file, the variable, and who runs it. If the file or key isn't available to the agent, say so and treat it as a BLOCKED credential need.

### [CONCERN] Phase 7 order and Step 5's health check contradict each other

- Step 5 (line 97) runs `sudo mt-run data health` and prints its rows right after the restart. The closing section (line 127) says to run it "after the next daily pass". The design walkthrough (design lines 677–679) runs it after each release.
- The closing section (line 127) reads "Release, `scripts/cutover_195_remove.py`", which suggests the release comes first. Step 4 (line 96) installs the release inside the script.
- The design's "services run without the key" criterion (design line 608) has no evidence until a daily pass has run.

Fix: state that the script installs the release (Step 4), that Step 5's health run is the restart check, and that the post-daily-pass run is the Phase 7 evidence for "services run without the key".

### [CONCERN] Task 52's last success criterion can't pass inside this file

Line 120 requires "No design success criterion is left without evidence," and points to production evidence "in Phase 7". Phase 7 starts after this file's commits (line 125). Line 121 requires all five files to be checked off before the Task 52 commit. As written, Task 52 can't be checked off inside the file. Split the criterion. The test-level evidence can stay in Task 52: volume after a split, a ticker change, and the four spin-offs. File 4 covers the spin-offs (file 4 Task 36, lines 49–50 and 92). The production evidence moves to the Phase 7 list (line 127).

### [CONCERN] Task 51's tests leave the key gate and the ended-index path untested

- **Step 1 (line 92):** it is the only check before the key and the client go, and the removal is forward only. No test covers its four refusals: `require_passed("corporate-actions")`, the backup folder, the `provider-compare` cron line, and `read_history_weeks` (`data/acquisition/alpaca_minutes/plan.py:106`).
- **Ended-index test (line 104):** "an ended one whose file reaches its `delisted_date` passes" can't run from the two saved answers (line 100), which are one index EODHD still updates and one unknown symbol. Add a third answer, or state how a derived answer is built.
- **Unknown index (line 95):** Step 3 writes it to a list. The fixture exists (line 100), but no test covers the branch.
- **`--dry-run` (line 99):** no test.
- **"cut to 20 rows" (line 100):** it doesn't say which rows. The "reaches the switch" check needs the newest rows.

### [CONCERN] `sp500-snapshot` in `test_146_part1_nfrs.py` fails Task 49's rg

Task 49's success criterion (line 70) expects `rg ... refresh.sp500|sp500-snapshot ... test` to find nothing. `test_146_part1_nfrs.py:82` and `:90` write and reference a temporary `sp500-snapshot.txt`. Task 48 names only the `refresh-sp500` cases (line 58), so nothing renames the fixture. Task 49 already edits this file for QuotaBucket, so add a rename to a neutral name, or drop the string from the rg.

### [NOTE] Step 2's ticker rule uses `^TNX.US`, which no stored symbol has

Index rows get `X.INDX` (`rebuild.py:165`; `data/eodhd_ticker.py:16`). Stocks get `.US` (`rebuild.py:182`). Step 2 selects only index rows (line 93), so the `.US` branch never runs, and `^TNX.US` appears nowhere in `src`. Drop the example. Define "index row" by `eodhd_type` = INDEX and `eodhd_exchange` = INDX, since "exchange is not CALC" would also select stock rows.

### [NOTE] Step 3 reads the switch date from a file-name stamp whose format isn't given

Step 3 compares each kept index with "the date in the name of `195-ended-indexes-{stamp}.csv`". The design gives only `{stamp}` (design line 549). Name the field to read, such as the switch date in the stage 2 report, and say how to parse it.

### [NOTE] Task 51 writes no run report

The design says each run leaves a report in `project-documents/user/notes/` (design lines 542–543), and file 1 (line 284) makes that the `require_passed` mechanism. Task 51 writes none. No later stage reads it, so this is only a record gap. Add a report line so the removal is on record.

### [NOTE] "The runbook" in Task 52 has eight candidates

`project-documents/user/runbooks/` holds eight files. The design names `100-production-operations.md` (design lines 616–617). Name the file in Task 52.

### [NOTE] The `projectState` claim can't be checked on this checkout

The checkout is on `main`. No `195` branch appears in `.git` refs or `packed-refs`. On `main`, `data/adjustment/providers/bulk_ca.py` exists, `daily.py:714` and `:893` still build EODHD URLs, `api/polygon.py` is absent, and no `scripts/cutover_195_*.py` exists. The claim that files 1 to 4 are done may hold on the slice branch. I couldn't check it here.

### [NOTE] Task 47 says two constants are used only by `eodhd_account.py`, but the load tests use them too

`EODHD_ACCOUNT_TIMEOUT_SECONDS` is also imported by `test_189_operations_nfr.py:49` and `:238`, and by `test_922_overview_nfr.py:179–182`. Task 47 names both load tests (line 51), so the result is fine. The claim on line 46 is wrong.

### [NOTE] The NFR is checked by one run, and CI runs no load tests

Task 52 runs `test_167_data_status_nfr.py` once (line 116). CI runs only `pytest test/unit -m "not database"`. The design asks that the file "still passes" (design lines 614–615), and one run meets that. If the file counts the run as a load-test task, the CI-gating rule applies and no gate exists. Decide, and say so in Task 52.

### [PASS] Claims checked and matching the code

- Migration 015 declares the three columns, as Task 49 says (`market/schema/migrations/minute.py:1459–1461`).
- `REMOVED_SETTINGS` (`config/__init__.py:46–50`) and `SERVICE_ENV_REMOVED_KEYS` (`deploy/lib/service_env.sh:30`) exist. The installer already uses the list (`service_env.sh:57`), and `test_install_production.py:171` pins the two equal.
- `env_remove_keys <file> <owner> KEY…` matches Task 51's usage (`deploy/lib/env_add_keys.sh:13`, `:121`).
- `read_history_weeks` exists (`alpaca_minutes/plan.py:106`). `config/lists/sp500.txt` has 503 entries, as Task 48 says.
- The spin-off evidence Task 52 cites is in file 4 (Task 36). Task 1's baseline exists in file 1 (line 76).

### Run Digest

- Response length: 18163 chars
- Response is newline-free: no
- Tool calls made: 45
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 46
- Tokens — prompt / cached / cache write / completion / reasoning: 2043158 / 1845157 / 197973 / 149365 / not computed
- Duration: 589.5 s
- Cost: $0.51 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 17
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 17
- Finding-shaped matches — surviving validation: 17
