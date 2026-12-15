---
docType: review
layer: project
reviewType: code
slice: daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261215
dateUpdated: 20261215
reviewedSha: 4a98510bc45176c348507d6873be6e65771f255b
reviewedBlob: 8b3c01a455b61544d9c682d2fefc10465acc6a48
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/api/eodhd_sync.py"
  - "src/manta_trading/data/universe/reused_tickers.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "scripts/provision_roles.sql"
  - "scripts/cutover_172_eligible_rollups.py"
searches:
  - "grep def try_advisory_lock|def advisory_lock|pg_try_advisory|pg_advisory in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/locking.py"
  - "grep timescale_db_url|eodhd_api_key|finnhub_api_key in /home/manta/source/repos/manta/trading-data/src/manta_trading/config.py"
  - "grep QUOTA_BUCKET_VAR in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep timescale_db_url|eodhd_api_key in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep timescale_db_url:|eodhd_api_key:|finnhub_api_key:|class Settings in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep QuotaBucketMisconfiguredError|QuotaBucketUnsetError in /home/manta/source/repos/manta/trading-data/src"
  - "grep cutover_172_eligible_rollups|cutover_0244|upsert_eodhd_universe|update_names|refresh_names|load_existing_by_symbol|_delete_orphans|only-names|only_names|skip-finnhub|skip_finnhub|orphans_deleted|non_us_dropped|data\\.universe\\.names in /home/manta/source/repos/manta/trading-data"
  - "grep cutover_0244|upsert_eodhd_universe|update_names|refresh_names|load_existing_by_symbol|_delete_orphans|_count_and_sample_orphans|only_names|skip_finnhub|orphans_deleted|non_us_dropped|universe\\.names|universe import names in /home/manta/source/repos/manta/trading-data"
  - "grep EodhdSymbolListClient|US_EQUITY_CALENDAR_ID|AssetClass|EODHD_INDEX_EXCHANGE|EODHD_US_EXCHANGE|with_exchange|EodhdType|filter_v1_universe|is_non_us_exchange|map_finnhub_exchange|FinnhubAccessError|RetryPolicy|FinnhubIpoClient|ConnectionPool|Any\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/rebuild.py"
  - "grep \\bSettings\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep def iter_active_instruments|delisted_date|delisted_at_eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/symbols.py"
  - "grep def start_log|def say|def start_log\\(|NOTES_DIR|mode=|open\\( in /home/manta/source/repos/manta/trading-data/scripts/cutover_common.py"
  - "grep pass_run_pool|is_explicit_scope|def _validate_credentials in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep def from_pool|class EodhdSymbolListClient|def __init__|def pass_run_recorder|yield in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep APP_ROLE|GRANT EXECUTE|GRANT .* TO \\{|DO \\$\\$ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/kalshi.py"
  - "grep GRANULARITY_SOURCE|MINUTE_COVERAGE_VIEW|DAILY_COVERAGE_VIEW|^MINUTE_OHLCV_TABLE|^DAILY_OHLCV_TABLE|COVERAGE_BUCKET_INTERVAL in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep ^class Context|^class Step\\b|^class StepFailed|^def _connect|^def _installed_commit|^def _mt\\b|^def run_steps|^ENV_FILE|^SERVE_URL|^def fire_unit|^def verify_same_database|^def wait_for_serve|^def install|^def migrate|^def preflight|^def restart_serve_if_active|^def hold_timers|^def release_timers in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep DAILY_PASS_FIRING_TIMES_UTC|MINUTE_PASS_FIRING_TIMES_UTC in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep def _update_symbol_list|symbol-list update raised|_symbol_list_noop|run_symbol_list_update: Callable in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep def _take_locks|def move_history|except \\(MoveLockUnavailableError|def _describe|def _make_moves|except \\(QuotaBucket|def run_symbol_list_update|except Exception as exc|def _execute|if not dry_run:\\s*$|clear_refreshed_pending\\(conn\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
  - "grep def refresh_pending_buckets|except psycopg.Error|def run_caggs_refresh_pending|from manta_trading.cli.commands.symbol_list|def symbol_list_hook in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/symbol_list.py"
  - "grep instruments rebuild|--only-names|--skip-finnhub in /home/manta/source/repos/manta/trading-data"
  - "grep instruments rebuild|--only-names|--skip-finnhub in /home/manta/source/repos/manta/trading-data"
  - "grep instruments|symbol list|symbol-list|populate in /home/manta/source/repos/manta/trading-data/README.md"
  - "grep _LOCK_KEY\\b.*=|_000_00[0-9]\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep iter_active_instruments\\(|symbol_list=|symbol_list =  in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^def parse_ohlc_prices|^UNUSABLE_BAR_ERRORS|^def redact_token|^def ago\\b|^def eodhd_ticker|^def with_exchange|^class HealthCheck|^class QuotaWaitAborted|^class PassRunRecorder|def latest_ended|def open\\(|def close\\(|^class CycleGranularity|^class QuotaBucket\\b|^def eodhd_get in /home/manta/source/repos/manta/trading-data/src"
  - "grep COMPLETE_QUOTA|PROVIDER_UNAVAILABLE =|INCOMPLETE =|FAILED =|COMPLETE = in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/pass_runs.py"
  - "grep ^from |^import |^    from manta|_pass_kind_check_sql in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/kalshi.py"
  - "grep def _pass_kind_check_sql in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep def _symbols_run_exists|apply_started_before = _symbols_run_exists|from cutover_172_eligible_rollups|report.write_text|ok = run_steps|def check_dry_run|if apply_started_before: in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep WHERE \\(i.delisted_at_eodhd = false|WHERE \\(i.delisted_at_eodhd = true|OR \\(i.delisted_at_eodhd = true in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/symbols.py"
  - "grep registry.apply_symbol_list_changes|def _write|if last_bar is None|last_bar = _last_stored_daily_bar in /home/manta/source/repos/manta/trading-data/src"
  - "grep non-US|non_us|cross-listing|ADR in /home/manta/source/repos/manta/trading-data/CHANGELOG.md"
