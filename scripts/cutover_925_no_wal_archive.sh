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
#   5  release the interim WAL push lock, then delete the WAL archives, local and
#      offsite, and the files of the WAL chain
#   6  rotate each cluster's maintenance password and write it to the env file
#   7  run each cluster's installed health check and show its flags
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
# shellcheck source=../deploy/lib/pg_env.sh
. "$LIB_DIR/pg_env.sh"
# shellcheck source=../deploy/lib/env_add_keys.sh
. "$LIB_DIR/env_add_keys.sh"
# shellcheck source=../deploy/lib/backup_clusters.sh
. "$LIB_DIR/backup_clusters.sh"
# Sibling tools resolve by name, with the checkout's own directories as the last
# places searched, so a stub earlier on PATH stands in for them under test.
PATH="$PATH:$SCRIPT_DIR:$SCRIPT_DIR/../deploy"

CLUSTER_TABLE="$SCRIPT_DIR/../deploy/backup-clusters.conf"
LOG_NAME=cutover-925.log
FIRST_STEP=1
LAST_STEP=7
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
# The WAL chain this slice retires: what each cluster root holds of it.
WAL_DIR_NAME=wal
WAL_PUSH_SCRIPT=sync_wal_offsite.sh
LOCK_NAME=wal-offsite.lock
# Names the process holding the lock by hand since 2026-11-29.
HELD_NAME=wal-offsite.HELD-BY-925
RETIRED_FILES=(RECONCILE-ARMED ARCHIVE-BROKEN wal-offsite.stamp)
LOCK_WAIT_SECONDS=10
EXIT_WAIT_POLLS=30
PASSWORD_BYTES=24
ROLE_NAME_RE='^[a-z_][a-z0-9_]*$'
ROTATED_STAMP_PREFIX=cutover-925-rotated-
HEALTH_SCRIPT=backup_health_cron.sh
CRON_DISCARD='>/dev/null 2>&1'
# The health job exits 1 when it raised a flag; both are a completed check.
HEALTH_RAN_EXITS=(0 1)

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
    # B2 refuses CreateBucket to a bucket-scoped key, so touch skips the bucket check.
    logged as_cron rclone touch "$remote/$BC_OFFSITE_MARKER" --s3-no-check-bucket || fail "cannot upload the marker to $remote"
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

# --- Step 5: retire the WAL chain --------------------------------------------
refuse_while_pushing() {
  local rc=0
  pgrep -f "$WAL_PUSH_SCRIPT" >/dev/null || rc=$?
  case "$rc" in
    0) fail "a $WAL_PUSH_SCRIPT is still running; rerun with --from 5 once it has ended" ;;
    1) log "OK no WAL push is running" ;;
    *) fail "pgrep exited $rc" ;;
  esac
}

is_flock_on() { # <pid> <lock>
  local -a argv=()
  local arg
  [ -r "/proc/$1/cmdline" ] || return 1
  mapfile -d '' -t argv < "/proc/$1/cmdline"
  [ "${#argv[@]}" -gt 0 ] && [ "${argv[0]##*/}" = flock ] || return 1
  for arg in "${argv[@]:1}"; do
    [ "$arg" != "$2" ] || return 0
  done
  return 1
}

holds_open() { # <pid> <file>
  local fd
  for fd in "/proc/$1/fd/"*; do
    [ ! "$fd" -ef "$2" ] || return 0
  done
  return 1
}

# The held-by file records the PID of the command flock runs, so the process
# itself or its parent must be the flock on this lock, and it must hold the lock
# open. A recycled PID matches neither.
holds_interim_lock() { # <pid> <lock>
  local parent
  holds_open "$1" "$2" || return 1
  is_flock_on "$1" "$2" && return 0
  parent=$(awk '/^PPid:/ {print $2}' "/proc/$1/status") || return 1
  is_flock_on "$parent" "$2"
}

stop_process() { # <pid>
  local polls=0
  logged kill "$1" || fail "cannot kill $1"
  while [ -d "/proc/$1" ]; do
    [ "$polls" -lt "$EXIT_WAIT_POLLS" ] || fail "process $1 did not exit"
    sleep 1
    polls=$((polls + 1))
  done
  log "process $1 has exited"
}

