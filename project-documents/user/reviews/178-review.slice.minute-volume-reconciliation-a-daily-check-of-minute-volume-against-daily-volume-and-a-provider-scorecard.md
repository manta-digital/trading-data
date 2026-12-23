---
docType: review
layer: project
reviewType: slice
slice: minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261223
dateUpdated: 20261223
reviewedSha: e72f3d878d97ea4ac1e069c9d9774d09378d5942
reviewedBlob: 463d214cd290a7d8de19ed844c587bdd3ecc72d7
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md"
    chars: 24739
    sha256: d922da37ca282b969d21354e61e774d88d17ed68a327a2a84f831751dd76b6f1
    whole: true
  - key: against
    path: "project-documents/user/architecture/140-arch.data-quality-operations.md"
    chars: 95316
    sha256: b21aad579332fba9550803edf614d5bb08f9943035245f2725badb15e1c8d57e
    whole: true
filesRead:
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "src/manta_trading/cli/commands/minute_session_mass.py"
  - "src/manta_trading/cli/commands/health.py"
  - "src/manta_trading/api/http_retry.py"
  - "src/manta_trading/util/ratelimiter.py"
  - "src/manta_trading/data/adjustment/k_factor.py"
  - "src/manta_trading/data/universe/eodhd_classification.py"
  - "test/unit/cli/commands/test_data_health.py"
  - "src/manta_trading/cli/commands/health_off_tape.py"
  - "test/integration/test_health_coverage_parity.py"
  - "src/manta_trading/data/historical_minute/providers/__init__.py"
  - "scripts/cut_off_tape_fixtures.py"
  - "deploy/mt-run"
  - "test/unit/test_constants.py"
searches:
  - "grep def select_judged_session|def fetch_candidate_sessions|class CheckSeverity|INFORMATIONAL|OVERNIGHT_VOLUME_FIRST_SESSION|HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT|OFF_TAPE_SHARE_FLOOR|def et_day_start|def request_with_retry|class RetryPolicy|class RateLimiter|class EodhdType|class TradingSessionBounds|\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep SET LOCAL statement_timeout|statement_timeout|autocommit|default_transaction_read_only|SET TRANSACTION READ ONLY in /home/manta/source/repos/manta/trading-data/src"
  - "grep OVERNIGHT|2026, ?12, ?7|2026-12-07|ratio_from|ratio_to in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def health|psycopg.connect|db[-_]url|mt-health|mt-run in /home/manta/source/repos/manta/trading-data"
  - "list_files {.env_sample,.env.sample,README.md,CHANGELOG.md,test/fixtures/**/*.csv,scripts/*.py,src/manta_trading/data/historical_minute/*.py,src/manta_trading/data/quality/*.py,src/manta_trading/cli/commands/health_off_tape.py} in /home/manta/source/repos/manta/trading-data"
  - "grep minute_firing_days|MT_MINUTE_FIRING_DAYS|env_prefix in /home/manta/source/repos/manta/trading-data/src/manta_trading/config"
  - "grep CREATE DATABASE|createdb|throwaway|def .*ephemeral|def .*scratch_db|env_sample in /home/manta/source/repos/manta/trading-data/test"
  - "grep MT_EODHD|MT_FINNHUB|MT_POLYGON|MT_TIMESCALE in /home/manta/source/repos/manta/trading-data/.env_sample"
  - "grep d17f15eb|ac0c067f|e72f3d87 in /home/manta/source/repos/manta/trading-data/.git/logs"
  - "grep gather\\(|side_effect|fetchone|len\\(checks\\)|render_lines|minute session mass in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands"
  - "grep \\-\\-db-url in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep UTC|tzinfo|time\\.min|combine|00:00 in /home/manta/source/repos/manta/trading-data/scripts/fix_daily_volume_from_eodhd_copy.py"
  - "grep def gather|gather\\(|expected_names|names ==|len\\(checks\\) ==|== \\d+ checks|checks\\) ==  in /home/manta/source/repos/manta/trading-data/test"
  - "grep registry|REGISTRY|required_key|key_check|api_key_setting|PROVIDER_KEY in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep pytest\\.skip|skip_if|skipif|MT_TIMESCALE_TEST_URL in /home/manta/source/repos/manta/trading-data/test/integration/conftest.py"
  - "grep minute-volume|minute_volume|minute-scorecard|minute_scorecard|alpaca_trades in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "list_files src/manta_trading/**/*{registry,provider,providers}*.py in /home/manta/source/repos/manta/trading-data"
  - "grep pytest\\.skip|skip\\(|skipif|TEST_URL in /home/manta/source/repos/manta/trading-data/test/conftest.py"
  - "grep key|PROVIDER|def |class  in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/provider.py"
  - "grep api_key_env|class ProviderProfile|PROVIDER_PROFILES|def .*key in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def get_profile|api_key_env\\s*[:=]|class ProviderProfile|class ProviderType in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep 178|179|180|921|minute-volume|minute volume|scorecard|reconcil in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "list_files src/manta_trading/**/{minute_session_mass,health,health_off_tape,off_tape_store,http_retry,ratelimiter,eodhd_classification,constants}.py in /home/manta/source/repos/manta/trading-data"
  - "list_files {.env_sample,.gitignore,scripts/*.py,README.md,CHANGELOG.md} in /home/manta/source/repos/manta/trading-data"
  - "grep OVERNIGHT_VOLUME_FIRST_SESSION|OFF_TAPE_SHARE_FLOOR|HEALTH_MINUTE_SESSION|MINUTE_VOLUME|SCORECARD|alpaca|ALPACA|statement_timeout|STATEMENT_TIMEOUT in /home/manta/source/repos/manta/trading-data"
  - "grep QueryCanceled|statement_timeout|STATEMENT_TIMEOUT|except psycopg|INFORMATIONAL|severity= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep except|Timeout|timeout|QueryCanceled|return HealthCheck in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/health_coverage.py"
  - "grep OVERNIGHT_VOLUME_FIRST_SESSION|OFF_TAPE_SHARE_FLOOR|HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT|HEALTH_MINUTE_SESSION_SYMBOL_MIN_BARS|HEALTH_MINUTE_SESSION_MIN_SYMBOLS|HEALTH_MINUTE_SESSION_CALENDAR|COVERAGE_PARITY_STATEMENT_TIMEOUT|OFF_TAPE_DAY_TZ|MT_ALPACA|alpaca_api|eodhd_api_key|EODHD_API_KEY|finnhu\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep class EodhdType|INDEX|def et_day_start|def compute_k_factor|def adjusted|ratio_to|ratio_from in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep INFORMATIONAL in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep OVERNIGHT_VOLUME|MINUTE_VOLUME_|SCORECARD|alpaca|minute_volume|minute-volume|minute_scorecard in /home/manta/source/repos/manta/trading-data"
  - "grep def _adjusted|def adjusted|dates_in|def _fetch_splits|FROM splits|def .*split in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/adjustment"
  - "grep health_(minute|value_parity|off_tape|coverage)|gather\\(|check_minute_session_mass|minute session mass|verdict_line|healthy in /home/manta/source/repos/manta/trading-data/test"
  - "grep len\\(checks\\)|len\\(rows\\)|== \\d+ checks|checks\\) ==|counted|failing of|of \\d+ checks|\"minute session mass\"|off-tape share|value parity in /home/manta/source/repos/manta/trading-data/test"
  - "grep minute_session|session_mass|minute session|health in /home/manta/source/repos/manta/trading-data/test/unit/deploy/test_units.py"
  - "grep ExecStart|Exec=|mt-health|mt-run in /home/manta/source/repos/manta/trading-data"
  - "grep def gather|gather\\(|_newest|fetch_off_tape_counts|fetch_session_mass|check_minute_session_mass in /home/manta/source/repos/manta/trading-data/test/integration"
  - "grep --db-url|db_url: str|\"--db-url\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "list_files {src/manta_trading/data/historical_minute/*.py,src/manta_trading/data/quality/*.py,src/manta_trading/cli/commands/health_*.py,test/fixtures/*/,deploy/**/mt-run*,bin/mt-run*,scripts/mt-run*} in /home/manta/source/repos/manta/trading-data"
  - "grep ^(from|import) .*(cli|data\\.quality|historical_minute) in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality"
  - "grep ^class |^@dataclass|^    def |^def  in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/historical_minute/data_structures.py"
  - "grep ^\\.env|^/?\\.env in /home/manta/source/repos/manta/trading-data/.gitignore"
  - "grep eodhd_type\\s+(TEXT|text|VARCHAR)|extended_close_utc\\s|minute_firing_days.*=|MT_MINUTE_FIRING_DAYS in /home/manta/source/repos/manta/trading-data"
  - "list_files {restore-20261213/conf/postgresql.conf,eodhd-final-pull/eod/SPY.json.gz} in /data"
  - "grep ^MT_ALPACA_API_(KEY|SECRET)= in /home/manta/source/repos/manta/trading-data/.env"
  - "grep docstring|__doc__|ast\\.|Final|inspect\\.|def test_.*(doc|named|constant) in /home/manta/source/repos/manta/trading-data/test/unit/test_constants.py"
