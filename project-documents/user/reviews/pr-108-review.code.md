---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 108
  url: https://github.com/manta-digital/trading-data/pull/108
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/108
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: ba07d5599b960edd8f97e968de2bf797d3a9f70c
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817/src/manta_trading/data/adjustment/split_refresh.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817/src/manta_trading/data/adjustment/split_evidence.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817/src/manta_trading/data/acquisition/daemon/runner.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817/src/manta_trading/market/schema/migrations/minute.py"
searches:
  - "grep def eodhd_get in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817/src"
  - "grep def fetch_bulk_splits in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817/src"
  - "grep class ProviderPermanentError|class QuotaBucketUnsetError|class QuotaBucketMisconfiguredError|class ProviderError in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817/src"
  - "grep def _parse_split_ratio in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817/src/manta_trading/data/adjustment/providers/eodhd.py"
  - "grep make_ca_update_fn in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817"
  - "grep run_ca_update|QUOTA_BUCKET_VAR in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817/src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep CREATE TABLE.*instruments|CREATE TABLE.*acquisition_state|CREATE TABLE.*\\bsplits\\b in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817"
  - "grep acquisition_state in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817"
  - "grep delisted_at_eodhd|PRIMARY KEY.*symbol in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817"
  - "grep CREATE TABLE IF NOT EXISTS instruments|ALTER TABLE instruments|instruments_pkey|ON instruments in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817/src/manta_trading/market/schema/migrations"
  - "grep UNIQUE.*instruments|instruments.*UNIQUE|idx_instruments_symbol in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817/src/manta_trading/market/schema"
  - "grep granularity.*CHECK|CHECK.*granularity in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-108-73c9b817/src/manta_trading/market/schema"
turns: 18
promptTokens: 375932
cachedTokens: 315244
cacheWriteTokens: 60674
completionTokens: 10652
durationSeconds: 74.6
costUsd: 0.382472
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "One malformed daily bulk entry disables the whole nightly refresh, and the runner's handler doesn't cover it"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:888"
  - id: F002
    severity: concern
    category: correctness
    summary: "The `splits` health check counts instrument rows, not symbols, and judges a different set than the refresh reads"
    location: "src/manta_trading/cli/commands/health_splits.py:22-32"
  - id: F003
    severity: concern
    category: correctness
    summary: "A listed split whose ratio changed is stored without the price check the PR says applies to every listed split"
    location: "src/manta_trading/data/adjustment/split_refresh.py:127-141"
  - id: F004
    severity: note
    category: performance-resource
    summary: "Recent splits we deliberately keep differ from the daily lists on every run"
    location: "src/manta_trading/data/adjustment/split_refresh.py:108"
  - id: F005
    severity: note
    category: consistency-rot
    summary: "Duplicated URL construction and a production `assert`"
    location: "src/manta_trading/data/adjustment/providers/eodhd.py:55"
  - id: F006
    severity: pass
    category: test-debt
    summary: "Evidence logic, SQL and test coverage"
    location: "src/manta_trading/data/adjustment/split_evidence.py:41-67"
---

# Review: code — PR #108

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 7 findings | $0.3825 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | src/manta_trading/data/acquisition/daemon/runner.py:866 | The runner wiring has no test |

## Findings

### [CONCERN] One malformed daily bulk entry disables the whole nightly refresh, and the runner's handler doesn't cover it

`refresh_splits` first calls `read_changed_symbols`. That makes 30 `fetch_bulk_splits` calls, and they raise `ProviderPermanentError` on a non-list payload, a JSON decode failure or a malformed entry (`bulk_ca.py:101-122`). Nothing in `split_refresh.py` catches this.

`ProviderPermanentError` extends `ProviderError(Exception)`. It is not a `RuntimeError`, so `_refresh_split_history` (`runner.py:888`) doesn't catch it. Its docstring says "a failure is logged and does not stop the pass", which is only true for the listed exceptions.

