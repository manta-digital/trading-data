---
docType: review
layer: project
reviewType: slice
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
targetKind: slice
rulesSource: project
conventionsSource: none
projectRules: []
project: trading-data
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: b911135bdd244e0bb0fa9a72a150206d64a1e79c
reviewedBlob: f90916e207313314163992e9e0ef09d19f4e80f3
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 92
injected:
  - key: input
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 46474
    sha256: 001e4659debe4931e9a129504c649cbca0ba157012aba23616ba9a10dedd9f18
    whole: true
  - key: against
    path: "project-documents/user/architecture/140-arch.data-quality-operations.md"
    chars: 104856
    sha256: 7f32d92d9d77aa0a015976fa2b8afc17696b2995f35ec6e37dfa1b7abcd3db66
    whole: true
filesRead:
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "src/manta_trading/data/quality/polygon_daily.py"
  - "src/manta_trading/data/universe/rebuild.py"
  - "src/manta_trading/providers/types.py"
  - "src/manta_trading/data/acquisition/daemon/daily.py"
  - "src/manta_trading/data/adjustment/ingest.py"
  - "src/manta_trading/config/__init__.py"
  - "src/manta_trading/data/acquisition/daemon/runner.py"
  - "src/manta_trading/data/universe/move_history.py"
  - "test/unit/test_cutover_180.py"
  - "test/integration/test_calendar_gap_reconcile.py"
