---
docType: review
layer: project
reviewType: tasks
slice: weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm
conventionsSource: none
projectRules: [general.md]
project: trading-data
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: 7f2f724c5a5c8b3577f39d8526e8f644d33cce20
reviewedBlob: 1acbacf054d00a6210d02e7603680cb4b5a30682
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 69
injected:
  - key: input
    path: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md"
    chars: 48058
    sha256: 4bc6ac9219830cb3b240047ed5e015d5860415e947ccb5bbdff5f143644abe40
    whole: true
  - key: against
    path: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md"
    chars: 15039
    sha256: 36a7299389eb561afc2ee352ea0677a9e0b99c7ec0835d44ceb3862c1dc19c68
    whole: true
filesRead:
  - "scripts/drill_228_fingerprint.py"
  - "scripts/check_backup_health.sh"
  - "deploy/cron.d/manta-trading-backup.cluster"
  - "deploy/lib/pg_settings.sh"
  - "test/unit/test_backup_scripts.py"
  - "test/unit/test_backup_cron_glue.py"
  - "test/unit/test_setup_backup.py"
  - "test/unit/test_drill_228_host.py"
  - "test/unit/cli/commands/test_health_backup.py"
  - "scripts/backup_health_cron.sh"
  - "deploy/lib/env_add_keys.sh"
  - "test/unit/test_backup_health.py"
  - "scripts/drill_tick_restore.py"
  - "scripts/drill_228_steps.py"
  - "scripts/backup_prod.sh"
  - "deploy/cron.d/manta-trading-backup"
