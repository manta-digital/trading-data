---
docType: review
layer: project
reviewType: tasks
slice: weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm
conventionsSource: none
projectRules: [general.md]
project: trading-data
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: a985563051cf8c1d8860938485125a0acedc0910
reviewedBlob: 0b3de8369cb6bcf17c90e3f2218789ae7d529ace
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 63
injected:
  - key: input
    path: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md"
    chars: 30987
    sha256: ea3e82044f3dfa6eef3e34ef542cfd8555dfa29302aaaf2a76218e8e268664ee
    whole: true
  - key: against
    path: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md"
    chars: 15039
    sha256: 36a7299389eb561afc2ee352ea0677a9e0b99c7ec0835d44ceb3862c1dc19c68
    whole: true
filesRead:
  - "scripts/backup_prod.sh"
  - "scripts/cron_weekly_backup.sh"
  - "scripts/offsite_sync.sh"
  - "scripts/check_backup_health.sh"
  - "scripts/backup_health_cron.sh"
  - "deploy/cron.d/manta-trading-backup.cluster"
  - "deploy/lib/render_cron.sh"
  - "deploy/setup-backup.sh"
  - "deploy/lib/pg_settings.sh"
  - "deploy/lib/env_add_keys.sh"
  - "deploy/lib/env_value.sh"
  - "deploy/lib/backup_clusters.sh"
  - "deploy/backup-clusters.conf"
  - "test/unit/test_backup_health.py"
  - "test/unit/test_backup_cron_glue.py"
  - "deploy/cron.d/manta-trading-backup"
  - "scripts/drill_228_rebuild.py"
  - "scripts/drill_228_host.py"
