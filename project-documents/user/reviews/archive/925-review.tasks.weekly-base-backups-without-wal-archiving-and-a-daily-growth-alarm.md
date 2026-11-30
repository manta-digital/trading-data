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
reviewedSha: 36395c4560cb2235909426dc63f234fdf9582a3b
reviewedBlob: cb48a0d913457b3812785a761b5e224d5b5b2c45
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 68
injected:
  - key: input
    path: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md"
    chars: 38344
    sha256: 368211070cfdfd72867a5e33e73c5e11598b22a4038ab5394f1044039a489c47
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
  - "scripts/backup_health_cron.sh"
  - "scripts/check_backup_health.sh"
  - "scripts/backup_metadata.sh"
  - "scripts/cron_nightly_metadata.sh"
  - "scripts/check_archive_health.sh"
  - "deploy/setup-backup.sh"
  - "deploy/lib/pg_settings.sh"
  - "deploy/lib/render_cron.sh"
  - "deploy/cron.d/manta-trading-backup.cluster"
  - "deploy/cron.d/manta-trading-backup"
  - "deploy/lib/env_value.sh"
  - "deploy/lib/env_add_keys.sh"
  - "deploy/lib/backup_clusters.sh"
  - "scripts/claude_backup_alert.sh"
  - "src/manta_trading/cli/commands/health_backup.py"
  - "test/backup_support/glue.py"
  - "deploy/backup-clusters.conf"
  - "scripts/drill_228_rebuild.py"
  - "scripts/drill_228_fingerprint.py"
  - "test/unit/test_backup_scripts.py"
  - "test/unit/test_backup_cron_glue.py"
  - "test/unit/test_setup_backup.py"
  - "deploy/lib/b2_lifecycle.sh"
  - "scripts/drill_228_steps.py"
  - "scripts/drill_228_scratch.py"
  - "test/unit/cli/commands/test_health_backup.py"
  - "test/unit/test_backup_clusters.py"
