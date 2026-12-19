# Evaluating transformable furniture in compact housing: Schedule-based layout checks in observed plans and generated dwellings

**Short title:** Transformable furniture in compact housing

Feng He ¹, Dan Zhang ² and Zhantu Liang ³,*

¹ Faculty of Art and Design, Guangxi Polytechnic University, Nanning, Guangxi, China

² School of Art and Design, Guangzhou Polytechnic University, Guangzhou, Guangdong, China

³ Institute of Ultrasonic Technology, Shenzhen Polytechnic University, Shenzhen, Guangdong, China

\* Corresponding author. E-mail: liangzhantu@szpu.edu.cn (ZL)

## Abstract

A floor plan can accommodate a bed at night yet leave too little room for daytime activities. We compared static furniture, convertible furniture held in one state and furniture switched across daily activities. Four stipulated household schedules were applied to 2,109 observed plans and 510 generated shells. Observed plans started at 16.75 m² and had source medians of 40.47 and 45.48 m². All results for the 8–20 m² Hong Kong scenario used generated geometry. A separate validator scored the share of scheduled demand served. Mean paired increases from static to switched furniture ranged from 0.0087 to 0.0288 on a zero-to-one scale. Only the parent-and-child contrast remained positive under our solver sensitivity rule. We also mapped scores onto a population curve for static furniture. Median positive differences on this curve were 6.21 m² for 448 of 2,109 couple cases and 5.00 m² for 721 of 2,109 parent-and-child cases with both scores identifiable. The median across all pairs was zero for both schedules. A small scaling experiment showed limited correspondence between this index and the additional area needed to match a score. Layout checks omit daylight, ventilation, privacy, acoustics, thermal comfort, ceiling height, crowding and health. They cannot justify reducing area minima.

## 1. Introduction

Whether a table and a bed fit in the same room depends on when people need them. A couple receiving guests may need a larger table only at dinner. A parent resting while a child studies needs two usable places at once. These differences matter when assessing a plan against a list of furniture.

We ask how the share of daily demand served changes across furniture strategies on the same observed plans. We then examine how reliably a population curve expresses that difference in square metres and whether a size cutoff and a layout check agree. Section 2 relates these questions to earlier work. Section 3 describes the model and uncertainty analysis. Section 4 presents paired results and stress tests. Sections 5 and 6 discuss interpretation and conclusions.

## 2. Related work and adopted concepts

Özer and Jacoby examine dwelling usability [@ozer2022dwelling]. Furniture lists and dimensional checks offer a way to test a particular plan [@pedro2009dwellings]. Room studies illustrate how a folded bed changes available floor space [@bu2026compact]. An exposed patch of floor need not fit an accessible desk. We therefore score activities with explicit clearance and access requirements.

Xiong and colleagues study motion planning between indoor configurations [@xiong2021motion]. We check occupied states and omit the swept path between them. SceneExplorer explicitly schedules and organizes transformable layouts [@zhang2025sceneexplorer]. We take the activity timetable as given and compare matched strategies. The MAFC framework addresses dynamic layout transformation [@xiong2026mafc]. Our outcome is the share of household demand served across a corpus. These distinctions concern the evaluation question. They give no basis for claiming priority in scheduling.

Space standards address a broader question. England's nationally described space standard combines gross internal area with bedroom and storage requirements [@englandspace]. Ulrich proposes internal areas for long-term flourishing [@ulrich2025minimum]. Hong Kong defines a statutory internal floor area for basic housing units [@hksar2025basic; @bhurecognition]. The constructs differ even before any furniture is placed.

## 3. Materials and methods

### 3.1. Plans and sampling

We defined net internal area (NIA) as the union of furnishable, storage, circulation and fixed-service spaces, excluding walls and balconies. We removed duplicate geometries within each source. We sampled Swiss plans by 2 m² band and room count with at most five plans per site. We retained all eligible ResPlan units [@standfest2022swiss; @abouagour2025resplan]. Table 1 separates these plans from generated shells. Product listings informed the dimension audit [@collins2022abo]. Census counts supplied context only.

