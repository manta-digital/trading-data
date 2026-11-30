#!/usr/bin/env bash
# backup_clusters.sh — read deploy/backup-clusters.conf (slice 227, TD2).
#
# Source it, then: backup_clusters_load <file>. On success it fills parallel
# arrays, one element per row in file order:
#   BC_CLUSTER BC_URL_KEY BC_ROOT BC_REMOTE BC_REPL_HOST BC_METADATA_CRON
#   BC_WEEKLY_CRON
# `-` is kept as `-` (callers test for it). On any malformed row it prints an
# error naming the line to stderr and returns 1; the arrays are then partial
# and must not be used. scripts/backup_clusters.py applies the same rules.
#
# backup_clusters_print <file> loads and prints one tab-separated row per
# cluster (the parity tests read it). backup_cluster_remote <bucket-root> <row>
# prints that row's offsite root. Sourcing runs nothing: it defines functions and
# the names the backup tier's scripts share.

# 2 single fields + 2 paths + host + 2 x 5 cron fields.
BC_TOKENS_PER_ROW=15
# Shared by setup-backup.sh, render_cron.sh, the weekly backup and the cutover;
# each is defined here only.
# shellcheck disable=SC2034  # read by the scripts that source this file
{
  BC_CRON_USER=manta
  BC_CRON_FILE=/etc/cron.d/manta-trading-backup
  BC_RCLONE_REMOTE=b2
  BC_BUCKET_KEY=MT_BACKUP_S3_BUCKET
  # A base backup's directory name, locally and offsite.
  BC_BASE_NAME_RE='^[0-9]{8}$'
  # Uploaded beside a base once its offsite copy is verified by checksum.
  BC_OFFSITE_MARKER=OFFSITE-VERIFIED
}
BC_URL_KEY_RE='^MT_[A-Z0-9_]+$'
BC_ROOT_PREFIX=/data/
# Every token reaches a root-installed cron line: names, paths and hosts are
# held to this charset, the cron fields to cron's (review F007).
BC_TOKEN_RE='^[A-Za-z0-9._/-]+$'
BC_CRON_FIELD_RE='^[0-9*/,-]+$'

backup_clusters_load() {
  local file=$1 line n=0 i
  local -a f
  BC_CLUSTER=(); BC_URL_KEY=(); BC_ROOT=(); BC_REMOTE=(); BC_REPL_HOST=()
  BC_METADATA_CRON=(); BC_WEEKLY_CRON=()
  [ -r "$file" ] || { echo "backup-clusters: cannot read $file" >&2; return 1; }
  while IFS= read -r line || [ -n "$line" ]; do
    n=$((n + 1))
    line=${line%%#*}
    read -r -a f <<< "$line"
    [ "${#f[@]}" -gt 0 ] || continue
    if [ "${#f[@]}" -ne "$BC_TOKENS_PER_ROW" ]; then
      echo "backup-clusters: $file line $n: expected $BC_TOKENS_PER_ROW fields, got ${#f[@]}" >&2; return 1
    fi
    for i in 0 1 2 3 4; do
      if ! [[ ${f[$i]} =~ $BC_TOKEN_RE ]]; then
        echo "backup-clusters: $file line $n: field '${f[$i]}' has characters outside $BC_TOKEN_RE" >&2; return 1
      fi
    done
    for i in 5 6 7 8 9 10 11 12 13 14; do
      if ! [[ ${f[$i]} =~ $BC_CRON_FIELD_RE ]]; then
        echo "backup-clusters: $file line $n: cron field '${f[$i]}' has characters outside $BC_CRON_FIELD_RE" >&2; return 1
      fi
    done
    for i in "${!BC_CLUSTER[@]}"; do
      if [ "${BC_CLUSTER[$i]}" = "${f[0]}" ]; then
        echo "backup-clusters: $file line $n: duplicate cluster ${f[0]}" >&2; return 1
      fi
    done
    if ! [[ ${f[1]} =~ $BC_URL_KEY_RE ]]; then
      echo "backup-clusters: $file line $n: url_key ${f[1]} does not match $BC_URL_KEY_RE" >&2; return 1
    fi
    case "${f[2]}" in
      "$BC_ROOT_PREFIX"?*) ;;
      *) echo "backup-clusters: $file line $n: backup_root ${f[2]} is not an absolute path under $BC_ROOT_PREFIX" >&2; return 1 ;;
    esac
    case "/${f[2]}/" in
      */../*) echo "backup-clusters: $file line $n: backup_root ${f[2]} has a '..' segment" >&2; return 1 ;;
    esac
    BC_CLUSTER+=("${f[0]}"); BC_URL_KEY+=("${f[1]}"); BC_ROOT+=("${f[2]}")
    BC_REMOTE+=("${f[3]}"); BC_REPL_HOST+=("${f[4]}")
    BC_METADATA_CRON+=("${f[*]:5:5}"); BC_WEEKLY_CRON+=("${f[*]:10:5}")
  done < "$file"
  [ "${#BC_CLUSTER[@]}" -gt 0 ] || { echo "backup-clusters: $file holds no rows" >&2; return 1; }
}

backup_cluster_remote() {
  local sub=${BC_REMOTE[$2]}
  if [ "$sub" = - ]; then echo "$1"; else echo "$1/$sub"; fi
}

backup_clusters_print() {
  local i
  backup_clusters_load "$1" || return 1
  for i in "${!BC_CLUSTER[@]}"; do
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "${BC_CLUSTER[$i]}" "${BC_URL_KEY[$i]}" \
      "${BC_ROOT[$i]}" "${BC_REMOTE[$i]}" "${BC_REPL_HOST[$i]}" \
      "${BC_METADATA_CRON[$i]}" "${BC_WEEKLY_CRON[$i]}"
  done
}
