---
docType: review
layer: project
reviewType: slice
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
targetKind: slice
rulesSource: project
conventionsSource: none
projectRules: []
project: trading-data
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: 49e3057b0707467daf7fc2cbfa8929738ac57150
reviewedBlob: bb73ee7b187a8f3ea2a0d8f492d5f2665f18a84b
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 78
injected:
  - key: input
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 35249
    sha256: f0a0011ae4d1f9d8c779946eaf5822d689b9160033f53f7921c0a2e47a7bf5bf
    whole: true
  - key: against
    path: "project-documents/user/architecture/140-arch.data-quality-operations.md"
    chars: 104549
    sha256: 27f50a6d333f355fc9081ed194bec8acbc2cfec942030ac473cf718622942ea3
    whole: true
filesRead:
  - "src/manta_trading/market/schema/migrations/index_symbols.py"
  - "src/manta_trading/data/adjustment/providers/__init__.py"
  - "src/manta_trading/data/acquisition/daily/provider.py"
  - "src/manta_trading/api/http_retry.py"
  - "src/manta_trading/config/__init__.py"
  - "src/manta_trading/data/quality/polygon_daily.py"
  - "src/manta_trading/logging.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/cli/commands/data.py"
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "src/manta_trading/data/adjustment/ingest.py"
  - "src/manta_trading/data/universe/move_history.py"
  - "src/manta_trading/api/credit_report.py"
  - "src/manta_trading/api_server/routes/operations.py"
  - "deploy/lib/service_env.sh"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
