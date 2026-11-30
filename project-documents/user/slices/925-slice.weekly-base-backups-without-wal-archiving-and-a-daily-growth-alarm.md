---
docType: slice-design
slice: weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm
project: trading-data
parent: user/architecture/900-slices.foundation-cleanup.md
dependencies:
- 920
- 924
- 227
interfaces: []
dateCreated: 20261129
dateUpdated: 20261130
status: complete
---

# Slice Design: Weekly Base Backups Without WAL Archiving, and a Daily Growth Alarm

## Overview

Turn off continuous WAL archiving on both clusters (`17/main`, `17/tick`). Backups become one self-contained weekly base backup per cluster (taken with `pg_basebackup -X stream`, which already carries the WAL it needs to restore), verified, copied to B2 and checked by checksum, plus the existing nightly metadata dump and nightly restic system backup. Everything that exists only to keep a continuous WAL chain alive is deleted. One new check is added: a daily growth alarm that flags any day on which WAL written, database size, or filesystem use grows far beyond its recent normal.

## Value

Most backup incidents this quarter were caused by the WAL chain itself, not by data loss risk:

- 2026-10-16 to 10-18: archive wedged for three days (slice 924).
- 2026-11-26: archive wedged again during the disk incident (Chrome syslog spam filling `/data` through timeshift).
- 2026-11-29: `/data/backup/wal` held 521 GiB; 127 GiB of it was waiting on a 40 Mbit uplink, most of it WAL older than the base backup taken that morning, which the weekly prune would have deleted after uploading it.

