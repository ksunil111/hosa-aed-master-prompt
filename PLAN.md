# PLAN: The 3-Minute Map

**Public AED Accessibility and Bystander Readiness in Tampa Bay, Florida**
HOSA Research Poster 2026-27 · Working plan built by three agents (see KICKOFF-PROMPT.md)

| Section | Owner | Status |
|---|---|---|
| 1. Problem and Rationale | Agent A | Final |
| 2. Research Question and Hypotheses | Agent A | Final |
| 3. Community Research Design | Agent B | Approved |
| 4. Analysis Framework | Agent B | Approved |
| 5. Community Impact and Recommendation | Agent A | Final |
| 6. Timeline | Agent C | Approved |
| 7. Team Framework | Agent C | Approved |
| 8. Poster Mapping | Agent A | Final |
| 9. Risks and Fallbacks | Agent C | Approved |

---

## 1. Problem and Rationale

**The health issue.** Out-of-hospital cardiac arrest (OHCA) occurs when the heart suddenly stops pumping blood. Without immediate cardiopulmonary resuscitation (CPR) and defibrillation, the person dies within minutes. Survival falls sharply with every minute of delay to CPR and to defibrillation (Larsen et al., 1993).

**Why bystanders matter.** Emergency medical services (EMS) need several minutes to arrive. During that gap, the only person who can deliver a shock is a bystander with a public automated external defibrillator (AED). An AED helps only if three conditions hold at the same moment:
1. **Proximity:** it is close enough to retrieve quickly.
2. **Access:** the building that holds it is open and the device is not locked away.
3. **Awareness:** the bystander knows it exists and is willing to use it.

**The local gap.** AED placement is usually ad hoc, and many devices sit inside buildings that close at night. Prior work has shown that optimized placement covers more of a city than existing placement (Chan et al., 2013) and that building hours create large time-of-day coverage gaps (Sun et al., 2016). We found no published measurement of these conditions for our study area, and no local data on whether residents, especially adolescents, know where the nearest AED is.

**Fit with the HOSA rubric.** The rubric awards the top research-question score to a question that is "health-related, specific, and reflects an issue that needs addressing in the community." This project measures all three conditions in our own community, with data the team collects itself, and returns a concrete recommendation to local decision makers. Cardiac arrest occurs in every community, which supports the Conclusions requirement to explain "relevance... to your community and our world."

## 2. Research Question and Hypotheses

**Primary research question.** What proportion of the study area is within a 3-minute retrieval distance (100 m) of an accessible public AED during daytime hours compared with nighttime hours, and how aware of and willing to use public AEDs are community members?

**Sub-questions.**
- RQ1 (Proximity and access): What share of the study area is covered by an accessible AED at 12:00 PM versus 10:00 PM?
- RQ2 (Awareness): What share of respondents can correctly state where the nearest public AED is to a place they visit regularly?
- RQ3 (Willingness and training): What share would use an AED on a stranger, and does willingness differ by prior CPR/AED training?
- RQ4 (Age): Do adolescents (13-17) and adults (18+) differ in awareness and willingness?

**Hypotheses.**
- H1: Nighttime coverage is lower than daytime coverage, because most AEDs are inside buildings with limited hours.
- H2: Fewer than half of respondents can correctly locate the nearest public AED.
- H3: Respondents with prior CPR/AED training are more willing to use an AED than those without training.
- H4: Adolescents report lower awareness than adults.

All hypotheses are testable with the team's own census and survey data. Statistical tests for each are defined in Section 4 (Agent B).

## 3. Community Research Design (primary focus)

The project collects two kinds of original community data: (A) an **AED census**, a complete count of every public AED in a defined study area, and (B) a **community survey** of people who live, work, study, or spend time in that area. The survey covers every item the hypotheses need: awareness (Q3-Q5), willingness (Q7), training (Q9), and age group (Q1).

### 3.1 Study area selection and justification

The team chooses one bounded study area of **about 2-3 square miles** at the Dec 5-8 milestone (Section 6). Earlier team documents considered part of New Tampa (ZIP 33647); the final choice is the team's.

**Selection criteria.** The area must:
1. Be reachable safely by the team on foot or by car, mostly along sidewalks in public areas.
2. Contain a **mix of daytime-only buildings** (schools, offices, stores, clinics) **and homes**, so that a day vs. night difference can actually appear.
3. Include **public gathering places** (parks, a library or recreation center, shopping areas) where cardiac arrests in public are most likely and where AEDs are expected.
4. Have **clear borders** along major roads, so the boundary is easy to draw and to state in Methods.
5. Be small enough to census completely during winter break (about 2-3 sq mi; fallback 1-2 sq mi, Section 9).

**Recording the boundary.** Draw the boundary as one polygon layer in Google My Maps. For the analysis in Section 4, the simplest boundary is a rectangle (or two joined rectangles) whose corners are recorded as latitude/longitude pairs. In Methods, state the boundary roads and the area in square miles.

| Item | Value (fill in at Dec 5-8 milestone) |
|---|---|
| North / South / East / West boundary roads | ___ / ___ / ___ / ___ |
| Corner coordinates (SW and NE) | ___ |
| Area (sq mi) | ___ |
| Reason chosen (1-2 sentences, criteria 1-5) | ___ |

### 3.2 AED census protocol (no human subjects)

**Goal.** Record every AED in the study area that a member of the public could reach, and the hours it can be reached.

