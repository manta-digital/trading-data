---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: manta-digital
  repository: trading-data
  number: 102
  url: https://github.com/manta-digital/trading-data/pull/102
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/manta-digital/trading-data/pull/102
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: b7e749b2ed3c927f71db82760421d592efa4d919
injected: []
filesRead:
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/src/manta_trading/data/kalshi/historical_archive.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/scripts/cutover_common.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/test/unit/data/kalshi/test_fixtures.py"
  - "/home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/src/manta_trading/data/kalshi/trade_status.py"
searches:
  - "grep def hold_timer|def release_timer|def env_value|def out|ENV_FILE in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/scripts"
  - "grep def get_historical_markets|def get_historical_trades in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/src"
  - "list_files **/cutover_common.py in ."
  - "grep class TradesQuery|class MarketsQuery in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/src"
  - "grep def open_kalshi_run|class KalshiRun in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/src"
  - "grep def ingest_markets|def epoch in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/src"
  - "grep get_historical_trades|_store_tape|min_ts= in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/src/manta_trading/data/kalshi"
  - "grep CATALOG_JOIN|def selection_sql|def trades_filter_sql|volume_fp in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/src/manta_trading/data/kalshi"
  - "grep HISTORICAL_ARCHIVE_STOP_MARGIN|ARCHIVE_STOP_BEFORE|_settled_before_stop|stop rule in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f"
  - "grep \\[tool\\.pyright\\]|include|typeCheckingMode|\\[tool\\.ruff in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/pyproject.toml"
  - "grep archive_page|def add_archive_page in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/test/kalshi_support/fake_historical_source.py"
  - "grep env_file|env_prefix|def collection_rule|kalshi_trades_excluded_categories in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/src/manta_trading/config.py"
  - "grep os\\.environ\\[|use_production|PRODUCTION_KEYS in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/scripts"
  - "grep env_file|env_prefix|class Settings in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/src/manta_trading"
  - "grep env_file=|model_config|SettingsConfigDict in /home/manta/.config/squadron/worktrees/github.com-manta-digital-trading-data-102-26a8b99f/src/manta_trading/config"
turns: 20
promptTokens: 627617
cachedTokens: 544739
cacheWriteTokens: 82860
completionTokens: 11190
durationSeconds: 81.1
costUsd: 0.499568
squadronVersion: 0.26.8
findings:
  - id: F001
    severity: concern
    category: security-hygiene
    summary: "Production script can silently fall back to the checkout's `.env` database"
    location: "scripts/backfill_kalshi_archive.py:78-84"
  - id: F002
    severity: concern
    category: type-contract-debt
    summary: "Backfill's source and repository parameters are typed as `Any`"
    location: "src/manta_trading/data/kalshi/archive_backfill.py:62-66"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "Skipped markets are not reported in the exit code, and a repeat never retries them"
    location: "src/manta_trading/data/kalshi/archive_backfill.py:117"
  - id: F004
    severity: note
    category: correctness
    summary: "Stale cursor file is accepted without the cursor check"
    location: "scripts/backfill_kalshi_archive.py:93-97"
  - id: F005
    severity: note
    category: correctness
    summary: "`markets_with_trades` counts every market whose tape was walked"
    location: "src/manta_trading/data/kalshi/archive_backfill.py:150"
  - id: F006
    severity: note
    category: documentation-drift
    summary: "Test and fake docs still describe the old stop rule and settlement order"
    location: "test/unit/data/kalshi/test_fixtures.py:408-414"
  - id: F007
    severity: pass
    category: correctness
    summary: "Archive walk now ends only at the archive's end"
    location: "src/manta_trading/data/kalshi/historical_archive.py:105-110"
  - id: F008
    severity: pass
    category: test-debt
    summary: "Backfill resume and write ordering is sound"
    location: "src/manta_trading/data/kalshi/archive_backfill.py:92-125"
---

# Review: code — PR #102

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-5 | ok | 8 findings | $0.4996 |

## Findings

### [CONCERN] Production script can silently fall back to the checkout's `.env` database

`use_production_settings` copies only the lines it recognises from `/etc/manta-trading.env` into `os.environ`, then builds `Settings()`. `Settings` also reads the checkout's own `.env` (`src/manta_trading/config/__init__.py:108-111`). That produces two silent fallbacks:
- **Wrong database.** The key is taken with `line.partition("=")[0].strip()`, so a line written as `export MT_TIMESCALE_DB_URL=...` yields the key `export MT_TIMESCALE_DB_URL` and is skipped. `env_value` in `scripts/cutover_common.py:241` does handle `export`, so the two disagree. Nothing checks that `MT_TIMESCALE_DB_URL` was loaded. If it was skipped, or is absent from the production file, `Settings()` uses the checkout's `.env` URL. The script then writes to whatever database that names, while its docstring says it writes to production.
- **Wrong collection rule.** Any `MT_KALSHI_COLLECTION_*` or `MT_KALSHI_TRADES_EXCLUDED_CATEGORIES` key missing from the production file is silently taken from the checkout's `.env`. `tape_tickers` and `write_page` then apply a different rule from production's.

