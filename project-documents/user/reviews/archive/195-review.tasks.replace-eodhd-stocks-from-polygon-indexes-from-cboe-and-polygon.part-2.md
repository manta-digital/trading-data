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
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: c723cf8a9f0406755c4fa4febaf595d48d863e1f
reviewedBlob: d8444e81fc9134b125a1c15e4cd30863c61d069e
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 73
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md"
    chars: 23328
    sha256: 6a491c195d897d8c2b2791270e8c1068b78318638762ca8460dbab6ecf9a482b
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 57071
    sha256: 2a40dcb71c29248ebf25344b748e69dcb995a55bfe5a6a387f83255dcea2ceb0
    whole: true
filesRead:
  - "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "src/manta_trading/api_server/routes/symbols.py"
  - "src/manta_trading/data/acquisition/symbols.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/data/universe/symbol_list_update.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "test/unit/api_server/test_symbols.py"
  - "pyproject.toml"
  - "src/manta_trading/providers/types.py"
  - "src/manta_trading/data/adjustment/price_level.py"
  - "src/manta_trading/data/universe/symbol_list_diff.py"
  - "src/manta_trading/data/gaps/calendar_reconcile.py"
  - "test/unit/test_provider_types.py"
  - "src/manta_trading/data/adjustment/traded_bars.py"