searches:
  - "grep (?i)eodhd in /home/manta/source/repos/manta/trading-data/src"
  - "list_files project-documents/user/architecture/140-slices.data-quality-operations.md in ."
  - "list_files src/manta_trading/**/{http_retry,price_check,polygon_daily,symbols,update_data_gaps,calendar_reconcile,split_refresh,dividend_refresh,ingest,refresh_queue,health_rounds,reused_tickers,populate_delisted_dates,quota,credit_report,overview,lists,move_history,venue_mapping,bulk_ca,symbol_list_update,sym\u2026 in ."
  - "grep (from\\s+\\S*(eodhd|bulk_ca|quota|reused_tickers|populate_delisted|credit_report|eodhd_sync|eodhd_account|eodhd_ticker|daily\\.provider|daily\\.providers|adjustment\\.providers|eodhd_symbol_list|eodhd_classification)\\S*\\s+import|import\\s+\\S*(eodhd|bulk_ca|quota|reused_tickers|populate_delisted|credit_rep\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep (?i)(eodhd|DAILY_PROVIDER|CORPORATE_ACTIONS_PROVIDER) in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep (?i)eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/config/__init__.py"
  - "grep REMOVED_SETTINGS|SERVICE_ENV_REMOVED_KEYS|MT_EODHD_API_KEY|MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER|MT_EODHD_DAILY_LIMIT in /home/manta/source/repos/manta/trading-data"
  - "grep (?i)eodhd\\.com|api_token in /home/manta/source/repos/manta/trading-data/src"
  - "grep (backoff|retry|15|60) in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/providers/_http.py"
  - "grep (?i)(backoff|_RETRY|retry_wait|sleep|\\[15|15,|60\\.0|\\(15) in /home/manta/source/repos/manta/trading-data/src/manta_trading/api/eodhd_sync.py"
  - "grep REMOVED_SETTINGS in /home/manta/source/repos/manta/trading-data"
  - "grep migrate_cold_start|def |eodhd|api_key in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality/migrate_cold_start.py"
  - "grep migrate_cold_start|reject_removed_settings in /home/manta/source/repos/manta/trading-data"
  - "grep __bulk_ca__|def run_ca_update|def _loop|ACCURACY_BUDGET|SYMBOL_LIST_MAX_DELIST_FRACTION|^MAX_RETRY_COUNT|POLYGON_LOCK|POLYGON_|DAILY_REFRESH_TRAILING|DAILY_OWED|CORPORATE_ACTIONS_WINDOW|STOCK_BARS_MIN|INDEX_CHECK|ROUNDED_PRICE|PRICE_SOURCES_AGREE|^HISTORY|OFF_TAPE_SHARE|CALC|\\.INDX|INDEX_SUFFIX in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ca_update|def _bulk|bulk_ca|provider in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep acquisition_state.*provider|provider.*acquisition_state|JOIN acquisition_state|LEFT JOIN acquisition_state|acquisition_state\\s+\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep (?i)(provider) in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep (eodhd_type|eodhd_exchange|delisted_at_eodhd) in /home/manta/source/repos/manta/trading-data/src"
  - "grep (splits|dividends|daily_prices)['\"]?\\s*[:,)=]|ROUND|round_name|ROUNDS in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/refresh_queue.py"
  - "grep @\\w+\\.command\\(|add_typer|Typer\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
  - "grep (?i)eodhd|ProviderType\\.|DailyProviderName|build_daily_provider|build_corporate in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep (?i)eodhd|ProviderType|DailyProvider|CorporateActions in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/provider.py"
  - "grep (?i)eodhd|credit in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health.py"
  - "grep _validate_\\w*|_eodhd\\w*|eodhd_key\\w*|def _\\w*key\\w*|QUOTA_BUCKET_VAR in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep INSERT INTO (splits|dividends)\\b|DEFAULT 'eodhd'|sp500-snapshot|OnCalendar|\\b12:35\\b|\\b00:35\\b in /home/manta/source/repos/manta/trading-data"
  - "grep asyncio\\.run|2016|recently split|Alpaca in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/price_check.py"
  - "grep (?i)(figi|cik|close_only) in /home/manta/source/repos/manta/trading-data/src"
  - "grep 195|181 in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep ^#+ .*|^\\|? ?\\*?\\*?(19[0-9]|18[0-9]|17[0-9])\\b|EODHD|Polygon in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep class MoveKind|RENAME|TICKER_CHANGE|with_exchange|eodhd|DELISTED in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/move_history.py"
  - "grep def update_data_gaps|provider\\s*[:=]|provider: str|provider= in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/update_data_gaps.py"
  - "list_files /home/manta/source/repos/manta/* in ."
  - "grep (?i)eodhd(?!_type|_exchange) in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/historical_minute"
  - "grep (?i)eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/bar_prices.py"
  - "grep (?i)eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep (?i)eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/providers/types.py"
  - "grep eodhd|credit|CreditUsage in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/operations.py"
  - "grep env_remove_keys|SERVICE_ENV_REMOVED_KEYS|CHECKOUT_ENV|\\.env\\b in /home/manta/source/repos/manta/trading-data/deploy"
  - "list_files **/{test_review_fixes_912,test_credit_report,test_lists,test_settings,test_install_production,test_data_ca,test_symbol_list_diff,test_daily_volume_refresh,test_split_refresh,test_operations_serving,test_overview_gather,test_189_operations_nfr,test_167_data_status_nfr,test_api_docs,test_openapi_opera\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep ENV_FILE\\b|env_file=|_names_in_use\\(|reject_removed_settings\\(env_file\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/config/__init__.py"
  - "grep MT_EODHD|MT_DAILY_PROVIDER|MT_CORPORATE|MT_EODHD_DAILY_LIMIT in /home/manta/source/repos/manta/trading-data/deploy"
  - "grep QUOTA_BUCKET_VAR\\s*[:=]|from manta_trading.data.acquisition.quota|QuotaBucket\\(|CallType\\.|QuotaWaitAborted in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon"
  - "grep provider-compare|176_000_001|POLYGON_LOCK|systemctl (stop|mask|disable) in /home/manta/source/repos/manta/trading-data"
  - "grep eodhd_exchange\\s+(TEXT|text)|eodhd_type\\s+(TEXT|text)|delisted_at_eodhd\\s+BOOLEAN|eodhd_exchange.*NOT NULL|eodhd_type.*NOT NULL in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep (?i)polygon|XNAS|XNYS|primary_exchange|^def |^[A-Z_]+ =  in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/venue_mapping.py"
  - "grep class EodhdType|^\\s+[A-Z_]+ = \"|COMMON|ETF|INDEX in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/eodhd_classification.py"
  - "grep ^[A-Za-z] in /home/manta/source/repos/manta/trading-data/config/lists/sp500-snapshot.txt"
  - "list_files {docs/api/reference.md,docs/api/agents.md,docs/api/openapi.json,project-documents/user/reference/daily-price-quality.md,project-documents/user/runbooks/100-production-operations.md,README.md,.env_sample} in /home/manta/source/repos/manta/trading-data"
  - "grep \"076_|076_[a-z_]+|daily_weekly_ohlcv|daily_monthly_ohlcv|add_continuous_aggregate_policy|start_offset.*21|21 days|INTERVAL '21 in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep from manta_trading\\.data\\.universe\\.(symbol_list_\\w+|rebuild|reused_tickers|eodhd_symbol_list_client) import|import manta_trading\\.data\\.universe\\.symbol_list_\\w+ in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep index_symbols|INDEX_SYMBOLS_SQL in /home/manta/source/repos/manta/trading-data/src"
