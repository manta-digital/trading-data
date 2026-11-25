---
docType: review
layer: project
reviewType: code
slice: coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history
targetKind: slice
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/175-slice.coverage-cagg-parity-detect-and-repair-stranded-minute-and-daily-coverage-history.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261125
dateUpdated: 20261125
reviewedSha: 1f0ec4686c6ddf603f072510217fd62ee59da7f2
reviewedBlob: 01afb72d202e42902634095fb3473a2c949d039e
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/manta_trading/market/maintenance/coverage_jobs.py"
  - "src/manta_trading/market/maintenance/coverage_rebuild.py"
  - "src/manta_trading/cli/output.py"
  - "scripts/cutover_172_eligible_rollups.py"
  - "scripts/cutover_common.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/api_server/routes/symbols.py"
  - "src/manta_trading/market/maintenance/cagg_parity.py"
  - "scripts/cutover_172_build.py"
  - "src/manta_trading/data/locking.py"
  - "src/manta_trading/cli/commands/health.py"
  - "src/manta_trading/cli/commands/health_coverage.py"
  - "src/manta_trading/cli/commands/data.py"
searches:
  - "grep coverage_repair_lock|paused_coverage_jobs|repair_coverage|compute_coverage_parity|coverage_job_state|verify_coverage in /home/manta/source/repos/manta/trading-data"
  - "grep def (json_list|_mt|run_steps|start_log|verify_migrate_target|verify_same_database|out|say)\\b|class (Step|Context|StepFailed)\\b|ENV_FILE|NOTES_DIR|SERVE_URL in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep available|\"start\"|start: in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def resolve_cagg_jobs|^PROC_REFRESH|^PROC_COLUMNSTORE|class CaggJob in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/cagg_repair.py"
  - "grep available\\b.*\\{|\"available\"|available\\[|class .*Available|/symbols/\\{|def get_symbol in /home/manta/source/repos/manta/trading-data/src"
  - "grep COVERAGE_VIEW|coverage_rebuild|minute_coverage|daily_coverage|bars in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep (minute|daily)_coverage in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep def minute_coverage_sql|def daily_coverage_sql|AS bars|count\\(\\*\\)|COUNT\\(\\*\\)|minute_count|WHERE in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep daily_coverage|DAILY_COVERAGE_VIEW in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep (COUNT\\(\\*\\)|count\\(\\*\\)) AS bars|AS bars,|SUM\\(bars\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep def _read_statement_timeout|def _restore_probe_timeout|def gather|^from|^import in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep verify_coverage|_print_coverage_verification|head_within_one_bucket|head_lag in /home/manta/source/repos/manta/trading-data"
  - "grep ^ in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
  - "grep ^ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance"
  - "grep _EXIT_COVERAGE_|_EXIT_PARITY_FAILURE|_EXIT_ in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep \"in_parity\"|in_parity=|\"rows\"|\"parity\"|\"start\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep pg_advisory_(try_)?lock\\(|advisory_lock|_ADVISORY|LOCK_KEY\\s*=|_LOCK_KEY\\b.*=\\s*\\d in /home/manta/source/repos/manta/trading-data/src"
  - "grep \"--detail\"|detail: bool|class WindowParity|DONE = |PENDING =  in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep bool_flag|statement_timeout|pg_cancel_backend|_mt\\(|def _cancel in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/cagg_parity.py"
  - "grep lock_held|REPAIR_IN_PROGRESS|from manta_trading.cli.commands.health_coverage import in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
  - "grep def caggs_repair_coverage|def caggs_rebuild_coverage|def _get_maintenance_url|exit_code: int = 1 in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep _PARITY_FAILURE|EXIT_MEANINGS|code == 5|if code != 0|type: ignore\\[arg-type\\]|^CHECKOUT_ENV|read_text\\(\\) in /home/manta/source/repos/manta/trading-data/scripts/cutover_175_coverage_parity.py"
  - "list_files test/load/**/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep data health|data\\\" \\\"health|\\\"health\\\" in /home/manta/source/repos/manta/trading-data"
  - "grep OnCalendar|OnUnitActiveSec|Persistent in /home/manta/source/repos/manta/trading-data/deploy/systemd"
  - "grep def _emit_window in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep ^from manta_trading|^import|HealthCheck in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health_coverage.py"
  - "grep from cutover_172_eligible_rollups import|^\\)|    run_steps,|    _mt,|    _connect, in /home/manta/source/repos/manta/trading-data/scripts/cutover_175_coverage_parity.py"
  - "grep REPAIR_IN_PROGRESS|lock_held=True|exit_code == 4|CoverageResumeError|coverage parity|check_coverage_parity|coverage_job_state in /home/manta/source/repos/manta/trading-data/test"
