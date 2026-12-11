# mission/RULES-HOSA.md - HOSA Research Poster (2026-27), verified rules

Purpose: answer the open rule questions in MISSION.md 12.1 with verbatim quotes, URLs, and access dates. This file is evidence for layout, text and build decisions. When a rule is unclear, follow the **strictest reading** until the lead/advisor confirms.

Sources (checked 2026-12-09):
- **HOSA Research Poster ILC Guidelines (September 2026)**, PDF: `https://hosa.org/wp-content/uploads/2026/08/Research-Poster-26-27.pdf` (accessed 2026-12-09; 10 pages; 493,723 bytes; SHA-256 `7f680ce67ebd3b1610caf5c925996ac497d8e7d7600eb48d8ccd27469e753280`; footer "Research Poster ILC Guidelines (September 2026)").
- HOSA Competitive Event Digital Uploads page: `https://hosa.org/competitive-event-digital-uploads/` (accessed 2026-12-09). No file-size limit found in the page text captured.
- **Florida HOSA 2026-2027 Calendar of Events**, PDF: `https://www.flhosa.org/wp-content/uploads/2026/08/2026-2027-Calendar-of-Events.pdf` (accessed 2026-12-09; 3 pages; Rev. 8/31/26; 216,632 bytes; SHA-256 `63791a0bc9a761e10426695bf429170b7e64def3e6005a75834e7fa2ce1a2394`).

How to re-check any quote (do this before editing this file):
```
pip install pypdf
python scripts/check_rule_quotes.py <path-to-Research-Poster-26-27.pdf> --florida <path-to-Calendar-of-Events.pdf>
```
The script extracts the text of both PDFs with `pypdf`, normalizes whitespace/ligatures/quote marks, and fails if any quoted fragment in this file (40 characters or longer) is not found in a source PDF. Quotes come from `page.extract_text()`; jagged line breaks in the raw extraction are collapsed before matching. Quotes are reproduced with the source's own spelling, including its typos (`[sic]` is added only where a reader could think we typed the error).

---

## A. Non-negotiable / scored rules (verbatim)

### A1. Event, team, and the two rounds
> "Research Poster allows HOSA members to think critically about a health-related issue in their community, pose a research question surrounding the chosen topic, and conduct their own research on that topic. Each team will consist of 2-4 members, and they will develop a poster showcasing their findings. Round One will be an upload of their research poster which will be pre-judged virtually. The top teams from Round One will advance to Round Two where they will present their research to a panel of judges. Teams will be required to display their posters at ILC." (p.1, Event Summary)
> "Team Event: 2-4 competitors per team" (p.1)
> "Round Two: Required Display Time & Presentation (5 minutes)" (p.1)

Vascera meaning: the work must be framed as a health-related issue relevant to the team's community and as the team's own research. Do not claim clinical validation. Registration and team size stay advisor-confirmed.

### A2. Round One upload (format, deadline, pre-judging)
> "ONE team member uploads the poster (as a PDF) to the HOSA Digital Upload System by May 15 for ILC competition (see advisor regarding SLC requirements and deadlines)" (p.1)
> "Research Poster- as ONE PDF File." (p.4, rule 13)
> "If the upload is not submitted as a single PDF document, the judge will NOT view it and NO points will be awarded. In addition, any links or documents that are not accessible to the judge for viewing, no points will be awarded." (p.4, rule 13)
> "May 15 at midnight EST is the final deadline, and there will be NO EXCEPTIONS. We STRONGLY suggest not waiting until the last minute to upload online to avoid user challenges with the system." (p.4, rule 14)
> "For ILC, the digital materials uploaded by May 15 will be PRE-JUDGED. Competitors who do not upload materials are NOT eligible for the Round Two presentation portion of the competition and will NOT be given a competition appointment time at ILC" (p.4, rule 17)
> "Events featuring a required display time at the International Leadership Conference (ILC) are pre-judged in early June." (p.4, rule 18)

