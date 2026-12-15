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
reviewedSha: 522bfab0b2972fae53ff7174d93d71f9ace563cf
reviewedBlob: fe067a265289b3ebb9f67c8b56e9b10c892ef40b
reviewedBlobCurrent: true
revision_number: 2
injected: []
filesRead:
  - "src/manta_trading/data/universe/reused_tickers.py"
  - "src/manta_trading/api/eodhd_sync.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "scripts/cutover_172_eligible_rollups.py"
  - "src/manta_trading/data/universe/symbol_list_update.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "scripts/cutover_176_symbol_list.py"
searches:
  - "grep upsert_eodhd_universe|update_names\\b|refresh_names|only-names|only_names|skip-finnhub|skip_finnhub|load_existing_by_symbol|_count_and_sample_orphans|cutover_0244|names\\.py in /home/manta/source/repos/manta/trading-data"
  - "list_files test/fixtures/eodhd_symbol_lists_20261214.json in /home/manta/source/repos/manta/trading-data"
  - "list_files **/eodhd_symbol_lists_20261214.json in /home/manta/source/repos/manta/trading-data"
  - "grep QUOTA_BUCKET_VAR in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep def eodhd_get|def redact_token|class QuotaBucketMisconfiguredError|raise_for_status|api_token|QuotaBucketMisconfiguredError\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/api/eodhd_sync.py"
  - "grep _logger\\.exception|except Exception|except: in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe"
  - "grep ^GRANULARITY_SOURCE|^MINUTE_OHLCV_TABLE|^DAILY_OHLCV_TABLE|^MINUTE_COVERAGE_VIEW|^DAILY_COVERAGE_VIEW|^COVERAGE_BUCKET_INTERVAL|^OHLCV_CAGG_VIEWS in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep GRANULARITY_SOURCE in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep class Context|class Step\\b|class StepFailed|def run_steps|def _connect|def _installed_commit|def _mt\\b|commit: str|ref: str|self\\.commit|def note|def title|outcome|seen in /home/manta/source/repos/manta/trading-data/scripts/cutover_172_eligible_rollups.py"
  - "grep ^def (fire_unit|verify_same_database|wait_for_serve|start_log|restart_serve_if_active|install|migrate|preflight|out|run|say|unit_active)\\b|^(SERVE_URL|ENV_FILE|NOTES_DIR)\\b|^def (hold_timers|release_timers)\\b in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep \\bSettings\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep data_gaps|rollup_refresh_pending|instruments|pass_runs|GRANT|DELETE in /home/manta/source/repos/manta/trading-data/scripts/provision_roles.sql"
  - "grep provisioned_roles|session-scoped|Session-scoped|read-only apart|read-only in /home/manta/source/repos/manta/trading-data/test/integration"
  - "grep (?i)(UNIQUE[^;]*symbol|symbol[^;]*UNIQUE|instruments_symbol|CREATE UNIQUE INDEX[^;]*instruments) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep pythonpath|testpaths in /home/manta/source/repos/manta/trading-data/pyproject.toml"
  - "grep def try_advisory_lock|_DAEMON_LOCK_ASSERTIONS|def advisory_lock in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/locking.py"
  - "grep sys\\.path|pythonpath in /home/manta/source/repos/manta/trading-data/test"
  - "grep (?is)(ON\\s+instruments\\s*\\(\\s*symbol\\s*\\)|UNIQUE\\s*\\(\\s*symbol\\s*\\)[^;]{0,40}instruments|instruments[^;]{0,200}UNIQUE\\s*\\(\\s*symbol) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep ^def (pass_run_recorder|make_pass_run_recorder)\\b|^@contextmanager|pass_run_pool in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
  - "grep class QuotaBucket\\b|def consume in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/quota.py"
  - "grep _COMPARISON_CALL_TIMEOUT_SECONDS\\s*=|def _update_symbol_list|except Exception:|runner: the symbol-list update raised|def from_pool|^from manta_trading\\.market\\.schema\\.migrations|^from \\.|^from manta_trading\\.market\\.schema\\.migrations\\.minute in /home/manta/source/repos/manta/trading-data/src"
  - "grep def _(find_moves|_mark_pending)|tickers\\[index:\\]|_stored_closes\\(conn, ticker\\) if row is not None in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/reused_tickers.py"
  - "grep subprocess|uuid|Iterator|PROVISION_SQL|urlparse|urlunparse|Path\\(|provisioned_roles|app_conn in /home/manta/source/repos/manta/trading-data/test/integration/data/test_role_privileges.py"
  - "grep class _StubBucket in /home/manta/source/repos/manta/trading-data/test"
  - "grep cutover_0244|instruments rebuild|--only-names|skip-finnhub|upsert_eodhd_universe|refresh_names in /home/manta/source/repos/manta/trading-data"
  - "grep cutover_0244|instruments rebuild|--only-names|skip-finnhub in /home/manta/source/repos/manta/trading-data/.claude"
  - "grep type: ignore|class EodhdSymbolListClient|def __init__|existing = \\{row\\[\"symbol\"\\]|asyncio\\.run\\(fetch_v1_universe in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def __init__|^class EodhdSymbolListClient in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/eodhd_symbol_list_client.py"
  - "grep update_names|load_existing_by_symbol|_count_and_sample_orphans|_delete_orphans|orphans_deleted|non_us_dropped|would_process|_refresh_instrument_names|from manta_trading\\.data\\.universe\\.names|universe import names in /home/manta/source/repos/manta/trading-data"
  - "grep def _apply_wrote_changes|def step_dry_run|apply_started_before = |expected one instruments row|def test_quota_error_leaves_every_undecided_ticker_pending|def test_deadline_passed_leaves_the_remaining_tickers_pending|def test_the_timers_are_released_when_a_step_raises|def test_pending_with_an_empty_t\u2026 in /home/manta/source/repos/manta/trading-data"
