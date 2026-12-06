# Dataset-to-MagPerf Relationship Matrix

Status date: 2026-12-06

## Classification

1. **Directly demonstrated in published research:** peer-reviewed evidence directly links the variable or mechanism to a sensing observation comparable to MagPerf.
2. **Supported indirectly by established scientific principles:** the dataset or literature supports a physical or physiological mechanism, but not MagPerf's sensor output directly.
3. **A hypothesis requiring experimental validation:** a proposed relationship has no direct measurement and must be tested on the LDC1101 prototype.
4. **Unsupported or physically implausible:** the source does not support the claimed relationship or is in the wrong scope.

No relationship is upgraded to Class 1 or 2 solely because a data source is downloadable. The matrix is intentionally conservative.

| Dataset / source | MagPerf variable or proposition | Connection mechanism | Class | Evidence status | Required validation |
|---|---|---|---|---|---|
| Human-blood conductivity study (`10.5281/zenodo.5576324`) | Conductivity changes may alter Rp or LHR | Blood composition and hematocrit can change electrical properties; conductivity is not equal to magnetic permeability or inductance | 3 | Publication identified, raw data not obtained, exact frequencies and units unverified | Measure saline/blood-like phantoms with controlled conductivity and the external coil; compare LHR/Rp with independent conductivity measurement |
| Blood conductivity vs blood-count study (`10.5281/zenodo.5778382`) | Hematocrit or blood-count changes could modulate sensor response | Composition changes may alter electrical properties and potentially sensor loading | 3 | Publication identified, raw data not obtained | Independent hematocrit/conductivity calibration plus MagPerf bench run |
| In-vivo tissue bioimpedance dataset (`10.5281/zenodo.20408128`) | Tissue conductivity and impedance may confound depth/distance | Tissue geometry and dielectric/electrical properties can load or shield an inductive measurement | 2 | Candidate only; data not obtained and in-vivo scope not verified | Reproduce phantom layers and verify which frequency/channel responds |
| Cortical microvasculature flow dataset (`10.5281/zenodo.1306230`) | Reduced flow or red-blood-cell distribution may change the measurement | Hemodynamic or RBC distribution changes are physically plausible, but no demonstrated coil coupling | 3 | Dataset not obtained; mixed measurement/simulation; cross-species use not established | Test controlled moving/stationary fluid and partial-flow obstruction in a phantom |
| 2023 ACS Hillsborough tract data | Socioeconomic and geographic context for future healthcare-access claims | Population and income variables describe communities, not device performance | 2 | Full 335-record tract pull obtained; 10 negative-income sentinels excluded; direct county median obtained | Combine with verified CT access, diagnosis-delay, PE outcome and routing data before making impact claims |
| MIMIC-IV | Clinical outcomes and PE diagnostic context | Large clinical data could quantify prevalence, treatment timing and confounding comorbidities | 2 | Credentialed source identified; not obtained | Obtain approved access and define a PE/DVT cohort before analysis |
| CDC MIS-C surveillance | Pulmonary or cardiovascular outcomes | MIS-C is unrelated to typical PE detection and is not a direct perfusion signal source | 4 | Source identified but not obtained; low relevance | Exclude unless a defensible MagPerf-specific relationship is published |
| MagPerf bench hand-proximity sanity test (in `PROJECT.md`) | LHR responds to near-field proximity | Onboard-coil data shows a qualitative response to a conducting hand | 3 | Real measured data exists but uses the onboard coil, not external-coil data or published evidence | Repeat under controlled external-coil geometry and distance; do not generalize to clot detection |
| External-coil blocked vs open flow | Could distinguish flow obstruction | Hypothesis: flow or balloon obstruction changes Rp/LHR coupling | 3 | No external-coil measured data exists in the repository | Run preplanned 3/5/7 cm tests with shield on/off and beat-synchronized averages |

## Current conclusions

- The strongest direct sensor evidence is the onboard-coil hand-proximity sanity test, but it is not external-coil or clot evidence.
- No acquired external dataset currently demonstrates that MagPerf can detect PE or vascular obstruction.
- Conductivity and blood-composition sources are candidates for confounder analysis, not evidence of a direct clinical model.
- The Hillsborough census source can support demographics, but only after verified margins of error and a separate healthcare-access dataset are included.
- MIMIC-IV should remain a formal unobtained source until credentialed access is available.

## Phase 5 update

The reproducible script `research/analysis/analyze_census_hillsborough.py` provides descriptive and associative statistics for the acquired Hillsborough tract records. Its output is labeled REAL-WORLD BASELINE. It does not upgrade the census-to-MagPerf relationship: the data describe community population and income, not sensor output or clinical access.
