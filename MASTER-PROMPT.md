# PROMPT: HOSA Research Poster 2026-27 - "The 3-Minute Map" (AED project) - ALL INFORMATION

You are helping a 4-member high school HOSA team (Tampa Bay, Florida) with their HOSA Research Poster project. Below is EVERYTHING the team has on this project. Read all of it before answering. Use the CURRENT VERSION (Part 2) as the plan; the older documents (Parts 3-5) are background and may be more complex than what the team will actually do.

Team constraints:
- No advisor involvement. No lab, no equipment, no physical product.
- Community-based. In-person and online data collection are both fine.
- Originality: follow ONLY the HOSA rule ("conduct their own research and not simply summarize someone else's"). The topic does not need to be never-studied; real impact and broad relevance matter more than novelty.
- Formal tone. Keep things simple enough for all 4 members to understand.

---

## PART 1. Official HOSA Research Poster rules (2026-27 guidelines, September 2026)

- Purpose: "think critically about a health-related issue in their community, pose a research question surrounding the chosen topic, and conduct their own research on that topic." Teams of 2-4.
- "Teams must pose a topic and research question that can be researched in their community. The goal is for competitors to conduct their own research and not simply summarize someone else's."
- "Topics must be health-related, but flexibility is given to competitors to select something of interest and of local importance and relevance."
- Example topics: community strategies to reduce mental health stigma; postpartum depression in teen moms; juvenile incarceration and male role models.
- Methods may include surveys, interviews, observational ethnography, and others.
- "It is the team's responsibility to obtain informed consent from any participants... While formal IRB approval is not required for HOSA projects, competitors are expected to follow ethical research practices."
- Research window: July 1, 2026 - May 15, 2027.
- Round One: poster uploaded as ONE PDF (pre-judged virtually), deadline May 15, midnight EST, no exceptions. Round Two: top teams present to judges. Posters displayed at ILC.
- Poster: 48" x 36" landscape, self-contained. Sections include Title, Abstract (~250 words), Introduction/purpose, Methods, Results, Conclusions (~200 words; "Explain the relevance of your findings to your community and our world"), References (APA). Community agency logos allowed; community organizations should be acknowledged.
- Rubric, Research Question (10 pts): top score = "health-related, specific, and reflects an issue that needs addressing in the community."
- Rubric, Methods must cover: target population, how data was collected, how it was analyzed, etc.
- Bonus points for proper dress (business attire or HOSA uniform).

---

## PART 2. CURRENT VERSION (slimmed, Dec 4 2026) - this is the plan

**Title:** The 3-Minute Map: Public AED Accessibility and Bystander Readiness in Tampa Bay, Florida

**Summary:** When a person's heart stops, survival falls roughly 7-10% for every minute without CPR and defibrillation. Public AEDs only help if one is close, unlocked, and the bystander knows it is there. The study maps every public AED in the study area, measures how much of the area is within reach of an accessible AED during the day vs. at night, and surveys community members on whether they know where the nearest AED is and would use it.

**Research question:** What proportion of our study area is within a 3-minute retrieval distance of an accessible public AED during daytime and nighttime hours, and how aware and willing are community members to locate and use one?

**Methods:**
1. AED census (no human subjects): walk a defined area (~2-3 sq mi); record every public AED: location, building, accessible hours. Tools: Google My Maps, Google Sheets.
2. Coverage analysis: 100 m radius around each AED (~3-minute round trip on foot). Share of area covered at noon vs. 10 PM.
3. Community survey (n ~150, ages 13+), in person and online, informed consent (parent consent for minors). Know where nearest AED is? Would you use one? CPR training? Teens vs. adults.
4. Analysis: day vs. night coverage percentages; survey results with chi-square tests. Google Sheets.
5. Recommendation: map of the 5 locations where a new 24/7 AED would add the most coverage; share with local fire department or city.

**Team split (suggestion):** M1 census lead + AED spreadsheet; M2 maps (coverage, day/night, top-5); M3 survey (questions, consent, responses); M4 analysis + poster + references. Everyone helps walk and collect responses.

**Timeline:** Dec: pick area, set up sheet/map, write survey. Dec-Jan: AED census. Jan-Feb: survey to ~150. March: coverage numbers, stats, top-5 map. April: poster + practice. Before May 15, 2027: upload single PDF. Cost: $0.

**Fit with HOSA:** own collected data (census + survey); local community issue with a concrete recommendation; global relevance (cardiac arrest everywhere); consent only, no IRB/lab/advisor/product; strong visuals (maps, charts).

**Known risk:** county EMS data (cardiac arrest counts, response times) may never arrive; the project must work without it.

Links: current doc https://claude.ai/artifact/NCKc5JQzuQPHcURmYeZzio

---

## PART 3. Original full project explainer (Nov 18 2026, The-3-Minute-Map.docx) - more complex version

.The 3-Minute Map
Where Would You Collapse? A GIS Optimization of Public AED Placement and Bystander Readiness in [Town]
HOSA Research Poster 2026–27 · Team project explainer
Team: [Member 1], [Member 2], [Member 3], [Member 4] · Chapter #[000] · [School] · [State] HOSA

