# HOSA poster selection: scored table and cut list (#131 OUTPUT 1)

**What this is.** The evidence behind the FINAL HOSA Research Poster (`Vascera-poster-FINAL.pptx`,
one 48 x 36 in slide). It scores every candidate fact, figure and sentence from the full research
package, then records what earned a place on the poster and why everything else was cut. The lead's
rule: **score = rubric points x relevance (0-3) x clarity to a judge (0-3)**.

**Measured against the built file, not a plan.** Section text and word counts below were read from
`deliverables/poster/Vascera-poster-FINAL.pptx` with python-pptx (same counting method as
`tests/test_poster_numbers.py`: whitespace-separated tokens). Dimensions, one-slide layout, font
sizes, and image count are locked by `deliverables/poster/test_build_poster.py` and
`tests/test_poster_numbers.py`.

**Rubric points (Round One, 95 total):** research question 10 | abstract 10 | method 10 |
results 10 | conclusions 10 | images 10 | artistic design 10 | appearance/organization 10 |
title 5 | references 5 | acknowledgement 5.

**How to read the score.** It ranks choices *inside one rubric row*. It is not a predicted judge
score. A high-scoring item can still be cut when it duplicates a slot already filled (for example,
a second hook statistic); those rows say "duplicate slot".

---

## 1. What the FINAL poster actually uses

| Poster slot | Content on the poster | Words | Label | Source file |
|---|---|---|---|---|
| Title | "Can inductive sensing resolve a beat-linked pulse in a saline phantom?" | 11 | - | - |
| Tagline | "A quiet pulse is hard to measure. This bench study asks whether we can." | 14 | - | - |
| Abstract | Purpose, design, what is missing, conclusion | 50 | - | - |
| Hook callout | "UP TO 900,000 U.S. VTE CASES/YEAR [1]" | 7 | PUBLIC DATA | CDC VTE facts |
| Background | VTE definition; 900,000 cases; 60,000-100,000 deaths; CT in PE assessment; exact diagnosis boundary; Hillsborough 1,489,634; no local PE rate | 98 | PUBLIC DATA + CDC | `deliverables/analysis/CLINICAL-DEMOGRAPHICS.md` |
| Research question | LDC1101 + external coil, per-beat volume change, pulsing vs non-pulsing at 3/5/7 cm; endpoint Rp beat-frequency amplitude | 56 | PLANNING | `deliverables/RESEARCH-QUESTION.md` |
| Methods | 0.45% saline phantom; 3/5/7 cm; pulsing vs non-pulsing; controls; one-sided Welch, Hedges g, 95% CI, Holm; risks; power 26/12/6 | 147 | PLANNING | `deliverables/RESEARCH-QUESTION.md`; `poster_numbers.py` |
| Results R1 | Hand test: 382,554.1 +/- 8.75 counts; -46.6 (-5.3 SD) at 2 cm; -81.7 (-9.3 SD) at 1 cm; +/-26.6 prediction band | 73 | MEASURED | PROJECT.md s.6 |
| Results R2 | 4.94-14.83 ppm at 3 cm; 0.57-1.72 ppm at 5 cm | 39 | MODELED | `signal_estimate.py` |
| Results R2 caveat | 6,821 ppm Rp drift between baselines, "NOT per-beat noise" | 26 | MEASURED | PROJECT.md s.6 |
| Results R3 | Metal keeps 3.3e-7 to 8.8e-4; resistive film 0.98-1.00 | 43 | MODELED | `shield_attenuation.py` |
| Results sources | Two source lines | 22 | - | PROJECT.md s.6; `poster_numbers.py`; `shield_attenuation.py` |
| Conclusions | Feasibility not established; Oct 30 bag test; 2.3x LHR gap unexplained; IPG history [4,5]; exact diagnosis boundary | 108 | MEASURED summary + REAL-WORLD | PROJECT.md s.6; `BIBLIOGRAPHY.md` #6-7 |
| Next steps | Coil Q/frequency, shield, geometry, external-coil noise floor, controls, honest negatives | 40 | PLANNING | `RESEARCH-QUESTION.md` |
| References | 5 verified sources | 48 | - | `BIBLIOGRAPHY.md` #6-7; CDC; Census |
| Images | 3 data figures + 1 labeled schematic | 4 images | MEASURED / MODELED / CONCEPTUAL | `deliverables/poster/figures/` |
| Decoration | ECG title line, 5 section icons, lung/vessel line art, navy bands, accent rules | - | - | `FIGURE-ASSETS.md` |
| Acknowledgement | `[TEAM NAMES]` + external-contribution placeholder | 15 | - | `NEEDS-FROM-TEAM.md` |

