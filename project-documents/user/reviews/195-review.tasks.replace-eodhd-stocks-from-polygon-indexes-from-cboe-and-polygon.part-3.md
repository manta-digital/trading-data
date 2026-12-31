---
docType: review
layer: project
reviewType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
projectRules: [general.md]
project: trading-data
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 8a6f7f6b4f33cff37ea0d6fa43caba0725e60aaa
reviewedBlob: 9324432aac4e15ac0590e8c242cd5116388704ad
reviewedBlobCurrent: true
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md"
    chars: 11900
    sha256: 8761612c21e5586b3566964d146855754c7e7279e928d994f21f69a743a1b2c1
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 51685
    sha256: ae1410f0fbc6a944968c9dcf3e1320c025b9d57b83f7b018de730111bc23a387
    whole: true
filesRead:
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/data/universe/move_history.py"
  - "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "src/manta_trading/data/base/instrument_registry.py"
  - "src/manta_trading/data/universe/symbol_list_diff.py"
  - "src/manta_trading/data/universe/eodhd_classification.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/cli/commands/symbol_list.py"
  - "test/unit/test_schema_migrations.py"
  - "src/manta_trading/data/universe/symbol_list_update.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
searches:
  - "grep with_exchange|EODHD_INDEX_EXCHANGE|EODHD_US_EXCHANGE in /home/manta/source/repos/manta/trading-data"
  - "grep eodhd_symbol_list_client|reused_tickers|populate_delisted_dates|fetch_v1_universe|filter_v1_universe in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/market/schema/migrations/08* in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/user/tasks/195-* in /home/manta/source/repos/manta/trading-data"
  - "list_files scripts/cut_195_fixtures* in /home/manta/source/repos/manta/trading-data"
  - "grep eodhd_symbol_list_client|reused_tickers|populate_delisted_dates|fetch_v1_universe|filter_v1_universe in /home/manta/source/repos/manta/trading-data"
  - "list_files **/migrations/*.py in /home/manta/source/repos/manta/trading-data/src"
  - "list_files **/cut_195* in /home/manta/source/repos/manta/trading-data"
  - "grep existing test|Existing test|mechanical|in place of in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep 08[1-9]|figi|close_only_from|daily_session_reads|POLYGON|cik in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "list_files src/manta_trading/{api/polygon.py,data/polygon_session.py,data/adjustment/split_store.py,data/universe/polygon_symbols.py,data/universe/ticker_changes.py,data/base/exchange_codes.py,data/quality/polygon_daily.py,data/universe/instrument_registry.py} in /home/manta/source/repos/manta/trading-data"
  - "list_files **/test_eodhd_ticker.py in /home/manta/source/repos/manta/trading-data/test"
  - "grep 083|082|figi|daily_session_reads|close_only_from in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep 083|082|figi|cik|migration in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md"
  - "list_files */src/manta_trading/api/polygon.py in /home/manta/source/repos/manta"
  - "list_files */src/manta_trading/data/polygon_session.py in /home/manta/source/repos/manta"
  - "list_files /data/provider-compare/**/* in ."
  - "grep 082 in /home/manta/source/repos/manta/trading-data/test"
  - "grep with_exchange|def test_|^from|^import in /home/manta/source/repos/manta/trading-data/test/unit/data/test_eodhd_ticker.py"
  - "grep class MoveKind|class TickerMove|twin_row|def project_moves|def _move_instrument|delisted|daily|split|cutoff|RENAME|SPLIT|canonical_id|def |^from|^import in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/move_history.py"
  - "grep eodhd|EODHD|Eodhd|PROVIDER_UNAVAILABLE|SYMBOL_LIST_MAX_DELIST_FRACTION|def run_instruments_update|def symbol_list_hook|api_key|API_KEY|dry_run|dry-run in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep MT_EODHD|EODHD|eodhd|polygon|POLYGON|def _validate_credentials|def instruments_update|def instruments_populate in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep eodhd|EODHD|Eodhd|def build_upsert_rows|def fetch_v1_universe|only.finnhub|\"Code\"|\"Name\"|\"Type\"|\"Exchange\"|\"Currency\"|delisted_at_eodhd|^from|^import in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/rebuild.py"
  - "grep _COMPARED|def twin_base|def _classify|def _mark|untouched|left_alone|def diff_symbol_list|eodhd_exchange in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/symbol_list_diff.py"
  - "grep def project_moves|def _make_moves|redact_token|_validate_credentials\\(|def _guard|SYMBOL_LIST_MAX|max_delist in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep EodhdType|^def test_|^class Test|filter_v1_universe in /home/manta/source/repos/manta/trading-data/test/unit/universe/test_eodhd_classification.py"
  - "list_files test/integration/{symbol_list_support,rollup_move_support}.py in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/data/base/instrument_registry.py in /home/manta/source/repos/manta/trading-data"
  - "grep delisted list|TickerMove\\(|twin_row|MoveKind\\.|cutoff_day= in /home/manta/source/repos/manta/trading-data/test"
  - "grep refreshed|_COMPARED|name.*refresh|eodhd_type.*refresh|def test_.*(refresh|name|exchange) in /home/manta/source/repos/manta/trading-data/test"
  - "grep polygon|POLYGON in /home/manta/source/repos/manta/trading-data/src/manta_trading/config/__init__.py"
  - "grep delisted list|not in EODHD|TickerMove\\(|twin_row|MoveKind\\.|def test_.*(twin|guard|rename|split|delisted) in /home/manta/source/repos/manta/trading-data/test"
  - "grep test_type_and_exchange|name.*Apple \\(old name\\)|def test_company_renamed|eodhd_exchange|refreshed in /home/manta/source/repos/manta/trading-data/test/unit/universe/test_symbol_list_diff.py"
  - "grep def test_|Polygon|polygon|reused|X_old|_old in /home/manta/source/repos/manta/trading-data/test/integration/data/test_symbol_list_run.py"
  - "grep _validate_credentials|rebuild\\.py|eodhd_sync|symbol_list|redact_token|test_runner_symbol_list|test_eodhd_ticker|exchange_codes|Task 13|provider-compare|merged-tickers in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep def |INSERT INTO|ON CONFLICT|UPDATE instruments in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/instrument_registry.py"
  - "grep 081|083|MIGRATIONS|migration_count|pinned in /home/manta/source/repos/manta/trading-data/test"
  - "grep ### Task 13|^## Tasks|^### Task 1[0-4] in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep cut_195_fixtures|README|fixtures in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep index_symbols|kalshi|082|MIGRATION|def |register|import in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/__init__.py"
  - "grep len\\(|== 8[0-9]|== 9[0-9]|8[0-9]\\b|migration.*count|count.*migration in /home/manta/source/repos/manta/trading-data/test/unit/test_schema_migrations.py"
  - "grep \"(07[89]|08[0-9])[_a-z]*\"|id=\\\"0[78]|migration_id|MigrationSpec\\(|Migration\\(\\s*$ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep symbol_list_daily|symbol_list_hook|run_instruments_update|symbol_list_update\\.|EodhdSymbolListClient|eodhd_symbol_list in /home/manta/source/repos/manta/trading-data/test"
  - "grep run_for_daily_pass|symbol_list_hook|run_instruments_update|polygon_session in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def parse_detail|^from manta_trading.data.universe.reused_tickers|^    [A-Z][A-Za-z]+,$ in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/symbol_list_report.py"
  - "grep parse_detail in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files src/manta_trading/**/migrations/*.py in ."
  - "list_files src/manta_trading/{api/polygon.py,data/polygon_session.py,data/adjustment/split_store.py,data/universe/*.py,data/base/*.py,data/eodhd_ticker.py,data/quality/polygon_daily.py} in ."
  - "list_files scripts/cut_195*.py in ."
  - "grep with_exchange|EODHD_INDEX_EXCHANGE|EODHD_US_EXCHANGE in ."
  - "grep class TickerMove|class MoveKind|twin_row|TICKER_CHANGE|def project_moves|def _move_instrument in ."
  - "list_files /home/manta/source/repos/manta/*/src/manta_trading/api/polygon.py in ."
  - "grep \\b08[0-9]_|migration 08[0-9]|\"08[0-9]\"|0[0-9][0-9]_[a-z_]+\\.sql in src/manta_trading"
  - "grep fetch_v1_universe|filter_v1_universe|symbol_list_hook|run_instruments_update|populate.delisted|populate_delisted|eodhd_symbol_list_client|reused_tickers in src"
  - "list_files test/**/{symbol_list_support.py,rollup_move_support.py,conftest.py} in ."
  - "grep \"\\d{3}_[a-z0-9_]+\" in src/manta_trading/market/schema/migrations"
  - "list_files .git/worktrees/* in ."
  - "list_files **/split_store.py in ."
  - "grep ^from|^import|^    [A-Za-z_]+,$|^\\) in src/manta_trading/data/universe/symbol_list_outcome.py"
  - "grep numbering|NNN|next free|next number|highest in src/manta_trading/market/schema/migrations/README.md"
  - "grep from manta_trading.data.universe.reused_tickers import|^\\s+[A-Z][A-Za-z]+,$ in src/manta_trading/data/universe/symbol_list_report.py"
  - "grep TickerMove\\(|has cutoff_day|pytest\\.raises.*(cutoff|TickerMove)|cutoff_day.*raises in test"
  - "grep from_polygon_symbol|class PolygonDays|class DailyBar|POLYGON_LOCK_KEY|def polygon_session|PROVIDER_UNAVAILABLE in src"
  - "grep populate-delisted-dates|populate_delisted_dates|populate-delisted|instruments update in ."
  - "grep eodhd_symbol_list_client|reused_tickers|populate_delisted_dates|fetch_v1_universe|filter_v1_universe|populate-delisted-dates in test"
  - "grep eodhd_symbol_list_client|reused_tickers|populate_delisted_dates|fetch_v1_universe|filter_v1_universe|populate-delisted-dates|instruments update in scripts"
  - "grep def _validate_credentials|populate-delisted|instruments update|eodhd_api_key in src/manta_trading/cli/commands/data.py"
  - "grep populate-delisted|instruments update in README.md"
  - "grep polygon in src/manta_trading/config/__init__.py"
  - "grep ^def |INSERT INTO instruments|ON CONFLICT|canonical_id|columns|^    [a-z_]+,$ in src/manta_trading/data/base/instrument_registry.py"
  - "list_files test/**/{test_eodhd_ticker.py,test_symbol_list_update.py,test_symbol_list_hook.py,test_symbol_list_cli.py,test_symbol_list_outcomes.py,test_symbol_list_run.py,test_symbol_list_diff.py,test_symbol_list_report.py,test_universe_upsert_rows.py,test_data_instruments_update.py,test_eodhd_symbol_list_clien\u2026 in ."
  - "grep 080_session_accuracy|migration_ids|len\\(MINUTE|len\\(.*MIGRATION|\"08[0-9]_ in test"
  - "grep UPDATE instruments|refresh in src/manta_trading/data"
  - "list_files project-documents/user/tasks/195-*.md in ."
  - "grep UPDATE instruments|refreshed|def _refresh|INSERT INTO instruments in src/manta_trading/data/universe"
  - "grep [Ee]xisting tests|existing test|conventions|mechanical|rule for in project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep delisted|provider\\s*=|acquisition_state in src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep 140-arch|populate-delisted|daily symbol list|symbol list in project-documents/user/architecture/140-arch.data-quality-operations.md"
  - "grep ### Task 13|cut_195_fixtures|08[0-9]_[a-z_]+|[Mm]igration 08[0-9]|\\*\\*Commit\\*\\* in project-documents/user/tasks"
  - "grep ### Task 13|cut_195_fixtures|08[0-9]_[a-z_]+|[Mm]igration 08[0-9]|migration 08|polygon_session in project-documents/user/tasks"
  - "grep README in project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep figi|\\bcik\\b|def parse_detail|def apply_symbol_list_changes in src"
  - "grep MoveKind\\.|kind is|kind ==|\\.kind\\b in src"
  - "grep exchange|^def test_|^from|^import in test/unit/data/test_eodhd_ticker.py"
  - "grep merged-tickers|rebuild\\.py|_validate_credentials|140-arch|README|populate-delisted|filter_v1_universe|fetch_v1_universe|eodhd_classification|symbol_list\\.py|data\\.py in project-documents/user/tasks"
  - "grep ^### Task|rebuild|eodhd_classification|filter_v1|fetch_v1 in project-documents/user/tasks"
  - "grep EodhdType|^def test_|^class |^from|^    [A-Za-z_]+,$ in test/unit/universe/test_eodhd_classification.py"