turns: 48
promptTokens: 4370242
cachedTokens: 4033251
cacheWriteTokens: 336943
completionTokens: 136105
durationSeconds: 592.9
costUsd: 0.698405
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Health passes both parity rows while any family's repair holds the lock"
    location: "src/manta_trading/cli/commands/health_coverage.py:68"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "A failed resume read-back escapes as exit 5 with no mention of paused jobs"
    location: "src/manta_trading/market/maintenance/coverage_jobs.py:121"
  - id: F003
    severity: concern
    category: correctness
    summary: "`rebuild-coverage` exits 0 even when its own post-rebuild parity has PENDING windows"
    location: "src/manta_trading/cli/commands/data.py:4109"
  - id: F004
    severity: concern
    category: type-contract-debt
    summary: "New nested progress callback has no type annotations"
    location: "src/manta_trading/cli/commands/data.py:4188"
  - id: F005
    severity: concern
    category: correctness
    summary: "JSON payloads with datetime values are passed to `print_result` without `default=str`"
    location: "src/manta_trading/cli/commands/coverage_report.py#parity_payload"
  - id: F006
    severity: note
    category: correctness
    summary: "A coverage view with no policy jobs reads as healthy"
    location: "src/manta_trading/market/maintenance/coverage_jobs.py#coverage_job_state"
  - id: F007
    severity: note
    category: correctness
    summary: "A negative shortfall is reported as \"short of … by -N bars\""
    location: "src/manta_trading/cli/commands/health_coverage.py:72"
  - id: F008
    severity: note
    category: type-contract-debt
    summary: "The script reuses 172's private helpers and suppresses a type mismatch"
    location: "scripts/cutover_175_coverage_parity.py:285"
  - id: F009
    severity: note
    category: performance-resource
    summary: "The hourly health run now carries an unsampled daily-history scan"
    location: "src/manta_trading/cli/commands/health_coverage.py#check_coverage_parity"
  - id: F010
    severity: pass
    category: correctness
    summary: "Parity totals match the coverage caggs' definitions"
    location: "src/manta_trading/market/maintenance/coverage_parity.py#compute_coverage_parity"
  - id: F011
    severity: pass
    category: correctness
    summary: "The JSON parity payload serializes its datetime fields"
    location: "src/manta_trading/cli/commands/coverage_report.py#parity_payload"
  - id: F012
    severity: note
    category: test-debt
    summary: "Test comment says jobs were left paused, but the patched pause is a no-op"
    location: "test/integration/test_coverage_jobs.py#test_resume_failure_keeps_the_body_error"
---

# Review: code — slice 175

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $0.6599 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0385 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/cli/commands/health.py:191 | Circular import hidden behind a function-level import |
| haiku-xhigh | architectural-decay | CONCERN | scripts/cutover_175_coverage_parity.py:76 | The cutover script duplicates the coverage exit table and scatters its values |
| haiku-xhigh | architectural-decay | CONCERN | src/manta_trading/cli/commands/data.py:4128 | `repair-coverage` adds a 116-line command to a 4,243-line module |
| haiku-xhigh | test-debt | CONCERN | src/manta_trading/cli/commands/health_coverage.py\#check_coverage_parity | The load tier and the new lock and health paths have no coverage |

## Findings

### [CONCERN] Health passes both parity rows while any family's repair holds the lock

`judge_coverage` returns PASS ("repair in progress") whenever `job_state.lock_held` is true. The lock is one key, `COVERAGE_REPAIR_LOCK_KEY` (coverage_jobs.py:44), taken by `coverage_repair_lock(conn)` with no family argument (coverage_jobs.py:75). `_JOB_STATE_SQL` checks only that key (coverage_jobs.py:171-181). So a `repair-coverage --family daily` or a `rebuild-coverage` on either family makes the `coverage parity minute` row pass, even when minute has PENDING windows or paused jobs. The docstring's justification ("a repair is fixing the windows") covers only the family being repaired.

The masked interval is usually short, since the design measures about 0.5 s per sweep window. The verdict is still wrong by construction, and this row is the hourly alarm for issue #18. Scope the lock check to the row's own family, and add a test with the lock held by the other family while this family is PENDING. No current test covers that case.

Reviewer: haiku-xhigh

### [CONCERN] A failed resume read-back escapes as exit 5 with no mention of paused jobs

