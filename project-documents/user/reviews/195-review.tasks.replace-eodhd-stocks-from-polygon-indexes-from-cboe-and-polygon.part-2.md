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
verdictSource: derived
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 304a5723bbeefbeac75176e433ab0538ca0fde85
reviewedBlob: 74c01cf1127271e772e23b85d82cd9b35b0d6ebe
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 79
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md"
    chars: 26764
    sha256: 2eb26d9cf37605b2a372a87f809627dad46211763d979f19a9a90f74bfd7534b
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 60178
    sha256: a566c60c938888b43a0cf1c8c3da144371af0f2d4be123a8917eb193ec2b32f3
    whole: true
filesRead:
  - "src/manta_trading/providers/types.py"
  - "src/manta_trading/data/acquisition/symbols.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/data/universe/symbol_list_update.py"
  - "src/manta_trading/data/gaps/calendar_reconcile.py"
  - "src/manta_trading/api_server/routes/symbols.py"
  - "test/unit/test_provider_types.py"
  - "test/unit/universe/test_symbol_list_diff.py"
  - "test/unit/api_server/test_symbols.py"
  - "test/integration/data/test_symbol_list_update.py"
  - "test/integration/symbol_list_support.py"
  - "test/unit/universe/test_eodhd_symbol_list_client.py"
  - "src/manta_trading/market/schema/migrations/README.md"
  - "src/manta_trading/market/schema/migrations/index_symbols.py"
  - "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "pyproject.toml"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/data/adjustment/traded_bars.py"
  - "src/manta_trading/data/adjustment/price_level.py"
