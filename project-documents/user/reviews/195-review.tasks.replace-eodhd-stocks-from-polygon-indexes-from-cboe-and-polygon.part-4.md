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
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 9dbfc20282fbe1b2cb728f8d33c918b67697bc91
reviewedBlob: b90956605fe1fa8639b7f028344f0d2f30528a87
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 83
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md"
    chars: 19582
    sha256: 5b8e4456ebd826d2d41bb163e9970cd1c6b5addf292e9d9414fce14204888334
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 54782
    sha256: 311d091faf6d312dbf88136cb6372636959076c08442784a052a3f8a032299f3
    whole: true
filesRead:
  - ".git/packed-refs"
  - "scripts/cutover_180_alpaca_minutes.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "deploy/lib/env_add_keys.sh"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/data/adjustment/dividend_refresh.py"
  - "src/manta_trading/data/adjustment/traded_bars.py"
  - "src/manta_trading/data/adjustment/k_factor.py"
  - "src/manta_trading/data/adjustment/split_refresh.py"
  - "src/manta_trading/data/adjustment/ingest.py"
searches:
  - "list_files scripts/*195* in ."
  - "list_files src/manta_trading/adjustment/**/*.py in ."
  - "list_files src/manta_trading/market/schema/migrations/*.py in ."
  - "list_files src/manta_trading/universe/*.py in ."
  - "list_files src/manta_trading/data/base/exchange_codes.py in ."
  - "list_files src/manta_trading/**/split_evidence.py in ."
  - "list_files **/*195* in /home/manta/source/repos/manta/trading-data/scripts"
  - "list_files src/manta_trading/data/adjustment/**/*.py in ."
  - "list_files src/manta_trading/data/universe/*.py in ."
  - "list_files src/manta_trading/data/base/exchange*.py in ."
  - "list_files src/manta_trading/data/acquisition/**/*.py in ."
  - "list_files deploy/lib/*.sh in ."
  - "list_files .git/refs/heads/** in ."
  - "list_files src/manta_trading/data/base/*.py in ."
  - "list_files src/manta_trading/data/*.py in ."
  - "list_files src/manta_trading/api/polygon*.py in ."
  - "list_files scripts/*.py in ."
  - "grep 195|cut_195|cutover_195 in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep __bulk_ca__ in /home/manta/source/repos/manta/trading-data/src"
  - "grep eodhd_get in /home/manta/source/repos/manta/trading-data/src"
  - "grep def read_history_weeks|def require_passed|def env_remove_keys|env_remove_keys\\(\\) in /home/manta/source/repos/manta/trading-data"
  - "grep REMOVED_SETTINGS|SERVICE_ENV_REMOVED_KEYS|MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER in /home/manta/source/repos/manta/trading-data"
  - "grep eodhd_ticker|eodhd_symbol_list_client|reused_tickers|populate_delisted_dates|exchange_codes in /home/manta/source/repos/manta/trading-data"
  - "grep ca_update_due|_advance_ca_sentinel|run_ca_update|max_credits|max-credits|CA_UPDATE_SENTINEL_SYMBOL|CORPORATE_ACTIONS_WINDOW|PRICE_CHECK_SYMBOLS_PER_DAY in /home/manta/source/repos/manta/trading-data/src"
  - "grep FOREIGN_DIVIDEND_AGREES|SWITCH_EVIDENCE_MORNINGS|SPLIT_REFRESH_|DIVIDEND_REFRESH_|CORPORATE_ACTIONS_WINDOW|POLYGON_LOCK_KEY|polygon_session in /home/manta/source/repos/manta/trading-data/src"
  - "grep _validate_credentials|MT_EODHD_API_KEY|eodhd_api_key in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep def run_daily_cycle|def run_daily_refetch|def _refresh_histories|def refresh_splits|def refresh_dividends|def _loop|def _run_bulk|def _run_per_symbol|MT_EODHD_API_KEY|eodhd_api_key in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def pull|def _pull|pull_1d|MT_EODHD|eodhd_api_key|_validate in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep _validate_credentials in /home/manta/source/repos/manta/trading-data"
  - "grep \\b08[34]\\b|migration_id|MIGRATION_ID|\"0(7[89]|8[0-9])\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep splits|dividends in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/refresh_queue.py"
  - "grep \"0[0-9]{2}_[a-z_]+\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "list_files src/manta_trading/cli/commands/health*.py in ."
  - "grep health_rounds|refresh_queue|SPLITS\\b|DIVIDENDS\\b|Round\\( in /home/manta/source/repos/manta/trading-data/test"
  - "list_files test/**/{test_split_refresh,test_price_check,test_data_ca,test_ca_update,test_runner_ca_update,test_runner_histories,test_data_pull,test_daily,test_daily_resume_behavior,test_daily_completion_flag,test_runner_pass_runs,test_runner_idle_hook,test_runner_idle_reason,test_runner_symbol_list,test_stop_w\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep \"(0[6-9][0-9]|1[0-9][0-9])_[a-z_0-9]+\"|\"tick_0[0-9]{2}|\"kalshi_0[0-9]{2} in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep splits|dividends|SPLITS|DIVIDENDS|eodhd in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_health_rounds.py"
  - "grep health_rounds|\"splits\"|\"dividends\"|SPLITS|DIVIDENDS in /home/manta/source/repos/manta/trading-data/test"
  - "grep MIGRATION_ID|MIGRATION_TRACK in /home/manta/source/repos/manta/trading-data/scripts/cutover_180_alpaca_minutes.py"
  - "grep _setup_cagg_columnstore|\"08[0-9]_|\"0[89][0-9]_|def migrate\\(|def _migrate_daily|track in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/runner.py"
  - "grep class TradedBarsClient|class RetryPolicy|async def fetch|def fetch\\(|APCA|headers|next_page_token|ALPACA_KEY|APCA-API in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/traded_bars.py"
  - "grep class Split|class Dividend|class RetryPolicy|class TradedBarsClient in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep INSERT INTO|ON CONFLICT|source|def upsert|def _upsert|split_store in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/dividend_refresh.py"
  - "grep INSERT INTO|ON CONFLICT|split_store|def _store|def upsert|def write in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment"
  - "grep cut_195_fixtures|cutover_195_common|exchange_codes|split_store|polygon_session in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep reused_tickers|populate_delisted|eodhd_symbol_list_client|populate-delisted|daily/providers|acquisition/daily/provider|providers/_http|eodhd_ticker\\.py in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "list_files * in /data/provider-compare"
  - "list_files * in /home/manta/provider-compare"
  - "grep DailyProviderName|daily_provider\\b|corporate_actions_provider|CorporateActionsProviderName|build_daily_provider|build_corporate_actions_provider in /home/manta/source/repos/manta/trading-data"
  - "grep fetch_with_retry|providers\\._http|adjustment\\.providers|from manta_trading\\.data\\.adjustment\\.providers in /home/manta/source/repos/manta/trading-data"
  - "grep test_167|test/load in /home/manta/source/repos/manta/trading-data/.github"
  - "grep ca update|max-credits|EODHD credit|credits in /home/manta/source/repos/manta/trading-data/README.md"
  - "list_files test/load/test_167*.py in /home/manta/source/repos/manta/trading-data"
  - "grep load|nfr|NFR in /home/manta/source/repos/manta/trading-data/scripts/run_tests.py"
  - "list_files .github/**/*.{yml,yaml} in /home/manta/source/repos/manta/trading-data"
  - "grep alpaca|ALPACA|eodhd_api_key|api_key in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep run_daily_refetch|run_daily_cycle|_refresh_histories\\(|refresh_splits\\(|refresh_dividends\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep run_tests|load|tier in /home/manta/source/repos/manta/trading-data/.github/workflows/ci.yml"
  - "grep test_167|run_tests\\.py load|MT_RUN_LOAD_TESTS|then removed|ci\\.yml|then corrected in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep max_credits|max-credits|run_ca_update|make_ca_update_fn|_ca_update_noop in /home/manta/source/repos/manta/trading-data/test"
  - "grep require_passed|PASS|cutover-report|-cutover\\.md|notes/195 in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep run_ca_update|make_ca_update_fn|max_credits|--max-credits in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep swap|second process|Cboe's file|Treasury holiday|ten passes|six passes|89%|second daily state|six currencies|one of the six|before stage 2|NXTC|reused in the same run|three sessions|five of|gap of five|lists under a type|passes to a new company in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "list_files project-documents/user/architecture/140*.md in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/user/reference/daily-price-quality.md in /home/manta/source/repos/manta/trading-data"
  - "grep INSERT INTO dividends|INSERT INTO splits in /home/manta/source/repos/manta/trading-data"