What WAL archiving buys is restoring to any second of the past week. Almost every byte in these databases can be fetched again from its provider (EODHD minute and daily bars, Databento ticks already purchased, Kalshi series/markets/events/trades/candles via Kalshi's REST and `/historical/*` endpoints) or derived from that data (every continuous aggregate). The small set of tables that cannot be re-fetched (the non-hypertable tables in `public`: instruments, splits, calendars and the like) is already dumped nightly by `backup_metadata.sh`. Second-level rewind is not worth the moving parts.

The growth alarm exists because each of those incidents was a rate that jumped and stayed high for days while every point-in-time check passed. The WAL rate tripled on 2026-11-20 (v0.28.0) from about 15 to about 46 GiB/day compressed and went unnoticed for nine days. The PM's requirement: abnormal growth is reported within 24 hours.

### What is given up

- **Point-in-time recovery.** Restore goes to the newest weekly base, not to an arbitrary moment. Recovering from a bad migration means restoring Sunday's base and re-fetching the week.
- **Up to 7 days of data on a total disk loss.** Re-fetch costs: EODHD minute bars for one week of the universe cost about one day of normal quota; Databento re-downloads of purchased data are free; Kalshi re-syncs through its own API.
- **An offsite copy of the current week.** B2 holds the last verified weekly base plus nightly metadata.

## Technical Scope

### Removed

- `archive_mode` goes to `off` on both clusters (set through `deploy/lib/pg_settings.sh` by `deploy/setup-backup.sh`). `wal_level` stays `replica`: `pg_basebackup` needs it.
- **`deploy/setup-backup.sh`** loses: `WAL_OFFSITE_INTERVAL_MIN` and the `--interval` it passes to `render_cron.sh`; `ARCHIVE_COMMAND_TEMPLATE`, the `--set archive_command` and `--forbid-conf-line archive_command` arguments (`archive_command` is set to `''` instead, so `pg_settings.sh` never reports it as pending); creation and ACL of the WAL directories; `KEEP_DAYS`; the `RECONCILE-ARMED` arm-file check; and `wal/` from `LIFECYCLE_PREFIXES`. The B2 lifecycle rules themselves are bucket settings and stay as they are, so hidden versions of the purged `wal/` prefixes expire on the existing 30-day rule.
- **`deploy/lib/render_cron.sh`** loses `--interval` and the `@PUSH_SCHEDULE@`/`@STALE_AFTER@` placeholders. **`deploy/cron.d/manta-trading-backup.cluster`** loses the hourly WAL push line (both clusters) and the `--wal-dir`, `--stamp`, `--stale-after`, `--flag ARCHIVE-BROKEN`, `--keep-days` and `--armed` arguments on the weekly line.
- Scripts: `sync_wal_offsite.sh`, `prune_wal_archive.sh`, `reconcile_guards.sh`, `offsite_wal_orphans.sh`, `wal_segment_name.py`, `check_archive_health.sh`.
- Tests deleted or cut down with them: `test_wal_offsite.py`, `test_offsite_wal_orphans.py`, `test_wal_segment_name.py`; the WAL cases in `test_backup_scripts.py`, `test_backup_cron_glue.py`, `test_setup_backup.py`, `test/unit/test_backup_health.py`, `test/integration/test_backup_health_live.py`, and `test/unit/cli/commands/test_health_backup.py`.
- The `ARCHIVE-BROKEN` flag class: `check_backup_health.sh` archive and `offsite_wal_stale` checks, `health_backup.py`'s archive class, the hook list in `scripts/claude_backup_alert.sh`. The `FLAGS` summary line becomes `FLAGS stale=N growth=N`, matched by `backup_health_cron.sh`.
- `RECONCILE-ARMED` and the armed reconcile mirror step.
- Local `/data/backup/wal` and `/data/backup/17-tick/wal` contents, and the `wal/` and `17-tick/wal/` prefixes on B2 (deleted by the cutover script, below).
- **Retired one-shots.** `cutover_227_helpers.py`, `cutover_227_tick_backup.py` and `test/unit/test_cutover_227.py` call deleted scripts and are deleted; git history is the record.

### Kept: disk-space check

`wal_disk_low` (the `pg_wal` filesystem below its floor) moves from `check_archive_health.sh` into `check_backup_health.sh` unchanged and reports under `BACKUP-STALE`. A full `pg_wal` stops the cluster whether or not archiving is on, and the growth alarm measures rates, not free space.

### Kept: uncheckable means alarm

What the archive class used to catch now goes to `BACKUP-STALE`: a missing database URL, a checker that prints no `FLAGS` line, and any unlisted failure (`UNLISTED_CLASS=stale`). An unreachable cluster or a crashed checker still raises a flag.

### Changed

- **`cron_weekly_backup.sh`** becomes: base backup → local verify (`pg_verifybackup`, as today) → offsite copy and checksum check (`offsite_sync.sh`, as today) → delete every offsite `base/<date>` other than the one just verified → delete every local base other than the one just verified → write `weekly-ok.stamp`. Deletion happens only after the new base is verified offsite, so a failed run leaves the previous base in place in both locations. Steady state: one base locally, one offsite (PM, 2026-10-21: keep the newest verified base only). After the checksum check passes, the run uploads an empty `base/<date>/OFFSITE-VERIFIED` marker. A restore uses the newest base that has the marker, so an upload killed partway is never picked. A same-day rerun whose local base already exists and passes `pg_verifybackup` skips straight to the offsite copy; one that fails verification stops, as `backup_prod.sh` does today.
- **Upload settings.** `offsite_sync.sh` passes `--s3-upload-concurrency 16 --s3-chunk-size 64M`. Measured 2026-11-29: rclone's default (4 parts of 5 MiB) moved one 112 GiB file at about 20 Mbit on a 40 Mbit uplink. Values live once, in `offsite_sync.sh`.
- **Credentials off the command line** (issue #85). The backup scripts that connect (`backup_prod.sh`, `backup_metadata.sh`) take `--env-file` and `--url-key` instead of `--db-url`. It reads the URL with the shared `env_value` helper and hands it to libpq through `PG*` environment variables (`PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, `PGDATABASE`) set by one shared helper. `psql`, `pg_dump` and `pg_basebackup` get no connection string in `argv`. The `--replication-host` rewrite moves from `cron_weekly_backup.sh` into `backup_prod.sh`. The `trading_migrate` password is rotated after the cutover (the cutover script does it).
- **`check_backup_health.sh`** keeps the weekly and nightly staleness checks and the flag-file mechanics; it gains the growth check below. `BACKUP-STALE` stays the flag for staleness.
- **Runbook 200** loses Step 4 (enable WAL archiving), the WAL half of Step 5, and the point-in-time recovery section; the restore quick reference becomes "unpack the newest base marked `OFFSITE-VERIFIED` and start".
- **Quarterly restore drill** (`drill_tick_restore.py` and its `drill_228_*` modules) becomes base-only. The `pg_switch_wal()` restore-point step and the `restore_command` are removed, along with `wal_dir` in `drill_228_context.py`. The drill unpacks the newest verified tick base into a scratch data directory on the test cluster and starts it. It then compares row counts per `unit_id`, for the units the restored database holds, with the same units on production, skipping units superseded since. A time bound would fail after any historical purchase, which adds old-dated rows. The `test_drill_228_*` and `test_drill_tick_restore.py` tests are updated to match.

### Added: daily growth alarm

`backup_health_cron.sh` (every 30 minutes, already per cluster) appends one sample per run to `<backup-root>/growth.tsv`: UTC timestamp, WAL position (`pg_current_wal_lsn()`, which advances with or without archiving), database size and, on the `17/main` root only, used bytes of `/` and of `/data` excluding the backup root. Sampling filesystems once avoids a double flag. Leaving out the backup root keeps the weekly base backup, which briefly doubles on disk, from flagging every Sunday. Rows older than nine days are dropped. `check_backup_health.sh` stays read-only: it reads the file and reports.

On every run the check takes, for each metric, the growth over the last 24 hours and compares it with the median of the previous seven 24-hour windows. Every value is scaled to a per-24-hour rate by elapsed time, so a gap in samples (host down) does not look like a spike. A metric is anomalous when its 24-hour growth exceeds `GROWTH_ANOMALY_RATIO` × the median **and** exceeds `GROWTH_ANOMALY_FLOOR_GIB`; the floor keeps small, noisy values from tripping it. Detection takes at most 24 hours plus one 30-minute run, which meets the 24-hour requirement.

`backup_health_cron.sh` writes `<backup-root>/GROWTH-ANOMALY` (a `detected:` line, then one `FAIL` line per metric: metric, 24-hour growth, seven-day median) through its existing `set_flag`. Because the check re-evaluates the rolling window on every run, the flag stays up while growth is high and clears on the first run back under threshold. A failed sample (database down, `df` failure) appends no row and prints `FAIL growth: sample failed`, which counts toward the flag. A malformed row is skipped with a `WARN`.

`GROWTH-ANOMALY` joins the existing reporting paths: the flag list in `claude_backup_alert.sh` (shown in every Claude session), and a flag class in `health_backup.py` (a failed unit in `mt data health`, slice 924). The flag name is defined once in `constants.py` and is read through a new `RootObservation` field.

With less than three days of history, the check prints `WARN growth: insufficient history (n days)`, not a pass. Starting values: ratio 3, floor 5 GiB. Against the recorded history, the 2026-11-20 WAL jump (about 3× its median and about 80 GiB raw above the floor) flags within 24 hours of starting. The Chrome syslog growth on `/` (41 GB/day) flags on day one. Both constants are defined once, in `check_backup_health.sh`'s constant block.

Out of scope: the cause of the 2026-11-20 WAL jump (the 5-minute and 15-minute cagg refreshes rewriting a compressed materialization chunk every run). That is a separate `fix:`; this slice only makes such a jump visible.

## Cutover

One root script, `scripts/cutover_925_no_wal_archive.sh`, run once by the PM (root is outside the narrow sudo grant). It runs from the new release's checkout, right after that release is deployed. Step 2 replaces the cron file, so the old cron file only stays live for the minutes between the deploy and this script. During that gap the old hourly push calls a deleted script and fails harmlessly; nothing else runs then. The script is check-then-act, logs every action, and can be rerun from any step:

1. Refuse unless the newest base for each cluster is verified offsite (`rclone check --one-way` clean).
2. `deploy/setup-backup.sh` renders the new cron file and sets `archive_mode=off`. Before the restart, its only acceptable non-OK lines are `PENDING RESTART archive_mode`; any other non-OK line stops the cutover.
3. Restart `17/main` and `17/tick`, skipping a cluster whose `archive_mode` is already `off`. Wait until each accepts connections.
4. Confirm `archive_mode` is `off` on both, and that `deploy/setup-backup.sh --check` exits 0.
5. Delete local WAL archive contents for both clusters, the B2 `wal/` and `17-tick/wal/` prefixes, `RECONCILE-ARMED`, `ARCHIVE-BROKEN`, `wal-offsite.stamp`/`.lock`, and release the interim lock (below).
6. Rotate the `trading_migrate` password and update it in the env file (issue #85).
7. Run `backup_health_cron.sh` for both clusters and print the verdicts.

**Interim state (2026-11-29, before this slice).** The hourly WAL push for `17/main` was stopped by hand: a detached `flock` holds `/data/backup/wal-offsite.lock` (its PID is in `/data/backup/wal-offsite.HELD-BY-925`), so every hourly run logs `skipped: previous run active`. The `17/tick` push keeps running: its archive is tiny, and its weekly run finished on 2026-11-29. Until the cutover, `17/main`'s `archive_command` keeps filling `/data/backup/wal` at about 46 GiB/day with no prune. On 2026-11-29 `/data` had 816 GiB free, about 17 days of headroom. The 2026-11-29 base upload was restarted by hand with 16 parallel 64 MiB parts and logs to `/data/backup/base-offsite-925.log`. `BACKUP-STALE` stays raised until the cutover; that is expected.

## Success Criteria

- `archive_mode` is `off` on both clusters; no cron entry refers to the WAL push, and `deploy/setup-backup.sh --check` exits 0.
- A weekly run on each cluster ends with exactly one base locally and one on B2, both checksum-verified, with the B2 one marked `OFFSITE-VERIFIED`, and `weekly-ok.stamp` written. A run killed mid-upload leaves the previous base in both places (unit test with stubbed rclone).
- No database URL in any backup process's `argv` (tests assert the command lines of `backup_prod.sh` and `backup_metadata.sh`; `check_backup_health.sh` no longer connects at all; `Fixes #85`).
- Growth check unit tests on recorded real samples: the 2026-11-14 to 11-29 WAL history flags within 24 hours of the 2026-11-20 jump and not before it; a flat history never flags; a multi-day gap in samples does not flag; a Sunday base backup does not flag; less than three days of history gives `WARN`, never a pass; the flag clears when back under threshold.
- `GROWTH-ANOMALY` appears in a Claude session (hook) and as a failed check in `mt data health`. A missing URL or a checker that prints no `FLAGS` line raises `BACKUP-STALE`.
- Restore drill: the tick cluster's newest verified base restored into a scratch data directory on the test cluster and started. Per-`unit_id` row counts for the units the base holds match production.
- Runbook 200 updated; `mt data health` clean on both clusters after cutover.

## Verification Walkthrough

Written at the end of Phase 6 (2026-11-30). Part A was run then, with the output
shown. Part B changes production and belongs to Phase 7: **it has not been run.**

Before the cutover, run Part A from a clone or worktree of the slice branch,
**never by checking the branch out in `~/source/repos/manta/trading-data`**:
`/etc/cron.d/manta-trading-backup` runs the scripts from that checkout, so a
branch checked out there changes production's backup jobs at once.

### Part A: without changing production

**A1. Tests.** `MT_TIMESCALE_TEST_URL` exported (from `.env`, quotes stripped).
Unit and integration files run separately.

```bash
bash -c 'shopt -s nullglob
uv run pytest -q test/unit/test_backup*.py test/unit/test_offsite*.py \
  test/unit/test_setup_backup.py test/unit/test_system_backup.py \
  test/unit/test_cutover_234.py test/unit/test_cutover_common.py \
  test/unit/test_cutover_925.py test/unit/test_drill*.py test/unit/test_pg_env.py \
  test/unit/test_weekly_backup.py test/unit/test_growth_tsv.py \
  test/unit/test_claude_backup_alert.py \
  test/unit/cli/commands/test_health_backup.py \
  test/unit/cli/commands/test_data_health.py
uv run pytest -q test/integration/data/test_drill_228_*.py \
  test/integration/data/test_backup_metadata.py'
```

Expected: `505 passed`, then `37 passed`. The whole unit tier gave `5972 passed,
5 skipped, 2 failed`; the two failures are
`test_cutover_267.py::TestVerifyMigrateTarget`, which also fail on `main` in a
shell that exports `MT_TIMESCALE_MAINTENANCE_URL`.

**A2. Shell lint.**

```bash
shellcheck scripts/*.sh deploy/*.sh deploy/lib/*.sh -f gcc | grep -v SC1091
```

Expected: no output.

**A3. The growth check on the recorded WAL history.**

```bash
F=test/unit/fixtures/growth/wal_main_2026-11-15_to_2026-11-29.tsv
W=$(mktemp -d)
for t in 2026-11-17T00:00:00Z 2026-11-21T13:30:00Z 2026-11-21T14:00:00Z \
         2026-11-25T13:00:00Z 2026-11-25T13:30:00Z; do
  awk -F'\t' -v t="$t" '/^#/ || $1 <= t' "$F" > "$W/upto.tsv"
  echo "== $t"
  scripts/growth_tsv.py check --file "$W/upto.tsv" --ratio 3 --floor-gib 5 \
    --min-history-days 3 | head -1
done
rm -rf "$W"
```

Expected first lines, in order:

```
WARN growth: insufficient history (1.6 days)
PASS growth: wal 24h 58.2 GiB
FAIL growth_wal: 24h 78.7 GiB, median 20.9 GiB (ratio 3, floor 5 GiB)
FAIL growth_wal: 24h 108.8 GiB, median 25.2 GiB (ratio 3, floor 5 GiB)
PASS growth: wal 24h 111.2 GiB
```

The jump (onset 2026-11-21T13:30Z) flags 30 minutes later and clears on
11-25T13:30Z, once the new rate is the week's median.

**A4. Nothing of the WAL chain is left, and no URL is on a command line.**

```bash
grep -rnE 'sync_wal_offsite|prune_wal_archive|reconcile_guards|offsite_wal_orphans|wal_segment_name|check_archive_health|cutover_227_helpers|cutover_227_tick_backup|ARCHIVE-BROKEN|RECONCILE-ARMED|BACKUP_ARCHIVE_FLAG|wal-offsite' \
  scripts src deploy test .claude --exclude-dir=__pycache__ | cut -d: -f1 | sort | uniq -c
grep -rn -- '--db-url' scripts/*.sh deploy
```

Expected files for the first command: `scripts/cutover_925_no_wal_archive.sh` and
its test (the cutover names what it removes), `test/unit/test_setup_backup.py`
(asserts a render names none of it) and
`test/unit/fixtures/cron_main_pre227.txt` (a historical capture). The second
prints nothing. The argv assertions themselves are in A1.

**A5. The new health check against production, read-only.** Only `SELECT`, `df`
and `du` touch production; every file it writes is in the scratch directory. A
raised scratch flag writes one `manta-backup` journal line.

```bash
S=$(mktemp -d); E=~/source/repos/manta/trading-data/.env
scripts/backup_health_cron.sh --env-file "$E" --url-key MT_TIMESCALE_MAINTENANCE_URL \
  --pgdata /var/lib/postgresql/17/main --system-stamp /data/backup/system-backup.stamp \
  --base-dir /data/backup/base --backup-root /data/backup --sample-filesystems \
  --growth-file "$S/growth.tsv" --stale-flag "$S/BACKUP-STALE" \
  --growth-flag "$S/GROWTH-ANOMALY" --log "$S/health.log"; echo "exit $?"
cat "$S/health.log" "$S/growth.tsv"; ls "$S"; rm -rf "$S"
```

Observed 2026-11-30 05:22 MST: exit 1; `WARN growth: insufficient history (0.0
days)`, `FAIL weekly_run_failed: …weekly-ok.stamp does not exist…`, `FLAGS
stale=1 growth=0`; one row with all four values; `BACKUP-STALE` present,
`GROWTH-ANOMALY` absent. After the first post-cutover weekly run, expect exit 0
and `FLAGS stale=0 growth=0`. For `17/tick` (key `MT_TICK_MAINTENANCE_URL`,
`--pgdata /data/postgresql/17/tick`, base and root under `/data/backup/17-tick`,
no `--sample-filesystems`): exit 0, `-` in both filesystem columns.

### Part B: Phase 7, on production (not yet run)

Run from the released checkout, in order.

| Step | Command | Expected |
|---|---|---|
| B1 cutover | `sudo scripts/cutover_925_no_wal_archive.sh --checkout "$PWD" --env-file "$PWD/.env" --backup-root /data/backup` | `PASS step 1` to `PASS step 7`, then `cutover 925 complete`; log in `/data/backup/cutover-925.log`. On a failure, fix it and rerun with `--from <step>` |
| B2 archiving off | `sudo deploy/setup-backup.sh --checkout "$PWD" --env-file "$PWD/.env" --backup-root /data/backup --check`; `grep -c sync_wal /etc/cron.d/manta-trading-backup` | exit 0 (`SUMMARY applied=0 not-ok=0`); `0` |
| B3 weekly run, each cluster | the weekly line of each `# cluster` block of `/etc/cron.d/manta-trading-backup`, as `manta` (or wait for Sunday) | `=== weekly backup done`; one directory under `base/`; `rclone lsf -R --files-only b2:<bucket>[/17-tick]/base/` shows one date, including `OFFSITE-VERIFIED`; `weekly-ok.stamp` is new |
| B4 health | `sudo mt-run data health` | both `backup <root>` rows pass; no flag files. Holds only after B3 |
| B5 restore drill | `uv run python scripts/drill_tick_restore.py` | report ends `PASS: archive, database, fallback` |
| B6 issue #85 | close it | after B1 step 6 rotated both passwords |

Until B1, `17/main`'s WAL archive grows with no prune (about 46 GiB a day, 810 GiB
free on 2026-11-30). Deploy and run B1 before the next Sunday weekly job,
2026-12-06 03:00, which is still the old job until the cutover replaces the cron
file.

### Caveats found during implementation

- **`argv` criterion, narrowed.** `check_backup_health.sh` takes no URL at all;
  the one connection in the health path is the sampler in `backup_health_cron.sh`.
- **Recorded history, narrowed.** It starts 2026-11-15 (older WAL had been
  pruned), and the jump is on 11-21, 13:30Z. A single 30-minute spike days
  earlier is why the onset is the first of two consecutive rows over three times
  the median.
- **A step of exactly 3x never flags** (the comparison is "exceeds"), and a rate
  that steps up and stays clears after about four days.
- **Interim lock.** `wal-offsite.HELD-BY-925` holds the PID of the `sleep` that
  `flock` runs, not of the `flock`. The cutover kills it only if it holds the lock
  open and it or its parent is a `flock` on that file, then requires the lock free.
- **Cutover step 2** also accepts `MISSING <cluster> lifecycle …` lines, which
  `setup-backup.sh` never counts. Step 7 accepts a health exit of 0 or 1.
- **Old password copies** outside the two rotated keys stop connecting: the
  retired `MT_PROOF_226_MAINTENANCE_URL` in this project's `.env`, and the
  maintenance URLs in the `trading-data-api` checkout's `.env`.
- **Drill.** A restore holding no rows fails. A job the base knows whose files
  arrived after the base is adopted whole and shows as a rebuild difference.