turns: 45
promptTokens: 6960876
cachedTokens: 6475493
cacheWriteTokens: 485329
completionTokens: 110114
durationSeconds: 496.1
costUsd: 1.235685
runId: run-20261215-p6-bc8a4791
squadronVersion: 0.25.14
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Tickers that were never checked are reported as pending when quota or the budget runs out"
    location: "src/manta_trading/data/universe/reused_tickers.py:300"
  - id: F002
    severity: concern
    category: correctness
    summary: "The cutover's re-run path misses moves from a FAILED apply"
    location: "scripts/cutover_176_symbol_list.py#_apply_wrote_changes"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "The runner's blanket catch around the symbol-list update is not a documented process boundary"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:566"
  - id: F004
    severity: concern
    category: correctness
    summary: "Health-check refusal line for delisted tickers has a wrong-variable reference"
    location: "src/manta_trading/data/universe/symbol_list_report.py#_refused_text"
  - id: F005
    severity: note
    category: security-hygiene
    summary: "The token is logged unredacted on the reused-ticker path (latent)"
    location: "src/manta_trading/data/universe/reused_tickers.py:307"
  - id: F006
    severity: note
    category: type-contract-debt
    summary: "`instruments.symbol` is not unique, but the diff assumes it is"
    location: "src/manta_trading/data/universe/symbol_list_diff.py:69"
  - id: F007
    severity: note
    category: type-contract-debt
    summary: "A `# type: ignore` hides a Protocol-versus-concrete mismatch"
    location: "src/manta_trading/data/universe/symbol_list_update.py:168"
  - id: F008
    severity: note
    category: documentation-drift
    summary: "The bulk-path comment overstates what an absent symbol means"
    location: "src/manta_trading/data/acquisition/daemon/daily.py:707"
  - id: F009
    severity: note
    category: architectural-decay
    summary: "Duplicated constant and test helper, and two files over the length guideline"
    location: "src/manta_trading/cli/commands/symbol_list.py:74"
  - id: F010
    severity: pass
    category: correctness
    summary: "The daily update's comparison calls are throttled"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:506"
  - id: F011
    severity: pass
    category: correctness
    summary: "The derived `OHLCV_CAGG_VIEWS` matches the removed tuple"
    location: "src/manta_trading/constants.py:1681"
  - id: F012
    severity: note
    category: consistency-rot
    summary: "Health detail for refused tickers is built by string-splitting a report"
    location: "src/manta_trading/cli/commands/health_symbol_list.py#check_symbol_list"