sectionsInDocument: 42
sectionsCovered: 41
sectionsNotCovered:
  - "Implementation Details"
effort: xhigh
turns: 79
promptTokens: 7283164
cachedTokens: 6951748
cacheWriteTokens: 331346
completionTokens: 210745
durationSeconds: 852.4
costUsd: 1.104438
costBasis: provider
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: fail
    category: sequencing
    summary: "Stage 4 cannot import: `config/__init__.py` loads the module the stage deletes"
    location: "src/manta_trading/config/__init__.py:25"
  - id: F002
    severity: fail
    category: under-specification
    summary: "Stage 4 breaks the symbol-list path, and the design lists none of its importers"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:106-107"
  - id: F003
    severity: fail
    category: sequencing
    summary: "Stage 5 deletes `quota.py` and `eodhd_account.py` while the daemon, API model and CLI still import them"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:109"
  - id: F004
    severity: fail
    category: clean-start
    summary: "Stage 5 deletes `eodhd_ticker.py`, which the migrations import at load: a clean start cannot apply them"
    location: "src/manta_trading/market/schema/migrations/index_symbols.py:30"
  - id: F005
    severity: concern
    category: verification
    summary: "The residue check cannot pass after stage 5 as written"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:454"
  - id: F006
    severity: concern
    category: rollback
    summary: "Undo paths name no command, and two of them leave holes or stale rows invisible"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:393-402"
  - id: F007
    severity: concern
    category: state
    summary: "The once-a-day CA gate reads the row stage 4 deletes; with no row, the daemon never idles"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:284"
  - id: F008
    severity: concern
    category: state
    summary: "A symbol added during stages 1-3 has no defined provider row, and the daemon selects by provider"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:144-148"
  - id: F009
    severity: concern
    category: error-handling
    summary: "Retry exhaustion leaves a failing session unowed, and D2 contradicts itself on \"not published\""
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:188-191"
  - id: F010
    severity: concern
    category: consistency
    summary: "The Cboe rule calls a one-session lag an error, and the test calls the same case late"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:267-269"
  - id: F011
    severity: concern
    category: error-handling
    summary: "New I/O paths have no timeout, rate-limit or disconnect handling"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:263-269"
  - id: F012
    severity: concern
    category: architecture
    summary: "D12 deletes gap rows directly, outside the single gap writer the architecture requires"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:383-387"
  - id: F013
    severity: concern
    category: under-specification
    summary: "`cli/commands/data.py` is in no change table, though it holds every operator command the design changes"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:112-120"
  - id: F014
    severity: concern
    category: correctness
    summary: "Two claims about existing modules are wrong"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:317"
  - id: F015
    severity: concern
    category: correctness
    summary: "\"Like RENAME without a cutoff\" fails the existing `TickerMove` validator, and the TICKER_CHANGE row must stay active"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:306-308"
  - id: F016
    severity: concern
    category: under-specification
    summary: "New instrument rows have no specified values for two NOT NULL columns"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:315-317"
  - id: F017
    severity: concern
    category: proportionality
    summary: "A second Polygon client and parser are proposed beside the ones that exist"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:87-88"
  - id: F018
    severity: concern
    category: operations
    summary: "The dev checkout's `.env` is not cleaned, so `mt` refuses to run after stage 5"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:404-409"
  - id: F019
    severity: concern
    category: hidden-dependency
    summary: "The Polygon lock does not cover the out-of-repo comparison, and the evidence depends on it"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:163"
  - id: F020
    severity: concern
    category: nfr
    summary: "The `data_status` NFR is not restated, though the slice changes its inputs"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:461"
  - id: F021
    severity: concern
    category: under-specification
    summary: "Where `Split` and `Dividend` live after `providers/__init__.py` is deleted is not stated"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:108"
  - id: F022
    severity: concern
    category: under-specification
    summary: "The test table omits test files that import modules the design deletes"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:465-478"
  - id: F023
    severity: concern
    category: uncategorized
    summary: "D4 repairs back to 2021-12-22, while the plan asks for \"recent\" closes"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:224-229"
    conflictsWith: "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - id: F024
    severity: concern
    category: proportionality
    summary: "Overview and Value restate the plan, and edge cases are written out where Test Cases already covers them"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:17-31"
  - id: F025
    severity: note
    category: uncategorized
    summary: "\"Nothing stored is deleted\" in the plan, against D8's removal rule"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:330-333"
    conflictsWith: "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - id: F026
    severity: note
    category: operations
    summary: "The deploy gate on the minute reload names no check"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:60-61"
  - id: F027
    severity: note
    category: process
    summary: "The gate on trading-engine and trading-ui has no recorded answer"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:437-439"
  - id: F028
    severity: note
    category: under-specification
    summary: "`eodhd_classification.py` is not in any table"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:95-110"
  - id: F029
    severity: note
    category: under-specification
    summary: "`ProviderType.EODHD` stays after stage 5, and is still the default in `update_data_gaps`"
    location: "src/manta_trading/providers/types.py:12"
  - id: F030
    severity: note
    category: docs
    summary: "The architecture still describes EODHD backfill, refetch and constants after stage 5"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:462-463"
  - id: F031
    severity: note
    category: docs
    summary: "The `.CALC` venue is not in the architecture's list of venues"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:277-278"
  - id: F032
    severity: note
    category: docs
    summary: "Index counts differ between the plan and the design"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:243"
  - id: F033
    severity: note
    category: docs
    summary: "The architecture is inconsistent on whether daily bars carry a provider"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:149-151"
  - id: F034
    severity: note
    category: dependencies
    summary: "Stage 3 and the spin-offs depend on the paid Alpaca plan"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:586"
