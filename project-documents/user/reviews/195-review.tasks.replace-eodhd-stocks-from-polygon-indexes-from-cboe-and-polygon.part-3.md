---
docType: review
layer: project
reviewType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
conventionsSource: none
projectRules: [general.md]
project: trading-data
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: c723cf8a9f0406755c4fa4febaf595d48d863e1f
reviewedBlob: 43da226aff67977aa07aa67c534a88061d284fea
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 58
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md"
    chars: 21407
    sha256: d019e82a8606eb8ab6beeb9ba7c909cf0b2c4af48482d33a207744aeb8097ceb
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 57071
    sha256: 2a40dcb71c29248ebf25344b748e69dcb995a55bfe5a6a387f83255dcea2ceb0
    whole: true
filesRead:
  - "src/manta_trading/data/universe/move_history.py"
  - "src/manta_trading/data/base/instrument_registry.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/data/universe/symbol_list_diff.py"
  - "src/manta_trading/data/universe/symbol_list_daily.py"
  - "src/manta_trading/data/universe/symbol_list_update.py"
  - "src/manta_trading/constants.py"
  - "test/unit/universe/test_universe_upsert_rows.py"
  - "src/manta_trading/cli/commands/symbol_list.py"
  - "src/manta_trading/data/universe/symbol_list_outcome.py"
  - "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "src/manta_trading/data/quality/polygon_daily.py"