turns: 75
promptTokens: 6083231
cachedTokens: 5585211
cacheWriteTokens: 497954
completionTokens: 320417
durationSeconds: 1307.0
costUsd: 1.32264
runId: run-20261223-p4-3f3ba52a
squadronVersion: 0.26.1
findings:
  - id: F001
    severity: concern
    category: architecture
    summary: "Alpaca trades client adds a second provider and trade-level data that architecture 140 excludes"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:67-68 and :310-313"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F002
    severity: concern
    category: error-handling
    summary: "Statement timeout and connection mode are unspecified for the two new commands"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:256-257, :265-266, :273"
  - id: F003
    severity: concern
    category: duplication
    summary: "The as-traded split factor re-derives math that `compute_k_factor` already owns"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:144-146"
  - id: F004
    severity: concern
    category: contract
    summary: "`judge_session_volume` has two input types in the design, and slice 180 is told the other one"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:112 and :396-397"
  - id: F005
    severity: concern
    category: verification
    summary: "A success criterion requires AAPL on Alpaca, which the design says was never measured"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:418-419 and :478"
  - id: F006
    severity: concern
    category: arithmetic
    summary: "The liquid-symbol split counts do not add up"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:147-148"
  - id: F007
    severity: concern
    category: manual-step
    summary: "The fixture script is handed to a person to run by hand"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:339-340"
  - id: F008
    severity: concern
    category: under-specification
    summary: "The health row has no precedence rule when a session has neither daily nor minute bars"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:242-243 and :509-510"
  - id: F009
    severity: concern
    category: architecture
    summary: "An all-symbol collection failure reads as \"parked\" and is not counted in the row"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:178-180, :243, :246-254"
  - id: F010
    severity: concern
    category: error-handling
    summary: "Scorecard on a database with no minute bars exits 0 with zero figures"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:300 and :283-299"
  - id: F011
    severity: concern
    category: wrong-claim
    summary: "The span rule's cut-over constant is cited as existing and is not defined anywhere"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:157 and :117"
  - id: F012
    severity: concern
    category: error-handling
    summary: "The Alpaca paging loop has no stop rule or deadline, and concurrent failure is undefined"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:312-319"
  - id: F013
    severity: concern
    category: proportionality
    summary: "Concurrent symbol fetches add cost that the 200-request limit already sets"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:314-316"
  - id: F014
    severity: concern
    category: operator-walkthrough
    summary: "Walkthrough step 2 needs a throwaway test database that the prerequisites do not name"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:88-93 and :461"
  - id: F015
    severity: concern
    category: error-handling
    summary: "A timeout on the new health row ends the whole health run with exit 2"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:256-259"
  - id: F016
    severity: concern
    category: error-handling
    summary: "`request_with_retry` does not raise on 401, 403 or 404, so \"any failure ends the run with exit 2\" is not what the helper does"
    location: "src/manta_trading/api/http_retry.py:81-92"
  - id: F017
    severity: concern
    category: architecture
    summary: "Completeness is folded into the quality verdict"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:178-180"
  - id: F018
    severity: concern
    category: correctness
    summary: "The \"sound\" baseline is a constructed number, not a measured sound session"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:207-209"
  - id: F019
    severity: concern
    category: dependency
    summary: "A provider module returns a type from the scorecard layer"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:115-116"
  - id: F020
    severity: concern
    category: testability
    summary: "The integration test cannot carry the span requirement it states"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:426-428"
  - id: F021
    severity: concern
    category: proportionality
    summary: "Scope and knobs beyond the plan, and beyond any consumer"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:266"
  - id: F022
    severity: note
    category: data-provenance
    summary: "Faulty fixtures use the backup's pre-correction daily volume, and D8 does not say so"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:342-344 and :449-450"
  - id: F023
    severity: note
    category: documentation
    summary: "The health-row example shows fixture-model numbers as production output"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:374-378"
  - id: F024
    severity: note
    category: documentation
    summary: "The Overview promises \"the same judgement\" from minute-volume, but a session with no bars is INFO in health and FAIL in minute-volume"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:43-44 and :509"
  - id: F025
    severity: note
    category: architecture
    summary: "The reconciliation sums raw volume, which departs from the architecture's eligible-volume convention without saying so"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:168"
  - id: F026
    severity: note
    category: architecture
    summary: "Missing minute bars are judged by the quality rule, which the architecture keeps for gap detection"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:178-180"
  - id: F027
    severity: note
    category: test-breakage
    summary: "The existing gather unit test stubs every new health source; the new row would run against its MagicMock"
    location: "test/unit/cli/commands/test_data_health.py:619-678"
  - id: F028
    severity: note
    category: under-specification
    summary: "The overnight span needs the previous session's row, and a missing previous row is not specified"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:157-158"
  - id: F029
    severity: note
    category: under-specification
    summary: "Partial output before exit 2 is undefined, and one test refers to samples the scorecard does not have"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:520-521"
  - id: F030
    severity: note
    category: under-specification
    summary: "The health row's timing assumes a daily minute pass, but architecture 140 records a weekly minute firing"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:54-55 and :236-237"
  - id: F031
    severity: note
    category: proportionality
    summary: "`--json` on `minute-volume` and the after-close line have no named consumer"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:266 and :291-292"
  - id: F032
    severity: pass
    category: verified-claim
    summary: "The names the design takes from existing code exist with the shapes it uses"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:97-104"
  - id: F033
    severity: pass
    category: verified-claim
    summary: "Minute session mass fails on a session with no bars, as D4 says"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:252"
  - id: F034
    severity: pass
    category: verified-claim
    summary: "Daily bars are stamped 00:00 UTC on the session date, as D1 assumes"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:169"
  - id: F035
    severity: pass
    category: verified-claim
    summary: "Credentials travel in headers, and the request helper logs only the URL"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:313"
  - id: F036
    severity: pass
    category: verified-claim
    summary: "The rejected provider-registry alternative is described accurately"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:331-333"
  - id: F037
    severity: note
    category: documentation
    summary: "One Alpaca check in D1 does not account for every stock"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:162-163"
  - id: F038
    severity: note
    category: documentation
    summary: "The JPM \"volume EODHD counted\" figure does not reconcile with the section's own numbers"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:325-327"
  - id: F039
    severity: note
    category: under-specification
    summary: "The parked INFO row needs `ok=False`"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:246-248"
  - id: F040
    severity: note
    category: performance
    summary: "The new health query reads raw `minute_ohlcv`, which its sibling forbids"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:125"
  - id: F041
    severity: note
    category: correctness
    summary: "A nullable `eodhd_type` silently drops symbols"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:174-176"
  - id: F042
    severity: note
    category: under-specification
    summary: "Thresholds and condition codes appear as literals, and the unlisted-code default is silent"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:189-191"
  - id: F043
    severity: note
    category: duplication
    summary: "Two session types and two readers of `trading_sessions`"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:112"
  - id: F044
    severity: note
    category: implementation
    summary: "The health module needs a lazy import, which the design does not mention"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:113"
  - id: F045
    severity: note
    category: under-specification
    summary: "Alpaca client details are missing"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:312-317"
  - id: F046
    severity: note
    category: testability
    summary: "Test Cases omit decided behaviour"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:320-321"
  - id: F047
    severity: note
    category: operator-walkthrough
    summary: "Walkthrough step 5 uses `sudo` where `mt-run` does not need it"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:489"
  - id: F048
    severity: note
    category: verification
    summary: "\"Same figures as the health row\" can fail for a reason the design documents"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:414-415"
  - id: F049
    severity: note
    category: documentation
    summary: "The walkthrough's difference from D3 is attributed to one cause only"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:449-451"
  - id: F050
    severity: pass
    category: alignment
    summary: "Plan scope and consumed interfaces match the code"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:95-104"
  - id: F051
    severity: pass
    category: correctness
    summary: "The parked INFO state hides no failure"
    location: "project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:250-252"
