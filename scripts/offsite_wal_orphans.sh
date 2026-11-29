#!/usr/bin/env bash
# offsite_wal_orphans.sh — count the offsite WAL files the armed mirror sync
# will delete, and refuse if any of them is still needed.
#
# The mirror (`rclone sync`) deletes every offsite file absent locally. After
# the local prune, those must all be older than the oldest WAL segment still
# held locally. A newer one means the local archive lost a segment, and the
# sync would delete its only copy: exit 1 naming it.
#
# Prints `ORPHANS <n>` on success. The count is the whole offsite debt, not
# just this week's prune, so a week whose sync never finished is caught up by
# the next one (issue #84: a cap of "pruned this run" deadlocked the mirror
# for five weeks).
#
# Usage: offsite_wal_orphans.sh --wal-dir <dir> --remote <rclone-path>
set -euo pipefail
export LC_ALL=C

SEGMENT_RE='^[0-9A-F]{24}(\.zst)?$'
WAL_DIR="" REMOTE=""
die() { echo "error: $*" >&2; exit 1; }
usage() { echo "usage: $0 --wal-dir <dir> --remote <rclone-path>" >&2; exit 2; }

while [ $# -gt 0 ]; do
  case "$1" in
    --wal-dir) WAL_DIR="${2:-}"; shift 2 ;;
    --remote) REMOTE="${2:-}"; shift 2 ;;
    *) usage ;;
  esac
done
[ -n "$WAL_DIR" ] && [ -n "$REMOTE" ] || usage
[ -d "$WAL_DIR" ] || die "--wal-dir $WAL_DIR is not a directory"

LOCAL=$(find "$WAL_DIR" -maxdepth 1 -type f -printf '%f\n' | sort)
OLDEST_LOCAL=$(grep -E "$SEGMENT_RE" <<< "$LOCAL" | head -1 || true)
[ -n "$OLDEST_LOCAL" ] || die "no WAL segment in $WAL_DIR; refusing to mirror an empty archive"
OLDEST_KEY=${OLDEST_LOCAL%.zst}

OFFSITE=$(rclone lsf --files-only "$REMOTE" | sort) || die "rclone lsf $REMOTE failed"
ORPHANS=$(comm -13 <(printf '%s\n' "$LOCAL") <(printf '%s\n' "$OFFSITE") | sed '/^$/d')

count=0
while IFS= read -r name; do
  [ -n "$name" ] || continue
  # Compare on the 24-hex segment name; labels (.backup) and .zst sort by it too.
  key=${name:0:24}
  [[ $key < $OLDEST_KEY ]] || die "offsite $name is absent locally but not older than the oldest local segment $OLDEST_LOCAL; the local archive lost it, not mirroring"
  count=$((count + 1))
done <<< "$ORPHANS"
echo "ORPHANS $count"
