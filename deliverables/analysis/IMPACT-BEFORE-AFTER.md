# Impact before and after

This document separates what is known about the current diagnostic setting, what MagPerf could hypothetically change, and what has actually been measured.

## REAL-WORLD BASELINE

### Current pathway

1. A person seeks care because of symptoms or clinical concern.
2. A clinician assesses probability and alternatives.
3. D-dimer or imaging is ordered when clinically appropriate.
4. DVT is commonly evaluated with duplex ultrasonography.
5. Suspected PE is commonly evaluated with CTPA, or alternative imaging in selected situations.
6. Confirmed PE is treated with anticoagulation or, in severe cases, thrombolytic or procedural therapy.

Current PE diagnostic practice is described by the CDC and requires special tests performed by a clinician. [CDC, 2024](https://www.cdc.gov/blood-clots/testing-diagnosis/index.html)

Verified Hillsborough population context and the limits of local PE/access evidence are documented in `TAMPA-BAY-ACCESS-EVIDENCE.md`.

### VTE seriousness

PE can occur without DVT symptoms and can be fatal. VTE is associated with preventable and treatable illness but can also cause disability, recurrent disease, chronic thromboembolic complications, and death. [CDC, 2025](https://www.cdc.gov/blood-clots/about/index.html)

## PROJECTED (hypothetical)

The following are possible effects of a validated device, not forecasts or evidence of current effectiveness.

### A hypothetical MagPerf workflow

- The device could be used beside a clinical or approved research workflow.
- A stable signal could prompt faster clinician review.
- A repeated signal could support monitoring of a known flow or perfusion condition.
- Results could direct attention toward an existing diagnostic test rather than replace it.

### Possible benefit claims, and required evidence

| Potential statement | Required evidence |
|---|---|
| May flag a change in vascular/perfusion signal | External-coil bench measurements with known open/blocked conditions |
| May reduce time to clinician escalation | Workflow study comparing MagPerf-assisted and usual decision times |
| May improve access in underserved settings | Evidence of portability, cost, clinical validity, usability, and local need |
| May support PE research | Repeatable, reproducible signal and an ethically approved study |

No statement in the table is established by the current repository.

### Explicit non-benefits

- MagPerf should not be presented as a PE diagnosis.
- MagPerf should not be presented as a replacement for CTPA, ultrasound, D-dimer, clinical judgment, or emergency care.
- A saline-phantom result should not be converted into a patient-level sensitivity or mortality claim.
- A human-imperceptible or bench-only signal should not be called life-saving.

## MEASURED (MagPerf bench)

**No external-coil MagPerf measurements are available in the repository.**

Current measured evidence is limited to the historical onboard-coil hand-proximity sanity test:

- It used the onboard coil and is not comparable to the external-coil configuration.
- It showed a signal response to hand proximity, but the response is most likely capacitive coupling rather than an inductive blood-flow signal.
- It did not test blood, tissue, clot, flow, or PE, and the measured signal must exceed the sensor noise floor with distilled-water and motion-only controls before it can support blood or clot sensing.
- It cannot establish sensitivity, specificity, positive predictive value, or clinical timing. Positive predictive value depends on disease prevalence in a real population, so bench open/clot ratios cannot estimate it.

The external-coil test plan should report open/blocked flow, shield on/off, 3/5/7 cm, beat-synced averaging, drift, uncertainty, and replicate count as measured values. PROJECT.md describes the phantom plan; team bench CSVs are still needed.

## Before/after comparison table

| Domain | Before: documented baseline | After: future target | Status |
|---|---|---|---|
| PE diagnosis | CTPA, D-dimer, ultrasound, clinical assessment | Adjunctive signal under future evidence | REAL-WORLD BASELINE; no MagPerf result |
| Time to diagnosis | No local Tampa Bay/Florida measurement | Could reduce escalation delay if validated | UNDOCUMENTED locally |
| Access | No local access dataset in repository | Hypothetical portable adjunct | PROJECTED |
| Sensitivity/specificity | Not applicable to MagPerf | Must be measured | UNDOCUMENTED; no claims |
| Patient outcomes | Standard care outcomes require local evidence | Unknown | UNDOCUMENTED |
| Bench obstruction signal | No external-coil data | Reproducible open/blocked phantom result | MEASURED result required |

## Required follow-up data

1. Florida and Hillsborough County PE/VTE rates or hospital counts with denominator and year.
2. Florida CT/CTPA capacity and transport or referral context.
3. Patient and clinician burden: imaging delays, rural access, insurance, and follow-up.
4. External-coil MagPerf replicate data.
5. Blind, predefined, external test sets for any later classification claim.