turns: 111
promptTokens: 5843186
cachedTokens: 5409740
cacheWriteTokens: 433362
completionTokens: 296639
durationSeconds: 1193.5
costUsd: 1.109148
runId: run-20261231-p5-1518ed2a
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "Task 34 cannot store FIGI, CIK or the Polygon end date through the write path it names"
    location: "src/manta_trading/data/base/instrument_registry.py:36-68"
  - id: F002
    severity: concern
    category: sequencing
    summary: "Task 31 consumes Polygon rows that Task 32 defines later, and Task 32 omits FIGI and CIK"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:59"
  - id: F003
    severity: concern
    category: correctness
    summary: "The first-run read mode is not specified"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:110"
  - id: F004
    severity: concern
    category: correctness
    summary: "Stored rows of types we do not add must stay active, and the plan leaves this to the production dry run"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:80"
  - id: F005
    severity: concern
    category: existing-code
    summary: "The `with_exchange` case that Task 30 says to move does not exist"
    location: "test/unit/data/test_eodhd_ticker.py:19"
  - id: F006
    severity: concern
    category: correctness
    summary: "The merge leaves gap rows stale, because the task omits `data_gaps` and the rollups"
    location: "src/manta_trading/data/universe/move_history.py:94"
  - id: F007
    severity: concern
    category: correctness
    summary: "`mt data instruments update` would send the EODHD key to Polygon at the end of this file"
    location: "src/manta_trading/cli/commands/data.py:604"
  - id: F008
    severity: concern
    category: scope
    summary: "Task 34 names deleted functions, not their files, and leaves two files unassigned"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:116"
  - id: F009
    severity: concern
    category: size
    summary: "Task 34 bundles too much for one task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:107"
  - id: F010
    severity: concern
    category: commits
    summary: "Commit markers sit after every task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:46"
  - id: F011
    severity: concern
    category: correctness
    summary: "A reused ticker whose old holder ended over half a year earlier is undecided on every nightly run"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:396"
  - id: F012
    severity: concern
    category: correctness
    summary: "The diff still refreshes names, types and exchange words of stored rows, which D7 forbids"
    location: "src/manta_trading/data/universe/symbol_list_diff.py:23"
  - id: F013
    severity: concern
    category: correctness
    summary: "Deleting `filter_v1_universe` drops the OTC exclusion silently, and no task decides whether Polygon's list keeps it"
    location: "src/manta_trading/data/universe/eodhd_classification.py:26"
  - id: F014
    severity: concern
    category: correctness
    summary: "Task 33 leaves TICKER_CHANGE in the split branch of `project_moves`"
    location: "src/manta_trading/data/universe/symbol_list_diff.py:181"
  - id: F015
    severity: concern
    category: correctness
    summary: "Task 34 marks missing stocks delisted \"with their end date\"; the design stores the session before it"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:112"
  - id: F016
    severity: concern
    category: missing-contract
    summary: "Task 31's inputs and outputs cannot produce the RENAME/SPLIT choice, the cutoff calendar, or the old company's name"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:59"
  - id: F017
    severity: concern
    category: convention
    summary: "Task 33 copies splits into the kept symbol without going through `split_store`"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:95"
  - id: F018
    severity: concern
    category: reference
    summary: "Task 35's \"Run the checks of Task 13\" points at file 1's stage-1 close and says nothing about this file"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:136"
  - id: F019
    severity: note
    category: correctness
    summary: "Task 33 leaves `project_moves` unlocated, and it breaks on a ticker change with no twin"
    location: "src/manta_trading/data/universe/symbol_list_diff.py:166"
  - id: F020
    severity: note
    category: docs
    summary: "Some decisions the task says are in the design are not"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:407"
  - id: F021
    severity: note
    category: migrations
    summary: "Migration numbering and the pinned count"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:51"
  - id: F022
    severity: note
    category: verification
    summary: "Task 35 leans on Task 13's checks, and its runbook and fix loop are unspecified"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:135"
  - id: F023
    severity: note
    category: clarity
    summary: "Task 29 and Task 32 are vague about inputs, outputs and the reader's name"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:42"
  - id: F024
    severity: note
    category: deletion
    summary: "`symbol_list_update.py` still imports the EODHD sync module, which the design says is gone after stage 4"
    location: "src/manta_trading/data/universe/symbol_list_update.py:26"
  - id: F025
    severity: note
    category: integration
    summary: "The symbol-list health row reads the report's counts line"
    location: "src/manta_trading/cli/commands/health_symbol_list.py:73"
  - id: F026
    severity: note
    category: verification
    summary: "Files 1 and 2 are on the slice branch, which I could not read"
    location: "unverified"
  - id: F027
    severity: pass
    category: coverage
    summary: "The design's test cases for this file each have a test"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:97"
  - id: F028
    severity: note
    category: test-clarity
    summary: "Task 34's \"the pass that follows treats it as a new stock\" has no observable result in this file"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:123"
  - id: F029
    severity: note
    category: clarity
    summary: "Task 29's fixture items are unclear and have no done check"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:42"
  - id: F030
    severity: note
    category: test-clarity
    summary: "Task 31's swap test has no expected outcome"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:69"
  - id: F031
    severity: note
    category: docs
    summary: "README still documents `populate-delisted-dates`, which Task 34 removes"
    location: "README.md:255"
  - id: F032
    severity: pass
    category: test-coverage
    summary: "Every design test case for this file has a task"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:710"
  - id: F033
    severity: pass
    category: consistency
    summary: "The \"Decided during the breakdown\" bullets match D7"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:396"
  - id: F034
    severity: pass
    category: convention
    summary: "Migration numbering and the migration pins are handled"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:58"
