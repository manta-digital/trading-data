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
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 304a5723bbeefbeac75176e433ab0538ca0fde85
reviewedBlob: d0fdb80b41c1e61aa06f8302a32c23e41a66b3c3
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 67
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md"
    chars: 27802
    sha256: fc1ebdd66e83ee3b4e2a6253cb0294cd42c160d05cae07467d9f291e3c18930c
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 60178
    sha256: a566c60c938888b43a0cf1c8c3da144371af0f2d4be123a8917eb193ec2b32f3
    whole: true
filesRead:
  - ".git/worktrees/trading-data-api/gitdir"
  - ".git/worktrees/trading-data-par/gitdir"
  - ".git/worktrees/trading-data-api/HEAD"
  - ".git/worktrees/trading-data-par/HEAD"
  - "src/manta_trading/data/universe/symbol_list_diff.py"
  - "src/manta_trading/data/universe/symbol_list_update.py"
  - "src/manta_trading/data/universe/move_history.py"
  - "src/manta_trading/data/base/instrument_registry.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/data/universe/reused_tickers.py"
  - "src/manta_trading/data/universe/symbol_list_outcome.py"
  - "src/manta_trading/cli/commands/symbol_list.py"
  - "src/manta_trading/data/universe/symbol_list_daily.py"
  - "src/manta_trading/cli/commands/data.py"
  - "test/unit/universe/test_universe_upsert_rows.py"
  - "src/manta_trading/data/universe/symbol_list_report.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "src/manta_trading/data/quality/polygon_daily.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
