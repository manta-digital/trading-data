#!/usr/bin/env bash
# backup_health_cron.sh — cron glue for the backup health check (slices 920, 925).
#
# Appends one growth sample to --growth-file, runs check_backup_health.sh, and
# turns the result into two flag files: --stale-flag (BACKUP-STALE) when a
# backup tier is stale or cannot be checked, and --growth-flag (GROWTH-ANOMALY)
# when something grew abnormally or could not be sampled. Each is removed when
# its count returns to 0.
#
# The sample is the cluster's total database size, read with the URL the env
# file holds under --url-key (handed to psql in PG* variables, never on the
# command line). With --sample-filesystems it also records the size of the pg_wal
# folder and the used bytes of / and of --backup-root's filesystem outside the
# backup root. The folder's size, not the WAL written: written WAL is recycled,
# and reading the folder needs pg_monitor, which the tick role lacks (the tick
# cluster's pg_wal is on the backup filesystem, which production's sample covers). A sample
# that fails at any step appends nothing and is a growth failure. A missing URL
# is a stale failure: no sample is taken, and the checker, which needs no URL,
# still runs. So is a checker that prints no summary.
#
# Delivery: the flag files, one `logger -t manta-backup` line per flag
# transition (naming the flag and the FAIL names), and one line per run in
# --log. Nothing pushes to a person; the host has no mail transport.
#
# Usage:
#   backup_health_cron.sh --env-file <path> --url-key <MT_KEY> --pgdata <dir> \
#       --system-stamp <file> --base-dir <dir> --backup-root <dir> \
#       --growth-file <file> [--sample-filesystems] --stale-flag <path> \
#       --growth-flag <path> --log <path>
#
# The env file is never sourced (the $-in-password trap).
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../deploy/lib/env_value.sh
. "$SCRIPT_DIR/../deploy/lib/env_value.sh"
# shellcheck source=../deploy/lib/pg_env.sh
. "$SCRIPT_DIR/../deploy/lib/pg_env.sh"
# shellcheck source=../deploy/lib/backup_clusters.sh
. "$SCRIPT_DIR/../deploy/lib/backup_clusters.sh"
# Sibling tools resolve by name, with this script's own directory as the last
# place searched, so a stub earlier on PATH stands in for them under test.
PATH="$PATH:$SCRIPT_DIR"

LOGGER_TAG=manta-backup
STALE_FLAG_TITLE="A BACKUP TIER IS STALE — see the backup-and-restore runbook"
GROWTH_FLAG_TITLE="ABNORMAL GROWTH — see the backup-and-restore runbook"
# The names the glue's own failures carry, beside the checker's check names.
CANNOT_CHECK=cannot_check
SAMPLE_CHECK=growth
DB_SIZE_SQL="SELECT sum(pg_database_size(datname)) FROM pg_database"
WAL_DIR_SQL="SELECT sum(size) FROM pg_ls_waldir()"

usage() {
  echo "usage: $0 --env-file <path> --url-key <MT_KEY> --pgdata <dir> --system-stamp <file> --base-dir <dir> --backup-root <dir> --growth-file <file> [--sample-filesystems] --stale-flag <path> --growth-flag <path> --log <path>" >&2
}

ENV_FILE=""; URL_KEY=""; PGDATA_DIR=""; SYSTEM_STAMP=""; BASE_DIR=""; BACKUP_ROOT=""
GROWTH_FILE=""; SAMPLE_FILESYSTEMS=0; STALE_FLAG=""; GROWTH_FLAG=""; LOG=""
while [ $# -gt 0 ]; do
  case "$1" in
    --env-file)     ENV_FILE="${2:-}"; shift 2 ;;
    --url-key)      URL_KEY="${2:-}"; shift 2 ;;
    --pgdata)       PGDATA_DIR="${2:-}"; shift 2 ;;
    --system-stamp) SYSTEM_STAMP="${2:-}"; shift 2 ;;
    --base-dir)     BASE_DIR="${2:-}"; shift 2 ;;
    --backup-root)  BACKUP_ROOT="${2:-}"; shift 2 ;;
    --growth-file)  GROWTH_FILE="${2:-}"; shift 2 ;;
    --sample-filesystems) SAMPLE_FILESYSTEMS=1; shift ;;
    --stale-flag)   STALE_FLAG="${2:-}"; shift 2 ;;
    --growth-flag)  GROWTH_FLAG="${2:-}"; shift 2 ;;
    --log)          LOG="${2:-}"; shift 2 ;;
    *) echo "error: unknown argument: $1" >&2; usage; exit 2 ;;
  esac
done
for pair in "--env-file:$ENV_FILE" "--url-key:$URL_KEY" "--pgdata:$PGDATA_DIR" \
            "--system-stamp:$SYSTEM_STAMP" "--base-dir:$BASE_DIR" "--backup-root:$BACKUP_ROOT" \
            "--growth-file:$GROWTH_FILE" "--stale-flag:$STALE_FLAG" \
            "--growth-flag:$GROWTH_FLAG" "--log:$LOG"; do
  [ -n "${pair#*:}" ] || { echo "error: ${pair%%:*} is required" >&2; usage; exit 2; }
done
[[ $URL_KEY =~ $BC_URL_KEY_RE ]] || { echo "error: --url-key $URL_KEY does not match $BC_URL_KEY_RE" >&2; usage; exit 2; }

sample_failed() {
  echo "FAIL $SAMPLE_CHECK: sample failed ($1)"
  return 1
}

used_bytes() {
  df -B1 --output=used "$1" | tail -1 | tr -d ' '
}

