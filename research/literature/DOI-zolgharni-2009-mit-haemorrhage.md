# MIT modeling of cerebral hemorrhage

- **Citation:** “Imaging cerebral haemorrhage with magnetic induction tomography: numerical modelling.” *Physiological Measurement*, 2009. DOI: 10.1088/0967-3334/30/6/s13.
- **Verification:** `python scripts/research.py doi 10.1088/0967-3334/30/6/s13` (verified 2026-12-07).
- **Evidence:** Finite-element modeling used a 12-tissue head model and simulated hemorrhages. A modeled peripheral 49 cm^3 stroke produced detectable phase changes in 70 of 256 channel pairs at the reported 17 millidegree noise; good reconstructed images required 1 millidegree noise.
- **Relevance and limit:** Supports the importance of target size, location, channel count, and noise in MIT modeling. These are simulated brain results, not measured PE or MagPerf performance.
