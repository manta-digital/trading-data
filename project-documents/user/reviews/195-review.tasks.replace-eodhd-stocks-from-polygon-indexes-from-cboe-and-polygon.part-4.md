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
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 6fba6718406a93731d108a645e3cbc2f39245f15
reviewedBlob: 0de80bcd2573a3f2d3ae3de661dbd20552d2be00
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 106
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md"
    chars: 32329
    sha256: 65a8a838e3acff9e9c323db68fda40ac22e612164c20527d352ff94bf962e446
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 60808
    sha256: fa7277fe6c4326762314172d14f1348637391ab3f9f0ff0ae074a3f71ff83403
    whole: true
filesRead:
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/data/adjustment/split_refresh.py"
  - "src/manta_trading/data/adjustment/dividend_refresh.py"
  - "src/manta_trading/data/adjustment/traded_bars.py"
  - "src/manta_trading/data/adjustment/k_factor.py"
  - "src/manta_trading/config/__init__.py"
  - "test/unit/test_cutover_180.py"
  - "scripts/cutover_180_alpaca_minutes.py"
  - "src/manta_trading/data/acquisition/pass_runs.py"
  - "src/manta_trading/data/adjustment/__init__.py"
  - "src/manta_trading/cli/commands/health_rounds.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "README.md"
  - "test/unit/test_settings.py"
  - "test/unit/cli/commands/test_data_instruments_update.py"
