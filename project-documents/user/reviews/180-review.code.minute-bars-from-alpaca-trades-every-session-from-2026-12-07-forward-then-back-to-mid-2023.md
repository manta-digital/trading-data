---
docType: review
layer: project
reviewType: code
slice: minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023
projectRules: [general.md, python.md, shell.md, sql.md, testing.md]
project: trading-data
verdict: PASS
verdictSource: derived
sourceDocument: project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: c92c65d33b2b3f13378770a42e06a1537b5b4ead
reviewedBlob: 8aa13c1a4dcd4f1d83b218aee4203584a19f936d
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/manta_trading/data/acquisition/alpaca_minutes/loader.py"
  - "src/manta_trading/data/acquisition/alpaca_minutes/publish.py"
  - "src/manta_trading/data/historical_minute/alpaca_trades.py"
  - "scripts/cutover_180_alpaca_minutes.py"
  - "src/manta_trading/data/acquisition/daemon/minute_pass.py"
  - "src/manta_trading/data/quality/off_tape_store.py"
  - "src/manta_trading/data/acquisition/alpaca_minutes/ledger.py"
  - "src/manta_trading/data/acquisition/alpaca_minutes/pull.py"
  - "src/manta_trading/data/acquisition/alpaca_minutes/plan.py"
  - "deploy/lib/env_add_keys.sh"
  - "deploy/lib/service_env.sh"
  - "deploy/systemd/mt-minute-pass.service"
  - ".env_sample"
searches:
  - "list_files src/manta_trading/data/acquisition/alpaca_minutes/*.py in /home/manta/source/repos/manta/trading-data-180"
  - "list_files src/manta_trading/data/historical_minute/*.py in /home/manta/source/repos/manta/trading-data-180"
  - "list_files scripts/cutover_180*.py in /home/manta/source/repos/manta/trading-data-180"
  - "grep os\\.environ|os\\.getenv|except Exception|except:|noqa|type: ignore|pyright: ignore in /home/manta/source/repos/manta/trading-data-180/src"
  - "grep os\\.environ|os\\.getenv|except Exception|except:|noqa|DROP |TRUNCATE|DELETE FROM in /home/manta/source/repos/manta/trading-data-180/scripts"
  - "grep eodhd_type in /home/manta/source/repos/manta/trading-data-180/src/manta_trading/market/schema"
  - "grep ALPACA_|MINUTE_LOAD_ in /home/manta/source/repos/manta/trading-data-180/src/manta_trading/constants.py"
  - "grep alpaca|REMOVED_SETTINGS|def reject_removed_settings in /home/manta/source/repos/manta/trading-data-180/src/manta_trading/config/__init__.py"
  - "grep Alpaca|ALPACA in /home/manta/source/repos/manta/trading-data-180/.env_sample"
  - "grep ALPACA|Alpaca in /home/manta/source/repos/manta/trading-data-180/deploy/manta-trading.env.example"
turns: 24
promptTokens: 576568
cachedTokens: 501497
cacheWriteTokens: 75051
completionTokens: 6919
durationSeconds: 49.5
costUsd: 0.420472
runId: run-20261226-p6-dd8ffa5e
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: note
    category: error-handling-observability
    summary: "Exception handler in `_run_due` can mask the original failure"
    location: "src/manta_trading/data/acquisition/daemon/minute_pass.py:92-100"
  - id: F002
    severity: note
    category: consistency-rot
    summary: "Hard-coded date repeated in docstrings"
    location: "src/manta_trading/data/acquisition/alpaca_minutes/loader.py:3"
  - id: F003
    severity: note
    category: other
    summary: "Placeholder default for `pass_started`"
    location: "scripts/cutover_180_alpaca_minutes.py:127"
  - id: F004
    severity: pass
    category: correctness
    summary: "Loader, publish and pull flow"
    location: "src/manta_trading/data/acquisition/alpaca_minutes/loader.py#_load"
  - id: F005
    severity: pass
    category: other
    summary: "Shell libraries follow the shell rules"
    location: "deploy/lib/env_add_keys.sh"
---

# Review: code — slice 180

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 7 findings | $0.4205 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | documentation-drift | CONCERN | .env_sample:55-59 | Alpaca credential docs still describe a comparison-only source |

## Outside the change

Verdict before these findings were moved: CONCERNS.

| Reason | Severity | Category | Location | Title |
|---|---|---|---|---|
| pre-existing | CONCERN | type-contract-debt | src/manta_trading/config/__init__.py:161-162 | Alpaca credentials are optional in Settings, so a missing key fails late |

## Findings

### [NOTE] Exception handler in `_run_due` can mask the original failure

The `except Exception` block calls `self._close(run_id or self._open(None), ...)` before `raise`. If `_open` or `_close` raises, for example when the database is the cause of the original error, the new exception replaces the original and the root cause is lost from the traceback. `run()` logs whatever arrives. Wrapping the recorder calls so the original error is always logged first would keep the diagnosis. This is not wrong today.

Reviewer: sonnet-high

### [NOTE] Hard-coded date repeated in docstrings

"2026-12-07" appears in the docstrings of `loader.py`, `publish.py`, `ledger.py` and the cutover script, while the value lives in `ALPACA_LIVE_FIRST_SESSION` (`constants.py:1704`). The code uses the constant, so this is only a drift risk in prose. Refer to the constant by name in the docstrings.

Reviewer: sonnet-high

### [NOTE] Placeholder default for `pass_started`

`pass_started` defaults to `datetime.max.replace(tzinfo=UTC)`. This is an obviously-placeholder value, which the "no silent fallbacks" rule allows. It is also safe, because a comparison against it will not match any real load. Leave it as is.

Reviewer: sonnet-high

### [PASS] Loader, publish and pull flow

The retry loop is bounded by `MINUTE_LOAD_MAX_PUBLISH_TRIES` with a `for`/`else` that raises, so `result` cannot be used unbound. A stop request is checked before each publish. Publishes run in one transaction under `run.stop.cancels`. `pull_session` checks that the connection is idle and in autocommit before making any request. Batches are staged atomically, so a stop resumes cleanly. SQL is parameterized. The one f-string table name in `ledger.clear_staging` comes from a fixed tuple and carries a justified `noqa`.

Reviewer: sonnet-high

### [PASS] Shell libraries follow the shell rules

These are sourced libraries, so `set -euo pipefail` correctly belongs to the caller. Variables are quoted and declared `local`. Temporary files come from `mktemp` with a `RETURN` trap and an atomic `mv`, with mode 0600 set before the move. No `sed` or `awk` edits the env values. The `shellcheck disable` carries a reason. The `*_KEYS` lists are documented as mirrored from Python, with a test holding them together.

Reviewer: sonnet-high

### Run Digest

- Response length: 3526 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 24
- Tokens — prompt / cached / cache write / completion / reasoning: 576568 / 501497 / 75051 / 6919 / not computed
- Duration: 49.5 s
- Cost: $0.42
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