---

# Review: slice — slice 178

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 29 findings | $0.5926 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 29 findings | $0.7275 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 28 → 21 findings | $0.0025 |

## Findings

### [CONCERN] Alpaca trades client adds a second provider and trade-level data that architecture 140 excludes

Architecture 140 says "One provider per granularity (EODHD by default)" (lines 32-33), defers a secondary provider to "a separate slice when justified" (lines 1674-1675), and puts tick data out of scope (lines 35-36). The design adds `AlpacaTradesClient` and a trade-level read path. The slice plan does name Alpaca trades for 178 (entry 38, item 2), so the design follows the plan and the architecture is stale. Fix: amend 140's scope to allow a read-only verification source that stores nothing, and say so in the design's Technical Scope. Bringing the design back to 140 would remove 178's Alpaca scope and change 180's contract, which is why this is tagged.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Alpaca as a second vendor is not reflected in arch 140's scope" (project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:67-68)

Arch 140 says "One provider per granularity (EODHD by default)" (L32-33). Its future-work item says a cross-vendor audit is added "when a second vendor is integrated" (L1685-1688). This slice integrates a second market-data vendor, read-only. The design's arch update (L71, L431-433) adds only a reconciliation section.

Plan entry 178 asks for the Alpaca source, so the plan is consistent with the design. Arch 140 still says one provider. Either amend its Scope and future-work text to describe Alpaca as a comparison reference that stores nothing, or record the decision in 140 before implementation. Dropping Alpaca would change this slice's scope and slice 180's contract, which is why this finding is tagged.

### [CONCERN] Statement timeout and connection mode are unspecified for the two new commands

The health query runs `SET LOCAL statement_timeout` (256-257). `SET LOCAL` only holds inside a transaction. Architecture 140 says that under autocommit "SET LOCAL is discarded and the timeout would silently stay 0 (unlimited)" (lines 1490-1492). The design gives no timeout or connection mode for `minute-volume` or `minute-scorecard`, and says only "opened read-only" (273), with no mechanism. The repo already has one: `-c default_transaction_read_only=on` in `src/manta_trading/cli/tick_composed.py:75`. Fix: state non-autocommit with `SET LOCAL`, or plain `SET`; name the read-only mechanism; and give the CLI paths a connect timeout like `health.py:299-301`.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The range command has no statement timeout, and its transaction mode is unstated" (project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:264-275)