searches:
  - "list_files {scripts,deploy,test,src}/**/*{backup,cutover,drill,offsite,wal,growth,health,env_,pg_,render_cron,setup-backup,claude_backup,constants,backup_clusters}* in /home/manta/source/repos/manta/trading-data"
  - "grep cutover_227_helpers|cutover_common|from cutover_227|import cutover_227 in /home/manta/source/repos/manta/trading-data"
  - "grep backup_prod\\.sh|cron_weekly_backup|offsite_sync\\.sh|backup_metadata\\.sh|check_backup_health|backup_health_cron|check_archive_health in /home/manta/source/repos/manta/trading-data"
  - "grep cutover_227_helpers|cutover_common|cutover_227_host|cutover_227_tick_backup in /home/manta/source/repos/manta/trading-data"
  - "grep backup_prod\\.sh|cron_weekly_backup\\.sh|offsite_sync\\.sh|backup_metadata\\.sh|check_backup_health\\.sh|backup_health_cron\\.sh|check_archive_health\\.sh|cron_nightly_metadata in /home/manta/source/repos/manta/trading-data"
  - "grep wal_disk_low|FLOOR|floor|pgdata|PGDATA|df |--db-url|psql in /home/manta/source/repos/manta/trading-data/scripts/check_archive_health.sh"
  - "grep sync_wal_offsite|prune_wal_archive|reconcile_guards|offsite_wal_orphans|wal_segment_name|check_archive_health|cutover_227_helpers|cutover_227_tick_backup|ARCHIVE-BROKEN|RECONCILE-ARMED|BACKUP_ARCHIVE_FLAG|wal-offsite in /home/manta/source/repos/manta/trading-data"
  - "grep --db-url|already exists|trading_migrate|MT_TICK_MAINTENANCE_URL in /home/manta/source/repos/manta/trading-data/test"
  - "grep MT_TICK_MAINTENANCE_URL|trading_migrate in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks"
  - "grep sync_wal_offsite|prune_wal_archive|reconcile_guards|offsite_wal_orphans|wal_segment_name|check_archive_health|cutover_227_helpers|cutover_227_tick_backup|ARCHIVE-BROKEN|RECONCILE-ARMED|BACKUP_ARCHIVE_FLAG|wal-offsite|archive in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_data_health.py"
  - "grep backup_health_cron|check_backup_health|def test_|^class |^def _run|^import|^from|cron_nightly|weekly in /home/manta/source/repos/manta/trading-data/test/unit/test_backup_cron_glue.py"
  - "grep FLAGS|ARCHIVE|archive|BACKUP-STALE|growth in /home/manta/source/repos/manta/trading-data/test/unit/fixtures/backup_flags"
  - "grep cron_main_pre227 in /home/manta/source/repos/manta/trading-data/test"
  - "grep def step_hold|_take_locks|_locks_still_held|TICK_LOCK_KEYS|def job_order|tick_request|wal_dir|needed_segment|restore_command|wal_segment_name|WAL_WAIT|def step_switch|restore point|pg_switch_wal|def step_compare|fingerprint|md5|START TIME|backup_label|base_started_at in /home/manta/source/repos/manta/trading-data/scripts"
  - "list_files test/**/test_drill_*.py in /home/manta/source/repos/manta/trading-data"
  - "grep ARCHIVE|archive|BACKUP-STALE|BACKUP_STALE|FLAGS|flag in /home/manta/source/repos/manta/trading-data/scripts/claude_backup_alert.sh"
  - "grep BACKUP_ARCHIVE_FLAG|BACKUP_STALE_FLAG|archive_flag|growth|RootObservation|def read_root|FLAG_CLASS|archive in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep archive_command|\\(disabled\\)|disabled in /home/manta/source/repos/manta/trading-data/test/unit"
  - "grep trading_migrate in /home/manta/source/repos/manta/trading-data/deploy"
  - "grep ^class |^def test_|^# ---|backup_support|glue\\.run|_GLUE|import glue|from .* import glue in /home/manta/source/repos/manta/trading-data/test/unit/test_backup_health.py"
  - "grep already|exists|exit.*1|def test_|^class |backup_prod in /home/manta/source/repos/manta/trading-data/test/unit/test_backup_scripts.py"
  - "grep def write_stub|class |def run|^import|^from in /home/manta/source/repos/manta/trading-data/test/backup_support/glue.py"
  - "grep pg_settings in /home/manta/source/repos/manta/trading-data/test"
  - "grep step_switch|from drill_228_steps|import drill_228_steps|WAL_WAIT|step_hold|TICK_LOCK_KEYS in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep SHOW archive_command|archive_command|PENDING RESTART|setup-backup.sh --check|--check in /home/manta/source/repos/manta/trading-data/scripts/cutover_227_host.py"
  - "grep ^(class |def |)(Step|StepFailed|StepStatus|MAIN|TICK)\\b|^(MAIN|TICK)\\s*=|class Step|StepStatus\\s*=|^from|^import in /home/manta/source/repos/manta/trading-data/scripts/cutover_common.py"
  - "grep ^(class |)(Step|StepFailed|StepStatus)\\b|^(MAIN|TICK|CRON_FILE)\\s*[:=]|^def block_commands|^from|^import in /home/manta/source/repos/manta/trading-data/scripts/cutover_227_helpers.py"
  - "grep type = (s3|b2)|rclone config|rclone remote|b2:\\$BUCKET|upload-concurrency|chunk-size in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks"
  - "grep backup_flags|archive_broken_2026|archive_wedged_2026|backup_stale_2026 in /home/manta/source/repos/manta/trading-data/test"
  - "grep add_retention_policy|drop_chunks|backfill in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick"
  - "grep MT_TIMESCALE_TEST_URL in /home/manta/source/repos/manta/trading-data/test"
  - "list_files project-documents/user/runbooks/{200-backup-and-restore,210-host-bootstrap,100-production-operations,__readme}.md in /home/manta/source/repos/manta/trading-data"
  - "list_files /home/manta/.local/bin/shellcheck in ."
  - "grep NFR|non-functional|latency|throughput|within \\d+ ?(hours|minutes|h\\b)|load test in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/900-slices.foundation-cleanup.md"
  - "grep add_retention_policy|drop_chunks in /home/manta/source/repos/manta/trading-data"
  - "grep tick_trade in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick"
  - "grep .{0,100}(NFR|latency|throughput|load test).{0,100} in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/900-slices.foundation-cleanup.md"
  - "grep backfill|back-fill|older than|before the base|ingest.*(old|prior|earlier) (day|date) in /home/manta/source/repos/manta/trading-data/src/manta_trading/data/tick"
  - "list_files /usr/lib/postgresql/17/bin/pg_verifybackup in ."
  - "grep DB_URL|db-url|pg_dump|psql|pg_verifybackup|PG_VERIFYBACKUP in /home/manta/source/repos/manta/trading-data/scripts/backup_metadata.sh"
  - "grep ^\\s*\\|?.*\\b(191|925)\\b.*$ in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/900-slices.foundation-cleanup.md"
  - "grep INNER_PASS|FLAGS archive|def make_glue|check_backup_health in /home/manta/source/repos/manta/trading-data/test/backup_support/glue.py"
  - "grep lsf|newest|latest|sorted\\(|max\\(|base/|BASE|OFFSITE|marker|dirs-only|\\.tar\\.gz in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep newest|latest|base/|lsf|OFFSITE in /home/manta/source/repos/manta/trading-data/scripts/drill_tick_restore.py"
  - "grep archive_snapshot|live_archive|def step_|live = |live=|snapshot_covers|def check_snapshot|ARCHIVE|wal in /home/manta/source/repos/manta/trading-data/scripts/drill_228_steps.py"