The other cutover scripts already guard against this with `verify_same_database` (`scripts/cutover_common.py:298`). Parse keys with the same leniency as `env_value`. Fail if `MT_TIMESCALE_DB_URL` is not in the production file. Print the target database name before any write. This follows the core rule against silent fallback values and the one-value-one-source rule.

Reviewer: sonnet-high

### [CONCERN] Backfill's source and repository parameters are typed as `Any`

`source: KalshiClient | Any`, `trades: TradeRepository | Any` and `catalog: CatalogRepository | Any` all collapse to `Any`, so the type checker verifies nothing about them. The `HistoricalSource` protocol (`historical_types.py:43-53`) was not extended with `series_ticker` on `get_historical_markets`, or with `ticker` and an optional `max_ts` on `get_historical_trades`. Instead the test fakes (`fake_historical_source.py`, `fake_trade_source.py`) were widened to match the call sites. If the real client's signature drifts, the fakes and the tests would still pass. Extend the protocols, or add a small protocol for what the backfill needs, and type the parameters with it.

Reviewer: sonnet-high

### [CONCERN] Skipped markets are not reported in the exit code, and a repeat never retries them

`CatalogSync.ingest_markets` drops a market whose parent event is unavailable and records it as an item error (`sync.py:285-289`). `tape_tickers` only returns stored markets, so that market's trades are never fetched either. The backfill moves the saved cursor past the page regardless. `result.item_errors` is copied only on normal completion, so an aborted run loses it. The script prints `job.result` and exits 0 even when markets were skipped. A repeat from `--cursor-file` resumes after those pages and so never retries them. For a one-time repair, at least log each item error when it happens and exit non-zero (or print an explicit count) when `item_errors` is non-empty. The skipped pages need to be recoverable with `--series`.

Reviewer: sonnet-high

### [NOTE] Stale cursor file is accepted without the cursor check

When `--cursor-file` exists, `resume_at` is used and `check_cursor` is skipped. The saved cursor is not tied to the `--created-before` day it came from. A leftover file from an earlier run with a different day silently continues from the old position and ignores the new argument. Record the day alongside the cursor, or at least log which cursor and date it resumes from.

Reviewer: sonnet-high

### [NOTE] `markets_with_trades` counts every market whose tape was walked

`self.result.markets_with_trades += 1` runs after the page loop for every selected ticker, including ones whose tape returned no trades. The name overstates what it counts. The test only uses markets that do have trades, so it would not catch this. Count a market only when `counts.fetched` was non-zero for it, or rename the field.

Reviewer: sonnet-high

### [NOTE] Test and fake docs still describe the old stop rule and settlement order

The test `test_archive_page_is_served_coarsely_newest_first` has a docstring saying "Decision 9's stop rule reads the page's settlement order". That rule is gone. The assertion on settlement order (`stamps[0] > stamps[-1]`) also conflicts with the new `client.py` docstring ("settlement instants are in no order"). Two smaller drifts remain:
- `test/unit/data/kalshi/test_constants.py` keeps the test name `test_stop_margin_is_positive` for the renamed `HISTORICAL_ARCHIVE_SETTLED_MARGIN`.
- The `archive_queries` comment in `test/kalshi_support/fake_historical_source.py:54` still lists only `cursor`, `limit` and `mve_filter`, but now `series_ticker` is recorded too.

Reviewer: sonnet-high

### [PASS] Archive walk now ends only at the archive's end

`done = not page.cursor` replaces the settlement-based stop. Markets settled before the floor are filtered out by `settled_in_range` before ingest, and markets with no settlement instant are kept. `_oldest` now reads `created_time`, which matches the order the archive is actually served in. `test_a_page_of_old_settlements_does_not_end_the_walk` reproduces the production failure.

Reviewer: sonnet-high

### [PASS] Backfill resume and write ordering is sound

The next cursor is saved only after a page's markets and trades are stored. Trade writes take a lock and a transaction per page, and the `TaskGroup` failure path is covered by `test_a_failed_page_is_not_saved_and_a_repeat_completes_it`. `tape_tickers` reuses `selection_sql` and `trades_filter_sql`, so it follows the same rule as the write path, and the integration test covers it against a real database.

Reviewer: sonnet-high

### Run Digest

- Response length: 6115 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 20
- Tokens — prompt / cached / cache write / completion / reasoning: 627617 / 544739 / 82860 / 11190 / not computed
- Duration: 81.1 s
- Cost: $0.50
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