D5 opens the connection read-only (L273) but sets no statement timeout, and its failure modes are not stated. A range such as `--from 2020-01-02 --to 2028-12-29` runs about 2,000 sessions at 0.3-0.5 s each, roughly 15 minutes. The project rule is "Set statement_timeout for long-running queries" (`project-documents/ai-project-guide/project-guides/rules/sql.md:62`).

D4 copies `SET LOCAL`, which is discarded on an autocommit connection (arch 140 L1490-1492). The design must state the transaction mode, or set the timeout at connect. It must also say what a timeout or a mid-range error does to lines already printed (exit 2, partial output). `--json` (L266) cannot stream as written, so its format needs naming (NDJSON, or one array written at the end).

### [CONCERN] The as-traded split factor re-derives math that `compute_k_factor` already owns

D1 defines as-traded volume as stored volume divided by the product of `ratio_to / ratio_from`. Architecture 140 calls `compute_k_factor` "the single source of truth for adjustment math" (lines 412-425). `src/manta_trading/data/adjustment/k_factor.py:167-177` already multiplies `ratio_from / ratio_to` over splits after the target date. The design's factor equals `compute_k_factor(symbol, session_date, splits, [], {})`. Fix: call that function, or extract its split loop, instead of adding a second implementation. The design's "not after today" bound is not in `compute_k_factor`, so state where it is applied.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D1 re-derives split adjustment that already exists as `compute_k_factor`" (project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:144-146)

Arch 140 names `compute_k_factor` the "single source of truth for adjustment math" (L415) and says its math "is preserved and used by the new `adjusted()`" (L1731-1749). D1 writes a second product over splits: as-traded = stored ÷ Π(ratio_to/ratio_from). `src/manta_trading/data/adjustment/k_factor.py:167-177` already computes this for splits with `ex_date > target_date`.

Calling `compute_k_factor(symbol, session_date, splits=..., dividends=[], prev_closes={})` returns the split factor (both collections must be non-None, L156), and as-traded = stored × that factor. D1's extra clause, "not after today", is not in `compute_k_factor`. The design should pre-filter the split list to `ex_date ≤ today` and say so. Same arithmetic, one source.

### [CONCERN] `judge_session_volume` has two input types in the design, and slice 180 is told the other one

The component row makes the pure `judge_session_volume` take `SessionVolume` (the counts). The integration section says 180 gets a judge "which takes ratios from any source". 180 cannot build against both. Fix: name the input type and signature in Component Structure, and make the Provides line match.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Slice 180 is promised a judge interface the component table does not define" (project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:395-397)

Provides (L395-397) says `judge_session_volume` "takes ratios from any source". The component table (L112) defines it as pure over `SessionVolume` (the counts). A caller holding per-symbol (minute sum, daily volume) pairs from a new bar source has no entry point. Specify the input as per-symbol records, with a single function that builds the counts for both the health row and slice 180.

### [CONCERN] A success criterion requires AAPL on Alpaca, which the design says was never measured

The criterion requires all 15 default symbol-sessions to read 0.99–1.01 with no block (418-419). The walkthrough says "`AAPL` was not measured" (478), and D7 reports 12 measured (325-326). The criterion cannot be evidenced from what the design contains. Fix: measure AAPL on the three sessions, or cut the criterion to 12 and say why AAPL is out.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The Alpaca success criterion covers 15 symbol-sessions; the walkthrough measures 12" (project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:418-419)

L418-419 require a ratio of 0.99 to 1.01 and no block "for all 15 default symbol-sessions". D7 measures 12 (L325-326). Walkthrough step 4 says "`AAPL` was not measured" (L478) and its table has four symbols (L480-485). AAPL is in `SCORECARD_SYMBOLS`. Measure AAPL before the criterion stands, or state the criterion for 12 and track AAPL separately.

### [CONCERN] The liquid-symbol split counts do not add up

"Of 182 liquid symbols that split after 2026-06-02, 146 have a ratio between 0.5 and 2 ... and 38 without it." 146 + 38 = 184. Either the total or one count is wrong. The date 2026-06-02 is also not explained. These counts are the evidence for D1's "most of the rest" decision.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D1's split count does not add up" (project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:147-148)

"Of 182 liquid symbols that split after 2026-06-02, 146 have a ratio between 0.5 and 2 with the factor and 38 without it." 146 + 38 = 184. Either the total or a count is wrong. This split is the evidence for applying the factor at all, so it needs to be right.

### [CONCERN] The fixture script is handed to a person to run by hand

"It is run once by hand and the files are committed." Its inputs are local: the restored backup and the EODHD copy under `/data`. The only operator-side step is starting the backup with `pg_ctl` (89-91). Fix: give the exact command line and its inputs, and have the agent run it. If the agent cannot reach the backup, say so and leave only that start step to the operator.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The fixture script is "run once by hand", with no command, no arguments and no rerun rule" (project-documents/user/slices/178-slice.minute-volume-reconciliation-a-daily-check-of-minute-volume-against-daily-volume-and-a-provider-scorecard.md:339-340)

This step is handed to a person, but the agent can run it. Its inputs are local and were verified present: the restored backup socket, `/data/eodhd-final-pull/eod/`, and the Alpaca entries in `.env`. `scripts/cut_off_tape_fixtures.py:18-21` is a developer-run script that takes `--db-url`, and the agent runs it.

The design gives no argument list (backup URL, EODHD directory, Alpaca fetch with a page limit) and no rerun rule. A killed run leaves partial CSVs. Name the command, for example `uv run python scripts/cut_minute_volume_fixtures.py --db-url "$RESTORE" --eodhd-dir /data/eodhd-final-pull/eod`, state that a rerun overwrites every file, and have the agent run it.

### [CONCERN] The health row has no precedence rule when a session has neither daily nor minute bars

The state table gives "no daily bars → FAIL" (242) and "no minute bars for any symbol → INFO" (243). With both missing it gives two answers, and the test cases (509-510) cover one each. The daily pass not yet having collected the judged session, while minute bars are parked, is an ordinary day. Fix: state the order (missing daily bars should FAIL) and add a test line for the both-missing case.

Reviewer: haiku-xhigh, run 1

### [CONCERN] An all-symbol collection failure reads as "parked" and is not counted in the row

