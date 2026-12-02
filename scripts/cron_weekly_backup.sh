#!/usr/bin/env bash
# cron_weekly_backup.sh — cron.d glue for the weekly base backup (slice 925).
# One verified base per cluster, locally and offsite.
#
# In order:
#   0. take <backup-root>/weekly.lock, then remove the <date>.inprogress and
#      <date>.verify directories a killed earlier run left behind
#   1. base backup, verified (backup_prod.sh; a base that already exists for
#      today is verified again and kept)
#   2. offsite copy, verified by checksum (offsite_sync.sh)
#   3. upload the empty <remote-base>/<date>/OFFSITE-VERIFIED marker; a restore
#      uses the newest base that has one, so an upload killed partway is never
#      picked
#   4. purge every other <remote-base>/<YYYYMMDD>
#   5. remove every other <base-dir>/<YYYYMMDD>
#   6. touch <backup-root>/weekly-ok.stamp
#
# Deletion comes last: nothing older is removed until the new base is verified
# in both places, so a run that fails at any step leaves the previous base where
# it was, locally and offsite. Only directories named YYYYMMDD are ever
# deleted, and never the one this run verified.
#
# Usage:
#   cron_weekly_backup.sh --env-file <path> --url-key <MT_KEY> [--replication-host <host>] \
#       --backup-root <dir> --base-dir <dir> --remote-base <rclone-path>
#
# --url-key names the env key holding the cluster's URL; --replication-host
# replaces that URL's host (production's replication is admitted from localhost
# only). Both go to backup_prod.sh, which reads the URL itself.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../deploy/lib/backup_clusters.sh
. "$SCRIPT_DIR/../deploy/lib/backup_clusters.sh"
# Sibling tools resolve by name, with this script's own directory as the last
# place searched, so a stub earlier on PATH stands in for them under test.
PATH="$PATH:$SCRIPT_DIR"

LOGGER_TAG=manta-backup
LOCK_NAME=weekly.lock
SUCCESS_STAMP_NAME=weekly-ok.stamp
LEFTOVER_NAME_RE='^[0-9]{8}\.(inprogress|verify)$'

usage() {
  echo "usage: $0 --env-file <path> --url-key <MT_KEY> [--replication-host <host>] --backup-root <dir> --base-dir <dir> --remote-base <rclone-path>" >&2
}
log() { echo "$*"; logger -t "$LOGGER_TAG" "weekly backup: $*"; }
die() { echo "error: $*" >&2; logger -t "$LOGGER_TAG" "weekly backup: $*"; exit 1; }

ENV_FILE=""; URL_KEY=""; REPLICATION_HOST=""; BACKUP_ROOT=""; BASE_DIR=""; REMOTE_BASE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --env-file)    ENV_FILE="${2:-}"; shift 2 ;;
    --url-key)     URL_KEY="${2:-}"; shift 2 ;;
    --replication-host)
      REPLICATION_HOST="${2:-}"
      [ -n "$REPLICATION_HOST" ] || { usage; echo "error: --replication-host needs a value" >&2; exit 2; }
      shift 2 ;;
    --backup-root) BACKUP_ROOT="${2:-}"; shift 2 ;;
    --base-dir)    BASE_DIR="${2:-}"; shift 2 ;;
    --remote-base) REMOTE_BASE="${2:-}"; shift 2 ;;
    *) usage; echo "error: unknown argument: $1" >&2; exit 2 ;;
  esac
done
for pair in "--env-file:$ENV_FILE" "--url-key:$URL_KEY" "--backup-root:$BACKUP_ROOT" \
            "--base-dir:$BASE_DIR" "--remote-base:$REMOTE_BASE"; do
  [ -n "${pair#*:}" ] || { usage; echo "error: ${pair%%:*} is required" >&2; exit 2; }
done
[[ $URL_KEY =~ $BC_URL_KEY_RE ]] || { usage; echo "error: --url-key $URL_KEY does not match $BC_URL_KEY_RE" >&2; exit 2; }

# The lock is held on a descriptor that child processes inherit, so it stays
# held while any part of a run is still copying.
LOCK="$BACKUP_ROOT/$LOCK_NAME"
exec {LOCK_FD}>>"$LOCK" || die "cannot open $LOCK"
flock -n "$LOCK_FD" || die "$LOCK is held by another run; nothing done"

echo "=== weekly backup run: $(date -Is) ==="

# Never bases, and under the lock none belongs to a running copy. Removing them
# first frees their space before backup_prod.sh checks free space.
for path in "$BASE_DIR"/*; do
  [[ $(basename "$path") =~ $LEFTOVER_NAME_RE ]] || continue
  rm -rf "$path" || die "cannot remove leftover $path"
  log "removed leftover $path"
done

DATE_STAMP=$(date +%Y%m%d)
BASE="$BASE_DIR/$DATE_STAMP"
REMOTE="$REMOTE_BASE/$DATE_STAMP"

BACKUP_ARGS=(--env-file "$ENV_FILE" --url-key "$URL_KEY" --dest "$BASE")
if [ -n "$REPLICATION_HOST" ]; then
  BACKUP_ARGS+=(--replication-host "$REPLICATION_HOST")
fi
backup_prod.sh "${BACKUP_ARGS[@]}" \
  || die "base backup failed (backup_prod.sh exit $?); nothing deleted"
offsite_sync.sh --source "$BASE" --remote "$REMOTE" \
  || die "offsite copy of $BASE failed (offsite_sync.sh exit $?); nothing deleted"
# B2 refuses CreateBucket to a bucket-scoped key, so touch skips the bucket check.
rclone touch "$REMOTE/$BC_OFFSITE_MARKER" --s3-no-check-bucket \
  || die "cannot upload $REMOTE/$BC_OFFSITE_MARKER; nothing deleted"
log "base verified locally and offsite: $REMOTE"

OFFSITE_DIRS=$(rclone lsf --dirs-only "$REMOTE_BASE") \
  || die "cannot list $REMOTE_BASE; nothing deleted"
while IFS= read -r name; do
  name="${name%/}"
  [[ $name =~ $BC_BASE_NAME_RE && $name != "$DATE_STAMP" ]] || continue
  rclone purge "$REMOTE_BASE/$name" || die "cannot purge $REMOTE_BASE/$name"
  log "removed offsite base $REMOTE_BASE/$name"
done <<< "$OFFSITE_DIRS"

for path in "$BASE_DIR"/*; do
  name=$(basename "$path")
  [[ -d $path && $name =~ $BC_BASE_NAME_RE && $name != "$DATE_STAMP" ]] || continue
  rm -rf "$path" || die "cannot remove local base $path"
  log "removed local base $path"
done

# The only success marker: check_backup_health.sh fails weekly_run_failed
# when it ages past one missed week.
touch "$BACKUP_ROOT/$SUCCESS_STAMP_NAME" || die "cannot write $BACKUP_ROOT/$SUCCESS_STAMP_NAME"
echo "=== weekly backup done: $(date -Is) ==="
