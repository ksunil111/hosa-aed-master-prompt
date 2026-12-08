# Vascera Research-Development Timeline

This timeline uses dated records in the repository, the team logbook export, and GitHub issue/PR history. It does not infer undocumented experiments or results. The logbook export ends on 2026-11-11; later team activity is not covered.

## 1. Verified timeline

| Date | Evidence | Verified milestone |
|---|---|---|
| 2026-09-01 | `inputs/2026-12-06-logbook-export.md` | The logbook records the project kickoff. The entry says no September Notion record exists and does not describe the kickoff activities. |
| 2026-10-05 to 2026-10-06 | `inputs/2026-12-06-logbook-export.md` | The team brainstormed and reviewed the initial concept; the logbook dates the creation of the Vascera Research Plan to Oct 6. |
| 2026-10-10 to 2026-10-12 | `inputs/2026-12-06-logbook-export.md` | The research plan was organized into phases, the LDC1101 Click was selected, and the saline phantom, servo/syringe pulse, Y-bypass concept, and initial bench-test plan were documented. These are plans, not proof the tests were completed. |
| 2026-10-14 | `inputs/2026-12-06-logbook-export.md` | A logbook entry records study of inductive sensing; it does not document a completed literature review. |
| 2026-10-15 | `inputs/2026-12-06-logbook-export.md`; `inputs/2026-12-06-test-data-and-key-facts.md` | The team recorded a budget estimate: $547.88 buy-now and $684.44 for the full listed plan before tax/shipping. These are list-price estimates, not verified paid amounts. The early-November status note separately gives a projected $65-115 parts cost per production pad. |
| 2026-10-18 | `inputs/2026-12-06-logbook-export.md` | Logbook entries record creation/backfilling of the logbook database and paperwork planning. |
| 2026-10-24 | `inputs/2026-12-06-test-data-and-key-facts.md`; `PROJECT.md`, Section 6 | MEASURED onboard-coil hand-proximity sanity test. LHR changed at 1-2 cm, while Rp responded clearly mainly at touch. The recorded baseline standard deviations were about 8.75 LHR counts and 378 Rp counts. No external-coil data are represented by this test. |
| 2026-10-25 | `inputs/2026-12-06-logbook-export.md` | An onboard-coil range test was logged outdoors in warm conditions. The entry reports temperature-related drift; the measurements are not available here as raw data. |
| 2026-10-28 | `inputs/2026-12-06-logbook-export.md` | An indoor repeat range test and analysis were logged. The team noted unstable hand-proximity readings, mixed capacitive/magnetic effects, and proposed a grounded comb shield. Detailed raw readings and the exact hand distance for the cited LHR change are unavailable. |
| 2026-10-30 | `inputs/2026-12-06-logbook-export.md`; `PROJECT.md`, Section 6 | MEASURED onboard-coil saline-versus-distilled bag test (summary only; raw CSV unavailable). The logbook reports similar Rp reductions for both liquids, no significant saline-specific Rp difference above drift, and a larger LHR drop for saline. Drift and two ESP32 restarts limit interpretation. |
| 2026-10-30 | `inputs/2026-12-06-logbook-export.md` | A grounded-comb shield test and a frequency-comparison test were planned. The logbook describes C4 as 330 pF and proposes changing it to about 150 pF; it does not verify the installed value or that the change/test occurred. |
| 2026-11-03 | `inputs/2026-11-03-findings-note.md`; `inputs/2026-12-06-logbook-export.md` | A DAQ desktop app was documented with stream, replay, and export functions. Its sensor constants were explicitly placeholders. Its `lhr_raw` field mapping to the Step 2 firmware's 16-bit `l_raw` is unresolved. |
| 2026-11-10 | `inputs/2026-12-06-logbook-export.md` | A research-only entry covered soldering safety and the planned comb-shield test; no build or test is recorded for this date. |
| 2026-11-11 | `inputs/2026-12-06-logbook-export.md` | The team logged building a grounded comb shield and rerunning brine and baseline tests. No numerical results or raw data are provided. This is distinct from the team lead's 2026-12-06 decision to use a solid, grounded shield. |
| 2026-12-04 | `PROJECT.md`, Sections 3-5 | The current hardware/phantom plan and 3/5/7 cm test plan were recorded. Planned concentrations are 0.45%, 0.35%, and 0.1% saline; the planned loop uses a servo/syringe, balloons, and a Y-bypass. |
| 2026-12-05 | Git commits, PRs #1-#14 (created 2026-12-05; #14 merged 2026-12-06), and issue #6 | Coordination, planning, and the earlier project workflow were established. These records predate the verified Vascera transition. |
| 2026-12-06 | Git commit `8569f20` | Project direction was switched to Vascera and the AED-specific work was archived. |
| 2026-12-06 | Git commits `619503a`, `6dbd43d` (AGENT_ID workflow, loop scripts, Agent Control), `9a7acb8`, `80dc8df` (research toolkit, shared API keys) and `fa3483b` (team setup instructions) | Shared AGENT_ID-based workflow, team setup, and repository research tools were added. |
| 2026-12-06 | `GOAL.md` and team GitHub issues | The master Vascera research goal and numbered Phase 1-12 work plan were established. |
| 2026-12-06 | Issue #24 and PR #25 | A simulated 3/5/7 cm open-versus-blocked-vessel signal estimate was added and merged. It is explicitly labeled SIMULATED, not measured. |
| 2026-12-06 | Issue #26 and PR #40 | The project reconstruction deliverable was completed and merged. |
| 2026-12-06 | Issue #29 and PR #41 | A dataset inventory and relationship matrix were completed and merged. |
| 2026-12-06 | PR #46 | This Phase 8 timeline was merged (21:40 UTC). |
| 2026-12-06 | PR #43 | Phase 5 Hillsborough ACS baseline analysis was merged (21:41 UTC). |
| 2026-12-06 | PR #42 | Phase 2 research question, hypotheses and scope were merged (22:10 UTC). |
| 2026-12-06 | PR #39 | Bench analysis pipeline for LDC1101 Rp/LHR was merged (22:16 UTC). Tested on SIMULATED data only; no measured bench data. |
| 2026-12-06 | PR #44 | Phase 7 clinical impact and demographics evidence was merged (22:24 UTC). |
| 2026-12-06 | PR #47 | STEM fair research + ML plan was merged (22:44 UTC), including pre-registered control rules in `data/bench/RUNS.md`. |
| 2026-12-06 | PRs #48, #53, #55, #54, #62, #60 | Phase 6 physics models M1-M5 (SIMULATED), Phase 10 poster scaffold, Phase 4 dataset-record corrections, dated-input reconciliation, Step 2 log loader (SIMULATED-tested) and Phase 9 HOSA rubric were merged between 23:24 and 23:37 UTC. |
| 2026-12-06 | Team lead update in `PROJECT.md` and issue #52 | HOSA Research Poster deadline set to 2027-01-01; STEM Biomedical Engineering work (including board and presentation) due by end of January 2027. Lead selected a solid, grounded shield, superseding the logged comb design; external-coil bench data/settings/photos are still requested. |