Vascera meaning: deliver exactly one PDF. Nothing the judge must click to get required content. ILC deadline is May 15, midnight EST; the Florida SLC process is separate (A9). Pre-judging happens in early June, so the PDF on a screen is what gets scored first.

### A3. Poster size / orientation (scored, Round Two)
> "Presentation Materials: Printed Research Poster (48”x36” landscape orientation). Notecards (optional)." (p.1)
> "Competitors will create the poster template (the file sent out to be professionally printed) in 48” x 36” landscape orientation." (p.3, rule 4)
> "Any computer program the team chooses to create the poster template is acceptable, as long as the final digital product can be saved as a PDF and the final printed product is 48” x 36” landscape orientation. Posters should be designed digitally and not hand-drawn." (p.3, rule 5)
> Rubric, Round Two, C.1 Poster Size (5 points): "Poster is 48” x 36” landscape orientation." scores 5; "Poster is not 48” x 36” and/or landscape orientation." scores 0. (p.10)

Vascera meaning: 48 in wide x 36 in tall, landscape. The PDF page must preserve that physical size. No portrait. Print material must take a push pin (A6).

### A4. Required poster content: eight components, and the word maximums
> "The research poster will contain the following eight (8) components:" (p.2, rule 3)

The eight components, with their requirement lines verbatim (p.2-3, rule 3):

| # | Component | Requirement lines (verbatim) |
|---|---|---|
| a | **TITLE** | "The title should highlight the research to be conducted by the team and gain the viewers' attention." / "The research poster should include the competitors’ names, HOSA Division, HOSA Chapter number, School Name, and Chartered Association." / "100 words maximum" |
| b | **ABSTRACT** | "250 words maximum (suggested)" |
| c | **METHODS** | "200 words maximum (suggested)"; must "Identify the target population.", "Explain how data was collected accurately.", "Explain how the data was analyzed.", "Explain possible errors and biases in the methods" |
| d | **RESULTS** | "200 words maximum (suggested)"; must "Use supportive charts and figures." |
| e | **CONCLUSIONS** | "200 words maximum (suggested)"; must "Explain the relevance of your findings to your community and our world." |
| f | **REFERENCES** | "List the literature cited that gave guidance to the project." / "American Psychological Association (APA) is the preferred resource in Health Sciences." / "100 words maximum (suggested)" |
| g | **ACKNOWLEDGEMENTS** | "Thank anyone who helped make the project possible." |
| h | **IMAGES** | see A5 |

Vascera meaning (strictest reading):
1. The 100-word maximum sits under **a. TITLE**, whose bullets include the identity block, so we apply the cap to the **whole title component**: title text plus the names/Division/Chapter/School/Association line. Title + identity must therefore fit in 100 words.
2. The printed poster **must** carry competitors' names, Division, Chapter number, School Name and Chartered Association (also checked in the Round One rubric, "Title" row, 5 points). This public repo must never contain personal information (CLAUDE.md, MISSION.md 5.5). **Build rule:** the repo keeps placeholders; BUILD reads a git-ignored local identity file (`mission/identity.local.json`, never committed) on the machine that renders the final PDF. See `deliverables/NEEDS-FROM-TEAM.md`.
3. Abstract/methods/results/conclusions/references are "maximum (suggested)". Treat every suggested maximum as a hard cap anyway (strictest reading; matches MISSION.md 12.3). Acknowledgements must name only real, documented support, with no personal/school identifiers in repo files.
4. The Round One rubric has **no word-count rows**; the maxima come from the content list above. Do not quote a rubric word-count row anywhere.
5. Citation style: HOSA says APA is "preferred" but does not require it, and the rubric only asks that "At least one reference is included on the poster." MISSION.md 12.3 says short Vancouver with numbered refs. This is a real conflict: keep MISSION's numbered in-text refs `[n]` (the gate G11 depends on them) and format the reference list in a compact APA-style entry so it also matches HOSA's preference; SCRIBE/INTEGRITY decide the final form. Flagged on the hub.

