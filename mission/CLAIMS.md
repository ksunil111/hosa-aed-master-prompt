# mission/CLAIMS.md - every claim on any deliverable

One row per sentence-level claim on the HOSA poster, the ISEF board, paper, slides or talk (MISSION.md sections 5 and 7). Rows are append-only; update only the status of your own row. INTEGRITY (p3-copilot, or its fallback chain in MISSION.md 6.1) is the verifier.

- **id:** `C-HOSA-001`, `C-ISEF-001`, ...
- **evidence:** the `mission/NUMBERS.json` id, data file or script that supports the claim.
- **label:** MEASURED, SIMULATED, MODELED, PUBLIC DATA, PROJECTED or CONCEPT (MISSION.md 5.1).
- **source:** citation key verified with `scripts/research.py pmid|doi`, or the script path.
- **status:** `DRAFT` -> `VERIFIED` (INTEGRITY) or `REJECTED` (with the reason). Only VERIFIED claims may appear on a frozen deliverable.

| id | text | evidence | label | source | verifier | status |
|---|---|---|---|---|---|---|
| C-HOSA-001 | Title: Can a Mattress Pad Hear a Lung Lose Its Pulse? | question only; no factual claim | CONCEPT | STORY proposal (#135); the lead approves the title |  | DRAFT |
| C-HOSA-002 | Subtitle: a bench and simulation study of contactless pulmonary embolism early warning for bed-bound patients in Tampa Bay | data/bench/RUNS.md (bench); research/ml/twin/ (simulation) | SIMULATED | repo contents; true once the twin cohort exists (M-15) |  | DRAFT |
| C-HOSA-003 | Up to {{community.us.vte_affected_per_year_max}} people in the US are affected by VTE each year | community.us.vte_affected_per_year_max | PUBLIC DATA | CDC-VTE-FACTS-2025 (cdc.gov facts-stats page; sentence quoted in the NUMBERS note) |  | DRAFT |
| C-HOSA-004 | For about {{community.us.pe_sudden_death_first_symptom_pct}}% of people with a PE, sudden death is the first symptom | community.us.pe_sudden_death_first_symptom_pct | PUBLIC DATA | CDC-VTE-FACTS-2025 |  | DRAFT |
| C-HOSA-005 | Risk is particularly high during or just after a hospital stay | CDC: "People are at particularly high risk for VTE during or just after a hospitalization (with or without surgery)" (deliverables/samsung/FACTS.md, fetched 2026-12-07) | PUBLIC DATA | CDC-VTE-FACTS-2025 |  | DRAFT |
| C-HOSA-006 | Objective: test how deep and how reliably a contactless coil pad could flag a lung region that breathes but has lost its pulse | MISSION.md 3.2 (team research question) | CONCEPT | team Research Plan via MISSION.md 3.2 |  | DRAFT |
| C-HOSA-007 | Methods: bench tests of a TI LDC1101 coil sensor; a physics digital twin of virtual bed-bound patients; a pre-registered logistic regression | data/bench/RUNS.md; research/ml/twin/; research/ml/PREREG.md (tag ml-prereg-v1 pending) | SIMULATED | repo files; true after the PREREG tag and M-21 |  | DRAFT |
| C-HOSA-008 | A hand 2 cm from the onboard coil shifted its LHR reading by {{bench.onboard.lhr.z_2cm}} baseline SDs (one reading) | bench.onboard.lhr.z_2cm | MEASURED | research/analysis/poster_numbers.py::hand_test_stats; data/bench/onboard/2026-10-24-onboard-hand-test-MEASURED.csv |  | DRAFT |
| C-HOSA-009 | In simulation, the primary model reached an AUC of {{pending:twin.auc.primary.stress}} on held-out stress-cohort patients | pending NUMBERS id twin.auc.primary.stress (M-21) | SIMULATED | pending scripts/build_numbers.py producer |  | DRAFT |
| C-HOSA-010 | Limitation: patient results are simulated; no people were tested; the bench used only the small onboard coil | MISSION.md 3.6, 5.6; data/bench/RUNS.md (no external-coil runs) | CONCEPT | repo state; recheck if external-coil data lands (M-70) |  | DRAFT |
| C-HOSA-011 | An estimated {{community.us.vte_deaths_per_year}} people in the US die of VTE each year | community.us.vte_deaths_per_year | PUBLIC DATA | CDC-VTE-FACTS-2025 |  | DRAFT |
| C-HOSA-012 | A CT scan confirms PE but captures one moment; bedside impedance tomography needs skin electrodes | research/literature/DOI-esc-2019-pe-guideline.md (CTPA in the diagnostic pathway); research/literature/PMID-41684371.md (electrode-array EIT) | PUBLIC DATA | doi:10.1093/eurheartj/ehz405 and PMID 41684371 (both re-verified 2026-12-09) |  | DRAFT |
| C-HOSA-013 | Hillsborough County (Tampa) has {{community.hillsborough.pop.2023}} residents (2023 estimate) | community.hillsborough.pop.2023 | PUBLIC DATA | Census ACS 2023 5-year B01003_001E (research/sources/census-20261208-224659.json) |  | DRAFT |
| C-HOSA-014 | Question: how deep and how reliably can a low-cost contactless coil pad flag a lung region that has lost its heartbeat pulse? | MISSION.md 12.2 (proposed RQ, shortened) | CONCEPT | the lead approves the RQ on #135 |  | DRAFT |
| C-HOSA-015 | Hypothesis: if a region's blood flow drops, its heartbeat signal shrinks while its breathing signal stays about the same, against its own baseline and a reference coil | MISSION.md 3.2 (team hypothesis) | CONCEPT | team Research Plan via MISSION.md 3.2 |  | DRAFT |
| C-HOSA-016 | Population: bed-bound hospital patients; no people were tested | MISSION.md 3.1, 5.6 | CONCEPT | project scope; no human-subject work in the repo |  | DRAFT |
| C-HOSA-017 | Bench: a TI LDC1101 sensor on an ESP32 recorded coil loss (Rp) and inductance (LHR) near a hand and saline bags | data/bench/RUNS.md; PROJECT.md bench log (2026-10-23/24 hand tests, 2026-10-30 bag test) | MEASURED | repo data and PROJECT.md |  | DRAFT |
| C-HOSA-018 | Simulation: VasceraTwin models the team's spiral coil over layered back and lung tissue with published properties | research/ml/twin/coil.py, tissue.py; voxel phantom (PR #214) | MODELED | Gabriel 1996 doi:10.1088/0031-9155/41/11/003 (re-verified 2026-12-09) |  | DRAFT |
| C-HOSA-019 | Virtual patients include lungs that breathe without a pulse, plus look-alikes: motion, drift, low cardiac output | research/ml/twin/physiology.py (PR #216); artifacts (M-14); cohort (M-15) | SIMULATED | pending M-14/M-15 merge |  | DRAFT |
| C-HOSA-020 | Analysis: pre-registered logistic regression versus a threshold rule and machine-learning challengers | research/ml/PREREG.md v0.2 (not frozen) | SIMULATED | true after tag ml-prereg-v1 (M-20) |  | DRAFT |
| C-HOSA-021 | Validation: cross-validation by virtual patient, a held-out stress cohort, bootstrap confidence intervals | research/ml/PREREG.md; research/ml/models/evalkit.py | SIMULATED | true after M-21 runs as pre-registered |  | DRAFT |
| C-HOSA-022 | Sharing: all code and data are public, with no personal information | public GitHub repository; scripts/check.py privacy scan | CONCEPT | repo settings and check.py |  | DRAFT |
| C-HOSA-023 | Errors and biases: simulation is not people; tissue values from the literature; the bench sensor drifts and couples capacitively | MISSION.md 3.6-3.7; bench log drift and bag tests | CONCEPT | PROJECT.md bench log; MISSION.md 3.7 |  | DRAFT |
| C-HOSA-024 | The team thanks [ACKNOWLEDGED PEOPLE] for guidance | placeholder; the lead fills it offline | CONCEPT | none (no names in the repo) |  | DRAFT |
| C-HOSA-025 | AI tools helped write code, figures and draft text; every claim was checked against its source | mission/AI-USE-LOG.md; this file (all rows VERIFIED at freeze) | CONCEPT | true only when every row here is VERIFIED |  | DRAFT |
