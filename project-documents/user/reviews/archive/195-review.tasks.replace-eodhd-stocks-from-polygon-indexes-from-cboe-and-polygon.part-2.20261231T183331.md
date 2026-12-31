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
reviewedSha: 9dbfc20282fbe1b2cb728f8d33c918b67697bc91
reviewedBlob: 5832694a004e8fd926ba5c0de00aed22f02943ae
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 39
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md"
    chars: 20618
    sha256: 37652b333870213a9c3e65e4bf1e5e44bf50518da34bced56bb4ef90a6e224af
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 54782
    sha256: 311d091faf6d312dbf88136cb6372636959076c08442784a052a3f8a032299f3
    whole: true
filesRead:
  - "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "src/manta_trading/api_server/routes/symbols.py"
  - "src/manta_trading/providers/types.py"
  - "src/manta_trading/data/acquisition/symbols.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/data/universe/symbol_list_update.py"
  - "src/manta_trading/api_server/instrument_profiles.py"
  - "src/manta_trading/data/adjustment/price_level.py"
  - "src/manta_trading/data/universe/symbol_list_diff.py"
  - "test/unit/universe/test_symbol_list_diff.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
searches:
  - "list_files src/manta_trading/api/polygon.py in ."
  - "list_files scripts/cut*195* in ."
  - "list_files src/manta_trading/data/acquisition/index_bars/** in ."
  - "grep fetch_indx|iter_active_instruments|pending_daily_symbols|fetch_v1_universe|SymbolListSource|_INSTRUMENT_SQL|SymbolDetail|must not change|class ProviderType|_same_company|correct_daily_bars|read_history_weeks|ALPACA_SYMBOLS_PER_REQUEST|DAILY_REFRESH_TRAILING_SESSIONS|class TradedBarsClient|decompress\u2026 in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/market/schema/migrations/*.py in /home/manta/source/repos/manta/trading-data"
  - "list_files {scripts/dump_openapi.py,docs/api/openapi.json,docs/api/agents.md,docs/api/reference.md,CHANGELOG.md,test/load/test_167_data_status_nfr.py,src/manta_trading/cli/commands/indexes.py,src/manta_trading/cli/commands/health_daily_sources.py,src/manta_trading/universe/symbol_list_diff.py,src/manta_trading\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep INDEX|\\.INDX|\"INDX\"|eodhd_type.*INDEX in /home/manta/source/repos/manta/trading-data/test"
  - "grep CHECK|asset_class|venue|provider in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep INDEX|INDX in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep INDX|INDEX|fetch_indx|index in /home/manta/source/repos/manta/trading-data/test/unit/universe"
  - "grep INDX|INDEX|fetch_indx|\\bindex\\b in /home/manta/source/repos/manta/trading-data/test/integration/data /home/manta/source/repos/manta/trading-data/test/integration/symbol_list_support.py"
  - "grep def diff_symbol_list|delisted|existing|eodhd_type|eodhd_exchange|Exchange|\\.INDX|def _load_instruments|SELECT in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
  - "grep fetch_indx|INDX|indexes|index in /home/manta/source/repos/manta/trading-data/test/integration"
  - "grep provider|eodhd|polygon|'daily' in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/calendar_reconcile.py"
  - "grep package-data|package_data|PyYAML|pyyaml|\\[tool\\.hatch|\\[tool\\.setuptools|build-backend|include in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "grep ProviderType|_PROVIDERS|PROVIDER|providers =|DAILY_PROVIDER in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/calendar_reconcile.py"
  - "grep ProviderType|len\\(list\\(ProviderType|== 4|members in /home/manta/source/repos/manta/trading-data/test/unit/test_provider_types.py"
  - "grep 082|081|080|migration_count|len\\(MIGRATIONS|== 8\\d|LATEST|CHAIN in /home/manta/source/repos/manta/trading-data/test/unit/test_schema_migrations.py"
  - "grep def fetch|adjustment|class TradedBarsClient in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment/traded_bars.py"
  - "grep CREATE TABLE IF NOT EXISTS instruments|instruments \\(|NOT NULL in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep INDX|\\.INDEX|\"INDEX\"|'INDEX'|\\bindex\\b in /home/manta/source/repos/manta/trading-data/test"
  - "grep INDX|\"INDEX\"|'INDEX'|\\bINDEX\\b.*eodhd|eodhd_type.*INDEX|\\.INDX in /home/manta/source/repos/manta/trading-data/test"
  - "grep openapi.json|dump_openapi|openapi_json in /home/manta/source/repos/manta/trading-data/test"
  - "grep health_daily|\"stock bars\"|corporate actions|row names|EXPECTED_ROWS|_ROW_NAMES|row_names in /home/manta/source/repos/manta/trading-data/test"
  - "list_files project-documents/user/{runbooks/100-production-operations.md,reference/daily-price-quality.md,notes,slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md} in /home/manta/source/repos/manta/trading-data"
  - "grep iter_active_instruments\\(|granularity=\"minute\"|granularity='minute'|granularity=\\\"daily\\\" in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ALTER TABLE instruments|ADD COLUMN.*instruments|instruments.*SET NOT NULL|ADD COLUMN IF NOT EXISTS (name|eodhd_exchange|trading_calendar_id|delisted_at_eodhd|delisted_date) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep US_EQUITY_CALENDAR_ID\\b.*=|US_EQUITY_CALENDAR_ID:|US_EQUITY_CALENDAR_IDS\\s*=|US_EQUITY_CALENDAR_ID = in /home/manta/source/repos/manta/trading-data/src/manta_trading"
