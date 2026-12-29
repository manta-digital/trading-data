---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 112
  url: https://github.com/manta-digital/trading-data/pull/112
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/112
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: e42eb9280e5276f8861b3a7299c36a181d7178a4
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-112-3cbae4ce/src/manta_trading/data/adjustment/_adjusted.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-112-3cbae4ce/src/manta_trading/market/timescale_daily_db.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-112-3cbae4ce/src/manta_trading/data/adjustment/__init__.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-112-3cbae4ce/test/unit/market/test_timescale_daily_db.py"
searches:
  - "grep _load_snapshot|load_snapshot in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-112-3cbae4ce"
  - "grep adjusted_fn|adjustment import|GRANULARITY_SOURCE|get_daily_data in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-112-3cbae4ce/src"
  - "list_files src/manta_trading/data/adjustment/*.py in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-112-3cbae4ce"
  - "grep def migrated_db in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-112-3cbae4ce/test"
  - "grep Granularity\\.(W1|MO1|Q1)|_PERIODS|DateOffset in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-112-3cbae4ce/src/manta_trading/constants.py"
  - "grep daily_weekly_ohlcv|daily_quarterly_ohlcv in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-112-3cbae4ce/src/manta_trading/market/schema"
  - "grep timescale_daily_db\\.(adjusted_fn|_query)|TimescaleDailyDataDB in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-112-3cbae4ce/test"
turns: 12
promptTokens: 315424
cachedTokens: 263257
cacheWriteTokens: 52153
completionTokens: 9183
durationSeconds: 72.3
costUsd: 0.327827
squadronVersion: 0.26.12
findings:
  - id: F001
    severity: concern
    category: consistency-rot
    summary: "New cross-package imports bypass the adjustment package's public API, and a docstring is now stale"
    location: "src/manta_trading/market/timescale_daily_db.py:22-27"
  - id: F002
    severity: pass
    category: correctness
    summary: "Rebuilt-bar logic is correct and matches the stored rollup bucketing"
    location: "src/manta_trading/data/adjustment/_rollups.py:34-51"
  - id: F003
    severity: note
    category: architectural-decay
    summary: "Ex-date discovery runs twice, with an implicit contract between the two calls"
    location: "src/manta_trading/market/timescale_daily_db.py:139"
  - id: F004
    severity: note
    category: consistency-rot
    summary: "Duplicated constants"
    location: "src/manta_trading/data/adjustment/_rollups.py:21,31"
  - id: F005
    severity: note
    category: type-contract-debt
    summary: "Stale `type: ignore` in the new test"
    location: "test/unit/data/adjustment/test_adjusted_rollups.py:107"
---

# Review: code — PR #112

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 6 findings | $0.3278 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | test/integration/test_adjusted_rollup_bars.py | The "daily bars read only when needed" behavior has no test |

## Findings

### [CONCERN] New cross-package imports bypass the adjustment package's public API, and a docstring is now stale

Every other caller imports from `manta_trading.data.adjustment` (`adjusted`, `symbol_calendar_zone`), as in `session_bars.py:23` and `timescale_minute_db.py:27-28`. The market layer now imports `load_snapshot` from the private module `_adjusted` and three functions from the private module `_rollups`. `load_snapshot` lost its underscore but is not exported from `data/adjustment/__init__.py`. That leaves a public-looking name in a private module, imported across packages. Its docstring (`_adjusted.py:160-163`) still says "this loader is private to the read path", which is no longer accurate. `adjusted_rollup`, `periods_with_ex_date` and `period_end` should be exported through `__init__.py` (and `__all__`). Alternatively, the snapshot-plus-rollup orchestration in `_adjust_rollup` could move into the adjustment package, so the DB layer needs only one public entry point. The package docstring in `__init__.py` should also mention `_rollups`.

Reviewer: sonnet-high

### [PASS] Rebuilt-bar logic is correct and matches the stored rollup bucketing

I checked the period boundaries against the cagg definitions in `src/manta_trading/market/schema/migrations/minute.py`. `time_bucket('1 week')` starts on Monday, and `'3 months'` starts in Jan, Apr, Jul and Oct. These match `DateOffset(weeks=1)`, `months=1` and `months=3`. In `periods_with_ex_date`, `searchsorted` (left) gives the last start strictly before the ex-date. An ex-date equal to a period start is correctly excluded, and the `< period_end` check drops ex-dates that fall in a gap. When there are no corporate actions, `adjusted` returns the same object and `starts` is empty, so the early return does not hand back a mutated frame. I worked through the integration-test expectations by hand for all three granularities (for example, monthly gives 100/110/99/103) and they are consistent.

Reviewer: sonnet-high

### [NOTE] Ex-date discovery runs twice, with an implicit contract between the two calls

`periods_with_ex_date` is called in `_adjust_rollup` to size the daily query and again inside `adjusted_rollup` (`_rollups.py:75`). `adjusted_rollup` relies on the caller having fetched daily bars for exactly those periods. If the two calls ever diverge, the failure is a `ValueError` at runtime. Passing the already-computed `starts` into `adjusted_rollup`, or having it return what it needs, would remove the duplication. The `daily = bars.iloc[:0]` placeholder is also a little opaque.

Reviewer: sonnet-high

### [NOTE] Duplicated constants

`_UTC` is redefined here and in `timescale_daily_db.py:32`. `_PRICES` duplicates the `("open", "high", "low", "close")` tuple hard-coded in `_adjusted.py:68`. Defining each once would follow the "one definition" rule.

Reviewer: sonnet-high

### [NOTE] Stale `type: ignore` in the new test

`adjusted()` now accepts `conn: psycopg.Connection | None`, so `# type: ignore[arg-type]` on the call that passes `None` is unnecessary. It may be flagged under strict pyright or mypy with `warn_unused_ignores`. Removing it keeps the strict-typing rule honest.

Reviewer: sonnet-high

### Run Digest

- Response length: 3735 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 315424 / 263257 / 52153 / 9183 / not computed
- Duration: 72.3 s
- Cost: $0.33
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
