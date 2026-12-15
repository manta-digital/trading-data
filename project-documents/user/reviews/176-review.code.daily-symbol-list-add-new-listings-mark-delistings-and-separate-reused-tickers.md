---
docType: review
layer: project
reviewType: code
slice: daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261215
dateUpdated: 20261215
reviewedSha: c153ec2f758d7f05a6899a2da5107ccab6cad3cf
reviewedBlob: e0feba0192f614c5fdfc53eb9b95ac47994ceb4f
reviewedBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/manta_trading/data/locking.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/data/universe/symbol_list_daily.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/cli/commands/_pass_run.py"
  - "scripts/provision_roles.sql"
  - "src/manta_trading/data/acquisition/daemon/pass_run_recorder.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/data/acquisition/outcomes.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "scripts/cutover_common.py"
  - "src/manta_trading/data/universe/eodhd_symbol_list_client.py"
searches:
  - "grep upsert_eodhd_universe|update_names|load_existing_by_symbol|refresh_names|universe\\.names|only-names|only_names|skip-finnhub|skip_finnhub|orphans_deleted|cutover_0244|non_us_dropped|_count_and_sample_orphans|_delete_orphans in /home/manta/source/repos/manta/trading-data"
  - "grep instruments rebuild|instruments_rebuild in /home/manta/source/repos/manta/trading-data"
  - "grep QUOTA_BUCKET_VAR in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep pass_run_pool|config_obj\\b|def is_explicit_scope|pass_run_recorder = |pass_run_recorder\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def from_pool|def open\\(|def close\\(|def latest_ended|def __init__ in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition"
  - "grep def classify_outcome|def _last_completed_session|status_code|json\\(\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep def classify_outcome in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def classify_outcome in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/outcomes.py"
  - "grep UNUSABLE_BAR_ERRORS|def parse_ohlc_prices in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/bar_prices.py"
  - "grep 402|PAYMENT_REQUIRED|def eodhd_get|raise_for_status in /home/manta/source/repos/manta/trading-data/src/manta_trading/api/eodhd_sync.py"
  - "grep ^GRANULARITY_SOURCE|^MINUTE_COVERAGE_VIEW|^DAILY_COVERAGE_VIEW|^COVERAGE_BUCKET_INTERVAL|^from datetime import|^MINUTE_OHLCV_TABLE|^DAILY_OHLCV_TABLE|^OHLCV_CAGG_VIEWS in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep instruments rebuild|only-names|skip-finnhub|--skip-finnhub in /home/manta/source/repos/manta/trading-data"
  - "grep instruments|universe rebuild|symbol list|symbol-list in /home/manta/source/repos/manta/trading-data/README.md"
  - "list_files scripts/cutover_*.py in /home/manta/source/repos/manta/trading-data"
  - "grep ^def (run_steps|_connect|_installed_commit|_mt)\\b|^class (Context|Step|StepFailed)\\b|^(def|class)  in /home/manta/source/repos/manta/trading-data/scripts/cutover_172_eligible_rollups.py"
  - "grep ^def (fire_unit|install|migrate|out|preflight|restart_serve_if_active|run|say|start_log|verify_same_database|wait_for_serve)\\(|^(ENV_FILE|NOTES_DIR|SERVE_URL)\\b in /home/manta/source/repos/manta/trading-data/scripts/cutover_common.py"
  - "grep class EodhdSymbolListClient|def __init__|async def fetch_(active_us|delisted_us|indx)|class EodhdAccessError|class EodhdSchemaError in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/eodhd_symbol_list_client.py"
  - "list_files test/**/eodhd_symbol_lists_*.json in /home/manta/source/repos/manta/trading-data"
  - "grep async def fetch_v1_universe|def build_upsert_rows in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/rebuild.py"
  - "grep except \\(MoveLockUnavailableError|line = _describe|fetch_v1_universe\\(source\\)|def _make_moves|asyncio.run\\(|class SymbolListSource|def _execute in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/symbol_list_update.py"
  - "grep raise ValueError|raise RuntimeError|def _instrument_of|def _move_instrument|def move_history in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/move_history.py"
  - "grep except \\(|except psycopg|_logger.exception|def refresh_pending_buckets|_COMPARISON_CALL_TIMEOUT_SECONDS = in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/symbol_list.py"
  - "grep except \\(|except psycopg|except Exception|_COMPARISON_CALL_TIMEOUT_SECONDS =|UNUSABLE|Skipping unusable|EodhdCallFailedError\\(|def _fetch_closes|def find_moves in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/reused_tickers.py"
  - "grep start_log\\(|report = NOTES_DIR|started\\[:10\\]|def _update_symbol_list|except Exception|continuing in /home/manta/source/repos/manta/trading-data/scripts/cutover_176_symbol_list.py"
  - "grep def _update_symbol_list|except Exception|continuing in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep def _update_delisted_date_if_needed|def _last_stored_daily_bar|elif bars:|if dates:|bulk_parsed|elif outcome == LastAttemptOutcome.EMPTY in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep APP_ROLE|GRANT .* TO \\{|GRANT .*TO %I|CREATE ROLE in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep GRANT|REVOKE in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "list_files test/load/**/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep load test|tests/load|test/load|load-test|load tier in /home/manta/source/repos/manta/trading-data/project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md"
  - "grep NFR|nfr|[Ll]oad|budget|latency|throughput in /home/manta/source/repos/manta/trading-data/project-documents/user/slices/176-slice.daily-symbol-list-add-new-listings-mark-delistings-and-separate-reused-tickers.md"
  - "grep raise_for_status|HTTPStatusError|async def request_with_retry|redact in /home/manta/source/repos/manta/trading-data/src/manta_trading/api/http_retry.py"
  - "grep ^def ago\\b|^def _pass_kind_check_sql|^class CycleGranularity|^def redact_token|^_DAILY_GRANULARITY|^_DAILY_GRANULARITY = in /home/manta/source/repos/manta/trading-data/src"
  - "grep report.message = f|detail=report.detail|lines.insert\\(0, self.message\\)|symbol-list update ended in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
