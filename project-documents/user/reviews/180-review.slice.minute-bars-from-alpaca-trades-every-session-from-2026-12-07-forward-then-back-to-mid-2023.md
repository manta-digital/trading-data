---
docType: review
layer: project
reviewType: slice
slice: minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023
conventionsSource: none
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: c3aec8d11d3b54168adc9c383e80549bd69d5daf
reviewedBlob: bf95ac08d43fb6604d0ae1a65c7596f518f5c333
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 74
injected:
  - key: input
    path: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md"
    chars: 33799
    sha256: f13367378e7576249bfc6fc531f5670b34873dd69f4e47e76ffe27d564d43034
    whole: true
  - key: against
    path: "project-documents/user/architecture/140-arch.data-quality-operations.md"
    chars: 102528
    sha256: 124daa109ed72fa214b688d8a0def189f72bb4032efd8c76d87c15f9178c51f6
    whole: true
filesRead:
  - "src/manta_trading/data/historical_minute/alpaca_trades.py"
  - "src/manta_trading/data/locking.py"
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "src/manta_trading/api/http_retry.py"
  - "src/manta_trading/cli/commands/data.py"
  - "src/manta_trading/data/quality/minute_volume.py"
  - "src/manta_trading/config/__init__.py"
  - "deploy/sudoers.d/manta-ops"
  - "deploy/systemd/mt-minute-pass.timer"
  - "deploy/systemd/mt-minute-pass.service"
  - "deploy/lib/env_add_keys.sh"
  - "scripts/upgrade_production.py"
  - "src/manta_trading/market/closing_print.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "test/unit/data/quality/test_minute_volume.py"
  - "src/manta_trading/data/historical_minute/provider.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