sectionsInDocument: 20
sectionsCovered: 20
effort: xhigh
turns: 64
promptTokens: 3301494
cachedTokens: 3069351
cacheWriteTokens: 232099
completionTokens: 186136
durationSeconds: 780.8
costUsd: 0.727866
costBasis: provider
runId: run-20261130-p5-e385f4ca
squadronVersion: 0.24.40
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "Cutover Step 2 gate cannot pass as written"
    location: "deploy/lib/pg_settings.sh:109"
  - id: F002
    severity: fail
    category: correctness
    summary: "Cutover Step 4 and SC1: `setup-backup.sh --check` cannot exit 0 after the restart"
    location: "deploy/lib/pg_settings.sh:90"
  - id: F003
    severity: fail
    category: test-plan
    summary: "Task 4's PATH stub for `pg_verifybackup` never runs"
    location: "scripts/backup_prod.sh:30"
  - id: F004
    severity: concern
    category: sequencing
    summary: "Cutover Step 5 removes the lock file before killing its holder"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:240"
  - id: F005
    severity: concern
    category: correctness
    summary: "Cutover Step 6: env-file mode, key, and cluster are not right as written"
    location: "deploy/lib/env_add_keys.sh:42"
  - id: F006
    severity: concern
    category: coverage
    summary: "Task 14's grep acceptance cannot pass on files the plan keeps"
    location: "scripts/cutover_227_host.py:3"
  - id: F007
    severity: concern
    category: coverage
    summary: "Task 10 names the wrong test file; the health glue tests are unassigned"
    location: "test/unit/test_backup_health.py:368"
  - id: F008
    severity: concern
    category: test-plan
    summary: "Task 5 breaks URL-in-argv assertions in `test_backup_cron_glue.py`, and the prune classes are unassigned"
    location: "test/unit/test_backup_cron_glue.py:205"
  - id: F009
    severity: concern
    category: coverage
    summary: "The runbook alarm-table test fails, and Task 17 does not update the table"
    location: "test/unit/test_backup_health.py:535"
  - id: F010
    severity: concern
    category: correctness
    summary: "Task 6's `--s3-*` flags depend on a remote type the docs disagree on"
    location: "project-documents/user/runbooks/210-host-bootstrap.md:102"
  - id: F011
    severity: concern
    category: sequencing
    summary: "Commit markers at Tasks 5 and 6 land on a broken weekly script"
    location: "scripts/cron_weekly_backup.sh:114"
  - id: F012
    severity: concern
    category: correctness
    summary: "The growth check has no verdict when there is no baseline window"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:147"
  - id: F013
    severity: concern
    category: test-plan
    summary: "The recorded WAL jump sits barely above the ratio, so the 24-hour test may not be met"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:150"
  - id: F014
    severity: concern
    category: correctness
    summary: "The backup root is derived from `--growth-file`, so the live row measures the wrong directory"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:256"
  - id: F015
    severity: concern
    category: traceability
    summary: "Task 9 overrides the design under a false premise"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:44"
  - id: F016
    severity: concern
    category: sizing
    summary: "Task 13 is too large, and its `step_switch` location is wrong"
    location: "scripts/drill_228_steps.py:164"
  - id: F017
    severity: concern
    category: sequencing
    summary: "A killed base copy leaves `.inprogress`, which blocks every later run"
    location: "scripts/backup_prod.sh:86"
  - id: F018
    severity: note
    category: traceability
    summary: "Fixture date range differs from the design's criterion"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:72"
  - id: F019
    severity: note
    category: traceability
    summary: "A missing URL also raises GROWTH-ANOMALY, which the design does not say"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:172"
  - id: F020
    severity: note
    category: correctness
    summary: "Journal lines name no failures for cron-side failures"
    location: "scripts/backup_health_cron.sh:93"
  - id: F021
    severity: note
    category: traceability
    summary: "Design claim that a same-day rerun fails \"as backup_prod.sh does today\" is wrong"
    location: "scripts/backup_prod.sh:74"
  - id: F022
    severity: note
    category: docs
    summary: "Header comments that describe removed behavior are not assigned"
    location: "scripts/offsite_sync.sh:13"
  - id: F023
    severity: note
    category: environment
    summary: "The `shellcheck` path in Conventions does not exist on this host"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:52"
  - id: F024
    severity: note
    category: sequencing
    summary: "The post-cutover clean criterion depends on `weekly-ok.stamp`, which the cutover does not refresh"
    location: "scripts/check_backup_health.sh:190"
  - id: F025
    severity: note
    category: sequencing
    summary: "Cutover Step 5 does not check for a running push"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:240"
  - id: F026
    severity: note
    category: test-plan
    summary: "The fixture instruction \"keeping its real-world failure lines\" is ambiguous"
    location: "test/unit/fixtures/backup_flags/archive_wedged_2026-09-06.txt:8"
  - id: F027
    severity: note
    category: docs
    summary: "Step 7's health-line run has no parsing guidance"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:242"
  - id: F028
    severity: pass
    category: coverage
    summary: "Task 2's importer list is complete"
    location: "scripts/cutover_234_tick_wiring.py:40"
  - id: F029
    severity: pass
    category: coverage
    summary: "Task 14's deletion list names files that exist"
    location: "scripts/prune_wal_archive.sh"
  - id: F030
    severity: pass
    category: coverage
    summary: "Task 12's sampler-filesystem rule matches the cluster table"
    location: "deploy/backup-clusters.conf:20"
  - id: F031
    severity: pass
    category: coverage
    summary: "No load test is required"
    location: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:101"