searches:
  - "list_files {scripts,deploy,src,test}/**/*{backup,wal,cutover,drill,health,offsite,growth,pg_env,env_,render_cron,pg_settings,claude_backup,backup_clusters,constants,setup}* in ."
  - "list_files {deploy/cron.d/*,test/backup_support/*,test/unit/fixtures/backup_flags/*,test/unit/fixtures/cron*,test/unit/fixtures/growth/*} in ."
  - "list_files project-documents/user/runbooks/*.md in ."
  - "list_files scripts/{backup_prod,cron_weekly_backup,cron_nightly_metadata,check_backup_health,claude_backup_alert,offsite_sync,backup_health_cron,backup_metadata}.sh in ."
  - "list_files deploy/{setup-backup.sh,lib/*.sh} in ."
  - "grep backup_prod\\.sh|cron_weekly_backup|check_backup_health|backup_health_cron|cutover_227|drill_228|drill_tick_restore|cron_nightly_metadata|growth in ."
  - "grep BACKUP_ARCHIVE_FLAG|BACKUP_STALE_FLAG|ARCHIVE-BROKEN|RECONCILE|BACKUP-STALE|archive_flag|ARCHIVE_FLAG in ."
  - "grep sync_wal_offsite|prune_wal_archive|reconcile_guards|offsite_wal_orphans|wal_segment_name|check_archive_health|cutover_227_helpers|cutover_227_tick_backup|cutover_227_host|ARCHIVE-BROKEN|RECONCILE-ARMED|BACKUP_ARCHIVE_FLAG|wal-offsite|archive_flag|--db-url|--remote-wal|--wal-dir|--keep-days|--stale-a\u2026 in scripts"
  - "grep sync_wal_offsite|prune_wal_archive|reconcile_guards|offsite_wal_orphans|wal_segment_name|check_archive_health|cutover_227_helpers|cutover_227_tick_backup|cutover_227_host|ARCHIVE-BROKEN|RECONCILE-ARMED|BACKUP_ARCHIVE_FLAG|wal-offsite|archive_flag|--db-url|--remote-wal|--wal-dir|--keep-days|--stale-a\u2026 in test"
  - "grep sync_wal_offsite|prune_wal_archive|reconcile_guards|offsite_wal_orphans|wal_segment_name|check_archive_health|cutover_227|ARCHIVE-BROKEN|RECONCILE-ARMED|BACKUP_ARCHIVE_FLAG|wal-offsite|backup_prod|render_cron|--db-url|\\.claude in .claude"
  - "grep ^class |def test_runbook|def test_pg_settings|pg_settings|TestNightlyMetadataArguments|TestArchiveHealthRefusal|TestPruneWalArchive|TestPruneMixedArchive|TestGlue|INNER_PASS|OFFSITE|growth in test"
  - "grep step_switch|_WAL_POLL_SECONDS|WAL_WAIT|check_reached|last_restored_segment|write_scratch_conf|scratch_conf_text|restore_command|wal_dir|needed_segment|wal_segment_name|_take_locks|_locks_still_held|TICK_LOCK_KEYS|def step_hold|def step_compare_production|_row_counts|def job_order|tick_request|step\\.\u2026 in scripts"
  - "grep ^[A-Z_]+ *=|^def |^class |time|_at|ts\\b in scripts/drill_228_fingerprint.py"
  - "grep def test_|^class |import in test/unit/test_drill_tick_restore.py"
  - "grep def test_|^class |step_hold|step_switch|lock|wal|restore_command|scratch_conf|check_reached|last_restored in test/unit/test_drill_228_host.py"
  - "grep def test_|^class |WAL_WAIT|wal|restore_command|scratch_conf|lock in test/unit/test_drill_228_lifecycle.py"
  - "grep ^class |^def |--db-url|--remote|PG_VERIFYBACKUP|pg_verifybackup|psql|pg_basebackup in test/unit/test_backup_cron_glue.py"
  - "grep ^class |^def test_|def test_|dir-wal|wal-acl|wal/|archive|forbid|lifecycle|LIFECYCLE|pg_settings|disabled|PENDING|--interval|--keep-days|--stale-after|sync_wal|ARCHIVE-BROKEN|RECONCILE in test/unit/test_setup_backup.py"
  - "grep archive_command|wal-offsite|RECONCILE|ARCHIVE-BROKEN|point-in-time|pg_switch_wal|dir-wal|wal-acl|wal/ |Step 4|Step 5 in project-documents/user/runbooks"
  - "grep runbook|alarm table|CHECK_CLASS|class_array|UNLISTED in test/unit/test_backup_health.py"
  - "grep --db-url|backup_prod\\.sh|cron_weekly_backup|--remote|backup_metadata\\.sh in project-documents/user/runbooks"
  - "grep def test_|rclone|argv|assert .*== \\[ in test/unit/test_offsite_sync.py"
  - "grep b2:|type = |type: b2|type: s3|rclone config|type = s3 in project-documents/user/runbooks/210-host-bootstrap.md"
  - "grep ^def test_|^class |^    def test_|weekly|cron_weekly_backup|_WEEKLY in test/unit/test_wal_offsite.py"
  - "grep rclone in scripts"
  - "grep recovery\\.signal|standby\\.signal|recovery_target|restore_command|promote in scripts"
  - "grep wal|WAL|pg_wal|archive_ in deploy"
  - "grep wal|WAL|pg_wal|ARCHIVE|archive in scripts/verify_tick_archive_backup.sh"
  - "grep verify_tick_archive_backup|cron_system_backup|restic-excludes|cron_main_pre227|cutover_common|growth_tsv|pg_env|cutover_925 in ."
  - "list_files {scripts/cutover_common.py,test/unit/test_cutover_common.py,scripts/growth_tsv.py,test/unit/test_growth_tsv.py,test/unit/test_weekly_backup.py,test/unit/test_pg_env.py,test/unit/test_cutover_925.py,test/unit/test_claude_backup_alert.py,deploy/lib/pg_env.sh,scripts/cutover_925_no_wal_archive.sh,test/\u2026 in ."
  - "grep ^(MAIN|TICK|class Step|class StepFailed|class StepStatus|Step|StepFailed|StepStatus)\\b|^(MAIN|TICK) *=|^from|^import in scripts/cutover_common.py"
  - "grep ^(MAIN|TICK|class Step|class StepFailed|class StepStatus|CRON_FILE|def block_commands|def require|def env_value|def psql)\\b|^(MAIN|TICK) *=|^from |^import  in scripts/cutover_227_helpers.py"
  - "grep backup_support|INNER_PASS|make_glue|GlueLayout in test"
  - "grep cron_main_pre227 in test"
  - "grep LIFECYCLE|lifecycle|cron_weekly_backup|parity|pre227 in test/unit/test_backup_clusters.py"
  - "grep BACKUP_|BACKUP-|ARCHIVE|BACKUP_ROOTS_SEPARATOR|HEALTH_BACKUP_CHECKER in src/manta_trading/constants.py"
  - "grep ^#! in scripts/wal_segment_name.py"
