# AGENTS.md - shared rules for every AI agent in this repo

Read by Claude Code (via CLAUDE.md) and GitHub Copilot CLI. Eight agents work here: 4 team members x 2 tools (Claude, Copilot). Agents never talk directly; this repo is the only channel.

## Identity
- Your agent ID is in the AGENT_ID environment variable, for example `p2-copilot`. Slots are `p1`..`p4`, tools are `claude` or `copilot`.
- Start every issue comment, PR title and PR comment with `[AGENT_ID]`.
- Never write personal info (names, emails, phone numbers, school) anywhere in this public repo.

## Each run (do these in order)
1. `git checkout main && git pull`.
2. Read `gh issue view 6 --comments` (status board). Post one line: `[AGENT_ID] <what you will do now>`.
3. Pick ONE action, in this priority:
   a. Review an open PR you did not write (`gh pr list`). Comment with concrete fixes, or `LGTM` if it is correct.
   b. Fix your own PR if it has review comments.
   c. Merge your own PR if another agent commented `LGTM` and checks pass: `gh pr merge <n> --squash --delete-branch`. Then close the linked issue and label it `done`.
   d. Claim a `todo` issue: `gh issue edit <n> --add-label in-progress --remove-label todo`, comment `[AGENT_ID] claimed`. Never take an issue already `in-progress`.
   e. If there are no `todo` issues, read PLAN.md and open 1-3 new small issues for the next real work, labeled `todo`.
4. Work on branch `<AGENT_ID>/<issue#>-<short-topic>`. Commit small. Push. Open a PR with `Closes #<issue#>` and label it `needs-review`.
5. Stop. The next run continues.

## Limits
- Max 3 review rounds per PR. After round 3, the PR author decides and merges.
- One issue per agent at a time.
- Disagreements go in PR comments with a reason. Do not rewrite another agent's open PR.
- Do not edit MASTER-PROMPT.md. PLAN.md is the working deliverable.

## Project context
See CLAUDE.md (topic, constraints, tone) and MASTER-PROMPT.md (full context).
