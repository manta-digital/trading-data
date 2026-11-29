---
docType: review
layer: project
reviewType: slice
slice: weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm
targetKind: slice
rulesSource: project
conventionsSource: none
projectRules: []
project: trading-data
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md
aiModel: claude-opus-5-5
aiProfile: sdk
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: a3136aec92ce820975bcf55175b1045ca825f931
reviewedBlob: 7e597c14efa4bd428a2a7dcb4a7ff423574151e9
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 28
injected:
  - key: input
    path: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md"
    chars: 9647
    sha256: c8d3afbbcc9b77e094e8965dd1433b7b7d282a2c3249c13b325b3e5f24bf2160
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.foundation-cleanup.md"
    chars: 12809
    sha256: 4a51a659f4b7ed5327922525e3e1f20d157d41420029a05a60353f289dc83155
    whole: true
filesRead:
  - "scripts/cron_weekly_backup.sh"
  - "scripts/offsite_sync.sh"
  - "deploy/cron.d/manta-trading-backup.cluster"
  - "deploy/setup-backup.sh"
  - "scripts/backup_prod.sh"
  - "scripts/check_backup_health.sh"
  - "scripts/backup_health_cron.sh"
  - "scripts/claude_backup_alert.sh"
  - "deploy/lib/pg_settings.sh"
  - "src/manta_trading/cli/commands/health_backup.py"
  - "deploy/lib/render_cron.sh"
  - "project-documents/user/architecture/900-slices.foundation-cleanup.md"
searches:
  - "list_files {scripts,deploy}/**/*{backup,wal,reconcile,archive,offsite,cutover,drill,health,pg_settings}* in ."
  - "list_files tests/**/*{backup,wal,offsite,cutover,drill,health,reconcile,archive}* in ."
  - "list_files **/test_*{backup,wal,offsite,cutover_227,drill,health,setup}*.py in ."
  - "grep ARCHIVE-BROKEN|BACKUP-STALE|archive in /home/manta/source/repos/manta/trading-data/src"
  - "grep PUSH_SCHEDULE|interval|KEEP_DAYS|keep-days in /home/manta/source/repos/manta/trading-data/deploy/lib/render_cron.sh"
  - "grep sync_wal_offsite|prune_wal_archive|reconcile_guards|offsite_wal_orphans|wal_segment_name|check_archive_health in ."
  - "grep --db-url in ."
  - "grep db-url|DB_URL|psql|pg_dump in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep ^#+  in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks/200-backup-and-restore.md"
  - "grep (?i)wal|restore_command|RECONCILE|ARCHIVE-BROKEN in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks/200-backup-and-restore.md"
  - "grep (?i)wal|restore_command|archive in /home/manta/source/repos/manta/trading-data/scripts/drill_tick_restore.py"
  - "grep (?i)wal_dir|restore_command|pg_switch_wal|wal/ in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep (?i)quarterly|drill_tick_restore in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks/200-backup-and-restore.md"
  - "grep (?i)type *=|s3-|b2-|RCLONE_CONFIG|provider in /home/manta/source/repos/manta/trading-data/deploy"
  - "grep (?i)rclone config|type = |\\[b2\\]|s3-upload|hard-delete in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks/200-backup-and-restore.md"
  - "grep 925 in /home/manta/source/repos/manta/trading-data/project-documents/user/architecture/900-slices.foundation-cleanup.md"
