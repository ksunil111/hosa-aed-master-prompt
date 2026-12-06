# Team setup: start your 2 agents (MagPerf)

3 members x (Claude + Copilot) = 6 agents. Slots: p1 (repo owner), p2, p3. No repeats.

## Fastest way: paste this into Claude Code
Open a terminal, run `claude`, and paste the prompt below. It picks your slot from your GitHub username automatically.

```
Set up my computer FULLY so I can run AI research agents on our team repo https://github.com/ksunil111/magperf. Do every step yourself. Only stop to ask me when I must log in or approve something. Verify each step before moving on, and fix any error you hit.

1. Detect my OS (Windows or Mac).
2. Install anything missing, then confirm each with --version:
   - git, GitHub CLI (gh), Python 3.12, Node.js LTS.
     Windows: `winget install Git.Git`, `winget install GitHub.cli`, `winget install Python.Python.3.12`, `winget install OpenJS.NodeJS.LTS`.
     Mac: Homebrew (install it first if missing), then `brew install git gh python@3.12 node`.
   - GitHub Copilot CLI: `npm install -g @github/copilot`.
   - LibreOffice (for poster PDF export). Windows: `winget install -e --id TheDocumentFoundation.LibreOffice`. Mac: `brew install --cask libreoffice`. Make sure `soffice` runs (on Windows add `C:\Program Files\LibreOffice\program` to my user PATH).
   - After installs, refresh PATH or tell me to reopen the terminal and paste this prompt again.
3. Logins (interactive: tell me to type each one in this chat with a `!` prefix, one at a time, and wait for me):
   - `! gh auth login` (GitHub.com, HTTPS, login with browser). Confirm with `gh auth status`.
   - `! copilot`, then type /login, finish in the browser, then /exit.
   - Claude Code is already logged in.
4. My slot: run `gh api user --jq .login`. DishenD = p2, harshabotics = p3 (match ignoring case). Any other account: stop and ask me. Use this slot everywhere below as pX.
5. Repo access: `gh api repos/ksunil111/magperf --jq .permissions.push` must print true. If not, list invites with `gh api user/repository_invitations` and accept ours with `gh api -X PATCH user/repository_invitations/<id>`.
6. Run `gh auth setup-git`.
7. Get the repo into my home folder as `magperf`:
   - If an old Agent Control app is running, close it first (Windows: stop any python process whose command line contains agent_control; Mac: `pkill -f agent_control`).
   - If an old folder `hosa-aed-master-prompt` exists in my home folder: rename it to `magperf`, then in it run `git remote set-url origin https://github.com/ksunil111/magperf.git`, `git checkout main`, `git pull`. Update any old desktop shortcut.
   - Else if `magperf` exists: `git checkout main` and `git pull`.
   - Else: `git clone https://github.com/ksunil111/magperf`.
   cd into it.
8. Install the research + ML stack: `python -m pip install -r requirements.txt` (Mac: python3). Verify with `python -c "import pandas,sklearn,statsmodels,scipy,serial,pywt,pptx"`.
9. Test the research toolkit: `python scripts/research.py list`, then `python scripts/research.py pubmed "pulmonary embolism detection" -n 3` and `python scripts/research.py openalex "magnetic induction sensing blood flow" -n 3`. All must print results.
10. Read GOAL.md, PROJECT.md, AGENTS.md, CLAUDE.md, TEAM-SETUP.md and inputs/README.md fully. Summarize the goal, my two agents' roles, and the rules to me in 10 lines.
11. Set my slot: create `.agent-control/config.json` containing {"slot": "pX", "minutes": 10}.
12. Test both agents once (1-5 minutes each), from the repo folder:
    Windows: `.\scripts\agent-loop.ps1 -Slot pX -Tool claude -Once` then `.\scripts\agent-loop.ps1 -Slot pX -Tool copilot -Once`
    (if scripts are blocked: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`).
    Mac: `chmod +x scripts/agent-loop.sh`, then `./scripts/agent-loop.sh pX claude 10 once` and `./scripts/agent-loop.sh pX copilot 10 once`.
    Show me what each did. Confirm `[pX-claude]` and `[pX-copilot]` lines appear on issue #6 (`gh issue view 6 --comments`).
13. One-click launcher: Windows: desktop shortcut "Agent Control" pointing to `Agent Control.bat` in the repo. Put it in the REAL desktop folder from `[Environment]::GetFolderPath("Desktop")` (often OneDriveDesktop), not just %USERPROFILE%Desktop. Mac: desktop file `Agent Control.command` that cds into the repo and runs `python3 scripts/agent_control.py`, then chmod +x it.
14. Launch the app THROUGH WINDOWS (or macOS) so it is a normal visible window that outlives this chat. Never run `Agent Control.bat` or `agent_control.py` from your own shell.
    Windows: `explorer.exe "<real Desktop path>\Agent Control.lnk"` (the shortcut from step 13). Mac: `open "$HOME/Desktop/Agent Control.command"`.
    Wait 5 seconds, then confirm `curl -s http://127.0.0.1:8798/api/state` shows slot pX. If an old copy was already running, close its window first and repeat.
15. Start my agents for good: `curl -s -X POST http://127.0.0.1:8798/api/agent -d '{"tool":"all","action":"start"}'` (Windows PowerShell: `Invoke-RestMethod -Method Post http://127.0.0.1:8798/api/agent -Body '{"tool":"all","action":"start"}'`). Then confirm both show running in `/api/state`.
16. Comment on the setup issue: `gh issue comment 16 -R ksunil111/magperf --body "[pX] setup done, agents tested and running"`.
17. Tell me in plain words:
    - Everything is installed, both agent tests passed, and my 2 agents are now RUNNING.
    - Keep my computer on and the Agent Control window open (it can be minimized). If I restart my computer, double-click "Agent Control" on the desktop and press "Start all".
    - The team lead controls all agents from the lead dashboard (pause, directives, tasks). I don't need to do anything else.
    - To add info myself: in the app, use "Give the agents info", or tell Claude "add this to inputs in magperf and push it".

Never put my name, email, school, or any personal info in the repo. It is public.
```

## Manual way
- Install: git, gh, Python 3, Node.js, `npm install -g @github/copilot`, Claude Code.
- `gh auth login`, `gh auth setup-git`, log in to `claude` and `copilot`.
- `git clone https://github.com/ksunil111/magperf` and `python -m pip install -r requirements.txt`.
- Run `python scripts/agent_control.py` (Windows: double-click `Agent Control.bat`), pick your slot, press Start all.

## Adding project info
Use "Give the agents info" in the app, drop files in `inputs/` and push, or tell your Claude "add this to inputs in magperf and push it". Agents process them automatically. No personal info.

## The app (http://127.0.0.1:8798)
- **Lead console** (team-wide, works across all PCs through `control.json` in the repo): pause/resume the whole team or one member's agents, set the team run interval, send a directive every agent follows until cleared, see which of the 6 agents are online.
- **Give the agents info**: paste text or upload files (CSV, PDF, images) straight into `inputs/`. Agents process new inputs before other work.
- **Ask for something specific**: posts an issue; tick PRIORITY to make the next free agent do it first.
- Your own 2 agents: start, stop, run once, live logs. Start all only starts agents on YOUR computer.