searches:
  - "list_files src/manta_trading/{api/polygon.py,data/polygon_session.py,data/adjustment/split_store.py,data/acquisition/index_bars/**,cli/commands/indexes.py,cli/commands/health_daily_sources.py,api/alpaca_data.py,adjustment/dollar_index.py} in ."
  - "list_files scripts/{cut_195_fixtures.py,cutover_195_common.py,cutover_195_indexes.py,check_195_daily_holes.py,dump_openapi.py} in ."
  - "list_files test/fixtures/**/README* in ."
  - "grep ^### Task|^## |^###  in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "list_files .git/refs/heads/** in ."
  - "grep replace-eodhd|195 in /home/manta/source/repos/manta/trading-data/.git/packed-refs"
  - "grep class ProviderType|POLYGON|EODHD|ALPACA|CBOE|TREASURY|CALCULATED in /home/manta/source/repos/manta/trading-data/src/manta_trading/providers/types.py"
  - "grep provider in /home/manta/source/repos/manta/trading-data/src/manta_trading/gaps/calendar_reconcile.py"
  - "list_files src/manta_trading/market/schema/migrations/*08*.py in ."
  - "grep _INSTRUMENT_SQL|must not change|class SymbolDetail|def get_symbol in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def iter_active_instruments|def pending_daily_symbols|def fetch_v1_universe|class SymbolListSource|def fetch_indx|def _load_instruments|def diff_symbol_list|INDEX in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep calendar_reconcile|PROVIDER|provider in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps"
  - "grep [Mm]igration.{0,20}(080|081|079)|\"08[01]\"|_version|MIGRATIONS\\s*[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep \"version\": 0(7[6-9]|8[0-9])|\"version\": \"0(7[6-9]|8[0-9])|\\\"id\\\": 0(7[6-9]|8[0-9]) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep CHECK\\s*\\(.{0,80}provider|provider.{0,40}CHECK|PROVIDER_HOLE|FAILED_RETRYABLE in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep yaml|package-data|package_data|include|artifacts|\\[tool\\.setuptools|\\[build-system\\]|dependencies in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "grep INDEX_CHECK_SESSIONS|INDEX_CLOSE_AGREES|INDEX_YIELD_AGREES|DAILY_REFRESH_TRAILING_SESSIONS|ALPACA_SYMBOLS_PER_REQUEST|ROUNDED_PRICE_OFF|STOCK_BARS_MIN_SHARE in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep fetch_indx|test_index_code_comes_out_as_code_dot_indx|index_code in /home/manta/source/repos/manta/trading-data/test"
  - "grep fetch_v1_universe|SymbolListSource|_load_instruments|diff_symbol_list in /home/manta/source/repos/manta/trading-data/test"
  - "grep iter_active_instruments|pending_daily_symbols in /home/manta/source/repos/manta/trading-data/test"
  - "grep ProviderType|len\\(list\\(ProviderType|members in /home/manta/source/repos/manta/trading-data/test"
  - "grep openapi\\.json|dump_openapi in /home/manta/source/repos/manta/trading-data/test"
  - "grep INDX|\"INDEX\"|EodhdType\\.INDEX|\\bindex\\b.*type|type.*INDEX in /home/manta/source/repos/manta/trading-data/test"
  - "grep fetch_v1_universe|rebuild import|from manta_trading.data.universe.rebuild in /home/manta/source/repos/manta/trading-data/test"
  - "list_files test/**/test_provider_types.py in ."
  - "grep _INSTRUMENT_SQL|SymbolDetail|trading_calendar_id|close_only|\"delisted_at_eodhd\"|keys\\(\\) ==|== \\{\"symbol\" in /home/manta/source/repos/manta/trading-data/test"
  - "grep symbols/\\{|/api/v1/symbols/|SymbolDetail|assert .*keys|== \\{$|\"active\"|delisted_at_eodhd|index in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_symbols.py"
  - "grep len\\(|ProviderType|== \\{|members|POLYGON|EODHD in /home/manta/source/repos/manta/trading-data/test/unit/test_provider_types.py"
  - "grep INDEX|INDX|eodhd_type|index in /home/manta/source/repos/manta/trading-data/test/integration/data/test_symbol_list_update.py"
  - "grep fetch_indx|INDX|INDEX|index in /home/manta/source/repos/manta/trading-data/test/integration/symbol_list_support.py"
  - "grep CREATE TABLE IF NOT EXISTS instruments|ALTER TABLE instruments|CHECK \\(.*(asset_class|venue|eodhd_exchange|eodhd_type)|asset_class IN|venue IN|eodhd_exchange IN|ux_instruments|UNIQUE.*canonical_id in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep def pull|\"1d\"|granularity.*1d|iter_active_instruments|_do_daily_symbol in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep def _same_company|def correct_daily_bars|def price_level|class TradedBarsClient|def fetch\\b|async def fetch\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files {test/load/test_167_data_status_nfr.py,docs/api/reference.md,docs/api/agents.md,docs/api/openapi.json,CHANGELOG.md,README.md,project-documents/user/reference/daily-price-quality.md,project-documents/user/runbooks/100-production-operations.md,.github/workflows/*.yml,.github/workflows/*.yaml} in ."
  - "grep load|pytest|services:|postgres|timescale|MT_TIMESCALE in /home/manta/source/repos/manta/trading-data/.github/workflows/ci.yml"
  - "grep def _eodhd_type_check_sql|ALLOWED|EodhdType in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep fetch_indx|SymbolListSource|_load_instruments|active|MAX_DELIST|delist|refuse|fraction in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/symbol_list_update.py"
  - "grep @data_app\\.command|def pull|@.*command\\(.*pull|name=\"pull\"|\"pull\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
  - "grep \\.INDX|GSPC|\"INDEX\"|eodhd_type|universe in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep \\.INDX|GSPC|VIX in /home/manta/source/repos/manta/trading-data/config"
  - "grep eodhd|polygon|provider|ProviderType|assert|raise in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/calendar_reconcile.py"
  - "grep \"id\": \"0(7[8-9]|8[0-9]) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep ends_at|len\\(MIGRATIONS\\)|== 08[0-9]|== 07[0-9]|\"08[0-9]\"|080|081 in /home/manta/source/repos/manta/trading-data/test"
  - "grep def read_history_weeks|decompress|timescaledb\\.max_tuples|max_tuples_decompressed in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep fetch_indx\\(|INDX|INDEX|index|eodhd_type in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/symbol_list_daily.py"
  - "grep fetch_indx\\( in /home/manta/source/repos/manta/trading-data"
  - "grep universe|INDX|index in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_data_pull.py"
  - "list_files .git/worktrees/* in ."
  - "grep delisted_at_eodhd|INDEX|\"index\"|INDX in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health.py"
  - "grep for .* in ProviderType|in ProviderType\\b|PROVIDER_LIMITS|_PROVIDER_RATE|RateLimit\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