`_resume_all` wraps each `alter_job(... scheduled => true)` in `except psycopg.Error` and collects the failures (lines 110-117). The read-back SELECT that confirms the state (lines 121-126) is not wrapped. A psycopg error there escapes the `finally` in `paused_coverage_jobs` (lines 159-165) and replaces the body's exception. The CLI then maps every `_psycopg.Error` to exit 5, "coverage repair could not run" (data.py:4232-4235). That message does not say the jobs may still be paused.

data.py defines exit 4 as "a job could not be resumed or confirmed", and the `_resume_all` docstring promises a read-back. An unconfirmed resume should raise `CoverageResumeError` and name the jobs as unconfirmed. The only exit-4 test (test_coverage_cli.py:179) covers the unscheduled-after-resume case, not a failed read-back.

Reviewer: haiku-xhigh

### [CONCERN] `rebuild-coverage` exits 0 even when its own post-rebuild parity has PENDING windows

After a non-dry-run rebuild, the command computes `compute_coverage_parity` and prints it (4109-4110). It then returns without gating on `parity.ok`, so the exit code is 0 whenever the sweep itself succeeded. `_window_is_materialized` treats any window holding a row as done, so a partially materialized window is skipped and can stay PENDING. An operator or script sees exit 0 as "fixed" while the output lists PENDING windows.

The slice-172 cutover script works around this by running `--verify` separately, which is correct. But the help and exit table don't say the post-rebuild table is informational. Either gate on `parity.ok` with `_EXIT_COVERAGE_PENDING`, or document that the rebuild exit does not reflect parity.

Reviewer: haiku-xhigh

### [CONCERN] New nested progress callback has no type annotations

`def _emit_window(progress, window) -> None:` in `caggs_repair_coverage` has unannotated parameters. The project requires type hints on all function signatures and runs strict pyright on `src`. The function is also a near-copy of the rebuild command's `_emit_window` at data.py:4030, which has the same gap but predates this slice. Annotate it as `progress: RebuildProgress, window: SubWindow`, and share one printer between the two commands.

Reviewer: haiku-xhigh

### [CONCERN] JSON payloads with datetime values are passed to `print_result` without `default=str`

`parity_payload` puts datetime objects into the dict: `judged_start`, `boundary`, and each window's `start` and `end`. The callers pass that dict straight to `print_result(payload, json_mode=True)`. In `caggs_rebuild_coverage`, `payload` is also passed directly, with `payload["verification"] = parity_payload(parity)`.

The code this replaces serialized with `json.dumps(payload, indent=2, default=str)`. That fallback is gone from the diff. If `print_result` does not apply `default=str` itself, `--json` output raises `TypeError` on the first datetime. That would break `mt data caggs rebuild-coverage --verify --json` and the `--json` path of `repair-coverage`. Confirm how `print_result` serializes dicts, or restore an explicit `default=str`, or convert the datetimes to ISO strings in `parity_payload`.

Reviewer: haiku

### [NOTE] A coverage view with no policy jobs reads as healthy

`coverage_job_state` LEFT JOINs the jobs and returns `unscheduled=[]` when none exist (coverage_jobs.py:207-219). A dropped refresh policy therefore passes the job check. The parity check still runs, and the existing freshness row catches a stale head, so the impact is limited.

Reviewer: haiku-xhigh

### [NOTE] A negative shortfall is reported as "short of … by -N bars"

`CoverageWindow.status` is PENDING whenever coverage differs from source, including when coverage exceeds source. test_coverage_parity.py has `(12, 10, -2, PENDING)` for that case. The health detail then reads "is short of … by -2 bars". Reword it as "differs from … by 2 bars", or handle the two directions separately.

Reviewer: haiku-xhigh

### [NOTE] The script reuses 172's private helpers and suppresses a type mismatch

The script imports `_connect` and `_mt` (both private) from `cutover_172_eligible_rollups` (lines 53-60). It passes `CoverageContext` actions to 172's `run_steps`, which is typed for 172's `Context`. The `# type: ignore[arg-type]` at line 285 hides the mismatch. Scripts are outside pyright's `include`, so the risk is low, but a change to 172's helpers now silently changes this script. Making `run_steps` generic over a `Context` TypeVar would remove the ignore.

Reviewer: haiku-xhigh

### [NOTE] The hourly health run now carries an unsampled daily-history scan

