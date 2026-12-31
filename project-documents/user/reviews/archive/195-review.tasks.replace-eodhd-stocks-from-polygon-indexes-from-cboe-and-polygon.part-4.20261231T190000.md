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
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 304a5723bbeefbeac75176e433ab0538ca0fde85
reviewedBlob: 2fcc9b2bfe4d9fbff79d6e9c6c74e0ce7731e3df
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 81
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md"
    chars: 28305
    sha256: 5799234af497917bdbb93eaea6ec43b6303445e10d285fb67ef951b37af49cf9
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 60178
    sha256: a566c60c938888b43a0cf1c8c3da144371af0f2d4be123a8917eb193ec2b32f3
    whole: true
filesRead:
  - ".git/HEAD"
  - ".git/worktrees/trading-data-par/HEAD"
  - ".git/worktrees/trading-data-par/gitdir"
  - ".git/worktrees/trading-data-api/HEAD"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/data/adjustment/__init__.py"
  - "src/manta_trading/data/adjustment/dividend_refresh.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/data/adjustment/refresh_queue.py"
  - "src/manta_trading/cli/commands/health_rounds.py"
  - "deploy/lib/env_add_keys.sh"
  - "src/manta_trading/config/__init__.py"
  - "scripts/cutover_180_alpaca_minutes.py"
  - "test/unit/test_cutover_180.py"
  - "test/unit/cli/commands/test_data_instruments_update.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/data/adjustment/traded_bars.py"