searches:
  - "list_files **/{cutover_227_*,cutover_234_*,cutover_common*,drill_*,backup_*,cron_*,check_*,offsite_*,sync_wal*,prune_wal*,reconcile_*,wal_*,render_cron*,setup-backup*,pg_settings*,env_*,pg_env*,claude_backup_alert*,health_backup*,constants*,growth*} in /home/manta/source/repos/manta/trading-data"
  - "list_files **/test_{backup,cutover,drill,offsite,wal,setup_backup,pg_,weekly,growth,claude_backup,health_backup,backup_health}*.py in /home/manta/source/repos/manta/trading-data"
  - "list_files project-documents/user/runbooks/*.md in /home/manta/source/repos/manta/trading-data"
  - "list_files test/unit/fixtures/{backup_flags/*,cron*,growth/*} in /home/manta/source/repos/manta/trading-data"
  - "grep cutover_227_helpers|cutover_227_host|cutover_227_tick_backup|cutover_common in /home/manta/source/repos/manta/trading-data"
  - "grep ^(class |def |[A-Z_]+ ?=) in /home/manta/source/repos/manta/trading-data/scripts/cutover_227_helpers.py"
  - "grep ^(class |def |[A-Z_]+ ?=) in /home/manta/source/repos/manta/trading-data/scripts/cutover_common.py"
  - "grep (from|import) .*(cutover_227|cutover_common|drill_228_context|drill_tick_restore)|cutover_227_helpers|cutover_227_host|cutover_227_tick_backup in /home/manta/source/repos/manta/trading-data"
  - "grep CRON_FILE|block_commands|tick_commands|TICK_LOCK_KEYS|require\\b|env_value in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep ^(def |class |[A-Z_]+ ?=)|^from |^import  in /home/manta/source/repos/manta/trading-data/scripts/cutover_227_host.py"
  - "grep step_switch|_WAL_POLL_SECONDS|WAL_WAIT|check_reached|last_restored_segment|_take_locks|_locks_still_held|step_hold|step_compare_production|_row_counts|needed_segment|wal_dir|restore_command|recovery\\.signal|scratch_conf_text|write_scratch_conf|wal_segment_name|job_order|TIME_COLUMNS|RECOVERY_TIMEOUT\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep --db-url|--remote|PG_VERIFYBACKUP|PG_BIN|PATH=|--replication-host|--skip-base-backup|--keep-days|--interval|--stale-after|--flag|--wal-dir|--stamp|--armed|--remote-base|--base-dir|--backup-root|--env-file|--url-key|offsite_sync|weekly-ok|rclone|pg_basebackup|psql|pg_dump|flock|sed |\\$\\{?DB_URL|DB_UR\u2026 in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep @[A-Z_]+@|--[a-z-]+\\)|^ *\\$\\{?[A-Z_]+\\}?=|ARG|usage|--interval|--keep-days|--stale|--push|--host-root|--sample in /home/manta/source/repos/manta/trading-data/deploy/lib/render_cron.sh"
  - "grep ARCHIVE_COMMAND_TEMPLATE|KEEP_DAYS|WAL_OFFSITE_INTERVAL_MIN|WAL_DIR_MODE|ARM_FILE|RECONCILE|dir-wal|wal-acl|acl_ok|acl_set|LIFECYCLE_PREFIXES|archive_command|archive_mode|forbid-conf-line|--set |--interval|run_lib|APPLIED|PENDING|SUMMARY|--rehearse|--checkout|--env-file|--backup-root|--check|wal/|di\u2026 in /home/manta/source/repos/manta/trading-data/deploy/setup-backup.sh"
  - "grep .* in /home/manta/source/repos/manta/trading-data/deploy/lib/b2_lifecycle.sh"
  - "list_files deploy/**/*backup* in /home/manta/source/repos/manta/trading-data"
  - "grep . in /home/manta/source/repos/manta/trading-data/deploy/backup-clusters.conf"
  - "grep ^(class |def |    def )(Test[A-Za-z_]*|test_[A-Za-z0-9_]*|_archive_command|_render|_strip|_PRE227|_NEW_MAIN|_archive_command_from_script)|^_[A-Z_0-9]+ *= in /home/manta/source/repos/manta/trading-data/test/unit/test_setup_backup.py"
  - "grep ^(class |def |    def )(Test[A-Za-z_]*|test_[A-Za-z0-9_]*)|^[A-Z_]+ *=|^def _|^_[A-Za-z_]+ *= in /home/manta/source/repos/manta/trading-data/test/unit/test_backup_cron_glue.py"
  - "grep ^(class |def |    def )(Test[A-Za-z_]*|test_[A-Za-z0-9_]*)|^[A-Z_]+ *=|^def _|^_[A-Za-z_]+ *=|check_archive_health|db_url|--db-url in /home/manta/source/repos/manta/trading-data/test/unit/test_backup_scripts.py"
  - "grep BACKUP_ARCHIVE_FLAG|BACKUP_STALE_FLAG|archive_flag|growth|archive_broken|archive_wedged|ARCHIVE-BROKEN|FLAGS=\\(|weekly_run_failed|INNER_PASS|def make_glue|def write_stub|flag: |class Test[A-Za-z]*|def test_archive_failure|def test_stale_failure|test_runbook_alarm|CHECK_CLASS|weekly_ok in /home/manta/source/repos/manta/trading-data"
  - "grep ^(class |def |    def )|^[A-Z_]+ *=|archive|ARCHIVE|BACKUP_STALE|flag in /home/manta/source/repos/manta/trading-data/test/unit/cli/commands/test_health_backup.py"
  - "grep BACKUP_ARCHIVE_FLAG|BACKUP_STALE_FLAG|BACKUP_GROWTH|archive|ARCHIVE in /home/manta/source/repos/manta/trading-data/src/manta_trading"
  - "grep FLAGS=\\(|BACKUP-STALE|ARCHIVE-BROKEN|/data/backup|17-tick in /home/manta/source/repos/manta/trading-data/scripts/claude_backup_alert.sh"
  - "grep ^(class |def |    def )|^[A-Z_]+ *=|^def _|flag=|growth|INNER_PASS|archive|ARCHIVE|FLAGS|runbook|RUNBOOK|make_glue|weekly_ok|flag\\b in /home/manta/source/repos/manta/trading-data/test/unit/test_backup_health.py"
  - "grep cron_weekly_backup|backup_prod\\.sh|backup_health_cron|cron_nightly_metadata|backup_metadata\\.sh|check_backup_health|offsite_sync|growth|weekly_backup|cutover_925|pg_env|--db-url|--flag|--wal-dir|sync_wal_offsite|offsite_wal in /home/manta/source/repos/manta/trading-data"
  - "grep wal_offsite|offsite_sync|cron_weekly|weekly in /home/manta/source/repos/manta/trading-data/test/unit/test_wal_offsite.py"
  - "grep ^(class |def |    def )|cron_main_pre227|rclone|offsite_sync in /home/manta/source/repos/manta/trading-data/test/unit/test_offsite_sync.py"
  - "grep ^[a-z_]+\\(\\)|^[A-Z_]+=|env_set_key|usage|\\$1|\\$2|chmod|chown|owner|mode in /home/manta/source/repos/manta/trading-data/deploy/lib/env_add_keys.sh"
  - "grep . in /home/manta/source/repos/manta/trading-data/deploy/lib/env_value.sh"
  - "grep MT_TIMESCALE_MAINTENANCE_URL|trading_migrate|ENV_FILE *= *Path|manta-trading\\.env in /home/manta/source/repos/manta/trading-data"
  - "grep MT_TIMESCALE_MAINTENANCE_URL|MT_TICK_MAINTENANCE_URL in /home/manta/source/repos/manta/trading-data"
  - "grep ^#+ |type: b2|type: s3|point-in-time|Point-in-time|archive_command|wal-offsite|ARCHIVE-BROKEN|RECONCILE|pg_switch_wal|dir-wal|wal-acl|restore_command in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks"
  - "grep ^def |^class |^[A-Z_]+ *=|^    [a-z_]+: |flag|stale|FLAGS|INNER_PASS|journal|psql|df|du|stub in /home/manta/source/repos/manta/trading-data/test/backup_support/glue.py"
  - "grep len\\(|STEPS|step_names|restore point|step_hold|step_switch|_STEP|def test_.*step|locks in /home/manta/source/repos/manta/trading-data/test/unit/test_drill_tick_restore.py"
  - "grep sync_wal_offsite|prune_wal_archive|reconcile_guards|offsite_wal_orphans|wal_segment_name|check_archive_health|cutover_227_helpers|cutover_227_tick_backup|ARCHIVE-BROKEN|RECONCILE-ARMED|BACKUP_ARCHIVE_FLAG|wal-offsite|offsite_wal_stale|archive_mode|wal_dir|--wal-dir|--keep-days|--interval|--armed in /home/manta/source/repos/manta/trading-data"
  - "grep sync_wal_offsite|prune_wal_archive|reconcile_guards|offsite_wal_orphans|wal_segment_name|check_archive_health|cutover_227_helpers|ARCHIVE-BROKEN|RECONCILE-ARMED|BACKUP_ARCHIVE_FLAG|wal-offsite|offsite_wal_stale|archive_mode|wal_dir|--wal-dir|--keep-days|--interval|--armed in /home/manta/source/repos/manta/trading-data"
  - "grep def _pg_run|def _pg_rows|--set|archive_command=|_ARCHIVE_CMD in /home/manta/source/repos/manta/trading-data/test/unit/test_setup_backup.py"
  - "grep wal_disk_low|FLOOR|floor|pg_wal|FAIL  in /home/manta/source/repos/manta/trading-data/scripts/check_archive_health.sh"
  - "grep wal_disk_low|weekly_run|offsite_wal_stale|archive_wedged|ARCHIVE|growth|GROWTH|FLAGS in /home/manta/source/repos/manta/trading-data/test/integration/test_backup_health_live.py"
  - "grep lock|LOCK|WAL_WAIT|_row_counts|bookkeeping|md5|step_compare_production|step_hold in /home/manta/source/repos/manta/trading-data/test"
  - "list_files {test/unit/test_system_backup.py,test/unit/test_backup_clusters.py,test/kalshi_support,test/unit/test_cutover_234.py,deploy/cron.d/manta-trading-backup,.claude/settings.json,scripts/wal_segment_name.py,scripts/cutover_227_host.py} in /home/manta/source/repos/manta/trading-data"
  - "grep cron_main_pre227|PRE227|MAINTENANCE|CLUSTER_ROOT|def test_ in /home/manta/source/repos/manta/trading-data/test/unit/test_backup_clusters.py"
  - "list_files test/kalshi_support/**/*.py in /home/manta/source/repos/manta/trading-data"
  - "list_files {scripts/*.sh,deploy/*.sh,deploy/lib/*.sh} in /home/manta/source/repos/manta/trading-data"
  - "grep wal|WAL|archive|ARCHIVE|pg_wal|BACKUP-STALE|GROWTH|flag in /home/manta/source/repos/manta/trading-data"
  - "grep backup_prod|cron_weekly_backup|backup_metadata\\.sh|cron_nightly_metadata|offsite_sync|backup_health_cron|check_backup_health|growth_tsv|setup-backup\\.sh|render_cron in /home/manta/source/repos/manta/trading-data"
  - "grep hold_timer|release_timer|wait_for_pass_to_end|systemctl (restart|stop)|restart_serve_if_active in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep postgresql@17|pg_ctlcluster|systemctl restart postgresql|restart postgresql in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep system/|system\\b.*(0700|700|root)|ensure_dir .*system|restic.*(cache|repo)|0700|chmod 700|mode 700|RESTIC_REPO in /home/manta/source/repos/manta/trading-data/deploy"