searches:
  - "list_files project-documents/user/tasks/195-tasks* in ."
  - "list_files src/manta_trading/**/migrations/*.py in ."
  - "grep with_exchange|EODHD_INDEX_EXCHANGE|EODHD_US_EXCHANGE in /home/manta/source/repos/manta/trading-data"
  - "list_files {scripts/cut_195_fixtures.py,test/fixtures/polygon/README.md,project-documents/user/runbooks/100-production-operations.md,test/load/test_167_data_status_nfr.py,test/integration/symbol_list_support.py,test/quote_support/seed.py,src/manta_trading/api/polygon.py,src/manta_trading/data/polygon_session.p\u2026 in ."
  - "list_files scripts/cut_195_fixtures.py in ."
  - "list_files test/fixtures/polygon/** in ."
  - "list_files src/manta_trading/**/polygon*.py in ."
  - "list_files src/manta_trading/**/{polygon_session,split_store,market_days,exchange_codes,ticker_changes,polygon_symbols,merge_history,alpaca_data}.py in ."
  - "grep Task 45b|Task 7\\b|Task 8a|Task 1 of file 1 in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "list_files .git/worktrees/*/gitdir in ."
  - "grep Task 7|Task 8a|Task 1\\b in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep Task 45b|45b in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "list_files **/polygon_session.py in /home/manta/source/repos/manta"
  - "grep 195 in /home/manta/source/repos/manta/trading-data/.git/packed-refs"
  - "list_files refs/heads/** in /home/manta/source/repos/manta/trading-data/.git"
  - "grep cut_195_fixtures|test/fixtures/polygon|api/polygon\\.py|polygon_session|split_store|from_polygon_symbol|sessions_between|market_days in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep cut_195_fixtures|test/fixtures/polygon|api/polygon\\.py|polygon_session|split_store|from_polygon_symbol|sessions_between in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep sessions_between|def from_polygon_symbol|class TradingCalendar in /home/manta/source/repos/manta/trading-data/src"
  - "grep PendingTicker|RefusedTicker|RefusalReason|DEADLINE_ERROR_TYPE|PROVIDER_ERRORS|eodhd_symbol_list_client|reused_tickers|new_twins|twin_base|twin_row|redact_token|_validate_credentials|populate.delisted|fetch_v1_universe|filter_v1_universe|TestFilterV1Universe|_load_instruments|parse_detail|_make_moves\u2026 in /home/manta/source/repos/manta/trading-data/src"
  - "grep PendingTicker|RefusedTicker|RefusalReason|DEADLINE_ERROR_TYPE|reused_tickers|twin_base|new_twins|twin_row|redact_token|_validate_credentials|populate_delisted|fetch_v1_universe|filter_v1_universe|eodhd_symbol_list_client|TestFilterV1Universe|_row\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep _INSERT_INSTRUMENT_SQL|_REFRESH_SQL|_MARK_DELISTED_SQL|def insert_instrument_rows|def apply_symbol_list_changes|delisted_date|figi|cik in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/instrument_registry.py"
  - "grep SYMBOL_LIST_UPDATE_DAEMON_BUDGET|SYMBOL_LIST_MAX_DELIST_FRACTION|ROUNDED_PRICE_OFF|FIRST_RUN_REUSE_DAYS|LISTING_END_NEAR_SESSIONS|SYMBOL_LIST in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep ROUNDED_PRICE_OFF|FIRST_RUN_REUSE_DAYS|LISTING_END_NEAR_SESSIONS|class PolygonLock|PolygonSessionLock|polygon_session.*Error|LockHeld in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep PendingTicker|RefusedTicker|RefusalReason|DEADLINE_ERROR_TYPE|reused_tickers|symbol_list_outcome|symbol_list_report in /home/manta/source/repos/manta/trading-data/test"
  - "grep def _row|def row|_row\\( in /home/manta/source/repos/manta/trading-data/test/integration/api_server"
  - "grep populate.delisted|populate-delisted|filter_v1_universe|TestFilterV1Universe|eodhd_symbol_list_client|reused_tickers in /home/manta/source/repos/manta/trading-data"
  - "grep insert_instrument_rows|apply_symbol_list_changes|build_upsert_rows|run_symbol_list_update|run_for_daily_pass|symbol_list_hook|run_instruments_update in /home/manta/source/repos/manta/trading-data"
  - "grep def test_|foreign_canonical|type_and_exchange_changes|split_moves_the_instrument_row|parse_update_report_reads_the_real_report_layout|_settings|eodhd_api_key in /home/manta/source/repos/manta/trading-data/test"
  - "grep polygon_session|POLYGON_LOCK_KEY|held|LockHeld|application_name in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep migration 08[0-9]|08[0-9]_|Migration 08[0-9]|083|084 in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep LISTING_END_NEAR_SESSIONS|FIRST_RUN_REUSE_DAYS|ROUNDED_PRICE_OFF in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep def sessions_between|class Session\\b|class Session\\(|def sessions_between in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/trading_calendar.py"
  - "grep TickerMove\\(|MoveKind|twin_row|project_moves|_move_instrument|counts_line|added=|parse_detail in /home/manta/source/repos/manta/trading-data/test"
  - "grep added=|moved=|counts_line|parse_detail|renamed|split at in /home/manta/source/repos/manta/trading-data/test"
  - "grep OutOfPopulatedRangeError|populated span|def _populated|MIN_SESSION|first_session|populated_span|def populated in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/trading_calendar.py"
  - "grep TestEodhdType|class TestEodhdType|class TestFilterV1Universe in /home/manta/source/repos/manta/trading-data/test/unit/universe/test_eodhd_classification.py"
  - "grep trading_sessions|1990|2000|2016|2010|bounds in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/nyse_session_bounds.py"
  - "grep SESSION_(POPULATION|START|FLOOR|HORIZON)|POPULATE_FROM|populate_from|first_populated|SESSIONS_FROM|sessions_from\\s*=|_FIRST_SESSION|NYSE_SESSIONS_START in /home/manta/source/repos/manta/trading-data/src"
  - "grep (?i)(populat\\w*|seed\\w*|extend\\w*) .{0,40}(19[0-9]{2}|200[0-9]|201[0-9])-01-01|date\\((19[0-9]{2}|200[0-9]|201[0-9]),\\s*1,\\s*1\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep (?i)(sessions?|calendar).{0,60}(from|since|back to|starts? (in|at|on)) (19[0-9]{2}|200[0-9]|201[0-9]|2020)|NYSE_SESSION|nyse.*(first|start) in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep START_DATE|START_YEAR|first_year|SEED_START|seed_start|START_SESSION|_START\\s*[:=]\\s*(date\\(|\\d{4})|range\\(\\s*(19|20)\\d\\d in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep (?i)(nyse|xnys).{0,80}(start|from|since).{0,30}(19[0-9]{2}|200[0-9]|201[0-9]|2020)|(19[0-9]{2}|200[0-9]|201[0-9])-01-01.{0,40}(nyse|xnys) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep symbol.list|symbol_list|_update_symbol_list|run_symbol_list_update|hook in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
