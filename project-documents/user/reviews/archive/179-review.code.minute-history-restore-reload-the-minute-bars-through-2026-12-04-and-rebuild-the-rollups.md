---
docType: review
layer: project
reviewType: code
slice: minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: d67ccbaba074198dba4986e4e782533700dd896d
reviewedBlob: de5634e8a9055b697a53a6ada66edad376e2d27a
reviewedBlobCurrent: true
injected: []
filesRead:
  - "test/integration/test_cagg_repair_target_next.py"
  - "test/integration/test_migration_062_off_tape.py"
  - "test/integration/test_migration_064_eligible_rollup_swap.py"
  - "test/integration/test_migration_063_eligible_rollups_next.py"
searches:
  - "grep minute_provider in /home/manta/source/repos/manta/trading-data/src"
  - "grep INSERT INTO\\s+(\\{[^}]*\\}|minute_ohlcv)|COPY\\s+minute_ohlcv|write_minute_data_bulk|_insert_minute_bars in /home/manta/source/repos/manta/trading-data"
  - "grep (INSERT INTO|COPY)\\s+minute_ohlcv\\s*\\(?[^)]*\\) in /home/manta/source/repos/manta/trading-data/test"
  - "grep class CaggTarget in /home/manta/source/repos/manta/trading-data/src"
  - "grep _seed\\(|_apply\\(|add_provider_column|_INDEX|\\[:_|migrated_db|ephemeral_db in /home/manta/source/repos/manta/trading-data/test/integration/test_migration_064_eligible_rollup_swap.py"
  - "grep _seed\\(|_apply\\(|add_provider_column|_INDEX|migrated_db|ephemeral_db|through in /home/manta/source/repos/manta/trading-data/test/integration/test_cagg_repair_target_next.py"
  - "grep _seed\\(|_apply\\(|add_provider_column|_INDEX|migrated_db|ephemeral_db|through|\\[: in /home/manta/source/repos/manta/trading-data/test/integration/test_migration_063_eligible_rollups_next.py"
  - "grep pre_swap_db in /home/manta/source/repos/manta/trading-data/test/conftest.py"
  - "grep def pre_swap_minute_migrations in /home/manta/source/repos/manta/trading-data/test/conftest.py"
turns: 14
promptTokens: 901446
cachedTokens: 768735
cacheWriteTokens: 132697
completionTokens: 7938
durationSeconds: 56.5
costUsd: 0.696401
runId: run-20261226-p6-a685a409
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: consistency-rot
    summary: "Same exit-code and comparison values defined in more than one place"
    location: "scripts/cutover_179_minute_restore.py:117"
  - id: F002
    severity: note
    category: architectural-decay
    summary: "Source files well beyond the ~300-line guideline"
    location: "scripts/cutover_179_minute_restore.py"
  - id: F003
    severity: note
    category: error-handling-observability
    summary: "Worker error path re-raises without logging"
    location: "scripts/minute_restore.py#_Loader.work"
  - id: F004
    severity: note
    category: type-contract-debt
    summary: "Type-ignore comments hide a Protocol mismatch under strict pyright"
    location: "scripts/cutover_179_minute_restore.py#main"
  - id: F005
    severity: pass
    category: correctness
    summary: "Provider column rollout is consistent and safe"
    location: "src/manta_trading/market/schema/migrations/minute.py"
  - id: F006
    severity: pass
    category: test-debt
    summary: "Restore load is transactional, verified and resumable"
    location: "scripts/minute_restore.py#load_week"
---

# Review: code — slice 179

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 6 findings | $0.6964 |

## Findings

### [CONCERN] Same exit-code and comparison values defined in more than one place

`_COVERAGE_PENDING = 1` is defined in `scripts/cutover_179_minute_restore.py` (near the `HEALTH_BASELINE` constant) and again in `scripts/cutover_179_checks.py` (next to `_VERIFY_COVERAGE`). Both mean "`rebuild-coverage` exit code: a window is pending". `_ROLLUP_OUT_OF_PARITY = 2` is also a bare copy of a CLI exit code, kept only in the checks module. The rules require a value used in a comparison to be defined once and referenced everywhere. Define the exit codes once, ideally next to the CLI command that returns them, and import them in both scripts. The same applies to the `rebuild-coverage`/`repair-coverage` argument tuples. Otherwise a change to the CLI's contract can silently desynchronize the two scripts.

Reviewer: sonnet-high

### [NOTE] Source files well beyond the ~300-line guideline

`scripts/cutover_179_minute_restore.py` is about 555 lines, `scripts/minute_restore.py` about 410 and `scripts/cutover_179_checks.py` about 394. The restore script mixes the host seams, the timer handling and the step bodies with the CLI wiring. The checks and report modules were already split out, so this is a reasonable shape and the guideline says "where practical". If the script grows further, move the host seams (`_timer_enabled`, `_start_backup` and similar) into their own module.

Reviewer: sonnet-high

### [NOTE] Worker error path re-raises without logging

`except Exception as exc` appends the error, sets `stop` and re-raises, so it is not a swallow and `BLE` accepts it. The rule asks for logging at ERROR via `logger.exception` before a re-raise. The error does reach the caller through `loader.errors[0]` and the cutover note's `FAIL:` line, so nothing is lost. A worker that fails after another worker has already failed is never reported, though, because only the first error is raised. Logging each error as it happens would keep that record.

Reviewer: sonnet-high

### [NOTE] Type-ignore comments hide a Protocol mismatch under strict pyright

`run_steps(ctx, STEPS, steps)  # type: ignore[arg-type]` appears twice in `main`. The ignore is needed because `RestoreContext` and the `Action` type are not accepted by `run_steps`' signature in `cutover_172_eligible_rollups`. Widen `run_steps` to a generic or Protocol parameter there so the new script does not need the suppressions. The repo's strict pyright config applies to scripts too.

Reviewer: sonnet-high

### [PASS] Provider column rollout is consistent and safe

Migration 073 adds the column with a default so TimescaleDB accepts it on compressed chunks, then drops the default. That makes a writer that names no provider fail loudly instead of being recorded as `eodhd`, which satisfies the "no silent fallback" rule. `test_migration_073_minute_provider.py` covers the compressed-chunk case, the NOT NULL behaviour and idempotency. Unit tests (`test_insert_without_a_provider_is_an_error`, `test_write_without_a_provider_is_an_error`) pin the keyword-only `provider` argument on both writers. The `DO NOTHING` conflict path is tested to keep an existing bar's provider.

Reviewer: sonnet-high

### [PASS] Restore load is transactional, verified and resumable

Each week is copied, fingerprinted (count plus an order-independent hash sum) and compressed in one transaction, and a rerun recomputes what is left from bar counts. The tests inject failures at `_copy`, `_require_equal` and `_compress`, a dying backup session, a worker failure, a base-backup wait, and the compression job being paused and resumed on both the success and failure paths. The cutover script releases both timers and writes the report on every exit, including `KeyboardInterrupt`, and its tests cover this.

Reviewer: sonnet-high

### Run Digest

- Response length: 4068 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 14
- Tokens — prompt / cached / cache write / completion / reasoning: 901446 / 768735 / 132697 / 7938 / not computed
- Duration: 56.5 s
- Cost: $0.70
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
