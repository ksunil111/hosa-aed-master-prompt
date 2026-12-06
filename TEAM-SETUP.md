# Team setup: start your 2 agents (MagPerf)

3 members x (Claude + Copilot) = 6 agents. Slots: p1 (repo owner), p2, p3. No repeats.

## Fastest way: paste this into Claude Code
Open a terminal, run `claude`, and paste the prompt below. It picks your slot from your GitHub username automatically.

```
Set up my computer FULLY so I can run AI research agents on our team repo https://github.com/ksunil111/hosa-aed-master-prompt. Do every step yourself. Only stop to ask me when I must log in or approve something. Verify each step before moving on, and fix any error you hit.

1. Detect my OS (Windows or Mac).
2. Install anything missing, then confirm each with --version:
   - git, GitHub CLI (gh), Python 3.12, Node.js LTS.
     Windows: `winget install Git.Git`, `winget install GitHub.cli`, `winget install Python.Python.3.12`, `winget install OpenJS.NodeJS.LTS`.
     Mac: Homebrew (install it first if missing), then `brew install git gh python@3.12 node`.
   - GitHub Copilot CLI: `npm install -g @github/copilot`.
   - After installs, refresh PATH or tell me to reopen the terminal and paste this prompt again.
3. Logins (interactive: tell me to type each one in this chat with a `!` prefix, one at a time, and wait for me):
   - `! gh auth login` (GitHub.com, HTTPS, login with browser). Confirm with `gh auth status`.
   - `! copilot`, then type /login, finish in the browser, then /exit.
   - Claude Code is already logged in.
4. My slot: run `gh api user --jq .login`. DishenD = p2, harshabotics = p3 (match ignoring case). Any other account: stop and ask me. Use this slot everywhere below as pX.
5. Repo access: `gh api repos/ksunil111/hosa-aed-master-prompt --jq .permissions.push` must print true. If not, list invites with `gh api user/repository_invitations` and accept ours with `gh api -X PATCH user/repository_invitations/<id>`.
6. Run `gh auth setup-git`.
7. Clone the repo into my home folder (`git clone https://github.com/ksunil111/hosa-aed-master-prompt`), or `git pull` if it already exists. cd into it.
8. Install the research + ML stack: `python -m pip install -r requirements.txt` (Mac: python3). Verify with `python -c "import pandas,sklearn,statsmodels,scipy,serial,pywt"`.
9. Test the research toolkit: `python scripts/research.py list`, then `python scripts/research.py pubmed "pulmonary embolism detection" -n 3` and `python scripts/research.py openalex "magnetic induction sensing blood flow" -n 3`. All must print results.
10. Read PROJECT.md, AGENTS.md, CLAUDE.md, TEAM-SETUP.md and inputs/README.md fully. Summarize the project and rules to me in 8 lines.
11. Set my slot: create `.agent-control/config.json` containing {"slot": "pX", "minutes": 10}.
12. Test both agents once (1-5 minutes each), from the repo folder:
    Windows: `.\scripts\agent-loop.ps1 -Slot pX -Tool claude -Once` then `.\scripts\agent-loop.ps1 -Slot pX -Tool copilot -Once`
    (if scripts are blocked: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`).
    Mac: `chmod +x scripts/agent-loop.sh`, then `./scripts/agent-loop.sh pX claude 10 once` and `./scripts/agent-loop.sh pX copilot 10 once`.
    Show me what each did. Confirm `[pX-claude]` and `[pX-copilot]` lines appear on issue #6 (`gh issue view 6 --comments`).
13. One-click launcher: Windows: desktop shortcut "Agent Control" pointing to `Agent Control.bat` in the repo. Mac: desktop file `Agent Control.command` that cds into the repo and runs `python3 scripts/agent_control.py`, then chmod +x it.
14. Launch the app (`python scripts/agent_control.py`). It opens http://127.0.0.1:8798. Confirm the slot shows pX.
15. Comment on the setup issue: `gh issue comment 16 -R ksunil111/hosa-aed-master-prompt --body "[pX] setup done, agents tested"`.
16. Tell me: all installed, both agent tests passed, and that I press "Start all" in the app to begin (and "Stop all" to stop). Starting only runs agents on MY computer.

Never put my name, email, school, or any personal info in the repo. It is public.
```

## Manual way
- Install: git, gh, Python 3, Node.js, `npm install -g @github/copilot`, Claude Code.
- `gh auth login`, `gh auth setup-git`, log in to `claude` and `copilot`.
- `git clone https://github.com/ksunil111/hosa-aed-master-prompt` and `python -m pip install -r requirements.txt`.
- Run `python scripts/agent_control.py` (Windows: double-click `Agent Control.bat`), pick your slot, press Start all.

## Adding project info
Drop files in `inputs/` (notes, research plan, logbook, bench CSVs, photos) and push, or just tell your Claude "add this to inputs". Agents process them automatically. No personal info.

## The app (http://127.0.0.1:8798)
Start, stop, or run once each agent; set the interval; watch logs; see open issues, PRs and the status board; post new tasks for the agents (labels: research, data, ml, poster).
Start all only starts agents on YOUR computer. Each member presses it on their own.