turns: 56
promptTokens: 8785158
cachedTokens: 8307628
cacheWriteTokens: 477460
completionTokens: 142318
durationSeconds: 632.5
costUsd: 1.398577
runId: run-20261215-p6-bc8a4791
squadronVersion: 0.25.14
findings:
  - id: F001
    severity: fail
    category: security-hygiene
    summary: "EODHD token is persisted to pass_runs, logs and cutover notes on a provider error"
    location: "src/manta_trading/data/universe/symbol_list_update.py:173"
  - id: F002
    severity: concern
    category: correctness
    summary: "A present but unusable comparison bar is read as \"EODHD serves no bar\""
    location: "src/manta_trading/data/universe/reused_tickers.py:204-206"
  - id: F003
    severity: concern
    category: correctness
    summary: "After a 402 (allowance spent), the reused-ticker check keeps calling EODHD for each remaining candidate"
    location: "src/manta_trading/data/universe/reused_tickers.py:292"
  - id: F004
    severity: concern
    category: error-handling-observability
    summary: "Cutover narration and report are named by date only, so a same-day re-run overwrites the failure it was run to diagnose"
    location: "scripts/cutover_176_symbol_list.py:327"
  - id: F005
    severity: concern
    category: error-handling-observability
    summary: "`caggs refresh --pending` swallows `psycopg.Error` with no justification comment"
    location: "src/manta_trading/cli/commands/symbol_list.py:176"
  - id: F006
    severity: concern
    category: correctness
    summary: "Split clears the current holder's `first_listing_date`, which is valid enrichment data"
    location: "src/manta_trading/data/universe/move_history.py#_move_instrument"
  - id: F007
    severity: note
    category: correctness
    summary: "Errors from `move_history` and `_describe` escape the per-ticker handler and fail the whole run"
    location: "src/manta_trading/data/universe/move_history.py:283"
  - id: F008
    severity: note
    category: type-contract-debt
    summary: "A type-check suppression hides a Protocol mismatch"
    location: "src/manta_trading/data/universe/symbol_list_update.py:167"
  - id: F009
    severity: note
    category: error-handling-observability
    summary: "Runner swallows every exception from the symbol-list update and continues"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:570"
  - id: F010
    severity: note
    category: error-handling-observability
    summary: "The bulk EOD parse guard relies on a blanket catch that predates this slice"
    location: "src/manta_trading/data/acquisition/daemon/daily.py:653"
  - id: F011
    severity: note
    category: documentation-drift
    summary: "Documentation still describes the removed EODHD universe rebuild"
    location: "README.md:115"
  - id: F012
    severity: note
    category: architectural-decay
    summary: "Duplicated constants and cross-script coupling"
    location: "scripts/cutover_176_symbol_list.py"
  - id: F013
    severity: note
    category: other
    summary: "Checked and correct; no defect found"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:506"
  - id: F014
    severity: note
    category: documentation-drift
    summary: "Stray reference to another fixture in a test comment"
    location: "test/unit/universe/test_reused_tickers.py#test_ticker_still_serving_the_stored_bar_is_not_moved"
  - id: F015
    severity: note
    category: test-debt
    summary: "Duplicate `NEWONE` row in the fixture"
    location: "test/integration/data/test_symbol_list_outcomes.py#test_a_quarter_of_active_rows_missing_refuses_the_whole_run"
  - id: F016
    severity: note
    category: architectural-decay
    summary: "Unused test helper"
    location: "test/integration/symbol_list_support.py#connect"
  - id: F017
    severity: note
    category: error-handling-observability
    summary: "Possible `None` printed for stdout"
    location: "scripts/cutover_176_symbol_list.py#_update"