---

# Review: tasks — slice 195

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 22 findings | $0.5481 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 22 findings | $0.5579 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 28 → 18 findings | $0.0031 |

## Findings

### [FAIL] Task 34 cannot store FIGI, CIK or the Polygon end date through the write path it names

Task 34 requires missing rows "marked delisted with their end date, IDs stored" (task line 112), and its first-run test expects "IDs stored" (line 118). The write path does not carry either:
- `_MARK_DELISTED_SQL` (lines 36-40) sets only `delisted_at_eodhd`. `delisted_date` is written only for rows in neither list, from the last bar (lines 41-53). Polygon's end date has no writer. The one writer that sets dates from a list, `populate_delisted_dates` (`cli/commands/data.py:781-824`), is deleted by line 116.
- `_REFRESH_SQL` (lines 59-68) writes only name, type and exchange. Its input is the `refreshed` list, built from `_COMPARED` (`symbol_list_diff.py:23`, lines 139-141). A row whose only change is FIGI or CIK never reaches the write. Task 30 line 52 says "on refresh", but no task names the change to the refresh input or the SQL.

Name the end-date write (cutoff = last session before the end date, task line 30), add FIGI and CIK to the change detection or to a separate ID update, and list `instrument_registry.py` in Task 34.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "FIGI and CIK have no route from Polygon's rows into the insert or the refresh" (src/manta_trading/data/base/instrument_registry.py:22)