searches:
  - "list_files src/manta_trading/data/historical_minute/**/*.py in ."
  - "list_files src/manta_trading/data/acquisition/daemon/**/*.py in ."
  - "list_files src/manta_trading/market/schema/migrations/*.py in ."
  - "list_files scripts/**/*.py in ."
  - "list_files project-documents/user/slices/*plan*.md in ."
  - "list_files project-documents/user/**/*slices*.md in ."
  - "grep 180|Alpaca|alpaca in project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep ALPACA_|MINUTE_PASS|MINUTE_PROVIDER|MINUTE_PUBLISH|DAEMON_LOCK_TIMEOUT|OFF_TAPE_SHARE|MINUTE_VOLUME_|SCORECARD_|OVERNIGHT_VOLUME|COVERAGE_REPAIR_LOCK|EODHD_INTRADAY|MINUTE_FIRING|MINUTE_HISTORY|ALPACA_MINUTE|CallType|INTRADAY in src/manta_trading"
  - "grep minute_firing_days|minute_provider|minute_history_start|MT_MINUTE_FIRING_DAYS|MT_MINUTE_HISTORY_START|extra=|extra=\"|model_config|env_file in src/manta_trading"
  - "grep (?i)eodhd_intraday in src"
  - "list_files test/**/{test_minute.py,test_minute_sessions.py,test_advance_minute_gap.py,test_minute_progress_callback.py,test_resolve_minute_history_start.py,test_minute_daemon_integration.py,test_data_processor.py,test_eodhd_provider.py,test_provider_seam.py,test_firing_schedule.py,test_units.py,test_constants.\u2026 in ."
  - "list_files **/*921* in /home/manta/source/repos/manta/trading-data"
  - "list_files deploy/**/* in ."
  - "grep mt-minute-pass|mt-accounting-pass|minute-pass|OnCalendar in /home/manta/source/repos/manta/trading-data"
  - "grep MINUTE|minute|ALPACA|enable|EODHD|env_add_keys|--|timer|header|Usage|usage in /home/manta/source/repos/manta/trading-data/deploy/install-production.sh"
  - "grep minute|MINUTE|stop|start|timer|systemctl|def |migrate|restart|rollback|finally|except in /home/manta/source/repos/manta/trading-data/scripts/upgrade_production.py"
  - "grep MINUTE|ALPACA|MT_MINUTE|EODHD_INTRADAY in /home/manta/source/repos/manta/trading-data/deploy/manta-trading.env.example"
  - "grep clear_walk_anchor|walk_anchor_at|SYMBOL_TABLES_NOT_MOVED|def move_history|closing_print|def closing_print|prints_extended|CREATE OR REPLACE VIEW data_status|CREATE VIEW data_status|chunk_time_interval|PRIMARY KEY \\(symbol, granularity\\)|acquisition_state \\( in src/manta_trading"
  - "grep def wait_for_unit_to_end|def install|def preflight|enable-timer|enable_timer in scripts/cutover_common.py"
  - "list_files src/manta_trading/**/*{pass_run,firing_schedule,daemon/runner,off_tape,closing}*.py in ."
  - "grep start_offset|MINUTE_OHLCV_CHUNK_INTERVAL|MINUTE_CAGG_CHUNK_INTERVAL|minute_5min_ohlcv.*policy|add_continuous_aggregate_policy in src/manta_trading/market/schema/migrations/minute.py"
  - "grep SYMBOL_TABLES|def move_history|for table|information_schema|UPDATE \\{|symbol in src/manta_trading/data/universe/move_history.py"
  - "grep _MINUTE_REFRESH_START_SQL\\s*=|MINUTE_CAGG_REFRESH_START|MINUTE_REFRESH_START|MINUTE_CAGG_COMPRESS_AFTER\\s*[:=]|MINUTE_OHLCV_CHUNK_INTERVAL\\s*[:=]|MINUTE_CAGG_CHUNK_INTERVAL\\s*[:=]|10 days|timedelta\\(days=10\\) in src"
  - "grep provider|def sweep|UPDATE|SELECT|WHERE in src/manta_trading/market/maintenance/off_tape_sweep.py"
  - "grep advisory_lock|pg_advisory|try_advisory_lock|UPDATE minute_ohlcv|INSERT INTO minute_ohlcv|DELETE FROM minute_ohlcv in src/manta_trading"
  - "grep INSERT INTO minute_ohlcv|UPDATE minute_ohlcv|DELETE FROM minute_ohlcv|minute_ohlcv \\(|COPY minute_ohlcv in scripts"
  - "grep advisory|UPDATE minute_ohlcv|INSERT INTO minute_ohlcv|DELETE FROM minute_ohlcv|def  in src/manta_trading/data/quality/off_tape_store.py"
  - "grep advisory|INSERT INTO minute_ohlcv|UPDATE minute_ohlcv|DELETE FROM minute_ohlcv|def insert|def write|def store in src/manta_trading/market/timescale_minute_db.py"
  - "grep advisory_lock|pg_advisory|with_lock|lock in src/manta_trading/market/maintenance/off_tape_sweep.py"
  - "grep write_minute_data_bulk|write_masks|mark_days|mark_inserted in src"
  - "grep def test_|import|from manta_trading|EODHD|eodhd|Provider|provider in test/unit/test_eodhd_provider.py"
  - "grep import|provider_seam|daily|historical_minute in test/unit/test_provider_seam.py"
  - "grep MT_RUN_LOAD|environ|skipif|margin|7\\.8|ceiling|assert .*<|NFR|seconds|_MARGIN|_BUDGET in test/load/test_167_data_status_nfr.py"
  - "grep write_minute_data_bulk in /home/manta/source/repos/manta/trading-data"
  - "grep \"minute session mass\"|\"off-tape share\"|\"minute session loads\"|\"coverage parity|MINUTE_MASS_CHECK|OFF_TAPE_CHECK|CHECK = \"|def minute_volume|typer.Option\\(.*--from|\"--from\"|\"--to\"|\"--session\" in src/manta_trading/cli"
  - "grep granularity|start|end|limit|count|prints|session in src/manta_trading/api_server/routes/bars.py"
  - "grep delisted_date|delisted_at_eodhd|_old in src/manta_trading/data/universe/move_history.py"
  - "grep delisted_date|delisted_at_eodhd|_old in src/manta_trading/data/universe/symbol_list_update.py"
  - "grep _old|asof|delisted_date in src/manta_trading/data/universe/reused_tickers.py"
  - "grep build_session_window|OVERNIGHT_VOLUME_FIRST_SESSION|2026-12-04|date\\(2026, 12, 4\\)|date\\(2026, 12, 3\\) in test"
  - "grep walk_anchor|clear_walk_anchor|firing_days|is_firing_day|trailing_required in test"
  - "grep 073|074|latest|LATEST|len\\(|== \\[|MIGRATION_IDS|max\\( in test/unit/test_schema_migrations.py"
  - "grep STALE|walk_anchor|indexes|delisted|health|CASE|granularity in test/unit/market/test_data_status_view_sql.py"
  - "grep 13:05|stop-when-done|NOTHING HAS BEEN ENABLED|install-production|hold_timers|release_timers|wait_for_unit_to_end|MINUTE_PASS_FIRING_TIMES|OnCalendar|ACQUISITION_UNITS|MINUTE_PROVIDER_PUBLICATION_LAG in test"
  - "grep def prod_shaped_db|prod_shaped|MT_PROD|environ\\[|getenv|skip in test/load/conftest.py"
  - "grep 8100|--port|port in deploy/systemd/mt-serve.service"
  - "grep 180_000|175_000_00|176_000_001|220_000_00|262_000_001 in src"
  - "list_files docs/api/*.md in /home/manta/source/repos/manta/trading-data"
  - "grep growth|925 in src/manta_trading/constants.py"
  - "grep daemon\\.minute import|daemon\\.minute_sessions|daemon import minute|from manta_trading\\.data\\.acquisition\\.daemon\\.minute|gaps\\.repair_921|historical_minute\\.processor|historical_minute\\.providers|from \\.minute import|from \\.minute_sessions import|data\\.gaps\\.repair_921 in /home/manta/source/repos/manta/trading-data"
  - "grep alpaca_api_key|alpaca_api_secret|MT_ALPACA|8100 in /home/manta/source/repos/manta/trading-data"
  - "grep daemon\\.minute|minute_sessions|historical_minute\\.processor|historical_minute\\.providers|repair_921|build_minute_provider|MinutePassOutcome|_MINUTE_PASS in src/manta_trading"
  - "grep alpaca in src/manta_trading/config/__init__.py"
  - "grep import|minute_session_mass|NFR|_NFR|assert .*<|firing|daemon in test/load/test_921_minute_session_mass_nfr.py"
  - "grep daemon\\.minute import|from manta_trading\\.data\\.acquisition\\.daemon\\.minute|daemon\\.minute_sessions|historical_minute\\.providers|historical_minute\\.processor in test"
