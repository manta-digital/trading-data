---
docType: review
layer: project
reviewType: tasks
slice: replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 8a6f7f6b4f33cff37ea0d6fa43caba0725e60aaa
reviewedBlob: e8219a1e19ba34d57d3f613eb1ad4e5cce4ee547
reviewedBlobCurrent: true
injected:
  - key: input
    path: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md"
    chars: 8233
    sha256: b33171a423b2828baf1d1b9e44076af7b41e20bb0cf3b881d1eafa4258f4b350
    whole: true
  - key: against
    path: "project-documents/user/slices/195-slice.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon.md"
    chars: 51685
    sha256: ae1410f0fbc6a944968c9dcf3e1320c025b9d57b83f7b018de730111bc23a387
    whole: true
filesRead:
  - "src/manta_trading/api/credit_report.py"
  - "src/manta_trading/api/eodhd_sync.py"
  - "src/manta_trading/api_server/routes/operations.py"
  - "src/manta_trading/api_server/app.py"
  - "src/manta_trading/config/__init__.py"
  - "deploy/lib/service_env.sh"
  - "config/lists/sp500-snapshot.txt"
  - "config/symbol-lists.yaml"
  - "src/manta_trading/data/lists.py"
  - "src/manta_trading/data/acquisition/alpaca_minutes/plan.py"
  - "README.md"
  - "CHANGELOG.md"
  - ".git/HEAD"
  - ".git/worktrees/trading-data-par/HEAD"
  - ".git/worktrees/trading-data-par/gitdir"
  - ".git/worktrees/trading-data-api/gitdir"
  - "docs/api/openapi.json"
  - "src/manta_trading/cli/commands/data.py"
  - "scripts/cutover_180_alpaca_minutes.py"
  - "test/unit/test_cutover_180.py"
  - "src/manta_trading/constants.py"
  - "project-documents/user/architecture/140-arch.data-quality-operations.md"
  - "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