### Section word budget (counted from the FINAL PPTX)

| Section | Used | HOSA limit | Status |
|---|---|---|---|
| Title | 11 | 100 max (team target: under 12) | PASS |
| Abstract | 50 | 250 | PASS |
| Methods | 147 | 200 | PASS |
| Results body | 181 | 200 | PASS (203 with the two source lines; source lines are citations, not results prose) |
| Conclusions | 108 | 200 | PASS |
| References | 48 | 100 | PASS |

---

## 2. Scored candidates (what was kept)

| # | Candidate | Label | Rubric row (pts) | R | C | Score | On poster | Why it earned the slot |
|---|---|---|---|---|---|---|---|---|
| 1 | Title as a plain question a judge can repeat | - | Title (5) | 3 | 3 | 45 | Yes | Says the whole study in 11 words; no jargon |
| 2 | Emotional tagline under the title | - | Title (5) | 3 | 2 | 30 | Yes | Gives a walking judge the human stake before any method |
| 3 | Abstract (purpose, design, gap, conclusion) | - | Abstract (10) | 3 | 2 | 60 | Yes | One honest summary; states the missing external-coil data |
| 4 | "Up to 900,000 U.S. VTE cases/year" hook | PUBLIC DATA | Conclusions/community (10) | 3 | 3 | 90 | Yes, giant callout | Largest, best-cited burden number; sets urgency in one glance |
| 5 | 60,000-100,000 VTE deaths/year | PUBLIC DATA | Conclusions/community (10) | 3 | 3 | 90 | Yes | Adds mortality, not just cases |
| 6 | Exact diagnosis-boundary sentence | - | Conclusions (10) | 3 | 3 | 90 | Yes, twice | Required wording; protects against overclaiming |
| 7 | Hillsborough 2023 ACS population 1,489,634 | PUBLIC DATA | Conclusions/community (10) | 3 | 2 | 60 | Yes | Shows the team looked at its own county |
| 8 | "No local PE rate, imaging access or delay is quantified" | PUBLIC DATA | Conclusions (10) | 2 | 2 | 40 | Yes | Turns a missing dataset into visible rigor, not silence |
| 9 | Research question + Rp endpoint | PLANNING | Research question (10) | 3 | 3 | 90 | Yes | Complete, testable, and exactly what Methods/Results answer |
| 10 | 0.45% saline phantom rationale | PLANNING | Method (10) | 3 | 3 | 90 | Yes | The one phantom detail a judge needs to see "blood-like" |
| 11 | 3/5/7 cm, pulsing vs non-pulsing downstream of a clamp | PLANNING | Method (10) | 3 | 3 | 90 | Yes | The experimental contrast in one sentence |
| 12 | Controls: distilled water, air-driven motion, moving target | PLANNING | Method (10) | 2 | 3 | 60 | Yes | Shows the team knows confounders exist |
| 13 | One-sided Welch, Hedges g, 95% CI, Holm | PLANNING | Method (10) | 3 | 3 | 90 | Yes | Preregistered analysis; judge can see it was chosen before data |
| 14 | Risks: drift, servo coupling, unverified conductivity | PLANNING | Method (10) | 3 | 3 | 90 | Yes | Visible limitation handling earns method credibility |
| 15 | Power: 26 / 12 / 6 runs per group (g = 0.8 / 1.2 / 2.0) | PLANNING | Method (10) | 2 | 2 | 40 | Yes | Proves the run count is planned, not guessed |
| 16 | Hand test: 382,554.1 +/- 8.75; -46.6 and -81.7 shifts; +/-26.6 band | MEASURED | Results (10) | 2 | 3 | 60 | Yes, figure + text | Only real Vascera measurement; shows a real response |
| 17 | "Field mapping unresolved; not a detection limit" caveat | - | Results (10) | 3 | 3 | 90 | Yes | Prevents the hand test from reading as proof |
| 18 | Modeled per-beat Rp: 4.94-14.83 ppm at 3 cm; 0.57-1.72 at 5 cm | MODELED | Results (10) | 3 | 2 | 60 | Yes, figure + text | Answers "how big is the signal" without pretending to measure it |
| 19 | Modeled shield: metal 3.3e-7-8.8e-4 vs film 0.98-1.00 | MODELED | Results (10) | 2 | 3 | 60 | Yes, figure + text | Explains a design decision in one visual; relevant to hardware |
| 20 | 6,821 ppm drift caveat ("drift, NOT per-beat noise") | MEASURED | Results (10) | 3 | 3 | 90 | Yes | Keeps the tiny modeled signal honest; top scientific-honesty point |
| 21 | Feasibility-not-established conclusion | - | Conclusions (10) | 3 | 3 | 90 | Yes | Directly answers the research question with the evidence available |
| 22 | Oct 30 bag test: 3-4% Rp in both liquids; 2.3x LHR gap unexplained | MEASURED (summary) | Conclusions (10) | 3 | 2 | 60 | Yes | The key negative result; without it the poster would cherry-pick |
| 23 | IPG was studied for DVT [4,5] | REAL-WORLD | Conclusions (10) | 2 | 2 | 40 | Yes | Places the idea in prior literature without claiming validation |
| 24 | Next steps (coil Q/frequency, shield, noise floor, controls) | PLANNING | Conclusions (10) | 2 | 2 | 40 | Yes | Shows a concrete plan after the poster |
| 25 | 5 verified references (CDC x2, Census, PMID 8413431, PMID 8772213) | - | References (5) | 3 | 3 | 45 | Yes | Every claim on the poster has a checkable source; stays under 100 words |
| 26 | Hand-test figure with MEASURED title | MEASURED | Images (10) | 2 | 3 | 60 | Yes | Makes the one real dataset visible at 3 ft |
| 27 | Signal-vs-depth figure with MODELED title | MODELED | Images (10) | 3 | 2 | 60 | Yes | Shows the depth problem the question is about |
| 28 | Shield-range figure with MODELED title | MODELED | Images (10) | 2 | 3 | 60 | Yes | A log-scale comparison a table cannot explain as fast |
| 29 | Labeled pad/coil schematic (conceptual, not to scale) | CONCEPTUAL | Images (10) | 3 | 3 | 90 | Yes, center anchor | Judges see what was built without a photo or a person |
| 30 | 3-column layout, left-to-right reading order | - | Appearance (10) | 3 | 3 | 90 | Yes | Matches HOSA's suggested reading path |
| 31 | Navy + coral + white palette; 72/48/24/18-20 pt type | - | Appearance (10) | 3 | 3 | 90 | Yes | Three-foot readability and one accent color for urgency |
| 32 | ECG title line, 5 section icons, lung/vessel line art | - | Artistic design (10) | 2 | 3 | 60 | Yes, decoration zones only | Earns design points without touching charts or text |
| 33 | Private identifier placeholders + acknowledgement placeholder | - | Acknowledgement (5) | 3 | 2 | 30 | Yes | Public repo cannot carry names/school; fields are explicit for the team |