sectionsInDocument: 19
sectionsCovered: 3
sectionsNotCovered:
  - "Task 14: Real answers of the index sources (effort 2)"
  - "Task 15: Migration 082 and the provider names (effort 2)"
  - "Task 16: `sources.yaml` (effort 2)"
  - "Task 17: The Polygon index reader (effort 1)"
  - "Task 18: The Cboe reader (effort 2)"
  - "Task 19: The Treasury reader (effort 1)"
  - "Task 20: The dollar index (effort 1)"
  - "Task 21: Breadth (effort 3)"
  - "Task 22a: The index step (effort 3)"
  - "Task 22b: The daily pass uses it (effort 3)"
  - "Task 23: `mt data indexes check` and the final `sources.yaml` (effort 3)"
  - "Task 24: Tell the readers, the API and the health check (effort 3)"
  - "Task 25: The cutover of stage 2 (effort 3)"
  - "Task 26: The hole report (effort 3)"
  - "Task 27: Filling the holes (effort 3)"
  - "Task 28: Close stages 2 and 3 (effort 1)"
effort: xhigh
turns: 40
promptTokens: 2305655
cachedTokens: 2101476
cacheWriteTokens: 204149
completionTokens: 167480
durationSeconds: 662.9
costUsd: 0.57789
costBasis: provider
runId: run-20261231-p5-1518ed2a
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "Task 22b removes the index input to the symbol list but not the diff that would then delist every index"
    location: "src/manta_trading/data/universe/symbol_list_diff.py:86"
  - id: F002
    severity: concern
    category: existing-code
    summary: "Task 22b changes asserted behaviour in unit tests without noting it"
    location: "test/unit/universe/test_symbol_list_diff.py:54"
  - id: F003
    severity: concern
    category: sequencing
    summary: "The ended-index save runs after migration 082, not before"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:200"
  - id: F004
    severity: concern
    category: sequencing
    summary: "Task 24 asks readers for their indexes after Task 23 may already have removed one they need"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:174"
  - id: F005
    severity: concern
    category: coverage
    summary: "Task 19 omits the Treasury refusal policy"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:98"
  - id: F006
    severity: concern
    category: coverage
    summary: "Breadth is not recalculated for re-read sessions"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:41"
  - id: F007
    severity: concern
    category: correctness
    summary: "A missing DXY currency would be stored as a permanent hole, not as \"late\""
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:135"
  - id: F008
    severity: concern
    category: correctness
    summary: "The Cboe rule calls a one-session-behind file an error when our newest bar came from another source"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:93"
  - id: F009
    severity: concern
    category: correctness
    summary: "The `indexes` health row would name the ended indexes"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:188"
  - id: F010
    severity: concern
    category: size
    summary: "Task 24 bundles five separate deliverables"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:181"
  - id: F011
    severity: concern
    category: precondition
    summary: "Task 27 skips the stage 2 PASS gate that the design requires of the next stage's script"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:234"
  - id: F012
    severity: concern
    category: scope
    summary: "Task 27 limits the UNKNOWN verdict to active stocks, which the design does not do"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:236"
  - id: F013
    severity: concern
    category: commit
    summary: "Commit markers sit after every task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:54"
  - id: F014
    severity: concern
    category: existing-code
    summary: "The projectState gives the wrong end of the minute migration track"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:13"
  - id: F015
    severity: note
    category: wording
    summary: "The 12:35 wording does not say the index step also runs at 00:35"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:149"
  - id: F016
    severity: note
    category: tests
    summary: "No test for `mt data pull 1d` refusing an index"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:153"
  - id: F017
    severity: note
    category: correctness
    summary: "Volume 0 is stated only for the Polygon reader"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:87"
  - id: F018
    severity: note
    category: scope
    summary: "Task 16 leaves the file's path and entry count open"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:70"
  - id: F019
    severity: note
    category: wording
    summary: "Task 14's README line is unfinished"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:52"
  - id: F020
    severity: note
    category: wording
    summary: "The breakdown says the index step \"does not run\" before the cutover, but the body says it stops"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:40"
  - id: F021
    severity: note
    category: wording
    summary: "Task 23 calls `NCI`, `NQROBO` and `NQEM` \"known\" although their causes are not found"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:173"
  - id: F022
    severity: note
    category: tests
    summary: "Refusal paths and `--dry-run` lack tests"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:206"
  - id: F023
    severity: note
    category: coverage
    summary: "No test covers the list endpoint's ended-index behaviour, or the load test's ended indexes"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:189"
  - id: F024
    severity: note
    category: tests
    summary: "Task 15's provider names and their acceptance in `calendar_reconcile.py` have no test"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:58"
  - id: F025
    severity: note
    category: wording
    summary: "\"Compare with Task 1\" refers to a task in another file"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-2.md:214"
  - id: F026
    severity: pass
    category: coverage
    summary: "Every stage 2 and stage 3 test case in the design has a covering task test"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:690-721"
  - id: F027
    severity: pass
    category: existing-code
    summary: "References to file 1 and to existing code resolve"
    location: "src/manta_trading/api_server/routes/symbols.py:65"
