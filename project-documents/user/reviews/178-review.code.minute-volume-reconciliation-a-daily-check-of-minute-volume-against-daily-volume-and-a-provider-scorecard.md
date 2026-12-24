---
docType: review
layer: project
reviewType: code
slice: minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: PASS
verdictSource: derived
sourceDocument: project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: 0d0208e07901ae2fd646fdec70ee83e5bde336a9
reviewedBlob: 83edffa34adb9949589d0eff07a6017b88ac14b4
reviewedBlobCurrent: true
injected: []
filesRead: []
searches:
  - "grep at = |def gather|now: |now\\(\\) in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health.py"
  - "grep volume\\s+(BIGINT|NUMERIC|DOUBLE|INTEGER|BIGINT)[^,]* in /home/manta/source/repos/manta/trading-data"
  - "grep CREATE TABLE[^;]*(daily_ohlcv|minute_ohlcv)[^;]*; in /home/manta/source/repos/manta/trading-data"
  - "grep pydantic in /home/manta/source/repos/manta/trading-data/src/manta_trading/data"
turns: 5
promptTokens: 342903
cachedTokens: 258699
cacheWriteTokens: 84196
completionTokens: 5274
durationSeconds: 39.3
costUsd: 0.41541
runId: run-20261224-p6-c1732a4d
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: note
    category: type-contract-debt
    summary: "Alpaca response is validated by hand rather than with Pydantic"
    location: "src/manta_trading/data/historical_minute/alpaca_trades.py:77-97"
  - id: F002
    severity: note
    category: architectural-decay
    summary: "Two new source files are over the ~300-line guideline"
    location: "src/manta_trading/data/quality/minute_volume.py:1-352"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "`describe_verdict` lives in a health module but is shared with a second command"
    location: "src/manta_trading/cli/commands/minute_volume.py:30"
  - id: F004
    severity: pass
    category: security-hygiene
    summary: "Read-only connections, credential handling and error paths are sound"
    location: "src/manta_trading/cli/commands/minute_volume.py:63-107"
  - id: F005
    severity: pass
    category: test-debt
    summary: "Thresholds are centralized and tests accompany the code"
    location: "src/manta_trading/constants.py:1764-1825"
---

# Review: code — slice 178

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 5 findings | $0.4154 |

## Findings

### [NOTE] Alpaca response is validated by hand rather than with Pydantic

The Python rules say to use Pydantic at external API boundaries. `_parse_page` and `_parse_trade` check the Alpaca payload by hand instead. They are strict about it: they check the `trades` and `next_page_token` keys, require an integer size, parse floats as `Decimal`, and wrap every failure in `AlpacaTradesError`. `test_an_unusable_body` covers the failure cases. A grep of `src/manta_trading/data` finds pydantic only in the kalshi models and transport and in `tick/adopt_files.py`, so hand parsing matches what the other data clients do. No action is needed. A Pydantic model would be the tidier choice if this client is ever promoted to a registered provider.

Reviewer: sonnet-high

### [NOTE] Two new source files are over the ~300-line guideline

`data/quality/minute_volume.py` is about 352 lines and `cli/commands/minute_volume.py` about 321. The first holds the session-window rule, the verdict rule and the SQL readers. The three groups are separated by banner comments and are individually cohesive. The guideline says "where practical", and no function approaches 50 lines. If this grows, split the readers (`open_read_only`, `_MARKET_VOLUMES`, `read_symbol_volumes`) into their own module.

Reviewer: sonnet-high

### [NOTE] `describe_verdict` lives in a health module but is shared with a second command

`mt data minute-volume` imports `describe_verdict` from `health_minute_volume`, so the one-line verdict format has a single source. That avoids duplication. The cost is that a standalone command depends on a health submodule, which itself imports `health`. I read `health.py#gather`: it imports `health_minute_volume` lazily inside the function (the same pattern as `health_off_tape`), so there is no import cycle. Moving the formatter next to the verdict type in `data/quality/minute_volume.py` would give a cleaner dependency direction, but it isn't required.

Reviewer: sonnet-high

### [PASS] Read-only connections, credential handling and error paths are sound

- **Read-only access:** `open_read_only` sets `default_transaction_read_only=on` and a statement timeout as session options, so both hold under autocommit. `test_refuses_a_write` covers this. No destructive SQL runs against a shared database.
- **Credentials:** The Alpaca key and secret are read from `Settings`, never hardcoded. `_require_sendable` rejects credentials that httpx would quote in an error. `_require_parsable` refuses malformed or password-leaking database URLs without echoing them. Tests assert that `hunter2` never appears in output or logs.
- **Exception handling:** Every `except` either re-raises as `_CannotRunError`/`typer.Exit` or catches a specific type with a justifying comment. In `gather_minute_volume`, a timeout becomes a failing row (never a pass) and the rest of `gather` still runs. The `QueryCanceled` and `SessionWindowError` handlers are justified inline and covered by the integration test.
- **Column nullability:** `minute_ohlcv.volume` is `NOT NULL` in `sql/final_working.sql`, so the sums and `bar.volume > 0` comparisons have no NULL risk. I did not locate the `daily_ohlcv` definition, so I did not check it the same way.

Reviewer: sonnet-high

### [PASS] Thresholds are centralized and tests accompany the code

Band ends, the symbol floor, the out-of-band limit, the repeat-block tolerances and the Alpaca limits are each defined once in `constants.py`, with the design decision cited. `health.py#gather` already defines `at`, so the `now=at` pass-through is valid. The shared `NO_JUDGED_SESSION` constant replaces the duplicated `_NO_SESSION` strings in `health_off_tape.py` and `health_value_parity.py`. Tests cover:
- band edges and the exact 25% limit
- the 499/500 symbol boundary
- split handling
- the Alpaca page and credential failure modes
- the CLI exit codes
- fixture-based end-to-end counts against real market data

Existing integration and unit health tests are updated to stub the new row where their connections can't serve it.

Reviewer: sonnet-high

### Run Digest

- Response length: 4366 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 5
- Tokens — prompt / cached / cache write / completion / reasoning: 342903 / 258699 / 84196 / 5274 / not computed
- Duration: 39.3 s
- Cost: $0.42
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