**Step 1. Desk list (before walking).** Build a list of every building and outdoor site in the area that might hold a public AED:
- The **PulsePoint AED** app (free; shows AEDs that owners have registered), any public county or city list of park AEDs, and building websites.
- From Google Maps: schools, libraries, recreation centers, parks and sports fields, gyms, places of worship, grocery stores, pharmacies, shopping centers, restaurants and fast-food outlets, hotels, gas stations and 24-hour stores, medical and dental offices, and government buildings.
- Add every place used in survey question Q3 (Section 3.3). **Each of those places must be checked in the census,** because survey answers are scored against it.

**Step 2. Field check.** Members visit each site **in pairs, in daylight, during open hours, in public areas only.**
- Look for the AED and its sign from the public area. If it is not visible, ask staff once, politely: *"Hello, we are high school students doing a community health project on public AEDs. Is there an AED here that the public could use in an emergency, and where is it kept?"*
- **Never open an AED cabinet or touch the device.** Many cabinets sound an alarm when opened, and some outdoor cabinets open only with a code from 911 dispatch. Opening one without an emergency could delay a real rescue.
- Photograph only the AED or its sign, and only with permission inside private businesses. Never photograph people.
- Record GPS coordinates with a phone map app at the AED's location (or at the building entrance closest to it).

**Step 3. Hours.** Record the hours the AED can be reached from the posted hours on the door, from staff, or from the website, in that order. **Night access is decided from posted hours, not by visiting at night.**

**Accessibility rules (used in Section 4).** An AED is *accessible* at a given hour if a member of the public could reach it without a staff key at that hour:

| AED situation | Daytime (Tue 12:00 PM) | Night (Tue 10:00 PM) |
|---|---|---|
| Public area of a building, during posted open hours | Accessible | Accessible only if open at 10 PM |
| Outdoor cabinet, unlocked or alarm-only | Accessible | Accessible |
| Outdoor cabinet opened with a code from 911 dispatch | Accessible, flagged "code-locked" | Accessible, flagged "code-locked" (also run without these, Section 4) |
| Restricted entry: schools, members-only gyms, gated-community clubhouses, or any site where visitors must be buzzed in or check in at a desk | Record with Restricted_entry = yes and Open = 0; counted only in sensitivity check S4 (Section 4.1) | Same |
| Behind staff-only doors, or staff say it is not for public use | Not public: record, but exclude | Not public: exclude |
| Hours could not be confirmed | Record as "unconfirmed"; use posted hours if any | Same |

If one site has **more than one** AED, record each AED as its own row with the same Site_name.

**Quality check.** A second pair re-checks a random **20% of sites** without seeing the first record. Agreement on the key fields (AED present, indoor/outdoor, open at 12 PM, open at 10 PM) is reported as percent agreement.

**Census data sheet (Google Sheets, one row per AED).**

| Column | Content |
|---|---|
| AED_ID | A01, A02, ... |
| Date_checked | YYYY-MM-DD |
| Checked_by | Member number (1-4), never names |
| Site_name | Public name of the business or building |
| Site_type | School / library / recreation / park or field / gym / place of worship / grocery or pharmacy / shopping / restaurant / hotel / gas or 24-hour store / medical / government / other |
| Address | Street address of the site |
| Latitude, Longitude | Decimal degrees, e.g., 28.1234, -82.3456 |
| Indoor_outdoor | Indoor / outdoor |
| Exact_spot | Matches survey Q5 choices: entrance or lobby / near restrooms / front desk / fitness area / outside wall cabinet / other (describe) |
| Cabinet | None / unlocked / alarm-only / code-locked (911) / key-locked |
| Sign_visible_from_entrance | Yes / no |
| Hours_MonFri, Hours_Sat, Hours_Sun | e.g., 06:00-22:00, or 24h |
| Open_Tue_12PM | 1 = accessible, 0 = not |
| Open_Tue_10PM | 1 = accessible, 0 = not |
| Hours_source | Posted sign / staff / website / unconfirmed |
| Status_light | Green / red / not visible (look only; never open) |
| Pad_expiry_visible | Date if readable without opening / not visible |
| In_PulsePoint | Yes / no / not checked |
| Survey_place | Yes if this site is one of the Q3 places |
| Photo | Yes / no |
| Notes | Anything unusual |
| Restricted_entry | Yes / no (see the restricted-entry rule above). Last column, so the column letters used in `templates/grid-formulas.md` do not change |

A second sheet, **Places_checked**, lists every site visited (including sites with **no** AED), with Site_name, Site_type, Latitude, Longitude, AED_found (yes/no), and Survey_place (yes/no). Section 4 needs sites without AEDs as well.

### 3.3 Community survey

**Target population.** People aged **13 and older** who live, work, attend school, or regularly spend time in the study area. The two comparison groups are **adolescents (13-17)** and **adults (18+)**.

**Sample size.** Target **n = 150**, with a minimum usable n = 100 (Section 9). With n = 150, a percentage near 50% is estimated within about **±8 percentage points** (95% confidence). With n = 100 the margin is about ±10 points. Aim for at least 50 respondents in each age group so that H4 can be tested.

**Recruitment (only team members collect responses).**
- **Online:** one Google Forms link and QR code, shared through the chapter, family and neighborhood networks, and community groups **with the group administrator's permission**. Recruiting inside a school requires the school's permission first.
- **In person:** at community events or public places **with the organizer's or manager's permission**, in pairs, using the same form on a phone or tablet. A paper copy with identical questions is the backup, typed into the form the same day with that session's collection code.
- Do not approach people in unsafe settings, and do not offer gifts or rewards for taking part.

**Google Forms settings.** Do not collect email addresses. Do not require sign-in. Do not ask for names, addresses, or phone numbers anywhere in the form.

