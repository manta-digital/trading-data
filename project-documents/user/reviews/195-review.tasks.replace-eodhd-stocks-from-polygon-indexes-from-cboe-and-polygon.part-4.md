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
reviewedSha: c723cf8a9f0406755c4fa4febaf595d48d863e1f
reviewedBlob: 684ff0dae93aae85a8ae1edd6e322f4ce4ff3433
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 65
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md"
    chars: 23849
    sha256: cf786bea7b07c942e45a94b69a1fee9bda4c374704fc72949e8f31e53c2fba2b
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 57071
    sha256: 2a40dcb71c29248ebf25344b748e69dcb995a55bfe5a6a387f83255dcea2ceb0
    whole: true
filesRead:
  - "src/manta_trading/data/adjustment/traded_bars.py"
  - "src/manta_trading/data/adjustment/ingest.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/data/adjustment/k_factor.py"
  - "src/manta_trading/data/adjustment/dividend_refresh.py"
  - "test/unit/data/adjustment/test_traded_bars.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/cli/commands/data.py"
  - "deploy/lib/env_add_keys.sh"
  - "README.md"
  - "src/manta_trading/data/universe/symbol_list_update.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
searches:
  - "list_files **/{api/polygon.py,data/polygon_session.py,data/adjustment/split_store.py,data/adjustment/split_evidence.py,data/adjustment/k_factor.py,data/base/exchange_codes.py,data/universe/polygon_symbols.py,data/universe/ticker_changes.py,api/alpaca_data.py,data/adjustment/providers/*.py,data/adjustment/split\u2026 in /home/manta/source/repos/manta/trading-data/src"
  - "grep class TradedBarsClient|def make_ca_update_fn|def run_ca_update|run_ca_update|max_credits|max-credits|_refresh_histories|ca_update_due|_advance_ca_sentinel|__bulk_ca__|__spin_offs__ in /home/manta/source/repos/manta/trading-data/src"
  - "list_files {scripts/cut_195_fixtures.py,scripts/cutover_195_*.py,scripts/cutover_195_common.py,deploy/lib/env_add_keys.sh,deploy/lib/service_env.sh,deploy/manta-trading.env.example,CHANGELOG.md,project-documents/user/architecture/140-*.md,project-documents/user/reference/daily-price-quality.md,test/load/test_1\u2026 in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/user/tasks/195-tasks.*.md in /home/manta/source/repos/manta/trading-data"
  - "grep figi|cik|exchange_codes|cut_195_fixtures|cutover_195_common|populate.delisted|eodhd_symbol_list_client|reused_tickers|with_exchange|08[345]_|migration 08|ca update|env_remove_keys|read_history_weeks|require_passed|run_symbol_list_update|polygon_session in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep ref: |refs/heads/ in /home/manta/source/repos/manta/trading-data/.git"
  - "grep figi|cik|exchange_codes|cut_195_fixtures|cutover_195_common|populate.delisted|eodhd_symbol_list_client|reused_tickers|with_exchange|migration 08|083|084|env_remove_keys|read_history_weeks|require_passed|run_symbol_list_update|polygon_session|eodhd_ticker|close_only_from|daily_session_reads in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep 195-slice|replace-eodhd in /home/manta/source/repos/manta/trading-data/.git/info/refs"
  - "grep _refresh_histories\\(|refresh_splits\\(|refresh_dividends\\(|MT_EODHD_API_KEY|eodhd_api_key|_validate_credentials|run_daily_cycle|run_daily_refetch|eodhd_get|'eodhd'|\"eodhd\" in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files **/migrations/**/08*.py in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep SPLIT_REFRESH|DIVIDEND_REFRESH|PRICE_CHECK_SYMBOLS_PER_DAY|DAILY_PRICES|SPLITS|DIVIDENDS|CORPORATE_ACTIONS_WINDOW|REMOVED_SETTINGS|SERVICE_ENV_REMOVED_KEYS|daily_provider|corporate_actions_provider|DailyProviderName|MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER in /home/manta/source/repos/manta/trading-data"
  - "grep ^def \\w+|^    def \\w+|_validate_credentials\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep SPLIT_REFRESH_|DIVIDEND_REFRESH_|PRICE_CHECK_SYMBOLS_PER_DAY|HEALTH_ROUND|CORPORATE_ACTIONS_WINDOW|FOREIGN_DIVIDEND|DIVIDEND_AGREES|SPLIT_RATIO_AGREES|SWITCH_EVIDENCE in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep class Split|class Dividend|^from|^import|providers in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/k_factor.py"
  - "grep providers|Split|Dividend|eodhd|^from|^import in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/ingest.py"
  - "list_files {test/**/test_data_pull.py,test/**/test_daily.py,test/**/test_daily_resume_behavior.py,test/**/test_daily_completion_flag.py,test/**/test_runner_ca_update.py,test/**/test_ca_update.py,test/**/test_data_ca.py,test/**/test_split_refresh.py,test/**/test_runner_histories.py,test/**/test_price_check.py,t\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep rescaled|alpaca|source|corrected|def |contradict|refuse|_health|health in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/dividend_refresh.py"
  - "grep rescaled|alpaca|source|def |contradict|refuse|health|split_store|upsert_splits|upsert_dividends|from manta_trading in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/split_refresh.py"
  - "grep def test_health_fails_until_every_listed_symbol_is_read|def test_|from manta_trading in /home/manta/source/repos/manta/trading-data/test/integration/test_split_refresh.py"
  - "grep _SOURCE\\b|^_SOURCE|from manta_trading.data.adjustment.providers|providers\\.eodhd|providers\\.bulk_ca in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/dividend_refresh.py"
  - "grep SPLITS|DIVIDENDS|DAILY_PRICES|daily prices|splits|dividends|def |round in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health_rounds.py"
  - "list_files **/{health_daily_sources.py,health.py,api/alpaca_data.py,split_evidence.py,test_traded_bars.py,test_health_rounds.py} in /home/manta/source/repos/manta/trading-data"
  - "grep splits|dividends|SPLITS|DIVIDENDS|DAILY_PRICES|daily prices|rounds in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_health_rounds.py"
  - "grep patch|_URL|_PAGE|_MAX_PAGES|_read_page|_to_frame|request_with_retry|import|def test_ in /home/manta/source/repos/manta/trading-data/test/unit/data/adjustment/test_traded_bars.py"
  - "grep dividend_refresh|store_dividend_history|refresh_dividends|DIVIDENDS|_SOURCE|source in /home/manta/source/repos/manta/trading-data/test"
  - "grep run_ca_update|max_credits|make_ca_update_fn|ca_update_due|__bulk_ca__|dividend_refresh|refresh_dividends|split_refresh|refresh_splits|_refresh_histories in /home/manta/source/repos/manta/trading-data/test"
  - "grep REMOVED_SETTINGS|daily_provider|DailyProviderName|corporate_actions_provider|MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER|env_remove_keys\\(\\)|SERVICE_ENV_REMOVED_KEYS in /home/manta/source/repos/manta/trading-data"
  - "grep _http|fetch_with_retry in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/kalshi/constants.py"
  - "grep CREATE TABLE[^\\n]*(splits|dividends)|splits\\b.*source|dividends\\b.*source|source\\s+TEXT[^,]*DEFAULT 'eodhd'|DEFAULT 'eodhd' in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep CREATE TABLE[^(]*acquisition_state|CREATE TABLE[^(]*pass_runs|\\bdetail\\b|CHECK \\(|CHECK\\(|granularity IN|provider IN|ALTER TABLE acquisition_state|ALTER TABLE pass_runs in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep detail|def |line in /home/manta/source/repos/manta/trading-data/src/manta_trading/universe/symbol_list_report.py"
  - "grep class ProviderType|ALPACA|POLYGON|EODHD|class .*Granularity|CA_UPDATE_SENTINEL|SENTINEL_GRANULARITY in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files **/symbol_list_report.py in /home/manta/source/repos/manta/trading-data/src"
  - "grep \"id\": \"(0[7-9][0-9]|1[0-9][0-9])_[a-z_0-9]+\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep minute migration track|minute track|migration 08[0-9]|migrations 08[0-9]|08[1-4] \\(|ends at 08 in /home/manta/source/repos/manta/trading-data/project-documents/user"
  - "grep make_ca_update_fn|def run_symbol_list_update|def run_symbol_list|max-credits|max_credits|mt data ca|ca update in /home/manta/source/repos/manta/trading-data"
  - "list_files **/* in /data/provider-compare"
  - "grep upsert_splits|upsert_dividends|from manta_trading.data.adjustment.ingest|adjustment\\.ingest import|ingest_corporate|run_ingest|def run_ca|def ingest_ in /home/manta/source/repos/manta/trading-data"
  - "grep from manta_trading\\.data\\.adjustment\\.providers import|from manta_trading\\.data\\.adjustment import|from manta_trading\\.data\\.adjustment\\.providers|adjustment\\.providers\\b in /home/manta/source/repos/manta/trading-data"
  - "grep detail in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/symbol_list_report.py"
  - "grep def read_history_weeks|def run_symbol_list_update|def run_symbol_list_update\\b|def run_update|def update_symbol_list|def symbol_list_update in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep SPLIT_REFRESH|DIVIDEND_REFRESH|PRICE_CHECK_SYMBOLS|080_session|\"080|079_|latest migration|LAST_MIGRATION|len\\(MIGRATIONS|migration count|== 80|== 81 in /home/manta/source/repos/manta/trading-data/test"
  - "grep test_schema_migrations|MIGRATIONS|MINUTE_MIGRATIONS|migration count|88|test_migrations_029|test_migrations_046 in /home/manta/source/repos/manta/trading-data/project-documents/user"
  - "grep INSERT INTO (splits|dividends)\\b in /home/manta/source/repos/manta/trading-data/test"
  - "grep ^### Task (1|7|8a|34a|35)\\b.*|split_store in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep def unhurried_bucket|unhurried_bucket|QUOTA_BUCKET_VAR in /home/manta/source/repos/manta/trading-data/test/integration"
  - "grep from manta_trading\\.data\\.eodhd_ticker|data\\.eodhd_ticker import|from manta_trading\\.data\\.acquisition\\.daily|acquisition\\.daily\\.provider|adjustment\\.providers\\._http|providers\\.bulk_ca|providers\\.eodhd import|eodhd_ticker in /home/manta/source/repos/manta/trading-data"
  - "grep import|eodhd|EODHD|provider in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daily/test_freshness.py"
  - "grep then removed|corrected, then|ends as they began|volumes end|swap|ten days before in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
