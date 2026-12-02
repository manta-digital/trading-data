---
docType: review
layer: project
reviewType: code
slice: weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm
targetKind: slice
rulesSource: project
projectRules: [general.md, python.md, shell.md, sql.md, testing.md]
project: trading-data
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/925-slice.weekly-base-backups-without-wal-archiving-and-a-daily-growth-alarm.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261202
dateUpdated: 20261202
reviewedSha: a76c75013989006e151d3ec0724f1ef4c4a5a6e1
reviewedBlob: 805ca58ec298cf6cd484c45f18cac9ead000d1e0
reviewedBlobCurrent: true
injected: []
filesRead:
  - "scripts/cron_weekly_backup.sh"
  - "scripts/backup_health_cron.sh"
  - "scripts/cutover_925_no_wal_archive.sh"
  - "deploy/lib/pg_env.sh"
  - "deploy/lib/env_add_keys.sh"
  - "deploy/lib/env_value.sh"
  - "scripts/backup_prod.sh"
  - "scripts/growth_tsv.py"
  - "scripts/cutover_227_host.py"
  - "scripts/cutover_common.py"
  - "scripts/check_backup_health.sh"
  - "src/manta_trading/cli/commands/health_backup.py"
  - "test/unit/test_backup_clusters.py"
  - "deploy/lib/pg_settings.sh"
  - "src/manta_trading/data/tick/manifest_pass.py"
  - "src/manta_trading/data/tick/ingest_select.py"
  - "test/_prod_url_guard.py"
  - "test/unit/test_backup_scripts.py"
  - "scripts/drill_228_fingerprint.py"
searches:
  - "grep prune_wal_archive|sync_wal_offsite|reconcile_guards|offsite_wal_orphans|wal_segment_name|check_archive_health|cutover_227_tick_backup|cutover_227_helpers|cron_weekly_base\\.sh|BACKUP_ARCHIVE_FLAG|ARCHIVE-BROKEN|WAL_OFFSITE_INTERVAL_MIN|table_md5|postgres_value|last_restored_segment|cron_main_pre227|t\u2026 in /home/manta/source/repos/manta/trading-data"
  - "grep def env_value|def tick_remote|CRON_FILE\\s*=|TICK\\s*=\\s*\"17/tick\"|MAIN\\s*=\\s*\"17/main\"|BUCKET_KEY\\s*=|RCLONE_REMOTE\\s*= in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep (--interval|--keep-days|--stale-after|--stamp |--wal-dir|--flag ) in /home/manta/source/repos/manta/trading-data"
  - "grep ^\\| `|\u2192 ` in /home/manta/source/repos/manta/trading-data/project-documents/user/runbooks/200-backup-and-restore.md"
  - "grep MAINTENANCE_URL|trading_migrate|tick_migrate in /home/manta/source/repos/manta/trading-data"
  - "grep forbid|FORBID in /home/manta/source/repos/manta/trading-data"
  - "grep superseded_by_unit_id|tick_archive_unit\\b.*(status|closed|sealed|open)|is_closed|is_sealed in /home/manta/source/repos/manta/trading-data/src"
  - "grep \"MT_TIMESCALE\" \\+ \"_MAINTENANCE_URL\"|\"MT_TICK\" \\+ \"_MAINTENANCE_URL\"|from cutover_common import|from cutover_227_host import in /home/manta/source/repos/manta/trading-data"
  - "grep def test_|parametrize in /home/manta/source/repos/manta/trading-data/test/unit/test_cutover_925.py"
  - "grep \\[0-9\\]\\{8\\}|\\[0-9\\]\\[0-9\\]\\[0-9\\]\\[0-9\\]\\[0-9\\]\\[0-9\\]\\[0-9\\]\\[0-9\\]|\\\\d\\{8\\}|/etc/cron\\.d/manta-trading-backup|OFFSITE-VERIFIED in /home/manta/source/repos/manta/trading-data"
  - "grep PATH=|sudo in /home/manta/source/repos/manta/trading-data/deploy/setup-backup.sh"
  - "grep def compare_unit_counts|SUPERSEDED_SQL = |S3_UPLOAD_CONCURRENCY=|S3_CHUNK_SIZE=|def unit_counts|differences \\+=  in /home/manta/source/repos/manta/trading-data/scripts"
  - "grep from cutover_common import \\(|env_value|from cutover_227_host import require in /home/manta/source/repos/manta/trading-data/scripts/cutover_234_tick_wiring.py"