searches:
  - "list_files * in /home/manta/source/repos/manta"
  - "grep (?i)eodhd in /home/manta/source/repos/manta/trading-data/src"
  - "list_files **/*195* in /home/manta/source/repos/manta/trading-data/project-documents/user"
  - "list_files * in /home/manta/source/repos/manta/trading-data/.git/worktrees"
  - "list_files src/manta_trading/{api/polygon.py,data/polygon_session.py,data/adjustment/split_store.py,data/base/exchange_codes.py,data/universe/polygon_symbols.py,data/acquisition/index_bars/*.py} in /home/manta/source/repos/manta/trading-data"
  - "grep def read_history_weeks|def env_remove_keys|REMOVED_SETTINGS|SERVICE_ENV_REMOVED_KEYS|def redact_token|def make_credit_executor|def read_credits|from_usage in /home/manta/source/repos/manta/trading-data"
  - "grep QuotaBucket|QUOTA_BUCKET_VAR|CallType|eodhd_get|migrate_cold_start|eodhd_sync|eodhd_account|EODHD_USER_ENDPOINT|EODHD_ACCOUNT_TIMEOUT|EODHD_DAILY_QUOTA|EODHD_PER_MINUTE|EODHD_EOD_CALL|EODHD_BULK_EOD|probe_eodhd|redact_token|api_token|MT_EODHD|refresh.sp500|sp500-snapshot|credit_executor|make_credit_\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep QuotaBucket|QUOTA_BUCKET_VAR|CallType|eodhd_get|migrate_cold_start|eodhd_sync|eodhd_account|EODHD_USER_ENDPOINT|EODHD_ACCOUNT_TIMEOUT|EODHD_DAILY_QUOTA|EODHD_PER_MINUTE|EODHD_EOD_CALL|EODHD_BULK_EOD|probe_eodhd|redact_token|api_token|refresh.sp500|sp500-snapshot|credit_executor|read_credits|CreditUs\u2026 in /home/manta/source/repos/manta/trading-data/src"
  - "grep credit|CREDIT|EODHD|eodhd|Credit in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/app.py"
  - "grep credit|Credit|eodhd|EODHD|from_usage|CreditUsage in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/operations.py"
  - "grep credit|Credit|eodhd|EODHD|read_credits|CREDITS in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep eodhd_api_key|eodhd_daily_limit|redact_token|DAILY_BAR_REVISION_DAYS|api_token in /home/manta/source/repos/manta/trading-data/src"
  - "grep api_token|redact_token|DAILY_BAR_REVISION_DAYS in /home/manta/source/repos/manta/trading-data/src/manta_trading/logging.py"
  - "grep DAILY_BAR_REVISION_DAYS|EODHD|eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep eodhd|EODHD|REMOVED_SETTINGS|def reject_removed_settings|_names_in_use in /home/manta/source/repos/manta/trading-data/src/manta_trading/config/__init__.py"
  - "grep env_remove_keys|env_add_keys|hold_timers|release_timers|cutover_common in /home/manta/source/repos/manta/trading-data"
  - "grep REMOVED_SETTINGS|_is_installed|_value_or_empty|def _removed|removed in /home/manta/source/repos/manta/trading-data/scripts/cutover_180_alpaca_minutes.py"
  - "grep REMOVED_SETTINGS|REMOVED in /home/manta/source/repos/manta/trading-data/test/unit/test_cutover_180.py"
  - "grep credit_report|CreditsRecord|from_usage|read_credits|credit_executor|CREDIT_EXECUTOR|fetch_credit_usage|eodhd_account|CREDITS_NO_KEY|credits_unavailable|fetch_credits|api/v1/credits|CreditUsage|credit in /home/manta/source/repos/manta/trading-data/test"
  - "grep refresh_sp500|refresh-sp500|sp500-snapshot|sp500|refresh.sp500 in /home/manta/source/repos/manta/trading-data/test"
  - "grep QuotaBucket|QUOTA_BUCKET|CallType|eodhd_get|quota|max_credits|max-credits|migrate_cold_start|eodhd_retry|eodhd_sync|redact_token|eodhd_account in /home/manta/source/repos/manta/trading-data/test"
  - "grep MT_EODHD_API_KEY|MT_EODHD_DAILY_LIMIT|eodhd_api_key|eodhd_daily_limit in /home/manta/source/repos/manta/trading-data/test"
  - "grep credit|CreditUsage|fetch_credit|quota|QuotaBucket|eodhd_get|CallType|max_credits|EODHD_ in /home/manta/source/repos/manta/trading-data/test"
  - "grep QuotaBucket|QUOTA_BUCKET|CallType|eodhd_get|migrate_cold_start|eodhd_sync|eodhd_account|redact_token|EODHD_(USER_ENDPOINT|ACCOUNT_TIMEOUT|DAILY_QUOTA|PER_MINUTE|EOD_CALL|BULK_EOD)|probe_eodhd|credit_executor|make_credit|from_usage|CreditUsage|fetch_credit_usage|read_credits|refresh_sp500|refresh-sp5\u2026 in /home/manta/source/repos/manta/trading-data/test"
  - "list_files {project-documents/user/architecture/*140*,project-documents/user/reference/daily-price-quality.md,project-documents/user/runbooks/100-production-operations.md,CHANGELOG.md,deploy/manta-trading.env.example,.env_sample,docs/api/*,test/load/test_167*,test/load/test_189*,test/load/test_922*,scripts/pro\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep refresh-sp500|refresh_sp500|sp500-snapshot|MT_EODHD|api_token|eodhd\\.com|credits in /home/manta/source/repos/manta/trading-data/docs"
  - "grep refresh-sp500|sp500-snapshot|MT_EODHD|eodhd|EODHD|credits in /home/manta/source/repos/manta/trading-data/README.md"
  - "grep eodhd\\.com|CallType|QUOTA_BUCKET_VAR|QuotaBucket|acquisition\\.quota|acquisition import quota|reject_removed_settings\\( in /home/manta/source/repos/manta/trading-data"
  - "grep ^def |sp500|snapshot|fundamentals|EODHD|eodhd|httpx in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/lists.py"
  - "grep refresh|sp500|snapshot in /home/manta/source/repos/manta/trading-data/test/load/test_146_part1_nfrs.py"
  - "grep openapi\\.json|docs/api in /home/manta/source/repos/manta/trading-data"
  - "grep credit|openapi\\.json|dump_openapi|regenerat in /home/manta/source/repos/manta/trading-data/test"
  - "grep EODHD|eodhd|MT_TIMESCALE|REMOVED|MT_MINUTE in /home/manta/source/repos/manta/trading-data/deploy/manta-trading.env.example"
  - "grep delisted_at_eodhd|eodhd_type|eodhd_exchange|COMMENT ON in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep COMMENT ON COLUMN|delisted_at_eodhd|eodhd_type|eodhd_exchange in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "list_files src/manta_trading/market/schema/migrations/*.py in /home/manta/source/repos/manta/trading-data"
  - "grep \"id\": \"(0[89]\\d|08\\d)_[a-z_0-9]+\" in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations"
  - "grep \"id\": \"\\d{3}_ in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema/migrations/minute.py"
  - "grep MIGRATION_ID\\s*=|MIGRATION_ID:|\"08[1-4]_|08[1-4]_[a-z] in /home/manta/source/repos/manta/trading-data"
  - "grep \"migrate\"|name=\"status\"|def status|mt-run|env_remove|upgrade_production|def install|def hold_timers|def release_timers in /home/manta/source/repos/manta/trading-data"
  - "list_files {scripts/cutover_common.py,scripts/upgrade_production.py,scripts/cutover_180_alpaca_minutes.py,scripts/check_195*.py,scripts/cutover_195*.py,deploy/mt-run,deploy/bin/mt-run} in /home/manta/source/repos/manta/trading-data"
  - "grep ^[A-Z][A-Z0-9.\\-]*\\s*$ in /home/manta/source/repos/manta/trading-data/config/lists/sp500.txt"
  - "grep refresh|sp500|sp-500|fundamentals in /home/manta/source/repos/manta/trading-data/test/integration/test_cli_lists.py"
  - "list_files test/**/fixtures/**/*eodhd* in /home/manta/source/repos/manta/trading-data"
  - "grep (?i)existing tests?|rule for|mechanical|changed assertion|in place of in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep ^[A-Z_]*EODHD[A-Z_]*\\s*[:=] in /home/manta/source/repos/manta/trading-data/src/manta_trading/constants.py"
  - "grep Settings\\(|from manta_trading\\.config import|from manta_trading import config in /home/manta/source/repos/manta/trading-data/scripts/cutover_common.py"
  - "grep test/load|tests/load|-m load|load in /home/manta/source/repos/manta/trading-data/.github"
  - "grep load in /home/manta/source/repos/manta/trading-data"
  - "list_files {.github/workflows/*.yml,.github/workflows/*.yaml,.gitlab-ci.yml,.circleci/config.yml} in /home/manta/source/repos/manta/trading-data"
  - "grep pytest|test/|run:|-m |unit|integration in /home/manta/source/repos/manta/trading-data/.github/workflows/ci.yml"
  - "grep eodhd_sync|acquisition\\.quota|acquisition import quota|migrate_cold_start|eodhd_account in /home/manta/source/repos/manta/trading-data/src"
  - "grep (?i)eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/quality/restore_metadata.py"
  - "grep from_usage|read_credits|CreditsRecord|make_credit_executor|credit_executor|eodhd_account|EODHD_USER_ENDPOINT|EODHD_ACCOUNT_TIMEOUT in /home/manta/source/repos/manta/trading-data"
  - "grep eodhd_sync|redact_token|eodhd_get|CallType|QuotaBucket|QUOTA_BUCKET_VAR|migrate_cold_start|probe_eodhd in /home/manta/source/repos/manta/trading-data"
  - "grep refresh.sp500|sp500-snapshot|refresh_sp500|sp500_snapshot in /home/manta/source/repos/manta/trading-data"
  - "grep MT_EODHD_API_KEY|MT_EODHD_DAILY_LIMIT|REMOVED_SETTINGS|SERVICE_ENV_REMOVED_KEYS|env_remove_keys in /home/manta/source/repos/manta/trading-data"
  - "grep (?i)eodhd\\.com|api_token in /home/manta/source/repos/manta/trading-data/src"
  - "list_files **/cutover_195*.py in /home/manta/source/repos/manta"
  - "list_files .git/worktrees/*/HEAD in /home/manta/source/repos/manta/trading-data"
  - "list_files .git/refs/heads/** in /home/manta/source/repos/manta/trading-data"
  - "list_files scripts/cutover_195*.py in /home/manta/source/repos/manta/trading-data"
  - "grep QuotaBucket|QUOTA_BUCKET_VAR|CallType|eodhd_get|migrate_cold_start|redact_token|eodhd_sync|probe_eodhd in /home/manta/source/repos/manta/trading-data"
  - "grep EODHD_DAILY_QUOTA|EODHD_PER_MINUTE_BURST|EODHD_EOD_CALL_COST|EODHD_BULK_EOD_BASE_COST|EODHD_ACCOUNT_TIMEOUT_SECONDS|EODHD_USER_ENDPOINT|DAILY_BAR_REVISION_DAYS in /home/manta/source/repos/manta/trading-data"
  - "grep MT_EODHD_API_KEY|MT_EODHD_DAILY_LIMIT|eodhd_api_key|eodhd_daily_limit|daily_limit in /home/manta/source/repos/manta/trading-data"
  - "grep read_history_weeks|REMOVED_SETTINGS|SERVICE_ENV_REMOVED_KEYS|env_remove_keys|env_add_keys in /home/manta/source/repos/manta/trading-data"
  - "grep QuotaBucket|QUOTA_BUCKET_VAR|CallType|eodhd_get|migrate_cold_start|redact_token|eodhd_sync|probe_eodhd in /home/manta/source/repos/manta/trading-data/src"
  - "grep eodhd_api_key|eodhd_daily_limit|make_credit_executor|credit_executor|run_in_executor|ThreadPoolExecutor in /home/manta/source/repos/manta/trading-data/src"
  - "grep refresh|sp500|snapshot in /home/manta/source/repos/manta/trading-data/test/load/test_146_part1_nfrs.py"
  - "grep cold|migrate_cold|eodhd|EODHD in /home/manta/source/repos/manta/trading-data/test/integration/test_migrations_046_047.py"
  - "grep ^[^#\\s] in /home/manta/source/repos/manta/trading-data/config/lists/sp500.txt"
  - "grep credit|Credit in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli"
  - "grep credit|Credit|from_usage|CreditUsage in /home/manta/source/repos/manta/trading-data/test"
  - "grep migrate_app|def .*status|\"status\"|health_rows|print.*health in /home/manta/source/repos/manta/trading-data/src/manta_trading/cli/commands"
  - "grep credit|Credit in /home/manta/source/repos/manta/trading-data/test/unit/api_server"
  - "grep credit|Credit|migrate_status|migrate status in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_data_health.py"
  - "grep REMOVED_SETTINGS|env_remove|_value_or_empty|def _remove|def remove|timer|crontab|read_history_weeks|--undo|def main|argparse|dry.run in /home/manta/source/repos/manta/trading-data/scripts/cutover_180_alpaca_minutes.py"
  - "grep load|test_167|test/load|tests/load in /home/manta/source/repos/manta/trading-data/.github"
  - "list_files project-documents/user/{reference/daily-price-quality.md,runbooks/100-production-operations.md,architecture/140-arch.data-quality-operations.md} in /home/manta/source/repos/manta/trading-data"
  - "list_files test/load/test_167_data_status_nfr.py in /home/manta/source/repos/manta/trading-data"
  - "grep CreditUsage|fetch_credit_usage|read_credits|credit_executor|eodhd_account|CREDITS_NO_KEY|credits_unavailable|from_usage in /home/manta/source/repos/manta/trading-data/test"
  - "list_files .github/**/* in /home/manta/source/repos/manta/trading-data"
  - "grep pytest|test/|load|ruff|mypy|run: in /home/manta/source/repos/manta/trading-data/.github/workflows/ci.yml"
  - "grep refresh-sp500|sp500-snapshot|max-credits|EODHD|eodhd|api_token|credits in /home/manta/source/repos/manta/trading-data/README.md"
  - "grep refresh-sp500|sp500-snapshot|EODHD|eodhd|api_token in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/140-arch.data-quality-operations.md"
  - "grep eodhd|CreditUsage|credit|from_usage in /home/manta/source/repos/manta/trading-data/src/manta_trading/api_server/models/operations.py"
  - "grep Task 1\\b|baseline|Compare with Task in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "list_files project-documents/user/tasks/195-tasks* in /home/manta/source/repos/manta/trading-data"
  - "grep (?i)baseline|before any change|pre-slice|count of|nothing new fails in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep Task 1\\b|### Task 1:|## Task 1|Task 1: in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "list_files test/fixtures/**/* in /home/manta/source/repos/manta/trading-data"
  - "grep eodhd\\.com/api/eod/|/eod/.*INDX|api/eod in /home/manta/source/repos/manta/trading-data/test"
  - "list_files test/fixtures/**/*eodhd* in /home/manta/source/repos/manta/trading-data"
  - "grep 89%|Treasury.*holiday|nine mornings|second daily state|second process|behind|DXY|refuses the corporate|NXTC|CIK changes|killed half|price repair|no gap row|three sessions|another currency|one ex-date|filed under the old|since 2016|reused in the same run|00:35|six passes|ten passes|two days old|third\u2026 in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep (?i)existing tests|mechanical|conventions in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-1.md"
  - "grep COMMENT ON COLUMN|eodhd_type|delisted_at_eodhd in /home/manta/source/repos/manta/trading-data/src/manta_trading/market/schema"
  - "grep service_env_update|service_env_missing|reject_removed_settings\\(|reject_renamed_settings\\( in /home/manta/source/repos/manta/trading-data"
  - "grep redact|eodhd_sync|EODHD_BULK_EOD_BASE_COST|test_data_ca|outcomes\\.py|QuotaBucket in /home/manta/source/repos/manta/trading-data/project-documents/user/tasks"
  - "grep _env_file|load_dotenv|\\.env\\b|ENV_FILE|dotenv in /home/manta/source/repos/manta/trading-data/test"