sectionsInDocument: 17
sectionsCovered: 17
effort: xhigh
turns: 66
promptTokens: 5443669
cachedTokens: 5208841
cacheWriteTokens: 234762
completionTokens: 169079
durationSeconds: 674.8
costUsd: 0.770003
costBasis: provider
runId: run-20261231-p5-1518ed2a
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "The CA step is skipped at the 12:35 retry, and the gate call is not moved"
    location: "src/manta_trading/data/acquisition/daemon/daily.py:389"
  - id: F002
    severity: concern
    category: contract
    summary: "\"Always adds one line\" conflicts with the 12:35 pass that reads nothing"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:44"
  - id: F003
    severity: concern
    category: coverage
    summary: "No task reads Alpaca's split and dividend events, which the switch needs"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:92"
  - id: F004
    severity: concern
    category: failure-handling
    summary: "An Alpaca refusal at Step 3 would stop the switch"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:214"
  - id: F005
    severity: concern
    category: correctness
    summary: "Step 7 may compare Polygon's saved answers before the ticker moves are applied"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:228"
  - id: F006
    severity: concern
    category: contract
    summary: "Corrected rows that differ from Polygon are neither replaced nor listed"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:230"
  - id: F007
    severity: concern
    category: existing-code
    summary: "`ca update` leaves an EODHD writer for dividends in ingest.py"
    location: "src/manta_trading/data/adjustment/ingest.py:60"
  - id: F008
    severity: concern
    category: tests
    summary: "test_schema_migrations.py pins the migration count and last minute id, and no task names it"
    location: "test/unit/test_schema_migrations.py:260"
  - id: F009
    severity: concern
    category: feasibility
    summary: "Task 45b's dry-run note cannot be completed under this task as written"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:250"
  - id: F010
    severity: concern
    category: commits
    summary: "Every task ends with a commit marker"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:57"
  - id: F011
    severity: concern
    category: proportionality
    summary: "Task 41a is too large for one task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:119"
  - id: F012
    severity: concern
    category: proportionality
    summary: "Task 45b bundles six steps, a table, a CSV, a dry-run mode and a production run"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:224"
  - id: F013
    severity: note
    category: data-loss
    summary: "Refused dividends are dropped once their ex-date leaves the window"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:43"
  - id: F014
    severity: note
    category: coupling
    summary: "The Step 6 call needs file 3 to change `run_symbol_list_update`"
    location: "src/manta_trading/data/universe/symbol_list_update.py:104"
  - id: F015
    severity: note
    category: interface
    summary: "`Split` has no source field"
    location: "src/manta_trading/data/adjustment/k_factor.py:37"
  - id: F016
    severity: note
    category: tests
    summary: "Task 36 has no check on the saved fixtures"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:49"
  - id: F017
    severity: note
    category: unverified
    summary: "/data/provider-compare could not be read from this review"
    location: "unverified"
  - id: F018
    severity: note
    category: clarity
    summary: "\"Extend Polygon's\" README names no file"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:55"
