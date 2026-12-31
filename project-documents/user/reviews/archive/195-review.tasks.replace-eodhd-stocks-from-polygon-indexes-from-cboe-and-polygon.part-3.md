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
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 9dbfc20282fbe1b2cb728f8d33c918b67697bc91
reviewedBlob: d70e922aeeaf2ba8a9a901e075d3665ae8aecb5b
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 53
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md"
    chars: 16880
    sha256: a53f15ed5884de921f21a0b2952f961ca134882adf6d9564d9a173de32d8c616
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 54782
    sha256: 311d091faf6d312dbf88136cb6372636959076c08442784a052a3f8a032299f3
    whole: true
filesRead:
  - ".git/worktrees/trading-data-api/HEAD"
  - ".git/worktrees/trading-data-par/HEAD"
  - "src/manta_trading/data/universe/move_history.py"
  - "src/manta_trading/data/base/instrument_registry.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/data/universe/symbol_list_diff.py"
  - "src/manta_trading/data/universe/reused_tickers.py"
  - "src/manta_trading/cli/commands/symbol_list.py"
  - "src/manta_trading/data/universe/eodhd_symbol_list_client.py"
  - "src/manta_trading/data/universe/symbol_list_update.py"
  - "src/manta_trading/data/universe/symbol_list_outcome.py"
  - "test/integration/api_server/test_apply_symbol_list_changes.py"
  - "test/unit/universe/test_universe_upsert_rows.py"
  - "src/manta_trading/data/quality/polygon_daily.py"
