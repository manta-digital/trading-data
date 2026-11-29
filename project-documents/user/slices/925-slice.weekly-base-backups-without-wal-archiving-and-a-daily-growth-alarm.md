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
dateUpdated: 20261129
status: not-started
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

- `archive_mode` goes to `off` on both clusters (set through `deploy/lib/pg_settings.sh` by `deploy/setup-backup.sh`, as today). `wal_level` stays `replica`: `pg_basebackup` needs it.
- Hourly WAL push cron entries (both clusters) in `deploy/cron.d/manta-trading-backup.cluster`.
- Scripts: `sync_wal_offsite.sh`, `prune_wal_archive.sh`, `reconcile_guards.sh`, `offsite_wal_orphans.sh`, `wal_segment_name.py`, `check_archive_health.sh`, and their unit tests (`test_wal_offsite.py`, `test_offsite_wal_orphans.py`, `test_wal_segment_name.py`, the WAL cases in `test_backup_scripts.py`, `test_backup_cron_glue.py`, `test_setup_backup.py`).
- The `ARCHIVE-BROKEN` flag class: `check_backup_health.sh` archive and `offsite_wal_stale` checks, `health_backup.py`'s archive class, the hook list in `scripts/claude_backup_alert.sh`.
- `RECONCILE-ARMED` and the armed reconcile mirror step.
- Local `/data/backup/wal` and `/data/backup/17-tick/wal` contents, and the `wal/` and `17-tick/wal/` prefixes on B2 (deleted by the cutover script, below).
- Historical one-shot scripts (`cutover_227_*`, `drill_228_scratch.py`) are records and stay; any of their tests that call a deleted script are deleted with it.

### Changed

- **`cron_weekly_backup.sh`** becomes: base backup → local verify (`pg_verifybackup`, as today) → offsite copy and checksum check (`offsite_sync.sh`, as today) → delete every offsite `base/<date>` other than the one just verified → delete every local base other than the one just verified → write `weekly-ok.stamp`. Deletion happens only after the new base is verified offsite, so a failed run leaves the previous base in place in both locations. Steady state: one base locally, one offsite (PM, 2026-10-21: keep the newest verified base only).
- **Upload settings.** `offsite_sync.sh` passes `--s3-upload-concurrency 16 --s3-chunk-size 64M`. Measured 2026-11-29: rclone's default (4 parts of 5 MiB) moved one 112 GiB file at about 20 Mbit on a 40 Mbit uplink. Values live once, in `offsite_sync.sh`.
- **Credentials off the command line** (issue #85). `cron_weekly_backup.sh` passes `--env-file` and `--url-key` to `backup_prod.sh`, which reads the URL itself with the shared `env_value` helper; the URL never appears in `argv`.
- **`check_backup_health.sh`** keeps the weekly and nightly staleness checks and the flag-file mechanics; it gains the growth check below. `BACKUP-STALE` stays the flag for staleness.
- **Runbook 200** loses Step 4 (enable WAL archiving), the WAL half of Step 5, and the point-in-time recovery section; the restore quick reference becomes "unpack the newest base and start".

### Added: daily growth alarm

Run by `backup_health_cron.sh` (every 30 minutes, already per cluster). When the newest sample in `<backup-root>/growth.tsv` is at least 24 hours old, it appends one row: UTC timestamp, WAL position (`pg_current_wal_lsn()`, which advances with or without archiving), database size, and used bytes of `/` and `/data`. It then compares the newest day's delta for each metric to the median of the previous seven daily deltas.

A metric is anomalous when its day delta exceeds `GROWTH_ANOMALY_RATIO` × the median **and** exceeds `GROWTH_ANOMALY_FLOOR_GIB`. The floor keeps small, noisy deltas from tripping it. Anomalies write `<backup-root>/GROWTH-ANOMALY` with one `FAIL` line per metric (metric, day delta, seven-day median). The flag clears on the first daily sample that is back under threshold.

`GROWTH-ANOMALY` joins the existing reporting paths: the flag list in `claude_backup_alert.sh` (shown in every Claude session) and a flag class in `health_backup.py` (a failed unit in `mt data health`, slice 924).

With fewer than three prior deltas, the check prints `WARN growth: insufficient history (n days)`, not a pass. Starting values: ratio 3, floor 5 GiB. Against the recorded history, 2026-11-21 (WAL day delta about 3× its median and about 80 GiB raw above the floor) would have flagged on its first sample, and the Chrome syslog growth on `/` (41 GB/day) would have flagged on day one. Both constants are defined once, in `check_backup_health.sh`'s constant block.

Out of scope: the cause of the 2026-11-20 WAL jump (the 5-minute and 15-minute cagg refreshes rewriting a compressed materialization chunk every run). That is a separate `fix:`; this slice only makes such a jump visible.

## Cutover

One root script, `scripts/cutover_925_no_wal_archive.sh`, run once by the PM (root is outside the narrow sudo grant). It is check-then-act and logs every action:

1. Refuse unless the newest base for each cluster is verified offsite (`rclone check --one-way` clean).
2. `deploy/setup-backup.sh` (renders the new cron file and sets `archive_mode=off`).
3. Restart `17/main` and `17/tick` (the setting needs a restart). Wait until each accepts connections.
4. Confirm `archive_mode` is `off` on both.
5. Delete local WAL archive contents for both clusters, the B2 `wal/` and `17-tick/wal/` prefixes, `RECONCILE-ARMED`, `ARCHIVE-BROKEN`, `wal-offsite.stamp`/`.lock`, and release the interim lock (below).
6. Run `backup_health_cron.sh` for both clusters and print the verdicts.

**Interim state (2026-11-29, before this slice).** The hourly WAL push was stopped by hand: a detached `flock` holds `/data/backup/wal-offsite.lock` (its PID is in `/data/backup/wal-offsite.HELD-BY-925`), so every hourly run logs `skipped: previous run active`. The 2026-11-29 base upload was restarted by hand with 16 parallel 64 MiB parts and logs to `/data/backup/base-offsite-925.log`. `BACKUP-STALE` stays raised until the cutover; that is expected.

## Success Criteria

- `archive_mode` is `off` on both clusters; no cron entry or script refers to WAL archiving or the WAL push.
- A weekly run on each cluster ends with exactly one base locally and one on B2, both checksum-verified, and `weekly-ok.stamp` written. A run killed mid-upload leaves the previous base in both places (unit test with stubbed rclone).
- No database URL in any backup process's `argv` (test asserts the rendered command lines; `Fixes #85`).
- Growth check unit tests on recorded real samples: the 2026-11-14 to 11-29 WAL history flags on 2026-11-21 and not before; a flat history never flags; fewer than three deltas gives `WARN`, never a pass; the flag clears when back under threshold.
- `GROWTH-ANOMALY` appears in a Claude session (hook) and as a failed check in `mt data health`.
- Restore drill: the tick cluster's weekly base restored into a scratch data directory on the test cluster, started, and a row count matched against production.
- Runbook 200 updated; `mt data health` clean on both clusters after cutover.