sectionsInDocument: 16
sectionsCovered: 3
sectionsNotCovered:
  - "Task 36: Real answers of splits, dividends and spin-offs (effort 1)"
  - "Task 37: Reading splits and dividends from Polygon (effort 2)"
  - "Task 38: Storing them (effort 3)"
  - "Task 39: Spin-offs (effort 3)"
  - "Task 40: The history of a stock from Alpaca (effort 3)"
  - "Task 41a: Corporate actions as a step of the daily pass (effort 4)"
  - "Task 41b: `mt data ca update` (effort 2)"
  - "Task 42: Health rows for the actions (effort 1)"
  - "Task 43: Delete the EODHD readers and their settings (effort 2)"
  - "Task 44: The evidence for the switch (effort 4)"
  - "Task 45a: The cutover of stage 4, up to the installation (effort 3)"
  - "Task 45b: The cutover of stage 4, the switch (effort 4)"
  - "Task 46: Close stage 4 (effort 2)"
effort: xhigh
turns: 84
promptTokens: 3491148
cachedTokens: 3247537
cacheWriteTokens: 243567
completionTokens: 158559
durationSeconds: 619.3
costUsd: 0.647316
costBasis: provider
runId: run-20261231-p5-1518ed2a
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: scope
    summary: "Task 41a's deletions leave the runner factory that imports `bulk_ca`"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:841"
  - id: F002
    severity: concern
    category: sequencing
    summary: "`_validate_credentials` is attached to `pull 1d`, and `ca update` keeps the EODHD key check"
    location: "src/manta_trading/cli/commands/data.py:1917"
  - id: F003
    severity: concern
    category: correctness
    summary: "Task 38 writes splits without going through `split_store`"
    location: "src/manta_trading/data/adjustment/split_refresh.py:222"
  - id: F004
    severity: concern
    category: duplication
    summary: "Task 39's new Alpaca client duplicates `TradedBarsClient`"
    location: "src/manta_trading/data/adjustment/traded_bars.py:29"
  - id: F005
    severity: concern
    category: correctness
    summary: "A dividend with no Polygon rate is skipped, which loses it from stored history"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:63"
  - id: F006
    severity: concern
    category: correctness
    summary: "Refused spin-offs are \"reported\", but nothing carries them to the `corporate actions` row"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:90"
  - id: F007
    severity: concern
    category: proportionality
    summary: "Task 41a is too large for one task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:114"
  - id: F008
    severity: concern
    category: test-coverage
    summary: "The test update rule misses the split-round cases in `test_split_refresh.py`"
    location: "test/integration/test_split_refresh.py:18"
  - id: F009
    severity: concern
    category: cutover-safety
    summary: "No task writes the stage 4 PASS report that stage 5 requires"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:189"
  - id: F010
    severity: concern
    category: cutover-safety
    summary: "Step 6 runs the symbol-list update while the cutover holds the Polygon lock"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:207"
  - id: F011
    severity: concern
    category: clarity
    summary: "\"Alpaca's answer\" in the majority rule is undefined"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:194"
  - id: F012
    severity: concern
    category: ci
    summary: "The NFR load test runs by hand and CI never gates it"
    location: ".github/workflows/ci.yml"
  - id: F013
    severity: concern
    category: commit-cadence
    summary: "Commit markers follow every task, not the tested points"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:53"
  - id: F014
    severity: note
    category: clarity
    summary: "Task 36's README instruction is cut off"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:51"
  - id: F015
    severity: note
    category: clarity
    summary: "The ratio-to-`Split` mapping is not stated"
    location: "src/manta_trading/data/adjustment/k_factor.py:37"
  - id: F016
    severity: note
    category: clarity
    summary: "Thresholds are not placed in `constants.py`"
    location: "src/manta_trading/constants.py:1642"
  - id: F017
    severity: note
    category: scope
    summary: "`_is_installed` reads `REMOVED_SETTINGS`, and the earlier review's note is not in Task 43"
    location: "scripts/cutover_180_alpaca_minutes.py:258"
  - id: F018
    severity: note
    category: sequencing
    summary: "Migration 083's owner is unclear, and the `figi`/`cik` columns appear in no task here"
    location: "src/manta_trading/market/schema/migrations/minute.py:3147"
  - id: F019
    severity: note
    category: clarity
    summary: "Some outputs have no destination"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:207"
  - id: F020
    severity: note
    category: clarity
    summary: "Step 5 elides the `env_remove_keys` arguments"
    location: "deploy/lib/env_add_keys.sh:121"
  - id: F021
    severity: note
    category: clarity
    summary: "Task 46 refers to \"Task 1\" and to the runbook without naming them"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:225"
  - id: F022
    severity: note
    category: verification
    summary: "The stage 1 to 3 starting state is not in this checkout"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:11"
  - id: F023
    severity: note
    category: verification
    summary: "Two external checks were blocked by the workspace's read restriction"
    location: "unverified"
  - id: F024
    severity: pass
    category: verification
    summary: "The removed-settings claim for the env example holds"
    location: ".env_sample:45"
  - id: F025
    severity: pass
    category: verification
    summary: "The sentinel SQL names `'eodhd'`, as Task 41a says"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:966"
  - id: F026
    severity: pass
    category: verification
    summary: "Task 38's account of the dividend upsert is right"
    location: "src/manta_trading/data/adjustment/dividend_refresh.py:157"
