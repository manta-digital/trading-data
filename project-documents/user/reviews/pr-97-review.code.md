---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 97
  url: https://github.com/manta-digital/trading-data/pull/97
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/97
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: f8cf0bc1bf14aab11823df8b19b582ba24ad539b
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-97-1a31bd92/src/manta_trading/market/maintenance/coverage_rebuild.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-97-1a31bd92/test/integration/coverage_fixtures.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-97-1a31bd92/test/integration/test_coverage_rebuild_sweep.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-97-1a31bd92/test/integration/test_coverage_repair.py"
searches:
  - "grep refresh_continuous_aggregate in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-97-1a31bd92"
  - "grep _refresh_windows|refresh_continuous_aggregate|force in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-97-1a31bd92/src/manta_trading/market/maintenance"
  - "grep def _pending_windows|^from|^import|_FAMILIES = in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-97-1a31bd92/test/integration/test_coverage_repair.py"
  - "grep refresh_continuous_aggregate|force => true in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-97-1a31bd92/test"
turns: 11
promptTokens: 146338
cachedTokens: 114582
cacheWriteTokens: 31746
completionTokens: 3702
durationSeconds: 24.7
costUsd: 0.175959
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: pass
    category: correctness
    summary: "Forced refresh is applied at the single shared call site"
    location: "src/manta_trading/market/maintenance/coverage_rebuild.py:453-457"
  - id: F002
    severity: pass
    category: test-debt
    summary: "Regression test covers the reported failure for both families"
    location: "test/integration/test_coverage_repair.py:108-123"
  - id: F003
    severity: pass
    category: consistency-rot
    summary: "Fixture flakiness fix and helper extraction"
    location: "test/integration/coverage_fixtures.py:121-175"
  - id: F004
    severity: note
    category: test-debt
    summary: "Unforced refreshes remain in some tests"
    location: "test/integration/test_coverage_rebuild_sweep.py:263"
---

# Review: code — PR #97

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 4 findings | $0.1760 |

## Findings

### [PASS] Forced refresh is applied at the single shared call site

`_refresh_windows` is the only place in `coverage_rebuild.py` that calls `refresh_continuous_aggregate`. Both `rebuild_coverage` (line 572) and `repair_coverage` (line 665) go through it. Adding `force => true` there therefore fixes both commands, and a grep of the maintenance package found no other unforced call in this path. `cagg_repair.py:362-363` already uses the same `force => true` form, so the change is consistent with existing practice. The `--force` flag keeps its meaning of selecting windows that already hold rows (line 438). The updated docstrings at lines 430-432 and in the module header say so.

Reviewer: sonnet-high

### [PASS] Regression test covers the reported failure for both families

`test_repair_fills_rows_timescaledb_has_no_change_record_of` is parametrized over `_FAMILIES`. It calls the new `empty_coverage` helper, which drops chunks without creating invalidation entries. It then asserts that `repair_coverage` brings parity back (`after.ok`). This tests behavior, not implementation. The `assert windows` guard fails loudly if the emptying didn't make the cagg look short, so the test can't pass vacuously. The `refreshed_db` fixture pauses the coverage jobs first, so job timing can't make the test flaky.

Reviewer: sonnet-high

### [PASS] Fixture flakiness fix and helper extraction

`_refresh` now forces its refresh, which removes the race where a policy job uses up the change records between insert and emptying. Splitting `empty_coverage` out of `seed_coverage_history` removes duplication, since the new test reuses it. Its docstring and the `#95` comments explain why force is needed. The two sweep-test refreshes at `test_coverage_rebuild_sweep.py:146` and `:232` also pass `force => true`. They build a deliberately partial state, so this makes them deterministic.

Reviewer: sonnet-high

### [NOTE] Unforced refreshes remain in some tests

This test refreshes the NEXT-target parent with a plain `refresh_continuous_aggregate(parent, NULL, NULL)`. `test/integration/test_coverage_content_edge.py:112` has a similar unforced call. Both follow fresh inserts, so invalidation entries should exist, and I found no evidence they are affected. If #96 or later flakiness points at them, forcing them is the same one-line change. No action needed now.

Reviewer: sonnet-high

### Run Digest

- Response length: 2671 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 146338 / 114582 / 31746 / 3702 / not computed
- Duration: 24.7 s
- Cost: $0.18
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
