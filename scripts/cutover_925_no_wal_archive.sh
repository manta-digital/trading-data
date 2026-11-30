#!/usr/bin/env bash
# cutover_925_no_wal_archive.sh — turn WAL archiving off on every cluster of the
# backup tier (slice 925). Run once, as root, from the released checkout, right
# after it is deployed.
#
# Steps, in order; the first failure stops the run:
#   1  the newest local base of each cluster is verified offsite (checksum) and
#      carries the OFFSITE-VERIFIED marker
#   2  setup-backup.sh installs the new cron.d file and sets archive_mode=off;
#      the only complaints accepted are the ones a pending restart explains
#   3  restart the clusters still archiving, with the acquisition passes held
#   4  archive_mode is off on every cluster and setup-backup.sh --check is clean
#
# Every action goes to stdout and to <backup-root>/cutover-925.log. Each step
# checks before it acts, so after fixing a failure re-run with --from <step>.
#
# Usage:
#   sudo scripts/cutover_925_no_wal_archive.sh --checkout <dir> --env-file <path> \
#       --backup-root <dir> [--from <step>]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
LIB_DIR="$SCRIPT_DIR/../deploy/lib"
# shellcheck source=../deploy/lib/env_value.sh
. "$LIB_DIR/env_value.sh"
# shellcheck source=../deploy/lib/backup_clusters.sh
. "$LIB_DIR/backup_clusters.sh"
# Sibling tools resolve by name, with the checkout's own directories as the last
# places searched, so a stub earlier on PATH stands in for them under test.
PATH="$PATH:$SCRIPT_DIR:$SCRIPT_DIR/../deploy"

CLUSTER_TABLE="$SCRIPT_DIR/../deploy/backup-clusters.conf"
LOG_NAME=cutover-925.log
FIRST_STEP=1
LAST_STEP=4
PG_OS_USER=postgres
PASS_TIMER_PATTERN='mt-*-pass.timer'
PASS_SERVICE_PATTERN='mt-*-pass.service'
# A oneshot pass is "activating" for as long as it runs.
RUNNING_STATES=active,activating,deactivating,reloading
SERVE_UNIT=mt-serve.service
PASS_WAIT_SECONDS=7200
PASS_POLL_SECONDS=30
PG_READY_WAIT_SECONDS=300
PG_READY_POLL_SECONDS=5

usage() {
  echo "usage: sudo $0 --checkout <dir> --env-file <path> --backup-root <dir> [--from <step>]" >&2
}
die() { echo "error: $*" >&2; exit "${2:-1}"; }

CHECKOUT=""; ENV_FILE=""; BACKUP_ROOT=""; FROM=$FIRST_STEP
while [ $# -gt 0 ]; do
  case "$1" in
    --checkout)    CHECKOUT="${2:-}"; shift 2 ;;
    --env-file)    ENV_FILE="${2:-}"; shift 2 ;;
    --backup-root) BACKUP_ROOT="${2:-}"; shift 2 ;;
    --from)        FROM="${2:-}"; shift 2 ;;
    *) usage; die "unknown argument: $1" 2 ;;
  esac
done
for pair in "--checkout:$CHECKOUT" "--env-file:$ENV_FILE" "--backup-root:$BACKUP_ROOT"; do
  [ -n "${pair#*:}" ] || { usage; die "${pair%%:*} is required" 2; }
done
[[ $FROM =~ ^[0-9]+$ ]] && [ "$FROM" -ge "$FIRST_STEP" ] && [ "$FROM" -le "$LAST_STEP" ] \
  || { usage; die "--from takes a step from $FIRST_STEP to $LAST_STEP: $FROM" 2; }
[ "$(id -u)" -eq 0 ] || die "must run as root (sudo $0 ...)"
[ -d "$CHECKOUT/scripts" ] || die "not a checkout (no scripts/ directory): $CHECKOUT"
[ -r "$ENV_FILE" ] || die "env file not readable: $ENV_FILE"
[ -d "$BACKUP_ROOT" ] || die "no backup root: $BACKUP_ROOT"
backup_clusters_load "$CLUSTER_TABLE" || die "cluster table rejected: $CLUSTER_TABLE"
BUCKET=$(env_value "$ENV_FILE" "$BC_BUCKET_KEY")
[ -n "$BUCKET" ] || die "$BC_BUCKET_KEY not in $ENV_FILE"
BUCKET_REMOTE="$BC_RCLONE_REMOTE:$BUCKET"
LOG="$BACKUP_ROOT/$LOG_NAME"