searches:
  - "grep 195 in project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "list_files src/manta_trading/data/quality/polygon_daily.py in ."
  - "list_files src/manta_trading/data/acquisition/alpaca_minutes/plan.py in ."
  - "list_files src/manta_trading/daemon/*.py in ."
  - "list_files src/manta_trading/adjustment/providers/*.py in ."
  - "list_files src/manta_trading/data/acquisition/daemon/*.py in ."
  - "list_files src/manta_trading/data/adjustment/providers/*.py in ."
  - "list_files src/manta_trading/data/acquisition/quota.py in ."
  - "grep ^(class |def |[A-Z_]+ *=) in src/manta_trading/data/quality/polygon_daily.py"
  - "grep run_ca_update|QuotaBucket|QUOTA_BUCKET_VAR|CallType|max.credits in src"
  - "grep read_history_weeks in src"
  - "grep REMOVED_SETTINGS|SERVICE_ENV_REMOVED_KEYS|env_remove_keys in ."
  - "grep run_ca_update|QuotaBucket|QUOTA_BUCKET_VAR|CallType|max.credits in src/manta_trading/data/acquisition/outcomes.py"
  - "grep HISTORY|asyncio\\.run|polygon_daily in src"
  - "grep eodhd_type|eodhd_exchange|delisted_at_eodhd in src"
  - "grep EodhdType in src"
  - "grep eodhd\\.com|api_token in src"
  - "list_files src/manta_trading/api/polygon*.py in ."
  - "grep with_exchange|EODHD_INDEX_EXCHANGE|EODHD_US_EXCHANGE|EODHD_EXCHANGE in src"
  - "grep DailyProviderName|MT_DAILY_PROVIDER|MT_CORPORATE_ACTIONS_PROVIDER|CorporateActionsProviderName|daily_provider|corporate_actions_provider in src"
  - "grep read_credits|from_usage|CreditsRecord|credits: |no provider with credits in src"
  - "grep max-credits|max_credits in ."
  - "grep eodhd_exchange|eodhd_type|delisted_at_eodhd|\\bactive\\b in src/manta_trading/api_server/routes/symbols.py"
  - "grep build_daily_provider|acquisition\\.daily|IDailyDataProvider in src"
  - "grep canonical_id in src/manta_trading/market/schema/migrations"
  - "grep advisory_lock|176_000_001|POLYGON|pg_try_advisory in src"
  - "grep CHECK.*(venue|eodhd_exchange|eodhd_type)|(venue|eodhd_exchange)\\s+IN\\s*\\( in src/manta_trading/market/schema"
  - "grep eodhd|EODHD|quota in src/manta_trading/cli/commands"
  - "grep ProviderType|class ProviderType in src"
  - "grep eodhd|EODHD|quota|Quota in src/manta_trading/cli/commands/health.py"
  - "grep EODHD|eodhd|Polygon|POLYGON|ALPACA in src/manta_trading/providers"
  - "grep psycopg|import .*db|conn in src/manta_trading/api"
  - "grep acquisition_state|provider.*(IN|CHECK)|__bulk_ca__ in src"
  - "grep ['\"]eodhd['\"]|ProviderType\\.EODHD|provider\\s*=\\s*' in src"
  - "grep (INSERT INTO|UPDATE|DELETE FROM|insert into|update)\\s+(splits|dividends)\\b in src"
  - "grep (INSERT INTO|insert into)\\s+(splits|dividends)\\b in test"
  - "grep eodhd_ticker|eodhd_symbol_list_client|universe\\.reused_tickers|populate_delisted_dates|adjustment\\.providers|acquisition\\.quota|migrate_cold_start|api\\.eodhd_sync|api\\.eodhd_account|acquisition\\.daily\\.provider|quality\\.polygon_daily|eodhd_classification in src"
  - "grep OnCalendar|00:35|12:35|05:35|17:35|8100|mt-run in deploy"
  - "grep ^class (Split|Dividend)\\b|^def compute_k_factor|def run_ca_update|def ca_update_due|eod-bulk-last-day|def _bulk in src"
  - "grep ^(SPLIT_REFRESH_|DIVIDEND_REFRESH_|PRICE_CHECK_SYMBOLS_PER_DAY|ACCURACY_BUDGET|SYMBOL_LIST_MAX_DELIST_FRACTION|DAILY_REFRESH_TRAILING_SESSIONS|DAILY_OWED_SESSIONS_PER_PASS|CORPORATE_ACTIONS_WINDOW|EODHD_|POLYGON_|STOCK_BARS|INDEX_|ROUNDED_PRICE|PRICE_SOURCES|FOREIGN_DIVIDEND) in src/manta_trading/constants.py"
  - "grep EODHD_DAILY_QUOTA|EODHD_PER_MINUTE_BURST|EODHD_EOD_CALL_COST|EODHD_BULK_EOD_BASE_COST|EODHD_USER_ENDPOINT|EODHD_ACCOUNT_TIMEOUT|QuotaBucket|CallType|QUOTA_BUCKET|eodhd_account|eodhd_sync|migrate_cold_start|adjustment\\.providers\\.bulk_ca|adjustment\\.providers\\._http|eodhd_symbol_list_client|reused_ti\u2026 in test"
  - "grep eodhd|EODHD|run_ca_update|ca_update|__bulk_ca__ in test/unit/data/acquisition/daemon"
  - "grep run_ca_update|def run_ca|ca_update: in src/manta_trading/data/acquisition/daemon"
  - "grep MT_EODHD_API_KEY|eodhd_api_key in src/manta_trading/config/__init__.py"
  - "grep IDailyDataProvider|api_key|provider in test/unit/data/acquisition/daily"
  - "list_files compare.py in /home/manta/provider-compare"
  - "list_files * in /data"
  - "list_files config/lists/* in ."
  - "list_files {docs/api/reference.md,docs/api/agents.md,docs/api/openapi.json,project-documents/user/reference/daily-price-quality.md,project-documents/user/runbooks/100-production-operations.md,.env_sample,deploy/manta-trading.env.example,README.md,scripts/probe_eodhd_adjustment.py,project-documents/user/notes/*\u2026 in ."
  - "grep ^[^#\\s] in config/lists/sp500-snapshot.txt"
  - "grep ^def |^[A-Z_]+ *[:=]|eodhd|EODHD in src/manta_trading/data/lists.py"
  - "grep 3\\.9|7\\.8|under|assert.*elapsed|THRESHOLD|LIMIT in test/load/test_167_data_status_nfr.py"
  - "grep @\\w+_app\\.command|\\.command\\(\\s*\"|add_typer|name=\"(market-day|indexes|migrate|refresh-sp500|populate-delisted-dates|update|pull|ca|lists|instruments|daily)\" in src/manta_trading/cli/commands/data.py"
  - "grep _NFR_SECONDS\\s*[:=]|_NFR_SECONDS =  in test/load/test_167_data_status_nfr.py"
  - "grep market.day|market_day|indexes|\"daily\"|add_typer in src/manta_trading/cli"
  - "grep ACCURACY_BUDGET|ACCURACY_ in src"
  - "grep stocks/bars|corporate-actions|corporate_actions|adjustment=raw|v2/stocks in src"
  - "grep data_status in src/manta_trading/market/schema/migrations"
  - "grep class MoveKind|class TickerMove|RENAME|SPLIT|cutoff|def _move_instrument|def project_moves|delisted_at_eodhd|EODHD|eodhd|twin|__post_init__|raise  in src/manta_trading/data/universe/move_history.py"
  - "grep ^from manta_trading\\.cli\\.commands\\.health|import health_|health_rounds|health_accuracy|health_minute_loads|def data_health|register|checks\\s*= in src/manta_trading/cli/commands"
  - "list_files test/**/*symbol*.py in ."
  - "grep ['\"]eodhd['\"]|ProviderType\\.EODHD|provider\\s*=\\s*'eodhd' in test"
  - "grep eodhd|EODHD|ProviderType|REMOVED_SETTINGS in test/unit/test_provider_types.py"
  - "grep 'eodhd'|\"eodhd\"|ProviderType|provider in test/integration/test_calendar_gap_reconcile.py"
  - "grep 'eodhd'|\"eodhd\"|provider in test/integration/test_data_status_equivalence.py"
  - "grep def _validate_credentials|\"--since\"|\"--reset\"|\"--verify\"|streak|\"--symbol\"|\"--list\"|--stop-when-done|\"--only-finnhub\"|\"--dry-run\" in src/manta_trading/cli/commands/data.py"
  - "grep _run_ca_update\\(|symbol_list|price_check|_price_check|run_daily|_daily_fn|def _loop|except Exception|8100 in src/manta_trading/data/acquisition/daemon/runner.py"
  - "grep 8100 in src/manta_trading"
  - "grep 429|50[234]|Timeout|RemoteProtocol|ConnectError|TransportError|NetworkError in src/manta_trading/api/http_retry.py"
  - "grep JOIN acquisition_state|LEFT JOIN acquisition_state|ast\\.provider|a\\.provider|AND .*provider in src/manta_trading/market/schema/migrations/minute.py"
  - "grep daily_gap_reconcile|reconcile_daily|def \\w+ in src/manta_trading/data/gaps/daily_gap_reconcile.py"
  - "grep daily_gap_reconcile|reconcile_daily_gaps|from manta_trading\\.data\\.gaps\\.daily_gap in src"
  - "grep reconcile_daily_gaps|daily_gap_reconcile in ."
  - "grep QUOTA_BUCKET_VAR|^class QuotaBucket|^class CallType|^DAILY_PRICES|daily_prices|^SPLITS|^DIVIDENDS in src/manta_trading"
  - "grep Round\\(|daily_prices|DAILY in src/manta_trading/data/adjustment/refresh_queue.py"
  - "grep INCOMPLETE in src/manta_trading"
  - "grep class PassRunOutcome|^    [A-Z_]+ = \" in src/manta_trading/data/acquisition/daemon/types.py"
