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
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 9dbfc20282fbe1b2cb728f8d33c918b67697bc91
reviewedBlob: eadca205a1134782d256f61cab44533da48dbd02
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 58
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
    chars: 30212
    sha256: 6caca977f2de1f41c06a58c04010b53b972fee01fdded2740409db73bf1b5c9e
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 54782
    sha256: 311d091faf6d312dbf88136cb6372636959076c08442784a052a3f8a032299f3
    whole: true
filesRead:
  - "src/manta_trading/data/quality/polygon_daily.py"
  - "src/manta_trading/api/http_retry.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "test/unit/data/acquisition/daemon/test_daily_cycle_work_gating.py"
  - "src/manta_trading/market/schema/nyse_session_plan.py"
  - "src/manta_trading/data/gaps/update_data_gaps.py"
  - "src/manta_trading/data/acquisition/symbols.py"
  - "test/unit/data/acquisition/test_symbols.py"
  - "src/manta_trading/data/quality/accuracy.py"
  - "src/manta_trading/data/adjustment/price_check.py"
  - "src/manta_trading/data/gaps/daily_gap_reconcile.py"
  - "scripts/cutover_180_alpaca_minutes.py"
  - "scripts/cutover_069_coverage_history.py"
  - "src/manta_trading/data/adjustment/ingest.py"
  - "src/manta_trading/data/adjustment/split_refresh.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/cli/commands/data.py"