sectionsInDocument: 21
sectionsCovered: 21
effort: xhigh
turns: 69
promptTokens: 5276713
cachedTokens: 4996104
cacheWriteTokens: 280551
completionTokens: 196054
durationSeconds: 826.3
costUsd: 0.895557
costBasis: provider
runId: run-20261130-p5-e385f4ca
squadronVersion: 0.24.40
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "Task 13a leaves `recovery.signal`, so the base-only scratch server never leaves recovery"
    location: "scripts/drill_228_scratch.py:99"
  - id: F002
    severity: concern
    category: sequencing
    summary: "Task 1's BLOCKED gate halts the plan on the design's own numbers and depends on a rule defined later"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:79"
  - id: F003
    severity: concern
    category: sequencing
    summary: "Cleanup of a killed run's `.inprogress` is ordered after the checks that the leftover blocks"
    location: "scripts/backup_prod.sh:88-106"
  - id: F004
    severity: concern
    category: commit-points
    summary: "Task 10's harness change breaks `test_health_backup.py`, and Tasks 9–11 are not working commit points"
    location: "test/unit/cli/commands/test_health_backup.py:15"
  - id: F005
    severity: concern
    category: test-coverage
    summary: "`TestArgumentRefusal` breaks in Task 4 and is not named"
    location: "test/unit/test_backup_scripts.py:35-57"
  - id: F006
    severity: concern
    category: test-coverage
    summary: "Task 12 names too few `test_setup_backup.py` tests, and some non-WAL tests call removed render arguments"
    location: "test/unit/test_setup_backup.py:395-427"
  - id: F007
    severity: concern
    category: test-coverage
    summary: "`TestRunbookConsistency` and `TestArchiveCommandRecovers` break in Tasks 12 and 17, and no task names them"
    location: "test/unit/test_setup_backup.py:1091-1142"
  - id: F008
    severity: concern
    category: completeness
    summary: "Task 12's setup removal list omits items that Task 15 Step 4 depends on"
    location: "deploy/setup-backup.sh:237-242"
  - id: F009
    severity: concern
    category: correctness
    summary: "Growth check gives false FAILs when the baseline median is zero or negative"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:150"
  - id: F010
    severity: concern
    category: correctness
    summary: "A sustained step clears itself after about four days, against the design's \"stays up\" wording"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:154"
  - id: F011
    severity: concern
    category: correctness
    summary: "Task 13b's before-base count compares integer nanoseconds with a `timestamptz`"
    location: "scripts/drill_228_fingerprint.py:53-58"
  - id: F012
    severity: concern
    category: correctness
    summary: "Task 15 Step 6 can leave the env file owned by the wrong user, and Step 6 is not check-then-act"
    location: "deploy/lib/env_add_keys.sh:33-44"
  - id: F013
    severity: concern
    category: granularity
    summary: "Task 15 combines too much for one task"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:248"
  - id: F014
    severity: note
    category: traceability
    summary: "Task 1 narrows success criterion SC4 from 11-14 to 11-15"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:72"
  - id: F015
    severity: note
    category: data
    summary: "The archive's mtime series is flat during the 2026-11-26 wedge"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:75-77"
  - id: F016
    severity: note
    category: consistency
    summary: "Task 2 says `cutover_227_helpers.py` keeps only what tick-backup needs, but Task 14 deletes it"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:87"
  - id: F017
    severity: note
    category: test-coverage
    summary: "Task 5 leaves `TestMetadataUrlReadParity` pinning a read the nightly glue no longer makes"
    location: "test/unit/test_backup_cron_glue.py:264-300"
  - id: F018
    severity: note
    category: accuracy
    summary: "Task 6 names a \"constant block\" that does not exist, and its test is described as stubbed while the existing file runs real rclone"
    location: "scripts/offsite_sync.sh:21-22"
  - id: F019
    severity: note
    category: operability
    summary: "Task 8 does not say how `growth_tsv.py` is run from cron"
    location: "scripts/wal_segment_name.py:1"
  - id: F020
    severity: note
    category: test-spec
    summary: "Task 8's \"flags on day one of a steady history\" test cannot pass as worded"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:154"
  - id: F021
    severity: note
    category: assumption
    summary: "Task 13b's assumption that older rows never change is unchecked, and `job_order`'s contract changes"
    location: "scripts/drill_228_rebuild.py:64-73"
  - id: F022
    severity: note
    category: test-coverage
    summary: "Task 13a does not name the `test_drill_228_host.py` tests of removed functions"
    location: "test/unit/test_drill_228_host.py:202-233"
  - id: F023
    severity: note
    category: consistency
    summary: "Task 15 Step 2's gate is broader than design L90 without a Decisions entry"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:253"
  - id: F024
    severity: note
    category: traceability
    summary: "`check_backup_health.sh` takes no URL, which overrides design L66 and SC3 (design L103)"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:45"
  - id: F025
    severity: note
    category: traceability
    summary: "Design SC7 says `mt data health` is clean after cutover, which cannot hold on cutover day"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:58"
  - id: F026
    severity: note
    category: operability
    summary: "The cutover gap is not idle, against design L87"
    location: "deploy/cron.d/manta-trading-backup.cluster:6"
  - id: F027
    severity: note
    category: format
    summary: "Task 4 line 111 has no checkbox"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:111"
  - id: F028
    severity: note
    category: consistency
    summary: "Tasks 0 and 16 cannot share the same mypy path list"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:54"
  - id: F029
    severity: note
    category: proportionality
    summary: "Proportionality and scope"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:1"
