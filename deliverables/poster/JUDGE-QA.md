# JUDGE Q&A v2 (30 questions, four members)

**What this is.** The prepared answers for the HOSA Round Two judge panel (MISSION.md 12.6), written the same way as the talk script: one short spoken answer per question, an "if pressed" line for the follow-up, and the repository file that backs it. Nothing here is a new number; every number is a `mission/NUMBERS.json` id.

**How to rehearse.** The asker reads the question, the member answers in 15-25 seconds, then the asker reads the "If pressed" line. Target: every member can answer any question in their own zones first (Member A: burden and question, B: physics and device, C: evidence and model, D: meaning and limits), and any member can answer the rest at 70% depth. Do not memorise the wording; memorise the evidence pointer.

**Rules for every answer.** Short. Label the evidence out loud ("measured", "modeled", "simulated", "public data", "projected"). If we do not have it, say "we don't have that yet" and name what would produce it. Never upgrade a modeled number to a measured one, and never answer a question that requires a fact the repository does not contain.

`python scripts/talk_script.py` checks the talk script. `tests/test_talk_script.py` also checks this file: 30 questions, no banned phrasing, and an evidence pointer on every answer.

---

## Group 1 - The problem and the question

### Q1. What problem are you solving?
**Answer (~20 s):** A blood clot that travels to the lungs can kill, and in about a quarter of the deaths the first symptom is sudden death, so nobody gets a warning. Patients who are bed-bound after surgery are the highest-risk group and the least able to report a symptom. We are building a pad that watches for the loss of a lung region's pulse, not for the clot itself.
**If pressed:** "It is a smoke detector, not a diagnosis: it would flag a region that still breathes but no longer pulses, so a clinician can decide whether to image."
**Evidence:** `{{community.us.vte_affected_per_year_max}}`, `{{community.us.vte_deaths_per_year}}`, `{{community.us.pe_sudden_death_first_symptom_pct}}` (NUMBERS.json, PUBLIC DATA); `deliverables/RESEARCH-QUESTION.md` section 1.

### Q2. Why the lungs, when the leg veins are easier to reach?
**Answer (~25 s):** Electrical impedance plethysmography already showed that a blocked leg vein changes the limb's blood-volume pulse. But the leg is not where the deaths are: the danger is when the clot reaches the lungs. The chest is harder, because air-filled lung has low conductivity and the vessels are deep, so our first question is a depth question, not a detection claim.
**If pressed:** "We chose the harder target on purpose and we pre-registered the depth as the main physical limit."
**Evidence:** `deliverables/RESEARCH-QUESTION.md` section 4; `research/literature/DOI-kreel-1985-impedance-phlebogram.md`, `DOI-ipg-1986-serial-dvt.md`, `DOI-ipg-1991-hip-surgery.md`.

### Q3. Why Hillsborough County?
**Answer (~15 s):** It is our community, so it is where we can actually ask the question and where a hospital partner could pilot a pad. The county has about {{community.hillsborough.pop.2023}} residents. Public data do not publish a local pulmonary embolism rate, so we say that plainly instead of inventing a local number.
**If pressed:** "We use county and national public data for the burden, and we mark the local rate as not published."
**Evidence:** `{{community.hillsborough.pop.2023}}` (PUBLIC DATA); `deliverables/analysis/CLINICAL-DEMOGRAPHICS.md`; `deliverables/analysis/TAMPA-BAY-ACCESS-EVIDENCE.md`.

### Q4. What is your research question in one sentence?
**Answer (~20 s):** In a pulsatile saline phantom, can a low-cost, contactless magnetic-induction pad detect the per-beat volume change of blood-conductivity saline, tell a pulsing segment from a non-pulsing one, and show how that changes from three to five to seven centimetres of depth?
**If pressed:** "Three sub-questions: the mechanism, the shield's effect, and the detection limit after beat averaging."
**Evidence:** `deliverables/RESEARCH-QUESTION.md` section 2.

