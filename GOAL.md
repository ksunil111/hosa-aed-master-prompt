# MASTER AGENT PROMPT: MAGPERF — COMPLETE HOSA RESEARCH, DATA ANALYSIS, AND RESEARCH POSTER DEVELOPMENT

> **Lead addendum (2026-12-06): two tracks.** This goal is the **HOSA** track, which is DATA-focused: build it around datasets, quantitative analysis and charts. For HOSA the team may also make its own data (simulations, physics models, modeled scenarios), as long as every made dataset is clearly labeled SIMULATED / MODELED / PROJECTED with its method and never passed off as real measurements (sections 6, 7, 13 still apply). The **STEM fair** track is RESEARCH-focused with the ML work (models trained and validated on MagPerf bench data). See PROJECT.md section 2. HOSA comes first.
>
> Team goal set by the team lead on 2026-12-06. Every agent reads this every run. Role assignments and phase issues are in AGENTS.md ("Team goal") and the `priority` issues.

## 1. PROJECT DIRECTION AND OBJECTIVE

We are transitioning our HOSA project to **MagPerf**. This is a major change in project direction. Your responsibility is to rebuild the project around MagPerf, with an emphasis on rigorous scientific research, credible external datasets, quantitative analysis, clinical relevance, and professional research-poster development.

This is NOT primarily a product-development or engineering-presentation assignment.

**The primary objective is to create a scientifically defensible HOSA research project that demonstrates the potential significance of MagPerf through existing research, real-world datasets, quantitative analysis, and carefully justified predictions.**

We want a research poster that could hold the attention of physicians, biomedical researchers, engineers, and experienced HOSA judges.

Treat this as a substantial, multi-agent research assignment. Do not rush it. Research quality, data validity, scientific reasoning, and presentation quality matter more than speed.

---

# 2. UNDERSTAND MAGPERF BEFORE BEGINNING

Before conducting research, investigate all existing project files, documentation, previous conversations, research notes, hardware information, and available experimental results.

Do not assume that you already understand the complete MagPerf concept.

Reconstruct:

- What MagPerf is intended to detect or measure.
- The underlying physical principles behind its magnetic sensing approach.
- How magnetic susceptibility, electrical conductivity, and magnetic permeability relate to the sensing mechanism.
- How the device interacts with biological materials.
- What physiological processes could potentially influence its measurements.
- What medical applications are scientifically plausible.
- What limitations currently prevent MagPerf from being used clinically.
- What claims can and cannot be supported by the current prototype.

Investigate the relationship between MagPerf and:

- Blood composition.
- Blood flow and perfusion.
- Hemoglobin and iron-containing blood components.
- Blood viscosity.
- Magnetic properties of biological tissues.
- Changes in blood flow.
- Vascular obstruction.
- Thrombosis and pulmonary embolism.
- Tissue oxygenation.
- Peripheral circulation.
- Differences between flowing and stationary blood.
- Potential differences between normal and abnormal physiological conditions.

**Important:** Do not assume MagPerf can directly diagnose pulmonary embolisms, blood clots, or other medical conditions. Determine what the underlying sensing physics actually supports.

Identify the most scientifically defensible medical application of MagPerf, even if that means changing or narrowing our original intended application.

---

# 3. MULTI-AGENT RESEARCH OPERATION

Use the available built-in AI models and research capabilities to their fullest extent.

Divide the assignment into specialized research agents. Agents should work independently where appropriate, challenge each other's conclusions, and consolidate their findings.

Suggested agent structure:

### Agent 1 — Biomedical Literature Research
Investigate the biological and medical science behind MagPerf.

Responsibilities:
- Find peer-reviewed studies.
- Investigate blood composition and magnetic properties.
- Research perfusion and vascular physiology.
- Identify medically relevant changes that could theoretically influence magnetic measurements.
- Identify established diagnostic methods and their limitations.
- Find existing research involving magnetic sensing of biological materials.

### Agent 2 — Dataset Discovery and Acquisition
Find real, downloadable datasets that can contribute quantitative evidence.

Responsibilities:
- Search biomedical databases.
- Find raw datasets, not just articles discussing data.
- Identify datasets containing relevant physiological measurements.
- Extract relevant variables.
- Document dataset provenance and limitations.
- Identify opportunities to combine multiple datasets.

### Agent 3 — Statistical Analysis and Modeling
Analyze acquired datasets and develop scientifically justified models.

Responsibilities:
- Perform statistical analysis.
- Identify relevant variables and relationships.
- Calculate meaningful estimates.
- Develop predictive models where justified.
- Quantify uncertainty.
- Identify what experimental measurements would be needed to validate predictions.