searches:
  - "list_files src/manta_trading/**/{polygon,polygon_symbols,ticker_changes,exchange_codes,eodhd_ticker,reused_tickers,eodhd_symbol_list_client,populate_delisted_dates,move_history,rebuild,split_store,polygon_session,symbol_list_diff,symbol_list_update,symbol_list_daily,symbol_list_outcome,symbol_list_report,symbo\u2026 in ."
  - "list_files {scripts/cut_195_fixtures.py,test/**/symbol_list_support.py,test/**/rollup_move_support.py,test/**/test_exchange_codes.py,test/**/test_eodhd_ticker.py,test/**/test_data_instruments_update.py,test/**/test_universe_upsert_rows.py,test/**/test_symbol_list_*.py,test/**/conftest.py,test/load/test_167_dat\u2026 in ."
  - "grep with_exchange|EODHD_INDEX_EXCHANGE|EODHD_US_EXCHANGE in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/{api/polygon.py,data/quality/polygon_daily.py,data/polygon_session.py,data/adjustment/split_store.py,data/acquisition/daemon/market_days.py,data/acquisition/index_bars/sources.yaml,data/base/exchange_codes.py,data/universe/polygon_symbols.py,data/universe/ticker_changes.py,api/eodh\u2026 in ."
  - "grep \\b08[0-3]\\b|daily_session_reads|figi in /home/manta/source/repos/manta/trading-data/src"
  - "list_files **/split_store.py in /home/manta/source/repos/manta"
  - "list_files .git/refs/heads/** in /home/manta/source/repos/manta/trading-data"
  - "list_files * in /home/manta/source/repos/manta/trading-data/.git/worktrees"
  - "list_files .git/refs/** in ."
  - "grep 195|replace-eodhd in /home/manta/source/repos/manta/trading-data/.git/packed-refs"
  - "grep ^(def |class |[A-Z_]+ *[:=])|\\bfrom_polygon_symbol\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality/polygon_daily.py"
  - "grep 08\\d|MIGRATION|migration_\\d+|version in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/__init__.py"
  - "grep _INSERT_INSTRUMENT_SQL|_REFRESH_SQL|_MARK_DELISTED_SQL|delisted_date|def |figi|cik in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/instrument_registry.py"
  - "grep class |SYMBOL_MOVED_TABLES|def |MoveKind|RENAME|twin_row|cutoff|delisted|record_pending_bucket|eodhd|TICKER_CHANGE in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/move_history.py"
  - "grep eodhd_symbol_list_client|reused_tickers|populate.delisted.dates|fetch_v1_universe|filter_v1_universe|TestFilterV1Universe|redact_token|EodhdSymbolListClient in /home/manta/source/repos/manta/trading-data"
  - "grep _validate_credentials|run_instruments_update|symbol_list_hook|def instruments_update|dry.run|polygon|POLYGON|EODHD|eodhd_api_key|settings\\.\\w*api_key in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep symbol_list_hook|run_instruments_update|def _validate_credentials in /home/manta/source/repos/manta/trading-data"
  - "grep PROVIDER_UNAVAILABLE|SYMBOL_LIST_MAX_DELIST_FRACTION|redact_token|EodhdAccessError|EodhdRateLimit|EodhdProvider|class .*Error|class .*Outcome|PendingTicker|RefusedTicker|RefusalReason|fetch_v1_universe|reused_tickers|find_moves|project_moves|diff_symbol_list|apply_symbol_list_changes in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
  - "grep TickerMove\\(|MoveKind\\.|project_moves|RENAME|twin_row|cutoff_day|delisted_at_eodhd\\b.*True|test_existing_row_with_a_foreign|test_type_and_exchange_changes_are_refreshed|upsert_rows\\(|== \\[\\{|assert .* == \\{ in /home/manta/source/repos/manta/trading-data/test"
  - "grep test_existing_row_with_a_foreign_canonical_id_is_refreshed_not_inserted|test_type_and_exchange_changes_are_refreshed|project_moves|build_upsert_rows|def test_.*(delisted|exchange) in /home/manta/source/repos/manta/trading-data/test"
  - "grep insert_instrument_rows|apply_symbol_list_changes\\(|_INSERT_INSTRUMENT_SQL|register_instrument\\( in /home/manta/source/repos/manta/trading-data"
  - "grep cut_195_fixtures|Task 8a|### Task 8a|### Task 1:|migration 08[0-9]|083|polygon_symbols|api/polygon\\.py|polygon_session|split_store in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "list_files project-documents/user/runbooks/* in ."
  - "list_files {test,src,scripts,docs}/**/*[Pp]olygon*{/,.md,.json*} in ."
  - "grep Migration\\(|^\\s*\\(?\\s*\"?\\d{2,3}|MIGRATIONS\\s*[:=]|version|number in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep delisted_date|delisted_at_eodhd|\\bactive\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep RENAME|SPLIT|MoveKind|kind|def parse_detail|renamed|splits in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/symbol_list_report.py"
  - "grep README|fixtures/polygon in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "list_files test/**/{test_eodhd_classification.py,test_data_instruments_populate_delisted_dates.py,test_reused_tickers.py,test_eodhd_symbol_list_client.py,test_populate_delisted_dates.py,test_eodhd_ticker.py,test_exchange_codes.py,test_symbol_list_outcomes.py,test_symbol_list_report.py} in ."
  - "grep populate-delisted-dates|populate_delisted|populate-delisted in /home/manta/source/repos/manta/trading-data/README.md"
  - "grep not in EODHD|pytest\\.raises\\(ValueError|cutoff_day=|twin_row=|TickerMove\\(|delisted_at_eodhd\\\"\\] in /home/manta/source/repos/manta/trading-data/test"
  - "grep def _row|figi|cik|_row\\( in /home/manta/source/repos/manta/trading-data/test/integration/api_server/test_symbols_search.py"
  - "grep existing test|mechanical|reverses|rule for which tests in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep \\.inserts|inserts ==|== \\[\\{|== \\{\\s*$|\\\"canonical_id\\\": .*\\\"symbol\\\" in /home/manta/source/repos/manta/trading-data/test/unit/universe"
  - "grep test/load|tests/load|load/ in /home/manta/source/repos/manta/trading-data/.github"
  - "grep test/load|-m load|marker.*load|load_tests in /home/manta/source/repos/manta/trading-data"