Task 30 says to write both columns "on insert and on refresh" (line 52). Task 32 says the Polygon rows carry "the keys `build_upsert_rows` reads" (line 79). `build_upsert_rows` outputs no `figi` or `cik` (`rebuild.py:186-199`). The insert SQL names only the existing keys (`instrument_registry.py:22-32`). `_REFRESH_SQL` (lines 59-68) updates name, type and exchange only, and its `IS DISTINCT FROM` guard skips a row whose FIGI changed but whose name did not. The first run ("IDs stored", line 118) and new listings both depend on this path. Task 32's tests (lines 84-85) do not check FIGI or CIK. Fix: name the change to `build_upsert_rows` and to `apply_symbol_list_changes` (line 391), put `figi` and `cik` in the refresh predicate or in a separate IDs write, and add a Task 32 test that they come through.

### [CONCERN] Task 31 consumes Polygon rows that Task 32 defines later, and Task 32 omits FIGI and CIK

Task 31 (lines 59-72) decides from "Polygon's active and ended rows", which carry FIGI and CIK, and tests on "rows built from them". Task 32 (line 79) creates those rows afterwards, "with the keys `build_upsert_rows` reads". `build_upsert_rows` (`data/universe/rebuild.py:152-197`) reads `Code`, `Name`, `Type`, `Exchange`, `Currency` and `delisted_at_eodhd`, not FIGI or CIK. So nothing says where FIGI and CIK sit in a Polygon row.

Line 81 also puts the "refusal types" in `polygon_symbols.py`. The design (line 110) puts them in `ticker_changes.py`. Today they are `PendingTicker`, `RefusalReason` and `RefusedTicker` in `reused_tickers.py` (`symbol_list_report.py:16-19`).

Swap Tasks 31 and 32, or define the row contract in Task 31. Add FIGI and CIK to Task 32's keys, and place the refusal types where the design says.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 32 names the wrong source for the refusal types, and no task defines them" (src/manta_trading/data/universe/symbol_list_report.py:16)