---

## 3. Cut list (one line per cut item)

| # | Cut item | Label | Rubric row (pts) | R | C | Score | Why it was cut |
|---|---|---|---|---|---|---|---|
| 34 | "Sudden death is the first symptom in about 25% of PE cases" | PUBLIC DATA | Conclusions/community (10) | 3 | 3 | 90 | Duplicate slot: one hook per poster. The 900,000 + 60,000-100,000 pair states burden and death without implying the device prevents sudden death. |
| 35 | Hillsborough median household income $75,011 (MOE +/- $1,202) | PUBLIC DATA | Conclusions/community (10) | 1 | 2 | 20 | Population alone carries the "our county" point; income needs an access argument the sources do not support locally. |
| 36 | Tampa General regional ED/transport network | PUBLIC DATA | Conclusions/community (10) | 2 | 1 | 20 | No local CTPA capacity, wait-time or coverage number exists in the package; naming a hospital adds no scored evidence. |
| 37 | CDC WONDER county/state PE mortality query | PUBLIC DATA | Conclusions/community (10) | 3 | 1 | 30 | Query was never run; an empty method note would cost space and invite a question with no answer. |
| 38 | 2026 Nature Reviews global DVT/PE synthesis (PMID 42802155) | REAL-WORLD | Conclusions/community (10) | 2 | 1 | 20 | No value extracted yet (claim grade B); cannot be a number on the poster. |
| 39 | China nationwide PE epidemiology (PMID 39759425) | REAL-WORLD | Conclusions/community (10) | 1 | 1 | 10 | Not a U.S. or Tampa Bay estimate; irrelevant to the local-health criterion. |
| 40 | Full diagnostic pathway (Wells score, D-dimer, ultrasound, CTPA) | REAL-WORLD | Conclusions (10) | 3 | 2 | 60 | The poster's only job is the boundary ("check further, such as CT"); the pathway lives in `CLINICAL-DEMOGRAPHICS.md` and would crowd 200 words. |
| 41 | EIT/bioimpedance PE studies (PMID 34986471, 39780173, 41684371, 38322858) | REAL-WORLD | Conclusions (10) | 2 | 2 | 40 | Adjacent technology, not Vascera evidence; four citations would imply a validation the project does not have. |
| 42 | IPG accuracy numbers (PPV 83% vs 94%; sensitivity 77% vs 90%; specificity 93% vs 98%) | REAL-WORLD | Conclusions (10) | 2 | 2 | 40 | A comparison table judges would read as "Vascera vs ultrasound"; we have no Vascera accuracy to compare. |
| 43 | Capacitive-coupling confound (Mahdavi 2013; MI prior art) | REAL-WORLD | Conclusions (10) | 2 | 2 | 40 | The hand test already says its field mapping is unresolved; adding the mechanism citation spends words on a secondary point. |
| 44 | Magnetic-induction heart/lung prior art (Steffen 2008; Teichmann 2015) | REAL-WORLD | Conclusions (10) | 2 | 2 | 40 | Shows the field exists but does not answer the community/result questions; cut for reference-cap space. |
| 45 | Hematocrit-conductivity model M1 (-2.2% per hematocrit point) | SIMULATED | Results (10) | 1 | 1 | 10 | Assumption-driven, no bearing on the pulsing-vs-blocked question; would add a number judges cannot connect to the bench. |
| 46 | Occlusion model M4 (downstream 0.6-3.7% of open; upstream 2.0-3.9x) | SIMULATED | Results (10) | 3 | 2 | 60 | Would put a simulated "blocked vs open" result next to a question we could not test; risks reading as measured. |
| 47 | Beats-to-detect model M5 | SIMULATED | Results (10) | 2 | 1 | 20 | Depends on an external-coil noise floor that does not exist; any number would be false precision. |
| 48 | Oct 25/28 hand-range tests (outdoor heat drift; indoor repeat) | MEASURED | Results (10) | 1 | 2 | 20 | Same finding as Oct 24 with weaker conditions; duplicates the one MEASURED block. |
| 49 | Nov 11 comb-shield brine rerun | MEASURED | Results (10) | 1 | 1 | 10 | Superseded by the 2026-12-06 solid-shield decision and has no numbers or raw data. |
| 50 | Hardware detail: C4 330 pF, LDC1101 registers, 100 Hz logging | - | Method (10) | 1 | 2 | 20 | Too granular for 200 words; installed values are unconfirmed, so it would state an unverified fact. |
| 51 | AD8302 phase readout (dropped) | - | Method (10) | 1 | 1 | 10 | Dead end; judges do not score abandoned paths. |
| 52 | Cost: ~$230 prototype parts; ~$65-115/pad projected for a 100-pad run | PROJECTED | Conclusions/community (10) | 3 | 2 | 60 | Strong pitch point, but no rubric line and no verified bill of materials; kept for the Round Two talk. |
| 53 | Saline 0.35% (muscle) and 0.1% (lung) | PLANNING | Method (10) | 1 | 1 | 10 | Only the blood-equivalent 0.45% is needed to explain the phantom. |
| 54 | 2 balloons, Y bypass, MG996R servo details | PLANNING | Method (10) | 1 | 2 | 20 | "Clamped segment" and "pulsing" convey the design; component names add no scored understanding. |
| 55 | Shield on/off matrix at specific distances | PLANNING | Method (10) | 2 | 1 | 20 | Still unconfirmed by the team (NEEDS #18); the poster says the matrix needs confirmation instead. |
| 56 | Allan-deviation / drift-removal pipeline | PLANNING | Results (10) | 2 | 1 | 20 | Built for external-coil CSVs that do not exist; no result to show. |
| 57 | ML classifiers (logistic, random forest, SVM, cross-validation) | SIMULATED | Results (10) | 2 | 2 | 40 | STEM-track work with no bench labels yet; a HOSA judge would see an unearned result. |
| 58 | Digital twin / synthetic cohort / detectability atlas | SIMULATED | Results (10) | 2 | 1 | 20 | Large simulated apparatus that would displace the one real measurement. |
| 59 | PROJECTED impact scenarios (access, time-to-diagnosis) | PROJECTED | Conclusions (10) | 2 | 2 | 40 | Hypothetical benefits; the poster keeps one research-direction sentence and no projected outcome. |
| 60 | Cost ladder and timeline graphics | PROJECTED | Artistic design (10) | 1 | 1 | 10 | Neither answers the research question; they are package/pitch material. |
| 61 | Dataset inventory (16 fields) and relationship matrix | - | References (5) | 1 | 1 | 5 | Package documentation, not poster evidence; only the three data sources used are cited. |
| 62 | MIMIC-IV and in-vivo bioimpedance datasets | PUBLIC DATA | Results (10) | 1 | 1 | 10 | Screened but not analyzed for this question; citing them would suggest data we did not use. |
| 63 | Full 40-entry bibliography | - | References (5) | 2 | 1 | 10 | The 100-word cap allows 5; the rest stay in `BIBLIOGRAPHY.md` for judge questions. |
| 64 | Photos of the team or hardware | - | Images (10) | 0 | 0 | 0 | Public repo cannot carry people's faces; the labeled schematic does the same job safely. |
| 65 | Heavy background pattern, 3D chart effects, extra fonts | - | Appearance (10) | 0 | 0 | 0 | Would reduce three-foot readability, which is explicitly scored. |

---

## 4. Honesty audit of the selection

- Every **Results** number carries its label in the heading, the text and the figure title:
  R1 MEASURED, R2/R3 MODELED, drift MEASURED. No SIMULATED number is presented as a result.
- The two SIMULATED items that could masquerade as an answer (M4 occlusion, M5 beats-to-detect)
  are cut, not relabeled.
- The Methods block says **PLANNED, NOT COMPLETED**; the Results block says the external-coil
  noise floor is unmeasured; the Abstract and Conclusion both say feasibility is not established.
- The hand test is described as a proximity sanity check, one reading per condition, with the
  firmware field mapping unresolved. It is never called detection.
- The exact required sentence appears wherever the poster says what the device does:
  "Vascera cannot diagnose pulmonary embolism. It is designed as an early-warning indicator that
  alerts caregivers to check further, such as ordering a CT scan."

## 5. Team-only gaps this selection cannot fix

1. **External-coil bench data** (issue #52) - would replace the modeled Results R2 and add the
   real pulsing-vs-blocked test. Nothing on the poster claims it exists.
2. **Private HOSA identifiers and acknowledgements** (`NEEDS-FROM-TEAM.md`) - placeholders are
   deliberate; the team lead fills them outside the public repo.
3. **Exact installed shield and C4 values** - the poster states they are undocumented rather than
   guessing.
