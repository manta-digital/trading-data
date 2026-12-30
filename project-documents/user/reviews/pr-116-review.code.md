---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 116
  url: https://github.com/manta-digital/trading-data/pull/116
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/116
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: d0dc5c6fc2f9dfa4c67697f8cddeb1b93b4bab5c
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5/src/manta_trading/data/historical_minute/trade_bars.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5/src/manta_trading/data/acquisition/alpaca_minutes/identity.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5/src/manta_trading/cli/commands/health_minute_loads.py"
searches:
  - "list_files scripts/cutover*.py in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5"
  - "grep ^def (install|migrate|preflight|restart_serve_if_active|wait_for_serve|log_text|run|say|start_log)\\b|^NOTES_DIR|^class CutoverError in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5/scripts/cutover_common.py"
  - "grep def (hold_timers|release_timers) in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5/scripts"
  - "grep extended_open|extended_close in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5/src/manta_trading/data/quality/minute_volume.py"
  - "grep TradeBarBuilder\\( in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5"
  - "grep minute_session_loads in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5/src"
  - "grep minute session loads in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5/src"
  - "grep OFF_TAPE_SHARE_(FLOOR|CEILING)|HISTORY_FIRST|2023-06-20|2023, 6, 20 in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5"
  - "grep minute session loads|MINUTE_LOADS_CHECK in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5/scripts"
  - "grep def (judge_health|_health_output) in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5/scripts"
  - "grep extended_open|OFF_EXCHANGE|is_off_exchange|exchange ==|\\\"D\\\" in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5/src/manta_trading/data"
  - "grep \"OK\"|'OK'|\\bFAIL\\b in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5/src/manta_trading/cli/commands/health.py"
  - "grep mt data health|re\\.search|health in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-116-7aa065f5/scripts/cutover_109_daily_prices.py"
turns: 17
promptTokens: 360140
cachedTokens: 301259
cacheWriteTokens: 58867
completionTokens: 7941
durationSeconds: 58.0
costUsd: 0.346776
squadronVersion: 0.26.14
findings:
  - id: F001
    severity: concern
    category: consistency-rot
    summary: "Cutover script repeats the health-check name instead of importing it"
    location: "scripts/cutover_114_off_exchange_prices.py:50"
  - id: F002
    severity: note
    category: test-debt
    summary: "Cutover `verify()` can only fail on a missing line"
    location: "scripts/cutover_114_off_exchange_prices.py:53-63"
  - id: F003
    severity: note
    category: other
    summary: "Equal-share replacement applies to every history session, not only reloads"
    location: "src/manta_trading/data/acquisition/alpaca_minutes/identity.py:106"
  - id: F004
    severity: pass
    category: correctness
    summary: "Off-exchange price band logic is correct and tested"
    location: "src/manta_trading/data/historical_minute/trade_bars.py:129-146"
  - id: F005
    severity: pass
    category: test-debt
    summary: "Migration 078 and its tests match the existing pattern"
    location: "src/manta_trading/market/schema/migrations/minute.py:3121-3133"
---

# Review: code — PR #116

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 5 findings | $0.3468 |

## Findings

### [CONCERN] Cutover script repeats the health-check name instead of importing it

`CHECK = "minute session loads"` repeats a value that `src/manta_trading/cli/commands/health_minute_loads.py:28` already defines as `MINUTE_LOADS_CHECK`. `scripts/cutover_180_alpaca_minutes.py:92` imports that constant. The general rules require a comparison value to be defined once. If the check is renamed, this script's `verify()` fails with "mt data health has no line for …" and nothing points back to the rename. Import `MINUTE_LOADS_CHECK` instead of retyping the string.

Reviewer: sonnet-high

### [NOTE] Cutover `verify()` can only fail on a missing line

Step 6 runs straight after migration 078, which empties `minute_session_loads`. With no rows, `check_minute_loads` returns `HealthCheck(MINUTE_LOADS_CHECK, True, "no session is loaded yet")` (`health_minute_loads.py:85-86`). The check is therefore always OK at that point. The step confirms the row exists, but it can't show that the reload is healthy. The script's docstring says the reload runs after the cutover, so this is expected. The step name "verify" promises more than it checks. I did not find an assertion on the migration result itself. The `migrate` helper in `cutover_common.py` verifies its target, according to the script's docstring, but I did not read it.

Reviewer: sonnet-high

### [NOTE] Equal-share replacement applies to every history session, not only reloads

`share_after <= share_before` now replaces the stored bars whenever the staged bars are as good by volume. This applies to any history session judged from now on, not only the 078 reload. The `bool(taken)` guard stops a session with no taken symbols from being replaced, because there `share_after == share_before`. The PR describes the change, and `test_an_equal_share_replaces` and `test_a_session_loaded_again_with_the_same_volume` cover it. The side effect is that trade-built bars now replace bars from any other source on a tie. That includes sessions loaded for reasons other than #114.

Reviewer: sonnet-high

### [PASS] Off-exchange price band logic is correct and tested

- **Held trades.** They are compared against the neighbouring exchanges' prices and the minute's own range, and they are never compared against each other.
- **Idempotence.** `settled()` copies each `_Prices`, so calling `bars()` twice gives the same answer. `test_the_answer_can_be_asked_for_twice` covers this.
- **Overnight.** `_nearest` ignores minutes before `extended_open`, and `is_extended` excludes overnight, so overnight trades are left alone.
- **Tests.** They cover the band edges (100.5 and 100.51), neighbours before and after, no exchange price available, regular hours, overnight and the SPY spike.
- **Callers.** `pull.py:113` is the only production caller of `TradeBarBuilder`, and it was updated to pass `TradingHours`.

Reviewer: sonnet-high

### [PASS] Migration 078 and its tests match the existing pattern

Migration 078 follows the precedent set by 077. The migration test was merged into a shared helper and now covers both migrations. The migration count and chain-tip assertions in `test/unit/test_schema_migrations.py` were updated.

Reviewer: sonnet-high

### Run Digest

- Response length: 3492 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 360140 / 301259 / 58867 / 7941 / not computed
- Duration: 58.0 s
- Cost: $0.35
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