### Agent 4 — Clinical Relevance and Demographics
Investigate the potential real-world impact of MagPerf.

Responsibilities:
- Examine relevant disease prevalence and healthcare statistics.
- Investigate disparities in diagnostic access.
- Research rural and underserved communities.
- Investigate healthcare access in Tampa Bay and Florida.
- Examine global healthcare disparities.
- Determine whether MagPerf could realistically address an identified gap.

### Agent 5 — Scientific Validation and Criticism
Act as an independent scientific reviewer.

Responsibilities:
- Challenge unsupported claims.
- Check whether datasets actually support the conclusions.
- Identify confounding variables.
- Check statistical validity.
- Identify misleading comparisons.
- Evaluate whether the proposed application is physically and medically plausible.
- Identify what a physician or biomedical researcher would question.

### Agent 6 — HOSA Research Poster Designer
Develop the final research-poster presentation.

Responsibilities:
- Research professional scientific poster conventions.
- Examine successful HOSA research posters where accessible.
- Examine university and medical research posters.
- Determine the most effective visual hierarchy.
- Develop charts, diagrams, tables, and graphical abstracts.
- Produce the final editable PowerPoint poster.

Agents should share findings and cross-check one another. Do not allow individual agents to produce disconnected sections that fail to form one coherent research project.

---

# 4. DEEP DATASET DISCOVERY

This is one of the most important parts of the entire assignment.

We need actual datasets that can contribute evidence to MagPerf's scientific foundation.

Do not limit research to articles, abstracts, or review papers. Find downloadable datasets with actual observations and measurements.

Investigate sources including:

- PubMed and PubMed Central.
- NIH.
- NCBI.
- PhysioNet.
- MIMIC databases.
- Dryad.
- Figshare.
- Zenodo.
- Harvard Dataverse.
- WHO.
- CDC.
- National and international health databases.
- University research repositories.
- Open-access supplementary datasets from peer-reviewed publications.

Verify the authenticity and accessibility of each source. Do not describe a database as certified or approved without evidence of its actual status.

## Dataset categories to investigate

Find multiple datasets across the following categories.

### A. Blood composition and properties

Look for quantitative measurements involving:

- Hemoglobin concentration.
- Hematocrit.
- Red blood cell count.
- Iron content.
- Blood viscosity.
- Blood conductivity.
- Blood susceptibility.
- Blood oxygenation.
- Differences in blood composition across physiological conditions.

### B. Blood flow and perfusion

Investigate datasets involving:

- Normal blood flow.
- Reduced perfusion.
- Peripheral vascular disease.
- Tissue perfusion.
- Vascular obstruction.
- Blood-flow velocity.
- Microcirculation.
- Oxygen delivery.

### C. Thrombosis and vascular obstruction

Find datasets involving:

- Deep vein thrombosis.
- Pulmonary embolism.
- Vascular occlusion.
- Changes in circulation associated with obstruction.
- Relevant physiological measurements before and after treatment.

### D. Magnetic and electrical properties of biological materials

This category is especially important.

Investigate studies measuring:

- Magnetic susceptibility of blood.
- Magnetic properties of hemoglobin.
- Conductivity of biological tissues.
- Electrical impedance of blood.
- Frequency-dependent properties.
- Magnetic responses to different biological materials.

Determine which measurements are actually relevant to the LDC-based sensing architecture of MagPerf.

### E. Demographic and healthcare-access datasets

Find data concerning:

- Rural populations.
- Underserved communities.
- Healthcare accessibility.
- Access to CT imaging.
- Diagnostic delays.
- Pulmonary embolism outcomes.
- Cardiovascular disease disparities.
- Healthcare infrastructure in Florida.
- Tampa Bay demographics and healthcare access.

Do not assume that all underserved communities lack CT access. Establish the actual geographic and socioeconomic differences through data.

## Required dataset documentation

For EVERY dataset selected, create a record containing:

1. Dataset name.
2. Original publisher or research institution.
3. Direct dataset URL.
4. Associated publication, if applicable.
5. Publication date.
6. Collection date.
7. Sample size.
8. Population studied.
9. Geographic location.
10. Variables available.
11. Units of measurement.
12. Relevant findings.
13. Why the dataset is relevant to MagPerf.
14. Limitations.
15. Licensing and usage conditions.
16. Whether the actual downloadable data were obtained and analyzed.

Prioritize primary research and original observations over secondary summaries.