searches:
  - "grep with_exchange|EODHD_INDEX_EXCHANGE|EODHD_US_EXCHANGE in /home/manta/source/repos/manta/trading-data"
  - "grep class TickerMove|class MoveKind|SYMBOL_MOVED_TABLES|def record_pending_bucket|def _move_rollups|twin_row|def project_moves|def _move_instrument|_COMPARED|def _mark\\b in /home/manta/source/repos/manta/trading-data/src"
  - "grep _INSERT_INSTRUMENT_SQL|_REFRESH_SQL|_MARK_DELISTED_SQL|def apply_symbol_list_changes|SYMBOL_LIST_MAX_DELIST_FRACTION|PROVIDER_UNAVAILABLE|PROVIDER_ERRORS|def redact_token|def build_upsert_rows|def fetch_v1_universe|def filter_v1_universe in /home/manta/source/repos/manta/trading-data/src"
  - "grep eodhd_symbol_list_client|reused_tickers|populate.delisted.dates|fetch_v1_universe|filter_v1_universe|PendingTicker|RefusedTicker|RefusalReason in /home/manta/source/repos/manta/trading-data"
  - "grep redact_token|_validate_credentials|def run_instruments_update|def symbol_list_hook|symbol_list_hook|def parse_detail|polygon_api_key|polygon_session in /home/manta/source/repos/manta/trading-data/src"
  - "list_files **/migrations/08*.py in /home/manta/source/repos/manta/trading-data/src"
  - "list_files **/{polygon.py,polygon_session.py,polygon_symbols.py,ticker_changes.py,split_store.py,exchange_codes.py,alpaca_data.py} in /home/manta/source/repos/manta/trading-data/src"
  - "grep DEADLINE_ERROR_TYPE|EodhdAllowanceSpentError|QuotaWaitAborted|monotonic|deadline in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
  - "list_files * in /home/manta/source/repos/manta"
  - "list_files * in /data/provider-compare/2026-12-31"
  - "list_files src/manta_trading/market/schema/migrations/* in /home/manta/source/repos/manta/trading-data"
  - "list_files **/{cut_195_fixtures.py,symbol_list_support.py,test_167_data_status_nfr.py,test_apply_symbol_list_changes.py,test_symbols_search.py,rollup_move_support.py,conftest.py} in /home/manta/source/repos/manta/trading-data"
  - "grep 08[0-9]\\b|version|MIGRATION_VERSION|_track in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/README.md"
  - "grep cut_195_fixtures|Polygon's README|polygon.*README|### Task 7:|### Task 8a|### Task 1:|### Task 8: in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep insert_instrument_rows|apply_symbol_list_changes|build_upsert_rows|TickerMove\\(|project_moves\\( in /home/manta/source/repos/manta/trading-data"
  - "grep \\b083\\b|\\b082\\b in /home/manta/source/repos/manta/trading-data/src"
  - "grep insert_instrument_rows|_INSERT_INSTRUMENT_SQL|apply_symbol_list_changes\\(|build_upsert_rows\\( in /home/manta/source/repos/manta/trading-data"
  - "grep def _row|_row\\( in /home/manta/source/repos/manta/trading-data/test/integration/api_server"
  - "grep instruments_app\\.command\\(\"update\"|def instruments_update|_validate_credentials\\(ctx in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep test_existing_row_with_a_foreign_canonical_id_is_refreshed_not_inserted|test_type_and_exchange_changes_are_refreshed|def test_index_code_comes_out|TickerMove\\(|project_moves\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep delisted list|not in EODHD|is not in EODHD|twin.*delisted|delisted_at_eodhd.*False|pytest.raises\\(ValueError in /home/manta/source/repos/manta/trading-data/test"
  - "grep def _row|import.*_row|_row,|from .* import .*_row in /home/manta/source/repos/manta/trading-data/test/integration/api_server/test_symbols_search.py"
  - "grep def twin_base|_old|SymbolListLockHeldError|application_name in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
  - "grep test_167|test/load in /home/manta/source/repos/manta/trading-data/.github"
  - "grep RENAME|def _count|renamed|SPLIT in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/symbol_list_report.py"
  - "grep symbol_list_hook|run_for_daily_pass|run_instruments_update|eodhd_api_key|EodhdSymbolListClient in /home/manta/source/repos/manta/trading-data/test"
  - "grep def from_polygon_symbol|class PolygonDays|HISTORY\\b|def read_market_day in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep SELECT \\*\\s+FROM instruments|FROM instruments\\b.*\\*|information_schema.columns in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def (previous|last|prior|sessions_before|session_before|trading_days_between|sessions_between)\\w*\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep index_symbols|067_|\"06[0-9]|\"07[0-9]|\"08[0-9] in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "list_files .github/**/*.yml in /home/manta/source/repos/manta/trading-data"
  - "grep 080_session_accuracy|chain_ends|LAST_MIGRATION|latest_migration|len\\(MIGRATIONS|MIGRATION_IDS|\\\"08[0-2]_|'08[0-2]_ in /home/manta/source/repos/manta/trading-data/test"
  - "grep load|pytest|test/ in /home/manta/source/repos/manta/trading-data/.github/workflows/ci.yml"
  - "grep def test_\\w*(union|scrub|figi|cik|tickers_in|symbol_moved)\\w*|SYMBOL_MOVED_TABLES in /home/manta/source/repos/manta/trading-data/test"
  - "grep existing tests|rule for|mechanical|pins?\\b|counts? pin in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep refresh|def test_\\w*(name|type|exchange)\\w* in /home/manta/source/repos/manta/trading-data/test"
  - "grep refreshed|refresh|_COMPARED|\"name\"|empty name|eodhd_type in /home/manta/source/repos/manta/trading-data/test/unit/universe"
  - "grep eodhd_symbol_list_client|reused_tickers|populate.delisted.dates|fetch_v1_universe|filter_v1_universe in /home/manta/source/repos/manta/trading-data"
  - "grep eodhd_symbol_list_client|reused_tickers|populate.delisted.dates|fetch_v1_universe|filter_v1_universe in /home/manta/source/repos/manta/trading-data/src/manta_trading"