sectionsInDocument: 43
sectionsCovered: 43
effort: xhigh
turns: 93
promptTokens: 8151834
cachedTokens: 7829698
cacheWriteTokens: 322060
completionTokens: 201044
durationSeconds: 803.4
costUsd: 1.115702
costBasis: provider
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "A refused Alpaca spin-off read keeps the CA mark from advancing, so the Polygon read repeats at every firing"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:405-407"
  - id: F002
    severity: concern
    category: integration
    summary: "The comparison \"well after the 12:35 firing has ended\" is not true of the code"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:943-950"
  - id: F003
    severity: concern
    category: under-specification
    summary: "The Polygon lock has no owner, no connection, and no key value"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:213-215"
  - id: F004
    severity: concern
    category: sequencing
    summary: "The stage-4 undo does not restore the state rows that stage 4 deletes or renames"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:486"
  - id: F005
    severity: concern
    category: sequencing
    summary: "Cutover scripts for stages 1, 2 and 4 have no rule for being killed partway"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:477-479"
  - id: F006
    severity: concern
    category: state
    summary: "The key copy has no end state that the agent can reach"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:491-494"
  - id: F007
    severity: concern
    category: integration
    summary: "The cross-repo index-reader gate names no channel and defaults silently"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:524-528"
  - id: F008
    severity: concern
    category: missing-failure-mode
    summary: "The FX endpoint behind DXY has no failure modes"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:337-341"
  - id: F009
    severity: concern
    category: data-integrity
    summary: "The \"one daily row per symbol\" invariant is not enforced where the schema allows two"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:194-196"
  - id: F010
    severity: concern
    category: under-specification
    summary: "The new instrument rows are underspecified: canonical_id is missing, and the input to `build_upsert_rows` is not described"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:390-395"
  - id: F011
    severity: concern
    category: under-specification
    summary: "`TickerMove` and `_move_instrument` need changes the design does not name"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:378-381"
  - id: F012
    severity: concern
    category: operator-impact
    summary: "`mt data daemon run --max-credits` silently stops working at stage 4 and is not addressed"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:150"
  - id: F013
    severity: concern
    category: operator-impact
    summary: "`mt data ca update --since` has no stage-4 behavior"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:126"
  - id: F014
    severity: concern
    category: test-impact
    summary: "The stage-4 test rows leave out tests that stage 4 breaks"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:562-563"
  - id: F015
    severity: concern
    category: test-impact
    summary: "Stage 1 breaks a test the design does not list"
    location: "test/unit/test_provider_types.py:21"
  - id: F016
    severity: concern
    category: integration
    summary: "The API changes have no module or test rows"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:496-500"
  - id: F017
    severity: concern
    category: dependency
    summary: "The Alpaca spin-off endpoint is unverified on the free key, and the switch gate does not check it"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:676-678"
  - id: F018
    severity: concern
    category: documentation-alignment
    summary: "Stage 5 amends the architecture only in part"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:699-700"
  - id: F019
    severity: concern
    category: proportionality
    summary: "The undo machinery exceeds what the plan asks for"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:475-494"
  - id: F020
    severity: note
    category: accuracy
    summary: "\"A dozen modules\" overstates the count of modules that use `EodhdType`"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:117-118"
  - id: F021
    severity: note
    category: accuracy
    summary: "The final index copy is 905 in the design and 904 in the plan"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:696-697"
  - id: F022
    severity: note
    category: accuracy
    summary: "Two denominators for active stock rows are not reconciled"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:398"
  - id: F023
    severity: note
    category: accuracy
    summary: "The frontmatter `interfaces` field is empty, but the body names what the slice provides"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:7"
  - id: F024
    severity: note
    category: integration
    summary: "The new health module is not wired into `mt data health`"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:91"
  - id: F025
    severity: note
    category: operator-impact
    summary: "The stage-1 precondition on the minute reload names no check"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:57-59"
  - id: F026
    severity: note
    category: proportionality
    summary: "The 19 breadth series are more than the plan describes, and nothing reads them"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:353-355"
  - id: F027
    severity: note
    category: unverified
    summary: "The external paths cannot be checked from this session"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md:430-432"
  - id: F028
    severity: pass
    category: alignment
    summary: "The design matches the architecture amendment and the slice plan's scope"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md#overview"
  - id: F029
    severity: pass
    category: alignment
    summary: "The design's claims about existing code that I checked hold"
    location: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md#technical-decisions"