searches:
  - "list_files .git/refs/** in ."
  - "list_files src/manta_trading/data/adjustment/**/*.py in ."
  - "list_files src/manta_trading/api/*.py in ."
  - "list_files scripts/*195* in ."
  - "list_files **/migrations/*.py in ."
  - "list_files src/manta_trading/data/universe/*.py in ."
  - "list_files deploy/lib/*.sh in ."
  - "grep eodhd_ticker in ."
  - "grep _validate_credentials in src"
  - "grep make_ca_update_fn|run_ca_update|max_credits|max-credits|max\\.credits in ."
  - "grep adjustment\\.ingest|ingest_corporate_actions|IngestResult|upsert_splits|upsert_dividends|from \\.ingest|from \\.\\.ingest in ."
  - "grep eodhd_get in ."
  - "grep eodhd_ticker in src"
  - "grep eodhd_ticker in test"
  - "grep eodhd_get in src"
  - "grep make_ca_update_fn|run_ca_update|max_credits|max-credits in src"
  - "grep make_ca_update_fn|run_ca_update|max_credits|max-credits|_refresh_histories|refresh_splits|refresh_dividends in test"
  - "grep adjustment\\.ingest|ingest_corporate_actions|IngestResult|upsert_splits|upsert_dividends in test"
  - "grep _validate_credentials|^def |^@.*command|\\.command\\(|add_typer|typer\\.Typer in src/manta_trading/cli/commands/data.py"
  - "grep ca_update_due|_advance_ca_sentinel|__bulk_ca__|'eodhd'|\"eodhd\"|def _loop|_refresh_histories|_run_ca_update|self\\._run_ca_update in src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep PRICE_CHECK_SYMBOLS_PER_DAY|SPLIT_REFRESH_|DIVIDEND_REFRESH_|CORPORATE_ACTIONS_WINDOW|DAILY_PRICES|SPLITS|DIVIDENDS in src"
  - "grep MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER|daily_provider|corporate_actions_provider|DailyProviderName|REMOVED_SETTINGS|SERVICE_ENV_REMOVED_KEYS in ."
  - "grep splits|dividends|corporate|ca update|EODHD|eodhd in README.md"
  - "grep ^(def |async def |class |[A-Z_]+ *(: *\\w+.*)?= ) in src/manta_trading/data/adjustment/split_refresh.py"
  - "grep ^(def |async def |class |[A-Z_]+ *(: *\\w+.*)?= ) in src/manta_trading/data/adjustment/dividend_refresh.py"
  - "grep ^(def |async def |class |    async def |    def )|policy|transport|headers|Split\\(|Dividend\\(|source in src/manta_trading/data/adjustment/traded_bars.py"
  - "grep ^(class |def |[A-Za-z_]+ *[:=] )|source|rate|ratio in src/manta_trading/data/adjustment/k_factor.py"
  - "grep ^(def |class |[A-Z_]+ *[:=] |    \\w+:)|Round\\(|def  in src/manta_trading/data/adjustment/refresh_queue.py"
  - "grep refresh_splits|refresh_dividends|_refresh_histories|store_dividend_history|split_refresh|dividend_refresh in src"
  - "grep store_split_history|store_dividend_history|refresh_dividends|refresh_splits|_upsert\\(|_delete\\( in test"
  - "grep env_remove_keys|env_add_keys\\(|^[a-z_]+\\(\\)|^[a-z_]+\\s*\\(\\)\\s*\\{ in deploy/lib"
  - "grep SERVICE_ENV_REMOVED_KEYS|REMOVED in deploy"
  - "grep MT_ in deploy/manta-trading.env.example"
  - "grep MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER|daily_provider|corporate_actions_provider|DailyProviderName|REMOVED_SETTINGS|eodhd_api_key|EODHD_API_KEY in src/manta_trading/config/__init__.py"
  - "grep MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER|daily_provider|corporate_actions_provider|DailyProviderName|REMOVED_SETTINGS|SERVICE_ENV_REMOVED_KEYS in test"
  - "grep MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER|daily_provider|corporate_actions_provider|REMOVED_SETTINGS|SERVICE_ENV_REMOVED_KEYS|DailyProviderName in scripts"
  - "grep health_rounds|health_daily_sources|pass_runs|detail in src/manta_trading/cli/commands"
  - "grep ^(def |async def |class )|eodhd_api_key|MT_EODHD|EODHD_API|_EODHD_BASE|eodhd_get|CallType\\.|polygon_session|api_key|quota|QuotaBucket in src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep eodhd|EODHD|eodhd_api_key|CallType\\.EOD|\\bQuotaBucket\\b|run_daily_refetch in src/manta_trading/cli/commands/data.py"
  - "grep run_daily_refetch|run_daily_cycle|def _pull_fetch_inner|eodhd|EODHD in src"
  - "grep \\b08[0-9]\\b in src/manta_trading/market/schema"
  - "grep \\b08[0-9]\\b|migration.*\\b07[5-9]\\b in test"
  - "grep pass_runs in src/manta_trading/market/schema"
  - "list_files src/manta_trading/cli/commands/health_*.py in ."
  - "grep \"0(7[6-9]|8[0-9])_|0(7[6-9]|8[0-9])_[a-z_]+ in src/manta_trading"
  - "grep \\bdetail\\b in src/manta_trading/market/schema/migrations/minute.py"
  - "grep \\bdetail\\b in src/manta_trading/data/acquisition"
  - "grep 083|084|08[0-9]_|\\b0[78][0-9]\\b in test/unit/test_schema_migrations.py"
  - "grep \"id\": \"\\d{3}_[a-z_0-9]+\" in src/manta_trading/market/schema/migrations"
  - "grep def _daily_detail|def _open_daily_run|def _close_daily_run|_daily_detail\\(|finish_pass|def finish|def start|def record|def _finish|def _open in src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep ^(def |async def |class )|def .*detail|SET ended_at|SET detail|detail =  in src/manta_trading/data/acquisition/pass_runs.py"
  - "list_files {test/unit/data/acquisition/daemon/test_runner_ca_update.py,test/integration/test_ca_update.py,test/unit/data/acquisition/daemon/test_daily.py,test/unit/data/acquisition/daemon/test_daily_completion_flag.py,test/unit/data/acquisition/daemon/test_daily_resume_behavior.py,test/unit/cli/commands/test_d\u2026 in ."
  - "grep pass_runs|detail|set_detail|PassRun|pass_run in src/manta_trading/data/universe/symbol_list_report.py"
  - "grep def read_history_weeks|def require_passed|def env_remove_keys|DIVIDEND_AGREES|SPLIT_RATIO_AGREES|FOREIGN_DIVIDEND|CORPORATE_ACTIONS_WINDOW|SWITCH_EVIDENCE|ACCURACY_BUDGET\\s*[:=] in ."
  - "list_files /home/manta/provider-compare/** in ."
  - "grep traded_bars\\.|TradedBarsClient\\(|_headers|_policy|_transport|_URL|_read_page|_to_frame in test"
  - "grep SPLIT_REFRESH|DIVIDEND_REFRESH|PRICE_CHECK_SYMBOLS_PER_DAY|CORPORATE_ACTIONS_WINDOW|from manta_trading\\.data\\.adjustment\\.providers|from manta_trading\\.data\\.adjustment import|adjustment\\.providers\\.(eodhd|bulk_ca|_http)|acquisition\\.daily\\.provider|daily\\.providers in test"
  - "list_files test/fixtures/** in ."
  - "grep traded_bars|TradedBarsClient in test"
  - "grep health_daily|health_rounds|health_rounds_|SPLITS|DIVIDENDS|\"splits\"|\"dividends\" in test"
  - "grep test_health_fails_until_every_listed_symbol_is_read|EODHD_BULK_EOD_BASE_COST in test"
  - "grep splits|dividends|SPLITS|DIVIDENDS|daily prices|ROUNDS|rounds in test/unit/cli/commands/test_health_rounds.py"
  - "grep splits|dividends|SPLITS|DIVIDENDS in test/unit/cli/commands/test_data_health.py"
  - "grep eodhd|EODHD|MT_EODHD|api_key|daily_provider|corporate_actions_provider in test/unit/cli/commands/test_data_pull.py"
  - "grep check_round|health_rounds|_ROUNDS|ROUND_ in src"
  - "grep DEFAULT 'eodhd'|default 'eodhd'|source\\s+text\\s+(NOT NULL\\s+)?DEFAULT|ALTER COLUMN source in src/manta_trading/market/schema"
  - "grep def run_symbol_list_update|def run_symbol_list|def _validate in src"
  - "grep _http|fetch_with_retry in src/manta_trading/data/kalshi/constants.py"
  - "grep CA_INGEST_SPLITS|CA_INGEST_DIVIDENDS|\"--reset\"|\"--verify\"|\"--stop-when-done\" in src"
  - "grep ^def |^from |^import |^__all__ in src/manta_trading/data/adjustment/providers/eodhd.py"
  - "grep def test_health_fails_until|SPLITS|split_refresh|refresh_splits|from manta_trading\\.data\\.adjustment\\.refresh_queue|stamp_turn|read_due_symbols in test/integration/test_split_refresh.py"
  - "grep source|ON CONFLICT|DO UPDATE|'eodhd' in src/manta_trading/data/adjustment/ingest.py"
  - "grep ca update|ca_update|--max-credits|max-credits in project-documents/user/runbooks/100-production-operations.md"
  - "grep adjustment\\.providers|acquisition\\.daily\\.provider|acquisition\\.daily\\.providers|acquisition\\.daily import|providers\\._http|bulk_ca|eodhd_ticker|from manta_trading\\.data\\.acquisition\\.daily in scripts"
  - "grep adjustment\\.providers|acquisition\\.daily\\.provider|acquisition\\.daily\\.providers|acquisition\\.daily import|providers\\._http|from manta_trading\\.data\\.acquisition\\.daily in src"
  - "grep adjustment\\.providers|acquisition\\.daily\\.provider|acquisition\\.daily\\.providers|acquisition\\.daily import|providers\\._http in test"
  - "grep reject_removed_settings|reject_renamed_settings|def __init__|class Settings|env_file= in src/manta_trading/config/__init__.py"
  - "grep reject_removed_settings in ."
  - "grep Settings\\(|from manta_trading\\.config import|import Settings|timescale_db_url|MT_TIMESCALE_DB_URL|env_remove_keys|CHECKOUT_ENV\\b in scripts/cutover_180_alpaca_minutes.py"
  - "grep ^ENV_FILE|ENV_FILE\\s*=|_env_file|env_file= in src/manta_trading/config/__init__.py"
  - "grep _env_file|env_file|\\.env\\b|chdir|MT_DAILY_PROVIDER in test/conftest.py"
  - "grep ^(MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER|MT_MINUTE_PROVIDER|MT_MINUTE_HISTORY_START|MT_MINUTE_FIRING_DAYS)= in .env"
  - "grep Settings\\(\\) in test"