sectionsInDocument: 9
sectionsCovered: 9
turns: 29
promptTokens: 929696
cachedTokens: 853031
cacheWriteTokens: 76633
completionTokens: 18620
durationSeconds: 193.2
costUsd: 1.157263
costBasis: provider
squadronVersion: 0.24.40
findings:
  - id: F001
    severity: fail
    category: integration
    summary: "The quarterly tick restore drill is live code that depends on WAL, not a historical one-shot"
    location: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:50"
  - id: F002
    severity: fail
    category: under-specification
    summary: "`setup-backup.sh` and `render_cron.sh` changes are unspecified, so cutover step 2 exits non-zero and `--check` never goes clean"
    location: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:44"
  - id: F003
    severity: concern
    category: error-handling
    summary: "Removing the archive class drops the \"cannot check counts as an alarm\" path"
    location: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:47"
  - id: F004
    severity: concern
    category: error-handling
    summary: "The `wal_disk_low` check is dropped along with `check_archive_health.sh`"
    location: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:46"
  - id: F005
    severity: concern
    category: integration
    summary: "The #85 criterion claims more than the design changes"
    location: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:56"
  - id: F006
    severity: concern
    category: testing
    summary: "The test inventory leaves out suites that the deletions break"
    location: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:46"
  - id: F007
    severity: concern
    category: under-specification
    summary: "The growth flag would clear on the next 30-minute run, not on the next daily sample"
    location: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:62-64"
  - id: F008
    severity: concern
    category: correctness
    summary: "Weekly base backups and missed days would trigger false growth alarms"
    location: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:62-68"
  - id: F009
    severity: concern
    category: nfr
    summary: "The \"within 24 hours\" requirement is not met in the worst case"
    location: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:32"
  - id: F010
    severity: concern
    category: state-sequences
    summary: "The \"newest base\" on B2 can be a partial upload; same-day reruns need a hand fix"
    location: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:54"
  - id: F011
    severity: concern
    category: operations
    summary: "The interim state and the cutover order are incomplete"
    location: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:74-83"
  - id: F012
    severity: note
    category: proportionality
    summary: "16 × 64 MiB per transfer means about 1 GiB of upload buffer per file"
    location: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:55"
  - id: F013
    severity: note
    category: alignment
    summary: "Maintenance-band constraints are respected"
    location: "project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md:20"
---

# Review: slice — slice 925

**Verdict:** CONCERNS
**Model:** claude-opus-5-5

## Findings

### [FAIL] The quarterly tick restore drill is live code that depends on WAL, not a historical one-shot

Line 50 calls `drill_228_scratch.py` a historical record that stays. In fact `scripts/drill_tick_restore.py:2-9` is the **quarterly** drill ("`trading_tick` restores from base + WAL"), and runbook 200 runs it on a schedule (runbook lines 737-741, 783). Its modules depend on the archive:
- `drill_228_steps.py:165-170` runs `pg_switch_wal()` and waits for `<segment>.zst` in `ctx.wal_dir`.
- `drill_228_scratch.py:40-83` writes a `restore_command` that reads the WAL directory.
- `drill_228_context.py:82` defines `wal_dir`.

Once `archive_mode=off` and the WAL directory is emptied, the "restore point" step (`drill_tick_restore.py:71`) can never pass. The design neither rewrites the drill to restore the base only nor retires it, and it does not list `test_drill_228_*` / `test_drill_tick_restore.py`. The new restore-drill criterion (line 92) also gives no mechanism. It matches "a row count against production", but production keeps changing after the base was taken, so the drill needs a fixed reference point such as the base's end LSN/time or a row count taken during the backup.

### [FAIL] `setup-backup.sh` and `render_cron.sh` changes are unspecified, so cutover step 2 exits non-zero and `--check` never goes clean

The design says only that `archive_mode` goes to `off` "as today". `deploy/setup-backup.sh` holds much more WAL machinery:
- `WAL_OFFSITE_INTERVAL_MIN` (l.52), passed as `--interval` to `render_cron.sh`, which derives `@PUSH_SCHEDULE@` and `@STALE_AFTER@` from it (`render_cron.sh:84-93`).
- `ARCHIVE_COMMAND_TEMPLATE` plus `--set archive_command` and `--forbid-conf-line archive_command` (l.62, 230-234).
- Creating the WAL directory and setting its ACL (l.213-220), and `KEEP_DAYS` (l.56).
- The `RECONCILE-ARMED` arm file, reported as `MISSING` and so counted as not-OK (l.238-242).
- `LIFECYCLE_PREFIXES=(base/ wal/)` (l.89).