---

# Review: slice — slice 195

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] A refused Alpaca spin-off read keeps the CA mark from advancing, so the Polygon read repeats at every firing

The design says the `__bulk_ca__` mark advances "only when splits, dividends and spin-offs are all stored" (405-407), and the test case at 646-647 confirms that when Alpaca refuses, "the day's mark does not advance." The night's Polygon read is about 45 calls (188-189). While the mark is stuck, `ca_update_due` (runner.py:259-279) stays true at both 00:35 and 12:35, so the 30-day read runs twice a day with no end, and it eats into the accuracy budget that runs in the same firing. The risk text at 677-678 says "everything else runs without the paid plan," which this coupling contradicts. Fix: advance the mark on Polygon's splits and dividends, and let spin-offs fail only their own row. The `corporate actions` health row (578-579) already covers that.

### [CONCERN] The comparison "well after the 12:35 firing has ended" is not true of the code

D1 says the comparison at 13:20 UTC runs "well after the 12:35 firing has ended" and relies on both sides waiting out a 429 (216-218). In the code, the accuracy check runs inside the daily pass after the bars, with `budget=ACCURACY_BUDGET` (runner.py:948; `constants.py:1730`, 45 minutes), and `_check_prices()` runs at runner.py:736 inside that pass. Add the CA and bar steps before it, and the firing can still be making Polygon calls at 13:20 UTC, against an unlocked external reader. Fix: start the comparison after the firing's full budget, or have it take the Polygon lock with a timeout.

