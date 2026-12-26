---
docType: review
layer: project
reviewType: code
slice: minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: PASS
verdictSource: derived
sourceDocument: project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: 49fb993781d7855150170a81d3684f0ec860c4a5
reviewedBlob: de5634e8a9055b697a53a6ada66edad376e2d27a
reviewedBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "scripts/cutover_176_symbol_list.py"
searches:
  - "grep _EXIT_PARITY_FAILURE|_EXIT_COVERAGE_PENDING|_COVERAGE_PENDING|PARITY_FAILED|COVERAGE_PENDING|_ROLLUP_OUT_OF_PARITY in /home/manta/source/repos/manta/trading-data"
  - "grep REBUILD_COVERAGE|checks\\b in /home/manta/source/repos/manta/trading-data/scripts/cutover_179_minute_restore.py"
  - "grep EXIT_PARITY_FAILURE|EXIT_COVERAGE_PENDING|__all__ in /home/manta/source/repos/manta/trading-data/test"
  - "grep ^(from|import) manta_trading|sys\\.path in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep ^(EXIT_|_EXIT_) in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
turns: 7
promptTokens: 108227
cachedTokens: 94320
cacheWriteTokens: 13899
completionTokens: 2278
durationSeconds: 15.4
costUsd: 0.088454
runId: run-20261226-p6-a685a409
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: pass
    category: consistency-rot
    summary: "Exit-code constants now come from one definition"
    location: "src/manta_trading/cli/commands/data.py:3495"
  - id: F002
    severity: pass
    category: consistency-rot
    summary: "The coverage command tuple is shared, not repeated"
    location: "scripts/cutover_179_checks.py:209"
---

# Review: code — slice 179

**Verdict:** PASS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 0, new 2, closed 1

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 2 findings | $0.0885 |

## Earlier findings

Round diff: d67ccbaba074198dba4986e4e782533700dd896d..49fb993781d7855150170a81d3684f0ec860c4a5.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | scripts/cutover_179_minute_restore.py:117 | Same exit-code and comparison values defined in more than one place | closed | judge | — |

## Findings

### [PASS] Exit-code constants now come from one definition

`EXIT_PARITY_FAILURE` (data.py:3495) and `EXIT_COVERAGE_PENDING` (data.py:3864) are public now. Each is used in the `typer.Exit` calls in data.py and imported by `scripts/cutover_176_symbol_list.py:83`, `scripts/cutover_179_checks.py:27` and `scripts/cutover_179_minute_restore.py:94`.

I grepped the repo for the old names (`_EXIT_PARITY_FAILURE`, `_EXIT_COVERAGE_PENDING`, `PARITY_FAILED`, `COVERAGE_PENDING`, `_COVERAGE_PENDING`, `_ROLLUP_OUT_OF_PARITY`). None of them are left in `.py` files. `test/unit/cli/commands/test_data_caggs.py` uses the renamed constant.

The three scripts already import `manta_trading` at module level, so the new import in `cutover_176_symbol_list.py` adds no new environment requirement.

Reviewer: sonnet-high

### [PASS] The coverage command tuple is shared, not repeated

`REBUILD_COVERAGE` is defined once in `cutover_179_checks.py`. `_VERIFY_COVERAGE` builds on it, and `step_coverage` in `cutover_179_minute_restore.py:428` unpacks it. Both callers therefore use the same command.

The tuple name has no leading underscore because it is used across modules, so the naming is consistent. The line in `cutover_179_checks.py:27` is within the 88-character limit.

Reviewer: sonnet-high

### Run Digest

- Response length: 1568 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 108227 / 94320 / 13899 / 2278 / not computed
- Duration: 15.4 s
- Cost: $0.09
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
