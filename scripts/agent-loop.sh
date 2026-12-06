#!/usr/bin/env bash
# Mac/Linux version. Usage: ./scripts/agent-loop.sh p1 claude   (or copilot)  [minutes]
SLOT=$1; TOOL=$2; MIN=${3:-10}; ONCE=$4
export AGENT_ID="$SLOT-$TOOL"
PROMPT="Your AGENT_ID is $AGENT_ID. Read AGENTS.md and do exactly one run as it describes, then stop."
cd "$(dirname "$0")/.."
while true; do
  echo "=== $AGENT_ID run at $(date +%H:%M) ==="
  if [ "$TOOL" = claude ]; then
    claude -p "$PROMPT" --permission-mode acceptEdits --allowedTools "Bash(git *)" "Bash(gh *)" Read Edit Write Glob Grep
  else
    copilot -p "$PROMPT" --allow-all-tools
  fi
  [ "$ONCE" = once ] && break
  sleep $((MIN*60))
done