turns: 135
promptTokens: 8444659
cachedTokens: 7975419
cacheWriteTokens: 469130
completionTokens: 323589
durationSeconds: 1300.3
costUsd: 1.370743
runId: run-20261231-p5-1518ed2a
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: commit-markers
    summary: "Commit markers sit after every task"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:47"
  - id: F002
    severity: concern
    category: sequencing
    summary: "Phase 7's release order collides with the startup refusal"
    location: "src/manta_trading/config/__init__.py:149"
  - id: F003
    severity: concern
    category: scope
    summary: "Phase 7 claims a report line that no task builds"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:113"
  - id: F004
    severity: concern
    category: scope
    summary: "The column comment needs a migration that nothing lists"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:61"
  - id: F005
    severity: concern
    category: nfr-gating
    summary: "The load tests have no CI gate"
    location: ".github/workflows/ci.yml:21"
  - id: F006
    severity: concern
    category: coverage
    summary: "Task 49's `rg` criterion misses names the design's rule covers"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:64"
  - id: F007
    severity: concern
    category: coverage
    summary: "The README and the `lists.py` docstring still document the removed command"
    location: "README.md:453"
  - id: F008
    severity: concern
    category: ambiguity
    summary: "Step 1's preconditions have no defined check"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:83"
  - id: F009
    severity: concern
    category: sequencing
    summary: "A rerun on another UTC day cannot find the first folder"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:84"
  - id: F010
    severity: concern
    category: error-handling
    summary: "A partial file can survive a kill"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:84"
  - id: F011
    severity: concern
    category: ambiguity
    summary: "The \"every stored index\" set includes stage 2's `.CALC` rows"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:84"
  - id: F012
    severity: concern
    category: wrong-claim
    summary: "Task 48 names refresh-sp500 cases that test_146_part1_nfrs.py does not contain"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:52"
  - id: F013
    severity: concern
    category: sequencing
    summary: "Task 49 deletes `eodhd_sync.py` while `symbol_list_update.py` still imports from it"
    location: "src/manta_trading/data/universe/symbol_list_update.py:26"
  - id: F014
    severity: concern
    category: incomplete-removal
    summary: "Task 50 leaves the two `Settings` fields in place and gives no reason strings"
    location: "src/manta_trading/config/__init__.py:158"
  - id: F015
    severity: concern
    category: side-effect
    summary: "Task 50 stops the stage 180 cutover from rerunning until stage 5"
    location: "scripts/cutover_180_alpaca_minutes.py:243"
  - id: F016
    severity: concern
    category: underspecified
    summary: "Task 51 cannot make its EODHD request as written, and its tests have no saved answers"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:82"
  - id: F017
    severity: concern
    category: underspecified
    summary: "Task 51 leaves checks, folder rules and commands for the agent to invent"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:83"
  - id: F018
    severity: concern
    category: wrong-claim
    summary: "Task 51 step 5 prints health rows with the wrong command"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:87"
  - id: F019
    severity: concern
    category: underspecified
    summary: "Task 52's success criterion is circular: the list it promises is not in the file"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:106"
  - id: F020
    severity: concern
    category: coverage-gap
    summary: "Task 52 misses stale stage 5 text that no rule covers"
    location: "README.md:454"
  - id: F021
    severity: note
    category: ambiguity
    summary: "Task 50 points to a rule instead of naming the files"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:71"
  - id: F022
    severity: note
    category: existing-code
    summary: "The 180 cutover reads `REMOVED_SETTINGS`"
    location: "scripts/cutover_180_alpaca_minutes.py:243"
  - id: F023
    severity: note
    category: existing-code
    summary: "Task 47 omits the regeneration of `openapi.json`"
    location: "test/unit/api_server/test_openapi_artifact.py:63"
  - id: F024
    severity: note
    category: existing-code
    summary: "Task 48's `test_146_part1_nfrs.py` claim is wrong"
    location: "test/load/test_146_part1_nfrs.py:79"
  - id: F025
    severity: note
    category: ambiguity
    summary: "Step 5 names the wrong command and the wrong timer"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:87"
  - id: F026
    severity: note
    category: ambiguity
    summary: "Task 52 has a self-referential criterion and two unpinned references"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:107"
  - id: F027
    severity: note
    category: scope
    summary: "Task 49 is the widest task"
    location: "src/manta_trading/data/acquisition/daemon/runner.py:72"
  - id: F028
    severity: note
    category: verification-scope
    summary: "Several claims could not be checked from this checkout"
    location: "unverified"
  - id: F029
    severity: pass
    category: coverage
    summary: "Deletions and existing tests are assigned"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:47"
  - id: F030
    severity: pass
    category: sequencing
    summary: "Sequencing holds"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:36"
  - id: F031
    severity: pass
    category: existing-code
    summary: "Named code and tooling exist"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:83"
  - id: F032
    severity: note
    category: proportionality
    summary: "Task 51 is large enough to split"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:80"
  - id: F033
    severity: note
    category: scope
    summary: "CHANGELOG.md is not in the design's list of documents to update"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:100"
  - id: F034
    severity: note
    category: wrong-claim
    summary: "The Context Summary says the design matches the cutover detail, but the design does not say it"
    location: "project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:30"
  - id: F035
    severity: note
    category: dead-code
    summary: "Task 47 leaves dead helpers in `credit_report.py` once `read_credits` makes no call"
    location: "src/manta_trading/api/credit_report.py:52"
  - id: F036
    severity: note
    category: wrong-claim
    summary: "Task 47 says \"its constants\" but the constants live elsewhere, and the design names the wrong importers"
    location: "src/manta_trading/constants.py:249"
  - id: F037
    severity: note
    category: sequencing
    summary: "Between Task 50 and the stage 5 cutover, a worktree linked to the checkout's `.env` cannot load Settings"
    location: "src/manta_trading/config/__init__.py:149"