### A5. Images (count, type, quality)
> "Convert the data into graphs, tables, statistics, and/or quotes illustrating the findings. Include photos and illustrations that reflect the research. Use 2 to 5 images." (p.3, rule 3h)
> "Logos from community agencies involved in the research are acceptable." (p.3, rule 3h)
> "Photos typically print best at 300 dpi or greater and in TIFF format." (p.3, rule 8e)
> "Use italicized captions (in a minimum 18-point font) to help your readers distinguish your caption from the rest of your text. Adding captions will also help your readers understand what your image represents." (p.3, rule 8e)
> "Avoid long numeric tables." (p.3, rule 8e)
> Rubric, Round One, B.8 Images (10 points): "2-5 images (graphs, tables, illustrations, photos, logos, etc.) are included." scores 10; "0-1, or more than 5 images are included" scores 0. (p.8)

Vascera meaning: exactly 2-5 **counted** images, every one italic-captioned at 18 pt or larger, high resolution. A logo counts as an image under the rubric's own example list. Every counted image also carries an evidence chip (MISSION 10.6, stricter than HOSA).

### A6. Design, typography and printing
> "The items listed in rule #3 must be included, but colors, fonts, and overall design are at the discretion of the team." (p.3, rule 6)
> "Below are tips for poster design. These are suggestions only and NOT required:" (p.3, rule 8)

The suggested typography and layout tips (verbatim, p.3, rule 8):
> "Poster must be readable 3 feet away"
> "Title font size: Minimum 65 pt."
> "Heading font size: Minimum 48 pt."
> "All other text sizes: Minimum 24 pt., suggested 36-42 pt."
> "Use bold to provide emphasis, but avoid underlining and CAPITALS"
> "Most readers read top left to bottom, top right to bottom, in that order"
> "Use brief statements instead of complete sentences"
> "Write in active language, avoid using passive language"
> "Use third third-person point of view to provide readers with an objective perspective" [sic: the PDF repeats "third"]
> "Writing should be left justified."

Printing rules (numbered rules, not the "suggestions" list):
> "Avoid using dark backgrounds and patterns to help with printing costs and to be more visually appealing. Instead, use high-contrast colors on muted backgrounds." (p.3, rule 10)
> "To help costs, posters can be printed on matte/economy-style paper and do NOT need to be printed on high-glass paper. They can also be made of thin paper that is easily rolled up-"
> "there is no need for foam boards. As long as a push pin can attach the poster to the provided standing bulletin board at ILC, any printing material of the team’s choice can be used." (p.3-4, rule 11)

Vascera meaning: the 65/48/24 pt floors are **HOSA suggestions**, and design is explicitly at the team's discretion (rule 6). We still treat the floors as mandatory because the rubric scores appearance from 3 feet, and MISSION 10.3 sets higher tokens (title 112, section 58, body 27, caption 21, chip 20). **Our** stricter 18 pt caption floor comes from the italic-caption line in rule 8e plus MISSION 10.3/15.2, not from a general HOSA font rule. The Signal Noir dark canvas is allowed by rule 6 but conflicts with rule 10's "Avoid using dark backgrounds": the layout vote and the 25 % print proof must weigh this, and the print shop must confirm rich-black/ink cost. Print on matte, no foam board needed.