---

# Review: code — slice 176

**Verdict:** FAIL
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $1.0698 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.3282 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 6 findings | $0.0006 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | src/manta_trading/data/universe/symbol_list_update.py | No load test for the network and concurrency path this slice adds |

## Findings

### [FAIL] EODHD token is persisted to pass_runs, logs and cutover notes on a provider error

When the list fetch raises an httpx error, `_execute` stores `f"{type(exc).__name__}: {exc}"` as `report.message`. `request_with_retry` raises `httpx.HTTPStatusError` after retries on retryable statuses (`src/manta_trading/api/http_retry.py:90`). httpx's message includes the request URL, and the token travels in that URL's query string (`eodhd_symbol_list_client.py:88`). The message then flows through `SymbolListReport.detail` (`symbol_list_report.py:74`) into `pass_runs.detail` (`symbol_list_update.py:151`), into the WARNING log in `symbol_list_daily.py:79`, and into the cutover's parsed failure text and notes. The traceback logged at line 171 carries the same message.

The project already has `redact_token` (`api/eodhd_sync.py:40`, used in `reused_tickers.py`). Record only the exception type and HTTP status, or pass the message through `redact_token`, at both the message and the logger call. I did not execute this path. The chain comes from reading the code and from httpx's documented `HTTPStatusError` message format.

Reviewer: haiku-xhigh

### [CONCERN] A present but unusable comparison bar is read as "EODHD serves no bar"

`_fetch_closes` drops a bar with a null or non-positive close and logs a warning, so the bar is indistinguishable from a missing one. In `_qualifying_twins`, `served.get(day)` then returns `None` for the ticker's own bar. `is_previous_holder` treats `None` as "the ticker no longer serves the stored bar", so a null-close bar on the matched day, with the twin matching our stored close exactly, moves the live company's history to `_old`. The same skip can also shorten the twin's last bar `L` and change the cutoff. The docstring defines `None` as "no bar for that date". A bar that exists but cannot be judged should make the ticker pending, not count as absent.

Reviewer: haiku-xhigh

### [CONCERN] After a 402 (allowance spent), the reused-ticker check keeps calling EODHD for each remaining candidate