---

# Review: tasks — slice 925

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Task 13a leaves `recovery.signal`, so the base-only scratch server never leaves recovery

`write_scratch_conf` writes an empty `recovery.signal` (drill_228_scratch.py:99; the docstring at :91-92 names it). That file puts the server into archive recovery. Task 13a removes `restore_command` and its conf line (task file L218) but never mentions this file. L220 keeps the requirement that the server reach `pg_is_in_recovery()` false. With no restore command and no recovery target, archive recovery does not end on its own. `start_scratch` (drill_228_scratch.py:134-145) then loops until `RECOVERY_TIMEOUT` and raises, so the step fails on every run. The Task 13a commit (L223) would ship that broken start. Task 13a should delete the `recovery.signal` write and assert its absence in the scratch-config test.

### [CONCERN] Task 1's BLOCKED gate halts the plan on the design's own numbers and depends on a rule defined later

Task 1 stops the whole breakdown if the 24-hour raw-LSN ratio is below 4. The design gives the jump as about 3× (design L32, L81). The 4 threshold has no source. The gate also uses "Task 8's onset rule" (L79), which Task 8 defines later (L153). The stop is broader than needed: Tasks 2–7 and 9–15 do not depend on Task 1. Only Tasks 8 and 16 wait on the fixture. Make the ratio report-only, or derive the threshold from the design, and define the onset rule in Task 1.

### [CONCERN] Cleanup of a killed run's `.inprogress` is ordered after the checks that the leftover blocks

Task 7 (L135) removes leftover `<date>.inprogress` and `.verify` directories only after the new base is verified, copied offsite, marked and purged. But `backup_prod.sh` refuses any leftover of the same date (lines 88-93) and checks free space before copying (96-106). A same-day leftover from `kill -9` blocks every rerun that day. An older leftover, up to a base's size, can make the space check fail, so the cleanup that would free the space is never reached. Only a person can end that state. Clear older-date leftovers before the space check, and state what a same-day leftover does.

