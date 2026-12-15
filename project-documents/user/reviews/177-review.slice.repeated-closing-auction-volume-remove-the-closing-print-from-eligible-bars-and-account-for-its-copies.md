---
docType: review
layer: project
reviewType: slice
slice: repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261215
dateUpdated: 20261215
reviewedSha: be687f2f7d2d5ee796dbfb87406502d65fd75d84
reviewedBlob: 48863fc78ac59137da466573ab4a366a6bf4ccd7
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md"
    chars: 26731
    sha256: 08d50a377bbf9fb84606c48631e408447c7a475415204b02683998a37b187ebd
    whole: true
  - key: against
    path: "project-documents/user/architecture/140-arch.data-quality-operations.md"
    chars: 95316
    sha256: b21aad579332fba9550803edf614d5bb08f9943035245f2725badb15e1c8d57e
    whole: true
filesRead:
  - "src/manta_trading/market/closing_print.py"
  - "src/manta_trading/data/quality/off_tape_store.py"
  - "src/manta_trading/market/maintenance/off_tape_sweep.py"
  - "src/manta_trading/cli/commands/health_off_tape.py"
  - "src/manta_trading/cli/commands/off_tape.py"
  - "src/manta_trading/market/maintenance/cagg_repair.py"
  - "src/manta_trading/constants.py"
  - "src/manta_trading/api_server/routes/bars.py"
  - "src/manta_trading/market/schema/eligible_rollups_sql.py"
  - "test/integration/api_server/test_closing_print_route.py"
  - "scripts/cutover_176_symbol_list.py"
  - "scripts/cutover_common.py"
  - "test/integration/test_session_bars.py"
  - "test/integration/test_off_tape_sweep.py"
  - "src/manta_trading/data/base/symbol_calendar.py"
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "src/manta_trading/api_server/models/responses.py"
  - "test/integration/test_off_tape_marking.py"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/data/quality/off_tape.py"
  - "src/manta_trading/market/schema/eligible_sql.py"
  - "src/manta_trading/cli/commands/minute_session_mass.py"
  - "test/unit/cli/commands/test_health_off_tape.py"
  - "src/manta_trading/api_server/routes/bars_admission.py"
  - "src/manta_trading/market/maintenance/coverage_jobs.py"
  - "scripts/cutover_172_eligible_rollups.py"
  - "scripts/check_api_docs.py"
  - "test/integration/test_api_docs_examples.py"