sectionsInDocument: 22
sectionsCovered: 2
sectionsNotCovered:
  - "Task 0: Baseline (effort 1)"
  - "Task 1: Record the real WAL growth fixture (effort 2)"
  - "Task 2: Move shared cutover step types to `cutover_common.py` (effort 2)"
  - "Task 3: Shared libpq environment helper (effort 2)"
  - "Task 4: `backup_prod.sh` reads its own URL (effort 3)"
  - "Task 5: Metadata dump reads its own URL (effort 2)"
  - "Task 6: Offsite upload settings (effort 1)"
  - "Task 7: Rewrite `cron_weekly_backup.sh` (effort 4)"
  - "Task 8: Growth file and check (`scripts/growth_tsv.py`) (effort 4)"
  - "Task 9: `check_backup_health.sh` \u2014 stale and growth classes only (effort 3)"
  - "Task 10: `backup_health_cron.sh` \u2014 sampler and two flags (effort 3)"
  - "Task 11: Report the new flag everywhere the old one was reported (effort 2)"
  - "Task 12: Deploy files: setup, cron rendering, cron template (effort 3)"
  - "Task 13a: Remove WAL from the restore drill (effort 3)"
  - "Task 13b: Base-only comparison in the restore drill (effort 3)"
  - "Task 14: Delete the WAL-chain machinery and retired one-shots (effort 2)"
  - "Task 15a: Cutover script, Steps 1\u20134 (effort 3)"
  - "Task 15b: Cutover script, Steps 5\u20137 (effort 3)"
  - "Task 16: Final validation (effort 2)"
  - "Task 17: Runbooks (effort 2)"