- **Effect on the refresh:** one bad entry in any of the last 30 daily lists makes the refresh die before it reads a single symbol. That repeats every night until the entry ages out of the 30-day window, so the due-symbol pass stops too.
- **Where the error lands:** it escapes `_run_ca_update` and is caught by the loop's `except Exception` at `runner.py:703`. That handler logs "ca_update_due check failed", which is misleading, and the sentinel has already been advanced.
- **Other uncaught errors:** `_log_ratio` can raise `ValueError` or `ArithmeticError` for a `0/x` or `x/0` split. `parse_splits` accepts those ratios, and `_parse_split_ratio` doesn't reject zero. That error also escapes mid-loop, after earlier symbols were stored.

Either catch `ProviderPermanentError` around the bulk reads in `read_changed_symbols` and fall back to the due-only pass, or add it to the runner's catch. Reject non-positive ratios at parse time or make `_log_ratio` safe.

Reviewer: sonnet-high

### [CONCERN] The `splits` health check counts instrument rows, not symbols, and judges a different set than the refresh reads

`instruments.symbol` is not unique. `idx_instruments_symbol` is a plain index (`minute.py:1221`), and `read_due_symbols` and `read_changed_symbols` both use `SELECT DISTINCT symbol` for that reason. `_WAITING` counts `instruments` rows joined to `acquisition_state`.

- **Overcount:** a symbol with two instrument rows is counted twice in `listed`, `never_read` and `stale`. The detail text says "N listed symbols", so it overstates the counts.
- **Different filters:** the health query excludes delisted rows (`delisted_date IS NULL AND NOT delisted_at_eodhd`). The refresh reads all non-index symbols, delisted ones included (`split_refresh.py:78`).
- **Budget:** delisted symbols therefore use part of the 1,200-a-day budget while the health check ignores them.
- **Join:** the health join filters on granularity but not on provider, unlike every other `acquisition_state` access in this change.

Count `DISTINCT i.symbol` and make the two filters agree. Either both skip delisted symbols or both include them. Add `a.provider = 'eodhd'` to the join.

Reviewer: sonnet-high

### [CONCERN] A listed split whose ratio changed is stored without the price check the PR says applies to every listed split

The PR text says "a listed split is stored unless the prices contradict it". In `store_split_history`, only `new` splits (ex-dates not yet stored) go through `_is_contradicted`. `changed`, where the ex-date is stored but the ratio differs, is upserted unconditionally (`:136-138`, `:141`).

So EODHD can overwrite a stored ratio with one the prices contradict, and no test covers it. Either run the same check on `changed` or document that corrections are trusted. If the second, the PR description and the module docstring (`:14`) need to say so.

Reviewer: sonnet-high

### [NOTE] Recent splits we deliberately keep differ from the daily lists on every run

Within the 30-day window, a stored split that EODHD doesn't list is kept when the prices support it. A listed split that is refused is not stored. Both stay in the symmetric difference `listed ^ stored`. Each such symbol therefore re-reads its full history every night for up to 30 days. That's a small cost and bounded, but the "about 4,200 calls" estimate doesn't include it.

Reviewer: sonnet-high

### [NOTE] Duplicated URL construction and a production `assert`

`splits_url` rebuilds the `/splits/{ticker}` path that `EODHDCorporateActionsProvider.fetch_splits` builds through `_fetch`. The `parse_splits` extraction itself is a good DRY change. Separately, `health_splits.py:68` uses `assert row is not None` for control flow, and `python -O` strips asserts. An aggregate query always returns a row, so this is harmless.

Reviewer: sonnet-high

### [PASS] Evidence logic, SQL and test coverage

I checked the main paths:
- **`is_contradicted`:** the guard `near[0].day < ex_date <= near[-1].day` makes the `next(...)` on line 66 safe, and the jump sign matches the ratio sign.
- **SQL:** all of it is parameterized.
- **Persistence:** each symbol is stored in its own transaction on an autocommit connection.
- **Failures:** per-symbol unreadable answers are logged and skipped, and a status that points to a quota or key problem (non-200/404) raises `RuntimeError` and stops the pass.
- **Tests:** the unit tests use real cases, and the integration tests cover moved dates, late splits, refused splits, a failed symbol and a spent quota.

I did not run the test suite.

Reviewer: sonnet-high

### Run Digest

- Response length: 5752 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 18
- Tokens — prompt / cached / cache write / completion / reasoning: 375932 / 315244 / 60674 / 10652 / not computed
- Duration: 74.6 s
- Cost: $0.38
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
