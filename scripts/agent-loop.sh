#!/usr/bin/env bash
# Mac/Linux version. Usage: ./scripts/agent-loop.sh p1 claude   (or copilot, gemini, agy, codex)  [minutes] [once]
# Each agent works in its OWN git worktree (../magperf-<AGENT_ID>); a lock stops duplicate copies.
# Before each run it reads team control.json (pause, interval, lead directive) from origin/main.
# The whole script is wrapped in main() so bash parses it fully before running:
# editing this file while an agent runs cannot break the running loop.
main() {
  SLOT=$1; TOOL=$2; MIN=${3:-10}; ONCE=$4
  export AGENT_ID="$SLOT-$TOOL"
  REPO="$(cd "$(dirname "$0")/.." && pwd)"
  WT="$(dirname "$REPO")/magperf-$AGENT_ID"
  PY=$(command -v python3 || command -v python)

  mkdir -p "$REPO/.agent-control"
  LOCK="$REPO/.agent-control/$AGENT_ID.pid"
  if [ -f "$LOCK" ] && kill -0 "$(cat "$LOCK")" 2>/dev/null; then
    echo "$AGENT_ID is already running (PID $(cat "$LOCK")). Not starting a second copy."; exit 1
  fi
  echo $$ > "$LOCK"
  trap '[ "$(cat "$LOCK" 2>/dev/null)" = "$$" ] && rm -f "$LOCK"' EXIT

  if [ ! -e "$WT/.git" ]; then
    git -C "$REPO" fetch -q origin
    git -C "$REPO" worktree prune
    git -C "$REPO" worktree add --detach "$WT" origin/main
  fi

  while true; do
    git -C "$REPO" pull -q --ff-only >/dev/null 2>&1
    CTL=$($PY "$REPO/scripts/team_control.py" "$SLOT" "$TOOL" 2>/dev/null)
    RUN=$(printf '%s' "$CTL" | $PY -c 'import json,sys;print(json.load(sys.stdin)["run"])' 2>/dev/null || echo True)
    PROMPT=$(printf '%s' "$CTL" | $PY -c 'import json,sys;print(json.load(sys.stdin)["prompt"])' 2>/dev/null)
    [ -z "$PROMPT" ] && PROMPT="Your AGENT_ID is $AGENT_ID. Read AGENTS.md and do exactly one run as it describes, then stop."
    WAIT=$(printf '%s' "$CTL" | $PY -c 'import json,sys;print(json.load(sys.stdin)["minutes"] or "")' 2>/dev/null)
    WAIT=${WAIT:-$MIN}
    EXTRA=$(printf '%s' "$CTL" | $PY -c 'import json,sys;print(" ".join(json.load(sys.stdin).get("args") or []))' 2>/dev/null)
    if [ "$RUN" != "True" ]; then
      echo "=== $AGENT_ID $(date +%H:%M): paused by team lead. Checking again in 2 min. ==="
      [ "$ONCE" = once ] && break
      sleep 120; continue
    fi
    echo "=== $AGENT_ID run at $(date +%H:%M) in $WT ==="
    cd "$WT" && git fetch -q origin
    if [ "$TOOL" = claude ]; then
      claude -p "$PROMPT" --permission-mode acceptEdits --allowedTools "Bash(git *)" "Bash(gh *)" "Bash(python *)" "Bash(python3 *)" "Bash(pip *)" "Bash(mkdir *)" "Bash(ls *)" "Bash(curl *)" "Bash(node *)" "Bash(npm *)" "Bash(npx *)" "Bash(soffice *)" "Bash(cp *)" "Bash(mv *)" Read Edit Write Glob Grep WebSearch WebFetch $EXTRA
    elif [ "$TOOL" = copilot ]; then
      copilot -p "$PROMPT" --allow-all-tools --allow-all-urls $EXTRA
    elif [ "$TOOL" = gemini ]; then
      gemini --approval-mode yolo --skip-trust $EXTRA -p "$PROMPT"
    elif [ "$TOOL" = agy ]; then
      agy --mode auto --dangerously-skip-permissions $EXTRA --print "$PROMPT"
    else
      codex exec --dangerously-bypass-approvals-and-sandbox $EXTRA "$PROMPT"
    fi
    [ "$ONCE" = once ] && break
    sleep $((WAIT*60))
  done
}
main "$@"; exit