effort: xhigh
turns: 70
promptTokens: 7256325
cachedTokens: 6967480
cacheWriteTokens: 288769
completionTokens: 206491
durationSeconds: 861.1
costUsd: 0.981539
costBasis: provider
runId: run-20261130-p5-e385f4ca
squadronVersion: 0.24.40
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "Task 13a renames `step_hold` without updating its only importer, and leaves the drill's step text describing removed behaviour"
    location: "scripts/drill_tick_restore.py:47"
  - id: F002
    severity: concern
    category: coverage
    summary: "Task 13a's test list misses a second caller of `write_scratch_conf`"
    location: "test/unit/test_drill_228_host.py:225"
  - id: F003
    severity: concern
    category: contract
    summary: "Task 12 keeps `--forbid-conf-line archive_command`, which the design removes, and does not record the deviation"
    location: "deploy/setup-backup.sh:234"
  - id: F004
    severity: concern
    category: contract
    summary: "Task 9's class table cannot classify the growth FAIL names it says are class `growth`"
    location: "scripts/check_backup_health.sh:201"
  - id: F005
    severity: concern
    category: coverage
    summary: "Task 9's FLAGS line change leaves existing assertions on the old shape, and only the new-shape tests are named"
    location: "test/unit/test_backup_health.py:281"
  - id: F006
    severity: concern
    category: coverage
    summary: "Task 11 replaces a fixture that two unnamed tests read and assert on"
    location: "test/unit/cli/commands/test_health_backup.py:79"
  - id: F007
    severity: concern
    category: verification
    summary: "Task 17's validation grep cannot find the section it asks to remove"
    location: "project-documents/user/runbooks/200-backup-and-restore.md:791"
  - id: F008
    severity: note
    category: existing-code
    summary: "Task 17 names WAL steps in `100-production-operations.md` that the file does not contain"
    location: "project-documents/user/runbooks/100-production-operations.md:357"
  - id: F009
    severity: concern
    category: scope
    summary: "The `#85` closure covers only the `trading_migrate` password, but the tick URL also went through argv"
    location: "scripts/backup_health_cron.sh:71"
  - id: F010
    severity: concern
    category: sequencing
    summary: "Step 3 restarts production PostgreSQL without holding or draining the passes the repo's cutovers hold first"
    location: "scripts/cutover_common.py:127"
  - id: F011
    severity: concern
    category: failure-state
    summary: "A same-day `.inprogress` left by a kill leaves no base for the week, and the reason for keeping it is not given"
    location: "scripts/backup_prod.sh:88"
  - id: F012
    severity: concern
    category: contract
    summary: "The baseline is the median of the windows that exist, not the design's median of seven"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:162"
  - id: F013
    severity: concern
    category: verification
    summary: "At R = 3 the 24-hour window clears the ratio only after 48/(k−1) hours, so the recorded-history test is marginal"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:165"
  - id: F014
    severity: concern
    category: verification
    summary: "The drill's before-base count will fail after any historical purchase, which the runbook shows happens routinely"
    location: "scripts/drill_228_steps.py:279"
  - id: F015
    severity: note
    category: scope
    summary: "Task 1's last bullet records a value that gates nothing"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:86"
  - id: F016
    severity: note
    category: contract
    summary: "`check_backup_health.sh` takes no URL, overriding the design's Changed section"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:45"
  - id: F017
    severity: note
    category: contract
    summary: "\"Stays up while growth is high\" is narrowed to about four to five days"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:52"
  - id: F018
    severity: note
    category: granularity
    summary: "Task 13a asks for `test_drill_228_lifecycle.py` updates that no removed name requires"
    location: "test/unit/test_drill_228_lifecycle.py:61"
  - id: F019
    severity: note
    category: granularity
    summary: "Task 9 rewrites the runbook alarm table that Task 17 then deletes"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:180"
  - id: F020
    severity: note
    category: proportionality
    summary: "File size is proportionate; two items are cut candidates"
    location: "project-documents/user/tasks/925-tasks.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md"