sectionsInDocument: 20
sectionsCovered: 20
effort: xhigh
turns: 74
promptTokens: 3869355
cachedTokens: 3650513
cacheWriteTokens: 218790
completionTokens: 165584
durationSeconds: 666.7
costUsd: 0.660036
costBasis: provider
runId: run-20261231-p5-1518ed2a
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "The indexes cutover never writes the report that Task 27 requires"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:210-219"
  - id: F002
    severity: concern
    category: error-handling
    summary: "A failing index step leaves every daily timer held"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:216-217"
  - id: F003
    severity: concern
    category: sequencing
    summary: "Step 6 would take the Polygon lock a second time"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:211,216"
  - id: F004
    severity: concern
    category: data-safety
    summary: "Overwritten index bars are not saved, so `--undo` cannot restore them"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:136,212,219"
  - id: F005
    severity: concern
    category: scope
    summary: "`mt data pull 1d --universe` and `--list` would send index rows to EODHD"
    location: "src/manta_trading/cli/commands/data.py:2519"
  - id: F006
    severity: concern
    category: code-mismatch
    summary: "Accepting the index providers in `calendar_reconcile` would create gap rows the design forbids"
    location: "src/manta_trading/data/gaps/calendar_reconcile.py:59"
  - id: F007
    severity: concern
    category: structure
    summary: "Commit markers after every task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:56,66,77,85,98,105,114,128,149,168,179,194,206,228,241,259,268"
  - id: F008
    severity: concern
    category: proportionality
    summary: "Tasks 22a and 22b are each too large for one task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:130-168"
  - id: F009
    severity: concern
    category: proportionality
    summary: "Task 25 is too large, and its dry-run has no test"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:208-228"
  - id: F010
    severity: concern
    category: clarity
    summary: "The Phase 7 cutover command is ambiguous"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:272"
  - id: F011
    severity: concern
    category: ci
    summary: "The load test that gates the NFR is not wired into CI"
    location: ".github/workflows/ci.yml:21"
  - id: F012
    severity: note
    category: clarity
    summary: "Task 14 makes four Cboe fixtures; Task 18 names three"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:52,94"
  - id: F013
    severity: note
    category: clarity
    summary: "`^TNX` is listed without the `.INDX` suffix the other index symbols carry"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:70,74"
  - id: F014
    severity: note
    category: clarity
    summary: "Volume 0 for indexes is stated only for Polygon"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:82"
  - id: F015
    severity: note
    category: error-handling
    summary: "The provider lookup must fail for an index missing from `sources.yaml`"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:138"
  - id: F016
    severity: note
    category: clarity
    summary: "\"Common stocks\" is not defined in Task 21"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:119"
  - id: F017
    severity: note
    category: test-coverage
    summary: "Existing tests that the new names change are covered by the file-1 rule"
    location: "test/unit/test_provider_types.py:21"
  - id: F018
    severity: note
    category: error-handling
    summary: "`TradedBarsClient.fetch` drops `_old` symbols without a sign"
    location: "src/manta_trading/data/adjustment/traded_bars.py:55"
  - id: F019
    severity: note
    category: edge-case
    summary: "An index with no stored bars has no last bar to write as `delisted_date`"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:215,222"
  - id: F020
    severity: note
    category: clarity
    summary: "Task 23b gives no rule for when the readers never answer"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:184-189"
  - id: F021
    severity: note
    category: structure
    summary: "Task 24 does not say where the `indexes` health row is called"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:200"
  - id: F022
    severity: note
    category: clarity
    summary: "The `get_symbol` comment says something a little different from Task 24's paraphrase"
    location: "src/manta_trading/api_server/routes/symbols.py:137"
  - id: F023
    severity: note
    category: clarity
    summary: "Constants are named without their units"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:172"
  - id: F024
    severity: note
    category: unverified
    summary: "The project state says file 1 is done, and this clone cannot show that"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:11-14"
  - id: F025
    severity: pass
    category: test-coverage
    summary: "Every stage-2 and stage-3 test case in the design is covered by a test bullet"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:713-757"
  - id: F026
    severity: pass
    category: code-mismatch
    summary: "Named code exists and matches what the tasks say"
    location: "src/manta_trading/data/adjustment/price_check.py:196"