sectionsInDocument: 21
sectionsCovered: 3
sectionsNotCovered:
  - "Task 36: Real answers of splits, dividends and spin-offs (effort 1)"
  - "Task 37: Reading splits and dividends from Polygon (effort 2)"
  - "Task 38: Storing them (effort 3)"
  - "Task 39: Spin-offs (effort 3)"
  - "Task 40: The history of a stock from Alpaca (effort 3)"
  - "Task 41a: Splits and dividends as a step of the daily pass (effort 3)"
  - "Task 41b: Spin-offs, and what was refused (effort 2)"
  - "Task 41c: The rounds through all symbols go (effort 2)"
  - "Task 41d: `mt data ca update` (effort 2)"
  - "Task 42: Health rows for the actions (effort 1)"
  - "Task 43: Delete the EODHD readers and their settings (effort 2)"
  - "Task 44a: The evidence for the switch (effort 3)"
  - "Task 44b: The causes of the mornings saved so far (effort 2)"
  - "Task 45a: The cutover of stage 4, up to the installation (effort 3)"
  - "Task 45b: The cutover of stage 4, companies (effort 3)"
  - "Task 45c: The cutover of stage 4, stored history (effort 3)"
  - "Task 45d: The cutover of stage 4, its end (effort 2)"
  - "Task 46: Close stage 4 (effort 2)"