---

# Review: tasks — slice 195

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 22 findings | $0.6938 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 20 findings | $0.6738 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 25 → 20 findings | $0.0032 |

## Findings

### [CONCERN] Commit markers sit after every task

Six `**Commit**:` markers follow six tasks (lines 47, 54, 67, 78, 95, 109). That is the per-task cadence the review rules reject. Merge Tasks 47 and 48 into one commit, and Tasks 49 and 50 into one commit. Keep 49 before 50, since the settings Task 50 removes are read by code Task 49 deletes. Tasks 51 and 52 keep their own commits.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Each of the six tasks carries its own Commit marker" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:47)

The markers sit at lines 47, 54, 67, 78, 95 and 109. They are meant for working, tested points, not after every task. Tasks 47 and 48 are two independent removals, and Tasks 49 and 50 are the last EODHD code and its settings. Merging each pair leaves four markers, each at a point where the tree passes its tests.

### [CONCERN] Phase 7's release order collides with the startup refusal

The Settings loader calls `reject_removed_settings` (config/__init__.py:149). Once Task 50 adds `MT_EODHD_API_KEY` and `MT_EODHD_DAILY_LIMIT` to `REMOVED_SETTINGS`, any process that loads Settings refuses to start while either key is set in its environment or env file. The keys leave the checkout `.env` only in Task 51 Step 4 (line 86), and the production env file only when the release is installed. Line 113 says "Release, `scripts/cutover_195_remove.py`". If "release" installs the build, the services stop until Step 4 runs. The file should state that Step 4 is the only installer of this release, or fix one order.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Phase 7 lists the release before the cutover, but only cutover step 4 installs it" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:113)