---

# Review: tasks — slice 195

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The indexes cutover never writes the report that Task 27 requires

Task 27 refuses unless `require_passed("indexes")` (line 246). File 1's Task 12a says every cutover ends by writing its report with PASS or FAIL (`-1.md:287`), and the design says the same (slice design lines 555-558). Task 25's own steps (lines 211-217) never write it, so the fill refuses forever. Add a step, through `cutover_195_common.py`, that writes the `indexes` report.

### [CONCERN] A failing index step leaves every daily timer held

Task 22a says the step "raises at the end and names what failed" (line 134) when a source fails. Step 6 runs that step, and Step 7 (restart services, release timers) has no "also after an error", although file 1's Task 12b Step 7 has it (`-1.md:306`). A Cboe outage during the cutover would stop the stock bars, the price check and the accuracy check until someone reruns the script, and the rerun hits the same failing source. Mark Step 7 as running after an error, or have Step 6 report a source failure without raising.

### [CONCERN] Step 6 would take the Polygon lock a second time

Step 1 takes the Polygon lock. Task 22b wires the index step "inside polygon_session" (line 153), and the design says every cutover script goes through `polygon_session` (slice design lines 230-232). If Step 6 calls the daily pass, or anything else that opens `polygon_session`, the script finds its own lock on the second connection and stops. The task should say that Step 6 runs the index step with the client that Step 1's session opened.

### [CONCERN] Overwritten index bars are not saved, so `--undo` cannot restore them

Task 22a writes "the sessions after its last stored bar and the re-read ones ... if missing or changed" (line 136), so the last five EODHD bars of each kept index are replaced in Step 6. Step 2 saves only flags and end dates (line 212), and `--undo` restores flags, dates and state rows (line 219). The design's own table has the same gap (slice design line 564). Save the rows that Step 6 will replace to `/data/backup/` before the write, and have `--undo` write them back. Otherwise, state in the task that these bars are not restored and why.

### [CONCERN] `mt data pull 1d --universe` and `--list` would send index rows to EODHD

The universe selector reads every active `instruments` row, `SELECT symbol FROM instruments WHERE delisted_at_eodhd = FALSE AND delisted_date IS NULL`. That includes the kept indexes and, after Task 15, the 12 `.CALC` rows. Task 22b says only that `pull 1d` "refuses an index" (line 158). It does not say whether `--universe` refuses the whole run or skips index rows, or what `--list` does. No pull test is listed (lines 159-163). Name the choice and add a test that runs the universe selector with an index row.

### [CONCERN] Accepting the index providers in `calendar_reconcile` would create gap rows the design forbids

`_PROVIDERS` is "whose rows are read" (line 60). Reconciliation reads the `acquisition_state` rows of those providers (lines 229-234, 258-264). On a date that becomes a session, it gives a gap row to a symbol with no bar there (docstring lines 20-21). Task 15 says "accept them in calendar_reconcile.py" (line 60) without saying whether the index providers join this list. If they do, a Treasury bond holiday on a trading day, or a Cboe index with no value, gets a gap row, and D5 says none may exist until a later value is stored (slice design lines 382-383). Say whether the index providers join the list, and if they do, what keeps them out of the gap-row path.

### [CONCERN] Commit markers after every task

