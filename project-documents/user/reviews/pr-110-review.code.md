---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 110
  url: https://github.com/manta-digital/trading-data/pull/110
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/110
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: c6bd1f5abd436727e907ab36a6b59782d2f1b98d
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-110-518909e0/scripts/cutover_common.py"
searches:
  - "grep EodhdType|^from|^import|Final in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-110-518909e0/src/manta_trading/data/adjustment/split_refresh.py"
  - "grep def is_explicit_scope|def to_alpaca_symbol|ALPACA_SYMBOLS_PER_REQUEST\\b.*=|def request_with_retry in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-110-518909e0/src"
  - "grep ^def (hold_timers|release_timers)|^def (install|log_text|migrate|preflight|restart_serve_if_active|run|say|start_log|wait_for_serve)\\b|^NOTES_DIR|^class CutoverError in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-110-518909e0/scripts"
  - "grep ^from datetime|^import datetime|timezone in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-110-518909e0/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep SPLIT_REFRESH_GRANULARITY|SPLIT_REFRESH_PROVIDER|health_splits|HEALTH_SPLITS|split_refresh import.*read_due|_refresh_split_history in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-110-518909e0"
  - "grep 069_ in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-110-518909e0/src/manta_trading/market/schema/migrations/minute.py"
  - "grep CREATE TABLE IF NOT EXISTS daily_ohlcv in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-110-518909e0/src"
  - "grep alpaca_api_key|alpaca_api_secret in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-110-518909e0/src"
  - "grep moved|taken|_is_plausible|report.stored in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-110-518909e0/src/manta_trading/data/adjustment/dividend_refresh.py"
turns: 11
promptTokens: 344330
cachedTokens: 274814
cacheWriteTokens: 69506
completionTokens: 8437
durationSeconds: 62.1
costUsd: 0.393887
squadronVersion: 0.26.11
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Moved-dividend delete ignores source and refused replacements"
    location: "src/manta_trading/data/adjustment/dividend_refresh.py:116-130"
  - id: F002
    severity: concern
    category: correctness
    summary: "Report counts mix up stored and refused rows"
    location: "src/manta_trading/data/adjustment/dividend_refresh.py:149-151"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "A database error on one symbol ends the whole price check"
    location: "src/manta_trading/data/adjustment/price_check.py:107-114"
  - id: F004
    severity: note
    category: consistency-rot
    summary: "Heuristic thresholds in price_level are many and documented only partly"
    location: "src/manta_trading/data/adjustment/price_level.py:20-36"
  - id: F005
    severity: pass
    category: other
    summary: "Refactor of the split round, health checks and migration 076"
    location: "src/manta_trading/cli/commands/health_rounds.py"
---

# Review: code — PR #110

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 7 findings | $0.3939 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | performance-resource | CONCERN | src/manta_trading/data/adjustment/dividend_refresh.py:114 | One price query per candidate dividend on the nightly path |
| sonnet-high | test-debt | CONCERN | src/manta_trading/data/acquisition/daemon/runner.py:522 | Price-check wiring and the recent-window path have thin test coverage |

## Findings

### [CONCERN] Moved-dividend delete ignores source and refused replacements

`store_dividend_history` builds `moved` from the stored rows. A row is moved if EODHD does not list its date and lists the same amount within 10 days. The `DELETE` then removes those rows by `(symbol, ex_date)` only. This has two flaws.

- **Source is not checked.** The PR says rows corrected from another source are never overwritten. The upsert honours that with `WHERE dividends.source = EXCLUDED.source`. The delete does not. A row stored by Alpaca with the same amount as an EODHD entry up to 10 days away is deleted. The EODHD row then takes its place, and the correction is lost. `test_a_moved_dividend_is_stored_once_and_a_corrected_one_is_kept` only covers a corrected row whose amount differs, so it misses this path.
- **The replacement may be refused.** `moved` is computed against `history`, not against `taken`. If the neighbouring EODHD entry fails `_is_plausible`, the stored row is deleted and nothing replaces it. That dividend is then missing from the adjusted series. This is the real-dividend loss the module docstring says it avoids.

Restrict the delete to rows with `source = DIVIDENDS.provider`. Compute `moved` against the entries actually taken. Add tests for both cases.

Reviewer: sonnet-high

### [CONCERN] Report counts mix up stored and refused rows

`report.stored` counts `len(taken)`. The upsert silently skips rows whose stored `source` differs from `eodhd`, because of the `DO UPDATE ... WHERE`. Those rows are still counted as stored. `refused` is `len(news) - len(taken)`, so it only counts implausible rows. The logged "stored" figure therefore overstates what was written. The 1,200-symbol nightly log is the only visibility into this refresh, so it should be accurate. Count rows actually written, for example from `cur.rowcount` or `RETURNING`.

Reviewer: sonnet-high

### [CONCERN] A database error on one symbol ends the whole price check

`_check_batch` catches only `httpx.HTTPError` and `TradedBarsError`. A `psycopg.Error` from `_write_bars` or `_read_bars` is not caught. It escapes `check_daily_prices`. Back in `Runner._check_prices` (runner.py:522), the blanket `except Exception` logs it and ends the pass, so the remaining batches are skipped. The stamps for earlier batches are already committed, so the check does make progress. But one bad symbol, such as a failed `UPDATE` on compressed chunks, repeats on every night and starves everything after it in that batch order. Catch `psycopg.Error` per symbol in the write loop, log it with `logger.exception`, and record the symbol as failed.

Reviewer: sonnet-high

### [NOTE] Heuristic thresholds in price_level are many and documented only partly

Thresholds such as `0.004`, `0.008`, `0.6`, `5`, `2000`, `0.03` and `0.2` sit inline in `_same_company` and `_misses_a_split`. The rules prefer one definition per value. They are tuned against production data, so only the doc-reference file explains them. Name them as constants next to `_WRONG` and the others.

Reviewer: sonnet-high

### [PASS] Refactor of the split round, health checks and migration 076

- No references remain to the removed names `health_splits`, `HEALTH_SPLITS_*`, `SPLIT_REFRESH_*` or `_refresh_split_history`.
- The queue logic is consolidated in `refresh_queue.py`.
- Migration 076 follows the idempotent pattern of 069, and the new integration test exercises it.
- The `_adjusted.py` upper bound is covered by an updated test.
- The cutover script's imports all resolve to existing helpers.
- `daily_ohlcv.volume` is `NOT NULL`, so the `int(volume)` conversion in `_write_bars` is safe.

Reviewer: sonnet-high

### Run Digest

- Response length: 4390 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 344330 / 274814 / 69506 / 8437 / not computed
- Duration: 62.1 s
- Cost: $0.39
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