sectionsInDocument: 41
sectionsCovered: 41
effort: xhigh
turns: 76
promptTokens: 6716330
cachedTokens: 6375359
cacheWriteTokens: 340913
completionTokens: 211338
durationSeconds: 913.3
costUsd: 1.027229
costBasis: provider
runId: run-20261226-p4-3fd23a41
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: uncategorized
    summary: "Publish lock does not exclude the other minute writers the design names"
    location: "src/manta_trading/market/maintenance/off_tape_sweep.py:203-212"
  - id: F002
    severity: concern
    category: uncategorized
    summary: "Shared publish key collides with the one-lock assertion and with try_advisory_lock callers"
    location: "src/manta_trading/data/locking.py:118-128"
  - id: F003
    severity: concern
    category: uncategorized
    summary: "Unscoped span delete can remove minute bars the publish does not replace"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:205-206"
  - id: F004
    severity: concern
    category: uncategorized
    summary: "Symbols never reached keep UNKNOWN gap rows and stay STALE"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:253-261"
  - id: F005
    severity: concern
    category: uncategorized
    summary: "The 2026-12-04 span change is presented as existing behavior and breaks a pinned test"
    location: "src/manta_trading/data/quality/minute_volume.py:76-106"
  - id: F006
    severity: concern
    category: uncategorized
    summary: "Removed-test and removed-caller lists are incomplete"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md#D11 — The EODHD intraday fetch goes"
  - id: F007
    severity: concern
    category: uncategorized
    summary: "The nightly pass's invocation and stop condition are unspecified"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md#D10 — The nightly pass"
  - id: F008
    severity: concern
    category: uncategorized
    summary: "Release is blocked by a running pass, and the hold/release helpers leave state unspecified"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md#Migration Plan"
  - id: F009
    severity: concern
    category: uncategorized
    summary: "Cutover step 4 blocks for an unbounded, unstated time"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:420-423"
  - id: F010
    severity: concern
    category: uncategorized
    summary: "The 1m refetch goes through publish code that only publishes whole sessions"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:390-393"
  - id: F011
    severity: concern
    category: uncategorized
    summary: "The data_status NFR is not restated with its target"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:483-484"
  - id: F012
    severity: concern
    category: uncategorized
    summary: "The Alpaca feed parameter is unspecified"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:134-137"
  - id: F013
    severity: concern
    category: uncategorized
    summary: "closing_print needs a ledger read the design does not account for, and an API caller is missing"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:242-244"
  - id: F014
    severity: concern
    category: uncategorized
    summary: "Proportionality: asof batching is a second batching path that buys about 5% more symbols"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md#D7 — The history: what is replaced"
  - id: F015
    severity: concern
    category: uncategorized
    summary: "Auction-print dedupe contradicts the slice plan"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:184-185"
    conflictsWith: "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - id: F016
    severity: concern
    category: uncategorized
    summary: "Removed settings are silently ignored"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:348-349"
  - id: F017
    severity: concern
    category: uncategorized
    summary: "SIGTERM during publish is decided but has no test case"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:551-603"
  - id: F018
    severity: concern
    category: uncategorized
    summary: "Success criteria hand GitHub issue closing to an unnamed actor"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:474-475"
  - id: F019
    severity: concern
    category: uncategorized
    summary: "Overweight restatement of D4 and D6 in the Data Flow, State Management and Database sections"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md#Data Flow"
  - id: F020
    severity: note
    category: uncategorized
    summary: "Share comparison is undefined when the verdict is TOO_FEW_SYMBOLS or NO_MINUTE_BARS"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:454-455"
  - id: F021
    severity: note
    category: uncategorized
    summary: "Week membership is undefined"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:216-219"
  - id: F022
    severity: note
    category: uncategorized
    summary: "\"Replaced by one row\" for acquisition_state is a delete and an insert"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:259-261"
  - id: F023
    severity: note
    category: uncategorized
    summary: "COVERAGE_REPAIR_LOCK_KEYS is keyed by view name"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:319-320"
  - id: F024
    severity: note
    category: uncategorized
    summary: "Other 4xx responses and 401/403 handling are incomplete"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:143-149"
  - id: F025
    severity: note
    category: uncategorized
    summary: "Shared RetryPolicy change reaches the slice 178 scorecard fetch"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:95-97"
  - id: F026
    severity: note
    category: uncategorized
    summary: "Stale docstrings reference removed providers and are not in the removal list"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md#D11 — The EODHD intraday fetch goes"
  - id: F027
    severity: note
    category: uncategorized
    summary: "\"No new health failure\" conflicts with the new session-loads row"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md:494-495"
  - id: F028
    severity: pass
    category: uncategorized
    summary: "Installer and sudoers claims match the code"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md#D12 — Installing it"
  - id: F029
    severity: pass
    category: uncategorized
    summary: "closing_print calendar claim is accurate"
    location: "project-documents/user/slices/180-slice.minute-bars-from-alpaca-trades-every-session-from-2026-12-07-forward-then-back-to-mid-2023.md#D5 — Overnight trades"