sectionsInDocument: 14
sectionsCovered: 14
effort: xhigh
turns: 68
promptTokens: 4832365
cachedTokens: 4551433
cacheWriteTokens: 280880
completionTokens: 179053
durationSeconds: 711.5
costUsd: 0.794181
costBasis: provider
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: existing-code
    summary: "Task 33a keeps the gap clamp and `first_data_date` on the stored row, which becomes `X_old`"
    location: "src/manta_trading/data/universe/move_history.py:288-308"
  - id: F002
    severity: concern
    category: cross-reference
    summary: "Task 31 says Task 34a switches the `symbol_list_outcome.py` import; Task 34a does not"
    location: "src/manta_trading/data/universe/symbol_list_outcome.py:15-19"
  - id: F003
    severity: concern
    category: wiring
    summary: "The daily-pass hook gets no Polygon client, so Task 34b cannot wire it as written"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:529-532"
  - id: F004
    severity: concern
    category: wiring
    summary: "The hook still gates on the EODHD key"
    location: "src/manta_trading/cli/commands/symbol_list.py:49-59"
  - id: F005
    severity: concern
    category: error-handling
    summary: "Task 34b does not map the Polygon lock error to exit code 2"
    location: "src/manta_trading/cli/commands/symbol_list.py:106-117"
  - id: F006
    severity: concern
    category: existing-code
    summary: "Task 34d's claim that only `reused_tickers.py` reads `twin_base` is wrong"
    location: "src/manta_trading/data/universe/symbol_list_diff.py:48-51"
  - id: F007
    severity: concern
    category: sequencing
    summary: "Task 32 returns merges and ticker changes before the move kinds exist"
    location: "src/manta_trading/data/universe/move_history.py:43-50"
  - id: F008
    severity: concern
    category: existing-code
    summary: "Two constants Task 32 relies on are not in the code and no task creates them"
    location: "src/manta_trading/constants.py"
  - id: F009
    severity: concern
    category: error-handling
    summary: "`delisted_date` can raise for an end date before the calendar's populated span"
    location: "src/manta_trading/data/base/trading_calendar.py:296-304"
  - id: F010
    severity: concern
    category: proportionality
    summary: "Task 34b is too large for one task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:169-191"
  - id: F011
    severity: note
    category: scope
    summary: "Task 34a does not say where its new IDs come from"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:161"
  - id: F012
    severity: note
    category: existing-code
    summary: "Task 30's reason for a separate ID write is wrong"
    location: "src/manta_trading/data/base/instrument_registry.py:59-68"
  - id: F013
    severity: note
    category: test-coverage
    summary: "Task 31's round-trip test is ambiguous and fails for a class-P share"
    location: "src/manta_trading/data/quality/polygon_daily.py:112-114"
  - id: F014
    severity: note
    category: test-coverage
    summary: "Task 34c may break `test_health_symbol_list.py`, which no task names"
    location: "test/unit/cli/commands/test_health_symbol_list.py:19"
  - id: F015
    severity: note
    category: sequencing
    summary: "Task 35's dry run takes the Polygon lock and has no retry"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:217"
  - id: F016
    severity: note
    category: dependency
    summary: "Task 29 reads a daily comparison file that may not exist yet"
    location: "unverified"
  - id: F017
    severity: note
    category: proportionality
    summary: "Task 32 is large, though cohesive"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:88-113"
  - id: F018
    severity: note
    category: scope
    summary: "Task 33a's test-update wording is unclear"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:135"
  - id: F019
    severity: pass
    category: existing-code
    summary: "Importers of the exchange constants and the reused-ticker types match Tasks 30 and 32"
    location: "src/manta_trading/data/universe/move_history.py:31"
  - id: F020
    severity: pass
    category: test-coverage
    summary: "The `_row` helpers that Task 30 updates exist, and no test pins a whole dict"
    location: "test/integration/api_server/test_apply_symbol_list_changes.py:17"
  - id: F021
    severity: pass
    category: sequencing
    summary: "Migration numbering is consistent across the four files"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:67"
---

# Review: tasks — slice 195

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 33a keeps the gap clamp and `first_data_date` on the stored row, which becomes `X_old`

`_move_instrument` runs the SPLIT branch against `old["instrument_id"]`, the stored row. Under the new rule (task file lines 122–123) that row becomes `X_old`, and the new `X` row must carry `first_data_date`. As written, lines 288–294 set `first_listing_date` to NULL and `first_data_date` on the stored row, now `X_old`. Lines 295–308 read that same row's `first_data_date` to clamp `X`'s gap rows. So `X_old`'s `first_data_date` changes, which Task 33a's own test (line 131) forbids, and the new `X` row keeps NULL. Line 123 says "clamped to that date as today", which does not say the read and write move to the new row. Name the new row as the source of both.

### [CONCERN] Task 31 says Task 34a switches the `symbol_list_outcome.py` import; Task 34a does not