searches:
  - "list_files project-documents/user/tasks/*195* in ."
  - "list_files .git/refs/heads/** in ."
  - "grep fetch_indx|fetch_v1_universe|SymbolListSource|def _load_instruments|def iter_active_instruments|def pending_daily_symbols|_PROVIDERS|def _opened_candidates|class ProviderType|test_has_four_members|test_index_code_comes_out|test_fetch_indx_returns_list|_INSTRUMENT_SQL|test_symbol_detail_available_emp\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep _same_company|def correct_daily_bars|def read_history_weeks|def require_passed|DAILY_BAR_REVISION_DAYS|DAILY_REFRESH_TRAILING_SESSIONS|counts_attempt|class TradedBarsClient|ALPACA_SYMBOLS_PER_REQUEST|decompression|def update_data_gaps in /home/manta/source/repos/manta/trading-data"
  - "grep fetch_indx|fetch_v1_universe|SymbolListSource|def _load_instruments|def iter_active_instruments|def pending_daily_symbols|_PROVIDERS|def _opened_candidates|class ProviderType|test_has_four_members|test_index_code_comes_out|test_fetch_indx_returns_list|_INSTRUMENT_SQL|test_symbol_detail_available_emp\u2026 in /home/manta/source/repos/manta/trading-data/src"
  - "grep fetch_indx|fetch_v1_universe|SymbolListSource|def _load_instruments|iter_active_instruments|pending_daily_symbols|_PROVIDERS|_opened_candidates|class ProviderType|test_has_four_members|test_index_code_comes_out|test_fetch_indx_returns_list|_INSTRUMENT_SQL|test_symbol_detail_available_empty in /home/manta/source/repos/manta/trading-data/test"
  - "grep _same_company|def correct_daily_bars|def read_history_weeks|def require_passed|DAILY_BAR_REVISION_DAYS|DAILY_REFRESH_TRAILING_SESSIONS|counts_attempt|class TradedBarsClient|ALPACA_SYMBOLS_PER_REQUEST|decompression|def update_data_gaps|cut_195_fixtures|cutover_195_common|dump_openapi in /home/manta/source/repos/manta/trading-data"
  - "grep \\.INDX|'INDEX'|\"INDEX\"|INDX'|INDX\"|type.*INDEX|EODHD_INDEX_EXCHANGE in /home/manta/source/repos/manta/trading-data/test"
  - "grep SYMBOL_LIST_MAX_DELIST_FRACTION|_INSTRUMENT_COLUMNS|def diff_symbol_list|active_count|n_active|active rows in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep FROM instruments|eodhd_type|CHECK \\(|CHECK\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep class SymbolDetail|close_only_from|class SymbolSummary in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files src/manta_trading/market/schema/migrations/*.py in ."
  - "grep 08[0-9]|07[89]|migration_number|MigrationStep|class Migration|version in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/__init__.py"
  - "grep \\b(07[5-9]|08[0-9])\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep CHECK|CHECK \\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep asset_class|venue|provider.*CHECK|CHECK.*provider|eodhd_exchange.*CHECK|CHECK.*eodhd_exchange in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep \"id\": \"(0[7-9][0-9])_|\"id\": \"(08[0-9])|^[A-Z_]+MIGRATIONS|^TRACK_REGISTRY|MINUTE_MIGRATIONS|DAILY_MIGRATIONS in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep 080_session_accuracy|len\\(MINUTE_MIGRATIONS\\)|len\\(MIGRATIONS\\)|== 8[0-9]\\b|migration.*count|081|082|_PROVIDERS|close_only in /home/manta/source/repos/manta/trading-data/test"
  - "grep ProviderType|_PROVIDERS|provider.*eodhd|'eodhd'|\"eodhd\" in /home/manta/source/repos/manta/trading-data/test/integration/test_calendar_gap_reconcile.py"
  - "grep INDX|INDEX|\\bindex\\b.*(gap|calendar)|index.*gap in /home/manta/source/repos/manta/trading-data/test/integration/test_calendar_gap_reconcile.py"
  - "grep ^(#|\\*\\*|- \\[)|Task 5|Task 8a|Task 1\\b|existing test|conventions in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep newest|080|migration_0|MINUTE_MIGRATIONS|MIGRATIONS\\[-1\\]|\\[-1\\] in /home/manta/source/repos/manta/trading-data/test/unit"
  - "grep assert.*(not called|call_count == 0|no provider|assert_not_called)|step|price_check|accuracy in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon/test_daily_cycle_work_gating.py"
  - "grep price_check|accuracy|step_names|steps ==|\\[\\\"bars\\\"|\"symbol_list\"|index in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon"
  - "grep include.delisted|\"--universe\"|'--universe'|--symbols|--list|def pull|def _pull in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep class EodhdType|INDEX in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/eodhd_classification.py"
  - "list_files {src/manta_trading/cli/commands/health_daily_sources.py,src/manta_trading/cli/commands/health.py,test/load/test_167_data_status_nfr.py,docs/api/agents.md,docs/api/reference.md,docs/api/openapi.json,CHANGELOG.md,project-documents/user/runbooks/100-production-operations.md,project-documents/user/refer\u2026 in ."
  - "grep index|INDEX|INDX|no provider|not called|call_count|assert_not_called|price_check|accuracy in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon/test_daily_cycle_work_gating.py"
  - "grep index|INDEX|INDX|price_check|accuracy|step|symbol_list in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon/test_runner_histories.py"
  - "grep nothing_actionable|drained|idle|run_daily_cycle|make_price_check_fn|def _loop|def _run_pass|def run_pass|stop_when_done in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep nothing_actionable|drained|assert_not_called|never touched|no provider|client.*not in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon"
  - "grep yaml|httpx|package-data|force-include|\\[tool\\.hatch|\\[tool\\.setuptools|artifacts|include in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "grep ^import yaml|^from yaml|import httpx|follow_redirects|max_tuples_decompressed|decompression_limit in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep instruments|GRANT|column in /home/manta/source/repos/manta/trading-data/scripts/provision_roles.sql"
  - "grep add_compression_policy|compress_after|daily_ohlcv.*compress|compress.*daily_ohlcv|max_tuples in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep daily_ohlcv in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep GSPC|\\.INDX|INDX|symbol_lists in /home/manta/source/repos/manta/trading-data/test/unit/universe"
  - "grep INDX|\\.INDX|fetch_indx|index in /home/manta/source/repos/manta/trading-data/test/integration"
  - "grep return|re-read|reread|re\u2011read|sessions read|read sessions|DailyWorkList|CycleReport in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep data_status|delisted in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep delisted|active|INDEX|index in /home/manta/source/repos/manta/trading-data/test/load/test_167_data_status_nfr.py"
  - "grep delisted_at_eodhd|delisted_date in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep ^DAILY_HISTORY_MONTHS|^DAILY_HISTORY in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep \"calendar\"|\"available\"|== \\{|model_dump|SymbolDetail\\(|keys\\(\\) in /home/manta/source/repos/manta/trading-data/test"
  - "grep active_rows|len\\(active|active = |active_count in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/symbol_list_update.py"
  - "grep def to_alpaca_symbol|return None|-> str \\| None in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/historical_minute/alpaca_symbols.py"
  - "grep in ProviderType\\b|len\\(ProviderType\\)|list\\(ProviderType\\)|ProviderType\\]|for .* in ProviderType|ProviderType\\.__members__|set\\(ProviderType\\) in /home/manta/source/repos/manta/trading-data"
  - "grep INDX|INDEX|index|EODHD_INDEX_EXCHANGE|fetch_indx in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
  - "grep INDX|EODHD_INDEX_EXCHANGE|fetch_indx|EodhdType\\.INDEX|\"INDEX\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
