---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 128
  url: https://github.com/manta-digital/trading-data/pull/128
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/128
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20270101
dateUpdated: 20270101
reviewedSha: 7b2116335c894b6d0276233d7ff341366ed281f8
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-128-3b707589/src/manta_trading/data/gaps/calendar_reconcile.py"
searches:
  - "grep update_data_gaps\\(|DailyMode|polygon_daily|PolygonDays|MarketDayError|_select_daily_mode|_run_steady_state_cycle in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-128-3b707589"
  - "grep timedelta|def unactionable|unactionable\\b in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-128-3b707589/src/manta_trading/data/acquisition/daemon/daily.py"
  - "grep require_passed|DayPrices|Name\\.(INDEXES|HOLES|REMOVE|CORPORATE_ACTIONS)|^from decimal|^import decimal in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-128-3b707589"
  - "grep CA_UPDATE_SENTINEL_SYMBOL in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-128-3b707589"
  - "grep def test_has_four_members in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-128-3b707589/test/unit/test_provider_types.py"
turns: 7
promptTokens: 597959
cachedTokens: 410893
cacheWriteTokens: 187060
completionTokens: 11695
durationSeconds: 85.0
costUsd: 0.985793
squadronVersion: 0.26.18
findings:
  - id: F001
    severity: note
    category: security-hygiene
    summary: "Secrets comment in `DailySteps` does not match what it logs"
    location: "src/manta_trading/data/acquisition/daemon/daily_steps.py:25"
  - id: F002
    severity: note
    category: consistency-rot
    summary: "Calendar id hard-coded in migration SQL"
    location: "src/manta_trading/market/schema/daily_sources_sql.py:73"
  - id: F003
    severity: note
    category: type-contract-debt
    summary: "Optional key passed where a string is required"
    location: "src/manta_trading/cli/commands/data.py:1684"
  - id: F004
    severity: pass
    category: error-handling-observability
    summary: "Exception handling, locking and transactional structure"
    location: "src/manta_trading/data/acquisition/daemon/market_days.py#store_stock"
---

# Review: code — PR #128

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 6 findings | $0.9858 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | architectural-decay | CONCERN | scripts/cutover_195_common.py:53-59 | Unused scaffolding for later stages in the cutover helpers |
| sonnet-high | documentation-drift | CONCERN | test/unit/test_provider_types.py:20 | Test name contradicts its assertion |

## Findings

### [NOTE] Secrets comment in `DailySteps` does not match what it logs

The docstring says the pass row holds only the error type, "never the error's text, which can hold an address with a key". That holds for `failures`. The line above it, `_logger.exception(...)`, writes the full exception text and traceback to the journal. EODHD puts `api_token` in the request URL, and `httpx` errors can include that URL. This is the same logging the code did before, but the comment implies a protection the log path does not have.

Reviewer: sonnet-high

### [NOTE] Calendar id hard-coded in migration SQL

`_session_reads_sql` hard-codes `calendar_id = 'NYSE'` twice. The rest of the PR uses `US_EQUITY_CALENDAR_ID`, for example in `session_work.py` and `health_daily_sources.py`. Freezing a value inside a migration is defensible. Interpolating the constant would still make it a single definition, as the core-principles rule asks.

Reviewer: sonnet-high

### [NOTE] Optional key passed where a string is required

`partial(polygon_session, str(settings.timescale_db_url), settings.polygon_api_key)` passes a `str | None` to a parameter typed `str`. The earlier check that `MT_POLYGON_API_KEY` is set when the daily granularity is on makes this safe at runtime. Strict pyright will probably still flag it. Narrow the value into a local variable after the check.

Reviewer: sonnet-high

### [PASS] Exception handling, locking and transactional structure

Every broad `except Exception` I checked either logs with `logger.exception` and records the failure, or is a process or isolation boundary with a justifying comment.
- `_try_to_store`, `DailySteps.run` and `run_daily_cycle` each log at ERROR and either re-raise or record the failure. `run_daily_cycle` raises the collected errors at the end.
- `store_stock` takes the `(symbol, daily)` lock and reads splits inside one transaction. This keeps stored volume consistent with `store_splits`, which takes the same lock.
- Every caller of `update_data_gaps` now passes `provider`, including `scripts/minute_restore_gaps.py`, `data/gaps/calendar_reconcile.py` and `daily.py`.
- I found no leftover references to the removed `DailyMode`, `_select_daily_mode`, `polygon_daily` or `PolygonDays`.

Reviewer: sonnet-high

### Run Digest

- Response length: 2909 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 597959 / 410893 / 187060 / 11695 / not computed
- Duration: 85.0 s
- Cost: $0.99
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
