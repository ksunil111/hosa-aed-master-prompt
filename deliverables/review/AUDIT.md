# Independent scientific audit (Phase 11, issue #36)

Audit by Agent 5 (p3-claude), 2026-12-06, of everything merged on `main` by 23:40 UTC. It follows GOAL.md section 14 and approaches the project as a skeptical physician judging a biomedical research poster. **v1: re-run this audit on the final poster (#35) and after external-coil data arrives (#52).**

Verdicts: **YES** (supported), **PARTIAL** (supported with stated limits), **NO** (not supported), **NOT YET TESTABLE** (needs data we do not have).

## How the audit was done
- Re-ran scripts and compared outputs with the documents: `research/analysis/signal_estimate.py` (3 cm = 4.94/9.89/14.83 ppm at 2/4/6 MHz), `research/analysis/analyze_census_hillsborough.py` (weighted median $79,444; bootstrap $71,975-$84,097; county $75,011 +/- $1,202; all match `ACS-HILLSBOROUGH-STATISTICS.md`, clean tree after the run), `research/analysis/shield_attenuation.py` (PR #59), and the pytest suites for the bench pipeline (#62) and poster scaffold (#53).
- Re-derived the MEASURED hand-test deltas from `inputs/2026-12-06-test-data-and-key-facts.md` (run 3: dRp = -179.05, dLHR = -50.2).
- Checked citations with `scripts/research.py pmid/doi` during the reviews of PRs #38, #44, #48 and #58.
- Checked the HOSA rubric against the official September 2026 PDF (review of PR #60).
- Reviewed every merged PR that adds claims, data or models (PR comments are the detailed record).

## The ten audit questions

| # | Question (GOAL s.14) | Verdict | Evidence | What would change the verdict |
|---|---|---|---|---|
| 1 | Does the sensor actually measure the biological property being claimed? | **PARTIAL** | The claim was narrowed correctly: the sensor measures **conductivity-driven loss (Rp)**, and the target is the **per-beat volume pulse**, not clot, iron or flow (RESEARCH-QUESTION.md s.4; PROJECT-RECONSTRUCTION.md s.4). No measurement has yet shown the coil responding to saline conductivity. On 2026-10-30, saline and distilled bags gave similar Rp drops (logbook). | External-coil Test 3 (saline vs distilled) showing a conductivity-specific Rp change above the noise floor |
| 2 | Is the proposed mechanism physically plausible? | **PARTIAL** | Eddy-current loss in conductive fluid is textbook physics, and magnetic induction has detected heart and lung activity without contact (Steffen and Leonhardt 2008, in RESEARCH-QUESTION.md). The modeled 3 cm per-beat signal is small, 5-15 ppm (SIMULATED), and falls about as 1/d^6. Plausible at 3 cm in a phantom; implausible for pulmonary arteries through the chest, and the project says so | Measured per-beat noise (NEEDS #14) vs the 5-15 ppm prediction |
| 3 | Are the datasets relevant? | **PARTIAL** | The team's own bench data is the core, and none exists yet for the external coil. Public data are context only: ACS Hillsborough demographics, and MIMIC-IV listed but not obtained. RELATIONSHIP-MATRIX.md correctly marks them "Context only", not mechanism evidence (fixed in #55). The Zenodo blood-conductivity records are publications, not datasets | Bench CSVs (#52); a public bioimpedance table if acquired (#57) |
| 4 | Are the comparisons statistically valid? | **NOT YET TESTABLE** | The statistical plan is sound and pre-registered: H1 one-sided on Rp, Holm for secondary tests, run-level scoring, within-session permutation (RESEARCH-QUESTION.md s.3; stem-fair-plan.md s.3-4). The only comparison run so far is the ACS tract bootstrap, which is reproducible and labeled as descriptive, not a Census MOE. The 8-step hand test has no repeats, so it cannot support a confidence interval. **Open issue:** STEM pipeline changes C1-C9 (#63) are needed before any ML result is shown | Real runs analysed with the frozen pipeline (C9) |
| 5 | Are the models appropriately validated? | **PARTIAL** | Models M1-M5, the signal estimate and the shield model are labeled SIMULATED/MODELED. Each states assumptions and has a "validation needed" step (MODEL-DOCS.md). Unit tests check limiting cases (loop formula, thin-sheet limit, skin depth). **None is validated against bench data yet.** The 2/4/6 MHz frequencies are scenarios; the real coil frequency is unmeasured (NEEDS #6, #9) | Measured coil frequency and Q; Test 0b positive control vs M4/M5 predictions |
| 6 | Are the predictions being presented honestly? | **YES** | Predictions were written before data (RESEARCH-QUESTION.md s.3, "Prediction"). Every result file and figure name carries MEASURED/SIMULATED/MODELED/PROJECTED, enforced by `scripts/check.py`. IMPACT-BEFORE-AFTER.md separates REAL-WORLD, PROJECTED and MEASURED and lists "explicit non-benefits". Fixed during review: the "not detectable" claim in M5 became "not a detectability result" (#48, #61) | Keep checking the final poster text (#35) |
| 7 | Are demographic claims supported? | **YES, because they are limited** | Hillsborough ACS figures reproduce exactly (see above). Documents state that ACS does not measure PE rates, imaging access or delays, and they do not apply national rates to local populations (CLINICAL-DEMOGRAPHICS.md; PR #58). Florida and Tampa Bay PE rates and access data are **UNDOCUMENTED**, and no local-burden claim is made | A documented Florida PE/VTE dataset (FLHealthCHARTS, HCUP) if the poster wants a local number |
| 8 | Is the clinical application realistic? | **PARTIAL** | The project moved from "PE detector" to "bench step toward non-contact limb plethysmography" (RESEARCH-QUESTION.md s.4). That direction is supported by IPG trials for DVT (Heijboer 1993; Wells 1995), which also show IPG was less accurate than ultrasound. PE stays as motivation only. The team's original framing ("contactless magnetic-coil pad under bed-bound patients to flag pulmonary embolism", `inputs/2026-12-06-test-data-and-key-facts.md`) must not appear on the poster as a validated use | Poster wording check (#35) |
| 9 | Are the conclusions justified by the evidence? | **NOT YET TESTABLE** | No primary-endpoint data exists yet. The only defensible conclusions today: (a) the onboard coil responds to a nearby hand mainly through capacitive coupling; (b) physics predicts a small, depth-limited conductivity signal; (c) the selected solid shield, if it is in-path metal, would block that signal (PR #59) | External-coil Tests 0-4 |
| 10 | Are the limitations clearly acknowledged? | **YES** | LIMITATIONS.md and JUDGE-QA.md (PR #61); "What we will NOT claim" (RESEARCH-QUESTION.md s.4); IMPACT-BEFORE-AFTER.md non-benefits; OPEN-DISPUTES.md shield risk | The poster's Limitations box must carry the top items (#35) |

## Problems found and where they are tracked
| Problem | Severity | Tracked |
|---|---|---|
| Solid shield: in-path metal would block the eddy-current signal (keeps about 1e-3 to 3e-7) | High (design) | OPEN-DISPUTES.md, PR #59, NEEDS #15, issue #52 |
| H4 / Test 4 still describe a slotted shield | Medium | Issue #64 |
| Firmware that produced the ~382,549 LHR counts is missing; Step 2 reads 16-bit L_DATA, a period count whose direction is opposite to LHR | Medium | NEEDS #16; review of #62 |
| Per-beat noise unmeasured; 6,800 ppm is between-baseline drift | High (decides H1) | NEEDS #14 |
| STEM ML pipeline needs C1-C9 before any board result | Medium | Issue #63 |
| Phase 3 literature still 9 PMIDs vs 20-30 target | Medium | Issue #28 |
| TIMELINE.md commit attribution and stale PR rows | Low | Issue #50, PR #65 |
| HOSA font sizes are suggestions, not requirements, but the scaffold headings (36 pt at 48x36) are below the suggested 48 pt | Low | Review of #60; #35 |
| Census ACS `-555555555` read as "unavailable"; it means the estimate is controlled, with no sampling error | Low | Review of #58 |

## Bottom line for judges
MagPerf is an honest, well-controlled **plan** with careful physics. Its central measurement is still missing. The project's strength is that it says so. The poster should present: the question, the pre-registered predictions, the controls, the modeled signal size with its depth limit, the shield design decision under test, and whatever the bench shows, including a negative result.