### A7. Round Two: required display time and the presentation
> "All competitors at the International Leadership Conference are required to attend the HOSA Project Display Time for this event, as scheduled per the conference program. Team members will stand with their posters and share their research with conference delegates. Failure to attend the Project Display Time will result in a 15-point deduction from Round Two." (p.4)
> "All teams will have five (5) minutes to attach their research poster to the provided standing bulletin board. HOSA will provide each team with four (4) push pins to attach the poster to the bulletin board. Only registered competitors will be allowed to set up the posters." (p.5)
> "Chartered Associations and ILC event staff can use different setup methods to showcase the research posters. These could include attaching the posters to walls, laying them flat on tables, or using other appropriate methods." (p.5)
> "Displays must be picked up by competitors as instructed. Any displays not picked up within the given timeframe will become the property of HOSA-Future Health Professionals and may be discarded." (p.5)
> "Round Two qualifying teams will report to the scheduled room at their team's assigned appointment time to present a five (5) minute prepared oral presentation to the judges. Teams will stand next to their poster for the presentation." (p.5)
> "During the five (5) minute prepared presentation, time cards will be shown with one (1) minute remaining, and time will be called at the end of the five (5) minutes" (p.5)
> "Use of index card notes during the presentation is permitted. Electronic notecards (on a tablet, smartphone, laptop, etc.) are allowed, but will not be shown to judges." (p.5)
> "All team members must take an active role in the presentation." (p.5)
> "a short, enthusiastic introduction to the research that draws the judges in and sets the stage for why the research is essential." (p.5, elevator pitch)
> "The presentation should be clearly connected to the poster content, but should not simply duplicate it." (p.5)
> "Highlight the salient points of the research- focus on key findings and implications." (p.5)
> "Scores from Round One will be added to Round Two to determine the final results." (p.5)
> "Bonus points will be awarded for proper dress. All team members must be properly dressed to receive bonus points." (p.1)

Vascera meaning: 5-minute prepared presentation, all members speak, notes allowed but never shown. **This PDF states no Q&A minutes**, so the talk kit must not promise "+ 2-minute Q&A" as a rule; plan a 5:00 script and treat questions as something that may happen outside the timed presentation. No equipment is promised; anything we bring must be self-supported and never block the poster. Dress code is scored as bonus.

### A8. Research year, ethics, originality
> "It is the team’s responsibility to obtain informed consent from any participants involved in their research. While formal IRB approval is not required for HOSA projects, competitors are expected to follow ethical research practices and document content appropriately." (p.2, rule 5)
> "The research must be conducted within the current HOSA membership year (July 1, 2026-May 15, 2027)." (p.2, rule 6)

Vascera meaning: bench/phantom work is in-window; no human or animal subjects, and no volunteer recordings (MISSION 5.6), even though HOSA does not require formal IRB approval. Do not backdate. No patient data.

### A9. State (Florida) vs ILC - SLC-specific deadlines
> "State Leadership Conferences. The competitor must check with their Local Advisor for all state-level processes used for competition, as digital uploads may or may not be required." (p.4, rule 16a)
> "If a competitor uses the HOSA Digital Upload System as a requirement at the SLC, the competitor MUST upload an ADDITIONAL time for ILC by May 15." (p.4, rule 16b)
> "Not using the HOSA Digital Upload System at a competitor’s State Leadership Conference is not an exception to the rule." (p.4, rule 16b)

Florida HOSA calendar (separate PDF, accessed 2026-12-09) gives general SLC dates, not a Research Poster upload deadline:
> "March 5, 2027 Online Registration Deadline for the 2027 State Leadership Conference (SLC) (All online registrations must be completed by 11:59pm on this date.)"
> "March 15, 2027 Postmark Deadline for SLC Payment, Registration Summary, and Forms (If hand-delivering, must be received in the State Office by 5pm on this date.)"
> "April 15 – 18, 2027 2027 State Leadership Conference (SLC) Marriott Orlando World Center – Orlando, Florida"
> "June 22 – 26, 2027 2027 International Leadership Conference (ILC) Pennsylvania Convention Center - Philadelphia, Pennsylvania"

Vascera meaning: do NOT assume the Florida SLC poster-upload deadline equals ILC May 15. The advisor must confirm Florida's SLC process and deadline. ILC itself is 2027-06-22 to 06-26.