---

# Review: tasks — slice 195

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 41a's deletions leave the runner factory that imports `bulk_ca`

`make_ca_update_fn` (runner.py ~817–880) imports `bulk_ca` inside `_run_ca_update` at line 841 and calls `_refresh_histories` at line 878. `daemon run` builds it at `data.py:1539` and `data.py:1660`. Task 41a (line 121) removes `run_ca_update` from the Runner, and its deletion list (line 122) names `_refresh_histories`, `refresh_splits` and `refresh_dividends` only. Task 43 then deletes `providers/bulk_ca.py` (line 159), and the `rg` criterion at line 164 fails on runner.py:841. Name the factory and its `daemon run` call site in 41a's deletions.

### [CONCERN] `_validate_credentials` is attached to `pull 1d`, and `ca update` keeps the EODHD key check

Line 104 says `_validate_credentials` "asks for the keys the command uses" under `pull 1d`. `pull 1d` does not call it. It runs `run_daily_refetch` (`data.py:3100–3102`), whose EODHD check Task 40 already covers (`daily.py:957–958`). The one caller in this file's scope is `ca update` (`data.py:1917`), and Task 41b (lines 137–143) does not change its check. After 41b, `ca update` reads Polygon yet still refuses without `MT_EODHD_API_KEY`, which stage 5 removes. Move the bullet to 41b and name the key it asks for. The "scripts/ follow" clause is moot, since no script calls the function.