---

# Review: slice — slice 180

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Publish lock does not exclude the other minute writers the design names

Design D4 (`#D4 — Staging and publishing`, lines 210-215) says the `(symbol,'minute')` publish lock excludes every other minute writer. The code does not support that. `off_tape_sweep.sweep_chunk` takes `LOCK TABLE ... IN EXCLUSIVE MODE` on the chunks with `SET LOCAL lock_timeout` and never takes the symbol advisory lock. `off_tape_store.write_masks` (`src/manta_trading/data/quality/off_tape_store.py:105-124`) runs `UPDATE minute_ohlcv ... SET off_tape` with no advisory lock. `write_minute_data_bulk` (`src/manta_trading/market/timescale_minute_db.py:130-215`) inserts with no lock. A sweep or mask write running during a publish can have its UPDATE land on rows being replaced, or can block on or deadlock with the publish's DELETE. The design should either make the publish take the same chunk-level lock the sweep uses, or list the writers that do not take the lock and define the ordering. It should not claim exclusion it does not provide. The sweep's decompress/compress cycle (216-221) also has to be accounted for in the publish's compressed-chunk handling (225-226).

### [CONCERN] Shared publish key collides with the one-lock assertion and with try_advisory_lock callers

Design D4 (lines 210-213) takes the shared publish key `MINUTE_PUBLISH_LOCK_KEY` before the per-symbol locks. `advisory_lock` raises AssertionError when the connection already holds a lock and `_DAEMON_LOCK_ASSERTIONS` is on (the default via `MT_DAEMON_DEBUG`). Taking the shared key through `advisory_lock` and then the per-symbol locks on the same connection fails that assertion. The design does not say whether the shared key uses `try_advisory_lock` (which skips the assertion, lines 150-172) or whether the one-lock rule is relaxed for this path. `move_history` (`src/manta_trading/data/universe/move_history.py:72,129-138`) and backtests also use `try_advisory_lock` per symbol. The design must say whether they take the shared key too. The key value 180_000_001 has no collision with existing keys (verified).