---

# Review: tasks — slice 195

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The CA step is skipped at the 12:35 retry, and the gate call is not moved

Task 41a puts the step "in the daily cycle after the symbol list and before the bars" (lines 122–123), and its test at line 131 expects a read at 12:35 after a 00:35 failure. `run_daily_cycle` returns at `daily.py:389–402` when no symbol is pending. After a 00:35 pass that stored its bars and failed the CA step, the 12:35 firing finds nothing pending and returns there, so the step never runs. The step must run before that return. The task also does not say where `ca_update_due` is evaluated after the move. The `_loop` block at `runner.py:704–711` calls `self._run_ca_update`, which Task 41a removes.

### [CONCERN] "Always adds one line" conflicts with the 12:35 pass that reads nothing

Line 44 says the step "always adds one line to `detail`, `corporate actions: {n} refused`". Task 42 says the health row shows "the newest daily pass that has their line in `detail`" (line 169), and that the 12:35 pass, "which reads no actions, does not hide those of 00:35" (line 171). If the 12:35 pass writes `0 refused`, it has the newest line and hides the 00:35 refusals. Either the step writes no line when it does not read, or the health row must skip zero-refusal lines. Say which in lines 44 and 169.

### [CONCERN] No task reads Alpaca's split and dividend events, which the switch needs