Task 32 says `symbol_list_outcome.py` and `symbol_list_report.py` name provider errors and refusal types "today from the EODHD modules" (line 81). `symbol_list_report.py:16-20` imports `PendingTicker`, `RefusalReason` and `RefusedTicker` from `reused_tickers`, and `symbol_list_outcome.py:19` imports `PendingTicker` from there too. Only `EodhdAccessError` and `EodhdSchemaError` come from the EODHD client. The design says these types come from `polygon_symbols.py` and `ticker_changes.py` (slice design line 110). Task 31 names no output type (line 59), so nothing defines the replacements. Fix: have Task 31 name the undecided and refused output types and where they live, and correct Task 32's claim.

### [CONCERN] The first-run read mode is not specified

Design line 398 says the first run reads the whole ended list and later nights read one page. Task 34 line 110 says only "Read the lists". Rows without a FIGI remain after a killed first run, so the next run must read the whole list again. Line 120 requires a killed run to end as an undisturbed one. Say how the mode is chosen (for example, read whole while any active row lacks a FIGI) and add a test.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 32's `fetch_ended` reads every page, so each night reads the whole ended list" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:78)

Task 32 says the reader "follows the page links and returns all pages or raises" (line 78), and `fetch_ended` returns the whole list (line 79). The Context Summary (line 29) and D7 (slice design lines 396-398) say a night reads the active list and one page of the ended list, and only the first run reads it whole. Task 34 never says which mode a night uses. A whole-list read every night breaks the "about 45 Polygon calls" budget (slice design lines 192-193) at 5 calls a minute. The reader is also named for `/v3/reference/tickers`, while file 4 uses it for splits and dividends (lines 47-52 of file 4), so the endpoint needs to be a parameter. Fix: give `fetch_ended` a page limit for the nightly run, keep all-pages for the first run, and add a Task 34 test that a night reads one ended page.

### [CONCERN] Stored rows of types we do not add must stay active, and the plan leaves this to the production dry run

Task 32 line 80 says "Only the nine types are added" but not whether the reader drops other types. Today `filter_v1_universe` drops them before the diff (`eodhd_classification.py:44`, `66-67`), and `diff_symbol_list` marks every stored row missing from the list as delisted (`symbol_list_diff.py:86-89`). If the Polygon reader filters the same way, preferred shares and funds are marked delisted. Task 35 line 134 finds this in the production dry run and says to "correct the rule". D7 (design lines 424-425) already states the rule, and no Task 34 test (lines 117-123) pins it.

Say the reader returns all types and only the add step filters, and add a Task 34 test.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 35 defers a presence-check fix to the production dry run, with no test" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:134)

Task 35 says that rows wrongly marked delisted (a stored row whose Polygon type is not added) need the rule corrected, "so that a stored row stays whatever its type" (line 134). The cause is in Task 32, which keeps "only the nine types" (line 80), so Polygon's presence check never sees the other types and a stored row of another type looks missing. D7 says "a row we have stays whatever its type" (slice design lines 424-426). Neither Task 32 nor Task 34 has a test for it (lines 83-85, 118-123). Changing code in the production check also leaves no test. Fix: have Task 32 check presence against all Polygon types, add a Task 32 or 34 test with a stored row under a type not added, and make Task 35 only verify.

### [CONCERN] The `with_exchange` case that Task 30 says to move does not exist

`test_eodhd_ticker.py` has one test, `test_ticker` (line 19), and imports only `eodhd_ticker` (line 7). No test under `test/` calls `with_exchange`. Task 30 line 53 ("the case of `with_exchange` moves from `test_eodhd_ticker.py`") assumes a case that is not there. Say the test is new.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 30's "the case of `with_exchange` moves from `test_eodhd_ticker.py`" names a test that does not exist" (test/unit/data/test_eodhd_ticker.py:7)

`test_eodhd_ticker.py` tests `eodhd_ticker()` only (lines 7-19). It has no `with_exchange`, `EODHD_INDEX_EXCHANGE` or `EODHD_US_EXCHANGE` case. Task 30 (line 53) and the design's test table (slice design line 610) both say one moves. Fix: say "add a `with_exchange` test to the new module's tests" and drop the word "moves".

### [CONCERN] The merge leaves gap rows stale, because the task omits `data_gaps` and the rollups

Task 33 line 95 lists what the merge copies: daily and minute bars, splits, dividends and list memberships. It does not mention `data_gaps` or the rollup views. `move_history` already moves `data_gaps` (lines 94-98) and rollups (`_move_rollups`, lines 224-236). After a merge, the kept symbol keeps PROVIDER_HOLE gap rows for days it now has, and the old symbol keeps its gap rows. Gap rows describe the remaining work for later passes (design line 186), so this can cause repeat fetches or false holes. Name `data_gaps` and the rollups in the merge, with a test.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 33's merge leaves the old symbol's state and gap rows behind" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:95)

The merge (line 95) moves bars, splits, dividends and list memberships, deletes the old symbol's copies, and marks its row delisted. It does not touch the old symbol's `acquisition_state` rows or its `data_gaps` rows. `move_history` covers both for renames (`_SPLIT_PREDICATES` lists `data_gaps`, and `_move_tables` loops over `acquisition_state`, `move_history.py:204-213`). The design says each symbol has exactly one `daily` state row and that the daily pass selects its stocks by provider name (slice design lines 198-203). So a merged-away symbol can keep a `daily` row, and no command in the plan ends it. I did not trace which list the pass reads, so check that before fixing. Fix: have the merge delete the old symbol's state and gap rows in the same transaction, and add a test that none remain.

### [CONCERN] `mt data instruments update` would send the EODHD key to Polygon at the end of this file