sectionsInDocument: 23
sectionsCovered: 23
effort: xhigh
turns: 80
promptTokens: 5428656
cachedTokens: 5160131
cacheWriteTokens: 268463
completionTokens: 177492
durationSeconds: 706.6
costUsd: 0.814797
costBasis: provider
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "The index step's input sessions have no source"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:142"
  - id: F002
    severity: concern
    category: wiring
    summary: "Task 22c does not say how the index step is injected or placed"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:364-397"
  - id: F003
    severity: concern
    category: test-breakage
    summary: "The `SymbolDetail` default that the test claim depends on is not stated"
    location: "src/manta_trading/api_server/models/responses.py:181-191"
  - id: F004
    severity: concern
    category: docs
    summary: "The `get_symbol` comment instruction is garbled, and its replacement would be false"
    location: "src/manta_trading/api_server/routes/symbols.py:137-139"
  - id: F005
    severity: concern
    category: data-safety
    summary: "The cutover's backup file on rerun and the file `--undo` reads are not specified"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:222"
  - id: F006
    severity: concern
    category: contract
    summary: "\"A reason\" is undefined, so the exit-0 criterion may not be reachable"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:183"
  - id: F007
    severity: concern
    category: test-coverage
    summary: "The silent-drop account in Task 26 is incomplete, and its skip, count and refusal have no tests"
    location: "src/manta_trading/data/adjustment/traded_bars.py:55-56"
  - id: F008
    severity: note
    category: scope
    summary: "Task 22d bundles several changes and could be split"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:164"
  - id: F009
    severity: note
    category: docs
    summary: "\"The stock session read\" in Task 22d names no function"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:166"
  - id: F010
    severity: note
    category: test-coverage
    summary: "Removing `fetch_indx` leaves dead fixture rows and a dead test branch"
    location: "test/unit/universe/conftest.py:61-67"
  - id: F011
    severity: note
    category: docs
    summary: "Migration 082 names no track, and its pinned count and last ID are not named"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:64"
  - id: F012
    severity: note
    category: docs
    summary: "`test_has_four_members` will have the wrong name after both files"
    location: "test/unit/test_provider_types.py:20-21"
  - id: F013
    severity: note
    category: test-coverage
    summary: "The Cboe-only calendar test does not cover \"every provider\""
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:69"
  - id: F014
    severity: note
    category: contract
    summary: "The `needed` list has no format, and a script parses it"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:196"
  - id: F015
    severity: note
    category: test-coverage
    summary: "Task 18 and Task 23a have behaviour with no test"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:94"
  - id: F016
    severity: note
    category: sequencing
    summary: "An index with no stored bar has no defined start"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:130"
  - id: F017
    severity: note
    category: data-safety
    summary: "Breadth backfill writes into compressed chunks without the lift used elsewhere"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:226"
  - id: F018
    severity: note
    category: sequencing
    summary: "The hole report has no `read_history_weeks` check"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:251"
  - id: F019
    severity: note
    category: docs
    summary: "Step 8 says stage 4 depends on the indexes report"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:228"
  - id: F020
    severity: note
    category: test-coverage
    summary: "Ended indexes remain in `data_status` only because the history horizon is unbounded"
    location: "src/manta_trading/constants.py:341"
  - id: F021
    severity: note
    category: contract
    summary: "The undo rule sweeps the breadth state rows back to `eodhd`"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:240"
  - id: F022
    severity: note
    category: docs
    summary: "\"Note the numbers here\" names no target"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:281"
  - id: F023
    severity: pass
    category: test-coverage
    summary: "Stage 2 and stage 3 design test cases are all covered"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:725"
  - id: F024
    severity: pass
    category: contract
    summary: "Named code and file-1 references resolve"
    location: "src/manta_trading/providers/types.py:9"
  - id: F025
    severity: pass
    category: sequencing
    summary: "Task order and commit points hold"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:156"
---

# Review: tasks — slice 195

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The index step's input sessions have no source

Task 22b says the step runs "for the re-read sessions" and that breadth is recalculated for them. The step is called from the runner after the stock bars, but nothing says how it learns which sessions the stock walk read. File 1's Task 8b (`...-1.md:193`) writes `daily_session_reads` and returns nothing. The re-read breadth test (line 148) cannot be built until the handoff is named: a return value, rows stamped in this pass, or a parameter.

### [CONCERN] Task 22c does not say how the index step is injected or placed

Task 22c (line 158) says "wire it into the runner" but names no parameter or default. Existing steps are injected with no-op defaults (`run_price_check or _price_check_noop`, runner.py:397). Without a no-op default for the index step, the existing `Runner` tests either reach providers (design line 646 forbids this) or see a changed pass outcome. File 1's Task 9a (`...-1.md:210-212`) sets the pattern, and Task 22c does not reference it. The placement also matters. In `_loop`, `_close_daily_run` and `_check_prices` run at runner.py:735-736, and a drained cycle exits at runner.py:784-791. The index step must run before the pass row closes, and an exception from it must not skip the price check, which Task 22c's test (line 162) requires.

### [CONCERN] The `SymbolDetail` default that the test claim depends on is not stated

Task 24 (line 208) says `test_symbol_detail_available_empty` "stays as it is". That test builds `SymbolDetail` without any new field (test/unit/api_server/test_symbols.py:71-82). `SymbolDetail` is a pydantic model with no defaults, so a required `close_only_from: date | None` would fail the test. The task must say `= None`.

### [CONCERN] The `get_symbol` comment instruction is garbled, and its replacement would be false

Line 208 asks to drop "the half sentence that openapi.json must show no diff for this route". The comment would still say "The response shape is unchanged". That becomes false once the field is added, and line 209 requires `openapi.json` to change. The task should give the exact replacement text.

### [CONCERN] The cutover's backup file on rerun and the file `--undo` reads are not specified

Step 2 says "If one exists, use it" and gives no rule for finding it. After Step 5 the values in the file are the ended ones. If a rerun writes a new file under a new stamp, the ended flags are recorded as the old values, and `--undo` (line 240, "flags and dates from the file") could restore the wrong ones. The kill-after-Step-5 test (line 242) only catches this if the rerun finds the first file. Name the lookup (for example, the earliest `195-ended-indexes-*.csv`) and the file `--undo` reads.

### [CONCERN] "A reason" is undefined, so the exit-0 criterion may not be reachable

Task 23a exits 1 while a difference has no "reason in the file". Task 23b (line 198) keeps a needed index with no cause and gives its line "the size of the difference and who reads it". Line 202 requires exit 0 for the committed file. The task never says whether a size-and-reader line counts as a reason. If it does not, the criterion cannot be met for NCI, NQROBO or NQEM, which line 193 says have no cause. Define what the reason field holds.

### [CONCERN] The silent-drop account in Task 26 is incomplete, and its skip, count and refusal have no tests

