# STEM fair requirements (2026-27 baseline; fair unconfirmed)

## Status and scope

The team has not identified its STEM fair or confirmed that it is affiliated with Society for Science/Regeneron ISEF. The 2027 ISEF International Rules below are a reference baseline only. Society for Science states that the rules apply to ISEF and Society-affiliated fairs, and that affiliated fairs may add requirements. The actual fair, category, forms, prior-approval process, display rules, and deadlines remain **UNCONFIRMED**.

MagPerf is currently scoped to bench testing with a saline phantom; no human or animal testing, human/animal tissue, or patient data is planned. It is a research prototype, not a diagnostic device. Existing test dates and records must be represented accurately. Do not backdate approvals. Before further experimentation, the Adult Sponsor should review the documented work and consult the selected fair's SRC about applicable requirements and how to document work already completed.

## Official sources

Checked 2026-12-08; the rules pages link the 2027 rules and 2027 forms.

- Society for Science, International Rules landing page: https://www.societyforscience.org/isef/international-rules/
- 2027 Rules and Guidelines: https://www.societyforscience.org/isef/international-rules/rules-and-guidelines/
- Rules for All Projects: https://www.societyforscience.org/isef/international-rules/rules-for-all-projects/
- Hazardous Chemicals, Activities or Devices: https://www.societyforscience.org/isef/international-rules/hazardous-chemicals-activities-or-devices/
- Engineering and Invention Projects Guide: https://www.societyforscience.org/isef/international-rules/engineering-and-invention-projects-guide/
- 2027 Forms and form timing: https://www.societyforscience.org/isef/forms/
- 2027 Display and Safety Rules: https://www.societyforscience.org/isef/international-rules/display-safety-rules/
- ISEF Rules Wizard: https://ruleswizard.societyforscience.org/

## Review, forms, and timing

- The 2027 Rules for All Projects state that every project needs a Checklist for Adult Sponsor (Form 1), Student Checklist (Form 1A), Research Plan/Project Addendum, Approval Form (Form 1B), and Student Support Disclosure Form (Form 2A). Each team member completes Form 1B. The research plan must be completed before experimentation.
- All projects are subject to SRC review and approval. The Adult Sponsor must evaluate which forms are required and whether committee approval is required before experimentation. Do not assume that bench/phantom work is exempt from review.
- For a chemical, device, or activity that falls under the hazardous-activity rules, the student must work with a Direct Supervisor or Qualified Scientist on a risk assessment before experimentation; the risk assessment is documented on Form 3. The rules require suitable supervision and safe handling. The fair's SRC must determine whether MagPerf's electronics, servo pinch points, saline near electronics, or other planned apparatus trigger additional requirements or pre-approval.
- If the scope changes, stop and consult the Adult Sponsor/SRC before collecting data. Human-participant device testing, surveys, interviews, or collection of personal/health data can trigger IRB review and Form 4; animal, tissue, or biological-agent work has separate rules and forms. None of these activities is part of the current MagPerf plan.
- Form 2C applies when research is conducted or mentored at a regulated research institution, industrial setting, or other work site covered by the rules. Form 7 applies to continuation/research-progression projects. The Rules Wizard and the local SRC should be used to resolve the team's exact form set.
- The 2027 Forms page says forms should generally be completed and signed before research; Forms 2C, 5B, 7, and the abstract are exceptions completed later. The rules do not provide this team's local fair submission calendar. Obtain actual dates from the selected fair; the end-of-January project target in `PROJECT.md` is an internal milestone, not a competition deadline.

## Display and notebook baseline

These are ISEF display rules, not confirmed rules for the team's unidentified fair:

- Maximum project dimensions: 76 cm deep, 122 cm wide, and 240 cm high, including supporting structures and any table used. Demonstrations must remain within the booth.
- Chemicals and liquids, including water, and biological materials may not be displayed at ISEF. Do not plan to display saline, a filled phantom, or other liquids; use properly credited photographs or diagrams if approved by the fair. The apparatus itself must pass the fair's safety review.
- ISEF electrical rules require protective enclosures, insulated/inaccessible energized parts, and an accessible means to disconnect power; exposed live circuits over 36 V are not allowed. The local fair may be stricter.
- ISEF prohibits QR codes, contact details, active internet connections, and several forms of promotional or identifying material on the display. Graphics must be individually credited; AI-created or AI-modified graphics require the specified attribution.
- A project data book and research paper are not required by ISEF but are strongly recommended; regional and local fairs may require them. Keep dated notes, raw CSVs, apparatus/settings, changes, failures, and analysis versions. For continuation work, the current-year display must not include raw data from previous years.
- Check the actual fair's rules for display size, physical prototype demonstrations, powered equipment, photographs, personal identifiers, and any required display forms before building the board.

## Generative AI (ISEF baseline; actual fair policy unconfirmed)

The 2027 Rules for All Projects state that AI may be used as a project resource but must be cited and acknowledged, and that project materials must be the students' own work and words. They prohibit generative AI from writing the research plan, abstract, poster, or citations. This is an ISEF / Society-affiliated-fair baseline, not a confirmed rule for the team's unidentified fair. The repository contains AI-assisted working drafts; do not treat them as ready-to-submit student-authored material.

Before submission, check the selected fair's AI policy with the Adult Sponsor, follow its disclosure and acknowledgment requirements, and have students independently develop the research plan, abstract, poster text, and citations in their own words. Verify every citation against its source; do not use generated references. Source: Society for Science, [Rules for All Projects](https://www.societyforscience.org/isef/international-rules/rules-for-all-projects/) (2027 rules; reviewed 2026-12-08).

## MagPerf readiness checklist

| Requirement | Current repository evidence | Still needed |
|---|---|---|
| Fair, affiliation, category, deadlines | `PROJECT.md`, section 7 | Identify the fair and category; confirm local/affiliated status and obtain its current rules and calendar from the advisor. |
| Generative AI and authorship | AI-assisted working drafts are present in this repository; the applicable fair's AI policy is unconfirmed. | Confirm local rules and disclosures. If the ISEF baseline applies, students must write the research plan, abstract, poster, and citations themselves; cite/acknowledge AI used as a resource and verify all references. |
| Research question and plan | `deliverables/RESEARCH-QUESTION.md`; `competition/stem-fair-plan.md` | Obtain the team's original research plan (`NEEDS #2`); reconcile the plan with work already completed before any new runs. |
| Risk assessment and approvals | `competition/stem-fair-plan.md`, section 6 | Adult Sponsor and fair SRC to classify the electronics, servo, saline setup, and any display/demo; complete required forms without backdating. Record exact voltage/current, enclosure, pinch-point protection, and spill controls. |
| Data and reproducibility | `data/bench/`; `research/analysis/`; `competition/stem-fair-plan.md` | The external-coil dataset is not yet in the repository. Use only measured, documented runs for results; keep simulated/modelled data labelled and separate. Finish the planned pipeline and validation before making claims. |
| Logbook / data book | `inputs/2026-12-06-logbook-export.md` and `data/bench/RUNS.md` | Maintain a current, dated record and ask the fair whether it requires a particular notebook, data book, or research paper format. |
| Display and presentation | No STEM-fair-specific board is documented yet | After confirming local rules, prepare a board and presentation that meet the actual fair's size, safety, citation, and display requirements. Do not use HOSA's 48 x 36 inch poster dimensions as a STEM-fair rule. |

## MagPerf-specific safety and claim boundaries

- Keep work on the saline phantom and bench apparatus. No human, animal, tissue, or patient-data testing is authorized by this requirements summary.
- Have the Adult Sponsor/SRC assess electrical exposure, enclosure, servo pinch points, and saline/electronics separation. A low-voltage USB supply does not by itself establish that the overall apparatus is exempt from fair review.
- Report sensor observations as phantom/bench findings only. Do not infer clot detection, PE detection, clinical performance, or diagnostic benefit.