turns: 36
promptTokens: 5853261
cachedTokens: 5213955
cacheWriteTokens: 639272
completionTokens: 110659
durationSeconds: 487.7
costUsd: 1.409202
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: concern
    category: security-hygiene
    summary: "Root-run script resolves host tools through the caller's PATH"
    location: "scripts/cutover_925_no_wal_archive.sh:38"
  - id: F002
    severity: concern
    category: consistency-rot
    summary: "Two `env_value` readers with different semantics"
    location: "scripts/cutover_common.py:241"
  - id: F003
    severity: concern
    category: correctness
    summary: "Drill's per-unit check may fail on units that change after the base (unverified)"
    location: "scripts/drill_228_fingerprint.py:211"
  - id: F004
    severity: concern
    category: correctness
    summary: "`take_sample` exports PG* variables into the parent shell, not a subshell"
    location: "scripts/backup_health_cron.sh#take_sample"
  - id: F005
    severity: concern
    category: correctness
    summary: "`pg_env_export` refusal messages can print the scheme-check text but `pg_env_load` returns the wrong status on a missing key"
    location: "deploy/lib/pg_env.sh#pg_env_load"
  - id: F006
    severity: note
    category: test-debt
    summary: "Restored-versus-production check is now row counts only"
    location: "scripts/drill_228_steps.py#step_compare_production"
  - id: F007
    severity: note
    category: performance-resource
    summary: "The growth sampler can stack, race, and never times out its database read"
    location: "scripts/backup_health_cron.sh:96"
  - id: F008
    severity: note
    category: performance-resource
    summary: "Offsite upload settings hold up to 1 GiB of buffers on the database host"
    location: "scripts/offsite_sync.sh:20-21"
  - id: F009
    severity: note
    category: test-debt
    summary: "A test pins the number of functions that sourcing defines"
    location: "test/unit/test_backup_clusters.py:213"
  - id: F010
    severity: note
    category: architectural-decay
    summary: "`--forbid-conf-line` has no production caller now"
    location: "deploy/lib/pg_settings.sh:46"
  - id: F011
    severity: note
    category: documentation-drift
    summary: "`cutover_common.py` docstring describes an older scope"
    location: "scripts/cutover_common.py:1"
  - id: F012
    severity: pass
    category: security-hygiene
    summary: "Database credentials stay out of argv in the backup and cutover paths"
    location: "scripts/cutover_925_no_wal_archive.sh:393-401"
  - id: F013
    severity: pass
    category: correctness
    summary: "Weekly base deletion waits for verification in both places"
    location: "scripts/cron_weekly_backup.sh:95-118"
  - id: F014
    severity: note
    category: correctness
    summary: "`_pg_env_decode` uses `printf -v char '%b'` on `\\x$hex`"
    location: "deploy/lib/pg_env.sh#_pg_env_decode"
  - id: F015
    severity: note
    category: other
    summary: "`cutover_925` step 6 passes the new password on the `psql` stdin, which the stub records in argv only for the connect check"
    location: "scripts/cutover_925_no_wal_archive.sh#set_role_password"
  - id: F016
    severity: note
    category: test-debt
    summary: "Several rendered-cron and test assertions depend on exact whitespace in the cron template"
    location: "test/unit/test_setup_backup.py#TestRenderCron"
---

# Review: code — slice 925

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $1.0459 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.3633 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | scripts/cutover_925_no_wal_archive.sh | cutover_925 is a 506-line bash script that holds state and parses processes |
| haiku-xhigh | architectural-decay | CONCERN | scripts/check_backup_health.sh:116 | Base-directory pattern is spelled out in two more places |

## Findings

### [CONCERN] Root-run script resolves host tools through the caller's PATH