---

# Review: code — slice 176

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.9882 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.2470 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 4 findings | $0.0005 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/manta_trading/data/acquisition/daemon/runner.py:827 | The symbol-list update blocks the single-threaded runner loop for up to its 20-minute budget |
| haiku-xhigh | test-debt | CONCERN | test/integration/conftest.py:96 | Data tests commit writes to the session-scoped database the fixture says is read-only |

## Findings

### [CONCERN] Tickers that were never checked are reported as pending when quota or the budget runs out

`find_moves` builds `tickers = sorted(new_twins)`, which covers every base ticker with a new `_old` twin, most of them not held. The loop skips tickers with no `instruments` row or no stored daily closes (lines 284–287) without any EODHD call. The quota and budget handlers then call `_mark_pending(result, tickers[index:], …)` (lines 300 and 305), which marks every later ticker pending, including the skipped ones.

Effects: `outcome_for` makes the run INCOMPLETE, the `symbol list` health check fails with "newest run INCOMPLETE; pending: …" naming tickers that were never checked, and the cutover dry run stops with "N ticker(s) are pending". The existing tests `test_quota_error_leaves_every_undecided_ticker_pending` and `test_deadline_passed_leaves_the_remaining_tickers_pending` (`test/unit/universe/test_reused_tickers.py:299`, `:321`) use only tickers with rows, so they miss this.

Fix: build the list of tickers that will actually be checked before the loop, or filter `tickers[index:]` by the same row/stored test. Add a test with an unheld twin after the quota-exhausted ticker.

Reviewer: haiku-xhigh

### [CONCERN] The cutover's re-run path misses moves from a FAILED apply

The cutover docstring says re-running from the start is safe because the dry-run checks relax once an earlier apply wrote changes. `_apply_wrote_changes` (line 118) detects that only from `symbols` runs ending COMPLETE or INCOMPLETE.

But `run_symbol_list_update` closes an apply run as FAILED whenever `_execute` raises (`src/manta_trading/data/universe/symbol_list_update.py:137-146`). By then `_make_moves` has already committed earlier moves, one `move_history` transaction each. The exception can come from `_write` (the last step), from `_describe` (line ~245, called outside any try in `_make_moves`), or from anything else unexpected.

The re-run then sees `apply_started_before=False`, runs the strict dry-run check at `step_dry_run` (line 178), and fails with "ANT -> ANT_old is not among the separated tickers". The ticker has already moved, so there is no candidate left.

Fix: treat a FAILED apply that reached `_make_moves` as "may have written", for example by recording the committed move count in the run detail. Add a test where `_write` raises after a move, then re-run the cutover checks.

Reviewer: haiku-xhigh

### [CONCERN] The runner's blanket catch around the symbol-list update is not a documented process boundary

`_update_symbol_list` catches `Exception`, logs it with `logger.exception` (line 571), and does not re-raise. The exception rule allows that only for a specific exception with an inline justification, or for a documented top-level handler at a process boundary. This handler is neither. It sits inside the loop and catches every type.

If the intent is that the daemon loop is the process boundary, say so in the comment and narrow the catch where you can. As written, the comment describes intent ("the daily cycle goes on") rather than a boundary.

Reviewer: haiku-xhigh

### [CONCERN] Health-check refusal line for delisted tickers has a wrong-variable reference

`_refused_text` renders the `DELISTED_WITH_LATER_BARS` refusal as `f"{item.ticker}  delisted here, bars after {item.candidates[0]}'s last bar"`. The `RefusedTicker` for that reason carries its twin in `candidates` (set from `verdict.candidates` in `reused_tickers._record`), so the text names the twin correctly, but the `last_bar` field that the same dataclass carries (`RefusedTicker.last_bar`) is never shown, and the message claims "bars after X's last bar" while the `last_bar` value is what the rule compared against. The wording and the stored field disagree about which value is the cutoff. Verify against `reused_tickers.classify_ticker`, which sets `last_bar` to the candidate's last bar, before treating this as a defect; as written the report omits the date the operator needs.