### [CONCERN] The Polygon lock has no owner, no connection, and no key value

The one client "holds a session advisory lock, `POLYGON_LOCK_KEY`, while it is open" (214-215), and it lives in `api/polygon.py` (85). The existing client takes no connection: `PolygonDays(api_key, *, policy, transport)` (polygon_daily.py:58-64). An advisory lock needs a DB connection, and the `api/` clients are HTTP-only. The design does not say which callers take the lock (the daily bars, CA, index and FX reads; the accuracy and price check at runner.py:946; `mt data pull`; the symbol list; `indexes check`), which connection they use, or what key value applies. The architecture requires that new keys avoid the ones in use (arch 1980-1981). Fix: name the owner (a context manager in `data/` that takes the connection and wraps the client), list the callers, and give the key.

### [CONCERN] The stage-4 undo does not restore the state rows that stage 4 deletes or renames

Stage 4 deletes the `splits` and `dividends` round rows, renames `__bulk_ca__` to `polygon`, and drops the `'eodhd'` default on `source` (511-513). The undo row (486) reverses the moves and restores the splits, dividends and instruments, but not those rows. After the undo, the previous version's `ca_update_due` filters on `provider = 'eodhd'` (runner.py:279), finds no `__bulk_ca__` row, and runs the bulk EODHD fetch again. Fix: list the state rows and the `source` default in the undo row, and say what the previous version expects.

### [CONCERN] Cutover scripts for stages 1, 2 and 4 have no rule for being killed partway

Only the price repair and the hole fill say that a repeat changes nothing (649-650). The other cutovers have several transactions each: stage 4 moves tickers (`move_history`), rewrites splits through `split_store`, renames `__bulk_ca__`, deletes round rows and merges daily bars. Stage 1 renames state rows and fills `daily_session_reads`; stage 2 ends indexes. The design gives no resume rule for a kill between these steps, and the test cases have no line for it. The plan's usual rule is that a rerun after a kill completes the work (plan entries 172 and 173). Fix: for each cutover, state whether a rerun continues or undo is needed, and add a test-case line.

### [CONCERN] The key copy has no end state that the agent can reach

"The copy is deleted when the subscription is cancelled" (493). Nothing in the design deletes it, and the agent cannot cancel a subscription. The key copy in `~/.config/manta-trading/eodhd.env` therefore stays indefinitely, and the final success criterion (543-544) does not check for it. Fix: name a step the agent runs, such as removing the copy after a pass has run without the key, and mark it as irreversible so it gets the usual confirmation.

### [CONCERN] The cross-repo index-reader gate names no channel and defaults silently