The script runs as root and does `PATH="$PATH:$SCRIPT_DIR:$SCRIPT_DIR/../deploy"`, which keeps the invoker's PATH first. Root-run tools such as `systemctl`, `pgrep`, `kill`, `flock`, and `chgrp`, and `setup-backup.sh` (line 117), are then found through that PATH. Plain `sudo` usually resets PATH through `secure_path`. `sudo -E`, or a root shell started from a user session, does not. In that case a user-writable directory earlier in PATH can supply a root-run binary. I suggest a fixed system PATH, with stub directories for tests injected through an explicit variable.

Reviewer: haiku-xhigh

### [CONCERN] Two `env_value` readers with different semantics

`cutover_common.env_value` is a Python dotenv parser. It accepts an `export ` prefix and strips quotes at both ends. `cutover_227_host.py:16` is a second `env_value` that shells out to `deploy/lib/env_value.sh`, which matches only `^KEY=` and strips every `"` anywhere. The 228 drill imports the bash one (`drill_228_context.py:25`, `drill_tick_restore.py:33`). cutover_234 imports the Python one (`cutover_234_tick_wiring.py:65, 119, 131, 168`), and line 131 reads the backup-tier key `MT_TIMESCALE_MAINTENANCE_URL`. A `.env` line written as `export KEY=…` is therefore read by one path and not the other. `env_value.sh` describes itself as "the one way the backup tier reads a key", which is not true while two readers exist.

Reviewer: haiku-xhigh

### [CONCERN] Drill's per-unit check may fail on units that change after the base (unverified)

`compare_unit_counts` treats every unit the restored database holds as frozen. It skips only units with `superseded_by_unit_id` set (`SUPERSEDED_SQL`, lines 173-176). Two cases could fail the drill. First, a unit still ingesting when the base was taken, if ingest commits a unit over several transactions. Second, a unit reopened after a provider hole, which carries `reopened_at` (`src/manta_trading/data/tick/manifest_pass.py:259-273`). The ingest path already excludes reopened units (`src/manta_trading/data/tick/ingest_select.py:90`), so the schema treats them as a separate state and the drill does not. I did not confirm whether a reopened unit's rows can change in production. That question needs an answer before the next quarterly run.

Reviewer: haiku-xhigh

### [CONCERN] `take_sample` exports PG* variables into the parent shell, not a subshell

The comment on `take_sample` says "Run it in a subshell: it exports PG* variables." The call site is `SAMPLE_OUTPUT=$(take_sample "$DB_URL" 2>&1)`, and command substitution does run in a subshell, so the export stays contained. The comment is accurate for this call. However, `take_sample` also depends on `pg_env_export` returning 1 and `sample_failed` setting the exit status, and the `|| GLUE_GROWTH=$SAMPLE_CHECK` branch relies on the substitution's exit code. That is correct as written. Confirm that no future caller invokes `take_sample` directly, since the comment is the only guard.

Reviewer: haiku

### [CONCERN] `pg_env_export` refusal messages can print the scheme-check text but `pg_env_load` returns the wrong status on a missing key

`pg_env_load` calls `url="$(env_value "$1" "$2")"` and then tests `[ -z "$url" ]`. Under `set -e` in a caller, a failing `env_value` inside `$(...)` inside a `local url=` assignment is not caught separately, so the failure is masked by the `local` builtin's return status of 0. The explicit `-z` test still catches an empty result, so the net behaviour is probably correct. Split the declaration from the assignment (`local url; url=$(...)`) to make the intent explicit and avoid masking.

Reviewer: haiku

### [NOTE] Restored-versus-production check is now row counts only

The old step compared `tick_trade` fingerprints and bookkeeping md5s with production. The new step compares only per-unit row counts. The rebuild step still hashes content, but it compares the rebuild with the restored database, not with production. A wrong value in an unchanged restored unit therefore passes both production-facing comparisons. The trade-off is reasonable because the base is older, but the module docstring of `scripts/drill_tick_restore.py` still says the restore "matches production". Either narrow that wording or add a per-unit hash over units with no rows after the base time.

Reviewer: haiku-xhigh

### [NOTE] The growth sampler can stack, race, and never times out its database read