sectionsInDocument: 12
sectionsCovered: 12
effort: xhigh
turns: 54
promptTokens: 4120792
cachedTokens: 3880323
cacheWriteTokens: 240415
completionTokens: 150759
durationSeconds: 608.1
costUsd: 0.650918
costBasis: provider
runId: run-20261231-p5-1518ed2a
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: proportionality
    summary: "Commit markers after every task, including a fixtures-only commit"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:54-180"
  - id: F002
    severity: concern
    category: test-coverage
    summary: "Task 30 breaks two hand-built insert helpers that no task updates"
    location: "test/integration/api_server/test_apply_symbol_list_changes.py:17"
  - id: F003
    severity: concern
    category: correctness
    summary: "No step writes `delisted_date` for the reused company's row, the twin, or a merged-away row"
    location: "src/manta_trading/data/universe/move_history.py:269"
  - id: F004
    severity: concern
    category: traceability
    summary: "Ticker-change name rule contradicts itself across Tasks 33 and 34a"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:109"
  - id: F005
    severity: concern
    category: traceability
    summary: "Task 31 misstates which module names the provider errors"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:74"
  - id: F006
    severity: concern
    category: sequencing
    summary: "Task 31's reader has no one-page, sorted, or per-ticker mode that Tasks 32 and 34a need"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:70-74"
  - id: F007
    severity: concern
    category: correctness
    summary: "Task 34c removes the `redact_token` import, but two calls remain in the same module"
    location: "src/manta_trading/data/universe/symbol_list_update.py:174"
  - id: F008
    severity: concern
    category: test-coverage
    summary: "Task 34c's `rg` success check fails on docstrings the task does not mention"
    location: "src/manta_trading/data/universe/rebuild.py:8"
  - id: F009
    severity: concern
    category: sequencing
    summary: "PROVIDER_UNAVAILABLE mapping lands in Task 34b, after the Task 34a test that needs it"
    location: "src/manta_trading/data/universe/symbol_list_outcome.py:23"
  - id: F010
    severity: concern
    category: correctness
    summary: "Task 33 deletes the old symbol's splits through a generic table loop, against the single-writer rule"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:112-114"
  - id: F011
    severity: concern
    category: proportionality
    summary: "Task 34a is overweight"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:127-150"
  - id: F012
    severity: concern
    category: proportionality
    summary: "Task 33 bundles three features and is overweight"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:105-125"
  - id: F013
    severity: concern
    category: correctness
    summary: "First-run FIGI adoption by ticker has no same-company check, and \"by ticker\" is ambiguous"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:88-89"
  - id: F014
    severity: concern
    category: correctness
    summary: "Task 35's production dry run selects columns that do not exist until migration 083"
    location: "src/manta_trading/data/universe/symbol_list_update.py:66"
  - id: F015
    severity: note
    category: traceability
    summary: "projectState cannot be checked in this checkout"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:11-16"
  - id: F016
    severity: note
    category: traceability
    summary: "Task 35 does not name its runbook"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:177"
  - id: F017
    severity: note
    category: traceability
    summary: "Task 29 leaves the README and one fixture criterion unnamed"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:50"
  - id: F018
    severity: note
    category: test-coverage
    summary: "\"The migration run twice\" is ambiguous"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:64"
  - id: F019
    severity: note
    category: traceability
    summary: "\"(after a Finnhub venue too)\" is unclear"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:109"
  - id: F020
    severity: note
    category: traceability
    summary: "The Context Summary says the design was updated to match, but it was not"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-3.md:33"
  - id: F021
    severity: note
    category: traceability
    summary: "Task 30's reason for a new SQL function is slightly off"
    location: "src/manta_trading/data/base/instrument_registry.py:59"
  - id: F022
    severity: pass
    category: uncategorized
    summary: "Task 30's importer list for the exchange constants is complete, and `with_exchange` has no test"
    location: "src/manta_trading/data/eodhd_ticker.py:19"
  - id: F023
    severity: pass
    category: uncategorized
    summary: "Task 33's account of `move_history` matches the code"
    location: "src/manta_trading/data/universe/move_history.py:267"