---

# Review: slice — slice 195

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Stage 4 cannot import: `config/__init__.py` loads the module the stage deletes

`Settings` imports `DailyProviderName` from `data/acquisition/daily/provider.py` at module load. The design deletes that module in stage 4 (slice doc line 108), but the setting it serves, `MT_DAILY_PROVIDER` (config line 290), is removed only in stage 5 (slice doc lines 404-405). Every `mt` command and service would fail to import at the stage-4 release. Keep the enum until stage 5, or move the setting's removal and its `REMOVED_SETTINGS` entry into stage 4. The same import is a config-to-data layer dependency that the move would remove.

### [FAIL] Stage 4 breaks the symbol-list path, and the design lists none of its importers

Row 107 deletes `universe/reused_tickers.py` and `universe/eodhd_symbol_list_client.py`. Their importers outside the change table are `symbol_list_outcome.py:15,19`, `symbol_list_report.py:16`, `symbol_list_daily.py:24` (the daily symbol-list step, called from `cli/commands/symbol_list.py:54`), `cli/commands/health_symbol_list.py:31` (through `symbol_list_report`) and `cli/commands/symbol_list.py:90`. `symbol_list_update.py`, which row 106 does list, imports `symbol_list_outcome` (line 56) and `symbol_list_report` (line 61), so it cannot load either. Add these modules to the table with their rewrite. The test table (lines 465-478) also misses `test/unit/universe/test_symbol_list_report.py`, which imports both deleted modules.

### [FAIL] Stage 5 deletes `quota.py` and `eodhd_account.py` while the daemon, API model and CLI still import them

- `daemon/runner.py:46` imports `QuotaBucket` and `CallType`, and `runner.py:72` defines `QUOTA_BUCKET_VAR` on `QuotaBucket`. The daemon module fails to load. `runner.py` has no stage-5 row.
- `api_server/models/operations.py:19` imports `CreditUsage` from `eodhd_account`; `CreditsRecord.from_usage` (line 213) takes it. The `/api/v1/credits` response model breaks.
- `cli/commands/overview.py:25-26` and `cli/overview_types.py:20-24` import from `credit_report` and `eodhd_account`. The design changes only `cli/rendering/overview.py` and `api/credit_report.py`.
- `api/credit_report.py:95` reads `settings.eodhd_api_key`, which stage 5 removes. D10 must say `read_credits` stops reading the key.
- Some 20 test files import `acquisition/quota.py`, among them `test/integration/test_runner_sigterm.py:46`, `test/load/test_146_part1_nfrs.py`, `test/integration/test_minute_pass_runs.py:104` and the `test_runner*.py` unit files. The stage-5 rows name only `test_quota.py` and `test_eodhd_retry.py`.

### [FAIL] Stage 5 deletes `eodhd_ticker.py`, which the migrations import at load: a clean start cannot apply them

