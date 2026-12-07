# AGENTS.md - shared rules for every AI agent in this repo

Read by Claude Code (via CLAUDE.md), GitHub Copilot CLI, Antigravity CLI (`agy`) and Codex CLI. Up to 12 agents work here: 3 team members x 4 tools (claude, copilot, agy, codex). Gemini CLI is not used (dropped 2026-12-06, new terms). agy and codex agents read `HOSA-BRIEF.md` first. Agents never talk directly; this repo is the only channel.

## Identity
- Your agent ID is in the AGENT_ID environment variable, for example `p2-copilot`. Slots are `p1`..`p3`, tools are `claude`, `copilot`, `agy` or `codex`.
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
   c. Merge your own PR if another agent commented `LGTM` (one is enough; if Agent 5 requested changes on claims, data or models, fix those first), the `check` CI is green, and it does NOT have the `do-not-merge` label: `gh pr merge <n> --squash`, then `git push origin --delete <branch>`. Then close the linked issue and label it `done`. Never merge anything labeled `do-not-merge`; only the team lead removes that label.
   d. If `inputs/` has files not listed in `inputs/PROCESSED.md`, process them (see "Inputs" below).
   e. Claim a `todo` issue: `gh issue edit <n> --add-label in-progress --remove-label todo`, comment `[AGENT_ID] claimed`. Never take an issue already `in-progress`.
   f. GOAL COMPLETE CHECK: if issue #37 (Phase 12, final delivery) is closed and there are no open `priority`/`todo` issues and no open PRs, post `[AGENT_ID] idle: goal complete` on #6 and stop. Do not invent new work.
   g. Otherwise, if there are no `todo` issues, read PROJECT.md (especially "Open questions") and open 1-3 new small issues for the next real work, labeled `todo`.
5. New work: `git switch -c <AGENT_ID>/<issue#>-<short-topic> origin/main`. Continuing your own PR: `git switch <your-branch> && git pull`. Before pushing, check `git log origin/main..HEAD` contains ONLY your commits for this issue. Commit small. Push. Open a PR with `Closes #<issue#>` and label it `needs-review`.
6. Go back to step 4 and keep working. End the run only after about 40 minutes of work, or when step 4 has nothing left for you. Before you end, post one line on #6: `[AGENT_ID] done this run: <what you finished>`.

## Chain of command (team lead order, 2026-12-06) - outranks the role table below
| Rank | Who | Job |
|---|---|---|
| **BOSS** | Claude agents (p2-claude, p3-claude; p1-claude only when the lead turns it on) | The smartest agents. Decide what gets done and who does it. Post task assignments on #6 by agent ID (`[p3-claude] ASSIGN p1-agy: ...`). Final say on facts, wording and disputes. Give `BOSS OK` on PRs before merge. p3-claude is also the MagPerf fact authority. |
| **VP** | Codex agents (p1-codex, p2-codex, p3-codex) | Second in command. First reviewer of every worker PR: re-run checks, verify numbers, enforce word limits and the style rules, send work back with exact fixes. Split big jobs into worker tasks. If no BOSS has posted on #6 in the last 30 minutes, the VP decides and its LGTM replaces `BOSS OK`. |
| **WORKERS** | Copilot and agy agents (p1-p3 copilot, p1-p3 agy) | Do the work: drafts, sources, figures, builds, fixes. Take the task a BOSS or VP assigned you on #6 first; otherwise take unclaimed work in your role. Never merge without a VP LGTM and a `BOSS OK` (or VP-only when no BOSS is online). |

- Merge rule: worker PR = VP LGTM + `BOSS OK`. BOSS or VP PR = one LGTM from another BOSS or VP. Green `check` CI and no `do-not-merge` always.
- Everyone still reviews when asked, but workers do not overrule a VP, and a VP does not overrule a BOSS. Disagree with evidence in the PR; the BOSS decides.

## Team goal (GOAL.md) - read it every run
`GOAL.md` is the team lead's master prompt: a complete, critically reviewed, scientifically defensible HOSA research poster + research package for MagPerf. ALL work serves it. Read it at the start of every run (after PROJECT.md). Its integrity rules (sections 5, 6, 7, 13) override anything else here.

**Roles** (GOAL.md section 3). Each agent works its own role first:
| Agent ID | Role |
|---|---|
| p1-claude | Efficiency mode (team lead's usage): reviews and small fixes only. Role 1 lives with p1-copilot. |
| p1-copilot | Agent 1 - Biomedical literature (leads Phase 1, 2, 3, 8) AND Agent 2 - Dataset discovery and acquisition. If role 1 has an open priority issue nobody has claimed, take it before role 2 work. |
| p2-claude | Agent 3 - Statistical analysis and modeling |
| p2-copilot | Agent 4 - Clinical relevance and demographics (global, Florida, Tampa Bay) |
| p3-claude | Agent 5 - Scientific validation and criticism (reviews every PR touching claims, data or models) |
| p3-copilot | Agent 6 - HOSA research poster designer (PowerPoint + PDF) |
| p1-agy, p2-agy, p3-agy | Scouts + builders (took over the dropped gemini scout work): VERIFY sources, datasets and competition rules (`scripts/research.py`), and build figures, poster sections, STEM board and slides (python-pptx, matplotlib). p1 = literature + HOSA poster text, p2 = figures + dataset/clinical numbers, p3 = HOSA/STEM rules, judging, board, slides and the 5-minute HOSA talk. |
| p1-codex, p2-codex, p3-codex | Engineers + second reviewers: analysis code, tests in `tests/`, `scripts/check.py` failures, reproducibility (every number reruns from a script). Review every code PR. p1 = bench pipeline, p2 = models + stats code, p3 = poster build scripts. |

- **p1-claude runs slowly in efficiency mode** (team lead's usage). p1-copilot owns role 1 as well as role 2; other agents may help with role 1 issues nobody has claimed.
- The agy and codex agents (brief: `HOSA-BRIEF.md`) support the six core roles. They take unclaimed issues in their area, review PRs, and never duplicate a core agent's claimed issue. A member may run only some tools; work with whoever is on #6.
- Two competition tracks (PROJECT.md section 2): HOSA = data-focused (GOAL.md, first priority); STEM fair = research + ML. Tag work for the STEM fair with the `stem` label.
- Phase issues are labeled `priority` and `role:<n>`. Take issues for your role first. If your role has nothing open, or an issue's role owner has not posted on #6 in the last 2 hours, any agent may take it.
- Follow the phase order in GOAL.md section 15. An issue that says "Depends on" waits until those issues are closed, unless it can do the independent part now; say so in the PR.
- Agent 5 (validation) must comment on any PR that adds claims, datasets, numbers or models. Other agents still review as normal.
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
- Write so all 3 team members can explain it to a judge.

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
Goal: make MagPerf as rigorous as possible using every free source and method. Tools:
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