---

# Review: tasks — slice 925

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Cutover Step 2 gate cannot pass as written

`compare_settings` runs before the `ALTER SYSTEM` (line 109). For a cluster still on `archive_mode=on`, it prints `DRIFT archive_mode 'off' 'on'` and `DRIFT archive_command '' '<command>'` on that first pass. Line 118 prints `APPLIED`, then lines 120-122 re-compare and print `archive_mode` as `DRIFT` again, because the running value is still `on` until restart. The only other line is `PENDING RESTART archive_mode` (line 127). So the output is not limited to what task line 238 and design line 90 allow. Also, `run_lib` in `deploy/setup-backup.sh:160` puts the cluster after the status word, so the real line is `PENDING RESTART 17/main archive_mode`, not `<cluster> PENDING RESTART archive_mode` as task line 238 writes it. Fix: state the actual output shape, define which pending-restart DRIFT lines the gate accepts, and test against that output.

### [FAIL] Cutover Step 4 and SC1: `setup-backup.sh --check` cannot exit 0 after the restart

After `archive_mode` is off, pg_settings reports `archive_command` as `(disabled)`. The file's own comment (lines 91-92) says so. The branch at lines 90-99 always reports `PENDING RESTART archive_command`, which `report()` counts as NOT_OK (line 60) and `run_lib` counts as not-OK (`setup-backup.sh:162`). No branch reports OK for `(disabled)` with an expected empty value. Task 12 (line 196) asks to confirm the empty value reads OK "when `SHOW archive_command` is empty", which is the pre-restart state, not the post-restart one. Result: Step 4 (task line 239) and design SC1 (design line 101) fail, and the periodic drift audit stays red. Fix: in the disabled branch, treat expected `""` as OK once `archive_mode` is off, keep PENDING RESTART only while it is still pending, and add a test for the disabled reading.

### [FAIL] Task 4's PATH stub for `pg_verifybackup` never runs

`PG_VERIFYBACKUP` is a hard-coded absolute path (line 30). It is checked at lines 65-68 and invoked by that path at line 137. Task 4 line 107 says to stub `pg_verifybackup` on PATH, so the "existing dest verifies, exits 0" test runs the real binary (present at `/usr/lib/postgresql/17/bin/pg_verifybackup` on this host) against a fake directory and fails for the wrong reason. Task file Conventions (line 51) forbid environment switches in scripts. Fix: resolve the tool through PATH, as the other tools are, with the versioned path as a checked default, and state the rule in Task 4.

### [CONCERN] Cutover Step 5 removes the lock file before killing its holder

