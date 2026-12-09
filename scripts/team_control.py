"""Prints the team control settings from origin/main as JSON for the agent loops.

Usage: python scripts/team_control.py <slot> <tool>
Output: {"run": true|false, "reason": "...", "minutes": N, "args": [extra CLI flags], "prompt": "..."}
Reads control.json from origin/main (after git fetch) so it works even while an
agent has a feature branch checked out. Falls back to safe defaults on any error.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
slot, tool = sys.argv[1], sys.argv[2]
agent = f"{slot}-{tool}"
cfg = {}
try:
    subprocess.run(["git", "fetch", "-q", "origin", "main"], cwd=ROOT, timeout=60, capture_output=True)
    out = subprocess.run(["git", "show", "origin/main:control.json"], cwd=ROOT, capture_output=True,
                         text=True, encoding="utf-8", timeout=30)
    if out.returncode == 0:
        cfg = json.loads(out.stdout)
except Exception:
    pass

paused = (bool(cfg.get("paused")) or slot in (cfg.get("paused_slots") or [])
          or agent in (cfg.get("paused_agents") or []))  # e.g. "p1-claude" to stop one tool only
def _mins(v):
    return v if isinstance(v, int) and v > 0 else None


over = (cfg.get("agents") or {}).get(agent) or {}  # per-agent overrides, e.g. {"p1-claude": {"minutes": 20, "args": [...], "mode": "..."}}
minutes = _mins(over.get("minutes")) or _mins(cfg.get(f"minutes_{tool}")) or _mins(cfg.get("minutes"))  # agent > tool > team
args = over.get("args") if "args" in over else (cfg.get(f"args_{tool}") or [])
args = [str(a) for a in args] if isinstance(args, list) else []
mode = (over.get("mode") or cfg.get("mode") or "").strip()
prompt = (f"Your AGENT_ID is {agent}. First read MISSION.md (the mission; on your first mission run read all of it, "
          f"later runs read section 0, your role card in section 6, your workstream section and mission/STATE.md), "
          f"then read AGENTS.md and do exactly one run as it describes, then stop.")
if mode:
    prompt += f"\n\nWORK MODE (from the team lead): {mode}"
directive = (cfg.get("directive") or "").strip()
if directive:
    prompt += (f"\n\nLEAD DIRECTIVE (from the team lead, updated {cfg.get('directive_updated') or 'recently'}). "
               f"It overrides your normal priorities until it is removed. Follow it this run, coordinating via issue #6 "
               f"so the agents split the work instead of duplicating it:\n{directive}")
max_run = _mins(over.get("max_run_minutes")) or _mins(cfg.get("max_run_minutes")) or 150  # watchdog: kill a hung run
print(json.dumps({"run": not paused, "reason": "paused by team lead" if paused else "", "minutes": minutes,
                  "max_run_minutes": max_run, "args": args, "prompt": prompt}))
