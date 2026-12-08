# Verified literature evidence map

This is a screening-stage map for MagPerf, not a claim that the cited methods validate the prototype. All identifiers below were checked with `python scripts/research.py pmid <id>` or `python scripts/research.py doi <doi>` on 2026-12-07. Twenty records have abstract-level summaries; the other 10 records have verified bibliographic metadata but need abstract/full-text extraction before supporting specific numerical claims. See the linked per-paper notes for scope and transfer limits. Representative saved searches are retained in `research/sources/openalex-20261207-200702.json` and `research/sources/crossref-20261207-201046.json`; all cited identifiers were also verified individually.

| Paper | Evidence focus | What it can support | Transfer limit |
|---|---|---|---|
| [PMID 39780173](PMID-39780173.md) | Porcine PE, dynamic EIT | Perfusion/pulsatility investigation; 12-pig model, Kappa 0.75 against reference | EIT array and animal model, not a single coil |
| [PMID 41684371](PMID-41684371.md) | Bedside PE EIT review | Reviews bolus EIT, cardiac impedance, and clinical evidence | Review; electrode-array approach, not MagPerf validation |
| [PMID 38322858](PMID-38322858.md) | Bedside EIT case report | One clinical example | Single case; no general performance estimate |
| [PMID 39065936](PMID-39065936.md) | Pulmonary EIT technical review | EIT principles and pulmonary applications | Different sensor and reconstruction |
| [PMID 34986471](PMID-34986471.md) | Simulated multi-band bioimpedance/EIT for PE | Simulation-only reconstruction results (R = 0.91; errors under 6% as summarized in the review) | Computational study; not measured device data |
| [PMID 39352240](PMID-39352240.md) | MIT hemorrhage simulation and phantom | Magnetic-induction phantom context | Abdominal bleed geometry, not PE or flow |
| [PMID 41438080](PMID-41438080.md) | Portable eddy-current stroke sensor | Related eddy-current sensing motivation | Different target; abstract-level results lack numerical accuracy |
| [Griffiths 2001](DOI-griffiths-2001-mit.md) | MIT overview | Background on MIT approach | No MagPerf-specific performance |
| [Scharfetter 2001](DOI-scharfetter-2001-mit-hardware.md) | Multifrequency biological-tissue MIT hardware | 20–370 kHz system; SCR 2.5 × 10^-5 at 150 kHz in the abstract | Multi-coil tomography differs from one coil |
| [Zakaria 2012](DOI-zakaria-2012-mit-sensors.md) | MIT transmitter/sensor review | Sensor architecture background | Does not validate the LDC1101 setup |
| [Watson 2008](DOI-watson-2008-mit-low-conductivity.md) | MIT for low-conductivity samples | 16-channel 10 MHz system; 17 millidegree average phase precision | Imaging metric; not a MagPerf detection limit |
| [Zolgharni 2009](DOI-zolgharni-2009-mit-haemorrhage.md) | Cerebral hemorrhage MIT modeling | Simulated 49 cm^3 peripheral target detected above modeled instrument noise in 70/256 channels | Numerical model, not PE or bench validation |
| [Heller 2009](DOI-heller-2009-induction-coil-tissue.md) | Auto-tuned induction-coil tissue sensor | A related sensor-class precedent | Different frequency, coil, geometry, and endpoint must be compared |
| [Riedel 2003](DOI-riedel-2003-liver-mit.md) | Contact-free liver conductivity sensing | Tissue-conductivity measurement context | Post-mortem liver, not flowing blood |
| [Kreel 1985](DOI-kreel-1985-impedance-phlebogram.md) | Impedance phlebography and DVT | Historical venous bioimpedance context | Not magnetic sensing; no result values extracted |
| [Serial IPG 1986](DOI-ipg-1986-serial-dvt.md) | Prospective serial IPG study | Venous impedance assessment precedent | No performance values extracted |
| [IPG 1991 hip-surgery study](DOI-ipg-1991-hip-surgery.md) | IPG with venography comparator | Comparator-study precedent | Postoperative DVT, not PE or magnetic sensing |
| [ESC/ERS 2019 guideline](DOI-esc-2019-pe-guideline.md) | Acute PE diagnostic pathway | Clinical-context claims | Does not establish a role for MagPerf |
| [CTPA meta-analysis](PMID-28569924.md) | Normal CTPA in likely clinical probability | 3-month VTE 2.0%, fatal PE 0.48%; VTE 6.3% for Wells >6 | Residual risk; diagnostic-pathway evidence only |
| [YEARS study](PMID-30198551.md) | PE algorithm and subsegmental PE | 52% vs 32% avoided CTPA; 3-month failure 0.35% vs 0.73% | Diagnostic-management cohorts, not wearable monitoring |
| [Gabriel I](DOI-gabriel-1996-dielectric-survey.md) | Tissue dielectric literature survey | Background for frequency-dependent tissue properties | Not a direct MagPerf measurement |
| [Gabriel II](DOI-gabriel-1996-dielectric-measurements.md) | Tissue dielectric measurements, 10 Hz–20 GHz | Three measurement methods compared across human and animal tissue | Values must be matched to tissue and frequency |
| [Gabriel III](DOI-gabriel-1996-dielectric-models.md) | Tissue dielectric parametric models | Four dispersion regions modeled for 17 tissue types | Modeled properties are not bench observations |
| [Eldeniz 2021](DOI-eldeniz-2021-blood-susceptibility.md) | Hemoglobin susceptibility comparison | Blood magnetic-property background | MRI-frequency results do not directly predict MHz sensor response |
| [PMID 39931710](PMID-39931710.md) | Bioelectrical plethysmography for peripheral arterial disease | 50 patients; IPG accuracy 0.765 vs Doppler 0.694 in abstract | Electrical-contact modality and peripheral arterial target |
| [PMID 23157144](PMID-23157144.md) | DVT/PE diagnostic review | D-dimer, clinical probability, ultrasound, and CT angiography context | 2012 review; prefer current guideline |
| [Sadleir and Fox 1998](DOI-sadleir-1998-eit-blood-volume.md) | EIT blood-volume quantification with tissue-equivalent phantom | Phantom study; a spatial filter reduced a reported 30% radial variation to 6% | EIT electrodes and intra-peritoneal blood-equivalent anomaly, not MagPerf |
| [Griffiths et al. 1989](DOI-griffiths-1989-saline-phantom.md) | Constant-perturbation saline phantom for EIT | Demonstrates a controlled conductivity perturbation approach; reported perturbations 0.17 and -0.09 in log conductivity | Method is for EIT conductivity phantoms, not a flowing MagPerf clot phantom |
| [Madden and Scott 2003](DOI-madden-2003-agar-saline-phantom.md) | Agar-and-saline perfused-tissue phantom | Relevant phantom design by title; abstract was not accessible during this pass | Metadata verified; do not cite for specific conductivity or outcomes until abstract/full text is reviewed |
| [ThrombUS+ 2026](PMID-42828401.md) | Wearable continuous DVT monitoring project | Multimodal concept; preliminary module tests, clinical validation planned | Not completed system validation or PE diagnosis |

## What remains before this review is final

- Extract and verify the actual abstracts/full texts and relevant numerical results for the metadata-only records before using them to support claims.
- Review the manufacturer's [LDC1101 component reference](TI-LDC1101-component-reference.md) separately from the peer-reviewed evidence; add more wearable DVT/PE papers if they contribute non-duplicative evidence.
- Reconcile the final evidence table with `deliverables/LITERATURE-REVIEW.md`; preserve the distinction between EIT, contact bioimpedance, MIT, and MagPerf.
