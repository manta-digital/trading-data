---
docType: review
layer: project
reviewType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 8a6f7f6b4f33cff37ea0d6fa43caba0725e60aaa
reviewedBlob: f20f89e5ae210a568a49ced5e3e316c8e4598e1d
reviewedBlobCurrent: true
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md"
    chars: 15491
    sha256: 57cb5794770a0eaf77673b15c65a580e213434281bdbf11c03fb15c286700379
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 51685
    sha256: ae1410f0fbc6a944968c9dcf3e1320c025b9d57b83f7b018de730111bc23a387
    whole: true
filesRead:
  - ".github/workflows/ci.yml"
  - ".git/worktrees/trading-data-par/HEAD"
  - ".git/worktrees/trading-data-api/HEAD"
  - ".git/packed-refs"
  - ".git/worktrees/trading-data-par/gitdir"
  - "src/manta_trading/data/adjustment/providers/__init__.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/data/adjustment/dividend_refresh.py"
  - "src/manta_trading/data/adjustment/ingest.py"
  - "test/unit/cli/commands/test_health_rounds.py"
  - "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md"
  - "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md"
  - "test/unit/test_cutover_180.py"
  - "scripts/cutover_180_alpaca_minutes.py"
  - "src/manta_trading/market/schema/migrations/daily.py"
  - "src/manta_trading/data/adjustment/traded_bars.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "test/integration/test_runner_ca_update.py"
  - "src/manta_trading/config/__init__.py"
  - "deploy/lib/service_env.sh"
  - "src/manta_trading/data/adjustment/k_factor.py"
  - "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md"