---

## B. The 5 open questions (MISSION.md 12.1) - answers with the strictest reading

### Q1. What counts as a "research-related image"? Do charts count? Does the hero illustration count? Safe plan.
**What the rule says:** rule 3h says "Use 2 to 5 images." and the rubric lists "graphs, tables, illustrations, photos, logos, etc." (A5).

**Answer:** Charts, graphs, tables, illustrations, photos and logos are explicitly listed, so they count. A hero illustration counts if it is research-related (depicts the device, mechanism, method or findings) and carries an italic caption explaining what it represents. Decorative background art, bullet icons and the background field texture are not research-related images and must not be counted.

**Strictest-reading safe plan (adopt now):**
1. Count only items that are (a) a graph/chart/table/illustration/photo/logo and (b) directly support the research story, each with an italic caption of at least 18 pt.
2. The counted set follows MISSION.md 12.4 exactly: **F01 hero (research-related, captioned), F04 Detectability Atlas, F12 measured bench, F13 community map, and exactly one of F06/F07**. That is 5. Swapping in another figure (for example F03) is a proposal for the lead, not a change we make silently.
3. Method minis (F15/F22) stay inside one captioned Methods figure panel and stat tiles stay as text/graphic elements, so a strict judge cannot count them as extra images.
4. **The wordmark must be text-only.** The rubric names "logos" as images, and the MISSION 10.6 wordmark includes a spiral glyph; a strict judge could count that glyph as a logo and push us to 6 images (0 points). ART/JUDGE decision: text-only wordmark on the HOSA poster, or accept the glyph as the fifth image and drop one chart. Default: text-only.
5. No school/personal/agency logos in the public repo; agency logos only with advisor confirmation and a credit line in `design/CREDITS.md`.
6. Re-count against the rendered PDF before upload (G09 + a manual count of captioned images).

**Residual risk:** "images" is defined only by examples. Mitigation: only the 5 counted figures look like captioned images.

### Q2. HOSA's policy on AI use and any required disclosure
**What the rule says:** the September 2026 Research Poster ILC guideline contains **no AI wording**. Searched the extracted text (case-insensitive) for `artificial intelligence`, `AI` (word), `ChatGPT`, `generative`, `machine learning`, `large language`, `disclos`: **0 matches** each. The Digital Uploads page shows no AI policy in the captured text (accessed 2026-12-09). A general HOSA policy may exist outside this event guideline; it was not found in these sources.

**Answer:** no Research-Poster-specific AI disclosure requirement was found in the verified sources.

**Strictest-reading safe plan:** (a) make no false authorship claim either way; (b) keep `mission/AI-USE-LOG.md` complete (MISSION 5.8) and be ready to disclose tool assistance if asked; (c) the lead/advisor confirms HOSA's current general AI policy before SLC/ILC, and any required line goes in Acknowledgements or a form (identity-bearing parts stay out of this repo); (d) every displayed number and claim still passes the Integrity Firewall.

### Q3. PDF file-size or format limits for the upload
**What the rule says:** "Research Poster- as ONE PDF File." and the single-PDF penalty (A2). No MB limit appears in the guideline or the Digital Uploads page text captured.

**Answer:** format is explicitly one PDF. No file-size limit found in the verified sources.

**Strictest-reading safe plan:** one PDF, 48 x 36 in, fonts embedded, no required links. Keep it comfortably small (MISSION target under 25 MB; prefer under 10 MB) and check it opens on a clean machine. If the upload system states a limit at upload time, compress images without dropping below readable quality and keep the PPTX as the source of truth.

### Q4. Are QR codes, props or devices allowed at the Round Two display?
**What the rule says:** this PDF does not mention QR codes, props, demo devices, handouts or giveaways. It does say:
- "HOSA Conference Staff will provide equipment and supplies listed in Appendix I." (p.1)
- "Only registered competitors will be allowed to set up the posters." (p.5)
- "Use of index card notes during the presentation is permitted. Electronic notecards (on a tablet, smartphone, laptop, etc.) are allowed, but will not be shown to judges." (p.5)

