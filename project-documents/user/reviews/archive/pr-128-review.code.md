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
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/128
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20270101
dateUpdated: 20270101
reviewedSha: 9da3ff568b2c914f691f65232f840c4bfe9df344
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-128-0f44bc75/src/manta_trading/data/gaps/calendar_reconcile.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-128-0f44bc75/src/manta_trading/data/acquisition/daemon/market_days.py"
searches:
  - "grep polygon_daily|PolygonDays|MarketDayError|DailyMode|_select_daily_mode|_run_steady_state_cycle|_insert_daily_bars|_fetch_session_dates|runner import .*CA_UPDATE_SENTINEL in ."
  - "grep update_data_gaps\\( in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-128-0f44bc75/src"
  - "grep update_data_gaps\\( in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-128-0f44bc75/scripts"
turns: 6
promptTokens: 573803
cachedTokens: 381187
cacheWriteTokens: 192610
completionTokens: 8460
durationSeconds: 64.9
costUsd: 0.969427
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A pass where only already-answered sessions fail raises a ValueError for every stock"
    location: "src/manta_trading/data/acquisition/daemon/market_days.py:142"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "`--dry-run` silently falls back to an empty database URL"
    location: "scripts/cutover_195_prices.py:dry_run"
  - id: F003
    severity: concern
    category: consistency-rot
    summary: "Migration SQL hard-codes the calendar id and other comparison values"
    location: "src/manta_trading/market/schema/daily_sources_sql.py:60"
  - id: F004
    severity: note
    category: type-contract-debt
    summary: "The default `open_polygon` makes the daily cycle receive `None`"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:_daily_pass"
  - id: F005
    severity: note
    category: correctness
    summary: "Stored volume is rescaled with rounding at each change"
    location: "src/manta_trading/data/adjustment/split_store.py:_rescale"
  - id: F006
    severity: pass
    category: other
    summary: "Other areas checked"
    location: "src/manta_trading/data/polygon_session.py"
---

# Review: code — PR #128

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 7 findings | $0.9694 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | architectural-decay | CONCERN | scripts/cutover_195_common.py | Several new files are over the size guideline |

## Findings

### [CONCERN] A pass where only already-answered sessions fail raises a ValueError for every stock

`store_sessions` treats a read as usable when `answers`, `failed` or `failed_again` is non-empty. It then calls `store_answers`, which calls `store_stock` for every stock.

`store_stock` computes `newest = max(read.answers, default=max(read.failed, default=None))`. It raises `ValueError("no session was read")` when `answers` and `failed` are both empty.

That state occurs on a quiet night. Every trailing session is already answered, so none is owed, and Polygon is down or throttled for all of them. Each read then lands in `failed_again`.

The result is roughly 12k stocks each taking a pool connection, a transaction and an advisory lock. Each one logs a full traceback through the blanket `except Exception` in `_try_to_store`. Every stock is then reported as `not_stored` and `TRANSIENT_FAILURE`. The run is still recorded as failed through `raise_if_failed`, so the real cause is buried in noise.

The repeat failure is meant to leave what was stored untouched. The tests only cover `failed_again` together with answers (`test_a_failed_repeat_leaves_what_the_first_answer_said`), so this case is uncovered.

Fix: when `answers` and `failed` are both empty in `store_sessions`, return a report that carries `failed` and stores nothing. Add a test for that case.

Reviewer: sonnet-high

### [CONCERN] `--dry-run` silently falls back to an empty database URL

`url = str(Settings().timescale_db_url or "")` turns a missing `MT_TIMESCALE_DB_URL` into `""`. `psycopg.connect("")` then resolves the target from libpq environment variables (`PGHOST`, `PGDATABASE` and so on). That is the silent-fallback pattern the rules forbid, and it points a production tool at an unintended database.

The `step_*` functions and `market_day.py` fail explicitly when the URL is unset. Raise the same way here.

Reviewer: sonnet-high

### [CONCERN] Migration SQL hard-codes the calendar id and other comparison values

`_session_reads_sql` writes `calendar_id = 'NYSE'` three times. `US_EQUITY_CALENDAR_ID` already exists in constants and is used by every other new module in this PR (`session_work.py`, `market_day.py`, `health_daily_sources.py`).

`'daily'` and `'eodhd'` are also written as literals in `step_give_back` (`scripts/cutover_195_prices.py`) and in the SQL of `session_work.py`. Other new code already builds these from `CycleGranularity` and `ProviderType`. The rules say a comparison value is defined once. Interpolate the constants instead.

Reviewer: sonnet-high

### [NOTE] The default `open_polygon` makes the daily cycle receive `None`

`Runner(open_polygon=nullcontext)` yields `None` as the Polygon client. `run_daily_cycle(polygon=...)` and the price check would fail with an `AttributeError` only when they first call `.read`. `daemon_run` always wires a real session and the tests pass fakes, so nothing breaks today. Requiring the argument, or failing at construction when daily is enabled without it, would make the contract explicit.

Reviewer: sonnet-high

### [NOTE] Stored volume is rescaled with rounding at each change

Each split change rounds `volume` to an integer, so adding and then removing a split can drift by up to half the ratio. The tests acknowledge this (`test_a_reverse_split_added_and_removed_is_off_by_the_rounding_only`). It is acceptable for now, but repeated corrections against compressed history would compound it.

Reviewer: sonnet-high

### [PASS] Other areas checked

- `update_data_gaps` now requires `provider`. All three src callers and `scripts/minute_restore_gaps.py` were updated.
- No references remain to the removed `polygon_daily`, `DailyMode`, `_select_daily_mode` or `_insert_daily_bars`.
- `DailySteps` and `_daily_pass` log with `logger.exception` and keep the failure's text out of the pass row. The cutover boundary handlers are justified in comments.
- `polygon_session` uses a session advisory lock that ends with its connection.
- New SQL is parameterized. The f-strings only interpolate module constants.
- No secrets are committed.

Reviewer: sonnet-high

### Run Digest

- Response length: 4632 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 6
- Tokens — prompt / cached / cache write / completion / reasoning: 573803 / 381187 / 192610 / 8460 / not computed
- Duration: 64.9 s
- Cost: $0.97
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
