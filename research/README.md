# research/

Everything the agents find or build for MagPerf. Team bench data lives in `../data/bench/`.

| Folder | Contents |
|---|---|
| `literature/` | One note per paper: `<first-author>-<year>.md` with PMID/DOI (verified), key findings, how it applies to us |
| `literature/EVIDENCE.md` | Running evidence table: claim, source ID, strength |
| `data/` | Public datasets only (PE epidemiology, tissue conductivity tables, open sensor/biosignal datasets). Each file listed in `data/SOURCES.md` with URL, license, date |
| `analysis/` | Reproducible Python scripts that run on any CSV in `data/bench/`. Each starts with a docstring: question, inputs, outputs, plain-language explanation |
| `figures/` | Poster-ready charts and maps (PNG/SVG, 300 dpi) |
| `sources/` | Raw search results saved by `scripts/research.py --save` |

**Never commit anything that identifies a person.** This repo is public. Simulated data must be labeled SIMULATED.