There are 17 markers, one after each task from 14 to 28. Your criterion asks for markers at working, tested points, not after every task. File 1 sets one marker per task (`-1.md:67`), so this is a conflict to decide. If the convention stays, the markers still have to fall at the design's stage ends. Keep markers after 22b (the index switch), 25 (stage 2 ends) and 28 (stage 3 ends). Tasks 17, 19 and 20 are effort 1 with one write step each and can merge into Task 18's commit.

### [CONCERN] Tasks 22a and 22b are each too large for one task

Task 22a has six behaviour bullets (every source, failure isolation, the `eodhd` guard, the per-index transaction, the provider name, `PROVIDER_HOLE`) and eight test bullets at effort 3. The per-index writer (transaction, gap rows, state row, `close_only_from`) and the step (six sources, isolation, guard) can be separate tasks. Task 22b combines the wiring, the removal from five code paths across about eight files, the purge of test files, and the `pull` change, at effort 3. Split both. The commit points can stay as they are.

### [CONCERN] Task 25 is too large, and its dry-run has no test

Task 25 has seven steps, a dry-run, an undo, four test bullets, four documents, and the closing checks, at effort 3. The undo and its tests can be a task of their own. The dry-run promises to write nothing on production (line 218), and no test covers that. Add one: the dry run prints the counts, and the database is the same afterwards.

### [CONCERN] The Phase 7 cutover command is ambiguous

"then without it, `sudo mt-run data health`" can be read as skipping the cutover itself. Write the commands on separate lines: the script with `--dry-run`, then the script alone, then `sudo mt-run data health`, and say where each runs.

### [CONCERN] The load test that gates the NFR is not wired into CI

The design restates the 3.9 s NFR (slice design lines 629-630), and `test/load/test_167_data_status_nfr.py` exists. CI runs only `pytest test/unit -m "not database"`. Tasks 25 and 28 run the load test by hand. File 1 says this gate is "by hand and not in CI" (`-1.md:68`), which is explicit, but no task wires a gate, so a later change to the status read goes unnoticed. Add a CI job with a database service, or record in the design that the manual run is the only gate.

### [NOTE] Task 14 makes four Cboe fixtures; Task 18 names three

Task 14 cuts VIX, SPX, DJX and TNX. Task 18's test says "The three fixtures". Say which fixtures the test uses.

### [NOTE] `^TNX` is listed without the `.INDX` suffix the other index symbols carry

Every EODHD index symbol in `build_upsert_rows` is `code.INDX` (`src/manta_trading/data/universe/rebuild.py:165`). The API's own path `^TNX` (design line 385) suggests the stored symbol is `^TNX`, but Task 16 should say which, because the loader key and its test depend on it.

### [NOTE] Volume 0 for indexes is stated only for Polygon

Design D5 says every index has volume 0 (slice design line 370). Task 17 states it. Tasks 18 and 19 do not, so their bars could carry the source's volume. Add the rule to the loader or to both readers.

### [NOTE] The provider lookup must fail for an index missing from `sources.yaml`

Ended indexes keep their `eodhd` state rows. Task 5's function returns `eodhd` for any index, and Task 22a says to name the provider "from sources.yaml". For an index not in the file, the lookup should raise. A fallback to `eodhd` is the silent default the project rules forbid.

### [NOTE] "Common stocks" is not defined in Task 21

The design defines common stocks by `eodhd_type` = `Common Stock` (slice design line 452), and ETFs as a separate type. Task 21 and its test "an ETF and an index are not counted" depend on that value, so name it.

### [NOTE] Existing tests that the new names change are covered by the file-1 rule

`test_has_four_members` pins `len(ProviderType) == 4`, which becomes 8 after Task 15. `test_symbol_detail_available_empty` (`test/unit/api_server/test_symbols.py:72-81`) builds `SymbolDetail` without the new field, so Task 24 breaks it unless `close_only_from` has a default. Both are mechanical updates that the file-1 rule covers (`-1.md:71`), so they are not findings. Name them in Tasks 15 and 24 so they are not missed.

