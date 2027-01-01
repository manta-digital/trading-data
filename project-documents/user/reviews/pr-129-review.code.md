---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 129
  url: https://github.com/manta-digital/trading-data/pull/129
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/129
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20270101
dateUpdated: 20270101
reviewedSha: 5ed087cbb802682332142fd4f5f7986854eb018c
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-35bff545/src/manta_trading/data/acquisition/symbols.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-35bff545/src/manta_trading/data/acquisition/daemon/runner.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-35bff545/src/manta_trading/data/acquisition/daemon/session_work.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-35bff545/src/manta_trading/data/acquisition/index_bars/sources.yaml"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-35bff545/src/manta_trading/cli/commands/data.py"
searches:
  - "grep whole_points in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-35bff545/src"
  - "grep _COMPLETED|EODHD_INDEX_EXCHANGE in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-35bff545/src/manta_trading"
  - "grep \"Type\"|def filter_v1_universe in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-35bff545/src/manta_trading/data/universe"
  - "grep _seed_prod_shape|CREATE DATABASE|environ in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-35bff545/test/load/conftest.py"
  - "grep _pull_indexes|index_refusal|symbols =  in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-35bff545/src/manta_trading/cli/commands/data.py"
turns: 11
promptTokens: 946120
cachedTokens: 801025
cacheWriteTokens: 145083
completionTokens: 6062
durationSeconds: 46.9
costUsd: 0.78171
squadronVersion: 0.26.18
findings:
  - id: F001
    severity: note
    category: error-handling-observability
    summary: "Broad `except Exception` in the index step is justified and logged"
    location: "src/manta_trading/data/acquisition/index_bars/index_step.py#_IndexStep.run"
  - id: F002
    severity: note
    category: test-debt
    summary: "The rest of the change is consistent with the conventions and covered by tests"
    location: "unverified"
---

# Review: code — PR #129

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 3 findings | $0.7817 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | architectural-decay | CONCERN | src/manta_trading/data/acquisition/index_bars/sources.py:44 | `whole_points` is parsed and validated but nothing reads it |

## Findings

### [NOTE] Broad `except Exception` in the index step is justified and logged

`_IndexStep.run` and `_IndexStep._store` catch `Exception` with `# noqa: BLE001`. Each logs through `_logger.exception`, records the failure in `self.failures`, and `run_index_step` re-raises everything as `IndexStepError` at the end. This matches the rule's allowance for isolation boundaries. No change needed.

Reviewer: sonnet-high

### [NOTE] The rest of the change is consistent with the conventions and covered by tests

- The `iter_active_instruments` change (`symbols.py:84-104`) keeps the placeholders in the same order as `params`.
- `completed_sessions` reuses `_COMPLETED` with the right named parameters (`session_work.py:39-89`).
- `data_pull` checks `timescale_db_url` before `index_refusal` runs (`data.py:2667-2689`).
- `fetch_v1_universe` reads `row["Type"]` safely, because `filter_v1_universe` has already filtered on it (`rebuild.py:149`).
- The destructive statements added to test fixtures (`test/load/conftest.py` and `test/integration/minute_restore_support.py`) target databases the fixtures created.
- The new code has unit and integration tests, and a cutover test that exercises kill, rerun and undo.

Reviewer: sonnet-high

### Run Digest

- Response length: 1782 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 11
- Tokens — prompt / cached / cache write / completion / reasoning: 946120 / 801025 / 145083 / 6062 / not computed
- Duration: 46.9 s
- Cost: $0.78
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