sectionsInDocument: 14
sectionsCovered: 14
effort: xhigh
turns: 59
promptTokens: 3201391
cachedTokens: 2965048
cacheWriteTokens: 236305
completionTokens: 162987
durationSeconds: 654.8
costUsd: 0.644415
costBasis: provider
runId: run-20261231-p5-1518ed2a
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: fail
    category: data-integrity
    summary: "A reused-ticker SPLIT leaves the kept row with the old company's FIGI, CIK, name and type"
    location: "src/manta_trading/data/universe/move_history.py:281-309"
  - id: F002
    severity: concern
    category: commit-markers
    summary: "Commit markers sit after every task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:55"
  - id: F003
    severity: concern
    category: sequencing
    summary: "Task 32 breaks existing imports at its own commit"
    location: "src/manta_trading/data/universe/reused_tickers.py:73"
  - id: F004
    severity: concern
    category: sequencing
    summary: "Task 34a calls Polygon outside the lock that Task 34b adds"
    location: "src/manta_trading/data/universe/symbol_list_daily.py:63-72"
  - id: F005
    severity: concern
    category: sequencing
    summary: "The run deadline and `DEADLINE_ERROR_TYPE` have no new home, and Task 34d deletes their module"
    location: "src/manta_trading/data/universe/symbol_list_update.py:42"
  - id: F006
    severity: concern
    category: scope
    summary: "The merge has no move kind and no call site"
    location: "src/manta_trading/data/universe/symbol_list_update.py:222-258"
  - id: F007
    severity: concern
    category: data-integrity
    summary: "The merge does not set the transaction limits that moves set"
    location: "src/manta_trading/data/universe/move_history.py:142-152"
  - id: F008
    severity: concern
    category: test-coverage
    summary: "`delisted_date` has no named calendar, and its test is a weekend case"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:76"
  - id: F009
    severity: concern
    category: error-handling
    summary: "The single-ticker query does not say which spelling to send"
    location: "src/manta_trading/data/quality/polygon_daily.py:112-114"
  - id: F010
    severity: concern
    category: scope
    summary: "The dry run does not save the merged-pairs file the design names"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:202-206"
  - id: F011
    severity: concern
    category: verification
    summary: "Task 35's checks have no command and no pass rule"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:205-206"
  - id: F012
    severity: concern
    category: design-drift
    summary: "The design and the task disagree on the ended-listing rules"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:417-418"
  - id: F013
    severity: concern
    category: constants
    summary: "Task 32's thresholds have no named constants"
    location: "src/manta_trading/constants.py:1634"
  - id: F014
    severity: concern
    category: task-size
    summary: "Task 34a is too large for effort 3"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:145-166"
  - id: F015
    severity: note
    category: scope
    summary: "Task 33a does not state the `TickerMove` rule that replaces the current check"
    location: "src/manta_trading/data/universe/move_history.py:66-68"
  - id: F016
    severity: note
    category: scope
    summary: "Task 30 does not say the `with_exchange` import in `eodhd_ticker.py` must change"
    location: "src/manta_trading/data/eodhd_ticker.py:29"
  - id: F017
    severity: note
    category: scope
    summary: "Task 30 does not name which migration list gets 083"
    location: "src/manta_trading/market/schema/migrations/minute.py:3147"
  - id: F018
    severity: note
    category: scope
    summary: "Task 30 does not name the key that carries the delisted date"
    location: "src/manta_trading/data/base/instrument_registry.py:406-411"
  - id: F019
    severity: note
    category: scope
    summary: "Task 34d does not name the file that holds the populate command"
    location: "src/manta_trading/cli/commands/data.py:780-830"
  - id: F020
    severity: note
    category: scope
    summary: "Task 29's fixture list has an undefined row and no README path"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:51-53"
  - id: F021
    severity: note
    category: scope
    summary: "Task 31 does not list the name endings to strip"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:80"
  - id: F022
    severity: pass
    category: verified
    summary: "Task 30's importer list for `with_exchange` matches the code"
    location: "src/manta_trading/data/universe/move_history.py:31"
  - id: F023
    severity: pass
    category: verified
    summary: "Task 34d's deletion list and `redact_token` steps match the code"
    location: "src/manta_trading/data/universe/symbol_list_update.py:26"
  - id: F024
    severity: pass
    category: verified
    summary: "Task 34a's two D7 reversals are the only name and type refresh assertions in the unit tests"
    location: "test/unit/universe/test_symbol_list_diff.py:139"
  - id: F025
    severity: pass
    category: verified
    summary: "Task 33b's helpers and table list exist"
    location: "src/manta_trading/constants.py:1582"
---

# Review: tasks — slice 195

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] A reused-ticker SPLIT leaves the kept row with the old company's FIGI, CIK, name and type