Step 5 removes `wal-offsite.lock`, then kills the PID in `HELD-BY-925` "only if that process is a flock on that lock file." If the script is killed between those two actions, `--from 5` finds the lock file gone, the flock check cannot match, the PID is not killed, and `HELD-BY-925` is removed. The detached `flock` then survives with no record, and only a person can end it. Fix: kill the holder first (match by PID and cmdline), remove `HELD-BY-925` after the kill, and remove the lock file last.

### [CONCERN] Cutover Step 6: env-file mode, key, and cluster are not right as written

Task line 241 says to keep the env file's owner and mode through `env_set_key`. `_env_commit` runs `chmod 600` and `chown "$owner:"` (line 42), so the file becomes 0600 with the owner's login group. `backup_roots_env_set` re-applies 0640 for this reason (line 106). The test at task line 246 ("keeps its owner and mode") fails against the real helper unless the step restores the prior mode and group. The step also never names the key or cluster. `ALTER ROLE trading_migrate` through `runuser -u postgres psql` with no port reaches the cluster on 5432. The tick key is `tick_migrate` (runbook 200:38), so the step should say it rotates `MT_TIMESCALE_MAINTENANCE_URL` on 17/main only.

### [CONCERN] Task 14's grep acceptance cannot pass on files the plan keeps

Task line 228 requires the grep for retired names to return nothing across `scripts src deploy test .claude`. After Task 14, these still match:
- `cutover_227_host.py:3`: a docstring naming both retired files. Task 14 line 227 covers only the import.
- `test/unit/fixtures/cron_main_pre227.txt:1`: contains `ARCHIVE-BROKEN` and `wal-offsite.stamp`. Kept tests use it (`test_backup_clusters.py:22`, `test_setup_backup.py:717`), so the conditional delete on task line 226 keeps it.
- `test/unit/test_backup_scripts.py:21` and `:60-66`: the `check_archive_health` entry and `TestArchiveHealthRefusal`. Neither Task 4 nor Task 14 names them.
- `test/unit/test_backup_cron_glue.py:38-150`: see the next finding.
Fix: name each file or class in the task that owns it, or make the grep exclude fixtures.

### [CONCERN] Task 10 names the wrong test file; the health glue tests are unassigned