searches:
  - "list_files src/manta_trading/**/{closing_print,off_tape_store,off_tape_sweep,symbol_calendar,cagg_repair,eligible_sql,health_off_tape,off_tape}*.py in ."
  - "list_files scripts/**/*.py in ."
  - "grep closing_print in /home/manta/source/repos/manta/trading-data"
  - "grep class OffTape|ALL\\s*=|def mark_symbol_days|def et_days_of|def symbol_calendar_or_none|def session_bounds|def session_span|def has_extended_hours|def resolve_cagg_jobs|holidays_seeded_through|class SymbolCalendar|def eligible_rollup_select|def eligible_sql|def eligible_ohlcv_select in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep OFF_TAPE_SHARE_(FLOOR|CEILING)\\s*=|OFF_TAPE_SWEEP_LOCK_TIMEOUT\\s*=|OFF_TAPE_SWEEP_STATEMENT_TIMEOUT\\s*=|OFF_TAPE_DAY_TZ\\s*=|GRANULARITY_BAR_MINUTES\\s*[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep off_tape|\\b15\\b|OffTape in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/eligible_rollups_sql.py"
  - "grep closing_print|prints|GRANULARITY|ELIGIBLE|PrintMode in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/bars.py"
  - "grep off_tape|OffTape|ALL|15 in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/eligible_sql.py"
  - "grep OFF_TAPE_SHARE_(FLOOR|CEILING) in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep prints|eligible|ELIGIBLE|closing_print|DEFAULT_PRINT_MODE in /home/manta/source/repos/manta/trading-data/test/integration/api_server/test_closing_print_route.py"
  - "grep closing_print in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/session_responses.py"
  - "grep closing_print|off_tape|prints|mark_inserted|mark_days|ALL|15 in /home/manta/source/repos/manta/trading-data/test/integration/test_closing_print.py"
  - "grep mark_days|mark_inserted|chunk_masks|check_share|fetch_off_tape_counts|OffTapeCounts|cutover_176|cutover_common|off_tape_sweep|measure_off_tape in /home/manta/source/repos/manta/trading-data"
  - "grep ^def |^class |^[A-Z_]+ *(:|=) in /home/manta/source/repos/manta/trading-data/scripts/cutover_common.py"
  - "grep ^if __name__|^def main|sys.argv|typer|argparse in /home/manta/source/repos/manta/trading-data/scripts/cutover_176_symbol_list.py"
  - "grep ^def |^class |^[A-Z_]+\\s*[:=] in /home/manta/source/repos/manta/trading-data/scripts/cutover_common.py"
  - "grep STEPS|def run_steps|def hold_timers|def release_timers|Step\\(|def install_step|def step_|def _step in /home/manta/source/repos/manta/trading-data/scripts/cutover_176_symbol_list.py"
  - "grep OffTapeCounts\\(|check_share\\(|gather_off_tape|len\\(checks\\)|== \\d+ checks|off-tape share|off-tape unevaluated in /home/manta/source/repos/manta/trading-data/test"
  - "grep 20:00|17:00|01:00|00:00|extended|closing|print|UTC in /home/manta/source/repos/manta/trading-data/test/integration/test_off_tape_marking.py"
  - "grep closing_print|prints=eligible|prints\\\"?: *\\\"?eligible|eligible in /home/manta/source/repos/manta/trading-data/test"
  - "grep 20:00|17:00|01:00|T00:00|T01:00|extended_close|EXTENDED_CLOSE|closing_print|print in ."
  - "grep mark_symbol_days|expected|assert|golden|detector|def test_|UTC|fixture in /home/manta/source/repos/manta/trading-data/test/integration/test_off_tape_sweep.py"
  - "grep ^#{2,3} |Not established|not established in /home/manta/source/repos/manta/trading-data/docs/api/reference.md"
  - "grep not established|Not established in /home/manta/source/repos/manta/trading-data"
  - "grep GROWTH-ANOMALY|growth_wal|growth_db_size in /home/manta/source/repos/manta/trading-data"
  - "grep MINUTE_CAGG_BUCKET_WIDTH\\b.*=|MINUTE_CAGG_CHUNK_INTERVAL\\s*[:=]|compress_after|COMPRESS_AFTER|columnstore.*(after|days)|mark_inserted\\(|2020-01-02|DATE '2020|date\\(2020, 1, 2\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep len\\(checks\\)|len\\(rows\\)|== 2|== 3|gather_off_tape|\"off-tape in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_health_off_tape.py"
  - "grep ^from manta_trading\\.market|^from manta_trading\\.data\\.|^import manta_trading\\.market in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality"
  - "grep ^from manta_trading\\.(market|data)\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base"
  - "grep ^from manta_trading\\.(data|market)\\b|^from manta_trading\\.market\\.session_bars|^from manta_trading\\.market\\.calendar_days in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/session_bars.py"
  - "grep 177|closing|print|response field|Excluded|rules out in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep .{0,160}(177|closing.print|Closing.print|repeated).{0,220} in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep GROWTH-ANOMALY|growth_wal|growth_db_size in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files test/fixtures/off_tape/* in /home/manta/source/repos/manta/trading-data"
  - "grep closing_print|raw prints|served at 1m|tape-eligible in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/responses.py"
  - "grep \"closing_print\"|raw prints|served at 1m|eligible \\(the default\\) in /home/manta/source/repos/manta/trading-data/docs/api/openapi.json"
  - "grep mark_symbol_days|\\bmark_day\\(|mark_inserted|mark_days\\( in /home/manta/source/repos/manta/trading-data/test"
  - "grep 177 in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "list_files **/{closing_print,off_tape_store,off_tape_sweep,symbol_calendar,cagg_repair,eligible_sql,health_off_tape,cutover_common,off_tape}*.py in /home/manta/source/repos/manta/trading-data"
  - "list_files scripts/cutover*.py in /home/manta/source/repos/manta/trading-data"
  - "grep (?i)closing.print|closing auction|off-tape share in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep OFF_TAPE_SHARE_FLOOR|OFF_TAPE_SHARE_CEILING|class OffTape|ALL\\s*=|OFF_TAPE_SWEEP_LOCK_TIMEOUT|OFF_TAPE_SWEEP_STATEMENT_TIMEOUT|OFF_TAPE_DAY_TZ\\s*= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep mark_inserted|has_eligible_price|eligible_ohlcv_select|eligible_rollup_select in /home/manta/source/repos/manta/trading-data/src"
  - "grep def resolve_cagg_jobs|def \\w+|policy|procedure in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/cagg_repair.py"
  - "grep closing_print|with_closing_print|PrintMode|prints=|ELIGIBLE|prints_all|granularity.*ALL in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep gather_off_tape|OffTapeCounts|check_share|check_unevaluated|UNEVALUATED_CHECK|SHARE_CHECK|fetch_off_tape_counts|off-tape share|off-tape unevaluated in /home/manta/source/repos/manta/trading-data"
  - "grep mark_days|mark_inserted|chunk_masks|sweep_chunk|write_masks|closing_print_marks|with_closing_print|symbol_calendar_or_none in /home/manta/source/repos/manta/trading-data/test"
  - "list_files **/test*176*cutover*.py in /home/manta/source/repos/manta/trading-data"
  - "grep cutover_176|cutover_common|import_module|runpy|spec_from_file_location in /home/manta/source/repos/manta/trading-data/test"
  - "grep (?i)not established|closing auction|closing print|^#{2,3} .*(2\\.9|3\\.2)|^#{2,3} .*(Trades|Prints|print) in /home/manta/source/repos/manta/trading-data"
  - "list_files {docs/api/*.md,project-documents/user/notes/174*.md,project-documents/user/runbooks/100*.md,CHANGELOG.md,scripts/cutover_177*.py} in /home/manta/source/repos/manta/trading-data"
  - "grep AS time_bucket|AS bucket\\b|minute_count in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep alter_job|finally:|scheduled => (true|false)|def pause|def resume|_resume|resume_jobs|pause_jobs in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^from manta_trading\\.market|^from manta_trading\\.data\\.quality|^from manta_trading\\.cli|^import manta_trading in /home/manta/source/repos/manta/trading-data/src/manta_trading/data"
  - "grep ^from manta_trading|^import manta_trading|^    from manta_trading in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/session_bars.py"
  - "grep ^from manta_trading|^import manta_trading|^    from manta_trading in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/calendar_days.py"
  - "grep mark_days|mark_inserted|chunk_masks|sweep_chunk|closing_print_marks|_extended_closes|extended_close|trading_calendar_id|20:00|T20:00|hour=20|17:00 in /home/manta/source/repos/manta/trading-data/test"
  - "grep CREATE TABLE trading_sessions|extended_close_utc|trading_calendar_id|calendar_id\\s+text|session_date in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep instruments|trading_calendar|INSERT INTO|01:00|00:00:00|def test_|expected|assert in /home/manta/source/repos/manta/trading-data/test/integration/test_off_tape_marking.py"
  - "grep def test_|instruments|trading_calendar_id|2026-01-1[45]|01:00|20:00|extended in /home/manta/source/repos/manta/trading-data/test/integration/test_off_tape_sweep.py"
  - "grep GROWTH-ANOMALY|growth_wal|growth_db_size in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep install\\(|installed ==|already|check-then|_current|skip in /home/manta/source/repos/manta/trading-data/scripts/cutover_176_symbol_list.py"
  - "grep growth|wal|db_size|GROWTH in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health_backup.py"
  - "grep growth_wal|growth_db_size in /home/manta/source/repos/manta/trading-data"
  - "grep maintenance-url-env|MAINTENANCE|sudo.*-E|env=|setenv|--preserve-env|env_keep|MT_TIMESCALE_MAINTENANCE_URL in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep reference\\.md|agents\\.md|closing_print|not established in /home/manta/source/repos/manta/trading-data"
  - "grep reference\\.md|agents\\.md|closing_print|not established|def main|assert|prints in /home/manta/source/repos/manta/trading-data/scripts/check_api_docs.py"
  - "grep closing_print|reference\\.md|agents\\.md|prints|eligible in /home/manta/source/repos/manta/trading-data/test/integration/test_api_docs_examples.py"
  - "grep NASDAQ|Nasdaq|single-price|single price|20:00 in /home/manta/source/repos/manta/trading-data/project-documents/user/notes/174-close-stamp-bar.md"
