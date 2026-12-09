# HOSA poster v2 text (M-52, draft part 1)

Owner: SCRIBE (p3-claude under the 2026-12-09 roster). Issue #173. Spec: MISSION.md 12.2, 12.3; style: MISSION.md 20 and the HOSA guideline (brief statements, active voice, third person).

How this file works (`python scripts/poster_text.py` checks it; BUILD reads it with `load_sections()`):
- `## <shape name>` starts a section. Each line below it is one statement, with its claim id at the end (`<!-- C-HOSA-012 -->`). The row for that id is in `mission/CLAIMS.md`.
- Numbers are never typed. `{{id}}` puts in the display string from `mission/NUMBERS.json`. `{{pending:id}}` marks a number that does not exist yet, so the poster cannot freeze until it does. Integers 1-10 may be typed (the G10 whitelist).
- Lines that start with `>` are notes. They never reach the poster.
- Status: all claims are DRAFT until INTEGRITY verifies them. Results, conclusions and impact wait for M-21..M-24 and M-41.

## title
Can a Mattress Pad Hear a Lung Lose Its Pulse? <!-- C-HOSA-001 -->
> The STORY proposal (#135). It fits one 112 pt line (46 characters). The lead approves the title.

## subtitle
A bench and simulation study of contactless pulmonary embolism early warning for bed-bound patients in Tampa Bay <!-- C-HOSA-002 -->

## sec:abstract
Up to {{community.us.vte_affected_per_year_max}} people in the United States are affected by venous thromboembolism (VTE) each year [1]. <!-- C-HOSA-003 -->
For about {{community.us.pe_sudden_death_first_symptom_pct}}% of people with a pulmonary embolism (PE), sudden death is the first symptom [1]. <!-- C-HOSA-004 -->
Risk is particularly high during or just after a hospital stay [1]. <!-- C-HOSA-005 -->
Objective: test how deep and how reliably a contactless coil pad could flag a lung region that breathes but has lost its pulse. <!-- C-HOSA-006 -->
Methods: bench tests of a TI LDC1101 coil sensor; a physics digital twin of virtual bed-bound patients; a pre-registered logistic regression. <!-- C-HOSA-007 -->
Results: a hand 2 cm from the onboard coil shifted its inductance (LHR) reading by {{bench.onboard.lhr.z_2cm}} baseline standard deviations (one reading). <!-- C-HOSA-008 -->
In simulation, the primary model reached an AUC of {{pending:twin.auc.primary.stress}} on held-out stress-cohort patients. <!-- C-HOSA-009 -->
> One conclusion sentence (about 15 words) goes here when the results exist (M-21..M-24). Layout A holds 161 abstract words.
Limitation: patient results are simulated; no people were tested; the bench used only the small onboard coil. <!-- C-HOSA-010 -->

## sec:problem
An estimated {{community.us.vte_deaths_per_year}} people in the United States die of venous thromboembolism (VTE) each year [1]. <!-- C-HOSA-011 -->
For about {{community.us.pe_sudden_death_first_symptom_pct}}% of people with a pulmonary embolism (PE), sudden death is the first symptom [1]. <!-- C-HOSA-004 -->
Risk is particularly high during or just after a hospital stay [1]. <!-- C-HOSA-005 -->
A CT scan confirms PE but captures one moment; bedside impedance tomography needs skin electrodes [2,3]. <!-- C-HOSA-012 -->
Hillsborough County (Tampa) has {{community.hillsborough.pop.2023}} residents (2023 estimate) [4]. <!-- C-HOSA-013 -->
> Stat tiles (stat:problem): community.us.vte_affected_per_year_max and community.us.vte_deaths_per_year. A half-width tile fits about 4 characters at 160 pt, so NUMBERS needs a short display ("900K") or the tile goes full width (design/LAYOUT-DIRECTIONS.md).

## sec:question
Question: how deep, and how reliably, can a low-cost contactless coil pad flag a lung region that has lost its heartbeat pulse? <!-- C-HOSA-014 -->
Hypothesis: if a region's blood flow drops, its heartbeat signal shrinks while its breathing signal stays about the same, against its own baseline and a reference coil. <!-- C-HOSA-015 -->

## sec:methods
Population: bed-bound hospital patients; no people were tested. <!-- C-HOSA-016 -->
Bench: a TI LDC1101 sensor on an ESP32 recorded coil loss (Rp) and inductance (LHR) near a hand and saline bags. <!-- C-HOSA-017 -->
Simulation: VasceraTwin models the team's spiral coil over layered back and lung tissue with published properties [5]. <!-- C-HOSA-018 -->
Virtual patients include lungs that breathe without a pulse, plus look-alikes: motion, drift, low cardiac output. <!-- C-HOSA-019 -->
Analysis: pre-registered logistic regression versus a threshold rule and machine-learning challengers. <!-- C-HOSA-020 -->
Validation: cross-validation by virtual patient, a held-out stress cohort, bootstrap confidence intervals. <!-- C-HOSA-021 -->
Sharing: all code and data are public, with no personal information. <!-- C-HOSA-022 -->
Errors and biases: simulation is not people; tissue values are from the literature; the bench sensor drifts and couples capacitively. <!-- C-HOSA-023 -->

## sec:results
> Waits for M-21..M-24: one statement per figure (F04, F07, F12), each with its NUMBERS id and confidence interval.

## sec:conclusions
> Waits for the results: 3 numbered takeaways, 1 limitation line, 1 "next" line.

## sec:impact
> Waits for M-41 (PROJECTED scenario) and M-40 (local data).

## sec:refs
[1] Centers for Disease Control and Prevention. Data and statistics on venous thromboembolism. 2025. cdc.gov/blood-clots/data-research/facts-stats
[2] Konstantinides S, et al. 2019 ESC guidelines for acute pulmonary embolism. Eur Heart J. 2019. doi:10.1093/eurheartj/ehz405
[3] Deng M, et al. Bedside detection and monitoring of pulmonary embolism using EIT. Front Physiol. 2025. PMID 41684371
[4] U.S. Census Bureau. American Community Survey 2023 5-year estimates, table B01003.
[5] Gabriel S, Lau R, Gabriel C. Phys Med Biol. 1996;41(11). doi:10.1088/0031-9155/41/11/003
> Numbered short style (MISSION.md 12.3). HOSA prefers APA, and the lead has not chosen yet (#135). Each entry was checked with scripts/research.py (doi/pmid) or against the saved source.

## sec:acks
The team thanks [ACKNOWLEDGED PEOPLE] for guidance. <!-- C-HOSA-024 -->
AI tools helped write code, figures and draft text; every claim was checked against its source. <!-- C-HOSA-025 -->
> [ACKNOWLEDGED PEOPLE] is filled in offline by the lead (no names in the repo). QA's placeholder gate (G13) must whitelist it.