`_fetch_closes` turns any status other than 200 or 404 into `EodhdCallFailedError` (`reused_tickers.py:197`). `find_moves` records that as a per-ticker "HTTP 402" pending and continues. `eodhd_get` does not special-case 402 (checked `eodhd_sync.py`). The daily path treats 402 as account-wide: `classify_outcome` raises `ProviderQuotaExhausted` (`data/acquisition/outcomes.py:98`), and the message says the allowance resets at 00:00 UTC. Here an exhausted account costs one wasted call per remaining candidate and reports a per-ticker fault. Handle 402 like `QuotaWaitAborted`: mark the rest pending and return.

Reviewer: haiku-xhigh

### [CONCERN] Cutover narration and report are named by date only, so a same-day re-run overwrites the failure it was run to diagnose

`started[:10]` names both the log (line 327) and the report (line 344). `start_log` and `write_text` both overwrite (`cutover_common.py:81`). The docstring says re-running from the start is safe, so a re-run after a failure is the expected path, and it replaces the first run's narration and FAIL report. The deleted `cutover_0244_symbol_names.py` used a full UTC timestamp (`%Y%m%dT%H%M%SZ`). Use the same for both names.

Reviewer: haiku-xhigh

### [CONCERN] `caggs refresh --pending` swallows `psycopg.Error` with no justification comment

The handler logs with `logger.exception`, records the bucket as failed, and continues. That is a deliberate choice, since one bucket's failure should not stop the others, and the CLI exits 1. The general rule for exception handling (b) requires an inline comment stating why swallowing is correct, and none is present. The sibling handlers in `reused_tickers.py` and `symbol_list_update.py` each carry one.

Reviewer: haiku-xhigh

### [CONCERN] Split clears the current holder's `first_listing_date`, which is valid enrichment data

In the split branch, `_move_instrument` runs `UPDATE instruments SET first_listing_date = NULL ... WHERE instrument_id = %(id)s` on the current holder's row (the symbol that keeps `X`). That row describes the current company, so its listing date is not invalidated by the move. The adjacent comment justifies only the `first_data_date` change ("X's remaining history starts where the current holder's does"). Nothing in the diff explains why `first_listing_date` must be cleared. Finnhub enrichment selects rows with `first_listing_date IS NULL`, so this write may also cause a re-enrichment pass. Either remove the NULL assignment or add a comment that states the reason.

Reviewer: haiku

### [NOTE] Errors from `move_history` and `_describe` escape the per-ticker handler and fail the whole run

`_make_moves` catches only `MoveLockUnavailableError` and `psycopg.Error` (`symbol_list_update.py:239`). `move_history` raises `ValueError` for a missing or duplicate instruments row, a missing calendar zone, and a twin that is not in the delisted list (`move_history.py:165`, `181`, `283`). `_describe` (`symbol_list_update.py:235`) runs outside the `try`. Any of these aborts the run as FAILED with no list write, which contradicts the docstring: "a move that cannot be made leaves its ticker pending and the others still move." Most of these are guards that `find_moves`' inputs should make unreachable, so the impact is limited. Either catch them alongside the lock error or correct the docstring.

Reviewer: haiku-xhigh

### [NOTE] A type-check suppression hides a Protocol mismatch

`SymbolListSource` (line 74) is the interface the update depends on, but `fetch_v1_universe` is annotated with the concrete `EodhdSymbolListClient` (`rebuild.py:133`), which forces `# type: ignore[arg-type]`. Annotate `fetch_v1_universe` with the protocol and drop the suppression. This is a "program to interfaces" issue, not a pyright error.

Reviewer: haiku-xhigh

### [NOTE] Runner swallows every exception from the symbol-list update and continues

`_update_symbol_list` catches `Exception`, logs with `logger.exception`, and does not re-raise. That matches the runner's existing handling of the daily cycle (`runner.py:842`), and the docstring gives the reason. The rule asks for a re-raise or a narrow exception with an inline justification, so put the reason in a comment at the `except`.