Before the stage-2 release the design needs answers from the trading-engine and trading-ui agents, recorded in `project-documents/user/notes/195-index-readers.md` (527-528). It names no channel, command or owner for sending the list or collecting replies. An unanswered reader counts as reading the five D5 indexes, and the index list ends in the same release (322-327), so a reader that needs another index can lose it without any alert. Fix: name how the task sends the list and reads the replies, and add a check that the release runs and that fails when the notes file or an answer is missing.

### [CONCERN] The FX endpoint behind DXY has no failure modes

DXY is computed from Polygon's FX grouped endpoint (line 67) over six currencies (314). The failure table (337-341) covers Cboe, Treasury and Alpaca only. The design does not say what happens when one currency is missing, when the free plan refuses the endpoint, or when the answer is partial. A missing currency would make DXY undefined, and the `indexes` row (339-340) only measures lateness. Nothing in the plan's measured limits covers FX access on the free plan either. Fix: add an FX row to the failure table, and a test-case line for a missing currency.

### [CONCERN] The "one daily row per symbol" invariant is not enforced where the schema allows two

`acquisition_state` is keyed on `(symbol, granularity, provider)` (daily.py:218-219), so the schema accepts two daily rows for one symbol. The `data_status` join does not include the provider (minute.py:641), so a second row fans out every status read. The design relies on "rows are renamed, never added" (195-196). Writers that still use `'eodhd'` during stages 1 to 3 include daily.py:266 (`ProviderType.EODHD`) and symbols.py:74. The test case at 636-637 covers only one scenario. Fix: add a unique constraint on `(symbol)` for daily rows in the stage-1 migration, or a test over every writer.

### [CONCERN] The new instrument rows are underspecified: canonical_id is missing, and the input to `build_upsert_rows` is not described

"A new row holds:" (390) lists `eodhd_type`, `eodhd_exchange`, `venue` and calendar, and nothing else. `instruments.canonical_id` is `NOT NULL UNIQUE` (migrations/minute.py:1209). Existing stock rows use `{sym}.US` and index rows `{sym}.INDX` (rebuild.py:177-183). `build_upsert_rows` is kept (line 108), but it reads EODHD-shaped keys (`Code`, `Exchange`, `Type`, `Currency`, `Name`; rebuild.py:160-170), and the design does not say how a Polygon row is converted into that shape. It also does not give the `canonical_id` for `X.CALC`. The first new listing in stage 4 would fail on the NOT NULL constraint as written. Fix: add `canonical_id` and `currency` to the table, and name the function that takes Polygon's rows.

### [CONCERN] `TickerMove` and `_move_instrument` need changes the design does not name

`TickerMove.__post_init__` rejects any move whose kind is not RENAME and has no cutoff (move_history.py:66-68), so a `TICKER_CHANGE` with no cutoff fails as written. `twin_row` is a required field (move_history.py:62), which has no meaning for a ticker change, and `_move_instrument` builds a twin for every non-RENAME kind (281-283). The RENAME path also rewrites `canonical_id` (269-277), and the design's "renames the row" (380) does not say the same must happen. Fix: state the new `__post_init__` rule, make `twin_row` optional, and make `TICKER_CHANGE` rewrite `canonical_id`.

### [CONCERN] `mt data daemon run --max-credits` silently stops working at stage 4 and is not addressed

The flag is documented (cli/commands/data.py:1483-1484; README.md:286). The runner exits when `self._bucket.spent_today() >= max_credits` (runner.py:464-467). The design says the bucket is "no longer filled" after stage 4 (150), so the cap never fires from then on, with no error. Stage 5 then removes `QuotaBucket` (98). The operator table (121-129) and the removal lists say nothing about the flag, and `test_runner.py:355` (`test_runner_max_credits_exhausted_exits`) is not in the test table. Fix: remove the flag and its README line in stage 4, with that test, or define what it caps once EODHD credits are gone.

### [CONCERN] `mt data ca update --since` has no stage-4 behavior