searches:
  - "list_files src/manta_trading/**/{polygon_daily,http_retry,daily,runner,market_days,market_day,health,polygon_session,split_store,daily_gap_reconcile,update_data_gaps,ingest,split_refresh,price_check,accuracy,providers/types,calendar_reconcile,symbols,price_level}.py in ."
  - "list_files {scripts/cutover_common.py,scripts/upgrade_production.py,scripts/cutover_180*.py,scripts/cutover_069*.py,scripts/minute_restore_gaps.py,scripts/provision_roles.sql,test/script_loader.py,test/load/test_167*.py,test/unit/data/quality/test_polygon_daily.py,test/unit/data/acquisition/daemon/test_daily_b\u2026 in /home/manta/source/repos/manta/trading-data"
  - "list_files .github/workflows/*.yml in /home/manta/source/repos/manta/trading-data"
  - "grep postgres|services:|MT_TIMESCALE|pytest|load in /home/manta/source/repos/manta/trading-data/.github/workflows/ci.yml"
  - "grep polygon_daily|PolygonDays|read_market_day|from_polygon_symbol|MarketDays|MarketDayError|DailyBar\\( in /home/manta/source/repos/manta/trading-data"
  - "grep POLYGON_|DAILY_REFRESH_TRAILING|DAILY_OWED|STOCK_BARS_MIN_SHARE|ROUNDED_PRICE_OFF|PRICE_SOURCES_AGREE|ALPACA_SYMBOLS_PER_REQUEST|CORPORATE_ACTIONS_WINDOW|EODHD_BULK_EOD_BASE_COST|INDEX_CHECK_SESSIONS|SWITCH_EVIDENCE|ACCURACY_BUDGET|HISTORY\\b in /home/manta/source/repos/manta/trading-data/src"
  - "grep pg_advisory|application_name|pg_try_advisory in /home/manta/source/repos/manta/trading-data/src"
  - "grep def |^class |^[A-Z_]+ *[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep make_price_check_fn|_check_prices|detail|PolygonDays|polygon_api_key|run_daily_cycle|async def _loop|def _loop|RuntimeError|run_ca_update|nothing_actionable|eodhd_get in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep def test_a_day_without_bars|def test_.*outside|Days\\b.*class|class .*Days|async def read in /home/manta/source/repos/manta/trading-data/test"
  - "grep DailyMode|eodhd_get\\(|_WARM_OUTCOMES|_select_daily_mode|_run_steady_state_cycle|_bulk_eod_url|_bars_by_symbol|_fetch_trailing_sessions|_trailing_session_dates in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/market/schema/migrations/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep make_price_check_fn|run_daily_cycle=|RuntimeError|PolygonDays|polygon_api_key|detail ==|detail= in /home/manta/source/repos/manta/trading-data/test/unit/data/acquisition/daemon"
  - "grep \\b0?8[01]\\b|provider.*CHECK|CHECK.*provider|session_accuracy_sql|nyse_session|sessions\\b.*CREATE in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep session_accuracy_sql|def hold_timers|def release_all|def require_passed|def read_history_weeks|class TradedBarsClient|rebuild-coverage|repair-coverage|run_job in /home/manta/source/repos/manta/trading-data"
  - "grep PRICE_SOURCES_AGREE|ROUNDED_PRICE|SYMBOL_LIST_MAX_DELIST|CORPORATE_ACTIONS_WINDOW|ca_update_due|__bulk_ca__|__spin_offs__ in /home/manta/source/repos/manta/trading-data/src"
  - "grep def read_history_weeks|class TradedBarsClient|async def fetch\\b|def fetch\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep CHECK\\s*\\(\\s*provider|provider\\s+IN|provider\\s*IN|'eodhd'\\s*,\\s*'alpaca'|CHECK.*granularity in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep INSERT\\s+INTO\\s+splits|DELETE\\s+FROM\\s+splits|UPDATE\\s+splits|INSERT\\s+INTO\\s+public\\.splits|\"splits\"|splits\\s+SET in /home/manta/source/repos/manta/trading-data/src"
  - "grep 'eodhd'|\"eodhd\"|ProviderType\\.EODHD in /home/manta/source/repos/manta/trading-data/src"
  - "grep def update_data_gaps|def pending_daily_symbols|def iter_active_instruments|def _replace|def upsert_splits|def store_split_history|max_tuples_decompressed|fetched_at|def build_upsert_rows in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep acquisition_state|commit\\(|transaction\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps"
  - "grep len\\(|ProviderType|POLYGON|EODHD|members|== \\d+ in /home/manta/source/repos/manta/trading-data/test/unit/test_provider_types.py"
  - "grep iter_active_instruments\\(|granularity=[\"']minute|pending_daily_symbols\\( in /home/manta/source/repos/manta/trading-data"
  - "grep def daemon_run|MT_TIMESCALE_DB_URL|granularity.*daily|add_typer\\(.*daily|daily_app|\"daily\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "list_files {project-documents/user/reference/daily-price-quality.md,project-documents/user/runbooks/100-production-operations.md,.env_sample,README.md,CHANGELOG.md,test/fixtures/**/README.md,test/unit/api/*.py,project-documents/user/notes/*-cutover.md} in /home/manta/source/repos/manta/trading-data"
  - "grep 195_000|daily_session_reads|POLYGON_LOCK|cutover-report|-cutover\\.md|def require_passed|def release_all in /home/manta/source/repos/manta/trading-data/scripts"
  - "list_files test/**/{test_migration_051_052.py,test_cold_start.py,test_role_privileges.py,test_cli_lists.py,test_provider_auth.py} in /home/manta/source/repos/manta/trading-data"
  - "grep ends_at_052|def test_chain|MAX_RETRY_COUNT\\s*[:=]|\"076_|076_|priority1 in /home/manta/source/repos/manta/trading-data"
  - "grep counts_attempt|seed_consumes_retry|stamp_turn\\( in /home/manta/source/repos/manta/trading-data/src"
  - "grep 3\\.9|7\\.8|assert .*< in /home/manta/source/repos/manta/trading-data/test/load/test_167_data_status_nfr.py"
  - "grep polygon_api_key|MT_POLYGON_API_KEY|RetryPolicy\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep class EodhdType|= \"[A-Za-z ]+\"$|INDEX|COMMON|ETF|FUND|CRYPTO|FOREX|BOND|CURRENCY|COMMODITY|PREFERRED in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/eodhd_classification.py"
  - "grep eodhd_type.*CHECK|CHECK.*eodhd_type|'Common Stock'|'FUND'|'Mutual Fund'|'Preferred Stock' in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "list_files * in /data/polygon-daily-snapshot"
  - "grep ^## \\[?0\\.32\\.(10|6)\\b|^version = |application_name in /home/manta/source/repos/manta/trading-data"
  - "grep MT_TIMESCALE_TEST_URL in /home/manta/source/repos/manta/trading-data"
sectionsInDocument: 19
sectionsCovered: 19
effort: xhigh
turns: 59
promptTokens: 3830265
cachedTokens: 3587053
cacheWriteTokens: 243166
completionTokens: 172048
durationSeconds: 680.2
costUsd: 0.678232
costBasis: provider
runId: run-20261231-p5-1518ed2a
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: process
    summary: "Commit markers sit after every task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:67"
  - id: F002
    severity: concern
    category: test-coverage
    summary: "Task 9b does not name the gating tests whose assertion D2 reverses"
    location: "test/unit/data/acquisition/daemon/test_daily_cycle_work_gating.py:106"
  - id: F003
    severity: concern
    category: missing-step
    summary: "Task 8b has no step that writes FAILED_RETRYABLE for a failed session"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:199"
  - id: F004
    severity: concern
    category: code-mismatch
    summary: "Task 5's provider-free join would duplicate minute rows"
    location: "src/manta_trading/data/acquisition/symbols.py:74"
  - id: F005
    severity: concern
    category: spec-gap
    summary: "Task 4's holder message cannot name an application"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:118"
  - id: F006
    severity: concern
    category: sizing
    summary: "Task 12 bundles a shared harness and a seven-step cutover"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:280"
  - id: F007
    severity: concern
    category: spec-conflict
    summary: "Task 12's dry run cannot both take the lock and refuse nothing"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:295"
  - id: F008
    severity: concern
    category: ci-gating
    summary: "The load test has no CI gate"
    location: ".github/workflows/ci.yml:21"
  - id: F009
    severity: note
    category: clarity
    summary: "The lock-error detail contradicts the no-error-text rule"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:218-219"
  - id: F010
    severity: note
    category: code-mismatch
    summary: "Polygon's `adjusted=false` must survive the move"
    location: "src/manta_trading/data/quality/polygon_daily.py:81"
  - id: F011
    severity: note
    category: test-coverage
    summary: "Runner tests need the lock factory injected"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:690"
  - id: F012
    severity: note
    category: duplication
    summary: "Task 6 duplicates the existing `seed_consumes_retry` switch"
    location: "src/manta_trading/data/gaps/update_data_gaps.py:205"
  - id: F013
    severity: note
    category: sequencing
    summary: "Task 8a's \"six passes\" test depends on Task 8b's walk"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:186"
  - id: F014
    severity: note
    category: spec-gap
    summary: "Task 10 leaves two behaviors open"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:262"
  - id: F015
    severity: note
    category: clarity
    summary: "Paths are relative, and `DailyMode` lives elsewhere"
    location: "src/manta_trading/constants.py:1039"
  - id: F016
    severity: note
    category: clarity
    summary: "\"Today's three\" is ambiguous"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md:95"
  - id: F017
    severity: note
    category: verification-gap
    summary: "Task 2's source path is unverified"
    location: "unverified"
  - id: F018
    severity: pass
    category: coverage
    summary: "Stage-1 test cases and success criteria have tasks"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:688"
  - id: F019
    severity: pass
    category: verified
    summary: "Task 5's rename scope matches the CHECK constraint"
    location: "src/manta_trading/data/universe/eodhd_classification.py:13"
  - id: F020
    severity: pass
    category: verified
    summary: "Task 7 and Task 9c grep criteria hold after the named edits"
    location: "src/manta_trading/data/acquisition/daemon/daily.py:895"
---

# Review: tasks — slice 195

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Commit markers sit after every task

There are 15 `**Commit**:` markers, one after each of Tasks 2 to 13 (lines 91, 113, 122, 146, 154, 177, 191, 209, 227, 246, 256, 266, 278, 305, 318). Line 67 makes one marker per task the rule. Markers belong at working, tested points. Task 2's commit (line 91) adds fixtures with no test, so it does not qualify. Keep markers where the tree works and the tests pass (for example after Tasks 3, 7, 9b, 12 and 13) and drop the rest.

### [CONCERN] Task 9b does not name the gating tests whose assertion D2 reverses

`test_drained_scope_makes_no_provider_call` (line 93) and `test_all_unactionable_scope_terminates_without_provider_call` (line 177) assert `nothing_actionable is True` for an empty pending list. Task 9b line 234 makes an owed or failed session work, so the assertions at lines 106 and 191 depend on an owed-session query that the test does not mock. The file also patches `_select_daily_mode` and `_run_steady_state_cycle` (lines 100–101, 137–141), and Task 9c deletes both. Task 9b (line 244) says only "update the existing tests in `test/unit/data/acquisition/daemon/`". The Conventions (line 71) require each reversed test to be named under the task. Name the file, state the reversed assertion, and say how the owed-session query is mocked.

### [CONCERN] Task 8b has no step that writes FAILED_RETRYABLE for a failed session

D2's table (design line 273) gives every stock in a failed session a `FAILED_RETRYABLE` gap. Task 8a's per-stock call covers only "each session without a bar" among the sessions read (line 184), and a failed session is not read. Task 8b's bullets say "raise if a session had failed" (line 199) but never write its rows. The test at line 202 expects `FAILED_RETRYABLE`, and line 203 expects no `RETRY_EXHAUSTED`. The second needs `counts_attempt=False` (design lines 280–283), which Task 8b never sets. Add a bullet for the failed-session write, with `FAILED_RETRYABLE` and `counts_attempt=False`.

### [CONCERN] Task 5's provider-free join would duplicate minute rows

Task 5 line 137 says `iter_active_instruments` joins the daily row "without naming a provider". The join at line 74 filters `s.provider = 'eodhd'` for every granularity. The function takes a `granularity` argument and is tested with `"minute"` (`test/unit/data/acquisition/test_symbols.py:74-79`). Dropping the filter there gives one output row per minute state row, so a symbol with two minute rows appears twice. Line 139 says minute rows keep their names. Restrict the provider-free join to `daily`, keep the filter for other granularities, and say so in the task.

### [CONCERN] Task 4's holder message cannot name an application

Line 118 says the error names the holder's "process id and application name from `pg_stat_activity`". No file under `src/` sets `application_name`, so every connection reports an empty name. The holder's pid is also in `pg_locks`, not `pg_stat_activity`, so the lookup must join the two. Tell the task to open the lock connection with `application_name` set, and to find the holder by joining `pg_locks` on the lock key to `pg_stat_activity` on pid.

### [CONCERN] Task 12 bundles a shared harness and a seven-step cutover

Task 12 is effort 4 with about 20 bullets. It covers the shared module (`cutover_195_common.py`: hold and release, reports, backups, `require_passed`, rollups), the prices script (seven steps, dry run, `--undo`), and six test bullets, including kill-and-rerun. Split it into 12a (the shared module, tested with faked host commands) and 12b (the prices script, tested through 12a).

### [CONCERN] Task 12's dry run cannot both take the lock and refuse nothing

Step 1 (line 288) takes the Polygon lock, and D1 (design lines 227–229) says the cutover scripts go through `polygon_session`. Line 295 says `--dry-run` "refuses nothing". The dry run also calls Polygon for sessions after the snapshot (line 290), so it needs the lock too, and a held lock, such as during a daemon pass, would refuse it. Walkthrough step 2 (design line 662) runs this dry run against production. State which behavior the dry run has. If it takes the lock, say it can refuse and exit with the lock message.

### [CONCERN] The load test has no CI gate

Task 13 names `test/load/test_167_data_status_nfr.py` as the gate (line 312), and line 68 says CI has no database and the release skill does not run it. CI runs only `pytest test/unit -m "not database"` (ci.yml:21), and no service is declared. So the gate is one manual run in Task 13, and nothing enforces it in later stages. Either add a task that wires the load test into CI with a database service, or state the gate as a manual release step and give the reason.

### [NOTE] The lock-error detail contradicts the no-error-text rule

Line 218 says `detail` has no error text, because it could hold an address with a key. Line 219 puts "the lock error's own message" in the same field. The lock message names only the holder, so it is safe, but the two lines need to agree. Say that the lock case is the one exception.

### [NOTE] Polygon's `adjusted=false` must survive the move

The request sends `params={"adjusted": "false"}`. D3's volume rule depends on Polygon's volume being unadjusted, so the rescale would double-count if the parameter were dropped. Task 3 rewrites the client and does not mention it. Add it to the move instructions.

### [NOTE] Runner tests need the lock factory injected

Task 9a changes `_loop` so every daily pass opens `polygon_session`. It names only `test_runner_pass_runs.py` and `test_runner_histories.py`. Six more runner tests also run the daily pass through `_loop`: `test_runner.py`, `test_runner_idle_hook.py`, `test_runner_idle_reason.py`, `test_runner_symbol_list.py`, `test_stop_when_done_invocations.py` and `test_daily_resume_behavior.py`. Without an injected factory they open a real connection. The mechanical-update rule covers them, but state the factory once in the shared harness (`test/unit/data/acquisition/daemon/_harness.py`) so those files need no edits.

### [NOTE] Task 6 duplicates the existing `seed_consumes_retry` switch

`update_data_gaps` already decides whether an attempt counts, from granularity: `seed_consumes_retry = granularity != _MINUTE_GRANULARITY`. `counts_attempt` would be a second switch for the same decision. Say whether it replaces the derived flag or combines with it (`seed_consumes_retry and counts_attempt`). Task 6 is also a one-flag change with one test and one caller (Task 8a), so it could merge into 8a.

### [NOTE] Task 8a's "six passes" test depends on Task 8b's walk

The test "absent from the same five sessions in six passes" needs repeated passes, and the pass is built in Task 8b. Under Task 8a it can only run by calling the per-stock function six times. Say so, or move the test to Task 8b.

### [NOTE] Task 10 leaves two behaviors open

Line 262 says the non-dry-run stores "through Task 8b", and the Context Summary (line 56) says "by the same function as the pass". Neither says whether the single-session store writes its `daily_session_reads` row. The design (lines 256–259) ties that row to finishing a walk over all symbols. Neither says what happens to a session Polygon has not published. State both.

### [NOTE] Paths are relative, and `DailyMode` lives elsewhere

The tasks write `daemon/daily.py` and `daemon/runner.py` (lines 215, 216, 231, 250). The real paths are under `src/manta_trading/data/acquisition/daemon/`. Line 250 lists `DailyMode` as something to delete from `daemon/daily.py`, but it is defined at `constants.py:1039` and imported into `daily.py`. Name the full paths, and say the `constants.py` entry goes too once nothing reads it.

### [NOTE] "Today's three" is ambiguous

`RetryPolicy`'s default is three exception types (`ConnectTimeout`, `ReadTimeout`, `RemoteProtocolError`, `src/manta_trading/api/http_retry.py:94`), not three statuses. Name them, so an implementer does not read the count as a status list.

### [NOTE] Task 2's source path is unverified

Task 2 reads `/data/polygon-daily-snapshot`. That path is outside the working directory, so I could not confirm that it exists or that it holds one grouped answer per session, as design D4 says. Confirm it on the host before the task runs.

### [PASS] Stage-1 test cases and success criteria have tasks

Every stage-1 case in the design's Test Cases section (lines 690–721, plus the volume cases at 725–727) maps to a test bullet in Tasks 3, 5, 7, 8a, 8b, 9b, 11 or 12. Each stage-1 success criterion maps to a task. The remaining cases belong to stages 2 to 5 and were not checked here.

### [PASS] Task 5's rename scope matches the CHECK constraint

`EodhdType` has three members (`COMMON_STOCK`, `ETF`, `INDEX`), and the `instruments.eodhd_type` CHECK is generated from them (`src/manta_trading/market/schema/migrations/minute.py:1483`). "Not of type INDEX" therefore means common stock or ETF, which matches the design's stock set.

### [PASS] Task 7 and Task 9c grep criteria hold after the named edits

Outside migrations, the only literal `INSERT INTO splits`, `DELETE FROM splits` or `UPDATE splits` are `ingest.py:132` and `split_refresh.py:217` and `:226`, all named in Task 7. The `eodhd_get(` call under `data/acquisition` that survives Task 9c's deletions is the one in `_do_daily_symbol` (line 895), as the criterion expects.

### Run Digest

- Response length: 22512 chars
- Response is newline-free: no
- Tool calls made: 58
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 59
- Tokens — prompt / cached / cache write / completion / reasoning: 3830265 / 3587053 / 243166 / 172048 / not computed
- Duration: 680.2 s
- Cost: $0.68 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 20
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 20
- Finding-shaped matches — surviving validation: 20