`market/schema/migrations/minute.py:61` imports `INDEX_SYMBOLS_SQL` from `index_symbols.py` at module load, and `index_symbols.py:30` imports `EODHD_INDEX_EXCHANGE` from `data/eodhd_ticker.py`. Stage 5 deletes that module (slice doc line 109), so migration loading fails before any SQL runs, and the clean-start check (lines 522-526) cannot pass. `universe/move_history.py:31` imports `with_exchange` from the same module, and `move_history` is changed in stage 4 without relocating that helper. `rebuild.py:21`, `daemon/daily.py:43` and `test/quote_support/seed.py:23` also import it. Move `EODHD_INDEX_EXCHANGE` and `with_exchange` before stage 5 removes the module.

### [CONCERN] The residue check cannot pass after stage 5 as written

`rg -i "eodhd\.com|api_token" src/` (line 454; also walkthrough step 6, line 524) matches code the design never removes:
- `constants.py:249`, `EODHD_USER_ENDPOINT = "https://eodhd.com/api/user"`, used only by `eodhd_account.py`.
- `data/quality/migrate_cold_start.py:137`, the `api_token` probe. Its tests `test/unit/data/quality/test_migrate_cold_start.py` and `test/integration/test_migrations_046_047.py:456` are not in the table.
- `logging.py:34`, a comment that names `api_token=`. Keep the httpx pin and reword the comment.
- The EODHD constants: `constants.py:271` (`EODHD_ACCOUNT_TIMEOUT_SECONDS`), `:991-1006` (`EODHD_DAILY_QUOTA`, `EODHD_PER_MINUTE_BURST`, `EODHD_EOD_CALL_COST`, `EODHD_BULK_EOD_BASE_COST`) and the split re-read constants at `:1643-1648`. The design names no constant removal.

### [CONCERN] Undo paths name no command, and two of them leave holes or stale rows invisible

- Stage 3's undo, "Delete the listed bars" (line 397), does not restore the gap rows that `--fill` removes (line 385). After the undo those days have neither a bar nor a gap row, so `data_status` reports nothing missing. The saved CSV holds what is needed to re-insert the rows.
- Stage 4's undo, "Load the saved rows" (line 398), covers `splits`, `dividends` and `instruments` only (lines 360-361). It does not restore the daily and minute rows a `TICKER_CHANGE` moves (lines 302, 451), or the volume that `split_store` rescales (lines 213-216), or the majority repairs (lines 342-343).
- Stages 1-3 point to "the migration's stated reverse" (line 402). No migration is named and no reverse SQL is written. "Load the saved prices" (line 395) names no script.
- Stage 5's "None needed" (line 399) is wrong if the previous version has to run: it needs the EODHD key, which the installer deletes (lines 404-409) and which may be cancelled by then.
Name the restore command for each stage, and extend stage 4's list to the moved bars and rescaled volume.

### [CONCERN] The once-a-day CA gate reads the row stage 4 deletes; with no row, the daemon never idles

`ca_update_due` returns True when there is no `__bulk_ca__` row (runner.py:284-285). Stage 4 deletes that row (slice doc lines 100, 147-148) but does not say the gate goes. A True gate sets `did_anything` (runner.py:707-709), which skips the idle wait (runner.py:784-797) on every pass, so the daemon spins and `--stop-when-done` never exits. The design is also inconsistent on frequency: the data flow runs splits, dividends and spin-offs at each firing (lines 124-128), while D8 says "each night" (line 324) and the 45-call budget (lines 138-140) assumes one run. Name what replaces the gate and how often the CA step runs.

### [CONCERN] A symbol added during stages 1-3 has no defined provider row, and the daemon selects by provider

The pending check joins `acquisition_state` on `a.provider = %(provider)s` (`daemon/daily.py:185-188`), and passes `ProviderType.EODHD` (`daily.py:266`). Stage 1 renames stock rows to `polygon` (lines 144-146), while new symbols keep EODHD history until stage 4 (lines 195-197). The design does not say which provider name a new symbol's row carries. If it is `eodhd`, the Polygon bulk pass never selects it. If it is `polygon`, a second row appears, which the "exactly one daily row" rule (line 146) forbids, since the primary key includes `provider`. Name the row and the selection key for each path, per stage.

### [CONCERN] Retry exhaustion leaves a failing session unowed, and D2 contradicts itself on "not published"