release_interim_lock() { # <cluster root>
  local held="$1/$HELD_NAME" lock="$1/$LOCK_NAME" pid=""
  if [ ! -f "$held" ]; then
    log "no $held: no interim lock to release"
  else
    read -r pid < "$held" || true
    if ! [[ $pid =~ ^[0-9]+$ ]]; then
      log "$held holds no PID: nothing to kill"
    elif [ ! -d "/proc/$pid" ]; then
      log "process $pid is already gone"
    elif holds_interim_lock "$pid" "$lock"; then
      stop_process "$pid"
    else
      log "process $pid is not the flock holding $lock: not killed"
    fi
  fi
  # Nothing the lock guards is deleted while anyone still holds it.
  [ ! -e "$lock" ] || flock -w "$LOCK_WAIT_SECONDS" "$lock" true \
    || fail "$lock is still held; nothing deleted"
  [ ! -e "$held" ] || remove_file "$held"
}

remove_file() { # <path>
  rm -f "$1" || fail "cannot remove $1"
  log "removed $1"
}

delete_local_wal() { # <cluster root>
  local dir="$1/$WAL_DIR_NAME" count
  if [ ! -d "$dir" ]; then log "no $dir"; return; fi
  count=$(find "$dir" -mindepth 1 | wc -l) || fail "cannot list $dir"
  log "deleting $count entries in $dir"
  logged find "$dir" -mindepth 1 -delete || fail "cannot empty $dir"
}

purge_offsite_wal() { # <row>
  local parent listing
  parent=$(backup_cluster_remote "$BUCKET_REMOTE" "$1")
  listing=$(as_cron rclone lsf --dirs-only "$parent") || fail "cannot list $parent"
  if ! grep -qxF "$WAL_DIR_NAME/" <<< "$listing"; then
    log "no $parent/$WAL_DIR_NAME"
    return
  fi
  logged as_cron rclone purge "$parent/$WAL_DIR_NAME" || fail "cannot purge $parent/$WAL_DIR_NAME"
}

step_5() {
  local i root name
  confirm_not_archiving
  refuse_while_pushing
  for root in "${BC_ROOT[@]}"; do release_interim_lock "$root"; done
  for root in "${BC_ROOT[@]}"; do delete_local_wal "$root"; done
  for i in "${!BC_CLUSTER[@]}"; do purge_offsite_wal "$i"; done
  for root in "${BC_ROOT[@]}"; do
    for name in "${RETIRED_FILES[@]}"; do
      [ ! -e "$root/$name" ] || remove_file "$root/$name"
    done
  done
  for root in "${BC_ROOT[@]}"; do
    [ ! -e "$root/$LOCK_NAME" ] || remove_file "$root/$LOCK_NAME"
  done
}

# --- Step 6: rotate the maintenance passwords --------------------------------
url_connects() { # <url>
  (pg_env_export "$1" && psql -X -At -v ON_ERROR_STOP=1 -c 'SELECT 1') >/dev/null 2>&1
}

# The statement goes on stdin, so the password is in no argv. Statement logging
# is off for this session and psql's output is discarded, so it reaches no log.
set_role_password() { # <cluster> <role> <password>
  printf '%s\n' \
    "SET log_statement = 'none';" \
    "SET log_min_duration_statement = -1;" \
    "SET log_min_error_statement = panic;" \
    "SET pg_stat_statements.track_utility = off;" \
    "ALTER ROLE \"$2\" PASSWORD '$3';" \
    | as_postgres "$1" psql -X -q -v ON_ERROR_STOP=1 -d postgres >/dev/null 2>&1
}

# Replace the URL on the env file's KEY line, leaving the line's quoting, every
# other line, and the file's owner, group and mode as they were.
replace_env_url() { # <key> <old url> <new url>
  local line owner group mode
  line=$(grep -m1 "^$1=" "$ENV_FILE") || return 1
  [[ $line == *"$2"* ]] || return 1
  line=${line/"$2"/"$3"}
  read -r owner group mode <<< "$(stat -c '%U %G %a' "$ENV_FILE")"
  env_set_key "$ENV_FILE" "$owner" "$line" >/dev/null || return 1
  chgrp "$group" "$ENV_FILE" && chmod "$mode" "$ENV_FILE"
}

