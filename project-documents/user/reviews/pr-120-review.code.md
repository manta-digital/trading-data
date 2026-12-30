---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 120
  url: https://github.com/manta-digital/trading-data/pull/120
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, shell.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/120
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: df664fe51d80bbf83691e52101ba717614b58f40
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-120-5ab2843f/src/manta_trading/data/quality/accuracy.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-120-5ab2843f/src/manta_trading/data/quality/minute_volume.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-120-5ab2843f/src/manta_trading/data/quality/polygon_daily.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-120-5ab2843f/src/manta_trading/api/http_retry.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-120-5ab2843f/src/manta_trading/data/acquisition/daemon/runner.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-120-5ab2843f/src/manta_trading/cli/commands/health_accuracy.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-120-5ab2843f/deploy/lib/service_env.sh"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-120-5ab2843f/test/unit/cli/commands/test_health_accuracy.py"
searches:
  - "grep check_accuracy|check_session|read_symbol_volumes|read_daily_volume|daily_bar_time|polygon|POLYGON in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-120-5ab2843f"
  - "grep MINUTE_VOLUME_RATIO_M|MINUTE_VOLUME_LIQUID|MINUTE_VOLUME_MIN_SYMBOLS in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-120-5ab2843f/src/manta_trading/constants.py"
  - "list_files **/api/http_retry.py in ."
  - "grep ALPACA_LIVE_FIRST_SESSION in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-120-5ab2843f/src"
  - "grep ^OVERNIGHT_VOLUME_FIRST_SESSION|^ACCURACY_BUDGET in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-120-5ab2843f/src/manta_trading/constants.py"
  - "grep minute_volume|session_accuracy|volume_off in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-120-5ab2843f/src/manta_trading/cli/commands/health_minute_volume.py"
  - "grep def (eligible_high|eligible_low|has_eligible_price) in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-120-5ab2843f/src/manta_trading/market/schema/eligible_sql.py"
turns: 16
promptTokens: 437321
cachedTokens: 379844
cacheWriteTokens: 57463
completionTokens: 12805
durationSeconds: 104.2
costUsd: 0.397732
squadronVersion: 0.26.14
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "A 403 from Polygon is treated as \"no bars\" and logged as \"too few daily bars yet\""
    location: "src/manta_trading/data/quality/polygon_daily.py:80-82"
  - id: F002
    severity: note
    category: dependency-config-debt
    summary: "The retry policy, timeout and history window are hard-coded in the client"
    location: "src/manta_trading/data/quality/polygon_daily.py:26"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "The two-year cut-off in `since` and the health \"waiting\" query disagree later on"
    location: "src/manta_trading/data/quality/accuracy.py:222-223"
  - id: F004
    severity: note
    category: architectural-decay
    summary: "`accuracy.py` is over the size guideline"
    location: "src/manta_trading/data/quality/accuracy.py"
  - id: F005
    severity: pass
    category: other
    summary: "Reading Polygon's answer and wiring the key"
    location: "src/manta_trading/data/quality/polygon_daily.py:91-102"
---

# Review: code — PR #120

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 6 findings | $0.3977 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | architectural-decay | CONCERN | src/manta_trading/data/quality/accuracy.py:267-272 | The liquid-symbol and band rules are re-derived outside `judge_session_volume` |

## Findings

### [CONCERN] A 403 from Polygon is treated as "no bars" and logged as "too few daily bars yet"

`PolygonDays.read` turns every 403 into `{}`. The comment says this covers a day that is "too old, or not over yet". A key or plan that Polygon refuses with 403 looks exactly the same. `request_with_retry` does not retry 403 (`http_retry.py:57`), so the response comes straight back.

`check_session` then returns `None` at `accuracy.py:254-255`. `check_accuracy` logs `"accuracy: %s has too few daily bars yet"` at INFO (`accuracy.py:226`) and goes on to the next session. That is one wasted request per due session. The only signal is the `accuracy check` health row, which fails after `ACCURACY_CHECK_WITHIN` (3 days).

The runner logs at ERROR when the key is missing (`runner.py:937-942`). A present key that Polygon rejects gets no such log. The project rule is to fail explicitly rather than fall back silently. Either log the 403 body at WARNING in `read`, or tell "outside the window" apart from "not authorized". `since` already covers the window case, so the not-over-yet case is the only one that should return empty quietly.

Reviewer: sonnet-high

### [NOTE] The retry policy, timeout and history window are hard-coded in the client

The backoff list `[15.0, 30.0, 60.0, 60.0]`, `retries=4` and `timeout=60` sit inline at `polygon_daily.py:64-72`. `HISTORY` is defined in the module while the other accuracy tunables live in `constants.py`. The project rules ask for such values to be defined once, centrally. The rate-limit rationale is commented, so this is low priority. Nothing tests the free-plan 429 path: `_read` in the tests always uses `retries=0`.

Reviewer: sonnet-high

### [NOTE] The two-year cut-off in `since` and the health "waiting" query disagree later on

`check_accuracy` stops at `session < since` and leaves older sessions due. `_WAITING` in `health_accuracy.py:122-128` counts every unchecked session from `ALPACA_LIVE_FIRST_SESSION` (2026-12-07) with no upper limit. From about December 2028, a republished session older than 729 days will stay due and keep the `accuracy check` row failing permanently. Nothing is wrong today, but the health query needs the same lower bound.

Reviewer: sonnet-high

### [NOTE] `accuracy.py` is over the size guideline

The file is now about 406 lines, and `check_session` is about 50 lines. This is over the ~300-line guideline. The new `MinuteDay`/`_pair`/`_read_minutes` group could move to a small module of its own.

Reviewer: sonnet-high

### [PASS] Reading Polygon's answer and wiring the key

- **Parsing:** JSON is parsed to exact `Decimal`s. Malformed answers are caught narrowly and re-raised as `MarketDayError`, chained with `from exc`. The `T`-missing case is tested.
- **Auth:** the key goes in a header, not the URL, and a test asserts this.
- **Key handling:** `MT_POLYGON_API_KEY` is optional in `Settings`, copied by the install script like the Alpaca keys, and added to `.env_sample` and the deploy example.
- **Query:** `_MINUTES` applies regular-hours filtering through `FILTER` with the same eligible-price helpers as before. It uses bound parameters, with no string-built SQL.
- **Tests:** unit and integration tests cover the new volume check, the `since` cut-off, and the missing-key path. I could not run them, because I only had read and search tools.

Reviewer: sonnet-high

### Run Digest

- Response length: 3935 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 16
- Tokens — prompt / cached / cache write / completion / reasoning: 437321 / 379844 / 57463 / 12805 / not computed
- Duration: 104.2 s
- Cost: $0.40
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