Line 255 says only `_old` names are dropped silently. `TradedBarsClient.fetch` also drops every symbol that `to_alpaca_symbol` cannot spell (`src/manta_trading/data/historical_minute/alpaca_symbols.py:34-45`). The fetch returns no record of what it sent, so the script must apply both rules itself to count unsent symbols. Otherwise the hole report counts symbols never asked for as holes. `_old` names occur in normal use (design D7). The test list (lines 257-258) covers neither the skip nor its count, nor Alpaca's refusal in line 255.

### [NOTE] Task 22d bundles several changes and could be split

Task 22d covers per-symbol selection, the symbol-list reader and client, and the `pull 1d` refusal in six or more modules. The `pull 1d` refusal is separate from the rest. It can stay in the same commit, but it could be its own task.

### [NOTE] "The stock session read" in Task 22d names no function

Line 166 names `iter_active_instruments` and `pending_daily_symbols`, which are the per-symbol paths. The session read is in `market_days.py` (file 1, Task 8b). The Decided section (line 35) says it already selects by instrument type. Line 166 should say whether anything remains to change there.

### [NOTE] Removing `fetch_indx` leaves dead fixture rows and a dead test branch

The index rows in the conftest fixture (lines 61-67) are used only by `fetch_indx`, so they become dead after Task 22d. The `INDX` branch of `test_no_difference_yields_no_changes` (test/unit/universe/test_symbol_list_diff.py:174-175) also becomes unreachable. Neither fails, but Task 22d (line 174) should say to remove them.

### [NOTE] Migration 082 names no track, and its pinned count and last ID are not named

File 1's conventions (`...-1.md:67`) put these migrations at the end of `MINUTE_MIGRATIONS`. The last ID is `080_session_accuracy` (minute.py:3147). `test/unit/test_schema_migrations.py:259-260` pins the count and last ID, and those change with 082. The convention covers this, but Task 15 should name the track and the pins.

### [NOTE] `test_has_four_members` will have the wrong name after both files

The count is 4 today. After file 1 and Task 15 it will be 8. Task 15 (line 70) should rename the test as well as update its count.

### [NOTE] The Cboe-only calendar test does not cover "every provider"

Design D5 says a calendar change removes an index's gap row "under every provider". Line 69 tests only `cboe`.

### [NOTE] The `needed` list has no format, and a script parses it

Task 23b writes the list and Step 1 of Task 25a (line 221) reads it. The task gives only "one stored symbol per line". A mismatch makes the cutover refuse, so the failure is safe. The format should still be stated.

### [NOTE] Task 18 and Task 23a have behaviour with no test

Task 18 (line 94) requires matching columns by name, "whatever their case and order", and no test covers it. Task 23a (lines 184-185) requires `--sessions N`, a read-only database, and breadth left out, and none of these is in the test list (line 187).

### [NOTE] An index with no stored bar has no defined start

Task 22a writes "the sessions after its last stored bar". A `.CALC` series has no bar, and its start is 2025-01-02 (line 120), which Task 22a does not mention.

### [NOTE] Breadth backfill writes into compressed chunks without the lift used elsewhere

Step 6 writes breadth from 2025-01-02 into `daily_ohlcv`, which a 7-day compression policy compresses (`src/manta_trading/market/schema/migrations/minute.py:948-962`). The codebase lifts the decompression limit for writes like this (`src/manta_trading/data/adjustment/price_check.py:196`). Task 27 names the lift (line 264), but Tasks 22a and 25a do not. I have not verified whether the backfill reaches the limit. A dry run or the lift would settle it.

### [NOTE] The hole report has no `read_history_weeks` check

The design says work heavy on the database waits for the minute reload (design lines 57-59). The report reads every stored stock daily bar since 2016. Task 27 checks the reload (line 263), but Task 26 does not.

### [NOTE] Step 8 says stage 4 depends on the indexes report

Stage 4 asks for the holes report (line 266), and the chain rule is that each script refuses unless the newest report says PASS (design line 576). The statement should name the holes report, or stage 3, rather than the indexes report.

### [NOTE] Ended indexes remain in `data_status` only because the history horizon is unbounded

Design line 650 says ended indexes stay in the status view. The view's horizon clause is TRUE because `DAILY_HISTORY_MONTHS` is `None` (minute.py:459-461). No task or test asserts this. The closing checks (line 245) could assert it.

### [NOTE] The undo rule sweeps the breadth state rows back to `eodhd`

"The daily state rows of type INDEX back to `eodhd`" also matches the `.CALC` rows, which are type INDEX. The ended series would get an `eodhd` state row. That is probably harmless, since they are ended, but the task should say whether it is intended.

### [NOTE] "Note the numbers here" names no target

Task 28 says to run walkthrough step 3 and "Note the numbers here". It does not say which file or note receives them.

### [PASS] Stage 2 and stage 3 design test cases are all covered

Each stage 2 and 3 case in the design's Test Cases section maps to a task. Those are the Cboe behind and broken cases (Tasks 18 and 22b), the currency case (Tasks 20, 22a and 24), the Treasury holiday (Tasks 22a and 24), the index missing for three sessions (Task 24), the hole fill's idempotence (Task 27), and the killed cutover (Task 25a).

### [PASS] Named code and file-1 references resolve

