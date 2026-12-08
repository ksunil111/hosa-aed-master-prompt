# Vascera final research package

**Status: NOT READY FOR FINAL SUBMISSION.** This index records what is present in the repository and what remains to be verified; it does not certify the final poster or scientific audit. The public poster and Round Two script are available as v1 deliverables. Phase 11 work under #36 is deferred by the team lead and remains pending; do not treat it as complete.

| Package component | Repository location | Status |
|---|---|---|
| Project scope and prototype reconstruction | `PROJECT.md`; `deliverables/PROJECT-RECONSTRUCTION.md` | Present; claims remain limited to the documented bench/phantom scope. |
| Research question and hypotheses | `deliverables/RESEARCH-QUESTION.md` | Present; retain its stated scope and open team-confirmation items. |
| Literature review and bibliography | `deliverables/LITERATURE-REVIEW.md`; `deliverables/bibliography/BIBLIOGRAPHY.md` | Present; bibliography verification report and reproducible verifier are included. Recheck citations if the cited material changes. |
| Source verification | `deliverables/SOURCE-VERIFICATION.md`; `deliverables/bibliography/CITATION-CHECK.md` | Present; confirm current citation coverage during the final audit. |
| Dataset inventory and relationship matrix | `deliverables/datasets/DATASET-INVENTORY.md`; `deliverables/datasets/RELATIONSHIP-MATRIX.md` | Present; dataset relevance and access limits must remain explicit. |
| Organized source data | `research/data/SOURCES.md`; `data/` | Present where documented; confirm licenses, provenance, and included files before redistribution. |
| Statistical analysis outputs | `deliverables/analysis/`; `research/figures/` | Present for the analyses documented there. `research/figures/REAL-hillsborough-acs-income.png` and `research/figures/REAL-zenodo-bioimpedance-summary.png` are public-data context figures, not Vascera sensor measurements. No external-coil bench result is available in the repository. |
| Reproducible analysis scripts | `research/analysis/` | Scripts are present. A clean-clone rerun of the full analysis package is still required for final sign-off. |
| Model documentation and outputs | `deliverables/models/MODEL-DOCS.md`; `deliverables/models/` | Present; generated results are labeled SIMULATED or MODELED and are not bench findings. |
| Clinical and demographic evidence | `deliverables/analysis/CLINICAL-DEMOGRAPHICS.md`; `deliverables/analysis/TAMPA-BAY-ACCESS-EVIDENCE.md`; `research/data/SOURCES.md` | Present with local PE mortality and access measures explicitly unreported where not analyzed or verified. |
| Impact and research-development timeline | `deliverables/analysis/IMPACT-BEFORE-AFTER.md`; `deliverables/timeline/TIMELINE.md` | Present; projected, measured, and undocumented items must stay distinguished. |
| HOSA rubric compliance | `deliverables/rubric/RUBRIC-COMPLIANCE.md` | Present; several criteria depend on the final poster, PDF proof, and presentation. |
| Editable poster, PDF, and Round Two script | `deliverables/poster/Vascera-poster.pptx`; `deliverables/poster/Vascera-poster.pdf`; `deliverables/poster/build_poster.py`; `deliverables/poster/ROUND2-TALK-SCRIPT.md` | **Public evidence-first v1 present.** The editable deck, matching one-page 48 x 36 in PDF, and timed 3-member Round Two script are built from source data and figures. External-coil results, private title fields, live rehearsal, and confirmed acknowledgements remain pending, so this is not a final submission copy. The two public-data figures listed above are not included as Vascera sensor results. |
| Independent audit, judge Q&A, and limitations | Planned paths (not present while deferred): `deliverables/review/AUDIT.md`; `deliverables/review/JUDGE-QA.md`; `deliverables/review/LIMITATIONS.md` | **Deferred/pending under #36 by team-lead direction.** The related open PRs are not merged; these materials are not certified complete. Do not resume this work until the lead removes the deferral. |
| All-in-one package PDF | `package/Vascera-EVERYTHING.pdf` | Present as a 139-page compiled reading copy. Source files in their listed locations remain canonical; the package is not a final-submission certification. |
| Open scientific disputes and team-supplied information | `deliverables/review/OPEN-DISPUTES.md`; `deliverables/NEEDS-FROM-TEAM.md` | Present; resolve or retain unresolved items as explicit limitations, never as assumed facts. |
| Final package index | `deliverables/FINAL-PACKAGE.md` | This file; update statuses only after checking the corresponding deliverables. |

## Evidence labels

Use **MEASURED** only for Vascera bench observations, **PUBLIC DATA** for documented external datasets, **MODELED** for physics or system models, **SIMULATED** for generated test data, and **PROJECTED** for hypothetical scenarios. Every figure and reported number must identify its evidence type and traceable source.

## Final verification gate

Before calling the package ready:

1. When authorized to resume #36, complete and independently review the final poster and Phase 11 audit; update this index from the merged repository contents.
2. The current v1 PPTX is editable and exports to a matching 48 x 36 in landscape PDF; add private title fields and confirmed acknowledgements before submission, then recheck the final export at print size.
3. From a clean clone, run `python scripts/check.py` and the relevant analysis and test commands; verify that documented outputs reproduce and that no generated data is presented as measured.
4. Confirm remaining team-dependent details are supplied or marked UNDOCUMENTED, and that no personal identifiers are included in public files.

Until these checks pass, the package is **in progress**, not ready for submission.