`instruments_update` takes its key from `_validate_credentials` (`data.py:370-379`, which checks `settings.eodhd_api_key`). Task 34 line 115 says `run_instruments_update` uses "the Polygon client and key", but no step changes this caller. The change is in file 4 (tasks-4 line 91), so file 3 ends with Polygon receiving EODHD's key. Line 24 of this file says it "ends in a working state all the same". Change the caller in Task 34 to read `settings.polygon_api_key` (`config/__init__.py:165`), or drop the working-state claim.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 35 runs the dry run before the command uses Polygon's key" (src/manta_trading/cli/commands/data.py:604)

`instruments_update` gets its key from `_validate_credentials`, which returns `settings.eodhd_api_key` (`data.py:370-379`). Task 34 says the callers use the Polygon client and key (line 115) but does not name this command. The change to `_validate_credentials` is in file 4, Task 40 (file 4 line 91), which comes after this file. So Task 35's `mt data instruments update --dry-run` (line 132) would send the EODHD key to the Polygon client. Fix: name `instruments_update` and its key in Task 34's caller item, so the command works when Task 35 runs.

### [CONCERN] Task 34 names deleted functions, not their files, and leaves two files unassigned

Line 116 deletes `fetch_v1_universe` and `filter_v1_universe` but names no file. `fetch_v1_universe` is in `rebuild.py:133-149`, which also imports `EodhdSymbolListClient` (line 27) and `filter_v1_universe` (line 26). Its docstring (line 8) names the function, so the rg check in line 126 still matches. `filter_v1_universe` is in `eodhd_classification.py:44`, the module that keeps `EodhdType` (design lines 120-121). `test/unit/universe/test_eodhd_classification.py` has `TestEodhdType` (lines 17-24), which must stay, and `TestFilterV1Universe` (lines 27-93), which goes. Neither file is named in line 124. Name both and say which tests to remove.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 34 deletes `eodhd_symbol_list_client.py` but leaves `rebuild.py`, which imports it and defines `fetch_v1_universe`" (src/manta_trading/data/universe/rebuild.py:26)

`rebuild.py` imports `filter_v1_universe` (line 26) and `EodhdSymbolListClient` (lines 27-29), and defines `fetch_v1_universe` (lines 133-149). `move_history.py:33` imports `build_upsert_rows` from `rebuild`, so deleting the client module breaks the move path too. The design says rebuild's EODHD list reading goes and `build_upsert_rows` stays (slice design line 111). Task 34 (line 116) names `fetch_v1_universe` and `filter_v1_universe` for deletion but never lists `rebuild.py` as changed. `filter_v1_universe` lives in `eodhd_classification.py:44`, which must stay because it holds `EodhdType`. `test/unit/universe/test_eodhd_classification.py` has `TestEodhdType` (lines 17-24), which stays, and `TestFilterV1Universe` (line 27), which goes. "and their tests" (line 116) does not say to delete only the filter cases. The rg criterion (line 126) covers `fetch_v1_universe` but not `filter_v1_universe`. Fix: list `rebuild.py` in Task 34 (remove the client import and `fetch_v1_universe`, keep `build_upsert_rows` and the Finnhub path), name `eodhd_classification.py` for the filter deletion, say "the filter cases of test_eodhd_classification.py", and add `filter_v1_universe` to the rg criterion.

### [CONCERN] Task 34 bundles too much for one task

Task 34 covers the list reads and decision wiring, the guard, the report and outcome, three callers and a CLI key, the deletion of five modules with their tests, twelve test files and an rg check. It is effort 4. Split it into (a) decision wiring and the write path (findings above), (b) report, outcome, callers and key, and (c) deletions and test updates, last. Each then gets its own test list.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 34 is too large for one commit" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:107)

Task 34 has five change items, a report and outcome change, three caller changes, five deletions, about a dozen test files to update, and six test items, all at effort 4. It holds two separable pieces: the nightly decide-and-move path (lines 110-113, 118-123) and the report, callers, deletions and test migration (lines 114-117, 124). Split it into two commits, the first green on the path alone, so each can be checked by itself.

### [CONCERN] Commit markers sit after every task

There are seven markers, at lines 46, 55, 74, 87, 105, 128 and 138. Task 29's commit has no test and no consumer until Task 31. Suggested markers: after Task 30; after Tasks 31 and 32 (once reordered); after Task 33; after Task 34; and at the end of Task 35. Remove the rest.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Commit markers sit after every task" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:46)

All seven tasks end with a `**Commit**` marker (lines 46, 55, 74, 87, 105, 128, 138). Task 29 adds fixtures with no behaviour, and Tasks 31 and 32 add modules that nothing calls until Task 34. Suggest markers after Task 30 (migration and exchange move), Task 33 (moves), Task 34 (update) and Task 35 (docs), with Task 29 folded into 30 and Tasks 31 and 32 into 33.

### [CONCERN] A reused ticker whose old holder ended over half a year earlier is undecided on every nightly run

Design lines 396-398 say a nightly run reads one page of the ended list, which reaches back about half a year. Design line 404 and task line 71 need "ours is listed as ended" to decide a reuse. An old holder that ended earlier is not on that page, so the reuse stays undecided. If undecided tickers are left alone, as refused and pending ones are today (`symbol_list_diff.py:66-67`, `114-125`), the new listing never gets a row and the old row stays delisted. Task 34 line 123 ("a new listing gets one row") does not cover this.

Define "ours is ended" as "our row is not in the active list and is already delisted", or look the ticker up in the ended list when a reuse is seen. Add a test.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The diff still refreshes names, types and exchange words of stored rows, which D7 forbids