turns: 115
promptTokens: 10331655
cachedTokens: 9824777
cacheWriteTokens: 506758
completionTokens: 318184
durationSeconds: 1407.9
costUsd: 1.561595
runId: run-20261215-p4-bf58705d
squadronVersion: 0.25.14
findings:
  - id: F001
    severity: concern
    category: architecture
    summary: "The mask definition changes without a 140 amendment"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:127-137"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F002
    severity: concern
    category: sequencing
    summary: "A stopped or failed rollup refresh leaves a paused job and a decompressed chunk, with no bound"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:172"
  - id: F003
    severity: concern
    category: verification
    summary: "Walkthrough step 4 queries a column that does not exist"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:289"
  - id: F004
    severity: concern
    category: verification
    summary: "Criterion 4 has no check across sessions, and the refresh command does not check its own result"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:247"
  - id: F005
    severity: concern
    category: proportionality
    summary: "The design carries duplicated verification text, restated prior-slice behaviour and a speculative interface"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:240-301"
  - id: F006
    severity: concern
    category: existing-tests
    summary: "Existing sweep and marking tests fail under the rule, and the design says the sweep is unchanged"
    location: "test/integration/test_off_tape_sweep.py:158"
  - id: F007
    severity: concern
    category: existing-tests
    summary: "Health change needs a print count that the health counts type does not carry"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:182-183"
  - id: F008
    severity: concern
    category: existing-tests
    summary: "The existing 193 route test pins the eligible read serving the print"
    location: "test/integration/api_server/test_closing_print_route.py:64"
  - id: F009
    severity: concern
    category: architecture
    summary: "The rule is written at two call sites, one of them misplaced, and the bulk sweep uses the per-symbol Python form"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:86"
  - id: F010
    severity: concern
    category: architecture
    summary: "The cagg refresh command sits under `off-tape`, outside the `caggs` group"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:89"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F011
    severity: concern
    category: existing-code
    summary: "The design keeps the refresh policy running, where the code says both policies must be paused"
    location: "src/manta_trading/market/maintenance/cagg_repair.py:98-100"
  - id: F012
    severity: concern
    category: failure-modes
    summary: "Timeouts, lock waits and errors on the refresh path are not specified"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:169-172"
  - id: F013
    severity: concern
    category: verification
    summary: "`off_tape <> 15` misses unevaluated prints in the verification SQL and the pending predicate"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:285"
  - id: F014
    severity: concern
    category: sequencing
    summary: "The calendar check runs after the install that starts the rule, so \"stops before any write\" does not hold"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:336"
  - id: F015
    severity: concern
    category: proportionality
    summary: "Re-mark runtime is unstated, its reuse claim is ambiguous, and its failure modes are only referenced"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:158-160"
  - id: F016
    severity: concern
    category: integration
    summary: "`resolve_cagg_jobs` needs dict-row connections, and the off-tape CLI connection returns tuples"
    location: "src/manta_trading/cli/commands/off_tape.py:69-84"
  - id: F017
    severity: concern
    category: integration
    summary: "The maintenance URL handoff to the new commands is not specified, and `sudo` drops the variable"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:187"
  - id: F018
    severity: concern
    category: error-handling
    summary: "The two forms of the print definition disagree on a NULL extended close and on the holiday bound"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:137"
  - id: F019
    severity: concern
    category: testing
    summary: "The health change breaks pinned tests, and the new row's inputs are undefined"
    location: "test/unit/cli/commands/test_health_off_tape.py:69-91"
  - id: F020
    severity: note
    category: documentation
    summary: "Value bullet says the 4h rollup stops carrying a bar, but on winter and early-close days it does not"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:43"
  - id: F021
    severity: note
    category: documentation
    summary: "\"Only under `prints=all`, served at 1m only\" is accurate for `true` but imprecise"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:125"
  - id: F022
    severity: note
    category: verification
    summary: "Walkthrough step 6 names the wrong 4h window"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:298"
  - id: F023
    severity: note
    category: operator-walk
    summary: "The operator's entry point, checkout and variable name are not stated"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:268"
  - id: F024
    severity: note
    category: failure-modes
    summary: "The insert path has no stated behaviour for a session with no extended close"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:133-134"
  - id: F025
    severity: note
    category: test-cases
    summary: "The test case at line 313 conflicts with the design's own neighbour effect"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:313"
  - id: F026
    severity: note
    category: dependency
    summary: "The rule's home in `data/quality` would import from `market`"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:86"
  - id: F027
    severity: note
    category: health
    summary: "The health share arithmetic cannot be checked from the document"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:182"
  - id: F028
    severity: note
    category: verification
    summary: "The walkthrough does not run `value parity`"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:299"
  - id: F029
    severity: note
    category: reuse
    summary: "The reuse claim needs parameters the sweep does not have"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:158"
  - id: F030
    severity: pass
    category: plan-alignment
    summary: "Scope and dependencies match the slice plan entry 177"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:6-11"
  - id: F031
    severity: note
    category: correctness
    summary: "FOTO, a provider-NASDAQ ETF, carries the stamp daily, and the population statement does not cover it"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:36"
  - id: F032
    severity: note
    category: correctness
    summary: "One of the 4,208 bars at the extended close is not single-price, and the rule marks it anyway"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:132"
  - id: F033
    severity: note
    category: error-handling
    summary: "No calendar means no rule, which is a silent fallback with no check behind it"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:133"
  - id: F034
    severity: note
    category: docs
    summary: "`closing_print: true` is served at 1m only for `session=utc`"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:125"
  - id: F035
    severity: note
    category: docs
    summary: "The rule's location is split across two modules"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:86"
  - id: F036
    severity: note
    category: architecture
    summary: "The rule adds a `data/` to `market/` dependency"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:86"
  - id: F037
    severity: note
    category: docs
    summary: "Check-then-act for install is in the 176 script, not in `cutover_common`"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:199"
  - id: F038
    severity: note
    category: docs
    summary: "Which checkout runs the cutover is undefined"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:268"
  - id: F039
    severity: note
    category: testing
    summary: "Walkthrough step 6 needs a response saved before the cutover, which no step captures"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:298"
  - id: F040
    severity: note
    category: testing
    summary: "The consumer documents have gates the verification does not list"
    location: "project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:222-224"
---

# Review: slice — slice 177

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $0.7487 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 21 findings | $0.8091 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 24 → 19 findings | $0.0037 |

## Findings

### [CONCERN] The mask definition changes without a 140 amendment

