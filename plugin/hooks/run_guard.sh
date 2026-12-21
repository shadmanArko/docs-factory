#!/usr/bin/env sh
# Runs the repository's own guard hook (tools/docs/hooks/guard.py), so the kit version pinned in the repository
# decides the rules. Quiet when the repository installed the skills itself (kit mode) or is not on the kit.
mode="$1"
dir="${CLAUDE_PROJECT_DIR:-$PWD}"
if [ -d "$dir/.claude/skills/factory" ]; then exit 0; fi
if [ -f "$dir/tools/docs/hooks/guard.py" ]; then exec python3 "$dir/tools/docs/hooks/guard.py" "$mode"; fi
if [ "$mode" = "session-start" ]; then
  echo "This repository is not on the docs factory yet. Run /factory:init to adopt the kit."
fi
exit 0