effort: xhigh
turns: 107
promptTokens: 6179556
cachedTokens: 5893008
cacheWriteTokens: 286484
completionTokens: 220669
durationSeconds: 870.3
costUsd: 0.97763
costBasis: provider
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: ambiguity
    summary: "Task 38 leaves two split writers, and the file never says which survives"
    location: "src/manta_trading/data/adjustment/split_refresh.py:103"
  - id: F002
    severity: concern
    category: correctness
    summary: "Task 41b's refused-actions line is overwritten when the daily row closes"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:565"
  - id: F003
    severity: concern
    category: sequencing
    summary: "Task 41c deletes `SPLITS` and `DIVIDENDS` but leaves import-time and stamping uses of them"
    location: "src/manta_trading/data/adjustment/dividend_refresh.py:43"
  - id: F004
    severity: concern
    category: sequencing
    summary: "Task 41c leaves the per-symbol EODHD readers and their imports, so Task 43 breaks two modules and the stated `rg` checks fail"
    location: "src/manta_trading/data/adjustment/split_refresh.py:39"
  - id: F005
    severity: concern
    category: test-coverage
    summary: "Task 41d understates the rewrite of `test_data_ca.py`"
    location: "test/unit/cli/commands/test_data_ca.py:121"
  - id: F006
    severity: concern
    category: sequencing
    summary: "A removed key stops every `Settings()` in a checkout whose `.env` still sets it, and the cutover's first step can hit this before Step 5 removes it"
    location: "src/manta_trading/config/__init__.py:149"
  - id: F007
    severity: concern
    category: correctness
    summary: "Step 8 reads spin-offs only \"of the window\", which may not reach the four autumn spin-offs"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:266"
  - id: F008
    severity: concern
    category: sequencing
    summary: "Phase 7 orders the release before the evidence check, and installing the release is itself the switch"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:321"
  - id: F009
    severity: note
    category: ambiguity
    summary: "Task 41a does not say who creates `refused_actions.py`"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:57"
  - id: F010
    severity: note
    category: ambiguity
    summary: "The new thresholds have no home in `constants.py`"
    location: "src/manta_trading/constants.py:1642"
  - id: F011
    severity: note
    category: correctness
    summary: "Task 41c omits `_max_credits_exhausted`, which still reads the field it removes"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:464"
  - id: F012
    severity: note
    category: ambiguity
    summary: "Migration 084's track is not named"
    location: "src/manta_trading/market/schema/migrations/minute.py:3147"
  - id: F013
    severity: note
    category: scope
    summary: "Task 39 bundles three deliverables under one commit message"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:122"
  - id: F014
    severity: note
    category: ambiguity
    summary: "Step 9 names \"the rollups\" without naming a command"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:296"
  - id: F015
    severity: note
    category: test-coverage
    summary: "Stale `daily_provider` lines in three test files"
    location: "test/unit/cli/commands/test_data_ca.py:39"
  - id: F016
    severity: note
    category: correctness
    summary: "The stage-180 cutover's install check reads `REMOVED_SETTINGS`"
    location: "scripts/cutover_180_alpaca_minutes.py:264"
  - id: F017
    severity: note
    category: coverage
    summary: "Claims about files outside this checkout are unverified"
    location: "unverified"
  - id: F018
    severity: pass
    category: coverage
    summary: "Task 41d's `rg` criterion holds once its named edits are made"
    location: "src/manta_trading/data/adjustment/ingest.py:114"
  - id: F019
    severity: pass
    category: coverage
    summary: "Task 41b's precedent exists"
    location: "src/manta_trading/data/universe/symbol_list_report.py:165"
  - id: F020
    severity: pass
    category: coverage
    summary: "`TradedBarsClient` keeps the parameters Task 39 names"
    location: "src/manta_trading/data/adjustment/traded_bars.py:37"
