# HOSA Round Two Talk Script v2 (four members, 5:00)

**Event:** HOSA Research Poster (HOSA Round Two: display + a prepared five-minute presentation; every member takes an active role). Event choice, division and Florida SLC details remain **UNCONFIRMED** with the advisor per `competition/hosa.md`.
**Poster:** `deliverables/poster/v2/` (v2 build, M-53). Zone names below follow the blueprint in MISSION.md 12.4; the figure ids are the stable reference, so the script survives the layout vote.
**Rules this file obeys:** checked by `python scripts/talk_script.py` (time, words, NUMBERS.json ids, FIGURES.md ids, banned phrases, four active members). `--freeze` must pass before the HOSA freeze.
**Privacy:** speakers are `Member A`-`Member D`. Never commit names, emails, chapter numbers or school names.

**How to use the numbers.** A token like `{{model.signal.rp_ppm_per_beat.5cm}}` is read aloud as the number in `mission/NUMBERS.json` (here: 0.57-1.72 ppm). Rehearse from the generated number sheet, never from a hand-typed copy. The script never prints a number that a script does not produce.

---

## Speaking map

| Part | Slot | Member | Poster zone (cue) | Rubric target |
|---|---|---|---|---|
| 1 | 0:00 - 1:05 | Member A | Title, 01 Problem, 02 Question | A1 elevator pitch, A2 question, B4 role 1 |
| 2 | 1:05 - 2:35 | Member B | Hero F01, 03 Methods | A2 methods, A3 hero + methods, B4 role 2 |
| 3 | 2:35 - 4:05 | Member C | F12/F18, F17, F04 | A2 results, A3 results figures, B4 role 3 |
| 4 | 4:05 - 5:00 | Member D | 05 Conclusions, 06 Impact, 07 Limits | A2 meaning, A3 close, B4 role 4, C1 size |

Read at about 140 words per minute, the text below is 4:45 of speech in a 5:00 slot: about 15 seconds for four handoffs and the pause at each figure. That is tight, so time one full read-through before competing, and if you run long use the trim list below. Trim, do not speed up.

---

## Part 1 - The silent problem, and our question (0:00 - 1:05, Member A)

> **[0:00 | Stand at the title. Gesture to 01 Problem.]**
> "Good afternoon. Up to {{community.us.vte_affected_per_year_max}} Americans develop a venous thromboembolism each year, and {{community.us.vte_deaths_per_year}} die of one. In about {{community.us.pe_sudden_death_first_symptom_pct}} percent of pulmonary embolism deaths, sudden death is the first symptom, so there is no second chance to notice.
>
> **[0:22 | Point to the stat tiles and the county line.]**
> Bed-bound patients cannot raise an alarm. Hillsborough County has {{community.hillsborough.pop.2023}} residents, and public data do not report local pulmonary embolism rates, so we say so instead of inventing one.
>
> **[0:45 | Point to 02 Question.]**
> Our question: how deep, and how reliably, can a low-cost, contactless magnetic-induction pad hear one lung region lose its heartbeat-linked blood pulse? Vascera is not a diagnosis. It is a smoke detector: it flags a region that still breathes but no longer pulses, so a clinician can decide whether to image."

## Part 2 - How we built it and how we model it (1:05 - 2:35, Member B)

> **[1:05 | Step to the hero, F01. Trace a field line, then point to the pad.]**
> "Picture a thin pad of coils on the mattress, under the sheet and the upper back: nothing touches the skin. Four coils watch the left lung, the right lung, the aorta as a reference, and drift. Each coil is read by a Texas Instruments LDC1101; an ESP32 streams both readings at one hundred samples a second. [FIG F01]
>
> **[1:35 | Point to the physics callouts.]**
> An alternating field pushes eddy currents through conductive tissue such as blood; they take energy from the coil, so its loss reading moves. The direction of the inductance reading names the mechanism: the capacitive path pushes it the other way. Our first measurements went that way, so we design around it and test it.
>
> **[2:05 | Point to F12, then F18.]**
> Our onboard coil showed the sensor answers to a body: a hand at two centimeters moved the inductance reading by {{bench.onboard.lhr.shift_2cm}} counts, well outside the {{bench.onboard.lhr.pi95_halfwidth}}-count repeat-reading half-width. But a hand one centimeter to the side moved it just as much: the response is not yet selective. And between runs the loss baseline wandered by {{bench.onboard.rp.baseline_sd_ppm}} parts per million, so a saline bag did not separate from distilled water. So we built a ninety-three millimeter coil, a pulsing phantom, a reference-coil architecture, and a twin that predicts the bench before it runs. [FIG F12]
>
> **[2:33 | Half-turn to Member C.]**

