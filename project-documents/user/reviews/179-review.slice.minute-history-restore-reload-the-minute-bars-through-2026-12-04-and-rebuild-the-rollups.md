---
docType: review
layer: project
reviewType: slice
slice: minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: 208f840849a512510278fc614e9bcf939ed5626e
reviewedBlob: ba899ae68d3bcfaebd1d02fee30ef760985bedb7
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md"
    chars: 20577
    sha256: a8149dce2f7946b0b8011032b2c32c59285a7e0c8c862e2a5e8ddbd3210825fa
    whole: true
  - key: against
    path: "project-documents/user/architecture/140-arch.data-quality-operations.md"
    chars: 98428
    sha256: 8f67d17755aba71032ba2a10535cda12c5a58a08433b09d196bc3bfd44f7c995
    whole: true
filesRead:
  - "src/manta_trading/data/gaps/update_data_gaps.py"
  - "project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "src/manta_trading/data/gaps/minute_coverage.py"
  - "src/manta_trading/data/universe/move_history.py"
  - "scripts/cutover_common.py"
  - "src/manta_trading/api_server/queries.py"
  - "scripts/measure_off_tape_sweep_chunk.py"
  - "src/manta_trading/market/maintenance/cagg_repair.py"
  - "src/manta_trading/cli/commands/minute_volume.py"
  - "src/manta_trading/market/schema/migrations/minute.py"
  - "deploy/systemd/mt-daily-pass.service"
  - "deploy/systemd/mt-daily-pass.timer"
  - "src/manta_trading/market/timescale_minute_db.py"
  - "src/manta_trading/data/acquisition/daemon/minute.py"
  - "test/unit/test_schema_migrations.py"
