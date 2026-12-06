# Dataset-to-MagPerf Relationship Matrix

Status date: 2026-12-06

## Classification

1. **Directly demonstrated in published research:** peer-reviewed evidence directly links the variable or mechanism to a sensing observation comparable to MagPerf.
2. **Supported indirectly by established scientific principles:** the dataset or literature supports a physical or physiological mechanism, but not MagPerf's sensor output directly.
3. **A hypothesis requiring experimental validation:** a proposed relationship has no direct measurement and must be tested on the LDC1101 prototype.
4. **Unsupported or physically implausible:** the source does not support the claimed relationship or is in the wrong scope.

**Context only** is not a class: it identifies demographic or clinical sources that do not support a sensor-mechanism relationship.

No relationship is upgraded to Class 1 or 2 solely because a data source is downloadable. The matrix is intentionally conservative.

| Dataset / source | MagPerf variable or proposition | Connection mechanism | Evidence class / label | Evidence status | Required validation |
|---|---|---|---|---|---|
| In-vivo tissue bioimpedance dataset (`10.5281/zenodo.20408128`) | Could characterize contact bioimpedance in animal tissues | Electrode-based bioimpedance is a different measurement from non-contact magnetic induction; this uninspected dataset does not establish tissue loading of the coil | 3 | Dataset identified but not obtained or analyzed; two-animal scope | If used, inspect its measurement protocol and limit conclusions to contact bioimpedance; test coil loading separately with controlled phantoms |
| 2023 ACS Hillsborough tract data | Socioeconomic and geographic context for healthcare-access research | Population and income variables describe communities, not device performance or sensor mechanisms | Context only | 335 tract records obtained; MOEs are present in the source and retained in tract output, but not propagated into the current bootstrap summary | Combine with verified access, diagnosis-delay, PE outcome, and routing data before making impact claims |
| MIMIC-IV | Clinical outcomes and PE diagnostic context | Clinical records may describe outcomes or timing but do not measure the MagPerf sensor mechanism | Context only | Credentialed source identified; not obtained | Obtain approved access and define a PE/DVT cohort before clinical-context analysis |
| MagPerf bench hand-proximity sanity test (in `PROJECT.md`) | LHR responds to near-field proximity | Onboard-coil data shows a qualitative response to a conducting hand | 3 | Real measured data exists but uses the onboard coil, not external-coil data or published evidence | Repeat under controlled external-coil geometry and distance; do not generalize to clot detection |
| External-coil blocked vs open flow | Could distinguish flow obstruction | Hypothesis: flow or balloon obstruction changes Rp/LHR coupling | 3 | No external-coil measured data exists in the repository | Run preplanned 3/5/7 cm tests with shield on/off and beat-synchronized averages |

Publication records 5576324 and 5778382 are not datasets and are therefore not classified in this matrix. Screened-out mouse cortical-flow and MIS-C sources are documented in `DATASET-INVENTORY.md` but are not used as MagPerf evidence.

## Current conclusions

- The strongest direct sensor evidence is the onboard-coil hand-proximity sanity test, but it is not external-coil or clot evidence.
- No acquired external dataset currently demonstrates that MagPerf can detect PE or vascular obstruction.
- The two Zenodo blood-conductivity records are publication records, not raw datasets; they are not evidence of a direct clinical model.
- The Hillsborough census source can support demographic context. Its MOEs were obtained, but the current summary bootstrap does not incorporate them; separate healthcare-access data are still needed.
- MIMIC-IV is clinical context only and should remain unobtained until credentialed access is approved.

## Phase 5 update

The reproducible script `research/analysis/analyze_census_hillsborough.py` provides descriptive and associative statistics for the acquired Hillsborough tract records. Its output is labeled REAL-WORLD BASELINE. It does not upgrade the census-to-MagPerf relationship: the data describe community population and income, not sensor output or clinical access.