Line 92 says the spin-off reader "reads splits and dividends for Task 45a". Task 39 (lines 90–101) converts only spin-offs, and its tests cover only spin-offs. Step 3 (line 214) saves Alpaca's events for each difference. Step 7 (line 228) lets Alpaca decide split and dividend differences under D8's agreement rule. No task maps `/v1/corporate-actions` split and dividend events to `Split` and `Dividend`, and no test covers that mapping. Add a bullet and tests to Task 39.

### [CONCERN] An Alpaca refusal at Step 3 would stop the switch

Step 3 does not say what happens if `/v1/corporate-actions` refuses. `TradedBarsClient` raises `TradedBarsError` on any non-200 after its retries (`src/manta_trading/data/adjustment/traded_bars.py:76–79`). Nothing in the step catches it, so the cutover stops at Step 3. The slice's risk assessment says that if Alpaca refuses, "only the spin-offs stop", and D8 says that with no Alpaca answer "the stored row stays and is listed". State that a refusal here counts as no answer for each row, and add a test.

### [CONCERN] Step 7 may compare Polygon's saved answers before the ticker moves are applied

Step 6 (line 227) moves renamed and reused tickers' rows before Step 7 (line 228) compares each stored row with Polygon's. Task 37 maps an action filed under an old ticker to the company's present one, using the moves of the symbol-list run. Step 3 saves Polygon's answers before those moves (line 214). Step 7 does not say whether it applies that mapping to the saved answers or reads them as filed. If it reads them as filed, a split under a reused ticker X can be compared with company B's rows, and the row "Does not have it / Has it / Polygon" (line 235) can add company A's split to B. The design names mixing two companies' prices as its main risk. State that Step 7 applies the Task 37 mapping after Step 6, and test a reused ticker.

### [CONCERN] Corrected rows that differ from Polygon are neither replaced nor listed

Line 35 and Task 38 (lines 78–79) say rows from `alpaca` and `rescaled` were corrected by us and stay. The Step 7 table (lines 230–236) has no row for them, and `kept-differences.csv` (line 238) lists only the "Stays, listed" cases. A corrected row that differs from Polygon, where Alpaca agrees with Polygon, falls under "Take Polygon's" (line 232). The store refuses that write, so the difference is kept without being listed. Add a row for corrected rows and list them.

### [CONCERN] `ca update` leaves an EODHD writer for dividends in ingest.py

Task 41c (line 157) says only to take EODHD out of `ingest.py`'s imports. The file still has `ingest_corporate_actions` (lines 60–111), which builds the EODHD provider at line 86, and `upsert_dividends` (lines 153–189). `upsert_dividends` hard-codes `'eodhd'` in its VALUES (line 173) and overwrites any existing row, which ignores the `alpaca`/`rescaled` rule. `adjustment/__init__.py` re-exports `ingest_corporate_actions`. `ca update` uses both paths today (`data.py:1925–1943` per symbol; `data.py:1959–1995` bulk). `upsert_splits` is handled by file 1's Task 7, but nothing names the dividend upsert. Task 41c should delete `ingest_corporate_actions` and its export, and delete `upsert_dividends` or route it through Task 38's store.