turns: 50
promptTokens: 8400362
cachedTokens: 7889532
cacheWriteTokens: 510766
completionTokens: 161363
durationSeconds: 708.3
costUsd: 1.457617
runId: run-20261215-p6-bc8a4791
squadronVersion: 0.25.14
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "Handlers that record an exception and continue lack the required justification"
    location: "src/manta_trading/data/universe/symbol_list_update.py:237"
  - id: F002
    severity: concern
    category: correctness
    summary: "Quota or deadline aborts mark tickers pending that were never checked"
    location: "src/manta_trading/data/universe/reused_tickers.py:283"
  - id: F003
    severity: concern
    category: correctness
    summary: "Cutover dry-run sanity checks relax after any earlier `symbols` run, not only a partial apply"
    location: "scripts/cutover_176_symbol_list.py:115"
  - id: F004
    severity: concern
    category: correctness
    summary: "Delisted rows with no bars stay in the daily selection indefinitely"
    location: "src/manta_trading/data/acquisition/daemon/daily.py:1069"
  - id: F005
    severity: note
    category: error-handling-observability
    summary: "Runner's symbol-list hook swallows every exception"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:566"
  - id: F006
    severity: note
    category: error-handling-observability
    summary: "Same-day cutover re-run overwrites the earlier report"
    location: "scripts/cutover_176_symbol_list.py:339"
  - id: F007
    severity: note
    category: error-handling-observability
    summary: "Exceptions outside `run_steps`' fixed list leave the failing step \"not run\""
    location: "scripts/cutover_172_eligible_rollups.py:293"
  - id: F008
    severity: note
    category: architectural-decay
    summary: "Return value discarded, and an always-empty placeholder constant"
    location: "src/manta_trading/data/universe/symbol_list_update.py:292"
  - id: F009
    severity: note
    category: architectural-decay
    summary: "Lazy import works around a `health` ↔ `health_symbol_list` cycle"
    location: "src/manta_trading/cli/commands/health_symbol_list.py"
  - id: F010
    severity: pass
    category: correctness
    summary: "Move locks are transaction-scoped, as `move_history` requires"
    location: "src/manta_trading/data/universe/move_history.py:128"
  - id: F011
    severity: pass
    category: security-hygiene
    summary: "Rollup rename binds symbols as parameters"
    location: "src/manta_trading/market/schema/rename_symbol_rollups_sql.py"
  - id: F012
    severity: pass
    category: correctness
    summary: "Derived `OHLCV_CAGG_VIEWS` matches the removed literal"
    location: "src/manta_trading/constants.py:1683"
  - id: F013
    severity: note
    category: documentation-drift
    summary: "Stale-threshold docstring does not match its value"
    location: "src/manta_trading/constants.py#HEALTH_SYMBOL_LIST_STALE_AFTER"
  - id: F014
    severity: note
    category: error-handling-observability
    summary: "Error-path narration bypasses the logger the rule names"
    location: "scripts/cutover_176_symbol_list.py#main"
  - id: F015
    severity: note
    category: consistency-rot
    summary: "Variable named as a repair result holds an exit code"
    location: "scripts/cutover_176_symbol_list.py#step_parity"
  - id: F016
    severity: note
    category: test-debt
    summary: "Loose disjunction in an assertion"
    location: "test/unit/test_cutover_176.py#test_a_rollup_whose_volume_differs_from_the_grouped_daily_bars_stops"
  - id: F017
    severity: note
    category: test-debt
    summary: "Date arithmetic with `replace(day=...)` is fragile"
    location: "test/integration/data/test_rollup_pending.py#test_pending_rows_are_deleted_only_once_the_bucket_is_refreshed"
  - id: F018
    severity: note
    category: dependency-config-debt
    summary: "Possible leftover import after `run_rebuild` lost its EODHD path"
    location: "src/manta_trading/data/universe/rebuild.py"
