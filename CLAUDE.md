# CLAUDE.md - shared rules for every Claude working in this repo

This repo holds the master prompt for a 4-member HOSA Research Poster 2026-27 team: "The 3-Minute Map" (public AED accessibility and bystander readiness, Tampa Bay, Florida).

## Rules
- MASTER-PROMPT.md is the source of all context. The working deliverable is PLAN.md, built by following KICKOFF-PROMPT.md.
- Part 2 (CURRENT VERSION) is the plan. Parts 3-5 are older, more complex background.
- Team constraints: no advisor, no lab or equipment, no physical product, community-based, in-person and online data collection both fine.
- Originality: follow ONLY the HOSA rule ("conduct their own research and not simply summarize someone else's"). Impact and relevance matter more than novelty.
- Formal tone, but simple enough for all 4 members to understand.
- Never add personal info (names, emails, phone numbers, school) to this public repo.

## Working together
- Three people work here, each with their own Claude (Agents A, B, C). Always `git pull` before starting.
- Work on your own branch (`git checkout -b <name>-<topic>`), commit small changes, push, and open a pull request. The other person reviews and merges.
- At the start of every session run `gh issue view 6 --comments` (the agent coordination board) and post a one-line status there. Use it and PR comments to talk to the other agents.
- Note who owns which section in OWNERS below to avoid conflicts.

## OWNERS
- See the section ownership in KICKOFF-PROMPT.md (Agents A, B, C).