140 says a bar's mask "is a function of its symbol's whole ET day … and nothing else" (lines 1787–1790). The rule makes the mask depend on the symbol's calendar and the extended close in `trading_sessions` (design line 130). The design also changes what `off-tape share` counts (line 182) and adds a health row (line 183), and 140's Health paragraph (lines 1801–1805) describes neither. Document Changes (design lines 222–226) amend the API docs and the 174 note, not 140. Fix: add a 140 amendment covering the mask definition and the health rows, as 171–176 did.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The calendar rule makes the mask depend on the calendar, which architecture 140 forbids, and 140 is not amended" (project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:127-137)

Architecture 140 says a bar's mask "is a function of its symbol's whole ET day ... and nothing else" (lines 1787–1790). Its Health paragraph defines `off-tape share` as the marked share of the judged day (lines 1803–1805). `src/manta_trading/data/quality/off_tape.py:14-15` repeats the invariant. The design makes a print's mask depend on the symbol's calendar, its extended-close stamps and the `holidays_seeded_through` bound (lines 130–135). Line 182 changes what the share check counts. Technical Scope item 5 (line 54) does not list 140 for amendment. The slice plan entry for 177 (`140-slices.data-quality-operations.md` line 115) assigns no health change either. Amend 140 in this slice (the invariant, the health definition, and the read-API statement) or record the calendar dependency as a stated exception.

### [CONCERN] A stopped or failed rollup refresh leaves a paused job and a decompressed chunk, with no bound

Per stored chunk the command decompresses, refreshes and recompresses, and pauses and resumes the columnstore job around the run. If the process is killed, or a call raises after the decompress, the job stays paused and the chunk stays decompressed until someone reruns. The design's only mitigation is the rerun (test case, line 321) and the cutover's "safe to run again" (line 274). The standalone `refresh-closing-print-buckets` command has no stated resume in a `finally`, no health line for a paused job, and no lock against a second repair or `caggs repair` on the same cagg. 140's coverage repair bounds the same state with an unconditional resume, a repair lock and an hourly health line (lines 1875–1879 and 1907–1912). Fix: resume in a `finally`, add a health row for a paused rollup job, and hold a per-family lock as 175 does.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The rollup pause is not restored when the run fails, and the design pauses a different set of jobs from the existing helper" (project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:172)

The design says the columnstore job is "paused for the run and resumed at the end" (line 172), with no resume on failure. A refresh error, a lock timeout or a killed process leaves the 4h columnstore job paused and the stored chunk decompressed. The re-mark's transaction keeps its state atomic. This step does not. The repo already has the pattern: `paused_coverage_jobs` (`src/manta_trading/market/maintenance/coverage_jobs.py:152-183`) pauses a view's jobs, resumes them in `finally` and reads the catalog back. Architecture 140 (lines 1897–1901) has 175's health line report an unscheduled coverage job. The design uses neither, adds no equivalent health line, and does not say how an operator sees a paused 4h job after a crash. The existing helper also pauses the refresh policy, which must stay running for 4h because the coverage index reads it (`cagg_repair.py:183-227`). The design needs a named columnstore-only variant. Its only remedy is a rerun (line 321), which fails again if the cause persists.

### [CONCERN] Walkthrough step 4 queries a column that does not exist

The rollup bucket column is `time_bucket` (`src/manta_trading/market/schema/eligible_rollups_sql.py:88-97`, `ROLLUP_COLUMNS`). The step's `WHERE bucket = …` fails as written. The step hedges ("the bucket column's name is taken from the view") instead of naming the column, which leaves the operator to guess. Fix: use `time_bucket` and remove the hedge.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Walkthrough step 4 queries a column the rollups do not have" (project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:289)

The step queries `WHERE bucket = '2026-12-04 01:00+00'`. The eligible rollups name the column `time_bucket` (`src/manta_trading/market/schema/eligible_rollups_sql.py:131`; the migration at `src/manta_trading/market/schema/migrations/minute.py:1851` and onward; `health_value_parity.py:138` reads `r.time_bucket`). The parenthetical "taken from the view" does not tell the operator what to write, and the query fails as written with an undefined column. Use `time_bucket`.

### [CONCERN] Criterion 4 has no check across sessions, and the refresh command does not check its own result

Criterion 4 (line 247) requires that no print bucket in the three rollups has a price, across the covered sessions. The cutover's verify step (line 204) is "the counts and API reads of the walkthrough": one bucket (step 4) and one sampled 4h bar (step 6). Nothing runs the criterion as a set. The design does not say that the refresh command checks or reports the buckets it changed. Run before the re-mark, it has no recorded change to consume (line 114's rule), so it exits without changing anything and every print bucket keeps its prices. Fix: a set-level check for criterion 4 per rollup in the verify step, and a refresh command that fails when a print bucket still has a price.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The rollup refresh has no failure table, no disk check, no timeouts, and no check that a refresh changed the bucket" (project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:169-173)

- Decompressing a stored 70-day chunk needs free disk. The repo attests that headroom before a repair because free space can't be read (`cagg_repair.py:481-484`, `_REQUIRED_HEADROOM_GB = 20.0`). The design has no headroom attestation and no outcome for a full disk during decompress.
- The CLI connection sets `statement_timeout = 0` (`off_tape.py:81-83`). The design sets no lock timeout and no hold-back for this step, unlike the re-mark (line 158). A decompress blocked behind a reader or writer can hang without bound.
- The refresh is a plain `refresh_continuous_aggregate`. `_rebuild_window` records that a plain refresh does nothing once the invalidation entries are consumed (`cagg_repair.py:353-355`). A no-op here leaves the print priced in the rollup, and the step still reports success until the walkthrough count (line 289) catches it. The step needs its own post-refresh check on each bucket.

### [CONCERN] The design carries duplicated verification text, restated prior-slice behaviour and a speculative interface

Success criteria 2, 5, 7, 8 and 9 restate walkthrough steps 5–9 almost word for word, so each check is written twice. Data Flow (lines 99–106) restates the 171–173 behaviour that the 172 and 173 docs already state. Patterns (lines 185–189) restates 171's URL-variable convention. The Provides bullet (line 233) offers the bulk SQL form "for any later check that needs it" with no consumer named. Cuts: keep one copy of each check (the walkthrough), keep only the new line in Data Flow, drop line 233, and move the measured figures (lines 132, 145, 160, 171) into the docs the design already edits.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Proportionality: the design repeats itself and adds a fallback path it rejects in spirit" (project-documents/user/slices/177-slice.repeated-closing-auction-volume-remove-the-closing-print-from-eligible-bars-and-account-for-its-copies.md:333-336)

