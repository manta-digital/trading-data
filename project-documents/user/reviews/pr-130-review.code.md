---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 130
  url: https://github.com/manta-digital/trading-data/pull/130
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/130
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20270101
dateUpdated: 20270101
reviewedSha: 6caf87ddee35e11c229703be385f273ed23e278b
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-130-7b092342/scripts/check_195_daily_holes.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-130-7b092342/scripts/cutover_195_hole_fill.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-130-7b092342/src/manta_trading/data/acquisition/daemon/daily_bars.py"
searches:
  - "grep HOLES|class Name in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-130-7b092342/scripts/cutover_195_common.py"
  - "grep def former_holder_end|def insert_daily_bars|def volume_factor|def read_splits in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-130-7b092342/src"
  - "grep def (_gap_rows|group_sessions_into_ranges|fetch_session_dates|_date_to_utc|_fetch_stored_timestamps) in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-130-7b092342/src/manta_trading/data/gaps"
  - "grep class Run|_installed_commit|def cut_over|def refresh_rollups|def stamped|_STAMP = in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-130-7b092342/scripts/cutover_195_common.py"
  - "grep os\\.environ|Path\\(\\\"/data|BACKUPS in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-130-7b092342/scripts/check_195_daily_holes.py"
  - "grep ^(FIRST_TRADED_DAY|ALPACA_SYMBOLS_PER_REQUEST|US_EQUITY_CALENDAR_ID|DAEMON_LOCK_TIMEOUT)\\b|def (new_york_today|to_alpaca_symbol)|class (TradedBars|CycleGranularity|FetchStatus)\\b in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-130-7b092342/src"
  - "grep class TradedBars\\b in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-130-7b092342/scripts"
  - "grep return Comparison\\( in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-130-7b092342/src/manta_trading/data/adjustment/price_level.py"
turns: 13
promptTokens: 311264
cachedTokens: 257591
cacheWriteTokens: 53663
completionTokens: 8799
durationSeconds: 63.4
costUsd: 0.331361
squadronVersion: 0.26.18
findings:
  - id: F001
    severity: concern
    category: consistency-rot
    summary: "`ruff format` will likely reformat `compare_bars`"
    location: "src/manta_trading/data/adjustment/price_level.py:89-91"
  - id: F002
    severity: concern
    category: consistency-rot
    summary: "`step_check` fills `run` as a side effect hidden inside an f-string"
    location: "scripts/cutover_195_hole_fill.py:66"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "`min(sessions)` raises a bare `ValueError` if the calendar table is empty"
    location: "scripts/check_195_daily_holes.py:164"
  - id: F004
    severity: note
    category: performance-resource
    summary: "Per-symbol `former_holder_end` query"
    location: "scripts/check_195_daily_holes.py:174"
  - id: F005
    severity: note
    category: consistency-rot
    summary: "Trivial public wrapper for a private import"
    location: "scripts/cutover_195_common.py:295"
  - id: F006
    severity: pass
    category: test-debt
    summary: "Tests cover the new behaviour"
    location: "test/integration/test_195_daily_holes.py"
---

# Review: code — PR #130

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 7 findings | $0.3314 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | architectural-decay | CONCERN | scripts/cutover_195_hole_fill.py:76 | plan.json format is parsed in two places, and the schema lives in the script |

## Findings

### [CONCERN] `ruff format` will likely reformat `compare_bars`

The `return Comparison(...)` call is split over three lines with no trailing comma. Joined, it is about 86 characters, inside the 88-character limit. `ruff format --check` would probably rewrite it to one line and fail a format gate. Collapse it to `return Comparison(real, level, factor, _same_company(stored, real, level, factor))`, or run `ruff format`.

Reviewer: sonnet-high

### [CONCERN] `step_check` fills `run` as a side effect hidden inside an f-string

`_read_file(run)` validates the report path and sets `run.lines`, `run.compared` and `run.last`. Its return value, the left-out lines, exists only to be counted in a note. The check step therefore does all its loading inside `len(_read_file(run))`. Call it on its own line, for example `left_out = _read_file(run)`, or split it into a load function and a count. That makes the mutation visible. It also stops the function from both validating and mutating `run`.

Reviewer: sonnet-high

### [CONCERN] `min(sessions)` raises a bare `ValueError` if the calendar table is empty

`calendar_begins = min(sessions)` fails with "min() arg is an empty sequence" if `trading_sessions` has no NYSE rows up to `last`. `report()` does not catch `ValueError`, so the run ends with a traceback rather than the `FAIL: ...; the same command goes on from here` message. `make_plan` already raises `common.StepFailed` for a missing Polygon read. Do the same here, for example `if not sessions: raise common.StepFailed("no NYSE sessions are stored")`.

Reviewer: sonnet-high

### [NOTE] Per-symbol `former_holder_end` query

`former_holder_end` runs one query per symbol inside the batch loop. This is a one-off, read-only report, so the cost is acceptable. If the report is rerun often, read the former-holder end dates for the whole batch in one query, as `_read_ends` does.

Reviewer: sonnet-high

### [NOTE] Trivial public wrapper for a private import

`installed_commit()` only forwards to `_installed_commit`, which is imported from `cutover_common` at line 33. Re-exporting it under the public name (`installed_commit as installed_commit`) would do the same job without an extra function.

Reviewer: sonnet-high

### [PASS] Tests cover the new behaviour

The unit tests pin the pause boundary at exactly 90 and 91 days, and cover a missing day with no trades or no session and the no-stored-bars case. The integration tests cover:
- the former-holder exclusion
- the pre-calendar years
- a refusal from Alpaca
- a kill at two points
- resume producing a byte-identical file
- idempotent fill
- split-adjusted volume
- a never-changed stored bar
- settling of `UNKNOWN` gap rows only inside the compared span

The tests run on throwaway databases, and the new Alpaca-client test setup patches `common.alpaca_client`. Nothing reads the production URL.

Reviewer: sonnet-high

### Run Digest

- Response length: 3436 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 13
- Tokens — prompt / cached / cache write / completion / reasoning: 311264 / 257591 / 53663 / 8799 / not computed
- Duration: 63.4 s
- Cost: $0.33
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