Once Task 50's code is installed, `Settings` refuses to load while a removed setting is set (`src/manta_trading/config/__init__.py:149`). The production env loses the keys in the installer (`deploy/install-production.sh:188`), which step 4 runs. Read as "release, then cutover," the order would stop `mt` before the cleanup runs. Say the install happens in step 4 only.

### [CONCERN] Phase 7 claims a report line that no task builds

Line 113 says the report will say EODHD's subscription has no use once a pass has run without the key. No task or success criterion adds that text. The design says only that the subscription can be cancelled once a pass has run without the key (slice line 540). Cancellation also has no owner. Delete the claim, or add the task and its check.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Phase 7 promises a report line that no task or design row produces" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:113)

"The report says so" points at no output. The design's four new health rows are `stock bars`, `indexes`, `corporate actions` and `spin-offs` (design lines 625-628). None reports on EODHD's subscription. Remove the claim, or add the row to the design.

### [CONCERN] The column comment needs a migration that nothing lists

"Where the schema describes them" names no file. The project puts column comments in migrations (`src/manta_trading/market/schema/migrations/kalshi.py:232`). A new `COMMENT ON COLUMN` would be a new idempotent migration with pinned counts, under the file-1 convention (file 1, line 58). The slice's stage-5 storage section lists no migration (slice lines 551–559). Either name a Python comment location, or add the migration to the design. The projectState's "minute track ends at 084" (line 12) is unconfirmed: `minute.py:3147` on `main` ends at 080.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 49's "comment where the schema describes them" has no defined target" (project-documents/user/tasks/195-tasks.replace-eodhd-stocks-from-polygon-indexes-from-cboe-and-polygon-5.md:61)