On SPLIT, `_move_instrument` inserts only the twin row (the old holder, `X_old`) and adjusts `first_data_date` and gaps. The kept row `X` keeps its `instrument_id` and its stored name, type, exchange and, after Task 30, `figi` and `cik`. All of those belong to the old company. No task changes them. Task 33a (lines 113-117) covers only the twin's flag and the state-row delete. Task 34a (line 151) keeps stored names and changes one only for a ticker change. Task 30 (line 63) stores IDs only on rows that lack them. Task 32 (line 88) lists "new IDs to store" but never says which row takes them on a SPLIT. Design D7 says "add a new row" (design line 425), which the SPLIT branch does not do.

So after a SPLIT, `X` holds the new company's bars under the old company's identity. The old company's listing still ends under `X`, so the reuse rule (design lines 421-426) can match it again on a later night and insert a second twin carrying the old IDs. Fix: state which row takes the new company's FIGI, CIK, name and type on SPLIT, or make SPLIT a rename plus a new row. Add a test: after a reused-ticker SPLIT, a second run makes no move and `X` has the new identity. Tasks 33a and 34a (lines 157-165) have no such test.

### [CONCERN] Commit markers sit after every task

There are eleven markers, one per task (lines 55, 68, 84, 109, 126, 143, 168, 179, 188, 200, 210). The review rule is markers at working, tested points. File 1's conventions (its line 67) set one per task, which conflicts with that rule, and the file should say which it follows. Working points: after Task 31 (reader and rows in place), after Task 33b (moves and merge in place), after Task 34d (Polygon list live, EODHD list reading gone), and after Task 35 (docs). Tasks 34a and 34b must be one commit (see the lock finding).

### [CONCERN] Task 32 breaks existing imports at its own commit

Task 32 (lines 88-89) moves `RefusalReason` (`reused_tickers.py:73`), `RefusedTicker` (:96) and `PendingTicker` (:106) out of `reused_tickers.py`. Tests still import them from there: `test/unit/universe/test_symbol_list_report.py:16-19`, `test/integration/data/test_symbol_list_outcomes.py:33` and `test/unit/universe/test_reused_tickers.py:18-21`. Only Task 34c (line 186) updates the first two, so the commit at Task 32 is red. That conflicts with file 1's rule that the tree works at each commit (its line 67) and that a mechanical update belongs to the task that causes it (its line 71). Fix: Task 32 updates these imports, or `reused_tickers` re-exports the types until Task 34d.

### [CONCERN] Task 34a calls Polygon outside the lock that Task 34b adds

The nightly update builds `EodhdSymbolListClient(api_key)` at lines 66-67 with no lock. Task 34a (line 155) switches that call to Polygon's source. Task 34b (line 172) moves it inside `polygon_session`. Design D1 (lines 230-232) requires every Polygon call to go through that session. As two commits, the 34a commit calls Polygon unlocked. Fix: merge 34a and 34b, or put 34b first.

### [CONCERN] The run deadline and `DEADLINE_ERROR_TYPE` have no new home, and Task 34d deletes their module

`DEADLINE_ERROR_TYPE` is defined at `reused_tickers.py:43` and imported at `symbol_list_update.py:42`. `_make_moves` uses it at lines 236-237. `run_symbol_list_update` takes a `deadline` (line 112), and the daily caller sets it at `symbol_list_daily.py:62` from the daemon budget. `reused_tickers.py` also catches `QuotaWaitAborted` and `EodhdAllowanceSpentError` (lines 297-298). Task 34a (lines 147-154) says "decide and make the moves" and does not say whether the deadline stays or where the constant goes. Task 34d (lines 193-194) deletes `reused_tickers.py`, which breaks that import. Fix: say whether the deadline survives the switch, move the constant to its new home, and drop the EODHD-specific catches.

### [CONCERN] The merge has no move kind and no call site

Task 33b (lines 130-136) adds a merge module and says `project_moves` must know it. `project_moves` (`symbol_list_diff.py:166-198`) takes only `TickerMove`s. `_make_moves` (lines 222-258) calls only `move_history(conn, move)` at line 242, and `_describe` (line 261) reads `cutoff_day`. Task 33a adds only `MoveKind.TICKER_CHANGE` (line 113). So the merge has no type in the move list, no branch in `_make_moves`, and no pending handling. Task 34a (line 149) says "make the moves" and does not mention merges. Fix: name the representation (a `MoveKind.MERGE` with its own fields, or a separate list in `MoveSearch`), and name where `_make_moves` calls it and how a failure makes the ticker pending.