The `mt-health` timer runs `mt data health` hourly (deploy/systemd/mt-health.timer:8). `compute_coverage_parity` for daily scans all of `daily_ohlcv` on every run. The `COVERAGE_PARITY_STATEMENT_TIMEOUT` comment records about 26 s on prod. The design accepted this (D2), and the 90 s timeout fails the row rather than passing it. I'm noting it so the cost stays visible if the timer frequency changes.

Reviewer: haiku-xhigh

### [PASS] Parity totals match the coverage caggs' definitions

The daily coverage cagg is `COUNT(*) AS bars` over raw `daily_ohlcv` (migrations/minute.py:2304, 2522). The minute one is `SUM(minute_count) AS bars` over the 4h parent (eligible_rollups_sql.py:79; minute.py:2289). Neither has a filter. The source side in `_SOURCE_TOTAL` uses the same quantities over the same relations, so equality is the right invariant. `coverage_boundary` rounds up to the bucket grid, as its test expects.

Reviewer: haiku-xhigh

### [PASS] The JSON parity payload serializes its datetime fields

`print_result` serializes with `default=str` (src/manta_trading/cli/output.py:22), so the datetime fields in `parity_payload` do not raise. The cutover script's `_table` reads `window['start'][:10]`, which works on that output. The script's `step_api` check of `available.1d.start` against "1990-01-02" is also correct: `AvailableRange.start` is a `date`, which serializes as `YYYY-MM-DD` (api_server/models/responses.py:137-141).

Reviewer: haiku-xhigh

### [NOTE] Test comment says jobs were left paused, but the patched pause is a no-op

The `broken` replacement for `_set_scheduled` raises only when `scheduled` is true. The pause call passes `scheduled=False`, so it does nothing and the jobs are never paused. The final restore block's comment ("the jobs this test left paused") is therefore wrong. The test still passes, but it does not exercise a real paused-then-failed-resume state. Either pause through the real function before patching, or correct the comment and drop the restore block.

Reviewer: haiku

### Run Digest

- Response length: 8884 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 48
- Tokens — prompt / cached / cache write / completion / reasoning: 4370242 / 4033251 / 336943 / 136105 / not computed
- Duration: 592.9 s
- Cost: $0.70
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Response (Phase 6, 2026-11-25)

Six fixed, six left as they are.

### Fixed

**F001 (one lock masks both health lines).** The repair lock is now one key per
family: `COVERAGE_REPAIR_LOCK_KEYS` maps `minute_coverage` to 175_000_001 and
`daily_coverage` to 175_000_002. `coverage_repair_lock` and `coverage_job_state`
take the view name, so a daily repair no longer makes the minute line pass as
"repair in progress". A rebuild and a repair of the same family still exclude
each other. New tests: the two families lock independently, a daily lock is
not reported on the minute view, and an unknown view raises `ValueError`.
Architecture 140, runbook 310 and the CHANGELOG are updated.

**F002 (failed resume read-back escapes as exit 5).** The read-back is wrapped.
A failure there marks every job "unconfirmed" and raises
`CoverageResumeError`, which is exit 4. New test injects a read-back failure.

**F003 (rebuild exits 0 with PENDING windows).** `rebuild-coverage` now exits 1
when its own post-sweep parity table has a PENDING window, in both text and
JSON mode. New CLI test: a stranded window that already holds rows is skipped
by a plain rebuild, and the command exits 1. The help text, runbook 310 and the
CHANGELOG say so.

**F004 (unannotated progress callback).** Both `_emit_window` callbacks are
annotated `(RebuildProgress, SubWindow)`. They print different lines (the
rebuild one tracks skipped against refreshed), so they stay separate. Also
fixed while here: an old mypy error in `caggs_rebuild_coverage`, where the
name `parity` had two types. The `--verify` branch now uses `verified`.

**F007 (negative shortfall).** Health says "exceeds the source by N bars" when
coverage is above source, and "is short of" otherwise. A unit test covers it.

**F012 (wrong test comment).** The restore block that claimed to undo a pause
that never happened is gone. A comment now says the patched pause is a no-op.

### Not changed

**F005 (datetime JSON).** Not a bug: `print_result` serializes with
`default=str` (`cli/output.py:22`), as F011 confirms.

**F006 (view with no jobs passes the job check).** A note. A dropped refresh
policy still shows up in the freshness line and in parity.

**F008 (the script reuses 172's private helpers).** Scripts are outside type
checking, and the cutover is a one-off.

**F009 (hourly daily scan).** Accepted in the design (no sampling, D2).
Recorded so it stays visible.

**Not gating (circular import, script exit table, data.py size, load
coverage).** All four predate this slice or were already accepted in the
design.
