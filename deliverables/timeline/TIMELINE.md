# MagPerf Research-Development Timeline

This timeline uses only dates that are recorded in repository files, git history, or GitHub issue/PR records. Missing team, prototype, or bench dates are marked **UNDOCUMENTED** and are not inferred.

## 1. Verified timeline

| Date | Evidence | Verified milestone |
|---|---|---|
| 2026-10-24 | `PROJECT.md`, Section 6 | Onboard-coil-only hand-proximity sanity test. Results were recorded as timestamp-free run-by-run observations; the hardware configuration was not the later external-coil configuration. |
| 2026-12-04 | `PROJECT.md`, Sections 3-5 | Current bench plan was documented: LDC1101 and ESP32 architecture, external coil, planned 0.45%/0.35%/0.1% saline concentrations, pulsatile loop, and 3/5/7 cm tests. |
| 2026-12-05 | Git commits, PRs #1-#14, and issue #6 | Coordination, planning, and the earlier project workflow were established. These records predate the verified MagPerf transition. |
| 2026-12-06 | Git commit `8569f20` | Project direction was switched to MagPerf and the AED-specific work was archived. |
| 2026-12-06 | Git commit `fa3483b` and issue setup records | Shared AGENT_ID-based workflow, team setup, and repository research tools were added. |
| 2026-12-06 | `GOAL.md` and team GitHub issues | The master MagPerf research goal and numbered Phase 1-12 work plan were established. |
| 2026-12-06 | Issue #24 and PR #25 | A simulated 3/5/7 cm open-versus-blocked-vessel signal estimate was added and merged. It is explicitly labeled SIMULATED, not measured. |
| 2026-12-06 | Issue #26 and PR #40 | The project reconstruction deliverable was completed and merged. |
| 2026-12-06 | Issue #29 and PR #41 | A dataset inventory and relationship matrix were completed and merged. |
| 2026-12-06 | PR #42 | Phase 2 research-question work was opened for review; no merge date is verified in this repository snapshot. |
| 2026-12-06 | PR #43 | Phase 5 Hillsborough baseline analysis work was opened for review; no merge date is verified in this repository snapshot. |
| 2026-12-06 | PR #44 | Phase 7 clinical-impact work was opened for review; no merge date is verified in this repository snapshot. |

## 2. Development gaps

The following dates and outcomes cannot be reconstructed responsibly from the repository:

| Item | Status | Missing evidence |
|---|---|---|
| Team project start | **UNDOCUMENTED** | Exact date MagPerf began, with the team logbook or dated team records. |
| Coil and board assembly | **UNDOCUMENTED** | Exact build dates, who performed each change, measured components, and hardware revisions. |
| 2026-10-24 test context | **UNDOCUMENTED** | Exact test time, firmware settings, external environmental conditions, and raw export beyond summarized values. |
| External-coil first successful test | **UNDOCUMENTED** | Build and test dates, coil dimensions/turns/Q, tank capacitor, and serial CSV results. |
| Individual Test A-D runs | **UNDOCUMENTED** | Dates, open/clot conditions, concentrations, distances, shield configurations, repetitions, and raw result files. |
| Prototype revisions | **UNDOCUMENTED** | Dates of external-coil changes, servo timing changes, bypass/clot mechanism changes, shield changes, and board register-setting changes. |
| HOSA/STEM submissions and deadlines | **UNDOCUMENTED** | HOSA event, STEM fair, competition dates, submission deadline, and rubric release date. |
| Team research-plan decisions | **UNDOCUMENTED** | Dated Notion entries and the team's original hypotheses, test sequence, and changes from 2026-12-04 onward. |

## 3. Evidence labels

- **MEASURED (MagPerf bench):** no external-coil bench run or CSV is present in the repository, so it must not be included as measured evidence.
- **SIMULATED:** the blocked-versus-open vessel estimate in PR #25 is a model result.
- **REAL-WORLD BASELINE:** public-dataset or clinical findings acquired by later research phases.
- **PROJECTED (hypothetical):** future impact estimates that have not been measured in the team's bench.

## 4. Sources

- `PROJECT.md`
- Git log for commit hashes and commit dates
- GitHub issue and PR creation/merge records
- `deliverables/NEEDS-FROM-TEAM.md`
- `inputs/PROCESSED.md`