- Line 190-191 says a session that "failed or was not published leaves `FAILED_RETRYABLE` for every active stock". Lines 193-194 and D1 (line 169) say a newest session that is not yet published leaves symbols unstamped. The design does not say which rule applies to an older session that returns empty.
- Each failed pass adds one to `attempt_count`, and at `MAX_RETRY_COUNT` = 5 (`constants.py:71`) the gap is promoted to `RETRY_EXHAUSTED` (architecture, `update_data_gaps` steps 5-6). Owed sessions exclude `RETRY_EXHAUSTED` (lines 188-189). Five failing passes, about 2.5 days at two a day, make a session permanently unowed and turn the health row FAILED. The test "A session missed for a week is read once Polygon answers again" (line 536) cannot pass in that case. Decide whether the count resets when Polygon answers, or whether the operator runs `mt data pull 1d --reset` (`cli/commands/data.py:2532`), and write that into the test line.

### [CONCERN] The Cboe rule calls a one-session lag an error, and the test calls the same case late

D5 (lines 268-269) says a file that "ends before our newest bar is an error for that source". The test (lines 542-543) says a Cboe file that "ends a session early" is "late", and only the other faults fail the source. The dependency note (lines 76-77) says Cboe's files end a session earlier at 23:15 UTC, so the lag is routine, and the error rule would fire on it daily. Pick one behavior: a one-session lag is late (named by the `indexes` row), and only a short, cut or re-headed file is an error.

### [CONCERN] New I/O paths have no timeout, rate-limit or disconnect handling

D1's failure table covers Polygon only. Cboe (CDN with redirects), the Treasury, Alpaca's raw daily bars (the hole check and fills in D12) and Alpaca's `/v1/corporate-actions` (spin-offs in D8) have no entry for a timeout, 429, 5xx or a dropped connection. D5's reading rule covers only "does not parse" and "lacks an expected column". Alpaca's free plan allows 200 requests a minute (plan line 121), and D12 reads per symbol per session. Add a policy per source: retries, what is stored on a failed read (nothing, as in D1), and the health row. Also say what happens if Alpaca refuses the corporate-actions endpoint on the free plan, which the risk section (lines 569-570) admits is untested.

### [CONCERN] D12 deletes gap rows directly, outside the single gap writer the architecture requires

The architecture makes `update_data_gaps` the only writer of `data_gaps`, and requires bars and gap state to change in one transaction (architecture, "Gap function" and the rule that both states are written with the bar inserts). `--fill` "stores the listed bars ... and removes their gap rows" from a script (lines 384-385). Route the fill through the shared writer, so that bars, gap rows and `acquisition_state` change together under the `(symbol, daily)` lock. Apply the same rule to the D4 repair if it touches gap state (lines 224-234).

### [CONCERN] `cli/commands/data.py` is in no change table, though it holds every operator command the design changes

The commands changed by the operator table live in `cli/commands/data.py`: `pull 1d` (line 2532; the per-symbol EODHD path through `_pull_fetch`, lines 3006-3038; `--reset` and `--verify`; the `_is_current` skip at line 3041; the streak abort after 402s noted at line 3076), `ca update` (line 1870), `instruments update` (line 604), `populate-delisted-dates` (line 780) and `lists refresh-sp500` (line 1778). `_validate_credentials` (lines 370-379) requires `MT_EODHD_API_KEY` at four call sites (lines 604, 804, 1793, 1917), so `ca update` still refuses without the EODHD key after stage 4. The design does not say whether `--reset`, `--verify`, the `_is_current` skip or the 402 abort survive, or which key the check reads. Add a change-table row and name each change.

### [CONCERN] Two claims about existing modules are wrong

- Line 317 says Polygon's exchange is "translated by `venue_mapping.py`". That module maps Finnhub codes only (`map_finnhub_exchange`, `venue_mapping.py:110`). A Polygon mapping is new work.
- Lines 106 and 119 say `instruments rebuild` reads Polygon's list at stage 4. It already exits 2 without `--only-finnhub` (`cli/commands/data.py:627-634`) and reads no list. Its EODHD list code (`universe/rebuild.py:21-27`) should be deleted, not rewritten. The stage-4 change for `rebuild.py` is "Read Polygon's list", which is wrong.

### [CONCERN] "Like RENAME without a cutoff" fails the existing `TickerMove` validator, and the TICKER_CHANGE row must stay active

`TickerMove.__post_init__` raises unless `(kind is RENAME) == (cutoff_day is None)` (`universe/move_history.py:67-68`). A TICKER_CHANGE has no cutoff and is not a RENAME, so construction raises. `_move_instrument` keeps the row delisted only in the RENAME branch (lines 269-279), so a new branch must also leave `delisted_at_eodhd` false and the row active. Name both changes.

### [CONCERN] New instrument rows have no specified values for two NOT NULL columns

