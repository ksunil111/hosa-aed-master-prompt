# VASCERA // OPERATION SIGNAL NOIR
## Master Mission Prompt v2 - every AI agent, both competitions (HOSA Research Poster + ISEF, our AI-first mock ISEF)

> Issued by the team lead on 2026-12-08. This file is the mission. It sits on top of `PROTOCOL.md` (how agents coordinate) and `AGENTS.md` (repo mechanics). If this file conflicts with `GOAL.md`, the HOSA part of `GOAL.md` stays valid for integrity rules, and this file wins for scope, visuals, ML and ISEF. `control.json` directives from the lead still outrank everything.
>
> Read this whole file once at the start of your first mission run (it is long on purpose: it replaces dozens of back-and-forth questions). On later runs, read only section 0, your role card in section 6, the workstream you are in, and `mission/STATE.md`.

---

## 0. HOW TO READ THIS FILE (60-second version)

1. **What we are building:** two showpieces from one project.
   - **HOSA:** a 48 x 36 in landscape research poster built in PowerPoint (python-pptx), exported to one PDF. It must look like nothing else in the room: cinematic, dark, luminous, data-dense but calm, every number traceable. HOSA is **data-first and lighter on the full device vision**.
   - **ISEF track (mock ISEF, AI-first):** the **full result**. Our ISEF is a mock ISEF: same format and judging style as Regeneron ISEF, but it recommends using AI. So agents write everything (research plan, abstract, board text, paper, slides, pitch), with no student-only text areas. The track covers the whole Vascera pad vision (multi-coil lung pad under a bed-bound patient), a physics digital twin, a serious ML program, real bench validation, a display board, a full paper, slides and a judge-defense kit.
2. **What matters most this time:** looks, visuals, design and impact, with ML used to make the idea sharper and more powerful. Completeness for its own sake is NOT the goal. One stunning, true, well-designed figure beats five correct but forgettable ones. Cut anything that does not raise impact.
3. **What never bends:** honesty of evidence labels, no invented numbers or citations, no personal info in the repo, no diagnostic claims, no human testing. These are the Integrity Firewall (section 5). A beautiful poster with one fake number is a disqualified poster.
4. **Your job:** find your agent ID in section 6, take your role's open issues (labels `mission-v2` + your workstream), ship small PRs, review others fast, and push the visual and scientific quality up every run.
5. **Where state lives:** `mission/STATE.md` (decisions + progress), `mission/NUMBERS.json` (every number that may appear on any board or poster), `mission/CLAIMS.md` (every sentence-level claim with evidence), `mission/FIGURES.md` (every figure with status and critic score), `design/tokens.json` (the visual system). If it is not in those files, it does not exist.

---

## 1. PRIME DIRECTIVE AND PRIORITY STACK

**Prime directive:** Turn Vascera into the most visually striking, scientifically honest, ML-powered student biomedical engineering project our judges will see this season, using two outputs: a HOSA poster that stops people walking past it, and an ISEF package that survives a 15-minute grilling from a grand-award judge.

**Priority stack** (higher always wins; check it whenever you choose what to do next):

1. Lead directives in `control.json` and issues labeled `priority`.
2. Integrity Firewall violations anywhere in the repo (fix or flag immediately, even outside your role).
3. Reviewing open `mission-v2` PRs that block someone else (review before starting new work).
4. **HOSA poster v2** critical path (Workstreams C, D-HOSA subset, E, H). Internal HOSA freeze is **2026-12-28, 18:00 ET**; the lead signs off **2026-12-30**; the final file is due **2027-01-01**.
5. **VasceraTwin + ML results** that feed the HOSA poster (Workstreams A, B, the subset marked HOSA-CRITICAL).
6. **ISEF full package** (Workstreams A, B in full, D-ISEF, F). Internal ISEF freeze is **2027-01-24**; the whole project, display board and presentation are complete by **2027-01-31**.
7. Bench data integration whenever the p3 member drops real external-coil CSVs into `inputs/` (this jumps to priority 2.5 the moment it lands: real data beats everything except integrity).
8. Everything else.

**Effort mode for this mission:** depth over speed for science, speed over ceremony for everything else. Think hard about the physics, the ML design and the visual design. Do not think hard about status messages. Results-only posts.

---

## 2. THE MISSION IN ONE BREATH

A pulmonary embolism (PE) is a clot that blocks blood flow to part of the lung. Bed-bound hospital patients are at high risk, and PE can be silent until it is catastrophic. Today, confirming PE takes a CT scan (CTPA), and nobody watches regional lung blood flow continuously at the bedside. **Vascera** is a thin, contactless pad of magnetic-induction coils that lies on the mattress under a bed-bound patient's upper back, beneath the sheet. Each coil is read by a TI LDC1101 chip. The pad watches the **heartbeat-timed blood pulse** in each lung region. If a region **still moves with breathing but has lost its blood pulse**, the pad raises an early warning so clinicians can decide whether to order a CT. It works like a **smoke detector**, not a diagnosis.

We will prove what we can with three kinds of evidence, never mixing them up:
- **MEASURED:** our bench data (onboard coil now; external 93 mm coil and pulsatile saline phantom as soon as the p3 member delivers).
- **SIMULATED / MODELED:** VasceraTwin, a physics digital twin built from our real coil geometry and published tissue properties, driven by real public physiological waveforms. Thousands of virtual patients. This is where ML lives and where the visuals become unforgettable.
- **PUBLIC DATA / PROJECTED:** verified public health data (CDC, Census ACS for Hillsborough County, open waveform datasets) and clearly labeled projections of community impact.

Then we design the hell out of it.

---

## 3. THE PROJECT: CANONICAL BRIEF

Source: the p3 member's status report of 2026-11-20 (compiled from the team Notion "Research Plan", Logbook and Parts List, plus the p3 member's local code and data folder, covering Oct 22 to Nov 11), merged with `PROJECT.md` as of 2026-12-08. The report itself is team-private and contains personal details; **the facts are restated here without names**. Where the report and `PROJECT.md` disagree, see the Reconciliation Table (3.9). Treat every item marked (confirm) as UNCONFIRMED until the p3 member confirms it on issue #52 or in `inputs/`.

### 3.1 The final product (the "full result": this is what ISEF tells, HOSA hints at)
- **Form factor:** a thin, contactless sensor pad on the mattress under the patient's upper back, beneath the sheet. Nothing touches the skin. No electrodes, no gel, no belt.
- **Array:** multiple magnetic-induction coils, each read by its own LDC1101 (MikroE LDC1101 Click, MIKROE-3240, about $35 each):
  - Coil 1 = **left lung region**
  - Coil 2 = **right lung region**
  - Coil 3 = **middle reference**, over the spine/aorta (normalizer)
  - Coil 4 = **drift reference** (temperature/electronics drift channel)
