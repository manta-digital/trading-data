#!/usr/bin/env bash
# check_backup_health.sh — the backup tier's health check (slices 920, 925).
#
# Checks that each backup tier finished recently, that the filesystem holding
# pg_wal has room, and that nothing grew abnormally in the last 24 hours. Every
# failure is named on its own FAIL line; the last line is always
# `FLAGS stale=<n> growth=<m>`, the per-class counts the cron glue turns into
# the two flag files. Read-only; it connects to no database.
#
# The checks, their class, and the flag the class drives:
#   wal_disk_low         stale   BACKUP-STALE    pg_wal filesystem below the free-space floor
#   system_backup_stale  stale   BACKUP-STALE    --system-stamp missing or older than the limit
#   weekly_base_stale    stale   BACKUP-STALE    newest base/<YYYYMMDD> older than the limit
#   weekly_run_failed    stale   BACKUP-STALE    weekly-ok.stamp (beside --base-dir) missing or older than the limit
#   growth_wal           growth  GROWTH-ANOMALY  size of the pg_wal folder grew far above its usual amount
#   growth_db_size       growth  GROWTH-ANOMALY  total database size, likewise
#   growth_root_fs       growth  GROWTH-ANOMALY  used bytes of /, likewise
#   growth_data_fs       growth  GROWTH-ANOMALY  used bytes of the backup filesystem outside the backup root, likewise
#   growth_uncheckable   growth  GROWTH-ANOMALY  growth_tsv.py failed or gave no verdict
#
# When anything failed, the line before FLAGS is `FAILED stale=<names,csv>
# growth=<names,csv>` so the glue's journal lines name each flag's own failures.
#
# Usage:
#   check_backup_health.sh --pgdata <dir> --system-stamp <file> --base-dir <dir> \
#       --growth-file <file>
#
# All arguments are required and explicit (915 D5): a check aimed by ambient
# configuration can silently watch the wrong cluster or directory.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# Sibling tools resolve by name, with this script's own directory as the last
# place searched, so a stub earlier on PATH stands in for them under test.
PATH="$PATH:$SCRIPT_DIR"

# Free-space floor for the pg_wal filesystem, in percent.
MIN_FREE_PCT=15
SYSTEM_BACKUP_STALE_DAYS=2
WEEKLY_BASE_STALE_DAYS=9
# cron_weekly_backup.sh touches this only when the whole run (verified base,
# offsite copy and its marker, removal of older bases) finished; 8 days = one
# missed Sunday (issue #84).
WEEKLY_RUN_STALE_DAYS=8
WEEKLY_OK_STAMP_NAME=weekly-ok.stamp
# A metric is abnormal when its 24-hour growth exceeds both RATIO times the
# median of the prior days and the floor. With less history than the minimum
# the check warns instead of judging.
GROWTH_ANOMALY_RATIO=3
GROWTH_ANOMALY_FLOOR_GIB=5
GROWTH_MIN_HISTORY_DAYS=3
# A line growth_tsv.py prints once it has judged something. Output without one
# means the check did not run, whatever the exit code says.
GROWTH_VERDICT_RE='^((PASS|WARN|INFO) growth:|FAIL growth_[a-z_]+:)'

# The one place a check's class is defined. Counted into the FLAGS line by
# name; a FAIL whose name is not listed here is counted as UNLISTED_CLASS
# (an unknown failure is a suspect backup tier until proven otherwise).
declare -A CHECK_CLASS=(
  [wal_disk_low]=stale
  [system_backup_stale]=stale
  [weekly_base_stale]=stale
  [weekly_run_failed]=stale
  [growth_wal]=growth
  [growth_db_size]=growth
  [growth_root_fs]=growth
  [growth_data_fs]=growth
  [growth_uncheckable]=growth
)
UNLISTED_CLASS=stale

usage() {
  echo "usage: $0 --pgdata <dir> --system-stamp <file> --base-dir <dir> --growth-file <file>" >&2
}

PGDATA_DIR=""; SYSTEM_STAMP=""; BASE_DIR=""; GROWTH_FILE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --pgdata)       PGDATA_DIR="${2:-}"; shift 2 ;;
    --system-stamp) SYSTEM_STAMP="${2:-}"; shift 2 ;;
    --base-dir)     BASE_DIR="${2:-}"; shift 2 ;;
    --growth-file)  GROWTH_FILE="${2:-}"; shift 2 ;;
    *) echo "error: unknown argument: $1" >&2; usage; exit 2 ;;
  esac
done
[ -n "$PGDATA_DIR" ] || { echo "error: --pgdata is required" >&2; usage; exit 2; }
[ -n "$SYSTEM_STAMP" ] || { echo "error: --system-stamp is required" >&2; usage; exit 2; }
[ -n "$BASE_DIR" ] || { echo "error: --base-dir is required" >&2; usage; exit 2; }
[ -n "$GROWTH_FILE" ] || { echo "error: --growth-file is required" >&2; usage; exit 2; }

FAILURES=()

# --- wal_disk_low: a full pg_wal filesystem stops the cluster, and the growth
# check measures rates, not free space.
USED_PCT=$(df --output=pcent "$PGDATA_DIR" | tail -1 | tr -d ' %')
FREE_PCT=$((100 - USED_PCT))
if [ "$FREE_PCT" -lt "$MIN_FREE_PCT" ]; then
  FAILURES+=("wal_disk_low: ${FREE_PCT}% free on the filesystem holding $PGDATA_DIR (floor ${MIN_FREE_PCT}%)")