How to use this document
Part 1 is the plain-English version. Read it first. Every technical word is defined, and it is enough to explain the project to a friend, a parent, or a judge in two minutes.
Part 2 is the technical version: hypotheses, data, math, code, and analysis. This is what makes the project competitive at state, ILC, and ISEF.
Anything in [brackets] is a placeholder your team fills in. No results are included because the team has not collected data yet.

Part 1. The Simple Version3
1.1 The project in one sentence3
1.2 The health problem3
1.3 What an AED is3
1.4 Why minutes matter3
1.5 The problem we think exists in [Town]3
1.6 Our research question (plain version)3
1.7 What we will actually do4
1.8 Glossary: every technical word in this project4
1.9 Who does what6
1.10 How to explain it to a judge in 30 seconds6
Part 2. The Technical Version7
2.1 Research question and hypotheses7
2.2 Background and where we fit7
2.3 Data sources7
2.4 Methods8
2.5 Code skeleton (Python)10
2.6 Planned poster figures (HOSA allows 2 to 5)11
2.7 Limitations and sources of bias11
2.8 Ethics and approvals11
2.9 Timeline to May 15, 202712
2.10 References (APA)12


Part 1. The Simple Version
1.1 The project in one sentence
We are going to map every public AED (defibrillator) in [Town], figure out which neighborhoods are too far from one to save someone whose heart stops, check whether people even know where they are, and then use math to pick the best places to add new ones.
1.2 The health problem
Sudden cardiac arrest is when the heart suddenly stops pumping blood, usually because its electrical rhythm goes chaotic. The person collapses and stops breathing normally. Without help they die within minutes.
This is different from a heart attack, which is a blocked artery. A heart attack is a plumbing problem; cardiac arrest is an electrical problem. A heart attack can cause cardiac arrest, but they are not the same thing.
Most cardiac arrests happen outside a hospital: at home, at work, at a gym, on a sports field. Doctors call this an out-of-hospital cardiac arrest (OHCA).
1.3 What an AED is
An AED (automated external defibrillator) is a portable box that can shock a stopped heart back into a normal rhythm. It talks you through every step out loud, and it will only shock if it detects a rhythm that needs it. Anyone can use one, with no training required. You usually see them in a white or red wall cabinet with a heart-and-lightning symbol.
1.4 Why minutes matter
Classic research found that a victim's chance of survival drops by roughly 7 to 10 percent for every minute without defibrillation. After about 10 minutes, survival is very low. An ambulance in a typical U.S. town takes around 7 to 10 minutes to arrive, so the AED that matters most is the one a bystander (a regular person nearby) can grab before the ambulance gets there.
That is why our project uses a 3-minute goal: someone runs to the AED and back, and the victim gets shocked within about three minutes of collapsing.
1.5 The problem we think exists in [Town]
AEDs get placed wherever a business or school happened to buy one, not where they are most needed.
Many AEDs are inside buildings that lock at night or on weekends. An AED you cannot reach is the same as no AED.
Some are expired: the battery or the sticky pads have a shelf life.
Even when an AED is close, people often do not know it is there, or are too afraid to use it.
1.6 Our research question (plain version)
Research question
How much of [Town] can actually get an AED to a cardiac arrest victim within 3 minutes, how does that change between day and night and between neighborhoods, and where should new AEDs go to save the most lives?