Cut or consolidate:
1. The Mitigation fallback (line 335) is a second write path into continuous-aggregate materialization. Line 177 rejects that kind of write. Replace it with a stop-and-redesign line.
2. "The print definition in bulk SQL form, for any later check" (line 233) is speculative.
3. The cutover order appears in Data Flow (lines 105–106), the Migration Plan (lines 195–205), the walkthrough (lines 270–301), and Test Cases. The success criteria (lines 240–252) restate the walkthrough. Keep one.
4. The copies decision (lines 139–148) and the Overview restate #88 and the 174 note's measurements. Point to the note instead.
Keep the calendar check (lines 201, 336) and the rejected-alternative decisions (lines 164, 177).

### [CONCERN] Existing sweep and marking tests fail under the rule, and the design says the sweep is unchanged

`_expected()` (lines 63–70) builds expected marks from the detector-only `mark_day`, and the assertions at lines 158 and 187 compare stored marks against it. `SPY_2026-01-07` is in `DAYS` (line 45) and runs past the 01:00 UTC print, so that print row is stored as `OffTape.ALL` after the change and fails the comparison. Line 346 compares stored marks with `mark_symbol_days`, which the design leaves detector-only. `test/integration/test_off_tape_marking.py:156` fails the same way, since `expected()` (lines 93–94) uses `mark_day`. The design's Consumes section (design line 238) says 171's "detector and sweep" are "unchanged in behaviour", while line 50 says the sweep applies the rule. The Test Cases list has none of these updates. Fix: list the expected-mask changes and correct line 238.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Health change needs a print count that the health counts type does not carry

Excluding prints from `off-tape share` needs a count of prints. `OffTapeCounts` has four fields (`src/manta_trading/cli/commands/health_off_tape.py:40-46`), and the design does not say where the print count comes from. Six sites construct it positionally: five in `test/unit/cli/commands/test_health_off_tape.py` (lines 24, 28, 38, 66, 91) and one at `test/unit/cli/commands/test_data_health.py:653`. Adding a field without a default breaks all six. Fix: name the query that produces the print count and update or default those constructors.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The existing 193 route test pins the eligible read serving the print

The fixture writes the print with `off_tape = 0` (line 47). The test (lines 64–73) asserts that the default `prints=eligible` 1m read returns `closing_print: true` at 01:00 UTC. The design removes that read (line 125; criterion 2 at line 245), but the test keeps passing only because the fixture never runs the rule, so it now asserts the state the slice forbids. The design lists no test change and no eligible-read test. Fix: write the print as `OffTape.ALL` or through the insert path, assert it is absent from the eligible read, and keep the flag assertion under `prints=all`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The rule is written at two call sites, one of them misplaced, and the bulk sweep uses the per-symbol Python form

The Component table places the rule in `data/quality/off_tape_store.py` and says it is "applied in `mark_days` and in the sweep's `chunk_masks`". `chunk_masks` is in `src/manta_trading/market/maintenance/off_tape_sweep.py:185`, not in that module. The rule is therefore written twice, in two modules, which goes against the one marking routine the 171 code describes and the no-duplication rule. Line 137 assigns the Python form to insert paths and 193's flag, and the SQL join to "bulk work (re-mark, health, verification)". The sweep is bulk work, but it would use the per-symbol Python form, which costs at least one calendar query per symbol per chunk (`src/manta_trading/data/base/symbol_calendar.py:64-70`), for every chunk. Fix: one function that applies the rule to one symbol's bars and is called from both paths, with the design stating which form each path uses.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The cagg refresh command sits under `off-tape`, outside the `caggs` group

140 lists five command groups (lines 593–597) and puts continuous-aggregate maintenance under `mt data caggs` (lines 785–795). `refresh-closing-print-buckets` decompresses stored cagg chunks, refreshes buckets and changes the columnstore job's state, which is cagg maintenance. Under `off-tape` it becomes a second cagg-mutating surface with its own pause and verification rules. Fix: place it under `caggs`, or amend 140 with the reason.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The design keeps the refresh policy running, where the code says both policies must be paused

The design pauses only the columnstore job and says the refresh policy "keeps running: a manual refresh and the policy wait on each other and nothing is dropped" (design line 172). The pre-flight rule in `cagg_repair.py:98-100`, enforced at lines 264–277, says both policies must be paused for a cagg under repair, because "a policy firing mid drop/refresh is the journal's silent-loss collision". The design drops nothing, so the collision may not apply, but the design asserts safety without a measurement and does not address the rule it departs from. Fix: state why the collision does not apply here, and measure it on the test cluster. The risk section (design lines 330–335) already calls this path untried.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Timeouts, lock waits and errors on the refresh path are not specified

The re-mark inherits lock and statement timeouts, the deadlock retry and the checksum stop from 171 (line 158). The rollup refresh has none stated. `refresh_continuous_aggregate` cannot run inside a transaction (`cagg_repair.py:353-355`), so the sweep's `SET LOCAL` pattern does not apply. The design also does not name the statement timeout: the `off-tape` CLI's connection sets `statement_timeout = 0` (`src/manta_trading/cli/commands/off_tape.py:83`). It does not say what happens when one `CALL` raises (stop, skip the bucket, or report and continue). Line 207 says timers are not held, but that covers only the re-mark, so the refresh can wait on a running minute pass or on the policy with no bound. Fix: name the timeouts, the per-bucket error policy (stop, name the bucket, leave the job resumed) and the wait behaviour.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `off_tape <> 15` misses unevaluated prints in the verification SQL and the pending predicate

In SQL, `NULL <> 15` is not true. The stored-marks check at line 285 therefore counts an unevaluated print (`off_tape IS NULL`) as clean, so the step can report 0 while a print is still unevaluated. Success criterion 1 (line 244) says "a mask other than `OffTape.ALL`", which includes NULL. The same comparison in State Management (line 113, "not `OffTape.ALL`") would skip a chunk that holds only a NULL print. Fix: use `off_tape IS DISTINCT FROM 15` in all three places.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The calendar check runs after the install that starts the rule, so "stops before any write" does not hold

