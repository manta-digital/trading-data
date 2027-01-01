---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 132
  url: https://github.com/manta-digital/trading-data/pull/132
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/132
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20270101
dateUpdated: 20270101
reviewedSha: 77caaccd61119a7069bc64acbabe02e9e7b939a4
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-132-6459cb72/scripts/cutover_195_hole_rule.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-132-6459cb72/scripts/check_195_daily_holes.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-132-6459cb72/test/unit/test_195_hole_rule.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-132-6459cb72/src/manta_trading/data/acquisition/daemon/daily_bars.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-132-6459cb72/test/integration/test_195_daily_holes.py"
searches:
  - "grep LONGEST_PAUSE|LONGEST_EDGE|find_missing_days|def former_holder_end in ."
turns: 7
promptTokens: 113415
cachedTokens: 97365
cacheWriteTokens: 16042
completionTokens: 4735
durationSeconds: 37.9
costUsd: 0.121738
squadronVersion: 0.26.18
findings:
  - id: F001
    severity: note
    category: correctness
    summary: "The edge-run limit counts trade days past `end`, not only the sessions that could be holes"
    location: "scripts/cutover_195_hole_rule.py:71-81"
  - id: F002
    severity: note
    category: consistency-rot
    summary: "`LONGEST_EDGE + 1` is repeated without saying what the `+ 1` is"
    location: "scripts/cutover_195_hole_rule.py:79-80"
  - id: F003
    severity: pass
    category: test-debt
    summary: "Former-holder handling and test updates are consistent"
    location: "scripts/check_195_daily_holes.py:183-189"
---

# Review: code — PR #132

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 3 findings | $0.1217 |

## Findings

### [NOTE] The edge-run limit counts trade days past `end`, not only the sessions that could be holes

`find_missing_days` builds `with_trades` from every day with volume. It does this before applying the `end` and `is_session` filters. `_unbroken` then measures the runs before the first bar and after the last bar on that unfiltered list.

- **Effect on delisted stocks:** a stock's own missing days between its last bar and its delisted date can be marked "no". This happens when a later holder of the ticker trades for more than ten sessions after `end`. Those days are counted in the run even though they are cut off by `end`.
- **Docstring drift:** `find_missing_days` promises "no more than LONGEST_EDGE sessions". The code counts trade days.

The error is on the conservative side: some of a stock's own days are reported as "no". Before this change the ten-session limit did not exist, and the 90-day pause rule already had the same property. It is acceptable for a one-off report, but the docstring should say "days with trades". Alternatively, filter `with_trades` by `end` and `is_session` before measuring the run.

Reviewer: sonnet-high

### [NOTE] `LONGEST_EDGE + 1` is repeated without saying what the `+ 1` is

The `+ 1` is there because `_run` includes the anchor day (`first` or `last`) as its first element. The code is correct: the unit test `test_a_long_run_at_either_end_may_be_an_earlier_company` checks both the 10-session and 11-session boundaries. A short comment or a local `limit = LONGEST_EDGE + 1` would keep the two uses from drifting apart. The two-line docstring on `_unbroken` is also hard to read.

Reviewer: sonnet-high

### [PASS] Former-holder handling and test updates are consistent

- **Former holder:** `former_holder_end` returns the holder's last day. In `find_holes`, days after it that fall before the first stored bar are no longer reported as the same company's (`begun` is false). Days inside stored history are judged as before. With no stored bars, `find_missing_days` already returns False, so `bars is not None` is redundant but harmless.
- **Unit tests:** the pause test now uses ten leading sessions. With eleven it would trip the new edge limit, so the test still checks the 90-day/91-day boundary on its own terms. The new parametrized test covers the 10/11-session boundary on both sides.
- **Integration test:** it checks that days before the first bar are "no" and that a gap inside stored history is still "yes" when a former holder exists.
- **Constants:** `LONGEST_EDGE` is defined once and exported in `__all__`. The Python and ruff conventions I checked show no violations: there is no blanket except, and the types are annotated.

Reviewer: sonnet-high

### Run Digest

- Response length: 3004 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 7
- Tokens — prompt / cached / cache write / completion / reasoning: 113415 / 97365 / 16042 / 4735 / not computed
- Duration: 37.9 s
- Cost: $0.12
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
