#!/usr/bin/env bash
# Mac/Linux version. Usage: ./scripts/agent-loop.sh p1 claude   (or copilot)  [minutes] [once]
# Before each run it reads team control.json (pause, interval, lead directive) from origin/main.
SLOT=$1; TOOL=$2; MIN=${3:-10}; ONCE=$4
export AGENT_ID="$SLOT-$TOOL"
cd "$(dirname "$0")/.."
PY=$(command -v python3 || command -v python)
while true; do
  CTL=$($PY scripts/team_control.py "$SLOT" "$TOOL" 2>/dev/null)
  RUN=$(printf '%s' "$CTL" | $PY -c 'import json,sys;print(json.load(sys.stdin)["run"])' 2>/dev/null || echo True)
  PROMPT=$(printf '%s' "$CTL" | $PY -c 'import json,sys;print(json.load(sys.stdin)["prompt"])' 2>/dev/null)
  [ -z "$PROMPT" ] && PROMPT="Your AGENT_ID is $AGENT_ID. Read AGENTS.md and do exactly one run as it describes, then stop."
  WAIT=$(printf '%s' "$CTL" | $PY -c 'import json,sys;print(json.load(sys.stdin)["minutes"] or "")' 2>/dev/null)
  WAIT=${WAIT:-$MIN}
  if [ "$RUN" != "True" ]; then
    echo "=== $AGENT_ID $(date +%H:%M): paused by team lead. Checking again in 2 min. ==="
    [ "$ONCE" = once ] && break
    sleep 120; continue
  fi
  echo "=== $AGENT_ID run at $(date +%H:%M) ==="
  if [ "$TOOL" = claude ]; then
    claude -p "$PROMPT" --permission-mode acceptEdits --allowedTools "Bash(git *)" "Bash(gh *)" "Bash(python *)" "Bash(python3 *)" "Bash(pip *)" "Bash(mkdir *)" "Bash(ls *)" "Bash(curl *)" "Bash(node *)" "Bash(npm *)" "Bash(npx *)" "Bash(soffice *)" "Bash(cp *)" "Bash(mv *)" Read Edit Write Glob Grep WebSearch WebFetch
  else
    copilot -p "$PROMPT" --allow-all-tools --allow-all-urls
  fi
  [ "$ONCE" = once ] && break
  sleep $((WAIT*60))
done