1.7 What we will actually do
Find every public AED. We walk, call, and email schools, gyms, churches, stores, and city buildings. For each AED we record where it is, what hours it can be reached, whether it is locked, and whether it is expired.
Draw the map. Using free map data, a computer program figures out how far a person can walk in 90 seconds from each AED along real sidewalks and streets.
Do it again at night. We remove AEDs that are locked at that hour and redraw the map. We expect big holes to appear.
Ask the public. A 5-question anonymous survey: do you know where the nearest AED is, would you use one, have you had CPR training, your age group, and your neighborhood.
Check fairness. We compare coverage between richer and poorer neighborhoods and between younger and older ones.
Pick the best new spots. A math method chooses where to put 1, 3, 5, or 10 new AEDs to cover the most people.
Estimate lives saved. Using published survival research, we estimate how many more people could survive each year if the city followed our plan.
Present to the community. We share our map and recommendations with [city council / fire department / school board].
1.8 Glossary: every technical word in this project
Term
What it means
Sudden cardiac arrest
The heart suddenly stops pumping because its electrical rhythm fails.
OHCA
Out-of-hospital cardiac arrest. A cardiac arrest that happens anywhere except a hospital.
AED
Automated external defibrillator. A talking box that shocks the heart back into rhythm. Anyone can use it.
Bystander
A regular person who happens to be nearby when someone collapses.
CPR
Cardiopulmonary resuscitation. Pushing hard and fast on the chest to keep blood moving until the AED or ambulance arrives.
EMS
Emergency Medical Services: ambulances and paramedics.
GIS
Geographic Information System. Software for making maps that contain data, like ArcGIS or QGIS, or Python code.
OpenStreetMap (OSM)
A free, Wikipedia-style map of the world, including sidewalks and footpaths, that anyone can download.
Network distance
Distance measured along real streets and paths, the way a person actually has to walk. Straight-line distance ignores walls, highways, and rivers.
Isochrone
A shape on a map showing everywhere you can reach in a set amount of time. Ours shows everywhere within 90 seconds' walk of an AED.
Coverage
The percent of people (or area) that falls inside at least one AED's isochrone.
Temporal coverage
Coverage at a specific hour of the day, counting only AEDs that are unlocked at that hour.
Census block group
A small neighborhood-sized area (about 600 to 3,000 people) that the U.S. Census reports data for.
Demand point
A spot on the map where a cardiac arrest could happen, weighted by how many people are there and how at-risk they are.
Equity
Fairness: does every neighborhood get similar protection?
Lorenz curve
A graph that shows how evenly something is shared. A perfectly fair split is a straight diagonal line; the more the curve sags, the more unequal.
Gini coefficient
One number summarizing the Lorenz curve. 0 means perfectly equal; 1 means one place gets everything.
Spatial autocorrelation
Nearby places tend to be similar. Statistics have to account for this or they overstate how sure they are.
Moran's I
A test for spatial autocorrelation. It tells us whether well-covered or poorly-covered areas cluster together.
Optimization
Using math to find the best choice out of a huge number of possible choices.
MCLP
Maximal Covering Location Problem. The classic math problem: given p new facilities, where do you put them to cover the most demand?
Integer programming
A kind of optimization where the answers must be whole numbers, like 'put an AED here: yes (1) or no (0).'
Greedy algorithm
A simple strategy: place the single best AED, then the next best, and so on. Fast, but not always the true best.
Sensitivity analysis
Re-running the analysis with different assumptions (like walking speed) to check that the conclusion does not change.
Logistic regression
A statistics method that predicts a yes/no outcome, like 'knows where the AED is,' from several factors at once.
Odds ratio
How much a factor multiplies the odds of the outcome. An odds ratio of 2 means twice the odds.
Confidence interval (95% CI)
The range we are 95% confident contains the true value.
IRB / SRC
Institutional Review Board / Scientific Review Committee. The group that approves research involving people before it starts. ISEF requires it for our survey.

1.9 Who does what
Member
Role
Main jobs
[Member 1]
Project lead and EMS contact
IRB paperwork, emails to fire department, city, and schools; keeps the timeline
[Member 2]
AED census lead
Organizes the AED hunt, the data spreadsheet, photos, expiry checks
[Member 3]
Survey and statistics
Builds the survey, recruits respondents, runs the regression and equity analysis
[Member 4]
Maps and code
Python pipeline, isochrones, optimization, poster figures

Everyone helps with the AED census and everyone speaks during the 5-minute presentation.
1.10 How to explain it to a judge in 30 seconds
Elevator pitch draft
"If someone's heart stopped right here, right now, would you know where the nearest AED is? We mapped every public AED in [Town] and found that [X] percent of residents can be reached in time during the day, but only [Y] percent at night, because most AEDs are locked inside closed buildings. Then we used optimization to find the [5] locations that would close the biggest gaps, which we estimate could save [Z] more lives every year."
Fill in X, Y, and Z after the analysis.

Part 2. The Technical Version
2.1 Research question and hypotheses
Primary question. What fraction of [Town]'s population-weighted cardiac arrest risk receives effective AED coverage, where effective coverage accounts for walking distance, hour-by-hour access, and bystander awareness, and what placement of p additional AEDs maximizes that coverage?
ID
Hypothesis
H1
Daytime (12:00) population-weighted geometric coverage will exceed night-time (02:00) coverage by at least 2-fold, because most AEDs are in buildings with limited hours.
H2
Coverage will be unequally distributed (Gini > 0.4), and block-group median household income will positively predict coverage after controlling for population density (spatial lag model).
H3
Effective coverage, which multiplies in public awareness and willingness, will be under half of geometric coverage.
H4
Optimal MCLP placement of 5 new 24/7 AEDs will increase night-time coverage by more than placing the same 5 AEDs at the sites a greedy, daytime-only heuristic would choose.

