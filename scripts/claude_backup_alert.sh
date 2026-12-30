#!/usr/bin/env bash
# claude_backup_alert.sh — Claude Code hook (SessionStart, UserPromptSubmit).
#
# When any backup health flag exists, or the last hourly `mt data health` failed,
# put it in front of Claude and the PM, so that a broken backup or wrong data is
# raised in the session instead of sitting unseen (2026-11-29: the archive was
# wedged for three days and the weekly runs had failed for six weeks while the
# flags said so).
# Silent when all is well. Reads the hook's JSON on stdin.
set -euo pipefail

FLAGS=(
  /data/backup/BACKUP-STALE
  /data/backup/GROWTH-ANOMALY
  /data/backup/17-tick/BACKUP-STALE
  /data/backup/17-tick/GROWTH-ANOMALY
)
HEALTH_UNIT=mt-health.service

# The failing rows of the unit's last finished run. Backup rows are left out: the
# flags above are their source. A row goes on over the lines that follow it.
#   OK   splits    all 11987 listed symbols checked
#   FAIL off-tape share    2026-12-28: 9.1% of bars    ->  FAIL off-tape share    2026-12-28: 9.1% of bars marked
#   marked
#   UNHEALTHY: 1 of 31 checks failing
failing_checks() {
  systemctl cat "$HEALTH_UNIT" > /dev/null 2>&1 || return 0
  journalctl -u "$HEALTH_UNIT" --since '-3 hours' -o cat --no-pager 2> /dev/null | awk '
    /^Starting / { run = ""; open = 0; next }
    /^(OK|INFO) / { open = 0; next }
    /^FAIL / { open = ($2 != "backup"); if (open) run = run $0; next }
    /^(healthy$|UNHEALTHY)/ { last = run; done = 1; open = 0; next }
    open { run = run " " $0 }
    END {
      if (!done) print "no health check has finished in the last 3 hours"
      else { gsub(/FAIL /, "\nFAIL ", last); sub(/^\n/, "", last); if (last) print last }
    }'
}

event=$(jq -r '.hook_event_name // "UserPromptSubmit"')
backups=""
for f in "${FLAGS[@]}"; do
  [ -f "$f" ] || continue
  backups+="$f (since $(date -r "$f" '+%F %R %Z')): $(tr '\n' ' ' < "$f")"$'\n'
done
checks=$(failing_checks)
[ -n "$backups$checks" ] || exit 0

context=""
message=""
if [ -n "$backups" ]; then
  context+="BACKUP HEALTH FAILING on manta9000. Tell the PM about this first, in plain words, before anything else, then investigate (runbook 200, /data/backup/*.log):
$backups"
  message+="Backup health failing: $(printf '%s' "$backups" | cut -d' ' -f1 | tr '\n' ' ')"
fi
if [ -n "$checks" ]; then
  context+="DATA HEALTH FAILING on manta9000. Tell the PM first, in plain words, then investigate (journalctl -u $HEALTH_UNIT):
$checks"
  message+="Data health failing: $(printf '%s' "$checks" | cut -c1-200 | tr '\n' ' ')"
fi
jq -n --arg event "$event" --arg ctx "$context" --arg msg "$message" \
  '{systemMessage: $msg, hookSpecificOutput: {hookEventName: $event, additionalContext: $ctx}}'