---

# Review: tasks — slice 925

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 13a renames `step_hold` without updating its only importer, and leaves the drill's step text describing removed behaviour

Task 13a renames `step_hold` to `step_read_production` (task line 236). `drill_tick_restore.py` imports `step_hold` (line 47) and lists it in `STEPS` (line 69). Line 234 covers only removing `step_switch` from that import and renumbering, so the 13a commit leaves `test/unit/test_drill_tick_restore.py` failing on import, against the "They pass" claim at line 238. The same file still prints removed behaviour: "both tick locks taken" (lines 67–68), "recovery reached step 2's segment" (line 79) and "locks held" (line 84). `CLEANUP_NUMBER = 8` (line 98) changes with the step count, and the module docstring of `scripts/drill_228_steps.py:3` still describes "make the restore point current". Name these, or state a rule that every step description and the cleanup number are updated.

### [CONCERN] Task 13a's test list misses a second caller of `write_scratch_conf`

Lines 238–239 name one test that calls `write_scratch_conf` without `wal`. `test_a_missing_production_setting_raises` (lines 225–229) passes `Path("/w")` as a fourth argument. After the signature change (line 235) it raises `TypeError` instead of the `DrillError` it expects, so the 13a commit fails. Name it, or state that every call site drops the `wal` argument.

### [CONCERN] Task 12 keeps `--forbid-conf-line archive_command`, which the design removes, and does not record the deviation

Line 213 says to "apply every setup bullet under the design's Removed section", and line 214 then says `--forbid-conf-line archive_command` is "unchanged". Design line 45 removes it. Keeping it is defensible, since a hand-written line would still override the empty value, but the Decisions block (lines 43–55) is where deviations are recorded and this one is not there. Record it as a decision, or apply the removal.

