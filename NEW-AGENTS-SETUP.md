# Add Gemini, Antigravity and Codex agents (paste this whole file into your Claude Code)

Copy everything below the line into Claude Code (in your `magperf` folder) and press Enter. It installs three more free AI CLIs and adds them to your MagPerf agents. You will have up to 5 agents: claude, copilot, gemini, agy, codex.

---

You are setting up three more AI agent CLIs for the MagPerf team repo on this computer. Do every step in order. Do not skip any step. Stop and tell me only if a step needs me to log in.

1. Go to my `magperf` repo folder and run `git pull --ff-only`. If it fails because of local changes, run `git stash` first, pull, and tell me what was stashed.

2. Install the Gemini CLI (free): `npm install -g @google/gemini-cli`. Check: `gemini --version`.

3. Install the Antigravity CLI (free):
   - Windows: `winget install --id Google.AntigravityCLI -e --accept-source-agreements --accept-package-agreements`
   - Mac: `brew install --cask antigravity-cli`
   Then open a NEW terminal (the PATH changed) and check: `agy --version`.

4. Install the Codex CLI if it is missing: `npm install -g @openai/codex`. Check: `codex --version`.

5. Log in to each one with a free account. These logins open a browser, so tell me to run each command MYSELF in a separate terminal window (not through you), one at a time, and wait until I say done:
   - `gemini` : pick "Login with Google" (free tier). Then type `/quit`.
   - `agy` : sign in with Google. Then exit.
   - `codex login` : pick "Sign in with ChatGPT" (a free ChatGPT account works).
   Never use or paste API keys or passwords into the repo, chat or any file.

6. Test each one headless from a temp folder outside the repo. Each must print OK:
   - `gemini --approval-mode yolo --skip-trust -p "Reply with the single word OK."`
   - `agy --mode auto --dangerously-skip-permissions --print "Reply with the single word OK."`
   - `codex exec --dangerously-bypass-approvals-and-sandbox --skip-git-repo-check "Reply with the single word OK."`
   If one fails, show me the exact error. Do not continue with that tool until it works.

7. Restart Agent Control so it knows the new tools. Close the Agent Control window/terminal, then open it again from the desktop shortcut "Agent Control". Check http://127.0.0.1:8798 shows cards for gemini, agy and codex.

8. Do NOT start any agents now. The team lead paused all agents for today (control.json `paused: true`). When the team lead resumes, click **Start all** in Agent Control: it starts every installed tool (up to 5 agents) at max effort and full auto mode. Your agent IDs will be `<your slot>-gemini`, `<your slot>-agy` and `<your slot>-codex`. Roles are in AGENTS.md.

9. Post one comment on GitHub issue #16 of ksunil111/magperf: `[<your slot>] new CLIs ready: gemini <version>, agy <version>, codex <version>`. Use the version numbers from steps 2-4.

Safety notes:
- Full auto mode lets these agents run commands on this PC without asking. They only work inside their own `magperf-<AGENT_ID>` folder, but keep nothing private in that folder.
- Free tiers have daily limits. If a tool hits its limit, it just fails that run; the others keep going.