### [CONCERN] test_schema_migrations.py pins the migration count and last minute id, and no task names it

Line 260 asserts `len(MIGRATIONS) == 83`, and line 1357 asserts `MINUTE_MIGRATIONS[-1]["id"] == "080_session_accuracy"`. Migration 084 (Task 41a) makes the count 87. The last-id pin breaks at 081, in file 1. None of the five task files names this test, and no rule in file 4 covers it. Name it in file 1 for the last id, and in Task 41a for the count.

### [CONCERN] Task 45b's dry-run note cannot be completed under this task as written

Line 250 asks for "the dry run against production under this task". Step 1 (line 212) refuses unless `--check` passes, and `--check` needs ten mornings (D9). Line 243 says `--dry-run` prints the merges and writes only its own folder, but does not say it skips Step 1. The design says the plan keeps its two weeks "without a task that waits for them". State that `--dry-run` skips the Step 1 gate and writes nothing, and add a test that it runs with fewer than ten mornings. No test covers the output listed at line 243.

### [CONCERN] Every task ends with a commit marker

Fourteen tasks each end with a `**Commit**:` line (57, 72, 86, 101, 117, 139, 151, 165, 175, 187, 207, 222, 252, 263). The markers should sit at working, tested points, not after each task. Group them, for example after Task 37 (with Task 36), 40, 41c, 43, 45b and 46.

### [CONCERN] Task 41a is too large for one task

Task 41a (lines 119–139) combines a migration, the CA step and its gate, the spin-off gate, the refused-action line, the Runner and CLI removals, the health-rounds change, seven test cases and nine updated test files, at effort 3. Split it into: (a) migration 084, the sentinel rename, the step move and its tests (lines 121–124, 130–131, 133–134); (b) spin-offs and refused lines with their tests (lines 125–126, 132, 135); (c) the Runner, CLI and health-rounds removals (lines 127–128) with the test updates (line 137).

### [CONCERN] Task 45b bundles six steps, a table, a CSV, a dry-run mode and a production run

Task 45b (lines 224–252) is effort 4. It has six steps (6 to 11), a five-row table with its own test, the kept-differences file, a dry-run mode and a production dry run. Split it into: (a) Steps 6 and 8 with the dry-run mode and the production dry run; (b) Step 7 with the table and `kept-differences.csv`; (c) Steps 9 to 11 and the report, with the `require_passed` test.

### [NOTE] Refused dividends are dropped once their ex-date leaves the window

A dividend refused for lack of a rate is asked for again only while its ex-date is in the 30-day window (line 43, D8). After that, nothing retries it, and the health row shows only the newest pass with a refusal. The design's recovery is `mt data ca update --symbol`, which depends on someone noticing. The case needs a currency with no Polygon rate, so this is a NOTE.

### [NOTE] The Step 6 call needs file 3 to change `run_symbol_list_update`

Task 45b (line 227) calls `run_symbol_list_update` "with the client whose lock Step 2 took". The current signature takes an EODHD source, an `httpx.Client` and an EODHD key. File 3 must change it to take the Polygon client. File 3 does not name that signature, so state it there.

### [NOTE] `Split` has no source field

`Split` has `symbol`, `ex_date`, `ratio_to` and `ratio_from`, and no source. Task 39 (line 91) says each event becomes "a split with source `alpaca`", and Task 37 returns `Split` values. Task 38 gives the store a source (line 76), but no task says the store takes the source apart from the row. Say so in Task 37 or 39.

### [NOTE] Task 36 has no check on the saved fixtures

Task 36 saves fixtures and has no test step (lines 51–55). Add one check that each file opens and holds the named cases: the CAD and JPY dividends, the `950CVR019` event and the three-page answer.

### [NOTE] /data/provider-compare could not be read from this review

Paths outside the repository are blocked here. Unverified: the seven-file morning rule (line 38), the folder `history-2026-10-01-2026-12-29` and its `alpaca_other.json.gz` (line 53), and the Polygon cases in Task 36 (line 52). Confirm them when Task 36 runs.

### [NOTE] "Extend Polygon's" README names no file

Line 55 says "write a README in the new folder and extend Polygon's" without a path. Give the path to the Polygon fixtures README.

### Run Digest

- Response length: 22125 chars
- Response is newline-free: no
- Tool calls made: 65
- Tool calls failed: 2
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 66
- Tokens — prompt / cached / cache write / completion / reasoning: 5443669 / 5208841 / 234762 / 169079 / not computed
- Duration: 674.8 s
- Cost: $0.77 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 18
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 18
- Finding-shaped matches — surviving validation: 18