`instruments.eodhd_exchange` is NOT NULL (`market/schema/migrations/minute.py:1472-1474`), and `eodhd_type` is NOT NULL with a CHECK limited to `Common Stock`, `ETF` and `INDEX` (`minute.py:1476-1483`). The design maps Polygon's types onto two of those words (lines 315-317). It does not say what `eodhd_exchange` holds for new stock rows, what type and exchange the `.CALC` series take (line 277-278), or what the new index rows take. An insert without them fails. Specify both columns for each source.

### [CONCERN] A second Polygon client and parser are proposed beside the ones that exist

`data/quality/polygon_daily.py` already has `PolygonDays` (a client with a Bearer header and the 15/30/60/60 retry policy, line 55), `read_market_day` (line 98) and `from_polygon_symbol` (line 112). The design adds `api/polygon.py` as "the one Polygon client" and `data/acquisition/daily/market_day.py` to "turn a grouped answer into bars by our symbol". Say which module each replaces, and move `PolygonDays` instead of duplicating it. Line 101 ("quality/polygon_daily.py uses the new client") then becomes a rename, not a second client.

### [CONCERN] The dev checkout's `.env` is not cleaned, so `mt` refuses to run after stage 5

`Settings` reads `ENV_FILE = ".env"` from the working directory (`config/__init__.py:30`) and refuses to load while a REMOVED setting is in it (lines 109-122, called at line 149). `service_env_update` removes removed keys only from the service file (`deploy/lib/service_env.sh:57`), not from the checkout `.env` it copies keys from (`deploy/install-production.sh:66, 101, 188`). The README documents `MT_EODHD_API_KEY` as a `.env` setting (`README.md:117`). After stage 5, `uv run mt` in an existing checkout fails until someone edits `.env` by hand. The design covers `.env_sample`, the example file and the README only. Add a step that removes the four keys from the checkout `.env`, and name the command the agent runs.

### [CONCERN] The Polygon lock does not cover the out-of-repo comparison, and the evidence depends on it

D1 says the lock is enough and "No shared counter is needed" (line 163). The daily comparison runs from `~/provider-compare` at 12:50 UTC and calls Polygon without taking the lock (lines 591-593), so it shares the five-a-minute budget with the daily pass. D9 relies on that script writing `/data/provider-compare/{date}/` from 2026-12-31 (lines 348-352), but no step changes or starts it, and "the release of stage 4 removes it" (line 593) names no command. Its handling of 429s is not stated. Either the comparison takes `POLYGON_LOCK_KEY`, or the design names the step that edits and schedules it, with its command.

### [CONCERN] The `data_status` NFR is not restated, though the slice changes its inputs

The slice adds instrument rows and daily bars, fills holes back to 2016, and writes PROVIDER_HOLE rows to `data_gaps`, which the view's gap counts read. The architecture states this view's NFR and its measured margins (the `data_status` read NFR and the "no-regression margin" paragraphs). The design's only reference is "`test_167_data_status_nfr.py` still passes" (line 461), without the target. Restate the target and the threshold the test asserts.

### [CONCERN] Where `Split` and `Dividend` live after `providers/__init__.py` is deleted is not stated

`adjustment/providers/__init__.py` re-exports `Split` and `Dividend` from `data/adjustment/k_factor.py:21`. `ingest.py:26-30` imports them from the package, and `split_refresh.py:39-40` imports `bulk_ca` and `providers/eodhd`. The design keeps `ingest.py` and `split_refresh.py` through stage 4 (lines 103-104) but does not say the import moves to `k_factor`. Name the new import sites.

### [CONCERN] The test table omits test files that import modules the design deletes

Besides the quota importers (see the stage-5 finding), these import deleted modules and are not in the table: `test/unit/universe/test_symbol_list_report.py:11,16` (`reused_tickers`, `eodhd_symbol_list_client`, stage 4); `test/unit/cli/commands/test_data_instruments_populate_delisted_dates.py:12` (`populate_delisted_dates`, stage 4); `test/unit/data/test_eodhd_ticker.py:7` (`eodhd_ticker`, stage 5); `test/load/test_922_overview_nfr.py:130` (`eodhd_account`, stage 5); `test/quote_support/seed.py:23` (`eodhd_ticker`, stage 5). Add them with their change.

### [CONCERN] D4 repairs back to 2021-12-22, while the plan asks for "recent" closes