Reviewer: haiku

### [NOTE] The token is logged unredacted on the reused-ticker path (latent)

`run_symbol_list_update` redacts the exception text it logs and records, because an httpx error "can carry the request URL, and with it the api_token". `find_moves` catches the same class (`httpx.HTTPError`) and logs it with `_logger.exception` (lines 310–312), which prints the message unredacted.

I could not produce a message that carries the URL on this path. `eodhd_get` does not call `raise_for_status`, and transport errors do not include the URL. So this is latent, not a current leak. Matching the other site means logging the message with `redact_token(str(exc))` rather than the traceback.

Reviewer: haiku-xhigh

### [NOTE] `instruments.symbol` is not unique, but the diff assumes it is

`diff_symbol_list` keys `existing` by symbol. The schema makes only `canonical_id` unique. `symbol` has a plain index (`market/schema/migrations/minute.py:1159-1160`). If two rows share a symbol, the dict keeps one, so the other is never marked delisted or refreshed, yet `delist_guard_refusal` still counts it. `move_history._instrument_of` raises on the same condition (`move_history.py:166`), so the codebase disagrees with itself.

Either add a unique index on `symbol` (after checking production for duplicates) or make the diff raise on duplicates as `_instrument_of` does.

Reviewer: haiku-xhigh

### [NOTE] A `# type: ignore` hides a Protocol-versus-concrete mismatch

`asyncio.run(fetch_v1_universe(source))  # type: ignore[arg-type]` passes a `SymbolListSource` Protocol into a function typed to the concrete `EodhdSymbolListClient`. The suppression hides the mismatch that "program to interfaces" is meant to remove. `fetch_v1_universe` calls only the three fetch methods, so type its parameter as the Protocol and drop the ignore.

Reviewer: haiku-xhigh

### [NOTE] The bulk-path comment overstates what an absent symbol means

The new branch says "EODHD answered with nothing for this symbol (D5)". The call is `/eod-bulk-last-day/US` (line ~624), so an absent symbol means no bar on the last day, not an empty answer for its history. The `delisted_date IS NULL` guard then makes that one absent day set the date permanently, from the last stored bar. Reword the comment and confirm stored bars are complete before a delisted row reaches this branch.

Reviewer: haiku-xhigh

### [NOTE] Duplicated constant and test helper, and two files over the length guideline

`_COMPARISON_CALL_TIMEOUT_SECONDS = 30.0` is defined here and again in `src/manta_trading/data/universe/symbol_list_daily.py:33`. Both wrap the same client, `httpx.Client` and `run_symbol_list_update` sequence. Define the value once in `constants.py`.

`_StubBucket` is duplicated in `test/unit/universe/test_reused_tickers.py:287` and `test/integration/data/test_symbol_list_outcomes.py:112`.

`reused_tickers.py` (352 lines) and `move_history.py` (340 lines) are over the ~300-line guideline.

Reviewer: haiku-xhigh

### [PASS] The daily update's comparison calls are throttled

`Runner.start` sets `QUOTA_BUCKET_VAR` before `_loop()`, so `run_for_daily_pass` (which does not set one) gets a bucket through `eodhd_get`. I checked this against the code.

Reviewer: haiku-xhigh

### [PASS] The derived `OHLCV_CAGG_VIEWS` matches the removed tuple

`GRANULARITY_SOURCE` minus its two raw tables yields the same seven views in the same order as the explicit tuple removed from `health.py`.

Reviewer: haiku-xhigh

### [NOTE] Health detail for refused tickers is built by string-splitting a report

`check_symbol_list` reads refused and pending tickers back from `pass_runs.detail` via `parse_detail`, which takes `words[0]` of every trailing line. A refused line whose ticker is followed by a message containing no spaces, or a message line that is blank, is handled leniently, but any future detail line whose first token is not a ticker would be misread as a refused ticker. This is a coupling between producer and consumer through free text; informational only.

Reviewer: haiku

### Run Digest

- Response length: 8953 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 45
- Tokens — prompt / cached / cache write / completion / reasoning: 6960876 / 6475493 / 485329 / 110114 / not computed
- Duration: 496.1 s
- Cost: $1.24
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