# --- Logging and the users the work runs as ----------------------------------
STEP=$FROM
log() { printf '%s %s\n' "$(date -Is)" "$*" | tee -a "$LOG"; }
fail() { log "FAILED step $STEP: $*"; exit 1; }
# logged <command...>: run it, with the command and its output in the log.
logged() {
  log "\$ $*"
  "$@" 2>&1 | tee -a "$LOG"
}
as_cron() { runuser -u "$BC_CRON_USER" -- "$@"; }
# as_postgres <cluster> <command...>
as_postgres() {
  local cluster=$1; shift
  runuser -u "$PG_OS_USER" -- env PGCLUSTER="$cluster" "$@"
}
setup_backup() {
  setup-backup.sh --checkout "$CHECKOUT" --env-file "$ENV_FILE" --backup-root "$BACKUP_ROOT" "$@"
}
archive_mode_of() { as_postgres "$1" psql -X -At -v ON_ERROR_STOP=1 -c 'SHOW archive_mode'; }

# --- Step 1: the newest base is safe offsite ---------------------------------
newest_base() { # <base-dir>
  find "$1" -mindepth 1 -maxdepth 1 -type d -printf '%f\n' | grep -E "$BC_BASE_NAME_RE" | sort | tail -1
}

verify_offsite() { # <row>
  local base_dir="${BC_ROOT[$1]}/base" name remote listing
  name=$(newest_base "$base_dir") || fail "no base backup under $base_dir"
  remote="$(backup_cluster_remote "$BUCKET_REMOTE" "$1")/base/$name"
  # The exit code alone decides.
  logged as_cron rclone check "$base_dir/$name" "$remote" --one-way \
    || fail "$base_dir/$name does not match $remote; nothing deleted"
  listing=$(as_cron rclone lsf --files-only "$remote") || fail "cannot list $remote"
  if grep -qxF "$BC_OFFSITE_MARKER" <<< "$listing"; then
    log "OK $remote/$BC_OFFSITE_MARKER"
  else
    logged as_cron rclone touch "$remote/$BC_OFFSITE_MARKER" || fail "cannot upload the marker to $remote"
  fi
}

step_1() {
  local i
  for i in "${!BC_CLUSTER[@]}"; do verify_offsite "$i"; done
}

# --- Step 2: new cron file and archive_mode=off ------------------------------
# While a cluster still archives, pg_settings.sh reports the drift, applies it,
# and reports again: archive_mode reads `on` until the restart. archive_command
# takes effect at once, so it may differ in the first report only.
gate_accepts() { # <line> <clusters whose archive_command was applied>
  local line=$1 applied=$2 cluster
  for cluster in "${BC_CLUSTER[@]}"; do
    case "$line" in
      "DRIFT $cluster archive_mode 'off' 'on'" | "PENDING RESTART $cluster archive_mode") return 0 ;;
      "DRIFT $cluster archive_command '' '"*"'")
        [[ $applied == *" $cluster "* ]] || return 0 ;;
    esac
  done
  # setup-backup.sh prints a missing B2 lifecycle rule and never counts it.
  [[ $line =~ ^MISSING\ [^\ ]+\ lifecycle\  ]]
}

setup_gate() { # <setup-backup.sh output>
  local line cluster item applied=" " refused=0
  while IFS= read -r line; do
    case "$line" in
      "APPLIED "*)
        read -r _ cluster item _ <<< "$line"
        [ "${item:-}" != archive_command ] || applied+="$cluster " ;;
      "DRIFT "* | "MISSING "* | "PENDING RESTART "* | "ERROR"*)
        gate_accepts "$line" "$applied" || { log "not accepted: $line"; refused=1; } ;;
    esac
  done <<< "$1"
  [ "$refused" -eq 0 ] || fail "setup-backup.sh reports more than the pending archive_mode restart"
}

