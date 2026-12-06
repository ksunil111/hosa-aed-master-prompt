# CLAUDE.md - shared rules for every AI agent in this repo

This repo is the team workspace for **MagPerf**: a magnetic-coil pad for early warning of pulmonary embolism, entered in **HOSA** and the **STEM fair** (2026-27). Team of 3.

## Rules
- PROJECT.md is the source of truth for facts. GOAL.md is the team goal (the HOSA research poster + research package). Read both first.
- New raw info from the team lands in `inputs/`. Processing it is top priority (see AGENTS.md).
- The old AED project ("The 3-Minute Map") is archived in `archive/`. Do not work on it.
- Formal tone, but simple enough for all 3 team members to explain to judges.
- Never add personal info (names, emails, phone numbers, school) to this public repo.
- Bench/phantom work only. Never describe MagPerf as a diagnostic device. No human or animal testing without the fair's required approvals.

## Working together
- Six agents work here (3 members x Claude + Copilot). Follow AGENTS.md exactly: run loop, labels, branch names, merge rules.
- Status board: issue #6. Setup for members: TEAM-SETUP.md.

## Talking with a team member directly (interactive session, not an agent loop)
When a person is chatting with you (not running as AGENT_ID p1-p3 in a loop):
- **Questions**: answer from PROJECT.md, research/, data/, competition/ and open issues/PRs (`gh issue list`, `gh pr list`). Use `scripts/research.py` and web search when the repo does not have the answer. Say what is verified vs. not.
- **Info they give you**: save it as a file in `inputs/` (`YYYY-MM-DD-topic.md`, or the file they hand you), strip personal info, commit to main and push. The agents process it.
- **Requests for the agents**: create an issue with `gh issue create -l todo -l priority` (plus research/data/ml/bench/competition/poster as fits), with a clear "done means" line.
- **Team-wide orders** (only if they say it is a directive / for all agents, or pause/resume): edit `control.json` (`directive`, `directive_updated`, `paused`, `paused_slots`, `minutes`), commit to main, push.
- **Status**: summarize #6 (last line per agent ID), open PRs, and recent merges.
- Small direct edits they ask for (e.g. fix a fact in PROJECT.md) you may commit to main yourself.
