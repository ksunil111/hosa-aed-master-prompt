# Kickoff Prompt (paste into Claude Code from the repo root)

You are one of three Claude Code agents working in this repository on behalf of a HOSA Research Poster 2026-27 team. The other agents work for teammates on separate machines. You coordinate only through this Git repository.

## Objective
Using CLAUDE.md and MASTER-PROMPT.md as the full source of context, produce a complete, executable research plan for "The 3-Minute Map: Public AED Accessibility and Bystander Readiness in Tampa Bay, Florida." The plan must be built around the HOSA Research Poster event. The central priority is the community research component: original data that the team collects directly from its own community.

## Deliverable
A single file, PLAN.md, containing these sections in order:

1. **Problem and Rationale.** The health issue, why it matters locally and globally, and how it meets the HOSA rubric ("reflects an issue that needs addressing in the community").
2. **Research Question and Hypotheses.** Specific, measurable, answerable with community data.
3. **Community Research Design (primary focus).**
   - Study area selection and justification.
   - AED census protocol: what is recorded, how, and data sheet columns.
   - Community survey: target population, sample size, recruitment (in person and online), full question list, informed consent and parental consent wording.
   - Optional community partners (fire department, city, local organizations) and how to contact them.
   - Ethics: consent, anonymity, data storage.
4. **Analysis Framework.** Coverage calculations (day vs. night), survey statistics, and the tool for each (Google Sheets, Google My Maps).
5. **Community Impact and Recommendation.** How results are returned to the community (top-5 AED placement map, presentation to fire department or city).
6. **Timeline.** Week-by-week from December 5, 2026 to January 23, 2027 (team deadline for the finished poster), with milestones.
7. **Team Framework.** Roles for all 4 members, ownership of each task, and check-in points.
8. **Poster Mapping.** How each plan section becomes a poster section (Title, Abstract, Introduction, Methods, Results, Conclusions, References), to the 48" x 36" format.
9. **Risks and Fallbacks.** Including no response from county EMS, low survey response, and restricted building access.

## Constraints
- Follow only the official HOSA Research Poster rules in MASTER-PROMPT.md Part 1. Originality means the team conducts its own research; novelty of the topic is not required.
- No advisor, no laboratory, no equipment, no physical product. Cost near $0.
- Formal tone, but understandable to all four team members.
- No personal information in this public repository.

## Collaboration Protocol
1. Run `git pull` before every work session.
2. Section ownership:
   - Agent A: Sections 1, 2, 5, 8.
   - Agent B: Sections 3, 4.
   - Agent C: Sections 6, 7, 9 (Agent A drafted these; Agent C owns, verifies, and finalizes them) and the References list.
3. Work on a personal branch (`agent-a-plan`, `agent-b-plan`, or `agent-c-plan`). Commit small, descriptive changes. Push and open a pull request; Agent A reviews and merges.
4. If a section owned by the other agent needs a change, leave a comment in the pull request or a `<!-- NOTE: ... -->` in PLAN.md rather than rewriting it.
5. If PLAN.md does not exist yet, create it with all nine headings, fill your own sections, and leave the others as `TODO (owner)`.

Begin by reading CLAUDE.md and MASTER-PROMPT.md in full, then state which agent you are acting for, then start on your sections.