---

# Review: tasks — slice 195

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Commit markers after every task, including a fixtures-only commit

Nine `**Commit**:` markers sit after Tasks 29, 30, 31, 32, 33, 34a, 34b, 34c and 35: one per task. Task 29 commits fixtures and a README that no code reads until Task 31, and 34b (effort 1) gets a commit of its own. Markers belong at working, tested points. Fold 29 into 31 (the reader uses the fixtures) and 34b into 34a; the rest can stay.

### [CONCERN] Task 30 breaks two hand-built insert helpers that no task updates

Task 30 makes `_INSERT_INSTRUMENT_SQL` write `figi` and `cik` (line 62; `src/manta_trading/data/base/instrument_registry.py:22-32`). `insert_instrument_rows` binds named placeholders from each dict, so a dict without those keys fails. Two existing helpers build such dicts by hand and pass them to `apply_symbol_list_changes`: `_row` at `test_apply_symbol_list_changes.py:17-31` (used from line 80) and `_row` at `test_symbols_search.py:27` (used at line 46). Neither is in Task 30's tests (line 64) or 34a's update list (line 148). File 1's rule, which this file adopts, says a mechanical update is made in the task that causes it. As written, the Task 30 commit is red. Add both helpers, with `figi: None, cik: None`, to Task 30.

### [CONCERN] No step writes `delisted_date` for the reused company's row, the twin, or a merged-away row

- The RENAME branch sets only `delisted_at_eodhd = TRUE` (lines 269-279). The SPLIT twin is inserted by `_INSERT_INSTRUMENT_SQL`, which has no date column (`instrument_registry.py:22-32`).
- Task 30 gives the date only to `_MARK_DELISTED_SQL` (line 63). `build_upsert_rows` emits no `delisted_date` (`rebuild.py:186-199`), though Task 31 (line 71) says Polygon's ended rows carry one.
- `apply_symbol_list_changes` (`instrument_registry.py:391-397`) and `_mark` (`symbol_list_diff.py:151-156`) have no date field, so Task 34a's "marked delisted with the delisted_date of Polygon's row" (line 132) has no path.
- Task 33 gives a cutoff only to SPLIT (line 108), so a RENAME has none. D7 (design lines 420-422) says the cutoff and `delisted_date` are the session before Polygon's end date.
- The merged-away row (lines 114-115) gets no date either.
- Consequence: `api_server/instrument_build.py:163` reads `delisted_date` for the end of life, and `routes/symbols.py:48` takes `active` from `delisted_at_eodhd` alone. The old company shows as inactive with no end date.
Name the date path: carry it through `build_upsert_rows` and the insert, add it to the `apply_symbol_list_changes` dicts, and give the RENAME and merge paths the date.

### [CONCERN] Ticker-change name rule contradicts itself across Tasks 33 and 34a

The Context Summary (line 43) and D7 (design line 438) say Polygon's name, without its ending, is used for a ticker change. Task 33 (line 109) rewrites only the symbol and `canonical_id`. Task 34a (line 133) says a stored name stays and only an empty name is filled. Give Task 33 the name rule and exclude ticker changes from 34a's "stays", or amend the design if the name should stay.

### [CONCERN] Task 31 misstates which module names the provider errors

The task says `symbol_list_outcome.py` and `symbol_list_report.py` both name the provider errors from `eodhd_symbol_list_client.py`. Only `symbol_list_outcome.py` does (lines 15-18, with `PROVIDER_ERRORS` at lines 23-27). `symbol_list_report.py` imports only from `reused_tickers` (lines 16-19). Correct the claim.

### [CONCERN] Task 31's reader has no one-page, sorted, or per-ticker mode that Tasks 32 and 34a need