**Table 1. Sources and coverage.** Areas are minimum, median and maximum NIA in m². AI-assisted scripts produced the tabulation.

|Source|Eligible|Selected|Evaluable|Area|
|---|---:|---:|---:|---|
|Swiss Dwellings|2,327|1,348|1,236|16.75 / 40.47 / 50.00|
|ResPlan|884|884|873|25.56 / 45.48 / 49.96|
|Generated shells|510|510|510|8.00 / 16.00 / 40.00|

We screened empty plans for access to fixed services and the furnishable floor. Failure may reflect either tight circulation or how a doorway was drawn. We kept evaluable plans even when no item fit. Fig 1 shows how candidate layouts returned to the search after a failed path check.

**Fig 1. From plans to paired scores.** A path cut excludes a blocked combination before the next search round. AI-assisted code generated this diagram.

### 3.2. Schedules and strategies

The schedules are design assumptions. We did not calibrate them to time-use surveys. The six slots cover night, morning, day, evening, dinner and leisure for 8, 2, 8, 2, 1 and 3 hours. Morning includes storage and dining for two. Dinner requires two seats except on guest days. Table 2 gives the remaining requirements. Different demands in a slot need distinct items. Furniture stays in place across slots and day types.

**Table 2. Stipulated daily demands.** AI-assisted code implemented these schedules. Storage is in wardrobe-equivalent units.

|Schedule|Sleep|Storage|Day|Evening|Leisure|
|---|---|---:|---|---|---|
|H1 commuter|Single|1|Away|Rest|Rest and optional work|
|H2 remote worker|Single|1|Work|Rest|Rest|
|H3 couple|Two|2|Work|Rest for two|Rest for two|
|H4 parent and child|Separate beds|1.5|Away|Work and rest|Rest for two|

Optional work has weight 0.3. Other demands have unit weight. Couples require four dinner seats on days with frequency 0.143. Static layouts (S0) use conventional items. Form only (S1) also permits convertible items in a fixed state. Form plus time (S2) permits state changes. We count each dwelling, schedule and strategy once. The 31,428 records each contain multiple slot arrangements.

### 3.3. Search and verification

We used OR-Tools CP-SAT [@perron2023cpsat] to select poses, states and assignments. Bodies cannot overlap or obstruct another item's operating clearance. Clearance strips may overlap one another. Box 1 gives the search parameters and boundaries. S1 Text gives the full geometry rules.

**Box 1. Model assumptions and boundaries.** AI-assisted code implements these parameters.

|Component|Rule|
|---|---|
|Shell|17 areas from 8 to 40 m², five aspect ratios from 1 to 3, three entrances and two window positions. A 1.20 × 1.50 m toilet and 1.20 × 0.60 m kitchenette remain fixed.|
|Empty screen|Require 0.60 m service paths and at least half the furnishable cells within the walking region or accessible within another 0.60 m.|
|Search grid|Four orthogonal orientations on a 0.10 m grid. At or below 20 m² use 0.10 m anchor steps and 120 s. Above it use 0.20 m and 30 s.|
|Objective|Configured service, effort and window weights are 1,000, −1 and 0.01. Integer scaling protects service priority.|
|Incumbents|Start with a greedy feasible layout and recheck earlier strategies as hints. Allow up to 30 rounds of at most 5 s with path cuts.|
|Curve|Use the earliest crossing on supported midpoints. Equal scores give zero. Clip out-of-range scores only to calculate lower bounds.|
|Kit|Screen sizes on 30 training shells by successive halving. Rank by mean quality-adjusted score then effort. Check transfer on 15 held-out shells and 15 small observed plans.|

A separately implemented validator rebuilds item masks, checks service assignments and tests access with disc erosion, four-neighbor search and dilation. It shares the input raster, schedule definitions and scoring function with the optimizer. An unreachable item loses credit. Structural violations invalidate a layout. We injected defects into controlled fixtures to test both responses. This procedure checks implementation consistency.