step_2() {
  local output rc=0
  log "\$ setup-backup.sh (apply)"
  output=$(setup_backup 2>&1) || rc=$?
  printf '%s\n' "$output" | tee -a "$LOG"
  grep -q '^SUMMARY ' <<< "$output" || fail "setup-backup.sh did not finish (exit $rc)"
  setup_gate "$output"
}

# --- Step 3: restart, with the passes held -----------------------------------
HELD_TIMERS=()

release_pass_timers() {
  local unit failed=0
  for unit in "${HELD_TIMERS[@]}"; do
    logged systemctl start "$unit" || { log "could not start $unit"; failed=1; }
  done
  HELD_TIMERS=()
  return "$failed"
}

hold_pass_timers() {
  local units unit
  units=$(systemctl list-units --type=timer --state=active --plain --no-legend "$PASS_TIMER_PATTERN") \
    || fail "cannot list the pass timers"
  # Whatever ends this script from here on, the timers are started again.
  trap release_pass_timers EXIT
  while read -r unit _; do
    [ -n "$unit" ] || continue
    HELD_TIMERS+=("$unit")
    logged systemctl stop "$unit" || fail "cannot stop $unit"
  done <<< "$units"
}

wait_for_passes() {
  local running waited=0
  while true; do
    running=$(systemctl list-units --type=service --state="$RUNNING_STATES" --plain --no-legend \
      "$PASS_SERVICE_PATTERN") || fail "cannot list the pass services"
    [ -n "$running" ] || return 0
    [ "$waited" -lt "$PASS_WAIT_SECONDS" ] \
      || fail "a pass is still running after ${PASS_WAIT_SECONDS}s: $running (rerun with --from 3)"
    log "waiting for a pass to end: ${running%% *}"
    sleep "$PASS_POLL_SECONDS"
    waited=$((waited + PASS_POLL_SECONDS))
  done
}

wait_for_postgres() { # <cluster>
  local waited=0
  until as_postgres "$1" pg_isready -q; do
    [ "$waited" -lt "$PG_READY_WAIT_SECONDS" ] \
      || fail "$1 not accepting connections after ${PG_READY_WAIT_SECONDS}s"
    sleep "$PG_READY_POLL_SECONDS"
    waited=$((waited + PG_READY_POLL_SECONDS))
  done
  log "OK $1 accepts connections"
}

step_3() {
  local cluster mode
  hold_pass_timers
  wait_for_passes
  for cluster in "${BC_CLUSTER[@]}"; do
    mode=$(archive_mode_of "$cluster") || fail "cannot read archive_mode of $cluster"
    if [ "$mode" = off ]; then
      log "OK $cluster archive_mode is already off: not restarted"
      continue
    fi
    logged systemctl restart "postgresql@${cluster/\//-}" || fail "cannot restart $cluster"
    wait_for_postgres "$cluster"
  done
  logged systemctl try-restart "$SERVE_UNIT" || fail "cannot restart $SERVE_UNIT"
  release_pass_timers || fail "a pass timer did not start again"
}

# --- Step 4: archiving is off and the host matches the release ---------------
confirm_not_archiving() {
  local cluster mode output rc=0
  for cluster in "${BC_CLUSTER[@]}"; do
    mode=$(archive_mode_of "$cluster") || fail "cannot read archive_mode of $cluster"
    [ "$mode" = off ] || fail "$cluster archive_mode is '$mode', not off"
    log "OK $cluster archive_mode off"
  done
  log "\$ setup-backup.sh --check"
  output=$(setup_backup --check 2>&1) || rc=$?
  printf '%s\n' "$output" | tee -a "$LOG"
  [ "$rc" -eq 0 ] || fail "setup-backup.sh --check exited $rc"
}

step_4() { confirm_not_archiving; }

# --- Run ---------------------------------------------------------------------
log "cutover 925: from step $FROM, checkout $CHECKOUT"
for ((STEP = FROM; STEP <= LAST_STEP; STEP++)); do
  log "==> Step $STEP"
  "step_$STEP"
  log "PASS step $STEP"
done
log "cutover 925 complete"