`ProviderType`, `_PROVIDERS`, `_opened_candidates`, `iter_active_instruments`, `pending_daily_symbols`, `fetch_v1_universe`, `SymbolListSource`, `fetch_indx`, `_load_instruments`, `_INSTRUMENT_SQL`, `read_history_weeks`, `_same_company`, `correct_daily_bars`, `TradedBarsClient`, `ALPACA_SYMBOLS_PER_REQUEST`, `DAILY_BAR_REVISION_DAYS`, `DAILY_REFRESH_TRAILING_SESSIONS`, `update_data_gaps`, `dump_openapi.py` and `test_167_data_status_nfr.py` all exist, and the test names match. Task 22c's "function of Task 5" is `...-1.md:127`.

### [PASS] Task order and commit points hold

Readers come before the step, and the step before the wiring. Tasks 22c and 22d share a commit, as line 156 says. The cutover (25a) follows the health row (24) and the readers file (23b). Each commit marker sits where the tree works.

### Run Digest

- Response length: 24262 chars
- Response is newline-free: no
- Tool calls made: 79
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 80
- Tokens — prompt / cached / cache write / completion / reasoning: 5428656 / 5160131 / 268463 / 177492 / not computed
- Duration: 706.6 s
- Cost: $0.81 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 25
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 25
- Finding-shaped matches — surviving validation: 25

### Raw Response

I'll check the code and file-1 references the task file depends on, starting with the symbols it names and whether file 1's artifacts exist on this checkout.
The searches matched project documents too. I'll narrow them to the code directories.
Most named symbols exist on this checkout. `counts_attempt` and `require_passed` are absent, which is expected if file 1's work isn't on `main`. I'll read the key code the tasks change.
Several named code points check out. Next I'll read the DB-facing pieces: the calendar candidate query, the API instrument SQL, and the existing tests the task updates.
The `test_symbol_list_diff.py` and `test_provider_types.py` references match the task. The route comment at `routes/symbols.py:137-139` says the response shape is unchanged, which Task 24 makes false. Next I'll check which existing tests depend on index rows, the delist guard, and `_load_instruments` columns.
`test_symbol_detail_available_empty` builds `SymbolDetail` without the new field, so that claim depends on a default value. I'll check the model, the migration numbering, and the index-related test fixtures.
`_INSTRUMENT_COLUMNS` includes `eodhd_type`, so the `INDEX` filter in `_load_instruments` is feasible. The `SymbolDetail` model has no default for the new field. Next I'll check migration numbering, since Task 15 writes "migration 082" and the projectState says file 1 added 081 to the minute track.
The `instruments.eodhd_type` CHECK is rendered from `EodhdType`, so `INDEX` is allowed. Migrations are split across tracks, so I need to see how numbering works before judging "migration 082".
Migration IDs are unique per database and the `instruments` columns have no CHECK on `asset_class` or `venue`, so the breadth rows and new provider names are not blocked by the schema. I'll confirm which track holds the latest ids, and check the `DAILY_MIGRATIONS` and `MINUTE_MIGRATIONS` entries.
The minute track ends at `080_session_accuracy`, which matches the projectState. Next, I'll check whether any existing test pins the migration list, the `instruments` columns, or the `calendar_reconcile` provider list in a way that Task 15 would break.
No existing test pins the migration count or the calendar provider list. I'll now read file 1's structure, since this file depends on its Task 1, Task 5, Task 8a and its existing-test rule.
File 1's Task 5 defines the function that Task 22c cites and migration 081 on the minute track, so those references resolve. File 1 also says `test_schema_migrations.py` pins the newest migration, which would matter for 082. I'll read the conventions and check that pin.
File 1's conventions apply to this file, including the rule that pinned counts and last IDs in `test_schema_migrations.py` change in the task that adds a migration. Next I'll check the existing daemon tests that pin the no-work and step-list behaviour, since Task 22c changes both.
Most artifacts the file names are absent from `main` as expected, because they come from file 1 or from this file's own tasks. `pull 1d`'s `--universe` and `--include-delisted` flags and `EodhdType.INDEX` exist. Next I'll look at the two daemon tests that matched, since they may pin the no-work and step behaviour that Task 22c changes.
`test_daily_cycle_work_gating.py` pins that a drained scope makes no provider call, but at the `run_daily_cycle` level. Whether Task 22c's "also when complete" reverses a runner-level pin depends on the runner tests, so I'll check those, and how the runner sequences the steps.
The runner's `_loop` treats `nothing_actionable` as drained and can terminate. That interacts with Task 22c's "also when the stock bars are already complete", so I need to read the loop.
The runner exits on `nothing_actionable` before the price check and records the pass from `daily_report`. Task 22c doesn't say where the index step runs relative to that, or how its failure reaches the pass record. Next I'll check the dependency and packaging claims (YAML loader, httpx redirects, the wheel), the `instruments` grants, and how existing code lifts the decompression limit that Task 27 depends on.
The `pyyaml` and `httpx` dependencies are declared, and `instruments` grants are table-level, so the new column needs no grant change. I'll check the wheel's include rules for the new YAML file and whether `daily_ohlcv` is compressed, since the breadth backfill writes to it.
`daily_ohlcv` is compressed on a 7-day policy, and the codebase lifts the decompression limit with `SET LOCAL` for writes like this. Task 27 names that step, but the stage 2 breadth backfill does not. Next I'll check which other universe tests rely on the shared `symbol_lists` fixture, since removing `fetch_indx` changes it.
The universe conftest also keeps an index row list (lines 60-67) that only `fetch_indx` used. The shared `symbol_lists` fixture is reused widely, so the fixture change is safe, but that index list becomes dead. Next I'll check whether file 1 defines how the index step learns which sessions the stock read re-read, since Task 22b depends on that.
Task 22b's re-read session list has no defined source. The design's Technical Requirements also say "Ended indexes stay in that view" for the status read, so I need to check whether the `data_status` view filters out delisted rows, which Step 5 would change.
The `data_status` view appears to exclude rows that are flagged delisted and have a `delisted_date`, which is how Step 5 ends indexes that have bars. I'll read the view's WHERE clause to confirm before I rely on it.
The view admits flagged rows only while `delisted_date` is inside a history horizon. I'll check that horizon's value, to see whether ended indexes with old last bars drop out.
`DAILY_HISTORY_MONTHS` is `None`, so the view keeps ended indexes. That requirement is met and is not a finding. Next I'll verify two claims Task 26 makes about existing code: that `TradedBarsClient.fetch` drops `_old` symbols silently, and what `_same_company` takes.
`TradedBarsClient.fetch` does drop `_old` names silently and raises on refusals, so Task 26's claims hold. `_same_company` takes the built level and factor, which matches the task. Next I'll read file 1's runner-step task, since the index step in Task 22c has to plug into the same `_loop` mechanism.
File 1's Task 9a already gives the runner a per-step `try` with the pass recorded FAILED by step name, so the index step can use that mechanism. Next I'll check whether existing API tests assert the full symbol-detail shape, since Task 24 adds a field to that response.
`symbol_list_update.py:184` counts active rows from the loaded instruments, so the delist guard follows the `_load_instruments` filter as Task 22d expects. Next I'll check how `Runner` injects its daily steps, because Task 22c adds a step without saying how existing runner tests keep working.
The runner takes optional injected steps with no-op defaults, for example `run_price_check or _price_check_noop`. Task 22c doesn't say the index step follows that pattern. Last, I'll check `to_alpaca_symbol`, because `TradedBarsClient.fetch` also drops symbols that map to `None`, not only `_old` ones.
`to_alpaca_symbol` returns `None` for names it can't spell, and `fetch` drops those silently too, so Task 26's account of silent drops is incomplete. One more check: adding three `ProviderType` members could break any code or test that iterates every member.
Only `test_provider_types.py` iterates the members, so the enum change breaks nothing else. The design lists `symbol_list_diff.py` and `symbol_list_daily.py` as stage 2 changes, and Task 22d names neither, so I'll check whether they hold any index handling.
## Summary