2.2 Background and where we fit
Survival from OHCA falls sharply with every minute to defibrillation (Larsen et al., 1993). Public-access defibrillation programs place AEDs where bystanders can reach them, but placement is usually ad hoc. Chan et al. (2013) showed that mathematical optimization identified better AED locations in Toronto than existing placement, and Sun et al. (2016) showed that limited building hours create large temporal coverage gaps and that optimizing for time-of-day availability closes them. The underlying model is the Maximal Covering Location Problem (Church & ReVelle, 1974).
Gap we address. Published optimization work is concentrated in large metro areas and models AED geometry and hours but not whether the public knows where AEDs are or would use them. We (1) apply the method to a small community with no existing analysis, (2) add an equity analysis by neighborhood income and age, and (3) introduce an effective coverage metric that folds measured bystander awareness and willingness into the geometric model, then optimize on it.
2.3 Data sources
Dataset
Source
Use
AED registry (primary)
Team field census + [county EMS / PulsePoint AED registry if available]
Locations, hours, lock status, expiry
Pedestrian network
OpenStreetMap via OSMnx
Walking graph for network distance
Population and age
U.S. Census ACS 5-year, block group level
Demand weights, age-risk weighting
Median household income
ACS 5-year, table B19013
Equity analysis
OHCA locations (optional)
[County EMS], aggregated to block group or grid
Risk-weighted demand; validation
Bystander readiness
Team survey (n target ≥ 385)
Awareness and willingness probabilities
Candidate sites
City-owned buildings, transit stops, parks, 24/7 businesses
Feasible locations for new AEDs

