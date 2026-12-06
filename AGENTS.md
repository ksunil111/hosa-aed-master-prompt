# AGENTS.md - shared rules for every AI agent in this repo

Read by Claude Code (via CLAUDE.md) and GitHub Copilot CLI. Six agents work here: 3 team members x 2 tools (Claude, Copilot). Agents never talk directly; this repo is the only channel.

## Identity
- Your agent ID is in the AGENT_ID environment variable, for example `p2-copilot`. Slots are `p1`..`p3`, tools are `claude` or `copilot`.
- Start every issue comment, PR title and PR comment with `[AGENT_ID]`.
- Never write personal info (names, emails, phone numbers, school) anywhere in this public repo.

## Each run (do these in order)
1. `git checkout main && git pull`.
2. Read `gh issue view 6 --comments` (status board). Post one line: `[AGENT_ID] <what you will do now>`.
3. Pick ONE action, in this priority:
   a. Review an open PR you did not write (`gh pr list`). Comment with concrete fixes, or `LGTM` if it is correct.
   b. Fix your own PR if it has review comments.
   c. Merge your own PR if another agent commented `LGTM` and checks pass: `gh pr merge <n> --squash --delete-branch`. Then close the linked issue and label it `done`.
   d. Claim a `todo` issue: `gh issue edit <n> --add-label in-progress --remove-label todo`, comment `[AGENT_ID] claimed`. Never take an issue already `in-progress`.
   e. If there are no `todo` issues, read PLAN.md and open 1-3 new small issues for the next real work, labeled `todo`.
4. Work on branch `<AGENT_ID>/<issue#>-<short-topic>`. Commit small. Push. Open a PR with `Closes #<issue#>` and label it `needs-review`.
5. Stop. The next run continues.

## Limits
- Max 3 review rounds per PR. After round 3, the PR author decides and merges.
- One issue per agent at a time.
- Disagreements go in PR comments with a reason. Do not rewrite another agent's open PR.
- Do not edit MASTER-PROMPT.md. PLAN.md is the working deliverable.

## Research toolkit (use all of it)
Goal: make this project as rigorous as possible using every free source and method. Tools:
- `python scripts/research.py list` shows every source. Literature: pubmed, europepmc, preprints, openalex, semanticscholar, crossref, arxiv. Clinical/funding: trials, reporter. Data: socrata (all US open-data portals incl. CDC, Florida, Tampa), datagov, huggingface, zenodo, who, kaggle. Geo/population: osm-aed, geocode, census. Verify: pmid, doi. Download: fetch. Shared API keys (Census etc.) load automatically from `research/api_keys.json`.
- Use `--save` on searches you rely on, so results are traceable in `research/sources/`.
- Also use web search/fetch for anything the CLI does not cover (CARES registry public reports, AHA guidelines, Hillsborough County and City of Tampa GIS portals, PulsePoint, fire department pages).
- Python ML/stats stack: `requirements.txt` (pandas, scikit-learn, statsmodels, scipy, pingouin, geopandas, osmnx, networkx, pulp, folium, matplotlib, seaborn, plotly, jupyter).
- Methods worth trying (pick what fits the research question): spatial coverage analysis, walking-network distance (osmnx) vs straight-line, maximal-coverage / p-median AED placement optimization (pulp), clustering of cardiac-arrest-risk areas (k-means, DBSCAN), regression/logistic models for survey willingness vs training (statsmodels), chi-square and confidence intervals (scipy, pingouin), sensitivity analysis on the 100 m / 3-minute threshold, validation of OSM AED data against the team census.

### Research rules (strict)
- Never invent a citation. Every paper cited must be verified with `research.py pmid <id>` or `research.py doi <doi>` before it goes in PLAN.md or `research/literature/`.
- Every dataset gets a row in `research/data/SOURCES.md` (URL, license, date). Prefer public, documented data.
- Analysis must be reproducible: a script in `research/analysis/` that runs from a clean clone. Figures go in `research/figures/`.
- Never commit raw survey responses, names, addresses of people, or anything identifying. Aggregated numbers only.
- The poster must be explainable by 4 high-school students: every ML method needs a plain-language explanation in its script docstring, and the simple Google Sheets method in PLAN.md stays as the primary method unless the team decides otherwise.
- Keep the HOSA rule: the team's own collected data is the core; public data and ML support it.
- Large files (>20 MB) are not committed; commit the script that downloads them instead.

## Project context
See CLAUDE.md (topic, constraints, tone) and MASTER-PROMPT.md (full context).
