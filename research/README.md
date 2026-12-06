# research/

Everything the agents find or build for "The 3-Minute Map".

| Folder | Contents |
|---|---|
| `literature/` | One note per paper: `<first-author>-<year>.md` with PMID/DOI (verified), key findings, how it applies to us |
| `literature/EVIDENCE.md` | Running evidence table: claim, source ID, strength |
| `data/` | Public datasets only (OSM AEDs, Census, CDC, city/county open data). Each file listed in `data/SOURCES.md` with URL, license, date |
| `analysis/` | Reproducible Python scripts and notebooks. Each starts with a docstring: question, inputs, outputs |
| `figures/` | Poster-ready charts and maps (PNG/SVG, 300 dpi) |
| `sources/` | Raw search results saved by `scripts/research.py --save` |

**Never commit raw survey responses or anything that identifies a person.** This repo is public. Only aggregated, anonymous numbers go here.