overall assessment: CONCERNS

The task file covers every stage 2 and stage 3 test case in the design. Its named code and file-1 references resolve. The gaps are in how the index step is wired into the runner, what session list it receives, and the cutover's rerun path for the ended-index backup. Several file-1 artifacts (`api/polygon.py`, `health_daily_sources.py`, `cutover_195_common.py`, `cut_195_fixtures.py`, `counts_attempt`, `require_passed`) are not on `main`. I checked those against file 1's text, not against code.

## Findings

### [CONCERN] The index step's input sessions have no source
category: sequencing
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:142
Task 22b says the step runs "for the re-read sessions" and that breadth is recalculated for them. The step is called from the runner after the stock bars, but nothing says how it learns which sessions the stock walk read. File 1's Task 8b (`...-1.md:193`) writes `daily_session_reads` and returns nothing. The re-read breadth test (line 148) cannot be built until the handoff is named: a return value, rows stamped in this pass, or a parameter.

### [CONCERN] Task 22c does not say how the index step is injected or placed
category: wiring
location: src/manta_trading/data/acquisition/daemon/runner.py:364-397
Task 22c (line 158) says "wire it into the runner" but names no parameter or default. Existing steps are injected with no-op defaults (`run_price_check or _price_check_noop`, runner.py:397). Without a no-op default for the index step, the existing `Runner` tests either reach providers (design line 646 forbids this) or see a changed pass outcome. File 1's Task 9a (`...-1.md:210-212`) sets the pattern, and Task 22c does not reference it. The placement also matters. In `_loop`, `_close_daily_run` and `_check_prices` run at runner.py:735-736, and a drained cycle exits at runner.py:784-791. The index step must run before the pass row closes, and an exception from it must not skip the price check, which Task 22c's test (line 162) requires.

### [CONCERN] The `SymbolDetail` default that the test claim depends on is not stated
category: test-breakage
location: src/manta_trading/api_server/models/responses.py:181-191
Task 24 (line 208) says `test_symbol_detail_available_empty` "stays as it is". That test builds `SymbolDetail` without any new field (test/unit/api_server/test_symbols.py:71-82). `SymbolDetail` is a pydantic model with no defaults, so a required `close_only_from: date | None` would fail the test. The task must say `= None`.

### [CONCERN] The `get_symbol` comment instruction is garbled, and its replacement would be false
category: docs
location: src/manta_trading/api_server/routes/symbols.py:137-139
Line 208 asks to drop "the half sentence that openapi.json must show no diff for this route". The comment would still say "The response shape is unchanged". That becomes false once the field is added, and line 209 requires `openapi.json` to change. The task should give the exact replacement text.

### [CONCERN] The cutover's backup file on rerun and the file `--undo` reads are not specified
category: data-safety
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:222
Step 2 says "If one exists, use it" and gives no rule for finding it. After Step 5 the values in the file are the ended ones. If a rerun writes a new file under a new stamp, the ended flags are recorded as the old values, and `--undo` (line 240, "flags and dates from the file") could restore the wrong ones. The kill-after-Step-5 test (line 242) only catches this if the rerun finds the first file. Name the lookup (for example, the earliest `195-ended-indexes-*.csv`) and the file `--undo` reads.