**Collection code.** The first item is a short-answer field, "Collection code (filled in by the research team; do not change)." It identifies the collection session, never the person. The online link is a Google Forms pre-filled link with the code `ONLINE`. Each in-person session (one pair, one place, one day) gets its own code (`P01`, `P02`, ...), entered by the collector before handing over the device and also written on that session's paper copies. The Survey Lead keeps a session log (code, date, place type) in the team Drive folder, not in this repository.

**Full question list (about 4 minutes).**

| # | Question | Answer choices |
|---|---|---|
| Code | Collection code (filled in by the research team) | `ONLINE` (pre-filled link) or in-person session code `P01`, `P02`, ... |
| Consent | Consent page (wording below) | Agree / Do not agree (ends survey) |
| Q1 | What is your age group? | 13-17 / 18-24 / 25-44 / 45-64 / 65+ |
| Q1a | (Only if 13-17) Parent or guardian permission page (wording below) | My parent/guardian gives permission / No (ends survey) |
| Q2 | Do you live, work, attend school, or regularly spend time in [study area, described by its neighborhood names and boundary roads, with a small map image]? | Yes / No (ends survey) |
| Info | *An AED (automated external defibrillator) is a portable device that can restart a heart that has suddenly stopped. It gives spoken instructions, and it only delivers a shock if it detects a rhythm that needs one.* [picture of the standard AED sign] | (no answer) |
| Q3 | Which of these places in [study area] do you visit most often? | List of about 10-15 public places chosen from the desk list (each one must be checked in the census) / Other |
| Q4 | Is there an AED at that place that the public could use? | Yes / No / Not sure |
| Q5 | (Only if Q4 = Yes) Where exactly is it? | Entrance or lobby / near restrooms / front desk / fitness area / outside wall cabinet / other (type) / I don't know exactly |
| Q6 | How confident are you that you could find an AED within 2 minutes if someone collapsed near you in [study area]? | 1 (not at all) to 5 (very) |
| Q7 | If a stranger near you collapsed and was not breathing normally, and an AED was nearby, how likely is it that you would get it and use it? | 1 (very unlikely) to 5 (very likely) |
| Q8 | What would be the main reason you might NOT use an AED? | Afraid of hurting the person / not sure how to use it / would not know where to find one / worried about legal trouble / I would use one / other |
| Q9 | Have you ever had CPR or AED training? | Yes, in the last 2 years / Yes, more than 2 years ago / No |
| Q10 | True or false: you need formal training to use an AED. | True / False / Not sure (correct: False) |
| Q11 | True or false: an AED only shocks if the person's heart rhythm needs a shock. | True / False / Not sure (correct: True) |
| End | Education screen: recognize cardiac arrest, call 911, start hands-only CPR, use the nearest AED (Section 5) | "I have read this" (counted for Section 5) |

**Scoring awareness (H2).** Q4 and Q5 are scored **after the census is complete**, against the census record for the place chosen in Q3:
- If the census found an AED at that place: **correct** = Q4 "Yes" and Q5 matches the census Exact_spot.
- If the census found no public AED there: **correct** = Q4 "No".
- "Not sure" or "I don't know exactly" = not correct (the person does not know).
- Q3 "Other" cannot be checked; those respondents are left out of H2 only, and the number left out is reported.
- If the place has **more than one** AED, a Q5 answer matching any of them is correct.
- A typed "other" answer in Q5 is judged separately by two team members against the census Exact_spot and Notes. It counts as correct only if both agree.

**Choosing the Q3 places.** Pick 10-15 places from the desk list that many people visit, for example grocery stores, the library, recreation centers, parks, gyms, pharmacies and shopping centers.
- Spread them across the study area and across site types.
- Do not pick only places already known to have an AED. A fair awareness test includes places where the right answer turns out to be "No".

**Consent page wording (adults and teens).**
> We are a team of high school students doing a HOSA community health research project about public AEDs (automated external defibrillators) in [study area]. If you agree, you will answer about 12 multiple-choice questions, which takes about 4 minutes. Taking part is completely voluntary. You may skip any question except the few that guide you through the survey, and you may stop at any time. We do not ask for your name, email, address, or any information that identifies you, so your answers are anonymous. Results will only be reported as group totals on a research poster and in a summary shared with local public-safety agencies. There are no known risks. At the end you will see a short guide on how to help someone whose heart has stopped. Questions? Contact the research team at [team contact address, added on the live form only, never in this repository].
> - I am 13 or older, I have read this information, and I agree to take part.
> - I do not agree. (ends the survey)

**Parent or guardian permission wording (ages 13-17).**
> Your teen has been invited to take an anonymous 4-minute survey for a high school HOSA research project about public AEDs. It asks about AED awareness, willingness to use an AED, and CPR training. It does not ask for names or any identifying information, and your teen may stop at any time. Results are reported only as group totals.
> - I am the parent or guardian of this participant, and I give permission for them to take part.
> - I do not give permission. (ends the survey)

For in-person recruitment of 13-17 year olds, the parent or guardian completes this page in person, or the teen brings a signed paper permission slip with the same wording. Slips are stored separately from answers and are never linked to them.

### 3.4 Optional community partners

The study does **not** depend on any partner (Section 9). Partners can add data and receive the results.

| Partner (public offices) | What to ask for | How to contact |
|---|---|---|
| Local fire rescue (city and/or county) | Any public AED registry for the study area; typical EMS response time; whether outdoor AED cabinets use 911 codes; interest in the results | Official public contact form or main office email on the agency website |
| City or county parks and recreation | List of park AEDs and cabinet type | Same |
| Public library system / recreation centers | Confirm AED location and hours; permission to post the survey QR code | Branch or center manager, in person or by phone |
| Community and neighborhood associations | Permission to share the survey link | Group administrator |
| Local CPR training providers (e.g., American Heart Association, Red Cross chapters) | Free CPR/AED class information to include on the education screen | Website contact form |