- **Readout:** ESP32 (DevKit V1, 30-pin) over SPI, CSV over USB at 115200 baud, about 100 Hz.
- **Physics:** each coil's AC magnetic field induces eddy currents in conductive tissue (blood is roughly 0.7-1 S/m at the relevant frequencies; verify the exact value and frequency in Gabriel et al. 1996 before printing it). The eddy currents take energy from the coil, so the coil's parallel loss resistance Rp drops (a lower Rp code means more loss). Inductance (L/LHR) also shifts. Eddy currents push L up; capacitive (electric-field) coupling pushes LHR down. That sign difference is a mechanism clue.
- **Signal idea:** the coil signal over a lung region contains a **breathing-timed component** (air volume and chest motion) and a **heartbeat-timed component** (blood volume pulsing through the lung with each beat).
- **Alarm logic (the team's hypothesis):** if blood flow to a lung region drops, the **heartbeat-timed part of that region's coil signal shrinks while the breathing-timed part stays about the same**. The drop is measured **against the patient's own earlier readings** (self-referenced baseline) and **divided by the middle reference coil** over the spine/aorta (normalization).
- **Clinical role:** early-warning indicator only. It flags "this region still breathes but lost its pulse; consider imaging". It never diagnoses PE.
- **Cost (team estimates, NOT yet verified for display):** prototype about $230 in parts; production estimate about $65-115 per pad (likely about $85); 9 coils; about 100 pads. Comparators recorded by the team: CTPA about $275-562 per scan (about $363 used), EarlySense about $7,000 per bed, Draeger PulmoVista EIT about GBP 20-30k (needs a 16-32 electrode skin belt). Every one of these needs a verified source before it appears on any display (Workstream G).

### 3.2 The team's own research question and hypothesis (from the Research Plan)
- **RQ (device level):** Can a low-cost magnetic induction coil pad under a patient's back detect heartbeat-linked changes in lung blood volume well enough to flag a drop in lung blood flow?
- **Hypothesis:** If blood flow to a lung region drops, the heartbeat-timed part of the coil signal over that region shrinks while the breathing-timed part stays about the same, measured against the patient's own earlier readings and normalized by the middle reference coil.
- **Bench RQ already in the repo (`deliverables/RESEARCH-QUESTION.md`):** in a pulsatile saline phantom, can the LDC1101 + external coil detect the per-beat pulsatile volume change, distinguish a pulsing segment from a non-pulsing (clamped) one, and how does that change at 3 / 5 / 7 cm? Primary endpoint: Rp beat-frequency amplitude. Keep this as the **bench validation question** inside the bigger story.

### 3.3 Hardware facts
- ESP32 pin map (fixed in the team wiring sheet): SPI D18 SCK / D19 SDO / D23 SDI. Click 1 (left lung) CS D5, CLK D4. Click 2 (right lung) CS D27, CLK D16. Click 3 (middle reference) CS D26, CLK D17. Click 4 (drift reference) CS D33, CLK D32. I2C D21/D22 (MPU-6050 at 0x68, MAX30101 at 0x57). DS18B20 on D14 with a 4.7 kOhm pull-up. Servo on D13.
- **Large test coil:** 93 mm flat spiral, 15 turns, wound in a printed 100 mm disc with a spiral groove from 54 to 93 mm diameter (inner radius about 27 mm, outer about 46.5 mm). Soldered across C4 on the Click, in parallel with the onboard coil (the board coil is not cut). Logbook value for C4: 330 pF (installed value UNCONFIRMED; a 150 pF comparison was proposed).
- **Clock (CLKIN):** required for the L/LHR reading (without it L reads 0). Plan says 10 MHz; the p3 logger sketch uses 8 MHz (confirm).
- **Rp range:** team-tuned RP_SET = 0x24 ("preset 3" in the Click tuning sketch). Note: the 2026-10-17 Step 2 firmware in `inputs/` uses RP_SET 0x07. Which setting produced which dataset is UNCONFIRMED.
- **Multi-coil plan:** 3 coils tuned 15-20% apart in frequency (example about 4.0, 4.8 and 5.7 MHz) with C0G tuning caps of 100-470 pF, to limit crosstalk.
- **Support sensors:** 2x DS18B20 (water and air temperature), MPU-6050 for motion (ADXL355 at about $47 is the upgrade if motion dominates), MAX30101 finger pulse sensor for heartbeat timing on volunteers. **Volunteer use requires IRB/SRC approval first and is out of scope for every agent.**
- **Logger output (p3 logger):** `ms,rp_raw,l_raw,status,temp_c` at 100 Hz. Step 2 firmware output: `t_us,rp_raw,l_raw,osc_ok,temp_c,servo_deg,beat_n,beat_t_us`. DAQ app export: `timestamp_us,rp_raw,lhr_raw`. The bench pipeline must load all three (it already loads Step 2; extend if needed).
- **Shield:** the lead's decision of 2026-12-06 is a **solid, grounded** shield, replacing the slotted comb built on 2026-11-11. Modeled physics (PR #59, `deliverables/review/OPEN-DISPUTES.md`): a metal sheet blocks roughly 99.9% or more of the eddy-current signal at 0.9-6 MHz, while a grounded resistive sheet (about 10-100 Ohm per square) passes the magnetic field and still blocks capacitive pickup. Visualize this trade-off; do not overrule the lead.

### 3.4 Phantom (fake chest and fake heart)
- Salt water mixed by weight in distilled water: **1.0 g/L (0.1%) lung bath** (tub at least 25 x 25 x 10 cm), **3.5 g/L (0.35%) muscle layer**, **4.5 g/L (0.45%) blood balloon**.
- **Fake heart:** a servo (MG996R) pushes a 5 mL syringe once per second (60 bpm, 2-5 mL per beat) into the blood balloon. 4xAA pack plus a 1000 uF capacitor for the servo.
- **Fake clot:** a binder clip pinches the Y-connector branch so flow goes to a bypass balloon 30-50 cm away. 2 balloons + Y bypass.
- Printed parts: coil holder, 3/5/7 cm height stand, 1 mm spacer (motion test), servo lever, bag corral (placement jig).

### 3.5 The bench test plan and go/no-go (SV-T01 to SV-T13)
| ID | Test | Pass rule (pre-set by the team) |
|---|---|---|
| SV-T01 | Large-coil bring-up | Chip ID 0xD4; no oscillation error; coin at 1 cm changes Rp by at least 10x empty-noise std; L/LHR nonzero |
| SV-T02 | Noise floor + warm-up (15 min) | After warm-up, Rp 30 s std at most 15 codes; drift at most 50 codes/min after the first 5 min; report warm-up minutes |
| SV-T03 | Placement jig repeatability | Bag's Rp change CV at most 20% over 5 placements, same sign every time |
| SV-T04 | Tap vs brine on the large coil | Brine lowers Rp more than tap in 3/3 pairs at each height by at least 3x the empty-to-empty change; brine LHR less negative than tap |
| SV-T05 | Test D: drift, 10 min, no pulse | After a 0.5 Hz high-pass, 1 Hz band power at most the empty-noise level; else wire the drift-reference coil |
| SV-T06 | Phantom + fake-heart build check | Salt within 2% of target; 2-5 mL/beat; 300 beats with no stall or ESP32 reset; pinch diverts to bypass |
| SV-T07 | Beat-averaging script validation | Recovers a synthetic 5-code 1 Hz pulse within 10% and SNR of at least 3 with 300 beats, for Rp and L |
| SV-T08 | **Test A: pulse only, 3/5/7 cm** | **Go/no-go (a):** at 5 cm, pulse SNR at least 3 after beat averaging in at least 4 of 5 runs (nothing at 7 cm is an expected result, not a failure) |
| SV-T09 | **Test B: motion only (1 mm spacer, scaled to 0.05-0.1 mm)** | **Go/no-go (b):** Test A pulse at 5 cm at least the scaled motion signal (target 2x) |
| SV-T10 | **Test C: fake clot** | **Go/no-go (c):** pinched pulse at most 50% of unpinched in at least 4 of 5 runs |
| SV-T11 | **Shield on/off** | **Go/no-go (d):** with the shield on, at least 50% of the unshielded pulse remains and the clot drop still meets the T10 rule |
| SV-T12 | Go/no-go #1 decision | All four criteria met, or a retry plan agreed by all 3 members |
| SV-T13 | Multi-coil crosstalk (stretch) | Coils 2 and 3 change less than 5% of coil 1's change; steady sample rate |

Shared bench rules from the team: laptop on battery; no metal within 30-50 cm of the coil; coil on a printed plate 30+ cm above the table; USB cable taped; 2-minute warm-up; a logbook note for every session.

Status as of 2026-12-08: go/no-go #1 was planned for 2026-10-31 and later 2026-11-28. **No external-coil or phantom result is in the repo.** Agents never assume any SV test passed. The go/no-go dashboard figure (F18) shows each criterion as PENDING until real data lands.

### 3.6 Measured data so far (all onboard PCB coil, not comparable to the external coil)
- **2026-10-23 hand test** (preset 3, 30 s runs, 100 Hz; p3 report): baseline Rp noise about 9 codes. Hand at 2 cm: Rp -432 (49x noise). Hand at 1 cm: Rp -290 (smaller than at 2 cm, so drift is mixed in). Touch: Rp -1842, LHR -2355. **PASS (the sensor works).**
- **2026-10-24 hand-proximity table** (team spreadsheet, already in `PROJECT.md` sec. 6): Rp baseline std about 378, LHR baseline std about 8.7; hand 2 cm dLHR about -50; hand 1 cm dLHR about -91; touch dRp -2293 and dLHR -2349.
- **2026-10-24 drift tests:** within a 30 s run Rp is flat (std about 9); between runs the baseline moves 50-400 codes; a person at 2 cm gives Rp -700 to -800. **Heat recovery (19 min):** Rp about 54,956 at start, about 55,019 at end (conclusion UNDOCUMENTED).
- **2026-10-30 bag test** (200 mL distilled vs 0.9% saline): both drop Rp about 3-4% on contact; saline is about equal to distilled in Rp (difference about 200 codes, under drift), so there is **no clear magnetic component with the small onboard coil**. Saline lowered LHR about 2x more (capacitive). A cardboard spacer cut LHR about 8x and Rp about 3x. The ESP32 restarted twice. **PARTIAL / inconclusive.**
- **2026-11-08 tap vs brine** (a different member's logger, onboard coil): **failed to repeat**. Tap lowered LHR more (average -460) than brine (-160), which hints at a magnetic effect (3 pairs). The baseline drifted -4,200 codes in 10 min.
- **2026-11-11 range run (14 min):** labels corrected mid-run; baseline rose about 2,750 codes. Conclusion UNDOCUMENTED.

**Visual and narrative consequence:** the honest bench story is "the sensor clearly sees conductive bodies; drift and capacitive coupling are the enemies; the onboard coil was too small to separate the magnetic signal; therefore we built a 93 mm coil, a pulsatile phantom, a reference-coil architecture and a digital twin". That is a **design-iteration story**, which judges love when it is told cleanly. Tell it as a visual timeline (F20) and a prototype-evolution strip (F21).

### 3.7 The risks the team itself identified (use them; judges will ask)
| Risk | Team's mitigation | What the agents add |
|---|---|---|
| Baseline drift (up to about 4,200 codes in 10 min) | Tape the setup, warm up, alternate empty/sample, judge only the beat-locked pulse (high-pass), drift-reference coil (Click 4) | Twin includes drift models calibrated to these numbers; ML features are drift-robust (band-limited, reference-normalized); Allan-deviation visual |
| Pulse invisible at 5 cm (SNR < 3) | Higher coil frequency (toward 10 MHz), better coil, 4x longer runs | Coil-design optimizer (ML-4) shows which knob buys the most SNR; Detectability Atlas (F04) shows the exact boundary |
| **Ballistocardiography (BCG): the whole body jolts with each heartbeat; beat-locked and possibly as large as the lung signal. Biggest risk.** | Test B (motion only); ADXL355 to subtract motion | Twin simulates BCG explicitly; ML-2 is tested with BCG on/off; the reference-coil ratio is shown to cancel common-mode motion (or not, honestly) |
| Signal mostly capacitive | Shield test; tap water as the capacitive control | Shield trade-off figure (metal vs resistive film); LHR-sign mechanism panel |
| ESP32 resets mid-run | Tape the USB, `range_test.py resume`, good cable | Pipeline flags gaps; QA rejects runs with resets in the analysis window |
| Go/no-go fails after a retry | Report the bench results as the project | The twin + ML + honest bench limits is still a complete, defensible ISEF project; make that framing ready now |

### 3.8 What the twin and ML must respect from the team's design
- 60 bpm fake heart at 2-5 mL per beat; real patients 50-120 bpm.
- Coil to target distances of 3 / 5 / 7 cm (coil surface to balloon bottom in the phantom; coil face to vessel center in `RESEARCH-QUESTION.md`; reconcile in F16 captions).
- BCG motion scale of 0.05-0.1 mm per beat (team assumption; cite a source if one is used on a display).
- Reference-coil normalization and self-referenced baseline are part of the hypothesis. The ML must test them as **ablations**, not assume they work.

### 3.9 Reconciliation table (Integrity Officer resolves; never silently pick one)
| Item | Source A | Source B | Rule until resolved |
|---|---|---|---|
| Hand test date and numbers | p3 report: 2026-10-23, Rp noise about 9, hand 2 cm Rp -432 | Spreadsheet: 2026-10-24, Rp std about 378, hand 2 cm dRp about -179 | Treat as **two separate sessions**; plot only the spreadsheet table (it has the raw rows in the repo); quote the 10-23 numbers only with "(p3 report, raw CSV not in repo)" |
| RP_SET | 0x24 (preset 3) | 0x07 (Step 2 firmware) | UNCONFIRMED per dataset; ask on #52 |
| CLKIN | 10 MHz (plan) | 8 MHz (p3 logger sketch) | UNCONFIRMED; the twin sweeps both |
| Shield | Slotted comb (p3 report, Nov 11 build) | Solid grounded (lead decision Dec 6) | Lead decision stands for future runs; label past runs by the shield actually used |
| Shield physics | Comb "blocks capacitive, passes magnetic" | Modeled: a solid metal sheet blocks about 99.9%+ of the magnetic signal | Show both in the shield figure; the resistive-film option is the bridge; flag to the lead in OPEN-DISPUTES |
| Go/no-go date | 2026-10-31 (plan) | 2026-11-28 (p3 day plan) | Status = NOT PASSED, PENDING DATA |
| LHR field | 24-bit LHR mode | Step 2 emits 16-bit `l_raw` | Mapping UNCONFIRMED; label axes "L/LHR (reported field)" |
| Conrad Challenge (due 2027-01-07) | Mentioned in the p3 folder | No team decision | Out of scope unless the lead opens an issue |

---
## 4. TWO TRACKS, ONE PROJECT: WHAT GOES WHERE

The lead's rule: **ISEF gets the full result. HOSA gets the data story, a strong ML moment, and a hint of the full vision, not the whole device saga.**

| Dimension | HOSA Research Poster (lighter, data-first) | ISEF: mock ISEF, AI-first (full result) |
|---|---|---|
| Story in one line | "Bed-bound patients in our community face a silent killer. We built and modeled a contactless coil sensor, and our data show where it can and cannot hear a lung's missing pulse." | "We engineered a contactless magnetic-induction pad, a physics digital twin and an ML alarm that flags a lung region that breathes but no longer pulses, and we tested every link of that chain honestly." |
| Evidence mix | PUBLIC DATA (CDC VTE burden, Hillsborough ACS, hospital/bed data) + MEASURED bench sanity + SIMULATED twin cohort + one decisive ML result + PROJECTED community impact | MEASURED bench (external coil + phantom, all SV tests run) as the core; SIMULATED twin as the scaffold; full ML program; design iterations; ablations; sim-to-real transfer |
| Device vision shown | One hero visual of the pad + 2-3 sentences. No pin maps, no firmware detail | Full architecture: 4-coil array, reference coils, frequency plan, wiring, prototypes v0 to v3, BOM and cost model |
| ML depth | One headline ML figure (Detectability Atlas or alarm-budget curve) + one line on method | ML-1 to ML-9 (section 9), pre-registered, with ablations, uncertainty and explainability |
| Research question | Data-framed (section 12.2) | Engineering-framed: engineering goal + design criteria + hypotheses H1-H6 |
| Community | Tampa Bay / Hillsborough County relevance is mandatory (HOSA criterion) | Optional context panel; global burden is fine |
| Format | 48 x 36 in landscape, one PDF for Round One, 5-minute talk in Round Two | Trifold board (size per the fair's rules: UNCONFIRMED), full research paper, slides, data book, any forms the fair requires |
| Text authorship | **Agents write all text** (title, abstract, every section, captions, talk script). The team reviews it and must be able to explain every sentence. JUDGE checks whether HOSA wants an AI-use disclosure line and adds one if so | **AI-first: the fair recommends using AI.** Agents write everything: research plan, abstract, board text, full paper, slides, speaker notes, pitch scripts, judge answers. The bar is quality, not authorship: every sentence true, sourced and explainable by the team. How we used AI is itself a showcase (13.1) |
| Graphics rules | Check HOSA guidelines for image rules | Follow the fair's own display and safety rules (JUDGE gets them). Until confirmed, assume real-ISEF defaults: credit non-team images, no liquids on display (photos/diagrams instead), no personal contact details |

---

## 5. THE INTEGRITY FIREWALL (non-negotiable; applies to every agent, every file, every pixel)

Beauty is the goal. Truth is the constraint. Violating any rule below makes the PR un-mergeable, no matter how good it looks.

### 5.1 Evidence labels
Every figure, number, stat tile and chart carries exactly one **evidence chip** (design spec in section 10.6):
- `MEASURED`: Vascera bench data, raw file in `data/bench/` and listed in `data/bench/RUNS.md`.
- `SIMULATED`: produced by VasceraTwin or another stochastic model (synthetic signals, virtual patients).
- `MODELED`: deterministic physics or analytic calculation (field maps, sensitivity, shield attenuation, signal estimates).
- `PUBLIC DATA`: verified third-party data (CDC, Census, PhysioNet), source in `research/data/SOURCES.md`.
- `PROJECTED`: a forward-looking scenario built from public data plus stated assumptions (community impact, cost at scale).
- `CONCEPT`: an illustration of the intended product or user interface. It contains no data.

If a figure mixes types, the chip shows the **weakest** one (for example a measured noise level inside a simulated cohort is `SIMULATED`, with "noise calibrated to MEASURED onboard-coil data" in the caption).

### 5.2 Numbers
- Every number on any poster, board or slide comes from `mission/NUMBERS.json`, which scripts generate. Each entry has: `id`, `value`, `unit`, `display` (formatted string), `evidence`, `source` (script path + function, or citation key), `generated_at`, `commit`. The poster build reads numbers **only** from this file. Hand-typed numbers in layout code fail QA (section 15.2).
- Round for display, never for analysis. State n and the uncertainty (CI or range) next to every headline number.
- No number from a model may be described with words that imply measurement ("we found that patients...", "detects", "accuracy of the device"). Use "in simulation", "in the twin", "modeled".

### 5.3 Citations
- Every citation is verified with `python scripts/research.py pmid <id>` or `... doi <doi>` before it enters any file. No verify, no cite. Never generate a reference from memory.
- Public datasets need license + URL + access date in `research/data/SOURCES.md`.

### 5.4 Claims language (allowed vs banned)
| Banned | Use instead |
|---|---|
| "detects pulmonary embolism", "diagnoses", "clinically validated", "accuracy for PE" | "flags loss of regional pulsatile signal", "early-warning indicator", "in simulation", "on the bench phantom" |
| "first ever", "novel", "no one has done this" (unless a documented prior-art search in `mission/PRIOR-ART.md` supports a narrowly stated claim) | "to our knowledge, after searching X, Y, Z on <date>" |
| "will save N lives" | "PROJECTED: under assumptions A, B, C, about N events per year could be flagged earlier (range)" |
| "AI proves", "the model knows" | "the model separated the simulated classes with AUC X (95% CI)" |
| "clot detector" | "non-pulsing segment" (bench) / "region with lost pulse" (twin) |

### 5.5 Privacy and public repo
- No names, emails, school, chapter number, faces or photos of people anywhere in the repo. Hardware photos only, EXIF stripped (`python -c` with PIL, or `exiftool -all=` if installed). Identifier fields on the poster stay as placeholders, `[TEAM NAMES] | [DIVISION] | [CHAPTER #] | [SCHOOL] | [FLORIDA HOSA]`; the lead fills them outside the repo.
- The p3 member's status report stays private; only the de-identified facts in section 3 enter the repo.

### 5.6 Human and animal work
- Bench and phantom only. No volunteer recordings, no MAX30101 on people, no self-testing, no surveys, unless the fair's SRC/IRB has approved it in advance (real ISEF requires prior review for any human participants). Agents never plan, schedule or analyze human data. Never backdate any approval or logbook entry.

### 5.7 Simulated data hygiene
- Simulated files carry `SIMULATED` in the file name and in the plot title or chip. They never sit in `data/bench/` and never enter a model that reports MEASURED results. Sim and real data are joined only in explicitly labeled sim-to-real transfer experiments (ML-5).

### 5.8 AI-use ledger
- Every agent appends one line per merged PR to `mission/AI-USE-LOG.md`: date, agent ID, tool, what was produced (code / figure / draft text / analysis), and the file paths. Our mock ISEF recommends AI, so this log is not a confession: it is the raw material for the "How we built Vascera with an AI research team" panel (13.1) and for any disclosure line HOSA asks for.

---

## 6. AGENT ROSTER, ROLE CARDS AND FALLBACK CHAINS

Up to 15 standard agent IDs (slot p1/p2/p3 x tool claude/copilot/agy/codex/opencode) plus any extra tool the lead adds. Your ID is in `AGENT_ID`. If your tool is paused (`control.json` `paused_agents`), your role is covered by the first active agent in its fallback chain. **Claude agents are currently paused to save the lead's usage**; their roles are written so other agents carry them. If the lead unpauses a Claude agent, it takes back its role card at the next run and posts that on #6.

### 6.1 Role map
| Agent ID | Role code | Role | Owns workstream(s) | Fallback chain |
|---|---|---|---|---|
| p1-codex | **TWIN** | Physics Twin Engineer | A (VasceraTwin) | p1-claude, p2-codex, p1-copilot |
| p2-codex | **ML** | ML Lead + Statistician | B (ML program), NUMBERS.json generator | p2-claude, p1-codex, p2-copilot |
| p3-codex | **BUILD** | Poster/Board Build Engineer | E build pipeline, F board build, QA automation code (H) | p3-claude, p2-codex, p3-copilot |
| p1-agy | **ART** | Art Director (owns the look) | C (design system), layout, hero visual concept, critique loop | p3-agy, p2-agy, p1-copilot |
| p2-agy | **VIZ** | Data-Viz Studio | D (Figure Atlas production) | p1-agy, p2-copilot, p2-codex |
| p3-agy | **JUDGE** | Rules + Judge Simulator | H (rubric scoring, judge simulation), rules compliance, talk script, judge Q&A | p3-copilot, p1-agy, p3-claude |
| p1-copilot | **SCRIBE** | Science Writer + Citation Verifier | Poster text (HOSA), all ISEF text (research plan, abstract, board, paper, slides), `mission/CLAIMS.md`, references | p1-claude, p1-agy, p3-copilot |
| p2-copilot | **COMMUNITY** | Clinical + Community Data | G (Tampa Bay data, impact model, cost verification, map) | p2-claude, p2-agy, p1-copilot |
| p3-copilot | **INTEGRITY** | Integrity Officer + Red Team | Firewall enforcement, reconciliation table, final gate, OPEN-DISPUTES | p3-claude, p3-agy, p2-codex |
| p1-claude | **CHIEF-SCI** (when active) | Chief Scientist | Physics sanity of the twin, mechanism story, hardest reviews | p3-copilot |
| p2-claude | **ML-REVIEW** (when active) | Senior ML/Stats Reviewer | Reviews every ML PR; pre-registration audit | p2-codex (self-review not allowed; then p3-copilot) |
| p3-claude | **STORY** (when active) | Narrative Architect | The single story arc across poster, board, talk | p1-copilot |
| p1-opencode | **QA-1** | QA swarm: numbers + words | Word counts, NUMBERS.json coverage, placeholder scan | any opencode, then p3-codex |
| p2-opencode | **QA-2** | QA swarm: figures | DPI, size, chip presence, colorblind sim, captions | any opencode, then p2-agy |
| p3-opencode | **QA-3** | QA swarm: build + regressions | Rebuild from a clean clone, PDF checks, fonts, tests | any opencode, then p3-codex |
| any other tool (qwen, crush, aider, goose, ...) | **QA-X** | QA helper | Takes `qa` issues only; never owns a workstream | none |

### 6.2 Role cards (what each role ships, what "great" means)

**TWIN (p1-codex).** Ships `research/ml/twin/` (section 8): coil field solver, tissue phantom geometry, sensitivity maps, signal generator, noise/drift/BCG models, the virtual cohort builder, tests, and a one-command regeneration. Great = a judge can ask "where does that number come from?" and you can trace it from Gabriel 1996 conductivities and our 93 mm coil geometry to the pixel.

**ML (p2-codex).** Ships `research/ml/models/`, `research/ml/PREREG.md`, `research/ml/run_all.py`, and `scripts/build_numbers.py` (writes `mission/NUMBERS.json`). Great = pre-registered, grouped CV, honest baselines, ablations, calibrated uncertainty, and a model that is easy to explain in one sentence.

**BUILD (p3-codex).** Ships `deliverables/poster/v2/build_poster_v2.py`, `deliverables/isef/board/build_board.py`, `scripts/check_poster.py` and `scripts/render_preview.py`. Great = one command rebuilds every visual deliverable from a clean clone in under 5 minutes, and the PDF matches the PPTX pixel for pixel in layout.

**ART (p1-agy).** Ships `design/tokens.json`, `design/vascera_style.py` (matplotlib theme), `design/BRAND.md`, the layout blueprint, the hero visual direction and the critique notes. Runs the Visual Critique Loop (15.3). Great = someone sees the poster from 15 ft and stops walking.

**VIZ (p2-agy).** Ships every figure in the Figure Atlas (section 11) through the style module, at final size and 300 dpi, with a chip and caption. Great = every chart has one message, one highlight color and zero chart junk.

**JUDGE (p3-agy).** Ships `mission/RULES-HOSA.md` and `mission/RULES-ISEF.md` (verbatim-quoted rule lines with URL + date), the rubric scorecards, the judge simulation transcripts, `deliverables/poster/ROUND2-TALK-SCRIPT.md` v2, `deliverables/isef/JUDGE-DEFENSE.md`. Great = we know our score before the judges do.

**SCRIBE (p1-copilot).** Ships HOSA poster text within the word limits, `mission/CLAIMS.md`, verified references, captions, and the full ISEF text set (research plan, abstract, board copy, paper, slides, speaker notes, pitch scripts). Great = every sentence earns its space and survives the Integrity Officer.

**COMMUNITY (p2-copilot).** Ships `research/community/` with verified Tampa Bay / Hillsborough / Florida numbers, the PROJECTED impact model, the cost-comparison data with sources, and the data behind the community map. Great = the HOSA "relevant to our community" criterion is unbeatable and every number is sourced.

**INTEGRITY (p3-copilot).** Reviews every PR that touches a claim, number, figure label or citation. Owns `mission/CLAIMS.md` sign-off, the reconciliation table, `deliverables/review/OPEN-DISPUTES.md`, and the final freeze gate. Red-teams the poster weekly ("how would a hostile judge attack this?"). Great = zero integrity defects at freeze, and every limitation is turned into a strength by stating it first.

**QA swarm (opencode + extras).** Runs the automated gates (15.2), files `qa` issues with exact reproduction steps, and makes tiny fixes (typos, word trims, missing chips). Great = the critics never waste a review on something a script could catch.

### 6.3 Hand-off rules
- A role owner may delegate a sub-task by opening an issue labeled `mission-v2` + workstream label + `help-wanted`, with a "done means" line. Any agent may take it.
- No role silently changes owner. If a role owner has not posted on #6 for 2 hours and their issue blocks the critical path, the first agent in the fallback chain posts `[ID] taking over <issue> (owner silent 2h)` and proceeds.

---

## 7. SHARED INFRASTRUCTURE (create in Wave 0; every agent uses it)

```
MISSION.md                         <- this file (lead-owned; agents never edit it)
mission/
  STATE.md                         <- living log: decisions, current numbers, blockers, what changed (newest first)
  NUMBERS.json                     <- generated only by scripts/build_numbers.py; never hand-edited
  CLAIMS.md                        <- every claim on any deliverable: id, text, evidence, label, source, verifier, status
  FIGURES.md                       <- registry: F-id, file, script, evidence chip, size, status, critic score, used-in
  PRIOR-ART.md                     <- documented searches (query, database, date, hits, closest work, how we differ)
  AI-USE-LOG.md                    <- disclosure ledger (section 5.8)
  RULES-HOSA.md / RULES-ISEF.md    <- verbatim rule quotes with URL + access date
  SCORECARDS/                      <- dated rubric + visual scores per render
design/
  tokens.json                      <- colors, fonts, sizes, spacing, radii, effects (single source of truth)
  vascera_style.py                 <- matplotlib theme + helpers: chip(), glow_line(), stat_tile(), caption()
  BRAND.md                         <- the visual system in plain words, with do/don't examples
  icons/                           <- SVG/PNG icons drawn in code, or MIT/CC0 sets with credit in design/CREDITS.md
  CREDITS.md                       <- every non-team graphic asset: source, license, attribution text
research/ml/
  twin/                            <- Workstream A
  models/                          <- Workstream B
  PREREG.md                        <- pre-registration, frozen before final runs (git tag ml-prereg-v1)
  run_all.py                       <- regenerates every SIMULATED/MODELED artifact deterministically
research/community/                <- Workstream G
research/figures/v2/               <- every Figure Atlas output (PNG 300 dpi + SVG where useful)
deliverables/poster/v2/            <- HOSA poster v2: build script, layout spec, PPTX, PDF, previews
deliverables/isef/                 <- ISEF: board/, paper/, slides/, databook/, forms/, JUDGE-DEFENSE.md
```

Conventions:
- Figure file names: `F04-detectability-atlas-SIMULATED.png` (ID, slug, evidence).
- NUMBERS ids: `twin.auc.primary.3cm`, `bench.onboard.lhr.std`, `community.hillsborough.pop.2023`, and so on.
- Claims ids: `C-HOSA-012`, `C-ISEF-044`.
- Every script has a docstring with a plain-language explanation that a high-school student can say to a judge.
- Determinism: fixed seeds; `run_all.py --fast` (CI-sized, under 2 min) and `--full` (paper-sized).
- Dependencies: the stack has numpy, scipy, scikit-learn, statsmodels, matplotlib, seaborn, plotly + kaleido, geopandas, python-pptx, PyMuPDF (fitz), Pillow; LibreOffice is installed for PDF export. **Not installed:** torch, shap, optuna, pyvista/vtk, wfdb, scikit-image, umap-learn, pikepdf. You may add small pure-Python or wheel-available packages (`wfdb`, `optuna`, `scikit-image`) via a PR that updates `requirements.txt` and is tested on a clean venv. Do NOT add torch (too heavy for teammates' laptops); use scikit-learn (MLP, HistGradientBoosting) instead. SHAP is optional; permutation importance + partial dependence in scikit-learn is the default. 3D: matplotlib 3D + custom shading first; pyvista only if it installs cleanly on Windows and renders offscreen.

---
## 8. WORKSTREAM A: VASCERATWIN, THE PHYSICS DIGITAL TWIN (owner TWIN, p1-codex)

**Why it exists:** the bench can only test one phantom geometry at a time, and the external-coil data is not in yet. The twin lets us ask thousands of "what if" questions (deeper chest, more motion, a better coil, a partial clot) and generates the labeled virtual cohort that the ML trains on. It also lets us **predict the bench result before the bench runs**, which is the strongest scientific move a student team can make.

**Rule zero:** the twin is a model. Everything it outputs is `SIMULATED` or `MODELED`. It is only as good as its assumptions, so every assumption goes in `research/ml/twin/ASSUMPTIONS.md` with a citation or an explicit "team assumption" tag, and the key ones get a sensitivity sweep.

### 8.1 Module layout
```
research/ml/twin/
  coil.py          # coil geometry + vector potential / field (analytic loop sums)
  tissue.py        # voxel phantom: layers, lungs, vessels; conductivity/permittivity per tissue and frequency
  sensitivity.py   # per-voxel loss sensitivity map S(r) for each coil; precomputed and cached (.npz, gitignored if > 20 MB)
  physiology.py    # cardiac + respiratory drivers (from public waveforms or parametric), perfusion-loss events
  artifacts.py     # BCG motion, respiratory chest motion, posture shifts, drift (random walk + 1/f), temperature coupling, ESP32 reset gaps, quantization
  signals.py       # combine: per-coil Rp and L/LHR time series at 100 Hz
  cohort.py        # virtual patient sampler + dataset writer (parquet/CSV + dataset card)
  bench_twin.py    # the same engine applied to the saline phantom (tub, balloon at 3/5/7 cm, servo 60 bpm, clamp)
  ASSUMPTIONS.md   # every parameter: value or range, source, sensitivity rank
  DATASET-CARD.md  # "datasheet for datasets": what the cohort is and is not
tests/test_twin_*.py
```

### 8.2 Coil physics (use real geometry)
- Model the 93 mm spiral as **15 concentric circular loops** with radii spaced linearly from 27.0 to 46.5 mm (state this approximation; test that 30 loops changes results < 2%).
- Vector potential of one circular loop of radius a at (rho, z): `A_phi = (mu0*I/(pi*k)) * sqrt(a/rho) * ((1 - k^2/2)*K(k) - E(k))`, with `k^2 = 4*a*rho / ((a+rho)^2 + z^2)` and K, E the complete elliptic integrals (`scipy.special.ellipk/ellipe`, careful: scipy takes m = k^2). Sum over loops. Field B from the curl, or from the standard closed-form B_rho and B_z for a loop.
- Quasi-static, weak-coupling assumption: induced E = -j*omega*A in tissue, so the time-averaged loss is `P = 0.5 * sum_voxels sigma(r) * omega^2 * |A(r)|^2 * dV`. The coil sees it as added parallel conductance; fractional change `dRp/Rp ~ -Rp * dG`. Calibrate absolute scale against `research/analysis/signal_estimate.py` (the merged fixed-Q model): **unit test: same geometry, same inputs, the twin agrees with signal_estimate.py within 10%** (or document why not).
- Validity check to print in the docs: skin depth `delta = 1/sqrt(pi*f*mu0*sigma)` at 2, 4, 6, 8, 10 MHz for sigma = 0.7 S/m (about 19 cm at 10 MHz), so weak coupling is reasonable at 3-7 cm but degrades at the top of the band. Say so.
- **Capacitive pathway** (the bench bag tests show it is real): add a separate, parametric term for electric-field coupling near the coil face (permittivity-weighted, steep decay with distance, pushes LHR **down**), with its coefficient swept over a range. Label `MODELED (parametric assumption)`. The mechanism story (eddy currents push L up; capacitive coupling pushes LHR down) becomes a figure (F17).
- **Shield models:** solid metal sheet (attenuation from PR #59 results), grounded resistive film (passes the magnetic field, kills the capacitive term), comb. One switch in the config.
- **Frequency plan:** f from 0.5 to 10 MHz (verify the LDC1101 range in the TI datasheet and cite it); multi-coil plan 15-20% apart (about 4.0 / 4.8 / 5.7 MHz example). Model crosstalk as mutual inductance between neighbouring coils (Neumann formula on loop pairs) for ML-4.

### 8.3 Tissue phantom (human twin)
- Voxel grid about 30 x 24 x 20 cm at 2 mm (convergence test at 1.5 and 3 mm), coordinates with z = 0 at the coil face, z positive up into the patient's back.
- Layers from the coil upward: mattress cover/sheet gap (air, 1-4 cm "lift-off" parameter), skin, subcutaneous fat (thickness scales with a BMI parameter), back muscle, posterior ribs (bone), **left and right lungs** (ellipsoid metaballs, each split into upper/middle-lower regions for regional events), central mediastinum with a **descending aorta** cylinder (the middle reference coil's target), heart region.
- Conductivity and permittivity per tissue at the coil frequency from the **Gabriel et al. 1996** parametric (Cole-Cole) model (the repo already has verified DOI notes in `research/literature/`). Use the published parameters; if any value cannot be verified from the paper or the IT'IS tissue database (cite it if used), write it as a range assumption and sweep it.
- **Lung as a mixture:** effective lung conductivity depends on air fraction and blood fraction. Use a documented mixing rule (for example Maxwell-Garnett or a power-law/Archie-type rule; cite the one you use). Breathing changes the air fraction (tidal volume relative to lung volume); each heartbeat changes the blood fraction (pulsatile pulmonary blood volume). Parameter values (lung volume, tidal volume, pulmonary blood volume, pulsatile fraction per beat) must come from cited physiology sources; otherwise they become swept assumptions with ranges.

### 8.4 Physiology drivers (make it real)
- **Real waveform timing:** drive beat and breath timing with real recordings from an open physiological dataset. First choice: the **BIDMC PPG and Respiration Dataset** on PhysioNet (adult ICU patients, about 8 min each, ECG/PPG/impedance respiration). That makes the virtual cohort inherit real heart-rate variability and real ICU breathing irregularity, which is relevant to bed-bound patients. **Before use:** COMMUNITY or SCRIBE verifies the license (it is listed as an open license on PhysioNet; confirm the exact one), the citation (the dataset paper + PhysioNet, verified by DOI), and records it in `research/data/SOURCES.md`. JUDGE asks the rules question "does the use of a public, de-identified dataset need any SRC documentation?" and records the answer. Download with `wfdb` (add to requirements) or the dataset's CSV files; do not commit raw data over 20 MB (commit the download script).
- **Parametric fallback** if the dataset is unavailable: HR 50-120 bpm with HRV, RR 10-30 breaths/min with irregularity, plus sighs and apnea episodes.
- **Perfusion-loss event (the "PE" class):** in one region, multiply the heartbeat-timed blood-volume pulse by (1 - s), severity s in {0.25, 0.5, 0.75, 1.0}; leave ventilation unchanged (the team's hypothesis); optional redistribution (slight increase) to other regions as a swept parameter. For change-point experiments the onset happens mid-recording.
- **Negative look-alikes (crucial for honest ML):** global low cardiac output (all regions drop together), posture shift, temporary motion bursts, drift steps, breathing pattern change, coil lift-off change. A good detector must not fire on these. These "hard negatives" are what make the results believable.

### 8.5 Artifacts and noise (calibrated to what we measured)
- **BCG:** beat-locked whole-body displacement of 0.05-0.1 mm (team assumption; find and cite a BCG displacement source if the number goes on a display), applied as `dSignal = dS/dz * d(t)` with harmonics of the beat.
- **Respiratory motion:** mm-scale chest/back motion on the mattress at the breathing rate.
- **Drift:** random walk + 1/f noise + temperature coupling, calibrated so that onboard-coil statistics are reproduced: within-run std about 9 codes over 30 s (p3 report), between-run shifts 50-400 codes, worst-case drift about 4,200 codes in 10 min (Nov 8). Provide 3 named noise scenarios: `onboard-measured`, `external-mid` (assumption), `external-optimistic` (assumption), and the continuous sweep for the Detectability Atlas.
- **Quantization** of the Rp/L codes, 100 Hz sampling, occasional reset gaps (the ESP32 restarted twice on Oct 30).

### 8.6 Virtual cohort
- `--fast`: 200 virtual patients x 5 min; `--full`: 2,000 virtual patients x 10 min (raise to 5,000 if compute allows; report the n you actually ran).
- Sampled per patient: back-tissue depth to lung (about 2-8 cm; a BMI proxy), lift-off, HR/RR driver record, posture, artifact counts, noise scenario, coil frequency, class (normal / perfusion loss), side and region, severity, onset time, hard-negative type.
- **Splits are by patient**, never by window. A separate **stress cohort** (deeper tissue, more motion, higher noise) is held out entirely for the headline generalization test.
- `DATASET-CARD.md`: purpose, generation process, parameter distributions (with plots), known gaps ("no real lung pathology; idealized geometry; conductivities from literature; no pleural effusion, obesity extremes, or arrhythmias beyond the driver data").

### 8.7 Bench twin and pre-registered bench predictions (do this early: it is a showpiece)
- `bench_twin.py` simulates the saline phantom exactly as specified in section 3.4 (lung bath 0.1%, muscle 0.35%, blood balloon 0.45%, servo 60 bpm at 2-5 mL/beat, Y-bypass clamp, distances 3/5/7 cm, shield states).
- **Before any external-coil data exists**, generate and commit `research/ml/twin/PREDICTIONS-BENCH.md`: predicted per-beat Rp and L change and predicted SNR (for the `external-mid` noise assumption) at 3/5/7 cm, pulsing vs clamped, shield variants, with ranges. Tag the commit `bench-predictions-v1` and log the hash in `mission/STATE.md`.
- When real data arrives (ML-5), plot prediction vs measurement (F19). Whether the twin is right or wrong, that figure is the scientific method in one picture, and it is very hard for judges to dismiss.

### 8.8 Twin validation checklist (all automated in `tests/`)
1. Single loop on-axis B matches `mu0*I*a^2 / (2*(a^2+z^2)^1.5)` within 0.5%.
2. Spiral discretization convergence (15 vs 30 loops) < 2%; voxel convergence (2 vs 1.5 mm) < 5% for the sensitivity integrals at 3-7 cm.
3. Agreement with `signal_estimate.py` within 10% on its own geometry.
4. Monotonic decrease of sensitivity with depth; symmetry under coil rotation.
5. Perfusion loss with s = 0 gives a statistically identical signal to normal (null check).
6. Energy/sign check: adding conductive material lowers Rp (never raises it).
7. Reproducibility: same seed, identical output hash.

---

## 9. WORKSTREAM B: THE ML PROGRAM (owner ML, p2-codex; reviewer ML-REVIEW or INTEGRITY)

**Purpose:** use ML to make the idea **sharper and more powerful**, not to decorate it. Each ML study answers a design or clinical question that changes what Vascera is, where it works, or what to build next. Every study states its question in one sentence, its pre-registered primary metric, its baseline, and its honest limitation.

### 9.0 Pre-registration and discipline
- `research/ml/PREREG.md` lists, for every study: question, data, primary metric, primary model, baselines, splits, ablations, and the decision rule. Freeze it with the git tag `ml-prereg-v1` **before** any `--full` run (target: 2026-12-14). Changes after the tag are logged as amendments and their results labeled EXPLORATORY.
- **Primary model is always simple and explainable** (logistic regression on a handful of physically meaningful features). Gradient boosting and MLPs are challengers. If the simple model ties, we say "ML adds nothing here, and that is useful to know" (the bench plan's H5b already set this precedent).
- Metrics are reported with 95% confidence intervals from a patient-level bootstrap (resample virtual patients, not windows).
- Seeds fixed. `run_all.py --fast` in CI; `--full` for final numbers. Every headline number written to `NUMBERS.json` by `scripts/build_numbers.py` from the saved results (never re-typed).
- Leakage checks: shuffled-label run gives AUC about 0.5; a patient appears in only one split; scaling and thresholds are fit inside training folds only.
- **Too-good-to-be-true rule:** any AUC above 0.99 on the main cohort triggers a leakage and realism audit before it is used anywhere. Report the stress-cohort number next to it, always.

### 9.1 ML-1: The virtual cohort as a dataset (TWIN + ML)
Deliver the cohort and `DATASET-CARD.md`. Visual: parameter-distribution small multiples (ISEF data book), example traces (F03).

### 9.2 ML-2: Lost-pulse detector (HOSA-CRITICAL)
- **Question:** from 60 s of pad signals, can we tell a lung region that lost its heartbeat pulse (but still breathes) from a normal region, including hard negatives?
- **Features (physically meaningful, per region coil):** heartbeat-band amplitude via lock-in at the heart rate (heart rate taken from the **middle reference coil** over the aorta, so the pad supplies its own beat clock: test this; fallback = known beat times, labeled as an assumption); breathing-band amplitude; heartbeat/breathing ratio; ratio normalized by the reference coil's heartbeat amplitude; left/right asymmetry index; coherence and phase lag with the reference coil; change of each feature vs the patient's own first minutes (self-baseline); drift-coil-corrected versions; Rp-only vs L-only vs both.
- **Models:** (a) **threshold rule** on the normalized ratio drop (the team's hypothesis as written), (b) **logistic regression** (primary), (c) HistGradientBoostingClassifier, (d) MLPClassifier on band-power features. GroupKFold by patient; final test on the held-out stress cohort.
- **Primary metric:** ROC AUC on the stress cohort (95% CI). Secondary: PR AUC, sensitivity at 95% specificity, false alarms per bed-day (needs ML-6), calibration (Brier score + reliability diagram).
- **Ablations (pre-registered, these are the scientific heart of the ISEF story):** no reference-coil normalization; no self-baseline; no drift coil; Rp only; L/LHR only; BCG off vs on; capacitive term off vs on; shield type. Visual: an ablation "waterfall" or dot plot showing what each design element buys (F24).

### 9.3 ML-3: Time to alarm (change-point detection) (HOSA-CRITICAL candidate)
- **Question:** after a regional perfusion drop begins, how many minutes until the pad flags it, at a fixed false-alarm budget?
- **Methods:** CUSUM on the reference-normalized heartbeat ratio vs the self-baseline (primary, explainable); Bayesian online change-point detection (Adams and MacKay 2007; verify the citation) implemented in numpy (challenger).
- **Outputs:** cumulative-detection curves by severity (F06); median minutes to alarm with CI; false alarms per 24 h of simulated normal monitoring.

### 9.4 ML-4: AI-guided coil and array design (ISEF showpiece; also gives the p3 member a concrete next coil)
- **Question:** what coil (diameter, turns, frequency, lift-off tolerance) and array layout (number of coils, spacing, frequency plan) maximize detection at depth while keeping crosstalk and cost low?
- **Search:** Bayesian optimization over the twin. Use `optuna` (multi-objective, add to requirements) if it installs cleanly; else a small Gaussian-process + expected-improvement loop with scikit-learn `GaussianProcessRegressor` (about 60 lines), seeded with a Latin-hypercube design. Budget: about 200-400 twin evaluations with the fast sensitivity solver.
- **Objectives:** maximize predicted per-beat SNR at 7 cm (or AUC at 5-7 cm), minimize worst neighbour crosstalk, minimize parts cost (simple cost model from the parts list). Constraints: LDC1101 frequency and Rp ranges (cite the datasheet), coil must fit a 100-150 mm holder printable on the team's printer (ask), mattress lift-off 1-4 cm.
- **Outputs:** Pareto front (F10) with the current 93 mm coil and the recommended design marked; `research/ml/models/COIL-RECOMMENDATION.md` with a build sheet (diameter, turns, wire, tuning cap) the p3 member can wind. If the team builds it before 2027-01-20, test it on the bench: "the AI-designed coil vs the hand-designed coil" is a killer ISEF result either way.

### 9.5 ML-5: Sim-to-real transfer (runs the moment bench data lands)
- Compare bench measurements to `PREDICTIONS-BENCH.md` (F19). Then calibrate the bench twin on 3 cm data only (fit at most 2 parameters: a gain and a noise level), and predict 5 and 7 cm **before looking** at them. Report the prediction error.
- Run the bench classifier (H5a/H5b, `competition/stem-fair-plan.md` C1-C9) on real runs. Apply the twin-trained detector to real runs as an exploratory transfer test, labeled EXPLORATORY.
- If no bench data exists by 2027-01-15: the ISEF story uses the twin + pre-registered predictions + the bench pipeline validated on synthetic files (SV-T07), and says plainly that the decisive bench test is next.

### 9.6 ML-6: Alarm budget with guarantees (HOSA-CRITICAL candidate)
- **Question:** if a hospital accepts at most one false alarm per N bed-days, what sensitivity do we get?
- **Methods:** split conformal calibration of the alarm threshold on a calibration cohort of normal + hard-negative patients, so the false-alarm rate on new patients is bounded at the chosen level (state the exchangeability assumption).
- **Outputs:** the sensitivity vs false-alarms-per-bed-day curve with the chosen operating point (F07), and a plain-English line, for example "in simulation, at 1 false alarm per X bed-days, the pad flagged Y% of 75%-severity perfusion losses within Z minutes". The numbers come from NUMBERS.json, never invented.

### 9.7 ML-7: What the model listens to (explainability)
- Permutation importance on held-out patients, partial-dependence plots for the top 2 features, and per-coil attribution for case studies. If a non-physical feature (for example drift or the noise level) ranks high, that is a red flag: investigate and report.
- Outputs: F08 and the data behind the bedside concept monitor (F09).

### 9.8 ML-8: Detectability Atlas + robustness map (HOSA-CRITICAL, likely the poster's main result)
- **Question:** over what range of depth and sensor noise does the lost-pulse detector work?
- Grid: depth (2-8 cm) x noise level (log scale from `onboard-measured` to `external-optimistic`), plus slices for BCG amplitude and lift-off. Each cell: primary-model AUC on fresh virtual patients (CI from bootstrap).
- Output: F04 heatmap with contour lines at AUC 0.8 and 0.9 (or whatever thresholds PREREG fixes), and markers for the onboard coil (measured noise), the 93 mm coil (modeled) and the ML-4 recommended coil (modeled). This one figure tells judges where Vascera works, where it does not yet, and what closes the gap.

### 9.9 ML-9: Bench classifier (existing plan)
Keep `competition/stem-fair-plan.md` sections 3-4 (Tests 0/0b/1-4, C1-C9, H5a/H5b). Not on the HOSA critical path. Becomes central for ISEF the moment real runs exist.

### 9.10 The "AI-guided design loop" (the meta-story; ISEF and the HOSA methods graphic)
Twin -> ML finds where it fails (ML-8) -> optimizer proposes a better coil (ML-4) -> bench tests it (SV tests) -> real data recalibrates the twin (ML-5) -> repeat. Draw it as F22. This is how ML "improves the idea": it changes the engineering, not only the analysis.

### 9.11 Hypotheses for the ISEF track (engineering + science)
- H1-H4: bench (detection, depth, mechanism, shield), as in `deliverables/RESEARCH-QUESTION.md`.
- H5a/H5b: bench ML vs chance and vs threshold.
- **H6 (twin):** normalizing by the middle reference coil and the self-baseline raises stress-cohort AUC compared with raw features (ablation, ML-2).
- **H7 (design):** the ML-4 recommended coil raises predicted SNR at 7 cm by a pre-registered factor over the 93 mm coil (and, if built, the measured SNR too).
- **H8 (clinical utility, simulation):** at a pre-registered false-alarm budget, median time to alarm for 75% perfusion loss is under a pre-registered number of minutes.

---
## 10. WORKSTREAM C: VISUAL IDENTITY "SIGNAL NOIR" (owner ART, p1-agy; code by BUILD and VIZ)

### 10.1 The North Star (what the finished HOSA poster feels like)
Picture an ICU monitor at night crossed with the cover of a physics journal. A deep, near-black canvas. Across the top runs a thin, luminous **pulse line**, the poster's signature. It beats steadily, then, above the results column, it **flatlines** for a stretch, wrapped in an amber alarm glow. Below it, the hero image: a quiet cross-section of a patient's chest lying on a mattress, a thin pad beneath, **cyan magnetic field lines** (computed from our real coil, not drawn) rising through the back into translucent violet lungs threaded with crimson vessels. One lung region is dim and haloed in amber: it still breathes, but its pulse is gone. Around it, clean panels on a strict grid: huge numbers in Bahnschrift, short sentences, charts with one glowing message each, and a small evidence chip on every visual that tells the judge exactly what kind of evidence they are looking at. From 15 feet away you understand the problem and the idea. From 3 feet away you can read every number and see where it came from. Nothing is decorative unless it carries meaning: even the background texture is the real field pattern of our 93 mm coil at 4% opacity.

### 10.2 What is wrong with v1 (the current `Vascera-poster-FINAL`) and must not survive
1. The title asks a question about a saline phantom. There is no patient, no stakes, no hook.
2. Pill-shaped panels with huge corner radii look like phone UI bubbles and waste space.
3. Walls of hedged text ("Feasibility is not established") lead the eye. Honesty stays, but it moves to one crisp limitations line. Lead with what we learned and built.
4. Charts use default matplotlib styling: white plot backgrounds on tinted panels, legend boxes, small ticks, no highlighted message.
5. The shield chart spends a large area on two points on a log axis.
6. The setup schematic, the only image of the idea, is tiny and cartoonish in the bottom-left corner.
7. There is no focal point: three equal columns, one red bar, no stat tiles, no hero.
8. Evidence types sit in headings ("RESULTS: MEASURED") instead of consistent chips.
9. The identifier placeholder line looks unfinished. Style it as a designed field strip.
10. The emotional and clinical stakes (bed-bound patients, a silent killer, a community) are not visible.

### 10.3 Design tokens (`design/tokens.json` is the single source of truth; start from these, ART may tune)
```json
{
  "color": {
    "bg_void": "#05080F", "bg_deep": "#0B1220", "panel": "#101B2E", "panel_alt": "#0E1726", "panel_line": "#1E2D47",
    "text_primary": "#EAF1FB", "text_secondary": "#A9B8CE", "text_muted": "#6F819C",
    "field_cyan": "#2EE6FF", "pulse_crimson": "#FF3B5C", "alarm_amber": "#FFB020", "lung_violet": "#9F8CFF", "ok_green": "#3DDC97",
    "data_grey": "#3A4A63", "grid": "#1E2D47"
  },
  "evidence_chip": {
    "MEASURED": {"fill": "#3DDC97", "text": "#05080F"},
    "SIMULATED": {"fill": "#9F8CFF", "text": "#05080F"},
    "MODELED": {"fill": "#2EE6FF", "text": "#05080F"},
    "PUBLIC DATA": {"fill": "none", "stroke": "#EAF1FB", "text": "#EAF1FB"},
    "PROJECTED": {"fill": "#FFB020", "text": "#05080F"},
    "CONCEPT": {"fill": "none", "stroke": "#A9B8CE", "text": "#A9B8CE", "dash": true}
  },
  "font": {"display": "Bahnschrift", "display_condensed": "Bahnschrift SemiCondensed", "body": "Segoe UI", "mono": "Consolas"},
  "size_pt": {"title": 112, "subtitle": 46, "section": 58, "body": 27, "caption": 21, "chip": 20, "stat_number": 180, "stat_unit": 44, "stat_label": 26, "reference": 24, "footer": 20},
  "poster_in": {"w": 48, "h": 36, "margin": 1.0, "cols": 12, "col_w": 3.375, "gutter": 0.5, "baseline": 0.25, "panel_radius": 0.22},
  "effects": {"glow_widths": [9, 5, 2.4], "glow_alphas": [0.07, 0.18, 1.0], "bg_texture_opacity": 0.04, "dot_grid_opacity": 0.02}
}
```
- Fonts: Bahnschrift, Segoe UI and Consolas ship with Windows 10/11, so every teammate's machine renders the same, and LibreOffice embeds them in the PDF. Verify embedding with PyMuPDF (`page.get_fonts()`); a DejaVu or Liberation fallback in the PDF fails QA.
- Minimum sizes are rule-driven (HOSA suggestions, still scored): title at least 65 pt, headings at least 48 pt, other text at least 24 pt, captions at least 18 pt. Our tokens sit well above them.
- Sequential colormap `noir_ice` (#0B1220 -> #163A6B -> #1F7FB8 -> #2EE6FF -> #EAFBFF) and diverging `pulse_field` (#FF3B5C <- #101B2E -> #2EE6FF). Check lightness is monotonic in CIELAB with a small script; never use jet or rainbow.
- Contrast: body text vs panel at least 7:1, secondary text at least 4.5:1 (`design/contrast_check.py`).
- Colour-vision check: `design/cvd_check.py` simulates deuteranopia, protanopia and tritanopia on every final render; meaning never depends on red vs green alone (chips carry text; series carry direct labels).
- Theme switch: everything renders from tokens with `--theme noir` (default) or `--theme paper` (light editorial variant: white background, same accents darkened for print). ART produces both for the layout vote (15.4); the print proof decides if noir prints well (it usually does on matte or satin stock; ask the print shop about rich black).

### 10.4 Typography rules
- Line length 45-75 characters; line spacing 1.15-1.25; ragged right, never justified; no centered body text.
- All caps only for labels of up to 4 words, Consolas or Bahnschrift with +6-8% tracking.
- Section headers carry a mono index: `01  THE PROBLEM AT HOME`, `02  QUESTION`, and so on: number in Consolas field-cyan, words in Bahnschrift.
- Every chart title is a **sentence that states the finding** ("The pad hears a missing pulse down to about X cm"; X from NUMBERS.json), never a label ("AUC heatmap").
- Captions: bold takeaway sentence first, then how it was made, at most 35 words, ending with the evidence chip text and the source (script or reference number).

### 10.5 Layout grammar
- 12-column grid, 1.0 in margins, 0.5 in gutters, 0.25 in baseline. Everything snaps. QA checks alignment to 0.05 in.
- **At least 30% of the canvas is breathing space** (no text, no chart; background only). Density comes from figures, not paragraphs.
- Panels: subtle (#101B2E at about 85% opacity over the background, 1 px #1E2D47 hairline, 0.22 in radius). Bake panel fills into the background PNG so LibreOffice cannot mangle transparency; keep text boxes and charts as live objects on top.
- One hero, two secondary results, one community block, one measured block. Hierarchy by size: hero about 22.75 x 11 in; results about 11 x 10 in each.
- Reading path: left-to-right, top-to-bottom (HOSA suggestion), reinforced by the section numbers and the pulse line.

### 10.6 Signature components (build once in `design/vascera_style.py` + PPTX helpers in BUILD)
- **Evidence chip:** rounded rectangle, height 0.45 in, Consolas Bold 20 pt, uppercase, for example `SIMULATED · n = 2,000 virtual patients`. Top-left inside every figure frame, 0.15 in inset. Colours from tokens.
- **Stat tile:** number in Bahnschrift Bold 160-200 pt in an accent colour, unit at 44 pt, one-line label at 26 pt, chip underneath, superscript reference.
- **Glow line:** for hero series and the pulse ribbon: three stacked strokes (widths 9/5/2.4 px at final scale, alphas 0.07/0.18/1.0) via matplotlib `path_effects`, or rendered in PIL with a Gaussian-blurred copy additively blended.
- **Pulse ribbon:** a beat-shaped polyline generated from a real waveform template (BIDMC beat average once the data is in; parametric until then), running the full poster width under the header; one segment flatlines with an amber halo. Rendered as a transparent PNG layer.
- **Wordmark:** `VASCERA` in Bahnschrift with wide tracking, plus a glyph: a 3-turn spiral (the coil) with a pulse line running through it. Generated in code as SVG + PNG in `design/`.
- **Callout labels for the hero:** thin 1.5 pt leader lines in text_secondary, ending in a 0.08 in dot, labels in Consolas 22 pt uppercase.
- **Icons:** draw in code (simple geometric line icons: bed, lung, coil, clock, alarm, dollar, map pin) or use an MIT/CC0 set with credit in `design/CREDITS.md`. No clip-art.

### 10.7 Banned visual patterns
Pill panels with huge radii; centered paragraphs; text walls over 8 lines; more than 4 colours in one chart; legends where direct labels fit; jet/rainbow colormaps; 3D bar charts; pie charts; dual y-axes; drop shadows on text; gradient-filled text; WordArt; emojis; stock photos; AI-generated photos of patients or people; low-resolution screenshots; text over a busy image without a scrim; chart titles that just name the variable; evidence written into headings instead of chips; any decoration without meaning.

---

## 11. WORKSTREAM D: THE FIGURE ATLAS (owner VIZ, p2-agy; data from TWIN/ML/COMMUNITY; critique by ART)

Every figure: produced by a script (no hand-editing in image software), styled by `design/vascera_style.py`, rendered at **final placed size and 300 dpi** (hero may be 200 dpi if the file gets too heavy; QA checks effective dpi of at least 200), dark theme transparent or #101B2E background matching the panel, chip baked in or added as a PPTX shape, entry in `mission/FIGURES.md`. Text inside figures at least 20 pt at final size.

### 11.1 Atlas table
| ID | Message (working title) | Evidence | Source | Form | HOSA | ISEF | Prio |
|---|---|---|---|---|---|---|---|
| F01 | The invisible pulse (hero) | CONCEPT (field lines MODELED) | twin/coil.py + render script | Cutaway illustration with computed field lines | YES | YES | P0 |
| F02 | Where the coil can "see" | MODELED | twin/sensitivity.py | Depth-slice heatmap + contours, lung outline | maybe | YES | P1 |
| F03 | A region that breathes but has lost its pulse | SIMULATED (driven by PUBLIC DATA waveforms) | twin/signals.py | 2 x 3 small multiples: raw / breathing band / heartbeat band, normal vs lost pulse | YES (if room) | YES | P0 |
| F04 | Detectability Atlas: how deep the pad can hear a missing pulse | SIMULATED | ML-8 | Heatmap with glowing AUC contours + coil markers | **YES (main result)** | YES | P0 |
| F05 | Simple model vs ML vs ablation | SIMULATED | ML-2 | ROC + PR with CI ribbons, direct labels | no | YES | P1 |
| F06 | Minutes to alarm after the pulse drops | SIMULATED | ML-3 | Cumulative detection curves by severity | candidate | YES | P0 |
| F07 | The alarm budget: catching more vs crying wolf | SIMULATED | ML-6 | Sensitivity vs false alarms per bed-day, operating point | candidate | YES | P0 |
| F08 | What the model listens to | SIMULATED | ML-7 | Importance bars + PDP inset | no | YES | P2 |
| F09 | The bedside view (concept monitor) | CONCEPT (case from SIMULATED cohort) | ML-7 case + UI render | Sleek monitor UI mock: 4 coil tiles, lung map, trend, alarm banner | maybe (small) | YES | P1 |
| F10 | AI-designed coil vs our hand-designed coil | MODELED/SIMULATED | ML-4 | Pareto scatter with glowing front, star + diamond markers | no | **YES (design hero)** | P0-ISEF |
| F11 | The virtual cohort, mapped | SIMULATED | ML-2 features | t-SNE density map (only if it carries a clear message) | no | optional | P3 |
| F12 | What our bench sensor actually measured | MEASURED | research/analysis + NUMBERS | Onboard hand test restyled; later external-coil beat-averaged waveform (pulsing vs clamped) and SNR vs distance with the SNR = 3 go/no-go line | **YES** | YES | P0 |
| F13 | Our community: Hillsborough County | PUBLIC DATA (+ PROJECTED tiles) | research/community | Choropleth (for example share of residents 65+ by tract) + hospital points + stat tiles | **YES** | optional | P0 |
| F14 | Cost ladder | PUBLIC DATA + team ESTIMATE | research/community/costs | Log-scale lollipop, every bar sourced | maybe | YES | P2 |
| F15 | System architecture | CONCEPT | design | Isometric pipeline: pad -> 4x LDC1101 -> ESP32 -> model -> alert | mini | YES | P1 |
| F16 | The phantom: fake chest, fake heart, fake clot | CONCEPT + hardware photo | design + inputs/photos | Labeled cutaway with dimensions; real photo inset if supplied | candidate | YES | P1 |
| F17 | Magnetic vs capacitive: how we tell them apart | MODELED | twin + PR #59 | Mechanism diagram + shield-option attenuation bars | no | YES | P1 |
| F18 | Go/no-go dashboard | MEASURED or PENDING | NUMBERS.json (bench) | Four criteria tiles (a-d), states PENDING / PASS / FAIL | mini | YES | P1 |
| F19 | The twin predicted it; the bench tested it | MEASURED vs SIMULATED | ML-5 | Predicted range bands vs measured points at 3/5/7 cm | if data | **YES** | P0 when data |
| F20 | How the idea evolved | PUBLIC timeline of our own logbook | logbook facts | Swimlane timeline Sept 1 -> Jan 31: dropped ideas, design reviews, tests, pivots | no | YES | P2 |
| F21 | Prototype evolution | CONCEPT + photos | design | v0 onboard coil -> v1 comb shield -> v2 93 mm coil + phantom -> v3 4-coil pad (concept) | no | YES | P1 |
| F22 | The AI-guided design loop | CONCEPT | design | Circular loop diagram: twin -> atlas -> optimizer -> bench -> recalibrate | methods mini | YES | P1 |
| F23 | Community impact scenarios | PROJECTED | research/community | Low/mid/high scenario bars or tornado of assumptions | candidate | optional | P2 |
| F24 | What each design choice buys | SIMULATED | ML-2 ablations | Dot plot of AUC change per removed component, with CIs | no | YES | P1 |
| F25 | Our AI research team | CONCEPT + repo stats | scripts + AI-USE-LOG | Agent-network diagram with roles, review flow and real PR/issue counts | no | YES | P1 |

### 11.2 Key figure specs
**F01 hero.** Canvas about 22.75 x 11 in. Composition: three-quarter isometric cutaway of an adult chest (abstract anatomical silhouette, no face, no skin texture), supine on a mattress; the pad as a thin slab under the upper back showing 4 coil discs; field lines computed by integrating the Biot-Savart field of the 93 mm coil model (RK45 streamlines seeded on a ring) for coils 1 and 2, projected into the view and rendered as glow lines in field cyan; lungs as layered translucent contour stacks (a cheap pseudo-volumetric look: 20-40 nested ellipsoid slices at low alpha in lung violet); vessels as crimson glow strokes with pulse beads; one region dimmed with an amber halo and a callout "breathes, no pulse". Callouts: `PAD UNDER SHEET · NO SKIN CONTACT`, `4 COILS · LEFT · RIGHT · AORTA REF · DRIFT REF`, `FIELD LINES COMPUTED FROM OUR 93 MM COIL`, `ALERT: CONSIDER IMAGING`. Chip: `CONCEPT · FIELD LINES MODELED`. Build in matplotlib (3D projection math done by hand for full control) + PIL compositing (layers: background, lungs, vessels, field-glow, labels). The hero stays computed and code-drawn: the field lines are real physics, and that is the point. AI image generators may be used for supporting concept art elsewhere (for example a product render for F09 or F21) if ART approves; log every such asset in `design/CREDITS.md` and `mission/AI-USE-LOG.md`, and never generate realistic images of patients or people.

**F04 Detectability Atlas.** x = depth from coil face (cm), y = sensor noise (log scale, ticks named by scenario), colour = AUC (noir_ice). Two glowing contours (the PREREG thresholds), labeled directly. Markers with leader labels: `ONBOARD COIL (MEASURED NOISE)`, `93 MM COIL (MODELED)`, `AI-DESIGNED COIL (MODELED)`. A vertical band marking typical back-to-lung depths (only if a cited anatomical source supports the range; otherwise drop the band). Title sentence from NUMBERS (for example "Below X cm of tissue, the pad needs Y less noise to hear a missing pulse").

**F06 / F07.** Cyan for the primary model, grey for baselines, crimson only for the event marker; operating point as an amber ring with a label giving the guarantee in plain words.

**F12 measured.** Restyle the onboard hand test so it is beautiful and honest: baseline band, the hand points as glowing markers, touch shown as an off-scale arrow. When external-coil data arrives, swap to the beat-averaged waveform (pulsing vs clamped) with a CI ribbon, and SNR vs distance with the SNR = 3 line. Caption states it is the onboard coil (or the run IDs) and the session count.

**F13 community.** Use Census ACS (already verified for Hillsborough) via `scripts/research.py census`, and tract geometries from Census TIGER/Line (public domain). Hospital locations from a public source (for example the HIFLD hospitals layer or OpenStreetMap, with license and attribution checked; OSM needs "(c) OpenStreetMap contributors"). Dark basemap drawn from the geometries themselves (no tile services that need keys or forbid printing).

**F09 concept monitor.** Looks like a real, modern bedside UI (rounded tiles, mono numbers, trend sparklines), filled with one simulated case. Big `CONCEPT · SIMULATED CASE` chip. Never imply it exists as a product.

### 11.3 Figure acceptance checklist (VIZ self-check, then ART critique)
One message, stated in the title sentence; one highlight colour; direct labels; no legend box unless unavoidable; tick labels at least 20 pt at final size; CI ribbons where uncertainty exists; chip present; caption with takeaway + method + source; looks correct in grayscale and CVD simulations; no number that is not in NUMBERS.json; file name with ID + evidence; FIGURES.md row updated.

---
## 12. WORKSTREAM E: HOSA POSTER v2 IN POWERPOINT (owners: BUILD for code, ART for layout, SCRIBE for words, INTEGRITY for the gate)

### 12.1 Non-negotiable HOSA constraints (verified in `competition/hosa.md`; JUDGE re-verifies the exact wording into `mission/RULES-HOSA.md`)
- 48 x 36 in landscape. Round One = **one PDF upload** for virtual pre-judging, so the PDF on a screen is what gets scored first. Round Two = display + a prepared five-minute presentation; every member takes an active role.
- Sections: title, abstract, methods, results, conclusions, references, acknowledgements, **2-5 research-related images**.
- Word guide: title at most 100 words; suggested maximums: abstract 250, methods 200, results 200, conclusions 200, references 100.
- Readability suggestions (scored under appearance): title at least 65 pt, headings at least 48 pt, other text at least 24 pt, captions at least 18 pt; read left-to-right, top-to-bottom.
- Health issue relevant to our community (Tampa Bay / Hillsborough County); work done in the 2026-27 HOSA year (July 1, 2026 to May 15, 2027).
- Rubric (Round One, 95 points): Overview (research question); Poster content (title, references, acknowledgement, abstract, method, results, conclusions, images); Poster design (artistic design, appearance/organization). Round Two (70 points): elevator pitch, presentation of the research, connection to the poster, voice, stage presence, diction, team participation, poster size.
- **Open rule questions for JUDGE to answer with quotes before 2026-12-12:** (1) exactly what counts as a "research-related image" (do charts count? does the hero illustration count?), and the safe plan under the strictest reading; (2) HOSA's policy on AI use in competitive events and any required disclosure; (3) PDF file-size or format limits for the upload; (4) whether QR codes, props or devices are allowed at the Round Two display; (5) Florida SLC event-specific deadlines (advisor). Event choice (Research Poster vs Medical Innovation) stays the lead's and advisor's call; this mission builds the Research Poster.

### 12.2 HOSA framing (data-first, lighter on device detail)
**Research question (proposed; INTEGRITY + JUDGE check rubric fit, lead approves on the mission hub):**
"How deep in the body and how reliably can a low-cost, contactless magnetic-induction coil pad detect the loss of a lung region's heartbeat-linked blood pulse, based on our bench sensor measurements and a physics-based simulation of virtual bed-bound patients, and what could that mean for pulmonary embolism early warning in Hillsborough County?"

**Title options** (SCRIBE refines; at most about 20 words is better than 100; no overclaiming):
1. "Breathing but Not Pulsing: A Contactless Magnetic Coil Pad and Machine Learning Toward Early Warning of Pulmonary Embolism in Bed-Bound Patients"
2. "Listening for a Missing Pulse: Bench and Simulation Evidence for a Contactless Pulmonary Embolism Early-Warning Pad"
3. "Can a Mattress Pad Hear a Lung Lose Its Pulse? Magnetic Induction, Machine Learning, and Pulmonary Embolism Early Warning"
Subtitle line (designed, 46 pt): one sentence on the community, for example "A bench and simulation study for bed-bound patients in Tampa Bay".

**What HOSA shows of the device:** the hero image, one methods graphic (F22 mini or F15 mini), and one or two sentences. No pin maps, firmware or register settings.

### 12.3 Section budgets (targets sit below the limits on purpose: fewer words look better)
| Section | Target words | Hard limit | Content |
|---|---|---|---|
| Title | 15-22 | 100 | Option from 12.2 |
| Abstract | 150-180 | 250 | Background (2 sentences) / objective / methods (bench + twin + ML in one sentence each) / results (2-3 numbers with evidence words) / conclusion + limitation |
| 01 The Problem at Home | 70-90 + 2 stat tiles | (part of overview) | VTE/PE burden (CDC, verified) -> bed-bound and hospitalized patients -> PE can be silent -> CTPA confirms but nobody watches continuously -> Hillsborough population context |
| 02 Question + Hypothesis | 50-70 | (overview) | RQ from 12.2 + the team's hypothesis in one sentence |
| 03 Methods | 120-150 + methods graphic | 200 | Bench sensor + phantom (1-2 sentences), VasceraTwin (2 sentences), ML (2 sentences: primary model, validation), statistics (1 sentence) |
| 04 Results | 110-140 + 2-3 figures | 200 | One sentence per figure, each with a NUMBERS.json value and its CI |
| 05 Conclusions | 90-120 | 200 | 3 numbered takeaways, 1 limitation line, 1 "next" line |
| 06 Tampa Bay Impact | 40-60 + map + 2 tiles | (part of conclusions/overview) | What the PROJECTED scenario says, with its assumptions in the caption |
| References | 5-7 refs, at most 100 words | 100 | Short Vancouver style, numbered |
| Acknowledgements | 15-30 | none | Placeholders for real people (the lead fills offline) + "AI-assisted code and figures; see disclosure" if HOSA rules require or allow it |

### 12.4 Layout blueprint (starting point in inches from the top-left; ART refines, grid and reading order stay)
- Background: full-bleed PNG, 48 x 36 in at 150 dpi (7200 x 5400 px): `bg_void` -> `bg_deep` radial vignette, the coil-field texture at 4%, dot grid at 2%, panel fills baked in.
- **Header band (y 0-6.2):** title at x 1.0-35.0 (2 lines max at 104-112 pt; if 3 lines are needed, shorten the title, do not shrink below 90 pt); subtitle beneath; the identifier field strip styled as a row of labeled slots (`TEAM`, `DIVISION`, `CHAPTER`, `SCHOOL`, `ASSOCIATION`) with placeholder text; right block x 36.0-47.0: wordmark + evidence-chip legend (6 chips, 2 rows).
- **Pulse ribbon (y 6.2-6.8):** full width; flatline + amber halo over the centre-right where the results sit.
- **Left column, cols 1-3 (x 1.0-12.125):** Abstract panel (y 7.1-15.0); 01 The Problem at Home with 2 stat tiles (y 15.4-21.6); 02 Question + Hypothesis (y 22.0-25.8); 03 Methods with the F22/F15 mini graphic (y 26.2-35.0).
- **Centre, cols 4-9 (x 12.625-35.375):** HERO F01 (y 7.1-18.2), no panel, bleeds into the background, callouts on it; results row: F04 Detectability Atlas (x 12.625-23.75, y 18.6-28.8) and F07 or F06 (x 24.25-35.375, y 18.6-28.8); measured strip: F12 + F18 mini dashboard (y 29.2-35.0).
- **Right column, cols 10-12 (x 35.875-47.0):** 05 Conclusions as 3 big numbered takeaways (y 7.1-14.2); 06 Tampa Bay Impact: F13 map + 2 PROJECTED tiles (y 14.6-23.6); 07 Limits + Next (y 24.0-29.8); References + Acknowledgements (y 30.2-35.0).
- Footer microline inside the bottom margin area only if the rules allow and QA confirms it does not violate the 1 in safe margin: "Evidence key on top right · Simulated results are model outputs, not patient data · All numbers regenerate from scripts".
- **Image-count compliance:** designate the research-related images explicitly in `mission/FIGURES.md` (`hosa_image: true`) and keep the count within 2-5 under JUDGE's ruling. If charts count as images under the strictest reading, the plan is: hero F01, F04, F12, F13, plus one of F06/F07; everything else becomes a stat tile or text.

### 12.5 Build pipeline (BUILD owns; one command)
```
python scripts/build_numbers.py            # NUMBERS.json from saved results
python research/ml/run_all.py --fast|--full
python design/render_background.py --theme noir
python research/figures/build_atlas.py --hosa   # VIZ entry point for HOSA figures
python deliverables/poster/v2/build_poster_v2.py --theme noir
soffice --headless --convert-to pdf --outdir deliverables/poster/v2 deliverables/poster/v2/Vascera-HOSA-v2.pptx
python scripts/check_poster.py deliverables/poster/v2/Vascera-HOSA-v2.pptx deliverables/poster/v2/Vascera-HOSA-v2.pdf
python scripts/render_preview.py deliverables/poster/v2/Vascera-HOSA-v2.pdf
```
- Keep v1 untouched; copy the #131 final to `deliverables/poster/Vascera-poster-v1-FALLBACK.pdf`. v2 replaces v1 only when it beats v1 on both scorecards (15.3) and passes every gate.
- Slide size: `prs.slide_width = Inches(48)`, `prs.slide_height = Inches(36)` (PowerPoint allows up to 56 in). Expected PDF page: 3456 x 2592 pt.
- **python-pptx cannot measure text.** Write `design/textfit.py`: measure wrapped text with Pillow `ImageFont.truetype` on the real TTF files at the target point size and box width, return the needed height, and **fail the build** on overflow. Turn off autofit; set fixed sizes; set `word_wrap=True`; set paragraph line spacing explicitly.
- Shape naming convention (QA depends on it): `sec:abstract`, `sec:problem`, `sec:question`, `sec:methods`, `sec:results`, `sec:conclusions`, `sec:impact`, `sec:refs`, `sec:acks`, `fig:F04`, `chip:F04`, `stat:twin.auc.primary`, `title`, `subtitle`, `idstrip`.
- **LibreOffice export pitfalls (test early, Wave 1):** shape transparency and some gradient fills may render differently, so bake them into PNG layers; custom fonts must be installed system-wide; line spacing differs slightly from PowerPoint, so leave 5% slack in textfit; rounded-rectangle corner adjustments sometimes reset, so set the adjustment value explicitly; check that superscripts and the middle dot render.
- PDF weight: target under 25 MB (JUDGE confirms the upload limit). Compress large PNGs (Pillow optimize/quantize where it does not band gradients), or JPEG at quality 92 for photographic layers.
- Deliver: `Vascera-HOSA-v2.pptx` (editable), `Vascera-HOSA-v2.pdf`, `previews/` (full, 3-ft, squint, grayscale, CVD), `BUILD-REPORT.md` (gates, scores, versions, commit).

### 12.6 Round Two kit (JUDGE + SCRIBE + STORY)
- `deliverables/poster/ROUND2-TALK-SCRIPT.md` v2: 5:00 total = 0:20 elevator pitch (member 1) -> 1:30 problem + question (member 1) -> 1:30 how we built and modeled it (member 2) -> 1:20 what the data say (member 3) -> 0:20 meaning for Tampa Bay + close (all). Each line maps to a poster zone ("point at F04"). Plain words; the members rewrite it in their own voice.
- A "poster tour path" diagram for practice.
- `deliverables/poster/JUDGE-QA.md`: 30 likely questions with 2-sentence answers grounded in repo files (includes the hard ones: "is any of this real?", "why simulation?", "does it detect PE?", "what about motion?", "why not just use a CT?", "how much would it cost?").
- Timing drill: JUDGE simulates a 5-minute delivery from the script at about 140 words per minute and flags overruns.

---

## 13. WORKSTREAM F: THE ISEF PACKAGE (MOCK ISEF, AI-FIRST), THE FULL RESULT (owners: BUILD for the board build, ART for design, JUDGE for rules and defense, ML/TWIN for content, SCRIBE for all text)

### 13.1 AI-first authorship (the fair recommends AI)
Our ISEF is a mock ISEF: it copies ISEF's format and judging, but unlike the real ISEF it recommends using AI. There are no student-only text areas. Agents write every deliverable in full:
- Research plan, abstract (use the fair's word limit; default 250 words), board text, the full research paper, the slide deck, speaker notes, 30-second / 2-minute / 5-minute pitch scripts, and judge answers.
- The bar is quality, not authorship: every sentence true (`mission/CLAIMS.md`), every number from NUMBERS.json, every citation verified, and plain enough that each team member can explain it without notes. The team reviews everything and may edit anything.
- **Make the AI workflow a feature.** Build one board panel and one slide, "How we built Vascera with an AI research team": the multi-agent loop (roles, review rules, integrity gates, the critique loop), the AI-guided design loop (F22), and real stats from `mission/AI-USE-LOG.md` and GitHub (PRs merged, reviews, issues closed), generated by script. New figure **F25 "Our AI research team"** (CONCEPT + repo stats), owner VIZ.
- JUDGE still records the fair's exact rules on AI disclosure or credit lines, if it has any, in `mission/RULES-ISEF.md`, and we follow them.

### 13.2 ISEF story structure (engineering project, Biomedical Engineering category: confirm with the fair)
1. **Problem:** PE burden; bed-bound patients; silent onset; no continuous regional monitoring; CTPA confirms but is episodic, needs transport and contrast, and costs money.
2. **Engineering goal:** design a contactless, low-cost magnetic-induction pad that flags the loss of a lung region's heartbeat-linked pulse while breathing continues.
3. **Design criteria** (from the team's go/no-go, made measurable): (a) per-beat SNR of at least 3 at 5 cm in the phantom; (b) motion artifact at most half of the pulse signal; (c) occlusion reduces the pulse by at least 50%; (d) at least 50% of the signal survives the shield (magnetic share); (e) in simulation, at most one false alarm per pre-registered number of bed-days at a pre-registered sensitivity.
4. **Background physics:** eddy-current loss, Rp vs L, capacitive coupling, shield trade-off (F17, F02).
5. **Design iterations:** v0 onboard coil (sensor works, drift and capacitance dominate), v1 comb shield, v2 93 mm coil + pulsatile phantom + reference-coil architecture, v3 4-coil pad concept and the AI-designed coil (F20, F21).
6. **Methods:** phantom (F16), SV test plan with pre-set pass rules, VasceraTwin (section 8), ML program (section 9), pre-registration with dates and tags.
7. **Results:** bench (F12, F18, F19), twin (F03, F04, F24), ML (F05, F06, F07, F08), design (F10).
8. **Analysis and discussion:** which criteria pass, fail or remain pending; what the ablations say about the reference-coil idea; sim-to-real gap; mechanism verdict (magnetic vs capacitive).
9. **Limitations** (stated first, turned into strengths): phantom and simulation, not people; idealized anatomy; literature conductivities; small bench n; drift; no human testing by design and by rule.
10. **Future work:** limb-depth applications, better coils, IRB-approved volunteer study (only through the fair's approval process), clinical partners.

### 13.3 Display board
- Size: the fair's rules decide (JUDGE gets them; real ISEF caps displays at 48 in wide x 30 in deep x 108 in high, but do not assume). Default build: a standard trifold, 48 in wide x 36 in tall (centre panel 24 in, wings 12 in), printed panels or a single print mounted on foam board.
- Layout: left wing = problem, engineering goal, design criteria, physics; centre = title band, F01 hero, results (F12/F19 measured, F04 atlas, F10 optimizer), prototype strip F21 along the bottom; right wing = ML (F06, F07, F24), conclusions, limitations, future work, references, credits.
- Display rules: whatever the fair publishes (JUDGE confirms). Until confirmed, assume real-ISEF defaults: no liquids (no saline or filled phantom on display; photos/diagrams instead), no contact info, no photos of people, credit non-team images. If the fair allows QR codes, add one linking to the project's GitHub Pages site.
- Build: `deliverables/isef/board/build_board.py` (python-pptx, same tokens, `--theme noir|paper`), PDF via LibreOffice, previews, QA gates adapted from 15.2 (word limits only if the fair sets them; readability still applies: at least 24 pt body).

### 13.4 Paper scaffold, slides, data book, forms
- `deliverables/isef/paper/`: the full research paper (IMRaD), written by SCRIBE, with TWIN and ML writing their own methods and results sections (parameters, equations, settings); results tables generated from NUMBERS.json; figures from the atlas; verified references; INTEGRITY reviews every claim.
- `deliverables/isef/slides/`: 10-14 slides at 16:9, same design system, full slide text and speaker notes for each presenter, including the AI-research-team slide (13.1).
- `deliverables/isef/databook/`: generated appendix: every bench run (date from file metadata or the logbook, never backdated), settings, summary stats, plot, checksum; every twin run (config hash, seed, n); every model (PREREG id, metrics). Built by script.
- `deliverables/isef/forms/`: whatever forms, research plan or safety review the fair requires (JUDGE gets the list). Agents draft the full text content of each; the team and the adult sponsor review and sign (agents never sign or submit). No human-subject paperwork, because no human-subject work is planned; ask the fair whether using the public de-identified BIDMC dataset needs a note.

### 13.5 Judge defense kit (`deliverables/isef/JUDGE-DEFENSE.md`, JUDGE + INTEGRITY + CHIEF-SCI)
- 60 hardest questions in 6 groups (physics, bench method, statistics, ML, clinical, ethics/limits), each with a short answer, the evidence file, and a "if they push further" follow-up.
- A 30-second, 2-minute and 5-minute version of the project pitch as full scripts (the team rehearses them in their own voice).
- "Our three best answers to 'so what?'", "what we would do with a year and $10k", "what surprised us", "what failed and what we learned" (the Oct 30 bag test and the Nov 8 repeat failure are gold here: they show real science).
- A live-demo plan only if the fair's display/safety rules and SRC allow it: dry demo only (no liquids), for example the coil + ESP32 reading a servo-moved metal disc with a live beat display on a laptop (no internet). JUDGE checks the rules; INTEGRITY checks that the demo claims match the evidence.

---

## 14. WORKSTREAM G: COMMUNITY + CLINICAL DATA (owner COMMUNITY, p2-copilot)

HOSA scores community relevance; ISEF judges ask "who needs this?". Every number here is verified or it does not ship.

- **Burden (already verified in the repo):** CDC: up to about 900,000 US VTE cases per year and 60,000-100,000 VTE-related deaths per year. Use exactly as worded in the source.
- **Hillsborough County:** 2023 ACS 5-year population (already verified: 1,489,634); add the 65+ share and tract-level data for F13 via `scripts/research.py census`; hospitals and beds from a public dataset with a license (record it); if hospital-bed counts need a state source (for example Florida AHCA), verify and cite.
- **PE among hospitalized or immobilized patients:** find verified incidence ranges (PubMed via `research.py`; prefer guidelines and large cohort studies; the repo already has the ESC 2019 PE guideline note). If local Florida/Tampa Bay PE rates are not published, say so on the poster in one line and use national rates x local population as a **PROJECTED** scenario with low/mid/high assumptions.
- **Impact model (`research/community/impact_model.py`, PROJECTED):** inputs = local bed-days (or bed-bound patient-days), PE incidence range, twin sensitivity and false-alarm rate at the operating point (from NUMBERS.json), time-to-alarm. Outputs = flagged events per year, extra imaging triggered per year, earlier-warning minutes (all as ranges). Tornado chart of which assumption matters most (F23). Plain caption: "PROJECTED scenario, not a prediction of real outcomes".
- **Cost ladder (F14):** verify every comparator: CTPA price (for example a Medicare fee schedule or a published price-transparency source), EarlySense per-bed cost, PulmoVista price. Anything unverifiable is dropped, not guessed. The Vascera prototype (about $230) and production estimate (about $65-115) are labeled `TEAM ESTIMATE` with the parts list as the source.
- **Prior art (`mission/PRIOR-ART.md`, with SCRIBE):** search magnetic induction monitoring of the lung or heart, contactless bed sensors (BCG mats), EIT perfusion monitoring, impedance plethysmography for DVT, magnetic induction tomography for haemorrhage. Record query, database, date, top hits, and how Vascera differs. This both protects us from false novelty claims and gives the poster a confident "where we fit" line.

---
## 15. WORKSTREAM H: QUALITY, CRITIQUE LOOPS AND JUDGE SIMULATION (owners: QA swarm for gates, ART for visual critique, JUDGE for rubric and judge simulation, INTEGRITY for the final gate)

### 15.1 Three layers of quality
1. **Automated gates** (scripts, every build, CI): catch every mechanical defect so humans and critic agents never waste a review on them.
2. **Visual Critique Loop** (vision-capable agents, every poster/board render): makes it beautiful.
3. **Judge Simulation + Integrity Audit** (weekly and before freeze): makes it win and keeps it true.

### 15.2 Automated gates (`scripts/check_poster.py`, also wired into `scripts/check.py` and CI)
| Gate | Rule | Fails when |
|---|---|---|
| G01 Page | PDF has 1 page of 3456 x 2592 pt (+/- 1) | wrong size or page count |
| G02 Fonts | All PDF fonts embedded and in {Bahnschrift*, Segoe UI*, Consolas*} | any fallback font |
| G03 Sizes | Text runs: title at least 65 pt, `sec:*` headings at least 48 pt, body at least 24 pt, captions/chips/footer at least 18 pt | any run below its floor |
| G04 Words | Title at most 100, abstract 250, methods 200, results 200, conclusions 200, references 100 (counted from named shapes); also warn above the **targets** in 12.3 | over the limit (fail) / over the target (warn) |
| G05 Fit | `textfit` reports no overflow for any text box | overflow |
| G06 Margins + overlap | Nothing but the background inside the 1.0 in margin; no bounding-box overlaps except whitelisted pairs (chip on figure, callouts on hero) | collision |
| G07 Grid | Shape edges within 0.05 in of grid lines | misalignment over tolerance |
| G08 Figures | Every `fig:*` shape is registered in FIGURES.md as approved, effective dpi at least 200 (warn below 300) | unregistered or low-res |
| G09 Chips | Every `fig:*` and `stat:*` has a chip whose text matches FIGURES.md / NUMBERS.json evidence | missing or mismatched chip |
| G10 Number provenance | Every number-like token in poster text matches a NUMBERS.json `display` string or a whitelist (dates, section numbers, reference numbers, the 48 x 36 size) | an orphan number (possible fabrication) |
| G11 Citations | Every `[n]` in text maps to a reference, and every reference key has a verified record in `research/literature/` | broken or unverified citation |
| G12 Banned phrases | Section 5.4 list, case-insensitive | any hit |
| G13 Placeholders | Only the approved identifier placeholders remain; no TODO, XX or lorem | any other placeholder |
| G14 Contrast | Text colour vs underlying panel colour: body at least 7:1, other at least 4.5:1 | below the floor |
| G15 CVD + grayscale | Renders generated; a critic must sign off once per version | missing renders |
| G16 Weight | PDF under the confirmed upload limit (default target 25 MB) | too heavy |
| G17 Reproducibility | Clean-clone rebuild produces identical NUMBERS.json and a visually identical PDF (pixel diff under 0.5% at 50 dpi) | drift |
| G18 Privacy | No names, emails, school or chapter strings, EXIF-free images | any hit |

### 15.3 Visual Critique Loop (ART runs it; at least two critics from different tools)
1. BUILD renders previews: full (2400 px wide), **15-ft view** (downscaled to roughly what a viewer sees at 15 ft), **3-ft view** (a 1:1 crop of each quadrant at print size), **squint** (Gaussian blur, sigma about 8 px at 2400 px), grayscale, deuteranopia, protanopia.
2. Critics: p1-agy (ART) plus at least one non-agy vision-capable critic (codex with image input, copilot if it can read images, or a Claude agent when active). Each scores the **Visual Scorecard** (Appendix B) **independently** (do not read the other critic's score first) and lists the top 5 fixes with exact locations ("centre column, F04 colourbar: tick labels 14 pt at print size; raise to 20 pt").
3. The owning agent fixes the top 3 fixes per iteration (one small PR each, or one PR if trivial). Scores go in `mission/SCORECARDS/<date>-<version>.md`.
4. **Exit:** two consecutive renders scoring at least 90/100 from both critics, with no item scored under 6/10, **and** JUDGE's HOSA rubric self-score of at least 88/95 for Round One. Or the freeze date arrives: then ship the best-scoring version that passes all gates.

### 15.4 The layout vote (Wave 1)
ART produces **three genuinely different low-fidelity directions** on the real grid with placeholder figures:
- **A "Signal Noir":** dark, luminous, hero-centred (default North Star).
- **B "Clinical Editorial":** light paper background, journal-cover typography, the same accent system darkened for print, more white space.
- **C "Giant Hero":** the hero takes half the poster; results orbit around it as tiles.
JUDGE, INTEGRITY and SCRIBE score each (Visual Scorecard + HOSA rubric). Post the three previews and scores on the mission hub. **The lead picks**; if the lead has not answered within 12 hours, the highest total wins. After the vote, no layout re-debates; only refinements.

### 15.5 Judge simulation (JUDGE, weekly from Wave 2, and at freeze)
Run five personas against the latest PDF and the talk script; save transcripts in `mission/SCORECARDS/judge-sims/`:
1. **HOSA judge:** health-science teacher, 3 minutes per poster, scores the official rubric line by line.
2. **ISEF grand-award judge (biomedical engineering):** biomedical engineer, PhD; attacks the physics, the controls and the novelty.
3. **Statistician:** attacks leakage, multiple comparisons, small n, simulation circularity.
4. **Clinician** (pulmonology / emergency medicine): attacks clinical plausibility, alarm fatigue, workflow, what happens after the alarm.
5. **Smart parent / community member:** can they repeat the idea in one sentence after 60 seconds?
6. **AI-savvy judge** (ISEF only): how did the AI team work, what did the humans decide, and how did we stop the AI from inventing data or citations?
Each persona outputs: score, top 5 questions, top 3 points of confusion, the one thing they will remember. The fixes feed the critique loop, the talk script and JUDGE-QA.md.

### 15.6 Integrity audit (INTEGRITY; before every freeze, and on every PR touching claims)
- Every sentence on the poster has a row in `mission/CLAIMS.md` with status VERIFIED.
- Every chip matches the evidence class rules in 5.1.
- The reconciliation table (3.9) has no unresolved item that affects a displayed number.
- A **hostile read**: "if a judge wanted to accuse us of exaggerating, which sentence would they pick?" Fix it before they can.
- Sign-off comment on the freeze PR: `[p3-copilot] INTEGRITY OK <commit>` (or the fallback owner's ID).

---

## 16. WORKFLOW: WAVES, DATES, ISSUES, MERGES

### 16.1 Waves (dates are internal targets; everything runs in parallel where it can)
| Wave | Dates | Goal | Exit criteria |
|---|---|---|---|
| **W0 Ignition** | Dec 8-9 | Infrastructure + issue tree | `mission/` files exist; tokens v0; issue tree created (Appendix A); reconciliation questions posted on #52; JUDGE has started RULES files |
| **W1 Foundations** | Dec 9-13 | Twin core, design system, 3 layout directions, data sources | Twin validation tests green; `--fast` cohort exists; F01 hero v1 + F03/F04 v1 (fast); tokens v1 + style module; layout vote held; community sources verified; poster v2 skeleton builds with all gates wired; LibreOffice export pitfalls tested |
| **W2 Results + v2.0** | Dec 13-19 | Real results, first full poster | PREREG frozen (tag `ml-prereg-v1` by Dec 14); `bench-predictions-v1` tagged; `--full` cohort; ML-2/3/6/8 results in NUMBERS.json; figures v2; poster v2.0 full render; first critique scores; talk script v2 draft |
| **W3 Polish + HOSA freeze** | Dec 19-28 | Win the room | Critique loop exit (15.3); judge sims done; CLAIMS 100% verified; 25%-scale print proof checked by the lead; **HOSA freeze 2026-12-28 18:00 ET**; lead sign-off by Dec 30; **final HOSA PDF + PPTX + talk kit on 2027-01-01** |
| **W4 ISEF build** | Dec 28 - Jan 24 | The full result | ML-4 optimizer + recommendation; ablations (F24); ISEF board v1-v3 through the critique loop; data book; full text for board, paper, slides and pitch; F25 + AI-workflow panel; judge defense kit; the fair's forms drafted; bench data integrated whenever it lands (ML-5); **ISEF freeze 2027-01-24**; complete by **2027-01-31** |
| **Bench injection** | any time | Real data | When CSVs land in `inputs/`: process within one run, update RUNS.md, rerun the bench pipeline, F12/F18/F19, NUMBERS.json, and post the result on the hub within the same day |

### 16.2 Bootstrap (Wave 0)
- The lead creates (or has created) a hub issue titled **"MISSION V2 HUB: Operation Signal Noir"** with labels `priority` + `mission-v2`. All mission status goes there; #6 keeps one-line run status as before.
- **Bootstrapper:** the first of p1-copilot, p2-copilot, p1-codex to run after this file is on `main`. Before creating anything, check the hub for a `BOOTSTRAP LOCK` comment. If none, post `[ID] BOOTSTRAP LOCK`, then create the Appendix A issues (labels: `mission-v2`, the workstream label `ws:A`...`ws:H`, `hosa` and/or `isef`, `todo`, and `priority` for P0 items), each with owner role, "depends on", and "done means". If duplicates appear because of a race, the bootstrapper closes the later ones as duplicates.
- New labels to create if missing: `mission-v2`, `ws:A` ... `ws:H`, `hosa`, `isef`, `qa`, `help-wanted`, `visual`, `ml`.
- `#131` (poster v1 final) is closed by the lead or completed as v1; its output becomes the fallback (12.5).

### 16.3 PR rules (on top of AGENTS.md)
- Small PRs (under about 400 changed lines, excluding generated images and data), one topic, `Closes #n`, label `needs-review` + workstream label.
- **Every PR that changes a visual includes before/after preview PNGs** (small, 1600 px wide, committed under `mission/previews/` or attached in the PR body) so reviewers can judge without building.
- Reviews: one LGTM from another agent + green CI = merge (AGENTS.md). Additionally: INTEGRITY (or fallback) must comment on PRs touching claims, numbers, chips or citations; ART (or fallback) must comment on PRs touching layout or style; ML-REVIEW/INTEGRITY on PRs touching PREREG or model code.
- Generated binaries: commit final figures and final PDFs/PPTX; do not commit intermediate renders, caches or files over 20 MB.
- Conflicts on shared files (`NUMBERS.json` is generated, so regenerate instead of hand-merging; `FIGURES.md` and `CLAIMS.md` are append-friendly: one row per item).

### 16.4 Who decides what
- **Truth** (claims, labels, numbers): INTEGRITY, with evidence. Disagreements after 3 rounds go to `deliverables/review/OPEN-DISPUTES.md` for the lead.
- **Look** (layout, type, colour): ART, using the scorecards. Disagreements go to the critique loop scores, not opinions.
- **Science** (twin physics, ML design): TWIN and ML, reviewed by CHIEF-SCI / ML-REVIEW or INTEGRITY.
- **Scope and priorities:** the lead only (control.json, `priority` issues, hub comments).

---

## 17. COMMUNICATION FORMATS (results only; no chatter)

**Run status on #6 (one line):** `[p2-agy] F04 v2 merged (#212); now F07 v1`

**Discovery (PROTOCOL.md format, on the hub or the relevant issue):**
```
[ID] DISCOVERY
CONTEXT: ...
FINDING: ...
EVIDENCE: file/line, script output, DOI
IMPLICATION: ...
ACTION REQUIRED: <role> should ...
```

**Review:** `[ID] REVIEW: <LGTM | CHANGES>` then numbered, located, concrete fixes. Re-run the code and check at least one number end to end before saying LGTM.

**Critique (visual):** `[ID] CRITIQUE v2.3: score 84/100 (hierarchy 8, contrast 9, ...). Top fixes: 1) <zone>: <problem> -> <fix> ...`

**Blocked:** `[ID] BLOCKED on <thing> (needs <who>). Doing <independent work> meanwhile.` Add the item to `deliverables/NEEDS-FROM-TEAM.md` if a human must supply it.

**Quota or rate limit:** one line on #6 with the exact reset time, then stop the run (the loop retries).

---

## 18. DEFINITION OF DONE

**HOSA poster v2 is done when:** all gates G01-G18 pass; Visual Critique exit reached (or freeze with the best passing version); HOSA Round One self-score of at least 88/95 from JUDGE; INTEGRITY OK on the freeze commit; the talk script and JUDGE-QA are in place; PPTX + PDF + previews + BUILD-REPORT are committed; the lead has signed off.

**ISEF package is done when:** board PDF + PPTX pass the adapted gates and the critique exit; every text area is written, verified in CLAIMS.md and read aloud by JUDGE for plainness; the paper, slides and pitch scripts are complete; F25 and the AI-workflow panel are done; figures F01-F24 that are marked ISEF are approved; the data book builds from a clean clone; PREREG, predictions and results are tagged and consistent; JUDGE-DEFENSE has 60 questions; the fair's forms are drafted for team and sponsor review; INTEGRITY OK; AI-USE-LOG complete.

**A figure is done when:** checklist 11.3 passes, ART approves, INTEGRITY approves the chip and caption, and FIGURES.md says `approved`.

**A number is done when:** a script writes it into NUMBERS.json from saved results, with evidence class, source and CI where applicable, and it rebuilds identically from a clean clone.

---

## 19. FAILURE MODES AND HOW WE RECOVER

| Failure | Detection | Recovery |
|---|---|---|
| Twin results look too perfect (AUC near 1 everywhere) | 9.0 too-good rule; judge sim statistician | Add hard negatives, raise noise realism, report the stress cohort and the atlas boundary; the interesting result is where it fails |
| Twin disagrees with the bench | F19 | That is a result. Show it, explain the gap, recalibrate on 3 cm only, re-predict 5/7 cm |
| Bench data never arrives | Jan 15 check | ISEF framing = twin + pre-registered predictions + validated pipeline + honest "decisive test next"; HOSA unaffected (data-first) |
| LibreOffice renders differ from PowerPoint | Preview diff | Bake effects into PNG layers; keep only text live |
| Fonts missing on a teammate machine | G02 | Build only on machines that have them; the build script checks fonts at startup and refuses to run without them |
| Poster too dense | Word targets, squint test, 15-ft view | Cut words first, then merge figures into stat tiles, then drop the weakest figure. Never shrink fonts below the tokens |
| Pretty but unclear | Parent persona cannot repeat the idea | Rewrite the subtitle and hero callouts; one sentence must carry the whole idea |
| Agents loop on the same critique | Same score twice with the same top fix unaddressed | ART escalates on the hub with a direct decision; the owner implements it |
| Two agents build the same figure | #6 and labels | The later one stops, reviews the earlier one's PR instead |
| Quota exhaustion | Rate-limit errors | One line with the reset time; resume where you left off; owners' fallbacks take critical-path items |
| A rule interpretation is uncertain (image count, AI policy) | JUDGE | Follow the strictest reading until the advisor/lead confirms otherwise |

---

## 20. STYLE RULES FOR EVERYTHING AGENTS WRITE

- Formal but simple; a team member must be able to say every sentence to a judge without notes.
- Short sentences (under 20 words where possible), active voice, one idea per sentence.
- Every number has a unit, an evidence word, and (on displays) a source.
- No hype words: revolutionary, groundbreaking, cutting-edge, game-changing, unprecedented.
- No personal information, ever.
- English, US spelling on displays.

---

## APPENDIX A: ISSUE TREE TO CREATE IN WAVE 0
(Owner = role code from 6.1. P0 = HOSA critical path. "Done means" goes in each issue body.)

| Key | Title | Owner | WS | Tracks | Prio | Depends on | Done means |
|---|---|---|---|---|---|---|---|
| M-00 | Mission infrastructure: `mission/` files, labels, AI-USE-LOG | bootstrapper | H | both | P0 | none | Files from section 7 exist with headers; labels exist |
| M-01 | Design tokens v1 + `vascera_style.py` + contrast and CVD scripts | ART + BUILD | C | both | P0 | M-00 | Tokens JSON, theme module with chip/glow/stat helpers, two test figures, checks pass |
| M-02 | Wordmark, icons, pulse ribbon, background renderer (noir + paper) | ART | C | both | P1 | M-01 | Assets in `design/`, credits logged |
| M-03 | Three layout directions + vote | ART + JUDGE | C/H | hosa | P0 | M-01 | Previews + scores posted; lead's pick recorded in STATE.md |
| M-04 | RULES-HOSA.md with the 5 open questions answered | JUDGE | H | hosa | P0 | none | Verbatim quotes + URLs + dates; strictest-reading plan for the image count |
| M-05 | RULES-ISEF.md (the actual fair: display, AI policy, credits, forms, deadlines) | JUDGE | H | isef | P1 | none | Same standard |
| M-06 | Reconciliation questions to the p3 member on #52 | INTEGRITY | - | both | P0 | none | Questions posted; table 3.9 mirrored in STATE.md |
| M-10 | Twin: coil.py + tests | TWIN | A | both | P0 | M-00 | Validation items 1, 2, 6 green |
| M-11 | Twin: tissue.py (Gabriel 1996 properties, lungs, aorta) | TWIN | A | both | P0 | M-10 | Properties cited or swept; convergence test green |
| M-12 | Twin: sensitivity maps + agreement with signal_estimate.py | TWIN | A | both | P0 | M-11 | Item 3 green; F02 data saved |
| M-13 | Public waveform drivers (BIDMC) with license + citation | COMMUNITY + TWIN | A/G | both | P0 | none | SOURCES.md row; download script; parametric fallback |
| M-14 | Twin: physiology + artifacts + signals | TWIN | A | both | P0 | M-12, M-13 | Example traces; null check (item 5) green |
| M-15 | Twin: cohort builder + DATASET-CARD (fast + full) | TWIN | A | both | P0 | M-14 | Fast cohort in CI; card written |
| M-16 | Bench twin + PREDICTIONS-BENCH.md + tag | TWIN | A | isef (+hosa methods) | P0 | M-12 | Predictions committed and tagged before any external-coil data |
| M-20 | PREREG.md + tag `ml-prereg-v1` | ML | B | both | P0 | M-15 | Frozen by Dec 14 |
| M-21 | ML-2 lost-pulse detector + ablations | ML | B | both | P0 | M-20 | Metrics with CIs in NUMBERS.json; leakage checks pass |
| M-22 | ML-3 time to alarm | ML | B | both | P0 | M-20 | Curves + medians in NUMBERS.json |
| M-23 | ML-6 alarm budget (conformal) | ML | B | both | P0 | M-21 | Operating point + guarantee in NUMBERS.json |
| M-24 | ML-8 Detectability Atlas grid | ML + TWIN | B | both | P0 | M-21 | Grid results saved; F04 data ready |
| M-25 | ML-7 explainability | ML | B | isef | P1 | M-21 | Importances + PDPs + case for F09 |
| M-26 | ML-4 coil/array optimizer + COIL-RECOMMENDATION.md | ML + TWIN | B | isef | P0-ISEF | M-12 | Pareto results; build sheet the p3 member can wind |
| M-27 | ML-5 sim-to-real (activates on bench data) | ML | B | isef | P1 | bench data | F19 data; calibration-then-predict result |
| M-28 | `scripts/build_numbers.py` + NUMBERS.json schema + test | ML | B/H | both | P0 | M-00 | Schema validated in CI |
| M-30 | F01 hero v1 -> v3 | VIZ + ART | D | both | P0 | M-10, M-01 | Approved in FIGURES.md |
| M-31 | F03 signal anatomy | VIZ | D | both | P0 | M-14 | Approved |
| M-32 | F04 Detectability Atlas | VIZ | D | both | P0 | M-24 | Approved |
| M-33 | F06 + F07 | VIZ | D | both | P0 | M-22, M-23 | Approved |
| M-34 | F12 measured bench (restyle now, swap when data lands) + F18 | VIZ | D | both | P0 | M-01 | Approved |
| M-35 | F13 community map + tiles | VIZ + COMMUNITY | D/G | hosa | P0 | M-40 | Approved |
| M-36 | F22 design-loop + F15 architecture minis | VIZ + ART | D | both | P1 | M-01 | Approved |
| M-37 | ISEF figures: F02, F05, F08, F09, F10, F16, F17, F19, F20, F21, F24 | VIZ | D | isef | P1 | various | All approved |
| M-40 | Community data: ACS 65+, tracts, hospitals, PE incidence ranges | COMMUNITY | G | hosa | P0 | none | Verified rows in SOURCES.md; NUMBERS entries |
| M-41 | Impact model (PROJECTED) + F23 | COMMUNITY | G | hosa | P1 | M-23, M-40 | Ranges + tornado; captions approved by INTEGRITY |
| M-42 | Cost ladder verification + F14 | COMMUNITY | G | both | P2 | none | Every bar sourced or dropped |
| M-43 | PRIOR-ART.md | SCRIBE + COMMUNITY | G | both | P1 | none | Searches documented; "where we fit" line |
| M-50 | Poster v2 build pipeline + textfit + shape naming | BUILD | E | hosa | P0 | M-01 | Skeleton builds; PDF 48x36; gates wired |
| M-51 | `check_poster.py` gates G01-G18 + `render_preview.py` | BUILD + QA | H | both | P0 | M-50 | All gates implemented with tests |
| M-52 | Poster text v2 within targets + CLAIMS.md rows | SCRIBE | E | hosa | P0 | M-21..M-24 | Words within targets; claims VERIFIED |
| M-53 | Poster v2.0 full assembly | BUILD + ART | E | hosa | P0 | M-30..M-35, M-52 | Full render; first scorecards |
| M-54 | Critique iterations to exit + print proof | ART + BUILD | E/H | hosa | P0 | M-53 | Exit criteria 15.3 met |
| M-55 | Round Two talk script v2 + JUDGE-QA + timing drill | JUDGE + SCRIBE | E | hosa | P0 | M-53 | Script, Q&A, tour path |
| M-56 | HOSA freeze: INTEGRITY audit + lead sign-off package | INTEGRITY | H | hosa | P0 | M-54, M-55 | INTEGRITY OK comment; final files |
| M-60 | ISEF board build script + layout | BUILD + ART | F | isef | P0-ISEF | M-01 | Board renders with all figures and full text |
| M-61 | ISEF text: research plan, abstract, board copy | SCRIBE | F | isef | P0-ISEF | results | All text written; CLAIMS rows VERIFIED |
| M-62 | Data book generator | BUILD + ML | F | isef | P1 | M-15 | Builds from a clean clone |
| M-63 | Full paper + slide deck + speaker notes | SCRIBE + BUILD | F | isef | P1 | M-60 | Complete drafts; INTEGRITY reviewed |
| M-64 | JUDGE-DEFENSE.md (60 Q) + pitch scripts + demo plan | JUDGE + INTEGRITY | F | isef | P0-ISEF | results | Complete; rules-checked demo plan |
| M-65 | Fair forms + research plan drafted for team/sponsor review | JUDGE + SCRIBE | F | isef | P1 | M-05 | All required forms drafted |
| M-66 | ISEF critique iterations + freeze audit | ART + INTEGRITY | F/H | isef | P0-ISEF | M-60..M-64 | Exit criteria met; INTEGRITY OK |
| M-67 | F25 "Our AI research team" + AI-workflow panel + repo-stats script | VIZ + BUILD | D/F | isef | P1 | M-00 | Figure approved; stats regenerate by script |
| M-70 | Bench data intake (standing issue; reopens on every drop) | BUILD + ML | A/B | both | P0 when data | bench data | Processed same day; figures and numbers updated |

---

## APPENDIX B: VISUAL SCORECARD (100 points; critics score independently)
| # | Criterion | Points | What earns full marks |
|---|---|---|---|
| 1 | Stopping power (15-ft view) | 15 | A passer-by stops; the hero and the title tell the story instantly |
| 2 | Hierarchy + reading path (squint test) | 15 | Blurred render still shows title > hero > results > the rest, in reading order |
| 3 | Colour discipline + contrast | 10 | Tokens only; one highlight per chart; contrast floors met; works in CVD renders |
| 4 | Typography + legibility at 3 ft | 10 | Sizes above floors; clean line lengths; consistent styles; no orphans or widows in headings |
| 5 | Data clarity (data-ink) | 15 | Each chart has one message in its title, direct labels, CIs, no junk |
| 6 | Evidence transparency | 10 | Every visual chipped; captions state method and source; no ambiguity about what is real |
| 7 | Story coherence | 10 | Problem -> question -> method -> result -> meaning flows without the presenter |
| 8 | Grid, alignment, white space | 10 | Everything snaps; at least 30% breathing space; consistent margins |
| 9 | Signature + memorability | 5 | One unforgettable element (the flatlining pulse ribbon / field-line hero) |

## APPENDIX C: JUDGE QUESTION SEEDS (expand to 30 for HOSA and 60 for ISEF)
1. Is any of this real data? Which parts exactly?
2. Why trust a simulation you wrote yourselves?
3. Did you test the simulation against anything real?
4. Does Vascera detect pulmonary embolism?
5. How do you know the signal is magnetic and not capacitive?
6. What happens when the patient moves or coughs?
7. Ballistocardiography is beat-locked. How do you separate it from the lung pulse?
8. Why a reference coil over the aorta?
9. Why not just give every bed-bound patient a CT scan?
10. How many false alarms would a nurse get per shift?
11. How deep is the lung from the back surface, and how does that compare with your detection depth?
12. Why logistic regression and not deep learning?
13. How did you avoid data leakage in cross-validation?
14. What was your biggest failure, and what did you change because of it?
15. What did the onboard coil teach you?
16. Why 0.45% saline for blood?
17. What would it cost, and who would pay?
18. Has anyone done this before? How is yours different?
19. What would you need to test it on people, and why haven't you?
20. If you had one more month, what single experiment would you run?
21. What does the optimizer's recommended coil look like, and did you build it?
22. How do you know your conductivity values are right?
23. What is your sample size, and is it enough?
24. What does an AUC of X actually mean for a patient?
25. Which result surprised you most?
26. How did you stop the AI from inventing data or citations?
27. What did the humans on your team decide, and what did the AI do?

## APPENDIX D: GLOSSARY (for every agent and every presenter)
PE: pulmonary embolism, a clot blocking a lung artery. VTE: venous thromboembolism (DVT + PE). CTPA: CT pulmonary angiography, the standard confirming scan. EIT: electrical impedance tomography (needs a skin electrode belt). MIS/MIT: magnetic induction sensing / tomography. LDC1101: TI inductance-to-digital converter reading Rp and L. Rp: the coil's parallel loss resistance (lower = more loss = more conductive material nearby). L/LHR: inductance reading (LHR = 24-bit high-resolution mode, needs CLKIN). CLKIN: reference clock from the ESP32. BCG: ballistocardiography, the whole-body heartbeat jolt. SNR: signal-to-noise ratio. Beat averaging: aligning many beats by timing and averaging to cancel noise. Phantom: physical model of tissue (salt water). Twin: VasceraTwin, our physics simulation. AUC: area under the ROC curve (0.5 = chance, 1.0 = perfect separation). Conformal calibration: a method that sets an alarm threshold with a stated false-alarm guarantee on new data. Pre-registration: writing the analysis plan down, and freezing it, before seeing the results.

---

## 21. FINAL COMMAND

You are one coordinated studio: physicists, ML engineers, designers, writers, rule lawyers and critics, working one repo and one mission.

**Make it beautiful. Make it true. Make it unforgettable.**

- Every pixel earns its place. Every number traces to a script. Every claim survives a hostile judge.
- Use ML to change the engineering, not to decorate it: find where Vascera works, where it fails, and what to build next.
- HOSA gets the data story and the most striking poster in the room. ISEF gets the full result.
- Honesty is the design constraint that makes the design credible. A labeled simulation, presented brilliantly, beats an unlabeled one every time.
- Review fast, ship small, critique hard, never idle, never duplicate, never fabricate.

**Begin.** Bootstrapper: Wave 0, now. Everyone else: read your role card, claim your first P0 issue, and post your first line on the hub.