---

# Review: code — slice 176

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $1.1045 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 8 findings | $0.3519 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0013 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/universe/rebuild.py:81 | Non-US Finnhub rows are re-queried on every `--only-finnhub` run |
| haiku-xhigh | architectural-decay | CONCERN | scripts/cutover_176_symbol_list.py:53 | Cutover imports private helpers from another cutover script |
| haiku | documentation-drift | CONCERN | test/unit/universe/test_reused_tickers.py\#test_ticker_still_serving_the_stored_bar_is_not_moved | Test comment names the wrong ticker in the "still serving" case |

## Findings

### [CONCERN] Handlers that record an exception and continue lack the required justification

Three handlers log with `logger.exception` and continue without re-raising, and none has the justification comment that rule (b) requires:
- `_make_moves` catches `MoveLockUnavailableError, psycopg.Error` (symbol_list_update.py:237).
- `refresh_pending_buckets` catches `psycopg.Error` (cli/commands/symbol_list.py:176).
- `find_moves` catches `httpx.HTTPError, EodhdCallFailedError, ValueError` (reused_tickers.py:288).

Recording the ticker as pending is reasonable, but `psycopg.Error` is the base of every database error, including permission and schema errors. A missing grant would turn every move into "pending: InsufficientPrivilege" and close the run INCOMPLETE instead of FAILED. Narrow the catch to `psycopg.OperationalError`, or add the justification comment at each site.

Reviewer: haiku-xhigh

