#!/usr/bin/env bash
# backup_prod.sh — verified base backup of a live PostgreSQL cluster (slice 915).
#
# pg_basebackup -Ft -z -Xs (D1): the WAL stream taken during the copy is what
# makes a backup of a *running* server consistent. A file copy of PGDATA has
# no such guarantee — the 2026-08-10 `cp` this replaces is torn by
# construction.
#
# The result is verified with pg_verifybackup before being presented as a
# backup (D6): an unverified backup is a hypothesis. Verification is not
# skippable.
#
# When --dest already exists it is verified the same way and no new backup is
# taken, so a rerun after a failed offsite copy keeps the base it has. A failed
# verification leaves that directory for inspection.
#
# Usage:
#   backup_prod.sh --env-file <path> --url-key <MT_KEY> --dest <dir> \
#       [--replication-host <host>]
#
# --env-file, --url-key and --dest are required (D5): the target is the URL the
# named file holds under that key, never one from the environment. It reaches
# libpq through PG* variables (deploy/lib/pg_env.sh), so the password is in no
# argv. --replication-host replaces the URL's host: on prod, replication
# connections are admitted from localhost only. The role needs the REPLICATION
# attribute (provision_roles.sql).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=../deploy/lib/env_value.sh
. "$SCRIPT_DIR/../deploy/lib/env_value.sh"
# shellcheck source=../deploy/lib/pg_env.sh
. "$SCRIPT_DIR/../deploy/lib/pg_env.sh"

# No /usr/bin wrapper exists for pg_verifybackup on this host (measured
# 2026-08-16), so the versioned directory is searched, last, for tools PATH does
# not already resolve. One constant so a major-version bump is a one-line edit.
PG_BIN_DIR=/usr/lib/postgresql/17/bin
PATH="$PATH:$PG_BIN_DIR"

# Explicit rather than default (task 3.1). `spread` paces the initial
# checkpoint instead of spiking I/O on the live server; the backup takes
# correspondingly longer to start.
CHECKPOINT_MODE="spread"

usage() {
  echo "usage: $0 --env-file <path> --url-key <MT_KEY> --dest <directory> [--replication-host <host>]" >&2
  echo "  --env-file          file holding the cluster's URL (required)" >&2
  echo "  --url-key           key of that URL in the env file (required)" >&2
  echo "  --dest              directory of this backup (required; verified if it exists)" >&2
  echo "  --replication-host  host to use instead of the URL's (optional)" >&2
}

ENV_FILE=""
URL_KEY=""
DEST=""
REPLICATION_HOST=""
while [ $# -gt 0 ]; do
  case "$1" in
    --env-file) ENV_FILE="${2:-}"; shift 2 ;;
    --url-key)  URL_KEY="${2:-}"; shift 2 ;;
    --dest)     DEST="${2:-}"; shift 2 ;;
    --replication-host)
      REPLICATION_HOST="${2:-}"
      [ -n "$REPLICATION_HOST" ] || { echo "error: --replication-host needs a value" >&2; usage; exit 2; }
      shift 2 ;;
    *) echo "error: unknown argument: $1" >&2; usage; exit 2 ;;
  esac
done

for pair in "--env-file:$ENV_FILE" "--url-key:$URL_KEY" "--dest:$DEST"; do
  [ -n "${pair#*:}" ] || { echo "error: ${pair%%:*} is required" >&2; usage; exit 2; }
done

# Fail before the multi-hour copy, not after it: an unrunnable verification
# must never degrade into an unverified backup.
if ! command -v pg_verifybackup >/dev/null; then
  echo "error: pg_verifybackup not found (looked on PATH and in $PG_BIN_DIR) — refusing to take an unverifiable backup" >&2
  exit 1
fi