rotate_password() { # <row>
  local cluster=${BC_CLUSTER[$1]} key=${BC_URL_KEY[$1]} stamp url new_url role password
  stamp="$BACKUP_ROOT/$ROTATED_STAMP_PREFIX${cluster/\//-}.stamp"
  url=$(env_value "$ENV_FILE" "$key")
  [ -n "$url" ] || fail "$key is not in $ENV_FILE"
  if [ -e "$stamp" ] && url_connects "$url"; then
    log "OK $cluster password already rotated"
    return
  fi
  role=$(pg_env_export "$url" && printf '%s' "$PGUSER") || fail "$key is not a usable URL"
  [[ $role =~ $ROLE_NAME_RE ]] || fail "$key names a role that is not a plain identifier"
  password=$(openssl rand -hex "$PASSWORD_BYTES") || fail "cannot generate a password"
  new_url=$(pg_env_with_password "$url" "$password") || fail "cannot rebuild $key"
  set_role_password "$cluster" "$role" "$password" || fail "ALTER ROLE $role on $cluster failed"
  log "changed the password of $role on $cluster"
  replace_env_url "$key" "$url" "$new_url" \
    || fail "cannot write $key to $ENV_FILE (rerun with --from 6)"
  url_connects "$(env_value "$ENV_FILE" "$key")" \
    || fail "$key does not connect after the change (rerun with --from 6)"
  touch "$stamp" || fail "cannot write $stamp"
  log "OK $key in $ENV_FILE connects with the new password"
}

step_6() {
  local i
  for i in "${!BC_CLUSTER[@]}"; do rotate_password "$i"; done
}

# --- Step 7: the new health check --------------------------------------------
# The command of the cluster's health job in the installed cron.d file: the line
# without its schedule, user and output redirection.
health_command() { # <cluster>
  local line command inside=0 job="$CHECKOUT/scripts/$HEALTH_SCRIPT "
  while IFS= read -r line; do
    case "$line" in
      "# cluster $1") inside=1; continue ;;
      "#"*) inside=0 ;;
    esac
    [ "$inside" -eq 1 ] && [[ $line =~ ^([^[:space:]]+[[:space:]]+){6}(.*)$ ]] || continue
    command=${BASH_REMATCH[2]}
    [[ $command == "$job"* ]] || continue
    printf '%s\n' "${command%"$CRON_DISCARD"}"
    return 0
  done < "$BC_CRON_FILE"
  return 1
}

option_of() { # <command> <option>
  local -a words
  local i
  read -r -a words <<< "$1"
  for i in "${!words[@]}"; do
    if [ "${words[$i]}" = "$2" ]; then printf '%s\n' "${words[$((i + 1))]}"; return 0; fi
  done
  return 1
}

line_count() { if [ -f "$1" ]; then wc -l < "$1"; else echo 0; fi; }

run_health() { # <cluster>
  local command health_log flag path before rc=0
  command=$(health_command "$1") || fail "$BC_CRON_FILE has no health job for $1"
  health_log=$(option_of "$command" --log) || fail "the health job for $1 names no --log"
  before=$(line_count "$health_log")
  logged as_cron bash -c "$command" || rc=$?
  [[ " ${HEALTH_RAN_EXITS[*]} " == *" $rc "* ]] || fail "the health check of $1 exited $rc"
  [ "$(line_count "$health_log")" -gt "$before" ] || fail "the health check of $1 logged nothing"
  for flag in --stale-flag --growth-flag; do
    path=$(option_of "$command" "$flag") || fail "the health job for $1 names no $flag"
    if [ -f "$path" ]; then
      log "$1 flag raised: $path"
      tee -a "$LOG" < "$path"
    else
      log "$1 no $path"
    fi
  done
  log "$1 last health log line: $(tail -n 1 "$health_log")"
}

step_7() {
  local cluster
  for cluster in "${BC_CLUSTER[@]}"; do run_health "$cluster"; done
}

# --- Run ---------------------------------------------------------------------
log "cutover 925: from step $FROM, checkout $CHECKOUT"
for ((STEP = FROM; STEP <= LAST_STEP; STEP++)); do
  log "==> Step $STEP"
  "step_$STEP"
  log "PASS step $STEP"
done
log "cutover 925 complete"