### [CONCERN] Task 9's class table cannot classify the growth FAIL names it says are class `growth`

`CHECK_CLASS` is an exact-key lookup and `UNLISTED_CLASS` is `stale` (line 201). Task 9 says `FAIL growth_*` lines are class `growth` (line 178) and that `CHECK_CLASS` "lists every name" (line 179). It does not say whether `growth_wal`, `growth_db_size`, `growth_root_fs`, `growth_data_fs` and `growth_uncheckable` are listed one by one or matched by prefix. The answer sets the array size that `test/unit/test_backup_health.py:537` pins, and the runbook rows checked at line 538. Without it, a growth FAIL falls through to `stale`, which breaks the case at line 182 ("a growth FAIL counts as growth").

### [CONCERN] Task 9's FLAGS line change leaves existing assertions on the old shape, and only the new-shape tests are named

Task 9 changes the summary to `FLAGS stale=<n> growth=<m>` (line 179). It names only "remove the archive cases" and "add … the FLAGS and FAILED line shapes" (line 182). These existing assertions are not archive cases, so the removal rule does not reach them: `TestStaleChecks` (lines 287, 297, 312, 330), `TestSummaryLine` (lines 356–365), `TestInnerPassThrough` (lines 142, 155), and `TestArguments` (line 132, `--stale-after`). The integration test also pins the old line at `test/integration/test_backup_health_live.py:59`. Add a rule that these move to the new shape.

### [CONCERN] Task 11 replaces a fixture that two unnamed tests read and assert on

Task 11 replaces `backup_stale_2026-10-18.txt` (line 208). `test_stale_body_names_only_its_class` (lines 79–87) asserts the old file's exact text. `test_2026_10_18_shape` (lines 207–219) combines that file with the archive fixture. Task 11's removal rule covers "archive cases" (line 207), and this second test is an archive-plus-stale case whose expected text changes. Name both.

### [CONCERN] Task 17's validation grep cannot find the section it asks to remove

Line 319 greps for lowercase `point-in-time`, case-sensitively. The heading to remove is `## Point-in-time recovery` (line 791), which the grep misses, so a clean result would still leave the section. The pattern also omits `pg_switch_wal` (200 lines 203–204; 210 line 204), `restore_command` (200 lines 675–713) and `dir-wal` (210 line 141). Add `-i` and those terms.

### [NOTE] Task 17 names WAL steps in `100-production-operations.md` that the file does not contain

Line 318 says to remove "the WAL archive, dir-wal, wal-acl and pg_switch_wal steps" from 210 and 100. File 100 has none of them. Its only archive-related text is the health-check line 357, which names `ARCHIVE-BROKEN` and is caught by Task 17's grep. Correct the claim so the implementer does not search for steps that are not there.

### [CONCERN] The `#85` closure covers only the `trading_migrate` password, but the tick URL also went through argv

Step 6 rotates `trading_migrate` only (task line 286), and the Task 7 commit body says the issue closes after that rotation (line 154). The tick cluster's `MT_TICK_MAINTENANCE_URL` took the same path. The health glue passes `--db-url "$DB_URL"` (`backup_health_cron.sh:71`). The weekly glue passes `--db-url` for both clusters (`scripts/cron_weekly_backup.sh:114`). The tick health job is rendered with `--url-key MT_TICK_MAINTENANCE_URL` (`test/unit/test_setup_backup.py:857`). The `tick_migrate` password was therefore exposed in the same processes. Rotate it in Step 6, or record why it is excluded and reword the closing claim.

### [CONCERN] Step 3 restarts production PostgreSQL without holding or draining the passes the repo's cutovers hold first

Task 15a Step 3 restarts `postgresql@17-main` and `postgresql@17-tick` (line 273). It does not mention pausing the `mt-*-pass` timers or waiting for in-flight passes. `cutover_common.py` provides `wait_for_pass_to_end` (line 93), `hold_timer` (line 127) and `release_timer` (line 139), and about 19 scripts under `scripts/` use these helpers or restart services. A restart mid-pass drops tick ingest and serve connections. Add the same hold and wait steps, or state why the restart is safe without them.

