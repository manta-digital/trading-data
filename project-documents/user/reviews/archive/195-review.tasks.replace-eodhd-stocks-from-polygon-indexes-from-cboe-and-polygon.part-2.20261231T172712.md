---
docType: review
layer: project
reviewType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
projectRules: [general.md]
project: trading-data
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 8a6f7f6b4f33cff37ea0d6fa43caba0725e60aaa
reviewedBlob: 2b386d3abb11107d1e775339e5c7fdc73ece39a3
reviewedBlobCurrent: true
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md"
    chars: 15665
    sha256: 3d39772810d115edee5143bf74b62d5a3ee917aaf122b12ab4d2519ee2407c7d
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 51685
    sha256: ae1410f0fbc6a944968c9dcf3e1320c025b9d57b83f7b018de730111bc23a387
    whole: true
filesRead:
  - "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "src/manta_trading/providers/types.py"
  - "src/manta_trading/market/schema/migrations/__init__.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/data/acquisition/symbols.py"
  - "src/manta_trading/data/universe/symbol_list_update.py"
  - "src/manta_trading/api_server/routes/symbols.py"
  - "src/manta_trading/data/adjustment/price_level.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "test/unit/api_server/test_symbols.py"
  - "src/manta_trading/data/gaps/update_data_gaps.py"
  - "test/unit/test_provider_types.py"
  - ".github/workflows/ci.yml"
  - "src/manta_trading/data/universe/eodhd_symbol_list_client.py"
  - "src/manta_trading/cli/commands/data.py"
  - "pyproject.toml"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/data/universe/venue_mapping.py"
  - "src/manta_trading/data/gaps/calendar_reconcile.py"
  - "src/manta_trading/market/schema/migrations/index_symbols.py"
  - "src/manta_trading/data/adjustment/traded_bars.py"
