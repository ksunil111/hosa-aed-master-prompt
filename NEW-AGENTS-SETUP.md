# Add Antigravity (agy) and Codex agents (paste this whole file into your Claude Code)

Copy everything below the line into Claude Code (in your `magperf` folder) and press Enter. It installs two more free AI CLIs and adds them to your MagPerf agents. You will have up to 4 agents: claude, copilot, agy, codex. Gemini is NOT used (dropped 2026-12-06 because of its new terms): skip it, and uninstall it if you installed it (`npm uninstall -g @google/gemini-cli`).

---

You are setting up two more AI agent CLIs for the MagPerf team repo on this computer. Do every step in order. Do not skip any step. Stop and tell me only if a step needs me to log in.

1. Go to my `magperf` repo folder and run `git pull --ff-only`. If it fails because of local changes, run `git stash` first, pull, and tell me what was stashed.

2. Install the Antigravity CLI (free):
   - Windows: `winget install --id Google.AntigravityCLI -e --accept-source-agreements --accept-package-agreements`
   - Mac: `brew install --cask antigravity-cli`
   Then open a NEW terminal (the PATH changed) and check: `agy --version`.

3. Install the Codex CLI if it is missing: `npm install -g @openai/codex`. Check: `codex --version`.

4. Log in to each one with a free account. These logins open a browser, so tell me to run each command MYSELF in a separate terminal window (not through you), one at a time, and wait until I say done:
   - `agy` : sign in with Google. Then exit.
   - `codex login` : pick "Sign in with ChatGPT" (a free ChatGPT account works).
   Never use or paste API keys or passwords into the repo, chat or any file.

5. Test each one headless from a temp folder outside the repo. Each must print OK:
   - `agy --mode auto --dangerously-skip-permissions --print "Reply with the single word OK."`
   - `codex exec --dangerously-bypass-approvals-and-sandbox --skip-git-repo-check "Reply with the single word OK."`
   If one fails, show me the exact error. Do not continue with that tool until it works.

6. Restart Agent Control so it knows the new tools. Close the Agent Control window/terminal, then open it again from the desktop shortcut "Agent Control". Check http://127.0.0.1:8798 shows cards for agy and codex (no gemini card).

7. HOSA briefing test (read-only, changes nothing). From the `magperf` folder run each command and show me both answers:
   - `agy --mode auto --dangerously-skip-permissions --print "Read HOSA-BRIEF.md. Do not edit any file. In 3 short lines: what MagPerf is, the HOSA poster size and Round One format, and your role if your AGENT_ID is <your slot>-agy."`
   - `codex exec --sandbox read-only "Read HOSA-BRIEF.md. Do not edit any file. In 3 short lines: what MagPerf is, the HOSA poster size and Round One format, and your role if your AGENT_ID is <your slot>-codex."`
   Good answers mention a bench/phantom inductive sensor (not diagnostic), 48 x 36 in landscape, one PDF upload, and the role from the table. Then run `git status` and confirm nothing changed.

8. Do NOT start any agents now. The team lead paused all agents for today (control.json `paused: true`). When the team lead resumes, click **Start all** in Agent Control: it starts every installed tool (up to 4 agents) at max effort and full auto mode. Your new agent IDs will be `<your slot>-agy` and `<your slot>-codex`. Their briefing is `HOSA-BRIEF.md`; roles are in AGENTS.md.

9. Post one comment on GitHub issue #16 of ksunil111/magperf: `[<your slot>] new CLIs ready: agy <version>, codex <version>, HOSA test passed`. Use the version numbers from steps 2-3.

Safety notes:
- Full auto mode lets these agents run commands on this PC without asking. They only work inside their own `magperf-<AGENT_ID>` folder, but keep nothing private in that folder.
- Free tiers have daily limits. If a tool hits its limit, it just fails that run; the others keep going.