Consequences as written:
1. `pg_settings.sh:90-99` reports `PENDING RESTART archive_command` whenever `archive_mode` is off and `archive_command` is still in the `--set` list. That is permanent, so `setup-backup.sh --check` fails forever.
2. Cutover step 2 (l.77) always exits 1, because `PENDING RESTART archive_mode` is counted as not-OK (`setup-backup.sh:162,301`) until the step-3 restart. The design does not say whether the cutover tolerates that.
3. After step 5 deletes `RECONCILE-ARMED`, every later setup run reports `MISSING arm-file`.
4. Success criterion l.87 ("no … script refers to WAL archiving") contradicts all of the above, and also the records kept under l.50.

The design needs to name the new `setup-backup.sh` items, the `render_cron.sh` arguments and placeholders, and the new cluster cron template lines (the current template, l.6 and l.9, passes `--wal-dir`, `--stamp`, `--stale-after`, `--flag ARCHIVE-BROKEN`, `--keep-days`, `--armed`). It also needs to say how the cutover reads setup's exit status.

### [CONCERN] Removing the archive class drops the "cannot check counts as an alarm" path

`backup_health_cron.sh:67-86` writes the archive flag when the URL is missing or the checker produced no `FLAGS` line. `check_backup_health.sh:65` maps unknown failures to `UNLISTED_CLASS=archive`. The design deletes the `ARCHIVE-BROKEN` class but does not say where `cannot_check`, `archive_uncheckable` and unlisted failures go. If nothing replaces it, an unreachable cluster or a crashed checker raises no flag, which breaks the architecture's "Explicit failure" principle (900-arch l.51). The design also does not define the replacement `FLAGS` line, which `backup_health_cron.sh:78` matches strictly against `^FLAGS archive=[0-9]* stale=[0-9]*$`, or a new class for growth.

### [CONCERN] The `wal_disk_low` check is dropped along with `check_archive_health.sh`

`check_backup_health.sh:11-14,106` delegates four checks to `check_archive_health.sh`, including `wal_disk_low` (pg_wal filesystem below a floor). That risk does not depend on archiving. A full pg_wal still stops the cluster, and the 2026-11-26 incident was a full disk. The design deletes the script without saying whether this check is kept, moved, or deliberately replaced by the growth alarm. A daily ratio check does not detect absolute low free space.

### [CONCERN] The #85 criterion claims more than the design changes

Line 56 changes only `cron_weekly_backup.sh` → `backup_prod.sh`. Line 89 requires "No database URL in any backup process's argv". Other paths still put the URL in argv:
- `cron_nightly_metadata.sh:51` → `backup_metadata.sh --db-url`
- `backup_metadata.sh:69,91` (`psql "$DB_URL"`, `pg_dump "$DB_URL"`)
- `backup_health_cron.sh:71` → `check_backup_health.sh --db-url`
- `backup_prod.sh:99,109`, which passes the URL itself to `psql` and `pg_basebackup -d`

The design does not say how the URL reaches libpq instead, for example through `PGPASSFILE`/`PGSERVICEFILE` or environment variables. The `--replication-host` rewrite (`cron_weekly_backup.sh:100-104`) also has to move into `backup_prod.sh`, and the design does not mention that.

### [CONCERN] The test inventory leaves out suites that the deletions break

These suites are not mentioned:
- `test/unit/test_backup_health.py` and `test/integration/test_backup_health_live.py`, which reference `check_archive_health`, `wal_segment_name` and the archive checks.
- `test/unit/cli/commands/test_health_backup.py`, which covers the archive class in `health_backup.py`.
- `test/unit/test_cutover_227.py` and the `drill_228`/`drill_tick_restore` tests.

`cutover_227_helpers.py` and `cutover_227_tick_backup.py` call deleted scripts, and l.50 only says "tests that call a deleted script are deleted". It does not say whether those scripts still import or run.

### [CONCERN] The growth flag would clear on the next 30-minute run, not on the next daily sample

A sample is appended once a day, but the cron runs every 30 minutes. `backup_health_cron.sh:101-116` (`set_flag`) removes a flag whenever its count is 0. Either the check re-evaluates the newest day's delta on every run (the design does not say so), or the flag disappears 30 minutes after being raised, which contradicts "clears on the first daily sample back under threshold". The design also does not say:
- which script appends to `growth.tsv` (`check_backup_health.sh` is documented as read-only apart from its canary, l.7-8);
- which script writes `GROWTH-ANOMALY`;
- that the flag needs a `detected:` line for `summarise_flag` (`health_backup.py:96-104`);
- the new `constants.py` name and `RootObservation` field that `read_root` needs (`health_backup.py:24-30,190-207`). The architecture's "No magic strings" rule applies here.