**Answer:** the guideline neither allows nor forbids QR codes or props. Notes are allowed but not shown to judges. Only registered competitors may set up the display.

**Strictest-reading safe plan:** the poster PDF must stand alone. Do not rely on QR codes, props, phones shown to judges, laptops, or live demos for any required content. If a QR code or a dry device demo is wanted, confirm with the advisor/HOSA first and treat it as optional convenience only. No liquids or filled phantom at the display (MISSION 13.3, real-ISEF defaults).

### Q5. Florida SLC event-specific deadlines
**What the rule says:** the competitor must check with the Local Advisor for all state-level processes (A9). The Florida calendar gives general SLC dates only (March 5 registration, March 15 postmark, April 15-18 SLC) and no Research Poster upload deadline.

**Answer:** the Florida SLC Research Poster upload process and deadline are **UNCONFIRMED**.

**Strictest-reading safe plan:** treat ILC May 15 midnight EST as the outer hard deadline, be SLC-ready by the March 5, 2027 registration milestone, and ask the advisor now for the Florida portal and deadline. The internal project freeze stays 2026-12-28 / lead sign-off 2026-12-30 (MISSION.md 16.1).

---

## C. Build implications (for BUILD/SCRIBE/ART/QA)

- PDF: one file, 48 x 36 in landscape, no required external links.
- Counted images: exactly 5 research-related captioned images (MISSION 12.4 set). Method minis and stat tiles must not look like extra captioned images.
- Identity: the printed poster needs names, Division, Chapter, School, Association, and the whole title component is capped at 100 words. Repo keeps placeholders; a git-ignored local identity file supplies the real text at final render (NEEDS-FROM-TEAM row).
- Text floors: use MISSION token sizes; never below 18 pt for captions/chips; HOSA's 65/48/24 pt suggestions are treated as floors.
- Word caps: title component <= 100 (hard-scored content rule); abstract <= 250; methods/results/conclusions <= 200; references <= 100 (suggested maxima treated as caps).
- Citations: at least one reference on the poster (scored); keep numbered in-text refs, APA-style list (A4.5).
- Design: dark canvas allowed (rule 6) but rule 10 recommends avoiding dark backgrounds; record the print proof and ink cost. Matte paper, push-pin safe, no foam board required.
- Round Two: 5:00 presentation, no Q&A minutes in this guideline, all members speak, notes allowed but never shown, no equipment reliance.
- Privacy: no personal identifiers/school/chapter strings in public repo files.
- AI: no RP-specific disclosure found; keep AI-USE-LOG and be ready to disclose.

## D. Verification record

| What | Value |
|---|---|
| HOSA guideline URL | `https://hosa.org/wp-content/uploads/2026/08/Research-Poster-26-27.pdf` |
| Bytes / pages / SHA-256 | 493,723 / 10 / `7f680ce67ebd3b1610caf5c925996ac497d8e7d7600eb48d8ccd27469e753280` |
| Florida calendar URL | `https://www.flhosa.org/wp-content/uploads/2026/08/2026-2027-Calendar-of-Events.pdf` |
| Bytes / pages / SHA-256 | 216,632 / 3 / `63791a0bc9a761e10426695bf429170b7e64def3e6005a75834e7fa2ce1a2394` |
| Extraction | `pypdf.PdfReader(...).pages[i].extract_text()`, whitespace collapsed |
| Quote checker | `python scripts/check_rule_quotes.py <hosa.pdf> --florida <fl.pdf>` |

*Prepared by p1-opencode (QA-1/JUDGE) on 2026-12-09; every quote re-checked against the PDFs after reviewer CHANGES on PR #213. Not legal advice; advisor confirmation still required for SLC/registration/AI policy.*