### Q5. What made you change direction from your first idea?
**Answer (~25 s):** Our first idea assumed the sensor could feel something magnetic about blood. When we worked through the physics we found the sensor responds to how much conductive fluid is in the field, not to magnetism and not to flow speed. That also told us a clot itself is invisible to us; what we might see is the pulse stopping below it. So we redesigned around a pulse, and around depth.
**If pressed:** "That is documented, not a story we made up afterwards: it is in the reconstruction and the research question."
**Evidence:** `deliverables/RESEARCH-QUESTION.md` sections 1 and 3; `deliverables/PROJECT-RECONSTRUCTION.md`.

---

## Group 2 - The physics and the mechanism

### Q6. How can a magnet see blood?
**Answer (~25 s):** It does not see magnetism. An alternating magnetic field pushes eddy currents through anything conductive, including blood, and those currents take energy out of the coil, so the coil's loss reading moves. That is the same principle as magnetic induction tomography. Blood's own magnetic susceptibility is far too small to matter at our field strengths.
**If pressed:** "Eddy currents add loss; the inductance change from conduction alone is second order."
**Evidence:** `research/ml/twin/ASSUMPTIONS.md` ("Mechanism sign"); `research/literature/DOI-griffiths-2001-mit.md`, `DOI-heller-2009-induction-coil-tissue.md`.

### Q7. Then why did your inductance reading move when a hand came close?
**Answer (~30 s):** Because a second mechanism also moves it: electric-field, capacitive coupling. And it pushes the reading the opposite way from conduction. Our measured hand-proximity shift went that capacitive way, so we do not quote it as evidence of magnetic sensing. We quote it as evidence that the sensor answers to a body, and we build the experiment so that the two mechanisms can be told apart.
**If pressed:** "The direction of the frequency shift is the clue, not its size. We test it with saline versus distilled water and with an air-filled control."
**Evidence:** `{{bench.onboard.lhr.shift_2cm}}` (MEASURED, direction only); `deliverables/RESEARCH-QUESTION.md` hypothesis H3; `research/ml/twin/ASSUMPTIONS.md` ("Mechanism sign").

### Q8. Does your sensor measure flow, or volume?
**Answer (~20 s):** Volume, not speed. At our frequencies the loss depends on how much conductive fluid sits in the field and where, and the motion effect at our field strengths is negligible. So the thing we look for is the small volume of blood that arrives with each heartbeat, and the thing we would lose below a blockage is that pulse.
**If pressed:** "That is why the question says 'volume change per beat' rather than 'flow'."
**Evidence:** `deliverables/RESEARCH-QUESTION.md` ("Why this wording" table).

### Q9. Why does depth hurt so much?
**Answer (~20 s):** The field and the eddy currents both fall off quickly with distance, so the loss from a small target falls faster than the field itself. In our model the per-beat signal is about {{model.signal.rp_ppm_per_beat.3cm}} parts per million at three centimetres and only {{model.signal.rp_ppm_per_beat.5cm}} at five. That is the honest boundary of this design.
**If pressed:** "It is a model with a constant-Q assumption, so we report it as a range and we test it on the bench. And the shield is a real trade, not a free win: a solid metal sheet blocks at least {{model.shield.metal.blocked_min_pct}} percent of the magnetic signal, while a grounded resistive film keeps {{model.shield.film.kept_min_pct}} percent, which is why the design moved to a film."
**Evidence:** `model.signal.rp_ppm_per_beat.3cm`, `model.signal.rp_ppm_per_beat.5cm`, `model.shield.metal.blocked_min_pct`, `model.shield.film.kept_min_pct` (MODELED); `research/ml/PREREG.md` H2.

### Q10. What would a clot actually change in your signal?
**Answer (~25 s):** A clot does not change blood's conductivity, so the fluid under the coil looks the same. What changes is that the segment downstream of the blockage stops pulsing. Upstream can keep pulsing, sometimes more strongly, with no net flow, so the occluded segment in our experiment has to be downstream of the clamp. That is a stated limitation, not something we can fix with signal processing.
**If pressed:** "And it means we can only see a regional pulse loss, not the clot."
**Evidence:** `deliverables/RESEARCH-QUESTION.md` hypothesis table and "Why this wording"; `research/ml/PREREG.md` section 2.1.