---

# Review: tasks — slice 195

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 38 leaves two split writers, and the file never says which survives

Task 38 (line 93) adds `store_split_window` beside `store_split_history`. That function already implements the contradiction and "moved" rules (lines 103–131) and writes through its own `_upsert` and `_delete` (lines 213–245), not through `split_store`. Task 38 says "the rules on contradicting prices stay" and "splits are written and removed only through split_store". It names `store_dividend_history` (line 95) but never `store_split_history`, and no other task mentions it either. The design says file 1 routes `split_refresh.py` through `split_store` (design line 112). Even so, the file has to say whether `store_split_history` is kept, renamed or deleted, or two functions will carry the same rules. Fix: state the fate of both `store_split_history` and `store_dividend_history`, and say the new window functions reuse their rules rather than copy them.

### [CONCERN] Task 41b's refused-actions line is overwritten when the daily row closes

Line 163 says to write the line "into the pass's detail" but not how it survives the close. `_close_daily_run` writes `detail=_daily_detail(report)` (runner.py:574). That returns "N symbols attempted" or "no actionable work" (runner.py:148–160). `PassRunRepository.close` replaces the column outright (pass_runs.py:255–262). The failure path also closes with `detail=type(exc).__name__` (runner.py:737–747), and Task 41a line 148 sends a failed CA read down that path. Task 41a moves the read inside `run_daily_cycle` (line 145), so the line is written before the close and lost on every pass that refuses. Task 41b's test at line 166 would catch this. The file should still name the fix: the close must carry the line on both paths, by extending `_daily_detail` or by appending.

### [CONCERN] Task 41c deletes `SPLITS` and `DIVIDENDS` but leaves import-time and stamping uses of them

`_SOURCE: Final = DIVIDENDS.provider` (line 43) runs at import, and `DIVIDENDS` is imported at lines 33–37. Once line 172 removes it, importing `dividend_refresh.py` fails. That takes down `store_dividend_history`, which Task 38 keeps (line 95), and `test_price_check.py`, which imports the module at line 19. `store_dividend_history` also stamps `DIVIDENDS` (line 164). `store_split_history` stamps `SPLITS` (split_refresh.py:126), and `_upsert` uses `SPLITS.provider` (split_refresh.py:241). Task 41c names none of these. So the commit at line 182 would not be at a working point. Fix: name the stamp removals with the monthly turns, and say that `_SOURCE` becomes the Task 38 constant.

### [CONCERN] Task 41c leaves the per-symbol EODHD readers and their imports, so Task 43 breaks two modules and the stated `rg` checks fail

`_fetch_history` in `split_refresh.py` (lines 179–191) and `dividend_refresh.py` (lines 199–211) is the only per-symbol EODHD reader left. It uses `eodhd_get` (split_refresh.py:32, dividend_refresh.py:25), `parse_splits` and `splits_url` (split_refresh.py:40), and `parse_dividends` and `dividends_url` (dividend_refresh.py:29–32). `split_refresh.py:39` imports `fetch_bulk_splits` from `providers/bulk_ca.py`, used by `read_changed_symbols` (line 83). Task 41c covers "the comparison with EODHD's daily lists" but names none of these imports or helpers. Task 43 (line 211) deletes `providers/eodhd.py`, `_http.py` and `bulk_ca.py` "whose last importers are in this list". These two modules are not in that list, so the claim is false. Two more things break the stated criteria. `__all__` still exports `"refresh_splits"` (split_refresh.py:251) and `"refresh_dividends"` (dividend_refresh.py:214), so the Task 41c `rg` (line 180) still matches. If `_fetch_history` survives, Task 46's `rg "import.*eodhd_get|eodhd_get\("` (line 315) matches split_refresh.py:32 and 181 and dividend_refresh.py:25 and 201. The module docstring at split_refresh.py:1–18 also still describes the nightly EODHD refresh. Fix: Task 41c deletes `_fetch_history`, `read_changed_symbols` and both `__all__` entries, and Task 43 removes the remaining imports.