D7 (design lines 423-426) keeps stored types and names. Polygon adds "Common Stock" and similar words to names, and some 250 funds have another type stored. `_COMPARED` (line 23) and lines 139-141 refresh a stored row when name, type or exchange differ. Under Polygon's names, thousands of rows would be rewritten, so the test at task line 118 ("names and types unchanged") fails as written.

Task 34 names `test_symbol_list_diff.py` but not the assertions D7 reverses: `test_existing_row_with_a_foreign_canonical_id_is_refreshed_not_inserted` (line 150) and `test_type_and_exchange_changes_are_refreshed` (lines 153-160). The file-1 rule (tasks-1 line 60) requires reversed assertions to be noted under the task. Say which compare fields stay and note those two tests.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Deleting `filter_v1_universe` drops the OTC exclusion silently, and no task decides whether Polygon's list keeps it

The OTC tiers in `_EXCLUDED_EXCHANGES` (lines 31-41; the comment at lines 26-28 says they are about 25k of 58k rows) are applied in `filter_v1_universe` (lines 68-69). Task 34 line 116 deletes that function. Task 32 and the design say nothing about OTC. Either the Polygon path keeps the exclusion, with a test, or it drops it on purpose and says so, because that changes thousands of rows. As written, the choice is made by deletion.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 33 leaves TICKER_CHANGE in the split branch of `project_moves`

`project_moves` renames only for `MoveKind.RENAME` (lines 181-186). Any other kind goes to the split branch (lines 187-197), which adds a row for the new ticker and keeps the old one. A TICKER_CHANGE would show in the dry run as a new listing plus an old row to delist: the mixed-company result the plan exists to prevent. The RENAME branch also sets `delisted_at_eodhd = True` (line 184), which is wrong here, since the design says the row stays active. `move_history._move_instrument` has the same RENAME-only shape (`move_history.py:269-279`); its else branch raises unless the twin is in EODHD's delisted list (lines 281-283). Task 33 says only "Let `project_moves` know both" (line 96) and names no file. `symbol_list_report.py:112` counts only RENAME as renamed. Fix: say that TICKER_CHANGE renames the row in both places and keeps `delisted_at_eodhd` false; name `symbol_list_diff.py`; update the report count. The test at line 103 would catch this only if it runs the TICKER_CHANGE kind, so say so.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 34 marks missing stocks delisted "with their end date"; the design stores the session before it

The Context Summary (line 30) and D7 (slice design lines 408-410) say Polygon's end date is the first day with no trades, and the stored `delisted_date` is the last session before it (NXTC: end 2026-12-14, last trade 12-11). Line 112 says "marked delisted with their end date", which would store 12-14. The test at line 118 does not check the date. Fix: "with the last session before their end date", and add a test of the stored date, including a weekend case (Task 31 already has one at line 72).

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 31's inputs and outputs cannot produce the RENAME/SPLIT choice, the cutoff calendar, or the old company's name

Task 31 takes "our rows, Polygon's active and ended rows" and outputs "reused tickers with their cutoff" (line 59). The kind needs the stored bar dates of each ticker: RENAME when every stored day is up to the cutoff, SPLIT when the new company's bars are stored (Context Summary line 31; slice design lines 407-408). Those dates are not an input. The cutoff ("the last session before the end date", line 72) needs a trading calendar, which the task does not name (`data/base/trading_calendar.py` exists). The `X_old` or `X_old1` name (Context Summary line 32) is not an output, and no task says who picks it. Fix: list the stored-bar dates and the calendar function as inputs, add `kind` and the old company's name to the output, and add a unit case "no bar of the new company stored → RENAME, one stored → SPLIT". Task 33's integration test covers the choice only after the fact.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 33 copies splits into the kept symbol without going through `split_store`

The merge copies "splits" (line 95) with no writer named. The design says `split_store.py` is "the only writer of `splits`" (slice design line 87). File 1 (line 164) requires `rg "INSERT INTO splits|DELETE FROM splits|UPDATE splits" src` to find only `split_store.py` and the migrations. Line 95 says volumes follow the kept symbol's splits "through `split_store`", but not that the split rows are copied and deleted through it. Fix: say the copy and the delete of the old symbol's splits go through `split_store`, in the merge's transaction.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 35's "Run the checks of Task 13" points at file 1's stage-1 close and says nothing about this file

Task 13 is in file 1 (`195-tasks...-1.md:256-266`, "Close stage 1"). Its checks include the stage-1 walkthrough (`market-day`, `cutover_195_prices.py --dry-run`) and "Compare with Task 1", a baseline that exists only in file 1. A reader of this file cannot tell what to run for the symbol list. Fix: write the checks into Task 35: unit and integration tiers, format, lint and types, compared with a baseline recorded at the start of file 3.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 33 leaves `project_moves` unlocated, and it breaks on a ticker change with no twin

`project_moves` is in `symbol_list_diff.py`, not `move_history.py`. Its RENAME branch sets `delisted_at_eodhd = True` (line 184), and every other move assumes a `twin_row` (line 187). A TICKER_CHANGE has no twin, so `build_upsert_rows([None])` fails unless the branch changes. Also, `_move_instrument`'s RENAME SQL hard-codes `delisted_at_eodhd = TRUE` (`move_history.py:270-272`), which a TICKER_CHANGE must not do. Task 33 line 96 should name the file and both points.

Reviewer: haiku-xhigh, run 1

### [NOTE] Some decisions the task says are in the design are not

Line 27 says the design "is updated to match". Design lines 407-408 say RENAME applies "when nothing of the new company is stored". Task line 31 says "when every stored day is up to the cutoff". The two agree in effect but not in words. The undecided case of task line 71 appears in no table in the design (lines 400-405). Update the design or drop the claim.