### [CONCERN] "A reason" is undefined, so the exit-0 criterion may not be reachable
category: contract
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:183
Task 23a exits 1 while a difference has no "reason in the file". Task 23b (line 198) keeps a needed index with no cause and gives its line "the size of the difference and who reads it". Line 202 requires exit 0 for the committed file. The task never says whether a size-and-reader line counts as a reason. If it does not, the criterion cannot be met for NCI, NQROBO or NQEM, which line 193 says have no cause. Define what the reason field holds.

### [CONCERN] The silent-drop account in Task 26 is incomplete, and its skip, count and refusal have no tests
category: test-coverage
location: src/manta_trading/data/adjustment/traded_bars.py:55-56
Line 255 says only `_old` names are dropped silently. `TradedBarsClient.fetch` also drops every symbol that `to_alpaca_symbol` cannot spell (`src/manta_trading/data/historical_minute/alpaca_symbols.py:34-45`). The fetch returns no record of what it sent, so the script must apply both rules itself to count unsent symbols. Otherwise the hole report counts symbols never asked for as holes. `_old` names occur in normal use (design D7). The test list (lines 257-258) covers neither the skip nor its count, nor Alpaca's refusal in line 255.

### [NOTE] Task 22d bundles several changes and could be split
category: scope
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:164
Task 22d covers per-symbol selection, the symbol-list reader and client, and the `pull 1d` refusal in six or more modules. The `pull 1d` refusal is separate from the rest. It can stay in the same commit, but it could be its own task.

### [NOTE] "The stock session read" in Task 22d names no function
category: docs
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:166
Line 166 names `iter_active_instruments` and `pending_daily_symbols`, which are the per-symbol paths. The session read is in `market_days.py` (file 1, Task 8b). The Decided section (line 35) says it already selects by instrument type. Line 166 should say whether anything remains to change there.

### [NOTE] Removing `fetch_indx` leaves dead fixture rows and a dead test branch
category: test-coverage
location: test/unit/universe/conftest.py:61-67
The index rows in the conftest fixture (lines 61-67) are used only by `fetch_indx`, so they become dead after Task 22d. The `INDX` branch of `test_no_difference_yields_no_changes` (test/unit/universe/test_symbol_list_diff.py:174-175) also becomes unreachable. Neither fails, but Task 22d (line 174) should say to remove them.

### [NOTE] Migration 082 names no track, and its pinned count and last ID are not named
category: docs
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:64
File 1's conventions (`...-1.md:67`) put these migrations at the end of `MINUTE_MIGRATIONS`. The last ID is `080_session_accuracy` (minute.py:3147). `test/unit/test_schema_migrations.py:259-260` pins the count and last ID, and those change with 082. The convention covers this, but Task 15 should name the track and the pins.

### [NOTE] `test_has_four_members` will have the wrong name after both files
category: docs
location: test/unit/test_provider_types.py:20-21
The count is 4 today. After file 1 and Task 15 it will be 8. Task 15 (line 70) should rename the test as well as update its count.

### [NOTE] The Cboe-only calendar test does not cover "every provider"
category: test-coverage
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:69
Design D5 says a calendar change removes an index's gap row "under every provider". Line 69 tests only `cboe`.

### [NOTE] The `needed` list has no format, and a script parses it
category: contract
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:196
Task 23b writes the list and Step 1 of Task 25a (line 221) reads it. The task gives only "one stored symbol per line". A mismatch makes the cutover refuse, so the failure is safe. The format should still be stated.

### [NOTE] Task 18 and Task 23a have behaviour with no test
category: test-coverage
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:94
Task 18 (line 94) requires matching columns by name, "whatever their case and order", and no test covers it. Task 23a (lines 184-185) requires `--sessions N`, a read-only database, and breadth left out, and none of these is in the test list (line 187).

### [NOTE] An index with no stored bar has no defined start
category: sequencing
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:130
Task 22a writes "the sessions after its last stored bar". A `.CALC` series has no bar, and its start is 2025-01-02 (line 120), which Task 22a does not mention.

### [NOTE] Breadth backfill writes into compressed chunks without the lift used elsewhere
category: data-safety
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:226
Step 6 writes breadth from 2025-01-02 into `daily_ohlcv`, which a 7-day compression policy compresses (`src/manta_trading/market/schema/migrations/minute.py:948-962`). The codebase lifts the decompression limit for writes like this (`src/manta_trading/data/adjustment/price_check.py:196`). Task 27 names the lift (line 264), but Tasks 22a and 25a do not. I have not verified whether the backfill reaches the limit. A dry run or the lift would settle it.

### [NOTE] The hole report has no `read_history_weeks` check
category: sequencing
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:251
The design says work heavy on the database waits for the minute reload (design lines 57-59). The report reads every stored stock daily bar since 2016. Task 27 checks the reload (line 263), but Task 26 does not.

### [NOTE] Step 8 says stage 4 depends on the indexes report
category: docs
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:228
Stage 4 asks for the holes report (line 266), and the chain rule is that each script refuses unless the newest report says PASS (design line 576). The statement should name the holes report, or stage 3, rather than the indexes report.