### [CONCERN] Task 41d understates the rewrite of `test_data_ca.py`

Line 194 says `test_data_ca.py` "no longer imports EODHD_BULK_EOD_BASE_COST" and names nothing else. The file patches `providers.bulk_ca.fetch_bulk_splits` and `fetch_bulk_dividends` (lines 121–125, 178–179, 335–339, 370–371). It patches `adjustment.ingest.upsert_splits` and `upsert_dividends` (lines 129–133, 342–343, 372–373). It patches `ingest_corporate_actions` (lines 208, 232, 263) and imports `IngestResult` (lines 196, 220, 246). Deleting `bulk_ca` (Task 43) and `ingest.py` (line 188) breaks all of these. The file is named, so this is not a missing test. But the description leads a junior to fix one import and leave about ten failing cases. Fix: say the `ca update` cases are rewritten against the Polygon reader and the pass's storing functions, and that the patches move to them.

### [CONCERN] A removed key stops every `Settings()` in a checkout whose `.env` still sets it, and the cutover's first step can hit this before Step 5 removes it

Task 43 (line 212) adds both keys to `REMOVED_SETTINGS`. `Settings.__init__` calls `reject_removed_settings(env_file)` (config/__init__.py:149) on `ENV_FILE = ".env"` (line 30), which is read from the working directory. Thirty-four `Settings()` calls in nine test files read that file; `test_daily.py` alone has six. The task file removes the keys from the main checkout's `.env` only in Step 5 (line 253). It does not say the working copy's `.env` loses them in Task 43, although the design's rule (design lines 174–182) says every place that still sets a removed key must lose it. Step 1 (line 249) and the Phase 7 `--evidence` run (line 321) both come before Step 5. If either builds `Settings()`, or copies the check that `cutover_180` runs at its first step (`reject_removed_settings(CHECKOUT_ENV)`, scripts/cutover_180_alpaca_minutes.py:243–245), it refuses before it can remove the keys. Fix: say which step removes the keys first, that Steps 1 to 4 read the database URL without `Settings()`, and what the working copy's `.env` must hold when Task 43 lands.

### [CONCERN] Step 8 reads spin-offs only "of the window", which may not reach the four autumn spin-offs

Step 8 reads "the spin-offs of the window". The nightly read covers `CORPORATE_ACTIONS_WINDOW`, 30 days (line 148; Task 41b line 162). Task 36 (line 68) places CTVA, MSGK, ENVX and IP in the folder `history-2026-10-01-2026-12-29`, and the design's functional requirement (design line 643) needs their ratios stored. Unless all four ex-dates fall within the 30 days before the Step 8 run, nothing in the plan stores them. Task 39's tests use fixtures only. Alpaca's answer reaches back to 2016 (line 54), so Step 8 can read from 2016-01-04, as Step 3 reads Polygon's splits (line 251). Fix: name the start of Step 8's read, and have the cutover check that the four events are stored.

### [CONCERN] Phase 7 orders the release before the evidence check, and installing the release is itself the switch

The final section reads "Release, then `scripts/cutover_195_corporate_actions.py --evidence …`". Installing the stage-4 code switches splits, dividends and the symbol list, because the new daily pass has no EODHD path (Tasks 40, 41a, 43). Step 5 is where the install belongs (line 253). The design's rule (D9, design lines 521–538) is that the switch refuses until ten mornings are saved and every difference has a cause. If "release" means install, the switch happens before the evidence exists. Fix: say the release is merged and tagged only, and that the install happens in Step 5 after `--check` passes.

### [NOTE] Task 41a does not say who creates `refused_actions.py`

The Context Summary names `data/adjustment/refused_actions.py` as the one module that writes and reads the line (line 57). Task 41b writes the line (line 163), and Task 42 reads it (line 201), but no task lists the module as a file to create.

### [NOTE] The new thresholds have no home in `constants.py`

`CORPORATE_ACTIONS_WINDOW` (line 148), `SPLIT_RATIO_AGREES`, `DIVIDEND_AGREES` and `FOREIGN_DIVIDEND_AGREES` (line 55), and `SWITCH_EVIDENCE_MORNINGS` (line 229) do not exist yet. The design says thresholds are constants in `constants.py` (design line 651). The block at lines 1642–1653 holds the window constants that Task 43 removes.

