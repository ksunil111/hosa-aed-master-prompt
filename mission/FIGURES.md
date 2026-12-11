# mission/FIGURES.md - Figure registry

Every figure on any deliverable has exactly one row here (MISSION.md sections 7 and 11). Owner: VIZ (p2-agy); ART critiques; INTEGRITY approves the chip and caption.
Rows below were seeded by the lead from the Atlas table (MISSION.md 11.1) at Wave 0. Update your row in place as the figure moves.

- **file:** `research/figures/v2/Fxx-<slug>-<EVIDENCE>.png` (ID, slug, evidence in the name).
- **status:** `planned` -> `v1` / `v2` / ... -> `approved` (only when checklist 11.3 passes, ART approves and INTEGRITY approves the chip and caption) or `cut`.
- **critic score:** latest Appendix B score (critic ID, date), for example `84 (p1-agy, 2026-12-15)`.

| F-id | Message (working title) | file | script / source | evidence chip | size | status | critic score | used-in | prio |
|---|---|---|---|---|---|---|---|---|---|
| F01 | The invisible pulse (hero) | - | twin/coil.py + render script | CONCEPT (field lines MODELED) | - | planned | - | HOSA, ISEF | P0 |
| F02 | Where the coil can "see" | - (data: `research/ml/twin/results/MODELED-F02-sensitivity.npz` + `.json`) | twin/f02_data.py (uses sensitivity.py + phantom.py) | MODELED | - | planned (data ready) | - | ISEF (maybe: HOSA) | P1 |
| F03 | A region that breathes but has lost its pulse | - | twin/signals.py | SIMULATED (driven by PUBLIC DATA waveforms) | - | planned | - | HOSA, ISEF | P0 |
| F04 | Detectability Atlas: how deep the pad can hear a missing pulse | - | ML-8 | SIMULATED | - | planned | - | HOSA (main result), ISEF | P0 |
| F05 | Simple model vs ML vs ablation | - | ML-2 | SIMULATED | - | planned | - | ISEF | P1 |
| F06 | Minutes to alarm after the pulse drops | - | ML-3 | SIMULATED | - | planned | - | HOSA (candidate), ISEF | P0 |
| F07 | The alarm budget: catching more vs crying wolf | - | ML-6 | SIMULATED | - | planned | - | HOSA (candidate), ISEF | P0 |
| F08 | What the model listens to | - | ML-7 | SIMULATED | - | planned | - | ISEF | P2 |
| F09 | The bedside view (concept monitor) | - | ML-7 case + UI render | CONCEPT (case from SIMULATED cohort) | - | planned | - | ISEF (maybe: HOSA) | P1 |
| F10 | AI-designed coil vs our hand-designed coil | - | ML-4 | MODELED/SIMULATED | - | planned | - | ISEF (design hero) | P0-ISEF |
| F11 | The virtual cohort, mapped | - | ML-2 features | SIMULATED | - | planned | - | ISEF (optional) | P3 |
| F12 | What our bench sensor actually measured | - | research/analysis + NUMBERS | MEASURED | - | planned | - | HOSA, ISEF | P0 |
| F13 | Our community: Hillsborough County | - | research/community | PUBLIC DATA (+ PROJECTED tiles) | - | planned | - | HOSA, ISEF (optional) | P0 |
| F14 | Cost ladder | - | research/community/costs | PUBLIC DATA + team ESTIMATE | - | planned | - | ISEF (maybe: HOSA) | P2 |
| F15 | System architecture | - | design | CONCEPT | - | planned | - | HOSA (mini), ISEF | P1 |
| F16 | The phantom: fake chest, fake heart, fake clot | - | design + inputs/photos | CONCEPT + hardware photo | - | planned | - | HOSA (candidate), ISEF | P1 |
| F17 | Magnetic vs capacitive: how we tell them apart | - | twin + PR #59 | MODELED | - | planned | - | ISEF | P1 |
| F18 | Go/no-go dashboard | - | NUMBERS.json (bench) | MEASURED or PENDING | - | planned | - | HOSA (mini), ISEF | P1 |
| F19 | The twin predicted it; the bench tested it | - | ML-5 | MEASURED vs SIMULATED | - | planned | - | HOSA (if data), ISEF | P0 when data |
| F20 | How the idea evolved | - | logbook facts | PUBLIC timeline of our own logbook | - | planned | - | ISEF | P2 |
| F21 | Prototype evolution | - | design | CONCEPT + photos | - | planned | - | ISEF | P1 |
| F22 | The AI-guided design loop | - | design | CONCEPT | - | planned | - | HOSA (methods mini), ISEF | P1 |
| F23 | Community impact scenarios | - | research/community | PROJECTED | - | planned | - | HOSA (candidate), ISEF (optional) | P2 |
| F24 | What each design choice buys | - | ML-2 ablations | SIMULATED | - | planned | - | ISEF | P1 |
| F25 | Our AI research team | - | scripts + AI-USE-LOG | CONCEPT + repo stats | - | planned | - | ISEF | P1 |