searches:
  - "list_files project-documents/user/tasks/195-* in ."
  - "list_files src/manta_trading/api/polygon.py in ."
  - "list_files src/manta_trading/data/polygon_session.py in ."
  - "list_files src/manta_trading/data/adjustment/split_store.py in ."
  - "list_files src/manta_trading/data/acquisition/index_bars/** in ."
  - "list_files scripts/cut_195_fixtures.py in ."
  - "list_files src/manta_trading/market/schema/migrations/*08*.py in ."
  - "list_files src/manta_trading/data/acquisition/alpaca_minutes/plan.py in ."
  - "grep Task 3\\b|Task 12\\b|Task 13\\b|Conventions|existing tests|Existing tests in project-documents/user/tasks"
  - "list_files **/polygon_daily.py in /home/manta/source/repos/manta"
  - "list_files **/cut_195_fixtures.py in /home/manta/source/repos/manta"
  - "list_files **/split_store.py in /home/manta/source/repos/manta"
  - "list_files src/**/migrations/*.py in ."
  - "grep class ProviderType|CBOE|TREASURY|CALCULATED|POLYGON =  in src/manta_trading"
  - "list_files src/**/polygon_daily.py in ."
  - "list_files src/**/polygon*.py in ."
  - "list_files src/**/health_daily_sources.py in ."
  - "list_files src/**/calendar_reconcile.py in ."
  - "list_files src/**/price_check.py in ."
  - "list_files src/**/traded_bars*.py in ."
  - "grep TradedBarsClient|class .*TradedBars in src"
  - "grep read_history_weeks in src"
  - "grep def update_data_gaps|counts_attempt|force_reset_terminal|RETRY_EXHAUSTED|max_attempts|ATTEMPT in src/manta_trading/data/gaps"
  - "grep INDEX_CHECK|INDEX_CLOSE|CORPORATE_ACTIONS_WINDOW|STOCK_BARS_MIN_SHARE|ROUNDED_PRICE_OFF|PRICE_SOURCES_AGREE|POLYGON_ in src"
  - "grep close_only|CALC|\\.CALC|ADVN|breadth|BREADTH in src"
  - "list_files src/manta_trading/market/schema/migrations/**/*.py in ."
  - "grep \\b0(7[0-9]|8[0-9])\\b in src/manta_trading/market/schema/migrations"
  - "grep ends_at|chain|== 0?7[0-9]|== 0?8[0-9]|len\\(.*MIGRATIONS|PINNED|pinned in test"
  - "grep INDEX in src/manta_trading/data/acquisition/daemon"
  - "grep INDEX in src/manta_trading/data/universe"
  - "grep INDEX|index in src/manta_trading/cli/commands/data.py"
  - "grep instruments in src/manta_trading/market/schema/migrations/index_symbols.py"
  - "grep \"(07[0-9]|08[0-9])_?[a-z_]*\" in src/manta_trading/market/schema/migrations/minute.py"
  - "grep MINUTE_MIGRATIONS|DAILY_MIGRATIONS|\"name\":|\"version\":|\"id\": in src/manta_trading/market/schema/migrations/minute.py"
  - "grep 080_session_accuracy|\"080|== 80\\b|== 080|len\\(MINUTE_MIGRATIONS\\)|len\\(TRACKS|len\\(MIGRATIONS|ends_at|chain_ends|_ends_at in test"
  - "grep CHECK \\(|CHECK\\(|eodhd_exchange IN|venue IN|eodhd_type IN|GRANT .*instruments|provision in src/manta_trading/market/schema"
  - "grep venue|CALC in src/manta_trading/data/base/exchange_codes.py"
  - "grep EODHD_INDEX_EXCHANGE|def with_exchange|EODHD_US_EXCHANGE in src"
  - "grep EodhdType\\.INDEX|'INDEX'|\"INDEX\"|eodhd_type in src"
  - "list_files src/manta_trading/data/acquisition/daemon/*.py in ."
  - "list_files src/manta_trading/data/universe/symbol_list*.py in ."
  - "grep venue in src/manta_trading/data/universe/venue_mapping.py"
  - "grep INDX|EODHD_INDEX_EXCHANGE|index_list|fetch_index|indexes|is_index in src/manta_trading"
  - "grep def pending_daily_symbols|def iter_active_instruments|def run_daily_cycle|def _run_steady_state_cycle|def _select_daily_mode|def _fetch_trailing_sessions|def _bars_by_symbol in src/manta_trading"
  - "grep def .*pull|\"pull\"|@.*command\\(\\s*\"pull|refuse|1d in src/manta_trading/cli/commands/data.py"
  - "grep INDEX|\\.INDX|\"INDX\"|'INDX'|index_symbol|is_index|index instrument|indices in test"
  - "grep \\.fetch_indx|def fetch_indx|def fetch_index|fetch_index_symbols|index_symbols\\(|indx_symbols|\\.indices\\(|INDX\\b in src"
  - "grep INDEX|index|INDX in test/unit/universe/test_symbol_list_diff.py"
  - "grep INDEX|INDX|index in test/unit/universe/conftest.py"
  - "grep INDEX|INDX|index in test/unit/universe/test_universe_upsert_rows.py"
  - "grep INDX|fetch_indx|\"INDEX\"|'INDEX'|index in test/integration"
  - "grep fetch_indx|INDX|indx in test"
  - "grep INDEX|INDX|\\.INDX|index_ in test/unit/data/acquisition"
  - "grep class SymbolDetail|class Symbol\\w*\\(|active in src/manta_trading/api_server/models"
  - "grep openapi.json|reference.md|agents.md in test"
  - "list_files docs/api/* in ."
  - "list_files CHANGELOG.md in ."
  - "list_files project-documents/user/{reference/daily-price-quality.md,runbooks/100-production-operations.md,notes/195-*,slices/195-*} in ."
  - "grep CREATE TABLE IF NOT EXISTS instruments|CREATE TABLE instruments in src/manta_trading/market/schema"
  - "grep ProviderType|provider.*not in|PROVIDER in src/manta_trading/data/gaps/calendar_reconcile.py"
  - "grep ProviderType|len\\(|list\\(ProviderType in test"
  - "grep yaml|package-data|package_data|include|artifacts|force-include|\\[tool\\.(hatch|setuptools|uv) in pyproject.toml"
  - "list_files test/load/test_167*.py in ."
  - "grep test_167|test/load|load in .github"
  - "list_files .github/**/*.yml in ."
  - "grep FIRST_TRADED_DAY\\s*=|def .*(same_company|same_security|company|agree) in src/manta_trading/data/adjustment"
  - "grep ^def |^async def |^class |^[A-Z_]+ =  in src/manta_trading/data/adjustment/price_check.py"
  - "grep _old|\\bold_symbol\\b in src/manta_trading/data/universe/reused_tickers.py"
  - "grep pytest|load|test/ in .github/workflows/ci.yml"
  - "grep FIRST_TRADED_DAY in src/manta_trading/data/adjustment/traded_bars.py"
  - "grep asset_class|SET NOT NULL|eodhd_exchange\\s+|name\\s+TEXT|delisted_at_eodhd\\s+BOOLEAN in src/manta_trading/market/schema/migrations/minute.py"
  - "grep US_EQUITY_CALENDAR_ID\\b\\s*[:=]|US_EQUITY_CALENDAR_IDS\\s*[:=]|NYSE_CALENDAR_ID|\"NYSE\"|'NYSE' in src"
  - "grep VIX|GSPC|INDX|INDEX|index|\\bactive\\b in test"
  - "grep \"VIX|GSPC|DJI|NDX|INDEX|\\.INDX\" in test/unit/api_server"
  - "grep close_only|eodhd_type.*INDEX|INDEX.*active|GSPC.INDX|VIX.INDX in test"
  - "grep adjustment|/v2/stocks/bars|raw in src/manta_trading/data/adjustment/traded_bars.py"
  - "grep _same_company in src"
  - "list_files scripts/dump_openapi.py in ."
  - "grep def hold_timers|def release_timers|def env_remove_keys|cutover_common in scripts"
  - "grep class AssetClass|INDEX = \"index\"|EQUITY = \"equity\"|DROP NOT NULL|asset_class in src"
  - "grep def hold_timer|def release_timer in scripts/cutover_common.py"
  - "grep ProviderType|provider IN|provider\\s+IN|_provider_check|provider_check|acquisition_state_provider in src/manta_trading/market/schema"
  - "grep ProviderType\\b in src/manta_trading"
  - "grep ProviderType in src/manta_trading/providers/profiles.py"
  - "list_files src/manta_trading/api/polygon*.py in ."
  - "list_files src/manta_trading/data/polygon_session*.py in ."
  - "list_files **/split_store.py in ."
  - "list_files **/health_daily_sources.py in ."
  - "list_files scripts/cut_195*.py in ."
  - "list_files **/index_bars/** in ."
  - "list_files src/manta_trading/**/*.py in /home/manta/source/repos/manta/trading-data"
  - "list_files **/*195* in /home/manta/source/repos/manta/trading-data/project-documents"
  - "grep class ProviderType in /home/manta/source/repos/manta/trading-data"
  - "grep def read_history_weeks|counts_attempt|force_reset_terminal|class TradedBarsClient|def polygon_session|POLYGON_LOCK_KEY in /home/manta/source/repos/manta/trading-data"
  - "list_files .git/refs/heads/** in /home/manta/source/repos/manta/trading-data"
  - "grep 081|082|080 in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep CHECK\\s*\\(.*(eodhd_exchange|venue|eodhd_type|provider) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep yaml in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "list_files .git/worktrees/* in /home/manta/source/repos/manta/trading-data"
  - "list_files test/load/*.py in /home/manta/source/repos/manta/trading-data"
  - "list_files .github/workflows/* in /home/manta/source/repos/manta/trading-data"
  - "grep INDEX|index in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep INDEX|index|eodhd_index|fetch_index|index_list in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/symbol_list_update.py"
  - "grep read_history_weeks|class TradedBarsClient|def same_company|def .*same|price_check in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep load|test_167 in /home/manta/source/repos/manta/trading-data/.github/workflows/ci.yml"
  - "grep index|INDEX|index_type in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep \"INDEX\"|'INDEX'|EodhdType\\.INDEX|eodhd_type\\s*=\\s*'INDEX'|eodhd_type = 'INDEX' in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def pull|\"1d\"|'1d'|refuse in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
  - "grep pending_daily_symbols|iter_active_instruments|INDX|index_list|fetch_indices|list_indexes|exchange= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep \"pull\"|pull_app|name=\"pull\"|\\bpull\\b.*command in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep fetch_indices|fetch_index|\\.fetch_indx|fetch_indx|indices\\(|INDX|\\bindices\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep rebuild|build_upsert|fetch_universe|build_universe|fetch_us|fetch_indx|fetch_active|from manta_trading.data.universe in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
  - "grep fetch_indx|build_universe|fetch_universe|rebuild\\b|INDX|\\bindex\\b.*delist|delisted.*index in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep INDEX|\\.INDX|indx|index in /home/manta/source/repos/manta/trading-data/test"
  - "grep openapi\\.json|docs/api in /home/manta/source/repos/manta/trading-data/test"
  - "grep build-system|hatch|setuptools|package-data|force-include|include|artifacts|\\[tool\\. in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "grep eodhd|provider|ProviderType|polygon in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/calendar_reconcile.py"
  - "grep INDEX|INDX|indx|index in /home/manta/source/repos/manta/trading-data/test/unit/universe/test_symbol_list_diff.py"
  - "grep INDEX|INDX|indx|index in /home/manta/source/repos/manta/trading-data/test/integration/data/test_symbol_list_update.py"
  - "grep INDEX|INDX|indx|index|active in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_symbols.py"
  - "list_files scripts/dump_openapi.py in /home/manta/source/repos/manta/trading-data"
  - "grep asset_class|CREATE TABLE (IF NOT EXISTS )?instruments|ADD COLUMN .*instruments|instruments.*NOT NULL in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep NYSE ARCA|NYSE MKT|\"AMEX\"|'AMEX'|NASDAQ'|\"NASDAQ\"|XNYS|XNAS|eodhd_exchange IN|eodhd_exchange =  in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep follow_redirects|AsyncClient\\(|class RetryPolicy|def request_with_retry in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def hold_timers|def release_timers|def env_remove_keys|def run_cutover|def _hold in /home/manta/source/repos/manta/trading-data"
  - "list_files scripts/cutover_*.py in /home/manta/source/repos/manta/trading-data"
  - "grep \"id\": \"0[7-9][0-9]_[a-z_0-9]*\"|\"0[7-9][0-9]_[a-z_0-9]*\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep 08[0-9]_|083_|082_|081_ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep INDX|fetch_indx|eodhd_type.*INDEX|\"INDEX\"|EodhdType\\.INDEX in /home/manta/source/repos/manta/trading-data/test"
  - "grep INDX|fetch_indx|INDEX|indx in /home/manta/source/repos/manta/trading-data/test/integration/symbol_list_support.py"
  - "grep in ProviderType\\b|list\\(ProviderType\\)|len\\(ProviderType\\)|ProviderType\\)\\)|set\\(ProviderType|ProviderType\\.__members__|for .* in .*ProviderType in /home/manta/source/repos/manta/trading-data"
  - "grep \"indexes\"|indexes_app|typer.Typer\\(name=\"indexes|name=\"indexes\"|\"indexes\", in /home/manta/source/repos/manta/trading-data/src/manta_trading"
turns: 169
promptTokens: 7433609
cachedTokens: 7015209
cacheWriteTokens: 418290
completionTokens: 329211
durationSeconds: 1340.2
costUsd: 1.262515
runId: run-20261231-p5-1518ed2a
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: data-safety
    summary: "The hole report has no progress or completion marker"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:193"
  - id: F002
    severity: concern
    category: correctness
    summary: "Task 17 cites the wrong task for the index answers"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:70"
  - id: F003
    severity: concern
    category: specification
    summary: "`sources.yaml` keys and the \"first date\" field are not defined"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:63"
  - id: F004
    severity: concern
    category: specification
    summary: "Task 21 does not say which exchanges make up NYSE and NASDAQ"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:107"
  - id: F005
    severity: concern
    category: sizing
    summary: "Task 22 is too large for one commit"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:117"
  - id: F006
    severity: concern
    category: test-coverage
    summary: "No test or command checks \"no pass asks EODHD for an index\""
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:222"
  - id: F007
    severity: concern
    category: test-coverage
    summary: "Design criterion \"every active index row is in `sources.yaml`; every other index is ended\" has no test"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:180"
  - id: F008
    severity: concern
    category: docs
    summary: "Task 24 must regenerate `openapi.json`, and the route's comment says the response does not change"
    location: "src/manta_trading/api_server/routes/symbols.py:139"
  - id: F009
    severity: concern
    category: correctness
    summary: "Task 26's \"price check's test\" is a private function that needs inputs from its caller"
    location: "src/manta_trading/data/adjustment/price_level.py:115"
  - id: F010
    severity: concern
    category: process
    summary: "Commit markers sit after every task, which is too granular"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:45"
  - id: F011
    severity: fail
    category: data-integrity
    summary: "Breadth rows omit `asset_class`, which is NOT NULL, so migration 082 fails as written"
    location: "src/manta_trading/market/schema/migrations/minute.py:1211"
  - id: F012
    severity: concern
    category: sequencing
    summary: "Task 22 writes source-named index state rows before the cutover renames the old ones"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:122"
  - id: F013
    severity: concern
    category: data-safety
    summary: "The undo of stage 2 would also revert stock state rows"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:179"
  - id: F014
    severity: concern
    category: data-safety
    summary: "Task 27 cannot keep the status of empty days as written"
    location: "src/manta_trading/data/gaps/update_data_gaps.py:147"
  - id: F015
    severity: concern
    category: test-coverage
    summary: "Task 14 has no fixture for a DJX test, or for the year before the Treasury file"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:41"
  - id: F016
    severity: concern
    category: specification
    summary: "Task 14 does not name the folder for the Cboe and Treasury fixtures, or the README to extend"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:43"
  - id: F017
    severity: concern
    category: docs
    summary: "The design does not record the ProviderType change or the API-log rule its header claims"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:367"
  - id: F018
    severity: concern
    category: sequencing
    summary: "File 1's provider-naming function still says \"`eodhd` for an index until file 2\", and file 2 never changes it"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:117"
  - id: F019
    severity: concern
    category: sequencing
    summary: "Task 25's refusals do not match the design's readiness rule"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:171"
  - id: F020
    severity: concern
    category: sequencing
    summary: "Task 24 sends a list of ending indexes that no task produces"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:157"
  - id: F021
    severity: concern
    category: plan-accuracy
    summary: "The projectState says the minute track ends at 081; the chain on `main` and file 1 end at 080"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:11"
  - id: F022
    severity: concern
    category: existing-code
    summary: "The removal bullets describe a filter that is not in the code, and the rename collision is untested"
    location: "src/manta_trading/data/universe/rebuild.py:137"
  - id: F023
    severity: concern
    category: spec-gap
    summary: "Task 23 names no `--sessions` flag and says the command only reads the database"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:141"
  - id: F024
    severity: concern
    category: cutover-safety
    summary: "The cutover does not take `polygon_session`, which the design requires of cutover scripts"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:170"
  - id: F025
    severity: concern
    category: spec-gap
    summary: "The step 1 precondition \"the stock cutover is not done\" has no defined check"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:171"
  - id: F026
    severity: concern
    category: cutover-safety
    summary: "A rerun after a kill can overwrite the original backup, and `--undo` names no file"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:173"
  - id: F027
    severity: concern
    category: spec-gap
    summary: "\"Works in batches\" names no batch size, and the client sends every symbol in one request"
    location: "src/manta_trading/data/adjustment/traded_bars.py:55"
  - id: F028
    severity: concern
    category: spec-gap
    summary: "Blast radius of a broken Cboe file is stated two ways"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:84"
  - id: F029
    severity: concern
    category: existing-code
    summary: "The Cboe reader must follow redirects, and no test covers it"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:78"
  - id: F030
    severity: note
    category: specification
    summary: "Task 18: the reader's \"ends before our newest bar\" test needs a newest-session input, and volume is not stated"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:84"
  - id: F031
    severity: note
    category: specification
    summary: "Task 22: the index step needs the same re-read session list as file 1"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:120"
  - id: F032
    severity: note
    category: specification
    summary: "Task 22: the index exclusion point is not named, and the index-list fetch is in `rebuild.py`"
    location: "src/manta_trading/data/acquisition/symbols.py:62"
  - id: F033
    severity: note
    category: test-coverage
    summary: "Design D6's recalculation of re-read sessions has no test"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:110"
  - id: F034
    severity: note
    category: specification
    summary: "Task 23: `--sessions` is not defined, \"only reads the database\" is wrong, and a yield threshold has no constant"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:143"
  - id: F035
    severity: note
    category: test-coverage
    summary: "Pinned counts and constructors change in Tasks 15 and 24, and the convention covers them"
    location: "test/unit/test_provider_types.py:21"
  - id: F036
    severity: note
    category: process
    summary: "Load test NFR is checked once, and CI does not run it"
    location: ".github/workflows/ci.yml:21"
  - id: F037
    severity: note
    category: format
    summary: "Checkbox format and unnamed wiring points"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:148"
  - id: F038
    severity: pass
    category: test-coverage
    summary: "Stage 2 and stage 3 test cases are covered"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:682"
  - id: F039
    severity: pass
    category: correctness
    summary: "References to file 1 and to existing code resolve"
    location: "src/manta_trading/market/schema/migrations/minute.py:3147"
  - id: F040
    severity: note
    category: test-coverage
    summary: "Some stated rules have no test"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:123"
  - id: F041
    severity: note
    category: plan-accuracy
    summary: "Task 22 places the `pull 1d` refusal in stage 2; the slice's operator table places it in stage 4"
    location: "src/manta_trading/cli/commands/data.py:2532"
  - id: F042
    severity: note
    category: documentation
    summary: "The Context Summary omits D7, and Tasks 17, 19 and 20 name no decision"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:23"
  - id: F043
    severity: note
    category: spec-gap
    summary: "Readers have no module, and \"Extend the README\" names no file"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:43"
  - id: F044
    severity: note
    category: test-coverage
    summary: "The NFR load test is gated by the release skill, not CI"
    location: ".github/workflows/ci.yml:21"
  - id: F045
    severity: note
    category: cutover-safety
    summary: "The hole report reads every stored stock bar without the backfill refusal"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:191"
  - id: F046
    severity: note
    category: api-contract
    summary: "`SymbolDetail` is built by position, and the task names neither the model nor the column position"
    location: "src/manta_trading/api_server/routes/symbols.py:176"
  - id: F047
    severity: note
    category: plan-accuracy
    summary: "Step 5 says \"the flag\"; name the column"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:175"
  - id: F048
    severity: note
    category: spec-gap
    summary: "Task 24's list of ending indexes has no source before the cutover"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:157"
  - id: F049
    severity: note
    category: task-size
    summary: "Task 24 bundles four deliverables"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:154"
  - id: F050
    severity: note
    category: documentation
    summary: "Cutover helpers exist and are not named"
    location: "scripts/cutover_common.py"
  - id: F051
    severity: pass
    category: plan-accuracy
    summary: "Each test task follows its implementation task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:37"
  - id: F052
    severity: pass
    category: sequencing
    summary: "Sequencing holds: no cycles, readers before the step, the notes file before the cutover"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:171"
  - id: F053
    severity: pass
    category: existing-code
    summary: "Existing-code claims that were checked hold"
    location: "src/manta_trading/data/acquisition/alpaca_minutes/plan.py:106"
---

# Review: tasks — slice 195

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 30 findings | $0.6112 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 34 findings | $0.6462 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 40 → 29 findings | $0.0052 |

## Findings

### [CONCERN] The hole report has no progress or completion marker

Task 26 (line 193) says a stopped run "continues after the last finished batch", and Task 27 (line 204) says to "check that the file is complete". The file lists only holes. A batch with no holes writes no line, and a batch killed mid-append leaves partial lines. Nothing in the file shows which batches finished or whether the report finished. The task needs a checkpoint (a progress file or an end marker) and must define the completeness check. It should also name the output path (`/data/backup/195-daily-holes-{stamp}.csv`, design line 513).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: ""Check that the file is complete" has no completion marker to check" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:204)

Task 26 appends in batches and resumes after the last finished one, but nothing marks the end of a run. Task 27 cannot tell a complete report from a partial one. A stopped report could then be filled as though complete, leaving the holes of the unreported symbols in place. Define the marker, have Task 26 write it, and have Task 27 check it.

### [CONCERN] Task 17 cites the wrong task for the index answers

"with the answers of Task 3" points at the file 1 Polygon client. The index answers are the fixtures of Task 14 in this file. Task 3 contains no answers.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 17 cites "the answers of Task 3", which is the Polygon client" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:70)

In file 1, Task 3 is "The Polygon client" (`...-1.md:82`) and has no answers. The stock answers are file 1 Task 2 (`...-1.md:73`). The index answers are Task 14 of this file. Task 17's tests (line 72) need the Task 14 fixtures. Change the reference to Task 14.

### [CONCERN] `sources.yaml` keys and the "first date" field are not defined

Task 16 expects the keys `VIX`, `NDX`, `GSPC`, `DJI`, `TNX`, `^TNX` and `DXY`. Stored index symbols carry the suffix: `with_exchange(code, EODHD_INDEX_EXCHANGE)` (`src/manta_trading/data/universe/rebuild.py:165`) and migration 067. Breadth symbols are `{code}.CALC` (line 52). The walkthrough uses `GSPC.INDX` (design line 661). The file does not say whether keys are codes or symbols. Line 59 requires a "first date" for each of about 300 entries but does not say where it comes from.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The sources.yaml key format is not defined against the stored `{code}.INDX` symbols" (src/manta_trading/market/schema/migrations/index_symbols.py:1)

Index instruments are stored as `{code}.INDX` (`index_symbols.py:1`), and the API path is `GSPC.INDX` (slice line 661). Tasks 16 and 25 use bare codes (`GSPC`, `VIX`, `DXY`). Task 16 says "per index our symbol" (line 59) without saying whether a key is `GSPC` or `GSPC.INDX`. Task 25 step 5 cannot match rows to keys without that. Decide that keys are codes, that a stored symbol is code plus suffix (`.INDX` or `.CALC`), and name the function that maps one to the other.

### [CONCERN] Task 21 does not say which exchanges make up NYSE and NASDAQ

Task 21 counts "common stocks by listing exchange". The eodhd exchange values include `NYSE`, `NYSE ARCA`, `BATS`, `AMEX`, `NASDAQ` and `US` (design D7, lines 430). The task does not map them to the two series. The design's check of 884 against EODHD's 809 (lines 373–374) cannot be reproduced without the mapping.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: ""By listing exchange" leaves the breadth universe undefined" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:107)

The slice's target of 884 NYSE common stocks (slice lines 373 to 374) depends on which rows count as NYSE and which as NASDAQ. The stored values sit in three columns: `venue` (`NYSE`, `NYSE_ARCA`, `NYSE_MKT`, `BATS`, `NASDAQ`; `src/manta_trading/data/universe/venue_mapping.py:18-29`), `trading_calendar_id` (`NYSE` or `NASDAQ`; `nyse_calendar_history.py:42`), and `eodhd_exchange` (`NYSE`, `NYSE ARCA`, `AMEX`, `US`; slice line 430). Name the column and the values. `trading_calendar_id` fits, because the breadth rows use the NYSE calendar. Test the classification with one row of each exchange.

### [CONCERN] Task 22 is too large for one commit

It is effort 4 and covers four areas: the step with per-source isolation and transactions (lines 119–123), runner wiring (124), removal from the per-symbol read, the stock session read, the symbol-list update and `pull` (125–128), and six integration tests (129–135). Split it into the step with its tests, and the wiring with the removals and their tests.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 22 is effort 4 and bundles five separate changes" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:117)

Task 22 covers the index step and its failure isolation, the runner wiring, the removal of the per-symbol and stock-path index reads, the symbol-list change, the `pull 1d` refusal, and six integration tests. It touches `daily.py`, `symbol_list_update.py`, `rebuild.py`, `data.py` and the runner. Split it into the step with its tests, then the removals with their tests. Keep the removal after the step, so no index goes unread, and keep both before Task 23. The two may share a commit, but the task is then too large to review.

### [CONCERN] No test or command checks "no pass asks EODHD for an index"

Task 28's success criterion has only a `rg` for `eodhd` in `index_bars/`. The Task 22 tests (lines 130–135) do not assert that the daily pass sends no EODHD index request.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 28's first criterion passes trivially, and the second has no check" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:222)

`src/manta_trading/data/acquisition/index_bars/` is new in this slice, so `rg "eodhd"` over it finds nothing by construction. The EODHD index calls on `main` are `eodhd_symbol_list_client.py:82-84` (`fetch_indx`, reached through `rebuild.py:137`) and the per-symbol read in `daily.py:343-354`, which takes every active instrument. "No pass asks EODHD for an index" has no check at all. Replace the grep with one over those call sites, and add an integration test in which the EODHD client fails on any index request.

### [CONCERN] Design criterion "every active index row is in `sources.yaml`; every other index is ended" has no test

The criterion is design line 583. Task 25's tests cover refusals, undo and the killed-and-rerun end state. None asserts the invariant after the cutover.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "No check ties "every active index row is in sources.yaml" to a test" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:181)

The slice's functional criterion (slice lines 583 and 584) has no test. Task 25's tests cover killed-and-rerun and undo (lines 181 and 182). Task 24 checks flags for one index and one `.CALC` row (line 162). Add a check after the cutover run: active `.INDX` and `.CALC` rows equal the `sources.yaml` keys with their suffix, and every other index has `delisted_at_eodhd` set and a `delisted_date`.

### [CONCERN] Task 24 must regenerate `openapi.json`, and the route's comment says the response does not change

The comment says `docs/api/openapi.json must show no diff for this route`. Adding `close_only_from` makes that false. `test/unit/api_server/test_openapi_artifact.py:63` fails on a stale artifact, and `scripts/dump_openapi.py` generates it. Task 24 says only "add to `openapi.json`", which invites a hand edit.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 24 hand-edits `openapi.json`, which a unit test checks against the generator" (test/unit/api_server/test_openapi_artifact.py:56)

`test_committed_artifact_matches_the_app_ignoring_version` regenerates the schema with `scripts/dump_openapi.py` and fails when the committed file differs (lines 56 to 64). CI runs the unit tier on tags (`.github/workflows/ci.yml:21`). Line 159 says to add the field to `openapi.json` by hand, which fails the test unless the result matches the generator exactly. Say to add the field, run `uv run python scripts/dump_openapi.py`, and commit the output.

### [CONCERN] Task 26's "price check's test" is a private function that needs inputs from its caller

The test is `_same_company(stored, real, level, factor)`. It is private and is called at `price_level.py:80` with `level` and `factor` computed there. Task 26 (line 192) says to "reuse that test; move it into a function of its own if needed". It does not name the module, and it does not say how the hole report would compute `level` and `factor`.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Reusing the price check's test for the hole report needs more than a call" (src/manta_trading/data/adjustment/price_level.py:115)

Task 26 (line 192) says to reuse "the price check's test" and to "move it into a function of its own if needed". `_same_company` is already a module-level function, but a private one. It works on a whole symbol's series: `correct_daily_bars` builds `level` and `factor` over all stored days (lines 76 to 80), and the flag is returned per stored day. A hole day has no stored bar, so the row cannot take the flag directly. Specify the call: make the function public, build `level` and `factor` from the stored history and Alpaca's bars for the symbol, and take the flag per symbol or per day after a reindex.

### [CONCERN] Commit markers sit after every task, which is too granular

There are 15 markers, at lines 45, 55, 66, 74, 86, 93, 102, 115, 137, 152, 166, 187, 199, 215 and 224. Tasks 17, 19 and 20 are single readers with no step that uses them yet. Suggested grouping: 14–16 as one commit, 17–21 as one commit, then 22, 23–24, 25, 26–27 and 28.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Commit markers sit after all 15 tasks" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:45)

Markers are at lines 45, 55, 66, 74, 86, 93, 102, 115, 137, 152, 166, 187, 199, 215 and 224. The rule is markers at working, tested points, not after every task. Task 14 adds fixtures with no test, and Tasks 17 to 20 are readers with no caller until Task 22. The slice says each stage ends at one commit (slice line 537). Put markers after Task 22 (indexes read from their own sources), Task 25 (stage 2 end), Task 27 (hole fill) and Task 28 (stage 3 end). The other tasks commit with the next marker.

### [FAIL] Breadth rows omit `asset_class`, which is NOT NULL, so migration 082 fails as written

Task 15 (line 52) lists the breadth-row columns as type, exchange, venue, calendar, currency, symbol and `canonical_id`. The `instruments` table declares `asset_class VARCHAR(32) NOT NULL` with no default (`minute.py:1211`). No later migration alters it: a search of `market/schema` for `asset_class` finds no `ALTER` on it. An insert with the listed columns violates NOT NULL on every run, so the "12 rows" test (line 53) cannot pass. The existing writer sets `AssetClass.INDEX` for index rows (`src/manta_trading/data/universe/rebuild.py:190`). Task 15 must set `asset_class` to `INDEX` and name it.

Reviewer: haiku-xhigh, run 2

Also raised in run 1: "Breadth rows in migration 082 omit `asset_class`, which is NOT NULL" (src/manta_trading/market/schema/migrations/minute.py:1211)

Task 15 (line 52) lists the breadth row's type, exchange, venue, calendar, currency, symbol and `canonical_id`. It does not set `asset_class`. The `instruments` table declares `asset_class VARCHAR(32) NOT NULL` with no default, and nothing later drops that constraint. The value the code uses for index rows is `AssetClass.INDEX = "index"` (`src/manta_trading/constants.py:1341`). Design D7's breadth-row table (slice design line 431) omits the column too. As written, the insert fails, so Task 15's "run twice, 12 rows" test cannot pass.

### [CONCERN] Task 22 writes source-named index state rows before the cutover renames the old ones

Task 22 says the index step writes the state row "under the source's name". Index rows stay `eodhd` until Task 25 Step 4 renames them. File 1 Task 5 creates a partial unique index on `symbol` for daily rows (`...-1.md:123`), so a `cboe` or `polygon` row for `GSPC` beside the existing `eodhd` row is refused. No guard, refusal or test covers a database that has not been cut over yet. Phase 7 (line 228) lists "release" before the cutover script. If the release is installed while the daily timer runs, every index pass fails. The task should make the step refuse or migrate a pre-cutover row, and test that case.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The undo of stage 2 would also revert stock state rows

Task 25 says "`--undo` as the Migration Plan says". The plan says "state rows back", with no row filter. After file 1 (Task 5, line 122), all stock daily rows are `polygon`. An undo keyed on the provider names therefore renames every stock row back to `eodhd`, and the daily pass stops selecting them. The undo must be limited to instruments with `eodhd_type = INDEX` that are not `.CALC`, and the task should say so. It should also say how the previous version is reinstated, which the Migration Plan (design line 532) requires.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 27 cannot keep the status of empty days as written

Task 27 (line 206) says the empty days of a widened gap row "keep their status". `update_data_gaps` with `force_reset_terminal=True` first deletes every PROVIDER_HOLE and RETRY_EXHAUSTED row in the window (`_reset_terminal_rows`, lines 286–311). It then re-creates the unfilled days under `fetch_status_for_unfilled`. Passing `None` inserts no rows for those days (docstring, lines 74–76), so they lose their gap rows. The task has to say to pass the widened row's own status per day, and to test that a five-day row keeps its status after one day is filled.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 14 has no fixture for a DJX test, or for the year before the Treasury file

Task 14 cuts Cboe files for `VIX`, `SPX` and `TNX` only (line 41). Task 18 requires "`DJI` as 100 times `DJX`" (line 83), and there is no `DJX` fixture. Task 14 also cuts one Treasury year (line 42). Task 19 needs the year before when a wanted session lies in it (line 90) and tests "the first session of a year" (line 91), which needs that earlier file.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 14 does not name the folder for the Cboe and Treasury fixtures, or the README to extend

File 1 Task 2 has `scripts/cut_195_fixtures.py` write to `test/fixtures/polygon/` (`...-1.md:73`). Task 14's Cboe and Treasury subcommands (lines 41–42) name no folder, and "Extend the README" (line 43) names no file. A junior would either guess or put non-Polygon fixtures in the Polygon folder.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The design does not record the ProviderType change or the API-log rule its header claims

The task file says "Decided during the breakdown (the design is updated to match)" (lines 27–33). Two decisions are not in the design. `ProviderType` gaining `CBOE`, `TREASURY` and `CALCULATED` is absent. The module table lists `providers/types.py` for stage 1 only (design line 100). The rule that "if none has come, the API's own log decides, which D5 records" is not in D5. D5 (lines 367–368) only states the API's past requests.

Reviewer: haiku-xhigh, run 1

### [CONCERN] File 1's provider-naming function still says "`eodhd` for an index until file 2", and file 2 never changes it

File 1 Task 5 adds one function that names a daily row's provider, with indexes as `eodhd` "until file 2". After Task 22 writes source-named index rows, the function and the rows disagree. No task in file 2 changes the function.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 25's refusals do not match the design's readiness rule

Step 1 refuses "while the stock cutover is not done", but the task does not say how that is detected. The design (line 572) says an index a reader needs "stays or gets a source before anything ends". Step 1 checks only that `195-index-readers.md` exists, so nothing enforces the rule.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 24 sends a list of ending indexes that no task produces

Task 24 says to send "the list of indexes that end". That list is written only during the cutover (Step 3, line 173). The dry run prints counts only (line 178). No command writes the list before the message is sent.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The projectState says the minute track ends at 081; the chain on `main` and file 1 end at 080

The newest migration on `main` is `080_session_accuracy` (`src/manta_trading/market/schema/migrations/minute.py:3147`). File 1's projectState says 080 (`...-1.md:11`), and 081 is file 1's own daily migration (`...-1.md` Task 5). Task 15's use of 082 is right only if 081 is file 1's. Correct the projectState.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The removal bullets describe a filter that is not in the code, and the rename collision is untested

Line 126 says the per-symbol and stock session reads "no longer select type INDEX". On `main`, nothing filters by type in the daily path: `iter_active_instruments` takes every active instrument (`src/manta_trading/data/acquisition/symbols.py:62-78`), and `daily.py` has no INDEX reference. The Decided note (line 29) says the stock session read selects by instrument type, which already excludes INDEX, so "no longer select" describes no change. The real requirement is that once index rows are named `polygon` (Task 25 step 4), the stock path must still exclude them. No test in this file checks that. Line 127 also names the wrong place. `symbol_list_update.py:40` imports `fetch_v1_universe`, which calls `fetch_indx()` at `rebuild.py:137`. The client protocol in `symbol_list_update.py:82` also declares `fetch_indx`. Name these files. The slice puts `rebuild.py` in stage 4 only (slice line 111) and `symbol_list_update.py` in stage 2 (slice line 109), so the stage-2 change belongs in `rebuild.py`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 23 names no `--sessions` flag and says the command only reads the database

Task 28 (line 220) and the slice walkthrough (slice line 649) run `mt data indexes check --sessions 10`, but Task 23 never defines the flag. Line 143 says "It only reads the database". Comparing a candidate needs its closes from Polygon, Cboe or the Treasury through the readers of Tasks 17 to 19 (slice line 337). Define the flag. Say the command reads candidates from the readers and stored closes from the database, and writes nothing.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The cutover does not take `polygon_session`, which the design requires of cutover scripts

Slice D1 (lines 223 to 225) says the cutover scripts go through `polygon_session`. Step 6 runs the index step, which calls Polygon, and the dry run reads the sources. Nothing in lines 170 to 179 takes the lock. File 1 Task 12 says "Take the Polygon lock" in its Step 1 (`...-1.md:239`). Without the lock, the cutover can run alongside the daily pass.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The step 1 precondition "the stock cutover is not done" has no defined check

Step 1 refuses while "the stock cutover is not done" but names no signal. The other refusals name theirs: `read_history_weeks` returns a week, and `195-index-readers.md` exists. Name the check, for example migration 081 applied plus stock daily rows at `polygon`, so the refusal can be implemented and tested. Line 183 tests refusals, so it needs this too.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A rerun after a kill can overwrite the original backup, and `--undo` names no file

Step 3 writes `195-ended-indexes-{stamp}.csv` on every run. If the process is killed after step 5 and rerun, step 3 writes a second file that records the already-ended state (flag true, end date set) as the "old" state. The slice says a rerun keeps the first backup (slice line 526), and file 1 says "A rerun uses the first file" (`...-1.md:242`). Task 25 does neither, and `--undo` (line 179) does not say which file it reads. The state rows named `polygon` are shared with stocks, so `--undo` must select index rows by symbol or instrument type, not by name. Add the rerun rule, name the undo's file, and add a test: killed after step 5, rerun, then `--undo` restores the original flags, dates and state rows. Line 182 tests undo only after an undisturbed run.

Reviewer: haiku-xhigh, run 2

### [CONCERN] "Works in batches" names no batch size, and the client sends every symbol in one request

`TradedBarsClient.fetch` puts every symbol it receives into one `symbols` query parameter (lines 55 to 61). For about 12,000 stocks that is a URL of roughly 70 KB. Task 26 (line 193) names no batch size. Name a batch constant in `constants.py` and have the loop call `fetch` once per batch. The client also drops `_old` and unnamed symbols silently (line 55), so the report must count them itself (line 194).

Reviewer: haiku-xhigh, run 2

### [CONCERN] Blast radius of a broken Cboe file is stated two ways

Line 84 says a broken Cboe file is "an error for that index only". Line 130 and the slice's Test Cases (slice lines 688 to 689) say "that source fails ... nothing is stored from it". The slice's Reading section says "A source that fails stops only itself" (slice lines 357 to 358), and its table says a Cboe file that fails to parse yields "error, nothing stored from it" (slice line 362). Decide whether the failure stops one index or all of Cboe, then make Tasks 18 and 22 agree.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The Cboe reader must follow redirects, and no test covers it

`httpx.AsyncClient()` does not follow redirects by default, and the repo's bare `AsyncClient()` calls do not set it (`src/manta_trading/data/universe/eodhd_symbol_list_client.py:52`). The one redirect caller passes `follow_redirects=True` (`src/manta_trading/cli/commands/universes.py:143`). Line 78 says "with redirects followed" but no test checks it. Without the flag, every Cboe read gets a 3xx, is treated as refused, and all Cboe indexes stop. Require `follow_redirects=True`, and test a 301 that leads to the file with an `httpx.MockTransport`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 18: the reader's "ends before our newest bar" test needs a newest-session input, and volume is not stated

Classifying a file as "broken" because it ends before our newest bar requires the newest stored session as an input. The task does not say how the reader gets it. Design D5 says index volume is 0 (line 356). Task 17 states that for Polygon, but Tasks 18 and 19 do not.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 22: the index step needs the same re-read session list as file 1

"At each daily pass for the re-read sessions" depends on the session list file 1 Task 8 builds (`...-1.md:171`). The task does not say how the index step gets that list.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 22: the index exclusion point is not named, and the index-list fetch is in `rebuild.py`

Today `iter_active_instruments` and `pending_daily_symbols` (`daily.py:266`) have no type filter, so indexes are selected. The task says "no longer select", which needs a filter added, and does not name where. The index list is fetched in `fetch_v1_universe` at `src/manta_trading/data/universe/rebuild.py:137`, which design line 111 lists for stage 4 only. Task 22 should name both points.

Reviewer: haiku-xhigh, run 1

### [NOTE] Design D6's recalculation of re-read sessions has no test

D6 (design line 380) says the sessions the stock bars re-read are calculated again. Task 21's tests (lines 111–113) do not cover it, and Task 22 has no test that breadth changes after a stock bar is revised.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 23: `--sessions` is not defined, "only reads the database" is wrong, and a yield threshold has no constant

Task 28 runs `mt data indexes check --sessions 10` (line 220), which this task never defines. Line 143 says the command "only reads the database", but it fetches candidates from Polygon, Cboe and the Treasury. The yield threshold (0.02 points) has no constant name; `INDEX_CLOSE_AGREES` is one name for two values.

Reviewer: haiku-xhigh, run 1

### [NOTE] Pinned counts and constructors change in Tasks 15 and 24, and the convention covers them

`test_has_four_members` asserts `len(ProviderType) == 4`. Adding three members breaks it. `SymbolDetail` is built without the new field at `test/unit/api_server/test_symbols.py:72-81`. Both are covered by the file 1 rule on mechanical updates (`...-1.md:58` and `:60`). Neither task names them.

Reviewer: haiku-xhigh, run 1

### [NOTE] Load test NFR is checked once, and CI does not run it

CI runs only `test/unit`. `test_167_data_status_nfr.py` is run once in Task 25 (line 185). The NFR is not gated after the cutover. State that in the task, since CI has no database.

Reviewer: haiku-xhigh, run 1

### [NOTE] Checkbox format and unnamed wiring points

Line 148 (a note) and the "Success criteria" labels at lines 149 and 221 have no checkbox. Task 24 does not name `cli/commands/health.py` (design line 103). Task 23 does not say how the command is registered under `data`. Task 15 says "accept them in `calendar_reconcile.py`" without naming the list, `_PROVIDERS` at `src/manta_trading/data/gaps/calendar_reconcile.py:59`.

Reviewer: haiku-xhigh, run 1

### [PASS] Stage 2 and stage 3 test cases are covered

Design test-case lines 682, 688–690, 694, 696–698 each have a matching test in Tasks 20, 22, 24, 25, 27 or 28. The other test cases belong to stage 1 or stage 4 and are in other files.

Reviewer: haiku-xhigh, run 1

### [PASS] References to file 1 and to existing code resolve

Migration 080 is the last on `main`, so 081 (file 1) and 082 (this file) follow in order. `update_data_gaps` already has `force_reset_terminal` (`src/manta_trading/data/gaps/update_data_gaps.py:56`). `read_history_weeks` exists (`src/manta_trading/data/acquisition/alpaca_minutes/plan.py:106`). `TradedBarsClient` uses `adjustment: raw` (`src/manta_trading/data/adjustment/traded_bars.py:29`), which matches design line 292. `counts_attempt` and the file 1 modules are file 1's work and are not on `main`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Some stated rules have no test

Line 123 ("a session its source has not reached yet gets no gap row"), the Cboe refusal path (slice line 362: three tries, then skipped), and the re-calculation of breadth for re-read sessions (line 32, Decided) have no test. Add one case each to Tasks 21 and 22.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 22 places the `pull 1d` refusal in stage 2; the slice's operator table places it in stage 4

Line 128 puts the refusal in stage 2. The slice's operator table lists `pull 1d` under stage 4 (slice line 128), while its daemon row says the per-symbol mode serves `pull 1d` and indexes "until stage 2" (slice line 98). Today `data_pull` (`data.py:2532`) has no index check. Keep the stage-2 placement and correct the slice table to match.

Reviewer: haiku-xhigh, run 2

### [NOTE] The Context Summary omits D7, and Tasks 17, 19 and 20 name no decision

Line 23 lists D5, D6 and D12. Task 15 implements the D7 breadth-row table and the stage-2 insert (slice lines 434 to 435). File 1 asks each task to name the decision it implements (`...-1.md:22`). Add D7 to line 23 and name the decisions in Tasks 17, 19 and 20.

Reviewer: haiku-xhigh, run 2

### [NOTE] Readers have no module, and "Extend the README" names no file

The slice puts the Polygon, Cboe and Treasury readers in `data/acquisition/index_bars/` (slice line 88). Tasks 17 to 19 name no module; line 70 names `api/polygon.py`, which is the client. The README on line 43 is not named. File 1 creates the fixtures README in `test/fixtures/polygon/` (`...-1.md:76`). Name the modules and the README path.

Reviewer: haiku-xhigh, run 2

### [NOTE] The NFR load test is gated by the release skill, not CI

`test/load/test_167_data_status_nfr.py` exists, and Task 25 (line 185) runs it once. CI runs only `pytest test/unit -m "not database"` (line 21), and the file's comment says the `/release` skill runs database tests locally. The release skill is therefore the gate for this NFR. Task 25's single run is consistent with that, but the task should name the gate.

Reviewer: haiku-xhigh, run 2

### [NOTE] The hole report reads every stored stock bar without the backfill refusal

The slice says heavy database work waits until `read_history_weeks` returns no week (slice lines 57 to 59). Task 27 has that refusal (line 204). Task 26's report reads every stored stock bar since 2016 and has none. The report is read-only, so this is a note. Add the same refusal, or state why the report may run during the reload.

Reviewer: haiku-xhigh, run 2

### [NOTE] `SymbolDetail` is built by position, and the task names neither the model nor the column position

`get_symbol` reads `row[0]` through `row[6]` by position (lines 176 to 185), and `_INSTRUMENT_SQL` selects seven columns (lines 65 to 70). `close_only_from` has to be appended as column 8 and added to the response model. Line 159 names neither. Name the model, and say to append the column. Docs example blocks are executed by `test/integration/test_api_docs_examples.py`, so any example added to `reference.md` or `agents.md` must pass it.

Reviewer: haiku-xhigh, run 2

### [NOTE] Step 5 says "the flag"; name the column

The API's `active` is `NOT delisted_at_eodhd` (`src/manta_trading/api_server/routes/symbols.py:67`), and `iter_active_instruments` tests both `delisted_at_eodhd` and `delisted_date` (`symbols.py:75-76`). Name both columns, and have step 5 set both.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 24's list of ending indexes has no source before the cutover

Line 157 sends "the list of indexes that end" before Task 25 writes the CSV in step 3. The list can be taken from the dry run: the instruments with no source in `sources.yaml`. Name that source.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 24 bundles four deliverables

It covers outreach to two other projects, an API field across three doc files, a health row and tests. Put the outreach and its notes file first, so the code can be committed while replies are awaited.

Reviewer: haiku-xhigh, run 2

### [NOTE] Cutover helpers exist and are not named

`scripts/cutover_common.py` exists, and file 1 Task 12 reuses its helpers (`...-1.md:238`). Task 25 names none of them and would duplicate them. Name them.

Reviewer: haiku-xhigh, run 2

### [PASS] Each test task follows its implementation task

Tasks 16 to 27 each carry a "Test it" list immediately after the implementation. Tasks 14 and 28 have none, because they are fixtures and docs.

Reviewer: haiku-xhigh, run 2

### [PASS] Sequencing holds: no cycles, readers before the step, the notes file before the cutover

The order is 15, 16, 17 to 21, 22, 23, 24, 25, 26, 27, 28. Task 16 uses the provider names from Task 15 (line 49). Task 24 needs the step from Task 22. Task 25 step 1 refuses without the notes file from Task 24 (line 171).

Reviewer: haiku-xhigh, run 2

### [PASS] Existing-code claims that were checked hold

`read_history_weeks` exists (`plan.py:106`), and `TradedBarsClient` exists and uses raw adjustment (`traded_bars.py:29`, `:65`). `pyyaml>=6.0` is a dependency (`pyproject.toml:21`). The hatchling wheel covers the whole package (`pyproject.toml:54-55`), so `sources.yaml` ships with no extra configuration. `scripts/dump_openapi.py` and `test/load/test_167_data_status_nfr.py` exist, and the `indexes` health name and the `indexes` command name are free.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 32608 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 169
- Tokens — prompt / cached / cache write / completion / reasoning: 7433609 / 7015209 / 418290 / 329211 / not computed
- Duration: 1340.2 s
- Cost: $1.26
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
