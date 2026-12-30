---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 118
  url: https://github.com/manta-digital/trading-data/pull/118
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, shell.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/118
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: 610820840fa3ed008eee23b20b60e4bb4aa88893
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-118-13a718c8/src/manta_trading/data/acquisition/daemon/runner.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-118-13a718c8/src/manta_trading/market/schema/migrations/minute.py"
searches:
  - "grep def read_session_windows|def read_symbol_volumes|class SessionWindow in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-118-13a718c8/src/manta_trading/data/quality/minute_volume.py"
  - "grep make_price_check_fn|_run_price_check|price_check_fn in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-118-13a718c8/src"
  - "grep migration 07|080|079 in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-118-13a718c8/src/manta_trading/market/schema"
  - "grep chain_ends_at|079|MIN_SYMBOLS|class ExceptionGroup in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-118-13a718c8/src/manta_trading/data/adjustment/price_check.py"
  - "grep def _daily_time in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-118-13a718c8/src/manta_trading/data/quality/minute_volume.py"
  - "grep def test_minute_volume_limit_sits_between_its_measurements in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-118-13a718c8/test/unit/test_constants.py"
turns: 10
promptTokens: 319720
cachedTokens: 266843
cacheWriteTokens: 52865
completionTokens: 4737
durationSeconds: 42.3
costUsd: 0.288333
squadronVersion: 0.26.14
findings:
  - id: F001
    severity: concern
    category: consistency-rot
    summary: "Import out of order in the minute migrations module"
    location: "src/manta_trading/market/schema/migrations/minute.py:69"
  - id: F002
    severity: note
    category: architectural-decay
    summary: "Daily-bar timestamp logic duplicated"
    location: "src/manta_trading/data/quality/accuracy.py:285"
  - id: F003
    severity: note
    category: error-handling-observability
    summary: "Missing session window crashes the whole nightly check"
    location: "src/manta_trading/data/quality/accuracy.py:197"
  - id: F004
    severity: note
    category: documentation-drift
    summary: "Shell awk filter lacks a sample-input comment"
    location: "scripts/claude_backup_alert.sh:23"
  - id: F005
    severity: pass
    category: test-debt
    summary: "Test coverage and exception handling"
    location: "test/integration/test_accuracy_check.py"
---

# Review: code — PR #118

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 6 findings | $0.2883 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | documentation-drift | CONCERN | src/manta_trading/market/schema/session_accuracy_sql.py:1 | Docstring names the wrong migration |

## Findings

### [CONCERN] Import out of order in the minute migrations module

The new `session_accuracy_sql` import sits before `rename_symbol_rollups_sql` (lines 69–72). Sorted order puts `rename_symbol_rollups_sql` first. The project requires ruff's `I` rule, so `ruff check` will flag this. The pre-commit hook and CI will fail on it, and `ruff check --fix` corrects it. Move the import to after `rename_symbol_rollups_sql`, and keep it before `seed_calendar`.

Reviewer: sonnet-high

### [NOTE] Daily-bar timestamp logic duplicated

`_read_pairs` builds `datetime.combine(window.session, time(0), tzinfo=UTC)`. This duplicates `_daily_time` in `minute_volume.py:307`, which is private. If the daily bars' storage convention changes, the volume check and the price check could drift apart. Export one shared helper, for example a public `daily_bar_time`, and use it in both places.

Reviewer: sonnet-high

### [NOTE] Missing session window crashes the whole nightly check

`(window,) = read_session_windows(conn, session, session)` raises `ValueError` if the calendar has no row for a loaded session. A missing bound raises `SessionWindowError` instead. Either one aborts `check_accuracy`, so every later due session goes unchecked that night. The caller, `runner._check_prices`, logs the error and continues. The `accuracy check` health row will fail after 3 days, so the failure is visible. Still, one bad calendar row blocks all newer sessions. Consider skipping the session with a logged error.

Reviewer: sonnet-high

### [NOTE] Shell awk filter lacks a sample-input comment

The shell rules ask for a sample input → output comment on `awk` that goes beyond a single substitution. The `failing_checks` comment explains the intent but gives no sample of the journal lines it handles. The new tests in `test_claude_backup_alert.py` cover the behaviour well. Adding a short sample to the comment would meet the rule.

Reviewer: sonnet-high

### [PASS] Test coverage and exception handling

Each new unit has tests alongside it:
- **Quotes client:** paging, the quote in force before the minute, and a refusal raising an error.
- **Distance math:** includes the closing-auction case.
- **Health verdicts:** the boundary cases at each limit.
- **Check run:** ordering, the budget and stop conditions, and no result stored when quotes fail.
- **Alert hook:** the failing-row filter, the last-finished-run logic, and a stalled health unit.

The `except*` in `_judge_bars` catches specific exception types and re-raises as `QuotesError` with the cause chained. It does not swallow anything. The constants are defined once with their measurements documented. The migration is idempotent and guards the role grant.

Reviewer: sonnet-high

### Run Digest

- Response length: 3252 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 10
- Tokens — prompt / cached / cache write / completion / reasoning: 319720 / 266843 / 52865 / 4737 / not computed
- Duration: 42.3 s
- Cost: $0.29
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