### [CONCERN] Unscoped span delete can remove minute bars the publish does not replace

D4 (205-206) deletes the span of each published session, then inserts the published rows. The published set is the symbols the run reached. D7 keeps digit-named symbols (270-271) and copies back only failing symbols (283-285). A symbol with minute bars in the span that is in neither set loses those rows. Copy-back has to read the existing rows before the DELETE, inside the same transaction, and the DELETE has to be scoped to the symbols actually replaced. The design says neither.

### [CONCERN] Symbols never reached keep UNKNOWN gap rows and stay STALE

D6 (253-258) defines gap rows for "no trades" only. Digit-named symbols (305-307) and malformed tickers the client drops (148-149) get no outcome. The architecture amendment counts UNKNOWN and FAILED_RETRYABLE as open in `gap_count` (slice 922), so these sessions stay open. `data_status`'s STALE CASE (pinned in `test/unit/market/test_data_status_view_sql.py:314-355`) keeps flagging them. The design needs an explicit outcome for every unreached symbol and a rule for how the gap clears.

### [CONCERN] The 2026-12-04 span change is presented as existing behavior and breaks a pinned test

D2/D4 (202-204) describe the 2026-12-04 span as the existing slice 178 rule. The code differs. `build_session_window` ends sessions before `OVERNIGHT_VOLUME_FIRST_SESSION` (2026-12-07, `constants.py:1770`) at the next ET midnight. `test/unit/data/quality/test_minute_volume.py:47-51` pins the 2026-12-04 window end at ET 2026-12-05 00:00, with `contains(20:00)` true. The design changes 178's verdict for an already-published session, and it does not list that test in the rewritten set (387-389). State it as a change, list the test rewrite, and say what happens to the 178 health verdict for that date.

### [CONCERN] Removed-test and removed-caller lists are incomplete

D11 (382-389) names tests to remove and rewrite, but several pinned tests are missing:
- `test/unit/test_schema_migrations.py:252` asserts `len(MIGRATIONS) == 76`, and `:1331-1348` (`test_chain_ends_at_073`) pins the chain end. Both fail when migration 074 is added.
- `test/unit/market/test_data_status_view_sql.py:314-355` pins the walk_anchor CTE and the STALE CASE text, which this slice changes.
- `test/unit/data/acquisition/daemon/test_stop_when_done_invocations.py:267` pins the `--minute --stop-when-done` argv, which D10 changes (335-347).
- `test/unit/cli/commands/test_overview.py:410` pins the firing-day text that the `MT_MINUTE_FIRING_DAYS` table (348-358) changes.
- `test/unit/deploy/test_units.py` has the MINUTE_PASS_FIRING_TIMES_UTC drift guard and the ":20:00 UTC" checks.
- `test/load/test_921_minute_session_mass_nfr.py` is covered by "the 921 tests" (382-386), so it would be deleted. But it guards the minute session mass read NFR (`MASS_READ_BUDGET_SECONDS`, lines 117 and 134, calling `check_minute_session_mass` at 147-156), and D10 keeps that function. It should be kept or rewritten.
- Tests that import `daemon/minute.py` and are not named in 382-389, as I read it: `test_pass_run_outcome_mappings.py:23`, `test_runner.py:592`, `test_runner_pass_runs.py:30`. The grep also found `test/integration/test_off_tape_marking.py:19` (imports `_insert_minute_bars`), `test_resolve_minute_history_start.py:18`, `test_advance_minute_gap.py:15`, `test_minute_progress_callback.py:30,45`, and `test_minute_daemon_integration.py:151`. Each must be named as deleted or rewritten.

### [CONCERN] The nightly pass's invocation and stop condition are unspecified

The installed unit runs `mt data daemon run --minute --stop-when-done` (`deploy/systemd/mt-minute-pass.service`, with `TimeoutStartSec=infinity` and `TimeoutStopSec=300`). D10 (341-343) says "one process" but does not name the new ExecStart, the stop condition, or how a stop reaches the process. `--stop-when-done` exits on drain, and the design does not say whether the pass has a deadline. The SIGTERM rollback during publish (208-209) also has to finish within the 300-second stop timeout, which a large week publish may not meet. Name the new ExecStart and the stop condition, and state the SIGTERM path against that timeout.

### [CONCERN] Release is blocked by a running pass, and the hold/release helpers leave state unspecified