fi

# --- Stale checks: a stamp is written only on success, so its age is the time
# since the tier last completed.
NOW=$(date +%s)
stamp_age_min() {
  echo $(( (NOW - $(stat -c %Y "$1")) / 60 ))
}

SYSTEM_STALE_MIN=$((SYSTEM_BACKUP_STALE_DAYS * 1440))
if [ ! -f "$SYSTEM_STAMP" ]; then
  FAILURES+=("system_backup_stale: restic stamp $SYSTEM_STAMP does not exist — the system backup has never succeeded here")
elif [ "$(stamp_age_min "$SYSTEM_STAMP")" -gt "$SYSTEM_STALE_MIN" ]; then
  FAILURES+=("system_backup_stale: restic stamp $SYSTEM_STAMP is $(stamp_age_min "$SYSTEM_STAMP") min old (limit ${SYSTEM_BACKUP_STALE_DAYS} days)")
fi

# The directory name is the date; mtime is not (a prune touches it).
NEWEST_BASE=$(find "$BASE_DIR" -maxdepth 1 -mindepth 1 -type d -name '[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]' -printf '%f\n' 2>/dev/null | sort | tail -1 || true)
if [ -z "$NEWEST_BASE" ]; then
  FAILURES+=("weekly_base_stale: no dated base backup directory under $BASE_DIR")
else
  BASE_AGE_DAYS=$(( (NOW - $(date -d "$NEWEST_BASE" +%s)) / 86400 ))
  if [ "$BASE_AGE_DAYS" -gt "$WEEKLY_BASE_STALE_DAYS" ]; then
    FAILURES+=("weekly_base_stale: newest base backup $BASE_DIR/$NEWEST_BASE is ${BASE_AGE_DAYS} days old (limit ${WEEKLY_BASE_STALE_DAYS} days)")
  fi
fi

# A base can exist while the rest of the weekly run failed (the offsite mirror
# cancelled every week from 2026-10-25 to 2026-11-15 and nothing said so).
WEEKLY_OK_STAMP="$(dirname "$BASE_DIR")/$WEEKLY_OK_STAMP_NAME"
WEEKLY_RUN_STALE_MIN=$((WEEKLY_RUN_STALE_DAYS * 1440))
if [ ! -f "$WEEKLY_OK_STAMP" ]; then
  FAILURES+=("weekly_run_failed: $WEEKLY_OK_STAMP does not exist — no weekly backup run has finished end to end; tail base.log beside it")
elif [ "$(stamp_age_min "$WEEKLY_OK_STAMP")" -gt "$WEEKLY_RUN_STALE_MIN" ]; then
  FAILURES+=("weekly_run_failed: last complete weekly backup run was $(( $(stamp_age_min "$WEEKLY_OK_STAMP") / 1440 )) days ago (limit ${WEEKLY_RUN_STALE_DAYS} days); tail base.log beside $WEEKLY_OK_STAMP")
fi

# --- Growth: growth_tsv.py judges the samples the cron glue appended. Its FAIL
# lines join the failures above; its other lines are printed as they are.
GROWTH_RC=0
GROWTH_OUTPUT=$(growth_tsv.py check --file "$GROWTH_FILE" --ratio "$GROWTH_ANOMALY_RATIO" \
  --floor-gib "$GROWTH_ANOMALY_FLOOR_GIB" --min-history-days "$GROWTH_MIN_HISTORY_DAYS" 2>&1) || GROWTH_RC=$?
while IFS= read -r line; do
  case "$line" in
    "FAIL "*) FAILURES+=("${line#FAIL }") ;;
    ?*) echo "$line" ;;
  esac
done <<< "$GROWTH_OUTPUT"
if [ "$GROWTH_RC" -ne 0 ] || ! grep -Eq "$GROWTH_VERDICT_RE" <<< "$GROWTH_OUTPUT"; then
  FAILURES+=("growth_uncheckable: growth_tsv.py check of $GROWTH_FILE exited $GROWTH_RC without a complete verdict")
fi

# --- Report: the FAIL lines, then two machine-readable lines for the cron glue:
# names per class (only when something failed), then the counts line, always last.
STALE_COUNT=0; GROWTH_COUNT=0; STALE_NAMES=""; GROWTH_NAMES=""
for f in "${FAILURES[@]}"; do
  echo "FAIL $f"
  name="${f%%:*}"
  class="${CHECK_CLASS[$name]:-$UNLISTED_CLASS}"
  case "$class" in
    stale)  STALE_COUNT=$((STALE_COUNT + 1)); STALE_NAMES+="${STALE_NAMES:+,}$name" ;;
    growth) GROWTH_COUNT=$((GROWTH_COUNT + 1)); GROWTH_NAMES+="${GROWTH_NAMES:+,}$name" ;;
  esac
done
[ "$((STALE_COUNT + GROWTH_COUNT))" -eq 0 ] || echo "FAILED stale=$STALE_NAMES growth=$GROWTH_NAMES"
echo "FLAGS stale=$STALE_COUNT growth=$GROWTH_COUNT"
[ "$((STALE_COUNT + GROWTH_COUNT))" -eq 0 ]