### 3.4. Outcome definitions

**Box 2. Five measures**

- Functional capacity (FCI) is served demand divided by total demand within a day, weighted by slot duration and demand weight, then averaged over day frequencies. Storage receives proportional credit up to one.
- Transformation burden is the daily sum of state changes times item-specific effort, including the return from the last slot to the first, averaged over day types.
- Equivalent-area gain is the difference between the areas assigned to S2 and S0 scores on the same static reference curve.
- Minimum adequate area is the fitted area where half the plans reach a specified score. This is a statistical crossing.
- Quality-weighted capacity multiplies each fulfilled non-storage demand by the lowest dimensional quality among its assigned items before computing FCI.

For quality we interpolate separate curves for single and double wall-bed widths, desk width and deployed depth, and table width and deployed depth. Desks and tables take the lower of their two scores. Wardrobe frontage determines storage units. S1 Text gives all knots. We varied the aggregate quality penalty and bounded the effect of changing component weights where item assignments were unavailable.

### 3.5. Estimation and sensitivity

At revision we designated the paired observed mean S2 minus S0 in each household as the primary family. This choice was not preregistered. All other outcomes are exploratory. We independently resampled Swiss sites and ResPlan dwellings 2,000 times. We retained all records within sampled sites and repeated the analysis sampling individual dwellings. We report percentile intervals and Holm-adjusted two-sided centered bootstrap probabilities across households. These describe sampling conditional on the search outputs. Reusing incumbents favors nonnegative changes by construction.

For each available source and area band we drew one archived geometry with the project seed. We crossed two seeds with 5 and 15 s caps for all schedules and strategies. We expanded each sampling interval by the largest absolute difference between a rerun mean contrast and its matched production value. We interpret a contrast only if the expanded interval excludes zero and the effect exceeds that difference. The stress range is descriptive. We used five observed and four generated geometries. We calculated the maximum separately for each population and household. We also rescored the longer baseline-seed layouts under alternative schedules without changing assignments.

Within each household we took median static scores in 2 m² bins, applied a cumulative maximum and interpolated linearly. We inverted both scores only within support. We varied bin width and curve shape. We also enlarged selected observed geometries uniformly and solved S0 again in steps of 2 m² up to 20 m² extra. Each search had 15 s. The first match to the original S2 score is a grid result. Uniform enlargement changes doorways and service spaces as well as rooms.

We used Firth logistic regression to reduce separation bias. We require both outcome classes, convergence, positive slope and an in-range crossing for each arm. The 0.95 rule permits a small shortfall. We also examined 0.90 and complete service. For the Hong Kong scenario we retained the original descriptive logistic fits to quality-weighted scores on 30 templates at each integer area from 8 to 20 m². We applied no population weights.

**Box 3. Method choices.** AI-assisted scripts provided the benchmark evidence in S1 Text.

|Choice|Alternative and trade-off|
|---|---|
|CP-SAT|MILP can express discrete conflicts but needs a linear formulation. Greedy placement is fast. Annealing explores alternatives without a bound. Learned generators require training examples and feasibility checks.|
|Raster check|Exact polygons preserve fine widths. A raster makes repeated path tests practical but loses subcell detail.|
|Curve inversion|Scaling preserves plan shape at greater cost and changes fixture dimensions.|
|Penalized logistic fit|Isotonic fits need less shape information but can give wide flat steps.|
|Cluster bootstrap|Mixed models can model site effects directly with additional distributional assumptions.|

### 3.6. Use of artificial intelligence

OpenAI Codex contributed analysis code, including the optimizer and validator built from the same specification, and prepared revision analyses, tables, figures, supporting files and text. Anthropic Claude contributed planning, review and manuscript edits. Google Gemini drafted and revised prose. The source datasets came from the cited providers. AI-assisted scripts processed those data and generated synthetic geometries. Checks included automated tests, separate layout validation, comparisons against frozen outputs and staged reviews. [AUTHOR TO CONFIRM: tools and versions, translation and polishing including any GPT-6 use, scope of human verification and final author approval.]