searches:
  - "list_files src/manta_trading/**/{alpaca_data,polygon,split_store,spin_offs,polygon_symbols,ticker_changes,merge_history,exchange_codes,split_evidence,eodhd_symbol_list_client,reused_tickers,populate_delisted_dates,eodhd_ticker,ingest,bulk_ca,_http,eodhd,k_factor}.py in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/market/schema/migrations/*08*.py in /home/manta/source/repos/manta/trading-data"
  - "grep class TradedBarsClient|def to_polygon_symbol|class Split\\b|class Dividend\\b|def read_history_weeks|def require_passed|def env_remove_keys|SERVICE_ENV_REMOVED_KEYS|REMOVED_SETTINGS\\s*= in /home/manta/source/repos/manta/trading-data"
  - "list_files **/{cut_195_fixtures,cutover_195_common,cutover_195_corporate_actions,env_add_keys,cutover_195_prices}.{py,sh} in /home/manta/source/repos/manta/trading-data"
  - "list_files .git/refs/heads/** in /home/manta/source/repos/manta/trading-data"
  - "list_files .git/worktrees/*/HEAD in /home/manta/source/repos/manta/trading-data"
  - "list_files **/*195* in /home/manta/source/repos/manta/trading-data/scripts"
  - "list_files src/manta_trading/**/{split_store,polygon_session,market_days}.py in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/api/*.py in /home/manta/source/repos/manta/trading-data"
  - "list_files **/cut_195* in /home/manta/source/repos/manta/trading-data/scripts"
  - "list_files {scripts/cut_195_fixtures.py,scripts/cutover_195_common.py,scripts/cutover_195_corporate_actions.py,src/manta_trading/api/polygon.py,src/manta_trading/api/alpaca_data.py,src/manta_trading/data/adjustment/split_store.py,src/manta_trading/data/adjustment/providers/polygon.py,src/manta_trading/data/adj\u2026 in /home/manta/source/repos/manta/trading-data-par"
  - "list_files src/manta_trading/data/adjustment/providers/*.py in /home/manta/source/repos/manta/trading-data-par"
  - "list_files scripts/*195* in /home/manta/source/repos/manta/trading-data-par"
  - "grep make_ca_update_fn|run_ca_update|max_credits|max-credits|_refresh_histories|_validate_credentials|ca_update_due|_advance_ca_sentinel|__bulk_ca__|'eodhd' in /home/manta/source/repos/manta/trading-data/src"
  - "grep SPLIT_REFRESH_|DIVIDEND_REFRESH_|PRICE_CHECK_SYMBOLS_PER_DAY|CORPORATE_ACTIONS_WINDOW|SWITCH_EVIDENCE|FOREIGN_DIVIDEND_AGREES|DIVIDEND_AGREES|SPLIT_RATIO_AGREES in /home/manta/source/repos/manta/trading-data/src"
  - "grep eodhd_get|import.*ingest|adjustment\\.ingest|upsert_splits|upsert_dividends|ingest_corporate_actions|IngestResult in /home/manta/source/repos/manta/trading-data"
  - "grep REMOVED_SETTINGS|daily_provider|corporate_actions_provider|DailyProviderName|MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER in /home/manta/source/repos/manta/trading-data"
  - "grep test_health_fails_until_every_listed_symbol_is_read|SPLITS\\b|DIVIDENDS\\b|DAILY_PRICES|\"splits\"|\"dividends\" in /home/manta/source/repos/manta/trading-data"
  - "grep eodhd|EODHD|api_key|MT_EODHD in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep eodhd|EODHD|MT_EODHD|api_key in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/symbol_list.py"
  - "grep eodhd|EODHD in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
  - "grep adjustment\\.ingest|from manta_trading\\.data\\.adjustment import|ingest_corporate_actions|upsert_splits|upsert_dividends|IngestResult in /home/manta/source/repos/manta/trading-data"
  - "grep ^def |^class |ON CONFLICT|source|DO UPDATE in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/dividend_refresh.py"
  - "grep ^def |^class |ON CONFLICT|DO UPDATE|source in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/ingest.py"
  - "grep ^def |^class |^    def |ON CONFLICT|source|eodhd_get|fetch_with_retry in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/split_refresh.py"
  - "grep ^def |^async def |MT_EODHD_API_KEY|eodhd_api_key in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep providers\\.eodhd|providers\\._http|providers\\.bulk_ca|adjustment\\.providers import|eodhd_ticker|acquisition\\.daily\\.provider|daily\\.providers|eodhd_symbol_list_client|reused_tickers|populate_delisted_dates|SPLIT_REFRESH|DIVIDEND_REFRESH|refresh_splits|refresh_dividends|_refresh_histories|make_ca_upda\u2026 in /home/manta/source/repos/manta/trading-data/test"
  - "grep TradedBarsClient|RetryPolicy in /home/manta/source/repos/manta/trading-data"
  - "grep class (Split|Dividend)\\b|^    (ex_date|ratio_to|ratio_from|source|symbol|amount|currency|rate)\\b|^    \\w+: .*$ in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/k_factor.py"
  - "list_files test/**/{test_runner_ca_update,test_schema_migrations,test_ca_update,test_data_ca,test_data_pull,test_daily_bulk_eod,test_daily_resume_behavior,test_daily_completion_flag,test_runner_histories,test_dividend_refresh,test_price_check,test_split_refresh,test_health_rounds,test_daemon_run_scope,test_cut\u2026 in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/**/{health_daily_sources,health_rounds,symbol_list,run_daily}*.py in /home/manta/source/repos/manta/trading-data"
  - "grep run_daily_refetch|run_daily_cycle|def pull|pull_1d|\"1d\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep def env_remove_keys|env_remove_keys\\(\\) in /home/manta/source/repos/manta/trading-data/deploy"
  - "grep fetch_with_retry|providers\\._http|providers/_http in /home/manta/source/repos/manta/trading-data/src"
  - "grep ROUND_CHECKS|gather_rounds|check_round|\"splits\"|\"dividends\" in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_health_rounds.py"
  - "grep \\b08[2-5]\\b|_migration_08|migration.*084|MIGRATION_0 in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "list_files src/manta_trading/market/schema/migrations/* in /home/manta/source/repos/manta/trading-data"
  - "grep ^\\s*(\\(\\s*)?[\"']?0[0-9]{2}[\"']?\\s*,|\"0[0-9]{2}_|\\b0(7[0-9]|8[0-9])_\\w+ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep \"0(7[5-9]|8[0-9])_[a-z_0-9]+\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep \\b(splits|dividends)\\b.*\\bsource\\b|source\\s+TEXT.*(DEFAULT|NOT NULL)|ALTER TABLE (splits|dividends) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "list_files {.env,.env.local,deploy/manta-trading.env.example,.env_sample} in /home/manta/source/repos/manta/trading-data"
  - "grep MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER|MT_EODHD_API_KEY in /home/manta/source/repos/manta/trading-data/.env"
  - "grep return report|if not symbol_list|if not work|not symbol_list in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep max-credits|ca update|credits|MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER in /home/manta/source/repos/manta/trading-data/README.md"
  - "list_files {project-documents/user/architecture/140*,project-documents/user/reference/daily-price-quality.md,project-documents/user/runbooks/100-production-operations.md,test/load/test_167_data_status_nfr.py,CHANGELOG.md,test/quote_support/seed.py} in /home/manta/source/repos/manta/trading-data"
  - "grep detail|CREATE TABLE.*pass_runs|pass_runs \\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep eodhd_ticker|eodhd_get|exchange_codes|EODHD_ in /home/manta/source/repos/manta/trading-data/test/quote_support/seed.py"
  - "grep eodhd_ticker|EODHD_INDEX_EXCHANGE|EODHD_US_EXCHANGE|with_exchange in /home/manta/source/repos/manta/trading-data"
  - "grep refresh_dividends|dividend_refresh|store_dividend_history|refresh_splits|store_split_history|max.credits|_refresh_histories in /home/manta/source/repos/manta/trading-data"
  - "grep MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER in /home/manta/source/repos/manta/trading-data/.env"
  - "grep def run_symbol_list_update|def run_daily_cycle|def check_split|def is_contradicted|^def  in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/split_evidence.py"
  - "grep def run_symbol_list_update in /home/manta/source/repos/manta/trading-data/src"
  - "grep \\bfigi\\b|\\bcik\\b|TICKER_CHANGE|MoveKind\\.MERGE|class MoveKind in /home/manta/source/repos/manta/trading-data/src"
  - "list_files test/fixtures/{polygon,alpaca_actions,alpaca}/* in /home/manta/source/repos/manta/trading-data"
  - "grep source|default|eodhd in /home/manta/source/repos/manta/trading-data/test/integration/test_migrations_029_036.py"
  - "grep import.*eodhd_get|eodhd_get\\( in /home/manta/source/repos/manta/trading-data/src"
  - "grep from manta_trading\\.data\\.adjustment\\.providers import|from manta_trading\\.data\\.adjustment\\.providers\\.? import|adjustment\\.providers import \\( in /home/manta/source/repos/manta/trading-data"
sectionsInDocument: 20
sectionsCovered: 20
effort: xhigh
turns: 82
promptTokens: 3969305
cachedTokens: 3739804
cacheWriteTokens: 229449
completionTokens: 170009
durationSeconds: 654.9
costUsd: 0.675958
costBasis: provider
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: fail
    category: coverage
    summary: "Company identity and the symbol-list switch (D7) have no task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:28"
  - id: F002
    severity: fail
    category: sequencing
    summary: "Task 43 deletes `eodhd_ticker.py` while live modules still import it"
    location: "test/quote_support/seed.py:23"
  - id: F003
    severity: concern
    category: scope
    summary: "Task 43's deletion list omits three stage-4 modules and their tests"
    location: "src/manta_trading/data/universe/reused_tickers.py:198"
  - id: F004
    severity: concern
    category: code-accuracy
    summary: "Task 41d's claim about `_validate_credentials` is wrong, and a stage-4 command stays on EODHD"
    location: "src/manta_trading/cli/commands/data.py:604"
  - id: F005
    severity: concern
    category: success-criteria
    summary: "Task 41d's `rg` criterion fails at its own commit"
    location: "src/manta_trading/data/adjustment/providers/eodhd.py:3"
  - id: F006
    severity: concern
    category: design-conformance
    summary: "Migration 084 omits the `figi` and `cik` columns"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:129"
  - id: F007
    severity: concern
    category: sequencing
    summary: "Task 37 refers forward to Task 45c for a function it must build"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:68"
  - id: F008
    severity: concern
    category: sequencing
    summary: "Task 45b's dry run and its test depend on Task 45c's output"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:246"
  - id: F009
    severity: concern
    category: spec-gap
    summary: "Task 45a Step 3 writes to an unnamed folder that a rerun cannot find"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:230"
  - id: F010
    severity: concern
    category: size
    summary: "Task 44 is too large, and its last step is open-ended"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:217"
  - id: F011
    severity: concern
    category: coverage
    summary: "No test runs the add, re-read, correct, remove sequence through the window store"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:85"
  - id: F012
    severity: note
    category: spec-gap
    summary: "The module that writes and reads the refused-action line is not named"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:147"
  - id: F013
    severity: note
    category: success-criteria
    summary: "Task 38's and 41c's `rg` criterion matches any new name that starts with `refresh_splits` or `refresh_dividends`"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:164"
  - id: F014
    severity: note
    category: uncategorized
    summary: "The EODHD dividend path treats any row not sourced `eodhd` as corrected by us"
    location: "src/manta_trading/data/adjustment/dividend_refresh.py:122"
  - id: F015
    severity: note
    category: uncategorized
    summary: "Task 39 has two code facts to handle"
    location: "src/manta_trading/data/adjustment/k_factor.py:37"
  - id: F016
    severity: note
    category: uncategorized
    summary: "The thresholds named in the file do not exist yet, and the file does not say where they go"
    location: "src/manta_trading/constants.py:1642"
  - id: F017
    severity: note
    category: uncategorized
    summary: "Task 36's inputs are ambiguous"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:55"
  - id: F018
    severity: note
    category: uncategorized
    summary: "Task 37's storage test belongs to Task 38"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:74"
  - id: F019
    severity: note
    category: uncategorized
    summary: "Task 42's commit message does not match its content"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:191"
  - id: F020
    severity: note
    category: uncategorized
    summary: "The load NFR is checked only by a closing run, not in CI"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:290"
  - id: F021
    severity: note
    category: uncategorized
    summary: "The removed-settings rule also covers the slice worktree's copy of `.env`"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:196"
  - id: F022
    severity: note
    category: uncategorized
    summary: "Adding to `REMOVED_SETTINGS` changes the cutover-180 \"installed\" check"
    location: "scripts/cutover_180_alpaca_minutes.py:264"
  - id: F023
    severity: note
    category: uncategorized
    summary: "Commit markers are missing on 41d, 45b and 45c"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:251"
  - id: F024
    severity: note
    category: uncategorized
    summary: "Task 45b's Step 8 does not say whether the spin-offs are stored"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:245"
  - id: F025
    severity: pass
    category: uncategorized
    summary: "Task 38's claim about today's dividend upsert is correct"
    location: "src/manta_trading/data/adjustment/dividend_refresh.py:157"
  - id: F026
    severity: pass
    category: uncategorized
    summary: "Task 41a's claims about the runner and the cutover helper are correct"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:279"
---

# Review: tasks — slice 195

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Company identity and the symbol-list switch (D7) have no task

Stage 4 is "splits, dividends and symbol list" (design L39), and D7 (design L413–475) is its company-identity decision. No task here builds it. Nothing creates `polygon_symbols.py`, `ticker_changes.py`, `merge_history.py`, `exchange_codes.py`, or the `figi`/`cik` columns (migration 084 at L129 has neither; design L608). `MoveKind` has no `TICKER_CHANGE` (`src/manta_trading/data/universe/move_history.py:43`). On `main` the symbol list still reads EODHD (`cli/commands/symbol_list.py:49–51, 77–111`). Also unassigned: the operator commands `instruments update` and `instruments populate-delisted-dates` (design L137–138), the stage-4 changes to `symbol_list_*` and `rebuild.py`, and the stage-4 test changes (design L665–666, L671). Three functional or test requirements have no task: the ticker-change criterion (design L637–639), and the test cases at design L738, L744–745, L751–752 and L772–779. Task 41a's test at L139 and Task 37's ticker-moved split at L75 depend on the same move logic. The projectState (L11–14) says the symbol list "no longer come[s] from EODHD" when this file starts. The design places that switch in stage 4, so either the projectState is wrong or the work sits in a file outside this breakdown. The file must say which.

### [FAIL] Task 43 deletes `eodhd_ticker.py` while live modules still import it

Task 43 deletes `data/eodhd_ticker.py` (L195). Six live files import it: `universe/rebuild.py`, `universe/move_history.py`, `market/schema/migrations/index_symbols.py`, `universe/reused_tickers.py`, `universe/populate_delisted_dates.py` (design L158, confirmed by grep), and `test/quote_support/seed.py:23`. None is repointed in this file. The move to `exchange_codes.py` (design L95) is not a task. As written, Task 43 leaves imports of a deleted module, and its own criterion at L200 fails. Add the move before the deletion, and repoint all six in the same step.

### [CONCERN] Task 43's deletion list omits three stage-4 modules and their tests

The design deletes `universe/eodhd_symbol_list_client.py`, `universe/reused_tickers.py` and `universe/populate_delisted_dates.py` in stage 4 (design L155–157), along with the `populate-delisted-dates` command (design L138). Task 43 names none of them. `reused_tickers.py:198` and `populate_delisted_dates.py:17, 87` still call or import `eodhd_get`, so Task 46's criterion at L293 cannot pass. Their tests (`test/unit/universe/test_reused_tickers.py`, `test_populate_delisted_dates.py`, `test_eodhd_symbol_list_client.py`, `test/unit/cli/commands/test_data_instruments_populate_delisted_dates.py`) are not named either. The "their tests" rule at L198 covers only tests of deleted modules, and these modules are not deleted here.

### [CONCERN] Task 41d's claim about `_validate_credentials` is wrong, and a stage-4 command stays on EODHD

L171 says the function "has one caller left, `refresh-sp500`". On `main` it has four callers: `instruments update` (604), `populate-delisted-dates` (804), `refresh-sp500` (1793) and `ca update` (1917). Task 41d moves only `ca update`, which leaves three. `instruments update` must move to Polygon's list in stage 4 (design L137), and no task changes it. Correct the claim, and give `instruments update` and `populate-delisted-dates` tasks.

### [CONCERN] Task 41d's `rg` criterion fails at its own commit

L181 requires `rg "adjustment.ingest|ingest_corporate_actions|IngestResult|upsert_(splits|dividends)" src test scripts` to find nothing. Two docstrings still name `manta_trading.data.adjustment.ingest`: `providers/eodhd.py:3` and `providers/__init__.py:43`. Task 43 removes or empties those files, and it runs after 41d. Fix the two docstrings in 41d, or move the criterion to after Task 43.

### [CONCERN] Migration 084 omits the `figi` and `cik` columns

The design's stage-4 schema adds `instruments.figi text` and `instruments.cik text` (design L608; also L223). L129 lists only the rounds' state rows, `__bulk_ca__` and the source defaults. This migration is the only schema change in the file, so the two columns belong in it, and D7 (above) must write them.

### [CONCERN] Task 37 refers forward to Task 45c for a function it must build

L68: "That rule is a function of its own: Task 45c gives it the answers saved before the moves." Task 37 builds the function, and 45c comes after it. The function's inputs are the D7 instrument rows and move history, which no task builds (first finding). State the inputs and where they come from.

### [CONCERN] Task 45b's dry run and its test depend on Task 45c's output

L246 says the dry run prints "corrections (Task 45c)", and L249 tests that it "prints each kind of line". Task 45c is written after 45b (L251), so 45b cannot pass its own test. Move the corrections line into 45c, or limit 45b's test to the lines that exist at that point.

### [CONCERN] Task 45a Step 3 writes to an unnamed folder that a rerun cannot find

L230 saves Alpaca's answers "into a folder", and L234 requires that a rerun "goes on after the last saved page". The folder is never named. Step 4 and Task 45c use `195-corporate-actions-{stamp}/` (L231, L264). A new `{stamp}` on each run would hide the first run's pages, and the design says a rerun keeps the first backup files (design L573–574). Name the folder, and state how a rerun finds the first run's folder.

### [CONCERN] Task 44 is too large, and its last step is open-ended

Task 44 (effort 4) combines a comparison module, the `--check` CLI, a cause CSV that keeps hand-filled causes, five cause classifiers, and an open-ended investigation of every difference without a cause. That investigation may end in a change to the Polygon reading and a new test (L218). Move L217–219 into its own task, with its own success criterion. Keep the comparison and the CSV in Task 44, with L221 as its criterion.

### [CONCERN] No test runs the add, re-read, correct, remove sequence through the window store

Design L764 lists "A split added, then read again, then corrected, then removed: the volumes end as they began." Task 38's tests (L85–88) cover refusal, the removal conditions, the old-window rule and "the same window stored twice". None runs the sequence through the window store, which is where the nightly re-read and removal happen. If file 1's `split_store` tests already cover that path, say so here. Otherwise add the case to Task 38.

### [NOTE] The module that writes and reads the refused-action line is not named

Context Summary L44 says "one module writes and reads that line", but no task names it. Task 41b writes the line (L147), and Task 42 reads it (L187). Name the module so the two tasks agree.

### [NOTE] Task 38's and 41c's `rg` criterion matches any new name that starts with `refresh_splits` or `refresh_dividends`

Task 41c's criterion (L164) is a substring match. Task 38 adds functions to `split_refresh.py` and `dividend_refresh.py` without naming them, so a name such as `refresh_splits_window` would fail the criterion. Choose names that avoid the prefix.

### [NOTE] The EODHD dividend path treats any row not sourced `eodhd` as corrected by us

`store_dividend_history` builds `ours` from every row whose source differs from `_SOURCE` (L122). Between Task 38 and Task 41a, rows written as `polygon` would be kept by this path. Task 38 says one constant names the replaceable sources (L82), so the constant must also reach this check.

### [NOTE] Task 39 has two code facts to handle

`Split` and `Dividend` have no `source` field (`k_factor.py:37–64`), so the spin-off reader cannot carry "alpaca" in its result (L95–98). Say how the source reaches `split_store`. Also, `test/unit/data/adjustment/test_traded_bars.py:32` builds `TradedBarsClient(..., transport=...)`. The extracted client must keep that keyword, or "its tests stay as they are" (L94) cannot hold.

### [NOTE] The thresholds named in the file do not exist yet, and the file does not say where they go

`CORPORATE_ACTIONS_WINDOW` (L132), `SWITCH_EVIDENCE_MORNINGS` (L213), and `DIVIDEND_AGREES`, `FOREIGN_DIVIDEND_AGREES` and `SPLIT_RATIO_AGREES` (L42) appear in no source file. The design says thresholds are constants in `constants.py` (design L648). Say so in the tasks that introduce them.

### [NOTE] Task 36's inputs are ambiguous

L55 gives the forward split's folder as "the folder named next", which the following sentence names. L54 gives no date for the Polygon folder. L57 extends `test/fixtures/polygon/README.md`, which is absent on `main`. File 1 or 2 creates it, so this is unverified. Name the folder and date for each source.

### [NOTE] Task 37's storage test belongs to Task 38

"A dividend read whose third page fails stores nothing" (L74). Task 37 writes nothing. Move the assertion to Task 38, or test that the reader returns nothing.

### [NOTE] Task 42's commit message does not match its content

"read corporate actions on demand and watch them" describes the health rows, not an on-demand read. Rename the commit.

### [NOTE] The load NFR is checked only by a closing run, not in CI

Design L646–647 says the load tests need a database CI does not have, and "CI stays as it is". Task 46 runs `test_167` as a closing check (L290). That follows the design's decision. Record it in the runbook.

### [NOTE] The removed-settings rule also covers the slice worktree's copy of `.env`

Design L173–181 says every place that still sets a removed setting must lose it, because `mt` refuses to start with it. It names the slice worktree's copy. Task 43 covers `.env_sample`, `README.md` and the example file, but not that copy. The main checkout's `.env` sets none of the stage-4 keys (checked by count), so only the worktree copy needs the change.

### [NOTE] Adding to `REMOVED_SETTINGS` changes the cutover-180 "installed" check

`_is_installed` is false while any `REMOVED_SETTINGS` key is set in the production env (L264–266). The two new entries make a host that still has them count as not installed for that script. The installer removes the keys, so the effect is small. Mention it in the commit message.

### [NOTE] Commit markers are missing on 41d, 45b and 45c

Markers are optional. 45b and 45c have tested code and no marker, so they will ride along with 45d's commit. Add a marker after 45c if they should stand alone.

### [NOTE] Task 45b's Step 8 does not say whether the spin-offs are stored

"Read the spin-offs once and print the answer." Say whether the read stores them, as the nightly read does.

### [PASS] Task 38's claim about today's dividend upsert is correct

The `ON CONFLICT ... DO UPDATE SET` clause (L157–160) sets amount, currency and fetched_at, but not source. Task 38's "today it keeps the old word" (L82) is accurate.

### [PASS] Task 41a's claims about the runner and the cutover helper are correct

`ca_update_due` and `_advance_ca_sentinel` name `'eodhd'` (runner.py:279, :966). `make_ca_update_fn` has exactly two uses in `daemon run` (data.py:1539, :1660). The head-of-loop block is at runner.py:707–711. `env_remove_keys file owner keys…` (deploy/lib/env_add_keys.sh:121) matches the call Task 45a describes (L232).

### Run Digest

- Response length: 21672 chars
- Response is newline-free: no
- Tool calls made: 81
- Tool calls failed: 3
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 82
- Tokens — prompt / cached / cache write / completion / reasoning: 3969305 / 3739804 / 229449 / 170009 / not computed
- Duration: 654.9 s
- Cost: $0.68 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 26
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 26
- Finding-shaped matches — surviving validation: 26