### [CONCERN] Task 38 writes splits without going through `split_store`

`_upsert` at lines 222–233 is a direct `INSERT INTO splits`. Design D3 (line 312) says `split_store` is the only writer and rescales volume. Task 38 (line 72) says the new store function writes "with source `polygon`" and never says "through `split_store`". Task 39 (line 89) does say so for spin-offs. File 1's own check (`…-1.md:175`) requires `INSERT INTO splits` to appear only in `split_store.py`. The "volumes included" test (line 80) will not catch a direct upsert.

### [CONCERN] Task 39's new Alpaca client duplicates `TradedBarsClient`

`TradedBarsClient` already sets Alpaca's headers (line 40), builds a `RetryPolicy` (lines 42–44) and pages through `request_with_retry` (lines 73–75). Line 87 asks for "a small client of its own in this module … the keys in the header and the retry policy of `TradedBarsClient`". That copies the transport. Extract the shared Alpaca headers, policy and paging, and let `/v1/corporate-actions` and `/v2/stocks/bars` each supply only their URL and parsing.

### [CONCERN] A dividend with no Polygon rate is skipped, which loses it from stored history

Line 63 says "a currency Polygon has no rate for is skipped and counted." The design gives no rule for this case (D8, lines 471–473). A skipped dividend is missing from stored history, and nothing retries it. Line 65 already says a failed read stores nothing and is repeated next pass. Apply the same rule here.