The three columns are declared in `src/manta_trading/market/schema/migrations/minute.py:1459-1461`. The project also documents columns with `COMMENT ON COLUMN` inside migrations (`kalshi.py:232`). The task does not say which: a Python comment at the declaration, or a new migration. A migration is a schema change the design does not list (Database / Storage Schema, design lines 553-559, has no stage 5 entry), and it would move the migration-count pins that slice 128 bumped (`128-tasks…md:389`). Pick one and say so.

### [CONCERN] The load tests have no CI gate

CI runs only `pytest test/unit -m "not database"`. The NFR restated in the design, `test/load/test_167_data_status_nfr.py` under 3.9 s (slice lines 596–597), is run once by hand in Task 52 (line 103). Add a CI step to Task 52, or state that the gate is manual and existed before this slice.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The load tests Task 52 runs are gated nowhere" (.github/workflows/ci.yml:21)

CI runs `pytest test/unit -m "not database"` and nothing else. The design restates an NFR (test_167 under 3.9 s, design lines 596-597), and Task 52 runs test_167, 189 and 922 once. Either add a CI step for the load tests, or state in Task 52 why one run is the gate.

### [CONCERN] Task 49's `rg` criterion misses names the design's rule covers

The design requires each stage to end with `rg` for its deleted names over `src`, `test`, `scripts` and `deploy` (slice lines 137–139). Line 64 omits `eodhd_sync`, `eodhd_account`, `probe_eodhd`, `redact_token`, the `EODHD_*` constants (constants.py:1024 still names one in a docstring), `refresh-sp500`, the two `MT_EODHD_*` settings, and `eodhd_api_key`/`eodhd_daily_limit`. Tasks 47, 48 and 50 have no `rg` at all. On `main`, `cli/commands/data.py:373` still reads `settings.eodhd_api_key`, so Task 50 needs a check before it removes the field.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The README and the `lists.py` docstring still document the removed command

README lines 453–454 document `mt data lists refresh-sp500`. The docstring at `src/manta_trading/data/lists.py:13–15` names the deleted `sp500-snapshot.txt`. Task 48 (lines 51–52) does not name either one, and Task 52 (line 100) covers the README only for EODHD-as-source text. Add both to Task 48.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Step 1's preconditions have no defined check

"The cutover of stage 4 is done" and "its cron line is gone" name no marker, table or command. The design removes the cron line (slice line 489) but leaves no record that stage 4 finished. The step needs a concrete check, such as a `crontab` query plus a named stage-4 state. Stage 4's script does not exist yet.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A rerun on another UTC day cannot find the first folder

Step 2 saves to `eodhd-indexes-final-{date}/` and says a rerun "goes on in the first folder" (line 84). The task does not say how that folder is found. If the cutover is killed after Step 4 and rerun on a later UTC day, Step 2 creates a new folder, needs the key, and stops. The rerun must find the existing folder by pattern or record its path. Slice lines 525–527 make the rerun guarantee.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A partial file can survive a kill

"Skips the files that open" (line 84) lets a file cut short by a kill stay, because a truncated CSV still opens. Step 3 then stops on that file on every rerun, since it ends before our last bar. Writes should go to a temporary name and be renamed when complete. The kill tests (line 91) kill only between steps, so no test covers a kill during a write.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The "every stored index" set includes stage 2's `.CALC` rows

Stage 2 stores twelve breadth rows as type INDEX with exchange `CALC` (slice lines 375 and 431). EODHD has no such symbols; its own series keep their `.INDX` codes (slice line 374). Steps 2 and 3 as written would request the `.CALC` rows from EODHD, and the rows would land in the "no longer known" list. Limit the copy to the rows EODHD sourced.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 48 names refresh-sp500 cases that test_146_part1_nfrs.py does not contain

Line 52 says the `refresh-sp500` cases of `test_146_part1_nfrs.py` go. That file never calls the refresh. Its only mentions of the snapshot are a fixture that writes a file named `sp500-snapshot.txt` (`test/load/test_146_part1_nfrs.py:79-90`). The file's real stage 5 change is the QuotaBucket removal, which design row 618 lists and Task 49 covers. Strike the claim, or name the real change.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 49 deletes `eodhd_sync.py` while `symbol_list_update.py` still imports from it

Line 26 imports `redact_token` from `api/eodhd_sync.py`, and lines 144 and 174 call it. The design says only `credit_report.py` and `eodhd_account.py` import `eodhd_sync` after stage 4 (design line 153). No task in files 1 to 4 moves this import: file 4 line 137 defers only `eodhd_get`, `QuotaBucket` and the key to stage 5. Task 49 deletes the module (line 59) with no check that nothing imports it. Add `rg "eodhd_sync" src test scripts deploy` to Task 49's success criteria.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 50 leaves the two `Settings` fields in place and gives no reason strings

`eodhd_api_key` (line 158) and `eodhd_daily_limit` (line 300) stay on `Settings`. Task 50 says "by the design's rule", and that rule covers `REMOVED_SETTINGS` and `SERVICE_ENV_REMOVED_KEYS` only. The design's What Is Deleted row (line 160) removes the settings themselves. `REMOVED_SETTINGS` also needs a reason string per name (`config/__init__.py:46-50`), and the design gives none. Name both fields for deletion, write the two reasons, and add `rg "eodhd_api_key|eodhd_daily_limit" src` to the success criteria. Readers that stages 1 to 4 must remove include `cli/commands/data.py:373`, `daemon/daily.py:327` and `cli/commands/symbol_list.py:49`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 50 stops the stage 180 cutover from rerunning until stage 5