### [NOTE] Ended indexes remain in `data_status` only because the history horizon is unbounded
category: test-coverage
location: src/manta_trading/constants.py:341
Design line 650 says ended indexes stay in the status view. The view's horizon clause is TRUE because `DAILY_HISTORY_MONTHS` is `None` (minute.py:459-461). No task or test asserts this. The closing checks (line 245) could assert it.

### [NOTE] The undo rule sweeps the breadth state rows back to `eodhd`
category: contract
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:240
"The daily state rows of type INDEX back to `eodhd`" also matches the `.CALC` rows, which are type INDEX. The ended series would get an `eodhd` state row. That is probably harmless, since they are ended, but the task should say whether it is intended.

### [NOTE] "Note the numbers here" names no target
category: docs
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:281
Task 28 says to run walkthrough step 3 and "Note the numbers here". It does not say which file or note receives them.

### [PASS] Stage 2 and stage 3 design test cases are all covered
category: test-coverage
location: project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:725
Each stage 2 and 3 case in the design's Test Cases section maps to a task. Those are the Cboe behind and broken cases (Tasks 18 and 22b), the currency case (Tasks 20, 22a and 24), the Treasury holiday (Tasks 22a and 24), the index missing for three sessions (Task 24), the hole fill's idempotence (Task 27), and the killed cutover (Task 25a).

### [PASS] Named code and file-1 references resolve
category: contract
location: src/manta_trading/providers/types.py:9
`ProviderType`, `_PROVIDERS`, `_opened_candidates`, `iter_active_instruments`, `pending_daily_symbols`, `fetch_v1_universe`, `SymbolListSource`, `fetch_indx`, `_load_instruments`, `_INSTRUMENT_SQL`, `read_history_weeks`, `_same_company`, `correct_daily_bars`, `TradedBarsClient`, `ALPACA_SYMBOLS_PER_REQUEST`, `DAILY_BAR_REVISION_DAYS`, `DAILY_REFRESH_TRAILING_SESSIONS`, `update_data_gaps`, `dump_openapi.py` and `test_167_data_status_nfr.py` all exist, and the test names match. Task 22c's "function of Task 5" is `...-1.md:127`.

### [PASS] Task order and commit points hold
category: sequencing
location: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:156
Readers come before the step, and the step before the wiring. Tasks 22c and 22d share a commit, as line 156 says. The cutover (25a) follows the health row (24) and the readers file (23b). Each commit marker sits where the tree works.

## Coverage

- Tasks: Replace EODHD (2 of 5: indexes and the hole check): scope, stage split, and decisions named against the design.
- Context Summary: decisions D5, D6, D7 and D12 against the design; file-1 references (Tasks 5, 8a, cutover_195_common) against file 1; the breakdown decisions against design sections D2, D5 and D6.
- Tasks: order and dependencies of all 20 tasks; commit markers; Test Cases in design lines 725-760 mapped to stage 2 and 3 tasks.
- Task 14: Real answers of the index sources (effort 2): fixtures for all four sources and the README convention; no test needed.
- Task 15: Migration 082 and the provider names (effort 2): `_PROVIDERS` and `_opened_candidates`, `test_has_four_members`, migration track and pins; findings on track, pins, names and the Cboe-only test.
- Task 16: `sources.yaml` (effort 2): mapping counts (288 mapped plus 12 breadth) against D5; wheel includes the data (hatch packages); `pyyaml` declared; `needed` format note.
- Task 17: The Polygon index reader (effort 1): fixture dependency, the D1 not-published rule; no finding.
- Task 18: The Cboe reader (effort 2): `httpx` redirect claim; column-matching test gap.
- Task 19: The Treasury reader (effort 1): holiday, first-session, refusal and missing-column tests; no finding.
- Task 20: The dollar index (effort 1): the one-currency-missing case; no finding.
- Task 21: Breadth (effort 3): D6 start date and exchange rules; the test list covers its cases; depends on `daily_session_reads` from file 1.
- Task 22a: Store one index (effort 3): the start-date gap for `.CALC`.
- Task 22b: The step that runs all sources (effort 3): the re-read sessions handoff; tests for Cboe, Treasury, breadth re-read, kill and the `eodhd` stop.
- Task 22c: The daily pass runs the index step (effort 2): injection default and placement against `runner.py`.
- Task 22d: The old ways leave the indexes alone (effort 3): named functions verified; the delist guard follows the `_load_instruments` filter (symbol_list_update.py:184); size and dead-fixture notes.
- Task 23a: `mt data indexes check` (effort 2): the reason rule and untested options.
- Task 23b: Which indexes stay (effort 2): the reason rule, the `needed` format and the fallback without waiting.
- Task 24: Serve and watch the indexes (effort 2): `_INSTRUMENT_SQL` read by position; `SymbolDetail` default; the garbled comment instruction; health-row tests.
- Task 25a: The cutover of stage 2 (effort 3): steps checked against Tasks 23b, 24 and 22b; rerun backup rule; step 8 dependency.
- Task 25b: Its way back, and the close of stage 2 (effort 2): undo's state-row rule and file choice; the view and load-test closing check.
- Task 26: The hole report (effort 3): silent-drop account against `traded_bars.py` and `alpaca_symbols.py`; the `read_history_weeks` gap.
- Task 27: Filling the holes (effort 3): the decompression lift precedent; tests match the listed cases; no finding.
- Task 28: Close stages 2 and 3 (effort 1): the rg criterion against Task 22c; "note the numbers" target.
- In Phase 7, After This File's Commits: the production steps are the agent's, per the design; no merge or push to a shared branch; no finding.