Task line 174 says to rework `test/unit/test_backup_cron_glue.py` for the sampler and flags. That file has no `backup_health_cron.sh` tests. The real glue tests are `TestGlue*` in `test_backup_health.py:368-600`, driven by `test/backup_support/glue.py` (`INNER_PASS` line 19, `make_glue`'s `flag` parameter line 72, `FLAGS archive=0 stale=0` line 99). Task 9 (line 164) cuts `test_backup_health.py` only for "archive cases." `TestGlueUrlKey` (lines 564-600) asserts the checker receives `--db-url` (lines 586, 590), which Task 9 removes. Fix: retarget Task 10 to `test_backup_health.py` and the harness, and list the `TestGlue*` rewrites.

### [CONCERN] Task 5 breaks URL-in-argv assertions in `test_backup_cron_glue.py`, and the prune classes are unassigned

`TestNightlyMetadataArguments` asserts the `pg_dump` and `psql` argv equal the URLs (lines 209, 222). Task 5 (line 113) removes URLs from argv, so these fail. Task 5's new stub test (line 115) does not cover them, and no task names them. `TestPruneWalArchive` and `TestPruneMixedArchive` (lines 38-150) test `prune_wal_archive.sh`, which Task 14 deletes, and Task 14 does not name these classes. Fix: list each rewrite or deletion in `test_backup_cron_glue.py` under the task that causes it.

### [CONCERN] The runbook alarm-table test fails, and Task 17 does not update the table

`test_runbook_alarm_table_names_exactly_the_class_array` asserts `CHECK_CLASS` has 11 names and equals the runbook 200 alarm-table rows. Task 9 changes `CHECK_CLASS` (seven archive names go, growth names come in), so the count and the table both change. Neither Task 9 (line 162) nor Task 17 (lines 265-270) mentions this. Fix: add the table rewrite to Task 17 and the count change to Task 9's tests.

### [CONCERN] Task 6's `--s3-*` flags depend on a remote type the docs disagree on

Task line 122 passes `--s3-upload-concurrency` and `--s3-chunk-size`. Runbook 200 line 310 configures `type = s3`, and line 515 calls the `b2` remote an S3 remote. Runbook 210 line 102 says `name: b2, type: b2`. rclone applies backend-specific flags only to the matching backend, so on a native `b2` remote the flags do nothing, and the stubbed test on line 123 cannot catch that. The design's "4 parts of 5 MiB" matches the S3 default, so S3 is likely right. The task should confirm the remote type (`rclone config show b2`) before relying on those flags.

### [CONCERN] Commit markers at Tasks 5 and 6 land on a broken weekly script

Task 4 removes `--db-url` and `--remote` from `backup_prod.sh`. `cron_weekly_backup.sh` still passes both (line 114) until Task 7 rewrites it. The Task 5 commit (task line 118) and the Task 6 commit (task line 125) therefore capture a tree where the weekly run dies at line 115 with "base backup failed." Fix: move Task 5's marker to after Task 7, or keep the old flags in `backup_prod.sh` until Task 7.

### [CONCERN] The growth check has no verdict when there is no baseline window

Task line 147 defines the baseline as the median of prior windows "wherever both ends exist" but says nothing when none exist. That happens after a multi-day host outage, inside a sample gap, or for a metric that is `-` on every row (tick `root_fs` and `data_fs`). The 3-day-gap test on line 151 needs a defined result. A median over an empty set is a silent fallback, which the general rules forbid. Fix: define the verdict (a WARN, never a PASS) and what a never-sampled metric prints.

### [CONCERN] The recorded WAL jump sits barely above the ratio, so the 24-hour test may not be met

The design's own figures, about 15 to about 46 GiB/day (design line 32), give a 24-hour ratio near 3.07 against `R=3`. A flag within 24 h 30 min of onset then depends on baseline noise staying under about 2%. Task 1 (line 76) checks only that the step appears, and does not record the 24-hour ratio. The figures are also compressed archive sizes, while the sampler measures raw LSN bytes. Fix: have Task 1 record the 24-hour ratio around onset, and if the margin is thin, raise the choice of `R` before Task 8's test is written.

### [CONCERN] The backup root is derived from `--growth-file`, so the live row measures the wrong directory

Task 10 (line 171) takes the backup root as `dirname(--growth-file)`. Task 16 (line 256) points `--growth-file` at a `mktemp -d`, so `du -sb` measures that empty directory and `data_used_bytes` counts the whole backup tree. The fixture copied from that run (line 258) carries a wrong value. Fix: pass the backup root as its own argument, and make the coupling explicit in Task 10.

### [CONCERN] Task 9 overrides the design under a false premise

Decisions line 44 says the design is silent or would not work for `check_backup_health.sh`'s URL. Design line 66 names `check_backup_health.sh` with `--env-file`/`--url-key`, and success criterion line 103 asserts its command lines. Dropping the URL is sensible once the archive checks go, but the task should say it overrides the design, and the criterion should be reworded, so the PM can see the contract changed. Task 9 line 159 repeats the decision.

### [CONCERN] Task 13 is too large, and its `step_switch` location is wrong

Task 13 (effort 4) combines WAL removal across five modules, a `backup_label` parse, a PostgreSQL start-and-wait, a new before-base comparison, `job_order`, and tests. `step_switch` is defined in `drill_228_steps.py:164-180` and imported into `drill_tick_restore.py:45-51`. Task 13 places its deletion under `drill_tick_restore.py` (line 208). It never names the `WAL_WAIT` import (`drill_228_steps.py:51`) or the `ctx.wal_dir` and `check_reached` uses (lines 241, 250-251). Fix: split WAL removal from the base-time comparison, and name the functions and their call sites.

### [CONCERN] A killed base copy leaves `.inprogress`, which blocks every later run

The EXIT trap does not run on `kill -9` or a reboot mid-`pg_basebackup`, which is plausible on a Sunday 03:00 run. The leftover check (lines 88-93) then refuses every later run until a person removes `<dest>.inprogress`, and `weekly-ok.stamp` goes stale. Task 4 keeps this "unchanged" (line 105). The new kill tests (Task 7 line 136) cover only offsite kills. Fix: state how a stale `.inprogress` is cleared (it is never a base, so the weekly run can remove it) or document the manual step.

### [NOTE] Fixture date range differs from the design's criterion

The design's criterion says "2026-11-14 to 11-29" (design line 104). Task 1's fixture is `2026-11-15_to_2026-11-29`, which matches the archive's first WAL (task line 14). The task should say the criterion's start date cannot be met from the archive.

### [NOTE] A missing URL also raises GROWTH-ANOMALY, which the design does not say

Task 10 (line 171) adds `FAIL growth: sample failed` for a missing URL, so a missing URL raises both flags. Design line 60 sends a missing URL to `BACKUP-STALE` only. Decide whether the growth flag should also fire, and say so.

### [NOTE] Journal lines name no failures for cron-side failures

`fail_names` reads the checker's `FAILED` line (lines 93-96). The `cannot_check` path (lines 83-85) writes no `FAILED` line, so its journal line names nothing. Task 10 (line 173) requires journal lines to name each flag's failures. Specify how cron-side failures are named.

### [NOTE] Design claim that a same-day rerun fails "as backup_prod.sh does today" is wrong

Today `backup_prod.sh` refuses an existing `--dest` with exit 1 (lines 74-77) and does not verify it. Design line 64 says otherwise. Task 4 correctly specifies new behavior, but the design claim should be corrected.

### [NOTE] Header comments that describe removed behavior are not assigned

`offsite_sync.sh:13-14` says it is "called by backup_prod.sh when --remote is given." `backup_prod.sh`'s header (lines 2-22) documents `--db-url` and `--remote`. `backup_health_cron.sh`'s header (lines 2-22) documents `--flag` and `ARCHIVE-BROKEN`. `render_cron.sh`'s header (lines 10-25) documents `--interval` and `--keep-days`. No task owns these updates.

### [NOTE] The `shellcheck` path in Conventions does not exist on this host

`/home/manta/.local/bin/shellcheck` is not present here, so Task 0's shellcheck step would stop as written on this host. The path may exist on the PM's machine; confirm before Task 0 runs.

### [NOTE] The post-cutover clean criterion depends on `weekly-ok.stamp`, which the cutover does not refresh

`weekly_run_failed` fires when `weekly-ok.stamp` is missing or older than 8 days (lines 190-193). Nothing in Task 15 refreshes the stamp, and main's last weekly run may predate the 11-29 hand upload. `BACKUP-STALE` may therefore persist after cutover until the next Sunday run. Task 16 (line 259) defers the criterion to Phase 7, so this is informational, but the task should say what makes it clean.

### [NOTE] Cutover Step 5 does not check for a running push

The design says the 17/tick push keeps running until cutover (design line 97). Step 5 deletes the local WAL, purges B2, and removes the push's lock and stamp without checking for a running `sync_wal_offsite.sh`. A running push would fail or race. Add a check for running pushes before Step 5.

### [NOTE] The fixture instruction "keeping its real-world failure lines" is ambiguous

Task 9 (line 165) says to replace each archive-bearing fixture "keeping its real-world failure lines." Every failure line in these fixtures is an archive line, which the new shape cannot carry. Say which non-archive lines to keep, for example the `stale` lines.

### [NOTE] Step 7's health-line run has no parsing guidance

Step 7 says to run each cluster's health line "from the rendered cron file as the cron user." The line carries a schedule, a user column, and shell redirections (`>/dev/null 2>&1`). Say how to extract the command, or run it through `runuser` with the redirections dropped.

### [PASS] Task 2's importer list is complete

Every importer of `cutover_227_helpers` named in Task 2 is present, and the `test_cutover_234.py:35` reload list matches. `Step`, `StepFailed`, `StepStatus`, `MAIN` and `TICK` do not clash with names in `cutover_common.py`.

### [PASS] Task 14's deletion list names files that exist

All six scripts and the three named test files exist, and `test_cutover_227.py` and the two `cutover_227` one-shots exist as Task 14 says.

### [PASS] Task 12's sampler-filesystem rule matches the cluster table

The 17/main root `/data/backup` equals the host root passed as `--host-root`, so `@FS_SAMPLE_ARG@` renders on the main health line only, as Task 12 requires.

### [PASS] No load test is required

The design restates no performance NFR. The 24-hour detection requirement is covered by Task 8's recorded-history test, so no `tests/load/` task or CI wiring task is needed.

### Run Digest

- Response length: 27373 chars
- Response is newline-free: no
- Tool calls made: 63
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 64
- Tokens — prompt / cached / cache write / completion / reasoning: 3301494 / 3069351 / 232099 / 186136 / not computed
- Duration: 780.8 s
- Cost: $0.73 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 31
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 31
- Finding-shaped matches — surviving validation: 31