`scripts/upgrade_production.py` `hold_timers` (75-90) stops active timers, then calls `wait_for_unit_to_end(service)` (`scripts/cutover_common.py:389-394`), which blocks while the unit is active. `release_timers` (93-96) only starts timers and never restarts a service that was running. A pass that is mid-run, which can last about 23 hours per the D1 budget (150-151), blocks the held release. Step 4 (420-423) reuses the same helpers. Step 4 blocks code-only release on new migrations and leaves timers held (`upgrade_production.py:142-153`), and `finally` releases only when `release` is true (171-174). The design does not say whether hold stops a running pass, what state a stopped pass leaves in the ledger and staging, or whether the cutover is re-runnable.

### [CONCERN] Cutover step 4 blocks for an unbounded, unstated time

Step 4 waits for the pass to finish. The backlog from 2026-12-07 to 2026-12-24 is about 14 sessions at 42-66 minutes each (D1 math, 150-151), plus the first history week. That is roughly 12 to 17 hours of blocking. The design gives no duration, no timeout, no exit or resume behavior, and no operator-visible progress. A killed cutover leaves timers held (see the finding above). State the bound, state whether re-running resumes from the ledger, and say what the operator sees.

### [CONCERN] The 1m refetch goes through publish code that only publishes whole sessions

D11 (390-393) says the 1m refetch goes "through the same publishing code". D4 (205-219) publishes whole sessions per database week, and the ledger holds one row per session (120-121). A refetch for one symbol (`run_minute_refetch` at `src/manta_trading/cli/commands/data.py:3037`) would either need a symbol-scoped publish the design never defines, or it would rewrite every symbol's rows. That is beyond slice plan item 5. Either define the scoped behavior or refuse 1m refetch with an explicit error.

### [CONCERN] The data_status NFR is not restated with its target

The parent architecture states the `data_status` NFR as a no-regression margin against 7.8 s. The existing gate, `test/load/test_167_data_status_nfr.py` (`_NFR_SECONDS = 3.9`, median ceiling, lines 62-69 and 149), sets the target at 3.9 s, which is half the baseline. The design says only "within its margin". Restate the 3.9 s median target and the gate (`MT_RUN_LOAD_TESTS=1`, `prod_shaped_db` fixture) in this section.

### [CONCERN] The Alpaca feed parameter is unspecified

D1 gives the endpoint (134) but not the feed. The existing client sends `feed=sip` (`src/manta_trading/data/historical_minute/alpaca_trades.py:28,160`) and models a 15-minute delay (`ALPACA_TRADES_DELAY`). `fetch_batch` (95) and the D1 contract must name the feed and the delay handling for the most recent sessions. Otherwise the volume comparison against 178 is ambiguous. A different feed changes the volumes the verdict compares.

### [CONCERN] closing_print needs a ledger read the design does not account for, and an API caller is missing

D5 (242-244) makes `closing_print` depend on the session ledger. The code computes marks purely from the calendar: `with_closing_print` (`src/manta_trading/market/closing_print.py:36-124`) reads no ledger. Adding the ledger read makes `market/` depend on the acquisition ledger, which reverses the dependency direction. The caller in `src/manta_trading/api_server/routes/bars.py:245,273-284` is also not listed under Integration Points (444-458). Either keep closing_print calendar-only and say so, or state the new dependency and its direction, and list the caller.

### [CONCERN] Proportionality: asof batching is a second batching path that buys about 5% more symbols

D7 (276-282) adds asof batching. It recovers about 9 symbols (140 versus 131, roughly 5% of 180) at about 800 extra requests per 2023 session, and it adds a second batching path. Cut it. Keep EODHD bars for identity failures on today's name (283-285), which the design already allows.

### [CONCERN] Auction-print dedupe contradicts the slice plan

The slice plan entry 40 (line 121) says Alpaca holds auction prints twice for NASDAQ listings "before about 2023-10", and that the design must count them once. The design (184-185) says no NASDAQ auction-dedupe rule is needed, and that every sampled symbol had one from 2023-06-21. Its sample includes 2023-07-12 (design line 39). Either the sample or the plan is wrong. If the plan's rule applies, the dedupe rule is in this slice's scope and the design must add it.

### [CONCERN] Removed settings are silently ignored