D2 says a missing exchange "shows up without a rule of its own" (178-180), through the out-of-band count. D4 maps zero bars for every symbol to INFO, not counted (243), with the text "equity minutes are parked, or the pass did not collect" (246-248). Once 180 loads the judged session (250-251), there is no parked state left, so a failed load reads as "parked" in this row. The overall verdict still fails through `minute session mass`, which fails on zero bars (`minute_session_mass.py:257-261`), so the problem is diagnostic rather than silent. The design's own argument against a parked setting (253-254) applies to this data-keyed INFO too. Fix: once 180 is live, zero bars should FAIL, or the INFO should key on `data_gaps` or the pass record. Correct D2's claim to name `minute session mass` as the zero-bar detector.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Scorecard on a database with no minute bars exits 0 with zero figures

"Exit 0 when it ran" (300) applies even when a symbol-session has no stored bars, so the stored source would print a minute sum of 0 and a ratio of 0 for every symbol. The design says the walkthrough's `--source alpaca` run uses no `--db-url` (475), so the configured production database, which the design says holds no minute bars (420-421, 437-438), is the easy default. The test list covers only a missing daily bar (523). Fix: a symbol-session with no stored minute bars exits 2 naming the session, and add that test line.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The span rule's cut-over constant is cited as existing and is not defined anywhere

The span table keys on `OVERNIGHT_VOLUME_FIRST_SESSION` (157). Searching `src/manta_trading` finds no such name, and the Component Structure says only that `constants.py` holds "every threshold" (117). The constant decides which span rule applies to every judged session. Fix: list it under `constants.py` with its value (2026-12-07) and the measurement behind it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The Alpaca paging loop has no stop rule or deadline, and concurrent failure is undefined

The design covers failed requests (`request_with_retry`, 318-319). It does not say the loop ends on a null `next_page_token`, nor cap pages or set a per-session deadline. `RetryPolicy` timeouts (`api/http_retry.py:32-33`, 10 s connect and 30 s read) bound each request, not the session, so a server that keeps returning a token, or stalls between pages, hangs the run. It is also unstated what happens to other in-flight symbol fetches when one fails (314-316), and whether finished lines print before exit 2. Fix: state the end condition, a page cap or stall deadline, and cancellation of in-flight fetches.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Concurrent symbol fetches add cost that the 200-request limit already sets

About 350 requests at 200 a minute take at least 1.75 minutes whatever the concurrency, and the design itself says "about two minutes" (316). Fetching the symbols "at the same time" adds in-flight state, failure cancellation (the finding above), and a second path to test, for no shorter run. Cut: fetch the symbol-sessions one after another under the same `RateLimiter`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Walkthrough step 2 needs a throwaway test database that the prerequisites do not name

The prerequisites say the backup is "for fixtures and the walkthrough, not for tests" and list no test database. The integration test (426-428) needs `MT_TIMESCALE_TEST_URL`. `test/conftest.py:121-127` makes a missing variable fail the run rather than skip it, and `.env_sample:113` has it commented out. In a clean `.env`, `uv run pytest -k minute_volume` fails. Fix: list `MT_TIMESCALE_TEST_URL` in the prerequisites for step 2.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A timeout on the new health row ends the whole health run with exit 2

D4 says a timeout "ends the run with exit 2, as for `minute session mass`". In the code that discards every other row. `gather` lets `psycopg.Error` propagate, and `data_health` prints only the early rows and exits 2 (`src/manta_trading/cli/commands/health.py:304-318`). The newer convention in the same package treats a timeout as a failing row and keeps gathering. `health_coverage.py:120-138` runs the check in a savepoint and returns a failing `HealthCheck`. `test/integration/test_health_coverage_parity.py:76-92` pins that `gather` continues. Arch 140 (L1904-1905) says the same for parity timeouts.

The savepoint matters. A caught `QueryCanceled` on the shared, non-autocommit connection aborts the transaction, and every later query in `gather` (off-tape, value parity, Kalshi) then fails. Fix: run the new query inside `conn.transaction()`, turn `QueryCanceled` into a failing row, and drop "exit 2".

Reviewer: haiku-xhigh, run 2

### [CONCERN] `request_with_retry` does not raise on 401, 403 or 404, so "any failure ends the run with exit 2" is not what the helper does

The helper raises only for retryable codes, and only after the last attempt (`raise_for_status()` at L90). Every other response, including 401, 403, 404 and 500, is returned at L92 with no error. The docstring (L57-58, L71-73) says otherwise. Transport errors outside the three retried types, such as `httpx.ConnectError`, propagate raw.

A client that parses the body of a 403 (a bad key, or the free plan refusing recent SIP data) can read a missing `trades` key or an empty page and print a ratio. D7 (L318-319) must say how each response is checked, which exceptions are caught (`httpx.HTTPError`, JSON decode errors), and that the run exits 2 naming symbol and session.

The limiter is also under-specified. `RateLimiter` (`src/manta_trading/util/ratelimiter.py:24-52`) counts entries, not HTTP attempts. Retries made inside `request_with_retry` are not counted, so "200 requests a minute" (L314-315) holds only if the limiter wraps each attempt. The design should say how.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Completeness is folded into the quality verdict

"A liquid symbol with no minute bars has a ratio of 0 and counts as out of band. That makes a missing exchange or a half-finished collection show up without a rule of its own." Arch 140 separates the two. Gap detection asks whether a session is there at all (L61-66), and "Conflating completeness with quality produces noise" (L70-71). This design does the conflation on purpose.

Quality checks in health do have arch precedent (off-tape, value parity), so the placement is acceptable. The fix is to report no-bar symbols as a separate completeness figure in the row's detail, and judge the band over symbols with bars. Otherwise the design must justify the conflation against L70-71.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The "sound" baseline is a constructed number, not a measured sound session

"Sound sessions reach 9.7%" comes from taking the final daily volume as the minute sum (L207-209). D8 builds the sound fixture the same way (L345-348). That measures daily revision noise and contains no minute-bar error. The 25% limit sits between this constructed 9.7% and the real faulty 64.6%, so half its calibration is not a measurement. The success criterion "passes the sound 2026-12-04 fixture" (L412-413) passes by construction.

Label the figure as revision-only noise. The only real evidence for a correct minute sum is the Alpaca sample (L224-226: 30 of 30 stocks in band), which covers 30 stocks, not a session.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A provider module returns a type from the scorecard layer

`MinuteVolumeBar` lives in `data/quality/minute_scorecard.py` (L115). D7 says the Alpaca source is "a function from symbol and window to a list of `MinuteVolumeBar`" (L305-306), and `volume_by_minute` sits in `data/historical_minute/alpaca_trades.py` (L116). The provider layer therefore imports a quality-layer type, and slice 180's ingest path inherits a dependency on a scorecard module.