searches:
  - "grep eodhd_ticker|exchange_codes|with_exchange in /home/manta/source/repos/manta/trading-data"
  - "grep INSERT INTO (splits|dividends)|insert into (splits|dividends) in /home/manta/source/repos/manta/trading-data/src"
  - "list_files src/manta_trading/market/schema/migrations/0[78]*.py in ."
  - "list_files src/manta_trading/data/universe/*.py in ."
  - "list_files src/manta_trading/data/adjustment/**/*.py in ."
  - "list_files {scripts/cut_195*,scripts/cutover_195*,scripts/check_195*,src/manta_trading/api/polygon*.py,src/manta_trading/data/polygon_session.py,src/manta_trading/data/quality/polygon_daily.py,src/manta_trading/data/base/exchange_codes.py,src/manta_trading/data/eodhd_ticker.py,src/manta_trading/data/adjustment\u2026 in ."
  - "list_files project-documents/user/architecture/*140* in ."
  - "list_files {.github/workflows/*.yml,.github/workflows/*.yaml} in ."
  - "list_files project-documents/user/tasks/195-* in ."
  - "list_files .git/refs/heads/** in ."
  - "grep FIGI|figi|ticker_changes|polygon_symbols|TICKER_CHANGE|NXTC|AVRX in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep load|test_167 in /home/manta/source/repos/manta/trading-data/.github/workflows/ci.yml"
  - "grep FIGI|figi|TICKER_CHANGE|ticker_changes|polygon_symbols in /home/manta/source/repos/manta/trading-data/src"
  - "grep ^### Task \\d+.*|^## Tasks|^## In Phase 7 in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "list_files .git/{packed-refs,worktrees/**,HEAD} in ."
  - "grep ^### Task \\d+ in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep \\b08[2-5]\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep 083|084|reused_tickers|eodhd_symbol_list_client|populate_delisted in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep _validate_credentials|REMOVED_SETTINGS|SERVICE_ENV_REMOVED_KEYS|env_remove_keys|read_history_weeks|TradedBarsClient|class RetryPolicy|ca_update_due|__bulk_ca__ in /home/manta/source/repos/manta/trading-data"
  - "list_files {/home/manta/source/repos/manta/trading-data-par/src/manta_trading/api/polygon.py,/home/manta/source/repos/manta/trading-data-par/src/manta_trading/data/polygon_session.py,/home/manta/source/repos/manta/trading-data-par/scripts/cut_195_fixtures.py,/home/manta/source/repos/manta/trading-data-par/src/\u2026 in ."
  - "list_files src/manta_trading/market/schema/migrations/*.py in ."
  - "grep _validate_credentials|read_history_weeks|class RetryPolicy|class TradedBarsClient|def ca_update_due|TradedBarsClient in /home/manta/source/repos/manta/trading-data/src"
  - "grep __bulk_ca__ in /home/manta/source/repos/manta/trading-data"
  - "grep ^class (Split|Dividend)\\b|^(SPLIT_REFRESH_|DIVIDEND_REFRESH_|PRICE_CHECK_SYMBOLS_PER_DAY|CORPORATE_ACTIONS_WINDOW|FOREIGN_DIVIDEND|SWITCH_EVIDENCE|DAILY_REFRESH|ACCURACY_BUDGET|POLYGON_)|PRICE_CHECK_SYMBOLS_PER_DAY\\s*= in /home/manta/source/repos/manta/trading-data/src"
  - "grep month in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment"
  - "grep run_ca_update|max_credits|max-credits|QuotaBucket in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep https://|v2/stocks/bars|adjustment|feed|/v1/corporate|corporate-actions in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/traded_bars.py"
  - "grep INSERT INTO (splits|dividends) in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment"
  - "grep ^(async )?def |^class |eodhd|EODHD|daily_list|monthly in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/split_refresh.py"
  - "grep ^(async )?def |^class |eodhd|EODHD|monthly in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/dividend_refresh.py"
  - "grep monthly|once a month|turn in /home/manta/source/repos/manta/trading-data"
  - "list_files test/**/{test_data_pull,test_data_ca,test_ca_update,test_runner_ca_update,test_settings,test_install_production,test_split_refresh,test_price_check,test_daily,test_daily_resume_behavior,test_daily_completion_flag,test_provider_eodhd,test_eodhd_ticker,test_stop_when_done_invocations,test_runner}.py in ."
  - "grep ^def (ca_update|pull|ca|daemon_run|_validate)|--since|--symbol|--list|--reset|--verify|max_credits|max-credits|bulk_ca|ingest|run_ca|--stop-when-done in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep \\bmonth|\\bturns?\\b|'splits'|\"splits\"|'dividends'|\"dividends\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/refresh_queue.py"
  - "grep \\bmonth|\\bturns?\\b in /home/manta/source/repos/manta/trading-data/test/integration/test_split_refresh.py"
  - "grep \\bmonth|\\bturns?\\b in /home/manta/source/repos/manta/trading-data/test/integration/test_price_check.py"
  - "grep acquisition_state in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep split_refresh|dividend_refresh|refresh_queue in /home/manta/source/repos/manta/trading-data"
  - "grep split_refresh|dividend_refresh|refresh_queue|from manta_trading.data.adjustment.providers|eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/price_check.py"
  - "grep split_refresh|dividend_refresh|refresh_queue|SPLITS|DIVIDENDS|Round\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health_rounds.py"
  - "grep CA_UPDATE_SENTINEL_GRANULARITY|CA_UPDATE_SENTINEL_SYMBOL|make_ca_update_fn|_ca_update_noop in /home/manta/source/repos/manta/trading-data"
  - "grep eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/price_check.py"
  - "grep DEFAULT 'eodhd'|source\\s+TEXT|source IN|CHECK \\(source|source = ANY|\\\"id\\\": \\\"0[6-9][0-9]_ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep from manta_trading\\.data\\.adjustment\\.providers import|from manta_trading\\.data\\.adjustment\\.providers\\.eodhd import|from manta_trading\\.data\\.adjustment\\.providers import \\( in /home/manta/source/repos/manta/trading-data"
  - "grep MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER|REMOVED_SETTINGS in /home/manta/source/repos/manta/trading-data"
  - "grep ^_SOURCE|_SOURCE\\s*[:=]|^_MOVED_BY in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment"
  - "grep \"08[0-4]_|08[0-4]_[a-z_]+\" in /home/manta/source/repos/manta/trading-data/src"
  - "grep REMOVED_SETTINGS|MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER|corporate_actions_provider|daily_provider in /home/manta/source/repos/manta/trading-data"
  - "grep SPLITS|DIVIDENDS|refresh_queue|split_refresh|dividend_refresh|eodhd in /home/manta/source/repos/manta/trading-data/test/integration/test_price_check.py"
  - "grep CycleGranularity\\(|granularity\\)\\s*\\)|FROM acquisition_state in /home/manta/source/repos/manta/trading-data/src"
  - "grep eodhd|EODHD|streak|refus in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "list_files {test/load/test_167_data_status_nfr.py,project-documents/user/reference/daily-price-quality.md,project-documents/user/runbooks/100-production-operations.md,src/manta_trading/cli/commands/health_daily_sources.py,src/manta_trading/cli/commands/health_rounds.py,src/manta_trading/data/quality/accuracy.p\u2026 in ."
  - "grep cut_195_fixtures|migration 08[1-4]|083_|081_|084_ in /home/manta/source/repos/manta/trading-data/project-documents"
  - "grep len\\(MIGRATIONS\\)|MIGRATIONS\\) == in /home/manta/source/repos/manta/trading-data/test"
  - "grep health_rounds|\"splits\"|'splits'|\"dividends\"|'dividends'|\\bSPLITS\\b|\\bDIVIDENDS\\b in /home/manta/source/repos/manta/trading-data/test"
  - "grep (?i)existing tests? in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep splits|dividends|SPLITS|DIVIDENDS in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_health_rounds.py"
  - "grep INSERT INTO (splits|dividends)\\b(?![^;]*source) in /home/manta/source/repos/manta/trading-data/test"
  - "grep splits|dividends in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_data_health.py"
  - "grep INSERT INTO (splits|dividends) in /home/manta/source/repos/manta/trading-data/test"
  - "grep providers\\.bulk_ca|providers\\.eodhd|providers import|providers\\._http|adjustment\\.providers import _http|acquisition\\.daily\\.provider|daily\\.providers|DailyProviderName|eodhd_ticker|eodhd_symbol_list_client|reused_tickers|populate_delisted|SPLIT_REFRESH_|DIVIDEND_REFRESH_|quota in /home/manta/source/repos/manta/trading-data"
  - "grep providers\\.bulk_ca|adjustment\\.providers\\.eodhd|adjustment\\.providers import|providers\\._http|acquisition\\.daily\\.provider|acquisition\\.daily\\.providers|DailyProviderName|eodhd_ticker|SPLIT_REFRESH_|DIVIDEND_REFRESH_ in /home/manta/source/repos/manta/trading-data/test"
  - "grep eodhd_ticker|with_exchange|exchange_codes in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md"
  - "grep ci\\.yml|CI gate|gate.*CI|test/load|test_167|load test in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep then removed|corrected, then|added, then read|volumes end in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep RetryPolicy|retry|class |def |corporate|spin in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/traded_bars.py"
  - "grep refresh_splits\\(|refresh_dividends\\(|read_changed_symbols\\(|store_split_history\\(|store_dividend_history\\(|dividend_refresh import|split_refresh import in /home/manta/source/repos/manta/trading-data/src"
  - "grep streak|consecutive|in a row|rescaled in /home/manta/source/repos/manta/trading-data/src"
  - "grep ['\"]rescaled['\"] in /home/manta/source/repos/manta/trading-data/src"
  - "grep rescaled in /home/manta/source/repos/manta/trading-data/project-documents"
  - "grep later steps|still run|does not stop|keeps going|raises|api/polygon|polygon_session in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep run_ca_update|make_ca_update_fn|_refresh|refresh_histories|split and dividend histories in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "list_files project-documents/user/tasks/195* in ."
  - "list_files src/manta_trading/**/{polygon,polygon_session,split_store,spin_offs,exchange_codes,ticker_changes,polygon_symbols,k_factor,split_evidence,eodhd_ticker,reused_tickers,populate_delisted_dates,eodhd_symbol_list_client,bulk_ca,eodhd,_http,provider,ingest,dividend_refresh,split_refresh}.py in ."
  - "grep DailyProviderName|__bulk_ca__|run_ca_update|max_credits|max-credits|PRICE_CHECK_SYMBOLS_PER_DAY|CORPORATE_ACTIONS_WINDOW|SWITCH_EVIDENCE_MORNINGS|FOREIGN_DIVIDEND_AGREES|read_history_weeks|env_remove_keys|REMOVED_SETTINGS|SERVICE_ENV_REMOVED_KEYS in /home/manta/source/repos/manta/trading-data"
  - "grep DailyProviderName|__bulk_ca__|run_ca_update|max_credits|PRICE_CHECK_SYMBOLS_PER_DAY|CORPORATE_ACTIONS_WINDOW|REMOVED_SETTINGS|read_history_weeks|ca_update_due in /home/manta/source/repos/manta/trading-data"
  - "list_files {src,test,scripts}/**/{exchange_codes,ticker_changes,polygon_symbols,polygon_session,split_store,polygon,spin_offs}*.py in /home/manta/source/repos/manta/trading-data"
  - "grep FOREIGN_DIVIDEND_AGREES|SWITCH_EVIDENCE_MORNINGS|CORPORATE_ACTIONS_WINDOW|cut_195_fixtures|### Task 1[23]:|TradedBarsClient|daily_session_reads|migration 08[0-9]|minute migration track|spin-offs|polygon_session|split_store|provider-compare|ALPACA in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep ^class (Split|Dividend)\\b|class TradedBarsClient|def build_daily_provider|daily_provider|corporate_actions_provider|CORPORATE_ACTIONS_PROVIDER|DAILY_PROVIDER|^PRICE_CHECK_SYMBOLS_PER_DAY|^SPLIT_REFRESH_SYMBOLS_PER_DAY|^DIVIDEND_REFRESH_|^SPLIT_REFRESH_ in /home/manta/source/repos/manta/trading-data/src"
  - "list_files src/manta_trading/market/schema/migrations/*08[0-9]* in /home/manta/source/repos/manta/trading-data"
  - "list_files **/* in /data/provider-compare"
  - "grep (providers\\.(eodhd|_http|bulk_ca)|eodhd_ticker|acquisition\\.daily\\.provider|daily\\.providers|build_corporate_actions_provider|build_daily_provider|DailyProviderName|BulkCA|bulk_ca|_http\\b) in /home/manta/source/repos/manta/trading-data"
  - "grep def _validate_credentials|def ca_update|def pull|\"--since\"|\"--verify\"|\"--reset\"|streak|MT_EODHD|EODHD|ca_app|_validate_credentials\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep DEFAULT 'eodhd'|DEFAULT '?eodhd'?|granularity.*CHECK|CHECK.*granularity|CHECK.*provider|ProviderType\\b.*=|class RetryPolicy|\"splits\"|\"dividends\"|'splits'|'dividends' in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files src/manta_trading/**/{health_daily_sources,health_rounds,refresh_queue,traded_bars,ingest,daily}.py in /home/manta/source/repos/manta/trading-data"
  - "grep @data_app\\.command\\(\\\"(pull|daemon|ca)|\\\"pull\\\"|def pull_|@ca_app\\.command|bulk_ca|make_ca_update_fn|--symbol|--list in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep CREATE TABLE IF NOT EXISTS acquisition_state|acquisition_state_(granularity|provider|granularity_check|provider_check)|CHECK \\(granularity|CHECK \\(provider in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep health_daily_sources|RetryPolicy|lint|mypy|ruff|format in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "list_files .git/refs/heads/** in /home/manta/source/repos/manta/trading-data"
  - "grep acquisition_state in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep CA_UPDATE_SENTINEL|provider = 'eodhd'|provider = %s|'eodhd'\\)|\"eodhd\"\\) in /home/manta/source/repos/manta/trading-data"
  - "grep monthly|month|def |eodhd|EODHD|bulk in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/split_refresh.py"
  - "list_files test/**/{test_dividend_refresh*,test_data_pull*,test_split_refresh*,test_price_check*,test_daily.py,test_daily_resume_behavior.py,test_daily_completion_flag.py,test_data_ca.py,test_ca_update.py,test_runner_ca_update.py,test_runner_histories.py,test_settings.py,test_install_production.py,test_eodhd_c\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep monthly|dividend_refresh|refresh_dividends|DIVIDEND_REFRESH|read_changed|month_turn|turn in /home/manta/source/repos/manta/trading-data"
  - "grep monthly|dividend_refresh|DIVIDEND_REFRESH|refresh_dividends|read_changed_symbols|SPLIT_REFRESH in /home/manta/source/repos/manta/trading-data"
  - "grep existing test|Existing tests|rule for existing|mechanical|test_health_rounds|test_runner_histories|CORPORATE_ACTIONS_WINDOW|constants\\.py in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep _refresh_histories|refresh_splits|refresh_dividends|store_split_history|store_dividend_history|refresh_queue|health_rounds in /home/manta/source/repos/manta/trading-data"
  - "grep _validate_credentials|providers/_http|providers\\._http|adjustment\\.providers\\.eodhd|providers/eodhd in /home/manta/source/repos/manta/trading-data"
  - "grep README in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER in /home/manta/source/repos/manta/trading-data"
  - "grep \"id\": \"08[0-9]_ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep _advance_ca_sentinel\\(|_run_ca_update\\(|def make_ca_update_fn in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep index cutover|cutover_195_indexes|indexes is done|is done|--undo|done when|counts as done|already done in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md"
  - "list_files test/load/test_167*.py in /home/manta/source/repos/manta/trading-data"
  - "grep INSERT INTO (dividends|splits)\\b|insert into (dividends|splits)\\b in /home/manta/source/repos/manta/trading-data"
  - "grep corrected, then removed|RETRY_EXHAUSTED|second process|89%|Treasury holiday|three sessions|second daily state row|NXTC becomes|both stored already|passes to a new company|old ticker is reused|FIGI changes but|six currencies|Cboe's file|Polygon refuses or returns nothing|429|killed half|Killed after|\u2026 in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
turns: 145
promptTokens: 7982797
cachedTokens: 7531169
cacheWriteTokens: 451520
completionTokens: 319401
durationSeconds: 1286.6
costUsd: 1.35449
runId: run-20261231-p5-1518ed2a
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Task 41 leaves the once-a-day CA gate on the `eodhd` provider name"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:279"
  - id: F002
    severity: concern
    category: sequencing
    summary: "Task 38 changes the refresh entry points but not their only caller"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:895"
  - id: F003
    severity: concern
    category: correctness
    summary: "Task 39 states the spin-off ratio formula wrongly"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:77"
  - id: F004
    severity: concern
    category: scope
    summary: "The spin-offs state row is a schema addition that the design does not list"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:107"
  - id: F005
    severity: concern
    category: coverage
    summary: "No step implements D8's currency rules"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:155"
  - id: F006
    severity: concern
    category: coverage
    summary: "No step builds the success criterion of Task 46"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:190"
  - id: F007
    severity: concern
    category: process
    summary: "Commit markers follow every task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:45"
  - id: F008
    severity: concern
    category: correctness
    summary: "Task 38 does not change the dividend protection rule, and its test does not pin polygon"
    location: "src/manta_trading/data/adjustment/dividend_refresh.py:122"
  - id: F009
    severity: concern
    category: sequencing
    summary: "Task 39 does not name the Alpaca client, the writer, or the no-ticker case"
    location: "src/manta_trading/data/adjustment/traded_bars.py:29"
  - id: F010
    severity: concern
    category: sequencing
    summary: "Task 41's spin-offs step has no call site, window or daily gate"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:104"
  - id: F011
    severity: concern
    category: sequencing
    summary: "Task 43 empties `providers/__init__.py` while `ingest.py` imports from it"
    location: "src/manta_trading/data/adjustment/ingest.py:26"
  - id: F012
    severity: concern
    category: correctness
    summary: "Task 36 names no README and no folder for the Alpaca fixtures"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:43"
  - id: F013
    severity: concern
    category: coverage
    summary: "Task 40 omits the design's index refusal for `mt data pull 1d`"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:90"
  - id: F014
    severity: concern
    category: ci
    summary: "CI does not gate the load test that Task 46 runs"
    location: ".github/workflows/ci.yml:21"
  - id: F015
    severity: concern
    category: size
    summary: "Task 41 is too large for one commit"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:101"
  - id: F016
    severity: concern
    category: size
    summary: "Task 45 is too large, and its Step 1 refusal has no signal"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:161"
  - id: F017
    severity: concern
    category: wrong-claim
    summary: "The projectState describes stage 1 to 3 code that this clone does not contain"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:9"
  - id: F018
    severity: concern
    category: wrong-claim
    summary: "Task 38 describes `test_price_check.py` wrongly"
    location: "test/integration/test_price_check.py:19"
  - id: F019
    severity: concern
    category: correctness
    summary: "Task 43 deletes `acquisition/daily/provider.py` but never names its importer in `config/__init__.py`"
    location: "src/manta_trading/config/__init__.py:25"
  - id: F020
    severity: concern
    category: design-conformance
    summary: "Tasks 38 and 39 do not write through `split_store`, the design's only writer of splits"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:76"
  - id: F021
    severity: concern
    category: missing-spec
    summary: "Three constants the tasks use are defined nowhere"
    location: "src/manta_trading/constants.py"
  - id: F022
    severity: concern
    category: test-coverage
    summary: "No test that a failing corporate-actions step leaves the bars running"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:111"
  - id: F023
    severity: concern
    category: success-criteria
    summary: "The kalshi comment names the module Task 43 deletes, so its rg criterion fails as written"
    location: "src/manta_trading/data/kalshi/constants.py:68"
  - id: F024
    severity: concern
    category: missing-spec
    summary: "Task 45 Step 1 requires \"the index cutover is done\", which no task defines"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:164"
  - id: F025
    severity: concern
    category: sequencing
    summary: "Step 6 saves the merge list \"before the first merge\" from a run that makes the merges"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:169"
  - id: F026
    severity: concern
    category: missing-spec
    summary: "\"Complete morning\" depends on seven answer files that the task never names"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:144"
  - id: F027
    severity: note
    category: tests
    summary: "Migration 084 breaks the migration-count pin"
    location: "test/unit/test_schema_migrations.py:260"
  - id: F028
    severity: note
    category: tests
    summary: "Task 41's tests do not show that bars still run when the new step fails"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:112"
  - id: F029
    severity: note
    category: correctness
    summary: "`PRICE_CHECK_SYMBOLS_PER_DAY` is named without a value"
    location: "src/manta_trading/constants.py:1653"
  - id: F030
    severity: note
    category: sequencing
    summary: "The dry run against production is placed in this file's task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:180"
  - id: F031
    severity: note
    category: docs
    summary: "`rescaled` is a protected dividend source that nothing in the repository writes"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:29"
  - id: F032
    severity: note
    category: docs
    summary: "The thresholds named in this file are not yet defined"
    location: "src/manta_trading/constants.py:1642"
  - id: F033
    severity: pass
    category: wrong-claim
    summary: "Existing-code claims in this file check out"
    location: "src/manta_trading/data/adjustment/k_factor.py:37"
  - id: F034
    severity: pass
    category: coverage
    summary: "Design test cases for this part are covered, and no step waits on a person"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:111"
  - id: F035
    severity: note
    category: clarity
    summary: "Task 37: `Split` and `Dividend` carry no source"
    location: "src/manta_trading/data/adjustment/k_factor.py:37"
  - id: F036
    severity: note
    category: test-coverage
    summary: "The rule that rates are read only for new dividends has no test"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:54"
  - id: F037
    severity: note
    category: clarity
    summary: "Task 39 names no client for the retry policy"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:76"
  - id: F038
    severity: note
    category: test-coverage
    summary: "Spin-offs stored in the window are never tested against the next window read"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:66"
  - id: F039
    severity: note
    category: clarity
    summary: "Task 40's `_validate_credentials` bullet names no command"
    location: "src/manta_trading/cli/commands/data.py:370"
  - id: F040
    severity: note
    category: clarity
    summary: "`PRICE_CHECK_SYMBOLS_PER_DAY` gets \"its own number\" with no value"
    location: "src/manta_trading/constants.py:1653"
  - id: F041
    severity: note
    category: clarity
    summary: "The default of `ca update` without flags is not stated"
    location: "src/manta_trading/cli/commands/data.py:1871"
  - id: F042
    severity: note
    category: clarity
    summary: "Task 45 Step 7 names \"the dividend store\" and an unspecified listing"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:170"
  - id: F043
    severity: note
    category: clarity
    summary: "The projectState claim about the migration track"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:11"
  - id: F044
    severity: note
    category: traceability
    summary: "Two claims in \"Decided during the breakdown\" do not appear in the design"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:31"
  - id: F045
    severity: note
    category: clarity
    summary: "Task 36 names no folder for each fixture"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:39"
  - id: F046
    severity: note
    category: clarity
    summary: "Task 43 names a file that holds neither setting"
    location: "deploy/manta-trading.env.example"
  - id: F047
    severity: note
    category: sequencing
    summary: "`REMOVED_SETTINGS` has a second consumer"
    location: "scripts/cutover_180_alpaca_minutes.py:264"
---

# Review: tasks — slice 195

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 26 findings | $0.6962 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 28 findings | $0.6534 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 33 → 26 findings | $0.0048 |

## Findings

### [CONCERN] Task 41 leaves the once-a-day CA gate on the `eodhd` provider name

The gate reads `provider = 'eodhd'` (runner.py:279), and the mark is written with a literal `'eodhd'` (runner.py:966). Task 41 renames the row to `polygon` in migration 084 (task file line 103) and says only that `ca_update_due` "stays the gate" (line 106). Design line 443–445 says the gate reads `__bulk_ca__` "now with provider `polygon`". As written, after 084 the lookup finds no row and returns True (runner.py:284–285). The next mark write then creates a new `eodhd` row beside the orphaned `polygon` row. If only one side is changed, the step is due on every check and Polygon's reads repeat on every loop. Name both sites in Task 41 and test the gate after the migration.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 41 renames the mark row to `polygon`, but the code still reads and writes `'eodhd'`" (src/manta_trading/data/acquisition/daemon/runner.py:279)

Task 41 renames `__bulk_ca__` to `polygon` in migration 084 (line 103) and says `ca_update_due` stays the gate (line 106). But `ca_update_due` filters on the literal `provider = 'eodhd'` (runner.py:279). `_advance_ca_sentinel` writes the mark with a hard-coded `'eodhd'` (runner.py:966), and `_run_ca_update` calls it at runner.py:871. After 084 the gate finds no row, so the CA step runs again on the first firing. The mark is then re-created as an `eodhd` row beside the migrated `polygon` row, which nothing reads. D8 says the row is "now with provider polygon" (design lines 444–446). Name both literals in Task 41 and add a test that the gate reads the migrated row.

### [CONCERN] Task 38 changes the refresh entry points but not their only caller

`_refresh_histories` (runner.py:883–903) calls `refresh_splits` and `refresh_dividends` with an httpx client and the EODHD key. Task 38 changes both modules to read Polygon by window (task file lines 62–64). Task 41 removes `run_ca_update` only later (line 108). Neither task names `_refresh_histories` or its replacement. The commit of Task 38 would leave a caller passing EODHD arguments into Polygon-based functions. Name the caller and its `polygon_session` replacement in Task 38, or keep the signature until Task 41.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 38 changes the refresh functions, but their caller in the runner is not named" (src/manta_trading/data/acquisition/daemon/runner.py:883)

`_refresh_histories` (runner.py:883–903, called at :878) calls `refresh_splits` and `refresh_dividends` with `(conn, client, api_key=..., today=...)` at :901. Task 38 changes what these functions read and store (line 62). Task 41 removes the CA step that calls `_refresh_histories` (line 104 onward). Neither task names `_refresh_histories` or `test_runner_histories.py`, which design table row 611 lists. The `except` at runner.py:902 catches only httpx, psycopg and RuntimeError, so a signature mismatch raises out of the step. Name the function and its test in Task 38 or 41.

### [CONCERN] Task 39 states the spin-off ratio formula wrongly

Line 77 says "The ratio is the one of D8, times the number of shares handed out per share held." Design lines 462–464 define the factor as the parent's previous close divided by (that close less the value of the shares handed out, at their first open). Multiplying the whole factor by the share count gives a wrong split. The count belongs inside the value term. Write the formula in the task: factor = C / (C − r × O), where r is shares handed out per share held and O is the new security's first open.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 39's ratio adds a factor that D8 does not state" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:77)

Task 39 says "The ratio is the one of D8, times the number of shares handed out per share held." D8 (design lines 462–463) says the ratio is "the parent's previous close divided by that close less the value of the shares handed out, at their first open." It has no extra factor. If "value of the shares handed out" is per parent share, the extra factor double-counts. If it is per new share, D8 is ambiguous. Either way the design and the task must state one formula. The `split_evidence` test in line 80 would catch a wrong factor only where prices contradict it.

### [CONCERN] The spin-offs state row is a schema addition that the design does not list

Line 107 adds an `acquisition_state` row with provider `alpaca` and "a granularity that no other row has". The design's stage-4 schema (lines 557–559) and migration table (line 534) do not list it, and the "Decided during the breakdown" section (lines 26–33) does not record it. The design says the `spin-offs` health row fails "after two days without an answer" (lines 466–467) and names no storage for that. Either record the row in the design and in migration 084 (line 103), with its symbol and granularity, or store the timestamp another way. The table's primary key is (symbol, granularity, provider) (minute.py:1567), so the symbol must be named.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The spin-offs state row is not named, so Task 42 cannot read what Task 41 writes" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:107)

Task 41 (line 107) says the spin-offs' last answer is "a state row of its own, with provider `alpaca` and a granularity that no other row has." It names no symbol and no granularity. Task 42 (line 122) fails the `spin-offs` row after two days without an answer but does not say where to read that answer. The table keys on (symbol, granularity, provider) (minute.py:1554–1567). The mark is keyed by constants (runner.py:63, 67). Fix the symbol and granularity in Task 41 and read them in Task 42.

### [CONCERN] No step implements D8's currency rules

Design lines 459–461 say that rates are read only for dividends not yet stored, and that a converted dividend outside `FOREIGN_DIVIDEND_AGREES` (1%) "is skipped and counted". Task 37 implements only the no-rate skip (line 54). Nothing limits rate reads to unstored dividends. Task 44 (line 155) says such rows "are skipped and counted instead", but a check script cannot skip rows that the reader has already stored. Name the step that skips them, add the constant, and test it.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D8's `FOREIGN_DIVIDEND_AGREES` skip is never built or tested" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:155)

D8 (design lines 460–461) says rows whose converted dividends differ from EODHD by more than `FOREIGN_DIVIDEND_AGREES` (1%) "are skipped and counted." Task 37 skips only currencies with no rate (line 54). Task 44 compares (line 148), then line 155 says rows "are skipped and counted instead" and asks to "note the result." No task builds the skip, places it, or tests it. Add it to the store path in Task 37 or 38, with a test, and have Task 44 report the count.

### [CONCERN] No step builds the success criterion of Task 46

Line 190 requires "a daily pass in an integration test runs through without `MT_EODHD_API_KEY`". No task in Tasks 36 to 46 writes that test. Task 41's tests (lines 112–115) do not mention the key. The requirement left unmet is line 21's: after stage 4, no nightly step needs EODHD.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 46's success criterion has no test" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:190)

"A daily pass in an integration test runs through without `MT_EODHD_API_KEY`" is the only success criterion of Task 46. No test in Tasks 40 or 41 names it. Add it to Task 41's tests, since Tasks 40 and 41 remove the last EODHD calls from the pass.

### [CONCERN] Commit markers follow every task

There are eleven `**Commit**:` markers, one after each task (lines 45, 58, 72, 83, 99, 118, 128, 139, 159, 182, 192). Task 36 writes fixtures only, and Task 42 is one health row; neither is a working, tested point. Move the marker of 36 to the end of 37, and of 42 to the end of 41. Keep the others only where the code works and is tested.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Every task carries a `**Commit**` marker, including commits that leave the tree broken" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-4.md:139)

There are eleven markers (lines 45, 58, 72, 83, 99, 118, 128, 139, 159, 182, 192), one per task. Task 43's commit (line 139) breaks the import of the config (see the config finding). Task 38's commit (line 72) may leave a runner caller on an old signature (see the runner finding). Put markers at working points: after Task 41 (the pass runs without EODHD), Task 45 (the cutover is tested) and Task 46 (the stage closes).

### [CONCERN] Task 38 does not change the dividend protection rule, and its test does not pin polygon

`ours` (line 122) collects every stored row whose source is not `_SOURCE`. `_SOURCE` is `DIVIDENDS.provider` (line 43), which is `eodhd` from the round that Task 41 deletes. Task 38 writes `polygon` (task file line 62) but does not change this predicate. If only `_SOURCE` becomes `polygon`, existing `eodhd` rows become protected and are never replaced, which the test at task line 68 forbids. The rule the file states (lines 29, 456–457 of the design) is: replace `eodhd` and `polygon`; keep `alpaca` and `rescaled`. Task 38's test covers `eodhd` and `alpaca`/`rescaled` but not `polygon`. Also make `_SOURCE` a literal, since the round goes in Task 41.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 39 does not name the Alpaca client, the writer, or the no-ticker case

Line 76 reads `/v1/corporate-actions` "with that client's present retry policy". The only Alpaca client in `data/adjustment` is `TradedBarsClient` (traded_bars.py:29–47), which has one method, `fetch`, for `/v2/stocks/bars`. The task must say whether to add a method to it or to create a client. It must also say that each split is written through `split_store`, as design line 302 requires; file 1 (line 164) makes that module the only writer of `splits`. Finally, it should say how the new security with no ticker (`950CVR019`, line 41) is priced. The design's "no price" rule covers it, but the task should say so.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 41's spin-offs step has no call site, window or daily gate

Line 104 moves "the step" (splits and dividends) into the pass. Spin-offs appear only as "whatever the spin-offs do" (line 106) and as a state row (line 107). Nothing says that the pass calls `spin_offs.py` (Task 39), with which window, or how often. Design lines 185–186 say spin-offs are read once per UTC day, and lines 465–468 say they never hold back the mark. Name the call site, the window, and the once-per-day gate.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 43 empties `providers/__init__.py` while `ingest.py` imports from it

`ingest.py` imports `Dividend`, `Split` and `build_corporate_actions_provider` from `manta_trading.data.adjustment.providers` (lines 26–30). Task 43 empties that package (line 132). Design line 105 requires `Split` and `Dividend` to come from `k_factor.py` in stage 4. Task 41 (line 109) says what `ingest.py` still does for EODHD goes, but no task names the import change. The Task 43 `rg` check (line 136) would catch it only at the end.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 36 names no README and no folder for the Alpaca fixtures

Line 43, "Extend the README", names no file. Task 36 adds Alpaca spin-off, bar and rate fixtures (lines 41–42). File 1's task for the same script says it "writes to `test/fixtures/polygon/`" (file 1, line 73). A junior would put Alpaca answers in the Polygon folder, or pick a README at random. Name the folder and the README.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 40 omits the design's index refusal for `mt data pull 1d`

Design line 128 says that `mt data pull 1d` refuses an index: its source is read whole every day. Task 40 (line 90) moves `pull` to Alpaca and tests `--reset`, but nothing tests or implements the refusal. Without it, `pull 1d` on an index asks Alpaca for a symbol that Alpaca does not carry. Add the refusal and a test.

Reviewer: haiku-xhigh, run 1

### [CONCERN] CI does not gate the load test that Task 46 runs

The slice restates the 3.9 s NFR (design line 597), and `test/load/test_167_data_status_nfr.py` covers it. CI runs only `pytest test/unit -m "not database"` (ci.yml:21). Task 46 (line 188) runs the load test by hand, and no sibling task file wires it into CI. Add a CI step, or name the release-skill step that runs it, if one exists.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 41 is too large for one commit

Task 41 covers a migration, a new daily step and its gate, the Runner change, a rewrite of `mt data ca update`, removal of two rounds from two modules, four tests, and a list of test updates. Split it into (a) migration 084 with the gate fix, and (b) the step, Runner, command and round removal.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 45 is too large, and its Step 1 refusal has no signal

Task 45 holds ten steps, a dry run, a production dry run and four groups of tests in one script. Split it after Step 5: Steps 1–5 (refusals, lock, backup, settings and migrations), then Steps 6–10 (merges, corrections, spin-offs, rollups, copy and cron). Step 1 (line 164) refuses while "the index cutover is done", but names no signal, so the refusal cannot be implemented or tested. Name it, for example `195-index-readers.md` plus stage-2 state, as design line 574 does for stage 2.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The projectState describes stage 1 to 3 code that this clone does not contain

Line 9 says "Files 1 to 3 are done on the slice branch." No `195-` ref exists in `.git/refs/heads`, `.git/packed-refs` or `refs/remotes/origin`. `api/polygon.py`, `data/polygon_session.py`, `data/adjustment/split_store.py` and `scripts/cut_195_fixtures.py` are absent from `main` and from the `trading-data-par` worktree. Tasks 37 (line 49), 38 (line 62) and 41 (line 109) depend on them. Confirm which branch has the code before Task 36 starts. Line 11 also says that the minute migration track ends at 083. The migrations on `main` end at `080_session_accuracy` (minute.py:3147), and file 3 assigns migration 083 to `figi` and `cik` (file 3, line 51). Either the track or this plan owns 083.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 38 describes `test_price_check.py` wrongly

Line 70 says `test_price_check.py` "loses the monthly turns". That file has no monthly-turn logic. Its dividend tests call `refresh_dividends(conn, client, api_key="k", today=…)` (lines 19 and 163) and insert `eodhd` and `alpaca` rows (lines 202–214). What must change is the call contract and the expected rows. Reword the update.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 43 deletes `acquisition/daily/provider.py` but never names its importer in `config/__init__.py`

`config/__init__.py:25` imports `DailyProviderName` from the module Task 43 deletes (line 132). The fields `daily_provider` (:290) and `corporate_actions_provider` (:295) also need removing. The settings list in lines 133 and 135 names REMOVED_SETTINGS, SERVICE_ENV_REMOVED_KEYS, `.env_sample`, the deploy example and README, but not these. The design lists `config/__init__.py` as an importer (design line 147). As written, commit 43 makes `manta_trading.config` unimportable. Name the import and both fields in Task 43.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Tasks 38 and 39 do not write through `split_store`, the design's only writer of splits

The design says `split_store.py` is "the only writer of `splits`" (design line 87) and that split_refresh and the spin-offs write through it (line 302). Task 38 says "store" (line 62). Task 39 says "turn each event into a split" (lines 76–77). Neither names `split_store`. Part 1 (its line 164) enforces an rg that finds writes only in `split_store.py`. A direct write from `spin_offs.py` would bypass the volume rescale that D8 requires for spin-offs (design lines 466–467). Name `split_store` in both tasks.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Three constants the tasks use are defined nowhere

`CORPORATE_ACTIONS_WINDOW` (line 105), `FOREIGN_DIVIDEND_AGREES` (line 148) and `SWITCH_EVIDENCE_MORNINGS` (line 149) appear in no task of files 1 to 5 and nowhere in `src`. The design requires every threshold to be defined once in `constants.py` (design line 595), and gives the values: 30 days (line 443), 1% (line 460), 10 mornings (line 480). Task 41 should add the window and Task 44 the other two.

Reviewer: haiku-xhigh, run 2

### [CONCERN] No test that a failing corporate-actions step leaves the bars running

Task 41 moves the CA step before the bars (line 104). The design says a step that raises "is logged, the later ones still run" (design lines 187–189), and Functional Requirement 1 says every active stock gets its bar after the 00:35 pass (design line 580). The tests (lines 112–115) cover the retry and the refusal. None covers a Polygon error in the CA step with the bars still stored. Add that test, and say whether the step's exception is caught in the same way as the others.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The kalshi comment names the module Task 43 deletes, so its rg criterion fails as written

Task 43's first success criterion (line 136) requires that an rg for each deleted module, over `src`, `test`, `scripts` and `deploy`, finds only the two settings lists and their tests. `src/manta_trading/data/kalshi/constants.py:68` names `data/adjustment/providers/_http.fetch_with_retry`, and `_http.py` is deleted at line 132. Task 43 does not name this file. Reword the comment in Task 43.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 45 Step 1 requires "the index cutover is done", which no task defines

Step 1 refuses unless the index cutover is done. Part 2's Task 25 Step 1 (its line 171) refuses on "the stock cutover is not done" too, with no check named. The design says each step checks what is already done (design lines 525–526), but no file says how. Name the check, for example migration 082 applied and no index `daily` row still on `eodhd`, or the `195-ended-indexes` file present and openable.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Step 6 saves the merge list "before the first merge" from a run that makes the merges

Part 3's Task 34 (its line 111) makes the moves inside the update run itself. Step 6 says to run the update and save `195-merged-tickers-{stamp}.csv` from its report "before the first merge." The report exists only after the moves. The design says the list "is in the dry run" (design lines 418–420). Change Step 6 to run the dry run, save its merges, then run the update.

Reviewer: haiku-xhigh, run 2

### [CONCERN] "Complete morning" depends on seven answer files that the task never names

Line 144 and design lines 480–482 define a complete morning as one with "all seven answer files readable." No file name, source or format is given, yet Task 44 must compare "splits, dividends and symbols of EODHD and Polygon" (line 145). I could not read the folders, so the names are unverified. Name the seven files in Task 44.

Reviewer: haiku-xhigh, run 2

### [NOTE] Migration 084 breaks the migration-count pin

`assert len(MIGRATIONS) == 83` changes when 084 is added. The rule for existing tests in file 1 (file 1, line 60) covers pinned counts, so Task 41 need not name the file.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 41's tests do not show that bars still run when the new step fails

Design line 189 and file 1 (line 200) say a failing step does not stop the later ones. Task 41 puts the step before the bars (line 104), so it inherits that rule. Its test (line 112) checks only the retry. Add an assertion that the day's bars are still stored.

Reviewer: haiku-xhigh, run 1

### [NOTE] `PRICE_CHECK_SYMBOLS_PER_DAY` is named without a value

It equals `SPLIT_REFRESH_SYMBOLS_PER_DAY` (1,200) today. Task 41 (line 110) says it "gets its own number". Say that it keeps 1,200.

Reviewer: haiku-xhigh, run 1

### [NOTE] The dry run against production is placed in this file's task

Design line 632 says production steps run in Phase 7. The dry run is read-only and writes only its own folder, so it is safe. Its output will be stale by Phase 7, because the mornings and symbol moves change. Say that it is repeated in Phase 7.

Reviewer: haiku-xhigh, run 1

### [NOTE] `rescaled` is a protected dividend source that nothing in the repository writes

A search of `src` and `project-documents` finds no writer of dividend source `rescaled`. Task 38 (line 68) and design lines 456–457 protect it on the claim that rows were "corrected by us". That claim is about production data that this review cannot read. Keep the rule, and say where such rows came from.

Reviewer: haiku-xhigh, run 1

### [NOTE] The thresholds named in this file are not yet defined

Task 41 (`CORPORATE_ACTIONS_WINDOW`) and Task 44 (`SWITCH_EVIDENCE_MORNINGS`, `FOREIGN_DIVIDEND_AGREES`) name constants that do not exist. The design says thresholds live in `constants.py` (line 595). Say so in the tasks.

Reviewer: haiku-xhigh, run 1

### [PASS] Existing-code claims in this file check out

Verified: `Split` and `Dividend` (k_factor.py:37, 53); `_validate_credentials` (data.py:370) and its callers; `TradedBarsClient` (traded_bars.py:29); `read_history_weeks` (plan.py:106); `ca_update_due` (runner.py:259); `run_ca_update` and `max_credits` (runner.py:366, 124) and `--max-credits` (data.py:1483); `REMOVED_SETTINGS` (config/__init__.py:46); `SERVICE_ENV_REMOVED_KEYS` (service_env.sh:30); `env_remove_keys` (env_add_keys.sh:121); the rounds (refresh_queue.py:27–28); the streak rule of `pull` (data.py:3118–3139); and the named test files. The `eodhd_ticker` importers are updated by file 3 (line 50) before Task 43 deletes the module. The only importer left outside the named tests is `ingest.py`, which is reported above.

Reviewer: haiku-xhigh, run 1

### [PASS] Design test cases for this part are covered, and no step waits on a person

Design lines 691–695 and 703–708 map to Tasks 37, 40, 41, 42, 44 and 45. Design line 702 is covered by file 1 (line 157). Every step is run by the agent, and none is handed to a person.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 37: `Split` and `Dividend` carry no source

Task 37 (line 49) builds `Split` and `Dividend` from `k_factor.py`, but neither dataclass has a `source` field (k_factor.py:37–64). Tasks 38 and 39 say "source polygon" and "source alpaca" without saying how it reaches the writer. Name the argument of `split_store` and of the dividend writer. The migration (line 103) drops the `source` default, so a missing source fails loudly.

Reviewer: haiku-xhigh, run 2

### [NOTE] The rule that rates are read only for new dividends has no test

Context line 30 and design line 460 say currency rates are read only for dividends not yet stored. No test in Task 37 covers that. It governs API calls per night.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 39 names no client for the retry policy

"That client's present retry policy" has no antecedent. No Alpaca corporate-actions client exists. The nearest is `TradedBarsClient` (traded_bars.py:29), whose `RetryPolicy` is set at lines 42–44. The design's policy is four tries over about two minutes (design line 365). Name the client.

Reviewer: haiku-xhigh, run 2

### [NOTE] Spin-offs stored in the window are never tested against the next window read

Polygon lists no spin-offs, so every daily window read sees the alpaca spin-offs inside the 30 days as missing (design line 455). They survive only because prices do not contradict them. Add a Task 38 test that a spin-off with source `alpaca`, inside the window, survives a second read.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 40's `_validate_credentials` bullet names no command

Line 91 says `_validate_credentials` "asks for the keys the command uses." Its callers are `instruments update` (data.py:604), `populate-delisted-dates` (:804), `refresh-sp500` (:1793) and `ca update` (:1917). `pull` (data.py:2532) does not call it. Name the command, probably `ca update` in Task 41, and say what `pull` checks.

Reviewer: haiku-xhigh, run 2

### [NOTE] `PRICE_CHECK_SYMBOLS_PER_DAY` gets "its own number" with no value

Task 41 (line 110) and design line 157 say the constant gets its own number. Today it equals `SPLIT_REFRESH_SYMBOLS_PER_DAY`, 1,200 (constants.py:1642, 1653), and Task 43 deletes that constant. State the value and define it on its own.

Reviewer: haiku-xhigh, run 2

### [NOTE] The default of `ca update` without flags is not stated

Task 41 (line 109) says the window comes from `--since`. Today the no-flag call fetches yesterday only (data.py:1877–1879). Say what it reads after this change.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 45 Step 7 names "the dividend store" and an unspecified listing

"The dividend store" names no module, and "the row stays and is listed" does not say where the list goes. Name Task 38's dividend writer and the output file.

Reviewer: haiku-xhigh, run 2

### [NOTE] The projectState claim about the migration track

"The minute migration track ends at 083" counts this slice's own FIGI/CIK migration (part 3, Task 30). The highest migration on `main` is 080 (minute.py:3147). Say the number refers to the slice branch.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two claims in "Decided during the breakdown" do not appear in the design

Line 31 says the switch compares stored history separately, from 2016-01-04. Design D9 (lines 473–490) does not say that. D8 says only that stored history changes by majority from 2016-01-04 (lines 469–471). Add the sentence to D9 or drop the claim.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 36 names no folder for each fixture

Task 36 says "from the saved folders," without saying which. The autumn spin-offs and their bars can only come from the single `history-2026-10-01-2026-12-29` read (design line 483), since the daily folders start on 2026-12-31. Name the folder for each fixture. Unverified: I could not read the folders.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 43 names a file that holds neither setting

Task 43 (line 133) says to remove the settings from `deploy/manta-trading.env.example`. That file names neither setting. `.env_sample:45` and `README.md:127` do. This is harmless, but the claim about existing code is wrong.

Reviewer: haiku-xhigh, run 2

### [NOTE] `REMOVED_SETTINGS` has a second consumer

`_is_installed` (lines 258–266) treats any `REMOVED_SETTINGS` key set in the production env as "not installed." Adding two keys changes that check until the stage-4 cutover removes them. It matters only if the 180 cutover is run again. A note in Task 43 is enough.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 27633 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 145
- Tokens — prompt / cached / cache write / completion / reasoning: 7982797 / 7531169 / 451520 / 319401 / not computed
- Duration: 1286.6 s
- Cost: $1.35
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