`step_check` calls `reject_removed_settings(CHECKOUT_ENV)` (line 243). `_is_installed` requires that no `REMOVED_SETTINGS` name has a value in the production env (lines 264-265). Once the two EODHD names join `REMOVED_SETTINGS`, a rerun of that cutover fails at check while the checkout `.env` still holds the key. That lasts until stage 5 step 4. Its test (`test/unit/test_cutover_180.py:145`) clears the names, so it does not catch this. Task 50 should name the effect, so nobody reruns the 180 cutover before stage 5 step 4.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 51 cannot make its EODHD request as written, and its tests have no saved answers

Step 2 asks for "one call for each stored index", and line 90 says "EODHD served from memory". The design's Interfaces Required table has no EODHD row (lines 63-71). Task 49 deletes the only client in the same release (lines 59-60). No EODHD fixture exists under `test/fixtures`, and the design requires saved real answers of each source (line 594). File 1's Task 2 saves Polygon answers only. The endpoint exists only in code being deleted: `src/manta_trading/data/universe/reused_tickers.py:234` (`/eod/{ticker}?api_token=…`), with the base at line 39. The ticker helper lives in `data/eodhd_ticker.py`, which stage 4 deletes (design line 151). Add: the endpoint and file format; a step that captures real EODHD index answers as fixtures before Task 49 deletes the client; and where the request's redaction lives, since Task 49 removes `redact_token`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 51 leaves checks, folder rules and commands for the agent to invent

- Step 1's "the cutover of stage 4 is done" and "its cron line is gone" name no marker. The design offers candidates: `__bulk_ca__` moved to `polygon` and the dropped default (design lines 557-559), and the cron line (lines 478 and 489). The task picks none.
- Step 3's "our own last bar from EODHD": bars carry no provider (design lines 207-209). The task must say which date separates EODHD's bars and where that date is recorded.
- "Every stored index" includes the `.CALC` breadth rows, which have type INDEX (design lines 375 and 431) and which EODHD never knew. They would land in the "no longer knows" list. Say EODHD-coded rows only.
- Step 2's folder is named by `{date}` (line 84). A rerun on a later day needs a rule for finding the first folder.
- Step 4 names `env_remove_keys`, a bash function (`deploy/lib/env_add_keys.sh:121`). The script is Python, so say how it calls it. `scripts/cutover_180_alpaca_minutes.py` already has hold, release and install helpers (lines 179, 254, 273). Say whether to reuse them.
- Step 5 names no unit to restart.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 51 step 5 prints health rows with the wrong command

`mt data migrate status` shows applied and pending migrations (`src/manta_trading/cli/commands/data.py:293-299`). The health rows come from `mt data health` (design lines 625-628). Replace the command.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 52's success criterion is circular: the list it promises is not in the file

"Those that do are listed here with the command that shows them" names no criteria. The design lists them at lines 580-599. The stage 5 ones are: `rg` finds nothing (line 589), `mt` starts in the checkout and in a clean folder (line 589), and the services run without the key (line 590). Name each with its command in this task.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 52 misses stale stage 5 text that no rule covers

Line 454 documents `mt data lists refresh-sp500`, which Task 48 removes. Lines 329-331 and 358 describe the overview's "EODHD credits" line, which Task 47 removes. `140-arch.data-quality-operations.md:694-696` shows a `priority2` list that uses the snapshot file, but `config/symbol-lists.yaml` has only `smoke` and `sp500` (lines 10-27). Task 52's rule is keyed to the word EODHD, so none of these is covered. Name them in Task 52.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 50 points to a rule instead of naming the files

"By the design's rule" leaves the two lists unnamed. Name `REMOVED_SETTINGS` (src/manta_trading/config/__init__.py:46), `SERVICE_ENV_REMOVED_KEYS` (deploy/lib/service_env.sh:30–32), `.env_sample:30,48` and `README.md:117,128`.

Reviewer: haiku-xhigh, run 1

### [NOTE] The 180 cutover reads `REMOVED_SETTINGS`

Line 243 runs `reject_removed_settings` on the checkout env, and `_is_installed` (lines 264–265) treats any listed key in production as "not installed". After Task 50, a rerun of the 180 cutover refuses while the checkout `.env` holds the key. The script is historical, and `test/unit/test_cutover_180.py:145` only clears names, so it still passes.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 47 omits the regeneration of `openapi.json`

Line 41 says to update `openapi.json` but not how. The artifact test fails unless the file matches `scripts/dump_openapi.py` output, so name that command. Task 47 also omits the `app.py:48` import, the shutdown of the credit executor at `app.py:169–176`, the `CREDIT_EXECUTOR_THREADS` constant (`routes/operations.py:44`), and the comment at `app.py:113–116` that names `eodhd_api_key`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 48's `test_146_part1_nfrs.py` claim is wrong

Line 52 says this file has refresh-sp500 cases. It does not. Its only S&P snapshot reference is a temporary fixture file (lines 79–90). Remove it from Task 48's list.

Reviewer: haiku-xhigh, run 1

### [NOTE] Step 5 names the wrong command and the wrong timer