### Q11. What about the body's own heartbeat moving the chest?
**Answer (~30 s):** That is the confound we take most seriously. The chest wall moves and its blood pulses with every beat, and the model says that per percent of blood the chest wall gives a bigger signal than the lung does. It is beat-locked, so filtering alone cannot remove it. That is why we use a middle reference coil and a per-patient baseline, and why one of our pre-registered ablations removes the reference coil to measure exactly what it buys us.
**If pressed:** "We also pre-register a twin run with that ballistocardiogram component switched off, so we can price it."
**Evidence:** `research/ml/PREREG.md` sections 3.2 and 3.5; `research/ml/twin/ASSUMPTIONS.md`; `research/ml/twin/physiology.py`.

---

## Group 3 - The device

### Q12. Describe the hardware.
**Answer (~25 s):** A thin pad under the sheet with four spiral coils, about ninety-three millimetres across with fifteen turns. Each coil is read by a Texas Instruments LDC1101, which measures the coil's loss and inductance digitally, and an ESP32 streams both readings at about a hundred samples a second. Two coils sit under the lungs, one over the aorta as a reference, and one is the drift reference.
**If pressed:** "Nothing touches the skin, and nothing is implanted. Cost: we have not published a verified bill of materials, so I will not quote a price; a real cost table is on our open-items list."
**Evidence:** `research/ml/twin/ASSUMPTIONS.md` (coil geometry); `research/literature/TI-LDC1101-component-reference.md`; `research/ml/PREREG.md` section 2.1; cost table open in `deliverables/NEEDS-FROM-TEAM.md`.

### Q13. Why four coils?
**Answer (~20 s):** Two to watch the two lungs, one over the aorta so we can subtract what is common to both sides, and one as a drift reference. The two lungs are compared to each other and to the patient's own first two minutes, so the patient is their own control.
**If pressed:** "The comparison is the same anatomical region before and after, which is why we do not need a population baseline."
**Evidence:** `research/ml/PREREG.md` sections 2.1 and 3.2.

### Q14. Is the middle coil really a clean reference?
**Answer (~25 s):** No, and we say so. It is not lung-free, and the model says its strongest beat signal may be the body's own motion rather than the aorta. That still makes it a useful beat clock and a common-mode reference, but it is not a clean measurement of blood. Our pre-registered mechanism analysis reports how much of that coil's beat band is perfusion, aortic pulse, motion and noise, and that is also part of how we interpret our reference-coil hypothesis.
**If pressed:** "We would rather report a mixed reference honestly than pretend it is pure."
**Evidence:** `research/ml/PREREG.md` section 3.5 ("Mechanism decomposition"); `research/ml/twin/ASSUMPTIONS.md`.

### Q15. Did you use AI, and how do we know the work is yours?
**Answer (~25 s):** Yes, and it is logged. Every pull request that used an AI assistant adds a line to our AI-use log saying which tool touched what. The rule inside the project is that no number enters a deliverable unless a script in the repository produces it, and no citation enters unless we verified it against the source. Review, not the tool, decides what stays.
**If pressed:** "You can audit it: the log is a file in the repository next to the code and the data."
**Evidence:** `mission/AI-USE-LOG.md`; `MISSION.md` sections 5.2 and 5.8; `scripts/check.py`.

---

## Group 4 - The bench evidence