## Part 3 - What the evidence says, and where it stops (2:35 - 4:05, Member C)

> **[2:35 | Point to F12.]**
> "Thank you. Our measured evidence is one onboard-coil session, one reading per distance. It shows the sensor responds to a body, not that it hears lung blood; the firmware mapping is unresolved.
>
> **[3:00 | Point to F18 and say this plainly.]**
> Our external-coil plan has pre-set pass rules: a per-beat pulse at five centimeters with a signal-to-noise ratio of at least three in four of five runs; motion under half the pulse; a clamped segment under half the open one; and half the signal surviving the shield. Today no external-coil or phantom result exists, so every criterion reads pending, not passed. [FIG F18]
>
> **[3:25 | Point to F04 and the shield callout.]**
> The model says why. One heartbeat moves the loss reading by {{model.signal.rp_ppm_per_beat.3cm}} parts per million at three centimeters, and only {{model.signal.rp_ppm_per_beat.5cm}} at five. And the shield is a real trade: solid metal blocks at least {{model.shield.metal.blocked_min_pct}} percent of the magnetic signal, while a grounded resistive film keeps {{model.shield.film.kept_min_pct}} percent.
>
> **[3:45 | Point to the F04 contours.]**
> Our twin maps where that leaves us: thousands of virtual patients, real coil geometry, published tissue properties, and our worst artifacts, including the body's own heartbeat jolt. A pre-registered model with ablations asks where the detector holds. The headline is the stress-cohort separation, [PENDING: stress-cohort AUC], the depth where it still holds, [PENDING: largest depth at AUC 0.80], and the false-alarm cost, [PENDING: false alarms per bed-day at the operating point]. [FIG F04]

## Part 4 - What it means for Tampa Bay, and the close (4:05 - 5:00, Member D)

> **[4:05 | Step to 06 Impact.]**
> "Thank you. What could that mean here? We do not claim lives saved. We build a projected scenario from public burden data, modeled sensitivity and stated assumptions, and show the range and the assumption that matters most. It is labeled projected, because we did not measure it. [FIG F13]
>
> **[4:25 | Point to 07 Limits, and read the limitation first.]**
> Our limits come before our hopes: phantom and simulation, not patients; idealized anatomy; conductivities from the literature; small bench samples; no human testing, by design and by rule.
>
> **[4:45 | Face the judges.]**
> Next is the decisive test: run the phantom plan we pre-registered, then recalibrate the twin on three centimeters and predict five and seven before we look. A missing pulse is silent. Our job is to make it visible early enough to act. Thank you; we welcome your questions."

---

## Trim list (if the read-through runs long, cut in this order)

Cut whole sentences, not words from everywhere, and say the cut fact only if a judge asks (each one has an answer in `deliverables/poster/JUDGE-QA.md`).

| Order | Where | Sentence | Speech saved | Answer lives in |
|---|---|---|---|---|
| 1 | Part 1 | the Hillsborough population sentence | about 10 s | Q3 |
| 2 | Part 3 | the shield trade-off sentence (F17 stays on the poster) | about 12 s | Q9 |
| 3 | Part 2 | "on the mattress, under the sheet and the upper back" | about 4 s | Q12 |

Never cut: the mechanism sentence (Part 2), the "pending, not passed" sentence (Part 3), the limits paragraph (Part 4). Those are the three that keep the talk honest.