### [CONCERN] A same-day `.inprogress` left by a kill leaves no base for the week, and the reason for keeping it is not given

Task 7 removes older leftovers because the lock means no copy is running (line 145). The same line then keeps same-day leftovers, so the run fails until next Sunday. `backup_prod.sh` refuses any leftover (lines 88–93). The lock argument applies equally to same-day leftovers. The only reason I can see is a manual `backup_prod.sh` run outside the lock. If that is the reason, say so. Otherwise a Sunday kill during the copy means seven days without a fresh base and `BACKUP-STALE` for the whole week.

### [CONCERN] The baseline is the median of the windows that exist, not the design's median of seven

Design line 75 fixes the baseline as the median of the previous seven 24-hour windows. Task 8 (line 162) says "wherever both ends exist". The Decisions block records other narrowings (lines 51–55) but not this one. With three days of history the median is over two windows, which is a different statistic. Record it as a decision, or keep seven windows and report `WARN` until they exist.

### [CONCERN] At R = 3 the 24-hour window clears the ratio only after 48/(k−1) hours, so the recorded-history test is marginal

Let the rate after onset be k times the baseline rate r, with a baseline median of 24r. The 24-hour growth X hours after onset is r(24 + (k−1)X). It exceeds 3 × 24r only when X > 48/(k−1). A 3× step is first flagged at about 24 h, and a 2× step not within 48 h. Task 8's test allows 24 h 30 min, so it passes only for k ≳ 2.96. Task 1 records the raw ratio only as a note (line 86), and Task 8 stops as BLOCKED if the test fails, with no path forward. Decide now what happens if the raw step is below about 3×: a different R, a different window, or a changed criterion. The design's "about 3×" (design line 81) refers to compressed bytes, not raw LSN.

### [CONCERN] The drill's before-base count will fail after any historical purchase, which the runbook shows happens routinely

Task 13b's count compares rows older than the base start (line 247). Decisions line 49 accepts that a backfill of older rows written after the base makes the drill fail. Runbook 100 documents "Purchase slices (slices 304, 307)" (`100-production-operations.md:1238`), which add historical tick rows. The drill therefore fails in any quarter with a purchase after the newest base, and design line 106 is at risk each time. The plan defers this to the Phase 7 live drill. Decide before then whether the criterion means rows present at base time, using a write timestamp if the schema has one, or excludes purchased ranges.

### [NOTE] Task 1's last bullet records a value that gates nothing

The 24-hour raw-LSN ratio note is explicitly non-gating. Its only use is to explain a BLOCKED from Task 8. Drop it, or fold it into Task 8's BLOCKED text.

### [NOTE] `check_backup_health.sh` takes no URL, overriding the design's Changed section

This is declared in Decisions. Design line 66 and success criterion line 103 still say `check_backup_health.sh` takes `--env-file`/`--url-key` and that its argv is asserted. Task 16 reports the criterion as narrowed. Update the design in the same change so the two documents agree.

### [NOTE] "Stays up while growth is high" is narrowed to about four to five days

Declared at Decisions line 52. Design line 77 promises the flag "stays up while growth is high". Under a seven-window median, a sustained step is absorbed into the baseline in about four to five days and the flag clears. Task 17 covers this in the runbook. The PM should accept it explicitly.

### [NOTE] Task 13a asks for `test_drill_228_lifecycle.py` updates that no removed name requires

Line 238 says to update this file "for the removed step and no lock calls". Nothing in it references `WAL_WAIT`, `step_hold` or the tick advisory locks. Its `lock` fixture is the drill's own directory lock. Drop the file from the list, or say what changes.

### [NOTE] Task 9 rewrites the runbook alarm table that Task 17 then deletes

Line 180 rewrites runbook 200's alarm table so the table test passes at the Task 12 commit. Line 315 then removes the whole "If archiving breaks" section that holds it. The rewrite is needed only because `test/unit/test_backup_health.py:510–538` parses that table. Moving the section removal into Task 9 with the test change would avoid writing the table twice.

### [NOTE] File size is proportionate; two items are cut candidates