# The backup lands in <dest>.inprogress and is renamed only after
# verification passes, so nothing at <dest> is ever a partial or unverified
# backup. A partial from a failed *copy* is removed (a weekly cron that left
# partials behind would silently fill the disk). A completed copy that fails
# verification is removed too: a failed base is not restorable, and keeping
# ~100 GB of one filled /data in the October 2026 outage. The disk-space check
# below is what keeps verification from failing for want of room.
TMP_DEST="$DEST.inprogress"
VERIFY_DIR="$DEST.verify"
for leftover in "$TMP_DEST" "$VERIFY_DIR"; do
  if [ -e "$leftover" ]; then
    echo "error: leftover from a previous run exists: $leftover — inspect and remove it first" >&2
    exit 1
  fi
done

# verify_base <dir>: extract the backup beside it and check the extraction
# against the manifest.
#
# Determined empirically against prod 2026-08-16 (task 3.4): PG17's
# pg_verifybackup verifies PLAIN-format backups only — pointed at a -Ft
# directory it reports every manifest entry as missing (tar support arrives
# in PG18). So: extract to a sibling scratch dir on the same filesystem,
# verify the extracted tree against the manifest, then discard the
# extraction. Costs one decompression pass per backup; it is the only true
# checksum-against-manifest verification available on this version.
verify_base() {
  local base="$1" archive
  for archive in "$base"/*.tar.gz; do
    case "$(basename "$archive")" in
      base.tar.gz|pg_wal.tar.gz) ;;
      *)
        # A third archive means a tablespace tarball; this cluster has none and
        # the extraction layout below would silently mis-verify one.
        echo "error: unexpected archive $archive — tablespace backups are not supported by this wrapper" >&2
        exit 1
        ;;
    esac
  done
  mkdir "$VERIFY_DIR" "$VERIFY_DIR/pg_wal"
  tar -xzf "$base/base.tar.gz" -C "$VERIFY_DIR"
  tar -xzf "$base/pg_wal.tar.gz" -C "$VERIFY_DIR/pg_wal"
  pg_verifybackup -m "$base/backup_manifest" "$VERIFY_DIR"
  rm -rf "$VERIFY_DIR"
}

if [ -e "$DEST" ]; then
  trap 'rm -rf "$VERIFY_DIR"' EXIT
  echo "verifying existing base: $DEST ($(date -Is))"
  verify_base "$DEST"
  echo "existing base verified: $DEST"
  exit 0
fi
trap 'rm -rf "$TMP_DEST" "$VERIFY_DIR"' EXIT

pg_env_load "$ENV_FILE" "$URL_KEY"
if [ -n "$REPLICATION_HOST" ]; then
  export PGHOST="$REPLICATION_HOST"
fi

# Space for the whole run, checked before the multi-hour copy: the compressed
# dump (at most the databases' size) plus the extracted verification tree
# (about the databases' size) both land beside whatever is already on the disk.
DB_BYTES=$(psql --no-password -X -Atc "SELECT sum(pg_database_size(datname)) FROM pg_database")
case "$DB_BYTES" in ''|*[!0-9]*) echo "error: could not read the cluster size using $URL_KEY" >&2; exit 1 ;; esac
FREE_BYTES=$(df --output=avail -B1 "$(dirname "$DEST")" | tail -1 | tr -d ' ')
NEED_BYTES=$((2 * DB_BYTES))
if [ "$FREE_BYTES" -lt "$NEED_BYTES" ]; then
  echo "error: not enough free space under $(dirname "$DEST"): need $((NEED_BYTES >> 30)) GiB (dump + verification tree), have $((FREE_BYTES >> 30)) GiB" >&2
  exit 1
fi

echo "base backup starting: $(date -Is)"
pg_basebackup -D "$TMP_DEST" -Ft -z -Xs \
  --checkpoint="$CHECKPOINT_MODE" --no-password

# Copy phase done. A failure from here is a failed verification: the trap set
# above removes the unverified backup and its extraction.

echo "backup complete, verifying (extract + manifest checksums): $(date -Is)"
verify_base "$TMP_DEST"

mv "$TMP_DEST" "$DEST"
trap - EXIT

echo "verified base backup: $(du -sh "$DEST" | cut -f1) $DEST ($(date -Is))"