The `StrEnum` and the two source functions are not assigned to any module in the table, so which module composes them is unclear. Put `MinuteVolumeBar` in `data/historical_minute/` beside `data_structures.py`, and name the composing module.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The integration test cannot carry the span requirement it states

The requirement is "one minute bar per symbol", yet the same test must include "bars on both sides of the overnight span". The D8 market fixture carries one minute sum per symbol (L342-344), so a span boundary cannot be expressed. Either add span-edge bars to the fixture format (for example, two timestamped sums per symbol), or move the boundary cases to `SessionWindow` unit tests and drop "bars on both sides" from the integration requirement.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Scope and knobs beyond the plan, and beyond any consumer

Plan entry 178 asks for "a fixed set of symbols and sessions" (`project-documents/user/architecture/140-slices.data-quality-operations.md:117`). Candidates to cut or defer:

- `--symbols` and `--sessions` overrides (L282-283, L368-369). The plan does not ask for them.
- `--json` on `minute-volume` (L266, L367). Slice 179 consumes lines (L394-395), so nothing names a consumer for JSON.
- "Patterns and Conventions" (L354-358), which restates the general rules.
- The measurement tables in D3 (L193-218) and the second table in the walkthrough (L452-457). They repeat the same sessions with different counts. Move them to the fixture README and keep one line each.
- Evidence prose in D1 (L160-163) and D3 (L224-226), which belongs in the same README.

`minute-volume` itself is not in plan 178, which names a health check and a scorecard. Slice 179 justifies it (L394-395), so keep it and say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] Faulty fixtures use the backup's pre-correction daily volume, and D8 does not say so

The Overview says every figure was measured on daily volumes corrected on 2026-12-21 (48-50). The walkthrough says the backup's daily bars predate the correction (449-450). D8 takes the faulty fixtures' "stored daily volume" from the backup without saying which volume, while the sound fixture explicitly uses first-stored volume (347-348). Fix: state the daily-volume source for each fixture, and that the D3 table uses corrected figures.

Reviewer: haiku-xhigh, run 1

### [NOTE] The health-row example shows fixture-model numbers as production output

The OK line for 2026-12-04 (375) uses the sound-model counts from D3 (152 above, 29 below, 36 without bars, 2,283 liquid). Those come from a synthetic minute sum (347-348). The design says production holds no minute bars (420-421), so that row cannot print there. Label the example as fixture output.

Reviewer: haiku-xhigh, run 1

### [NOTE] The Overview promises "the same judgement" from minute-volume, but a session with no bars is INFO in health and FAIL in minute-volume

Lines 268-269 and 509 make a no-bars session INFO in the health row and FAIL in `minute-volume`. The success criterion (414-415) promises "the same figures", which is accurate. Reword the Overview so it does not claim the same verdict.

Reviewer: haiku-xhigh, run 1

### [NOTE] The reconciliation sums raw volume, which departs from the architecture's eligible-volume convention without saying so

"All bars are summed, without the `off_tape` filter." Architecture 140's off-tape section (lines 1772-1805) and the rollup amendments make eligible volume the read convention. Summing raw volume is right for a check that must see the copies, but the design should say the verdict deliberately includes marked-minute volume, so a later reader does not take it for an inconsistency.

Reviewer: haiku-xhigh, run 1

### [NOTE] Missing minute bars are judged by the quality rule, which the architecture keeps for gap detection

Architecture 140 separates completeness (session present, `data_gaps`) from quality, and says conflating them "produces noise" (lines 61-71). D2 makes zero-bar symbols count as out of band on purpose, to avoid a new rule. That can work under a 25% limit, but the design should say it is an exception and why `data_gaps` is not used for judged minute sessions.

Reviewer: haiku-xhigh, run 1

### [NOTE] The existing gather unit test stubs every new health source; the new row would run against its MagicMock

The test patches each check source and notes that its connection "is a MagicMock". An unpatched minute-volume row would run its SQL against that mock. The mock's `fetchone` returns a fixed tuple, so the row would produce a verdict from mock data without raising, and the test asserts only names. Fix: add a stub, and assert the new row's name and verdict in that test.

Reviewer: haiku-xhigh, run 1

### [NOTE] The overnight span needs the previous session's row, and a missing previous row is not specified

For sessions from 2026-12-07 the span starts at "the previous session's extended close" (158). A calendar gap or a first session with no previous row has no stated result. Add a test line: a missing previous session exits 2, naming the session.

Reviewer: haiku-xhigh, run 1

### [NOTE] Partial output before exit 2 is undefined, and one test refers to samples the scorecard does not have

The test says "no figures printed for the run's remaining samples" (521). The scorecard has symbol-sessions, not samples. D6 and D7 do not say whether finished symbol-sessions print before a failure. Fix: say whether they print, and reword the test line to match.

Reviewer: haiku-xhigh, run 1

### [NOTE] The health row's timing assumes a daily minute pass, but architecture 140 records a weekly minute firing

The Overview promises that a fault "fails at the first health run after the session is collected" (54-55). Architecture 140 says `MT_MINUTE_FIRING_DAYS` moved minute collection to "one collecting firing a week" (lines 326-329). Minute bars for a session therefore arrive on the weekly firing. "Within a day" (237) reads as a statement about daily bars. State the minute cadence so the timing claim holds.

Reviewer: haiku-xhigh, run 1

### [NOTE] `--json` on `minute-volume` and the after-close line have no named consumer

Slice 179 uses the text lines and 180 uses the judge function, so no one consumes `--json`. The after-close line (top three minutes) is in no success criterion; the hours line and the repeated block are. Cut `--json` and the after-close line, or move them to 179 if it needs them.

Reviewer: haiku-xhigh, run 1

### [PASS] The names the design takes from existing code exist with the shapes it uses

`select_judged_session` and `fetch_candidate_sessions` (`minute_session_mass.py:92`, `:120`), `HealthCheck` and `CheckSeverity.INFORMATIONAL` (`health.py:69-90`), `et_day_start` (`data/quality/off_tape_store.py:40`), `RetryPolicy` and `request_with_retry` (`api/http_retry.py:21`, `:44`), `RateLimiter` (`util/ratelimiter.py:7`, async), `EodhdType.INDEX` (`data/universe/eodhd_classification.py:21`), and `HEALTH_MINUTE_SESSION_STATEMENT_TIMEOUT` (`constants.py:174`) all exist as the design uses them. `util/threadedratelimiter.py` defines a second `RateLimiter`, so D7's module path is the one to keep.