Task 31 (line 79) ends with "Task 34a switches the import." Task 34a's bullets (lines 160–167) have no such step. Task 34b (line 172) is the task that names `PROVIDER_ERRORS` from Task 31. The import from `eodhd_symbol_list_client` is still live until 34b. Move the switch into 34b and correct line 79.

### [CONCERN] The daily-pass hook gets no Polygon client, so Task 34b cannot wire it as written

`symbol_list_hook` is built in `data.py:1668` and returns a `partial` (`symbol_list.py:28-63`). The runner calls it with no arguments (`runner.py:532`). Task 34b (line 177) says the hook gets "the client of the pass's `polygon_session`", but not how. If the hook opens `polygon_session` itself, the call fails: the pass already holds `POLYGON_LOCK_KEY` (file 1, Task 4), and a session lock on a second connection conflicts with it. Task 34b must say how the client reaches the callable and how the hook's signature changes.

### [CONCERN] The hook still gates on the EODHD key

`symbol_list_hook` returns None unless `settings.eodhd_api_key` is set (lines 49–53), and passes that key on (line 59). `run_for_daily_pass` then builds `EodhdSymbolListClient(api_key)` (`symbol_list_daily.py:67`). Task 34b (lines 177, 190–191) does not mention the gate. With only Polygon's key set, the daily pass would skip the list with a warning and nothing else. Name the gate and the key it passes as Polygon's. `test/unit/cli/commands/test_symbol_list_hook.py:13,32` pins the old key.

### [CONCERN] Task 34b does not map the Polygon lock error to exit code 2

`run_instruments_update` catches only `SymbolListLockHeldError` and returns `EXIT_LOCK_HELD` (lines 115–117). Task 34b keeps "the exit codes of the command" (line 177) and requires "the lock held: it names the holder" (line 189). The lock is now `polygon_session`'s (file 1, Task 4), which raises a different error that neither file names. As written, a held lock would surface as a traceback, not exit 2. Name the error and map it. `test/integration/data/test_symbol_list_cli.py:109` pins exit 2.

### [CONCERN] Task 34d's claim that only `reused_tickers.py` reads `twin_base` is wrong

Task 34d (line 205) says `new_twins` and `twin_base` are read only by `reused_tickers.py` and its tests. `diff_symbol_list` reads `twin_base` at line 80 to fill `new_twins`. `_left_alone_symbols` reads it at line 122 to keep a new twin of an untouched ticker out of both lists. Deleting `twin_base` as written breaks the diff. The task needs to say how `untouched` is decided once twins are gone.

### [CONCERN] Task 32 returns merges and ticker changes before the move kinds exist

Task 32's output (line 90) includes "ticker changes, merges". `MoveKind` has only `RENAME` and `SPLIT`. Task 33a adds `TICKER_CHANGE` (line 118) and Task 33b adds `MERGE` (lines 137–146), so Task 32 cannot return those outputs, and its tests (lines 103–105, NXTC to AVRX and the chain of three) cannot name them as written. Move the kinds into Task 32, or move the output type out of 33a and 33b.

### [CONCERN] Two constants Task 32 relies on are not in the code and no task creates them

Task 32 (line 94) says "Both are constants in `constants.py`". `FIRST_RUN_REUSE_DAYS` and `LISTING_END_NEAR_SESSIONS` are absent from `constants.py`. Across the five task files, only file 3 mentions them. `ROUNDED_PRICE_OFF`, by contrast, is used in file 1 (line 297). Task 32's tests (lines 107–108) and Task 34b depend on the values. Say "add", and give the values from the design (30 days, 5 sessions).

### [CONCERN] `delisted_date` can raise for an end date before the calendar's populated span

Task 31 (line 77) computes `delisted_date` through `TradingCalendar.sessions_between`. That raises `OutOfPopulatedRangeError` when a bound falls outside `populated_span()` (lines 296–304). The first run reads the whole ended list (Task 34b, line 181), which reaches back many years, and Task 32's test at line 108 names a listing that ended in 2010. The task does not say what an end date before the span produces. The exception would fail the run (`symbol_list_update.py:137–146` closes it FAILED). I could not confirm the NYSE span's start from the code I can read. Say what happens outside the span, and test it.

### [CONCERN] Task 34b is too large for one task

Task 34b (effort 4) changes the decision-and-move loop, the deadline, the guard, the source, three callers in three modules, the command's key and lock path, the daily-pass session and the hook. It also adds 11 integration scenarios and updates six test files. Split it into two tasks: first, the update function on the Polygon source with its scenarios (lines 171–176, 181–187); second, the callers, the command's key and lock, and the hook (lines 177–178, 188–190).

