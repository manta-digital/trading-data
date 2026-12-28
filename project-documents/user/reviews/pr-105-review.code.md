---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 105
  url: https://github.com/manta-digital/trading-data/pull/105
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/105
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: 7f048e5d9d7f2813311e6ba65168a48ab04b08b0
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-105-558ed30f/src/manta_trading/market/schema/migrations/minute.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-105-558ed30f/scripts/cutover_common.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-105-558ed30f/scripts/upgrade_production.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-105-558ed30f/test/script_loader.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-105-558ed30f/pyproject.toml"
searches:
  - "grep def (preflight|install|migrate|restart_serve_if_active|wait_for_serve|start_log|log_text|run|say)\\b|^NOTES_DIR|^class CutoverError in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-105-558ed30f/scripts"
  - "grep def (hold_timers|release_timers) in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-105-558ed30f/scripts"
  - "grep DAILY_MONTHLY_REFRESH_START_OFFSET|_interval_seconds_sql in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-105-558ed30f/src/manta_trading/market/schema/migrations/minute.py"
  - "grep 074|test_chain_ends_at in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-105-558ed30f/test"
  - "grep sys\\.path\\.insert in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-105-558ed30f/test"
  - "grep E402|per-file-ignores|select|extend-select in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-105-558ed30f/pyproject.toml"
  - "grep Persistent|rerun|re-run in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-105-558ed30f/scripts/cutover_common.py"
  - "grep def test_chain_ends_at_074 in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-105-558ed30f/test/unit/test_schema_migrations.py"
  - "grep def interval_seconds_sql in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-105-558ed30f/src/manta_trading/market/schema/eligible_rollups_sql.py"
turns: 17
promptTokens: 312885
cachedTokens: 261719
cacheWriteTokens: 51152
completionTokens: 8793
durationSeconds: 61.2
costUsd: 0.319586
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Cutover rerun does not release the timers it left stopped"
    location: "scripts/cutover_103_quarterly_window.py:90-111"
  - id: F002
    severity: concern
    category: consistency-rot
    summary: "New unit test breaks ruff E402 and has no noqa"
    location: "test/unit/test_cutover_103.py:11-14"
  - id: F003
    severity: concern
    category: consistency-rot
    summary: "Import out of alphabetical order in minute.py"
    location: "src/manta_trading/market/schema/migrations/minute.py:21-23"
  - id: F004
    severity: note
    category: consistency-rot
    summary: "075 uses alter_job where 054 uses remove/add"
    location: "src/manta_trading/market/schema/migrations/minute.py:3040-3060"
  - id: F005
    severity: pass
    category: test-debt
    summary: "Window arithmetic and the unit test"
    location: "test/unit/test_schema_migrations.py:1421-1455"
---

# Review: code — PR #105

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 6 findings | $0.3196 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | documentation-drift | CONCERN | test/unit/test_schema_migrations.py:1334-1352 | Chain-tip test name and docstring not updated for 075 |

## Findings

### [CONCERN] Cutover rerun does not release the timers it left stopped

The module docstring (lines 15-16) says a failed migrate skips the release and "a rerun after the fix releases them". The code does not do that. After a failed migrate, `release` is `False`, so the `finally` block skips `release_timers(held)`. The timers stay stopped.

On the rerun, `hold_timers` in `scripts/upgrade_production.py:92-98` only appends a timer to `held` if `unit_active(timer)` is true. The timers are already stopped, so it prints "was not active — leaving it as found" and `held` stays empty. Step 7 then calls `release_timers([])`, which does nothing, and the script reports PASS. All five acquisition timers stay stopped in production, and the script reports success.

The fix is to persist the held list, for example in a state file next to the log. It could also derive the list from the known `ACQUISITION_UNITS` on a rerun. Otherwise the docstring should say the operator must start the timers by hand. `scripts/upgrade_production.py:28-29` has the same "skipped if step 4 stopped" pattern. Check whether the same flaw exists there.

Reviewer: sonnet-high

### [CONCERN] New unit test breaks ruff E402 and has no noqa

The file calls `sys.path.insert(...)` at module level and then imports `cutover_103_quarterly_window` and `cutover_common` below it. `pyproject.toml:70` selects `E`, and I found no per-file ignore, so `ruff check` reports E402 on both imports. The import block is probably also unsorted (`I`).

The scripts themselves mark this with `# noqa: E402`, for example `scripts/upgrade_production.py:45`. The repo also has `test/script_loader.py` (`load_script`), which other script tests use (`test/unit/scripts/test_cutover_304_checks.py`). Use `load_script("cutover_103_quarterly_window")` and put the test under `test/unit/scripts/` like the others. `CutoverError` would then need the same loader. This is the same sys.path hack in `test/unit/scripts/` that the repo already routes through the loader.

Reviewer: sonnet-high

### [CONCERN] Import out of alphabetical order in minute.py

`DAILY_QUARTERLY_REFRESH_START_OFFSET` sits between `DAILY_MONTHLY_REFRESH_START_OFFSET` and `DAILY_OHLCV_CHUNK_INTERVAL`. Sorted order puts it after `DAILY_OHLCV_TABLE`. Ruff's `I001` will flag this, and the pre-commit and CI lint will fail. `ruff check --fix` corrects it.

Reviewer: sonnet-high

### [NOTE] 075 uses alter_job where 054 uses remove/add

The sibling monthly fix (054, around line 2724) removes and re-adds the policy. 075 edits the job config in place with `alter_job` and `jsonb_set`. The integration test (`test/integration/test_migration_075_quarterly_window.py`) shows the same `job_id` is kept and `start_offset` reads back as 365 days, so the approach works. The stored value is the text `8760:00:00`, because `interval::text` renders seconds as hours. It still parses and compares equal. The test does not check that the job then runs successfully, only that the config reads back. This is acceptable. The two approaches to the same job are worth aligning if either is touched again.

Reviewer: sonnet-high

### [PASS] Window arithmetic and the unit test

I checked the "old value fails" claim by hand. 2026-12-27 minus 270 days is 2026-04-01 05:44. That is after the Q2 bucket start (Apr 1 00:00), so no whole quarter fits and the policy fails. The test also asserts that the constant leaves no failing day from 2026 to 2029. The constant has one definition, and both 035 (line 2112) and 075 render it. A parametrized test checks both migrations render the same constant and that no `270 days` literal remains.

Reviewer: sonnet-high

### Run Digest

- Response length: 4192 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 17
- Tokens — prompt / cached / cache write / completion / reasoning: 312885 / 261719 / 51152 / 8793 / not computed
- Duration: 61.2 s
- Cost: $0.32
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
