---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 126
  url: https://github.com/manta-digital/trading-data/pull/126
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/126
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 9072c670441f61ec6e3a832216f0cdc0fac9313d
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-126-2ef593b6/src/manta_trading/data/acquisition/alpaca_minutes/plan.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-126-2ef593b6/src/manta_trading/data/historical_minute/trade_bars.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-126-2ef593b6/src/manta_trading/data/acquisition/alpaca_minutes/publish_steps.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-126-2ef593b6/src/manta_trading/data/acquisition/alpaca_minutes/identity.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-126-2ef593b6/test/integration/test_alpaca_minutes_plan.py"
searches:
  - "grep LoaderSymbol\\(|_HISTORY_SCOPE|row\\[[0-9]\\]|LoaderSymbol\\(\\* in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-126-2ef593b6/src"
  - "grep is_same_company|ALPACA_IDENTITY|\\bplan_batches\\b|BatchTask\\( in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-126-2ef593b6/src"
  - "grep delisted_date in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-126-2ef593b6/src/manta_trading/data/universe/populate_delisted_dates.py"
  - "grep def to_alpaca_symbol in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-126-2ef593b6/src"
  - "grep _is_second_copy|def counts_toward_volume|_CORRECTED_C|_OFFICIAL_CLOSE =|_OFFICIAL_OPEN = in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-126-2ef593b6/src/manta_trading/data/historical_minute/alpaca_trades.py"
  - "grep held_until|read_scope|read_instrument in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-126-2ef593b6/test"
  - "grep LoaderSymbol\\( in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-126-2ef593b6/test"
  - "grep delisted: date|def add_instrument in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-126-2ef593b6/test/alpaca_minutes_support.py"
turns: 14
promptTokens: 277795
cachedTokens: 226822
cacheWriteTokens: 50961
completionTokens: 6168
durationSeconds: 46.8
costUsd: 0.289379
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The pre-open rule covers the whole opening minute, but its comments and test describe only the 9:30:00 stamp"
    location: "src/manta_trading/data/historical_minute/trade_bars.py:221-222"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "A delisted instrument without `delisted_date` silently falls back to today's holder"
    location: "src/manta_trading/data/acquisition/alpaca_minutes/plan.py:124-126"
  - id: F003
    severity: note
    category: performance-resource
    summary: "Batching by delisted day gives roughly one Alpaca request per delisted symbol"
    location: "src/manta_trading/data/acquisition/alpaca_minutes/pull.py:106-110"
  - id: F004
    severity: note
    category: other
    summary: "Nasdaq close deduplication and the relaxed identity check look sound"
    location: "src/manta_trading/data/historical_minute/trade_bars.py:206-211"
  - id: F005
    severity: note
    category: consistency-rot
    summary: "Minor: `__all__` ordering"
    location: "src/manta_trading/data/historical_minute/alpaca_trades.py:483-486"
---

# Review: code — PR #126

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 5 findings | $0.2894 |

## Findings

### [CONCERN] The pre-open rule covers the whole opening minute, but its comments and test describe only the 9:30:00 stamp

`_add_counted` compares `when == self.hours.open`, and `when` is the trade time cut to the minute (line 215). So every `T`-conditioned trade from 9:30:00 to 9:30:59.999 is demoted to `PriceKind.OTHER`. The `_EXTENDED_HOURS` docstring (lines 48-50), the PR description and the test (`test_one_stamped_with_the_second_of_the_open_sets_no_price`) all talk about trades stamped with the very second of the open.

The two readings differ. A `T` trade at 9:30:20 is demoted under the code, but the docs say only the 9:30:00 stamp is.

- **If the whole minute is intended:** say so in the docstring, and add a test with a `T` trade at 9:30:xx.
- **If only the exact stamp is intended:** compare `trade.time == self.hours.open`.

Either way, the test only exercises a trade at exactly `HOURS.open`, so the behaviour for the rest of the minute is untested.

Reviewer: sonnet-high

### [CONCERN] A delisted instrument without `delisted_date` silently falls back to today's holder

`_HELD_UNTIL` is `CASE WHEN delisted_at_eodhd THEN delisted_date END`. `populate_delisted_dates.py` fills `delisted_date` in a separate pass, so it can be NULL for a delisted row. In that case `held_until` is `None`, and `plan_batches` (`pull.py:97-98`) files the symbol under the `None` group. It is then asked for with no `asof`, which is the behaviour this PR fixes, and nothing marks that it happened. That is the silent fallback the project rules forbid.

`is_same_company` is still there as a second safeguard. Even so, I'd do one of these:

- log or count the delisted symbols that have no date;
- skip those symbols for history sessions;
- document the fallback on `LoaderSymbol.held_until` (ledger.py:65-67). The docstring there says "For a delisted one the day its listing ended" and doesn't mention `None` for a delisted symbol.

No test covers a delisted symbol with a NULL date.

Reviewer: sonnet-high

### [NOTE] Batching by delisted day gives roughly one Alpaca request per delisted symbol

`plan_batches` groups by `held_until` and then batches within each group. Delisted symbols seldom share a last day, so a history session with many delisted symbols produces many one-symbol requests instead of batches of `ALPACA_SYMBOLS_PER_REQUEST`. The API takes one `asof` per request, so some split is unavoidable and the PR says "in batches of their own". The cost still scales with the delisted count per session. If rate limits or run time matter here, watch this on real history runs.

Reviewer: sonnet-high

### [NOTE] Nasdaq close deduplication and the relaxed identity check look sound

`_is_second_copy` keeps the first letter seen for a `(size, price)` pair. A later trade with the same pair under the other Nasdaq letter is dropped. The same letter repeated is still counted, and a different size or price, or a non-Nasdaq exchange, is also counted. The parametrized test covers all three of those cases.

`is_same_company` uses relative deviations and guards against non-positive daily prices. The boundary cases are tested on both sides, and the limits live in `constants.py` rather than being scattered.

`LoaderSymbol(*row)` in `plan.py:153` and `plan.py:168` matches the new 3-column queries. `_LIVE_SCOPE`, with 2 columns, and `publish_steps.py:69` rely on the `None` default, which is correct. The integration tests in `test_alpaca_minutes_plan.py` compare `LoaderSymbol` values that now carry `held_until`, so the SQL expression is covered.

Reviewer: sonnet-high

### [NOTE] Minor: `__all__` ordering

`"is_nasdaq"` is added after `"is_off_exchange"`, so the list is no longer alphabetical. Trivial.

Reviewer: sonnet-high

### Run Digest

- Response length: 4034 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 14
- Tokens — prompt / cached / cache write / completion / reasoning: 277795 / 226822 / 50961 / 6168 / not computed
- Duration: 46.8 s
- Cost: $0.29
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
