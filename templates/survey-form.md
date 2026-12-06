# Survey Form Template (Google Forms, ready to paste)

Source: PLAN.md Section 3.3. Build this once in Google Forms, test it with all 4 members (milestone M2), then make the pre-filled `ONLINE` link.
Replace every `[study area]` with the area's plain name (for Q2, add its neighborhood names, boundary roads and a small map image). Replace `[Q3 place 1]` to `[Q3 place 15]` with places from the census desk list, spread across the area and across site types, and not only places already known to have an AED (PLAN.md Section 3.3). **Every Q3 place must also be checked in the census.**
Never put real names, emails, or the team contact address in this repository.

---

## Part A. Build the form: sections and branching

Google Forms branching works by **section**. In each branching question, open its menu (⋮) and choose **"Go to section based on answer"**. To end the survey early, send the answer to **"Submit form"**.

| Section | Contains | Where it goes next |
|---|---|---|
| 1. Start | Code, Consent | Consent "I agree" → Section 2. "I do not agree" → Submit form |
| 2. Age | Q1 | 13-17 → Section 3. Every other age group → Section 4 |
| 3. Parent or guardian permission | Q1a | Permission given → Section 4. No → Submit form |
| 4. Study area | Q2 | Yes → Section 5. No → Submit form |
| 5. About AEDs | Info block, Q3, Q4 | Q4 "Yes" → Section 6. "No" or "Not sure" → Section 7 |
| 6. AED location | Q5 | After section 6 → continue to Section 7 |
| 7. Your views | Q6-Q11 | After section 7 → continue to Section 8 |
| 8. How to help | Education screen, "I have read this" | Submit |

**Required questions.** Only the items the form needs to route people are required: Code, Consent, Q1, Q1a, Q2 and Q4. Everything else is optional, matching the consent wording ("You may skip any question except the few that guide you through the survey").

---

## Part B. Every item, word for word

### Section 1. Start

**Code** — Short answer. Required.
- Title: `Collection code (filled in by the research team; do not change)`
- Response validation: Regular expression → Matches → `^(ONLINE|P[0-9]{2})$`. Error text: `Please hand the device back to the research team.`

**Consent** — Multiple choice. Required. Put this text in the question's description:

> We are a team of high school students doing a HOSA community health research project about public AEDs (automated external defibrillators) in [study area]. If you agree, you will answer about 12 multiple-choice questions, which takes about 4 minutes. Taking part is completely voluntary. You may skip any question except the few that guide you through the survey, and you may stop at any time. We do not ask for your name, email, address, or any information that identifies you, so your answers are anonymous. Results will only be reported as group totals on a research poster and in a summary shared with local public-safety agencies. There are no known risks. At the end you will see a short guide on how to help someone whose heart has stopped. Questions? Contact the research team at [team contact address, added on the live form only].

- Title: `Do you agree to take part?`
- Options:
  - `I am 13 or older, I have read this information, and I agree to take part.` → Section 2
  - `I do not agree.` → Submit form

### Section 2. Age

**Q1** — Multiple choice. Required.
- Title: `What is your age group?`
- Options: `13-17` (→ Section 3) / `18-24` / `25-44` / `45-64` / `65+` (each → Section 4)

### Section 3. Parent or guardian permission

**Q1a** — Multiple choice. Required. Description:

> Your teen has been invited to take an anonymous 4-minute survey for a high school HOSA research project about public AEDs. It asks about AED awareness, willingness to use an AED, and CPR training. It does not ask for names or any identifying information, and your teen may stop at any time. Results are reported only as group totals.

- Title: `Parent or guardian permission`
- Options:
  - `I am the parent or guardian of this participant, and I give permission for them to take part.` → Section 4
  - `I do not give permission.` → Submit form

In person: the parent or guardian completes this page, or the teen brings a signed paper slip with the same wording. Slips are stored separately and never linked to answers (PLAN.md Section 3.5).

### Section 4. Study area

**Q2** — Multiple choice. Required.
- Title: `Do you live, work, attend school, or regularly spend time in [study area]?`
- Options: `Yes` → Section 5 / `No` → Submit form

### Section 5. About AEDs

**Info** — Title and description item (no answer), with an image item of the standard AED sign directly below it:

> An AED (automated external defibrillator) is a portable device that can restart a heart that has suddenly stopped. It gives spoken instructions, and it only delivers a shock if it detects a rhythm that needs one.

**Q3** — Multiple choice. Optional. Turn on the **"Other"** option.
- Title: `Which of these places in [study area] do you visit most often?`
- Options: `[Q3 place 1]` … `[Q3 place 15]` (10-15 places), then Other