`psql` runs with no timeout. `pg_env_export` accepts no query parameter except `sslmode` (`deploy/lib/pg_env.sh:75-76`), so the URL cannot carry `connect_timeout` either. The health cron job has no `flock`. A hung database therefore holds one run, and the next cron run starts beside it. Both then call `growth_tsv.py append` (`scripts/growth_tsv.py:109-122`), which is an unlocked read-modify-write, so one run can drop the other's sample. The weekly job already uses the `flock` pattern, and this job should too.

Reviewer: haiku-xhigh

### [NOTE] Offsite upload settings hold up to 1 GiB of buffers on the database host

`--s3-upload-concurrency 16` with `--s3-chunk-size 64M` lets rclone hold up to 16 × 64 MiB = 1 GiB of upload buffers at once. The comment records the bandwidth measurement that motivated the change but not the memory cost. This host also runs the Postgres cluster. The setting is probably fine, but the memory cost belongs in the comment.

Reviewer: haiku-xhigh

### [NOTE] A test pins the number of functions that sourcing defines

`declare -F | wc -l == 3` tests the implementation. This diff had to change the value from 2 to 3 for a helper that changes no behaviour. The real property is that sourcing produces no output and no side effects. I suggest asserting that property directly, plus the existence of the named functions.

Reviewer: haiku-xhigh

### [NOTE] `--forbid-conf-line` has no production caller now

`setup-backup.sh` no longer passes `--forbid-conf-line archive_command`. The option, its `FORBIDDEN` array, and its loop (`pg_settings.sh:46-47`, `:141`) remain, and only `test_setup_backup.py:537` still uses them. Either remove the feature and its test, or record why it is kept.

Reviewer: haiku-xhigh

### [NOTE] `cutover_common.py` docstring describes an older scope

The module docstring says the file holds helpers "shared by the Kalshi cutover scripts (slice 267)". It now also holds `Step`, `StepFailed`, and `StepStatus`, which the 228 drill and the 234 tick cutover import (`cutover_234_checks.py:17`, `drill_228_steps.py:20`). The docstring should say so.

Reviewer: haiku-xhigh

### [PASS] Database credentials stay out of argv in the backup and cutover paths

I checked the paths directly. The backup scripts hand the URL to libpq through `PG*` variables (`scripts/backup_prod.sh:137`, `scripts/backup_health_cron.sh:113-118`). The cutover sends its `ALTER ROLE` statement on stdin from a bash builtin, so no process argv contains the password. The `.env` rewrite goes through bash functions in `deploy/lib/env_add_keys.sh`. Grep finds no remaining `--db-url` in the backup scripts; the surviving hits are in unrelated developer tools. `test_pg_env.py`, `test_backup_scripts.py`, and `test_cutover_925.py` cover these properties.

Reviewer: haiku-xhigh

### [PASS] Weekly base deletion waits for verification in both places

The order is: `backup_prod.sh`, then `offsite_sync.sh`, then the marker upload, then the offsite listing, then the offsite purge, then the local removal, then the success stamp. Each failing step exits before any deletion. Every removal is limited to `BC_BASE_NAME_RE` names other than today's. `test/unit/test_weekly_backup.py` covers failure at the upload, touch, list, and purge steps.

Reviewer: haiku-xhigh

### [NOTE] `_pg_env_decode` uses `printf -v char '%b'` on `\x$hex`

The `hex != 00` guard prevents a NUL byte. The `%b` format with `\x` handles two-digit hex. This is correct for the stated inputs. No change needed.

Reviewer: haiku

### [NOTE] `cutover_925` step 6 passes the new password on the `psql` stdin, which the stub records in argv only for the connect check

The password is sent on stdin, so it stays out of argv. The test asserts this against the stub's argv. That is consistent with the design. No finding.

Reviewer: haiku

### [NOTE] Several rendered-cron and test assertions depend on exact whitespace in the cron template

The render-shape tests match literal substrings such as `"--backup-root /data/backup/17-tick "` with a trailing space. These are brittle against template edits but are not wrong for the current template. Leave as is unless the template is reformatted.

Reviewer: haiku

### Run Digest

- Response length: 9454 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 36
- Tokens — prompt / cached / cache write / completion / reasoning: 5853261 / 5213955 / 639272 / 110659 / not computed
- Duration: 487.7 s
- Cost: $1.41
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
