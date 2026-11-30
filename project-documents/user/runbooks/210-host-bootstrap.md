---
docType: runbook
project: trading-data
parent: user/slices/920-slice.backup-hardening-and-host-bootstrap.md
relatedSlices: [913, 915, 916, 917, 919, 920, 227, 925]
host: <prod_host>
dateCreated: 20260906
dateUpdated: 20261130
status: complete
---

# Runbook — Host Bootstrap (slice 920)

From a bare Ubuntu 26.04 with PostgreSQL 17 + TimescaleDB to a host that is
production, backed up, and drift-free. Steps are ordered; each has a command
and the output that means it worked. Every `sudo` is its own step. No step
ends in an unspecified repair: if a step's output differs, stop and read the
script's report — the provisioning is check-then-act and re-runnable.

Layout assumed (manta9000's): login user `manta`; data disk mounted at
`/data`; backup root `/data/backup`; dev checkout
`~/source/repos/manta/trading-data` (the backup tier runs from it — see the
process-journal entry of 2026-09-06); production at `/opt/manta-trading`;
cluster `17/main`.

Set once per shell, used below:

```bash
CHECKOUT=~/source/repos/manta/trading-data
ENV=$CHECKOUT/.env
```

## Inputs a replacement host cannot derive

Fetch from the PM's password manager before starting. **Names only here,
never values.**

| Key | Goes in | Password-manager entry |
|---|---|---|
| `MT_BACKUP_S3_ENDPOINT`, `MT_BACKUP_S3_KEY_ID`, `MT_BACKUP_S3_APPLICATION_KEY`, `MT_BACKUP_S3_BUCKET` | `$ENV` | the B2 bucket-scoped key (also configured into rclone's `b2:` remote, Step 4) |
| `MT_BACKUP_RESTIC_PASSWORD` | `$ENV` — **not** `/etc/manta-trading.env` | "restic manta9000 system backup". Losing it loses every system backup; the copy inside the backup is useless without it |
| `MT_TIMESCALE_MAINTENANCE_URL` | `$ENV` | the DDL credential (913: never in `/etc`) |
| `MT_TIMESCALE_DB_URL`, `MT_EODHD_API_KEY`, Kalshi key id + PEM | `/etc/manta-trading.env`, `/etc/manta-trading/` | per runbook 100 and the README env table |

## Step 0 — Preconditions

```bash
lsb_release -ds                     # Ubuntu 26.04 …
pg_lsclusters                       # 17 main 5432 online postgres /var/lib/postgresql/17/main
findmnt -n -o SOURCE,FSTYPE /data   # a device line — /data is a mount, not a directory on /
```

PostgreSQL 17 and TimescaleDB at the pinned versions: runbook 400 Steps 1–3
(package repositories, pinned install, `apt-mark hold`). `pg_lsclusters`
must show the cluster **online** before Step 7, and `/data` must be mounted:
nothing stops an unmounted `/data` from taking backups onto the root disk.

## Step 1 — Packages (sudo)

```bash
sudo apt install -y git jq zstd rclone restic postgresql-client-17
restic version        # restic 0.18.1 … on Ubuntu 26.04; 0.16.4 on 24.04 (works with the repository)
rclone version | head -1   # rclone v1.75 or newer — v1.60 hangs on large B2 objects (runbook 200).
                           # Ubuntu 24.04's apt ships 1.60: install from https://rclone.org/install.sh instead
jq --version; zstd --version | head -1
curl -LsSf https://astral.sh/uv/install.sh | sh && uv --version
```

`setup-backup.sh` step 1 installs restic itself if absent; installing it
here just makes that item `OK` on the first run.

## Step 2 — Dev checkout

```bash
git clone https://github.com/manta-digital/trading-data.git "$CHECKOUT"
cd "$CHECKOUT" && uv sync --extra dev && .venv/bin/mt --version   # prints the version
```

## Step 3 — `.env` (values from the password manager)

```bash
cp "$CHECKOUT/.env_sample" "$ENV" && chmod 600 "$ENV"
# edit $ENV: fill the keys from the table above
grep -c '^MT_BACKUP_' "$ENV"                                    # 5
grep -o '^MT_BACKUP_RESTIC_PASSWORD=' "$ENV"                     # the name prints; the value never does
MAINT=$(grep '^MT_TIMESCALE_MAINTENANCE_URL' "$ENV" | sed 's/^[^=]*=//' | tr -d '"')
psql "$MAINT" -Atc "select 1"                                    # 1
```

The URL must be reachable **from this host** (the half-hourly health check
runs here): a `pg_hba.conf` that admits the role only from another machine's
address fails with `no pg_hba.conf entry for host …` — use `127.0.0.1` (the
default `pg_hba` admits it) or add a line. Found on hammerhead 2026-09-07.

Never `source .env` (a `$` in a password gets shell-expanded); every script
greps its keys out, as above.

## Step 4 — rclone remote `b2:`

```bash
rclone config      # new remote, name: b2, type: s3, provider Other, the bucket-scoped
                   # key id + application key and the endpoint (block in runbook 200 Step 5)
BUCKET=$(grep '^MT_BACKUP_S3_BUCKET' "$ENV" | sed 's/^[^=]*=//' | tr -d '"')
rclone lsf "b2:$BUCKET/"     # 17-tick/  base/  metadata/  system/
```

## Step 5 — Production install (sudo; runbook 100)

```bash
sudo "$CHECKOUT/deploy/install-production.sh" --ref <release-tag>
# … "Install complete. NOTHING HAS BEEN ENABLED …"
sudoedit /etc/manta-trading.env      # fill per runbook 100 (no maintenance URL, no backup keys here)
```

Cutover of the acquisition units is runbook 100's, and separate. Use a tag
(GitHub issue #21: a branch name resolves the stale local branch).

## Step 6 — Restore the database (rebuild only)

Runbook 200, Step 6: pull the newest base marked `OFFSITE-VERIFIED` from B2,
unpack it and start; its quick reference gives the order. Skip on a host that
keeps its cluster. Expected at the end: `pg_lsclusters` online, and `psql
"$MAINT" -Atc "select count(*) from pg_stat_user_tables"` is non-zero.

## Step 7 — Provision the backup tier (sudo; the one script)

```bash
sudo -v
sudo "$CHECKOUT/deploy/setup-backup.sh" --checkout "$CHECKOUT" --env-file "$ENV" --backup-root /data/backup
```

`--backup-root` is the host root (restic stamp, log, lock, `system/`). The
clusters come from `deploy/backup-clusters.conf` (slice 227): `17/main`
backs up under `/data/backup`, `17/tick` under `/data/backup/17-tick`. Every
row must already be a cluster `pg_lsclusters` lists, or the script stops
before changing anything (`cluster 17/tick is in … but not in pg_lsclusters`):
on a rebuilt host run `sudo scripts/provision_tick_cluster.sh` first.

Read the report. Per-cluster items carry the cluster name
(`17/tick dir-base`); host items do not. First run on a bare host: `APPLIED`
for `dir-system`; per cluster `dir-root`, `dir-base`, `dir-metadata` (each with
its `-owner-mode` item) and three PostgreSQL settings (`archive_mode` off, an
empty archive command, `wal_compression` zstd); then `cron.d`, the
timeshift keys (if timeshift is installed) and `restic-repo`; then `SUMMARY
applied=<n> not-ok=<m>`. The lines that may be not-OK:

| Line | Meaning |
|---|---|
| `PENDING RESTART <cluster> archive_mode` | the cluster was archiving WAL (a rebuilt host that brought old settings); Step 8 |
| `MISSING timeshift-config /etc/timeshift/timeshift.json` | only on a host without timeshift (see the Timeshift section) |
| `DRIFT user-crontab still runs: …` | only if 915-era crontab lines exist; Step 9 |

Settings are applied with `ALTER SYSTEM` on the first run even when the value
already matches, so that they are persisted in `postgresql.auto.conf`. Run the
script a second time: **`SUMMARY applied=0`** — nothing changes on a re-run.
Anything else in either report is investigated before continuing.

## Step 8 — Restart PostgreSQL, only if reported (sudo)

Only when Step 7 printed `PENDING RESTART 17/main archive_mode` (for
`PENDING RESTART 17/tick archive_mode`, restart `postgresql@17-tick` instead;
no timers write to it):

```bash
sudo systemctl stop mt-daily-pass.timer mt-minute-pass.timer mt-kalshi-pass.timer   # runbook 100: pause acquisition
sudo systemctl restart postgresql@17-main
sudo -u postgres psql -Atc "select setting from pg_settings where name='archive_mode'"   # off
sudo systemctl start mt-daily-pass.timer mt-minute-pass.timer mt-kalshi-pass.timer
```

## Step 9 — Remove leftover crontab lines

Only when Step 7 reported `DRIFT user-crontab`:

```bash
crontab -e     # delete every line that invokes trading-data/scripts/ (the 915-era backup entries); keep "@reboot rclone mount"
crontab -l | grep -c 'trading-data/scripts'   # 0
```

## Step 10 — `--check` green

```bash
sudo "$CHECKOUT/deploy/setup-backup.sh" --checkout "$CHECKOUT" --env-file "$ENV" --backup-root /data/backup --check
```

Every line `OK` except `MISSING <cluster> lifecycle …` (a B2 console rule to
add; never counted in the exit code, runbook 200 Step 7) and, on a host without
timeshift, `MISSING timeshift-config`, which alone makes the exit code 1.
Anything else is drift to fix and re-check.

## Step 11 — First restic snapshot (sudo)

Copy the `0 4 * * *` line's arguments from `cat /etc/cron.d/manta-trading-backup`:

```bash
sudo "$CHECKOUT/scripts/cron_system_backup.sh" --env-file "$ENV" --repo-prefix system --exclude-file "$CHECKOUT/deploy/restic-excludes.txt" --stamp /data/backup/system-backup.stamp --log /data/backup/system-backup.log --lock /data/backup/system-backup.lock
# === system backup done: <timestamp> ===
sudo "$CHECKOUT/deploy/lib/restic_repo.sh" --env-file "$ENV" --prefix system run -- snapshots    # one snapshot row
ls -la /data/backup/system-backup.stamp
```

First snapshot on manta9000: ~108 GB of home plus `/etc`, `/root`, crontabs
(measured 2026-09-06, `du` with the exclude file; the true `--dry-run`
number is in runbook 200's drill record once taken).

## Step 12 — First base backups and a clean health check

Take each cluster's first base now: copy the weekly line (`0 3 * * 0` for
`17/main`, `30 2 * * 0` for `17/tick`) from
`cat /etc/cron.d/manta-trading-backup` and run it as `manta`. It ends with
`=== weekly backup done: <timestamp> ===`.

Then copy each `*/30` line's arguments and run it as `manta`, or wait for the
next half hour:

```bash
tail -1 /data/backup/backup-health.log        # … FLAGS stale=0 growth=0
find /data/backup -maxdepth 2 \( -name BACKUP-STALE -o -name GROWTH-ANOMALY \)    # nothing
```

For the first three days the line also reads `WARN growth: insufficient history`,
which raises nothing (runbook 200, "The growth alarm").

## Timeshift (the OS rollback layer only)

- Snapshots live on `/data` (`backup_device_uuid` in
  `/etc/timeshift/timeshift.json`), the same device as the backups: each is
  ~35 GB, so the count is a disk-space term. `count_weekly` is 2 (PM:
  "1–2 local snapshots"; it was 3).
- Excludes, exactly as measured on manta9000: `/home/manta/**`,
  `/var/lib/postgresql/**`, `/var/lib/libvirt/**`, `/root/**`, `/var/log/**`
  (added after the 2026-11-29 incident: a log spam made each snapshot ~440 GB).
  What timeshift excludes is restic's or PostgreSQL's job, or not worth
  restoring. **History:**
  `/home/manta/**` was an *include* until 2026-09-03 and made snapshots
  ~570 GB; do not "fix" it back.
- `setup-backup.sh` step 5 merges only the managed keys (`schedule_*`,
  `count_weekly`, `exclude`) with `jq`; it never touches the device UUID,
  `snapshot_size`, or `snapshot_count`, and prints
  `INFO timeshift-device-uuid <uuid>` so a replacement host's operator can
  confirm it points at the right disk.
- **A host without timeshift** (hammerhead, measured 2026-09-05): step 5
  reports `MISSING timeshift-config /etc/timeshift/timeshift.json` and never
  creates the file — the script cannot know the device UUID. To add
  timeshift: `sudo apt install timeshift`, run `sudo timeshift --list` once
  (it writes the file with the device it picks; select `/data`'s device in
  `timeshift-gtk` or with `--snapshot-device`), then re-run Step 7 to merge
  the managed keys.

## What restic holds, and what it leaves out

Include set (constants in `scripts/cron_system_backup.sh`): `/etc`, `/root`,
`/var/spool/cron/crontabs`, `/home/manta`, `/data/tick-archive` (slice 223:
purchased tick files). Excludes: `deploy/restic-excludes.txt` (Trash, Steam, caches, uv, `.vscode`, the FUSE
drive mounts, `**/.venv`, `**/node_modules`, and `/home/manta/ai` — PM
decision 2026-09-06; `/home/manta/Pictures` is **included** by the same
decision; and `/data/tick-archive/**/*.partial`, unfinished copies). Encryption is what makes include-by-default safe: home holds
`~/.ssh` and `.env`, and B2 only ever sees ciphertext.

## Acceptance test record (history: slice 920, 2026-09-07)

**History.** This run predates slice 925: its step numbers, its WAL archive
items and its health summary no longer exist.

Filled in by the run from clean state on hammerhead (PM go) or a fresh VM,
following the backup sections of this runbook verbatim with a throwaway
`--backup-root` and a scratch restic prefix, then torn down. Every deviation
found is a runbook bug, fixed here.

| Field | Value |
|---|---|
| Host, date | hammerhead (192.168.1.143), Ubuntu **24.04.4** (not 26.04), PostgreSQL 17 test cluster, no `/data` mount, no timeshift, no restic/rclone before; 2026-09-07 10:02 local |
| How | `~/accept-920/accept.sh` (the root steps of this runbook as one script, run once by the PM with sudo; log in `~/accept-920/accept.log`), throwaway `--backup-root /srv/backup-accept-920`, `--restic-prefix system-accept-920`, env file with the S3 keys + restic password + a DB URL for the local test cluster |
| Step 7 first run | 6 s. `APPLIED`: `dir-base`, `dir-wal`, `dir-metadata`, `dir-system`, `wal-dir-owner-mode`, `wal-acl-manta`, `archive_mode`, `archive_command`, `wal_compression`, `cron.d`, `restic-repo` (11); not-OK: `PENDING RESTART archive_mode`, `DRIFT archive_mode source '(none)'`, `MISSING timeshift-config`, `MISSING arm-file`, plus two runbook bugs below |
| Step 7 second run | 2 s. `applied=2` — `archive_command` showed `(disabled)` before the restart and was re-applied (script bug, fixed: now `PENDING RESTART`) |
| Expected `MISSING` on this host | `timeshift-config` (no timeshift — the script did **not** create the file), `arm-file` |
| Step 11 | `pg_switch_wal()` after the restart: `00000001000000130000003F.zst` (380 KB) landed within 6 s, no `.tmp` |
| Step 10 `--check` after the restart | every item `OK` except the two expected `MISSING` (and the crontab bug below); no `PENDING RESTART` |
| Step 13 | `PASS archive healthy (mode=on, unarchived_bytes=96)`, `FLAGS archive=0 stale=3` — the three stale checks are inherent to a host that has never pushed, run restic, or taken a base |
| Restart of the test cluster needed? | yes, once (archive_mode off → on), plus once at teardown |
| Runbook fixes made during the run | (1) 24.04 apt versions: restic 0.16.4 (works), rclone 1.60 (install from rclone.org — Step 1 amended); (2) the env DB URL must be reachable from the host itself — `pg_hba` refused the test role from its own address; Step 3 amended; (3) `crontab -l -u <user>` with no crontab was reported `MISSING user-crontab` — script fixed to treat "no crontab for" as clean; (4) `(disabled)` archive_command pre-restart re-applied every run — script fixed. Also: rclone `b2:` remote (Step 4) was not configured, so the hourly push would fail here — acceptable for a throwaway run, noted |
| Teardown verified (`pg_lsclusters`, settings reset, cron.d gone, archive root gone, restic prefix deleted) | 2026-09-07 10:08 (`teardown.sh`, 9 s): `archive_mode=off`, `archive_command=(disabled)`, `wal_compression=off`, cluster online, cron.d and `/srv/backup-accept-920` gone, restic removed; `b2:…/system-accept-920` purged and the env file removed from the host |
