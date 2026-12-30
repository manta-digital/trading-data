---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 117
  url: https://github.com/manta-digital/trading-data/pull/117
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/117
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: 815b9fc249f6472b8217c1f5f20268cb4d64d420
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-117-a5e5cbd8/src/manta_trading/data/historical_minute/trade_bars.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-117-a5e5cbd8/scripts/cutover_114_off_exchange_prices.py"
searches:
  - "list_files scripts/cutover_common.py in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-117-a5e5cbd8"
  - "list_files scripts/cutover_*.py in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-117-a5e5cbd8"
  - "grep ^def |^class |^[A-Z_]+ ?[:=] in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-117-a5e5cbd8/scripts/cutover_common.py"
  - "grep is_off_exchange in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-117-a5e5cbd8/src"
  - "grep 0\\.0055|0\\.029\\b|1\\.11%|1\\.45%|078_reload|OFF_TAPE_SHARE in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-117-a5e5cbd8"
  - "grep def _trade|def _sif_bar|def _early|def _bars|exchange in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-117-a5e5cbd8/test/unit/data/historical_minute/test_trade_bars.py"
  - "grep is_extended\\(|\\.doubts\\( in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-117-a5e5cbd8"
  - "grep cutover_114_off_exchange_prices|cutover_114_regular_hours in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-117-a5e5cbd8"
  - "grep def main|def verify|hold_timers\\(held\\) in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-117-a5e5cbd8/scripts"
turns: 12
promptTokens: 246012
cachedTokens: 198949
cacheWriteTokens: 47051
completionTokens: 5224
durationSeconds: 39.7
costUsd: 0.261292
squadronVersion: 0.26.14
findings:
  - id: F001
    severity: pass
    category: correctness
    summary: "Regular-hours odd-lot rule is correct and consistent with the existing hold-and-compare path"
    location: "src/manta_trading/data/historical_minute/trade_bars.py:82-90"
  - id: F002
    severity: pass
    category: test-debt
    summary: "Health bounds and migration bookkeeping are consistent"
    location: "src/manta_trading/constants.py:1529-1541"
  - id: F003
    severity: note
    category: architectural-decay
    summary: "Cutover script is a near-verbatim copy of the previous one"
    location: "scripts/cutover_114_regular_hours.py:1-107"
  - id: F004
    severity: note
    category: test-debt
    summary: "No direct test of an odd lot in the overnight window"
    location: "test/unit/data/historical_minute/test_trade_bars.py:333"
---

# Review: code — PR #117

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 4 findings | $0.2613 |

## Findings

### [PASS] Regular-hours odd-lot rule is correct and consistent with the existing hold-and-compare path

I read `TradingHours.doubts` against the `is_extended` method it replaces. Before the open and after the close it still holds every off-exchange trade that can set a price. Overnight trades (`when < extended_open`) and `PriceKind.OTHER` trades are still never held. The new behaviour is that an odd lot is also held in regular hours, and round lots there are left alone. The `[open, close)` boundary matches the old `extended_open <= when < open or when >= close`. `_Symbol._add_counted` (line 203) is the only caller, and nothing else uses `is_extended`. In `_Minute.settled` and `_Symbol._nearest`, the comparison prices come from `market()`, which excludes held trades. A held odd lot is therefore never compared against another held trade. I traced the new DASH test (`test_the_false_low_in_regular_hours`). The 161.35 print falls outside the 0.5% band and goes to `OTHER`. The low is 174.65 and the volume stays 41. This matches the assertions.

Reviewer: sonnet-high

### [PASS] Health bounds and migration bookkeeping are consistent

The new floor, 0.0095, is half of the stated 1.90%. The new ceiling, 0.053, is twice the stated 2.64%, rounded. The unit-test `HEALTHY` fixture (44,000 of 2,000,000, which is 2.2%) sits inside the new bounds. The other health tests derive their values from the constants, so they don't hard-code the old numbers. Migration 079 matches the pattern of 077 and 078. The migration-count test (82), the chain-tip test and the parametrized ledger test were all updated. The integration fixtures now use `exchange="N"` so their single odd-lot trades still set prices.

Reviewer: sonnet-high

### [NOTE] Cutover script is a near-verbatim copy of the previous one

This file differs from `scripts/cutover_114_off_exchange_prices.py` only in the docstring and the `MINUTE_MIGRATION` id. `verify()` and `main()` are otherwise identical, including the 7-step flow. The same shape also appears in `cutover_103_quarterly_window.py` and `cutover_109_daily_prices.py`. This follows an established repo pattern, so it isn't a blocker. A third near-identical copy for the same issue is a good prompt to move the shared "minute migration, then verify minute loads" flow into `cutover_common.py`. It would take a migration id and a doc string, and a future reload cutover would then be a few lines.

Reviewer: sonnet-high

### [NOTE] No direct test of an odd lot in the overnight window

`test_overnight_is_left_alone_and_compares_nothing` uses a round-lot trade (`"@"`). The new `doubts` branch `kind is ODD_LOT` is only reachable for odd lots at or after `extended_open`, because of the earlier `when < extended_open` guard. The ordering is correct by inspection. A parametrized overnight case with an odd lot would stop a later reordering of those conditions from silently holding overnight odd lots. This is optional.

Reviewer: sonnet-high

### Run Digest

- Response length: 3255 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 12
- Tokens — prompt / cached / cache write / completion / reasoning: 246012 / 198949 / 47051 / 5224 / not computed
- Duration: 39.7 s
- Cost: $0.26
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