### [CONCERN] The merge does not set the transaction limits that moves set

`move_history` calls `_set_transaction_limits` (lines 142-152, called at line 330). It lifts `timescaledb.max_tuples_decompressed_per_dml_transaction` and sets the move statement timeout. Its own comment (lines 145-146) says one symbol's minute history exceeds the default 100,000-row limit. Task 33b (lines 131 and 133) copies and deletes bars in every moved table, and both bar tables are compressed. Task 33b never mentions the limit or the timeout. Fix: say the merge calls `_set_transaction_limits` inside its transaction, and test it on compressed chunks.

### [CONCERN] `delisted_date` has no named calendar, and its test is a weekend case

Line 76 says `delisted_date` is "the last session before Polygon's end date", and line 81 tests it with a Monday that gives the Friday before. Task 32's cutoff test (line 107) is also a weekend case. A weekday-only calculation passes both and is wrong after a trading holiday. The calendar exists: `src/manta_trading/data/base/trading_calendar.py:328` (`sessions_between`). Fix: name the calendar in Task 31, and add a case where the day before the end date is a holiday.

### [CONCERN] The single-ticker query does not say which spelling to send

Task 31 (line 75) passes Polygon's tickers through `from_polygon_symbol`, which maps `BRK.B` to `BRK-B`. The one-ticker query (lines 74, 158) receives our symbol, such as `BRK-B`, and must send Polygon's spelling. The task names no inverse, and `from_polygon_symbol` is one-way. Without the inverse, a class share's ended listings are not found and its reuse stays undecided. Fix: name the inverse and test a class share in the one-ticker case.

### [CONCERN] The dry run does not save the merged-pairs file the design names

Design D7 (design lines 439-441) says the dry run lists the pairs that will merge and saves them to `/data/backup/195-merged-tickers-{stamp}.csv`. Task 35 (line 204) asks only for a note under the task. Fix: name the file and its columns (old symbol, kept symbol, FIGI, both last bars), and have the dry run write it.

### [CONCERN] Task 35's checks have no command and no pass rule

"Look at every merge and every reused ticker" and "Look at 20 of the rows ... chosen at random" name no query, no output and no pass condition, and "a wrong one" is a judgment call. The agent can check these with commands: query first and last bars for each merged and reused symbol, confirm each merge's two rows share a FIGI, and match the 20 sampled symbols by ticker against `fetch_active` and `fetch_ended` (Task 31). Fix: write them as commands with pass rules.

### [CONCERN] The design and the task disagree on the ended-listing rules

The Context Summary says "the design is updated to match" (task line 43). D7 does not contain the five-session test on the old holder's last bar, the nearest-listing choice, or the five-session cut-off for a listing too far away (task lines 92-93). D7 says "no X_old row of ours ends there" (design line 418), which is a different condition from "has its last bar within five sessions of that end". Fix: add the rules to D7 as Task 32 states them, or cite them in the task as its own decisions.

### [CONCERN] Task 32's thresholds have no named constants

Task 32 uses `FIRST_RUN_REUSE_DAYS` (lines 88 and 92) and a five-session tolerance in lines 92 and 93. The design names `FIRST_RUN_REUSE_DAYS` (design line 417) but not the five-session value. The design (line 628) and file 1 (its line 64) say thresholds are named constants in `constants.py`, each with a comment giving its source. `SYMBOL_LIST_MAX_DELIST_FRACTION` at `constants.py:1634` is the model. Fix: name both constants, add the five-session value to the design, and say where each lives.

### [CONCERN] Task 34a is too large for effort 3

It has eight rule bullets (lines 148-154), a caller bullet (155), nine test bullets (157-165) and a list of about ten existing test files (166). It changes the diff, the update, the daily caller, the CLI hook and the registry's refresh. Split it: (a) the diff and refresh rules, names kept, and the no-083 path, with the two reversals; (b) the moves, first run, Polygon source and lock, with 34b and the integration tests. Each part must keep the tree green.

