#!/usr/bin/env bash
# cron_nightly_metadata.sh — cron glue for the nightly metadata tier (9.1).
#
# Dump the metadata tables, then push the metadata directory offsite with
# checksum verification. This glue is the *caller* that supplies the explicit
# arguments the D5 tools demand. It passes the env file and key through:
# backup_metadata.sh reads the URL, so none appears in an argv.
#
# Usage:
#   cron_nightly_metadata.sh --env-file <path> --url-key <MT_KEY> \
#       --remote <rclone-path> --dest <dir>
#
# --url-key names the env key holding the cluster's URL (the cluster table's
# url_key); --remote is the offsite prefix, to which `/metadata` is appended
# (production b2:<bucket>, tick b2:<bucket>/17-tick). Slice 227.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../deploy/lib/backup_clusters.sh
. "$SCRIPT_DIR/../deploy/lib/backup_clusters.sh"

usage() {
  echo "usage: $0 --env-file <path> --url-key <MT_KEY> --remote <rclone-path> --dest <dir>" >&2
}

ENV_FILE=""; URL_KEY=""; REMOTE=""; DEST=""
while [ $# -gt 0 ]; do
  case "$1" in
    --env-file) ENV_FILE="${2:-}"; shift 2 ;;
    --url-key)  URL_KEY="${2:-}"; shift 2 ;;
    --remote)   REMOTE="${2:-}"; shift 2 ;;
    --dest)     DEST="${2:-}"; shift 2 ;;
    *) echo "error: unknown argument: $1" >&2; usage; exit 2 ;;
  esac
done
for pair in "--env-file:$ENV_FILE" "--url-key:$URL_KEY" "--remote:$REMOTE" "--dest:$DEST"; do
  [ -n "${pair#*:}" ] || { echo "error: ${pair%%:*} is required" >&2; usage; exit 2; }
done
[[ $URL_KEY =~ $BC_URL_KEY_RE ]] || { echo "error: --url-key $URL_KEY does not match $BC_URL_KEY_RE" >&2; usage; exit 2; }

echo "=== nightly metadata run: $(date -Is) ==="
"$SCRIPT_DIR/backup_metadata.sh" --env-file "$ENV_FILE" --url-key "$URL_KEY" --dest "$DEST"
"$SCRIPT_DIR/offsite_sync.sh" --source "$DEST" --remote "$REMOTE/metadata"
echo "=== nightly metadata done: $(date -Is) ==="