The file is 321 lines over 17 tasks. For a slice that deletes and rewrites this much, that is proportionate, and I found no task that should be split. The cut candidates are the Task 1 ratio note (line 86) and the Task 9 table rewrite (line 180).

### Run Digest

- Response length: 28289 chars
- Response is newline-free: no
- Tool calls made: 69
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 70
- Tokens — prompt / cached / cache write / completion / reasoning: 7256325 / 6967480 / 288769 / 206491 / not computed
- Duration: 861.1 s
- Cost: $0.98 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 20
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 20
- Finding-shaped matches — surviving validation: 20

## Resolution

1. Task 13a renames `step_hold` without updating its importer — fixed: Task 13a now imports `step_read_production` in `drill_tick_restore.py`, rewrites the three stale step texts, sets `CLEANUP_NUMBER` to the new step count, and rewrites both module docstrings.
2. Second `write_scratch_conf` caller — fixed: every call drops `wal`, and `test_a_missing_production_setting_raises` is named.
3. `--forbid-conf-line archive_command` kept against the design — fixed by following the design: Task 12 removes it, and Decisions records why it has no effect once archiving is off.
4. `CHECK_CLASS` cannot classify growth FAILs — fixed: exact-key table with `growth_wal`, `growth_db_size`, `growth_root_fs`, `growth_data_fs` and `growth_uncheckable` listed one by one.
5. Old FLAGS-shape assertions not named — fixed: Task 9 names `TestStaleChecks`, `TestSummaryLine`, `TestInnerPassThrough`, `TestArguments`, the removed archive classes and the live test's `archive_mode_off` case.
6. Replaced fixture read by unnamed tests — fixed: Task 11 names `test_stale_body_names_only_its_class` and `test_2026_10_18_shape` (which becomes a stale-plus-growth case).
7. Task 17 grep misses the section — fixed: `-i`, plus `pg_switch_wal`, `restore_command` and `dir-wal`.
8. Runbook 100 has no WAL steps — fixed: Task 17 says so and changes only its `ARCHIVE-BROKEN` health-check line.
9. #85 covers only `trading_migrate` — fixed: Step 6 rotates both maintenance passwords (per cluster row, per-cluster stamp), recorded in Decisions; the Task 7 commit body says #85 closes after both.
10. Step 3 restarts PostgreSQL without holding passes — fixed: Step 3 stops the active `mt-*-pass.timer` units, waits within a bound for every pass service to end, restarts, restarts `mt-serve`, and restores the timers on every exit path; tests added.
11. Same-day `.inprogress` blocks the week — fixed: under the weekly lock, all leftovers, today's included, are removed; a hand `backup_prod.sh` run takes the same lock (runbook 200 Step 2).
12. Baseline is the median of existing windows — recorded in Decisions: the design's three-day minimum cannot coexist with a strict seven-window median, so the median is over the windows that exist.
13. R = 3 marginal — resolved in Decisions with evidence: per-day segment counts are raw LSN and show k ≈ 4–7, so the jump flags 8–16 h after onset; Task 8's BLOCKED path says a ratio change is a design change.
14. Drill fails after any historical purchase — fixed: Task 13b compares row counts per `unit_id` for the units the restored database holds, skipping units superseded in production; the `backup_label` time bound and its nanosecond conversion are gone. Recorded in Decisions as a redefinition of the drill criterion.
15. Task 1 ratio note gates nothing — fixed: dropped; the value now appears only in Task 8's BLOCKED text.
16. `check_backup_health.sh` takes no URL vs the design — rejected for this change: it is recorded in Decisions and reported as narrowed in Task 16. Editing the reviewed design would reopen its review, and the instruction scopes this revision to the task file.
17. "Stays up" narrowed to four to five days — no change in the file (already in Decisions and Task 17's runbook text); raised to the PM for explicit acceptance.
18. `test_drill_228_lifecycle.py` needs no update — fixed: dropped from Task 13a's test list.
19. Alarm table written twice — fixed: Task 9 moves the table into a new "The alarms" section under Step 7 and deletes the rest of "If archiving breaks"; Task 17 no longer touches it.
20. File size proportionate; two cut candidates — applied both cuts (findings 15 and 19).
