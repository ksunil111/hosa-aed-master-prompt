# Vascera Bibliography (verified)

One numbered list of **every paper cited anywhere in `deliverables/`, `research/analysis/`, `competition/` and PROJECT.md**. The poster and the research package cite by these numbers.

**How it is verified.** `python scripts/verify_bibliography.py` finds every PMID and DOI in those files, then looks each one up in PubMed or doi.org. Last run 2026-12-06: **40 of 40 IDs found** (34 works; 6 papers have both a PMID and a DOI). The full table, with every file that cites each ID, is in [`CITATION-CHECK.md`](CITATION-CHECK.md). The raw registry answers are in `research/sources/bibliography-verification.json`. Rerun the script after adding any citation. A NOT FOUND ID must be fixed before merge.

**Claim check** (does the paper support what we cite it for?):
- **A** = the specific numbers we quote were checked against the PubMed abstract.
- **B** = the qualitative claim matches the abstract or title. Checked here or in a merged review (noted).
- **C** = the record (title/authors/year) is verified, but the full text was not read. Any number taken from it is **TO VERIFY** and must not go on the poster as a fact until checked.

Two DOIs were rejected in Phase 1 as wrong (10.1002/mrm.23150, 10.1109/TBME.1979.326546). They are not cited anywhere and are listed in PROJECT-RECONSTRUCTION.md.

## A. Pulmonary embolism: clinical context and diagnosis

1. Konstantinides SV, Meyer G, Becattini C, Bueno H, Geersing GJ, Harjola VP, et al. 2019 ESC Guidelines for the diagnosis and management of acute pulmonary embolism. *Eur Heart J*. 2019. doi:10.1093/eurheartj/ehz405.
   Cited for: standard PE workup (clinical probability, D-dimer, CTPA); Vascera replaces none of it. **B** (DOI/title and guideline scope verified; exact diagnosis-section wording remains to be checked against the full guideline).