# take_sample <url>: append one row to the growth file, or append nothing and
# name the step that failed. Run it in a subshell: it exports PG* variables.
take_sample() {
  local wal_bytes db_bytes root_used fs_used root_size
  local filesystems=()
  pg_env_export "$1" || { sample_failed url; return; }
  db_bytes=$(psql -X -At -v ON_ERROR_STOP=1 -c "$DB_SIZE_SQL") || { sample_failed psql; return; }
  if [ "$SAMPLE_FILESYSTEMS" -eq 1 ]; then
    wal_bytes=$(psql -X -At -v ON_ERROR_STOP=1 -c "$WAL_DIR_SQL") || { sample_failed psql; return; }
    root_used=$(used_bytes /) || { sample_failed df; return; }
    fs_used=$(used_bytes "$BACKUP_ROOT") || { sample_failed df; return; }
    # The backup root is left out: a weekly base briefly doubles it on disk.
    root_size=$(du -sb "$BACKUP_ROOT" | cut -f1) || { sample_failed du; return; }
    filesystems=(--wal-dir-bytes "$wal_bytes" --root-used-bytes "$root_used"
      --data-used-bytes "$((fs_used - root_size))")
  fi
  growth_tsv.py append --file "$GROWTH_FILE" --db-bytes "$db_bytes" \
    "${filesystems[@]}" || { sample_failed append; return; }
}

# The glue's own failures: FAIL lines ahead of the checker's output, and the
# class each one counts in.
GLUE_OUTPUT=""; GLUE_STALE=""; GLUE_GROWTH=""

DB_URL=$(env_value "$ENV_FILE" "$URL_KEY" 2>/dev/null)
if [ -z "$DB_URL" ]; then
  GLUE_STALE=$CANNOT_CHECK
  GLUE_OUTPUT="FAIL $CANNOT_CHECK: $URL_KEY not found in $ENV_FILE"$'\n'
else
  SAMPLE_OUTPUT=$(take_sample "$DB_URL" 2>&1) || GLUE_GROWTH=$SAMPLE_CHECK
  [ -z "$SAMPLE_OUTPUT" ] || GLUE_OUTPUT="$SAMPLE_OUTPUT"$'\n'
fi

CHECKER_OUTPUT=$(check_backup_health.sh --pgdata "$PGDATA_DIR" --system-stamp "$SYSTEM_STAMP" \
  --base-dir "$BASE_DIR" --growth-file "$GROWTH_FILE" 2>&1)

# The summary line is the contract. Without one the checker did not finish,
# which is itself a stale-class alarm.
STALE_COUNT=0; GROWTH_COUNT=0
SUMMARY=$(grep '^FLAGS stale=[0-9]* growth=[0-9]*$' <<< "$CHECKER_OUTPUT" | tail -1)
if [ -n "$SUMMARY" ]; then
  STALE_COUNT=${SUMMARY#FLAGS stale=}; STALE_COUNT=${STALE_COUNT%% *}
  GROWTH_COUNT=${SUMMARY##* growth=}
else
  GLUE_STALE="${GLUE_STALE:-$CANNOT_CHECK}"
  GLUE_OUTPUT="FAIL $CANNOT_CHECK: no FLAGS summary from check_backup_health.sh"$'\n'"$GLUE_OUTPUT"
fi
[ -z "$GLUE_STALE" ] || STALE_COUNT=$((STALE_COUNT + 1))
[ -z "$GLUE_GROWTH" ] || GROWTH_COUNT=$((GROWTH_COUNT + 1))
OUTPUT="$GLUE_OUTPUT$CHECKER_OUTPUT"

# class_names <class>: the failed check names of one class, comma separated,
# from the last `FAILED stale=<a,b> growth=<c>` line.
class_names() {
  local line; line=$(grep '^FAILED ' <<< "$OUTPUT" | tail -1)
  line=${line#*"$1="}; echo "${line%% *}"
}

# When the glue failed something itself, a further FAILED line adds those names
# to the checker's, so the journal and `mt data health` attribute them.
if [ -n "$GLUE_STALE$GLUE_GROWTH" ]; then
  STALE_NAMES=$(class_names stale); GROWTH_NAMES=$(class_names growth)
  STALE_NAMES+="${STALE_NAMES:+${GLUE_STALE:+,}}$GLUE_STALE"
  GROWTH_NAMES+="${GROWTH_NAMES:+${GLUE_GROWTH:+,}}$GLUE_GROWTH"
  OUTPUT+=$'\n'"FAILED stale=$STALE_NAMES growth=$GROWTH_NAMES"
fi

NOW=$(date -Is)
echo "$NOW $(tr '\n' ' ' <<< "$OUTPUT")" >> "$LOG"

# set_flag <path> <count> <title> <class>: write the flag when count>0, remove it
# otherwise. The flag's own prior existence is the transition memory: a
# journal line is written only when it appears or disappears.
set_flag() {
  local path="$1" count="$2" title="$3" names
  local was_raised=0
  [ ! -e "$path" ] || was_raised=1
  if [ "$count" -gt 0 ]; then
    {
      echo "$title"
      echo "detected: $NOW"
      echo "$OUTPUT"
    } > "$path"
    names=$(class_names "$4")
    [ "$was_raised" -eq 1 ] || logger -t "$LOGGER_TAG" "$(basename "$path") raised: ${names//,/ }"
  else
    rm -f "$path"
    [ "$was_raised" -eq 0 ] || logger -t "$LOGGER_TAG" "$(basename "$path") cleared"
  fi
}

set_flag "$STALE_FLAG" "$STALE_COUNT" "$STALE_FLAG_TITLE" stale
set_flag "$GROWTH_FLAG" "$GROWTH_COUNT" "$GROWTH_FLAG_TITLE" growth

[ "$((STALE_COUNT + GROWTH_COUNT))" -eq 0 ]