The design says leftover removed `MT_MINUTE_*` lines are ignored. Project rules forbid silent fallback. `Settings` uses `extra="ignore"` (`src/manta_trading/config/__init__.py:108-113`). The slice 265 precedent, `reject_renamed_settings` (`config/__init__.py:50-99`), already rejects stale names from the environment and the env file. A leftover `MT_MINUTE_FIRING_DAYS` value would silently change the schedule. Use the same guard for removed names.

### [CONCERN] SIGTERM during publish is decided but has no test case

D4 (208-209) says a SIGTERM during publish rolls the transaction back. That happens on every release, because the cutover stops the service (357-361). No Test Cases line covers it. Add one: SIGTERM during publish → transaction rolled back, no ledger row written, next run republishes the session, and no partial session is visible.

### [CONCERN] Success criteria hand GitHub issue closing to an unnamed actor

The criteria say issues #92 and #88/#93 get closed or commented on, with no actor or command named. Name the command the agent runs after the slice's tasks pass (for example `gh issue close <n>` with a comment), or drop the criterion. Do not merge or push as part of this.

### [CONCERN] Overweight restatement of D4 and D6 in the Data Flow, State Management and Database sections

The Data Flow (109-116), State Management (118-127) and Database / Storage Schema (433-442) sections restate D4 and D6. Cut each to a one-line pointer to D4 and D6, and drop the duplicated state descriptions.

### [NOTE] Share comparison is undefined when the verdict is TOO_FEW_SYMBOLS or NO_MINUTE_BARS

`out_of_band_share` divides by `with_bars` (`src/manta_trading/data/quality/minute_volume.py:193-196`), and `judge_session_volume` returns TOO_FEW_SYMBOLS below 500 bars (199-226). The old/new share comparison in 454-455 does not say which verdicts it applies to. Add a Test Cases line for the two verdicts.

### [NOTE] Week membership is undefined

Chunks are 7-day, aligned to Thursday UTC (`MINUTE_OHLCV_CHUNK_INTERVAL`, `constants.py:409`). ET sessions straddle UTC boundaries, so a Wednesday evening ET session can start on Thursday UTC. "Publishes all sessions of a database week" needs a membership rule (ET session date or bar timestamp).

### [NOTE] "Replaced by one row" for acquisition_state is a delete and an insert

The primary key is `(symbol, granularity, provider)` (`src/manta_trading/market/schema/migrations/minute.py:1490-1504`). Say delete then insert in one transaction, so a partial run never leaves zero rows.

### [NOTE] COVERAGE_REPAIR_LOCK_KEYS is keyed by view name

`COVERAGE_REPAIR_LOCK_KEYS` (`src/manta_trading/market/maintenance/coverage_jobs.py:43-47`) is a dict keyed by view name, with `MINUTE_COVERAGE_VIEW: 175_000_001`. Name the key `MINUTE_COVERAGE_VIEW` and say the design reuses the existing constant.

### [NOTE] Other 4xx responses and 401/403 handling are incomplete

400 (not about a symbol), 404 and 422 are not handled. `request_with_retry` (`src/manta_trading/api/http_retry.py:44-109`) raises on non-retryable codes, so the design must say whether each fails the run or marks a symbol FAILED. 401 and 403 are decided in prose (146-147) but have no Test Cases line.

### [NOTE] Shared RetryPolicy change reaches the slice 178 scorecard fetch

If D1 changes 429 handling in the shared `RetryPolicy` (`src/manta_trading/api/http_retry.py:20-41`), the slice 178 per-symbol `fetch` (`alpaca_trades.py:143-183`) changes too, and the design does not say so. Also, `trade_bars.py` should reuse `counts_toward_volume` (`alpaca_trades.py:30-61`) and the `volume_by_minute` grouping (64-75) rather than duplicating them.

### [NOTE] Stale docstrings reference removed providers and are not in the removal list

`src/manta_trading/data/historical_minute/provider.py:26` (example imports `providers.eodhd.EODHDMinuteProvider`) and lines 57-58 (`build_minute_provider`), and `src/manta_trading/data/adjustment/providers/__init__.py:4`, reference the removed providers. The success grep (485-486) will not catch them. Add them to the removal list.

### [NOTE] "No new health failure" conflicts with the new session-loads row

The integration criterion says `mt data health` shows no new failure. D10 (362-366) adds a `minute session loads` row that can fail. Either make that row non-failing, or change the criterion.

### [PASS] Installer and sudoers claims match the code