---

## Poster tour path (practice)

Walk the judges left to right, top to bottom, and stop at six places. Do not block the hero.

```
+---------------------------------------------------------------+
| TITLE  (Member A starts here)                                 |
+----------------+------------------------------+---------------+
| 01 PROBLEM     |  HERO F01  (Member B)        | 05 CONCLUSIONS|
| 02 QUESTION    |                              | 06 IMPACT     |
| 03 METHODS     |  F04   |   F07               | 07 LIMITS     |
|                |  F12 / F18 (Member C)        | REFS + ACKS   |
+----------------+------------------------------+---------------+
```

| Stop | Zone | Figure / element | Who speaks | One sentence to land |
|---|---|---|---|---|
| 1 | Header + 01 | title, stat tiles | A | The burden is large and silent. |
| 2 | 02 | question box | A | We ask how deep and how reliably the pulse loss is audible. |
| 3 | Centre top | F01 hero | B | The pad is contactless; the physics is eddy-current loss. |
| 4 | Centre middle | F12 + F18 | C | Measured today: the sensor works; the external-coil test is pending. |
| 5 | Centre lower | F04 + F07 | C | The twin maps where it works and at what false-alarm cost. |
| 6 | Right column | 05-07, F13 | D | Limits first, then what it could mean for Tampa Bay. |

---

## Delivery and compliance checklist

- **A1 opening:** the first twenty seconds name the problem and the stakes; no jargon before the pad is described.
- **A2 research:** question, methods, results and conclusion each appear once, in that order, and results are labeled `measured`, `modeled` or `simulated` out loud.
- **A3 connection to the poster:** every spoken paragraph points at a named figure; nobody reads a panel aloud.
- **B1-B3 delivery:** one member per zone, handoffs by name ("Member C will show..."), pause one to two seconds after naming a figure.
- **B4 team participation:** four parts, 55-90 seconds each, every member speaks and no one only introduces.
- **C1 poster size:** 48 x 36 inches, landscape, stated once if a judge asks.
- **If the external-coil data lands before the event:** replace the Part 3 pending slots with the measured run ids, rerun `python scripts/talk_script.py --freeze`, and do not keep any sentence that the new data contradicts.

## Pending slots (must be zero at freeze)

| Marker | What it is | Owner | Source of truth |
|---|---|---|---|
| `stress-cohort AUC` | ML-2 primary metric with 95% CI | ML (p2-codex) | M-21, `mission/NUMBERS.json` |
| `largest depth at AUC 0.80` | Detectability Atlas headline boundary | ML | M-24 |
| `false alarms per bed-day at the operating point` | ML-6 alarm budget | ML | M-23 |
| `median minutes to alarm at 75% loss` | ML-3 time to alarm (used if the talk quotes it) | ML | M-22 |
| `phantom SNR at 5 cm` | SV-T08 go/no-go once external-coil runs exist | BUILD + ML | M-70 |

## Claims this talk repeats

Update the ids when M-52's CLAIMS.md lands; every sentence a member speaks must have a verified row there before the freeze.

| Spoken idea | Claim id | Status |
|---|---|---|
| CDC burden and the 25% first-symptom figure | C-HOSA-001 | pending M-52 |
| Hillsborough population, and no local PE rate published | C-HOSA-002 | pending M-52 |
| The pad is contactless, four coils, LDC1101, ESP32 | C-HOSA-003 | pending M-52 |
| Onboard-coil measured baseline and hand shifts | C-HOSA-004 | pending M-52 |
| Saline bag did not separate from distilled water | C-HOSA-005 | pending M-52 |
| Modeled per-beat signal at 3 and 5 cm | C-HOSA-006 | pending M-52 |
| Shield trade-off (metal vs resistive film) | C-HOSA-007 | pending M-52 |
| Go/no-go criteria are pending, not passed | C-HOSA-008 | pending M-52 |
| Limits: phantom and simulation, no human testing | C-HOSA-009 | pending M-52 |