### [CONCERN] Weekly base backups and missed days would trigger false growth alarms

- **Base-backup spike.** `backup_prod.sh:96-106,134-138` puts `.inprogress` and an extracted verify tree of about the database's size on `/data`. A daily sample taken during or after the Sunday run, before the old base is deleted, gives a `/data` delta of tens to hundreds of GiB against a median of a few GiB. That passes ratio 3 and the 5 GiB floor every week.
- **Gaps.** A host down for N days produces one N-day delta compared with a one-day median. Deltas need normalising by elapsed time.
- **Shared filesystems.** `/` and `/data` are sampled under each cluster root, so one filesystem event raises two flags.
- **Failed sampling.** Nothing is specified for a failed `psql`/`df` sample (database down), for a row half-written when the process is killed, or for how a malformed row is skipped.

### [CONCERN] The "within 24 hours" requirement is not met in the worst case

Samples are taken about 24 h apart, and a rate that changes just after a sample produces a partial-day delta. The design's own example shows this: a jump on 11-20 flags on 11-21 (l.68). Worst-case detection is 24–48 h, plus up to 30 minutes of cron granularity. The design should either state the actual bound or sample more often, for example a rolling 24 h window evaluated every run.

### [CONCERN] The "newest base" on B2 can be a partial upload; same-day reruns need a hand fix

A run killed mid-upload leaves `base/<new>` partially on B2 next to the old verified base. The restore quick reference "unpack the newest base" (l.58) would pick the partial one. The design needs a marker for a verified offsite base, or restore guidance based on `rclone check`.

Rerunning the same day after a failure hits `backup_prod.sh:74-77` ("destination already exists"). With `--skip-base-backup` gone, there is no command to retry only the upload, so the state can only be resolved by someone editing files.

B2 is S3-type, and the bucket keeps a 30-day hide-to-delete lifecycle (`setup-backup.sh:89-90`). Purged bases and the deleted `wal/` prefixes therefore remain billed as hidden versions. If `wal/` leaves `LIFECYCLE_PREFIXES`, those versions are never removed. The design needs to say which.

### [CONCERN] The interim state and the cutover order are incomplete

- The interim lock holds only `/data/backup/wal-offsite.lock`. The 17/tick push (`17-tick/wal-offsite.lock`) is not mentioned.
- Until step 3, `archive_command` keeps filling `/data/backup/wal` with nothing pruning it, the same growth that caused the 521 GiB.
- The design does not order deployment of the new checkout against cutover. Cron runs scripts from `@CHECKOUT@`, so pulling the code before the cutover leaves the old cron file calling the deleted `sync_wal_offsite.sh` and passing removed arguments to the new `cron_weekly_backup.sh`.
- For re-running after a kill between steps 3 and 5, the design does not say whether the restart is skipped when `archive_mode` is already off.

### [NOTE] 16 × 64 MiB per transfer means about 1 GiB of upload buffer per file

rclone's default `--transfers 4` applies to `base.tar.gz`, `pg_wal.tar.gz` and `backup_manifest`, so up to about 3 GiB of RAM can be in use on the database host during an upload. This is acceptable, but worth stating.

### [NOTE] Maintenance-band constraints are respected

The backup tier is owned by this band (915/920/924), so changing its recovery contract is within the band. The growth alarm adds capability, but it matches the slice plan entry and a PM requirement. The design's change to 227's tick archiving is a contract change. The PM decided it, and the PM owns both bands. The architecture states no NFR for this path.

### Run Digest

- Response length: 14906 chars
- Response is newline-free: no
- Tool calls made: 28
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: backend default
- Turns: 29
- Tokens — prompt / cached / cache write / completion / reasoning: 929696 / 853031 / 76633 / 18620 / not computed
- Duration: 193.2 s
- Cost: $1.16 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 13
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 13
- Finding-shaped matches — surviving validation: 13