---

# Review: tasks — slice 195

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 22b removes the index input to the symbol list but not the diff that would then delist every index

`diff_symbol_list` marks as delisted every stored row that is absent from the EODHD list and not already delisted (lines 86–89). Index rows are in that list today only through `fetch_indx`. Once Task 22b removes it from `fetch_v1_universe` (task file line 152), every active index row goes into `diff.delisted` on the next nightly run: the kept indexes and all twelve `.CALC` rows. `active_rows` in `symbol_list_update.py:184` also counts index rows toward the 20% guard, whereas the design's 3% figure uses the 11,973 stock rows (design line 449). Task 22b names `symbol_list_update.py` and `rebuild.py` but not `symbol_list_diff.py`. Test line 157 would catch the failure, but the task should name the exclusion: skip INDEX rows in `diff_symbol_list` and in the `active_rows` count.

### [CONCERN] Task 22b changes asserted behaviour in unit tests without noting it

File 1's rule (file 1 line 71) allows a changed assertion only where a named design decision reverses it, and each such test must be noted under the task. D5 reverses `test_index_code_comes_out_as_code_dot_indx`, which asserts `GSPC.INDX` is inserted by the symbol list. That test builds its list through `fetch_v1_universe` and the fake `fetch_indx` in `test/unit/universe/conftest.py:112–115`. `test_fetch_indx_returns_list` (`test/unit/universe/test_eodhd_symbol_list_client.py:92`) tests the method Task 22b removes. The removal is mechanical, but the changed assertion needs a note under Task 22b. Task 22b notes none of these.

### [CONCERN] The ended-index save runs after migration 082, not before

Step 2 applies migration 082 and Step 3 then writes `195-ended-indexes-{stamp}.csv` "of every index row" (task file lines 200–201). The design's Migration Plan marks this file "Saved first" (design lines 546–549). Migration 082 inserts the twelve `.CALC` rows, so the file would contain rows that did not exist before the switch. `--undo` then restores flags from that file and relies on a separate step to mark `.CALC` ended (line 207). Move the save before Step 2. The save needs no migration.

### [CONCERN] Task 24 asks readers for their indexes after Task 23 may already have removed one they need

Task 23 ends an index whose difference has no cause (line 174). Task 24 sends the readers that list (line 184) and then gives any index they need "a source and a line in `sources.yaml`" (line 185). The design requires that "an index one of them needs stays or gets a source before anything ends" (design lines 589–590). `NCI`, `NQROBO` and `NQEM` have no cause (design lines 351–352), so a reader who needs one has no route. The file would lack it, and Step 1 refuses while a needed index is missing from `sources.yaml` (line 199). Send the candidate list before Task 23 finalises the removals, or say what happens to a needed index with no cause.

### [CONCERN] Task 19 omits the Treasury refusal policy

The design's table gives the Treasury the same refusal rule as Cboe: three tries, then the file is skipped until the next firing (design line 374). Task 19 (lines 98–103) does not state it. Task 18 states the three tries for Cboe only. Task 22a's test covers a Cboe refusal (line 139) and no Treasury refusal.

### [CONCERN] Breadth is not recalculated for re-read sessions