### Q16. What have you actually measured?
**Answer (~25 s):** One session on our onboard coil, with one reading per distance, plus a fluid comparison. The sensor responds to a body: a hand at two centimetres moved the inductance reading by {{bench.onboard.lhr.shift_2cm}} counts, about twice the repeat-reading spread. But a hand one centimetre to the side moved it just as much, so it answers to a body, not yet to a place.
**If pressed:** "One reading per distance, so we report it as a response, not as a detection limit."
**Evidence:** `{{bench.onboard.lhr.shift_2cm}}`, `{{bench.onboard.lhr.shift_2cm_nearby}}`, `{{bench.onboard.lhr.pi95_halfwidth}}` (MEASURED); `deliverables/poster/RESULTS-STATS-TEXT.md`.

### Q17. So did you detect a pulse?
**Answer (~20 s):** Not yet. There is no external-coil or phantom pulse result in our repository today, so every go/no-go criterion on our dashboard reads pending rather than passed. I would rather show you a dashboard with pending lights than a green light that is not real.
**If pressed:** "The v1 poster says the same thing in its first results panel."
**Evidence:** `deliverables/poster/Vascera-poster.pdf` (F18 panel); `deliverables/NEEDS-FROM-TEAM.md`; issue #52.

### Q18. Why didn't a saline bag separate from distilled water?
**Answer (~25 s):** Because between runs our loss baseline wandered by about {{bench.onboard.rp.baseline_sd_ppm}} parts per million, and the fluid difference on that coil sat inside that wander. That is not a physics result; it is a drift problem. It is exactly why we moved to an external coil, a within-run comparison and a reference coil.
**If pressed:** "The fix is comparison inside one run, not a better average of bad baselines."
**Evidence:** `{{bench.onboard.rp.baseline_sd_ppm}}` (MEASURED); `deliverables/poster/RESULTS-STATS-TEXT.md`.

### Q19. What makes a null result trustworthy?
**Answer (~25 s):** A positive control. We move a target on purpose, we swap saline for distilled water and for air, and we compare a pulsing segment with a non-pulsing one in the same run. If the control moves and the target does not, "we could not detect it" is a real measurement instead of a broken cable.
**If pressed:** "We also fix the decision rule before the run: significance plus more than three times the noise floor."
**Evidence:** `deliverables/RESEARCH-QUESTION.md` section 3 (H3 and the decision rule).

### Q20. What are your pass rules?
**Answer (~25 s):** They were written before the data: a per-beat pulse at five centimetres with a signal-to-noise ratio of at least three in four of five runs, motion at most half the pulse, a clamped segment at most half the open one, and at least half the signal surviving the shield. Those are the rules the dashboard checks, and none of them has been met yet because the runs do not exist yet.
**If pressed:** "Changing a pass rule after seeing the data would make it worthless, so they are fixed in the repository."
**Evidence:** `deliverables/poster/Vascera-poster.pdf` (F18); `research/analysis/signal-estimate.md`.

---

## Group 5 - The twin and the model

### Q21. What is a digital twin?
**Answer (~25 s):** A simulation of one upper back: the coil's field, the conductivity of each tissue from published measurements, the heartbeat and breathing rhythms, and the artifacts. It turns a hypothesis into a virtual patient we can test thousands of times, so we can debug the analysis before the bench data exists, and predict the bench result before we run it.
**If pressed:** "Every number from it is labelled simulated, in the filename and on the figure."
**Evidence:** `research/ml/twin/` (coil, tissue, phantom, physiology); `research/ml/twin/ASSUMPTIONS.md`.

### Q22. Isn't a simulation just showing you what you put in?
**Answer (~30 s):** Partly yes, and we say it first. A high score in the twin shows our processing can separate the classes if the physics and the hypothesis hold. It does not show that real lungs behave that way. That is why we built the hard negatives, a held-out stress cohort, and bench predictions that the twin has to get right before we believe its optimism.
**If pressed:** "The one sentence we never say without 'in simulation' is the model result."
**Evidence:** `research/ml/PREREG.md` section 0.

