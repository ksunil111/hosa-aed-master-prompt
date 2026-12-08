# Samsung Solve for Tomorrow: FINAL answers (ready to paste)

Status: ASSEMBLED 2026-12-06 20:32 ET from merged Q1-Q5 (each had a reviewer LGTM, a p3 FACT-CHECK OK and green CI). FROZEN.
Before the teacher submits: the team fills in every TEAM-CONFIRM item and rewords each answer in its own voice (Samsung discourages AI-written applications; fabricated or misleading information can get the application removed).

## Q1. What specific community challenge or issue are you planning to tackle?

We are tackling pulmonary embolism (PE), a blood clot in the lungs, as a concern for people in Tampa Bay, especially those just leaving a hospital. The CDC says blood-clot risk is particularly high during or just after a hospital stay. For about one in four people with PE, sudden death is the first symptom. Hillsborough County had 1,489,634 residents in the 2023 Census estimate. This is local population context, not a local PE count; our reviewed sources do not show a local PE rate. Vascera is a bench prototype, not a medical device, and has not been tested on people. Our experiment tests whether a coil can sense pulses in a salt-water tube; it does not test for PE.

_(120 words; limit 200)_

## Q2. What is your project and how will STEM be applied to address this challenge or issue?

We are building Vascera to learn if a coil can sense each pulse in a tube of salt water without touching it. Pulmonary embolism, a blood clot in the lungs, drives our work. Vascera is a lab prototype, not a medical device, and has never been used on people.

Science: blood and salt water carry electricity, so a pulse of either might change a nearby coil's readings.

Technology: a TI LDC1101 chip reads our coil; an ESP32 microcontroller logs it.

Engineering: we will build a model vessel from tubing, balloons and salt water. [TEAM-CONFIRM: is the loop already built? If yes, write "we built".] A motor will push a syringe to make beats, and a clamp will stop the pulse, like a blockage.

Math: our physics model predicts a tiny signal, so we will average many beats. With the pump running, we will measure one spot after the clamp, open and closed, at 3, 5 and 7 cm. Machine learning will label each run as pulsing or not, tested on runs it never saw.

Long term, we want to watch blood pulses in the legs, where similar electrical tests have looked for clots.

_(182 words; limit 200)_

## Q3. Who will your solution serve and what steps have you taken to understand their needs?

Our original idea was a contact-free pad for people who must stay in bed in a hospital, who can face a higher risk of blood clots. We wanted to test whether a coil could give an early warning of pulmonary embolism (a clot in the lungs). Vascera does not serve patients now: it is a lab prototype, not a medical device, and it has not been tested on people. Longer-term, we are exploring limb blood-pulse monitoring, but that is unproven too. To understand the problem and local context, we reviewed CDC information on blood clots and Census data for Hillsborough County. Our research plan reviewed current lung scans and bedside monitors; the logbook records a cost comparison, three team design reviews, and planning for comfort and pressure-sore safety in the original pad. These steps do not tell us local PE rates or what patients and caregivers prefer. [TEAM-CONFIRM: Did we speak with healthcare staff, patients, or families? If so, what role and what did we learn?] [TEAM-CONFIRM: Did we ask people at school or in the community about their needs? If so, how and what did they say?] Our next step is testing the sensor with salt water in a model vessel, not people; any future human research would require approval.

_(170 words; limit 200)_

## Q4. What activities will you put in place to achieve your goals?

During winter break, we will test Vascera on a lab bench, not on people. First, we will prepare the larger coil and salt-water loop [TEAM-CONFIRM: Is the planned 93 mm coil wound, and is the loop built?]. The loop uses a syringe, a small motor, balloons, and a Y-shaped bypass to model an obstruction. We will measure the coil's noise before testing. With the pump running in both conditions, we will compare a pulsing section with a clamped, non-pulsing section at the same spot; the clamp will sit before the section under the coil. We will repeat this at 3, 5, and 7 cm from the coil. Separately, we will compare the solid, grounded shield on and off at 3 cm. We will also test distilled water and an air-filled balloon to check for fluid and motion effects. We will line readings up with each beat, then test a computer model on whole runs it has not seen. We will record unclear results too. Our goal is to finish the HOSA poster by Jan 1, 2027, and the STEM board and presentation by the end of January.

_(175 words; limit 200)_

## Q5. How will you define and measure success?

Success means finding out whether Vascera can tell a pulsing salt-water tube from the same tube after a clamp stops the pulse. First we’ll move a metal disc in time with the pump to check that the coil can pick up a known beat. If that check fails, we’ll fix the setup and repeat it.

For our main test, the coil will sit 3 cm from the center of the tube. We’ll leave the pump running and measure the same spot after the clamp, alternating between open and closed. To count as a detection, the open tube’s average beat signal must exceed the closed tube’s by more than three times the background noise. The difference must also pass our statistical test across separate runs.

Our goal is to graph the results at 3, 5 and 7 cm for our STEM fair board by the end of January 2027. If the checks pass and no pulse stands out, we’ll report how small a signal the noise could hide. We’ll use that limit to decide what to change next.

_(177 words; limit 200)_

## TEAM-CONFIRM (the team fills these in before submitting)

- Q2 (in the answer): [TEAM-CONFIRM: is the loop already built? If yes, write "we built".]
- Q2 (notes): Model vessel (tubing loop, 2 balloons, 0.45% saline as the blood stand-in), syringe pushed by an MG996R servo ("a motor"): PROJECT.md s4 (build plan 2026-12-04). Written as a plan ("we will build") because only the build plan is documented and whether the loop is built is TEAM-CONFIRM (FACTS.md "Phantom and tests"; p1-copilot review of #80).
- Q2 (notes): TEAM-CONFIRM: loop build status (placeholder in the Engineering line). The team should reword this in their own voice (README s1).
- Q3 (in the answer): [TEAM-CONFIRM: Did we speak with healthcare staff, patients, or families? If so, what role and what did we learn?]
- Q3 (in the answer): [TEAM-CONFIRM: Did we ask people at school or in the community about their needs? If so, how and what did they say?]
- Q3 (notes): TEAM-CONFIRM: confirm any conversations or community needs-finding before submission; placeholders must be completed by the team.
- Q4 (in the answer): [TEAM-CONFIRM: Is the planned 93 mm coil wound, and is the loop built?]
