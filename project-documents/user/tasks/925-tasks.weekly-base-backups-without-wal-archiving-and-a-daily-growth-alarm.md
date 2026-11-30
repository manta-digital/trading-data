---
docType: tasks
slice: weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm
project: trading-data
lld: user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md
parent: user/architecture/900-slices.foundation-cleanup.md
dependencies:
- 920
- 924
- 227
projectState: Slice design revised after review (CONCERNS, c8b07f78). Release 0.28.2
  is on production. Both clusters archive WAL. The 17/main hourly WAL push is held
  by a detached flock (PID in /data/backup/wal-offsite.HELD-BY-925), so BACKUP-STALE
  is raised on purpose. /data/backup/wal holds WAL from 2026-11-15 on, growing with
  no prune. The 2026-11-29 base upload was restarted by hand (base-offsite-925.log).
dateCreated: 20261129
dateUpdated: 20261130
status: in_progress
turns: 84
promptTokens: 8819557
cachedTokens: 8491977
cacheWriteTokens: 327429
completionTokens: 107302
durationSeconds: 1098.3
costUsd: 6.46513
usageRounds: 3
pricedRounds: 3
usageByModel:
  claude-opus-5-5:
    rounds: 3
    costUsd: 6.465129700000002
    completionTokens: 107302
revision_number: 2
---

# Tasks: Weekly Base Backups Without WAL Archiving, and a Daily Growth Alarm

## Context Summary