The operator row says `ca update` "reads the ex-date window from Polygon; `--symbol` and `--list` read full histories." The existing `--since` flag (cli/commands/data.py:1875) is not mentioned, although today it picks the per-day EODHD bulk reads (arch 735-736). The design needs to say whether `--since` sets the Polygon window, is removed, or is kept with another meaning.

### [CONCERN] The stage-4 test rows leave out tests that stage 4 breaks

Stage 4 moves `run_ca_update` out of the Runner, so its constructor parameter (runner.py:366) goes. Seven test files pass `run_ca_update=` into the Runner: test_runner.py:293, test_runner_idle_hook.py:54, test_runner_idle_reason.py:77, test_runner_pass_runs.py:73, test_runner_symbol_list.py:43, test_stop_when_done_invocations.py:95 and test_daily_resume_behavior.py:64. Stage 4 also moves per-symbol reads from EODHD to Alpaca (97), but test_daily.py:252 and test_daily_completion_flag.py:67 patch `daily.eodhd_get`. The table (555-570) lists these files only under stage 1 (560) or in the stage-5 wildcard (569). Fix: add them to the stage-4 row.

### [CONCERN] Stage 1 breaks a test the design does not list

`assert len(ProviderType) == 4` pins the enum. If stage 1 adds a `POLYGON` member, which it needs for `calendar_reconcile._PROVIDERS` (calendar_reconcile.py:59, changed in stage 1 per line 99), this test fails. `test/integration/test_calendar_gap_reconcile.py:46-51` also seeds `acquisition_state` rows for both minute and daily with provider `'eodhd'`, for the module that stage 1 changes, and it is not in the table (559-561). Fix: list both tests in stage 1, and state whether `polygon` is an enum member.

### [CONCERN] The API changes have no module or test rows

The API section adds `close_only_from` to `GET /api/v1/symbols/{symbol}` (498) and `active: false` plus the `.CALC` series to `GET /api/v1/symbols` (500). The change tables (93-115) have no entry for `api_server/routes/symbols.py`, which builds `active` from `NOT delisted_at_eodhd` (routes/symbols.py:47-67), or for the symbol response model. The test table (555-570) lists no symbols tests (`test/unit/api_server/test_symbols.py`, `test/integration/api_server/test_symbols_search.py`), and the test cases (625-670) have no line for the new fields. Fix: add the route and model to the change table, and the tests with their expected results.

### [CONCERN] The Alpaca spin-off endpoint is unverified on the free key, and the switch gate does not check it

Spin-offs come from Alpaca's `/v1/corporate-actions` (420-423; interface table line 71). The plan says "Whether it answers without the paid plan is not checked." The design records this as a risk (676-678), but the stage-4 gate (D9, 427-445) checks only the Polygon-versus-EODHD comparison. If the endpoint refuses the free key, every spin-off is missing, and the CA mark finding above makes the read repeat. Fix: make spin-offs non-blocking for the switch and report them in their own row, or add an explicit free-key probe to the cutover.

### [CONCERN] Stage 5 amends the architecture only in part

Stage 5 amends "the parts of `140-arch` that still describe EODHD's backfill, refetch, constants and known data limitations" (699-700). The architecture still names EODHD as the source of the symbol list ("Daily symbol list (slice 176)", arch 1989-1990), of splits and dividends in `mt data ca update` (arch 721-727), and of the daemon's token-bucket throttling against EODHD quotas (arch 666-668). Stage 4 changes all three, so the architecture is wrong between stages 4 and 5. Fix: amend these sections in stage 4 and name them.

### [CONCERN] The undo machinery exceeds what the plan asks for

The plan asks for five stages, each releasable alone. It does not ask for reversal. The design adds `scripts/undo_195.py` with per-stage restores (481-487), a dry-run check (621-623) and a key-copy path (491-494). Stage 4's undo alone reverses ticker moves, rewrites split volumes through `split_store`, and restores dividends and instruments. Cut: keep the backup files, which are cheap evidence, and drop `undo_195.py`. Or keep undo for stages 1 and 2 only, and document stages 3 to 5 as forward-only with a named restore path.