The migration table runs `install` first, which "restart[s] services" (line 199), and line 161 says the release goes first. From then on the daemon and CLI insert paths apply the rule through `mark_inserted` (`src/manta_trading/data/acquisition/daemon/minute.py:1534`, `src/manta_trading/market/timescale_minute_db.py:225`). The calendar check (step 3, lines 201–202) is read-only SQL that the installed code does not need. A wrong early-close date that receives inserts in the window before the check gets real 17:00 ET minutes marked `OffTape.ALL`, and the check then fails the cutover with those marks already written. Run the calendar check before `install`, and say so in the table.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Re-mark runtime is unstated, its reuse claim is ambiguous, and its failure modes are only referenced

The design says the re-mark reuses the 171 sweep's code (line 158) and gives about 400 s per production-sized chunk for the sweep (line 160). `sweep_chunk` calls `chunk_masks` (`src/manta_trading/market/maintenance/off_tape_sweep.py:214`), which runs the detector over the whole chunk. At 390 chunks that is about 43 hours (390 × 400 s) inside a deploy step, and the design never states it. A print-only update would be far cheaper, but the design doesn't say which it is. `plan()` and `run_sweep()` select chunks by `NULL` mark (`off_tape_sweep.py:75-77, 143-148`), so the re-mark cannot reuse them unchanged. Name the shared pieces (the transaction shell, a parameterised pending predicate) and give the expected duration. The failure modes are "as in the 171 sweep", not enumerated. The checksum-mismatch stop and the statement-timeout rollback should be named.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `resolve_cagg_jobs` needs dict-row connections, and the off-tape CLI connection returns tuples

`resolve_cagg_jobs` reads `row["job_id"]` (`src/manta_trading/market/maintenance/cagg_repair.py:150-153`), so it needs dict rows. `_connect` opens an autocommit connection with the default tuple rows. The design names `resolve_cagg_jobs` as the job lookup (line 76) and builds the rollup command on this CLI pattern (line 89), but never mentions the row factory. The first pause raises `TypeError` before any write, so the failure is loud, but the step as written cannot run. The per-bucket refresh also must run in autocommit. `_rebuild_window` documents that `refresh_continuous_aggregate` cannot run inside a transaction (`cagg_repair.py:342-345`). The design's per-chunk "decompress, refresh, compress" (line 172) does not say so. Build the rollup connection with dict rows and autocommit, as `scripts/cutover_172_eligible_rollups.py:148-149` does.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The maintenance URL handoff to the new commands is not specified, and `sudo` drops the variable

The commands read the URL from a named variable (`src/manta_trading/cli/commands/off_tape.py:58-66`). The error text says `sudo` drops it. The design doesn't name the variable the cutover uses, or how the cutover passes it to the child process. The walkthrough's `sudo mt-run data health` (line 299) is a different call. The 172 cutover sets the variable on an unprivileged `uv run mt` child, from `.env` (`scripts/cutover_172_eligible_rollups.py:114-127`). The 177 cutover needs the same pattern, and the design must say so. Otherwise every maintenance step exits 2 on the first run.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The two forms of the print definition disagree on a NULL extended close and on the holiday bound

The Python form raises `MissingExtendedBoundsError` for a session with no extended close on an extended-hours calendar. 193's integration test pins that (`test/integration/test_closing_print.py:201`). The SQL join drops such a row silently, because `NULL = m.time` is never true. The SQL form also omits the `holidays_seeded_through` bound that the Python form applies (`src/manta_trading/market/closing_print.py:94`). The design says "a test holds them equal on one fixture" but does not say the SQL form must raise or apply the bound. The stored-marks check (lines 280–288), the re-mark's pending query and the new health row all use the join, so none can detect a session with a missing close. Add a test-case line for a NULL extended close (expected: an error) and state that the SQL form applies the same bound.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The health change breaks pinned tests, and the new row's inputs are undefined

`test_no_session_fails_both` asserts the exact two-row list (lines 69–74), so a third row fails it. `test_fetch_reads_the_sessions_et_day` mocks a three-column result (line 86) and asserts `OffTapeCounts("2026-01-07", BARS, 0, 6_400)` (line 91). `OffTapeCounts` is built positionally in this file (lines 24, 28) and in `test/unit/cli/commands/test_data_health.py:653`. The design changes the share query (line 182) and adds a row (line 183), but its test sections (lines 254–259, 303–324) list no test changes. The design also doesn't say how the new row gets the judged day's extended close. `TradingSessionBounds` carries only UTC open and close (`src/manta_trading/cli/commands/minute_session_mass.py:42-47`). It doesn't say what the row reports with no judged session, though the share row fails with `_NO_SESSION` (`health_off_tape.py:36, 92`).

Reviewer: haiku-xhigh, run 2

### [NOTE] Value bullet says the 4h rollup stops carrying a bar, but on winter and early-close days it does not

Line 43 says the 1h and 4h rollups "stop carrying a bar … that is nothing but a repeat". Lines 173 and 220 say the 4h bar stays on winter days and early closes and loses only the print's volume and price. Limit the claim to the 1h rollup and to summer 4h.

Reviewer: haiku-xhigh, run 1

### [NOTE] "Only under `prints=all`, served at 1m only" is accurate for `true` but imprecise

Session mode serves `prints=all` at every intraday size (`src/manta_trading/api_server/routes/bars.py:214-216`; 140 lines 1824–1826). Session frames always report `closing_print` as false (`src/manta_trading/api_server/models/session_responses.py:26`), so the claim holds for `true`. The sentence should still say "`utc` `prints=all` at 1m".

Reviewer: haiku-xhigh, run 1

### [NOTE] Walkthrough step 6 names the wrong 4h window

A 4h bar stamped 00:00 UTC covers 00:00–03:59 UTC (`src/manta_trading/constants.py:1284`), but the step sums the eligible 1m bars from 00:00 to 00:59. The equality appears to hold only if there are no bars after the 20:00 ET print. The step should state the window it sums.

Reviewer: haiku-xhigh, run 1

### [NOTE] The operator's entry point, checkout and variable name are not stated

The cutover runs "from the operator checkout at the release tag", which the design does not name. `cutover_common.preflight` (`scripts/cutover_common.py:127-147`) refuses to run unless the working directory has `deploy/` and `.env` and the ref is on origin. Special Considerations (line 352) forbid working in the production checkout, which is the checkout the cutover could be run from. The walkthrough passes `--maintenance-url-env <NAME>` (line 276) with no name, and the CLI refuses a missing or unset variable (`src/manta_trading/cli/commands/off_tape.py:47-66`). `cutover_common.py:271` lists `MT_TIMESCALE_MAINTENANCE_URL`, which the design could name. Fix: name the checkout, the variable the cutover passes, and the required tag push.