**Email template (one member sends; formal tone).**
> Subject: High school HOSA research project on public AED access in [study area]
> Hello, we are a team of high school HOSA students studying how easily residents of [study area] could reach a public AED during the day and at night. We would be grateful for [the specific request]. We will share our final map and findings with your office in January 2027. Thank you for your time. [Team contact address; sender's first name only]

Florida's public records law also allows anyone to request public records from government agencies. This is an option for registry or response-time data, but replies may arrive after the deadline.

### 3.5 Ethics: consent, anonymity, data storage, and fieldwork safety

- **Consent.** Every participant sees the consent page first. Ages 13-17 also need parent or guardian permission (Section 3.3). This follows the HOSA requirement that the team obtain informed consent from any participants and follow ethical research practices.
- **Anonymity.** No names, emails, addresses, phone numbers, or exact home locations are collected. Results are reported only as group totals. No individual answer is quoted in a way that could identify a person.
- **Data storage.** Survey responses stay in the Google Form's response sheet inside a Google Drive folder shared **only with the four team members**. **Raw survey data and consent records are never committed to this public repository.** Only aggregated results (percentages, counts, maps) may be added here. Paper permission slips are kept by the Survey Lead in a sealed envelope, separate from answers. Raw responses and slips are deleted or shredded after the competition season ends.
- **Census data.** The census records buildings and devices, not people, so it involves no human subjects. Business names and addresses are public information.
- **Fieldwork safety.** Work in pairs, in daylight, in public areas, and tell a parent or guardian the route beforehand. Never enter staff-only areas, never open AED cabinets, and leave politely if asked.

**Advisor (verified by Agent A).** The 2026-27 Research Poster guidelines do not require advisor approval of the research design; formal IRB approval is not required, but informed consent and ethical practice are. The guidelines do tell teams to check with their local advisor for **state-level competition processes** (digital upload rules and deadlines) and printing. The team should confirm the January 23 state-level requirements with the chapter advisor.

## 4. Analysis Framework

All analysis uses free tools: **Google Sheets** for the numbers and **Google My Maps** for the maps. No coding is required.

### 4.1 Coverage: day vs. night (RQ1, H1)

**Why a grid of points.** Google My Maps cannot draw exact 100 m circles or measure the overlap between them. Instead, the team covers the study area with evenly spaced points and checks, for each point, whether an accessible AED is within 100 m. Coverage is the share of points that pass. This works the same way as measuring the area inside the circles, and it can be done entirely in Sheets.

**Step 1. Make the grid (sheet "Grid").** Use one point every **100 m**. Each point stands for 1 hectare (100 m x 100 m, about 0.0039 sq mi), so a 2-3 sq mi area has about 520-780 points.
- Latitude step = 100 / 111,000 = **0.000901** degrees.
- Longitude step = 100 / (111,000 x cos(latitude)) = about **0.00102** degrees in Tampa (latitude about 28 degrees N).
- In one cell, with the SW corner in cells K1 (latitude) and K2 (longitude) and the number of rows/columns of points in K3 and K4:
  `=ARRAYFORMULA(SPLIT(FLATTEN(SEQUENCE(K3,1,K1,0.000901)&","&SEQUENCE(1,K4,K2,0.00102)),","))`
  This lists every latitude/longitude pair. Copy it and paste as values. K3 = ROUNDUP((NE latitude - SW latitude) / 0.000901) + 1, and K4 is calculated the same way using longitude.
- Columns: A Point_ID, B Lat, C Lon, D Inside (1 = inside the study area and on land, 0 = outside the boundary or in a lake or pond). With a rectangular boundary, every point is inside. Otherwise, import the grid into My Maps, see which points fall outside or in water, and set those to 0.

**Step 2. Distance to the nearest accessible AED.** In the census sheet, create named ranges (Data > Named ranges) for the latitude column (`AED_LAT`), longitude column (`AED_LON`), Open_Tue_12PM (`AED_DAY`) and Open_Tue_10PM (`AED_NIGHT`). Then, in Grid row 2:
- E2 (distance in meters, daytime):
  `=ARRAYFORMULA(IFERROR(MIN(FILTER(SQRT(((AED_LON-C2)*111000*COS(RADIANS(B2)))^2+((AED_LAT-B2)*111000)^2),AED_DAY=1)),99999))`
- F2 (covered in the day): `=IF(E2<=100,1,0)`
- G2 and H2: the same two formulas with `AED_NIGHT` in place of `AED_DAY`.
- Fill down to the last point. The formula uses a flat-map distance, which is accurate to within about 1% at these short distances.

**Step 3. Coverage numbers.**
- Daytime coverage (%) = `=AVERAGEIFS(F2:F,D2:D,1)`. Nighttime coverage (%) = `=AVERAGEIFS(H2:H,D2:D,1)`.
- Covered area (sq mi) = number of covered inside points x 0.003861.
- **H1 result** = daytime coverage minus nighttime coverage, in percentage points. The census is a complete count of the study area, not a sample, so no significance test is needed. The difference is the measured difference under the stated rules (100 m, posted hours).

**Step 4. Second measure: public places covered.** Apply the same distance formula to the Places_checked sheet (Section 3.2). Report how many public places have an accessible AED within 100 m during the day vs. at night (for example, "18 of 40 places by day, 6 of 40 at night"). This shows who is affected, not only land area, which matters because much of a suburban area is homes, roads, and water.

**Step 5. Sensitivity checks (report alongside the main result).**
- S1: Night coverage **without** code-locked (911) cabinets.
- S2: Coverage at **200 m** (about a 5.5-minute round trip at walking pace), a looser standard.
- S3: Coverage **without** AEDs whose hours were "unconfirmed".
- S4: Coverage **with** restricted-entry AEDs counted (Restricted_entry = yes) during their site's open hours. This shows how much coverage depends on places most people cannot simply walk into.

**Step 6. Maps (Google My Maps).** Import the Grid sheet twice (layer "Day" and layer "Night"), styling points by the covered column (green = covered, red = not covered). Add the AED layer from the census sheet and the boundary polygon. My Maps imports up to about 2,000 rows per layer, which is enough for this grid.

**Step 7. Top-5 placement map (Section 5).** Make a Candidates sheet listing public sites where a 24/7 outdoor AED could reasonably go, for example parks, fire stations, 24-hour stores, gas stations, transit stops, and library or recreation-center exteriors. Work in a **copy of the whole Sheets file** (named "Scenario"), so the real census data never changes; the candidate list goes in a Candidates sheet inside that copy. For each candidate:
- Gain = the number of inside grid points that are **not covered at night** and lie within 100 m of the candidate:
  `=SUMPRODUCT((Grid!D2:D=1)*(Grid!H2:H=0)*(SQRT(((Grid!C2:C-C2)*111000*COS(RADIANS(B2)))^2+((Grid!B2:B-B2)*111000)^2)<=100))` (candidate latitude in B2, longitude in C2).
- Choose the candidate with the largest gain. Add it as a new row in the **AEDs sheet of the copy** with Open_Tue_12PM = 1 and Open_Tue_10PM = 1, and delete it from Candidates. The Grid columns and every candidate's gain then recalculate on their own. Choose again, and repeat until 5 are chosen. (Adding the pick to the AEDs sheet matters: the Grid formulas read only that sheet, so a pick placed anywhere else would never change the gains.) Step-by-step instructions and a test case: `templates/grid-formulas.md`, Step 8.

  Recomputing after each choice stops two picks from covering the same gap twice. This is the step-by-step ("greedy") version of the ranking rule in Section 5.
- Ties: if two candidates have the same gain, choose the one with more public places (Places_checked) within 100 m, and report the tie in Methods.
- Report night coverage before the new AEDs and after each one (1, 2, ... 5).

### 4.2 Survey statistics (RQ2-RQ4, H2-H4)

**Cleaning (report each count).** Remove responses that did not consent, answered "No" to Q2, or are ages 13-17 without parent permission. Among online responses (code `ONLINE`), remove exact duplicates (identical answers to every question) submitted within the same minute, keeping the first. Responses with an in-person code (`P01`, `P02`, ...) are never removed as duplicates, because different people at the same session may share a device and give the same answers. Report the number removed and the final n by source (online vs. in person). Final n = the number left.

**Derived yes/no variables (new columns).**
- Adolescent = Q1 is 13-17; Adult = any other age group.
- Correct_location = scored against the census as defined in Section 3.3 (blank if Q3 = "Other").
- Willing = Q7 is 4 or 5; Not willing = 1-3.
- Trained = Q9 is either "Yes" answer; Untrained = "No".

**H2 (awareness).** p = share with Correct_location = yes, among scorable respondents.
- 95% confidence interval: `p ± 1.96*SQRT(p*(1-p)/n)`.
- H2 is supported if the **upper** end of the interval is below 50%.

**H3 (training and willingness)** and **H4 (age and awareness).** Build a 2 x 2 table with `COUNTIFS`:
- H3: Trained/Untrained x Willing/Not willing.
- H4: Adolescent/Adult x Correct/Not correct.
- Expected count for each cell = (row total x column total) / grand total.
- p-value = `=CHISQ.TEST(observed_range, expected_range)`. Use alpha = 0.05.
- A hypothesis is supported only if p < 0.05 **and** the percentages differ in the predicted direction (trained more willing; adolescents less aware).
- If any expected count is below 5, use Fisher's exact test with a free online 2 x 2 calculator instead, and say so in Methods.
- Also report the plain percentages for each group. Judges read percentages faster than p-values.

**Descriptive results (no test needed).**
- Q6: average confidence.
- Q8: the most common barriers to using an AED.
- Q10-Q11: the percent answering correctly.
- How many respondents viewed the education screen (for Section 5).

**Optional combined number (simple, clearly labeled).**
- Bystander-ready night coverage ≈ night coverage x share Correct_location x share Willing.
- This is a rough estimate that assumes the three parts are independent. It turns the whole study into one headline number, for example: *"At night, only about X% of the area is both covered and likely to be served by a bystander who knows where the AED is and would use it."*

**Optional registry check.** Report the share of AEDs found in the census that appear in the PulsePoint AED app, and any registered AEDs that could not be found.

### 4.3 Errors and biases to report in Methods

1. The census may miss AEDs kept out of public view.
2. Posted hours may differ from real access.
3. Straight-line distance understates real walking distance (walls, fences, doors, stairs). The 100 m rule is therefore generous, and true coverage is likely lower.
4. Online and in-person recruitment reaches people who choose to answer (self-selection). Health-minded people may be over-represented.
5. Survey answers are self-reported. Willingness to act may be higher than real behavior.
6. Results describe one study area and may not apply elsewhere.

### 4.4 Tools and owners

| Step | Tool | Output | Owner (Section 7) |
|---|---|---|---|
| Grid, distances, coverage, sensitivity checks | Google Sheets | Day/night coverage %, covered sq mi, places covered | Mapping Lead |
| Day/night maps, top-5 map | Google My Maps | Map images for the poster | Mapping Lead |
| Top-5 greedy selection | Google Sheets (Scenario and Candidates sheets) | 5 sites + coverage gain table | Mapping Lead with Analysis Lead |
| Survey cleaning and scoring | Google Sheets | Clean dataset, Correct_location column | Survey Lead |
| Confidence intervals, chi-square tests | Google Sheets (`CHISQ.TEST`); online Fisher calculator if needed | Statistics table | Analysis and Poster Lead |
| Charts | Google Sheets charts | Bar charts for H2-H4 | Analysis and Poster Lead |

**Planned figures (2-5 images in total; see the image rule in Section 8):**
1. Day vs. night coverage map (side by side, as one image).
2. Survey bar chart: awareness and willingness by age group and by training.
3. Top-5 placement map with the coverage-gain table.

## 5. Community Impact and Recommendation

**Product returned to the community.**
1. **Coverage map:** every public AED in the study area, with 100 m retrieval circles, shown for daytime and nighttime.
2. **Top-5 placement map:** the five locations where a new 24/7 accessible AED (for example, an outdoor cabinet) would cover the most currently uncovered area at night. Chosen by a transparent step-by-step rule (Section 4.1, Step 7): pick the candidate site that covers the most uncovered nighttime area within 100 m, count that area as covered, then re-rank and repeat until five are chosen.

3. **One-page brief:** key findings, the two maps, and three plain-language recommendations.

**Who receives it.** The local fire department, the city or county emergency management office, and any participating community organizations. Delivery by email with the brief attached, and an offer to present in person.

**Awareness outreach during the study.** At the end of the survey, each respondent sees a short educational screen: how to recognize cardiac arrest, call 911, start hands-only CPR, and use an AED. The number of respondents who view it is reported as a direct community-impact measure.

**What counts as impact on the poster.** Number of AEDs mapped, coverage gap identified, number of residents surveyed and educated, and the recommendation delivered (with any response from the agency acknowledged on the poster, as the guidelines allow).

## 6. Timeline (December 5, 2026 - January 23, 2027)

**Deadline.** The team's records list **Saturday, January 23, 2027** as the regional deadline for uploading the poster PDF. This plan uploads one day early, on **Friday, January 22**, and keeps January 23 as a buffer. The exact date, upload portal, and file rules must be confirmed with the chapter advisor by December 8 (milestone M1; see Section 3.5). If the real upload date is earlier, use Plan B below.

**Working assumptions** (each member confirms or corrects these at the first check-in):
- Winter break runs about **December 21 - January 1**, and school resumes about January 4. Check the school calendar.
- No team work on **December 24, 25, 31, or January 1**. Each member lists any travel or unavailable dates by December 8.
- Time per member: about 1 hour on school days, 3-4 hours on weekend days, and about 3 hours on break workdays.
- **Holiday hours.** Many places change their hours between December 24 and January 1. The census records each site's **regular** posted hours, not holiday hours (Section 3.2, Step 3).
- **Schools and government offices close over the break.** Their AEDs are checked during December 14-20, by front office visit after classes, by phone, or from the website.

| Dates | Main work | Lead(s) | Milestone (done when) |
|---|---|---|---|
| Sat Dec 5 - Tue Dec 8 | Merge Sections 3-4 and this section. Choose the study area (Section 3.1). Assign the four roles (in the team chat, not in this repo). Confirm the upload date and rules with the chapter advisor (Section 3.5). Create the shared Drive folder and task tracker. | All | **M1 (Dec 8):** boundary drawn in My Maps; deadline confirmed; roles assigned |
| Wed Dec 9 - Sun Dec 13 | Finish the census desk list and pick the 10-15 Q3 places. Build the census sheet and Places_checked sheet. Build the survey in Google Forms; pilot it with 3-5 people and delete the pilot answers. Send partner emails (Section 3.4). Build the grid and distance formulas on 3 made-up AEDs. | Census, Survey, Mapping | **M2 (Dec 13):** survey link tested by all 4 members; partner emails sent; formulas work on test data |
| Mon Dec 14 - Sun Dec 20 | Survey goes live online (Mon Dec 14). Check schools and government buildings first (they close over the break). Census weekend on Dec 19-20. Draft the poster Introduction and Methods text, which do not depend on results. | All; Analysis/Poster for drafts | **M3 (Dec 20):** at least 50% of desk-list sites checked, including every school and government building; 30+ responses |
| Mon Dec 21 - Wed Dec 23 | Census of the remaining sites. In-person survey at public places with the manager's or organizer's permission. Start the 20% re-check. | Census, Survey | **M4 (Dec 23):** 80%+ of sites checked; 60+ responses |
| Thu Dec 24 - Sun Dec 27 | Holiday. Optional: share the survey link online only. | - | - |
| Mon Dec 28 - Wed Dec 30 | Finish the census and the 20% re-check. Enter real AEDs into the coverage sheet as they come in. Set up the 48" x 36" poster template. | Census, Mapping, Analysis/Poster | **M5 (Dec 30):** census complete (hard milestone; survey scoring depends on it) |
| Thu Dec 31 - Fri Jan 1 | Holiday. | - | - |
| Sat Jan 2 - Sun Jan 3 | Buffer: fill census gaps and make a survey push. | All | **M6 (Jan 3):** census locked; 100+ responses |
| Mon Jan 4 - Fri Jan 8 | Survey closes Fri Jan 8 at 11:59 PM (extension only to Sun Jan 10 if n < 100). Day/night coverage, places covered and sensitivity checks S1-S3. Follow-up email to partners with interim coverage numbers (Tue Jan 5). | Mapping, Survey, Census | **M7 (Jan 8):** survey closed (target 150); coverage numbers final |
| Sat Jan 9 - Wed Jan 13 | Clean and score the survey. Run confidence intervals, chi-square or Fisher tests, and charts. Run the step-by-step top-5 selection. | Survey, Analysis/Poster, Mapping | **M8 (Jan 13):** all figures and tables final |
| Thu Jan 14 - Sun Jan 17 | Full poster draft: Results, Conclusions, Abstract (written last), References, Acknowledgements. | All; assembled by Analysis/Poster | **M9 (Jan 17):** full draft in the shared folder |
| Mon Jan 18 - Thu Jan 21 | All 4 members review the draft (comments by Jan 18). Revise and proofread. Check it against the rubric and format rules (one PDF, 48" x 36" landscape, image count, text size). Export a test PDF on Jan 18. Presentation run-throughs on **Tue Jan 19** and **Thu Jan 21**, with every member speaking. | All | **M10 (Jan 21):** final PDF approved by all 4 |
| Fri Jan 22 | Upload the PDF and save a screenshot of the confirmation. | Analysis/Poster (backup: Survey) | **M11 (Jan 22):** uploaded |
| Sat Jan 23 | Deadline. Buffer only. | - | - |

**Plan B: the upload is due earlier (for example, about January 8).** Decide by December 8.
- Shrink the study area to 1-2 sq mi now and set the survey target to n = 100.
- Census complete Dec 30 (unchanged). Survey closes Sun Jan 3.
- Coverage numbers and survey statistics Jan 3-5; poster draft Jan 5-6; upload one day before the deadline.
- Drop the optional parts first (the combined number and the registry check in Section 4.2, and check S2).

## 7. Team Framework

Roles are numbered here. Names are assigned in the team chat, never in this public repository.

| Role | Main responsibilities | Also owns | Backup |
|---|---|---|---|
| Member 1: Census Lead | Desk list, walking routes, census data sheet and Places_checked sheet, building hours, Q3 place list (with the Survey Lead) | Partner emails and the January follow-up (Section 3.4) | Mapping Lead |
| Member 2: Mapping Lead | Grid, distance formulas, day/night coverage, sensitivity checks, maps, top-5 selection (with the Analysis and Poster Lead) | Scheduling the 20% census re-check with a pair that did not do the first check | Census Lead |
| Member 3: Survey Lead | Google Form, consent and parent permission pages, pilot, recruitment, response tracking, survey cleaning and scoring | Consent and permission records; security of raw survey data (Section 3.5) | Analysis and Poster Lead |
| Member 4: Analysis and Poster Lead | Confidence intervals, chi-square and Fisher tests, charts, poster layout, references (APA), assembling the abstract | Final PDF check and upload (M11) | Survey Lead |

These owners match the tools and owners table in Section 4.4.

**Shared duties.** Everyone walks census routes in pairs and helps recruit survey respondents.

**Poster writing split.**
- Introduction: Analysis and Poster Lead.
- Methods: Census Lead (census) and Survey Lead (survey).
- Results: Mapping Lead (maps) and Analysis and Poster Lead (statistics).
- Conclusions: drafted together, edited by the Analysis and Poster Lead.

**Round Two speaking parts (5 minutes).**
- Member 1: the problem and the study area.
- Member 2: the coverage results and the maps.
- Member 3: survey methods and results.
- Member 4: conclusions and the recommendation.

Every member also prepares to answer judges' questions on any part, because judges may ask anyone.

**Check-ins.**
- Kickoff on December 5-8.
- From December 14 to January 21: two 15-minute check-ins a week (for example, Sunday and Wednesday evenings), online or in person.
- Each lead reports what is done, what is next, and what is blocked, compared with the milestones in Section 6.

**Task tracker.** A shared sheet in the team's Drive folder (task, owner, due date, status), updated before each check-in.

**When something slips.** A missed milestone is raised at the next check-in, and the team agrees on a new date. If a lead is unavailable for more than 2 days, their backup takes over their tasks.

**Decisions.** Changes to the research question or methods need agreement from all four members and are recorded in this file through a pull request.

## 8. Poster Mapping

| Poster section (HOSA guidelines) | Source in this plan | Content |
|---|---|---|
| Title | Header | "The 3-Minute Map: Public AED Accessibility and Bystander Readiness in Tampa Bay, Florida", with names, division, chapter, school, and chartered association (on the printed poster only, not in this repo) |
| Abstract (~250 words) | Sections 1-5 | Purpose, design, key findings, conclusion |
| Introduction / Purpose | Section 1 | OHCA, time-to-defibrillation, the three conditions, local gap |
| Research Question | Section 2 | Primary question and hypotheses |
| Methods | Sections 3-4 | Target population, how data was collected (census + survey), how it was analyzed |
| Results | Section 4 output | Day vs. night coverage figure, survey charts, statistics table |
| Conclusions (~200 words) | Section 5 | Interpretation, top-5 recommendation, relevance to community and world |
| References | Below | APA format |
| Acknowledgements | Section 5 | Community organizations that took part |

**Layout.** Three columns, landscape, 48" x 36". The day vs. night coverage map is the central visual. Text in bullet points, readable from about 3 feet.

**Verified against the official 2026-27 guidelines (Agent A).**
- Images: the rubric requires **2-5 images** (graphs, tables, illustrations, photos, logos). Plan: 3 figures (Section 4.4) plus at most 2 logos.
- Minimum font sizes: title 65 pt, headings 48 pt, all other text 24 pt (36-42 pt suggested). Captions italic, at least 18 pt. Use bold for emphasis; avoid underlining and capitals.
- Methods covers all five parts: target population, data collection, analysis, how results are shared (Section 5), and errors/biases (Section 4.3).
- AI use: check the HOSA General Rules and Regulations before submission; if AI assistance must be disclosed, add it to Acknowledgements.

## 9. Risks and Fallbacks

| Risk | Fallback | Owner |
|---|---|---|
| The upload deadline is earlier than January 23 | Switch to Plan B (Section 6). Decide by December 8. | All |
| Upload rules or the deadline for January 23 are unclear (Section 3.5: the guidelines point teams to their advisor for upload rules and deadlines) | Ask the chapter advisor by December 8 for the exact upload date, portal, and file rules. Advisor review of the research design is not required. | Analysis and Poster Lead |
| County EMS does not share cardiac arrest or response-time data | Not required. The core study uses only census and survey data; cite published survival figures instead. | Census Lead |
| Partners do not reply | Not required (Section 3.4). Send one follow-up on January 5. Acknowledge only organizations that took part. | Census Lead |
| A member is away or sick during the break | Collect unavailable dates by December 8. The backup in Section 7 takes over. Census pairs are rescheduled into the Jan 2-3 buffer. | All |
| Holiday hours and closures distort the census | Record regular posted hours, not holiday hours. Check schools and government buildings before December 21. | Census Lead |
| Rain or bad weather on census days | Move to the next workday or the Jan 2-3 buffer. Never walk in unsafe weather. | Census Lead |
| Fieldwork safety | Pairs, daylight, public areas only. Tell a parent or guardian the route. Never open AED cabinets (Section 3.5). | All |
| Building staff refuse to confirm AED location or hours | Record "unconfirmed" and use posted hours. Report the count of unconfirmed AEDs as a finding about access, and run check S3 (Section 4.1). | Census Lead |
| Unclear access (code-locked cabinets, unconfirmed hours) | Apply the accessibility rules in Section 3.2. Report sensitivity checks S1 and S3 (Section 4.1). | Mapping Lead |
| Very few AEDs found | Still a valid result, because low coverage is a finding. Report the count and the number of places checked. | Mapping Lead |
| Study area too large to finish by December 30 | At M3 (December 20), if fewer than 50% of sites are checked, shrink to a smaller, clearly bounded area (about 1-2 sq mi) and state the boundary in Methods. | Census Lead |
| Low survey response | Check at M4 (December 23): below 60 responses means adding in-person sessions with permission. The close date can be extended to Sun Jan 10 at the latest; coverage analysis continues in parallel. Minimum usable n = 100. | Survey Lead |
| Recruiting at school or at events without permission | Get permission from the school or organizer first; otherwise recruit online only. | Survey Lead |
| Spam, duplicate, or out-of-area online responses | Share the link only through groups that gave permission. Q2 screens out people outside the study area. Apply the cleaning rules in Section 4.2 and report how many responses were removed. | Survey Lead |
| Minors without parent or guardian permission | Exclude those responses. The consent page requires parent or guardian permission for ages 13-17. | Survey Lead |
| Many respondents choose "Other" in Q3 | Review after the first 30 responses and add the common answers to the Q3 list (each new place must also be checked in the census). Report how many answers could not be scored. | Survey Lead |
| Small groups make chi-square unreliable | Use Fisher's exact test (Section 4.2). | Analysis and Poster Lead |
| Data loss or accidental edits | Keep everything in the shared Drive folder. Make a dated copy of each sheet at every check-in. Type paper surveys into the form the same day. | Survey Lead and Census Lead |
| Poster PDF problems (wrong size, file too large, missing fonts) | Export a test PDF on January 18 and check its page size, file size, and text. Upload on January 22, not on the deadline day. | Analysis and Poster Lead |
| Rules on using AI | Check the HOSA General Rules and Regulations. If AI assistance must be disclosed, add it to Acknowledgements (Section 8). | Analysis and Poster Lead |
| Schedule slip | Use the buffer days (Jan 2-3 and Jan 23). The Introduction and Methods are drafted early (December 14-20). If time is short, drop the optional parts first: the combined number, the registry check, and check S2. | All |

The May 15, 2027 date in MASTER-PROMPT.md Part 1 is the international-level (ILC) upload deadline. This plan is built around the January 23, 2027 regional deadline.

---

## References (APA)

Chan, T. C. Y., Li, H., Lebovic, G., Tang, S. K., Chan, J. Y. T., Cheng, H. C. K., Morrison, L. J., & Brooks, S. C. (2013). Identifying locations for public access defibrillators using mathematical optimization. *Circulation, 127*(17), 1801–1809. https://doi.org/10.1161/CIRCULATIONAHA.113.001953

Larsen, M. P., Eisenberg, M. S., Cummins, R. O., & Hallstrom, A. P. (1993). Predicting survival from out-of-hospital cardiac arrest: A graphic model. *Annals of Emergency Medicine, 22*(11), 1652–1658. https://doi.org/10.1016/S0196-0644(05)81302-2

Sun, C. L. F., Demirtas, D., Brooks, S. C., Morrison, L. J., & Chan, T. C. Y. (2016). Overcoming spatial and temporal barriers to public access defibrillators via optimization. *Journal of the American College of Cardiology, 68*(8), 836–845. https://doi.org/10.1016/j.jacc.2016.03.609

**Reference check.** All three references were verified against Crossref on December 5, 2026 (authors, title, journal, volume, issue, pages, year, DOI).

**Add only if used on the poster** (every reference must also be cited in the poster text):
- If the registry check (Section 4.2) is reported: PulsePoint Foundation. (n.d.). *PulsePoint AED* [Mobile app]. https://www.pulsepoint.org/
- If a public records request (Section 3.4) is used: Public Records, Fla. Stat. ch. 119 (2026).