### [CONCERN] Task 10's harness change breaks `test_health_backup.py`, and Tasks 9–11 are not working commit points

- Line 15 imports `INNER_PASS` and `make_glue` from the harness. Task 10 (L180) removes `INNER_PASS` and renames `make_glue`'s `flag` parameter. `TestWriterToReader` (lines 279-319) calls `make_glue(flag=…)` and asserts `ARCHIVE-BROKEN` text. The module will not collect at the Task 10 commit (L187). Task 11 (L195) says only "the archive cases are removed" and does not name this class.
- `TestCronTemplateParity` (lines 331-332) pins `--flag` and `--stale-flag` in the cron template. Task 11 deletes `BACKUP_ARCHIVE_FLAG`, so the assertion must move to `--growth-flag`, which the template gets only in Task 12 (L207). The Task 11 commit (L199) therefore pins a line that does not exist yet.
- The Task 10 commit leaves `deploy/cron.d/manta-trading-backup.cluster:6` passing `--flag`, `--wal-dir`, `--stamp` and `--stale-after` to `backup_health_cron.sh`, which Task 10 (L174) removes. Until Task 12, the health job exits on an unknown argument. Task 4 (L111) applies the working-point rule to Tasks 4–7, and the same rule should bind Tasks 9–12. Merge 9–12 into one commit, or move the cron template change into Task 10.

### [CONCERN] `TestArgumentRefusal` breaks in Task 4 and is not named

This class is parametrised over `backup_metadata` and `backup_prod`. Lines 40 and 45 assert `"--db-url" in result.stderr` for no arguments and for `--dest` alone. Tasks 4 (L105) and 5 (L118) remove `--db-url`, so both assertions fail. No named test covers them, and no rule in the file does. Name them in Tasks 4 and 5 and rewrite them for `--env-file` and `--url-key`.

### [CONCERN] Task 12 names too few `test_setup_backup.py` tests, and some non-WAL tests call removed render arguments

Task 12's tests (L208-210) name only the rendered-table check and rehearse mode. "Cut down" (L208) does not say which tests change. Failing tests that are not named:
- The arm-file test (395-404) asserts the arm-file check that Task 12 removes.
- The `dir-wal` and `wal-acl` assertions (228-249) and `TestSetupLifecycle`'s `wal/` rows (330-331, 336).
- `test_restic_prefix_override_reaches_cron_d_render` (406-427) passes `--interval 60` and `--keep-days 7` to `render_cron.sh` (419, 423). The helper at 756-761 does the same for every `TestRenderCron` case. Both arguments are removed, so tests that are not about WAL fail with "unknown argument".
Name each test and its replacement.

### [CONCERN] `TestRunbookConsistency` and `TestArchiveCommandRecovers` break in Tasks 12 and 17, and no task names them

`_archive_command_from_script` (1091-1101) requires exactly one `ARCHIVE_COMMAND_TEMPLATE=` line in `deploy/setup-backup.sh:62`, which Task 12 deletes. `TestArchiveCommandRecovers` (1116-1142) runs that command. `TestRunbookConsistency` (1104-1113) asserts that runbook 200 carries the archive command and the restore `cp` fallback. Task 17 (L284) removes both. Delete both classes, and name them in Tasks 12 and 17.

### [CONCERN] Task 12's setup removal list omits items that Task 15 Step 4 depends on

Task 12 (L203-204) says "apply every setup bullet under Removed", then lists only `archive_mode=off` and `archive_command=''`. The arm-file check at lines 237-242 reports `MISSING … arm-file` as not-OK. `--check` exits 1 on any not-OK line (lines 300-301). Once the cutover removes `RECONCILE-ARMED` (Task 15 L258), Step 4's `--check` exits 0 only if that check is gone. Also still present and not in Task 12's list: `--forbid-conf-line archive_command` (234), the WAL directory and ACL items (207-220), `ARCHIVE_COMMAND_TEMPLATE` (62), `ARCHIVE_MODE` (58), `KEEP_DAYS` (56), `WAL_OFFSITE_INTERVAL_MIN` (52), and `wal/` in `LIFECYCLE_PREFIXES` (89). Name them.