Reviewer: haiku-xhigh, run 1

### [NOTE] Migration numbering and the pinned count

Projectstate line 11 says the minute track ends at 082. File 2 line 11 says 081. On `main` the minute track ends at `080_session_accuracy` (`src/manta_trading/market/schema/migrations/minute.py:3147`), and the count is pinned at 83 (`test/unit/test_schema_migrations.py:260`). Task 30's 083 depends on what files 1 and 2 put on the slice branch, which I could not read. Task 30 must also bump the pinned count, as the file-1 convention requires (tasks-1 line 58). The task does not list it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 35 leans on Task 13's checks, and its runbook and fix loop are unspecified

Line 136 runs "the checks of Task 13" (tasks-1 lines 256-262). Those are stage-1 checks: the bar dry run and the price dry run, not symbol-list checks. Line 135 says "the runbook" without a file; file 1 line 258 names `runbooks/100-production-operations.md`. Lines 133-134 say a wrong merge or reuse "is a bug in Task 31 and gets a test there", but do not say whether the dry run is repeated or where the fix is committed. Task 35 has no success criterion.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 29 and Task 32 are vague about inputs, outputs and the reader's name

Line 42, "a `CS` row that is a note", is unclear. Line 44, "Extend the README", does not name the file (tasks-1 line 76 puts one in `test/fixtures/polygon/`), and no output path is given. Line 78 ties the reader to `/v3/reference/tickers`, but file 4 uses it for splits and dividends (design line 68). Name the reader for what it does.

Reviewer: haiku-xhigh, run 1

### [NOTE] `symbol_list_update.py` still imports the EODHD sync module, which the design says is gone after stage 4

Line 26 imports `redact_token` from `api/eodhd_sync.py`. Design line 153 says that after stage 4 only `credit_report.py` and `eodhd_account.py` import it. Task 34 does not name this import. File 5 line 60 deletes the module, which would break this file. Task 34 should drop the import.

Reviewer: haiku-xhigh, run 1

### [NOTE] The symbol-list health row reads the report's counts line

`health_symbol_list.py` reads the counts through `parse_detail` (`symbol_list_report.py:165`) at lines 54 and 73. Task 34 line 114 changes the counts. The module is not named, and `parse_detail` must keep reading the new line.

Reviewer: haiku-xhigh, run 1

### [NOTE] Files 1 and 2 are on the slice branch, which I could not read

The working tree is `main`, and reads outside the repository are blocked. I could not check what files 1 and 2 create: `api/polygon.py`, `data/polygon_session.py`, `split_store.py`, `scripts/cut_195_fixtures.py`, `daily_session_reads`, and the `figi` column. Every check that depends on them is unverified.

Reviewer: haiku-xhigh, run 1

### [PASS] The design's test cases for this file each have a test

Design lines 710-716 map to task lines 98-103: NXTC→AVRX, both stored, a ticker passing to a new company (two variants), reuse in the same run, and FIGI changed but not CIK. Design line 682 (ended indexes and `.CALC` untouched) maps to line 122. The rg check is at line 126.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 34's "the pass that follows treats it as a new stock" has no observable result in this file

Until file 4, new stocks still get their history from EODHD (slice design lines 276-279), and the pass's new-stock behaviour belongs to file 4. Name what this test checks, for example the state row the pass reads for the new symbol.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 29's fixture items are unclear and have no done check

"a `CS` row that is a note" (line 42) does not say what row is wanted. "Extend the README" (line 44) does not say which README; file 1 Task 2 (`195-tasks...-1.md:76`) puts one in `test/fixtures/polygon/`. The live Polygon reads (line 43) do not say they go through `polygon_session`, though the design's rule is that everything calling Polygon does (slice design line 223). The source file `/data/provider-compare/2026-12-31/polygon_symbols.json.gz` (line 42) is unverified here.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 31's swap test has no expected outcome

Line 63 says an unorderable swap is undecided, but the test at line 69 ("two companies that swap tickers") does not state the expected result. Say that both are undecided and nothing moves.

Reviewer: haiku-xhigh, run 2

### [NOTE] README still documents `populate-delisted-dates`, which Task 34 removes

Task 34 deletes the command (line 116) but does not name the README lines. File 4 Task 46 updates `README.md` (`195-tasks...-4.md:187`), so this is probably covered there. Confirm it.

Reviewer: haiku-xhigh, run 2

### [PASS] Every design test case for this file has a task

The companies cases (slice design lines 712-716) map to Task 33 (lines 98-100) and Task 31 (lines 68, 71). The symbol-list-after-stage-2 case (line 682) maps to Task 34 (line 122).

Reviewer: haiku-xhigh, run 2

### [PASS] The "Decided during the breakdown" bullets match D7

The ended-list page, the end-date rule, the two reuse kinds, the `X_old` names, the merge of existing pairs, and the exchange and type rules all match D7 (lines 396-426).

Reviewer: haiku-xhigh, run 2

### [PASS] Migration numbering and the migration pins are handled

Migrations are 081 (file 1, line 118), 082 (file 2, line 47) and 084 (file 4, line 103), so 083 does not collide. The pins in `test/unit/test_schema_migrations.py:260` and `:1357` fall under file 1's rule for pinned counts (lines 58 and 60), so Task 30 need not name them.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 28880 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 111
- Tokens — prompt / cached / cache write / completion / reasoning: 5843186 / 5409740 / 433362 / 296639 / not computed
- Duration: 1193.5 s
- Cost: $1.11
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
