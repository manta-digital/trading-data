---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 104
  url: https://github.com/manta-digital/trading-data/pull/104
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/104
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: 5559f531783156e7f54c19f49dd414a105db8c3d
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-104-414f6377/src/manta_trading/data/acquisition/alpaca_minutes/pull.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-104-414f6377/src/manta_trading/data/historical_minute/alpaca_trades.py"
searches:
  - "grep def _span_params|LIMIT_HEADERS\\s*=|x-ratelimit in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-104-414f6377"
  - "grep workers|MinutePass\\(|build_minute_pass in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-104-414f6377/src"
  - "grep pull_session|workers in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-104-414f6377/test"
  - "grep class Alpaca\\w*Error|def __init__ in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-104-414f6377/src/manta_trading/data/historical_minute/alpaca_trades.py"
turns: 7
promptTokens: 176953
cachedTokens: 126062
cacheWriteTokens: 50883
completionTokens: 6544
durationSeconds: 49.9
costUsd: 0.283029
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: note
    category: correctness
    summary: "The rate-limit probe's request shape is not checked against the live API"
    location: "src/manta_trading/data/historical_minute/alpaca_trades.py:328-341"
  - id: F002
    severity: note
    category: architectural-decay
    summary: "`pull_session` and `fetch_symbols` are no longer used by production code"
    location: "src/manta_trading/data/acquisition/alpaca_minutes/pull.py:165-175"
  - id: F003
    severity: note
    category: other
    summary: "Smaller points on the worker module"
    location: "src/manta_trading/data/acquisition/alpaca_minutes/pull.py:242-259"
---

# Review: code — PR #104

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 5 findings | $0.2830 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | performance-resource | CONCERN | src/manta_trading/data/acquisition/alpaca_minutes/pull.py:214-216 | Worker pool is not closed when storing a batch fails |
| sonnet-high | test-debt | CONCERN | src/manta_trading/data/acquisition/alpaca_minutes/pull.py:213-216 | The parallel staging path and the new wiring have no test |

## Findings

### [NOTE] The rate-limit probe's request shape is not checked against the live API

`read_request_limit` sends `start == end` (`_LIMIT_PROBE_START` for both) with `limit=1`. `_request_page` returns an HTTP 400 as a normal response, so a rejected probe would surface only as "Alpaca does not say how many requests it allows ('')". The unit tests use `MockTransport`, and the PR's "Checked" section does not say the probe itself ran against Alpaca. If Alpaca rejects an empty span, or omits `x-ratelimit-limit` on a 400, every pass would fail before pulling. That includes free-plan passes, since there is no fallback by design. Confirm the probe live once. A one-minute span would be a safer shape than a zero-width one.

Reviewer: sonnet-high

### [NOTE] `pull_session` and `fetch_symbols` are no longer used by production code

The loader now calls `pull_sessions`. `pull_session` is a one-line wrapper and `fetch_symbols` is a generator over the same `plan_batches` and `fetch_batch`. I did not find production callers; only tests use them (`test_loader.py` fake, integration tests). Keeping them is defensible as a stable API, but they duplicate the serial loop now inlined in `pull_sessions`. Consider having `pull_sessions` use `fetch_symbols` or removing the wrappers.

Reviewer: sonnet-high

### [NOTE] Smaller points on the worker module

- The worker ignores `SIGTERM` and `SIGINT` only inside the initializer. A signal that arrives between process spawn and the initializer still kills the child, and the pool then raises `BrokenProcessPool`. That is unlikely and the error is explicit, so it is acceptable.
- `_work` raises `AlpacaTradesError(...) from None`, which drops the original traceback. The message keeps the exception type and text. The worker traceback is the only record of where it failed, so consider logging it in the worker.
- The module-level `_worker` global is set in `_start_worker` and read in `_work`. It is needed with `ProcessPoolExecutor` initializers, and the `None` guard raises explicitly.

Reviewer: sonnet-high

### Run Digest

- Response length: 2768 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 176953 / 126062 / 50883 / 6544 / not computed
- Duration: 49.9 s
- Cost: $0.28
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