### [NOTE] Task 33a does not state the `TickerMove` rule that replaces the current check

`__post_init__` raises when RENAME and "no cutoff" disagree. Line 114 says a cutoff and twin row are required "exactly for SPLIT", which implies the old check goes, but the task does not say what a TICKER_CHANGE (no cutoff, not RENAME) or a RENAME with a `delisted_date` should pass. Two existing callers build RENAME moves with no cutoff: `test/integration/test_minute_restore_run.py:266` and `test/unit/universe/test_symbol_list_report.py:182`. They still pass under the stated rule.

### [NOTE] Task 30 does not say the `with_exchange` import in `eodhd_ticker.py` must change

`eodhd_ticker()` calls `with_exchange` at line 29. Once Task 30 moves the function, that module must import it from `exchange_codes`. The task says `eodhd_ticker.py` "keeps the rest", which does not cover this.

### [NOTE] Task 30 does not name which migration list gets 083

The minute track's list ends at `"080_session_accuracy"` (line 3147). Task 30 says "Write migration 083" without naming the module or the list. The pinned count and chain-test updates are covered by file 1's convention (its line 66), and the count pin is at `test/unit/test_schema_migrations.py:260`.

### [NOTE] Task 30 does not name the key that carries the delisted date

Line 64 says the delisted rows of `apply_symbol_list_changes` "carry the date". The documented input (lines 408-409) is `instrument_id` and `in_eodhd_delisted` only. Name the new key.

### [NOTE] Task 34d does not name the file that holds the populate command

Line 193 deletes `populate_delisted_dates.py` "with its command". The command is in `cli/commands/data.py` (decorator at line 780, body around 796-824). Name the file and the command.

### [NOTE] Task 29's fixture list has an undefined row and no README path

"A `CS` row that is a note" does not say what makes a row a note. "Extend Polygon's README" does not name `test/fixtures/polygon/README.md`, which file 1 Task 2 (line 87) creates. `scripts/cut_195_fixtures.py` does come from file 1 Task 2 (line 84).

### [NOTE] Task 31 does not list the name endings to strip

"The ending removed from a name" depends on a list of endings (design line 447 gives only "Common Stock" and "the like"). The fixtures would decide, but the task should name the list.

### [PASS] Task 30's importer list for `with_exchange` matches the code

`with_exchange` is imported at `move_history.py:31`, `rebuild.py:22-24`, `index_symbols.py:30` (for `EODHD_INDEX_EXCHANGE`) and `seed.py:23`. That is the list Task 30 gives. No test calls `with_exchange`, so the "no test today" claim holds.

### [PASS] Task 34d's deletion list and `redact_token` steps match the code

`redact_token` is imported at line 26 and called at lines 144 and 174, the two calls the task names. `fetch_v1_universe` is at `rebuild.py:133`, `filter_v1_universe` at `eodhd_classification.py:44`, and the README line at `README.md:256`. The `rg` pattern finds nothing in `deploy` or `scripts`. Every `src` importer is changed by a named task except the command in the note above.

### [PASS] Task 34a's two D7 reversals are the only name and type refresh assertions in the unit tests

`test_existing_row_with_a_foreign_canonical_id_is_refreshed_not_inserted` (lines 139-150) and `test_type_and_exchange_changes_are_refreshed` (lines 153-158) are the only refresh assertions of that kind in `test/unit/universe`. The task names both.

### [PASS] Task 33b's helpers and table list exist

`SYMBOL_MOVED_TABLES` (lines 1582-1591) holds the eight tables that Task 33b's delete and copy rules refer to. `record_pending_bucket` is at `rollup_pending.py:37` and `_move_rollups` at `move_history.py:224`. The factor function (Task 7) and the gap-row function (Task 8a) are in file 1 at lines 158-160 and 181.

### Run Digest

- Response length: 25335 chars
- Response is newline-free: no
- Tool calls made: 58
- Tool calls failed: 3
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 59
- Tokens — prompt / cached / cache write / completion / reasoning: 3201391 / 2965048 / 236305 / 162987 / not computed
- Duration: 654.8 s
- Cost: $0.64 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 25
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 25
- Finding-shaped matches — surviving validation: 25