Also raised by haiku: "Per-ticker exception swallow has no justifying comment" (src/manta_trading/data/universe/reused_tickers.py#find_moves)

`find_moves` catches `(httpx.HTTPError, EodhdCallFailedError, ValueError)`, logs with `_logger.exception`, records a `PendingTicker`, and continues. The project rule for swallowing a specific exception requires an inline comment explaining why swallowing is correct, and none is given. The same pattern appears in `symbol_list_update._make_moves` for `(MoveLockUnavailableError, psycopg.Error)`. Recording the ticker as pending is a defensible design, but the rule still applies. `ValueError` is also broad for a network-and-parse boundary.

### [CONCERN] Quota or deadline aborts mark tickers pending that were never checked

On a quota or deadline abort, `find_moves` calls `_mark_pending(result, tickers[index:], …)` (lines 283 and 286). `tickers` is every base ticker that has a new `_old` twin, including tickers with no `instruments` row or no stored daily bars. Lines 274–276 skip those without any EODHD call, so they were never undecided, but the tail marking still turns them into `PendingTicker`s. The effects: the run closes INCOMPLETE, their twins drop out of the diff via `symbol_list_diff._left_alone_symbols`, and `health_symbol_list` names them as pending. A deadline- or quota-cut daily run would therefore fail the health check over tickers this database does not hold. The tests `test_quota_error_leaves_every_undecided_ticker_pending` and `test_deadline_passed_leaves_the_remaining_tickers_pending` only use tickers with rows and stored bars, so this path is not exercised. Mark only the remaining tickers that would have made a call, and add a case with an untracked ticker after the abort point.

Reviewer: haiku-xhigh

### [CONCERN] Cutover dry-run sanity checks relax after any earlier `symbols` run, not only a partial apply

`_symbols_run_exists()` counts any `pass_runs` row with `pass = 'symbols'`, whatever its outcome. `step_dry_run` (line 172) sets `apply_started_before` from it, and `check_dry_run` (scripts/cutover_176_checks.py:98) then returns after only the guard and pending checks. `check_apply` (line 118) also skips the counts comparison. An earlier apply that closed FAILED or PROVIDER_UNAVAILABLE without writing anything therefore disables the ANT→ANT_old presence check and the 135±15 band. Those are the only checks on the actual set of reuses. The docstring intent is "after a partial apply", but the predicate is "any row". Relax only when a prior `symbols` run recorded `moved>0`, so the band check still applies after a run that moved nothing.

Reviewer: haiku-xhigh

### [CONCERN] Delisted rows with no bars stay in the daily selection indefinitely

D5 leaves `delisted_date` NULL when a delisted row has no stored bar. `_update_delisted_date_if_needed` falls through to `_last_stored_daily_bar` (line 1069), which returns None, and then returns at line 1070. `iter_active_instruments` keeps every row with `delisted_at_eodhd = true AND delisted_date IS NULL` (symbols.py:75–76, 89–90), and `pending_daily_symbols` offers it again at every daily boundary (daily.py:398). The selector docstring says "subsequent cycles exclude the symbol naturally", which is true only once a date is set. A delisted row EODHD has no history for is therefore attempted twice a day for good. In the bulk path that costs a DB round trip and a `data_gaps` write each time; in the per-symbol path it costs an EODHD call. `test_apply_symbol_list_changes.py` asserts the NULL date (NEIB) but never runs a second cycle. Give the no-bars case a terminal state, and add a test that runs two cycles and checks the row leaves the selection.

Reviewer: haiku-xhigh

### [NOTE] Runner's symbol-list hook swallows every exception

`_update_symbol_list` catches `Exception`, logs it, and lets the daily cycle run. That is the intended D1 behavior, and it matches the runner's existing catch around the daily cycle (about line 842). I am noting it rather than flagging it. It neither re-raises nor names a specific exception, so it is the first site to revisit if rule (c) is tightened for daemon-loop helpers.

Reviewer: haiku-xhigh

### [NOTE] Same-day cutover re-run overwrites the earlier report

The report name uses only the date (`{started[:10]}-176-cutover.md`) and is written with `write_text`, so a re-run replaces the earlier attempt's FAIL report. The narration log is opened in append mode (`cutover_common.start_log`), so the failed attempt's lines survive there. Include the full start time in the report name, or append.

Reviewer: haiku-xhigh

### [NOTE] Exceptions outside `run_steps`' fixed list leave the failing step "not run"

`run_steps` records FAIL only for `StepFailed`, `CutoverError`, `BuildRefused`, `SubprocessError`, `psycopg.Error` and `OSError`. A `KeyError`, `ValueError` or `httpx` error in a 176 step, such as a missing key in `/api/v1/symbols` or `health`, propagates past it. `main` then writes a report whose step reads "not run", and the traceback goes only to the log. Record the failure at the step boundary before re-raising.

Reviewer: haiku-xhigh

### [NOTE] Return value discarded, and an always-empty placeholder constant

`_write` ignores the `SymbolListWriteCounts` that `apply_symbol_list_changes` returns, so the report's counts are the diff's projection rather than what the database did. That is fine while the two agree, but the return contract has no caller. Either use the returned counts in the report and in `check_apply`, or drop the return. Separately, `SYMBOL_TABLES_NOT_MOVED` in `src/manta_trading/constants.py` is an always-empty dict that exists only for a test; it is a placeholder abstraction.

Reviewer: haiku-xhigh

### [NOTE] Lazy import works around a `health` ↔ `health_symbol_list` cycle

`health_symbol_list` imports `HealthCheck` and `ago` from `health` at module level, and `health.gather` imports `gather_symbol_list` inside the function to avoid the cycle. The same pattern already exists for `health_coverage`, so this is consistent with the codebase. Moving `HealthCheck` and `ago` into a small shared module would remove the cycle.

Reviewer: haiku-xhigh

### [PASS] Move locks are transaction-scoped, as `move_history` requires

`try_advisory_lock` takes `pg_try_advisory_xact_lock` (data/locking.py:168), so the four sorted `(symbol, granularity)` locks taken in `_take_locks` are held until `move_history`'s transaction ends, not until each context manager exits.

Reviewer: haiku-xhigh

### [PASS] Rollup rename binds symbols as parameters

`old_symbol` and `new_symbol` go through `USING`, catalog names go through `%I`, the SECURITY DEFINER function pins `search_path`, and EXECUTE is revoked from PUBLIC and granted only to the application role. The only interpolated values are module constants.

Reviewer: haiku-xhigh

### [PASS] Derived `OHLCV_CAGG_VIEWS` matches the removed literal

`GRANULARITY_SOURCE` values minus the two raw tables yield the same seven views, in the same order, as the explicit tuple removed from `health.py`. No duplicates.

Reviewer: haiku-xhigh

### [NOTE] Stale-threshold docstring does not match its value

The docstring says a run older than 36 hours fails "three missed daily firings". Thirty-six hours is about one and a half days. Three missed firings matches 36 hours only if the daily pass fires roughly every 12 hours. Confirm the firing cadence in `DAILY_PASS_FIRING_TIMES_UTC` and correct either the number or the docstring.

Reviewer: haiku

### [NOTE] Error-path narration bypasses the logger the rule names

The top-level handler narrates the traceback with `say(...)` and then re-raises. The project rule for a re-raise calls for `logger.exception` at ERROR level. The handler is at a process boundary and does re-raise, so this is a minor deviation rather than a defect.

Reviewer: haiku

### [NOTE] Variable named as a repair result holds an exit code

`repaired, _ = _mt("repair-coverage", "--family", family)` binds an exit code to a name that reads as a boolean or a result. The following `if repaired != 0` is correct, but the name invites misreading. Rename it to something like `repair_code`.

Reviewer: haiku

### [NOTE] Loose disjunction in an assertion

The final assertion is `assert "1w" in report or "differ" in report`. Either substring passes it, so it does not pin which rollup failed or why. Assert on the specific failing granularity.

Reviewer: haiku

### [NOTE] Date arithmetic with `replace(day=...)` is fragile

`bucket.replace(day=bucket.day + 7)` raises `ValueError` when the bucket starts on day 25 or later of a month. It works for the current fixture dates but will break if the seed dates change. Use `timedelta(days=7)`.

Reviewer: haiku

### [NOTE] Possible leftover import after `run_rebuild` lost its EODHD path

The removed `run_rebuild` body was the only place visible in the diff that constructed `EodhdSymbolListClient`. The import line is unchanged context. If nothing else in the module uses it, ruff F401 will flag it. I could not confirm this without opening the file.

Reviewer: haiku

### Run Digest

- Response length: 11086 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 50
- Tokens — prompt / cached / cache write / completion / reasoning: 8400362 / 7889532 / 510766 / 161363 / not computed
- Duration: 708.3 s
- Cost: $1.46
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