### [NOTE] "A dozen modules" overstates the count of modules that use `EodhdType`

The grep finds eight modules and one migration that use `EodhdType`, outside the defining file: accuracy.py, minute_volume.py, split_refresh.py, refresh_queue.py, health_rounds.py, alpaca_minutes/plan.py, rebuild.py, minute_accounting.py, and migrations/minute.py. The decision to keep the name still holds.

### [NOTE] The final index copy is 905 in the design and 904 in the plan

The plan's own text says "all 904 indexes" and "413 of our 904 index codes," and its designed section says "905 active indexes." The design uses 905, which is the active count. A copy should cover every index code the stored rows hold, so state which list the copy reads.

### [NOTE] Two denominators for active stock rows are not reconciled

Line 367 gives 11,547 active tickers, and line 398 gives 11,973 active stock rows. The difference is probably Polygon's list against our rows, but the design doesn't say so.

### [NOTE] The frontmatter `interfaces` field is empty, but the body names what the slice provides

Line 7 is `interfaces: []`, while "Provides to Other Slices" (519) names the Polygon client and `figi`/`cik`. The plan's entry for 195 lists no interfaces, so either the field or the section should change.

### [NOTE] The new health module is not wired into `mt data health`

`mt data health` gathers its rows in `cli/commands/health.py` (imports at 199-218). `health.py` is not in the change tables. Name the wiring, so that the three new rows (576-579) actually appear.

### [NOTE] The stage-1 precondition on the minute reload names no check

The deploy "waits until `read_history_weeks` returns no week." The function exists (alpaca_minutes/plan.py:106), but no step says who runs the check or with what command. The agent can run it, so name the call.

### [NOTE] The 19 breadth series are more than the plan describes, and nothing reads them

The plan keeps "breadth (our own version)" without a list. The API readers named at 343-344 are indexes only, and none of the breadth series has a reader. If scope must shrink, the TRIN and 52-week series are the candidates to defer.

### [NOTE] The external paths cannot be checked from this session

`~/provider-compare/compare.py` ("already installed, by cron"), `/data/polygon-daily-snapshot`, `/data/backup` and `/data/provider-compare` are outside the working directory and could not be read. They are not verified.

### [PASS] The design matches the architecture amendment and the slice plan's scope

The stage split, the source list, the keep-and-end rule for indexes, the Alpaca hole-fill exception (arch 1703-1705), the `update_data_gaps` mapping for failed session reads (arch 430-435), and the `daily_session_reads` table all match the 2026-12-30 amendment. No `conflicts-with` tag is needed.

### [PASS] The design's claims about existing code that I checked hold

Confirmed: 24 files read `eodhd_type`, `eodhd_exchange` or `delisted_at_eodhd`; `DailyBar` has no `open`; `HISTORY` and the 15/30/60/60 s retry policy exist; `REMOVED_SETTINGS` is enforced at startup and pinned by two tests; `env_remove_keys` and `SERVICE_ENV_REMOVED_KEYS` exist; `read_history_weeks` exists; `sp500-snapshot.txt` holds only comments; `_NFR_SECONDS` is 3.9 s; `DAILY_REFRESH_TRAILING_SESSIONS` is 5; `PRICE_CHECK_SYMBOLS_PER_DAY` shares its value with `SPLIT_REFRESH_*`, so it needs its own number; `PassRunOutcome.INCOMPLETE` exists; the timers fire at 00:35 and 12:35 UTC; the serve port is 8100; the `'eodhd'` daily-row writers are the ones the design names; the bars-error skip of the price check (D8's "today" claim) is accurate.

### Run Digest

- Response length: 37282 chars
- Response is newline-free: no
- Tool calls made: 92
- Tool calls failed: 2
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 93
- Tokens — prompt / cached / cache write / completion / reasoning: 8151834 / 7829698 / 322060 / 201044 / not computed
- Duration: 803.4 s
- Cost: $1.12 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 29
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 29
- Finding-shaped matches — surviving validation: 29
