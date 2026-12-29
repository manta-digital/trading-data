---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 111
  url: https://github.com/manta-digital/trading-data/pull/111
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/111
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: ceb0d8cd9b1a904c7195e0a5bc981fa46b4daf2e
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-111-962e87f9/src/manta_trading/data/adjustment/price_level.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-111-962e87f9/test/unit/data/adjustment/test_price_level.py"
searches: []
turns: 3
promptTokens: 46054
cachedTokens: 37492
cacheWriteTokens: 8558
completionTokens: 2109
durationSeconds: 17.6
costUsd: 0.059375
squadronVersion: 0.26.11
findings:
  - id: F001
    severity: pass
    category: correctness
    summary: "Missed-split margin widened, with a guard against over-matching"
    location: "src/manta_trading/data/adjustment/price_level.py:158-167"
  - id: F002
    severity: pass
    category: test-debt
    summary: "Regression test covers the production shape"
    location: "test/unit/data/adjustment/test_price_level.py:85-92"
  - id: F003
    severity: note
    category: test-debt
    summary: "No test isolates the new \"better than no split\" guard"
    location: "test/unit/data/adjustment/test_price_level.py:95-100"
---

# Review: code — PR #111

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 3 findings | $0.0594 |

## Findings

### [PASS] Missed-split margin widened, with a guard against over-matching

I read `_misses_a_split` in full. Widening `_STALE_VOLUME` to 0.25 would also accept volume gaps that no split explains. The new `distance.lt(typical.abs())` condition prevents this. It requires the typical log gap to lie closer to the split's log factor than to zero. That is the "explains the gap better than no split" rule from the PR description.

I checked the cases by hand:
- **AVB case:** with a 2:1 split and volumes 15% low, `typical` is about `one - 0.1625`. The distance of 0.1625 is under both 0.25 and `|typical|`, so the split is seen. The old 0.12 margin missed it.
- **Smallest visible split:** with `one` just above 0.3, a typical gap near 0 or 0.1 fails the second condition. A plain 25% volume shortfall with no missed split therefore stays untouched.
- **Final check:** the existing `off.abs() > _VISIBLE_SPLIT / 2` filter still applies afterwards.

The new constant has a docstring that gives the empirical reason for the value. The logic is vectorised, and the loop body stays short. It adds no silent fallbacks, no broad exception handling and no new I/O.

Reviewer: sonnet-high

### [PASS] Regression test covers the production shape

`test_a_missed_split_is_seen_through_an_incomplete_volume` reproduces the AVB shape: stored volume is 0.85 times the traded volume and the split is missed. At 15% low the gap is 0.1625 in log terms. That falls outside the old 0.12 margin and inside the new 0.25, so the test fails before this change and passes after it. It asserts both the corrected rows and the restated volumes.

Reviewer: sonnet-high

### [NOTE] No test isolates the new "better than no split" guard

The new `distance.lt(typical.abs())` condition has no test of its own. For example, a case with a small visible split and volumes about 10% above traded would exercise it. The existing negative test, `test_volume_that_differs_for_other_reasons_is_left_alone`, uses no splits, so it never reaches the loop in `_misses_a_split`. A future change that dropped the guard would pass the current suite. This is optional hardening and doesn't block the change.

Reviewer: sonnet-high

### Run Digest

- Response length: 2468 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 3
- Tokens — prompt / cached / cache write / completion / reasoning: 46054 / 37492 / 8558 / 2109 / not computed
- Duration: 17.6 s
- Cost: $0.06
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