### Q23. What are your hardest negatives?
**Answer (~30 s):** A global drop in cardiac output, because every region loses pulse together and that is not a regional clot. A breathing-pattern change. Posture shifts, motion bursts, drift steps and lift-off changes. And the body's own heartbeat motion, which is beat-locked and therefore the sneakiest of them. A detector that only finds the easy cases is not a detector.
**If pressed:** "We report the score inside each hard-negative type, so we can name which look-alike fools it."
**Evidence:** `research/ml/PREREG.md` sections 2.1 and 3.4; `research/ml/twin/physiology.py`.

### Q24. What model do you use, and why not a deep network?
**Answer (~25 s):** A logistic regression on six features that are all ratios to the patient's own baseline and to the reference coil, so each weight is one physical quantity and we can defend it. We also run gradient boosting and a small neural network as challengers, but they are reported, not promoted after we see the results.
**If pressed:** "If a challenger is better we say by how much, with a paired confidence interval, and the simple model stays primary."
**Evidence:** `research/ml/PREREG.md` sections 1, 3.2 and 3.3.

### Q25. What number will you report, and when?
**Answer (~20 s):** One primary number: the separation score on a held-out stress cohort for a 75% pulse loss against all negatives, with a confidence interval that respects that regions cluster inside patients. It is evaluated once, after the analysis code is tagged. We do not have it yet, so it appears as a pending slot in our talk.
**If pressed:** "Anything else we report is secondary and labelled that way."
**Evidence:** `research/ml/PREREG.md` section 3.4; `deliverables/poster/ROUND2-TALK-SCRIPT.md` (pending slots).

---

## Group 6 - Statistics and rigour

### Q26. Did you choose your analysis after seeing the data?
**Answer (~25 s):** No. The analysis plan is written down, with the cohorts, the features, the model, the metric and the failure rules, and it is frozen before the full run. After the freeze, any change goes in an amendments log and anything it touches is labelled exploratory. That is the whole point: we cannot quietly try analyses until one looks good.
**If pressed:** "The plan has a version and a tag, so you can check what it said and when."
**Evidence:** `research/ml/PREREG.md` header and section 9 (amendments).

### Q27. How do you know you have not leaked the answer?
**Answer (~25 s):** Three checks that must pass before any result is reported: patients, not windows, are split between train and test; a run with shuffled labels must score at chance; and no feature may use a simulator-only quantity such as the true depth or the noise setting. Any score above 0.99 triggers a leakage audit before it is used.
**If pressed:** "The shuffled-label check is our cheapest and most convincing test."
**Evidence:** `research/ml/PREREG.md` section 1 ("Leakage checks").

### Q28. With two hypotheses and many ablations, isn't that multiple comparisons?
**Answer (~25 s):** The two confirmatory tests are one family and are judged at a stricter interval, so the family error rate stays at five percent. Everything else is descriptive or exploratory and says so. The primary score is an estimate with a confidence interval, not a p-value, so we never dress it up as a significant finding.
**If pressed:** "The rule against reporting 'no difference' from a confidence interval that only includes zero is written into the plan too."
**Evidence:** `research/ml/PREREG.md` section 1 ("Confirmatory claims and multiplicity").

### Q29. What would make your detector fail, and how would you know?
**Answer (~25 s):** Motion, the body's own heartbeat motion, drift, lift-off and depth. We do not hope they are small; we pre-register ablations that remove the reference coil, the baseline and the drift coil, so we can price each one. If the reference coil is the only thing making it work, that shows up as a number, not as an opinion.
**If pressed:** "And the stress cohort deliberately makes every one of those worse."
**Evidence:** `research/ml/PREREG.md` sections 2.2 and 3.5.

---

## Group 7 - Ethics, safety and process

### Q30. Did you test this on people?
**Answer (~15 s):** No. Every measurement is on bench hardware and saline, and the rest is simulation. Human testing is out of scope by competition and school rules, and each member of the team can tell you where that rule is written.
**If pressed:** "The hand-proximity test was a hand near a coil, not a measurement on a person's body."
**Evidence:** `deliverables/RESEARCH-QUESTION.md` ("pulsatile saline flow phantom"); `competition/hosa.md`; `mission/RULES-HOSA.md`.