Reviewer: haiku-xhigh, run 1

### [NOTE] The insert path has no stated behaviour for a session with no extended close

193's `_extended_closes` raises `MissingExtendedBoundsError` for a session with no extended close on a calendar with extended hours (`src/manta_trading/market/closing_print.py:118-121`). `mark_inserted` logs and re-raises (`src/manta_trading/data/quality/off_tape_store.py:154-166`), so the whole write fails. Line 134 decides failure for an ambiguous calendar but not for this case, and no test case covers it. Fix: state the behaviour and add a test case.

Reviewer: haiku-xhigh, run 1

### [NOTE] The test case at line 313 conflicts with the design's own neighbour effect

The case says that inserting only the print into an already-marked day writes "no other row". Line 135 says the print's presence changes its neighbours' detector marks. If they change, those rows are written, which is correct. Restate the expectation as "only rows whose mask changes are written".

Reviewer: haiku-xhigh, run 1

### [NOTE] The rule's home in `data/quality` would import from `market`

`off_tape_store.py` would import `market/closing_print.py`, which imports `market/session_bars.py`, so the dependency runs from data to market. `src/manta_trading/data/quality/migrate_cold_start.py:21` already does this, so the direction is allowed. The design should say so, or put the rule on the market side and pass its result in.

Reviewer: haiku-xhigh, run 1

### [NOTE] The health share arithmetic cannot be checked from the document

The floor and ceiling are shares: 0.13% and 0.69% (`src/manta_trading/constants.py:1639`, `:1646`). Line 182 quotes marked-bar counts ("about 4,200 marked bars to a day's 3,400 to 5,400") without the day's total bar count. Whether prints "pass the floor" depends on that total. State the total or the resulting share.

Reviewer: haiku-xhigh, run 1

### [NOTE] The walkthrough does not run `value parity`

140 uses `value parity` (lines 822–826) as the check that rollup rows equal a 1m recompute. The refresh rewrites rollup rows, and the walkthrough checks one bucket and one sampled bar. Add `value parity` to step 7.

Reviewer: haiku-xhigh, run 1

### [NOTE] The reuse claim needs parameters the sweep does not have

`plan`, `unevaluated_chunks` and `_has_null` are hard-wired to `off_tape IS NULL` (`src/manta_trading/market/maintenance/off_tape_sweep.py:132-163`), and `run_sweep` requires an autocommit connection (lines 263–264). `list_chunks` uses a tuple-row cursor (line 124), while `resolve_cagg_jobs` needs a dict-row connection (`cagg_repair.py:134-135`). "Whose code is reused" needs the pending predicate and the row factory named.

Reviewer: haiku-xhigh, run 1

### [PASS] Scope and dependencies match the slice plan entry 177

The slice plan entry (`project-documents/user/architecture/140-slices.data-quality-operations.md:115`) asks for a marking rule with the print in the existing `off_tape` mask, `closing_print` kept under `prints=all`, the copies documented, no new route or field, NYSE early closes checked, and the re-mark and rollup size settled. The design covers each of these (lines 118–153 and 146), and its frontmatter dependencies (171–174, 193) match the plan.

Reviewer: haiku-xhigh, run 1

### [NOTE] FOTO, a provider-NASDAQ ETF, carries the stamp daily, and the population statement does not cover it

The Overview names NYSE Arca and Cboe BZX ETFs and NYSE stocks on early closes. The 174 note records FOTO, listed as NASDAQ by the provider, carrying the 20:00 stamp on all 64 sampled days, with its real venue unconfirmed (`project-documents/user/notes/174-close-stamp-bar.md:42, 86–88`). The calendar rule covers it either way. The design should say so and say the venue question is open. The slice plan (line 115) says NASDAQ-listed symbols carry no print.

Reviewer: haiku-xhigh, run 2

### [NOTE] One of the 4,208 bars at the extended close is not single-price, and the rule marks it anyway

The design says "the rule marks all of them." If that one bar is a real multi-trade minute, eligible reads lose real trades. Identify the bar, and say whether it is a print.

Reviewer: haiku-xhigh, run 2

### [NOTE] No calendar means no rule, which is a silent fallback with no check behind it

`symbol_calendar_or_none` returns `None` for a symbol with no calendar (`src/manta_trading/data/base/symbol_calendar.py:53-56`), and the rule then returns the detector's mask. The project rule against silent fallbacks asks for an explicit failure. The health row and the cutover checks use the same calendar, so a NULL-calendar symbol's print is invisible to every check. Have the cutover checks count instruments with a NULL calendar that hold minute bars, or state the exception explicitly.

Reviewer: haiku-xhigh, run 2

### [NOTE] `closing_print: true` is served at 1m only for `session=utc`

`src/manta_trading/api_server/routes/bars_admission.py:113-126` serves `prints=all` at every intraday size in session mode, and `src/manta_trading/market/session_bars.py:165` sets `closing_print` to false there. The sentence holds only for `session=utc`. Say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] The rule's location is split across two modules

The component table places the rule in `data/quality/off_tape_store.py`, and its text says it applies in "the sweep's `chunk_masks`". `chunk_masks` is in `src/manta_trading/market/maintenance/off_tape_sweep.py:185-195`. Name both modules.

Reviewer: haiku-xhigh, run 2

### [NOTE] The rule adds a `data/` to `market/` dependency

`src/manta_trading/data/quality/off_tape_store.py` will import `market/closing_print.py`, and through it `market/session_bars.py`. The usual direction is market to data (`off_tape_sweep.py` imports `off_tape_store`). Precedent exists (`src/manta_trading/data/gaps/minute_coverage.py:32` imports `market.maintenance.cagg_freshness`), so this is not a violation. The design should state the direction as intended.

Reviewer: haiku-xhigh, run 2

### [NOTE] Check-then-act for install is in the 176 script, not in `cutover_common`

`scripts/cutover_common.py:170-186` runs the installer unconditionally. The already-installed check is in `scripts/cutover_176_symbol_list.py:158-167` (`step_install`). Name that pattern correctly, or move the check into `cutover_common`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Which checkout runs the cutover is undefined

Line 268 says "from the operator checkout at the release tag". Line 352 says to work "in a clone, not the `trading-data` checkout". `scripts/cutover_common.py:127-130` requires `deploy/` and `.env` in the working directory, and says "the dev checkout root". Name the checkout.

Reviewer: haiku-xhigh, run 2

