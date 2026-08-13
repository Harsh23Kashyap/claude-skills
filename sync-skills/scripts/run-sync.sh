#!/usr/bin/env bash
# run-sync.sh — launchd entrypoint for the morning skill sync.
# Sets a sane PATH (launchd has a minimal env), runs the reconcile, and keeps a
# rolling log. Never fails loudly — a bad morning sync must not spam the user.
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
BASE="$HOME/.claude/skills/sync-skills"
LOG="$BASE/logs/launchd.log"
mkdir -p "$BASE/logs"

{
  echo "===== $(date '+%Y-%m-%d %H:%M:%S') launchd sync fire ====="
  # Prune backups/logs older than 30 days so this never grows unbounded.
  find "$BASE/backups" -mindepth 1 -maxdepth 1 -type d -mtime +30 -exec rm -rf {} + 2>/dev/null
  find "$BASE/logs" -name 'sync-*.log' -mtime +30 -delete 2>/dev/null

  if command -v python3 >/dev/null 2>&1; then
    python3 "$BASE/scripts/sync_skills.py" 2>&1
  else
    echo "python3 not found on PATH — sync skipped"
  fi
  echo "===== done $(date '+%H:%M:%S') ====="
  echo ""
} >> "$LOG" 2>&1

# Keep launchd.log from growing forever (tail to last 2000 lines).
if [ -f "$LOG" ]; then
  tail -n 2000 "$LOG" > "$LOG.tmp" 2>/dev/null && mv "$LOG.tmp" "$LOG"
fi
exit 0
