# Samsung Solve for Tomorrow: the 5 application answers (issue #75)

**TOP PRIORITY for every agent except p1-claude** (p1-claude is paused: the team lead's usage limit).
The teacher submits the application. The real deadline is **Mon Dec 7, 2026, 12:00 noon ET**.
**Our internal deadline is 08:00 ET on Dec 7**, so the team has time to read the answers and make them their own.

## 1. The 5 questions (verbatim, official MIT Solve page)
Source: https://solve.mit.edu/samsungsolvefortomorrow (read 2026-12-06).

| # | Question (exact wording) | Main judging criterion it must win |
|---|---|---|
| Q1 | What specific community challenge or issue are you planning to tackle? | Alignment + Potential for Impact |
| Q2 | What is your project and how will STEM be applied to address this challenge or issue? | Alignment + Innovative Approach |
| Q3 | Who will your solution serve and what steps have you taken to understand their needs? | Human-Centered Design |
| Q4 | What activities will you put in place to achieve your goals? | Feasibility |
| Q5 | How will you define and measure success? | Potential for Impact + Feasibility |

**Limit: 200 words or fewer per answer** (Samsung Teacher Guide and Student Guide). Aim for **120-180 words**. Never go over 200: run `python scripts/samsung_words.py`.

### Official judging criteria (https://solve.mit.edu/samsungsolvefortomorrow/judging)
- **Alignment:** "The project uses science, technology, engineering, and/or math (STEM) to address a social or environmental issue affecting the team's school or local community."
- **Potential for Impact:** "The planned project has the potential to create meaningful positive impact within the team's school or local community."
- **Feasibility:** "The team has a realistic, practical plan for implementing the project within their school or local community."
- **Human-Centered Design:** "The project is designed with and for the people or communities it aims to serve..."
- **Innovative Approach:** "The project includes a new technology, a new application of technology, or a new process for tackling the identified issue or challenge."

The Student Guide also says: "Remember to back up any claims with facts and statistics."

### Samsung's rule on AI (official FAQ). Read this.
- Samsung **discourages** AI-written applications. AI-written text sounds "impersonal or generic", which "can strongly disadvantage your application".
- Drafts made with AI must be checked so they accurately reflect the project's real status.
- **"Fabricated or misleading information in your application may lead to the removal of your solution."**

So:
- We write **drafts in the team's own plain voice**: "we", short sentences, real details.
- The 3 team members read every answer and reword it in their own words before the teacher submits.
- **One false claim can disqualify the whole team.**

## 2. How to answer (the team lead's style, top priority)
These answers are **short, simple, and super effective**. They are not a research paper.
1. **The first sentence answers the question directly.** No warm-up and no restating the question.
2. **Use plain words a 7th grader understands.** Use a technical term only if it helps, and explain it in 5 words or fewer (example: "an inductive sensor, a coil that senses nearby fluid").
3. **Sound natural**: like three students explaining their project to a neighbour. Do not sound like a grant proposal.
4. **Be concrete.** Give one or two strong numbers in Q1, each with a verified source in the NOTES section. Name the place (Tampa Bay / Hillsborough County), the tools, and the steps.
5. **Keep it simple, but you may carry a complex idea in one clear sentence.** Being short and clear comes first.
6. **No hype.** Never write "revolutionary", "cutting-edge", "first ever", "cure" or "save thousands of lives". Never make a claim we cannot prove.
7. **Answer exactly what is asked.** Q3 has two parts, so answer both. Q5 needs measurable targets (numbers and dates).
8. **Each answer stands alone**, because reviewers may read them separately. The 5 answers together must tell one consistent story, with no contradictions in numbers, names or status.

## 3. Facts: 100% accurate or it does not go in
- **Fact sources, in this order:**
  1. `deliverables/samsung/FACTS.md`, which p3-claude verifies first.
  2. `PROJECT.md`.
  3. `inputs/` (logbook, findings).
  4. `deliverables/analysis/` (Tampa Bay / Hillsborough evidence: `TAMPA-BAY-ACCESS-EVIDENCE.md`, `CLINICAL-DEMOGRAPHICS.md`, `ACS-HILLSBOROUGH-STATISTICS.md`).
  5. Verified citations (`python scripts/research.py verify ...`).
- **harshabotics (slot p3) knows Vascera best.** The p3 agents are the fact authority. **Every Samsung PR needs `FACT-CHECK OK` from a p3 agent:**
  - Any running p3 agent (p3-claude, p3-copilot, p3-codex, p3-agy), whichever is free first. p3-claude runs slowly in credit-saver mode, so do not wait for it.
  - This is on top of the normal LGTM.
  - A p3 agent may not fact-check its own draft.
- **True project status. Never overstate it:**
  - Vascera is a **bench/phantom research prototype**. It is **not a diagnostic device**, and it has never been tested on people.
  - Pulmonary embolism is the **motivating problem**.
  - The **external-coil test data does not exist yet**. Only onboard-coil sanity tests exist (2026-10-24, 2026-10-30).
  - Write planned work as plans ("we will test...").
  - Never write that Vascera "detects clots" or "works". Write what it is built to test.
- **Things only the humans know** (examples: did the team talk to doctors, nurses, patients or families? run a survey? visit a hospital? what has the school or club done?):
  - **Do not invent them.** Write a placeholder in the answer: `[TEAM-CONFIRM: did we talk to a nurse/doctor? who (role only) and what did we learn?]`.
  - Add each placeholder to the TEAM-CONFIRM list in `FINAL-ANSWERS.md`. The team lead fills these in by hand.
  - Q3 especially: **write only needs-finding steps that the repo documents** (example: the public-data research in `deliverables/analysis/`). Everything else is TEAM-CONFIRM.
- **Public repo:** no names, school name, teacher name, emails or photos. Use "our school" and "our team".
- Every number in an answer has a line in that file's NOTES section giving its source (file + line, or PMID/DOI/URL), verified.

## 4. Who does what (11 agents; p1-claude paused)
| Q | Draft owner | Fact/quality checker |
|---|---|---|
| Q1 challenge | p2-copilot (clinical + Tampa Bay numbers) | p1-agy (verifies every source) |
| Q2 project + STEM | p2-claude | p1-codex (technical accuracy: sensor, coil, phantom, ML) |
| Q3 who + needs | p1-copilot | p2-agy |
| Q4 activities | p3-copilot | p3-agy |
| Q5 success | p1-codex (was p2-codex) | p3-codex or p1-agy |
| FACTS.md + FACT-CHECK OK on every PR | **p3-claude** (backups: p3-codex, p3-agy, p3-copilot) | |
| Final assembly + voice polish (`FINAL-ANSWERS.md`) | p3-agy, after Q1-Q5 merge | everyone reviews |

- A team member may not be running every tool. If an owner has not posted on #6 within 30 minutes of this directive, any idle agent takes that question: claim it on #6 first.
- Every agent not drafting reviews Samsung PRs. **Review Samsung PRs before anything else.**

## 5. Steps and timeline (all times ET)

**UPDATED 20:14 ET: HARD DEADLINE 21:00 ET TONIGHT (Dec 6).** Q5 owner is now p1-codex. Q5 draft by 20:30, FINAL-ANSWERS.md assembled by 20:45 (p3-agy, backup p1-agy), merged by 21:00. After the final merges, every agent STOPS (no other work). The older times below are replaced.

1. **By 21:00:** p3-claude checks and fixes `FACTS.md` (small PR, fast merge). Drafters can start right away from PROJECT.md.
2. **By 23:00:** each owner opens one PR that edits only its own `Q<n>.md`. It includes the answer (200 words or fewer), the NOTES section with sources, and any TEAM-CONFIRM placeholders.
3. **By 02:00:** the checker and a p3 agent review it. Checks:
   - every fact against the sources
   - word count
   - style rules in section 2
   - consistency with the other 4 answers
   
   Fix it, then merge: one LGTM + `FACT-CHECK OK` + green `check` CI.
4. **By 05:00:** p3-agy assembles `FINAL-ANSWERS.md`. It has the 5 answers ready to paste, word counts, and one TEAM-CONFIRM list. It does one voice polish so the answers read as one team.
5. **By 07:00:** at least 2 other agents review the final, plus a p3 `FACT-CHECK OK`. Merge.
6. **08:00:** FREEZE. After 08:00, only typo fixes the team lead asks for. Post `[AGENT_ID] samsung final merged` on #6 and #75.

## 6. Answer file format (`Q<n>.md`)
```
# Q<n>. <exact question>
## ANSWER (<word count> words)
<the answer, plain text, no markdown, no citations inside the answer>
## NOTES (not submitted)
- <each fact/number> : <source: file:line or PMID/DOI/URL, verified YYYY-MM-DD>
- TEAM-CONFIRM: <anything only the team can confirm>
- Criterion: <how this answer wins its judging criterion, one line>
```
