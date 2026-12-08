# HOSA Round Two Five-Minute Presentation Script and Speaking Plan

**Event track:** HOSA Research Poster (candidate event; team selection, division, and Florida SLC details remain **UNCONFIRMED** with the advisor per `competition/hosa.md`).  
**Rubric alignment:** Round Two (70 points) — A1 Opening / Elevator Pitch (15), A2 Presentation of Research (15), A3 Connection to Poster (15), B1–B3 Delivery (15), B4 Team Participation (5), C1 Poster Size 48 x 36 in landscape (5).  
**Poster baseline:** `deliverables/poster/Vascera-poster.pptx` / `Vascera-poster.pdf` (v1 public evidence-first poster; external-coil bench data still pending, `#52`).  
**Privacy rule:** Speakers are labeled `Member A`, `Member B`, and `Member C`. Never commit personal names, emails, chapter numbers, or school names to the repository.

---

## 1. Speaking Split and Timing Overview (5:00 total, 650 spoken words)

HOSA Round Two gives qualifying teams **5 minutes** for a prepared presentation in which **every team member** takes an active role, and rewards complementing the poster rather than reading boxes verbatim. At 650 spoken words (~130 words/minute), the script leaves comfortable time for pauses while pointing to each figure.

| Time | Speaker | Poster Zone & Visual Cue | Rubric Target | Spoken Words |
|---|---|---|---|---|
| 0:00 – 1:30 | **Member A** | Top banner + Left column (`PUBLIC HEALTH CONTEXT`, `QUESTION + ENDPOINT`, `PLANNED METHODS`) | A1 Elevator pitch, A2 Question/methods, A3 Left column, B4 Role 1 | 213 |
| 1:30 – 3:20 | **Member B** | Middle column (`MEASURED: ONBOARD COIL` + Figure 1, `MODELED: SIGNAL VS DEPTH` + Figure 2) | A2 Results/uncertainty, A3 Visual walk-through of Figs. 1–2, B4 Role 2 | 218 |
| 3:20 – 5:00 | **Member C** | Right column (`MODELED: SHIELD EFFECT` + Figure 3, `WHAT THE EVIDENCE SAYS`, `NEXT STEPS + REFERENCES`) | A2 Mechanism/limits/conclusions, A3 Fig. 3 + synthesis, B4 Role 3 | 219 |

---

## 2. Full Five-Minute Team Script

### Part 1 — Opening, Motivation, and Planned Methods (0:00 – 1:30, Member A)

> **[0:00 | Stand beside left column; gesture to Title + `PUBLIC HEALTH CONTEXT`]**  
> "Good morning, judges. Venous thromboembolism—deep-vein thrombosis and pulmonary embolism—affects up to 900,000 Americans and causes 60,000 to 100,000 deaths each year according to the CDC. While our project lives in Hillsborough County—1.49 million residents in the 2023 ACS—public county data do not measure local PE rates or diagnostic delays, so we never claim a local gap we have not measured.
>
> **[0:30 | Point to `QUESTION + ENDPOINT`]**  
> Our team initially wondered whether a low-cost magnetic-coil sensor could give an early warning for pulmonary embolism. When we checked the physics, deep chest arteries behind air-filled lung were out of reach for our prototype. Vascera is **not** a diagnostic device and does not detect clots. Instead, we narrowed our bench question: in a 0.45% blood-conductivity saline flow phantom, can a TI LDC1101 with an external coil measure the per-beat **volume pulse**—our primary endpoint, Rp beat-frequency amplitude in ppm—and separate a pulsing segment from a clamped, non-pulsing segment downstream at 3, 5, and 7 centimeters?
>
> **[1:05 | Point to `PLANNED METHODS`, then hand off to Member B]**  
> Every run is one independent data point. Our pre-registered plan tests pulsing versus non-pulsing flow with a one-sided Welch test, Holm correction on secondary checks, and three built-in controls: distilled water for conductivity, an air-pulsed balloon for motion, and a moving metal positive control. Member B will walk through what our sensor and physics models show so far."

---

### Part 2 — Measured Onboard Data and Modeled Depth Limit (1:30 – 3:20, Member B)

> **[1:30 | Step toward middle column; point to Figure 1 `MEASURED: ONBOARD COIL`]**  
> "Thank you, Member A. Right now, no external-coil phantom CSVs are in our dataset yet, so every claim on this poster separates **measured** onboard-coil data from **modeled** physics.
>
> Looking at our top figure—our October 24 onboard-coil hand-proximity sanity check—five baseline LHR readings averaged 382,554.1 counts with a standard deviation of 8.75, giving a 95% prediction band of plus or minus 26.6 counts for a new baseline. One reading with a hand at 2 centimeters dropped 46.6 counts, and at 1 centimeter dropped 81.7 counts—both well outside that band—while touch shifted off-scale by roughly 2,350 counts. Crucially, this was one session with one reading per distance, and the firmware mapping from the 16-bit register to that reported LHR field is unresolved. So this is a proximity sanity check, not saline evidence or a detection limit.
>
> **[2:30 | Point to Figure 2 `MODELED: SIGNAL VS DEPTH` and pause briefly]**  
> Our second figure shows why depth is the hardest physical wall. Across 2-to-6-megahertz scenarios, our fixed-Q physics model estimates a per-beat Rp pulse of only 4.94 to 14.83 parts per million at 3 centimeters, dropping almost ninefold to 0.57 to 1.72 ppm at 5 centimeters. Meanwhile, separate onboard-coil Rp baselines spread by 6,821 ppm—which is step-to-step **drift**, not per-beat noise. Because external-coil per-beat noise is still unmeasured, feasibility is not yet established. Member C will explain our shield modeling and what the evidence means."

