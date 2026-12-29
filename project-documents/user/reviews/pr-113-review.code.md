---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 113
  url: https://github.com/manta-digital/trading-data/pull/113
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/113
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: c9ee704d7194363fc2f35af49448ae56dc1168c7
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0/src/manta_trading/data/historical_minute/trade_bars.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0/src/manta_trading/data/historical_minute/alpaca_trades.py"
searches:
  - "grep TradeBarBuilder\\(|AlpacaTrade\\( in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0"
  - "grep missing_closing_auction|\"x\"\\]|\\[\\\"x\\\"\\] in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0"
  - "grep parse_trade|\\.close\\b.*window|class .*Window in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0/src"
  - "list_files test/fixtures/alpaca_trades/** in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0"
  - "grep \"x\": in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0/test/fixtures/alpaca_trades"
  - "grep window\\b.*close|close:\\s*datetime in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0/src/manta_trading/data/acquisition/alpaca_minutes"
  - "grep \\\"c\\\":\\s*\\[ in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0/test"
  - "grep extended_close|regular_close|    close: in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0/src/manta_trading"
  - "grep minute_session_loads in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0/src/manta_trading/market/schema/migrations/minute.py"
  - "grep minute_session_loads in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0/src/manta_trading"
  - "grep class .*Window|close in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0/src/manta_trading/data/quality/minute_volume.py"
  - "grep 076_daily_rollup|MINUTE_MIGRATION|cutover_109 in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0"
  - "grep OffTape in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0/src/manta_trading/constants.py"
  - "grep cutover_109|076_daily_rollup_history in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0/test"
  - "grep off_tape|OffTape|_with_auction|odd|\"I\" in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-113-d9e99df0/test/unit/data/historical_minute/test_trade_bars.py"
turns: 19
promptTokens: 320659
cachedTokens: 291600
cacheWriteTokens: 29043
completionTokens: 6011
durationSeconds: 42.2
costUsd: 0.206759
squadronVersion: 0.26.12
findings:
  - id: F001
    severity: note
    category: type-contract-debt
    summary: "`parse_trade` now rejects any trade that has no `\"x\"` field"
    location: "src/manta_trading/data/historical_minute/alpaca_trades.py:156"
  - id: F002
    severity: note
    category: consistency-rot
    summary: "Migration 077 hard-codes five session dates, and the test name for the chain tip is stale"
    location: "src/manta_trading/market/schema/migrations/minute.py:3113-3119"
  - id: F003
    severity: pass
    category: correctness
    summary: "Closing-auction substitution logic"
    location: "src/manta_trading/data/historical_minute/trade_bars.py:110-179"
---

# Review: code — PR #113

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 5 findings | $0.2068 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | src/manta_trading/data/historical_minute/trade_bars.py:187-189 | The off-tape closing minute with an auction added has no test |
| sonnet-high | documentation-drift | CONCERN | src/manta_trading/data/historical_minute/trade_bars.py:154 | The `TradeBarBuilder` docstring is out of date, and per-symbol state now grows with the number of distinct trade sizes |

## Findings

### [NOTE] `parse_trade` now rejects any trade that has no `"x"` field

`raw["x"]` raises `KeyError`. `_parse_trades` converts that into `AlpacaTradesError` (lines 177-180), so the failure is explicit and not a silent fallback. That fits the project rules. All five stored fixtures contain `"x"`, and the changed test helpers add it. I found no other `AlpacaTrade(` or `parse_trade` caller that the diff missed. It does mean an Alpaca payload without `x` now fails the whole batch even when no official close is involved.

Reviewer: sonnet-high

### [NOTE] Migration 077 hard-codes five session dates, and the test name for the chain tip is stale

A one-off `DELETE` of the five session dates is a reasonable fit for a data-repair migration. The comment records the measurement and its date. `test_migration_077_reload.py` checks that only the named sessions leave the ledger. The migration only touches `minute_session_loads`, the ledger the minute pass reads to decide what to load. It runs against the dev database in the cutover script, not against production directly.

The test `test_chain_ends_at_074` in `test/unit/test_schema_migrations.py` now asserts the tip is 077. The name has been out of date since 075, so this is not new.

Reviewer: sonnet-high

### [PASS] Closing-auction substitution logic

- The rule in the PR description is implemented as written. A report must come at or after the close and must not be canceled. Its exchange must have no closing print. No counted trade may have its size. If several qualify, the largest counts, once.
- The decision is made in `bars()`, not while pages arrive. That makes it independent of how pages split, and `test_pages_can_split_anywhere` still covers this.
- `pull.py:109` passes `task.window.close`, which is the regular close on `SessionWindow`. The other `TradeBarBuilder` callers in tests are updated.
- The new tests cover repeats, cancellation, an early report, a fund that reports its last trade, other exchanges' prints, and a real stored day (IDT).

Reviewer: sonnet-high

### Run Digest

- Response length: 2819 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 19
- Tokens — prompt / cached / cache write / completion / reasoning: 320659 / 291600 / 29043 / 6011 / not computed
- Duration: 42.2 s
- Cost: $0.21
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
