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
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/129
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20270101
dateUpdated: 20270101
reviewedSha: 0984e7fbf1d4ae1d5c084aefe0d4466cebcb861b
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-fea3f3f0/src/manta_trading/data/acquisition/daemon/runner.py"
searches:
  - "grep new_stock=|EODHD_INDEX_EXCHANGE|one_by_one|fetch_indx in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-fea3f3f0/src"
  - "grep eodhd_type\\s+(TEXT|VARCHAR)[^,\\n]* in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-fea3f3f0/src"
  - "grep ^from|^import in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-fea3f3f0/src/manta_trading/api/polygon.py"
  - "grep eodhd_type[^\\n]*(NOT NULL|SET NOT NULL)|NOT NULL[^\\n]*eodhd_type in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-fea3f3f0/src"
  - "grep eodhd_type in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-fea3f3f0/src/manta_trading/market/schema/migrations/minute.py"
  - "list_files src/manta_trading/data/acquisition/index_bars/* in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-fea3f3f0"
  - "grep _DAILY_GRANULARITY|index_pass|IndexStep in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-fea3f3f0/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep timescale_db_url in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-129-fea3f3f0/src/manta_trading/cli/commands/data.py"
turns: 10
promptTokens: 903291
cachedTokens: 765580
cacheWriteTokens: 137699
completionTokens: 6203
durationSeconds: 47.6
costUsd: 0.748229
squadronVersion: 0.26.18
findings:
  - id: F001
    severity: concern
    category: type-contract-debt
    summary: "Index step uses an untyped `**download: Any` and broad catches without lint justification"
    location: "src/manta_trading/data/acquisition/index_bars/index_step.py:155-170"
  - id: F002
    severity: note
    category: correctness
    summary: "`eodhd_type <> INDEX` filters rely on the column being NOT NULL"
    location: "src/manta_trading/data/acquisition/symbols.py:84"
  - id: F003
    severity: note
    category: other
    summary: "Daily pass, failure isolation and cutover script are sound"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:584-588"
---

# Review: code — PR #129

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 4 findings | $0.7482 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | architectural-decay | CONCERN | src/manta_trading/market/schema/index_sources_sql.py:16-35 | Breadth series codes are defined in two places |

## Findings

### [CONCERN] Index step uses an untyped `**download: Any` and broad catches without lint justification

`_IndexStep.cboe` and `_IndexStep.treasury` take `**download: Any`. This hides the real contract, which is `transport` and `policy`, and pyright strict gets nothing from it. Use explicit keyword parameters or a small dataclass. Separately, `_IndexStep.run` (about line 120) and `_IndexStep._store` (about line 250) use `except Exception`. Each logs with `logger.exception` and appends to `failures`, and the step raises `IndexStepError` at the end, so they meet the rule's isolation-boundary exception. Neither carries a comment saying that (the `run` docstring does not name it), and the `BLE` ruff rule will flag them. Add an inline justification or `# noqa: BLE001` with a reason.

Reviewer: sonnet-high

### [NOTE] `eodhd_type <> INDEX` filters rely on the column being NOT NULL

I checked this because `<>` drops NULL rows. Migration 016 sets `eodhd_type` to NOT NULL with a CHECK constraint, so the new filters in `symbols.py`, `daily.py`, `calendar_reconcile.py`, `rebuild.py`, `symbol_list_update.py` and `data.py` do not lose stocks. No action needed.

Reviewer: sonnet-high

### [NOTE] Daily pass, failure isolation and cutover script are sound

I read the wiring of the new "indexes" step. It runs after the daily cycle, whether or not any stock work was left. It runs before the price check, and a failure is recorded in `DailySteps` without stopping the later steps. It is wired only for a full-scope pass, which matches the unit test in `test_daily_cycle_work_gating.py`. The new `IndexDays` protocol and the `_read_group` refactor in `polygon.py` keep the stock behaviour unchanged. `_pull_indexes.index_refusal` is only reached after `data_pull` has checked the database URL at `data.py:2668`. Migration 082 is idempotent and its test covers a second run. `sources.yaml` ships in the package, and a wheel test checks it. Tests accompany every new module. They cover the error paths (broken file, refused session, unpublished session, kill and rerun, undo) and use real saved Cboe and Treasury files as fixtures.

Reviewer: sonnet-high

### Run Digest

- Response length: 2695 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 10
- Tokens — prompt / cached / cache write / completion / reasoning: 903291 / 765580 / 137699 / 6203 / not computed
- Duration: 47.6 s
- Cost: $0.75
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