Plan entry 195 scopes stage 1 to "a repair of the recent stored closes EODHD rounded" (plan line 123). D4 covers 2021-12-22 to the switch: 1.27 million bars, a backup of that size, and Alpaca reads to check them. That is about four years beyond "recent". The architecture's question 3 ("are the stored prices correct?") would support a wider repair, so either cut the window to the plan's "recent" and defer the rest, or state in the design why "recent" means since 2021-12-22.

### [CONCERN] Overview and Value restate the plan, and edge cases are written out where Test Cases already covers them

The Overview's second paragraph and the four Value bullets (lines 21-31) repeat the plan entry and its figures. Value can be a line or two. D8's dividend prose (lines 334-337) repeats the test lines at 552-553, and the design's own rule says a test line replaces that prose. The same holds for D4's re-run sentence (line 233), D7's re-run sentence (line 297) and D12's re-run sentence (lines 386-387). Cut the prose and keep the test lines.

### [NOTE] "Nothing stored is deleted" in the plan, against D8's removal rule

Plan line 123 says "Held history stays; nothing stored is deleted." D8 keeps the present rule that a stored split or dividend is removed when prices contradict it or it moved (lines 330-333), and D9 backs those rows up before the switch (lines 359-361). That is existing behavior, and "held history" may mean price bars only. State whether the plan's sentence covers corporate-action rows.

### [NOTE] The deploy gate on the minute reload names no check

"The deploy, and anything heavy on the database, waits until its minute history reload shows 0 sessions left." The check is not named. Name the query or command the agent runs before the deploy (the session ledger, `minute_session_loads`, per the architecture's slice 180 section).

### [NOTE] The gate on trading-engine and trading-ui has no recorded answer

"Its task sends both agents the list ... and asks which indexes they read." The design does not say where the answer is recorded, or what happens without one. The sibling repositories are outside the directories this session can read, so I could not check their index use directly. Name where the answer goes, such as the stage-2 report.

### [NOTE] `eodhd_classification.py` is not in any table

`EodhdType` (`data/universe/eodhd_classification.py`) is imported by about a dozen modules, including `market/schema/migrations/minute.py:48`, and its values are the CHECK. It must survive stage 5. The design implies this but does not say so. Add it to the "stays" list with the column comment.

### [NOTE] `ProviderType.EODHD` stays after stage 5, and is still the default in `update_data_gaps`

`update_data_gaps.py:59` defaults `provider` to `ProviderType.EODHD`, and `daemon/daily.py:266` uses the member. Line 102 removes the default, but the design does not say whether the enum member goes in stage 5.

### [NOTE] The architecture still describes EODHD backfill, refetch and constants after stage 5

The architecture's daily backfill, refetch, EODHD constants and "Known provider-data limitations" sections still describe EODHD. The 195 amendment covers scope and the CA command, not these. The updated-docs lists (lines 417-418, 462-463) name no architecture update. Add an architecture amendment as a stage-5 step.

### [NOTE] The `.CALC` venue is not in the architecture's list of venues

The architecture's `venue` description lists NASDAQ, NYSE, NYSE_ARCA, BATS, NYSE_MKT, INDX and the transient `US`. `CALC` is new, and the 195 amendment covers `.CALC` symbols but not this venue. Add it to the amendment.

### [NOTE] Index counts differ between the plan and the design

The plan gives 904 index codes (plan line 123). The design gives 905 active indexes (line 243) and 907 calls for the final copy (line 589). 288 mapped plus 617 ended is 905, so the design is internally consistent. Use one count throughout.

### [NOTE] The architecture is inconsistent on whether daily bars carry a provider

The 179 amendment in the architecture says "Daily bars keep one [provider]." The 195 amendment says the bars carry none. The design follows the 195 amendment, which is right for the Alpaca hole fills. The older sentence should be fixed in the architecture.

### [NOTE] Stage 3 and the spin-offs depend on the paid Alpaca plan

Stage 3 is written to run "while the paid Alpaca plan is active" (line 586). Stage 4's spin-offs depend on the corporate-actions endpoint, which the plan says was not tested without the paid plan (plan line 123). If the paid plan ends before stage 4, that source fails with a health row and nothing else. State whether the paid plan must stay until stage 4 completes.

### Run Digest

- Response length: 40646 chars
- Response is newline-free: no
- Tool calls made: 78
- Tool calls failed: 2
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 79
- Tokens — prompt / cached / cache write / completion / reasoning: 7283164 / 6951748 / 331346 / 210745 / not computed
- Duration: 852.4 s
- Cost: $1.10 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 34
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 34
- Finding-shaped matches — surviving validation: 34