The design's claim that `install-production.sh --enable-timer` can enable the timer is consistent with `deploy/sudoers.d/manta-ops`, which allows `MT_INSTALL` with any arguments. The sudoers file does not allow `systemctl enable mt-minute-pass.timer` directly, so the installer path is the only route, and the design uses it.

### [PASS] closing_print calendar claim is accurate

The design says `closing_print` is computed from the calendar today. `src/manta_trading/market/closing_print.py:36-124` confirms it reads no ledger. The problem is the proposed change (see the closing_print finding), not this claim.

### Run Digest

- Response length: 33714 chars
- Response is newline-free: no
- Tool calls made: 74
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 76
- Tokens — prompt / cached / cache write / completion / reasoning: 6716330 / 6375359 / 340913 / 211338 / not computed
- Duration: 913.3 s
- Cost: $1.03 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 29
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 29
- Finding-shaped matches — surviving validation: 29

## Resolution

Resolved on 2026-12-26 in the slice design, with small matching edits to the architecture (140-arch) and the slice plan (140-slices). No finding was deferred, so no issue was filed.

- F001 (concern): changed. D4 lists the other minute writers. `sweep_chunk` now takes the publish key shared, before its chunk locks. `write_minute_data_bulk` takes none, because only tests call it. The architecture says the same.
- F002 (concern): changed. D4 says how both lock helpers take the shared key: with their own statement, not counted as a held symbol lock, and `False` from `try_advisory_lock` when a publish holds it. Test case added.
- F003 (concern): changed. The delete is limited to the symbols the publish replaces, so nothing is copied back. Measured on a throwaway database: naming the symbols in an array costs no more than deleting the whole span. Test case added.
- F004 (concern): changed. D6 gives symbols that cannot be requested or that Alpaca refuses a `PROVIDER_HOLE` gap row and the outcome `empty`. Test case added.
- F005 (concern): changed. D4 states the 2026-12-04 span as a change made by this slice, with its effect on the volume check. `test_minute_volume.py` is in the list of rewritten tests.
- F006 (concern): changed. D11 names every deleted and rewritten test, found by searching the tests for the removed names. The minute session mass load test stays.
- F007 (concern): changed. D10 names the unit's command, the three conditions that end the pass, and how `SIGTERM` fits into the 300-second stop timeout.
- F008 (concern): changed. The design already stopped a running pass; D10 now puts that into `hold_timers` and `release_timers`, which the cutover also uses, and says what a stopped pass leaves behind. The cutover releases the timers when a step fails, too.
- F009 (concern): changed. Cutover step 4 states its expected length, that only the stall check limits it, and that a rerun continues from the ledger.
- F010 (concern): changed. D11 defines the refetch as a publish with one symbol, which F003's change makes possible. Test case added.
- F011 (concern): changed. The requirement states the 3.9 s median and how the test is run.
- F012 (concern): changed. D1 names `feed=sip`. The 15-minute delay was already in D10.
- F013 (concern): changed. D5 names the function that reads the ledger, says it is a table read and not an import, and names the caller in `bars.py`.
- F014 (concern): changed. The `asof` batching is cut; delisted symbols are requested under today's name and keep EODHD's bars when the check fails.
- F015 (concern): changed. The plan's date was an estimate; the design's measurement (2022-11-04) stands. D2 says so and the plan entry is corrected. No rule is added.
- F016 (concern): changed. `Settings` refuses the three removed names, and the installer deletes them from the service's file. Test case added.
- F017 (concern): changed. Test case added for `SIGTERM` during a publish.
- F018 (concern): changed. The criterion names the actor and the command, and no longer closes an issue.
- F019 (concern): changed. Data Flow and State Management are short pointers; the facts that stood only there moved to D4. The table of columns stays, because it is the only place that lists them.
- F020 (note): no change. "Consumes from Other Slices" already says that a session with too few symbols to judge is kept.
- F021 (note): no change. The design names the chunk's days, and a note may not add material. The task breakdown can pick the rule.
- F022 (note): no change. The replacement happens inside the publish transaction, so readers never see zero rows.
- F023 (note): no change. The constant named in D9 is the right one.
- F024 (note): no change. A note may not add material; an unlisted 4xx answer raises, as today.
- F025 (note): rejected. D1 already says that the shared retry helper stays as it is.
- F026 (note): no change. A note may not add material. The docstrings go with the code they describe.
- F027 (note): rejected. The new row fails only when something is wrong, so the criterion should cover it.
- F028 (pass): no change needed.
- F029 (pass): no change needed.