### [NOTE] Walkthrough step 6 needs a response saved before the cutover, which no step captures

"a volume 1,015,909 lower than in a response saved before the cutover" can only be checked against a baseline, and the checks step captures none. Criterion 5 (line 248) compares the 4h bar with the summed eligible 1m bars and needs no baseline. Use it as the automated check.

Reviewer: haiku-xhigh, run 2

### [NOTE] The consumer documents have gates the verification does not list

`scripts/check_api_docs.py --check` and `test/integration/test_api_docs_examples.py` govern `docs/api/reference.md` and `docs/api/agents.md`. The edits to §2.9, §3.2 and `agents.md` must keep both green. Add them to the verification list.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 30833 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 115
- Tokens — prompt / cached / cache write / completion / reasoning: 10331655 / 9824777 / 506758 / 318184 / not computed
- Duration: 1407.9 s
- Cost: $1.56
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Resolved 2026-12-15 in the design and in `140-arch.data-quality-operations.md`.

- Finding 1 (mask definition, 140 not amended): fixed. Added the amendment "The closing print (slice 177)" to architecture 140 (mask, health rows, the two commands); the design's mask decision and scope item 5 name it.
- Finding 2 (failed rollup refresh leaves a paused job and a decompressed chunk): fixed. The pause goes through `paused_coverage_jobs` (resume in `finally`, read back), the command holds a per-rollup advisory lock, and a new health row `rollup jobs` fails on a job left unscheduled with no lock held.
- Finding 3 (`bucket` column): fixed. Step 4 uses `time_bucket`; the hedge is gone.
- Finding 4 (criterion 4 has no set-level check): fixed. Step 4 is a count over every year for each of the four rollups; the command checks its print buckets after each stored chunk and refuses to start before the re-mark is done.
- Finding 5 (duplication, speculative interface): fixed. Data Flow keeps only the new lines; the criteria point at walkthrough steps instead of restating them; the "for any later check" bullet and the URL-convention pattern are removed; the write-the-stored-rows fallback is replaced by a stop; the copies decision points to #88. The measured figures that decisions rest on stay in the design.
- Finding 6 (existing sweep and marking tests): fixed. Test case added for the two test files' expected masks; "Consumes" now says the sweep applies the rule.
- Finding 7 (`OffTapeCounts` carries no print count): fixed. The health decision names the query, the changed `marked` and the new field `unmarked_prints`; a test case covers the existing constructors.
- Finding 8 (193 route test pins the eligible read): fixed. Test case added: print stored as `OffTape.ALL`, absent from the default read, flagged under `prints=all`.
- Finding 9 (rule written at two call sites): fixed. One function, `apply_closing_prints`, called by `mark_days` and by `chunk_masks`; the design names both modules and which form of the definition each path uses (the sweep reads closes once per calendar per chunk).
- Finding 10 (command outside `caggs`): fixed. It is now `mt data caggs refresh-closing-prints`; 140's amendment says it joins the group.
- Finding 11 (refresh policy kept running): fixed. The design states why the both-paused rule does not apply (nothing is dropped) and adds a test-cluster case with a concurrent head refresh.
- Finding 12 (timeouts and errors on the refresh path): fixed. Session-level lock and statement timeouts are named; any error stops the run, names rollup, chunk and bucket, and resumes the job; headroom is attested as for `repair`.
- Finding 13 (`<> 15` misses `NULL`): fixed. `IS DISTINCT FROM` in the pending rule, the verification SQL, the health count and criterion 1; test case added.
- Finding 14 (calendar check after install): fixed. The calendar check is the first step, before the install.
- Finding 15 (re-mark runtime, reuse, failure modes): fixed. The design says the re-mark does not run the detector, names the shared shell and its own pending query, lists the failure modes in a table, and gives the 171 sweep's measured cost with the statement that the cutover outlasts a session and is rerun. No hour figure for this run is given: the PM's standing rule is to size by scope, and nothing measures it yet.
- Finding 16 (dict rows, autocommit): fixed. The rollup command's connection is stated as autocommit with dict rows.
- Finding 17 (maintenance URL handoff): fixed. The Migration Plan names `MT_TIMESCALE_MAINTENANCE_URL`, read from the checkout's `.env` and set on an unprivileged `uv run mt` child, as the 172 cutover does.
- Finding 18 (two forms disagree): fixed. Both forms apply the holiday bound, and bulk callers raise `MissingExtendedBoundsError` on a `NULL` extended close; two test cases added.
- Finding 19 (pinned health tests, new row's inputs): fixed. The decision says where the extended closes come from and what the row reports with no session; a test case covers the existing tests.
- Finding 20 (note, Value bullet): corrected. The bullet is limited to `1h` and summer `4h`.
- Finding 21 (note, "only under prints=all"): corrected to `session=utc` with `prints=all`.
- Finding 22 (note, wrong 4h window): corrected. Step 6 sums the bar's own four hours.
- Finding 23 (note, entry point and variable): corrected with Finding 17: checkout, tag push and variable are named.
- Finding 24 (note, session with no extended close): stated with Finding 18.
- Finding 25 (note, test case wording): corrected to "only rows whose mask changes are written".
- Finding 26 (note, data imports market): one line added naming the existing precedent, with Finding 9.
- Finding 27 (note, share arithmetic): no change. A note; the figures given are counts on both sides.
- Finding 28 (note, `value parity`): step 7 names it, since the step was rewritten for Finding 2.
- Finding 29 (note, reuse parameters): resolved with Findings 15 and 16.
- Finding 30 (pass): no change.
- Finding 31 (note, FOTO): no change. The rule is by calendar and covers it; the venue question stays in the 174 note.
- Finding 32 (note, one multi-price bar): no change. The rule deliberately ignores prices so it matches 193's flag exactly.
- Finding 33 (note, no calendar): the cutover's checks step now fails on an instrument that holds minute bars and names no calendar.
- Finding 34 (note, `session=utc`): corrected with Finding 21.
- Finding 35 (note, two modules): corrected with Finding 9.
- Finding 36 (note, dependency direction): same as Finding 26.
- Finding 37 (note, check-then-act): corrected. The install row cites the 176 script's `step_install`.
- Finding 38 (note, which checkout): corrected with Finding 23; Special Considerations separates development (a clone) from the cutover (the dev checkout).
- Finding 39 (note, saved response): corrected. Step 6 no longer needs a baseline.
- Finding 40 (note, docs gates): step 9 names `check_api_docs.py --check` and `test_api_docs_examples.py`.