2. van der Hulle T, van Es N, den Exter PL, van Es J, Mos ICM, Douma RA, et al. Is a normal computed tomography pulmonary angiography safe to rule out acute pulmonary embolism in patients with a likely clinical probability? A patient-level meta-analysis. *Thromb Haemost*. 2017. PMID 28569924.
   Cited for: CTPA as the reference imaging test (LITERATURE-REVIEW.md). **B** (reviewed in PR #38).
3. van der Pol LM, Bistervels IM, van Mens TE, van der Hulle T, Beenen LFM, den Exter PL, et al. Lower prevalence of subsegmental pulmonary embolism after application of the YEARS diagnostic algorithm. *Br J Haematol*. 2018. PMID 30198551.
   Cited for: diagnostic algorithms change which PEs are found (LITERATURE-REVIEW.md). **B** (PR #38).
4. Bikdeli B, Rashedi S, Pfeferman M, Amalan C, Leyva H, Krishnathasan D, et al. Global burden of venous thromboembolism: incidence and outcome estimates of deep-vein thrombosis and pulmonary embolism. *Nat Rev Cardiol*. 2026. PMID 42802155.
   Cited for: a current global synthesis exists; **no numbers taken yet** (CLINICAL-DEMOGRAPHICS.md). **B** (title).
5. Zhen K, Tao Y, Xia L, Wang S, Gao Q, Wang D, et al. Epidemiology of pulmonary embolism in China, 2021: a nationwide hospital-based study. *Lancet Reg Health West Pac*. 2025. PMID 39759425.
   Cited for: example of national PE epidemiology; explicitly not a US estimate. **B** (title).

## B. Earlier non-invasive DVT/PE tests and monitors

6. Heijboer H, Büller HR, Lensing AW, Turpie AG, Colly LP, ten Cate JW. A comparison of real-time compression ultrasonography with impedance plethysmography for the diagnosis of deep-vein thrombosis in symptomatic outpatients. *N Engl J Med*. 1993;329(19):1365-9. PMID 8413431. doi:10.1056/NEJM199311043291901.
   Cited for: impedance plethysmography (IPG) was less accurate than ultrasound. Positive predictive value 83% vs 94%; 6-month VTE after normal serial tests 2.5% vs 1.5% (n = 985). **A** (abstract re-read 2026-12-06).
7. Wells PS, Hirsh J, Anderson DR, Lensing AW, Foster G, Kearon C, et al. Comparison of the accuracy of impedance plethysmography and compression ultrasonography in outpatients with clinically suspected deep vein thrombosis. *Thromb Haemost*. 1995;74(6):1423-7. PMID 8772213.
   Cited for: proximal-DVT sensitivity IPG 77% vs ultrasound 90%; specificity 93% vs 98% (n = 495 with venograms). **A** (abstract re-read 2026-12-06).
8. Marozas V, Didaskalou S, Eitminavičius R, Portokallidis N, Jurkonis R, Daukantas S, et al. ThrombUS+ Project: toward wearable continuous point-of-care monitoring for deep vein thrombosis of the lower limb. *Comput Struct Biotechnol J*. 2026;35(2):0082. PMID 42828401. doi:10.34133/csbj.0082.
   Cited for: continuous, operator-free DVT monitoring is an open goal. The abstract reports preliminary lab testing of modules only. **B** (abstract re-read 2026-12-06).
9. Cui Z, Liu X, Qu H, Wang H. Technical principles and clinical applications of electrical impedance tomography in pulmonary monitoring. *Sensors (Basel)*. 2024. PMID 39065936. **B** (PR #38).
10. Ding C, Zhu Y, Zhang S, Zhao Z, Gao Y, Li Z. Bedside electrical impedance tomography to assist the management of pulmonary embolism: a case report. *Heliyon*. 2024. PMID 38322858. **B** (PR #38; single case).
11. Li J, Zhu M, Guo Y, Li W, He Q, Wang Y, et al. Dynamic EIT technology for real-time non-invasive monitoring of acute pulmonary embolism: a porcine model experiment. *Respir Res*. 2025. PMID 39780173.
    Cited for: passive, beat-synced EIT tracked PE in pigs (N = 12; kappa 0.75 vs reference, P < 0.05). **A** (checked against the abstract in the PR #38 review).
12. Deng M, Li N, Wang J, Zhao S, Yu M. Bedside detection and monitoring of pulmonary embolism using electrical impedance tomography. *Front Physiol*. 2025. PMID 41684371.
    Cited for: hypertonic-saline bolus EIT method. **B** (PR #38).
13. Nguyen Minh D, Duong Trong L, McEwan A. An efficient and fast multi-band focused bioimpedance solution with EIT-based reconstruction for pulmonary embolism assessment: a simulation study from massive to segmental blockage. *Physiol Meas*. 2022. PMID 34986471. **B** (PR #38; simulation only).

## C. Magnetic induction and eddy-current sensing

14. Griffiths H. Magnetic induction tomography. *Meas Sci Technol*. 2001;12:1126. doi:10.1088/0957-0233/12/8/319.
    Cited for: a coil's field induces eddy currents; in weak coupling the loss signal scales with conductivity; the conductivity, permittivity and permeability terms. **B** (DOI and abstract verified; Vascera-specific signal size remains an assumption).
15. Netz J, Forner E, Haagemann S. Contactless impedance measurement by magnetic induction - a possible method for investigation of brain impedance. *Physiol Meas*. 1993. doi:10.1088/0967-3334/14/4/007. **B** (title).
16. Steffen M, Leonhardt S. Non-contact monitoring of heart and lung activity by magnetic induction measurement. *Acta Polytechnica*. 2008. doi:10.14311/1021.
    Cited for: magnetic induction has picked up heart and lung activity without contact. **B** (title).
17. Mahdavi H, Rosell-Ferrer J. A magnetic induction measurement system for adult vital sign monitoring: evaluation of capacitive and inductive effects. *J Phys Conf Ser*. 2013;434:012085. doi:10.1088/1742-6596/434/1/012085.
    Cited for: capacitive coupling can mimic an inductive signal, so controls are needed. **B** (title).
18. Teichmann D, De Matteis D, Bartelt T, Walter M, Leonhardt S. A bendable and wearable cardiorespiratory monitoring device fusing two noncontact sensor principles. *IEEE J Biomed Health Inform*. 2015;19(3):784-93. PMID 25826812. doi:10.1109/JBHI.2015.2417760.
    Cited for: magnetic induction was used for respiration and a separate optical sensor for pulse. **B** (abstract re-read 2026-12-06). "Pulse is harder for MI" is our inference, labelled as such.
19. Chen R, Du Y, Zhu X, Zhang Y, Wang H, Sun H, et al. Simulation study of abdominal hemorrhage based on magnetic induction tomography. *Rev Sci Instrum*. 2024. PMID 39352240. **B** (PR #38; simulation only).
20. Shen H, Ghodsi SM, Fixman B, Ghodsi B, Azarraga K, Prasad N, et al. Machine learning enhanced noninvasive transcranial stroke detection using a portable eddy current damping sensor. *iScience*. 2025. PMID 41438080.
    Cited for: an eddy-current sensor tested in people (stroke vs healthy). No numbers in the abstract; does not transfer to PE. **B** (PR #38).

## D. Electrical and magnetic properties of blood and tissue

21. Gabriel C, Gabriel S, Corthout E. The dielectric properties of biological tissues: I. Literature survey. *Phys Med Biol*. 1996;41:2231. doi:10.1088/0031-9155/41/11/001. **C.**
22. Gabriel S, Lau R, Gabriel C. The dielectric properties of biological tissues: II. Measurements in the frequency range 10 Hz to 20 GHz. *Phys Med Biol*. 1996;41:2251. doi:10.1088/0031-9155/41/11/002.
    Cited for: measured dielectric properties vary across biological tissues over 10 Hz to 20 GHz. The "blood is about 1 S/m near 10 MHz" and "lung is a poor conductor" values are **TO VERIFY** against the paper's tables before the poster quotes them. **C** (DOI and title/abstract verified).
23. Gabriel S, Lau R, Gabriel C. The dielectric properties of biological tissues: III. Parametric models for the dielectric spectrum of tissues. *Phys Med Biol*. 1996;41:2271. doi:10.1088/0031-9155/41/11/003.
    Cited for: parametric tissue-dielectric models. The claim that the hematocrit effect shrinks at MHz (beta dispersion) is **TO VERIFY** against the full paper. **C** (DOI/title/abstract verified).
24. Fricke H. A mathematical treatment of the electric conductivity and capacity of disperse systems I. *Phys Rev*. 1924;24:575. doi:10.1103/PhysRev.24.575.
    Cited for: model M1 formula (conductivity of a suspension of non-conducting particles). **C** (classic formula; full text not re-read).
25. Zhao TX. Electrical impedance and haematocrit of human blood with various anticoagulants. *Physiol Meas*. 1993;14(3):299-307. PMID 8401269. doi:10.1088/0967-3334/14/3/008.
    Cited for: blood resistance vs hematocrit 20-60% fits the Maxwell-Fricke form (M1). **B** (abstract, MODEL-DOCS review PR #48).
26. Visser KR. Electric conductivity of stationary and flowing human blood at low frequencies. *Med Biol Eng Comput*. 1992;30(6):636-40. PMID 1297019. doi:10.1007/BF02446796. **C** (no abstract; no number taken from it).
27. Hoetink AE, Faes TJ, Visser KR, Heethaar RM. On the flow dependency of the electrical conductivity of blood. *IEEE Trans Biomed Eng*. 2004;51(7):1251-61. PMID 15248541. doi:10.1109/TBME.2004.827263.
    Cited for: red-cell alignment in flow changes blood conductivity (below 1 MHz) (M3). **B** (abstract, PR #48).
28. Pauling L, Coryell CD. The magnetic properties and structure of hemoglobin, oxyhemoglobin and carbonmonoxyhemoglobin. *PNAS*. 1936;22(4):210-6. doi:10.1073/pnas.22.4.210.
    Cited for: deoxyhemoglobin is paramagnetic, oxyhemoglobin is not. **B** (title and classic result).
29. Schenck JF. The role of magnetic susceptibility in magnetic resonance imaging: MRI magnetic compatibility of the first and second kinds. *Med Phys*. 1996. doi:10.1118/1.597854.
    Cited for: magnetic-susceptibility concepts in MRI compatibility. The tissue susceptibility value about -9 x 10^-6 (SI) is **TO VERIFY** against the full paper. **C** (DOI/title verified).
30. Spees WM, Yablonskiy DA, Oswood MC, Ackerman JJ. Water proton MR properties of human blood at 1.5 Tesla: magnetic susceptibility, T1, T2, T2*, and non-Lorentzian signal behavior. *Magn Reson Med*. 2001. doi:10.1002/mrm.1072.
    Cited for: blood magnetic-susceptibility and relaxation properties at 1.5 T. The oxygenation shift "well under 10^-5" is **TO VERIFY** against the full paper. **C** (DOI/title verified).
31. Eldeniz C, Binkley M, Fields M, Guilliams K, Ragan D, Chen Y. Bulk volume susceptibility difference between deoxyhemoglobin and oxyhemoglobin for HbA and HbS: a comparative study. *Magn Reson Med*. 2021. doi:10.1002/mrm.28668. **B** (PR #38).

## E. Circulation model and hardware

32. Westerhof N, Lankhaar JW, Westerhof BE. The arterial Windkessel. *Med Biol Eng Comput*. 2009;47(2):131-41 (online 2008). doi:10.1007/s11517-008-0359-2.
    Cited for: model M4 (resistance-compliance electrical analog of pulsatile flow). **C** (standard model; full text not re-read).
33. Texas Instruments. LDC1101 1.8V high-resolution, high-speed inductance-to-digital converter. Datasheet SNOSD01D, rev. Oct 2016. https://www.ti.com/product/LDC1101. Manufacturer document, no DOI (read in Phase 1).

## F. Public datasets (DOI-verified, listed in `research/data/SOURCES.md`)

D1. Johnson AEW, Bulgarelli L, Shen L, Gayles A, Shammout A, Horng S, et al. MIMIC-IV, a freely accessible electronic health record dataset. *Sci Data*. 2023. doi:10.1038/s41597-022-01899-x.
D2. In-vivo tissue bioimpedance dataset. Zenodo. 2026. doi:10.5281/zenodo.20408128.

Web sources without a DOI (CDC, US Census ACS, county data) are listed with URLs and access dates in `research/data/SOURCES.md` and the analysis files that use them.

## Poster shortlist (suggested; poster owners decide)

HOSA posters have little space. These cover background, prior work, mechanism and controls: [1] ESC 2019, [6] Heijboer 1993, [7] Wells 1995, [11] Li 2025, [14] Griffiths 2001, [16] Steffen 2008, [17] Mahdavi 2013, [22] Gabriel 1996 II. Before printing, finish the specific-value TO VERIFY checks on [22], [23], [29], and [30].