### [NOTE] Task 34a does not say where its new IDs come from

Line 161 says IDs are stored "all through `apply_symbol_list_changes`", without a source. Task 32 is the only place decided IDs exist (line 90, "new IDs to store"). Undecided and pending tickers are protected only by `untouched` through `_left_alone_symbols` (`symbol_list_diff.py:114–125`), which the rewrite must keep. Say the IDs come from Task 32's decisions, never from the active listing for a ticker that was left alone.

### [NOTE] Task 30's reason for a separate ID write is wrong

Line 66 says `_REFRESH_SQL` "runs only for a changed name". It runs when name, type or exchange differs (`symbol_list_diff.py:138–148`), and its `IS DISTINCT FROM` covers all three (lines 66–67). A separate ID function is still needed for rows whose three values did not change, so only the stated reason is wrong.

### [NOTE] Task 31's round-trip test is ambiguous and fails for a class-P share

Line 81 says every fixture ticker "comes back unchanged from `from_polygon_symbol` and `to_polygon_symbol`". Read literally, `from_polygon_symbol(x) == x` cannot hold, because `from_polygon_symbol` changes `BRK.B`. The intent is `to_polygon_symbol(from_polygon_symbol(x)) == x`. Under the rule on line 76, a Polygon class-P share such as `XYZ.P` comes back as `XYZp`, so that round trip fails. Say which round trip is meant, and confirm the fixture has no `.P` class.

### [NOTE] Task 34c may break `test_health_symbol_list.py`, which no task names

That test pins the counts line through `parse_detail` (`COUNTS` at line 19, and lines 89 and 117). Task 34c (line 197) changes "counts of Polygon's rows" and does not say whether the counts line keeps its form. The rule on line 200 covers only `test_cutover_176.py`. If the counts line changes, this test breaks and no rule covers it. Keep the form, or name the test.

### [NOTE] Task 35's dry run takes the Polygon lock and has no retry

`instruments update` goes through `polygon_session` (design D1). A dry run that overlaps a daily firing is refused, and the refusal names the holder. Line 217 does not mention this. Say to run it between firings, or what to do when it is refused.

### [NOTE] Task 29 reads a daily comparison file that may not exist yet

Line 54 reads `/data/provider-compare/2026-12-31/polygon_symbols.json.gz`. The design (D9) writes that folder from a 13:20 UTC cron, and I could not read it from here. If it is missing, the active list can come from `fetch_active`, which Task 31 already provides (line 74). Say so.

### [NOTE] Task 32 is large, though cohesive

One pure module, about ten rules and thirteen test bullets. It is coherent, so this is a note. If it is split, the first-run ID rules (lines 92–95) make a natural first half.

### [NOTE] Task 33a's test-update wording is unclear

"The others only build the changed type" does not say what changes. Name it. If it is the `twin_row` to `holder_row` rename in `TickerMove(...)` construction, say so.

### [PASS] Importers of the exchange constants and the reused-ticker types match Tasks 30 and 32

`with_exchange` and the two constants are imported at `move_history.py:31`, `rebuild.py:22-24`, `index_symbols.py:30` and `seed.py:23`, the list Task 30 gives. No test calls `with_exchange`. `PendingTicker`, `RefusedTicker`, `RefusalReason` and `DEADLINE_ERROR_TYPE` are imported by `symbol_list_outcome.py:19`, `symbol_list_report.py:16-20`, `symbol_list_update.py:41-46` and the named tests, matching Task 32 (line 91).

### [PASS] The `_row` helpers that Task 30 updates exist, and no test pins a whole dict

`_row` is defined at `test_apply_symbol_list_changes.py:17` and `test_symbols_search.py:27`. Both feed `apply_symbol_list_changes`, which needs the three new keys once `_INSERT_INSTRUMENT_SQL` uses them. `test_universe_upsert_rows.py` reads single keys, so Task 30 breaks nothing there.

### [PASS] Migration numbering is consistent across the four files

File 1 line 67 reserves 081 to 084 and says the task that adds one updates the pinned count and last ID. Files 1, 2, 3 and 4 use 081, 082, 083 and 084 respectively. Task 30's migration 083 is covered by that rule.

### Run Digest

- Response length: 20077 chars
- Response is newline-free: no
- Tool calls made: 67
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 68
- Tokens — prompt / cached / cache write / completion / reasoning: 4832365 / 4551433 / 280880 / 179053 / not computed
- Duration: 711.5 s
- Cost: $0.79 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21
