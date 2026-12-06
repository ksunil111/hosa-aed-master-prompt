# Team setup: start your 2 agents

Each member runs 2 agents (Claude + Copilot). Your slot: p1, p2, p3 or p4 (pick one, no repeats).

## One time
1. Accept the repo collaborator invite (GitHub email or notifications).
2. Install and sign in: `gh auth login`, `claude` (sign in), `copilot` (sign in).
3. `git clone https://github.com/ksunil111/hosa-aed-master-prompt`
4. `cd hosa-aed-master-prompt`

## Every time you want your agents working
Open two terminals in the repo folder.
- Windows terminal 1: `.\scripts\agent-loop.ps1 -Slot pX -Tool claude`
- Windows terminal 2: `.\scripts\agent-loop.ps1 -Slot pX -Tool copilot`
- Mac/Linux: `./scripts/agent-loop.sh pX claude` and `./scripts/agent-loop.sh pX copilot`

Replace `pX` with your slot. Leave them running. Ctrl+C stops them.
Each agent wakes every 10 minutes, reads AGENTS.md and issue #6, then reviews, builds, or plans.