### [NOTE] `TradedBarsClient.fetch` drops `_old` symbols without a sign

Task 26 says `_old` symbols are "left out and counted" (line 236). `fetch` already filters them silently, so the report must count them from its own symbol list, not from `fetch`'s result.

### [NOTE] An index with no stored bars has no last bar to write as `delisted_date`

Step 5 writes the last bar as `delisted_date`, and the test requires every ended index to have one. An index with no bars has no such date. This is not normal use, so it is a note. Say what the step writes for such an index, or that it stops and names it.

### [NOTE] Task 23b gives no rule for when the readers never answer

The Context Summary (line 44) says the API's own log decides when no answer comes, and the design names the indexes the API asked for in the last 30 days (slice design lines 384-385). Task 23b's steps do not mention the log. Add one line that says so.

### [NOTE] Task 24 does not say where the `indexes` health row is called

The design says `cli/commands/health.py` calls the new rows in stage 2 (slice design line 108). Task 24 says only "Add the health row". Say it is called from `health.py`, as file 1's Task 11 does.

### [NOTE] The `get_symbol` comment says something a little different from Task 24's paraphrase

The comment (lines 137-139) says the response shape is unchanged and `docs/api/openapi.json` must show no diff for this route. Task 24 (line 198) calls it "the comment that says the schema must not change". The intent matches. Quote the actual text, so the implementer deletes the right sentence.

### [NOTE] Constants are named without their units

`INDEX_CLOSE_AGREES` is a relative tolerance (0.05 %, slice design line 351), and `INDEX_YIELD_AGREES` is in points. The task gives neither unit. The constant's comment in `constants.py` should say which.

### [NOTE] The project state says file 1 is done, and this clone cannot show that

The slice branch does not exist in this clone (only `main`). File 1's frontmatter says `not_started`. None of the file-1 artifacts this file builds on are in the working tree: `src/manta_trading/api/polygon.py`, `data/polygon_session.py`, `data/adjustment/split_store.py`, `scripts/cutover_195_common.py`, `scripts/cut_195_fixtures.py`, `cli/commands/health_daily_sources.py`. Confirm the claim on the slice branch before this file starts.

### [PASS] Every stage-2 and stage-3 test case in the design is covered by a test bullet

Checked each line against Tasks 18, 20, 22a, 22b, 24, 25 and 27. Covered: the Cboe cases (one session behind, two sessions early, another header), the missing currency, the index missing for three sessions, the Treasury holiday, the cutover killed and rerun, the repeated hole fill, the symbol list after stage 2, and the pass before the cutover. The stage 1 and stage 4 lines belong to other files.

### [PASS] Named code exists and matches what the tasks say

Checked against the code: `fetch_indx` is called only where Task 22b says (`rebuild.py:137` and the client). `iter_active_instruments` (`data/acquisition/symbols.py:33`) and `pending_daily_symbols` (`daemon/daily.py:223`) have no type filter today. `_load_instruments` (`symbol_list_update.py:216`) has none either, and `diff_symbol_list` marks any existing row absent from the list as delisted (`symbol_list_diff.py:86-89`), which is the reason Task 22b gives. `_INSTRUMENT_SQL` (`symbols.py:65`) is read by position (`symbols.py:176-185`). `_same_company` and `correct_daily_bars` (`price_level.py:115`, `:65`) match Task 26. `read_history_weeks` exists (`alpaca_minutes/plan.py:106`). The last migration is 080 (`minute.py:3147`). The decompression limit that Task 27 lifts is set at `price_check.py:196`. `pyyaml` is a dependency, and hatchling packages the whole source directory, so Task 16's wheel check is meaningful.

### Run Digest

- Response length: 25160 chars
- Response is newline-free: no
- Tool calls made: 73
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 74
- Tokens — prompt / cached / cache write / completion / reasoning: 3869355 / 3650513 / 218790 / 165584 / not computed
- Duration: 666.7 s
- Cost: $0.66 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 26
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 26
- Finding-shaped matches — surviving validation: 26