### [NOTE] Task 41c omits `_max_credits_exhausted`, which still reads the field it removes

Line 173 removes `max_credits` from the runner's configuration (field at runner.py:124). The loop reads it through `_max_credits_exhausted` (runner.py:464–467, called at 471–475). Removing the field alone breaks the loop, so the method should be named.

### [NOTE] Migration 084's track is not named

The `instruments`, `splits`, `dividends` and `acquisition_state` migrations all live in this track. Its last id on `main` is `080_session_accuracy`, which `test_schema_migrations.py:1357` pins. Task 41a line 144 should say that 084 goes in this track and that the pinned id moves.

### [NOTE] Task 39 bundles three deliverables under one commit message

Lines 109 (the client extraction), 110–114 (the spin-off writer) and 115 (the Alpaca split and dividend reader, which only the cutover uses) are three separate pieces. The commit at line 122 names only the second. Moving line 115 to the cutover tasks, or naming all three in the commit, would make the unit clearer.

### [NOTE] Step 9 names "the rollups" without naming a command

"The rollups, by `cutover_195_common.py`" does not say which function or command runs. The design names no rollup step for stage 4. Its only named jobs are the D4 jobs for stage 1 and the D12 jobs for stage 3. The helper is not on `main` to check.

### [NOTE] Stale `daily_provider` lines in three test files

Lines 39–40 of `test_data_ca.py`, line 19 of `test_data_instruments_update.py` and line 32 of `test_data_instruments_populate_delisted_dates.py` set `daily_provider.value` on `MagicMock` settings. They keep passing after Task 43. The comment at `test_data_ca.py:39` is wrong: `_validate_credentials` reads only `eodhd_api_key` (cli/commands/data.py:370–379). The lines should go with the field.

### [NOTE] The stage-180 cutover's install check reads `REMOVED_SETTINGS`

`_is_installed` returns False while any `REMOVED_SETTINGS` key still has a value in the production env (lines 264–266). Task 43 adds two keys, so a rerun of the stage-180 cutover would reinstall until the stage-195 cutover removes them. Only a rerun is affected.

### [NOTE] Claims about files outside this checkout are unverified

The slice branch is not in this checkout (only `main` and `origin/main` refs exist). These are unverified because they are on the slice branch or outside the working directory: `api/polygon.py`, `split_store.py`, `polygon_session.py`, `polygon_symbols.py`, `health_daily_sources.py`, `cutover_195_common.py`, `require_passed`, `to_polygon_symbol`, `scripts/cut_195_fixtures.py`, and `test/fixtures/polygon/README.md`, which is absent on `main`. The `/data/provider-compare` and `~/provider-compare` contents (the seven answer-file names, the `history-` folder, and "DIVIDEND_AGREES (0.5%, as in the daily comparison)") were blocked. If you want them checked, add that directory to the workspace and I will re-run those checks.

### [PASS] Task 41d's `rg` criterion holds once its named edits are made

The importers of `ingest` are `data.py:1925, 1959, 1994–1995` (Task 41d), `runner.py:837–860` (Task 41a), `adjustment/__init__.py:12–34` (Task 41d), and `test_data_ca.py` (Task 41d). The only matches left after those edits are docstrings in `providers/eodhd.py:3` and `providers/__init__.py:43`, which Task 43 handles.

### [PASS] Task 41b's precedent exists

`symbol_list_report.py` writes and parses its own `pass_runs.detail` lines (`parse_detail`, line 165), so "as `symbol_list_report.py` does" is accurate.

### [PASS] `TradedBarsClient` keeps the parameters Task 39 names

`policy` and `transport` are keyword parameters (lines 37–38). `test/unit/data/adjustment/test_traded_bars.py:32` constructs the client with `transport=`, so its tests stay as they are.

### Run Digest

- Response length: 28890 chars
- Response is newline-free: no
- Tool calls made: 106
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 107
- Tokens — prompt / cached / cache write / completion / reasoning: 6179556 / 5893008 / 286484 / 220669 / not computed
- Duration: 870.3 s
- Cost: $0.98 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 20
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 20
- Finding-shaped matches — surviving validation: 20