## 4. Results

### 4.1. Coverage and selection

Selected Swiss plans had median NIA 40.10 m² versus 36.35 m² for unselected plans. The corresponding one-room shares were 65.6% and 76.8%. Among selected plans, 112 Swiss and 11 ResPlan units failed the empty screen. Counting all failures as inadequate reduced static adequacy at 0.95 from 83.2% to 78.6% for couples and from 75.3% to 71.2% for parents with a child.

Fig 2 illustrates the arrangements. Fig 3 and Box 4 summarize the full sample. Only 18 observed plans fell below 20 m². In the 18–20 m² bin, median static capacity for couples was 0.728 on observed plans and 0.891 on shells. The corresponding parent-and-child medians were 0.762 and 0.929. The shells therefore offer little basis for extrapolating to smaller real homes.

**Fig 2. Examples of furniture states.** We selected couple examples near target areas of 10, 18 and 30 m² for illustration. The smaller examples are shells and the largest is a Swiss plan. AI-assisted scripts produced the layouts and views.

**Fig 3. Mean paired change by area.** Points represent bands, with observed plans and shells plotted separately. AI-assisted scripts generated this figure.

**Box 4. Mean S2 minus S0 by NIA band.** Bands include their lower endpoint and the last includes 50 m². Shells in the last band measure 40 m². AI-assisted scripts generated these values.

| pop      | band   |    n |     H1 |     H2 |     H3 |     H4 |
|:---------|:-------|-----:|-------:|-------:|-------:|-------:|
| observed | 8–20   |   18 | 0.0162 | 0.0556 | 0.1836 | 0.1038 |
| observed | 20–30  |  169 | 0.0126 | 0.0175 | 0.0860 | 0.0891 |
| observed | 30–40  |  549 | 0.0116 | 0.0147 | 0.0349 | 0.0514 |
| observed | 40–50  | 1,373 | 0.0069 | 0.0078 | 0.0102 | 0.0113 |
| shell    | 8–20   |  300 | 0.0464 | 0.0985 | 0.1716 | 0.0890 |
| shell    | 20–30  |  120 | 0.0000 | 0.0000 | 0.0305 | 0.0428 |
| shell    | 30–40  |   60 | 0.0106 | 0.0141 | 0.0000 | 0.0036 |
| shell    | 40–50  |   30 | 0.0300 | 0.0115 | 0.0000 | 0.0321 |

### 4.2. Paired capacity and algorithmic variation

Static furniture served every scheduled demand in 90.8% and 89.1% of observed H1 and H2 cases. For H3 and H4 the shares were 72.7% and 61.0%. All four mean differences were positive under sampling alone (Table 3). Adding configuration variation left only H4 above zero, with an expanded range of 0.0021 to 0.0554.

**Table 3. Observed paired effects and curve summaries.** Mean, low and high give the difference and its 95% sampling interval. Holm gives adjusted probabilities. Count and conditional median refer to identified positive indices. The last two columns give lower bounds across all pairs in m². AI-assisted scripts produced the estimates.

| h   |   mean |     lo |     hi |   holm |   Count |   Median |   Median LB |   Mean LB |
|:----|-------:|-------:|-------:|-------:|-------------:|--------------:|---------------:|-------------:|
| H1  | 0.0087 | 0.0071 | 0.0102 | 0.0020 |            0 |      —      |         0.0000 |       0.1356 |
| H2  | 0.0108 | 0.0090 | 0.0128 | 0.0020 |          160 |        1.3333 |         0.0000 |       0.1049 |
| H3  | 0.0242 | 0.0210 | 0.0274 | 0.0020 |          448 |        6.2108 |         0.0000 |       1.6703 |
| H4  | 0.0288 | 0.0259 | 0.0316 | 0.0020 |          721 |        5.0000 |         0.0000 |       2.4537 |