---

### Part 3 — Shield Risk, Evidence Limits, and Next Steps (3:20 – 5:00, Member C)

> **[3:20 | Point to Figure 3 `MODELED: SHIELD EFFECT`]**  
> "Thank you, Member B. Our team selected a solid, grounded shield to cut capacitive coupling, though its material, thickness, and placement remain undocumented. Our third figure models a key risk: *if* a solid metal foil sits between the coil and the phantom, it blocks the magnetic signal too—retaining only 3.3 times 10 to the minus 7 up to 8.8 times 10 to the minus 4 of the signal. By contrast, a grounded resistive film of 10 to 1,000 ohms per square keeps 98 to 100 percent of the magnetic signal, or metal placed behind the coil stays out of the path.
>
> **[4:00 | Point to `WHAT THE EVIDENCE SAYS`]**  
> Pulling the evidence together: in an October 30 onboard-coil logbook test without raw CSVs, saline and distilled-water bags produced similar 3-to-4 percent Rp drops, showing no conductivity-specific Rp signal above drift, so the bag-test mechanism remains unconfirmed. Historically, contact impedance plethysmography was less accurate than ultrasound for leg DVT—Wells 1995 measured 77% versus 90% sensitivity for proximal clots, consistent with Heijboer 1993—pointing to non-contact limb-pulse monitoring as a realistic long-term direction rather than chest PE diagnosis.
>
> **[4:35 | Point to `NEXT STEPS + REFERENCES`]**  
> Our immediate next steps are measuring tank frequency, coil Q, and shield placement; recording a 5-to-10-minute external-coil noise floor; and running the pre-registered phantom and control comparisons—reporting negative results just as honestly as positive ones. Thank you, and we welcome your questions."

---

## 3. Connection-to-Poster & Delivery Checklist (Round Two A3, B1–B4)

- **Complements rather than reads verbatim (A3):** Speakers explain *why* each number matters (e.g., why `6,821 ppm` is drift rather than per-beat noise; why `3.3e-7 to 8.8e-4` matters if foil sits in-path) while pointing to Figures 1, 2, and 3.
- **No fabricated claims:** Every quantitative figure comes from `deliverables/poster/POSTER-NUMBERS.md`, `deliverables/poster/build_poster.py`, or verified sources in `deliverables/bibliography/BIBLIOGRAPHY.md`.
- **Delivery rules (B1–B3, B4):**
  - Rehearse standing beside the 48 x 36 in poster without blocking judges' sightlines to the middle column.
  - Keep transitions explicit ("Member B will walk through...", "Member C will explain...") so all three speakers share ~90–110 seconds each.
  - Pause 1–2 seconds after introducing each chart so judges can read the axes and evidence labels (`MEASURED` / `MODELED`).
- **When external-coil data arrives (`#52`):** Replace the opening sentence of Part 2 and the first paragraph of Part 3 with the measured `Test 0` noise floor, `Test 0b` positive-control pass/fail outcome, and `Test 2` / `Test 3` one-sided Welch p-value, Hedges g, and 95% CI from `research/analysis/bench_analysis.py`.

---

## 4. Verified v1 Poster Compliance Snapshot (`Vascera-poster.pptx`)

Checked against HOSA *Research Poster ILC Guidelines* (September 2026) on `deliverables/poster/Vascera-poster.pptx` and enforced in `tests/test_poster_numbers.py`:

| Check | HOSA Guide Target | Measured in v1 Poster | Status |
|---|---|---|---|
| Canvas size | 48 x 36 in landscape | 48 x 36 in landscape (1-page PDF verified) | Pass |
| Title word count / font | <= 100 words / >= 65 pt | 11 words / 78 pt | Pass |
| Abstract word count / font | <= 250 words / >= 24 pt | 49 words / 24 pt | Pass |
| Methods word count / font | <= 200 words / >= 24 pt | 147 words / 24 pt | Pass |
| Results word count / font | <= 200 words / >= 24 pt | 153 words (71 + 39 + 43) / 24 pt | Pass |
| Conclusions word count / font | <= 200 words / >= 24 pt | 123 words (83 + 40) / 24 pt | Pass |
| References word count / font | <= 100 words / >= 18 pt | 48 words / 18 pt | Pass |
| Section headings / captions | >= 48 pt / >= 18 pt | 48 pt headings / 18–20 pt captions | Pass |
| Research images | 2–5 images | 3 source-linked figures (300 dpi) | Pass |