**Q4** — Multiple choice. Required (it routes the form).
- Title: `Is there an AED at that place that the public could use?`
- Options: `Yes` → Section 6 / `No` → Section 7 / `Not sure` → Section 7

### Section 6. AED location

**Q5** — Multiple choice. Optional. Turn on **"Other"** (it covers "other (type)").
- Title: `Where exactly is it?`
- Options: `Entrance or lobby` / `Near restrooms` / `Front desk` / `Fitness area` / `Outside wall cabinet` / `I don't know exactly` / Other

These options match the census sheet's `Exact_spot` column, so answers can be scored against the census.

### Section 7. Your views

**Q6** — Linear scale 1 to 5. Optional. Labels: 1 = `Not at all confident`, 5 = `Very confident`.
- Title: `How confident are you that you could find an AED within 2 minutes if someone collapsed near you in [study area]?`

**Q7** — Linear scale 1 to 5. Optional. Labels: 1 = `Very unlikely`, 5 = `Very likely`.
- Title: `If a stranger near you collapsed and was not breathing normally, and an AED was nearby, how likely is it that you would get it and use it?`

**Q8** — Multiple choice. Optional. Turn on **"Other"**.
- Title: `What would be the main reason you might NOT use an AED?`
- Options: `Afraid of hurting the person` / `Not sure how to use it` / `Would not know where to find one` / `Worried about legal trouble` / `I would use one` / Other

**Q9** — Multiple choice. Optional.
- Title: `Have you ever had CPR or AED training?`
- Options: `Yes, in the last 2 years` / `Yes, more than 2 years ago` / `No`

**Q10** — Multiple choice. Optional. (Answer key for scoring: False.)
- Title: `True or false: you need formal training to use an AED.`
- Options: `True` / `False` / `Not sure`

**Q11** — Multiple choice. Optional. (Answer key for scoring: True.)
- Title: `True or false: an AED only shocks if the person's heart rhythm needs a shock.`
- Options: `True` / `False` / `Not sure`

Do not show the answer keys on the form. They are for the Survey Lead only.

### Section 8. How to help

**Education screen** — Title and description item:

> **If someone collapses and is not breathing normally:**
> 1. **Call 911** (or have someone call), and send someone to get the nearest AED.
> 2. **Push hard and fast** in the center of the chest: about 100-120 pushes a minute. This is hands-only CPR.
> 3. **Turn on the AED** as soon as it arrives and follow its spoken instructions. It will only shock if a shock is needed.
> 4. Keep going until help arrives.
>
> Free hands-only CPR videos and classes are offered by the American Heart Association and the American Red Cross.

**Read check** — Checkbox. Optional. One option: `I have read this`. The count of checked boxes is the Section 5 impact measure.

---

## Part C. Google Forms settings checklist

Check each item before the M2 test (Dec 13).

- [ ] **Settings → Responses → Collect email addresses:** *Do not collect*.
- [ ] **Limit to 1 response:** OFF (it forces a Google sign-in).
- [ ] **Allow response editing:** OFF.
- [ ] **Restrict to users in [school or organization]:** OFF. If the form is made with a school account, check this, or people outside the school cannot open it.
- [ ] **Presentation → Show progress bar:** ON.
- [ ] **Presentation → View results summary:** OFF (respondents must not see others' answers).
- [ ] **Confirmation message:** `Thank you for helping our community be ready for cardiac emergencies.`
- [ ] **Make this a quiz:** OFF.
- [ ] **Default → Make questions required by default:** OFF (set the required items by hand, as listed above).
- [ ] No question asks for a name, email, address, phone number, or school.
- [ ] **Responses → Link to Sheets:** create the response sheet inside the team-only Drive folder (PLAN.md Section 3.5).
- [ ] **Branching test:** each member runs one path. Test five paths: does not agree; age 13-17 with no permission; Q2 "No"; Q4 "Yes" (sees Q5); and Q4 "Not sure" (skips Q5). Then delete all test responses (Responses → ⋮ → Delete all responses).

## Part D. Collection-code links

1. **Online link:** ⋮ → **Get pre-filled link** → type `ONLINE` in the Code box → **Get link** → **Copy link**. Share only this link and its QR code online.
2. **In-person sessions:** use the normal (not pre-filled) link. Before handing over the device, the collector types the session code (`P01`, `P02`, ...). Write the same code at the top of that session's paper copies.
3. **Session log** (in the team Drive folder, never in this repository): code, date, and place type. Example row: `P01 | 2026-12-21 | library (with permission)`.