The solver reported optimal status for 4.60%, 3.85% and 2.76% of production S0, S1 and S2 records. Many other runs reached a primary score bound. Neither status nor the last search bound establishes the quality of every retained layout. We detected no switching effect beyond the stress range for H2, H3 or H4. For H1 the small difference of 0.00015 passed the rule because the sampled runs showed no variation in this contrast. We cannot infer a general switching mechanism from that result.

### 4.3. Schedule sensitivity and burden

Across nine archived plans, reducing night duration by a quarter and renormalizing the day changed mean switched capacity by −0.0186 for H1. Giving optional work full weight changed it by −0.0065. Doubling guest frequency to 0.286 changed H3 by −0.0012. Increasing storage demand by half changed H3 by −0.0150. Removing evening demands changed H4 by 0.0033. These results hold assignments fixed. The older-adult scenario reached mean switched capacity 0.498 across 189 cases including structural failures (S1 Text).

Among identified positive cases, switching effort correlated weakly with the curve index for couples and parents with a child (Spearman coefficients 0.298 and 0.109). The modeled gains therefore carry different effort costs even within a schedule.

### 4.4. Dependence on the reference curve

Of 496 improved couple cases, 448 had positive indices within curve support. For parents with a child, 721 of 757 did. For the couple schedule, the 95% bootstrap range was 4.29–10.00 m² when the curve and membership changed and 5.82–7.26 m² when both were fixed. Across all pairs, the identified shares for couples and parents with a child were 21.2% and 34.2%. With 2 m² bins, changing from a cumulative maximum to a logistic curve moved the conditional medians from 6.21 to 9.42 m² and from 5.00 to 7.79 m². The logistic curve also changed which cases qualified (Fig 4).

The all-pair median was zero in each household because unchanged scores formed a majority. Among 14 archived two-person cases tested by scaling, 10 reached the target. Their rank correlation with the curve index was 0.429. Four did not reach it within the search grid. The curve index cannot predict how much to enlarge an individual dwelling.

**Fig 4. Conditional positive medians by bin width and fit.** Max denotes cumulative maximum and PAVA denotes weighted isotonic regression. Smooth averages adjacent isotonic values. Logit uses a logistic curve. AI-assisted scripts generated the figure.

### 4.5. Adequacy crossings and agreement with area cutoffs

For H4 the fitted observed S0 minus S2 crossing difference was 10.37, 10.78 and 9.13 m² at 0.90, 0.95 and 1.00. H4 alone supported both crossings at 0.95. Couples supported both only at full service, with a difference of 6.76 m². Neither single-person schedule supported a paired crossing at any threshold.

We applied Ulrich's numerical values to study NIA as a construct comparison (Table 4 and Fig 5). Internal floor area under Hong Kong guidance includes partitions and columns. Study NIA excludes walls. All observed plans exceed 8 m² even before adding partitions. No shell reaches 45 m² on the study measure. We omitted these constant comparisons. We could not harmonize Ulrich's wall convention and consequently make no compliance inference.

**Table 4. Agreement between an area cutoff and the S2 check on observed plans.** Each share counts cases where both checks pass or both fail. Cutoffs are in m². Columns give the capacity thresholds. AI-assisted scripts generated this table.

| h   |   cutoff |    0.9 |   0.95 |    1.0 |
|:----|---------:|-------:|-------:|-------:|
| H1  |       30 | 0.8981 | 0.8962 | 0.8938 |
| H2  |       30 | 0.9056 | 0.8890 | 0.8876 |
| H3  |       45 | 0.4324 | 0.4429 | 0.5216 |
| H4  |       45 | 0.4571 | 0.4727 | 0.5363 |

**Fig 5. Agreement across service thresholds.** The household curves can overlap. Table 4 provides exact tabulated values. AI-assisted code generated the figure.

### 4.6. Hong Kong model units