Reviewer: haiku-xhigh, run 1

### [PASS] Minute session mass fails on a session with no bars, as D4 says

`check_minute_session_mass` returns `ok=False` when bars per minute is below the floor, and zero bars gives zero per minute (`minute_session_mass.py:257-261`).

Reviewer: haiku-xhigh, run 1

### [PASS] Daily bars are stamped 00:00 UTC on the session date, as D1 assumes

`scripts/fix_daily_volume_from_eodhd_copy.py:107` builds daily bar times as `datetime(y, m, d, tzinfo=UTC)`.

Reviewer: haiku-xhigh, run 1

### [PASS] Credentials travel in headers, and the request helper logs only the URL

`request_with_retry` logs the URL and status (`api/http_retry.py:84-87`, `:98-101`), not headers, so header placement keeps the keys out of logs and error text. The design should keep that placement.

Reviewer: haiku-xhigh, run 1

### [PASS] The rejected provider-registry alternative is described accurately

`ProviderProfile` has one `api_key_env` field (`providers/profiles.py:21`), so a registry key check covers one key per provider, as D7 says.

Reviewer: haiku-xhigh, run 1

### [NOTE] One Alpaca check in D1 does not account for every stock

"28 of 30 on 2026-12-08, with one stock at 0.54" accounts for 29 of 30. State the 30th.

Reviewer: haiku-xhigh, run 2

### [NOTE] The JPM "volume EODHD counted" figure does not reconcile with the section's own numbers

Stored minute sum 11,051,922 minus Alpaca-accepted volume (1.0012 × 5,735,172 ≈ 5,741,060) is about 5,310,862, not 5,422,540. The 5,422,540 is the Alpaca volume the rule excludes. The difference of about 111,678 (roughly 2% of daily volume) is EODHD's missing volume. Restate it as "the rule excludes 5,422,540 shares of Alpaca trades."

Reviewer: haiku-xhigh, run 2

### [NOTE] The parked INFO row needs `ok=False`

`_status` prints `OK` for any passing check, whatever its severity (`src/manta_trading/cli/commands/health.py:250-253`). The tick rows set `ok=False` with `CheckSeverity.INFORMATIONAL` to print INFO (`health_tick.py:131`). The design should name the form: `HealthCheck(name, False, detail, CheckSeverity.INFORMATIONAL)`.

Reviewer: haiku-xhigh, run 2

### [NOTE] The new health query reads raw `minute_ohlcv`, which its sibling forbids

`fetch_session_mass` documents "NEVER raw `minute_ohlcv`" (`src/manta_trading/cli/commands/minute_session_mass.py:168-170`). The design needs one sentence on why it departs: the 4h caggs are UTC-bucketed (arch 140 L1811-1812), so their buckets cannot cut ET spans exactly. The 0.3-0.5 s figure comes from the restored backup, which should be stated for an hourly run.

Reviewer: haiku-xhigh, run 2

### [NOTE] A nullable `eodhd_type` silently drops symbols

`eodhd_type` is a nullable `TEXT` (`src/manta_trading/market/schema/migrations/minute.py:1394`). `eodhd_type <> 'INDEX'` evaluates to NULL for NULL rows, which drops them without a count. Write `eodhd_type IS DISTINCT FROM 'INDEX'`, or count the NULLs. Arch 141's pre-flight says the column is populated, which makes this unlikely, but it would be silent when it fails.

Reviewer: haiku-xhigh, run 2

### [NOTE] Thresholds and condition codes appear as literals, and the unlisted-code default is silent

The band (0.95 to 1.05), the 25% limit, the 1,000-symbol floor, the 1,000,000-share liquidity floor, the condition codes M, Q and 9, and the update flags appear as literals. Patterns (L356-357) says thresholds are named constants, and the component table (L117) says `constants.py` holds every threshold. Name each one. Also, "true otherwise" (L324-325) counts any unlisted or new condition code toward volume without a signal. State that policy and test one unknown code.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two session types and two readers of `trading_sessions`

`TradingSessionBounds` already exists in `minute_session_mass.py`, and `fetch_candidate_sessions` calls itself "the only place `trading_sessions` is read for this check" (L129). The design adds `SessionWindow` with its own reader in `data/quality`, which needs the extended bounds that `fetch_candidate_sessions` does not select (L144-145). Say why the new reader is needed, and whether the two session types share one definition. "The health row passes the session's date" (L119-120) also needs the ET-date conversion that `health_off_tape.py:53` performs.

Reviewer: haiku-xhigh, run 2

### [NOTE] The health module needs a lazy import, which the design does not mention

`health_minute_volume.py` imports `HealthCheck` from `health.py`, so `health.py` must import it inside `gather`, as it does for off-tape, value parity and coverage (`src/manta_trading/cli/commands/health.py:180-212`). The design says "as in `health_off_tape.py`" but does not name this.

Reviewer: haiku-xhigh, run 2

### [NOTE] Alpaca client details are missing

- `request_with_retry` and `RateLimiter` are async (`http_retry.py:44-50`, `ratelimiter.py:24`), while Typer commands are sync. Name the `asyncio.run` boundary and where the client is built.
- The trades URL needs `start` and `end` for "one symbol and time span" (L312-313), and neither is listed.
- Name the `RetryPolicy` in use. Its defaults are a 30 s read timeout, 3 retries, and retries on 429, 502, 503 and 504.

Reviewer: haiku-xhigh, run 2

### [NOTE] Test Cases omit decided behaviour

Add one line each for: the 15-minute span rule (exit 2 naming the session, L320-321); no completed session gives FAIL (L244); several repeated-block groups report the one with the most minutes (L296-297); and AAPL's copies inside the 16:00 minute give no block (L468-469). That last case is in the walkthrough but not in the fixtures.

Reviewer: haiku-xhigh, run 2

### [NOTE] Walkthrough step 5 uses `sudo` where `mt-run` does not need it

`deploy/mt-run` (lines 4-11) uses `sudo` for starting passes. `mt-run <anything else>` runs production's CLI. The step also runs only after a release the Project Manager authorises, and the design should say so. Drop `sudo` unless the CLI needs it.

Reviewer: haiku-xhigh, run 2

### [NOTE] "Same figures as the health row" can fail for a reason the design documents