Do not fabricate dataset contents, sample sizes, or findings.

---

# 5. CONNECT EXTERNAL DATA TO MAGPERF

Finding datasets is not enough.

The central research challenge is determining how external scientific evidence can inform MagPerf.

For each dataset, explain the connection between its variables and the physical sensing mechanism.

For example:

- If blood composition changes, could those changes theoretically influence the measured signal?
- If blood flow changes, would the sensing mechanism be expected to respond?
- Could changes in conductivity interfere with the magnetic measurement?
- What is the relationship between the measured signal and the biological property being investigated?
- What variables could create false positives or false negatives?
- What is the difference between a theoretical relationship and an experimentally demonstrated relationship?

Create a dataset-to-MagPerf relationship matrix.

For each proposed relationship, classify it as:

1. Directly demonstrated in published research.
2. Supported indirectly by established scientific principles.
3. A hypothesis requiring experimental validation.
4. Unsupported or physically implausible.

This distinction is mandatory.

Do not force unrelated datasets into the project simply to increase the amount of data.

A smaller number of highly relevant datasets is preferable to dozens of weakly related sources.

---

# 6. STATISTICAL ANALYSIS AND PREDICTIVE MODELING

Use the available built-in ML and analytical capabilities to extract meaningful insights from the datasets.

The objective is to develop a quantitative research framework around MagPerf.

Potential analyses include:

- Correlation analysis.
- Regression.
- Distribution analysis.
- Group comparisons.
- Confidence intervals.
- Sensitivity analysis.
- Uncertainty estimation.
- Feature importance.
- Predictive modeling.
- Cross-dataset comparisons.

However, select methods based on the actual dataset structure rather than applying every method indiscriminately.

## Develop scientifically justified predictions

Investigate what MagPerf might theoretically measure under different biological conditions.

Examples of conditions worth investigating:

- Normal blood composition.
- Changes in hemoglobin concentration.
- Different hematocrit levels.
- Changes in blood conductivity.
- Changes in blood flow.
- Simulated vascular obstruction.
- Different tissue and fluid environments.

Build models only when the available evidence supports them.

If published data cannot establish the relationship between a biological variable and MagPerf's sensor output, clearly label the result as a proposed hypothesis or simulation.

Never represent synthetic measurements, simulated outputs, or model-generated estimates as actual human measurements or experimental MagPerf results.

For each model, provide:

- Input variables.
- Output variable.
- Dataset used.
- Assumptions.
- Mathematical methodology.
- Training and testing methodology, if applicable.
- Performance metrics.
- Uncertainty.
- Limitations.
- Validation requirements.

If data from different studies are combined, explain differences in collection methods, populations, equipment, and measurement conditions.

Do not combine incompatible measurements without a defensible normalization methodology.

---

# 7. BEFORE-AND-AFTER IMPACT ANALYSIS

We want to demonstrate the potential impact of MagPerf.

Investigate existing healthcare workflows and diagnostic approaches before MagPerf could hypothetically be implemented.

Then investigate what a MagPerf-supported workflow might look like.

Potential comparison areas:

- Current diagnostic pathways.
- Availability of imaging.
- Time to diagnosis.
- Cost of diagnostic procedures.
- Healthcare access.
- Geographic accessibility.
- Potential applications in preliminary monitoring.
- Potential use in resource-limited settings.

Develop a before-and-after comparison.

However, distinguish carefully between:

**REAL-WORLD BASELINE DATA:** Existing published measurements of healthcare systems and diagnostic practices.

**PROJECTED MAGPERF SCENARIOS:** Hypothetical estimates based on explicitly stated assumptions.

**MEASURED MAGPERF RESULTS:** Actual experimental results produced by our team.

Do not invent post-implementation outcomes. We do not have clinical deployment data unless a legitimate study establishes otherwise.

If there are no real post-implementation datasets, construct clearly labeled hypothetical scenarios rather than presenting them as actual clinical improvements.

Show what additional research would be necessary to establish whether MagPerf could improve:

- Diagnostic accessibility.
- Screening opportunities.
- Monitoring.
- Healthcare costs.
- Time to identify abnormal physiological conditions.

---

# 8. GLOBAL AND TAMPA BAY CLINICAL SIGNIFICANCE

The project should have a strong real-world research foundation.

Investigate international evidence as well as Florida and Tampa Bay-specific information.

Research:

- Pulmonary embolism and thrombosis prevalence.
- Cardiovascular disease burden.
- Healthcare disparities.
- Diagnostic infrastructure.
- Rural access to advanced imaging.
- Socioeconomic barriers.
- Healthcare-resource distribution.
- Relevant population demographics.

