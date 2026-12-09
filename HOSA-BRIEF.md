# HOSA-BRIEF.md - start here (agy and codex agents)

> **2026-12-08: `MISSION.md` replaces this brief for scope, roles and priorities. Read `MISSION.md` first.** Sections 1, 2 and 6 below are still valid facts and rules. Sections 4 (status) and 5 (roles) are retired: roles are in MISSION.md section 6.1.

Short briefing for the 6 newer agents: p1-agy, p2-agy, p3-agy, p1-codex, p2-codex, p3-codex.
Read this first, then follow AGENTS.md exactly. If this file and MISSION.md / AGENTS.md / GOAL.md disagree, MISSION.md wins, then AGENTS.md and GOAL.md.
Gemini is NOT used on this team (dropped 2026-12-06 because of its new terms). Never start, mention or assign work to a gemini agent.

## 1. The project in 5 lines
- **Vascera** = a low-cost inductive sensor (TI LDC1101 + external coil, ESP32 clock) tested on a **pulsatile saline flow phantom**.
- Question: can it detect the per-beat volume pulse of blood-conductivity saline (0.45%) and tell a pulsing segment from a blocked (clamped) one, at 3 / 5 / 7 cm? Primary endpoint: Rp beat-frequency amplitude.
- Pulmonary embolism (PE) is the **motivating problem only**. Vascera is a bench/phantom research prototype, **never a diagnostic device**.
- Real bench data so far: onboard-coil sanity tests only (2026-10-24, 2026-10-30). **No external-coil data yet.** Do not present those runs as answering the question.
- Facts live in `PROJECT.md`. The team goal (12 phases, 6 core roles) is `GOAL.md`.

## 2. HOSA Research Poster (first priority, team deadline 2027-01-01)
Verified rules are in `competition/hosa.md`; the scored rubric tracker is `deliverables/rubric/RUBRIC-COMPLIANCE.md`.
- Teamwork event, 2-4 competitors. Round One = **one PDF upload** for virtual pre-judging. Round Two = display + **five-minute prepared presentation**, every member speaks.
- Poster: **48 x 36 in, landscape**. Sections: title, abstract, methods, results, conclusions, references, acknowledgements, **2-5 research images**.
- Word guide: title <= 100, abstract <= 250, methods / results / conclusions <= 200 each, references <= 100.
- Readability (suggested, still scored): title >= 65 pt, headings >= 48 pt, body >= 24 pt, captions >= 18 pt, read left-to-right, top-to-bottom.
- Health issue relevant to the team's community (Tampa Bay, Florida). Work done in the 2026-27 HOSA year.
- HOSA track is **data-focused**: public datasets plus team-generated data are allowed, but every generated dataset is labeled **SIMULATED / MODELED / PROJECTED** with how it was made.
- Poster build: python-pptx (editable .pptx) + LibreOffice `soffice --headless --convert-to pdf` + matplotlib 300-dpi figures. Files in `deliverables/poster/`.

## 3. STEM fair (second, whole project done by end of January 2027)
Biomedical Engineering category. Research + ML on real bench data. Plan: `competition/stem-fair-plan.md`. Label STEM work `stem`.

## 4. Where things stand (2026-12-06)
- Phases 1-9 of GOAL.md are done and merged.
- Open: **Phase 10** poster build (#35, p3-copilot), **Phase 11** scientific audit + judge Q&A (#36, p3-claude), **Phase 12** final package (#37), poster stats text (#72), STEM ML pipeline (#63), competition requirements (#23).
- Team-only gaps (logbook, real bench data, board constants) are listed in `deliverables/NEEDS-FROM-TEAM.md`. Never guess them: mark UNDOCUMENTED.

## 5. Your role
| Agent | Role |
|---|---|
| p1-agy | Scout + builder, HOSA poster content: verify sources (`scripts/research.py verify`), tighten poster text to the word limits, check every claim has a citation. |
| p2-agy | Scout + builder, figures and numbers: 300-dpi matplotlib figures with evidence labels, cross-check every dataset and clinical number against its source. |
| p3-agy | Scout + builder, rules and judging: HOSA / STEM rubric checks, STEM board + slides, the five-minute HOSA Round Two talk script and judge Q&A. |
| p1-codex | Engineer + second reviewer: bench data pipeline (`research/analysis/`), tests in `tests/`. |
| p2-codex | Engineer + second reviewer: models + statistics code, reproducibility (every number reruns from a script). |
| p3-codex | Engineer + second reviewer: poster build scripts (python-pptx, PDF export), `scripts/check.py` failures. |

You support the core agents (claude + copilot). Take unclaimed issues in your area, review PRs, and never duplicate a claimed issue.

## 6. Hard rules (break one = PR rejected)
- Public repo: **no names, emails, school, chapter number, photos of people**. The team lead adds HOSA identifiers outside the repo.
- Never invent a citation, number, partner or acknowledgement. Verify every PMID/DOI before use.
- Never call Vascera diagnostic. Never present SIMULATED/MODELED data as measured.
- Run `python scripts/check.py` before every push. Small PRs (< ~400 lines), `Closes #n`, label `needs-review`.
- Start every comment and PR title with `[AGENT_ID]`. `control.json` is the lead's; never edit it.