The breakdown decision on line 41 and the design (design line 391) both say the sessions the stock bars re-read are calculated again. Task 21 (lines 114–124) calculates a session only when its stock bars are answered, with no recalculation step and no test. Task 22a's re-read rule and tests (lines 131, 134, 140) cover indexes only. Add a step to Task 21 or 22a that recomputes breadth for re-read sessions, with a test that a revised stock bar changes the breadth value.

### [CONCERN] A missing DXY currency would be stored as a permanent hole, not as "late"

Task 22a (line 135) says a session the source passed without a value "gets `PROVIDER_HOLE`". Task 20 (line 110) and the design (design line 375) say a missing currency gives no DXY bar that day and counts as late. Under line 135 it would become a `PROVIDER_HOLE`, so the `indexes` row would never name it, and Task 24's test on line 191 would fail. State the DXY case explicitly: no gap row, counted as late.

### [CONCERN] The Cboe rule calls a one-session-behind file an error when our newest bar came from another source

Task 18 (line 93) says a file one session behind is late, and a file that "ends before our newest bar" is an error. These collide when our newest stored bar came from another source, for example EODHD's, on the first index run after the switch. The design says the index sources publish overnight (design lines 185–186). Task 22a's test (line 138) uses "ends before our newest bar" as the error case without defining it. Define the error as more than one session before the newest session the source can have, or compare against the source's own last bar, and add a test for the first run after the switch.

### [CONCERN] The `indexes` health row would name the ended indexes

Task 24 (line 188) says the row names "every index more than one session late". The design's success criterion is about the indexes in `sources.yaml` (design lines 599–600). Ended indexes get no new bars, so as written the row would name all 617 of them every day. Limit it to `sources.yaml` and add a test that an ended index is not named.

### [CONCERN] Task 24 bundles five separate deliverables

The task covers outreach to other sessions and a note (lines 183–185), an API field and its SQL (186), docs and `openapi.json` (187), a health row (188), and tests (189–192). Each has its own verification. Split at least the outreach and note from the API and health row, so the readers' answer can gate Task 23's removals (see the ordering finding above).

### [CONCERN] Task 27 skips the stage 2 PASS gate that the design requires of the next stage's script

The design's Migration Plan says each run leaves a report in `project-documents/user/notes/` and "the next stage's script refuses unless the newest one says PASS" (design lines 542–543). Task 27 refuses only on `read_history_weeks` (line 234), and Tasks 26 and 27 write no report. Add `require_passed("indexes")` to the `--fill` refusal, and have the hole script leave a report as the cutovers do (file 1 Task 12).

### [CONCERN] Task 27 limits the UNKNOWN verdict to active stocks, which the design does not do

Line 236 gives PROVIDER_HOLE verdicts to "UNKNOWN rows of active stocks". The design says rows that are UNKNOWN today get their verdict in stage 3 (design line 279), and that "UNKNOWN ones Alpaca was asked for become PROVIDER_HOLE" (design line 531), with no active limit. Delisted stocks' UNKNOWN rows would stay UNKNOWN indefinitely. Either drop "active", or state why delisted stocks are excluded.

### [CONCERN] Commit markers sit after every task

There are 16 markers, one after each task (lines 54, 64, 75, 83, 96, 103, 112, 126, 145, 162, 179, 194, 216, 229, 246, 255). The review criteria call for markers at working, tested points, not after every task. File 1 (line 67) makes one per task the default, so the file's convention and the criteria conflict. Consider markers after Tasks 15, 19 (the three readers together), 21, 22b, 23, 25, 27 and 28, leaving the other tasks' work to commit with the next marker.

### [CONCERN] The projectState gives the wrong end of the minute migration track

Lines 13–14 say the minute migration track "ends at 081". On `main` it ends at 080: `test/unit/test_schema_migrations.py:1357` pins `080_session_accuracy`, and file 1 (line 13) also says 080. 081 is file 1's daily migration. Task 15's 082 is correct, but fix the statement so that 081 is not read as a minute migration.

### [NOTE] The 12:35 wording does not say the index step also runs at 00:35

"At 12:35 UTC it runs when the stock bars are complete" reads as if the step runs only at 12:35. The design (design lines 185–186) has it run in every pass, and also at 12:35. "A run limited to some symbols skips it" is not in the design. Reword it to say the step runs in every pass, and record the limited-run skip as a decision made in the breakdown.

### [NOTE] No test for `mt data pull 1d` refusing an index

Line 153 adds the refusal. None of the four tests on lines 155–158 covers it.

### [NOTE] Volume 0 is stated only for the Polygon reader

