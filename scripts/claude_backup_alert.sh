#!/usr/bin/env bash
# claude_backup_alert.sh — Claude Code hook (SessionStart, UserPromptSubmit).
#
# When any backup health flag exists, put its contents in front of Claude and
# the PM, so a broken backup is raised in the session instead of sitting on
# disk unseen (2026-11-29: the archive was wedged for three days and the
# weekly runs had failed for six weeks while the flags said so).
# Silent when every flag is absent. Reads the hook's JSON on stdin.
set -euo pipefail

FLAGS=(
  /data/backup/ARCHIVE-BROKEN
  /data/backup/BACKUP-STALE
  /data/backup/17-tick/ARCHIVE-BROKEN
  /data/backup/17-tick/BACKUP-STALE
)

event=$(jq -r '.hook_event_name // "UserPromptSubmit"')
report=""
for f in "${FLAGS[@]}"; do
  [ -f "$f" ] || continue
  report+="$f (since $(date -r "$f" '+%F %R %Z')): $(tr '\n' ' ' < "$f")"$'\n'
done
[ -n "$report" ] || exit 0

context="BACKUP HEALTH FAILING on manta9000. Tell the PM about this first, in plain words, before anything else, then investigate (runbook 200, /data/backup/*.log):
$report"
jq -n --arg event "$event" --arg ctx "$context" --arg msg "Backup health failing: $(printf '%s' "$report" | cut -d' ' -f1 | tr '\n' ' ')" \
  '{systemMessage: $msg, hookSpecificOutput: {hookEventName: $event, additionalContext: $ctx}}'