Reviewer: haiku-xhigh

### [NOTE] The bulk EOD parse guard relies on a blanket catch that predates this slice

The `try` around `response.json()` catches `Exception`, logs a warning, and sets `all_bars = []`. The new `bulk_parsed` flag (line 652) now decides whether an empty bulk answer may end a delisted row, so this catch guards a data write. Narrow it to `ValueError` (which covers `json.JSONDecodeError`) and log with `logger.exception`, or keep it and say why in a comment.

Reviewer: haiku-xhigh

### [NOTE] Documentation still describes the removed EODHD universe rebuild

The README environment table says `MT_EODHD_API_KEY` is for "equity acquisition + universe rebuild". The `EodhdSymbolListClient` docstring (`eodhd_symbol_list_client.py:32`) says "for the universe rebuild". The rebuild no longer exists. `.env_sample` was updated in this diff; these two were not.

Reviewer: haiku-xhigh

### [NOTE] Duplicated constants and cross-script coupling

`_COMPARISON_CALL_TIMEOUT_SECONDS = 30.0` is defined in both `cli/commands/symbol_list.py:74` and `data/universe/symbol_list_daily.py`. `SYMBOL_MOVED_TABLES` (`constants.py:1692-1693`) repeats the literals `"daily_ohlcv"` and `"minute_ohlcv"`, which `DAILY_OHLCV_TABLE` and `MINUTE_OHLCV_TABLE` already define. The 176 cutover also imports private helpers (`_mt`, `_connect`, `_installed_commit`) from `cutover_172_eligible_rollups.py`, so a change to the 172 script breaks 176.

Reviewer: haiku-xhigh

### [NOTE] Checked and correct; no defect found

Verified against the source, not the diff text:
- `try_advisory_lock` takes `pg_try_advisory_xact_lock` and never unlocks, so `move_history`'s locks hold for the whole move (`data/locking.py:168`).
- `Runner.start()` sets `QUOTA_BUCKET_VAR` once for the whole loop (`runner.py:506`), so the daily-pass comparison calls have a bucket.
- `classify_outcome` maps unparseable 200 bodies to TRANSIENT_FAILURE (`outcomes.py:115-118`), so the new EMPTY branch in `_do_daily_symbol` (`daily.py:871`) sees only real empty answers.
- The daemon's pool outlives the runner and closes after `start()` (`cli/commands/data.py:1624-1631`).
- `provision_roles.sql:257` grants INSERT, UPDATE and DELETE on `rollup_refresh_pending`.
- `symbol_list_hook`'s argument names and types match the daemon's locals.

Reviewer: haiku-xhigh

### [NOTE] Stray reference to another fixture in a test comment

The comment `# INHD: the ticker still serves it` appears in a test about `ANT`. The symbol `INHD` belongs to a different fixture. The comment should name `ANT`.

Reviewer: haiku

### [NOTE] Duplicate `NEWONE` row in the fixture

`FakeSource([listed("NEWONE")])` already holds `NEWONE`, and the line `source.active = source.active[:-4] + [listed("NEWONE")]` appends a second copy. The assertion about "4 of 12" still holds, but the fixture does not describe what the test intends. Build the list without the extra copy.

Reviewer: haiku

### [NOTE] Unused test helper

`connect(db)` is a generator with no `@contextmanager` decorator and no caller in the diff. If nothing else uses it, delete it. I could not confirm this without searching the repo.

Reviewer: haiku

### [NOTE] Possible `None` printed for stdout

`_update` calls `print(result.stdout, end="")`. If `stdout` is `None`, Python prints the literal `None`. The same function already uses `(result.stdout or "")` for the return value, so the two uses are inconsistent. Use `print(result.stdout or "", end="")`.

Reviewer: haiku

### Run Digest

- Response length: 10463 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 56
- Tokens — prompt / cached / cache write / completion / reasoning: 8785158 / 8307628 / 477460 / 142318 / not computed
- Duration: 632.5 s
- Cost: $1.40
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