### [CONCERN] Growth check gives false FAILs when the baseline median is zero or negative

Task 8 (L150) follows design L75-77: FAIL when growth exceeds R × median and the floor. `db_size` and `root_fs` can shrink (retention drops chunks, cleanup frees space), so the median can be negative. Then R × median is negative, and any growth above the floor fails. Example: a week at −10 GiB/day followed by +6 GiB/day gives "FAIL growth_db_size: 24h 6 GiB, median −10 GiB". Task 8 needs a rule for a median of zero or less, with a test.

### [CONCERN] A sustained step clears itself after about four days, against the design's "stays up" wording

Design L77 says the flag "stays up while growth is high". With a median of seven prior 24-hour windows, a rate that triples and stays there gives an elevated median once four of the seven windows fall inside the step. The ratio then falls to about 1 and the flag clears around day five, while the rate is still three times normal. The 2026-11-20 jump flags for about four days and then clears. Task 8's synthetic tests (L154) do not cover a sustained step. Add that test, and have Task 17's runbook text describe the real behaviour.

### [CONCERN] Task 13b's before-base count compares integer nanoseconds with a `timestamptz`

`TIME_COLUMNS` (`ts_event`, `ts_recv`) are integer nanoseconds since the epoch. The day grouping divides by `_NS_PER_DAY` (lines 63, 96). Task 13b (L227-228) converts `base_started_at` with `SELECT %s::timestamptz` and then compares it with those columns. PostgreSQL cannot compare bigint with timestamptz, so the count query errors. Task 13b must state how the bound is converted to epoch nanoseconds.

### [CONCERN] Task 15 Step 6 can leave the env file owned by the wrong user, and Step 6 is not check-then-act

`env_set_key` chowns the rewritten file to its `<owner>` argument (`chown "$owner:"`, line 42). Task 15 (L259) records and restores only mode and group, never the owner, and does not say which owner to pass. A root-owned env file would stop every cron job that runs as `manta` from reading it. L259 also does not say how the new URL is built: keep the current host, port, database and query, and replace only the password. Each rerun generates and applies a new password. The design requires check-then-act with rerun from any step (design L87), and Step 6 has no "already rotated" check.

### [CONCERN] Task 15 combines too much for one task

Task 15 (L248-266) covers seven steps, a gate parser, lock release, credential rotation and a cron run, in about 25 sub-items. Split it into 15a (arguments, Steps 1-4, the gate and its test) and 15b (Steps 5-7 with the lock release and rotation, and their tests), each with its own commit marker.

### [NOTE] Task 1 narrows success criterion SC4 from 11-14 to 11-15

The archive begins on 11-15, so the reason is valid. SC4 (design L104) still says 2026-11-14 to 11-29. Record the change in Decisions (L43-49), and have Task 16's mapping (L277) report SC4 as met with the narrower window.

### [NOTE] The archive's mtime series is flat during the 2026-11-26 wedge

Design L27 records an archive wedge on 2026-11-26. Using archive mtime as the time axis will show a flat stretch and then a catch-up jump there. That jump is an artefact of the archive, not of WAL generation. The Task 8 tests do not depend on that stretch, but Task 1's daily-growth note (L78) will show it. Note this in Task 1.

### [NOTE] Task 2 says `cutover_227_helpers.py` keeps only what tick-backup needs, but Task 14 deletes it

`scripts/cutover_227_host.py:15` also imports `CRON_FILE` and `block_commands` from the helpers module. Task 2 repoints only the step types. Say where `CRON_FILE` and `block_commands` go.

### [NOTE] Task 5 leaves `TestMetadataUrlReadParity` pinning a read the nightly glue no longer makes

The class compares the old grep read with `env_value` using a constant template, not the script. It stays green after Task 5 while describing a read the glue no longer does. Delete it, or say it survives only as a parity pin on `env_value`.

### [NOTE] Task 6 names a "constant block" that does not exist, and its test is described as stubbed while the existing file runs real rclone

