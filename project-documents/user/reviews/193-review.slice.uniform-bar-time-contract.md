---
docType: review
layer: project
reviewType: slice
slice: uniform-bar-time-contract
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/193-slice.uniform-bar-time-contract.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: 2c4c0e3a2bd346fd37aa528240e6a56928e47996
reviewedBlob: 175574ebdd3e1a08c5828ecb1002d8bfc63026b9
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md"
    chars: 31105
    sha256: 4dd7781c15ffaa03b1227d906e45e9b414994f9a3ac0eae72c57546b5997f952
    whole: true
  - key: against
    path: "project-documents/user/architecture/180-arch.data-serving.md"
    chars: 27114
    sha256: 050d81876a0596a8fd8baebe8afdd6bf3d4de8f826a0b5fed7b195424e7217fb
    whole: true
filesRead:
  - "src/manta_trading/market/session_phases.py"
  - "src/manta_trading/market/session_bars_sql.py"
  - "src/manta_trading/market/session_bars.py"
  - "src/manta_trading/data/tick/time_bar_cut.py"
  - "src/manta_trading/data/tick/time_bar_size.py"
  - "src/manta_trading/data/tick/bar_constants.py"
  - "src/manta_trading/data/tick/tick_reads.py"
  - "src/manta_trading/data/tick/bar_reads.py"
  - "src/manta_trading/api_server/models/futures.py"
  - "src/manta_trading/api_server/models/futures_tick_bars.py"
  - "src/manta_trading/api_server/models/responses.py"
  - "src/manta_trading/api_server/models/session_responses.py"
  - "src/manta_trading/api_server/routes/bars.py"
  - "src/manta_trading/api_server/models/kalshi_timeseries.py"
  - "src/manta_trading/api_server/serialization.py"
  - "src/manta_trading/api_server/routes/futures_time_bars.py"
  - "src/manta_trading/data/base/symbol_calendar.py"
  - "test/unit/market/test_session_phases.py"
  - "test/integration/test_session_bars.py"
  - "src/manta_trading/constants.py"
  - "scripts/check_api_docs.py"
  - "test/unit/api_server/test_openapi_artifact.py"
  - "docs/api/reference.md"
  - "test/unit/api_server/test_futures_models.py"
  - "project-documents/user/architecture/180-slices.data-serving-api.md"
  - "test/unit/api_server/test_kalshi_models.py"
  - "src/manta_trading/api_server/models/kalshi_search.py"
  - "src/manta_trading/data/quality/off_tape.py"
  - "src/manta_trading/data/tick/time_bar_reads.py"
  - "src/manta_trading/api_server/routes/kalshi_timeseries.py"
  - "src/manta_trading/data/kalshi/serve_candle_periods.py"
  - "src/manta_trading/data/kalshi/serve_timeseries.py"
  - "test/integration/test_api_docs_examples.py"
  - "project-documents/user/notes/174-close-stamp-bar.md"
  - "test/integration/test_adjustment_local_date.py"
  - "test/integration/api_server/test_bars_session.py"