Task 31 defines the reader as "returns all pages or raises". Task 34a's nightly run reads one page of the ended list, sorted by last change (line 140; design lines 407-409). It also asks for one ticker's ended listings when the old holder is off that page (line 140; design line 410). Neither mode is in Task 31's interface or tests. Specify a page limit and sort order for the nightly read, and a ticker filter for the per-ticker call.

### [CONCERN] Task 34c removes the `redact_token` import, but two calls remain in the same module

Task 34c (line 166) removes "the import of `redact_token` in `symbol_list_update.py`". The module still calls it at line 144 (the FAILED path in `run_symbol_list_update`) and at line 174 (the PROVIDER_UNAVAILABLE path in `_execute`). Without the import both raise `NameError`. Say what those calls become: keep the import, or remove the calls if Polygon's key stays out of URLs and errors (design lines 775-776).

### [CONCERN] Task 34c's `rg` success check fails on docstrings the task does not mention

The criterion at line 168 must find nothing for `fetch_v1_universe|filter_v1_universe|reused_tickers|eodhd_symbol_list_client|populate.delisted.dates`. After the listed deletions, these remain: `rebuild.py:8` (docstring), `symbol_list_diff.py:3`, `:6` and `:62` (docstrings). Also `rebuild.py:26` and `:27-29` import the two deleted names and go with `fetch_v1_universe`. Add rewriting those docstrings and imports to Task 34c.

### [CONCERN] PROVIDER_UNAVAILABLE mapping lands in Task 34b, after the Task 34a test that needs it

`PROVIDER_ERRORS` (lines 23-27) names `EodhdAccessError`, `EodhdSchemaError` and `httpx.HTTPError`. `_execute` catches only those (`symbol_list_update.py:169`). Task 34a's success case (line 130) needs a Polygon page failure to close PROVIDER_UNAVAILABLE. The outcome change is assigned to 34b (lines 154, 157). Between the two commits a Polygon failure closes as FAILED. Move the `PROVIDER_ERRORS` change into 34a. The report has a related gap: `symbol_list_report.py:112-113` counts every non-RENAME move as a split, so ticker changes are mislabelled until 34b too.

### [CONCERN] Task 33 deletes the old symbol's splits through a generic table loop, against the single-writer rule

Line 112 says splits go through `split_store` on both sides. Line 114 deletes the old symbol's rows in every table of `SYMBOL_MOVED_TABLES` "but instruments: its bars, actions and memberships". `splits` is in that set (`move_history.py:91`, asserted at line 102). Design line 87 makes `split_store.py` "the only writer of `splits`", and line 312 says all split writes go through it. A generic DELETE is a second writer. State which path removes the old symbol's splits.

### [CONCERN] Task 34a is overweight

Effort 4 bundles four pieces: the diff and update rewrite (lines 130-136); the caller and credential rewiring across three entry points, the daily pass's `polygon_session`, and `instruments update` (line 137); nine integration cases (lines 138-147); and edits to nine test files (line 148). Split it so the diff and update change, with its tests, is one commit and the wiring and CLI change is another.

### [CONCERN] Task 33 bundles three features and is overweight

Task 33 (effort 4) covers the TICKER_CHANGE move (lines 107-110), a new merge transaction with its own copy, gap, delete and rollup rules and five integration cases (lines 111-115, 119), and the `project_moves` change (line 116). The merge carries the mixing risk the design's risk section names. Split it into a ticker-change task (with `project_moves`) and a merge task.

### [CONCERN] First-run FIGI adoption by ticker has no same-company check, and "by ticker" is ambiguous