### [CONCERN] Refused spin-offs are "reported", but nothing carries them to the `corporate actions` row

Line 90 says events with no ticker or price are "reported and not stored". Task 42 (lines 149–153) says the `corporate actions` row "shows refused events" and that they "are in the text". No task says where the count is kept or how the health row reads it. The design requires that row (Integration Requirements, lines 644–647). Name the store, such as a per-day count beside `__spin_offs__` or the mark, and have Task 42 read it.

### [CONCERN] Task 41a is too large for one task

Task 41a combines a migration, a step move with four clauses, two gates, the Runner parameter removal, three deletions, two list removals, six test cases, and an update rule covering several test files (lines 116–131). It is rated effort 4. Split it into the migration, daily step, gates and Runner changes with their tests, and then the deletions and round removals with the tests they break.

### [CONCERN] The test update rule misses the split-round cases in `test_split_refresh.py`

The file imports `SPLITS` from `refresh_queue` (line 18) and `gather_rounds` (line 15). It selects the "splits" round (line 96) and calls `read_due_symbols(conn, SPLITS, 1)` (lines 212 and 246). Task 41a removes that round (line 123). Line 131 names `test_split_refresh.py` as updated "and the dividend cases, which lose the monthly turns", which does not say the split cases go. The failing import takes the whole module down. Name the split cases as removed.

### [CONCERN] No task writes the stage 4 PASS report that stage 5 requires

File 1 (line 284) says every cutover writes a report named `…-195-{name}-cutover.md`, and `require_passed(name)` refuses unless the newest one says PASS. File 5 (line 92) requires `require_passed("corporate-actions")`. Tasks 45a and 45b (lines 191–216) never write that report, so stage 5 would refuse. Add a step to 45b that writes the `corporate-actions` report with PASS.

### [CONCERN] Step 6 runs the symbol-list update while the cutover holds the Polygon lock

Step 2 (line 193) takes the Polygon lock. D1 (design lines 225–229) says a second process "says who has it and exits". File 3 (`…-3.md:137`) says the `instruments update` command opens its own `polygon_session`. Step 6 (line 207) runs the symbol-list update, dry run and then real, with no way to do that under the lock the cutover already holds. The first run would exit. The cutover should call the update function in-process, inside its own `polygon_session`. Say so in the step.

### [CONCERN] "Alpaca's answer" in the majority rule is undefined

Step 3 reads Alpaca's answers "for the differences", and Step 7 (line 208) corrects stored rows "by majority". The test at line 215 says "Alpaca agrees with the stored row". The text never names the Alpaca call that answers a split or a dividend (`/v1/corporate-actions`, or bars through `split_evidence`). It doesn't say what counts as agreeing, whether that is exact or a tolerance such as `FOREIGN_DIVIDEND_AGREES` for dividends, or where "is listed" goes. This step rewrites stored history, so the rule has to be decidable from the file. D8 (lines 482–484) states only the principle.

### [CONCERN] The NFR load test runs by hand and CI never gates it

Task 46 (line 225) runs `test/load/test_167_data_status_nfr.py` once as a closing check. The design restates the 3.9 s NFR (lines 614–615). `scripts/run_tests.py` gates the load tier on `MT_RUN_LOAD_TESTS` and `MT_TIMESCALE_TEST_URL` (lines 45 and 86), and `ci.yml` has no load tier. No task in the breakdown wires it in. Add a CI step or a task, or say why it stays manual.

### [CONCERN] Commit markers follow every task, not the tested points

