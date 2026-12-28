---
docType: runbook
project: trading-data
parent: user/slices/915-slice.backup-and-restore-procedures.md
relatedSlices: [913, 915, 920, 223, 227, 228, 925]
host: <prod_host>
dateCreated: 20260816
dateUpdated: 20261130
status: current
---

# Runbook — Backup and Restore (slices 915, 920, 227, 228, 925)

Run every step **on the prod host, from the prod checkout**
(`~/source/repos/manta/trading-data`). Steps are ordered; each is standalone.

Set this once per shell — every step below uses it:

```bash
cd ~/source/repos/manta/trading-data
MAINT=$(grep '^MT_TIMESCALE_MAINTENANCE_URL' .env | sed 's/^[^=]*=//' | tr -d '"')
```

**Never `source .env`** — a `$` in a password gets shell-expanded and silently
mangles the credential. Always `grep` it out like the line above.

## What the backups are

| Tier | When | Where it ends up |
|---|---|---|
| Base backup of each cluster (`pg_basebackup -Xs`, verified) | weekly, Sunday | one local, one on B2 |
| Metadata dump of each cluster (the tables with no external source) | nightly | local and B2 |
| System backup (restic: `/etc`, `/root`, crontabs, home, the tick archive) | nightly | B2 |

A base carries the WAL it needs, so it restores on its own. There is no
continuous WAL archive (removed by slice 925).

**What is given up** (slice 925 design, "Value"):

- **Restoring to a chosen moment.** A restore goes to the newest weekly base,
  and no further. Recovering from a bad migration means restoring Sunday's base
  and re-fetching the week.
- **Up to 7 days of data on a total disk loss.** Almost everything can be
  fetched again from its provider or derived: the minute pass loads a week of
  sessions from Alpaca's trades in about a day, purchased Databento data
  downloads again for free, Kalshi re-syncs through its API. The tables that
  cannot be re-fetched are in the nightly metadata dump.
- **An offsite copy of the current week.** B2 holds the last verified weekly
  base and the nightly metadata.

## Where things live

| Thing | Path / value |
|---|---|
| `PGDATA` | `/var/lib/postgresql/17/main` on `/dev/nvme0n1p2` (`/`) |
| Backup target | `/data` on `/dev/nvme1n1p1` — **separate physical device** |
| `pg_verifybackup` | `/usr/lib/postgresql/17/bin/pg_verifybackup` — **no `/usr/bin` wrapper** |
| Base backups | `/data/backup/base/<date>`; the B2 copy that passed its checksum check holds an empty `OFFSITE-VERIFIED` file |
| Metadata dumps | `/data/backup/metadata`. They leave out the bar tables, and `minute_stage_bars` and `minute_stage_symbols`, the minute pass's staging (slice 180). After any restore both are empty (a base does not hold their rows either), and the pass pulls the unfinished sessions again |
| Per cluster root | `base.log`, `metadata.log`, `backup-health.log`, `weekly-ok.stamp`, `weekly.lock`, `growth.tsv`, the flags `BACKUP-STALE` and `GROWTH-ANOMALY` |
| Cluster table (slice 227) | `deploy/backup-clusters.conf`: one row per backed-up cluster (env key, backup root, B2 sub-prefix, replication host, metadata and weekly schedules); read by `setup-backup.sh`, the cron render, the 925 cutover and the restore drill |
| Tick cluster `17/tick` (slices 226, 227) | data `/data/postgresql/17/tick` (port 5433); backups `/data/backup/17-tick/{base,metadata}` with its own logs, stamps and flags; offsite `b2:$BUCKET/17-tick/{base,metadata}`; URL `MT_TICK_MAINTENANCE_URL` (`tick_migrate`, REPLICATION) |
| Tick archive (slice 223) | `/data/tick-archive` (`MT_TICK_ARCHIVE_DIR`): purchased Databento batch files, `<job_id>/<file>`; in the nightly restic backup |
| Replication | `17/main` admits it from **localhost only** — backups run on this host |
| Backup scripts | `scripts/backup_prod.sh` and `scripts/backup_metadata.sh` — each requires `--env-file`, `--url-key` and `--dest`; neither takes a URL on the command line or reads one from the environment |

`/data` is owned by `manta`, so backup directories and the backups themselves
need **no sudo**.

**The `$MAINT` URL points at `192.168.1.144`, but replication connections are
only admitted from localhost** — `backup_prod.sh --replication-host 127.0.0.1`
replaces the host. Verified 2026-08-16: `IDENTIFY_SYSTEM` succeeds via
`127.0.0.1` and is refused via the LAN address.

---

## Step 1 — Grant REPLICATION (DONE 2026-08-16; no restart)

`pg_basebackup` needs the REPLICATION role attribute. `GRANT postgres TO
trading_migrate` does not confer it.

The artifact must be applied **as a superuser** (its own header says so):
altering role attributes is beyond the maintenance role. The maintenance
credential's `postgres` membership covers it via `SET ROLE` — no sudo, no
superuser URL:

```bash
git pull
psql "$MAINT" -v ON_ERROR_STOP=1 -v with_replication=1 \
  -c "SET ROLE postgres;" -f scripts/provision_roles.sql
psql "$MAINT" -c "SELECT rolname, rolreplication FROM pg_roles WHERE rolname='trading_migrate';"
```

Expect `rolreplication | t`. Idempotent — safe to re-run.

`-v with_replication=1` is required: the grant is opt-in, because only a role
holding REPLICATION may set it (so an unguarded ALTER aborts the artifact for
every non-superuser executor), and because roles are cluster-wide — a throwaway
test role given REPLICATION could stream production WAL. Without the flag the
artifact prints that it skipped the grant and `rolreplication` stays `f`.

**Applied 2026-08-16**: ran twice, both exit 0, second run emitted no `ALTER
ROLE` (guard held). `trading_migrate` is `rolreplication=t`, still
`rolsuper=f`. Replication connection tested both ways (see above).

---

## Step 2 — Take a base backup (live; daemon stays up)

The weekly job (Step 7) does this and everything after it. To take only a base
by hand, use the wrapper under the weekly job's lock, so it cannot overlap a
scheduled run:

```bash
mkdir -p /data/backup/base
flock -n /data/backup/weekly.lock ./scripts/backup_prod.sh \
  --env-file .env --url-key MT_TIMESCALE_MAINTENANCE_URL \
  --replication-host 127.0.0.1 \
  --dest /data/backup/base/$(date +%Y%m%d)
```

For the tick cluster: lock `/data/backup/17-tick/weekly.lock`, key
`MT_TICK_MAINTENANCE_URL`, no `--replication-host`, destination under
`/data/backup/17-tick/base/`. If `flock` exits 1 and the script printed
nothing, another run holds the lock.

The script hands the URL to libpq in `PG*` variables, streams WAL during the
copy (`-Xs`, what makes a live backup consistent), and verifies with
`pg_verifybackup` by **extracting to a sibling scratch directory first**
(PostgreSQL 17 verifies plain format only). The destination appears only once
verification passes. A failed copy removes its partial, and so does a completed
copy that fails verification. Before copying it checks that the disk has room
for the dump plus the extracted tree (twice the databases' size).

If `--dest` already exists it is verified the same way and no new backup is
taken (`existing base verified: …`). A failed verification leaves the directory
for inspection.

A directory named `*.inprogress` or `*.verify` is a running or killed run,
never a restorable backup. The next weekly run removes them.

---

## Step 3 — Metadata dump (small, fast, run nightly later)

These are the tables with no external source — losing them forces a mass
re-pull. This is what the 2026-08-04 incident destroyed.

```bash
./scripts/backup_metadata.sh --env-file .env --url-key MT_TIMESCALE_MAINTENANCE_URL \
  --dest /data/backup/metadata
```

The table list is derived from the catalog at run time, so a table added by a
future migration is picked up without editing anything; `daemon_heartbeat` is
deliberately excluded as runtime state. The script refuses to produce an
empty dump (wrong-database guard).

**First prod run 2026-08-16**: 12 tables, 1.3 s, 4.6 MB
(`meta-20260816T213743.dump`). Restore-proven the same day: `pg_restore` into
a throwaway database, exact `count(*)` matched source on all 12 tables.

---

Step 4 (continuous WAL archiving) was removed by slice 925. The later step
numbers are unchanged so that references to them stay valid.

---

## Step 5 — Offsite to B2

Credentials are the four `MT_BACKUP_S3_*` keys in this host's `.env`. Use a
**bucket-scoped** application key, never the account master key. `rclone` must be
v1.75 or newer (v1.60 hangs on large objects).

Configure the remote once (`rclone config`, or write `~/.config/rclone/rclone.conf`):

```
[b2]
type = s3
provider = Other
access_key_id = <MT_BACKUP_S3_KEY_ID>
secret_access_key = <MT_BACKUP_S3_APPLICATION_KEY>
endpoint = <MT_BACKUP_S3_ENDPOINT>
```

`scripts/offsite_sync.sh` pushes a directory and verifies it **by checksum** — a
clean exit from `sync` alone is not evidence. It sets the upload part count and
size (rclone's defaults used about half the uplink on a 112 GiB file). To push a
base by hand, then mark it:

```bash
BUCKET=$(grep '^MT_BACKUP_S3_BUCKET' .env | sed 's/^[^=]*=//' | tr -d '"')
./scripts/offsite_sync.sh --source /data/backup/base/<date> --remote b2:$BUCKET/base/<date> \
  && rclone touch b2:$BUCKET/base/<date>/OFFSITE-VERIFIED
```

Upload the marker only after the script succeeds: it is what tells a restore
that this copy is complete.

---

## Step 6 — Restore drill (the actual deliverable)

A backup that has never been restored is a hypothesis. Repeat this
periodically. Executed successfully 2026-08-17; `/data` is manta-owned and the
drill cluster runs as the operator, so no sudo is needed.

**Which base.** Locally, any dated directory under `base/` passed
`pg_verifybackup`. From B2, **use the newest base that holds
`OFFSITE-VERIFIED`** — an upload killed partway has no marker:

```bash
rclone lsf -R --files-only b2:$BUCKET/base/ | grep '/OFFSITE-VERIFIED$' | sort | tail -1
rclone copy b2:$BUCKET/base/<date> /data/restore-pull/<date> --progress
```

**Separation from production, verbatim** (this is where an operator under
pressure can do damage): distinct PGDATA (`/data/restore-test`, owned by
`manta`, not `postgres`); **no TCP at all** (`listen_addresses=''`, socket
only, in a directory only `manta` can reach); distinct invocation (`pg_ctl`
as `manta` — never systemd, never the `postgres` user). The restored data dir is
self-contained: Debian keeps prod's configs in `/etc/postgresql`, which the
backup deliberately does not carry, so the drill cluster inherits nothing.

```bash
mkdir -p /data/restore-test && chmod 700 /data/restore-test
tar -xzf /data/backup/base/<date>/base.tar.gz -C /data/restore-test
mkdir -p /data/restore-test/pg_wal /data/restore-test/sock
tar -xzf /data/backup/base/<date>/pg_wal.tar.gz -C /data/restore-test/pg_wal
```

(Measured 2026-08-17: extraction of the 152 GB tree took 13m47s.)

Write `/data/restore-test/postgresql.conf`:

```
listen_addresses = ''
port = 5433
unix_socket_directories = '/data/restore-test/sock'
shared_preload_libraries = 'timescaledb'
timescaledb.max_background_workers = 0   # keep policy jobs off the evidence
shared_buffers = 2GB
max_wal_size = 4GB
archive_mode = off
hba_file = '/data/restore-test/pg_hba.conf'
ident_file = '/data/restore-test/pg_ident.conf'
```

Write `/data/restore-test/pg_hba.conf` (socket dir is 0700 manta — only the
operator can connect):

```
local all all trust
```

Add to that file production's lock-table setting, so that queries touching
every chunk have the lock slots they have on production:

```
max_locks_per_transaction = 2048         # production's value, 2026-09-07
```

**Empty the restored `postgresql.auto.conf` first.** It holds production's
`ALTER SYSTEM` settings, which override `postgresql.conf`, and a scratch server
must start with none of them. (A base taken before the slice 925 cutover also
carries the retired WAL archive settings.)

```bash
: > /data/restore-test/postgresql.auto.conf     # must be empty before every start
```

Then `touch /data/restore-test/pg_ident.conf` and start:

```bash
/usr/lib/postgresql/17/bin/pg_ctl -D /data/restore-test \
  -l /data/restore-test/startup.log -w -t 600 start
```

Do **not** create `recovery.signal`: with nowhere to fetch further WAL from,
archive recovery would never end. The server runs crash recovery from
`backup_label` and the streamed `pg_wal` (42 s measured) and opens.
Connect with `psql -h /data/restore-test/sock -p 5433 -U postgres -d trading`.

Compare content against source. **Exact counts only** —
`pg_stat_user_tables.n_live_tup` and `approximate_row_count` are both badly
wrong on this database:

```bash
psql -h /data/restore-test/sock -p 5433 -U postgres -d trading \
  -c "SELECT count(*) FROM minute_ohlcv;"
psql "$MAINT" -c "SET statement_timeout=0;" -c "SELECT count(*) FROM minute_ohlcv;"
```

(Exact counts are cheap here — columnstore batch metadata; 12 s for 4.46 B
rows.) Repeat for `daily_ohlcv`, `acquisition_state`, `instruments`,
`data_gaps`, `universe_members`. Deltas are explainable writes after backup
start, or failures — 2026-08-17 all six matched exactly (daemon was down).

Check every cagg by **content**, not catalog presence — an interrupted
derived object is presumed damaged. Two comparisons over a closed historical
window (2026-08-17 used Q2-2026), both of which must match:

1. **Carried state**: the same windowed signature (`count`, `sum(volume)`,
   `sum(close)`, bucket extrema) on restored vs prod, for all nine caggs.
2. **Source recomputation**: the cagg's window recomputed from its source
   hypertable on the restored cluster (per its own `view_definition`),
   including the coverage caggs (`minute_coverage` sources
   `minute_4hour_ohlcv`, not the hypertable).

Tear down and reclaim (no sudo — everything is manta-owned):

```bash
/usr/lib/postgresql/17/bin/pg_ctl -D /data/restore-test stop
rm -rf /data/restore-test
```

**Once this passes and B2 holds a verified copy, the 2026-08-10 cloned directory
copy can be deleted.** It is torn, unverified, and superseded.

---

## Step 7 — Schedule it (cron.d, slice 920)

Backups stay on cron — decided 2026-08-22 (slice 916). The schedule is the
root-owned file `/etc/cron.d/manta-trading-backup`, rendered by
`deploy/setup-backup.sh` (step 4) from two templates:
`deploy/cron.d/manta-trading-backup` holds the header and the host block, and
`deploy/cron.d/manta-trading-backup.cluster` is rendered once per row of
`deploy/backup-clusters.conf`, each block opened by a `# cluster <name>` comment.
Change a template, the table or the script's constants and re-run the script;
`--check` reports `DRIFT cron.d` when the installed file differs from a fresh
render. Eight jobs. The table shows each script with the arguments that tell the
blocks apart, not the full command: the jobs also take `--env-file`, paths, logs
and flag locations, all of them required. Run a job by hand with the complete
line from the cron file.

| When | User | Block | Job |
|---|---|---|---|
| `*/30 * * * *` | manta | each cluster | `backup_health_cron.sh --url-key <key>` — takes a growth sample (`--sample-filesystems` on `17/main` only), runs the checks, sets the two flags in that cluster's root |
| `0 2 * * *` / `15 2 * * *` | manta | 17/main / 17/tick | `cron_nightly_metadata.sh --url-key <key> --remote <remote>` |
| `0 3 * * 0` / `30 2 * * 0` | manta | 17/main / 17/tick | `cron_weekly_backup.sh --url-key <key> [--replication-host 127.0.0.1] --backup-root <root> --base-dir <root>/base --remote-base <remote>/base` |
| `0 4 * * *` | root | host | `cron_system_backup.sh` — restic snapshot of `/etc`, `/root`, crontabs, `/home/manta`, `/data/tick-archive` |
| `0 5 1 * *` | root | host | `cron_system_backup.sh --check` — `restic check --read-data-subset=5%` |

`<key>` and `<remote>` come from the table: `17/main` is
`MT_TIMESCALE_MAINTENANCE_URL` and `b2:$BUCKET`, with
`--replication-host 127.0.0.1`; `17/tick` is `MT_TICK_MAINTENANCE_URL` and
`b2:$BUCKET/17-tick`, URL used as written. Both health jobs read the host's
`system-backup.stamp`. `cat /etc/cron.d/manta-trading-backup` is the literal,
argument-complete form of every job — copy a line from there to run a job by
hand. `--check` reports `DRIFT user-crontab …` while lines from slice 915 remain
in the `manta` crontab; delete them, keeping the `@reboot rclone mount
google-drive:` line.

### The weekly run

`cron_weekly_backup.sh`, in order. The first failure exits non-zero before the
next step, logs to `base.log` and to the journal (`manta-backup`):

1. Take `<root>/weekly.lock` (a held lock stops the run and removes nothing),
   then remove leftover `*.inprogress` and `*.verify` directories.
2. Base backup, verified (`backup_prod.sh`). A base already there for today is
   verified again and kept, so a rerun goes straight to the upload.
3. Offsite copy, verified by checksum (`offsite_sync.sh`).
4. Upload `<remote>/base/<date>/OFFSITE-VERIFIED`.
5. Purge every other offsite `base/<date>`.
6. Remove every other local `base/<date>`.
7. Touch `weekly-ok.stamp`.

**Retention: one verified base per cluster, locally and offsite.** Deletion
comes last, so a failed run leaves the previous base in both places. Only
directories named `YYYYMMDD` are deleted. While a run is in progress the disk
holds the previous base, the new one and its verification tree.

**B2 lifecycle rule.** An rclone delete on B2 hides a file; the rule deletes the
hidden version 30 days later. One rule per cluster prefix, `base/` and
`17-tick/base/`, in the B2 console (Buckets → `manta.trading.data` → Lifecycle
Settings): "days till delete" (after hiding) 30, **"days till hide" blank** —
that one would hide every current object N days after upload and cap how long a
dead host's last backups survive. No rules on `metadata/` or `system/`.
`setup-backup.sh` prints `OK <cluster> lifecycle <prefix>` or `MISSING …` and
never sets a rule or counts a missing one in its exit code: the S3 backend has no
lifecycle command, and the native backend's set replaces every rule on the bucket
with one whole-bucket rule. Rules on the retired WAL prefixes may stay: they
expire what the cutover purged.

### The alarms

Every half hour cron.d runs `scripts/backup_health_cron.sh`, which runs
`scripts/check_backup_health.sh`. Each failure is a named `FAIL` line; the last
line is always `FLAGS stale=<n> growth=<m>`. Any `stale` failure raises
`<cluster root>/BACKUP-STALE` and any `growth` failure raises
`<cluster root>/GROWTH-ANOMALY`; each clears on the first healthy check.
Neither is pushed to a person (this host has no mail transport):
`mt data health` reads both, as one `backup <root>` row per cluster.

```bash
ls -la /data/backup/BACKUP-STALE /data/backup/GROWTH-ANOMALY /data/backup/17-tick/BACKUP-STALE /data/backup/17-tick/GROWTH-ANOMALY 2>/dev/null   # nothing listed = healthy
journalctl -t manta-backup --since '-7 days'   # flag raises and clears, weekly job removals and failures
```

| Name | Class → flag | Cause | Fix |
|---|---|---|---|
| `wal_disk_low` | stale → `BACKUP-STALE` | the `pg_wal` filesystem is below 15% free | free space; do not delete from `pg_wal` by hand |
| `system_backup_stale` | stale → `BACKUP-STALE` | `system-backup.stamp` missing or older than 2 days | `tail /data/backup/system-backup.log`; run the restic line from cron.d by hand as root; a stale restic lock is cleared by the job itself (`restic unlock`) |
| `weekly_base_stale` | stale → `BACKUP-STALE` | newest `base/<YYYYMMDD>` is older than 9 days (the weekly job aborted or never ran) | `tail base.log` in the cluster root for the refusal reason; fix it; run the weekly line by hand |
| `weekly_run_failed` | stale → `BACKUP-STALE` | `weekly-ok.stamp` beside the base directory is missing or older than 8 days: no weekly run finished end to end. Catches a run whose base succeeded but whose offsite step failed — the offsite mirror was cancelled every week from 2026-10-25 to 2026-11-15 and nothing said so (#84) | `tail base.log` for the step that died; fix it; run the weekly line by hand |
| `growth_wal` | growth → `GROWTH-ANOMALY` | the `pg_wal` folder grew far above its usual amount in 24 hours (it normally stays near `max_wal_size`) | something keeps old WAL from being recycled: look for a stuck replication slot (`pg_replication_slots`) or a long base backup; do not delete from `pg_wal` by hand |
| `growth_db_size` | growth → `GROWTH-ANOMALY` | total database size grew far above its usual amount | find the growing relations |
| `growth_root_fs` | growth → `GROWTH-ANOMALY` | `/` grew far above its usual amount | `du -xh --max-depth=2 /`; check logs |
| `growth_data_fs` | growth → `GROWTH-ANOMALY` | the backup filesystem grew, outside the backup root | `du -xh --max-depth=2 /data` |
| `growth_uncheckable` | growth → `GROWTH-ANOMALY` | `growth_tsv.py` failed or gave no verdict | run the health line from cron.d by hand and read its output |

Thresholds are named constants at the top of `check_backup_health.sh`. The class
of each name lives in one array in that script; a unit test asserts this table
names the same set. A name the script does not list counts as `stale`.

The cron glue adds two failures of its own. `cannot_check` (`BACKUP-STALE`): the
URL is missing from the env file, or the checker printed no summary line.
`growth` (`GROWTH-ANOMALY`): the line `FAIL growth: sample failed (<step>)`,
where the step is `url`, `psql`, `df`, `du` or `append`; no row was recorded.

### The growth alarm (slice 925)

`GROWTH-ANOMALY` means something grew far faster in the last 24 hours than it
usually does, or could not be sampled. It is a rate check: each of the 2026
backup incidents was a rate that jumped and stayed high while every
check of the state at one moment passed.

Each half-hourly run appends one row to `<root>/growth.tsv`, tab-separated, rows
older than 9 days dropped:

| Column | Meaning |
|---|---|
| `ts_utc` | sample time |
| `wal_dir_bytes` | size of the `pg_wal` folder (metric `wal`); `-` on `17/tick`, whose folder is on `/data` and counted in production's `data_fs`. Not WAL written: with archiving off that is recycled, and a bulk load writes hundreds of GiB a day |
| `db_bytes` | total size of the cluster's databases (`db_size`) |
| `root_used_bytes` | used bytes of `/` (`root_fs`); `-` on `17/tick` |
| `data_used_bytes` | used bytes of the backup filesystem **outside** the backup root (`data_fs`), so the weekly base does not flag; `-` on `17/tick` |

Until 2026-12-26 the second column held the WAL position. Both live files had it
set to `-` when the new sampler was deployed; a file restored from before that
date needs the same, or folder sizes are compared with WAL positions.

The check takes each metric's growth over the last 24 hours and compares it with
the median of the seven 24-hour windows before that (fewer while history is
short). All values are scaled to 24 hours by elapsed time, so a gap in samples
is not a spike. The flag reads, per failing metric:

```
FAIL growth_<metric>: 24h <x> GiB, median <y> GiB (ratio R, floor G GiB)
```

A metric fails when its 24-hour growth **exceeds** `GROWTH_ANOMALY_RATIO` (3)
times the median **and** exceeds `GROWTH_ANOMALY_FLOOR_GIB` (5). Where the median
is zero or negative (a shrinking database, a flat `/`) the floor alone applies.
With less than `GROWTH_MIN_HISTORY_DAYS` (3) of history the check prints
`WARN growth: insufficient history (<n> days)` and judges nothing.

The flag clears on the first check back under the threshold. A rate that steps
up and **stays** up becomes the week's median after about four days, and the flag
then clears: the alarm is the within-a-day signal, so investigate when it first
appears. Print the current verdicts with the health line from cron.d, or:

```bash
scripts/growth_tsv.py check --file /data/backup/growth.tsv \
  --ratio 3 --floor-gib 5 --min-history-days 3
```

### The tick cluster (slice 227)

`17/tick` gets the same coverage as production: a weekly verified base and a
nightly metadata dump, each copied to `b2:$BUCKET/17-tick/`, one base kept.
Its bookkeeping (pass-purchase provenance, reopen times, supersession links)
cannot be rebuilt from the archive files, so rebuild-from-archive is only the
fallback. Both restore paths and their quarterly drill are under "Restoring the
tick tier" below.

**On a rebuilt host:** `sudo scripts/provision_tick_cluster.sh`, then
`setup-backup.sh` (runbook 210), then run the tick weekly job's line from
`/etc/cron.d/manta-trading-backup` as `manta` to take the first base.
(Production's cluster was enrolled on 2026-10-05 by a one-shot script since
removed.)

**What restic and timeshift do not hold, on purpose:**

| Path | In restic? | Why |
|---|---|---|
| `/data/tick-archive` | yes (223) | the record; immutable, so stored once thanks to deduplication |
| `/data/tick-archive/**/*.partial` | excluded (223) | unfinished copies are not the record |
| `/data/postgresql/17/tick` | no | a file copy of a live data directory can't be restored; covered by the weekly base |
| `/data/backup` (incl. `17-tick/`) | no | goes offsite by rclone to B2 |
| `/data/market-data/databento` | no | the PM's read-only originals; every job there was adopted, so verified copies are in the archive |
| `/data/restore-test` | no | scratch space for drills |

Timeshift does not reach `/data`: its backup device is the `/data` volume,
and its 2026-10-01 snapshot holds `/data` as an empty mount point. No
timeshift exclude is added for the tick paths. Production's data directory,
`/var/lib/postgresql/**`, is already excluded.

**Shared volume.** Tick backups share `/data` with production's. Production's
data and WAL are on the root disk, so a full `/data` cannot stop production's
database, but it would stop its base backups. The tick health check's
`wal_disk_low` (15% free on the volume holding the tick data directory, which is
`/data`) watches this volume's free space; the `17/main` growth sample watches
what grows on it.

### The tick archive in the system backup (slice 223)

The D9 include set (`INCLUDE_PATHS` in `scripts/cron_system_backup.sh`) is
`/etc /root /var/spool/cron/crontabs /home/manta /data/tick-archive`. The
archive holds purchased tick files that may not be sold again, so it is
backed up from the first byte. `/data` is a separate device and restic runs
with `--one-file-system`, so the path is listed explicitly.
`deploy/restic-excludes.txt` excludes `/data/tick-archive/**/*.partial`: an
unfinished download or adoption copy is not the record. Archive files never
change once written, so restic deduplicates them across snapshots and B2
holds the archive's size once.

The path is stated in two places that cannot share a constant: the
`MT_TICK_ARCHIVE_DIR` value in `.env` and the bash include list. The verify
script fails if they differ.

**Proof and restore of one file** — `scripts/verify_tick_archive_backup.sh`,
as root. It checks before it acts, prints expected and observed values, and
appends to `--log`: the setting is in the include set, one backup run, the
snapshot's file count under the archive equals the archive's own (no
`.partial`), one data file restored into `/data/restore-test/tick-archive`
(refused if that exists), SHA-256 equal to the original's, and only the
directories it created removed.

```bash
sudo scripts/verify_tick_archive_backup.sh --env-file .env --repo-prefix system \
    --exclude-file deploy/restic-excludes.txt \
    --stamp /data/backup/system-backup.stamp --lock /data/backup/system-backup.lock \
    --backup-log /data/backup/system-backup.log \
    --log /data/backup/tick-archive-verify.log
```

**Restoring the archive** (host lost, or files damaged): restore
`/data/tick-archive` from the latest snapshot with
`deploy/lib/restic_repo.sh --env-file .env --prefix system run -- restore
latest --target / --include /data/tick-archive`, then rebuild the tick
manifest by running `mt data tick adopt --job-id <job> --source
/data/tick-archive/<job>` once per job directory. Adoption re-verifies every
file against its `manifest.json`, and the costs and commit times come back
from the provider's job records. The full archive-and-database drill is
slice 228's (next section).

### Restoring the tick tier (slice 228)

Two paths. The primary one restores the database from the newest weekly base and
keeps its bookkeeping up to that base. The fallback rebuilds it from the archive
and loses what the 224 design lists (`224-slice.historical-acquisition-pass.md`,
"Rebuilding the manifest"): paid jobs with no files, pass-purchase provenance
(estimates, `download_deadline`, supersession and repurchase links), and
`reopened_at` marks. Use the fallback only when no base is usable. The quarterly
drill below proves both on a scratch server.

**Primary: the newest base into a fresh data directory.**

1. Pick the newest base: locally `/data/backup/17-tick/base/<YYYYMMDD>/`
   (manta-owned, mode 0700); from B2, the newest under
   `b2:$BUCKET/17-tick/base/` that holds `OFFSITE-VERIFIED`.
2. Unpack `base.tar.gz` into the data directory and `pg_wal.tar.gz` into its
   `pg_wal/`.
3. `pg_verifybackup -m <base>/backup_manifest <datadir>`, from
   `/usr/lib/postgresql/17/bin` (there is no `/usr/bin` wrapper). PostgreSQL 17
   verifies plain format only, hence the unpacking first.
4. **Anywhere but in place of `17/tick`, empty `postgresql.auto.conf`**: it holds
   the cluster's `ALTER SYSTEM` settings, and a scratch server must start with
   none of them.
5. Give it a scratch configuration like Step 6's and start it, without
   `recovery.signal`. Crash recovery runs from `backup_label`
   and the streamed `pg_wal`, and the server opens.
6. **Take back what is newer than the base.** For each archive job directory the
   restored database does not know, `mt data tick adopt --job-id <job> --source
   <archive>/<job>` (restore the archive first if it was lost). The drill lists
   such directories.

**Putting a restored cluster back into service as `17/tick`.** Written against
the host layout checked 2026-10-07 (`pg_lsclusters`: `17 tick 5433`, data
`/data/postgresql/17/tick`; config `/etc/postgresql/17/tick` with
`include_dir = 'conf.d'`; unit `postgresql@17-tick`). **Not executed**: the drill
proves the unpack, verify and start on a scratch server, but swapping the data
directory of the live cluster has not been run. All steps are root.

1. No tick run may be active (tick runs are manual today). Stop the cluster:
   `sudo systemctl stop postgresql@17-tick`.
2. Keep the damaged directory until the restore is proven:
   `sudo mv /data/postgresql/17/tick /data/postgresql/17/tick.broken-$(date +%Y%m%d)`.
3. `sudo install -d -o postgres -g postgres -m 0700 /data/postgresql/17/tick`,
   then unpack as root (the base directory is manta-only):
   `sudo tar -xzf <base>/base.tar.gz -C /data/postgresql/17/tick`,
   `sudo mkdir -p /data/postgresql/17/tick/pg_wal`,
   `sudo tar -xzf <base>/pg_wal.tar.gz -C /data/postgresql/17/tick/pg_wal`,
   `sudo chown -R postgres:postgres /data/postgresql/17/tick`.
4. `sudo /usr/lib/postgresql/17/bin/pg_verifybackup -m <base>/backup_manifest /data/postgresql/17/tick`.
5. **Keep** `postgresql.auto.conf` here. `sudo systemctl start postgresql@17-tick`
   and follow `/var/log/postgresql/postgresql-17-tick.log` until it accepts
   connections.
6. Run `sudo deploy/setup-backup.sh …` (Step 7's arguments) so the cluster's
   settings match the release — a base from before the slice 925 cutover brings
   the old ones back. Restart the cluster if it prints `PENDING RESTART`.
7. Check row counts and the tick status command; adopt the newer jobs (primary
   path, step 6). Only then run the tick weekly job's line from the
   `# cluster 17/tick` block of `/etc/cron.d/manta-trading-backup`: it removes
   the older bases once the new one is verified. Then remove the `.broken-*`
   directory.

**Fallback: rebuild from the archive.** Restore the archive (above), then,
against an empty tick database provisioned by `scripts/provision_tick_roles.sql
-v tick_db=<name>`:

```bash
uv run mt data migrate apply --track tick
uv run mt data tick adopt --job-id <job> --source <archive>/<job>   # once per job directory
uv run mt data tick pass --estimate-only
uv run mt data tick ingest
```

Adopt the jobs in their original order (oldest request first) when it is
known: a definition belongs to the first unit that projected it. Adopt
re-hashes every file against its job's `manifest.json`, including a file
already in place, so the rebuild is also a full archive verification. The
pass reads the CME calendar from production (read-only) and makes only free
Databento reads.

**The quarterly tick drill** — one command, as manta from the checkout root.
It prompts once for sudo (for restic, `chown` and `rm`), then runs unattended:

```bash
uv run python scripts/drill_tick_restore.py
```

| Step | Passes when |
|---|---|
| prepare | the drill lock is held, leftovers cleared, free space at least 3 x (archive + base) |
| read production | the maintenance role can read every public table; the live archive equals the latest restic snapshot (otherwise "run the restic backup first") |
| restore archive | restored files and bytes equal the live archive's backed-up set |
| restore database | the newest base verifies, unpacks, and the scratch server leaves recovery |
| compare with production | for every unit the restored database holds, rows per `unit_id` in the three tick tables equal production's. Units added since the base are not compared, units superseded since are skipped, and a restore holding no rows fails |
| rebuild from the restored archive | the jobs the restored database knows are adopted and ingested; other job directories are listed, not adopted |
| compare rebuild with restore | `tick_trade` fingerprint equal; bookkeeping differs only in TD4's set |
| clean up | no drill directory, no scratch server (runs even after a failure) |

Production is only read, and no pass needs to be stopped. One known limit: a job
the base knows whose files arrived after the base is adopted whole, and the
rebuild comparison then reports the extra units; re-run after the next weekly
base. All work happens in `/data/restore-test/228-drill-<stamp>/` on a
socket-only scratch server. The report is
`project-documents/user/notes/<date>-228-tick-restore-drill.md`, ending
`PASS: archive, database, fallback` only when every check passed; the exit status
is 0 only then. A failed run names the step and the first difference; re-run the
same command after fixing the cause (leftovers from a killed run are cleared at
start-up).

---

## Cutover to weekly bases (slice 925, run once)

`scripts/cutover_925_no_wal_archive.sh` turns WAL archiving off and retires the
old chain. Run it once, as root, from the released checkout, right after that
release is deployed:

```bash
sudo scripts/cutover_925_no_wal_archive.sh --checkout "$PWD" \
  --env-file "$PWD/.env" --backup-root /data/backup [--from <step>]
```

| Step | Does |
|---|---|
| 1 | requires each cluster's newest base to match B2 by checksum, and marks it `OFFSITE-VERIFIED` |
| 2 | runs `setup-backup.sh` (new cron file, archiving off); accepts only the lines a pending restart explains |
| 3 | holds the pass timers, restarts the clusters still archiving, restarts `mt-serve`, starts the timers again |
| 4 | archiving is off on both clusters and `setup-backup.sh --check` exits 0 |
| 5 | releases the hand-held push lock, deletes the local and B2 WAL archives and the chain's files |
| 6 | rotates the `trading_migrate` and `tick_migrate` passwords and writes them to the env file |
| 7 | runs each cluster's installed health line and prints its flags |

Everything goes to stdout and `<backup-root>/cutover-925.log`. The first failure
stops the run; each step checks before it acts, so fix the cause and re-run with
`--from <step>`. A rotated cluster is stamped
`<backup-root>/cutover-925-rotated-17-main.stamp` (and `…-17-tick.stamp`).

Between the deploy and step 2 the old cron file is still installed: its health
line passes arguments the new script refuses and exits before touching a flag.
`17/main` keeps `BACKUP-STALE` (`weekly_run_failed`) until its first weekly run
after the cutover. Any other copy of the two old passwords (another `.env`) stops
connecting at step 6.

---

## Drill record

**History.** Each row records what ran on its date. Rows before slice 925 name
the WAL archive chain, which no longer exists.

| Proven | Date | Duration / outcome |
|---|---|---|
| Full restore drill (Step 6): counts + all 9 caggs | 2026-08-17 | 13m47s extract, 42s replay; all content exact; found+fixed a real pre-existing cagg staleness (SPMA 2026-06-18) |
| PITR both directions (sentinel) | 2026-08-18 | ~14m extract + ~1m replay per direction; absent-before / present-after |
| Offsite round trip | 2026-08-17/18 | up 4h44m–5h06m, down 2h05m, checksums 0 differences (rclone ≥ 1.75 required) |
| Alarm fire + self-recovery | 2026-08-18 | FAIL within one check; backlog drained unaided in <20 s |
| Offsite reconcile rehearsal (slice 920 Task 5.6) against a scratch prefix `b2:<bucket>/scratch-920/` with a 50-file fake archive under `/data`, the real cluster for the guards, `cron_weekly_backup.sh --skip-base-backup` | 2026-09-06 | Unarmed run: push 50, check 0 differences, prune 0, `reconcile guards passed`, `reconcile skipped: not armed`, exit 0, offsite 50. Armed run after deleting 5 local files: `rclone sync --max-delete 50` left offsite at exactly 45, final check 0 differences. Armed run with the local directory emptied: `reconcile refused: WAL directory … is empty`, exit 1, offsite still 45. Two earlier runs with a mis-built fixture (manifest start segment newer than every file) had the prune remove all files and the guards refuse — offsite untouched both times. Scratch prefix purged; `rclone lsf` of it empty |

| 920 cutover settings evidence (Task 8.3) | 2026-09-06 | `setup-backup.sh` applied 13:17 local (run 1: `APPLIED` restic, `dir-system`, cron.d, `count_weekly`, restic-repo; after the `--as-user` fix, `APPLIED archive_command`; run 2: `SUMMARY applied=0`). `pg_settings`: `archive_mode=on`, `wal_compression=zstd`, `archive_command` = the D2 form; `sourcefile` postgresql.auto.conf for `archive_command` (`archive_mode` still reported from `conf.d/915-archiving.conf` until that file was removed). `pg_switch_wal()` at 13:23: `…1244…F2.zst` landed within 6 s, no `.tmp`, `last_archived_wal` advanced; the three `.zst` segments are 1.4–6.3 MB each (16 MiB raw). `getfacl`: `user:manta:rwx` + `default:user:manta:rwx`. timeshift: UUID `277accd4-…` unchanged, `count_weekly` 2, the four excludes |
| 920 cron-driven evidence — health check and push fired from cron.d (Task 8.4) | 2026-09-06 | `/etc/cron.d/manta-trading-backup` has the six D7 entries (4 × manta, 2 × root), installed 13:17. cron logged no `RELOAD` line at its default log level; the evidence is the firing: 13:30:01 `journalctl -t CRON` shows `(manta) CMD (… backup_health_cron.sh …)`, `backup-health.log` gained its first line, `BACKUP-STALE` appeared, `journalctl -t manta-backup` shows the raise. 14:00:01 push: `journalctl -t CRON` shows `(manta) CMD (… sync_wal_offsite.sh …)` and `wal-offsite.log` gained `skipped: previous run active` — the by-hand full first push (started 10:08) still held the lock, so the overlap guard was observed live from cron. Two distinct cron.d entries executed by cron. First cron-touched stamp mtime: (recorded once the full push completes) |
| 920 alarm drill — six new failures fire and clear, two-flag gate behaviour (Task 9.1) | 2026-09-06 | Real conditions first: the 13:30 cron.d run raised `BACKUP-STALE` for `offsite_wal_stale` + `system_backup_stale` (no push/restic stamp yet), journal `BACKUP-STALE raised: …`. Planted as `manta` via the ACL at 13:30: 1000-byte file at `wal_segment_name.py next` of `last_archived_wal` (…1244…FA) + `drill.zst.tmp` aged 20 min → `FAIL archive_wedged`, `FAIL archive_tmp_leftover`, `ARCHIVE-BROKEN` written by the glue, journal `ARCHIVE-BROKEN raised: …`; `cron_weekly_backup.sh` with the cron.d arguments refused on the flag before reading its env file. `mv` the planted file aside + `rm` the `.tmp` → next glue run removed `ARCHIVE-BROKEN`, journal `ARCHIVE-BROKEN cleared`; with only `BACKUP-STALE` present the weekly job got past the flag and failed on a deliberately nonexistent `--env-file`. Ad hoc: scratch `--base-dir` with only `20260801/` → `FAIL weekly_base_stale` (36 days); push stamp aged 4 h → `FAIL offsite_wal_stale` (240 min); restic stamp aged 3 days → `FAIL system_backup_stale` (4320 min); fresh stamps → `FLAGS archive=0 stale=0`. `prune_permission`: 2026-09-07 06:41 PM ran `sudo setfacl -x u:manta /data/backup/wal` → `FAIL prune_permission: manta cannot create /data/backup/wal/.prune-canary.tmp …`; `sudo deploy/setup-backup.sh …` → `APPLIED wal-acl-manta`, `OK wal-acl-manta`. **All six observed.** Nit found: the glue's `raised:` journal line lists every FAIL name, not only the flag's class |
| 920 PITR across the mixed raw/`.zst` archive, local (Task 9.2) | 2026-09-07 | Base 20260906 (taken 03:00 Sunday by the last 915 cron run; 100 GB `base.tar.gz`), extraction 990 s. Sentinel `pitr_sentinel_920` committed 06:36:31.355 local, bracketed 06:36:31.307 / 06:36:33.402. Drill conf: the two-shape `restore_command` verbatim, `recovery_target_action = 'pause'`, plus `max_locks_per_transaction = 2048` (archive recovery refused without it — the primary sets it via `ALTER SYSTEM`, which the emptied `postgresql.auto.conf` no longer carries). Replay: 833 segments restored in ~90 s (raw before the 13:17 cutover, `.zst` after — both shapes served by one command), `recovery stopping before commit of transaction 74991502`, paused; `to_regclass('pitr_sentinel_920')` NULL, last replayed commit 06:36:30.636. Stop, target → after, start: one more segment, `recovery stopping before commit of transaction 74991504`, row present. Absent-before / present-after |
| 920 PITR from B2-sourced WAL only (Task 9.3) | 2026-09-07 | `rclone copy b2:$BUCKET/wal /data/restore-test-walb2 --files-from <range list>`: 839 files (…1243…9A through …1246…DF, raw and `.zst`), 9.5 GB, ~2 min. Fresh extraction of base 20260906; `restore_command` pointing only at the pulled directory (the config contains no `/data/backup` path); target = after the sentinel. 833 segments restored from B2-sourced files, `recovery stopping before commit of transaction 74991504`, paused, sentinel row present. First attempt failed with `recovery ended before configured recovery target was reached` because the pulled range stopped at the sentinel's own segment …D9 while the after-target lies in …DA — pull past the target segment, not up to it |
| 920 watched first offsite reconcile — unarmed, then armed (Task 9.4) | 2026-09-06/07 | All by hand with the cron.d line plus `--skip-base-backup` (the last 915 cron run had taken base 20260906 at 03:00 Sunday). Unarmed 21:00: push 15 min, check 0 differences over 6,672 files, `PRUNED wal=0 base=0`, then **guard 4 refused**: base 20260830's start segment …11CD…23 was absent locally (only its history file remained) — offsite untouched, exit 1, journal line. Unarmed 06:37: aborted at the pre-prune check on one false "missing" (a segment archived mid-push) — fixed in `cron_weekly_backup.sh` (checks skip everything younger than their push). Unarmed 07:59: 0 differences, `pruning base backup /data/backup/base/20260830 (older than 7 days)`, `reconcile guards passed`, `reconcile skipped: not armed`. `touch /data/backup/RECONCILE-ARMED`; armed 08:18: 0 differences, guards passed, `rclone sync --max-delete 50` 10 min, `removing offsite base … 20260816 / 20260817 / 20260830 (absent locally)`, final check 0 differences, done 08:54. `rclone lsf --dirs-only b2:$BUCKET/base/` → `20260903/ 20260906/`. Root `--check` 2026-09-07 ~09:20 first showed `PENDING RESTART archive_mode` + `DRIFT archive_mode source` (value matched at cutover so never persisted; the conf.d removal left it unconfigured — fixed: source drift now applies too). After one more apply run (`APPLIED archive_mode`), root `--check`: **every item OK, `SUMMARY applied=0 not-ok=0`, exit 0 — success criterion 1 closed** |
| 920 restic first snapshot, size, check, restore diff (Task 9.5) | 2026-09-07 | First snapshot taken **by cron** (04:00 root entry, no hand run): 04:00:01 → 09:09, `system backup OK`, stamp touched, `BACKUP-STALE` cleared on the next health run. Snapshot `34e6a3d1`: 262,541 files, 107.575 GiB restore size (the `du` estimate was ~108 GB; no separate `--dry-run` taken — the real run is the number), restic compression 1.12×. `restic check --read-data-subset=5%`: 263 packs read, no errors, 56 s. Restore of `/etc/postgresql`, `/etc/timeshift`, `/var/spool/cron/crontabs`, and the checkout's `deploy/` into `/data/restore-test/restic` (52 files, instant); `diff -r` clean for `/etc/timeshift`, `deploy/`, `postgresql.conf`, and the `manta` crontab (against `crontab -l`); `sudo diff -r` of `/etc/postgresql` and the crontab spool file: clean (PM, 2026-09-07). Restore directory removed |
| Tick tier restore drill (slice 228): restic archive restore, `trading_tick` from base + WAL vs production, rebuild from the restored archive vs the restore (`scripts/drill_tick_restore.py`) | 2026-10-09 | Full drill 9m40s, immediate re-run 9m34s, both `PASS: archive, database, fallback` (reports `notes/2026-10-09-228-tick-restore-drill.md` and `...-rerun.md`; steps 0-5 alone `...-steps-0-5.md`). Restic restore 15 s (176 files, 523,349,320 bytes), base extraction 2.6 s, recovery 1.6 s, compare with production ~90 s, rebuild ~6 min. Row counts, 27,691,412-row `tick_trade` fingerprint and six bookkeeping md5s equal production; rebuild equal to restore apart from the allowed-to-differ timestamps. Re-run left no `228-drill-*` directory and no scratch server. Two defects found and fixed on the way: a privilege query that broke on TimescaleDB chunk names (2026-10-07), and the sudo timestamp expiring during a 20-minute run (cleanup failed; now refreshed every 60 s). Earlier 2026-10-07 reports are the failed attempts, including one Databento 504 during adopt verification. Next drill due 2026-11-17 |

**Repeat expectation: every quarter, or after any PostgreSQL/TimescaleDB
major upgrade (whichever comes first), run production's restore drill (Step 6,
at least the count checks and one cagg signature) and the tick drill
`uv run python scripts/drill_tick_restore.py` ("Restoring the tick tier"). The
2026-11-17 date passed; the first base-only run follows the slice 925 cutover.**
A backup regime verified once and never again is the LLD's named rot risk.

---

## Recovery quick reference

**Restoring a database: unpack the newest base marked `OFFSITE-VERIFIED` and
start** (Step 6; for `17/tick`, "Restoring the tick tier"). Then re-fetch what is
newer than the base.

| Situation | Do this |
|---|---|
| Metadata tables truncated/lost | `pg_restore` the newest `/data/backup/metadata/*.dump`. Does not touch the bar tier |
| Whole cluster lost, or a migration went wrong | Restore the newest base (Step 6), then run the passes to re-fetch the week |
| Tick archive lost or damaged | Restore `/data/tick-archive` from restic, then `mt data tick adopt` each job directory (Step 7, "The tick archive in the system backup") |
| Tick database lost | Newest tick base back into service as `17/tick` (Step 7, "Restoring the tick tier"), then adopt the newer jobs; rebuild from the archive only if no base is usable |
| Local disk gone | Pull the newest marked base and the metadata from B2 first (measured: 84.5 GB in 2h05m with rclone ≥1.75), then as above |