The couple crossing was 18.57 m² for fixed-state convertible furniture and 16.33 m² for switching with the standard catalogue. Optimizing the catalogue and testing a larger kit produced different crossings (Table 5). These comparisons use generated geometry throughout.

**Table 5. Couple quality-score crossings at 0.95 in model units.** The same template grid applies throughout. AI-assisted scripts produced these descriptive fits.

|Strategy|Catalogue or kit|Crossing (m²)|
|---|---|---:|
|S0|Standard|Unsupported|
|S1|Standard|18.57|
|S2|Standard|16.33|
|S2|Optimized catalogue|16.12|
|S2|Larger kit|15.39|

With standard S2 furniture, halving the total quality penalty raised the adequate share from 32.3% to 37.2%. Increasing the penalty by half lowered it to 24.4% (Fig 6). The larger kit remained at 39.5%. The original penalty takes the minimum quality across assigned items. We bounded individual dimension effects using equal weights, single changes of ±50% and 100 Dirichlet draws (S1 Text). The apparent advantage depends on how dimensions enter the score.

**Fig 6. Sensitivity to the aggregate dimensional penalty.** One denotes the original penalty and zero removes it. All points describe generated couple cases. AI-assisted code generated the figure.

## 5. Discussion

### 5.1. What a layout check adds

The contrast between simultaneous homework and rest and occasional guest dining helps explain why a common furniture list can give different scores. In an auxiliary 12 m² square shell, daytime body-free area for the remote worker rose from 9.48 to 10.54 m². The commuter value stayed at 9.56 m². This measure includes fixed services and ignores operating clearances. We cannot attribute the differences to a specific state transition. Earlier motion-planning and scheduling studies explicitly address transitions [@xiong2021motion; @zhang2025sceneexplorer]. Our comparison follows demand across slots but cannot establish that a resident can safely complete a transition. Likewise, a room-level change in clear floor area [@bu2026compact] has a different denominator from the share of daily demand served. Converting one into the other would require matching the room, furniture and schedule.

### 5.2. Health and scope

WHO identifies household crowding as a housing and health concern [@whohousing]. Interviews with Hong Kong subdivided-unit tenants connect housing conditions, insecurity and costs with physical and mental health [@chanhousing]. A furnishability check could supplement a minimum-area requirement. It cannot justify lowering that requirement because it omits daylight, ventilation, privacy, acoustics, thermal comfort, ceiling height, crowding and health.

### 5.3. Limitations

Selection favored larger Swiss units. The observed samples do not resolve the lower end of the generated range. Small rerun samples and short caps make the stress envelopes sensitive to individual cases. Shared specifications can propagate errors into both search and validation. Higher static scores in larger plans are an internal check only. Expert ratings and observed household behavior remain unavailable. Daily switching assumes compliance and ignores effort differences between individuals.

## 6. Conclusions

Observed plans began at 16.75 m² and source medians exceeded 40 m². All 8–20 m² Hong Kong scenario results came from generated geometry. Only the parent-and-child total contrast remained positive after our configuration check. Unlike measures of free floor space or motion feasibility, this score describes scheduled service. The median curve index across all observed pairs was zero for each household. As in earlier scheduling work, timing matters to how the task is defined. Our results provide no general estimate of space released by switching. The model cannot establish safe occupancy or justify smaller area minima because it omits daylight, ventilation, privacy, acoustics, thermal comfort, ceiling height, crowding and health.

## Data availability

S1 Dataset contains derived scores and code for Tables 3–4 and Figs 3–6. The archive is [ZENODO DOI]. The working repository is https://github.com/Casey-sketch-cyber/research. Swiss Dwellings, ResPlan, Amazon Berkeley Objects and Hong Kong census tables are publicly accessible from the sources listed in S1 Text. No third-party request is required.

## Supporting information

**S1 Text.** Technical methods, sensitivity estimates and source terms. AI-assisted scripts generated the numerical summaries.

**S1 Dataset.** Derived data and display code. AI-assisted scripts processed the provider data and generated the simulated cases.

## References