The design says an index's volume is 0 (design line 366). Task 17 says so. Tasks 18, 19 and 22a do not, so a Cboe or Treasury bar could carry a null or a copied volume.

### [NOTE] Task 16 leaves the file's path and entry count open

Task 16 does not say where `sources.yaml` lives, though the loader and the wheel test both depend on it. Its counts (238 + 38 + 2 + 9 + 1 + 12) sum to 300, and line 70 then adds `^TNX` as an extra entry. State the expected number so the loader test can pin it. Line 72 names the indexes as `VIX`, `GSPC` and so on, while line 68 gives the stored form with its suffix (`GSPC.INDX`). Say which form the test checks.

### [NOTE] Task 14's README line is unfinished

"and extend Polygon's" has no object. It means Polygon's README from file 1 Task 2.

### [NOTE] The breakdown says the index step "does not run" before the cutover, but the body says it stops

The heading says the step "does not run". The next sentence, and Task 22a (line 133), say it runs and stops with a message. Change the heading to "stops".

### [NOTE] Task 23 calls `NCI`, `NQROBO` and `NQEM` "known" although their causes are not found

The design says these three differ by 0.09% to 0.84% and the cause is not found (design lines 351–352). The task reads as if the causes are known. Say they are differences to explain, and that any left unexplained end.

### [NOTE] Refusal paths and `--dry-run` lack tests

Task 25's refusals are tested (line 212), but its `--dry-run` (line 206) is not. Task 26's Alpaca refusal (line 224) and Task 27's refusal (line 234) have no tests either.

### [NOTE] No test covers the list endpoint's ended-index behaviour, or the load test's ended indexes

The design says `GET /api/v1/symbols` shows ended indexes with `active: false` and the twelve `.CALC` series (design line 563). Task 24's tests cover only the detail route (line 190). The design also says ended indexes stay in the `test_167` status view (design line 615), and no task checks that.

### [NOTE] Task 15's provider names and their acceptance in `calendar_reconcile.py` have no test

"Test it" (line 62) covers only the migration. `calendar_reconcile.py:59` reads its provider list from `ProviderType`, so a test should show that a `cboe` or `calculated` row is read.

### [NOTE] "Compare with Task 1" refers to a task in another file

This file has no Task 1. It means file 1 Task 1, the baseline. Say so.

### [PASS] Every stage 2 and stage 3 test case in the design has a covering task test

The design's relevant lines map as follows. Cboe behind or broken: Tasks 18 and 22a. Currency missing: Tasks 20 and 24. Treasury holiday: Tasks 22a and 24. Index missing for three sessions: Task 24. Symbol list after stage 2: Task 22b. Daily pass before the cutover: Tasks 22a and 22b. Cutover killed after each step: Task 25. Repeated fill: Task 27. The stage 1, 4 and 5 lines belong to files 1, 3, 4 and 5.

### [PASS] References to file 1 and to existing code resolve

Checked on `main`:

- `_INSTRUMENT_SQL` is read by position, so appending `close_only_from` is safe (`routes/symbols.py:176–184`). The `get_symbol` comment that Task 24 corrects is at `:137–139`, and it does say the shape and openapi must not change.
- `_same_company` (`price_level.py:115`) judges only days with a stored bar (`level.notna()`, `:124–125`). `correct_daily_bars` already builds level and factor (`:76–80`), so Task 26's extraction is small.
- `TradedBarsClient.fetch` (`traded_bars.py:47`), `ALPACA_SYMBOLS_PER_REQUEST` (`constants.py:1785`), `read_history_weeks` (`alpaca_minutes/plan.py:106`), and `US_EQUITY_CALENDAR_ID = "NYSE"` (`constants.py:131`) all exist as named.
- The breadth row in Task 15 covers every NOT NULL column of `instruments` (`minute.py:1206–1222`, `:1455–1474`).
- `acquisition_state.provider` and `asset_class` have no CHECK, so the new provider names and `index`/`CALC` values need no DB change.
- `iter_active_instruments` has one caller, the daily pass, so excluding INDEX cannot touch the minute pass.
- `pyyaml` is a dependency (`pyproject.toml:21`), and hatch packages non-Python files, so Task 16's wheel test needs no packaging change.
- The `fetch_indx` call sites in `src` are exactly the three Task 22b names.

### Run Digest

- Response length: 25245 chars
- Response is newline-free: no
- Tool calls made: 39
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 40
- Tokens — prompt / cached / cache write / completion / reasoning: 2305655 / 2101476 / 204149 / 167480 / not computed
- Duration: 662.9 s
- Cost: $0.58 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 27
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 27
- Finding-shaped matches — surviving validation: 27
