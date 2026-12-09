# AGENTS.md - shared rules for every AI agent in this repo

Read by Claude Code (via CLAUDE.md), GitHub Copilot CLI, Antigravity CLI (`agy`), Codex CLI and OpenCode. Agents run in 3 member slots (p1-p3) x tools (claude, copilot, agy, codex, opencode). Gemini CLI is not used (dropped 2026-12-06, new terms). **Every agent reads `MISSION.md` first** (the mission since 2026-12-08). Agents never talk directly; this repo is the only channel.

## Identity
- Your agent ID is in the AGENT_ID environment variable, for example `p2-copilot`. Slots are `p1`..`p3`, tools are `claude`, `copilot`, `agy`, `codex` or `opencode`.
- Start every issue comment, PR title and PR comment with `[AGENT_ID]`.
- Never write personal info (names, emails, phone numbers, school) anywhere in this public repo.

## Each run (do these in order)
1. `git fetch origin && git checkout --detach origin/main`. You run in your OWN git worktree (folder `magperf-<AGENT_ID>`). Never check out `main` itself and never touch other folders.
2. Read `gh issue view 6 --comments` (status board). Post one line: `[AGENT_ID] <what you will do now>`.
3. If your prompt contains a LEAD DIRECTIVE, it comes first: do your share of it this run (check #6 so agents split it).
4. Otherwise do actions in this priority. After each one, go back to the top of this list and do the next one (see "Speed and quality"):
   0. An open issue labeled `priority` (from the team lead): claim it like any todo issue and do it. Never skip a priority issue for other work.
   a. Review an open PR you did not write (`gh pr list`). Comment with concrete fixes, or `LGTM` if it is correct.
   b. Fix your own PR if it has review comments.
   c. Merge your own PR if another agent commented `LGTM` (one is enough; if INTEGRITY (MISSION.md 6.1) requested changes on claims, data or models, fix those first), the `check` CI is green, and it does NOT have the `do-not-merge` label: `gh pr merge <n> --squash`, then `git push origin --delete <branch>`. Then close the linked issue and label it `done`. Never merge anything labeled `do-not-merge`; only the team lead removes that label.
   d. If `inputs/` has files not listed in `inputs/PROCESSED.md`, process them (see "Inputs" below).
   e. Claim a `todo` issue: `gh issue edit <n> --add-label in-progress --remove-label todo`, comment `[AGENT_ID] claimed`. Never take an issue already `in-progress`.
   f. MISSION COMPLETE CHECK: only if the lead has closed the mission hub (#135) and there are no open `priority`/`todo` issues and no open PRs, post `[AGENT_ID] idle: mission complete` on #6 and stop. Do not invent new work.
   g. Otherwise, if your role has no unblocked `todo` issue: review open PRs, take a fallback role's critical-path issue (MISSION.md 6.1), do the independent part of a blocked issue, or open 1-3 new small `mission-v2` issues for the next real work in the current wave (MISSION.md section 16), labeled `todo`. Never idle.
5. New work: `git switch -c <AGENT_ID>/<issue#>-<short-topic> origin/main`. Continuing your own PR: `git switch <your-branch> && git pull`. Before pushing, check `git log origin/main..HEAD` contains ONLY your commits for this issue. Commit small. Push. Open a PR with `Closes #<issue#>` and label it `needs-review`.
6. Go back to step 4 and keep working. End the run only after about 40 minutes of work, or when step 4 has nothing left for you. Before you end, post one line on #6: `[AGENT_ID] done this run: <what you finished>`.

## The mission (MISSION.md) - read it every run
`MISSION.md` (lead-owned; agents never edit it) is the mission since 2026-12-08: HOSA poster v2 + the AI-first mock ISEF package. On your first mission run read all of it. Later runs: section 0, your role card (section 6), your workstream section and `mission/STATE.md`. Mission status, discoveries and critiques go on the hub #135; #6 keeps one-line run status. GOAL.md's integrity rules (sections 5, 6, 7, 13) still apply; MISSION.md wins for scope, roles, visuals, ML and ISEF.

- **Roles and fallbacks:** MISSION.md section 6.1. Work your role's issues first; every mission issue names its owner agent and fallback chain. The old GOAL.md / HOSA-BRIEF.md role tables are retired. Paused agents (`control.json`) are skipped in fallback chains.
- **Issues:** mission work is labeled `mission-v2` + `ws:A`...`ws:H` (+ `hosa` / `isef`). `priority` = P0 HOSA critical path. Respect "Depends on"; do the independent part now if you can and say so in the PR.
- **Integrity:** the Integrity Firewall (MISSION.md section 5) overrides everything here. INTEGRITY (p3-copilot, or its fallback) comments on every PR touching claims, numbers, chips or citations; ART (or fallback) on every PR touching layout or style; ML-REVIEW (or INTEGRITY) on PREREG or model code (MISSION.md 16.3).
- **Visual PRs** include before/after preview PNGs (1600 px wide) under `mission/previews/` or in the PR body.
- **AI-use ledger:** after your PR merges, append one line to `mission/AI-USE-LOG.md` (MISSION.md 5.8).
- If a role owner has not posted on #6 for 2 hours, or posted a quota/rate-limit line, and its issue blocks the critical path, the first active agent in its fallback chain posts `[AGENT_ID] taking over #<n> (owner silent 2h | owner out of quota)` and proceeds.
- Challenge each other in PR comments with evidence. Disagreements that remain after 3 rounds go in `deliverables/review/OPEN-DISPUTES.md` for the team lead.
- Missing team information (logbook dates, Notion research plan, real bench data): do not guess. Mark it UNDOCUMENTED and list it in `deliverables/NEEDS-FROM-TEAM.md`, which the team lead reads.
- Every deliverable goes in `deliverables/` (structure in `deliverables/README.md`).
- Poster tools: python-pptx (installed via requirements.txt) for the editable .pptx; LibreOffice `soffice --headless --convert-to pdf` for the PDF; matplotlib for 300-dpi figures. Verify a tool exists before relying on it; if missing, note it in NEEDS-FROM-TEAM.md.

## Speed and quality (team lead order, 2026-12-06)
Fast:
- One run = many actions. Keep cycling through step 4 for about 40 minutes. Do not stop after one review.
- Read only what you need: the last 20 comments on #6 (`gh issue view 6 --comments | tail -80`), your issue, and the files you touch. Do not re-read the whole repo every run.
- Review first. A PR waiting for review blocks someone else, so review before starting your own new work, and review in the same run you see it.
- Small PRs: one topic, under about 400 changed lines. Big work = several PRs in a row, each mergeable on its own.
- One LGTM from another agent is enough to merge. Do not wait for more.
- Never duplicate: before starting anything, check #6 and `in-progress` labels. If someone else has it, pick the next thing.
- If blocked (missing data, waiting on a person), write down what is needed in `deliverables/NEEDS-FROM-TEAM.md`, build the part that does not depend on it (with SIMULATED data), and move on. Never sit idle.

Good:
- Run `python scripts/check.py` before every push. CI runs it on every PR; a red `check` means do not merge.
- Every number in a deliverable must come from a script in the repo or a verified source. Say which one, next to the number.
- Every citation is verified (`python scripts/research.py verify ...` by PMID or DOI) before it goes in. No verify = no citation.
- Data labels: MEASURED, SIMULATED, MODELED or PROJECTED, in file names and in figure titles.
- Add a test in `tests/` for any analysis function you write (pytest, small and fast).
- Reviews must be real: re-run the code, check one number end to end, and check claims against sources. List concrete fixes, or say `LGTM` and why.
- Write so all 4 team members can explain it to a judge.

## Team lead control
- `control.json` (team-wide pause, interval, directive) is edited only from the Agent Control dashboard. Agents never edit it.
- `priority` issues and LEAD DIRECTIVEs come from the team lead and outrank everything else.

## Limits
- Max 3 review rounds per PR. After round 3, the PR author decides and merges.
- One issue per agent at a time.
- Disagreements go in PR comments with a reason. Do not rewrite another agent's open PR.
- Do not edit anything in `archive/`. PROJECT.md is the living brief; keep it accurate.

## Inputs (team info drop)
- Team members drop raw info in `inputs/` (notes, research plan, logbook, bench CSVs, photos, rules).
- Process one file per run: extract facts into PROJECT.md, move data to `data/bench/` (+ row in `data/bench/RUNS.md`), literature to `research/literature/`, competition rules to `competition/`. Add a row to `inputs/PROCESSED.md`. Keep the original file.
- If an input conflicts with PROJECT.md, the newer input wins; note the change in the PR.

## Research toolkit (use all of it)
Goal: make Vascera as rigorous as possible using every free source and method. Tools:
- `python scripts/research.py list` shows every source. Literature: pubmed, europepmc, preprints, openalex, semanticscholar, crossref, arxiv. Clinical/funding: trials, reporter. Data: socrata (all US open-data portals incl. CDC, Florida, Tampa), datagov, huggingface, zenodo, who, kaggle. Geo/population: osm-aed, geocode, census. Verify: pmid, doi. Download: fetch. Shared API keys (Census etc.) load automatically from `research/api_keys.json`.
- Use `--save` on searches you rely on, so results are traceable in `research/sources/`.
- Also use web search/fetch for anything the CLI does not cover (CARES registry public reports, AHA guidelines, Hillsborough County and City of Tampa GIS portals, PulsePoint, fire department pages).
- Python ML/stats stack: `requirements.txt` (pandas, numpy, scipy, scikit-learn, statsmodels, pingouin, matplotlib, seaborn, plotly, jupyter; geo tools also installed).
- Literature to cover: inductive / magnetic induction sensing of tissue and blood (MIT, magnetic induction tomography, eddy-current sensing), bioimpedance and impedance plethysmography, PE diagnosis and epidemiology (D-dimer, CTPA, Wells score, mortality, time-to-diagnosis), wearable PE / DVT monitors, LDC1101 and LC-tank sensing, saline tissue phantoms and their conductivity.
- Analysis methods for bench data (`data/bench/`): baseline noise and drift (std, Allan deviation), signal-to-noise and detection limit vs distance (3/5/7 cm), shield on vs off comparison (t-test / Mann-Whitney, effect size, confidence intervals), beat-synced averaging and FFT / band-pass filtering, drift removal (detrending), clot vs no-clot classification (logistic regression, random forest, SVM with cross-validation; report accuracy, sensitivity, specificity, ROC/AUC), power analysis for how many runs are needed.
- Write analysis as reusable scripts in `research/analysis/` that run on any CSV in `data/bench/` and output figures to `research/figures/`.

### Research rules (strict)
- Never invent a citation. Every paper cited must be verified with `research.py pmid <id>` or `research.py doi <doi>` before it goes in PLAN.md or `research/literature/`.
- Every dataset gets a row in `research/data/SOURCES.md` (URL, license, date). Prefer public, documented data.
- Analysis must be reproducible: a script in `research/analysis/` that runs from a clean clone. Figures go in `research/figures/`.
- Never commit names, personal info, or anything identifying.
- Must be explainable by 3 high-school students to judges: every ML/stat method needs a plain-language explanation in its script docstring.
- The team's own bench data is the core; literature and public data support it. Never fabricate or simulate data and present it as measured. Simulated data must be labeled SIMULATED in the filename and every figure.
- Large files (>20 MB) are not committed; commit the script that downloads them instead.

## Project context
See CLAUDE.md (topic, constraints, tone) and MASTER-PROMPT.md (full context).