searches:
  - "grep MinuteProviderName|update_data_gaps|def move_history|compute_missing_minute_sessions|minute-volume|rebuild.coverage|--order|MT_TIMESCALE_MAINTENANCE_URL|MT_TIMESCALE_DB_URL|OVERNIGHT_VOLUME_FIRST_SESSION in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/market/schema/migrations/*.py in /home/manta/source/repos/manta/trading-data"
  - "list_files scripts/cutover_*.py in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/user/architecture/140-slices*.md in /home/manta/source/repos/manta/trading-data"
  - "grep def update_data_gaps|def move_history|def compute_missing_minute_sessions|class MinuteProviderName|minute-volume|def rebuild_coverage|rebuild-coverage|\\\"--order\\\"|MT_TIMESCALE_MAINTENANCE_URL|OVERNIGHT_VOLUME_FIRST_SESSION|PROVIDER_HOLE in /home/manta/source/repos/manta/trading-data/src"
  - "grep 073|072|provider in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/__init__.py"
  - "grep 179|minute_restore|minute restore|restore in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep \\(179\\)|\\(180\\)|\\(178\\) in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "grep MINUTE_MIGRATIONS|^\\s+\\(?\\s*(7[0-9]|6[5-9]|0[67][0-9])[_ ,\"] in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep ^\\s+\\{\\s*$|\"number\"|\"name\"|\"id\"|\"version\"|^\\s+\"0[67][0-9]|073|072|071|070 in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep \"id\": \"(0[5-9][0-9]|1[0-9][0-9])[_a-z0-9]*\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep class MinuteProviderName|EODHD|ALPACA|POLYGON|= \"[a-z]+\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/historical_minute/provider.py"
  - "grep INSERT INTO minute_ohlcv|insert_minute|def insert|ON CONFLICT|created_at|off_tape in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/timescale_minute_db.py"
  - "grep INSERT INTO minute_ohlcv|ON CONFLICT|def _insert|def insert|created_at|provider in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/minute.py"
  - "grep (INSERT INTO|COPY|insert into|copy)\\s+minute_ohlcv|minute_ohlcv\\s*\\(\\s*time|INSERT INTO minute_ohlcv in /home/manta/source/repos/manta/trading-data"
  - "grep ^def |^async def  in /home/manta/source/repos/manta/trading-data/scripts/cutover_common.py"
  - "grep ^def |free|pause|basebackup|GB in /home/manta/source/repos/manta/trading-data/scripts/cutover_172_build.py"
  - "grep def data_minute_volume|\"--from\"|\"--to\"|\"--db-url\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/minute_volume.py"
  - "grep INSERT INTO minute_ohlcv|COPY minute_ohlcv|def main|--apply|dry in /home/manta/source/repos/manta/trading-data/scripts/measure_off_tape_sweep_chunk.py"
  - "grep raise |Refus|refus|instruments|_old|def |last_attempt|outcome in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/move_history.py"
  - "grep last_attempt|outcome|acquisition_state|def |restore|put back|precomputed|update_data_gaps in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/calendar_reconcile.py"
  - "grep PASS_TIMER\\s*=|PASS_UNIT\\s*=|mt-daily-pass|mt-minute|mt-serve\\b in /home/manta/source/repos/manta/trading-data"
  - "grep Kalshi|futures|daily|Persistent|ExecStart|OnCalendar|OnUnitActiveSec in /home/manta/source/repos/manta/trading-data/deploy"
  - "grep @router\\.get\\(\\s*\"/bars|granularity|start:|end:|Query\\( in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep ^def |eodhd_type|INDX|'INDEX'|delisted_date|first_listing|first_data_date|minute_fetch|acquisition_state in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/minute_sessions.py"
  - "list_files **/{reference,agents}.md in /home/manta/source/repos/manta/trading-data"
  - "grep not established in /home/manta/source/repos/manta/trading-data"
  - "grep /api/v1/bars|\"/bars in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep eodhd_type|'INDEX'|INDX|delisted_at_eodhd|delisted_date|is_index|venue in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/minute.py"
  - "grep lru_cache|_cache|cache\\b|ttl in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server"
  - "grep held_range|_range_cache|lru_cache|@cache|functools\\.cache|cached_property|_CACHE|_cache\\b in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep 'INDEX'|\"INDEX\"|INDX|is_index|eodhd_type in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition"
  - "grep created_at|add_retention_policy|add_compression_policy|compress_segmentby|compress_orderby in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep add_retention_policy|drop_chunks in /home/manta/source/repos/manta/trading-data/src"
  - "grep class EodhdType|INDEX\\s*=|\"INDEX\"|INDX in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep ^\\s*(from|import) cutover_|from scripts\\.|import scripts\\. in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep _COLUMNS\\s*=|_COLUMNS in /home/manta/source/repos/manta/trading-data/scripts/measure_off_tape_sweep_chunk.py"
  - "grep not established in /home/manta/source/repos/manta/trading-data/docs/api"
  - "grep scheduled|paused|refuse|PAUSE|pause in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/cagg_repair.py"
  - "grep def test_|import .*scripts|sys\\.path|from scripts in /home/manta/source/repos/manta/trading-data/test"
  - "grep _COVERAGE_INDEX_VIEW\\s*=|_COVERAGE_INDEX_VIEW in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/cagg_repair.py"
  - "grep hold_timer|release_timer|PASS_TIMER|wait_for_pass_to_end in /home/manta/source/repos/manta/trading-data/test/unit/test_cutover_common.py"
  - "grep Exit\\(|exit_code|raise typer|sys\\.exit|EXIT_|return 1|FAIL in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/minute_volume.py"
  - "grep 179|180 in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-slices.data-quality-operations.md"
  - "list_files src/manta_trading/market/schema/migrations/* in /home/manta/source/repos/manta/trading-data"
  - "grep MinuteProviderName in /home/manta/source/repos/manta/trading-data"
  - "list_files scripts/cutover_* in /home/manta/source/repos/manta/trading-data"
  - "grep def update_data_gaps|def compute_missing_minute_sessions|def compute_missing_ranges|def calendar_reconcile|def coalesce_data_gaps in /home/manta/source/repos/manta/trading-data/src"
  - "grep MINUTE_OHLCV_CHUNK_INTERVAL\\s*=|MINUTE_CAGG_CHUNK_INTERVAL\\s*=|OVERNIGHT_VOLUME_FIRST_SESSION\\s*=|MINUTE_VOLUME_\\w+\\s*= in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep _timescaledb_functions|MT_TIMESCALE_MAINTENANCE_URL|pg_stat_progress_basebackup|pg_ctl|mt-daily-pass in /home/manta/source/repos/manta/trading-data"
  - "list_files src/manta_trading/data/gaps/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep _timescaledb_functions|MT_TIMESCALE_MAINTENANCE_URL|MT_TIMESCALE_DB_URL\\b in /home/manta/source/repos/manta/trading-data"
  - "grep MINUTE_OHLCV_CHUNK_INTERVAL|OVERNIGHT_VOLUME_FIRST_SESSION|MINUTE_CAGG_CHUNK_INTERVAL in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep def move_history|OVERNIGHT_VOLUME_FIRST_SESSION|\"--order\"|def minute_volume|minute-volume|\"--to\" in /home/manta/source/repos/manta/trading-data/src"
  - "list_files **/mt-daily-pass* in /home/manta/source/repos/manta/trading-data"
  - "grep ON CONFLICT[^\\n]*\\n?[^\\n]*DO UPDATE|INSERT INTO minute_ohlcv in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep INSERT INTO minute_ohlcv in /home/manta/source/repos/manta/trading-data/test"
  - "list_files deploy/systemd/* in /home/manta/source/repos/manta/trading-data"
  - "grep ^def |^    def pause|resume|free|disk|basebackup in /home/manta/source/repos/manta/trading-data/scripts/cutover_common.py"
  - "grep ^def |basebackup|statfs|free_space|pause|resume in /home/manta/source/repos/manta/trading-data/scripts/cutover_172_build.py"
  - "grep scheduled|refuse|preflight|pause|walk|sibling|another view in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/maintenance/cagg_repair.py"
  - "grep ^(PASS_TIMER|PASS_UNIT|POLL_SECONDS)\\b.* in /home/manta/source/repos/manta/trading-data/scripts"
  - "list_files src/**/cagg_repair*.py in /home/manta/source/repos/manta/trading-data"
  - "grep mt-daily-pass|mt-minute-pass|PASS_TIMER|DAILY_PASS|MINUTE_PASS in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep scheduled|refuse|def preflight|pause|sibling|refresh policy|another in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/cagg_repair.py"
  - "grep \"id\": \"(06[5-9]|07[0-9])[a-z_0-9]*\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep notes|write|open\\(|\\.md in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/minute_volume.py"
  - "grep enable|start|minute-pass|mt-minute in /home/manta/source/repos/manta/trading-data/scripts/upgrade_production.py"
  - "grep \"--verify\"|newest-first|\"--family\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
  - "grep raise |refus|ValueError|UPDATE instruments|_old in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/move_history.py"
  - "grep last_attempt|outcome|update_data_gaps|precomputed|def  in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/gaps/calendar_reconcile.py"
  - "grep year|per.year in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/minute_volume.py"
  - "list_files **/{agents.md,reference.md,notes} in /home/manta/source/repos/manta/trading-data/project-documents"
  - "list_files **/agents.md in /home/manta/source/repos/manta/trading-data"
  - "list_files **/reference.md in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/user/notes/*179* in /home/manta/source/repos/manta/trading-data"
  - "grep prints|granularity.*Query|start.*Query in /home/manta/source/repos/manta/trading-data/src/manta_trading/api"
  - "list_files src/**/coverage_rebuild*.py in /home/manta/source/repos/manta/trading-data"
  - "grep /api/v1/bars|8100 in /home/manta/source/repos/manta/trading-data"
  - "grep scheduled|refus|pause|exit|def rebuild|def run_rebuild|--verify|verify in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/maintenance/coverage_rebuild.py"
  - "grep ^\\s*(async )?def \\w+|^class \\w+ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/timescale_minute_db.py"
  - "grep ^\\s*(async )?def \\w+ in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/acquisition/daemon/minute.py"
  - "grep pass_kind_symbols|072_|\"073|073_ in /home/manta/source/repos/manta/trading-data/test"
  - "grep write_minute_data_bulk\\(|_insert_minute_bars\\( in /home/manta/source/repos/manta/trading-data"
  - "grep INSERT INTO|CREATE TABLE|pass_runs|move_log|rollup_pending in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/universe/move_history.py"
  - "grep _timescaledb_functions in /home/manta/source/repos/manta/trading-data"
  - "grep _timescaledb_functions\\S* in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands/data.py"
turns: 110
promptTokens: 7531906
cachedTokens: 7012830
cacheWriteTokens: 518994
completionTokens: 279299
durationSeconds: 1149.3
costUsd: 1.329875
runId: run-20261226-p4-d2d3854b
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: integration
    summary: "Gap rows from 2026-12-07 are written as one span over existing terminal rows"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:232-236"
  - id: F002
    severity: concern
    category: state-recovery
    summary: "A rerun after a kill in step 1 is not specified"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:151-152"
  - id: F003
    severity: concern
    category: runnability
    summary: "The dry-run is said not to need the ref on origin, but preflight requires it"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:306-309"
  - id: F004
    severity: concern
    category: runnability
    summary: "The walkthrough and the interface use values that are never defined"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:366-380"
  - id: F005
    severity: concern
    category: error-handling
    summary: "The verify step names no command and has no failure handling"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:303,341"
  - id: F006
    severity: concern
    category: state
    summary: "The minute timer's state after success is unspecified, and the UNKNOWN rows let the daemon fetch"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:297"
  - id: F007
    severity: concern
    category: error-handling
    summary: "Failure modes for the copy path are not enumerated"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:151-157"
  - id: F008
    severity: concern
    category: nfr
    summary: "The NFRs of the path the rebuild feeds are not restated"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:336-345"
  - id: F009
    severity: concern
    category: architecture-alignment
    summary: "The provider column departs from the architecture's Scope and Out-of-scope lines"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:131-132"
    conflictsWith: "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - id: F010
    severity: concern
    category: proportionality
    summary: "The design is heavier than the slice needs"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:306-309"
  - id: F011
    severity: concern
    category: design-mechanism
    summary: "The chunk loader is described as one transaction across two databases"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:153-157"
  - id: F012
    severity: concern
    category: integration
    summary: "The timer hold uses the Kalshi timer helper"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:199-202"
  - id: F013
    severity: concern
    category: state-recovery
    summary: "The held-timer recovery rule cannot be implemented from timer state and conflicts with the success criterion"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:420-421"
  - id: F014
    severity: concern
    category: error-handling
    summary: "The report step runs a check that exits non-zero whenever a session fails"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:244-249"
  - id: F015
    severity: concern
    category: callers
    summary: "A script that writes minute bars is missing from the writer list"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:138-140"
  - id: F016
    severity: concern
    category: existing-code
    summary: "D5's status claim is wrong: symbols read STALE, not GAPS"
    location: "src/manta_trading/market/schema/migrations/minute.py:593-599"
  - id: F017
    severity: concern
    category: sequencing
    summary: "Stopping the timer does not stop a running pass; migration can break a running minute pass"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:199-202"
  - id: F018
    severity: concern
    category: state-management
    summary: "A rerun cannot reproduce the symbol map"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:122"
  - id: F019
    severity: concern
    category: existing-tests
    summary: "An existing test pins the last migration id and fails when 073 lands"
    location: "test/unit/test_schema_migrations.py:1347"
  - id: F020
    severity: concern
    category: integration
    summary: "The provider argument changes more callers than the design counts"
    location: "src/manta_trading/market/timescale_minute_db.py:129"
  - id: F021
    severity: concern
    category: operations
    summary: "The volume report has no mechanism and the #93 post has no owner"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:244-249"
  - id: F022
    severity: concern
    category: scope
    summary: "Plan 179's bookkeeping requirement is asserted, not checked"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:228-230"
  - id: F023
    severity: note
    category: wrong-claim
    summary: "The `mt-serve` restart rationale is wrong"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:304"
  - id: F024
    severity: note
    category: wrong-claim
    summary: "\"Rebuilding applies the symbol map by itself\" is wrong"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:222-223"
  - id: F025
    severity: note
    category: under-specification
    summary: "The chunk count does not follow from the stated date range"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:113,159-160,373-374"
  - id: F026
    severity: note
    category: convention
    summary: "The `DEFAULT 'eodhd'` backfill is a fallback value"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:134-137"
  - id: F027
    severity: note
    category: integration
    summary: "The acquisition writer hard-codes the provider as `'eodhd'`"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:322-324,360"
  - id: F028
    severity: note
    category: doc-drift
    summary: "The architecture's `update_data_gaps` text disagrees with the code on terminal rows"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:236"
  - id: F029
    severity: note
    category: wrong-claim
    summary: "\"Daily, futures and Kalshi data are not touched\" does not match the timer hold"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:288-290"
  - id: F030
    severity: pass
    category: verified
    summary: "Ticker-move rules match the code"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:186-197"
  - id: F031
    severity: pass
    category: verified
    summary: "Migration 073 is free, the provider enum matches, and the insert paths keep stored bars"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:57-58,131-132,424"
  - id: F032
    severity: pass
    category: verified
    summary: "The rollup order and the named interfaces exist"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:89-92,220-221"
  - id: F033
    severity: pass
    category: verified
    summary: "Scope, dependencies and effort match the slice plan entry"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:6-9"
  - id: F034
    severity: note
    category: documentation
    summary: "The Polygon figure has no source in the repo"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:49-50"
  - id: F035
    severity: note
    category: documentation
    summary: "The chunk count does not match the stated span"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:373-374"
  - id: F036
    severity: note
    category: success-criteria
    summary: "The health criterion conflicts with the design's own expected FAIL"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:355"
  - id: F037
    severity: note
    category: documentation
    summary: "\"All three copies\" is never defined"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:72"
  - id: F038
    severity: note
    category: integration
    summary: "The contract with 180 does not name the first session"
    location: "project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:323"
  - id: F039
    severity: pass
    category: existing-code
    summary: "Migration id, chunk interval and constants match the code"
    location: "src/manta_trading/market/schema/migrations/minute.py:2918"
  - id: F040
    severity: pass
    category: existing-code
    summary: "Both insert paths keep an existing bar's provider"
    location: "src/manta_trading/market/timescale_minute_db.py:210-214"
  - id: F041
    severity: pass
    category: existing-code
    summary: "The named commands and helpers exist"
    location: "scripts/cutover_172_build.py:98-125"
---

# Review: slice — slice 179

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 26 findings | $0.6212 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 25 findings | $0.7039 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 32 → 22 findings | $0.0047 |

## Findings

### [CONCERN] Gap rows from 2026-12-07 are written as one span over existing terminal rows

D5 writes UNKNOWN rows for 2026-12-07 to the last completed session "through `update_data_gaps`". For minute with no `precomputed_ranges`, that call inserts one row spanning the whole window (`src/manta_trading/data/gaps/update_data_gaps.py:171-182`). Its delete keeps PROVIDER_HOLE and RETRY_EXHAUSTED rows (`update_data_gaps.py:338-356`), and the insert keys on exact `(gap_start, gap_end)`. The new span therefore sits over any PROVIDER_HOLE row inside it. That breaks Test Case 422 ("no second row over them") and creates the overlapping rows the code's own docstring warns cause double fetches.

The architecture's minute procedure says the initial recompute "writes one row per missing session-range" (140-arch lines 1140-1141), and gap ranges are session-normalized (lines 79-80). A single span does neither. `calendar_reconcile.py` (`_rewrite`, lines 135-175) already passes `precomputed_ranges`. The fix is to call `compute_missing_minute_sessions` (`minute_coverage.py:195-265`, `respect_terminal_rows` defaults to True) and pass its ranges through.

The section also leaves three selectors unnamed: "not an index" (`instruments.eodhd_type = 'INDEX'`, `data/universe/eodhd_classification.py:13-21`), "not delisted", and "has had a minute fetch" (an `acquisition_state` minute row with an outcome, which `calendar_reconcile` requires). Name them.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D5 writes one UNKNOWN span over rows that must survive" (src/manta_trading/data/gaps/update_data_gaps.py:171-184)

Line 232-234 says the post-2026-12-04 gap rows are written "through `update_data_gaps`". For minute granularity with no `precomputed_ranges`, that writer inserts a single row spanning the whole window (lines 171-184). Its delete keeps PROVIDER_HOLE and RETRY_EXHAUSTED rows (lines 333-355). So a symbol with a PROVIDER_HOLE over 2026-12-07 to 12-11 gets a second, overlapping UNKNOWN row. That contradicts line 236 ("keep it") and the test at line 422 ("no second row over them"). The writer also needs a keyword `outcome` (line 56), an open transaction and the `(symbol, granularity)` advisory lock (lines 100-103; arch 140:880 says the lock is taken inside), none of which the design mentions. The fix is to compute the ranges with `compute_missing_minute_sessions` (default `respect_terminal_rows=True`, `minute_coverage.py:195-202`) and pass them as `precomputed_ranges`. `calendar_reconcile._rewrite` already does this and restores `last_attempt_ts` (`calendar_reconcile.py:135-175`), so D5 should reuse it. Line 233 also leaves "not an index", "not delisted" and "had a minute fetch" undefined; name the fields (`eodhd_type`/`eodhd_exchange`, `delisted_at_eodhd`, an `acquisition_state` minute row).

### [CONCERN] A rerun after a kill in step 1 is not specified

Step 1 creates the empty chunk in its own transaction. Test Case 416 expects a rerun to load a chunk killed mid-COPY, which means the chunk exists and is empty. State management (line 122) treats it as not done, so the rerun reaches step 1 again on the same range. The design does not say that step 1 is skipped when the chunk exists, and does not say what `create_chunk` does on an existing range. State that the rerun checks for the chunk by range and creates it only when absent.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Chunk creation is not idempotent and has no precedent here" (project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:151-152)

Step 1 calls `_timescaledb_functions.create_chunk` for each chunk with no existence check. The repo uses `_timescaledb_functions` only for `cagg_watermark` (`src/manta_trading/cli/commands/data.py:3276`, `:3394`), so `create_chunk` is unproven here. A rerun after a kill during COPY (test at line 416) reaches step 1 again for a chunk that already exists. The design also does not say whether the deletion left chunks in the range. Fix: check `timescaledb_information.chunks` and skip creation when the chunk exists, and name the role that runs it (line 82-83).

### [CONCERN] The dry-run is said not to need the ref on origin, but preflight requires it

Line 306 says `--dry-run` runs preflight, and line 309 says "Neither needs the ref to be on origin." `preflight()` refuses a ref that is not on origin (`scripts/cutover_common.py:127-147`, "push it first"). Walkthrough step 1 passes `HEAD` (line 370), so it fails on any unpushed checkout. Either the dry run skips the origin check, which the text should say, or step 1 uses a ref that is on origin.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The dry-run step contradicts itself and fails on an unpushed ref" (project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:306-309)

Line 297 puts "ref on origin" in preflight and line 306 says `--dry-run` runs preflight. Lines 308-309 then say a dry-run "needs" no ref on origin. Walkthrough step 1 passes `HEAD`, which is unpushed. The existing preflight refuses an unpushed ref (`scripts/cutover_common.py:136-146`). State in the table that the origin check is skipped for `--dry-run`.

### [CONCERN] The walkthrough and the interface use values that are never defined

- `$REHEARSAL_URL` (line 379) is set nowhere.
- `RESTORE` (line 367) is set and never used.
- The script signature is `<ref>` (line 293) and takes no backup URL, so the script has no defined source for the backup. Name the flag or environment variable.
- "The script starts it with `pg_ctl` when it is down" (lines 80-81) needs a data directory and config path. Plan entry 178 gives `/data/restore-20261213/conf/postgresql.conf`. The design does not.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Walkthrough inputs are undefined and the release hand-off is unnamed" (project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:367)

`RESTORE` (line 367) is set and never used, and the script names no way to receive the backup URL (no env var or flag). `$REHEARSAL_URL` (line 378) is never set, and no step creates the throwaway database. `pg_ctl` (line 80-81) names no data directory or config. Step 3 needs `vX.Y.Z` on origin (line 297), but no step creates or pushes that tag, and line 385 hands the release to an unnamed step. Name the env var, the rehearsal database command, the `pg_ctl` paths, and the tag command the agent runs, or the PM authorization for the release.

### [CONCERN] The verify step names no command and has no failure handling

Line 303 says "coverage verify", and line 341 says "the minute coverage verify exit 0". Neither names a command. The architecture gives both. After a restatement older than 365 days or a rollup repair, run `rebuild-coverage --verify`, and on exit 1 run `repair-coverage` (140-arch lines 1884-1888). After raw restructuring, run `caggs verify`, and on failure run `caggs repair` (lines 808-810). The verify step has no handler, so a rerun repeats the same failing check. Name `mt data caggs rebuild-coverage --family minute --verify` and the repair step for each exit code.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The coverage check and its sequence are not named" (project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:214-216)

Arch 140:1884-1888 requires `rebuild-coverage --family minute --verify` after a rollup repair, and `repair-coverage` on exit 1. Line 216 runs `rebuild-coverage --family minute`, which is the rebuild, not the check. Line 341 says "coverage verify exit 0" with no command. The code also sets an order. `rebuild_coverage` refuses unless `minute_coverage`'s refresh and columnstore jobs are paused and the 4h refresh is scheduled (`src/manta_trading/market/maintenance/coverage_rebuild.py:338-368`, `371-400`). `caggs repair` refuses unless its own jobs are paused and the coverage-index cagg is scheduled when another view is repaired (`cagg_repair.py` checks 1 and 4). Line 215 pauses "each view's jobs" but not the coverage jobs, and does not say the 4h jobs must be resumed before the coverage step. Line 89 cites 163, 169 and 172 but not 175, which added `--verify` and `repair-coverage`. Give the pause/resume order and the exact verify command.

### [CONCERN] The minute timer's state after success is unspecified, and the UNKNOWN rows let the daemon fetch

Preflight checks that the minute timer is disabled (line 297), but no step keeps it disabled. The UNKNOWN rows the design writes are actionable under the architecture (140-arch lines 1149-1150). When `mt-minute-pass.timer` runs (`deploy/install-production.sh:36-37`), it fetches EODHD bars from 2026-12-07 on, which line 70 excludes and slice 180 must replace. Have the script disable `mt-minute-pass.timer` itself and verify it at the end, and make the success criteria say it stays disabled until slice 180.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The minute timer's end state is undefined" (project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:70)

UNKNOWN rows are actionable: the minute daemon fetches the most recent one (arch 140:1142-1152). Line 70 excludes starting the minute timers and fetching from EODHD. Line 297 disables the minute timer. Line 354 requires that no timer be left held after success, and `scripts/upgrade_production.py` restarts the timers it held ("as found", its header, line 26). Nothing says the minute timer stays stopped after success. If the release step restarts it, the daemon fetches EODHD for 2026-12-07 onward at 5 credits per intraday call (arch 140:1518), and that is the data slice 180 replaces. State that the minute timer stays stopped until 180, and reword line 354 to say which timers are released.

### [CONCERN] Failure modes for the copy path are not enumerated

The prerequisites say a reboot stops the backup (lines 80-81). D2 and the tests cover a kill (416), a checksum mismatch (418) and a base backup starting (419). Not covered: the backup connection dropping or the backup stopping during a COPY; a production statement error or timeout during COPY, checksum or compress; and a compress error after COPY. For each, state the outcome: the chunk transaction rolls back, the worker reports the chunk, the run stops after in-flight chunks, and a rerun restarts the backup. Add one Test Cases line per case, for example "Backup stops mid-COPY: chunk empty, run stops naming it, rerun after `pg_ctl start` loads it."

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Failure handling is missing for backup-side I/O and the base-backup wait" (project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:153-155)

Step 2 reads from the backup, but no case covers the backup stopping or the host rebooting mid-chunk (line 80-81 says a reboot stops it). The test list (lines 408-424) has no such line. The base-backup wait (lines 168-170) has no bound, so a backup that runs for hours stalls the load with no failure path. Add a test line: backup stops during a chunk, the chunk rolls back, the run stops naming the chunk, and a rerun restarts the backup with `pg_ctl` and loads it. Also set a bound or an alert for the wait.

### [CONCERN] The NFRs of the path the rebuild feeds are not restated

The rebuild rewrites `minute_coverage`, which `data_status` reads. The architecture states both targets. The `data_status` read has a no-regression margin against the 7.8 s scan, with 2.636 s measured at the shipped width and tracked by `test/load/test_167_data_status_nfr.py` (140-arch lines 240-266). The coverage freshness probe has a 10 s statement budget and a 25% ceiling (lines 1491-1514, `test/load/test_169_coverage_freshness_probe_nfr.py`). The design restates neither, and no success criterion runs those tests. Add the targets and a criterion that both tests pass against the restored database.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The NFR for the data_status read is not restated" (project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:301)

The rebuild of `minute_coverage` (line 301) feeds `bars_summary`, which is the `data_status` read path. Arch 140:240-266 sets that path's NFR as a no-regression margin against the 7.8 s raw scan, with 2.636 s recorded at the 7-day width. The design restates no target and adds no timed read to the verify step (line 303). Restate the target and add an `mt data status` timing to verify.

### [CONCERN] The provider column departs from the architecture's Scope and Out-of-scope lines

D1 and the 180 provides list use per-bar providers, and slice 180 "adds its own." The architecture's Scope says "One provider per granularity (EODHD by default) for stored data" (140-arch line 32). Its Out of scope says "Single provider per granularity for now. Adding a secondary is a separate slice when justified" (lines 1678-1679). The 179 amendment (lines 1993-2000) introduces the per-bar column but does not change those lines. Bringing the design back in line would drop the column, which is slice 179's scope item (1) and 180's contract. The fix is the architecture amendment this slice already lists (140 is in the update list).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Multi-provider minute storage conflicts with the architecture's Scope" (project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:131-132)

Arch 140 line 32-33 says "One provider per granularity (EODHD by default) for stored data." The 178 amendment (lines 35-37) allows a second provider only as a comparison source "when nothing it returns is stored". Lines 51, 322 and 360 of this design, and plan 180 ("rows marked with their provider"), store slice 180's Alpaca-built minute bars under their own provider name in `minute_ohlcv`. The 179 amendment at arch 140:1997 says the column names each bar's source, but Scope at line 32 is not amended. This needs a PM decision: amend Scope for stored multi-provider minute bars, which changes 180's contract, or restrict 180 to comparison-only.

### [CONCERN] The design is heavier than the slice needs

Cut or simplify these:
- `--rehearse <url>` and `--chunks` (lines 306-309) add a second execution mode to a production script to do what Technical Requirements 351-352 already require, tests between two throwaway databases. Test the loader directly, and drop walkthrough step 2 (lines 376-383).
- The 2023 table in D6 (lines 251-258) restates slice 178's measurements. A pointer to the 178 design is enough.
- The four new files in `scripts/` (lines 100-105) hold code that runs once. The map, load and gap steps can share one module with the orchestrator, and the tests need only its functions.
- The `mt-serve` restart (line 304) is not needed. See the note below.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Cut the single-use rehearsal mode and the restated measurements" (project-documents/user/slices/179-slice.minute-history-restore-reload-the-minute-bars-through-2026-12-04-and-rebuild-the-rollups.md:306-309)

Cut `--rehearse <url>` and `--chunks` (lines 306-309, and walkthrough step 2 at lines 376-383). They add a second execution mode to production code, and the integration test already required at lines 351-352 covers the same load, resume and refusal cases. Cut the by-year table at lines 251-258, which restates slice 178 and 177 evidence and belongs in the notes file. Lines 454-456 restate the checksum and time-zone rules that belong in the test list. The four workers and the base-backup wait stay: the measurements and the WAL risk justify them.

### [CONCERN] The chunk loader is described as one transaction across two databases

D2 says "In one transaction: COPY out of the backup and into `minute_ohlcv` … compress the chunk; commit." A PostgreSQL transaction cannot span the backup server and production. The repo's own copy tool opens two connections (`scripts/measure_off_tape_sweep_chunk.py:65`). The atomic unit is the production side: COPY IN, checksum, compress, commit. The backup side is a separate read-only query. Reword D2 so the backup checksum runs in its own read, and so the rollback in Test Case 418 refers to production. Line 157 ("complete … or empty") holds only because of the production-side transaction.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The timer hold uses the Kalshi timer helper

D3 says the daily timer is held "as earlier cutovers did." The shared helper does not hold it. `scripts/cutover_common.py:32-33` sets `PASS_UNIT` and `PASS_TIMER` to `mt-kalshi-pass.service` and `.timer`, and `hold_timer()` and `wait_for_pass_to_end()` (lines 116-159) act on those. Calling it would hold the Kalshi timer and wait on the Kalshi pass. The daily unit is `mt-daily-pass.timer` (`deploy/systemd/mt-daily-pass.service:16` runs `mt data daemon run --daily`). Name a helper that takes the unit. `cutover_172_eligible_rollups.py:83` already holds a tuple of timers. `test/unit/test_cutover_common.py` does not reference `hold_timer` or `release_timer`, so generalizing them breaks no test there.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The held-timer recovery rule cannot be implemented from timer state and conflicts with the success criterion

Test Case 420-421 says a rerun "starts the timer, which is recognised as held because it is enabled but not active." The existing pair restores a timer only when it was active at hold time (`release_timer(was_active)`, `scripts/cutover_common.py:150-167`). A rerun would see "not active" and leave it stopped. "Enabled but not active" is also what an operator's deliberate stop leaves, so a rerun would start a timer someone stopped on purpose. Criterion 354 ("no held timer is left after success or failure", line 354) is violated by a kill, which the test case itself leaves held until a rerun.

Pick a rule the rerun can check. Either record what the run paused and held in a marker (line 120 says there is no progress file, so justify the exception), or state a production invariant such as "the daily timer is active outside a run." Then reword line 354 to cover handled failures, and say that a killed run's hold ends at the rerun.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The report step runs a check that exits non-zero whenever a session fails

`mt data minute-volume` exits 1 when any session fails (`src/manta_trading/cli/commands/minute_volume.py:156`, `:169-172`). D6 expects every session to fail, and the report row (line 304) runs it. The cutover would exit non-zero on a correct restore, so Expected for step 3 ("every step PASS and exit 0", line 402) cannot be met. State that the report step records the verdict as information and does not treat its exit code as a restore failure.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A script that writes minute bars is missing from the writer list

D1 says "About 20 test files insert minute bars directly and must name one." The repo's INSERT or COPY into `minute_ohlcv` appears in 26 files: the two insert paths, the migration module, 22 test-side files (including two helpers), and `scripts/measure_off_tape_sweep_chunk.py`. The script is missed. Its `_COLUMNS` (line 40) omits `provider`, and its COPY (line 70) fails once migration 073 adds the NOT NULL column. Name the script in the change list and add `provider` to its columns.

Reviewer: haiku-xhigh, run 1

### [CONCERN] D5's status claim is wrong: symbols read STALE, not GAPS

Line 239 says `mt data status` then shows these symbols as "GAPS or FAILED, not OK". The view's CASE checks FAILED first, then STALE (last attempt NULL or older than the newest ended walk anchor), then GAPS, then OK. Line 237-238 puts `last_attempt_ts` back to its old value, so a symbol whose last attempt predates the newest minute walk anchor reads STALE. The sentence should list STALE, and the success criteria should check the result. Arch 140:303-313 has the same ordering.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Stopping the timer does not stop a running pass; migration can break a running minute pass

Line 199-202 holds `mt-daily-pass.timer` from the map to the last chunk, and line 297 disables the minute timer. Stopping a timer leaves a running service alone. `mt-daily-pass.service` runs `mt data daemon run --daily --stop-when-done` (`deploy/systemd/mt-daily-pass.service:16`), and the instrument update that moves tickers is its first step (arch 140:1928-1931). `scripts/cutover_common.py:111-119` and `150-159` (`hold_timer`) wait only on `mt-kalshi-pass.service`. Migration 073 (line 315) also drops the default before the map step, so a minute pass still running on the old code fails its inserts. Fix: stop both timers, wait for `mt-daily-pass.service` and `mt-minute-pass.service` to be inactive, then migrate, then compute the map.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A rerun cannot reproduce the symbol map

The map is held in memory only (line 199). A rerun recomputes it from production `instruments`, which slice 176 changes. Complete chunks are skipped on a count alone (lines 122 and 417), so a chunk loaded under the first run's map is never checked against the new one. The rerun also starts the daily timer (lines 420-421), and if that happens before the map is recomputed, the map can change under the load. Fix: write the map used by the first run to the run's report and refuse a rerun whose map differs (or check skipped chunks by checksum against it). Start timers only after that check passes.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An existing test pins the last migration id and fails when 073 lands

The test asserts `MINUTE_MIGRATIONS[-1]["id"] == "072_pass_kind_symbols"`. Its docstring says landing a migration is "a deliberate, test-breaking act". The design does not list this file; step 1 (line 444) covers only "the tests that insert bars". Update the pin in the same change.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The provider argument changes more callers than the design counts

`write_minute_data_bulk(symbol, data)` and `_insert_minute_bars(conn, symbol, bars)` (`src/manta_trading/data/acquisition/daemon/minute.py:1496`) must take a provider. Their callers are 27 test call sites in 10 test files plus the production caller at `daemon/minute.py:1104`. Lines 139-140 say "about 20 test files", which matches only files with raw `INSERT INTO minute_ohlcv`. Seven of the ten test files are not in that count: `test/integration/api_server/test_bars_latest.py`, `test/integration/test_eligible_minute_read.py`, `test/integration/testtimescaleminutedatadbintegration.py`, `test/performance/testtimescaleminutedatadbperformance.py`, `test/unit/data/acquisition/daemon/test_minute.py`, `test/unit/testtimescaleminutedatadb.py` and `test_timescale_performance_demo.py`. The design also does not say the daemon passes `settings.minute_provider`. Name the signature change and these callers in the component table.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The volume report has no mechanism and the #93 post has no owner

`mt data minute-volume` (`src/manta_trading/cli/commands/minute_volume.py`) writes no file and produces no per-year summary. The design says its lines "go to" `user/notes/<date>-179-minute-volume.md` and that a summary is "posted on #93". It names no redirect, no summary step and no command for the post. Posting to a public issue is outward-facing, so name the commands (for example `gh issue comment 93 --body-file <file>`) and state who runs them and that the PM authorized it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Plan 179's bookkeeping requirement is asserted, not checked

Plan 179 item (3) requires minute gap and acquisition bookkeeping "made consistent with what was loaded". D5 says the rows through 2026-12-04 need no change and adds no check. Add a verify query: no PROVIDER_HOLE row covers a session that has restored bars, and the count of rows for restored sessions matches the bars.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `mt-serve` restart rationale is wrong

The API's cached universe edges (`UniverseEdgeCache`, `src/manta_trading/api_server/queries.py:175-230`) expire after `CAGG_FRESHNESS_CACHE_TTL`, which is 60 s (`src/manta_trading/constants.py:379`). Cached ranges reread themselves within a minute. Drop the restart, or give the real reason for it.

Reviewer: haiku-xhigh, run 1

### [NOTE] "Rebuilding applies the symbol map by itself" is wrong

The rollups read `minute_ohlcv` as stored. The map is applied at copy time (D2), and the rebuild reads the already-mapped symbols. Reword.

Reviewer: haiku-xhigh, run 1

### [NOTE] The chunk count does not follow from the stated date range

2004-01-02 to 2026-12-04 is 8,372 days, about 1,196 seven-day chunks. The design says 1,224 (lines 113, 373-374). The copy has no lower bound; line 159-160 gives only the upper cutoff. If the backup holds bars before 2004-01-02, the restore copies them, and the architecture's floor (140-arch lines 1238-1240) does not allow that. State the lower bound and derive the count from it.

Reviewer: haiku-xhigh, run 1

### [NOTE] The `DEFAULT 'eodhd'` backfill is a fallback value

The project rules forbid silent fallback values. The backfill is defensible because AlphaVantage is removed and EODHD is the sole OHLCV provider (140-arch lines 1731-1732). The design should say so and cite it.

Reviewer: haiku-xhigh, run 1

### [NOTE] The acquisition writer hard-codes the provider as `'eodhd'`

`_update_acquisition_state` writes `'eodhd'` as a literal (`src/manta_trading/data/gaps/update_data_gaps.py:377`). The bar path for slice 180 is covered, since the column is text. 180's gap and acquisition writes will still need the provider passed in. Name that as 180's work, or add it to 179.

Reviewer: haiku-xhigh, run 1

### [NOTE] The architecture's `update_data_gaps` text disagrees with the code on terminal rows

The design's "keep it" matches the code (`update_data_gaps.py:333-356`). Architecture 140 step 3 (lines 909-913) says the delete covers all intersecting rows. Correct 140 to the code's behaviour while the architecture file is being updated.

Reviewer: haiku-xhigh, run 1

### [NOTE] "Daily, futures and Kalshi data are not touched" does not match the timer hold

The daily pass is held from the map to the last chunk (lines 199-202). Daily bars wait for the load, and so does the slice-176 symbol-list update, which is the daily pass's first step (140-arch lines 1929-1930). Say so.

Reviewer: haiku-xhigh, run 1

### [PASS] Ticker-move rules match the code

A rename renames the instrument row (`src/manta_trading/data/universe/move_history.py:269-279`). A split keeps the old row and moves the data through the cutoff to a twin inserted from EODHD's delisted list (`:281-309`). Minute data moves by `time < cutoff_instant` (`_SPLIT_PREDICATES`, `:88-99`), and the cutoff is the midnight ending that day in the instrument's calendar zone. These match D3.

Reviewer: haiku-xhigh, run 1

### [PASS] Migration 073 is free, the provider enum matches, and the insert paths keep stored bars

The last migration ID is `072_pass_kind_symbols` (`src/manta_trading/market/schema/migrations/minute.py:2918`). `MinuteProviderName` has only `EODHD = "eodhd"` (`src/manta_trading/data/historical_minute/provider.py:52-61`), as D1 says. Both insert paths use `ON CONFLICT ... DO NOTHING` (`src/manta_trading/market/timescale_minute_db.py:210-214`, `src/manta_trading/data/acquisition/daemon/minute.py:1529-1531`), which satisfies "the stored bar keeps its provider" (Test Case 424).

Reviewer: haiku-xhigh, run 1

### [PASS] The rollup order and the named interfaces exist

`_COVERAGE_INDEX_VIEW` is the 4h cagg (`src/manta_trading/market/maintenance/cagg_repair.py:108`), and `caggs repair` refuses to repair another view while its refresh is paused (lines 186-227). So "4h first" is consistent with the code. `headroom_gb`, `set_scheduled` and `paused_next_jobs` exist in `scripts/cutover_172_build.py` (lines 98, 125, 134). `update_data_gaps`, `compute_missing_minute_sessions`, `rebuild-coverage` and `repair --order` all exist.

Reviewer: haiku-xhigh, run 1

### [PASS] Scope, dependencies and effort match the slice plan entry

Slice plan entry 39 (`project-documents/user/architecture/140-slices.data-quality-operations.md:119`) lists the same four scope items, the dependency on 178, and effort 3/5. The design lists 178 as its dependency and 180 as its interface, which matches entry 40 (line 121, dependencies 178 and 179).

Reviewer: haiku-xhigh, run 1

### [NOTE] The Polygon figure has no source in the repo

"Within 0.4% of Polygon on 14 of 15 symbols" is not among the measurements listed at lines 42-43 and has no notes file. Slice 181's entry records that the PM cancelled Polygon. Cite the file where the figure was measured.

Reviewer: haiku-xhigh, run 2

### [NOTE] The chunk count does not match the stated span

7-day chunks from 2004-01-02 to 2026-12-04 (8,373 days) give about 1,197 chunks, not 1,224. Either the start date or the count is wrong. The dry run will show which; check the backup's earliest bar.

Reviewer: haiku-xhigh, run 2

### [NOTE] The health criterion conflicts with the design's own expected FAIL

Line 355 says no health check that passed before the run may fail after it. Walkthrough step 6 (lines 402-404) expects the minute-volume check to FAIL on restored sessions, and that check was informational before any bars existed. Name the checks expected to change.

Reviewer: haiku-xhigh, run 2

### [NOTE] "All three copies" is never defined

Lines 72 and 437-438 refer to "three copies" of the backup without listing them. Name them, or drop the number.

Reviewer: haiku-xhigh, run 2

### [NOTE] The contract with 180 does not name the first session

Line 323 says 179 provides "the first session with repeated auction volume" without giving a date or where it is recorded. Plan 180 (item 4) starts there. Name the session date and the report field that holds it.

Reviewer: haiku-xhigh, run 2

### [PASS] Migration id, chunk interval and constants match the code

072 is the last migration id, so 073 is free. `MINUTE_OHLCV_CHUNK_INTERVAL` is 7 days (`src/manta_trading/constants.py:409`), matching line 159. `OVERNIGHT_VOLUME_FIRST_SESSION` is 2026-12-07 (`constants.py:1770`), matching line 1967 of the arch document. `MT_TIMESCALE_MAINTENANCE_URL` is used by the existing cutovers.

Reviewer: haiku-xhigh, run 2

### [PASS] Both insert paths keep an existing bar's provider

Both insert paths use `ON CONFLICT (symbol, time) DO NOTHING` (`timescale_minute_db.py:214`, `daemon/minute.py:1531`), so the test at line 424 needs no code change.

Reviewer: haiku-xhigh, run 2

### [PASS] The named commands and helpers exist

`headroom_gb`, `set_scheduled` and `jobs` exist, as do `update_data_gaps`, `compute_missing_minute_sessions`, `caggs repair --order newest-first` (`data.py:3737`), `rebuild-coverage --verify` (`data.py:3913`), `minute-volume --to` (`minute_volume.py:146`), `mt-minute-pass.timer` and `mt-serve`. The API route `/api/v1/bars/{symbol}` and port 8100 match the walkthrough.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 32070 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 110
- Tokens — prompt / cached / cache write / completion / reasoning: 7531906 / 7012830 / 518994 / 279299 / not computed
- Duration: 1149.3 s
- Cost: $1.33
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Resolved 2026-12-26 in the slice 179 design and architecture 140.

- Finding 1: fixed. D5 takes the missing ranges from `compute_missing_minute_sessions`, passes them to `update_data_gaps` as `precomputed_ranges` in one transaction under the symbol's lock, and names the three selecting columns.
- Finding 2: fixed. D2 step 1 creates the chunk only when production does not have it, and the kill test case says so. Production holds no minute chunks today.
- Finding 3: fixed. The preflight row says `--dry-run` skips the origin check.
- Finding 4: fixed. The backup's socket, data directory and config are named as constants of the script. The unused `RESTORE` and the undefined `$REHEARSAL_URL` are gone. The walkthrough says the `/release` skill creates the tag and runs the restore once the Project Manager asks for the release.
- Finding 5: fixed. The verify step names both commands, the repair for each, and one second attempt. D4 gives the pause and resume order. Slice 175 is cited.
- Finding 6: fixed. `mt-minute-pass.timer` stays disabled until slice 180. The script never starts it and stops if it is enabled, and a criterion checks it at the end.
- Finding 7: fixed. D2 says any database error stops the run after the other workers finish. Test cases cover the backup stopping, a production error or timeout, and a base backup still running after six hours.
- Finding 8: fixed. A criterion and a verify item measure the reads behind `mt data status` (under 7.8 s) and the freshness probe (under 2.5 s) on the restored database.
- Finding 9: fixed in architecture 140. Scope and Out of scope now allow more than one provider for stored minute bars, one per bar. The Project Manager decided this on 2026-12-23 in slice plan entries 179 and 180.
- Finding 10: fixed. `--rehearse`, `--chunks`, the rehearsal step, the 2023 table and the `mt-serve` restart are cut, and the three helper files are one. The table's figures are kept in one sentence, because they were measured for this design and are not in slice 178's.
- Finding 11: fixed. D2 describes a read-only query on the backup and one transaction on production.
- Finding 12: fixed. The design uses the timer hold in `cutover_172_eligible_rollups.py`, given the units to hold, and says the one in `cutover_common.py` is Kalshi's only.
- Finding 13: fixed. An enabled timer is an active one, and a timer meant to stay off is disabled. The script starts each enabled timer at its release point. The criterion separates a handled failure from a kill.
- Finding 14: fixed. The report step calls slice 178's functions instead of the command, and the verdicts do not affect the exit code.
- Finding 15: fixed. `scripts/measure_off_tape_sweep_chunk.py` is in D1's list.
- Finding 16: wrong, no change. Measured on 2026-12-26: 13,092 of the 13,094 fetched symbols have a last attempt after the newest minute walk anchor (2026-12-12), and the view shows one fetched symbol as `STALE`. The anchor cannot move while the minute pass is disabled, so symbols given `UNKNOWN` rows read `GAPS`.
- Finding 17: fixed. The daily and Kalshi timers are stopped and any running minute, daily or Kalshi pass is waited out before the migration and the map. The minute timer is already required to be disabled.
- Finding 18: fixed by stating why no stored map is needed. A move made between two runs also moves the bars already loaded, so the recomputed map is the right one. The verify step compares every symbol's bar count with the backup's under the current map, and a test case covers it.
- Finding 19: fixed. D1 names `test_schema_migrations.py` and its pin.
- Finding 20: fixed. The component table names both functions, the required argument and the daemon's `settings.minute_provider`. D1 counts the 27 calls in 10 test files.
- Finding 21: fixed. The report step writes the file and the yearly summary. The agent running the restore posts it with `gh issue comment 93 --body-file`: it is the project's own issue, and plan entry 179 asks for the findings to be reported.
- Finding 22: fixed. The 94,718 minute gap rows were compared with the backup's after the renames and differ only on split tickers. The verify step and a criterion repeat this. The suggested query (no `PROVIDER_HOLE` row over a session with bars) was not used, because the backup itself fails it on 11 of 1,499 sampled rows.
- Finding 23: fixed. The restart is removed.
- Finding 24: fixed. Reworded: the rebuild reads bars already stored under their mapped symbols.
- Finding 25: fixed. The backup has 1,225 chunks because 28 are four hours long. The load now follows production's 7-day grid, 1,197 weeks from 2004-01-01. The earliest bar is 2004-01-01 00:16 UTC and is copied as stored.
- Finding 26: no change. D1 already says existing rows are EODHD's, and the same migration drops the default.
- Finding 27: no change. Left to slice 180, which adds the provider that needs it.
- Finding 28: fixed in architecture 140. Step 3 now matches the code.
- Finding 29: fixed. The sentence says daily bars and the symbol list wait for the load to end.
- Finding 30: pass, no change.
- Finding 31: pass, no change.
- Finding 32: pass, no change.
- Finding 33: pass, no change.
- Finding 34: no change. The figure comes from slice plan entry 179.
- Finding 35: fixed with finding 25.
- Finding 36: no change. The health row judges the last completed session, which has no bars, so it stays informational. The expected `FAIL` comes from `mt data minute-volume` on 2026-12-01.
- Finding 37: fixed. The number is removed.
- Finding 38: fixed. The contract with 180 points to D6, which gives the dates.
- Finding 39: pass, no change.
- Finding 40: pass, no change.
- Finding 41: pass, no change.