Special Considerations (L539-541) says daily volume is revised after it is stored, so a later `minute-volume` run gives different counts. Qualify the criterion as the same database state and the same run.

Reviewer: haiku-xhigh, run 2

### [NOTE] The walkthrough's difference from D3 is attributed to one cause only

D3's table uses the ET calendar day (L204-205). The walkthrough uses D1's span. L449-451 attributes the different counts only to the backup's pre-correction daily bars. Say which span each table used.

Reviewer: haiku-xhigh, run 2

### [PASS] Plan scope and consumed interfaces match the code

The three additions match plan entry 178: the health row, the scorecard metrics, and the parked state. Every consumed name exists with the described shape: `select_judged_session` and `fetch_candidate_sessions` (`minute_session_mass.py:92,120`), `HealthCheck` and `CheckSeverity` (`health.py:69-90`), `et_day_start` (`data/quality/off_tape_store.py:40`), `RetryPolicy` and `request_with_retry` (`http_retry.py:20,44`), `RateLimiter(max_calls, period)` (`ratelimiter.py:18`), and `EodhdType.INDEX` (`eodhd_classification.py:21`). The calendar range 2020-01-02 to 2028-12-29 matches `test/integration/api_server/test_calendars.py:196`. The restore socket, the EODHD copy and the Alpaca entries in `.env` exist; I checked the variable names only, not their values.

Reviewer: haiku-xhigh, run 2

### [PASS] The parked INFO state hides no failure

The design says `minute session mass` still fails on a session with no bars. `check_minute_session_mass` returns `ok=False` when bars per minute fall below the floor, which zero bars always does (`minute_session_mass.py:257-261`). The overall verdict therefore still fails on a session with no bars.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 33973 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 75
- Tokens — prompt / cached / cache write / completion / reasoning: 6083231 / 5585211 / 497954 / 320417 / not computed
- Duration: 1307.0 s
- Cost: $1.32
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

- Finding 1: fixed. Architecture 140's scope now allows a second provider as a comparison source that stores nothing; the design's scope says so.
- Finding 2: fixed. Both commands set read-only mode, the statement timeout and a connect timeout as connection options; a timeout is exit 2 and printed lines stay.
- Finding 3: fixed. The factor comes from `compute_k_factor` with splits up to today and no dividends.
- Finding 4: fixed. `judge_session_volume` takes `SymbolVolume` records; the component table and the slice 180 line agree.
- Finding 5: fixed. AAPL measured on the three sessions: 1.0040, 1.0062, 1.0036. The criterion for all 15 stands.
- Finding 6: fixed (wording). 146 and 38 are the same 182 symbols counted with and without the factor, so they are not meant to add up; the text now says that.
- Finding 7: fixed. The implementing agent runs the script; the command and the rerun rule are stated.
- Finding 8: fixed. The state table is ordered, missing daily bars first, with a test line for both missing.
- Finding 9: intended. The plan entry asks for this parked state, and `minute session mass` fails on zero bars. The D2 claim the finding quotes is gone with finding 17.
- Finding 10: fixed. A symbol and session with no minutes from the source is exit 2, with a test line.
- Finding 11: fixed. The component table lists `OVERNIGHT_VOLUME_FIRST_SESSION` as a new constant with its value and reason.
- Finding 12: fixed. Paging ends on a null token, a page cap is an error, and there are no in-flight fetches after finding 13.
- Finding 13: fixed. Fetches are sequential. Measured at about 50 requests a minute, so the rate limiter is cut too, and the run is about seven minutes, not two.
- Finding 14: fixed. `MT_TIMESCALE_TEST_URL` is in the prerequisites and in walkthrough step 2.
- Finding 15: fixed. The query runs in a savepoint; a timeout is a failing row and the other checks run.
- Finding 16: fixed. The client raises on every error status and names the exceptions that end the run; a 403 test line is added.
- Finding 17: fixed. Symbols without bars are reported and not judged. All shares re-measured on that basis; the limit stays 25%.
- Finding 18: fixed. The figures are labelled as daily-bar revisions only, the fixture as constructed, and the Alpaca sample as a sample of stocks.
- Finding 19: fixed. `MinuteVolumeBar` moves to `data/historical_minute/data_structures.py`; `minute_scorecard.py` chooses the source.
- Finding 20: fixed. The span's edges are unit-tested on `SessionWindow` and dropped from the integration test.
- Finding 21: fixed. Cut `--symbols`, `--json` and the conventions section, and stated why `minute-volume` is here. Kept `--sessions` (to examine a session the health row failed) and the D3 tables (the evidence for the limit).
- Finding 22: no change. D8 already names the backup as the source of the faulty fixtures.
- Finding 23: fixed. The example rows name their source.
- Finding 24: fixed. The Overview says "the same rule".
- Finding 25: no change. D1 already says all bars are summed and why.
- Finding 26: fixed with finding 17.
- Finding 27: no change. Left to implementation, where the test needs the usual stub.
- Finding 28: no change. The calendar is seeded from 2020 to 2028, so a session from 2026-12-07 always has a previous row.
- Finding 29: fixed. Finished blocks stay printed; the test line is reworded.
- Finding 30: no change. D4 already makes the timing conditional on a daily collecting pass, which slice 180 brings.
- Finding 31: fixed for `--json`, which is cut. The after-close line stays: the plan entry asks for it.
- Finding 32: pass, no change.
- Finding 33: pass, no change.
- Finding 34: pass, no change.
- Finding 35: pass, no change.
- Finding 36: pass, no change.
- Finding 37: fixed. Reworded to "28 of 30, the worst at 0.54".
- Finding 38: fixed. The claim that the figure is what EODHD counted is removed.
- Finding 39: no change. A detail for implementation.
- Finding 40: no change. The query takes about 0.3 seconds; the rollups hold UTC buckets and leave out marked bars.
- Finding 41: rejected. Migration 016 makes `eodhd_type` NOT NULL.
- Finding 42: no change. The component table already puts every threshold in `constants.py`.
- Finding 43: no change. `data/` may not import the CLI's session type, as the design says.
- Finding 44: no change. A detail for implementation; `gather` already imports its siblings this way.
- Finding 45: no change. Details for implementation.
- Finding 46: no change. Notes add no material.
- Finding 47: fixed. `sudo` removed from step 5.
- Finding 48: fixed. The criterion says "run at the same time".
- Finding 49: fixed. The backup's own symbol list is named as a second cause.
- Finding 50: pass, no change.
- Finding 51: pass, no change.