`mt data migrate status` lists migrations, which is what `scripts/upgrade_production.py:127` uses it for. Health rows come from `mt data health` (`src/manta_trading/cli/commands/health.py`). Step 4's "hold the timer" (line 86) should name the daily timer, as the other cutovers do with `hold_timers` (`scripts/upgrade_production.py:83`).

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 52 has a self-referential criterion and two unpinned references

Line 107 requires all five task files to be checked off, including this file's Task 52, which can only be checked just before the commit. Line 106 says the production criteria are "listed here" without a place. Line 102 says "Compare with Task 1", which depends on file 1's recorded baseline. Line 100 says "the runbook" without the path, `project-documents/user/runbooks/100-production-operations.md`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 49 is the widest task

Task 49 touches roughly two dozen source and test files in one commit: four callers, four deleted modules, six constants, comment texts, and a dozen or more tests. It is coherent, but splitting it into "callers stop using the bucket" and "delete the modules" would give two checkable steps.

Reviewer: haiku-xhigh, run 1

### [NOTE] Several claims could not be checked from this checkout

The projectState claims (lines 8–12), that stages 1–4 are done and that no nightly step still calls EODHD, depend on the slice branch, which I could not read. Test Cases lines (slice 669–717) belong to stages 1–4 in files 1–4, except the kill test. Main's importers of `api/eodhd_sync.py`, `acquisition/quota.py` and `api/eodhd_account.py` match the design's stage-5 lists, which supports Task 49's order.

Reviewer: haiku-xhigh, run 1

### [PASS] Deletions and existing tests are assigned

Each stage-5 deletion in the design appears in a task: `quota.py`, `eodhd_sync.py`, `eodhd_account.py`, `migrate_cold_start.py`, `probe_eodhd_adjustment.py`, the six constants (constants.py:249, 271, 991, 994, 1003, 1006), `refresh-sp500` (cli/commands/data.py:1785), and the two settings (config/__init__.py:158, 300). Tests the list does not name are covered by the rules at lines 45, 62 and 76, and by file 1, line 60. That includes `test_app.py:337–409` and `integration/data/test_tick_overview.py:94`, whose changed assertions follow from D10.

Reviewer: haiku-xhigh, run 1

### [PASS] Sequencing holds

Task 47 removes the importers of `eodhd_sync` and `eodhd_account` before Task 49 deletes them. Task 49 removes the key's readers before Task 50 removes the fields. Task 50 precedes Task 51, which writes the key-free state. There are no cycles.

Reviewer: haiku-xhigh, run 1

### [PASS] Named code and tooling exist

These exist as described: `read_history_weeks` (`data/acquisition/alpaca_minutes/plan.py:106`), `env_remove_keys` (`deploy/lib/env_add_keys.sh:121`), `REMOVED_SETTINGS` and `SERVICE_ENV_REMOVED_KEYS` (held equal by `test/unit/deploy/test_install_production.py:166–171`), `hold_timers`/`release_timers` (`scripts/upgrade_production.py:83,108`), `install` (`scripts/cutover_common.py:170`), `140-arch.data-quality-operations.md`, `config/lists/sp500.txt` (503 lines), and `DAILY_BAR_REVISION_DAYS` (constants.py:1027). Task 48's `refresh_sp500` and Task 47's `from_usage`, `make_credit_executor` and `app.state.credit_executor` also match what the task says.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 51 is large enough to split

Five steps, a dry run and three kill-matrix bullets make one script that will likely pass the 300-line guideline. A natural split is steps 1 to 3 (copy and check, no key removed) and steps 4 to 5 (switch), each with its own tests and working point.

Reviewer: haiku-xhigh, run 2

### [NOTE] CHANGELOG.md is not in the design's list of documents to update

Design lines 598-599 list the runbook, the reference, `.env_sample` and README. Keep CHANGELOG only if project convention requires it.

Reviewer: haiku-xhigh, run 2

### [NOTE] The Context Summary says the design matches the cutover detail, but the design does not say it

The design says the script saves the indexes "by a request of its own" (lines 742-744). It does not say the key is read from the checkout's `.env`. Add that to the design, or drop "the design is updated to match".

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 47 leaves dead helpers in `credit_report.py` once `read_credits` makes no call

`CreditReport` (line 52), `credits_unavailable` (line 47), `_redacted_stack` (line 129) and `CREDITS_NO_KEY` (line 43) have no caller after the route change. Task 47 says only that `read_credits` returns the new text. Say to remove them, and check the re-exports in `cli/overview_types.py`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 47 says "its constants" but the constants live elsewhere, and the design names the wrong importers

`EODHD_USER_ENDPOINT` (line 249) and `EODHD_ACCOUNT_TIMEOUT_SECONDS` (line 271) are defined in `constants.py`, not in `eodhd_account.py`. Design line 158 names `api_server/app.py` and `routes/operations.py` as users of the EODHD quota constants. On `main`, only `quota.py` and `test_quota.py` import those, and the two route files mention `EODHD_ACCOUNT_TIMEOUT_SECONDS` only in comments.

Reviewer: haiku-xhigh, run 2

### [NOTE] Between Task 50 and the stage 5 cutover, a worktree linked to the checkout's `.env` cannot load Settings

Design lines 169-170 say worktrees link to the checkout's `.env`. After Task 50, `Settings()` raises while that file still holds the key. Whether the test suite builds `Settings()` from that file is unverified. Check before Task 50's commit.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 21836 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 135
- Tokens — prompt / cached / cache write / completion / reasoning: 8444659 / 7975419 / 469130 / 323589 / not computed
- Duration: 1300.3 s
- Cost: $1.37
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