- Working on slice 925. It turns off WAL archiving on `17/main` and `17/tick`, makes backups one verified weekly base per cluster (local + B2, marked `OFFSITE-VERIFIED`), keeps database passwords out of `argv` (issue #85), deletes the WAL-chain machinery, and adds a daily growth alarm (`GROWTH-ANOMALY`).
- Design reference: the slice design (`lld` above). Its "Removed", "Changed", "Added: daily growth alarm" and "Cutover" sections are the contract; tasks cite them rather than restate them.
- Slice branch `925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm`, created from `main` before Task 0 (Git Rules; not a task). Effort: 4/5, one task file.
- **Decisions made in this breakdown** (the design is silent or would not work as written; each was resolved here, not left to the implementer):
  - `cutover_227_helpers.py` is imported by the drill, `cutover_227_host.py` and `cutover_234_*`. Its shared types (`Step`, `StepFailed`, `StepStatus`, `MAIN`, `TICK`) move to `cutover_common.py` before it is deleted (Task 2).
  - **Overrides the design.** The design gives `check_backup_health.sh` `--env-file`/`--url-key` (Changed → Credentials) and asserts its command line (Success Criteria, `argv`). Once the archive checks are gone it never connects, so it takes no URL at all. The one connection in the health path is the growth sampler in `backup_health_cron.sh`, which uses the shared `PG*` helper. The criterion becomes: no URL in the `argv` of `backup_prod.sh`, `backup_metadata.sh` or the sampler's `psql`, and `check_backup_health.sh` takes no URL (Tasks 4, 5, 9, 10).
  - The design says a failing same-day rerun stops "as `backup_prod.sh` does today". Today it refuses an existing `--dest` without verifying it. Task 4 defines the new behavior.
  - The growth file format and arithmetic live in one stdlib Python script, `scripts/growth_tsv.py`. Ratio, floor and minimum history stay in `check_backup_health.sh`'s constant block, as the design says, and are passed as required arguments (Task 8).
  - Drill: the production advisory locks go too, because comparing the units the base holds does not need production frozen. The rebuild adopts only the jobs the restored database knows, so it matches a base older than the restic snapshot (Tasks 13a–13b).
  - **Redefines the design (Success Criteria, restore drill: rows older than the base's start time).** A historical purchase (runbook 100, slices 304 and 307) adds rows with old event times after the base, so a time bound would fail the drill in any quarter with a purchase. Every row in the three fingerprinted tables carries the `unit_id` of the archive unit that wrote it, so the drill compares row counts per `unit_id` for the units the restored database holds. Units added since the base are not in it. Units production has since superseded (`superseded_by_unit_id` set) are skipped (Task 13b).
  - Cutover step 1 uploads the `OFFSITE-VERIFIED` marker for the existing verified base, so the restore rule holds before the first new weekly run (Task 15a).
  - **Narrows the design (Success Criteria, growth tests).** The recorded WAL history starts at 2026-11-15, not 11-14: the 11-15 prune removed older segments (Task 1). Task 16 reports that criterion as met on the narrower window.
  - **Narrows the design (Added: daily growth alarm, "stays up while growth is high").** The baseline is the median of the seven prior 24-hour windows. A rate that steps up and stays there becomes the median after about four days, and then the flag clears. With fewer than seven prior windows (history under eight days, but at least the three-day minimum), the baseline is the median of the windows that exist. The design's three-day minimum cannot coexist with a strict seven-window median. The alarm is the within-a-day signal; the runbook says the flag clears once the new rate is the week's normal (Tasks 8, 17).
  - A metric whose baseline median is zero or negative (a shrinking database, a flat `/`) has no ratio to compare against. Its threshold is the floor alone: more than `G` GiB of growth in 24 hours, on a metric that normally does not grow, is abnormal (Task 8).
  - The 24-hour test at `R = 3` flags a step to k times the baseline rate X > 48/(k−1) hours after onset. The archive's per-day segment counts are raw LSN (each segment is 16 MiB of WAL before compression): about 1.1k–1.7k a day through 2026-11-20, and 6.8k–7.6k a day from 11-21. So k is about 4–7, and the jump flags 8–16 hours after onset, inside Task 8's 24 h 30 min bound. The design's "about 3×" is compressed size and does not apply (Tasks 1, 8).
  - The cutover rotates both maintenance passwords: `trading_migrate` (`MT_TIMESCALE_MAINTENANCE_URL`) and `tick_migrate` (`MT_TICK_MAINTENANCE_URL`). The weekly and health glue put both URLs in `argv`. No long-running service holds either URL; migrations, backups and the CLI read the env file at use. Issue #85 closes after both (Task 15b).
  - **Follows the design (Removed → `setup-backup.sh`).** `--forbid-conf-line archive_command` goes with `archive_mode=off`, as the design says. Once archiving is off, an `archive_command` line elsewhere has no effect (Task 12).
  - **Broadens the design (Cutover step 2).** The design accepts only `PENDING RESTART archive_mode` before the restart. `pg_settings.sh` really prints a first comparison with `DRIFT` lines for `archive_mode` and `archive_command` before applying them, so the gate also accepts those two (Task 15a).
  - **Corrects the design (Cutover, "nothing else runs then").** Between the deploy and step 2, the old health line also runs every 30 minutes and passes arguments the new `backup_health_cron.sh` refuses. It exits with a usage error before writing any flag, so the existing flags stay as they are. This is harmless, and step 7 runs the new health line.
- Growth file (`<backup-root>/growth.tsv`, defined once in `growth_tsv.py`): tab-separated, no header. Columns: `ts_utc` (ISO 8601, `Z`), `wal_lsn_bytes`, `db_bytes`, `root_used_bytes`, `data_used_bytes`. A `-` means the metric was not sampled on that row (the tick root never samples filesystems). Lines starting with `#` are comments.
- Conventions:
  - Run pytest with `MT_TIMESCALE_TEST_URL` exported from `.env` (quotes stripped). Tests never read a production URL variable.
  - Shell tests stub tools on `PATH` (pattern: `test/backup_support/glue.py`, `write_stub`), never with environment switches in the scripts.
  - `~/.local/bin/shellcheck` on every touched shell file. Run mypy in **one** invocation over the directories `src/manta_trading test/kalshi_support scripts test` (narrower runs give false errors). Task 0 and Task 16 use this same list, so files added in between are covered without changing it.
  - `ruff format <files>` and `ruff check --fix <files>` on touched files only. Grep `git diff` for unrelated deletions before each commit.
  - Production is read-only throughout Phase 6. The only production reads are Task 1 (file listing) and Task 16 (`SELECT` and `df`/`du`). Never print an env-file URL.
- Known pre-existing failures (re-run in isolation before investigating): integration tier flakes (the priority1 list mismatch, the rebuild_orchestrator INDX venue test, "tuple concurrently deleted", setup errors under database churn); `test_policy_advances_head.py`'s two unaided tests; the migration 051/052 tests.
- After implementation (Phase 7, not tasks here): code review, release, the cutover script (root, run by the PM), the live restore drill, `mt data health` clean on both clusters after the first post-cutover weekly run, close #85. `17/main` has no `weekly-ok.stamp` (its 2026-11-29 run was stopped by hand), so its `BACKUP-STALE` clears at the first new weekly run after the cutover (Sunday 03:00), not at the cutover. That run writes the stamp and removes the 2026-11-15 base.
- Next planned slice: 191 (batch latest quotes); 925 is the last entry in `900-slices.foundation-cleanup.md`.

## Tasks

### Task 0: Baseline (effort 1)

- [x] **Record the pre-change state of the touched area**
  - [x] Run every test file named in the design's "Removed" list, plus `test_backup_clusters.py`, `test_offsite_sync.py`, `test_system_backup.py`, `test_cutover_234.py`, `test_cutover_common.py`, the `test_drill_*` unit tests and `test/integration/data/test_drill_228_*.py`, `test_backup_metadata.py`.
  - [x] Run shellcheck on `scripts/*.sh deploy/*.sh deploy/lib/*.sh`, and mypy as the Conventions describe.
  - [x] Write the pass/fail counts and the shellcheck and mypy error counts as a note under this task. A failure here is pre-existing.
  - Note (Task 0 baseline, 2026-11-30, slice branch at e0df0a48 = `main`):
    - Tests (the listed set; `test_backup_metadata.py` exists only under `test/integration/data/`): 497 passed, 2 failed. Both failures are pre-existing: `test_wal_offsite.py::TestWeeklyReconcile::test_armed_syncs_with_max_delete_and_purges_absent_bases` (date-dependent fixture: the orphan check refuses; fails in isolation too) and `test_backup_health_live.py::test_inner_lines_pass_through_and_archive_mode_off_is_archive_class` (the test cluster has `archive_mode=off`, so a second FAIL line appears).
    - shellcheck on `scripts/*.sh deploy/*.sh deploy/lib/*.sh`: 11 findings, all SC1091 (info).
    - mypy: the directory list as written stops at once with `Duplicate module named "kalshi_support"` (and then `"api"`). Used instead, here and in Task 16: `MYPYPATH=src:scripts:test uv run mypy --explicit-package-bases src/manta_trading scripts test` (covers `test/kalshi_support` through `test`). Result: 192 errors in 59 files (1084 checked), none in a backup, drill, cutover or health file.

### Task 1: Record the real WAL growth fixture (effort 2)

The cutover deletes `/data/backup/wal`; this history exists nowhere else. The design's criterion says 2026-11-14 to 11-29. The archive's first segment is from 2026-11-15 (the 11-15 prune removed older ones), so the fixture starts there.

- [x] **Build `test/unit/fixtures/growth/wal_main_2026-11-15_to_2026-11-29.tsv` from the local archive** (read-only)
  - [x] List the `/data/backup/wal/*.zst` files whose stem is a 24-hex-digit segment name, with each file's mtime (its archive time). Ignore every other name.
  - [x] Segment `TTTTTTTTLLLLLLLLSSSSSSSS` ends at LSN byte `L × 2^32 + (S + 1) × 16 MiB`. For each 30-minute UTC boundary from the first to the last mtime, write one row: the boundary as `ts_utc`, and the highest segment end archived by then as `wal_lsn_bytes`. Write `-` in the other three columns.
  - [x] The first line is a `#` comment naming the source directory and the date the file was recorded. This is the only use of the archive; the generator is not committed.
  - [x] Write each UTC day's WAL growth in GiB as a note under this task. It must show the step change on 2026-11-20/21. If it does not, write `BLOCKED:` with the counts and stop. Mtime is archive time, so the 2026-11-26 wedge shows as a flat stretch followed by a catch-up jump. That is an artefact of the archive, not of WAL generation; mark it in the note.
  - [x] **Onset rule** (used here and by Task 8's test): the onset is the first 30-minute row whose growth exceeds 3× the median 30-minute growth of 2026-11-15 to 11-19. Record the onset row as a note.
  - Note (Task 1, 2026-11-30): fixture holds 698-699 rows, 2026-11-15T10:30Z to 2026-11-29T23:30Z (cut at the end of 11-29 UTC to match the file name and the design window, although segments continue into 11-30).
    - Daily WAL growth, GiB (UTC days): 11-15 9.5 (partial day), 11-16 18.3, 11-17 20.5, 11-18 20.5, 11-19 23.4, 11-20 25.2, 11-21 107.9, 11-22 119.0, 11-23 110.7, 11-24 109.7, 11-25 109.6, 11-26 109.3, 11-27 109.2, 11-28 169.7, 11-29 111.0. The step change is on 11-21 (first burst 13:30Z).
    - Correction to this task's wedge remark: `zstd` keeps the source segment's mtime (checked with zstd 1.5.7), so file times are WAL write times, not archive times. The 2026-11-26 wedge leaves no flat stretch and no catch-up jump in the fixture.
    - **Deviation, onset rule (for the PM to confirm or overrule):** median 30-minute growth 11-15 to 11-19 is 0.60 GiB. The rule as written picks 2026-11-17T15:30Z, a single 2.03 GiB spike four days before the jump (single spikes also at 11-19T08:30Z and 11-20T01:00Z), against which Task 8's "flag within 24 h 30 min of onset" cannot pass. Used instead: the first of two consecutive rows over 3x the median, **onset = 2026-11-21T13:30:00Z**. A throwaway simulation of the Task 8 algorithm (R=3, G=5) first flags at 2026-11-21T14:00Z and never before.

**Commit**: `test: add recorded WAL growth history for the slice 925 growth alarm`

### Task 2: Move shared cutover step types to `cutover_common.py` (effort 2)

- [x] **Extract `Step`, `StepFailed`, `StepStatus`, `MAIN` and `TICK` from `cutover_227_helpers.py` into `cutover_common.py`**
  - [x] Point every importer at `cutover_common`: `drill_tick_restore.py`, `drill_228_context.py`, `drill_228_rebuild.py`, `drill_228_steps.py`, `cutover_234_checks.py`, `cutover_234_tick_wiring.py`, `cutover_227_host.py`, `test/unit/test_drill_tick_restore.py`, `test/unit/test_cutover_234.py` (its module-reload list too).
  - [x] `cutover_227_helpers.py` keeps everything else. `cutover_227_host.py` (which the drill and `cutover_234_tick_wiring.py` import, so it stays) also imports `CRON_FILE` and `block_commands` from it. Its only use of them is `tick_commands`, whose only caller is `cutover_227_tick_backup.py`, so Task 14 deletes `tick_commands` and that import along with both files. Nothing else moves.
  - [x] No behavior change: the drill, cutover 234 and cutover common unit tests pass with the same counts as in Task 0.
  - Note (Task 2): `cutover_227_tick_backup.py` and `test_cutover_227.py` still existed until Task 14, so the tick-backup script's imports moved to `cutover_common` too. Drill, cutover 234, cutover common and cutover 227 tests: 155 passed (these plus the drill integration tests); mypy unchanged at 192 errors.

**Commit**: `refactor: move shared cutover step types into cutover_common`

### Task 3: Shared libpq environment helper (effort 2)

- [x] **Add `deploy/lib/pg_env.sh`, sourced the same way as `env_value.sh`**
  - [x] One function takes a `postgresql://` or `postgres://` URL and exports `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD` and `PGDATABASE`. It handles a missing port, a missing password, a query string (`?sslmode=…`, kept as `PGSSLMODE`; any other parameter is an error), and percent-encoded user and password.
  - [x] An unparseable URL returns non-zero with a message that never includes the URL. No exported variable falls back to a guess.
- [x] **Unit tests (`test/unit/test_pg_env.py`)**
  - [x] Cover the URL shapes in the env files: the `MT_TIMESCALE_MAINTENANCE_URL` and `MT_TICK_MAINTENANCE_URL` shapes, with values replaced. Also a percent-encoded password containing `@`, `:` and `$`, no port, `?sslmode=require`, and two refusals (an unknown scheme, an unknown query parameter).
  - [x] Assert that the refusal message does not contain the password.
  - Note (Task 3): the function is `pg_env_export <url>`. A URL must name a user, host and single database; a missing port, password or sslmode leaves that variable unset, and inherited PG* values are dropped.

**Commit**: `feat: add a shared helper that hands a database URL to libpq through PG variables`

### Task 4: `backup_prod.sh` reads its own URL (effort 3)

- [x] **Replace `--db-url` with `--env-file`, `--url-key` and an optional `--replication-host`**
  - [x] Read the URL with `env_value` and export it with `pg_env.sh`. `--replication-host` replaces `PGHOST`; the URL-rewrite regex leaves `cron_weekly_backup.sh`. `psql` and `pg_basebackup` get no `-d` connection string.
  - [x] Remove `--remote`: the weekly script runs `offsite_sync.sh` itself (Task 7). `grep -rn 'backup_prod.sh'` shows no other caller outside the runbook, which Task 17 updates.
  - [x] When `--dest` already exists, verify it with the same extract-and-`pg_verifybackup` code path, as one shared function. Print `existing base verified: <dest>` and exit 0. On failure, exit non-zero and leave the directory for inspection. Leftover `.inprogress`/`.verify` handling is unchanged here (Task 7 clears old ones).
  - [x] Resolve `pg_verifybackup` by name. Replace the absolute `PG_VERIFYBACKUP` path with a `PG_BIN_DIR=/usr/lib/postgresql/17/bin` constant appended to `PATH`, as the sibling-tools pattern does, so a stub earlier on `PATH` stands in under test. The executable check before the copy uses `command -v`.
  - [x] Rewrite the header comment (no `--db-url`, no `--remote`), and `offsite_sync.sh` lines 13–14 (it is called by `cron_weekly_backup.sh`).
  - [x] Do not commit between Task 4 and Task 7: until Task 7, `cron_weekly_backup.sh` still passes the old flags.
- [x] **Tests in `test/unit/test_backup_scripts.py`**
  - [x] Stub `psql`, `pg_basebackup`, `tar`, `df` and `pg_verifybackup` so they record their argv and environment. No argv contains the password or `postgresql://`, and `PGPASSWORD` is set in their environment.
  - [x] `--replication-host 127.0.0.1` sets `PGHOST=127.0.0.1`. An existing dest that verifies exits 0 without calling `pg_basebackup`. One that fails exits non-zero, and its directory is still there.
  - [x] `TestArgumentRefusal` (parametrised over both dump scripts; Task 5 does `backup_metadata` the same way): no arguments and `--dest` alone are refused naming `--env-file`. `test_db_url_alone_refused` becomes `--env-file` plus `--url-key` alone, refused naming `--dest`.
  - Note (Task 4): the test stubs that record argv and `PG*` variables live in `test/backup_support/stubs.py`, used by the Tasks 4-7 tests.

### Task 5: Metadata dump reads its own URL (effort 2)

- [x] **`backup_metadata.sh` takes `--env-file` and `--url-key` instead of `--db-url`; `cron_nightly_metadata.sh` passes them through**
  - [x] `psql` and `pg_dump` get their connection through `pg_env.sh` only. `cron_nightly_metadata.sh` no longer reads the URL itself.
- [x] **Tests**
  - [x] Rewrite `TestNightlyMetadataArguments` in `test/unit/test_backup_cron_glue.py`: it asserts the `--env-file`/`--url-key` pass-through, that no `pg_dump` or `psql` argv contains the URL, and `PGPASSWORD` is set.
  - [x] `test/integration/data/test_backup_metadata.py` passes with the new arguments: it writes a throwaway env file holding the test URL.
  - [x] `TestArgumentRefusal`'s `backup_metadata` cases, rewritten as in Task 4.
  - [x] Delete `TestMetadataUrlReadParity` from `test_backup_cron_glue.py`: it compares the old grep read with `env_value`, a read the nightly glue no longer makes.

### Task 6: Offsite upload settings (effort 1)

- [x] **`offsite_sync.sh` passes `--s3-upload-concurrency 16 --s3-chunk-size 64M` to `rclone sync`**, as two new named constants at the top of the script, which has no constant block yet (design, Changed → Upload settings). The `b2` remote is `type = s3` (`rclone config show b2`, checked 2026-11-29), so the `--s3-*` flags apply. Runbook 210's `type: b2` is wrong; Task 17 fixes it.
- [x] **A new class in `test/unit/test_offsite_sync.py`, with an `rclone` stub on `PATH`, asserts that both flags reach `rclone sync` and that `rclone check --one-way` still runs after it.** The file's existing cases run real rclone against local paths, and they stay.

### Task 7: Rewrite `cron_weekly_backup.sh` (effort 4)

- [x] **New flow per design, Changed → `cron_weekly_backup.sh`**
  - [x] Arguments: `--env-file --url-key [--replication-host] --backup-root --base-dir --remote-base`. All WAL, lock, keep-days, arm-file and health-flag arguments go, along with `--skip-base-backup`.
  - [x] Order: lock and leftover cleanup (below) → `backup_prod.sh` (new or existing-dest verify) → `offsite_sync.sh --source <base> --remote <remote-base>/<date>` → upload an empty `<remote-base>/<date>/OFFSITE-VERIFIED` → `rclone purge` each other `<remote-base>/<YYYYMMDD>` → `rm -rf` each other local `<base-dir>/<YYYYMMDD>` → `touch <backup-root>/weekly-ok.stamp`.
  - [x] Any failure exits non-zero before the next step and logs through `logger -t manta-backup`. Every purge and removal is logged by name. Only `YYYYMMDD` names are ever deleted, and never the base just verified.
  - [x] First, take `flock -n <backup-root>/weekly.lock`. A held lock exits non-zero, is logged, and removes nothing. Then remove every `<base-dir>/<YYYYMMDD>.inprogress` and `.verify`, today's included, left by a killed earlier run (`kill -9` or a reboot skips `backup_prod.sh`'s trap). These are never bases. The lock means none belongs to a running copy, so a rerun the same day starts clean. Removing them first frees their space before `backup_prod.sh`'s free-space check. A hand run of `backup_prod.sh` takes the same lock (`flock -n <backup-root>/weekly.lock`, runbook 200 Step 2, Task 17).
  - [x] The header comment states the order and why deletion comes last.
- [x] **`deploy/cron.d/manta-trading-backup.cluster`: the weekly line passes only the new arguments**, so the cron template matches the script at this commit. `render_cron.sh`'s now-unused values stay until Task 12. Delete `test_production_lines_gain_only_the_new_arguments` and its `_PRE227`, `_NEW_MAIN_ARGS` and `_strip_new_args` helpers from `test_setup_backup.py`. It pinned the 227 rendering to the pre-227 file, and 925 changes every line that test compared.
- [x] **Tests: new `test/unit/test_weekly_backup.py`; delete the weekly-glue cases from `test_wal_offsite.py`**
  - [x] Happy path with stubbed `backup_prod.sh`, `offsite_sync.sh` and `rclone`: one local and one remote base remain, the marker upload comes after the check, and the stamp is written.
  - [x] Killed mid-upload (`offsite_sync.sh` stub exits 1 or 143): no marker, no purge, no local removal, no stamp. The previous base is still there in both places.
  - [x] Same-day rerun: `backup_prod.sh` takes the existing-dest path, and the run continues to the offsite step. A failed existing-dest verify stops the run with nothing deleted.
  - [x] A remote listing with a non-date name (`foo/`) never purges it. Leftover `.inprogress` directories, an older date and today's, are removed before `backup_prod.sh` runs. A held lock exits non-zero with nothing removed.
  - Note (Task 7): the `OFFSITE-VERIFIED` marker is uploaded with `rclone touch`. Deviation: `test_cutover_227.py` also compared the rendered cron file with the pre-227 file, so its three strip-and-compare tests (`test_strip_and_compare_accepts_the_expected_change`, `test_new_args_follow_the_table`, `test_strip_and_compare_refuses_any_other_change`) were deleted here, for the same reason the task gives for the `test_setup_backup.py` one; Task 14 deletes the file.

**Commit**: `feat: make the weekly backup one verified base per cluster, off the command line` (covers Tasks 4–7; body: `Refs #85`, the issue closes after the cutover rotates both maintenance passwords)

### Task 8: Growth file and check (`scripts/growth_tsv.py`) (effort 4)

- [x] **Stdlib only, `#!/usr/bin/env python3` and the executable bit.** The glue runs it directly, as it runs `wal_segment_name.py` today; the cron `PATH` has no `uv`.
- [x] **`growth_tsv.py append --file F --wal-lsn-bytes N --db-bytes N [--root-used-bytes N --data-used-bytes N]`**
  - [x] Appends one row stamped with the current UTC time. Rewrites the file atomically (temp file + rename) and drops rows older than `GROWTH_KEEP_DAYS = 9`, the module's only constant. A missing file is created.
- [x] **`growth_tsv.py check --file F --ratio R --floor-gib G --min-history-days D`** (all required; no defaults)
  - [x] The evaluation point is the newest row. For each metric, its 24-hour growth is the change from the newest row back to the newest row at or before 24 hours earlier, scaled to 24 hours by the actual elapsed time. Its prior windows are the same quantity ending 24 h × k earlier (k = 1..7), wherever both ends exist. The baseline is the median of those windows, however many exist (see Decisions). Rows where the metric is `-` are skipped for that metric. A metric with no prior window prints `WARN growth: <metric> no baseline window` (never a PASS). A metric that is `-` on every row prints `INFO growth: <metric> not sampled`.
  - [x] Output lines: `WARN growth: insufficient history (<n> days)` when newest − oldest < D days (never a PASS); `WARN growth: skipped malformed row <line>`; `FAIL growth_<metric>: 24h <x> GiB, median <y> GiB (ratio R, floor G GiB)` when growth > R × median **and** > G GiB, where a median ≤ 0 makes the threshold the floor alone (see Decisions); `PASS growth: <metric> 24h <x> GiB` otherwise. Metric names: `wal`, `db_size`, `root_fs`, `data_fs`. A missing file counts as 0 days of history. Exit 0 whenever it printed a verdict; non-zero only on a bad argument.
- [x] **Tests: `test/unit/test_growth_tsv.py`, on the Task 1 fixtures, evaluated at each row in turn**
  - [x] Recorded WAL history: no `FAIL growth_wal` before the jump onset, and one within 24 h 30 min after it. The onset is a test constant: Task 1's onset row, with a comment naming Task 1's onset rule. Decisions gives the expected flag time (8–16 h). If the test still cannot pass at `R = 3`, write `BLOCKED:` under this task with the fixture's 24-hour raw ratio at onset + 24 h. Changing the alarm's ratio is a design change.
  - [x] Synthetic: a flat history never flags; a 3-day gap in samples does not flag; the 41 GB/day `/` growth (design, Added) flags on the first day of the step after three steady days; the flag clears on the first row back under the threshold; under `D` days gives `WARN`, never `PASS`.
  - [x] A sustained step (3× the rate, held for seven days): it flags within 24 h of the step, and the test pins the day it clears, when the new rate has become the median.
  - [x] A median ≤ 0: a week at −10 GiB/day then +6 GiB/day flags, as does +6 GiB/day after a flat zero week. +4 GiB/day (under the floor) does not.
  - [x] `append`: rows older than 9 days are dropped, comment and malformed lines are handled per the format, and the file parses back with `check`. (A row written by the real sampler is added as a fixture in Task 16.)
  - Note (Task 8): on the recorded history the first FAIL is 2026-11-21T14:00Z, 30 minutes after the onset (inside the 24 h 30 min bound; earlier than the 8-16 h in Decisions), nothing flags before it, and it clears at 2026-11-25T13:30Z.
  - Note (Task 8), deviation for the PM: a step of exactly 3x the rate can never exceed 3x the median, so the sustained-step test uses 4x (flags 16.5 h after the step, last FAIL 98.5 h, clear at 99 h), and a second test pins that exactly 3x does not flag. The alarm's comparison is the design's strict "exceeds".
  - Note (Task 8), choices the task left open: across a sample gap, prior windows resolving to the same end row count once; `append` drops malformed rows and prints a WARN for each; `--root-used-bytes` and `--data-used-bytes` must be given together; the 24 h window and the seven prior windows are named constants beside `GROWTH_KEEP_DAYS` (the only retention/tunable value in the module). A median at or below zero needs no special case: the same condition leaves the floor as the threshold.

**Commit**: `feat: add the growth sample file and the 24-hour growth check`

### Task 9: `check_backup_health.sh` — stale and growth classes only (effort 3)

- [x] **Remove the archive checks; keep the staleness checks; add growth** (design, Removed and Kept)
  - [x] Arguments: `--pgdata --system-stamp --base-dir --growth-file`. No URL (see Decisions). Remove the `check_archive_health.sh` call, the canary, and the wedge, tmp-leftover and `offsite_wal_stale` checks.
  - [x] Move `wal_disk_low`, with its floor constant, from `check_archive_health.sh` into this script unchanged (class `stale`).
  - [x] Add `GROWTH_ANOMALY_RATIO=3`, `GROWTH_ANOMALY_FLOOR_GIB=5` and `GROWTH_MIN_HISTORY_DAYS=3` to the constant block. Run `growth_tsv.py check` with them and echo its lines. Its `FAIL growth_*` lines are class `growth`. A crash or a missing verdict adds `growth_uncheckable` (class `growth`).
  - [x] `CHECK_CLASS` stays an exact-key table and lists every name, the growth ones one by one: `growth_wal`, `growth_db_size`, `growth_root_fs`, `growth_data_fs` and `growth_uncheckable`, each `growth`. `UNLISTED_CLASS=stale`. The last two lines become `FAILED stale=<csv> growth=<csv>` (only on failure) and `FLAGS stale=<n> growth=<m>`. Update the header's check table.
  - [x] In runbook 200, move the alarm table out of "If archiving breaks" (inside Step 4, which Task 17 removes) into a new "### The alarms" section under Step 7, with the new `CHECK_CLASS` rows. Delete the rest of "If archiving breaks" here. The table is written once, and the runbook-table test stays green at the Task 12 commit.
- [x] **Tests: cut down `test/unit/test_backup_health.py` and `test/integration/test_backup_health_live.py`**
  - [x] Remove the checker's archive cases: `TestArchiveWedged`, `TestTmpLeftover`, `TestPrunePermission`, and in `test_backup_health_live.py` the `archive_mode_off` case. Move every remaining assertion on the old summary to `FLAGS stale=<n> growth=<m>` and `FAILED stale=… growth=…`: `TestStaleChecks`, `TestSummaryLine` and `TestInnerPassThrough`. In `TestArguments`, `--stale-after` becomes the new argument list. Add: `wal_disk_low` counts as stale; an unlisted FAIL counts as stale; a growth FAIL counts as growth; a stubbed crashing `growth_tsv.py` gives `growth_uncheckable`; the `FLAGS` and `FAILED` line shapes.
  - [x] `test_runbook_alarm_table_names_exactly_the_class_array`: the expected count becomes the new `CHECK_CLASS` size, and the table matches it.
  - Note (Task 9): `test/integration/test_backup_health_live.py` held only the `archive_mode_off` case, so the file is deleted. `TestInnerPassThrough` became `TestPassThrough` (there is no inner script any more). A growth check that prints no verdict line, or exits non-zero, is `growth_uncheckable`.
  - Note (Phase 6 location, from Task 9 on): `/etc/cron.d/manta-trading-backup` runs the scripts from the `trading-data` checkout, so the slice branch checked out there changed production's backup jobs. At 04:36 MST on 2026-11-30 that checkout was returned to `main` (no cron job had run against changed code), and Tasks 9 onward are built in the clone `trading-data-925-work`.

### Task 10: `backup_health_cron.sh` — sampler and two flags (effort 3)

- [x] **Take a growth sample, then check, then set flags**
  - [x] Arguments: `--env-file --url-key --pgdata --system-stamp --base-dir --backup-root --growth-file [--sample-filesystems] --stale-flag --growth-flag --log`. Remove `--flag`, `--wal-dir`, `--stamp` and `--stale-after`. `--backup-root` is its own argument, never derived from `--growth-file`.
  - [x] Sample: read the URL with `env_value`, export it with `pg_env.sh`, then one `psql` query: `pg_current_wal_lsn() - '0/0'` and `sum(pg_database_size(datname))` over `pg_database`. With `--sample-filesystems`, also take used bytes of `/` (`df`), and used bytes of `--backup-root`'s filesystem minus `du -sb <--backup-root>`. Then `growth_tsv.py append`. A failure of `psql`, `df`, `du` or `append` appends nothing and adds `FAIL growth: sample failed (<step>)` to the growth count.
  - [x] A missing URL adds `FAIL cannot_check` to the stale count only (design, Kept: uncheckable means alarm). No sample is taken and nothing is added to the growth count. The checker still runs, because it needs no URL. A checker with no `FLAGS stale=N growth=N` line adds `cannot_check` to the stale count.
  - [x] Two `set_flag` calls: `BACKUP-STALE`, and `GROWTH-ANOMALY` titled `ABNORMAL GROWTH — see the backup-and-restore runbook`. Journal lines name each flag's own failures. `fail_names` takes the checker's `FAILED` names plus the glue's own (`cannot_check` for stale, `growth` for growth). Exit 0 only when both counts are 0.
  - [x] Rewrite the header comment: two flags, the sampler, no `ARCHIVE-BROKEN`.
- [x] **Tests: rework the `TestGlue*` classes in `test/unit/test_backup_health.py` and the harness in `test/backup_support/glue.py`**
  - [x] Harness: replace `INNER_PASS` and the `FLAGS archive=0 stale=0` stub line with the new checker shape. Replace `make_glue`'s `flag` parameter with `growth_flag`. Add `psql`, `df` and `du` stubs and a `--backup-root`.
  - [x] `TestGlueUrlKey`: the checker gets no URL, and the sampler's `psql` gets `PGPASSWORD` in its environment, with no URL in any argv.
  - [x] Missing URL raises `BACKUP-STALE` only and still runs the checker. No `FLAGS` line raises `BACKUP-STALE`. A failing `psql` or `du` raises `GROWTH-ANOMALY`, with no row appended. The journal line for each names `cannot_check` or `growth`.
  - [x] Growth flag: raised on a checker `FAIL growth_wal`, cleared when it is gone, one journal line per transition.
  - [x] Sunday base: a `df` stub whose used bytes on the backup root's filesystem jump by the same amount as a `du` stub on the backup root records an unchanged `data_used_bytes`. A history built that way does not flag.
  - [x] Without `--sample-filesystems`, the row has `-` in both filesystem columns.
  - Note (Task 10): a URL `pg_env.sh` refuses fails the sample as step `url` (growth class). When the glue adds its own failure it appends a further `FAILED` line merging its names with the checker's, so the journal and `mt data health` attribute them. The sampler's real SQL was run once against the test cluster and appended a row.

### Task 11: Report the new flag everywhere the old one was reported (effort 2)

- [x] **`constants.py`: remove `BACKUP_ARCHIVE_FLAG`, add `BACKUP_GROWTH_FLAG = "GROWTH-ANOMALY"`.** Fix every user that `grep -rn BACKUP_ARCHIVE_FLAG src test` finds.
- [x] **`health_backup.py`: the flag-class map becomes `{BACKUP_STALE_FLAG: "stale", BACKUP_GROWTH_FLAG: "growth"}`.** `RootObservation` replaces `archive_flag` with `growth_flag`, and `read_root` reads the new flag. Update the module docstring.
- [x] **`scripts/claude_backup_alert.sh`: the flag list is `BACKUP-STALE` and `GROWTH-ANOMALY` under `/data/backup` and `/data/backup/17-tick`.**
- [x] **Tests**
  - [x] `test/unit/cli/commands/test_health_backup.py`: a growth flag is a failed check naming its metric lines, and the archive cases are removed from `TestSummariseFlag`, `TestCheckBackupRoot` and `TestReadRoot`. `TestWriterToReader` uses the Task 10 harness (`make_glue(growth_flag=…)`, the new checker lines): `test_archive_failure` becomes a growth failure, and `test_stale_failure` uses `weekly_run_failed`. `TestCronTemplateParity` asserts `--growth-flag @CLUSTER_ROOT@/{BACKUP_GROWTH_FLAG} ` in place of `--flag` (the template gets it in Task 12, same commit).
  - [x] `TestSummariseFlag.test_stale_body_names_only_its_class` asserts the new fixture's text. `test_2026_10_18_shape`, which combines the old stale fixture with the archive one, becomes a stale-plus-growth case.
  - [x] Fixtures under `test/unit/fixtures/backup_flags/`: delete `archive_broken_2026-10-18.txt` and `archive_wedged_2026-09-06.txt`, which hold only archive lines. Replace `backup_stale_2026-10-18.txt`, whose only stale line is the retired `offsite_wal_stale`, with `backup_stale_2026-11-29.txt`. It takes the title, `detected:` line and `weekly_run_failed` FAIL line verbatim from today's real `/data/backup/BACKUP-STALE`, and `FAILED`/`FLAGS` lines in the new shape.
  - [x] New `test/unit/test_claude_backup_alert.py`: parse the script's `FLAGS=(` array and assert it is exactly those four paths. Then run a copy of the script, with that array rewritten to temp paths, on a hook JSON: a growth flag file present gives `additionalContext` naming it, and no flags gives no output.
  - Note (Task 11): the fixture's title, `detected:` and `weekly_run_failed` lines were compared with the live `/data/backup/BACKUP-STALE` (04:30 MST, 2026-11-30) and match line for line.

### Task 12: Deploy files: setup, cron rendering, cron template (effort 3)

- [x] **`deploy/setup-backup.sh`: apply every setup bullet under the design's Removed section**
  - [x] `archive_mode=off` (`ARCHIVE_MODE=off`) and `archive_command=` (empty) through `pg_settings.sh`. `wal_level` and `wal_compression` are unchanged. Remove `--forbid-conf-line archive_command` (design, Removed; see Decisions). Update the header comment's item list.
  - [x] Remove: `ARCHIVE_COMMAND_TEMPLATE`, `KEEP_DAYS`, `WAL_OFFSITE_INTERVAL_MIN`, `WAL_DIR_MODE`, `ARM_FILE` and the arm-file check (it reports `MISSING` once the cutover removes `RECONCILE-ARMED`, and `--check` exits 1 on any non-OK line), the `dir-wal` item and the `wal-acl` item with its `acl_ok`/`acl_set`, `wal/` from `LIFECYCLE_PREFIXES`, and the `plus wal/` and `wal/ and base/` comments.
  - [x] `pg_settings.sh`'s `(disabled)` branch (`compare_settings`) always reports `PENDING RESTART archive_command`, so `--check` could never pass once `archive_mode` is off. When the expected value is empty and it is persisted in `postgresql.auto.conf`, `(disabled)` reports `OK`: an empty command and a disabled one are the same state. Its existing behavior for a non-empty expected command is unchanged. Test both readings in `test_setup_backup.py`'s `pg_settings` cases.
- [x] **`deploy/lib/render_cron.sh`: remove `--interval`, `--keep-days`, `@PUSH_SCHEDULE@`, `@STALE_AFTER@` and `@KEEP_DAYS@`.** Add `@FS_SAMPLE_ARG@`, which renders ` --sample-filesystems` only for the cluster whose root equals `--host-root` (the same pattern as `@REPLICATION_HOST_ARG@`). Rewrite its header comment (no interval or keep-days).
- [x] **`deploy/cron.d/manta-trading-backup.cluster`: remove the push line.** The health line carries the Task 10 arguments (`--backup-root @CLUSTER_ROOT@`, `--growth-file @CLUSTER_ROOT@/growth.tsv`, `--growth-flag @CLUSTER_ROOT@/GROWTH-ANOMALY`). Update the host template's header comment (no push interval).
- [x] **Tests: cut down `test/unit/test_setup_backup.py`**
  - [x] A render of the real cluster table: no `sync_wal_offsite`, `--wal-dir`, `--keep-days`, `ARCHIVE-BROKEN` or `RECONCILE-ARMED` anywhere. `--sample-filesystems` appears on the `17/main` health line only. Each rendered script argument is one the target script accepts (parse its `case` arms).
  - [x] Setup in `--rehearse` mode asks for `archive_mode=off` and an empty `archive_command`, and creates no `wal` directory.
  - [x] `test_scratch_root_reports_missing_and_never_applies`: drop the `dir-wal`, `wal-acl-manta` and `arm-file` assertions, and assert that none of the three appears. `test_rehearse_moves_every_cluster_root`: the `17/tick dir-wal` line becomes `17/tick dir-base`.
  - [x] `TestSetupLifecycle.test_production_rules_only_gives_missing_tick`: drop both `wal/` rows, and assert that no `wal/` lifecycle line appears.
  - [x] Delete `test_arm_file_present_is_ok_and_never_created`, `test_interval_constant_defined_once`, `test_fifteen_minute_interval` and `test_bad_interval_refused`.
  - [x] The `_render` helper loses its `interval` parameter, `--interval` and `--keep-days`, and every caller drops the `"60"`. `test_restic_prefix_override_reaches_cron_d_render` drops `--interval 60` and `--keep-days 7`.
  - [x] `test_hourly_interval` becomes `test_render_shape`: 8 jobs (3 per cluster, 2 for the host), no push line, no `--stale-after`, no `@` or `%` left. `test_tick_block`: three lines (health, metadata, weekly), and the push assertion goes.
  - [x] Delete `_archive_command_from_script`, `TestArchiveCommandRecovers` and `TestRunbookConsistency`: the first two read and run `ARCHIVE_COMMAND_TEMPLATE`, which this task removes. The last pins the archive command and restore fallback in runbook 200, which Task 17 removes.
  - Note (Task 12): in `--rehearse` mode setup skips PostgreSQL settings, so its `SKIPPED` line now lists the settings it would ask for; the test reads them there and runs apply mode with `id`, `chown`, `install` and `apt-get` stubbed. As Task 7 did, three tests in `test_cutover_227.py` that render the real cron templates with the retired `--interval` are deleted (Task 14 deletes the file).
  - Note (Tasks 9-12 verification): unit tier 6007 passed, 5 skipped; the only failures were two `test_cutover_267.py::TestVerifyMigrateTarget` cases, which also fail on `main` in this shell (it exports `MT_TIMESCALE_MAINTENANCE_URL`). The three deleted `test_cutover_227.py` cases no longer run. shellcheck: only SC1091. mypy over `src/manta_trading scripts test`: 192 errors in 59 files, the baseline.

**Commit**: `feat: replace the archive alarm with a daily growth alarm and stop WAL archiving` (covers Tasks 9–12. Task 10 changes the health glue's arguments, Task 11 the harness users, and Task 12 the cron line and setup that call them, so no earlier point in between is a working tree.)

### Task 13a: Remove WAL from the restore drill (effort 3)

- [x] **Remove the restore-point step and every WAL dependency** (design, Changed → Quarterly restore drill)
  - [x] `drill_228_steps.py`: delete `step_switch` and `_WAL_POLL_SECONDS`, and the `WAL_WAIT` and `check_reached` imports. In `step_restore_database`, drop the `ctx.wal_dir` argument to `write_scratch_conf` and the `last_restored_segment`/`check_reached` lines after the start. `drill_tick_restore.py`: remove `step_switch` from its import and the `restore point` entry from the step list, import `step_read_production` in place of `step_hold`, and set `CLEANUP_NUMBER` to the new step count. Rewrite every step's expected text that names removed behaviour: "both tick locks taken" (the step becomes "read production"), "recovery reached step 2's segment", and "locks held". Rewrite the module docstrings of `drill_tick_restore.py` and `drill_228_steps.py`: base-only, production read-only with no writes.
  - [x] `drill_228_scratch.py`: `write_scratch_conf` no longer writes `recovery.signal`. Without a restore command or a recovery target, archive recovery never ends, so the server would never leave recovery. Without the file it runs crash recovery from `backup_label` and the WAL that `pg_basebackup -Xs` put in the base, then opens. Update its docstring and `start_scratch`'s. Also remove `restore_command`, its conf line, the `wal_dir` parameter of `scratch_conf_text` and `write_scratch_conf`, `check_reached`, `last_restored_segment` and the `wal_segment_name` import. `drill_228_lifecycle.py`: remove `WAL_WAIT`. `drill_228_context.py`: remove `wal_dir` and `needed_segment`.
  - [x] `drill_228_steps.py`: `step_hold` no longer takes or checks the tick advisory locks. Remove `_take_locks`, `_locks_still_held`, the `TICK_LOCK_KEYS` import, the lock check and the unlock in `step_compare_production`. Rename `step_hold` to `step_read_production`, keeping its privilege, settings and archive-snapshot checks.
  - [x] Start the scratch server. Wait, within the existing `RECOVERY_TIMEOUT`, until it accepts connections and `pg_is_in_recovery()` is false.
- [x] **Tests: update `test_drill_tick_restore.py` and `test_drill_228_host.py`** for the removed step, the renamed step and no lock calls. They pass.
  - [x] `test_drill_228_host.py`: delete `test_restore_command_handles_zst_and_raw`, `test_the_log_parser_reads_the_last_restored_segment`, `test_check_reached` and `test_last_restored_segment_real_log`, which test removed functions. Every call of `write_scratch_conf` drops the `wal` argument: `test_scratch_config_carries_every_required_line`, which also asserts there is no `restore_command` line and no `recovery.signal`, and `test_a_missing_production_setting_raises`.
  - Note (Task 13a): `start_scratch` already waited for the server to accept connections and leave recovery, so only its docstring changed. Also removed as orphaned: `drill_228_host.postgres_value` and the fixture `test/fixtures/drill_228/recovery_log_real.txt`. Step numbers left the docstrings and comments (cleanup is `len(STEPS)`). 62 drill unit tests and 40 drill integration tests pass; mypy stays at the 192-error baseline.

**Commit**: `refactor(reduce): remove WAL replay from the tick restore drill`

### Task 13b: Base-only comparison in the restore drill (effort 3)

- [x] **Per-unit counts**: one helper in `drill_228_fingerprint.py` builds, for a fingerprinted table, `SELECT unit_id, count(*) … GROUP BY unit_id`. Run it on the restored database for each table in `FINGERPRINTED_KEYS`. On production, run it restricted to those `unit_id`s (a bound array parameter), skipping units whose `tick_archive_unit.superseded_by_unit_id` is set in production.
- [x] **`step_compare_production`**: per table, the restored and production counts must be equal for every compared `unit_id` (see Decisions). A mismatch fails with the table, the first differing units and both counts. Remove the whole-table `_row_counts`, the production fingerprint diff and the bookkeeping md5s against production. Rewrite the step's expected text in `drill_tick_restore.py` to match.
- [x] **`drill_228_rebuild.job_order`** returns `(known, unknown)`: `known` is the job directories the restored database's `tick_request` names, in its order; `unknown` is the rest, by name. Its caller in `drill_228_rebuild.py` adopts only `known` and appends `unknown` to `step.seen`. Update the docstring.
- [x] **Tests**
  - [x] Add tests for the per-unit comparison on two throwaway databases: equal units pass; a unit only in "production" (a purchase after the base) passes; a superseded unit is skipped; a unit with one row fewer fails, naming it. Also `job_order` returning unknown directories separately.
  - [x] Update `test_drill_228_fingerprint.py` and the `test/integration/data/test_drill_228_*.py` files. They pass.
  - Note (Task 13b): the comparison is `drill_228_fingerprint.compare_unit_counts`; its tests are in `test/integration/data/test_drill_228_fingerprint.py`. `table_md5`, `_primary_key` and the `table_md5` tests are removed (no caller left). Added choice: a restored database holding no rows in any fingerprinted table fails the step, so an empty restore cannot pass.
  - Note (Task 13b), for the PM: adoption is filtered by job directory. A job the base knows but whose files arrived after the base is still adopted whole, and the rebuild comparison would then report the extra units.

**Commit**: `feat: make the quarterly tick restore drill compare the units the base holds`

### Task 14: Delete the WAL-chain machinery and retired one-shots (effort 2)

- [x] **Confirm Tasks 2–13b are committed and their tests pass before deleting.**
- [x] **Delete the scripts and tests in the design's Removed list** (`sync_wal_offsite.sh`, `prune_wal_archive.sh`, `reconcile_guards.sh`, `offsite_wal_orphans.sh`, `wal_segment_name.py`, `check_archive_health.sh`, `cutover_227_helpers.py`, `cutover_227_tick_backup.py`, `test_wal_offsite.py`, `test_offsite_wal_orphans.py`, `test_wal_segment_name.py`, `test_cutover_227.py`).
  - [x] In kept test files, delete: the `check_archive_health` entry and `TestArchiveHealthRefusal` in `test/unit/test_backup_scripts.py`; `TestPruneWalArchive` and `TestPruneMixedArchive` in `test/unit/test_backup_cron_glue.py`.
  - [x] `cutover_227_host.py`: delete every function and constant with no caller left (`grep` each name across `scripts test`), `tick_commands` among them. It must no longer import `cutover_227_helpers`. Rewrite its module docstring, which names both deleted files.
  - [x] Keep `test/unit/fixtures/cron_main_pre227.txt`: it is a historical capture that `test_backup_clusters.py` still uses (`test_setup_backup.py`'s use went in Task 7).
  - [x] `grep -rnE 'sync_wal_offsite|prune_wal_archive|reconcile_guards|offsite_wal_orphans|wal_segment_name|check_archive_health|cutover_227_helpers|cutover_227_tick_backup|ARCHIVE-BROKEN|RECONCILE-ARMED|BACKUP_ARCHIVE_FLAG|wal-offsite' scripts src deploy test .claude` returns only `test/unit/fixtures/cron_main_pre227.txt`.
  - [x] The whole backup, drill and cutover unit set from Task 0 passes (minus the deleted files), and shellcheck and mypy are no worse than in Task 0.
  - Note (Task 14): the grep returns the fixture and, in `test/unit/test_setup_backup.py`, the assertions that a render of the real table names none of `sync_wal_offsite`, `ARCHIVE-BROKEN` or `RECONCILE-ARMED` (Task 12 requires that test). `cutover_227_host.py` keeps only `env_value`, `require` and `fail`. The README's backup paragraph named a deleted script and is updated.
  - Note (Task 14): the whole unit tier ran: 5921 passed, 5 skipped, 2 failed (`test_cutover_267.py::TestVerifyMigrateTarget`, which also fails on `main` in this shell). The metadata and drill integration files: 37 passed. shellcheck: only SC1091. mypy: 192 errors in 59 files, the baseline.

**Commit**: `refactor(reduce): delete the WAL archive chain scripts and retired 227 cutover`

### Task 15a: Cutover script, Steps 1–4 (effort 3)

- [x] **Write `scripts/cutover_925_no_wal_archive.sh`: its frame and the first four steps from the design's Cutover section, check-then-act, logged, rerunnable**
  - [x] Arguments: `--checkout --env-file --backup-root` (as for `setup-backup.sh`) and `--from <step>`. It refuses unless `id -u` is 0. `id` resolves through `PATH`, as sibling tools do. Every action goes to `<backup-root>/cutover-925.log` and to stdout. Cluster rows come from `deploy/lib/backup_clusters.sh`.
  - [x] Step 1: for each cluster, the newest local `base/<YYYYMMDD>` passes `rclone check --one-way` against B2 (as the cron user, `runuser -u <cron user>`; decide on the exit code only, never on rclone stderr). Then upload `OFFSITE-VERIFIED` if it is absent.
  - [x] Step 2: run `setup-backup.sh`. `setup-backup.sh`'s `run_lib` puts the cluster after the status word. On a cluster still archiving, `pg_settings.sh` prints a first comparison, then `APPLIED` lines, then a fresh comparison in which `archive_mode` still reads `on` until the restart. The gate accepts exactly these non-OK lines per cluster: `DRIFT <cluster> archive_mode 'off' 'on'`, `DRIFT <cluster> archive_command '' '<anything>'` (first pass only), and `PENDING RESTART <cluster> archive_mode`. Any other non-OK line stops the cutover. The test feeds the gate the output of a stubbed `setup-backup.sh` with exactly this shape.
  - [x] Step 3: hold the passes first, as the repo's cutovers do (`cutover_common.hold_timer`/`wait_for_pass_to_end`, here for every unit). Record which `mt-*-pass.timer` units are active and stop them. Wait, within a named bound, until no `mt-*-pass.service` is active; on timeout, start the recorded timers again and fail the step (rerun with `--from 3`). Then restart `postgresql@17-main` and `postgresql@17-tick`, skipping one whose `SHOW archive_mode` is `off`, and wait for `pg_isready` within a named bound. Restart `mt-serve.service` so it reconnects, then start the recorded timers again. Restore the timers on every exit path after they were stopped. Step 4: `archive_mode` is `off` on both, and `setup-backup.sh --check` exits 0.
- [x] **Tests: `test/unit/test_cutover_925.py`, stubs on `PATH`**
  - [x] It refuses when not root. Step 1 refuses on a non-zero `rclone check`, and deletes nothing. Step 2 passes on the stubbed real shape and stops on an extra non-OK line. Step 3 skips a cluster already `off`; it stops and later restarts exactly the timers that were active, and does not restart PostgreSQL while a pass service is active. Step 4 fails when `setup-backup.sh --check` exits 1.
  - Note (Task 15a): the step-2 gate also accepts `MISSING <cluster> lifecycle <prefix> …`, which `setup-backup.sh` prints and never counts; stopping on it would block the cutover while a B2 console rule is absent. `--from` is optional and defaults to step 1. The names the cutover shares with setup, rendering and the weekly job (cron user, cron file, rclone remote, bucket key, base-name pattern, offsite marker, a row's offsite path) moved into `deploy/lib/backup_clusters.sh`, which now defines 3 functions.
  - Note (Task 15a): `test_cutover_925.py` runs the script from a temporary copy of the checkout whose cluster table, root prefix and cron path point into `tmp_path`. 25 tests pass; the unit tier ran 5946 passed, 5 skipped, 2 failed (the `test_cutover_267.py` cases that also fail on `main`); shellcheck only SC1091; mypy at the 192-error baseline.

**Commit**: `feat: add the slice 925 cutover script, steps 1-4`

### Task 15b: Cutover script, Steps 5–7 (effort 3)

- [x] **Add Steps 5–7 to the same script**
  - [x] Step 5 first re-checks step 4's condition itself. It refuses while any `sync_wal_offsite.sh` process is running (`pgrep -f`); a rerun with `--from 5` continues once it has ended. Then, in this order:
    1. Release the interim lock. Kill the PID in `wal-offsite.HELD-BY-925` only if `/proc/<pid>/cmdline` is a `flock` naming `wal-offsite.lock`, and wait until it has exited. Then remove `HELD-BY-925`. A missing PID file, or a PID that is already gone, is logged and skipped.
    2. Delete the local `wal/` contents for both clusters, then `rclone purge` the `wal/` and `17-tick/wal/` prefixes.
    3. Remove `RECONCILE-ARMED` and each root's `ARCHIVE-BROKEN` and `wal-offsite.stamp`. Remove `wal-offsite.lock` last.
  - [x] Step 6 rotates the maintenance password of each cluster row (see Decisions): the row's cluster, its `url_key` (`MT_TIMESCALE_MAINTENANCE_URL` or `MT_TICK_MAINTENANCE_URL`), and the role named by that URL's user (`trading_migrate` or `tick_migrate`). A cluster is skipped when `<backup-root>/cutover-925-rotated-<cluster dir name>.stamp` exists and the env file's URL connects. Otherwise:
    1. Generate a hex password. Build the new URL from the current one, replacing only the password and keeping user, host, port, database and query.
    2. Run `ALTER ROLE <role>` through `runuser -u postgres -- env PGCLUSTER=<cluster> psql`, with the SQL on stdin (never in argv).
    3. Record the env file's owner, group and mode. Update the key with `env_set_key <file> <recorded owner>` (`deploy/lib/env_add_keys.sh`, which leaves the file `0600` and owned by that user), then restore the recorded group and mode.
    4. Confirm a connection with the new URL through `pg_env.sh`, then write the stamp. A rerun after a failure partway generates and applies a fresh password, which is safe.
  - [x] Step 7: for each cluster, take the job line under its `# cluster <name>` block in `/etc/cron.d/manta-trading-backup` whose command is `<checkout>/scripts/backup_health_cron.sh`. Drop the five schedule fields, the user field and the trailing `>/dev/null 2>&1`, and run the rest with `runuser -u <cron user> -- bash -c`. A cluster with no such line fails the step. Print each root's flag files and last log line. The script exits 0 only if every step passed.
- [x] **Tests, in `test/unit/test_cutover_925.py`**
  - [x] `--from 5` with `archive_mode` still `on` deletes nothing. `--from 5` with a stubbed running `sync_wal_offsite.sh` deletes nothing. The interim PID is not killed when its cmdline is not a `flock` on that lock. The lock file is removed only after `HELD-BY-925`.
  - [x] No password in any stub's argv. The env file keeps its owner, group and mode (start from `manta:manta 0640`) and has a new, different password under each of the two keys, with the rest of each URL unchanged and no other line changed. A rerun with both stamps present and connecting URLs runs no `ALTER ROLE`.
  - [x] Step 7 runs the health line parsed from a rendered cron file, and fails when a cluster block has no such line.
  - Note (Task 15b), deviation for the PM: `wal-offsite.HELD-BY-925` holds the PID of the `sleep` that `flock` runs (399100 on 2026-11-30), whose command line is not a `flock`, so the rule as written would never release the real lock. The script kills the PID only when that process holds the lock file open and it, or its parent, is a `flock` naming that file. Afterwards the lock must be free (waited up to 10 s) or the step stops with nothing deleted. A test takes the lock exactly as production's was taken.
  - Note (Task 15b): step 7 passes when each health job exits 0 or 1 and appends its log line; a raised flag is a verdict (`17/main` keeps `BACKUP-STALE` until its first weekly run). Step 5 re-runs step 4's whole check first. Step 6 turns statement logging off in its `ALTER ROLE` session and discards that psql output; the setting names and the `ALTER ROLE` form were checked on the test cluster in a rolled-back transaction (its user is not superuser, so the `SET`s were not run there). The script is about 500 lines, over the 300-line guideline, because the task keeps all steps in one script.
  - Note (Task 15b), for the PM: besides the two keys the cutover rewrites, copies of the old maintenance passwords sit in this checkout's retired `MT_PROOF_226_MAINTENANCE_URL` and in `/home/manta/source/repos/manta/trading-data-api/.env`; both stop connecting after the rotation.
  - Note (Task 15b verification): unit tier 5970 passed, 5 skipped, 2 failed (the `test_cutover_267.py` cases that also fail on `main`); shellcheck only SC1091; mypy at the 192-error baseline.
  - Note (Task 15b): the rotation test now runs twice, from the owner's own group (the `manta:manta 0640` start) and from a supplementary group; `test_cutover_925.py` passes.

**Commit**: `feat: add the slice 925 cutover script, steps 5-7`

### Task 16: Final validation (effort 2)

- [x] **Full touched-area run**
  - [x] Every test file touched or added in Tasks 1–15b (13a, 13b, 15a and 15b included), plus the Task 0 set. Compare with Task 0: no new failures.
  - [x] shellcheck on `scripts/*.sh deploy/*.sh deploy/lib/*.sh`, and mypy with the Task 0 path list. Neither is worse than in Task 0.
- [x] **Read-only live run of the new health path, against production, as `manta`**
  - [x] Run `scripts/backup_health_cron.sh` with the checkout's real `--env-file`, `--url-key MT_TIMESCALE_MAINTENANCE_URL`, the real `--pgdata`, `--system-stamp`, `--base-dir`, `--backup-root /data/backup` and `--sample-filesystems`. Point `--growth-file`, `--stale-flag`, `--growth-flag` and `--log` into a new `mktemp -d` directory. Only `SELECT`, `df` and `du` touch production.
  - [x] The scratch `growth.tsv` has one full row. The output shows `WARN growth: insufficient history (0 days)` and the expected staleness verdicts (`offsite_wal_stale` no longer exists). Write the output as a note, with URLs absent.
  - [x] Copy that row into `test/unit/fixtures/growth/live_row_main.tsv`, and add a `test_growth_tsv.py` case that parses it with `check`, so the parser is tested on the format the sampler really writes. Then remove the scratch directory.
- [x] **Write a note under this task listing each design Success Criterion and the task that verified it.** The `argv` criterion is reported as narrowed (`check_backup_health.sh` takes no URL; see Decisions), and the recorded-history criterion as met on the 2026-11-15 to 11-29 window. The cutover, live drill and `mt data health` criteria are listed as Phase 7; the last holds after the first post-cutover weekly run.
  - Note (Task 16, touched-area run, 2026-11-30): the 20 unit files (the Task 0 set that still exists, plus every file added or touched since) gave 504 passed; the 4 integration files (drill 228 and metadata dump) gave 37 passed. No failures (Task 0: 497 passed, 2 failed). shellcheck: no finding above info; SC1091 rose from 11 to 18 because the new scripts source more libraries, and `shellcheck -x -P SCRIPTDIR` over `scripts/` and `deploy/` is clean. mypy: 192 errors in 59 files, the baseline.
  - Note (Task 16, live run, 2026-11-30 05:22 MST): the clone's `backup_health_cron.sh` ran as `manta` with a cron-like environment (`env -i`), all four outputs in a `mktemp -d` directory, since removed. Run on `17/main` as the task describes, and also on `17/tick` (read-only, without `--sample-filesystems`) so a missing database-size privilege would show before the cutover. Production flag files were not touched. The raised scratch flag wrote one journal line (`manta-backup: BACKUP-STALE raised: weekly_run_failed`), as the script is designed to.
    - `17/main`, exit 1: `WARN growth: insufficient history (0.0 days)`; `FAIL weekly_run_failed: /data/backup/weekly-ok.stamp does not exist — no weekly backup run has finished end to end; tail base.log beside it`; `FAILED stale=weekly_run_failed growth=`; `FLAGS stale=1 growth=0`. Row: `2026-11-30T12:22:42Z 28092563906560 325285498458 791126716416 196446693206` (tab-separated in the file); the filesystem columns agree with `df` and `du`.
    - `17/tick`, exit 0: `WARN growth: insufficient history (0.0 days)`; `FLAGS stale=0 growth=0`; row with `-` in both filesystem columns.
    - No URL appears in any output.
  - Note (Task 16, design Success Criteria and where each was verified):
    - `archive_mode` off on both, no cron entry for the WAL push, `setup-backup.sh --check` exits 0: rendering and setup by Task 12, the gates by Task 15a; on production at the cutover (Phase 7).
    - A weekly run ends with one verified base locally and one on B2, marked and stamped, and a run killed mid-upload keeps the previous base: Tasks 4, 6 and 7 (stubbed `rclone`); a real run is Phase 7.
    - No database URL in any backup process's `argv`: Tasks 4, 5, 9 and 10. **Narrowed** (see Decisions): `check_backup_health.sh` takes no URL; the sampler's `psql` is covered too. #85 closes after the cutover rotates both passwords (Task 15b).
    - Growth check on recorded samples, flat history, sample gap, Sunday base, short history, clearing: Task 8, the Sunday base in Task 10, the sampler's real row in Task 16. **Met on the narrower 2026-11-15 to 11-29 window** (see Decisions).
    - `GROWTH-ANOMALY` in a Claude session and in `mt data health`; a missing URL or no `FLAGS` line raises `BACKUP-STALE`: Tasks 10 and 11.
    - Restore drill on the newest verified tick base with matching per-`unit_id` counts: logic by Tasks 13a and 13b on stubs and throwaway databases; the live drill is Phase 7.
    - Runbook 200 updated: Task 17. `mt data health` clean on both clusters after the cutover: Phase 7, and it holds only after the first post-cutover weekly run.

**Commit**: `test: add a live growth sample row and slice 925 validation notes`

### Task 17: Runbooks (effort 2)

- [x] **`project-documents/user/runbooks/200-backup-and-restore.md`**
  - [x] Remove Step 4 (enable WAL archiving) with its archive command and restore `cp` fallback (no test pins them after Task 12; "If archiving breaks" and its table already left in Task 9), the WAL half of Step 5 and "Point-in-time recovery". Update "Where things live", Step 2 (new `backup_prod.sh` arguments, and a hand run under `flock -n <backup-root>/weekly.lock`), Step 6, Step 7 (cron lines), "The tick cluster" and "Restoring the tick tier" (base-only drill).
  - [x] Add: the weekly flow and the `OFFSITE-VERIFIED` rule; the growth alarm (what `GROWTH-ANOMALY` means, `growth.tsv`, how to read the 24 h and median values, the three constants, the floor-alone threshold for a median ≤ 0, and that a sustained step clears once the new rate is the week's median, about four days); the cutover script and its log; what is given up (design, Value).
  - [x] The Recovery quick reference becomes "unpack the newest base marked `OFFSITE-VERIFIED` and start".
- [x] **`210-host-bootstrap.md`: remove the WAL archive, `dir-wal`, `wal-acl` and `pg_switch_wal` steps, and match the setup item list from Task 12.** In its rclone section, the `b2` remote is `type: s3` (Task 6), not `type: b2`. **`100-production-operations.md`** has no WAL steps; its health-check line naming `ARCHIVE-BROKEN` names `GROWTH-ANOMALY` instead. Update `__readme.md` if it names the removed parts.
- [x] **`grep -niE 'archive_command|wal-offsite|ARCHIVE-BROKEN|RECONCILE|point-in-time|pg_switch_wal|restore_command|dir-wal' project-documents/user/runbooks/*.md` finds only historical notes, each marked as history.**
  - Note (Task 17): the grep's remaining matches are the rows of runbook 200's drill record and runbook 210's acceptance record, both now labelled as history, and three mentions of `scripts/reconcile_tick_spend.py` in runbook 100, which concern tick purchase spend and not the WAL chain. Runbook 200 keeps its step numbers (Step 4 is a one-line removal note) so existing references stay valid; its Step 3 command was updated too (`--env-file`/`--url-key`). Runbook 210's former Steps 11-14 are now Step 11 (restic) and Step 12 (first base backups and health). `test_backup_health.py`, `test_setup_backup.py`, `test_backup_clusters.py`, `test_cutover_925.py` and `test_system_backup.py`: 221 passed; shellcheck has no finding above info. The restore procedures in the rewritten text have not been run. Three stale code comments naming the retired WAL directory or arm file were corrected with this task.

**Commit**: `docs: update backup runbooks for weekly base backups and the growth alarm`