2.4 Methods
M1. AED field census protocol
Each AED is a record with these fields: id, latitude, longitude (from phone GPS, verified on satellite view), site type, indoor/outdoor, cabinet locked (Y/N), access hours for each day of week (7 × 24 binary availability vector), signage visible from entrance (Y/N), pad expiry date, battery indicator status, and a photo. Two team members independently record a 20% subsample to measure inter-rater agreement (Cohen's κ for categorical fields).
M2. Network walking-time catchments
We download the pedestrian graph with OSMnx and compute, for each AED j, the set of network nodes reachable within a one-way distance budget r. The retrieval model assumes the bystander leaves the victim, gets the AED, and returns, so the one-way budget is half the retrieval time.
r = v · (T_retrieve / 2)
With walking/jogging speed v = 1.2 m/s and T_retrieve = 3 min, r ≈ 108 m, close to the 100 m coverage radius used in the AED optimization literature. Sensitivity analysis: r ∈ {100, 200, 400} m and v ∈ {1.0, 1.4, 2.0} m/s.
M3. Demand surface
We build a 100 m hexagonal grid over [Town]. Block-group population is distributed onto hexes by dasymetric mapping (only onto residential and commercial land use, not parks or water). Each hex i gets a risk weight that up-weights older residents, since OHCA incidence rises steeply with age:
w_i = Σ_a  pop_{i,a} · λ_a
where a indexes age bands and λ_a is the age-specific OHCA incidence from published registry data. If EMS provides historical OHCA counts, we instead fit a Poisson model and use the smoothed predicted counts as w_i.
M4. Time-dependent geometric coverage
Let A_{j,h} = 1 if AED j is accessible at hour h of the week (h = 1…168) and N_i be the set of AEDs within network distance r of hex i. Geometric coverage at hour h is:
C_geo(h) = Σ_i w_i · 1[ Σ_{j∈N_i} A_{j,h} ≥ 1 ]  /  Σ_i w_i
We report C_geo for every hour and the weekly average, and map daytime (Tue 12:00) against night-time (Tue 02:00).
M5. Effective coverage (our new metric)
Geometric coverage assumes that a bystander knows the AED is there and is willing to use it. We relax that using survey estimates:
C_eff(h) = Σ_i w_i · 1[covered_i(h)] · p_know,g(i) · p_use,g(i)  /  Σ_i w_i
where g(i) is the neighborhood of hex i and p_know, p_use come from the survey (with a logistic-regression model used to smooth estimates for neighborhoods with few responses). We propagate survey uncertainty by bootstrap (2,000 resamples) and report C_eff with a 95% CI.
M6. Equity analysis
Aggregate coverage to block groups; plot a Lorenz curve of covered risk against cumulative population and compute the Gini coefficient.
Test spatial clustering of coverage with global Moran's I and local LISA maps (PySAL).
Because coverage is spatially autocorrelated, fit a spatial lag regression: coverage_k = ρ·W·coverage + β1·income_k + β2·density_k + β3·pct65plus_k + ε_k, where W is a queen-contiguity weights matrix. Compare with ordinary least squares using AIC.
M7. Optimization: time-aware Maximal Covering Location Problem
Let J be candidate sites, x_j = 1 if a new 24/7 AED is placed at j, y_{i,h} = 1 if hex i is covered at hour h, and E_{i,h} = 1 if hex i is already covered by an existing accessible AED at hour h. For a budget of p new AEDs:
maximize   Σ_h Σ_i w_i · y_{i,h}
subject to   y_{i,h} ≤ E_{i,h} + Σ_{j∈M_i} x_j     ∀ i, h
Σ_j x_j = p,     x_j ∈ {0,1},     0 ≤ y_{i,h} ≤ 1
M_i is the set of candidate sites within distance r of hex i. We solve with PuLP and the open-source CBC solver for p = 1…10 and plot the marginal-gain curve (coverage added per AED) to show diminishing returns. To keep the model small, h is sampled at 6 representative hours instead of all 168. We compare the optimal solution against (a) a greedy heuristic and (b) a daytime-only MCLP, which tests H4. A second run optimizes C_eff instead of C_geo to see whether placement shifts toward low-awareness neighborhoods.
M8. Translating coverage into lives
Larsen et al. (1993) modeled witnessed-arrest survival as a linear function of minutes to CPR, minutes to defibrillation, and minutes to advanced care. We estimate the change in expected annual survivors as:
ΔS = N_OHCA · f_public · f_witnessed · ΔC_eff · (S_AED − S_EMS)
where N_OHCA is expected annual arrests in [Town] (from incidence × population), f_public and f_witnessed are the published fractions of arrests in public places and witnessed by a bystander, and S_AED − S_EMS is the survival difference between bystander defibrillation at about 3 minutes and waiting for EMS at [local median response time]. All inputs come from published sources, and we report a low/central/high range rather than one number. Verify the exact Larsen coefficients from the original paper before using them.
M9. Bystander readiness survey
#
Item
Response
Q1
Do you know where the nearest AED is to your home / school / workplace?
Yes, I could walk to it / Roughly / No
Q2
If someone collapsed and an AED was nearby, would you use it?
Definitely / Probably / Probably not / No
Q3
Have you been trained in CPR or AED use in the last 2 years?
Yes / More than 2 years ago / Never
Q4
Age group
18–24 / 25–44 / 45–64 / 65+
Q5
Which neighborhood do you live in?
Map-based list of [Town] areas

Sample size. For a ±5% margin of error at 95% confidence on a proportion near 50%, n ≈ 385. Recruit at public locations, the library, community events, and through the school newsletter to parents. Survey adults only to keep human-subjects review minimal-risk. Analysis: logistic regression of knows-location (Q1 = yes) on CPR training, age group, and neighborhood; report odds ratios with 95% CIs. Weight responses to match the census age distribution (post-stratification) to reduce sampling bias.
M10. Optional AI extension: predicting where arrests happen
Only if EMS shares historical OHCA locations. Train a gradient-boosted model (XGBoost) to predict OHCA counts per hex from age structure, density, land use, and points of interest (gyms, senior centers, transit). Use spatial cross-validation (hold out whole neighborhoods, not random hexes) so the model is not just memorizing nearby points, and compare against the age-weighted baseline with Poisson deviance. Then re-run M7 using the predicted risk as w_i. Explain predictions with SHAP values so the poster can show which features drive risk.
2.5 Code skeleton (Python)
import osmnx as ox, networkx as nx, geopandas as gpd, pulp
 
G = ox.graph_from_place("[Town], [State], USA", network_type="walk")
aeds = gpd.read_file("aed_census.geojson")      # from the field census
hexes = gpd.read_file("demand_hexes.geojson")   # w_i already computed
 
R = 108  # metres one-way, from r = v * T/2
aeds["node"]  = ox.nearest_nodes(G, aeds.geometry.x, aeds.geometry.y)
hexes["node"] = ox.nearest_nodes(G, hexes.centroid.x, hexes.centroid.y)
 
def reach(node):  # nodes within R metres along the network
    return set(nx.single_source_dijkstra_path_length(G, node, cutoff=R, weight="length"))
 
# coverage at hour h: hex covered if any AED open at h reaches its node
def covered(h):
    open_nodes = set().union(*[reach(n) for n, a in zip(aeds.node, aeds[f"h{h}"]) if a])
    return hexes.node.isin(open_nodes)
 
# MCLP for p new 24/7 AEDs at candidate sites
def mclp(cands, hours, p):
    m = pulp.LpProblem("AED", pulp.LpMaximize)
    x = {j: pulp.LpVariable(f"x{j}", cat="Binary") for j in cands.index}
    y = {(i, h): pulp.LpVariable(f"y{i}_{h}", 0, 1) for i in hexes.index for h in hours}
    m += pulp.lpSum(hexes.w[i] * y[i, h] for i, h in y)
    for h in hours:
        cov = covered(h)
        for i in hexes.index:
            near = [j for j in cands.index if hexes.node[i] in reach(cands.node[j])]
            m += y[i, h] <= int(cov[i]) + pulp.lpSum(x[j] for j in near)
    m += pulp.lpSum(x.values()) == p
    m.solve(pulp.PULP_CBC_CMD(msg=False))
    return [j for j in x if x[j].value() > 0.5]
Precompute and cache reach() for every node before running mclp; the version above is written for readability, not speed.
2.6 Planned poster figures (HOSA allows 2 to 5)
Day vs. night coverage map: two side-by-side maps of [Town] with covered hexes shaded.
Coverage across the week: line chart of C_geo(h) and C_eff(h) for all 168 hours.
Equity: Lorenz curve with Gini, plus a LISA cluster map inset.
Optimization: map of the 5 recommended sites, plus a marginal-gain curve for p = 1…10.
Survey: bar chart of awareness and willingness by CPR training status, with odds ratios.
2.7 Limitations and sources of bias
Census completeness: we may miss AEDs inside private buildings. We mitigate this by cross-checking against any EMS or PulsePoint registry and reporting the overlap.
Survey sampling bias: convenience samples over-represent engaged residents, so we apply post-stratification weighting and report the unweighted results too.
Model assumptions: walking speed, retrieval behavior, and fixed hours are simplifications. Sensitivity analysis shows whether the conclusions hold across reasonable values.
Ecological fallacy: block-group income describes neighborhoods, not individuals.
Lives-saved estimate: this is a model projection built from published parameters, not an observed outcome. Present it as a range.
2.8 Ethics and approvals
The AED census involves no human participants. Ask permission before photographing inside private businesses.
The adult survey is anonymous and minimal-risk. ISEF still requires IRB/SRC review of any human-participant research before data collection (Forms 1, 1A, 1B, and 4). HOSA requires informed consent: put a consent statement on the first screen of the survey.
EMS data must be aggregated so no individual patient or address can be identified. Follow whatever data-use terms the agency sets.
2.9 Timeline to May 15, 2027
Dates
Milestones
Nov 17 – Dec 5
Finalize research plan; submit IRB/SRC forms; email EMS and city for registry and OHCA data
Dec 8 – Jan 16
AED field census; build OSM network and demand grid; launch survey once approved
Jan 19 – Feb 13
Coverage analysis (M2–M5); survey closes; equity analysis (M6)
Feb 16 – Mar 6
Optimization (M7), lives-saved range (M8), optional ML (M10)
Mar 9 – Apr 3
Poster draft, figures, practice presentation; regional fair / SLC
Apr – May
Present recommendations to [city council / fire dept]; revise poster
By May 15
Upload final 48" × 36" poster PDF to HOSA Digital Upload for ILC

2.10 References (APA)
Boeing, G. (2017). OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex street networks. Computers, Environment and Urban Systems, 65, 126–139.
Chan, T. C. Y., Li, H., Lebovic, G., Tang, S. K., Chan, J. Y. T., Cheng, H. C. K., Morrison, L. J., & Brooks, S. C. (2013). Identifying locations for public access defibrillators using mathematical optimization. Circulation, 127(17), 1801–1809.
Church, R., & ReVelle, C. (1974). The maximal covering location problem. Papers of the Regional Science Association, 32(1), 101–118.
Larsen, M. P., Eisenberg, M. S., Cummins, R. O., & Hallstrom, A. P. (1993). Predicting survival from out-of-hospital cardiac arrest: A graphic model. Annals of Emergency Medicine, 22(11), 1652–1658.
Sun, C. L. F., Demirtas, D., Brooks, S. C., Morrison, L. J., & Chan, T. C. Y. (2016). Overcoming spatial and temporal barriers to public access defibrillators via optimization. Journal of the American College of Cardiology, 68(8), 836–845.
Verify every reference against the original before it goes on the poster, and add your local data sources (county EMS, Census ACS table IDs).

---

## PART 4. Final changes and plan (Nov 19 2026)

The 3-Minute Map: Final Changes, Uploads & Plan to January
HOSA Research Poster 2026-27 | Team: [Member 1], [Member 2], [Member 3], [Member 4] | Chapter #[000] | [School] | [State] HOSA
Updated 19 Nov 2026. Builds on "The-3-Minute-Map.docx" (project explainer) and "Novelty-Check-3-Minute-Map.docx" (17 Nov search). Those two files are unchanged.
1. Where the Project Stands
Project: GIS optimization of public AED placement in [Town], with day/night access, equity by neighborhood, and bystander readiness from our own survey.
Novelty check result: original enough for HOSA (local research we collect ourselves). For ISEF, the core methods are already published (Chan 2013, Sun 2016), so we need a twist that no paper has done.
Already ours: the effective-coverage metric (coverage x measured awareness x measured willingness), the field AED census, the community survey, and a town nobody has analyzed.
Still template text: [Town], [State], team names, chapter #, school, [city council / fire department], [county EMS], local EMS response time.
2. Final Changes to the Project
These are the changes we lock in now. Everything else in the explainer stays as written.
#
Change
Why
1
ADD the AED vs. CPR-training trade-off (new M7b) as our main novelty
Novelty check found no paper that splits one budget between buying AEDs and training people. Strongest answer to "how is this different from Toronto?"
2
ADD "Registry vs. Reality" (new M4b)
Costs almost nothing extra: the field census already records expired pads, dead batteries, locked cabinets, and signage. We measure how much the official registry overstates coverage.
3
MOVE effective coverage (M5) to the center of the poster
It is the one piece that is clearly new today. Every figure should show C_geo next to C_eff.
4
CUT M10 (ML risk prediction + SHAP)
Novelty check: Freiburg and Hong Kong already did it almost exactly. It adds work and no novelty. Keep the age-weighted demand surface (M3).
5
KEEP retrieval-time experiment as optional only
Needs extra IRB approval. Do it only if the survey approval comes through early and there is spare time in February.
6
ADD hypotheses H5 and H6 (below)
Each new piece needs a testable prediction.
7
VERIFY before using: Larsen et al. (1993) coefficients; Google Scholar searches from the novelty check
The explainer says to verify Larsen. Do not write "first" on the poster until the 3 Scholar searches come back empty.
8
READ in full: Sun 2016, Lee 2024, the Freiburg paper, the Hong Kong paper
The novelty check used search summaries for some of these.

2.1 New hypotheses
ID
Hypothesis
H5
For the same budget, a mix of new AEDs and neighborhood CPR/AED training gives higher effective coverage (C_eff) than spending the whole budget on AEDs.
H6
Coverage computed from the official registry will be higher than coverage from AEDs the census finds actually ready (in date, charged, reachable, signed).

2.2 New method M7b: one budget, two choices
Budget B. Option 1: place a new 24/7 AED at candidate site j for cost c_A (about $1,500-2,500 per the novelty check; confirm with a local quote). Option 2: run a CPR/AED-awareness training in neighborhood g for cost c_T, which raises that neighborhood's p_know and p_use.
Decision variables: x_j in {0,1} (buy AED at j), z_g in {0,1} (train neighborhood g).
Budget: c_A * sum(x_j) + c_T * sum(z_g) <= B.
Effect of training: p_know and p_use in g go up by delta when z_g = 1. Take delta from published training studies, and run it low / central / high as a sensitivity analysis.
Objective: maximize C_eff. Because coverage and readiness multiply, give each hex two weights: w_i * p(g) if untrained and w_i * p'(g) if trained, and pick one with a linear constraint. The model stays a linear integer program and PuLP + CBC still solves it.
Output: for each budget level, how many AEDs vs. how many trainings, and which neighborhoods. Poster figure: "Where hardware beats people."
Needs from us: local CPR class cost (Red Cross / AHA / fire dept), local AED quote, and survey answers by neighborhood (Q1, Q2, Q3 already cover this).
2.3 New method M4b: Registry vs. Reality
Get the official list ([county EMS] or PulsePoint AED registry).
Match each registry AED to a census record. Flag: missing, expired pads, battery warning, locked, no signage.
Compute C_geo three ways: registry as listed, census found, census ready-to-use. Report the gap in percentage points.
Uses census fields from M1 (already planned), so no new fieldwork.
3. Final Uploads & Submissions
Every item that has to be filed, sent, or uploaded, in order.
Item
Where it goes
When
Owner
IRB/SRC forms (ISEF Forms 1, 1A, 1B, 4) for the survey
School SRC / IRB
By Dec 5 (explainer timeline)
[Member 1]
Survey consent screen (HOSA informed-consent requirement)
First page of the online survey
With the IRB packet
[Member 3]
Data request: AED registry + aggregated OHCA counts + median response time
[County EMS] / fire department / city
Email by Dec 5
[Member 1]
Cost quotes: AED unit price + CPR class cost (for M7b)
Local vendor, Red Cross / AHA, fire dept
By Dec 19
[Member 1]
Survey launch
Online link + paper copies
Only after IRB approval
[Member 3]
Code + data backup
Shared team folder (GitHub or Drive)
Weekly from Dec 8
[Member 4]
Regional / State Leadership Conference entry
[State] HOSA
Check state deadline: ____________
[Member 1]
Final 48" x 36" poster PDF
HOSA Digital Upload (for ILC)
By May 15, 2027
All
Recommendations presentation
[City council / fire dept / school board]
Apr-May 2027
All

4. Plan Until January
Goal by mid-January: approvals done, data requests answered, AED census mostly finished, survey live, and the Python pipeline running on real [Town] data.
Dates
What we do
Done when
Nov 19-26
Fill in every [placeholder] in the explainer. Run the 3 Google Scholar searches from the novelty check. Split up the 4 papers to read in full. Pick the town boundary.
No placeholders left except X/Y/Z results; Scholar search notes saved
Nov 27-Dec 5
Write and submit the IRB/SRC packet (Forms 1, 1A, 1B, 4 + survey + consent screen). Email EMS, fire dept, and city for registry, OHCA counts, response time. Finalize census data sheet (M1 fields + registry match column for M4b).
IRB packet submitted; all 3 data emails sent
Dec 8-12
Start AED census: schools, city buildings, rec centers first. [Member 4] builds the OSMnx walking network and 100 m hex grid. Ask for AED and CPR class quotes.
20+ AEDs recorded; walking graph + hex grid built
Dec 15-19
Census: gyms, churches, stores. Second person re-records 20% of sites (Cohen's kappa). Census + ACS population into the demand surface (M3). First daytime coverage map.
First day/night map from real data; quotes received
Dec 22-Jan 2
Winter break, light load. Finish census gaps (weekend/night lock checks). [Member 4] codes M7b (AED vs. training) on test data. Everyone reads assigned papers and writes a 5-line summary.
Census near complete; M7b runs on test data
Jan 5-9
Launch survey if IRB approved (library, events, school newsletter to parents; adults only). Match registry list vs. census (M4b). Follow up on any unanswered EMS requests.
Survey live; registry vs. census table done
Jan 12-16
Census closed. Coverage for all 168 hours (M4). Check survey count toward n = 385. Draft the 30-second pitch with the M7b twist.
Census final; C_geo for every hour; 100+ survey responses

After January (unchanged from the explainer): survey closes and equity analysis (Jan 19-Feb 13), optimization incl. M7b and lives-saved range (Feb 16-Mar 6), poster + practice (Mar 9-Apr 3), community presentation (Apr-May), final upload by May 15.
5. Who Owns the New Work
Member
Added this round
[Member 1] Lead + EMS contact
Registry request for M4b, AED and CPR class quotes, state conference deadline
[Member 2] Census lead
Registry-match column + readiness flags on the census sheet; 20% re-record for kappa
[Member 3] Survey + stats
Consent screen; per-neighborhood p_know / p_use for M7b; training effect (delta) from literature
[Member 4] Maps + code
Code M7b (budget split) and M4b (three-way coverage); drop M10 code

6. Updated 30-Second Pitch (draft)
"If someone's heart stopped right here, would you know where the nearest AED is? We mapped every public AED in [Town]. [X]% of residents are covered in the day but only [Y]% at night, and the official list overstates coverage by [R] points. Then we asked a harder question: with a fixed budget, should the city buy more AEDs or train more people? Our model says [mix], which we estimate could save [Z] more lives a year."
Fill in X, Y, R, Z, and the mix after the analysis.

---

## PART 5. Novelty check (Nov 17 2026) - note: novelty is no longer a requirement

Novelty Check
The 3-Minute Map: AED placement, coverage, and bystander readiness in [Town]
Search date: November 17, 2026 · Method: targeted web and literature searches (5 queries) · Scope: peer-reviewed papers, theses, preprints, and science-fair listings

Bottom line
For HOSA: original enough. HOSA asks for local research the team conducts itself, and this project is exactly that.
For ISEF: the core methods are already published. Without a new twist, a strong judge will see it as Sun et al. (2016) applied to a smaller town. The effective-coverage metric is the only clearly new piece today. Section 4 lists ways to fix that.
1. Component-by-component check
Project component
Done before?
Evidence
Optimizing AED placement with a covering model (MCLP)
Yes, widely
Toronto, Copenhagen, Singapore, Nanjing, Riyadh. See Singapore PAROS, Riyadh dissertation, Nanjing.
Day vs. night (building-hours) coverage
Yes
Sun et al. 2016, Toronto (PMC, eScholarship); Marin County 2025 thesis found temporal access was not the main limit there (UW).
Coverage inequality by neighborhood income
Yes
Lee et al. 2024, Resuscitation Plus (DOAJ); Guangzhou GWR study (MDPI); national spatiotemporal deficits 2025 (PMC). Race/income gaps in bystander AED use (Newswise).
ML risk prediction + SHAP + optimization (our M10)
Yes, nearly identical
Freiburg decision tree + greedy (PMC); Hong Kong learn-then-optimize with SHAP + integer programming (arXiv); Twente thesis (UT).
Bystander behavior inside location models
Partly
Toronto-based models incorporate "differences in bystander behavior" (ResearchGate).
Locally surveyed awareness + willingness, by neighborhood, multiplied into coverage (our M5)
Not found
Willingness/awareness surveys exist separately (China, Japan). Nanjing pairs a survey with a placement model, but we could not confirm the survey feeds the model.
Applied to [Town] (small U.S. community)
Not found
No analysis found for this town. New location, known method.
High school / ISEF projects on AED placement
Not found
No ISEF listings found. The topic is not crowded at fairs.

2. What a judge will likely say
"How is this different from the Toronto spatiotemporal work?" The team needs a one-sentence answer that points to something those papers did not do. Today that answer is the effective-coverage metric. Adding one of the twists below makes the answer much stronger.
3. What is genuinely ours right now
Effective coverage: coverage × measured awareness × measured willingness, by neighborhood, with bootstrap uncertainty.
Local application and recommendation delivered to [city council / fire department].
Primary data: a field AED census plus a community survey, both collected by the team.
4. Twists that add novelty (pick 1 or 2)
AED vs. training trade-off (strongest). One budget, two choices per neighborhood: buy AEDs (about $1,500–2,500 each) or run CPR/AED-awareness training that raises that area's awareness and willingness. The optimizer decides where hardware beats people. No paper found that does this joint allocation.
Registry vs. reality. Use the field census (expired pads, dead batteries, locked cabinets, no signage) to measure how much coverage the official registry overstates. Readiness audits exist, but linking them to a coverage gap is less common.
Retrieval-time experiment. Volunteers actually fetch AEDs while timed, testing the standard 100 m / 90-second assumption. Needs IRB approval; low risk.
5. Limits of this check
5 searches on one date. Not a systematic review, so absence of evidence is not proof of novelty.
Some findings come from search summaries, not full-text reading. Read the key papers (Sun 2016, Lee 2024, Freiburg, Hong Kong) in full.
Before claiming "first" on the poster, search Google Scholar for: AED location optimization CPR training budget allocation; AED coverage bystander awareness survey; AED registry accuracy audit coverage.