## 2. Development gaps

The records establish some planning and onboard-coil tests, but do not establish later prototype and external-coil milestones.

| Item | Status | Missing evidence |
|---|---|---|
| 2026-09-01 kickoff | **PARTIAL** | The logbook records the date but explicitly lacks a description of the activities. |
| Coil and board assembly | **UNDOCUMENTED** | Exact build dates, measured components, and hardware revisions. |
| 2026-10-24 test context | **PARTIAL** | The onboard-coil hand test is summarized; exact test time, firmware configuration, and raw export are absent. |
| 2026-10-25 / 2026-10-28 range tests | **PARTIAL** | Narrative observations are logged, but raw readings and run identifiers are unavailable. |
| 2026-10-30 saline test | **PARTIAL** | Summary results are logged, but raw CSV and full analysis are unavailable. |
| External-coil first successful test | **UNDOCUMENTED** | Build/test dates, coil turns/Q/inductance, confirmed C4, tank frequency, firmware used, and serial CSV results. |
| Individual Test A-D runs | **UNDOCUMENTED** | Dates, open/blocked conditions, concentrations, distances, shield configurations, repetitions, and raw result files. |
| 2026-11-11 brine rerun | **PARTIAL** | A grounded-comb-shield brine and baseline rerun is logged, but numerical results and photos are absent. |
| Prototype revisions | **UNDOCUMENTED** | Dates and details for external-coil changes, servo timing, bypass/clot mechanism, shield changes, and register-setting changes. |
| HOSA/STEM submission details | **PARTIAL** | Event/category and deadlines are recorded in the 2026-12-06 lead update; submission dates, poster size, and rubric release details still need confirmation. |
| Research-plan decisions after 2026-11-11 | **UNDOCUMENTED** | The supplied logbook export stops on 2026-11-11. |

## 3. Evidence labels

- **MEASURED (Vascera bench):** The logbook summarizes an onboard-coil hand-proximity test (2026-10-24) and a saline-versus-distilled bag test (2026-10-30). Raw CSVs are not present, and neither is external-coil evidence.
- **SIMULATED:** The blocked-versus-open vessel estimate in PR #25 is a model result.
- **REAL-WORLD BASELINE:** Public-dataset or clinical findings acquired by later research phases.
- **PROJECTED (hypothetical):** Future impact estimates that have not been measured in the team's bench.

## 4. Sources

- `PROJECT.md`
- `inputs/2026-12-06-logbook-export.md`
- `inputs/2026-12-06-test-data-and-key-facts.md`
- `inputs/2026-11-03-findings-note.md`
- Git log for commit hashes and commit dates
- GitHub issue and PR creation/merge records
- `deliverables/NEEDS-FROM-TEAM.md`