Line 88 says a row of ours without a stored FIGI and with the same ticker takes Polygon's IDs. The active listing for that ticker can be a later company than the one whose bars the row holds. If a reuse went undetected before the cutover, the row takes the new company's FIGI. Then the rule "our FIGI under the same ticker: no change" applies and nothing moves, so two companies' prices stay mixed. Task 35 would not list it, because no reused ticker is detected. The old code checks a previous holder by closes (`reused_tickers.py:127-146`, `match_date`); the new rule has no equivalent. Line 89 also says "by ticker" for the ended list, which can hold several rows for one ticker. Say which row is taken (for example, the latest end date) and how an undetected reuse is caught.

### [CONCERN] Task 35's production dry run selects columns that do not exist until migration 083

Task 35 (line 174) runs the dry run against production. The `figi` and `cik` columns exist only after migration 083, which Phase 7 applies. Task 34a (line 136) says a dry run without 083 treats them as empty, but not how. `_INSTRUMENT_COLUMNS` (`symbol_list_update.py:66-68`) is the SELECT the update runs. If it names `figi` and `cik`, the query fails with an undefined column on production and the dry run never reports. Say how the loader gets empty values without the columns (for example, detect them and select NULL).

### [NOTE] projectState cannot be checked in this checkout

This checkout is `main`. No slice branch appears in `.git/refs`, and `api/polygon.py`, `data/polygon_session.py`, `data/adjustment/split_store.py` and `data/acquisition/daemon/market_days.py` are absent; only `data/quality/polygon_daily.py` exists. The sibling worktrees are outside the working directory and not readable. Tasks 29, 31 and 33 depend on those files. I checked the rest of this file against `main`, and the migration numbers (081 in file 1, 082 in file 2, 083 here, 084 in file 4) do not collide.

### [NOTE] Task 35 does not name its runbook

"Describe it in the runbook" does not name a file. The design (line 617) names `project-documents/user/runbooks/100-production-operations.md`, which exists. Name it.

### [NOTE] Task 29 leaves the README and one fixture criterion unnamed

"Extend Polygon's README" should name `test/fixtures/polygon/README.md`, which file 1 creates (its tasks file, line 87). "A `CS` row that is a note" does not say which field or value makes it a note. Name the property the test needs.

### [NOTE] "The migration run twice" is ambiguous

Say whether the test checks that a second run is a no-op, and what it asserts.

### [NOTE] "(after a Finnhub venue too)" is unclear

The existing RENAME path already builds `canonical_id` from the old venue (`move_history.py:275`). Say that the ticker-change path does the same.

### [NOTE] The Context Summary says the design was updated to match, but it was not

Neither the design's interface table (line 68) nor D7 mentions `market=stocks`, the OTC market, the 32 rows without an exchange, or the 1,000-row page. Update the design or drop the claim.

### [NOTE] Task 30's reason for a new SQL function is slightly off

`_REFRESH_SQL` runs for a changed name, type or exchange (`WHERE` at lines 66-67), not only a changed name. The conclusion, that the IDs of existing rows need their own function, still holds.

### [PASS] Task 30's importer list for the exchange constants is complete, and `with_exchange` has no test

The repo-wide grep finds `with_exchange` and the two constants only in `eodhd_ticker.py`, `move_history.py:31`, `rebuild.py:22-24`, `index_symbols.py:30` and `test/quote_support/seed.py:23`. No test calls `with_exchange`. Task 30's list and its "no test today" claim are correct.

### [PASS] Task 33's account of `move_history` matches the code

The `__post_init__` rule (lines 66-68), the RENAME branch that sets the flag (lines 269-279), the EODHD-list guard (lines 281-283), `record_pending_bucket` in `_move_rollups` (line 252), and `project_moves` sending everything but RENAME down the split branch (`symbol_list_diff.py:181`) all match the task's description.

### Run Digest

- Response length: 22286 chars
- Response is newline-free: no
- Tool calls made: 53
- Tool calls failed: 2
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 54
- Tokens — prompt / cached / cache write / completion / reasoning: 4120792 / 3880323 / 240415 / 150759 / not computed
- Duration: 608.1 s
- Cost: $0.65 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 23
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 23
- Finding-shaped matches — surviving validation: 23