Use reliable sources such as CDC, Florida Department of Health, Hillsborough County health reports, WHO, NIH, and peer-reviewed research.

For Tampa Bay, identify actual local evidence rather than simply mentioning the region in the poster.

Develop a demographic and clinical relevance section.

Explain:

1. Which populations experience the relevant healthcare-access problem?
2. What evidence demonstrates the problem?
3. What existing diagnostic resources are available?
4. Where are gaps in accessibility?
5. Could MagPerf realistically address any portion of that gap?
6. What limitations would remain?

Do not claim MagPerf replaces CT scanners, ultrasound, laboratory testing, or physician assessment.

A realistic and defensible application is more impressive than an exaggerated medical claim.

---

# 9. DOCUMENT THE JOURNEY: HOW WE DEVELOPED MAGPERF

The poster must also communicate how the research developed.

We need to establish the intellectual journey that led to the MagPerf concept.

Reconstruct the development process from actual project documentation and previous research.

Investigate:

- The original problem we wanted to address.
- The initial research question.
- The scientific literature we examined.
- The biological principles that led us toward magnetic sensing.
- The alternative approaches we investigated.
- Why certain approaches were rejected.
- How we identified the LDC sensing approach.
- What experiments were conducted.
- What observations influenced the next steps.
- How our research question evolved.
- How external literature influenced the final direction.

Create a chronological research-development timeline.

Use actual dates from our records and logbook.

**Never invent dates, experiments, observations, or decisions.**

If the documentation does not establish a particular event, label it as undocumented instead of guessing.

The purpose is to demonstrate a legitimate scientific research process rather than presenting MagPerf as an idea that appeared without investigation.

---

# 10. HOSA RESEARCH POSTER REQUIREMENTS

Find and review the applicable HOSA research poster guidelines and judging rubric.

Use the actual current rubric, not an outdated version or an assumed scoring system.

Extract the requirements for:

- Research question.
- Background and significance.
- Literature review.
- Hypothesis.
- Methods.
- Data collection.
- Statistical analysis.
- Results.
- Discussion.
- Limitations.
- Conclusions.
- References.
- Visual communication.

Create a rubric compliance matrix.

For every criterion, document:

1. What the rubric requires.
2. Where it appears in the poster.
3. What evidence supports it.
4. Whether it is fully satisfied.
5. What needs improvement.

The poster must be designed around the rubric while maintaining the appearance and quality of a professional scientific research poster.

Do not sacrifice scientific accuracy for visual appeal.

---

# 11. PROFESSIONAL RESEARCH POSTER DESIGN

The final product should look like something presented at a university biomedical research symposium.

Research successful examples from:

- HOSA research poster competitions.
- Medical research conferences.
- University biomedical engineering departments.
- NIH research presentations.
- Scientific poster repositories.
- YouTube walkthroughs of professional research posters.

Analyze how successful posters organize:

- Titles.
- Abstracts.
- Research questions.
- Methods.
- Data visualizations.
- Results.
- Conclusions.
- References.

## Visual expectations

Use:

- Professional typography.
- A consistent color palette.
- Clear visual hierarchy.
- High-quality scientific diagrams.
- Quantitative charts.
- Clearly labeled tables.
- Concise scientific explanations.
- Appropriate whitespace.
- Readable references.
- Accurate figure captions.

Avoid:

- Excessive paragraphs.
- Generic stock graphics.
- Unnecessary decorative elements.
- Unreadable charts.
- Overly complicated diagrams.
- Unsupported medical claims.
- Artificial-looking AI-generated statistics.

The poster should immediately communicate:

1. The medical problem.
2. The scientific research question.
3. Why MagPerf is relevant.
4. What evidence was investigated.
5. What the data demonstrate.
6. What remains uncertain.
7. Why the research matters.

---

# 12. POWERPOINT CLI AND FINAL DELIVERABLE

Use a PowerPoint-compatible CLI or automation workflow to create the poster.

Investigate available tools, including PowerPoint CLI workflows, PptxGenJS, and LibreOffice where appropriate.

Make sure every agent responsible for producing or reviewing PowerPoint output has access to the necessary tools and dependencies.

Do not assume software is installed. Verify it.

The final PowerPoint must be editable.

Create a professional poster in the correct dimensions required by the applicable HOSA guidelines.

Also generate:

- Editable PowerPoint poster.
- PDF export.
- Complete research bibliography.
- Dataset inventory.
- Downloaded dataset archive or organized data directory where licensing permits.
- Statistical analysis outputs.
- Reproducible analysis scripts.
- Model documentation.
- Dataset-to-MagPerf relationship matrix.
- HOSA rubric compliance checklist.
- Research-development timeline.
- Scientific limitations and validation requirements.
- Source verification report.

Organize the deliverables into a clean directory structure.

---

# 13. SOURCE VERIFICATION AND SCIENTIFIC INTEGRITY

Every scientific claim must be traceable to a credible source.

Prioritize:

1. Peer-reviewed primary research.
2. Government health databases.
3. Established medical institutions.
4. University research repositories.
5. Open-access scientific datasets.
6. Systematic reviews and meta-analyses.

For every major scientific claim, record its source.

Verify:

- Publication title.
- Authors.
- Journal or institution.
- Publication year.
- DOI or direct URL.
- Relevant findings.
- Whether the original study actually supports the claim.

Do not cite a source simply because its title sounds relevant.

Do not invent:

- Citations.
- DOIs.
- Sample sizes.
- Experimental results.
- Statistical significance.
- Clinical outcomes.
- Dataset contents.
- Research participants.
- MagPerf performance metrics.

Distinguish correlation from causation.

Distinguish established medical evidence from theoretical engineering applications.

If evidence is insufficient, explicitly state that it is insufficient.

Scientific credibility is more important than making MagPerf appear successful.

---

# 14. INDEPENDENT SCIENTIFIC AUDIT

Before finalizing anything, have the scientific validation agent independently audit the complete project.

Approach the project as if you were a skeptical physician judging a biomedical research poster.

Ask:

- Does the sensor actually measure the biological property being claimed?
- Is the proposed mechanism physically plausible?
- Are the datasets relevant?
- Are the comparisons statistically valid?
- Are the models appropriately validated?
- Are the predictions being presented honestly?
- Are demographic claims supported?
- Is the clinical application realistic?
- Are the conclusions justified by the evidence?
- Are the limitations clearly acknowledged?

Identify the ten most likely questions a physician or biomedical researcher would ask during judging.

Develop scientifically accurate responses to each question.

Do not hide weaknesses. Address them directly.

---

# 15. EXECUTION ORDER

Complete the project in the following sequence:

**PHASE 1 — PROJECT RECONSTRUCTION**
Examine all existing MagPerf files, notes, previous research, hardware documentation, and experimental observations.

**PHASE 2 — RESEARCH QUESTION**
Establish the most defensible scientific research question and define the scope of the project.

**PHASE 3 — LITERATURE REVIEW**
Conduct an extensive review of relevant biomedical, magnetic-sensing, and physiological research.

**PHASE 4 — DATASET DISCOVERY**
Locate, verify, download, and organize relevant real-world datasets.

**PHASE 5 — DATA ANALYSIS**
Perform quantitative analysis and identify scientifically meaningful relationships.

**PHASE 6 — PREDICTIVE MODELING**
Develop justified models and clearly distinguish estimates from actual experimental results.

**PHASE 7 — CLINICAL AND DEMOGRAPHIC RESEARCH**
Establish global and Tampa Bay relevance using reliable evidence.

**PHASE 8 — PROJECT DEVELOPMENT TIMELINE**
Reconstruct the actual process that led to MagPerf.

**PHASE 9 — HOSA RUBRIC MAPPING**
Ensure all judging requirements are addressed.

**PHASE 10 — POSTER CREATION**
Produce the editable PowerPoint and PDF.

**PHASE 11 — INDEPENDENT REVIEW**
Audit scientific validity, data integrity, visual quality, and rubric compliance.

**PHASE 12 — FINAL DELIVERY**
Provide the complete organized research package.

---

# 16. FINAL EXPECTATION

Do not treat this as a quick research assignment.

We want a deep, evidence-driven biomedical research project that demonstrates genuine scientific thinking.

The most important priorities are:

1. Scientifically relevant and verifiable data.
2. A defensible connection between published biological evidence and MagPerf.
3. Meaningful statistical analysis.
4. Honest and clearly labeled predictive modeling.
5. Demonstrated clinical and demographic relevance.
6. A legitimate research-development story.
7. Full HOSA rubric alignment.
8. Exceptional professional poster design.

Use as many relevant research sources and datasets as necessary, but prioritize quality over quantity.

Work autonomously through the research process wherever possible. Do not stop after producing a research outline or a list of potential sources.

**The expected outcome is a complete, critically reviewed, scientifically defensible HOSA research poster and its supporting research package — not merely a proposal for one.**