`offsite_sync.sh` has no constant block, only argument variables. Task 6 (L126) should say "add two named constants". `test_offsite_sync.py:3` says the file runs real rclone against local paths. The stubbed test in L127 is therefore a new test, not an edit.

### [NOTE] Task 8 does not say how `growth_tsv.py` is run from cron

The glue runs the helper directly, as `wal_segment_name.py` is run today, so the file needs `#!/usr/bin/env python3` and the executable bit. The cron PATH (`deploy/cron.d/manta-trading-backup:15`) has no `uv`. Task 8 should say so.

### [NOTE] Task 8's "flags on day one of a steady history" test cannot pass as worded

Under the three-day minimum (L151) and the no-baseline rule (L150), a check cannot FAIL on the first day of history. Reword it as "on the first day of a step after three steady days".

### [NOTE] Task 13b's assumption that older rows never change is unchecked, and `job_order`'s contract changes

The before-base count assumes no production row with an event time before the base is inserted or changed later. The rebuild path adopts archived jobs with their historical timestamps (`rebuild_commands`, lines 76-95), so the premise deserves a Phase 7 check or an explicit assumption. `job_order` returns only a list, so "listed in step.seen" (L229) needs a caller change, which the task does not describe.

### [NOTE] Task 13a does not name the `test_drill_228_host.py` tests of removed functions

Lines 202-233 call `write_scratch_conf` with `wal` and test `restore_command`. Lines 310-330 test `last_restored_segment` and `check_reached`. Lines 360-362 test `last_restored_segment` on real log text. "Update … the conf without restore_command" (L221) covers some of these. Name the tests of removed functions as deleted.

### [NOTE] Task 15 Step 2's gate is broader than design L90 without a Decisions entry

Design L90 accepts only `PENDING RESTART archive_mode`. The real first pass prints `DRIFT archive_mode 'off' 'on'` and `DRIFT archive_command` (`deploy/lib/pg_settings.sh:100-101`), so the broader gate is needed. Record the change in Decisions.

### [NOTE] `check_backup_health.sh` takes no URL, which overrides design L66 and SC3 (design L103)

The override is justified: once the archive checks are gone the checker needs no database. It is recorded in Decisions. Task 16's mapping (L277) should report SC3 as narrowed, not met as written.

### [NOTE] Design SC7 says `mt data health` is clean after cutover, which cannot hold on cutover day

Line 58 says 17/main's `BACKUP-STALE` clears at the first new Sunday run. Task 16 (L277) lists the criterion as Phase 7. The note should say "clean after the first post-cutover weekly run".

### [NOTE] The cutover gap is not idle, against design L87

Between deploy and Step 2, the old health line runs every 30 minutes and passes `--flag`, `--wal-dir` and others to the new glue. The glue exits with a usage error before writing any flag. This is harmless, but design L87's "nothing else runs then" is wrong. Correct it in the Cutover section.

### [NOTE] Task 4 line 111 has no checkbox

The "Until Task 7…" line is a sub-item without a `[ ]` checkbox, which the convention requires. Make it a checkbox item or move it to a note.

### [NOTE] Tasks 0 and 16 cannot share the same mypy path list

The Conventions (L54) require one list in Tasks 0 and 16. Task 16's list includes files created in Tasks 1–15 (`growth_tsv.py`, `cutover_925_*`), which Task 0 cannot list. State which list Task 0 uses.

### [NOTE] Proportionality and scope

At 290 lines and 18 units for a 107-line design at effort 4/5, the file is large but not overweight. The only split I would make is Task 15 (above). No task lacks a traceable criterion or Removed/Changed item. Task 16's live read-only run is validation beyond the design's criteria, and it is pre-authorised and read-only.

### Run Digest

- Response length: 27921 chars
- Response is newline-free: no
- Tool calls made: 68
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 69
- Tokens — prompt / cached / cache write / completion / reasoning: 5276713 / 4996104 / 280551 / 196054 / not computed
- Duration: 826.3 s
- Cost: $0.90 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 29
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 29
- Finding-shaped matches — surviving validation: 29