There are 13 markers, after Tasks 36 to 46 (lines 53, 68, 82, 96, 112, 133, 145, 155, 167, 187, 202, 219, 230). The convention is to commit at working, tested points. Suggested points: after 37 through 39 (the Polygon read, store and spin-offs work together, and Task 36's fixtures have no test of their own, so fold them in), after 40, after 41a and 41b, after 42 and 43, after 44, after 45a and 45b, and after 46.

### [NOTE] Task 36's README instruction is cut off

"Write a README in the new folder and extend Polygon's" has no object. Probably it means Polygon's fixture README, but the text should say so.

### [NOTE] The ratio-to-`Split` mapping is not stated

Task 39 (line 88) gives the spin-off ratio as C / (C − r × O). `Split` stores `ratio_to` and `ratio_from`, and its docstring says the price multiplier is `ratio_from / ratio_to`. So `ratio_to = C` and `ratio_from = C − r × O` is the intended mapping. The task should say so.

### [NOTE] Thresholds are not placed in `constants.py`

The design says thresholds are constants in `constants.py` (line 613). Task 44 names `FOREIGN_DIVIDEND_AGREES` and `SWITCH_EVIDENCE_MORNINGS`, and Task 41a names `CORPORATE_ACTIONS_WINDOW`, without a home. The split-refresh constants already sit here.

### [NOTE] `_is_installed` reads `REMOVED_SETTINGS`, and the earlier review's note is not in Task 43

`_is_installed` returns False when any `REMOVED_SETTINGS` key is set (lines 264–266). Adding the two settings in Task 43 changes that check. The earlier review of this file (`195-review.tasks…part-4.md:732–734`) asked for a note in Task 43. The current Task 43 has none. Re-running the 180 cutover would then reinstall. Add the note.

### [NOTE] Migration 083's owner is unclear, and the `figi`/`cik` columns appear in no task here

Task 45a (line 196) applies migrations 083 and 084. The projectState (lines 13–14) says the minute track ends at 083. On this checkout the last minute migration is `080_session_accuracy` (`minute.py:3147`), so 081 to 083 come from files 1 to 3 or from slice 180. The design's stage 4 schema (lines 574–576) includes the `figi` and `cik` columns, but Task 41a's migration 084 does not. Name the task that writes 083 and where those columns come from.

### [NOTE] Some outputs have no destination

Step 6 saves merges to `195-merged-tickers-{stamp}.csv` without a folder. The design puts that file in `/data/backup/` (line 432). Step 7's "is listed" (line 208) also has no destination.

### [NOTE] Step 5 elides the `env_remove_keys` arguments

The helper's signature is `env_remove_keys FILE OWNER KEYS…` (lines 121–124), which matches the call the design gives (`env_remove_keys .env "$USER" {keys}`, line 174). Task 45a (line 196) writes "…" where the arguments belong. Spell them out.

### [NOTE] Task 46 refers to "Task 1" and to the runbook without naming them

"Compare with Task 1" points into file 1, which this file does not name. The runbook (line 224) is not given its path (`project-documents/user/runbooks/100-production-operations.md`, design line 617).

### [NOTE] The stage 1 to 3 starting state is not in this checkout

The projectState says files 1 to 3 are done on the slice branch. On `main` none of their artifacts exist: `scripts/cut_195_fixtures.py`, `scripts/cutover_195_common.py`, `split_store.py`, `polygon_session`, `api/polygon.py`, `health_daily_sources.py` and `exchange_codes.py`. No 195 branch appears in `packed-refs`. I could not confirm the claimed starting state. Check it on the slice branch before starting file 4.

### [NOTE] Two external checks were blocked by the workspace's read restriction

`/data/provider-compare` and `~/provider-compare` are outside the working directory, so I could not confirm the saved folders, the seven answer-file names in Context Summary line 38, or the cron and `compare.py` behavior. Add those directories with `/add-dir` if the check matters.

### [PASS] The removed-settings claim for the env example holds

`MT_DAILY_PROVIDER` appears only in `.env_sample:45` and `README.md:127`, and `MT_CORPORATE_ACTIONS_PROVIDER` appears in neither. Task 43 (line 160) is right that the env example holds neither setting.

### [PASS] The sentinel SQL names `'eodhd'`, as Task 41a says

`_advance_ca_sentinel` (line 966) and `ca_update_due` (line 279) both use `provider = 'eodhd'`. Task 41a (line 119) is right to change both to `polygon` from one constant.

### [PASS] Task 38's account of the dividend upsert is right

The `ON CONFLICT … DO UPDATE SET` (lines 157–160) leaves `source` alone, so the old word stays. Task 38 (line 74) says so and asks for the fix.

### Run Digest

- Response length: 22812 chars
- Response is newline-free: no
- Tool calls made: 83
- Tool calls failed: 2
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 84
- Tokens — prompt / cached / cache write / completion / reasoning: 3491148 / 3247537 / 243567 / 158559 / not computed
- Duration: 619.3 s
- Cost: $0.65 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 26
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 26
- Finding-shaped matches — surviving validation: 26