searches:
  - "list_files src/manta_trading/market/session*.py in ."
  - "list_files src/manta_trading/api_server/**/*.py in ."
  - "list_files src/manta_trading/data/tick/**/*.py in ."
  - "list_files project-documents/user/slices/*193*.md in ."
  - "list_files project-documents/user/slices/*174*.md in ."
  - "list_files scripts/*.py in ."
  - "grep \\bassign\\(|session_phases import|import session_phases|from manta_trading.market.session_phases in /home/manta/source/repos/manta/trading-data"
  - "grep BAR_COLUMNS|class TickWindow|TICK_BAR_COLUMNS|SESSION_BUCKET|DAY_BUCKET|def scan_params|close_ns|def stream_rows|WINDOW_COLUMNS =|WINDOW_WHERE = in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep def served_plan|def source_runs|class TimeBarRead|def read\\b|def admit|self\\.sources|self\\.returned|def read\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick"
  - "grep class GetPlan|segments|display|class TickWindow|def windows in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick/get_plan.py"
  - "grep GRANULARITY_BAR_MINUTES|class Granularity|class SessionMode|class SessionPhase|_DAILY_GRAINS|MINUTE_GRAINS|CAGG_BASE_GRANULARITY|GRANULARITY_SOURCE in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep period_minutes|end_period_ts|class Candlestick|Candlestick\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/kalshi"
  - "grep extra\\s*=\\s*[\"']forbid|extra=Extra\\.forbid|model_config.*forbid|CandleRecord|CandlesResponse in /home/manta/source/repos/manta/trading-data"
  - "grep date_trunc|time_bucket|def get_daily_data|index.*utc|tz_localize|bucket in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/timescale_daily_db.py"
  - "grep FuturesBarRecord|BarRecord\\b|SessionBarRecord|BAR_COLUMNS|keys\\(\\)\\)?\\s*==|set\\(.*keys|model_fields|\\.model_json_schema|model_dump\\(\\)\\.keys|__annotations__|== \\{\\s*\"timestamp\"|\"timestamp\", \"open\" in /home/manta/source/repos/manta/trading-data/test"
  - "grep ^#{1,4} |close-stamp|17:00|20:00|closing|stub|6\\.1|3\\.2|\u00a7 in /home/manta/source/repos/manta/trading-data/docs/api/reference.md"
  - "grep BarRecord\\(|FuturesBarRecord\\(|FuturesTickBarRecord\\(|CandleRecord\\(|SessionBarRecord\\(|BarsResponse\\(|model_construct\\( in /home/manta/source/repos/manta/trading-data"
  - "grep 454 of 483|454|414 of 483|2020-01-02|2013 in /home/manta/source/repos/manta/trading-data/project-documents"
  - "grep 193|uniform-bar|period_start|period_end|closing_print in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture"
  - "list_files project-documents/user/architecture/180* in ."
  - "grep def without_unevaluated_flag in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality/off_tape.py"
  - "grep collected in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/kalshi_search.py"
  - "grep QueryCanceled|statement_timeout|504|exception_handler in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/app.py"
  - "grep collected in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep class KalshiModel|extra=|model_config in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/kalshi/models.py"
  - "grep ms|bars|p9|latency|budget|NFR|ceiling in /home/manta/source/repos/manta/trading-data/test/load"
  - "grep _BOUND|BOUND\\s*=|_SECONDS|_MS\\b|_MAX_|assert .*<|ceiling|75_?000 in /home/manta/source/repos/manta/trading-data/test/load/test_187_api_nfr.py"
  - "grep class |collected|search in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/kalshi_search.py"
  - "grep clip\\(|def contract_plan_for|def product_plan_for|bounds in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep clip\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep 1,?371,?056|728\\.32 in /home/manta/source/repos/manta/trading-data/project-documents"
  - "grep calendars/NYSE|calendar_id.*NYSE|\\\"NYSE\\\" in /home/manta/source/repos/manta/trading-data/docs/api/reference.md"
  - "grep has_extended_hours in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep 193|uniform|period_start|closing_print in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "list_files src/manta_trading/market/*.py in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/api_server/**/*.py in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/data/tick/*.py in /home/manta/source/repos/manta/trading-data"
  - "list_files {scripts/*.py,docs/api/*} in /home/manta/source/repos/manta/trading-data"
  - "grep .{0,300}(193|uniform-bar|bar time|period_start).{0,300} in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/180-slices.data-serving-api.md"
  - "grep def without_unevaluated_flag|def symbol_calendar|class OutOfHorizonError|class NoCalendar|def assign\\(|session_phases import|import assign|\\bassign\\( in /home/manta/source/repos/manta/trading-data"
  - "grep BAR_COLUMNS\\s*[:=]|WINDOW_COLUMNS\\s*[:=]|class TickWindow|class GetPlan|segments|SESSION_BUCKET\\s*[:=]|DAY_BUCKET\\s*[:=]|def scan_params|close_ns|open_ns|instrument_id in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick"
  - "grep ^BAR_COLUMNS|^TICK_BAR_COLUMNS|^WINDOW_COLUMNS|^WINDOW_WHERE|^class TickWindow|^    (session_date|instrument_id|open_ns|close_ns|raw_symbol)\\b|^def overlapping|^def stream_rows|^Bounds|^Row\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick"
  - "grep def window_start_utc|def window_end_utc|def read_latest|def family_of|MINUTE_GRAINS\\s*=|DAILY_GRAINS|def available_ranges in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep GRANULARITY_BAR_MINUTES|class Granularity|M1 =|M1\\s*=|H4\\s*=|D1\\s*=|W1\\s*=|MO1|Q1\\s*=|MN1|MONTH|QUARTER|WEEK in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep period_minutes|end_period_ts|def derive|1440|complete_through|partial in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/kalshi"
  - "grep def ts_text|def cell_value|def price_text|\"time\"|\"open_time\"|\"ts_event\"|nanosecond|%09d|isoformat in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick"
  - "grep def served_plan|def contract_plan_for|def product_plan_for|def read_series|clip\\(|clipped=|segments=|replace\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep SESSION_BAR_COLUMNS|session_bars_sql|from_dataframe|from_plan\\(|CandleRecord|candlesticks\\]\\[|\\.from_row\\(|FuturesBarRecord|FuturesTickBarRecord|TICK_BAR_COLUMNS|BAR_COLUMNS|symbol_calendar\\(|OutOfHorizonError|read_session_bars in /home/manta/source/repos/manta/trading-data"
  - "grep set\\(.*\\.keys\\(\\)\\)|\\.keys\\(\\)\\)\\s*==|== \\{\"timestamp\"|\"timestamp\", \"open\"|\\\"volume\\\"\\s*\\}|expected_keys|KEYS|key set|keyset|sorted\\(.*keys in /home/manta/source/repos/manta/trading-data/test"
  - "grep ^#{1,4} |<!-- (from|path|param|status) in /home/manta/source/repos/manta/trading-data/docs/api/reference.md"
  - "grep ^#{1,4} |bars|candle|closing|volume in /home/manta/source/repos/manta/trading-data/docs/api/agents.md"
  - "grep \"timestamp\"|\\\"open\\\": |Captured|\"bars\":|\"candlesticks\":|end_period_ts|\"time\": in /home/manta/source/repos/manta/trading-data/docs/api/reference.md"
  - "grep def |properties|required|field table|documented|schema in /home/manta/source/repos/manta/trading-data/scripts/check_api_docs.py"
  - "grep 454|483|2020-01-02|2013|holidays_seeded_through|has_extended_hours in /home/manta/source/repos/manta/trading-data/project-documents/user/notes"
  - "grep 2020-01-02|first held|2013 in /home/manta/source/repos/manta/trading-data"
  - "grep def .*closing|closing_print|extended_close|class .*Calendar.*|has_extended_hours in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/base/trading_calendar.py"
  - "grep UnknownSymbolError|OutOfHorizonError|MissingExtendedBoundsError|exception_handler|add_exception_handler in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep BAR_COLUMNS|model_fields|== set\\(|set\\(bar|set\\(row|set\\(candle|set\\(record|\\.keys\\(\\)|extra=|forbid|gzip|MB|bytes|max_bytes|body_size|ceiling in /home/manta/source/repos/manta/trading-data/test"
  - "grep collected|class KalshiSearch|class SearchHit|class .*Search.*Record in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/kalshi_search.py"
  - "grep CandleRecord|Candlestick|model_fields|BAR_COLUMNS|FuturesBarRecord|FuturesTickBarRecord|from_dataframe|BarRecord|SessionBarRecord|assert set\\(|== set\\(|model_dump|keys\\(\\) in /home/manta/source/repos/manta/trading-data/test/unit/api_server"
  - "grep CandleRecord|Candlestick\\b|candle in /home/manta/source/repos/manta/trading-data/test/unit/api_server/test_kalshi_models.py"
  - "grep class Candlestick|class .*Candle.*BaseModel|extra=|forbid|model_validate\\(.*candle|parse.*candle in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/kalshi"
  - "grep time_bucket\\(\\s*'(1 week|1 month|3 months|1 day)'|time_bucket\\(INTERVAL '1 week'|time_bucket\\('1 week'|'3 months'|'1 month'|'1 week'|1 week|3 months in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep expected one trading calendar|no trading calendar|symbol_calendar|UnknownSymbolError in /home/manta/source/repos/manta/trading-data/test"
  - "grep trading_calendar_id|trading_calendars|calendar_id in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep collected|response_model|class .*Response|def get_search|\"/api/v1/kalshi/search\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/kalshi_search.py"
  - "grep collected in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/kalshi_catalog.py"
  - "grep search in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/routes/kalshi_search.py"
  - "grep D8a|TD5|TD4|174 D4|D6 \\(|interfaces: in /home/manta/source/repos/manta/trading-data/project-documents/user/slices"
  - "grep interfaces|dependencies in /home/manta/source/repos/manta/trading-data/project-documents/ai-project-guide"
  - "grep set\\((bar|row|candle|body\\[.bars.\\]\\[0\\]|body\\[.candlesticks.\\]\\[0\\]|record|rec)\\w*\\)\\s*==|\\bkeys\\(\\)\\)\\s*==|sorted\\(bar|== \\{\\s*\"timestamp\"|\"period_minutes\"\\]|\"closing_print\"|\"bars\"\\]\\[0\\]\\)|\\.model_fields\\)\\s*== in /home/manta/source/repos/manta/trading-data/test"
  - "grep _BARS_BOUND_S\\s*=|_QUEUEING_FACTOR\\s*= in /home/manta/source/repos/manta/trading-data/test/load/test_187_api_nfr.py"
turns: 138
promptTokens: 10402724
cachedTokens: 9850730
cacheWriteTokens: 551872
completionTokens: 302930
durationSeconds: 1333.0
costUsd: 1.524866
runId: run-20261214-p4-a2b6e80f
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: sql-correctness
    summary: "Session-bar cut statement as specified does not run"
    location: "src/manta_trading/market/session_bars_sql.py:70-80"
  - id: F002
    severity: concern
    category: testing
    summary: "`assign` return-shape change breaks two existing test modules, unnamed"
    location: "test/unit/market/test_session_phases.py:102"
  - id: F003
    severity: concern
    category: testing
    summary: "Model-field and key-set pins fail under the design's own changes"
    location: "test/unit/api_server/test_futures_models.py:94"
  - id: F004
    severity: concern
    category: sequencing
    summary: "The development order does not keep the suite green"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:609-622"
  - id: F005
    severity: concern
    category: contract
    summary: "The `false` case has no rule for a bar with no session row"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:251-252"
  - id: F006
    severity: concern
    category: data-correctness
    summary: "Closing-instant bound on `session_date` misses a print on a window's first UTC day"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:140-143"
  - id: F007
    severity: concern
    category: error-handling
    summary: "The new calendar read has no stated failure handling"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:140-143"
  - id: F008
    severity: concern
    category: error-handling
    summary: "`symbol_calendar` has no typed \"no calendar\" result; the null path would swallow corrupt data"
    location: "src/manta_trading/data/base/symbol_calendar.py:49-50"
  - id: F009
    severity: concern
    category: docs-accuracy
    summary: "The Value section and agents.md promise closing volume the design says is unknown"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:48-50"
  - id: F010
    severity: concern
    category: architecture-boundary
    summary: "API layer computes derived stamps without an architecture exception"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:144-145"
    conflictsWith: "project-documents/user/architecture/180-arch.data-serving.md"
  - id: F011
    severity: concern
    category: proportionality
    summary: "Overweight: a one-line period module and speculative consumers"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:126-129"
  - id: F012
    severity: concern
    category: scope
    summary: "A sweep script is required by the walkthrough and plan but is not in scope"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:542-546"
  - id: F013
    severity: concern
    category: verification
    summary: "Walkthrough step 7 cannot run as written"
    location: "src/manta_trading/api_server/models/kalshi_search.py:32"
  - id: F014
    severity: concern
    category: contract
    summary: "Null rule for `closing_print` contradicts the slice plan and the calendar's own facts"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:253-256"
    conflictsWith: "project-documents/user/architecture/180-slices.data-serving-api.md"
  - id: F015
    severity: concern
    category: contract
    summary: "Interval semantics contradict each other"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:179-180"
  - id: F016
    severity: concern
    category: duplication
    summary: "The closing-instant read duplicates existing reads"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:120-122"
  - id: F017
    severity: concern
    category: docs-accuracy
    summary: "msgpack savings figures change, and the docs list omits them"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:374-384"
  - id: F018
    severity: concern
    category: architecture
    summary: "Default `session=utc` bars gain three keys, reversing the 174 decision and a named test"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:58-62"
    conflictsWith: "project-documents/user/architecture/180-arch.data-serving.md"
  - id: F019
    severity: concern
    category: scope
    summary: "The plan's \"bar cut short by a session open\" is not honoured for `utc` buckets"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:190-194"
    conflictsWith: "project-documents/user/architecture/180-slices.data-serving-api.md"
  - id: F020
    severity: concern
    category: error-handling
    summary: "A held session with a NULL extended close is reported as null or false"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:249-256"
  - id: F021
    severity: concern
    category: integration
    summary: "`BarsResponse.from_dataframe` needs the closes, which changes its signature; three unit tests call the current one"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:142-145"
  - id: F022
    severity: concern
    category: correctness
    summary: "`1d` futures bars have no width, so the period formula has no input"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:128-129"
  - id: F023
    severity: concern
    category: docs
    summary: "Pasted response examples will show shapes the API no longer returns"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:374-381"
  - id: F024
    severity: concern
    category: docs
    summary: "`reference.md` §5.1 already states a half-open candle interval; the design says the docs do not claim a side"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:309-311"
  - id: F025
    severity: concern
    category: integration
    summary: "trading-engine: the value claim, the \"no consumer changes\" claim and the architecture's direct-DB default disagree"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:405-406"
    conflictsWith: "project-documents/user/architecture/180-arch.data-serving.md"
  - id: F026
    severity: concern
    category: proportionality
    summary: "The same contract is stated five times"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:353-360"
  - id: F027
    severity: note
    category: uncategorized
    summary: "§2.1's naming rule does not cover the new fields"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:376-378"
  - id: F028
    severity: note
    category: uncategorized
    summary: "Latency bound not restated; Kalshi and futures payloads unmeasured"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:440-442"
  - id: F029
    severity: note
    category: uncategorized
    summary: "`CandleRecord.from_row` needs the period, which the design does not mention"
    location: "src/manta_trading/api_server/models/kalshi_timeseries.py:77"
  - id: F030
    severity: note
    category: uncategorized
    summary: "The 1d futures width is `None` on `BarSize`"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:107-108"
  - id: F031
    severity: note
    category: uncategorized
    summary: "Walkthrough step 9 names no decoder"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:548-549"
  - id: F032
    severity: note
    category: uncategorized
    summary: "Worked example figures have no source in the project"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:362-370"
  - id: F033
    severity: note
    category: uncategorized
    summary: "Frontmatter date is after today's date"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:10"
  - id: F034
    severity: note
    category: uncategorized
    summary: "The D6 plan edit is already in the working tree"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:296-298"
  - id: F035
    severity: note
    category: uncategorized
    summary: "Which pool the closing query uses is not named"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:140-143"
  - id: F036
    severity: note
    category: uncategorized
    summary: "Two files already over the size guideline grow further"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:130-131"
  - id: F037
    severity: note
    category: uncategorized
    summary: "The additive check's treatment of `required` is unspecified"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:317-320"
  - id: F038
    severity: note
    category: uncategorized
    summary: "Test Cases lack the no-calendar and disagreeing-calendar edges"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:551-583"
  - id: F039
    severity: note
    category: uncategorized
    summary: "The 454-versus-414 count is cited to the wrong source"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:261-264"
  - id: F040
    severity: note
    category: docs
    summary: "Wording: \"almost never for NASDAQ-listed symbols\""
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:263-264"
  - id: F041
    severity: note
    category: docs
    summary: "Frontmatter: `dateUpdated` is after today; `dependencies` omits 174"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:6-10"
  - id: F042
    severity: note
    category: testing
    summary: "The ceiling measurement has no stated bound, and the architecture's measured figures go stale"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:440-442"
  - id: F043
    severity: note
    category: error-handling
    summary: "Failure handling is unstated for the new script and for a row with no window"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:151-154"
  - id: F044
    severity: note
    category: proportionality
    summary: "`closing_print` is a constant `false` on session and daily-family rows"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:147-149"
  - id: F045
    severity: pass
    category: correctness
    summary: "Kalshi derived-candle alignment matches D7"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:300-311"
  - id: F046
    severity: pass
    category: correctness
    summary: "Futures column names, nine-digit text and closed windows match D1, D4 and D6"
    location: "project-documents/user/slices/193-slice.uniform-bar-time-contract.md:224-240"
---

# Review: slice — slice 193

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 30 findings | $0.6392 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 29 findings | $0.8808 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 39 → 26 findings | $0.0049 |

## Findings

### [CONCERN] Session-bar cut statement as specified does not run

The design's `LEAST(bucket + width, p.phase_end)` (design lines 123-125) references `bucket`, an output alias of the same SELECT list, which Postgres does not resolve. `p.phase_end` is also absent from `GROUP BY p.session_date, p.phase, p.phase_start, bucket` (line 80), so the statement fails with "must appear in the GROUP BY clause". The fix is to repeat the `date_bin` expression and add `p.phase_end` to GROUP BY. Placement also matters: `without_unevaluated_flag` reads the last column (`src/manta_trading/data/quality/off_tape.py:195`). The new column must come before `unevaluated`, or the reader takes `period_end` as the flag. The design does not say so.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D3's SQL does not run as written" (project-documents/user/slices/193-slice.uniform-bar-time-contract.md:123-125)

In `session_bars_sql.py:71-83`, `LEAST(bucket + width, p.phase_end)` in the same select list uses the output alias `bucket`, which PostgreSQL does not resolve there. `p.phase_end` is also absent from the GROUP BY (line 80), so the statement errors. The design does not place the new column either. `SESSION_BAR_COLUMNS` (lines 36-45) is the frame's column list, and `without_unevaluated_flag` (`data/quality/off_tape.py:186-202`) drops the last column by position, so the new column must precede the `unevaluated` flag. Fix: write `date_bin(...) + width` or use a subquery, add `p.phase_end` to the GROUP BY, and state the column order.

### [CONCERN] `assign` return-shape change breaks two existing test modules, unnamed

Design D3 (lines 215-218) says `session_phases.assign` "gains the matching end". `assign` returns `(phase, start) | None` today. `test_assign_full_day` (lines 102-105) and `test_assign_early_close` (lines 117-122) compare against 2-tuples, and `_oracle` in `test/integration/test_session_bars.py:144-148` unpacks `phase, bucket = placed`. All of these fail on a 3-tuple. The design names none of them. Either update them in the same step, or add a separate `assign_span` and leave `assign` alone, which needs no test churn.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`session_phases.assign` changes shape; named tests compare or unpack the old pair" (project-documents/user/slices/193-slice.uniform-bar-time-contract.md:215-218)

`assign` returns `(phase, bucket)` (`market/session_phases.py:71-79`). `test/unit/market/test_session_phases.py:102-105` and `117-122` compare against a 2-tuple, and `test/integration/test_session_bars.py:148` unpacks `phase, bucket = placed`, which fails on three values. The design says the existing test "covers it" but does not say these change. Fix: return a named result or add a separate end function, and list the tests that change.

### [CONCERN] Model-field and key-set pins fail under the design's own changes

Three existing tests fail as the design stands:
- `test_futures_models.py:94` asserts `tuple(FuturesBarRecord.model_fields) == BAR_COLUMNS`. D4 (lines 238-240) keeps `BAR_COLUMNS` unchanged and has the builder add two cells, so the model gains fields the pin forbids.
- `test/unit/api_server/test_futures_tick_bar_models.py:40` has the same pin for `FuturesTickBarRecord` against `TICK_BAR_COLUMNS`.
- `test/unit/api_server/test_kalshi_models.py:211-226` treats every non-dict key of `CandleRecord.model_dump()` as a `CANDLE_COLUMNS` slot. `period_start` and `period_end` are non-dict keys, so the assertion fails.

D8 (lines 320-322) says only that "existing response-shape tests that pin exact key sets are updated". It names none of these, and the `FuturesBarRecord` pin contradicts the design's "BAR_COLUMNS stays" rule rather than just needing a key update. The design should name each pin and say how it changes.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Pin tests the design does not list; its `BAR_COLUMNS` rationale does not protect them" (project-documents/user/slices/193-slice.uniform-bar-time-contract.md:238-240)

`test/unit/api_server/test_futures_models.py:93-94` asserts `tuple(FuturesBarRecord.model_fields) == BAR_COLUMNS`. `test_futures_tick_bar_models.py:40` does the same for `TICK_BAR_COLUMNS`. `test/unit/api_server/test_kalshi_models.py:211-226` asserts every dumped candle key except `end_period_ts` is a `CANDLE_COLUMNS` path, so `period_start` and `period_end` fail it. D4 argues `BAR_COLUMNS` is protected because the CLI writers share it, but these tests pin the response models, which do change. Fix: list them with their new expectations (`BAR_COLUMNS` plus the two period fields; the Kalshi walk excludes them).

### [CONCERN] The development order does not keep the suite green

Line 609 says "each step leaves the suite green". `test/unit/api_server/test_openapi_artifact.py:56-64` asserts that the committed `docs/api/openapi.json` equals the generated schema. Step 2 changes `CandleRecord`, so that test fails from step 2 until step 6 regenerates the artifact. Steps 2-4 also break the pins above and the `assign` tests. Either regenerate the artifact in each step that changes a schema, or state which tests are red between steps and what fixes them.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The development order's "each step leaves the suite green" is false, and regeneration is not named" (project-documents/user/slices/193-slice.uniform-bar-time-contract.md:607-618)

`test/unit/api_server/test_openapi_artifact.py:56-64` fails whenever `docs/api/openapi.json` differs from the generated schema. Step 2 changes `CandleRecord`, but `openapi.json` is regenerated only at step 6. Mitigation (lines 601-603) makes each route family its own commit, so those commits also fail the drift test. The design never names the regeneration command, `uv run python scripts/dump_openapi.py` (`test_openapi_artifact.py:58`). Fix: regenerate and commit per step, or state which commits are red.

### [CONCERN] The `false` case has no rule for a bar with no session row

`false` requires "the calendar holds the sessions around this bar". That is undefined when no session row covers the bar's date: a non-session date, or a date past `holidays_seeded_through`. `session=utc` reads do not refuse that range, because `check_horizon` runs only on session reads (`src/manta_trading/market/session_bars.py:76-81`). The "never reported as false" line (256) covers only the pre-2020 case. Define null for "no session row covers this bar" and add the Test Case line.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Bars past the calendar's horizon get `false`, though D5's own definition says `null`" (project-documents/user/slices/193-slice.uniform-bar-time-contract.md:251-256)

`false` requires "the calendar holds the sessions around this bar." The utc path has no horizon check; `check_horizon` runs only on session reads (`session_bars.py:134-135`). Past `holidays_seeded_through`, or after the last held session, the closing read returns nothing, so every print there is `false`. The null examples cover only pre-2020 and no-extended-hours calendars. Fix: null outside [first held session, `holidays_seeded_through`], and add a Test Case line.

### [CONCERN] Closing-instant bound on `session_date` misses a print on a window's first UTC day

The print for session D is stamped on UTC day D+1 (00:00 in summer, 01:00 in winter). The design says the query covers "the frame's time range" and leaves the bound open. An implementer who reuses date-based session bounds for a UTC-date window drops the previous session. For a `1m` read with `start=2026-11-27`, the 01:00 UTC print of the 2026-11-26 session falls inside the window but is outside `session_date >= 2026-11-27`. That bar would come back `false` or `null` when it is the print. Bound the query on `extended_close_utc` between the frame's first and last stamps, or widen the session range by one day. This affects every read that starts on a UTC date, and no Test Case covers it.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The closing-print read as written misses prints stamped on the next UTC date" (project-documents/user/slices/193-slice.uniform-bar-time-contract.md:140-143)

A regular session's extended close is 20:00 New York, which is 00:00Z (EDT) or 01:00Z (EST) on the next UTC date. `window_end_utc` makes a one-day read `start=end=D+1` cover all of D+1 (`routes/windows.py:23-33`), so the print at D+1 00:00Z is in the frame. If the closing read selects sessions by date over `[start, end]`, session D is absent and the print is labelled `false`. `session_bounds` does exactly that (`session_bars.py:54-57`, `session_date BETWEEN`), and Interfaces Required (lines 100-102) names it. The walkthrough (step 2, 2026-11-27) uses an early close whose print falls on its own UTC date, and no Test Case reads a day that starts after a session. Fix: state that the query selects extended-close instants within the frame's time range (sessions dated one day earlier included), and add a Test Case: a utc 1m read with start=end on the day after a regular session has the print as `closing_print: true`.

### [CONCERN] The new calendar read has no stated failure handling

The extra query is a new I/O path, and the design lists no failure modes: a DB error, a `statement_timeout`, or a lookup failure. The rule should be that the request fails. The global handlers already do this: `QueryCanceled` maps to 504 (`src/manta_trading/api_server/app.py:248`) and everything else to 500 (`app.py:333`). Nothing may turn an error into `closing_print: null`, because null is a real value. State this explicitly and name the pool (see the pool note below).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The closing read has no failure handling, names no pool, and its sequencing contradicts itself" (project-documents/user/slices/193-slice.uniform-bar-time-contract.md:140-143)

This is a new I/O path with no stated handling for a statement timeout (the architecture maps it to 504, 180-arch line 336), a DB error (sanitized 500, line 335), or pool exhaustion. "Run in the executor beside the model build" cannot be literal, because `BarsResponse.from_dataframe` needs the closes to set `closing_print` (line 145). The pool is unnamed: the route injects `app.state.db_pool` (`routes/bars.py:181`), and the minute DB has its own pool (180-arch line 254). Fix: name the pool, state the order (frame read, then closing read, then build), and map each failure.

### [CONCERN] `symbol_calendar` has no typed "no calendar" result; the null path would swallow corrupt data

Design lines 330-332 say null comes "from a typed 'no calendar' result of the lookup, not from a caught broad exception". No such result exists. The function raises a bare `ValueError` both when a symbol has no calendar (line 49, `rows[0][0] is None`) and when its instruments disagree (line 50). `read_session_bars` depends on that `ValueError` (`src/manta_trading/market/session_bars.py:130`). As written, the null rule would either fold the disagreement case into null, which is corrupt data and the rules forbid silent fallback, or need a broad `except ValueError`. Add a typed result returned only for zero calendars, let disagreement raise, and add a Test Case line for each case.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "No typed "no calendar" result exists; the lookup's `ValueError` also covers disagreeing calendars" (project-documents/user/slices/193-slice.uniform-bar-time-contract.md:330-332)

`symbol_calendar` raises `ValueError` both when the instrument has no calendar and when its rows disagree (`data/base/symbol_calendar.py:49-50`). An implementer who maps `ValueError` to `null` turns a data-integrity failure into a silent null, which the general rules forbid. `test/integration/test_adjustment_local_date.py:123-124` asserts `ValueError` for NOCAL, so that test changes too. `UnknownSymbolError` is mapped to 404 (`app.py:307-313`); if a utc read of bars under a symbol with no instrument row reaches this lookup, it would 404 where it does not today, which breaks "nothing served today changes" (lines 34-36). Fix: define no-calendar as a distinct typed result, keep disagreement an error, and state the `UnknownSymbolError` behaviour.

### [CONCERN] The Value section and agents.md promise closing volume the design says is unknown

The bullet "Closing volume without guessing" says clients count the closing print by reading `closing_print`, and the Documentation section (lines 382-383) makes agents.md say the same. D5 (lines 263-264) says what the print's volume counts "is not established". `docs/api/reference.md:467-473` says the closing auction's volume is in the 16:00 minute and the print's overlap with it is not established. Remove "closing volume" from the Value bullet and the agents.md guidance. The flag identifies the bar; it does not give its volume.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: ""Closing volume" is promised from `closing_print`; D5 and the 174 note say otherwise" (project-documents/user/slices/193-slice.uniform-bar-time-contract.md:48-50)

Value says "Closing volume without guessing. A client counts the closing print by reading `closing_print`." Documentation (lines 382-383) makes the agents.md closing-volume guidance say to read `closing_print`. D5 (lines 263-264) says "what its volume counts is not established." The 174 note (lines 89-92) finds that the NYSE and NASDAQ closing-auction volume sits in the 16:00 ET minute, and current `agents.md` (lines 147-154) says to count closing volume there. Pointing stock clients at the 20:00 print sends them to the wrong bar. Fix: keep the 16:00 guidance, and say `closing_print` identifies the print and says nothing about its volume.

### [CONCERN] API layer computes derived stamps without an architecture exception

The architecture says "The API does not contain business logic" (`180-arch.data-serving.md:38`) and excludes "Aggregation or computation", listing per-slice exceptions for 191 (quotes) and 192 (calendar `status`) (line 369). Data flow step 3 has `BarsResponse.from_dataframe` compute `period_end` and `closing_print` for every row. That is a derived stamp in neither exception. Calling pure rules from `market/` still puts the computation in the API layer. Either record a 193 exception in the architecture, as 191 and 192 did, or move the computation into the data layer so the model only copies values.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Period and mark fields are computed in the API layer, which the architecture does not allow without a recorded exception" (project-documents/user/slices/193-slice.uniform-bar-time-contract.md:114-115)

Architecture line 38: "The API does not contain business logic." Line 369: "Aggregation or computation — the API serves stored data." The architecture records each computed exception (slices 191 and 192). The design computes `period_start`, `period_end` and `closing_print` in `api_server` models (lines 130-131, 145, 151-154, 159-160; D4 at 238-240) and records no exception. Fix: add the exception to the architecture as 191 and 192 did, or move the period rules into the data reads that return the columns. The session-bar period is already computed in SQL (lines 123-125), which is the data-layer option.

### [CONCERN] Overweight: a one-line period module and speculative consumers

`data/tick/time_bar_period.py` is `min(start + width, close)`, called from one place. The design justifies it by "the CLI can adopt it later" (lines 128-129) and "any later consumer (CLI output, a realtime bar assembler)" (lines 393-395). CLI output is out of scope (lines 77-79) and neither consumer exists. Inline the futures formula in the builder and drop the single-definition and later-consumer claims. Keep one pure module for the equity rules only if its unit tests need it.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A speculative module, and a pattern the design does not follow" (project-documents/user/slices/193-slice.uniform-bar-time-contract.md:126-129)

`data/tick/time_bar_period.py` is a pure module for a one-line `min(start + width, close)`. Its only stated consumers are a CLI that "can adopt it later" and a realtime assembler (lines 128-129, 393-395). Cut it: write the expression in the futures builder. The Patterns line (325-327) says each market has exactly one pure period function. The design puts the session period in SQL, tick bars in no function, Kalshi in no function, and futures time bars in `data/tick`. Either follow the pattern or drop it.

### [CONCERN] A sweep script is required by the walkthrough and plan but is not in scope

Verification step 8 and development step 6 (line 618) require a "sweep script ... kept under `scripts/`". It is absent from Technical Scope (lines 68-73 name only the OpenAPI checker) and from Success Criteria. "Phase 6" is undefined. Either list it as a deliverable with a test, or drop it. Steps 2-7 and the route tests already check the same per-route fields.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Walkthrough step 8's committed sweep script is out of Technical Scope, and the walkthrough repeats the Test Cases" (project-documents/user/slices/193-slice.uniform-bar-time-contract.md:542-549)

Technical Scope "Also included" (line 73) lists only the additive-check script. The sweep script appears only in step 8 ("written in Phase 6") and in Development step 6. Cut: do not commit the sweep, and keep only the walkthrough commands. Steps 3, 6 and 9 duplicate Test Cases lines 557-577 and 583 and can be folded into them.

### [CONCERN] Walkthrough step 7 cannot run as written

Step 7 (design lines 531-533) takes a ticker from `GET $B/kalshi/search` and requires "the response's `collected` must be `true`". Search hits (`MarketHit`, lines 32-41) have no `collected` field. In the API, `collected` appears only on the candlesticks response (`src/manta_trading/api_server/models/kalshi_timeseries.py:112`). Check `collected` on `/kalshi/markets/{ticker}/candlesticks` instead.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Walkthrough step 7 cannot run as written" (project-documents/user/slices/193-slice.uniform-bar-time-contract.md:531-533)

The step says to take a ticker from `GET $B/kalshi/search` whose response has `collected: true`. `SearchResponse` has `query`, `series`, `events` and `markets`, and no `collected` (`api_server/models/kalshi_search.py:44-54`). `collected` is on the candlesticks response (`api_server/models/kalshi_timeseries.py:112`). Fix: pick a ticker from search and check `collected` on the candlesticks response, or name a route that lists collected markets.

### [CONCERN] Null rule for `closing_print` contradicts the slice plan and the calendar's own facts

The plan entry for 193 (`180-slices.data-serving-api.md:50`) makes `closing_print` null "where the calendar holds no session". D5 widens null to "any symbol whose calendar holds no extended hours". The calendar does state that fact: `has_extended_hours` (`docs/api/reference.md:1122`), which the session classifier reads (`src/manta_trading/data/base/session_classifier.py:56`). For such a calendar no bar can sit at an extended close, so the true answer is `false`, not "cannot say". The Test Case at line 560 asserts null for this case and needs to change. Define null as "no held session row covers this bar", make a calendar without extended hours `false`, and add a Test Case line for each.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Interval semantics contradict each other

D1 says periods are half-open "with two stated exceptions (D4 and D6)". D5 makes a closing-print row `[t, t)`, which under half-open is an empty interval that contains no instant, yet the design calls it "a print at an instant". D7 leaves Kalshi's side unestablished ("bounds only", lines 309-311). The contract table (lines 351-360) then uses four labels: half-open, one instant, closed, bounds only. State one rule: half-open for non-zero periods, closed at both ends for zero-length rows (as D4 already implies for the stub), and Kalshi candles documented as bounds with no side. The docs can then state a single rule.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The closing-instant read duplicates existing reads

`session_bounds` in `src/manta_trading/market/session_bars.py:41-68` already selects `session_date, session_open_utc, session_close_utc, extended_open_utc, extended_close_utc` from `trading_sessions` for a calendar over a date range. `symbol_calendar` already does the calendar lookup. The proposed `market/closing_instants.py` would repeat both queries. The project rules say "Do not duplicate logic". Build the extended close instants on `session_bounds`, widening the date range by one day, and reuse `symbol_calendar`. The "last held session date" the module would also return is used by no decision in the design.

Reviewer: haiku-xhigh, run 1

### [CONCERN] msgpack savings figures change, and the docs list omits them

Adding two 25-character ISO timestamps to every bar changes the savings the docs publish. `docs/api/reference.md:2561` gives 35.5% for equity bars, and lines 2572-2575 say bars cap near 36% "for the same reason applied to timestamps". The architecture repeats 35.5% (`180-arch.data-serving.md:84-93`). The Documentation section does not update §7, and the measurement requirement (lines 440-442) covers gzip size and wall time for JSON only. Measure msgpack in the same ceiling run, then update §7 and the architecture figures or mark them pre-slice.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Default `session=utc` bars gain three keys, reversing the 174 decision and a named test

The architecture says "A default request keeps `BarsResponse` unchanged apart from `applied.session`" (180-arch.data-serving.md:104-105). `session_responses.py:3-5` says default bars carry no extra keys "so default bars do not pay for two extra keys each." The design puts `closing_print`, `period_start` and `period_end` on `BarRecord`, which is the default body and the base of `SessionBarRecord` (`routes/bars.py:249`). The payload cost (Risk section, "roughly double") is not weighed against that decision. D8 says only that tests "are updated," but `test_bars_session.py:54-66` (`test_default_response_unchanged_apart_from_applied_session`) pins the six default keys by name. Record the reversal, state the trade-off, and amend arch lines 104-105 and that test.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The plan's "bar cut short by a session open" is not honoured for `utc` buckets

Plan entry 193 (line 50) says "A bar cut short by a session open, an early close, or the last 4h bar of a session reports its real end, from the calendar (192)." Its check is "except at the bars the calendar cuts short," on "every bars route." D2 says "the calendar does not cut them: a 1h bucket that spans the 09:30 open holds pre-market and regular minutes." If the plan means `utc` buckets, D2 drops assigned scope. If it means only the session-aligned pre-phase end, the design should say it reads the plan that way. Either way the plan entry is not edited for this; D6 edits it for tick bars only.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A held session with a NULL extended close is reported as null or false

The design's null means "the calendar cannot say" and covers "any symbol whose calendar holds no extended hours." It does not cover a held session row with NULL `extended_close_utc` on a calendar that has extended hours. The codebase treats that as broken data: `session_phases` raises `MissingExtendedBoundsError`, which surfaces as a logged 500 (`session_bars.py:33-38, 84-103`; 174 D6). A closing read that treats NULL as "no print" hides it. Fix: distinguish `has_extended_hours = false` (null) from a held session without extended bounds (error). `symbol_calendar` does not select `has_extended_hours` (`symbol_calendar.py:40`), so the design must add it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `BarsResponse.from_dataframe` needs the closes, which changes its signature; three unit tests call the current one

`api_server/models/responses.py:96-104` takes `(symbol, df, *, applied, is_stale)`. `test/unit/api_server/test_bars.py:146`, `156` and `564` call it that way. Step 3 does not say how the closes reach the builder. Fix: state the new signature, and either default the argument or update the three tests.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `1d` futures bars have no width, so the period formula has no input

The design takes widths from `BarSize.width_ns` (lines 107-108). `data/tick/time_bar_size.py:40,43` documents that value as `None` for the session day, and `bar_period_ns` takes an int. Every `1d` futures read would fail or need a value the design does not give. `scan_params` uses `close − anchor + 1` for that case (`data/tick/bar_reads.py:90`). Fix: state the `1d` width explicitly.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Pasted response examples will show shapes the API no longer returns

`docs/api/reference.md` has dated, executed bars examples at lines 499-501, 553-555 and 581-583, and a candlesticks example at 1695-1697. None has the new fields. The documentation convention (190 D6) requires capture dates on pasted output. `test/integration/test_api_docs_examples.py` checks envelope keys for other routes, not bar rows, so nothing catches the drift. Fix: add re-capturing these examples, with new capture dates, to Documentation.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `reference.md` §5.1 already states a half-open candle interval; the design says the docs do not claim a side

D7 says "the docs say the bounds are the bucket's and do not claim a side." `docs/api/reference.md:1641-1645` says "A candle covers `[end_period_ts - period, end_period_ts)`." The contract table (line 360) says "bounds only," and D1 (lines 179-180) lists two exceptions to half-open, not a third. Fix: edit §5.1 to match, and list Kalshi as an exception in D1 (or drop the half-open claim).

Reviewer: haiku-xhigh, run 2

### [CONCERN] trading-engine: the value claim, the "no consumer changes" claim and the architecture's direct-DB default disagree

The architecture makes direct DB the engine's default (line 375) and says "Both paths return the same data" (line 378). The design's fields exist only on the API, so the engine's direct path gets none. Value (lines 45-47) says the engine "stops carrying per-market stamp rules," which is a change on its side. Lines 405-406 say neither consumer "has to change anything." Fix: state what the engine must change to close #49, and whether its direct path imports `market/bar_periods.py` (pure, importable). Or amend line 378.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The same contract is stated five times

Equity intraday is stated in D2 (lines 190-194), the contract table (line 353), Success Criteria (lines 415-416), walkthrough step 2, and Test Cases (line 553). Cut: keep the contract table once, keep each D-section to its decision and reason, reduce the §3.2 and §6.1 prose rewrites (lines 379-381) to links, and reduce each rejected-alternative paragraph to a line.

Reviewer: haiku-xhigh, run 2

### [NOTE] §2.1's naming rule does not cover the new fields

`docs/api/reference.md:71-72` says every field named `*_ts`, `*_time` or `*_at` is UTC. `period_start` and `period_end` fall outside that rule. State in the new section that they are RFC 3339 UTC, as the API Contracts table does, or amend §2.1.

Reviewer: haiku-xhigh, run 1

### [NOTE] Latency bound not restated; Kalshi and futures payloads unmeasured

The bars latency bound at the admission ceiling is `_BARS_BOUND_S = 15.0` (`test/load/test_187_api_nfr.py:90`). The design says "the existing load-tier bounds still pass" without the number, and the ceiling measurement has no pass threshold. The architecture gives the Kalshi ceiling response as 34.80 MB (`180-arch.data-serving.md:356`). The Kalshi and futures routes gain fields too, but only the equity 1m read is measured. Restate the 15 s bound and measure the Kalshi and futures ceilings.

Reviewer: haiku-xhigh, run 1

### [NOTE] `CandleRecord.from_row` needs the period, which the design does not mention

Design lines 132-133 say the period is "arithmetic on two values the response already has". `from_row(cls, row)` receives only the row. `period_minutes` is available only in `CandlesResponse.build` (line 138). Passing it in changes the signature that `test/unit/api_server/test_kalshi_models.py` calls.

Reviewer: haiku-xhigh, run 1

### [NOTE] The 1d futures width is `None` on `BarSize`

`BarSize.width_ns` is `None` for `1d` (`src/manta_trading/data/tick/time_bar_size.py:43`). The design's interface line says `BarSize.width_ns` supplies futures widths, and `bar_period_ns(start, width, close)` takes an int. State that `1d` uses `close − open + 1` the way `scan_params` does (`src/manta_trading/data/tick/bar_reads.py:90`).

Reviewer: haiku-xhigh, run 1

### [NOTE] Walkthrough step 9 names no decoder

"Decode" names no tool, and `jq` cannot read msgpack. Name one, for example `msgpack.unpackb` through `uv run python`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Worked example figures have no source in the project

The SPY 2026-11-27 22:00 bar (728.32, volume 1,371,056) appears only in this design, also at lines 478-480. Cite the query and date, or label the example illustrative.

Reviewer: haiku-xhigh, run 1

### [NOTE] Frontmatter date is after today's date

`dateUpdated: 20261214`; today is 2026-12-13.

Reviewer: haiku-xhigh, run 1

### [NOTE] The D6 plan edit is already in the working tree

The 193 entry in `180-slices.data-serving-api.md:50` already says a tick bar has no clock width. Change the future-tense instruction to "done", or drop it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Which pool the closing query uses is not named

The architecture says the API opens three pools (`180-arch.data-serving.md:254`). "One extra pooled query" does not say which. Name `app.state.db_pool`, since the route already receives `pool`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two files already over the size guideline grow further

`src/manta_trading/api_server/models/responses.py` (about 370 lines) and `models/futures.py` (about 340 lines) are already past the ~300-line guide, and the design adds to both. Put the new fields in their own module, or say why not.

Reviewer: haiku-xhigh, run 1

### [NOTE] The additive check's treatment of `required` is unspecified

The new non-null fields join each schema's `required` list. State whether `scripts/check_openapi_additive.py` treats growth of `required` as additive, which it should be for response schemas, and add a Test Case line.

Reviewer: haiku-xhigh, run 1

### [NOTE] Test Cases lack the no-calendar and disagreeing-calendar edges

Add a line for a symbol with no calendar (null, not an error) and one for instruments that disagree (an error, per the `symbol_calendar` finding).

Reviewer: haiku-xhigh, run 1

### [NOTE] The 454-versus-414 count is cited to the wrong source

D5 says "the docs repeat what slice 174 measured: 454 of 483". `docs/api/reference.md:466` gives 414 of 483, a different measure (served by `prints=eligible`). The 454 figure is in `project-documents/user/notes/174-close-stamp-bar.md:51`. Cite the note, or the docs will carry two counts from one sample.

Reviewer: haiku-xhigh, run 1

### [NOTE] Wording: "almost never for NASDAQ-listed symbols"

The 174 note reports 0 of 704 NASDAQ stocks and ETFs carrying the stamp, but FOTO, which the provider lists as NASDAQ, carried it on all 64 sampled days (174 note lines 42 and 85-88). Say "never for NASDAQ stocks; one ETF the provider lists as NASDAQ carries it every day."

Reviewer: haiku-xhigh, run 2

### [NOTE] Frontmatter: `dateUpdated` is after today; `dependencies` omits 174

`dateUpdated: 20261214` is after today's date (2026-12-13). `dependencies` lists only 192, but the Prerequisites section (lines 94-95) names 174 too. The plan entry lists only 192, so one of the two is wrong.

Reviewer: haiku-xhigh, run 2

### [NOTE] The ceiling measurement has no stated bound, and the architecture's measured figures go stale

"The existing load-tier bounds ... still pass" does not name the bound. `test/load/test_187_api_nfr.py:90` sets `_BARS_BOUND_S = 15.0` for a ceiling-sized request. The architecture's measured figures (180-arch.data-serving.md lines 84-85 for msgpack savings, line 356 for 11.58 MB) will be wrong after the slice, and the design does not say to update them.

Reviewer: haiku-xhigh, run 2

### [NOTE] Failure handling is unstated for the new script and for a row with no window

`check_openapi_additive.py` (lines 317-320) does not say what happens when OLD is missing or not JSON. The futures builder's window lookup does not say what happens when a row has no window; as written that is a `KeyError` and an unhandled 500. Say both explicitly.

Reviewer: haiku-xhigh, run 2

### [NOTE] `closing_print` is a constant `false` on session and daily-family rows

The field sits on the shared `BarRecord`, so it appears on every equity row, but on session and daily-family rows it is always `false`. Keeping one schema is a defensible reason. The design should state it as the reason.

Reviewer: haiku-xhigh, run 2

### [PASS] Kalshi derived-candle alignment matches D7

`data/kalshi/serve_candle_periods.py:105-107` builds the bucket as `date_bin(span, end_period_ts − 1 min, epoch) + span`, so a derived `end_period_ts` is the bucket end and UTC-aligned. `period_start = end_period_ts − period` holds.

Reviewer: haiku-xhigh, run 2

### [PASS] Futures column names, nine-digit text and closed windows match D1, D4 and D6

`BAR_COLUMNS` includes `session_date` and `instrument_id` (`data/tick/tick_reads.py:48-58`). `ts_text` emits nine fraction digits (`data/tick/tick_format.py:41-46`). `TickWindow` is closed at both ends (`tick_reads.py:70-82`), which underpins the closed last-bar rule.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 34524 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 138
- Tokens — prompt / cached / cache write / completion / reasoning: 10402724 / 9850730 / 551872 / 302930 / not computed
- Duration: 1333.0 s
- Cost: $1.52
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Findings are numbered in the order of the frontmatter list. "Design" is `193-slice.uniform-bar-time-contract.md`.

- F001 (session-bar statement does not run): Decided. D3 now repeats the `date_bin` expression, adds `p.phase_end` to the `GROUP BY`, and appends the column to `SESSION_BAR_COLUMNS` with `unevaluated` kept last.
- F002 (`assign` shape change breaks tests): Decided. `assign` is unchanged; a new `assign_span` returns the end, and the integration oracle checks against it (D3).
- F003 (model-field and key-set pins): Decided. D8 names each pin and its new expectation.
- F004 (order does not keep the suite green): Decided. Each step that changes a model updates its pins and regenerates `openapi.json` (command named) in the same commit.
- F005 (`false` has no rule without a session row): Decided. D5 defines "covered" by the held session dates and `holidays_seeded_through`; outside it the mark is null. Test Cases added (after the horizon; covered weekend).
- F006 (print on a window's first UTC day): Decided. D5 states the session range read (one day before the frame's first UTC date). Test Case added; walkthrough step 2 gains a read of 2026-11-26.
- F007 (calendar read failure handling): Decided. Data Flow states the order (read, calendar read, build), names `app.state.db_pool`, and says failures go through the existing `504`/`500` handlers and never become null. Test Case added.
- F008 (no typed "no calendar" result): Decided. New `symbol_calendar_or_none` returns `None` for no instrument row or no calendar and raises on disagreement; `symbol_calendar` keeps its errors, so a `utc` read never gains a `404`. Test Cases added for each.
- F009 (closing volume promised): Decided. The Value bullet and the `agents.md` item now say the flag identifies the bar and says nothing about its volume; the 16:00-minute guidance stays.
- F010 (API layer computes without an exception): Decided. D10 records the exception and `180-arch.data-serving.md` now lists it beside 191 and 192. The equity rules moved into `market/bar_periods.py`, so the equity models only copy frame columns.
- F011 (one-line module, speculative consumers): Cut. `data/tick/time_bar_period.py` is removed; the futures end is one expression in the builder. The later-consumer claims and the "one pure function per market" pattern are removed.
- F012 (sweep script out of scope): Cut. Walkthrough step 8 and its mention in the development order are removed.
- F013 (walkthrough step 7 cannot run): Decided. The step now checks `collected` and `count` on the candlesticks response.
- F014 (null rule contradicts the plan and `has_extended_hours`): Decided. A calendar without extended hours is `false`; null is "not covered" or "no calendar". The Test Case is changed.
- F015 (interval semantics contradict): Decided. D1 states one rule: half-open; equal bounds are the single instant; two named route exceptions. The contract table drops its four interval labels.
- F016 (closing read duplicates existing reads): Decided. `market/closing_instants.py` is removed; the read uses `session_bounds`, `session_span`, `has_extended_hours` and the symbol calendar lookup. The last held session date is now used (the covered span).
- F017 (msgpack figures change): Decided. The ceiling measurement includes msgpack; Documentation adds re-measuring reference §7 (equity bars, Kalshi candlesticks) and the architecture's figures.
- F018 (default bars gain keys, reversing 174): Decided. D9 records the reversal and the trade-off; the architecture paragraph is amended; D8 names the test, which now pins nine keys.
- F019 (plan's "cut short by a session open" for `utc`): Decided. D2 states the reading (session-anchored bars only) and the plan entry is edited to say `utc` buckets are not cut.
- F020 (held session with NULL extended close): Decided. On a calendar with extended hours it raises `MissingExtendedBoundsError` (logged `500`). Test Case added.
- F021 (`from_dataframe` signature): Decided. The signature is unchanged; the frame carries `period_end` and `closing_print`, and D8 names the three tests whose frames gain the columns.
- F022 (`1d` futures bars have no width): Decided. D4 says `1d` uses no width: `period_end` is the session close.
- F023 (pasted examples go stale): Decided. Documentation adds re-capturing the three §3.2 examples and the §5.1 example with new dates.
- F024 (§5.1 already half-open): Decided. D7 now says half-open, as §5.1 states; the "does not claim a side" text is removed.
- F025 (trading-engine claims disagree): Decided. Value and Integration Points say the fields are on the API path only and nothing read today changes; the architecture's "both paths return the same data" is amended.
- F026 (contract stated five times): Cut. The contract table is the one statement; D sections keep the choice and reason, rejected alternatives are one line, Functional Requirements point at the table, and the §3.2/§6.1 changes are links.
- F027 (§2.1 naming rule): No change; a note. The API Contracts table already gives the type.
- F028 (bound not restated; Kalshi and futures unmeasured): The 15 s bound is now named in Technical Requirements. Kalshi and futures ceiling measurements not added; a note.
- F029 (`from_row` needs the period): Corrected. D7 says `from_row` takes `period_minutes`.
- F030 (`1d` width is `None`): Corrected with F022.
- F031 (step 9 names no decoder): Step 9 is removed; msgpack presence is a Test Case line.
- F032 (example figures have no source): Corrected. The example is labelled as production output read 2026-12-13.
- F033 (frontmatter date after today): No change. The pipeline stamped `dateUpdated` in UTC, where the date is 2026-12-14.
- F034 (D6 plan edit already made): Corrected. D6 now says the entry was edited.
- F035 (pool not named): Resolved with F007.
- F036 (two files over the size guideline): No change; a note for the task breakdown.
- F037 (`required` in the additive check): Corrected. D8 compares type and nullability of existing properties, so growth of `required` passes; the existing Test Case line says so.
- F038 (no-calendar and disagreeing-calendar cases): Added with F008.
- F039 (454 cited to the wrong source): Corrected. D5 cites the 174 note.
- F040 (NASDAQ wording): Corrected in D5.
- F041 (`dependencies` omits 174): Corrected. 174 is added to the design frontmatter and the plan entry. The date is as under F033.
- F042 (no stated bound; architecture figures stale): The bound is named (F028) and the architecture figures are in the Documentation list (F017).
- F043 (script and no-window failure handling): No change; a note.
- F044 (`closing_print` constant on session and daily rows): No change; a note.
- F045 (pass): No change.
- F046 (pass): No change.
