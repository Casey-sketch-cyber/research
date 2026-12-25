# S1 Text. Detailed methods

This supplement provides the technical specifications, algorithmic parameters, and boundary definitions summarized in Materials and Methods of *"Evaluating transformable furniture in compact housing: Schedule-aware equivalent floor area and implications for minimum space standards"*.

## 1. Floor-plan cleaning, deduplication, generated shells, and walkability screening (Section 3.2)

We normalized each raw floor plan to metric coordinates, closed minor vectorization gaps up to 0.15 m, and rotated each plan to align with its dominant wall axis. We removed exact duplicate geometries within each source using normalized geometry hashes and kept the building-site identifiers. Here and in Table 1, "unique" means unique in this sense only. A rotated, reflected or rescaled copy, or a near duplicate, can have a different hash and remain. In Swiss Dwellings v3.0.0 (D1) [@standfest2022swiss], this screening yielded 2,327 unique eligible compact dwellings from 46,830 raw records. In ResPlan (D2) [@abouagour2025resplan], it yielded 884 unique eligible compact dwellings from 17,000 raw records, retaining the corpus metric scale calibration.

The provider of ResPlan marks 683 of the 17,000 plans as geometric augmentations, that is, rotated, reflected or rescaled versions of other plans in the collection. We matched these marks to all 17,000 records after the main results were known. Seven marked plans were among the 884 eligible ones. Two of them failed the walkability screen and five were retained, one of 30–40 m² and four of 40–50 m². The other 868 retained plans are unmarked, which does not show that each is a different home. The provider reports that listings are sometimes republished and that near duplicates occur. It also states that all plans come from South Asian housing markets. ResPlan has no identifiers for buildings or developments. The 2,109 observed plans are therefore plan records, and their number should not be read as a count of independent homes. Section 7.17 repeats the main comparisons without the five variants.

For Swiss Dwellings (D1), we selected at most five units per building site. The limit applies to each site over the whole sample, not within each stratum. The strata combine 2 m² net internal area (NIA) bins, which include their lower limit, with the number of habitable rooms (38 strata). Units were drawn one at a time, in a random order fixed by the seed, from the stratum furthest below its proportional share. A unit was passed over if its site already had five. Drawing was to stop at 1,500 units, but the limit was exhausted at 1,348. All 803 units from the 377 sites with five or fewer eligible units were therefore selected, together with five from each of the 109 larger sites, which held 1,524. The strata only influenced the choice within larger sites, and the sample is not proportional to them. For ResPlan (D2), we retained all 884 eligible units. Because neither observed repository contained eligible plans smaller than 16.75 m² NIA, we built 510 controlled generated shells (D3). They cross 17 target areas with five aspect ratios, three entrance positions and two window positions. The areas are 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20, 22, 25, 28, 32, 36, and 40 m² NIA, and the aspect ratios are 1.0, 1.5, 2.0, 2.5, and 3.0. Entrances lie at the short-wall center, the short-wall corner or the long-wall corner. Windows lie on the opposite short wall or on the long wall. Every generated shell contains a fixed $1.20 \times 1.50\text{ m}$ corner toilet pod and a $1.20 \times 0.60\text{ m}$ wall kitchenette near the entrance, with a 2.50 m ceiling height.

Before placing any furniture, we rasterized all 2,742 selected plans onto a 0.10 m grid and applied a predeclared empty-geometry walkability screen. An unfurnished dwelling had to meet two conditions. First, a 0.60 m walkable route, modeled on the grid as described in Section 4, had to lead from the entrance to every fixed-service target. Second, at least half of its furnishable cells had to lie inside the 0.60 m walking region or within a further 0.60 m of it, measured across unobstructed cells without crossing walls or diagonal corners. Exactly 123 observed plans failed this screen—112 in Swiss Dwellings (D1) and 11 in ResPlan (D2)—and were excluded. Some failures may arise from doorways vectorized as narrow or oblique gaps, but the screen cannot separate such artefacts from circulation that is truly too tight (Section 7.2). The final evaluable corpus therefore comprises 2,619 dwellings, of which 2,109 are observed plans (Table 1; Figure S1). D1 supplies 1,236 (NIA 16.75–50.00 m², median 40.47 m²), D2 supplies 873 (25.56–49.96 m², median 45.48 m²), and D3 supplies 510 (8.00–40.00 m², median 16.00 m²). Whenever no furniture item could fit legally inside an evaluable dwelling, we kept its validated empty layout with $\text{FCI} = 0$ (94 layouts across the primary experiment) to avoid survivor bias in ultra-small footprints.

## 2. Furniture library parameters and clearance rules (Section 3.4)

The audited furniture library contains 16 item types (Table S1). Nine are static: single bed, double bed, wardrobe, shelving, desk, two-person dining table, four-person dining table, two-seat sofa, and armchair. Seven are transformable with two states: single wall bed, double wall bed, wall bed over sofa, sofa bed, drop-leaf table, fold-down desk, and extendable dining table. Each item state specifies a rigid rectangular body footprint (width along the wall by depth into the room), directional operating clearance strips (front, back, left, and right), and wall-backing rules. It also specifies a height class, because tall items may not back onto window segments, and storage capacity (1.0 units for a standard wardrobe, 0.5 for shelving). Each item type has a maximum number per dwelling and an effort weight per transition.

Maximum instance counts are capped at 2 for single beds, single wall beds, wardrobes, shelving, armchairs, and desks—allowing two-sleeper households to place two single beds or two single wall beds—and at 1 for all other item types. An earlier configuration allowed only one single bed and one single wall bed. This capped the parent-and-child schedule at $\text{FCI} = 0.714$ under S0 and would have inflated its form effect. We found the error when reviewing intermediate results, not through the validator, which read the same limit. We then corrected the limit and solved all couple and parent-and-child cases again before the analyses reported here. Per-transition effort weights are 0.2 for fold-down desks and drop-leaf tables, 0.3 for extendable tables, 1.0 for single and double wall beds, 1.2 for wall beds over sofas, and 1.5 for sofa beds (Table S1). Catalogue dimensions were audited against 43,002 usable product dimension triples extracted from 147,702 Amazon Berkeley Objects (ABO) listings (D4) [@collins2022abo]. Furniture bodies may never overlap walls, fixed wet services, door-swing keep-out squares (width $\times$ width on the room side, or both sides where swing direction is ambiguous), or other active furniture bodies. Clearance zones may overlap walkable floor space and other items' clearances, but never another active item's body.

## 3. Candidate generation and CP-SAT solver configuration (Section 3.5)

For every dwelling, we generated candidate anchor poses across the four orthogonal orientations ($0^\circ, 90^\circ, 180^\circ, 270^\circ$) on the 0.10 m collision grid, discarding poses whose bodies, clearances, wall-backing strips, or tall-item window rules violated empty-shell boundaries. In the accepted production configuration, dwellings with $\text{NIA} \le 20\text{ m}^2$ used a 0.10 m candidate anchor stride and a 120 s wall-clock solver cap per strategy run. Dwellings with $\text{NIA} > 20\text{ m}^2$ used a 0.20 m candidate anchor stride (while retaining the 0.10 m collision and walkability raster) and a 30 s wall-clock cap.

We formulated each dwelling–household–strategy instance as a constraint-programming model in the CP-SAT (constraint programming–Boolean satisfiability) solver of Google OR-Tools [@perron2023cpsat] using boolean variables for pose selection, per-slot state selection, and slot-demand assignment, subject to pairwise body–body and body–clearance conflict constraints. The solver maximized a lexicographic-style weighted objective that prioritized served weighted activity-hours (weight 1,000), penalized cyclic transformation burden (weight $-1.0$), and added a minor tie-breaking preference for window proximity (weight 0.01).

To guarantee continuous walkable access without encoding full grid-flow variables upfront, each run started from a deterministic greedy feasible layout. For the one-position (S1) and switched (S2) strategies in the production pipeline, the solver could also warm-start from the revalidated preceding-strategy solution on the same dwelling and household, ensuring monotonic warm-start availability without relaxing validation. The search ended early when a validated layout reached the relaxed upper bound on capacity with no state changes, because neither objective could then improve. It otherwise ended at the time limit, the iteration limit or a proof of optimality. Runs used seed 20261105, with four solver threads at $\text{NIA} \le 20\text{ m}^2$ and one thread above. CP-SAT ran in rounds of up to 5.0 s (up to 30 lazy-constraint iterations). After each round, we tested each incumbent with the exact reachability check, added nogood cuts to exclude unreachable pose–state combinations when needed, and retained the highest-scoring incumbent that passed the validator.

## 4. Validator rasterization and 3D visual audit (Section 3.6)

The validator does not use the optimizer's candidate, furniture-footprint or constraint code. It does share three components with the optimizer: the rasterized plan, the household definitions and the FCI formula. The optimizer also calls the validator to check warm starts and incumbent layouts. Both programs were developed within this project from one specification, and no outside party has verified either. From the configuration files, the output item coordinates $(x, y, \theta)$ and the slot states, the validator reconstructs outward-rounded 0.10 m raster masks for every furniture body, operating clearance strip, and wall-backing strip.

The validator computes walkable reachability by explicit disc erosion of diameter 0.60 m on unobstructed walkable cells, four-neighbor breadth-first search from the entrance extension, and matching disc dilation. The path is thus a chain of neighboring grid cells through which a disc drawn in 0.10 m cells can pass. It is not a proof that the route is 0.60 m wide at every point in continuous space. Unreachable items receive zero service credit, and any structural boundary violation or loss of fixed-service access invalidates the layout. As a three-dimensional (3D) visual audit, we exported 10 validated scenes across five showcase dwellings to Blender 4.5.3 LTS (Cycles renderer), generated 30 orthographic stills ($2{,}400 \times 1{,}800\text{ px}$), and compared projected 3D mesh outlines against two-dimensional (2D) validator footprints across 17 placed furniture instances. The maximum Hausdorff outline discrepancy was 2.79 mm, well below the 20 mm tolerance.

## 5. Equivalent-area inversion bounds and adequacy crossing rules (Section 3.8)

For each household and reference population (observed plans $\text{D1} + \text{D2}$, generated shells D3, individual observed datasets, or the pooled sensitivity sample), we grouped dwellings into 2 m² NIA bins $[8, 10), [10, 12), \dots, [48, 50]$. Bins without dwellings were skipped. At the midpoint $x_b$ of every other bin, we computed the median validated static score $\tilde{y}_b = \text{median}[\text{FCI}(\text{S0})]$. We then enforced non-decreasing static capacity with area via a cumulative maximum $y_b = \max_{j \le b} \tilde{y}_j$, and linearly interpolated between midpoints to build the continuous monotone static reference curve $\hat{f}_0(A)$. Its support $[A_{\text{lo}}, A_{\text{hi}}]$ runs from the first to the last of these midpoints. These limits are not the smallest and largest NIA in the sample.

Each matched dwelling–household pair $u$ has two validated scores, $y_0 = \text{FCI}_u(\text{S0})$ and $y_2 = \text{FCI}_u(\text{S2})$. For a score $y$ within the range of the curve, $A^*(y)$ is the smallest supported area at which the curve reaches it, $A^*(y) = \min \{A \in [A_{\text{lo}}, A_{\text{hi}}] : \hat{f}_0(A) \ge y\}$. Scores outside this range are read at the nearest end of the support. The reading $C(y)$ is therefore

$$C(y) = \begin{cases} A_{\text{lo}} & \text{if } y \le \hat{f}_0(A_{\text{lo}}) \\ A^*(y) & \text{if } \hat{f}_0(A_{\text{lo}}) < y \le \hat{f}_0(A_{\text{hi}}) \\ A_{\text{hi}} & \text{if } y > \hat{f}_0(A_{\text{hi}}) \end{cases}$$

Without extrapolation, there are three cases:

1. **Exact zero.** If $y_2 = y_0$, then $\Delta\text{EA}_u = 0\text{ m}^2$. This also holds when both scores lie outside the range of the curve.
2. **Point-identified gain.** This case requires $y_2 > y_0$, $y_0 > \hat{f}_0(A_{\text{lo}})$ and $y_2 \le \hat{f}_0(A_{\text{hi}})$. Then $\Delta\text{EA}_u = C(y_2) - C(y_0)$. A switched score equal to the last value of the curve is included.
3. **Support-bounded gain.** This case covers every other pair with $y_2 > y_0$. Only a lower bound is known, $\Delta\text{EA}_u^{\text{lo}} = \max\{0, C(y_2) - C(y_0)\}$, and there is no finite upper bound. It arises in two ways, which can occur together:
   - *At the lower end,* $y_0 \le \hat{f}_0(A_{\text{lo}})$. A home smaller than $A_{\text{lo}}$ might already reach the static score, but the curve has no data there.
   - *At the upper end,* $y_2 > \hat{f}_0(A_{\text{hi}})$. The curve never reaches the switched score, so the area that would match it is unknown.

If both scores lie above the last value of the curve, or both lie at or below its first value, the lower bound is zero. We then know only that the gain is not negative.

Bootstrap draws for these gains take dwellings with equal probability from the sample analyzed; observed plans are not stratified by source or building site, and Table C resamples within each source. The first interval refits the curve and re-selects the identified pairs in every draw. The second resamples the identified values with the curve held fixed. Both are conditional on identification.

Accordingly, Table 8 reports the median among point-identified positive gains, the median across all pairs, and the mean across all pairs with support-bounded gains entered at their lower bounds. Unchanged pairs count as zero in the last two. Table C gives the same summaries for each observed source. The interval for the ResPlan parent-and-child median (0.50 m²) is withheld because only 770 of 1,000 bootstrap draws gave an identified value, below the required 800. A pooled-reference sensitivity re-inverts observed-plan scores onto the combined $\text{D1} + \text{D2} + \text{D3}$ static curve extending down to 8 m² NIA.

For minimum adequate area ($A_{\min}$), we fit a logistic regression $\Pr(\text{FCI} \ge \tau \mid \text{NIA} = A) = \text{logit}^{-1}(\beta_0 + \beta_1 A)$ at $\tau = 0.95$ (with sensitivity checks at $\tau = 0.90$ and $\tau = 1.00$), defining $A_{\min} = -\beta_0 / \beta_1$ as the 50% adequacy crossing and $\Delta A_{\min} = A_{\min}(\text{S0}) - A_{\min}(\text{S2})$. Estimates use Firth's penalized likelihood [@firth1993bias; @heinze2002separation], which remains finite when adequate and inadequate dwellings are nearly separated by area. A contrast is supported when both fitted slopes are positive, both outcomes occur in each group, and both crossings lie within the population's NIA range; otherwise it is reported as unsupported (Table D). Bootstrap draws resample building sites for Swiss Dwellings, dwellings for ResPlan, and shape families for generated shells and Hong Kong units, and keep strategies paired. Draws without a supported crossing are discarded, and an interval is given only if at least 800 of 1,000 draws remain. Intervals therefore describe variation conditional on support.

## 6. Auxiliary benchmarks, sensitivities, room comparison, surrogates, and Hong Kong kit protocol (Section 3.9)

### 6.1. Solver benchmark
We froze a stratified benchmark of 200 dwelling–household pairs balanced across data source, area tercile, and household schedule. We compared standalone switched (S2) CP-SAT, descending-footprint greedy wall-adjacent placement, and standalone simulated annealing (20,000 proposals $\times$ 3 restarts with a geometric cooling schedule initialized from standalone greedy) against the accepted warm-started production pipeline, re-scoring every layout with the validator.

### 6.2. Floor-area comparator metrics
We computed within-bin FCI interquartile ranges (IQRs) across 2 m² NIA bins and cross-tabulated whether each dwelling meets an area cutoff with whether its layout is adequate. Because the two criteria measure different constructs, we report the share of dwellings for which they differ, and the direction, without treating either as the truth. Two sources supplied the cutoffs. Ulrich proposes minimum internal floor areas of 30 m² for a single person, 45 m² for a couple and 60 m² for a family of three to four people [@ulrich2025minimum]. We applied 30 m² to the one-person schedules and 45 m² to both two-person schedules, and did not use the 60 m² value. In Hong Kong, a subdivided unit needs an internal floor area of at least 8 m² to be recognized as a basic housing unit [@hksar2025basic]. Hong Kong's figure is the floor area within the interior faces of the enclosing walls. It includes partitions, columns, balconies and verandahs and leaves out bay windows [@bhurecognition]. Ulrich does not state how walls are treated. Our NIA leaves out walls, balconies and shafts, so the definitions are not equivalent. We therefore repeated the comparison with cutoffs lowered by 5% and 10% as a sensitivity test (Table F).

### 6.3. Sensitivity cohorts
Three cohorts were used. All comparisons are with production runs on the same dwellings.

- **Benchmark pairs.** The 200 benchmark pairs cover 189 dwellings: 49 pairs for the single commuter, 52 for the single remote worker, 50 for the couple and 49 for the parent and child. On these we removed each of the seven transformable items in turn, scaled operating clearances by 0.8 and 1.2, and widened the path from 0.60 to 0.90 m. The older-adult schedule was run on the 189 dwellings.
- **Fixed subsample.** On 50 dwellings, each with all four schedules, we changed the grid from 0.10 m to 0.05 and 0.20 m. We also set the solver time limit to 30, 60 or 120 s for every dwelling. Production uses 30 or 120 s depending on area (Section 3).
- **Small dwellings.** On 348 dwellings of at most 20 m², we allowed mirrored one-side access (0.60 m on one long side) for double beds, double wall beds, wall beds over sofas and deployed sofa beds. This changed the couple's mean time effect by −0.0122 (95% CI −0.0203 to −0.0040).

A wider path or a coarser grid can make a fixed service unreachable even without furniture. No valid layout exists in such a case, so it scores zero and stays in the averages. This affected 21, 19, 23 and 24 pairs of the four households at 0.90 m, and 3 of the 50 dwellings on the 0.20 m grid for every household.

Figure S4 shows changes in switched capacity, in adequacy, in the median identified equivalent-area gain and in the reduction in minimum adequate area. The last uses the Firth-penalized fits and support rules of Section 5. Of 60 comparisons, 45 have a point estimate and 26 also have an interval.

### 6.4. Single-room comparison and geometry-only surrogates
For the single-room comparison, we built an approximate $4 \times 3\text{ m}$ bedroom envelope modeled after Bu and Che Mat [@bu2026compact] plus three 12 m² generated shell analogues (aspect ratios 1.0, 1.25, and 1.5). We compared daytime body-free floor area (NIA minus placed daytime furniture bodies, retaining wet-service footprints where present) against Bu and Che Mat's clearance-deducted figures and across all single-person pairs in observed plans ($\text{D1} + \text{D2}$) and generated shells (D3).

For the geometry-only surrogate test, we split Swiss Dwellings (D1) by building site. The training set holds 70% (884 units across 323 sites), the validation set 15% (180 units across 69 sites), and the held-out test set 15% (172 units across 70 sites). ResPlan (D2, $n = 873$) and generated shells (D3, $n = 510$) served as external transfer sets. We tested four models: an area-only linear model, LightGBM gradient-boosted trees, a tabular multilayer perceptron (MLP), and a GraphSAGE graph neural network over room-polygon and opening adjacency graphs. They predicted $\text{FCI}(\text{S0})$, $\text{FCI}(\text{S2})$, and D1-training-referenced $\Delta\text{EA}$ against a prespecified criterion of Spearman $\rho \ge 0.80$. As a post-hoc diagnostic, we computed the area under the receiver operating characteristic curve (ROC AUC) for ranking $\text{FCI} \ge 0.95$.

### 6.5. Parametric furniture kits and Hong Kong scenario
To evaluate furniture sizing in ultra-compact dwellings, we defined a dimension-sensitive quality index ($\text{FCI}_q$) that discounts served activities by piecewise-linear dimensional quality factors $q \in [0.60, 1.00]$ that depend on furniture size. The variables are:
- single wall-bed width: 0.80, 0.90, and 1.00 m ($q = 0.60, 0.85, 1.00$);
- double wall-bed width: 1.20, 1.40, and 1.50 m ($q = 0.60, 0.90, 1.00$);
- fold-down desk width: 0.80, 1.00, and 1.20 m ($q = 0.70, 0.90, 1.00$) and deployed depth: 0.45 and 0.55 m ($q = 0.80, 1.00$);
- drop-leaf table width: 0.70, 0.80, and 1.00 m ($q = 0.80, 0.90, 1.00$) and deployed depth: 0.60 and 0.75 m ($q = 0.85, 1.00$);
- wardrobe frontage: 0.60, 1.00, and 1.40 m (providing 0.6, 1.0, and 1.4 storage units).

Each item takes the lowest factor among its dimensions, and each served activity takes the lowest factor among the items that serve it. Wardrobe frontage affects storage capacity and carries no penalty, and all other items carry no discount. Each household's furniture set therefore has six sizes: one wall-bed width, four desk and table dimensions, and wardrobe frontage. The sensitivity analysis in Section 7.10 weights six penalties: both wall-bed widths and the four desk and table dimensions. Stowed depths and operating clearances stayed fixed as in the main catalogue. Identical quality curves applied to standard catalogue items and candidate kits, with adequacy defined at $\text{FCI}_q \ge 0.95$. We screened candidate kits for the single commuter and couple by successive halving and ranked them by mean $\text{FCI}_q$ (with TB breaking ties) on 30 frozen D3 training shells spanning 8–15 m². We compared them against a per-shell bespoke upper bound, which selects the highest-scoring tested kit separately for each shell. We then transferred them to 15 held-out D3 shells (aspect ratio 2.5, long-wall-corner entrance) and 15 small observed plans ($\text{NIA} \le 20\text{ m}^2$). Kits and catalogue were both verified with an additional 120 s warm-started S2 search.

Finally, we evaluated 390 generated Hong Kong model units: 30 matched templates of aspect ratio, entrance and window at each of 13 sizes, every integer NIA from 8 to 20 m². These units overlap with D3. At 11 sizes (8–16, 18 and 20 m²), the 330 units have the same identifiers and the same geometry as D3 shells. The other 60 units apply the same 30 templates at 17 and 19 m². D3 (510) and the scenario (390) therefore contain 570 distinct generated units. The scenario is not an independent validation sample, and its units are not part of the 2,619 evaluable dwellings. The 30 training shells and the 15 held-out shells are also among the 390 units, so the scenario is not a separate test of the kits either. We solved them for the single commuter, couple, and parent and child under the standard strategies, and for the first two also with the selected kits, using the shared $\text{FCI}_q \ge 0.95$ rule. Territory-wide census counts (108,202 subdivided units, 107,371 households, and 215,709 residents across 33,658 quarters; D5) came from the Hong Kong 2021 Population Census (Table 1). Because public tabulations omit the joint household-size-by-floor-area distribution, we report scenario results directly on the 390 model units without territory-wide stock weighting.

Because these 45 generated units (30 used for selection and 15 for transfer) are reused, we added an exploratory check. It was specified after the full results were known. We removed the 45 units and compared each kit with the standard catalogue given the same extra search on the other 345. Layouts and kits stayed fixed, no curve was refitted, and every integer area received equal weight. For couples, the larger kit still made more units adequate: the difference was +5.64 percentage points on all units and +4.96 on the reduced set. Its mean $\text{FCI}_q$ was still lower than that of the catalogue, by 0.0228 and 0.0252. For the single commuter, the compact kit was worse on both measures in both sets. The direction in each of the size bands 8–12, 13–16 and 17–20 m² did not change. The remaining units still share the 30 templates, so this is not an external validation of the kits.

## 7. Additional analyses

### 7.1. Capacity by floor-area band and by source (Sections 4.1 and 4.2)

Table 6 in the main text covers observed plans and the generated shells below 20 m². Table A adds the larger shells, and Table B gives the paired effects for each observed source and for the pooled sample.

**Table A.** Functional capacity of generated shells of 20–40 m² by floor-area band. Columns as in Table 6. The last band holds only the 40 m² shells.

| Sample and NIA band | Household | Pairs | Mean static FCI | Total effect S2 − S0 [95% CI] | Adequate S0 | Adequate S2 | Mean TB (S2) |
| :--- | :--- | ---: | ---: | :--- | ---: | ---: | ---: |
| Generated, 20–30 m² | Single commuter | 120 | 1.000 | 0.000 [0.000, 0.000] | 100.0% | 100.0% | 0.00 |
| Generated, 20–30 m² | Single remote worker | 120 | 1.000 | 0.000 [0.000, 0.000] | 100.0% | 100.0% | 0.00 |
| Generated, 20–30 m² | Couple | 120 | 0.966 | 0.030 [0.020, 0.042] | 81.7% | 100.0% | 0.60 |
| Generated, 20–30 m² | Parent and child | 120 | 0.954 | 0.043 [0.032, 0.055] | 66.7% | 99.2% | 0.06 |
| Generated, 30–40 m² | Single commuter | 60 | 0.983 | 0.011 [0.000, 0.024] | 91.7% | 95.0% | 0.00 |
| Generated, 30–40 m² | Single remote worker | 60 | 0.980 | 0.014 [0.005, 0.025] | 81.7% | 95.0% | 0.00 |
| Generated, 30–40 m² | Couple | 60 | 1.000 | 0.000 [0.000, 0.000] | 100.0% | 100.0% | 0.00 |
| Generated, 30–40 m² | Parent and child | 60 | 0.995 | 0.004 [0.001, 0.008] | 93.3% | 100.0% | 0.00 |
| Generated, 40–50 m² | Single commuter | 30 | 0.954 | 0.030 [0.007, 0.063] | 73.3% | 86.7% | 0.00 |
| Generated, 40–50 m² | Single remote worker | 30 | 0.979 | 0.012 [0.000, 0.027] | 83.3% | 93.3% | 0.00 |
| Generated, 40–50 m² | Couple | 30 | 0.999 | 0.000 [0.000, 0.000] | 100.0% | 100.0% | 0.00 |
| Generated, 40–50 m² | Parent and child | 30 | 0.967 | 0.032 [0.011, 0.059] | 86.7% | 100.0% | 0.00 |

**Table B.** Paired capacity effects for each observed source and for the pooled sample. Brackets are 95% bootstrap confidence intervals (1,000 draws). Each draw resamples dwellings with replacement within each source and keeps the size of each source; for the pooled sample, the sources are then combined. The intervals cover sampling variation only and, unlike those in Table 7, include no variation between search seeds. All entries are exploratory.

| Sample | Household | Pairs | Full capacity, S0 | Improved, S2 > S0 | Total effect S2 − S0 | Form effect S1 − S0 | Time effect S2 − S1 |
| :--- | :--- | ---: | ---: | ---: | :--- | :--- | :--- |
| Swiss Dwellings (D1) | Single commuter | 1,236 | 88.5% | 10.1% | 0.0119 [0.0098, 0.0140] | 0.0119 [0.0098, 0.0140] | 0.00004 [0.00000, 0.00013] |
| Swiss Dwellings (D1) | Single remote worker | 1,236 | 85.9% | 12.7% | 0.0165 [0.0138, 0.0194] | 0.0164 [0.0137, 0.0190] | 0.00006 [0.00000, 0.00019] |
| Swiss Dwellings (D1) | Couple | 1,236 | 59.1% | 36.0% | 0.0358 [0.0318, 0.0398] | 0.0182 [0.0155, 0.0208] | 0.0176 [0.0150, 0.0203] |
| Swiss Dwellings (D1) | Parent and child | 1,236 | 43.2% | 51.9% | 0.0439 [0.0407, 0.0476] | 0.0413 [0.0379, 0.0447] | 0.0027 [0.0019, 0.0035] |
| ResPlan (D2) | Single commuter | 873 | 94.0% | 3.9% | 0.0040 [0.0027, 0.0055] | 0.0037 [0.0024, 0.0053] | 0.00030 [0.00000, 0.00073] |
| ResPlan (D2) | Single remote worker | 873 | 93.6% | 3.1% | 0.0028 [0.0018, 0.0040] | 0.0027 [0.0017, 0.0038] | 0.00009 [0.00000, 0.00026] |
| ResPlan (D2) | Couple | 873 | 92.1% | 5.8% | 0.0077 [0.0051, 0.0105] | 0.0055 [0.0033, 0.0081] | 0.0021 [0.0009, 0.0034] |
| ResPlan (D2) | Parent and child | 873 | 86.3% | 13.3% | 0.0073 [0.0058, 0.0091] | 0.0070 [0.0055, 0.0088] | 0.0004 [0.0001, 0.0009] |
| Pooled (D1 + D2 + D3) | Single commuter | 2,619 | 83.8% | 11.8% | 0.0129 [0.0115, 0.0143] | 0.0123 [0.0108, 0.0138] | 0.00058 [0.00028, 0.00092] |
| Pooled (D1 + D2 + D3) | Single remote worker | 2,619 | 82.2% | 14.4% | 0.0204 [0.0184, 0.0224] | 0.0202 [0.0182, 0.0222] | 0.00023 [0.00010, 0.00043] |
| Pooled (D1 + D2 + D3) | Couple | 2,619 | 64.7% | 30.5% | 0.0405 [0.0377, 0.0436] | 0.0243 [0.0220, 0.0265] | 0.0162 [0.0144, 0.0182] |
| Pooled (D1 + D2 + D3) | Parent and child | 2,619 | 54.3% | 41.7% | 0.0358 [0.0337, 0.0377] | 0.0334 [0.0314, 0.0352] | 0.0024 [0.0019, 0.0030] |

**Table C.** Equivalent-area gains for each observed source, each inverted on its own static reference curve. Columns as in Table 8. CI not supported: fewer than 80% of bootstrap draws gave an identified value.

| Sample | Household | Pairs with identified positive gain | Conditional median ΔEA, m² [95% CI] | 95% CI, identified set held fixed | Median ΔEA, all pairs (lower bound, m²) | Mean lower bound, all pairs (m²) |
| :--- | :--- | ---: | :--- | :--- | ---: | ---: |
| Swiss Dwellings (D1) | Single commuter | 0 (0.0%) | — | — | 0.00 | 0.18 |
| Swiss Dwellings (D1) | Single remote worker | 133 (10.8%) | 1.33 [0.75, 3.06] | [1.33, 1.33] | 0.00 | 0.16 |
| Swiss Dwellings (D1) | Couple | 398 (32.2%) | 8.00 [4.36, 12.00] | [8.00, 8.00] | 0.00 | 2.94 |
| Swiss Dwellings (D1) | Parent and child | 606 (49.0%) | 7.00 [5.75, 10.00] | [6.00, 8.00] | 0.91 | 4.14 |
| ResPlan (D2) | Single commuter | 0 (0.0%) | — | — | 0.00 | 0.00 |
| ResPlan (D2) | Single remote worker | 0 (0.0%) | — | — | 0.00 | 0.00 |
| ResPlan (D2) | Couple | 35 (4.0%) | 0.68 [0.25, 6.23] | [0.68, 1.95] | 0.00 | 0.15 |
| ResPlan (D2) | Parent and child | 82 (9.4%) | 0.50 (CI not supported) | [0.50, 0.50] | 0.00 | 0.12 |

### 7.2. Sampling, screening and exclusions (Section 4.1)

At most five plans per building site were selected from Swiss Dwellings, counted over all strata (Section 1). All 979 unselected plans come from the 109 sites with more than five eligible plans. The tables below compare selected with unselected and retained with excluded plans, and bound the effect of the walkability screen by counting every excluded plan as inadequate.

| Source | Plans | n | Median NIA (m²) | Mean habitable rooms | One-room share |
| :--- | :--- | ---: | ---: | ---: | ---: |
| D1 | excluded | 112 | 36.85 | 1.33 | 67.9% |
| D1 | retained | 1,236 | 40.47 | 1.36 | 65.4% |
| D1 | selected | 1,348 | 40.10 | 1.35 | 65.6% |
| D1 | unselected | 979 | 36.35 | 1.24 | 76.8% |
| D2 | excluded | 11 | 32.02 | 2.18 | 0.0% |
| D2 | retained | 873 | 45.48 | 2.19 | 0.0% |
| D2 | selected | 884 | 45.46 | 2.19 | 0.0% |

| Household | Strategy | Adequate, retained plans (n = 2,109) | Adequate if all excluded plans fail (n = 2,232) |
| :--- | :--- | ---: | ---: |
| Single commuter | S0 | 92.8% | 87.7% |
| Single commuter | S1 | 97.7% | 92.3% |
| Single commuter | S2 | 97.8% | 92.4% |
| Single remote worker | S0 | 89.9% | 84.9% |
| Single remote worker | S1 | 97.2% | 91.8% |
| Single remote worker | S2 | 97.3% | 91.9% |
| Couple | S0 | 83.2% | 78.6% |
| Couple | S1 | 89.4% | 84.5% |
| Couple | S2 | 94.4% | 89.2% |
| Parent and child | S0 | 75.3% | 71.2% |
| Parent and child | S1 | 91.1% | 86.1% |
| Parent and child | S2 | 91.7% | 86.6% |

As a second check, we changed the entrance of every excluded plan whose opening was narrower than 0.90 m, which applied to 63 plans. We stretched the opening to 0.90 m about its center, along its longer side, and removed the wider opening from the walls. Rooms, fixed services, other doors and windows stayed as drawn. All 123 plans were then screened again. Five passed and 118 still failed. Section 7.16 covers the five.

### 7.3. Observed plans and generated shells of the same size (Section 4.1)

We compared static and switched capacity in the nine 2 m² bins from 16 m² upward that contain both kinds of dwelling. Under S0, the shell median was at least as high as the observed median in every bin. It was higher in one bin for each single-person schedule, in seven for couples (by up to 0.221) and in eight for parent-and-child households (by up to 0.167). Under S2, shells were higher in four bins and lower in one (by 0.006) for couples, and higher in six bins for parent-and-child households (by up to 0.220). Observed bins below 20 m² hold 6 and 12 plans.

### 7.4. Minimum adequate area for every contrast (Section 4.3)

**Table D.** Minimum adequate area ($A_{\min}$, m²) by household, strategy and adequacy threshold τ, with differences between strategies. Firth-penalized logistic regression; brackets are 95% cluster-bootstrap confidence intervals (1,000 draws, at least 800 with a supported crossing). Unsupported: at least one crossing lies outside the area range of the sample or the fitted curve does not rise with area. All entries are exploratory.

| Sample | Household | τ | $A_{\min}$ S0 | $A_{\min}$ S1 | $A_{\min}$ S2 | S0 − S2 | S0 − S1 | S1 − S2 |
| :--- | :--- | ---: | :--- | :--- | :--- | :--- | :--- | :--- |
| Observed plans | Single commuter | 0.90 | unsupported | unsupported | unsupported | unsupported | unsupported | unsupported |
| Observed plans | Single commuter | 0.95 | unsupported | unsupported | unsupported | unsupported | unsupported | unsupported |
| Observed plans | Single commuter | 1.00 | unsupported | unsupported | unsupported | unsupported | unsupported | unsupported |
| Observed plans | Single remote worker | 0.90 | unsupported | unsupported | unsupported | unsupported | unsupported | unsupported |
| Observed plans | Single remote worker | 0.95 | unsupported | unsupported | unsupported | unsupported | unsupported | unsupported |
| Observed plans | Single remote worker | 1.00 | unsupported | unsupported | unsupported | unsupported | unsupported | unsupported |
| Observed plans | Couple | 0.90 | 25.38 [23.09, 27.18] | 19.79 [17.33, 22.61] | unsupported | unsupported | 5.59 [3.86, 7.55] | unsupported |
| Observed plans | Couple | 0.95 | 28.82 [27.06, 30.10] | 23.45 [20.59, 25.71] | unsupported | unsupported | 5.37 [3.80, 7.34] | unsupported |
| Observed plans | Couple | 1.00 | 34.64 [33.71, 35.48] | 33.40 [32.50, 34.30] | 27.89 [26.00, 29.50] | 6.76 [5.43, 8.43] | 1.24 [0.86, 1.64] | 5.51 [4.21, 7.17] |
| Observed plans | Parent and child | 0.90 | 30.37 [29.06, 31.63] | 21.09 [18.14, 23.59] | 19.99 [17.33, 22.74] | 10.37 [7.90, 12.83] | 9.28 [6.95, 11.93] | 1.09 [0.43, 2.01] |
| Observed plans | Parent and child | 0.95 | 33.95 [33.01, 34.78] | 23.95 [21.41, 25.75] | 23.17 [20.44, 25.10] | 10.78 [8.91, 13.33] | 10.00 [8.26, 12.29] | 0.79 [0.33, 1.45] |
| Observed plans | Parent and child | 1.00 | 38.97 [38.30, 39.60] | 30.63 [29.42, 31.77] | 29.84 [28.50, 31.05] | 9.13 [8.03, 10.40] | 8.34 [7.35, 9.54] | 0.79 [0.40, 1.26] |
| Generated shells | Single commuter | 0.90 | 14.15 [13.61, 14.62] | 12.17 [11.58, 12.67] | 12.04 [11.43, 12.57] | 2.12 [1.52, 2.72] | 1.99 [1.41, 2.59] | 0.13 [0.00, 0.28] |
| Generated shells | Single commuter | 0.95 | 14.25 [13.63, 14.78] | 12.56 [12.04, 13.01] | 12.56 [12.04, 13.01] | 1.69 [1.17, 2.19] | 1.69 [1.17, 2.19] | 0.00 [0.00, 0.00] |
| Generated shells | Single commuter | 1.00 | 16.35 [15.43, 17.28] | 12.69 [12.20, 13.14] | 12.69 [12.20, 13.14] | 3.65 [2.82, 4.56] | 3.65 [2.82, 4.56] | 0.00 [0.00, 0.00] |
| Generated shells | Single remote worker | 0.90 | 14.16 [13.57, 14.95] | 11.91 [11.40, 12.40] | 11.88 [11.36, 12.37] | 2.28 [1.66, 3.09] | 2.25 [1.64, 3.04] | 0.04 [0.00, 0.12] |
| Generated shells | Single remote worker | 0.95 | 15.69 [14.95, 16.56] | 12.04 [11.43, 12.58] | 12.04 [11.43, 12.58] | 3.64 [2.96, 4.43] | 3.64 [2.96, 4.43] | 0.00 [0.00, 0.00] |
| Generated shells | Single remote worker | 1.00 | 16.72 [15.92, 17.63] | 12.74 [12.29, 13.22] | 12.58 [12.16, 13.00] | 4.14 [3.48, 4.88] | 3.98 [3.32, 4.72] | 0.16 [0.04, 0.32] |
| Generated shells | Couple | 0.90 | 18.99 [18.32, 19.67] | 16.01 [15.60, 16.43] | 13.13 [12.44, 13.82] | 5.86 [5.01, 6.75] | 2.98 [2.47, 3.54] | 2.89 [2.29, 3.53] |
| Generated shells | Couple | 0.95 | 19.94 [19.39, 20.45] | 16.49 [16.10, 16.89] | 14.40 [13.97, 14.83] | 5.53 [4.97, 6.19] | 3.45 [2.98, 3.98] | 2.08 [1.68, 2.49] |
| Generated shells | Couple | 1.00 | 22.98 [22.12, 23.94] | 21.95 [21.03, 22.96] | 19.44 [18.45, 20.38] | 3.54 [2.70, 4.35] | 1.03 [0.50, 1.61] | 2.52 [1.79, 3.35] |
| Generated shells | Parent and child | 0.90 | 20.05 [18.68, 21.59] | 15.76 [15.29, 16.31] | 15.71 [15.24, 16.26] | 4.34 [3.15, 5.66] | 4.29 [3.10, 5.59] | 0.05 [0.00, 0.15] |
| Generated shells | Parent and child | 0.95 | 22.78 [21.41, 24.34] | 16.41 [15.84, 17.03] | 16.33 [15.81, 16.90] | 6.45 [5.27, 7.70] | 6.37 [5.21, 7.60] | 0.08 [0.00, 0.24] |
| Generated shells | Parent and child | 1.00 | 26.80 [25.88, 27.68] | 18.88 [18.16, 19.59] | 18.67 [17.99, 19.36] | 8.13 [7.19, 9.12] | 7.93 [7.04, 8.85] | 0.20 [0.00, 0.46] |
| Pooled sample | Single commuter | 0.90 | 11.80 [10.22, 13.28] | 9.64 [8.23, 11.15] | 9.58 [8.16, 11.12] | 2.21 [0.48, 3.86] | 2.15 [0.43, 3.77] | 0.06 [−0.35, 0.51] |
| Pooled sample | Single commuter | 0.95 | 11.47 [9.74, 13.06] | 10.31 [8.75, 11.51] | 10.46 [8.97, 11.66] | 1.01 [−0.45, 2.53] | 1.16 [−0.32, 2.69] | −0.14 [−0.35, 0.00] |
| Pooled sample | Single commuter | 1.00 | 15.85 [14.62, 16.92] | 10.47 [9.01, 11.69] | 10.61 [9.15, 11.76] | 5.25 [3.82, 6.69] | 5.38 [3.93, 6.82] | −0.13 [−0.33, 0.00] |
| Pooled sample | Single remote worker | 0.90 | 14.34 [13.23, 15.37] | 11.01 [9.55, 12.11] | 10.94 [9.54, 12.04] | 3.40 [2.05, 4.95] | 3.33 [2.04, 4.85] | 0.07 [0.00, 0.23] |
| Pooled sample | Single remote worker | 0.95 | 14.58 [13.04, 15.85] | 8.08 (no interval; 530 draws) | 8.27 (no interval; 598 draws) | 6.32 (no interval; 598 draws) | 6.50 (no interval; 530 draws) | −0.18 (no interval; 530 draws) |
| Pooled sample | Single remote worker | 1.00 | 16.70 [15.44, 17.81] | 9.88 [8.32, 11.26] | 9.60 [8.25, 10.97] | 7.10 [5.54, 8.66] | 6.83 [5.18, 8.52] | 0.27 [−0.14, 0.71] |
| Pooled sample | Couple | 0.90 | 24.60 [23.67, 25.46] | 20.07 [19.23, 20.94] | 13.10 [11.13, 14.66] | 11.49 [9.84, 13.41] | 4.53 [3.93, 5.16] | 6.97 [5.47, 8.79] |
| Pooled sample | Couple | 0.95 | 27.02 [26.16, 27.81] | 21.91 [21.13, 22.72] | 16.25 [15.28, 17.27] | 10.77 [9.62, 12.01] | 5.11 [4.44, 5.80] | 5.65 [4.71, 6.69] |
| Pooled sample | Couple | 1.00 | 32.43 [31.60, 33.23] | 30.80 [29.97, 31.67] | 25.85 [24.83, 26.86] | 6.58 [5.75, 7.48] | 1.63 [1.25, 2.02] | 4.94 [4.14, 5.80] |
| Pooled sample | Parent and child | 0.90 | 27.22 [26.21, 28.32] | 19.76 [18.90, 20.62] | 19.42 [18.58, 20.27] | 7.80 [6.80, 8.72] | 7.46 [6.51, 8.43] | 0.33 [0.15, 0.56] |
| Pooled sample | Parent and child | 0.95 | 31.13 [30.17, 32.05] | 21.32 [20.34, 22.19] | 20.97 [20.04, 21.79] | 10.16 [9.32, 11.12] | 9.81 [8.98, 10.80] | 0.35 [0.17, 0.57] |
| Pooled sample | Parent and child | 1.00 | 36.87 [36.10, 37.60] | 26.69 [25.86, 27.54] | 25.97 [25.09, 26.85] | 10.90 [10.06, 11.75] | 10.18 [9.37, 10.98] | 0.72 [0.43, 1.03] |

In the pooled sample, the reduction for the single remote worker at τ = 0.95 is 6.32 m². Its interval is withheld because only 598 of 1,000 draws had both crossings within 8–50 m², below the required 800; the switched crossing lies at 8.3 m², close to the lower limit.

### 7.5. Area cutoffs and the layout check (Section 4.5)

**Table E.** Comparisons of area cutoffs with the layout check that are not shown in the main text, with those that are uninformative by construction marked. No observed plan is below 8 m², so with Hong Kong's cutoff the difference equals the share of inadequate layouts. No generated shell reaches 45 m², so with that cutoff the difference equals the share of adequate layouts. No generated shell is below 8 m² either, so the 8 m² rows for shells also equal the share of inadequate layouts. Only the 30 m² comparisons for generated shells contain homes on both sides of the cutoff.

| Sample | Cutoff (m²) | Household | Strategy | Differ, τ = 0.90 | Differ, τ = 0.95 | Differ, τ = 1.00 | Uninformative by construction |
| :--- | ---: | :--- | :--- | ---: | ---: | ---: | :--- |
| Observed plans | 8 | Single commuter | S0 | 6.8% | 7.2% | 9.2% | Yes |
| Observed plans | 8 | Single commuter | S2 | 1.8% | 2.2% | 2.4% | Yes |
| Observed plans | 8 | Single remote worker | S0 | 7.2% | 10.1% | 10.9% | Yes |
| Observed plans | 8 | Single remote worker | S2 | 0.9% | 2.7% | 2.8% | Yes |
| Observed plans | 8 | Couple | S0 | 12.8% | 16.8% | 27.3% | Yes |
| Observed plans | 8 | Couple | S2 | 3.9% | 5.6% | 16.4% | Yes |
| Observed plans | 8 | Parent and child | S0 | 18.3% | 24.7% | 39.0% | Yes |
| Observed plans | 8 | Parent and child | S2 | 6.3% | 8.3% | 16.5% | Yes |
| Generated shells | 30 | Single commuter | S0 | 49.8% | 50.2% | 42.4% | No |
| Generated shells | 30 | Single commuter | S2 | 57.1% | 55.1% | 54.5% | No |
| Generated shells | 30 | Single remote worker | S0 | 46.7% | 46.3% | 42.5% | No |
| Generated shells | 30 | Single remote worker | S2 | 57.3% | 57.1% | 54.5% | No |
| Generated shells | 45 | Couple | S0 | 41.6% | 38.6% | 31.6% | Yes |
| Generated shells | 45 | Couple | S2 | 67.1% | 59.6% | 41.6% | Yes |
| Generated shells | 45 | Parent and child | S0 | 40.6% | 33.9% | 26.7% | Yes |
| Generated shells | 45 | Parent and child | S2 | 52.5% | 50.4% | 44.1% | Yes |
| Generated shells | 8 | Single commuter | S0 | 36.9% | 37.3% | 45.1% | Yes |
| Generated shells | 8 | Single commuter | S2 | 27.3% | 30.0% | 30.6% | Yes |
| Generated shells | 8 | Single remote worker | S0 | 37.6% | 42.4% | 46.1% | Yes |
| Generated shells | 8 | Single remote worker | S2 | 25.9% | 27.3% | 29.8% | Yes |
| Generated shells | 8 | Couple | S0 | 58.4% | 61.4% | 68.4% | Yes |
| Generated shells | 8 | Couple | S2 | 32.9% | 40.4% | 58.4% | Yes |
| Generated shells | 8 | Parent and child | S0 | 59.4% | 66.1% | 73.3% | Yes |
| Generated shells | 8 | Parent and child | S2 | 47.5% | 49.6% | 55.9% | Yes |

**Table F.** Sensitivity of the comparison to the area basis on observed plans. The cutoff is lowered by 5% and 10% to represent standards whose floor area includes internal walls. FCI threshold τ = 0.95.

| Household | Strategy | Cutoff used (m²) | Differ, τ = 0.95 | Below cutoff, adequate | At or above cutoff, not adequate |
| :--- | :--- | ---: | ---: | ---: | ---: |
| Single commuter | S0 | 30 | 14.5% | 8.1% | 6.4% |
| Single commuter | S2 | 30 | 10.4% | 8.5% | 1.8% |
| Single commuter | S0 | 28.5 | 13.1% | 6.5% | 6.5% |
| Single commuter | S2 | 28.5 | 8.8% | 6.9% | 1.9% |
| Single commuter | S0 | 27 | 11.1% | 4.4% | 6.7% |
| Single commuter | S2 | 27 | 6.8% | 4.7% | 2.0% |
| Single remote worker | S0 | 30 | 16.4% | 7.5% | 8.8% |
| Single remote worker | S2 | 30 | 11.1% | 8.6% | 2.5% |
| Single remote worker | S0 | 28.5 | 15.2% | 6.1% | 9.1% |
| Single remote worker | S2 | 28.5 | 9.5% | 7.0% | 2.5% |
| Single remote worker | S0 | 27 | 13.4% | 4.1% | 9.3% |
| Single remote worker | S2 | 27 | 7.3% | 4.7% | 2.6% |
| Couple | S0 | 45 | 47.0% | 44.6% | 2.5% |
| Couple | S2 | 45 | 55.7% | 54.5% | 1.2% |
| Couple | S0 | 42.75 | 35.1% | 32.0% | 3.2% |
| Couple | S2 | 42.75 | 42.8% | 41.4% | 1.4% |
| Couple | S0 | 40.5 | 28.0% | 23.9% | 4.1% |
| Couple | S2 | 40.5 | 34.5% | 32.7% | 1.8% |
| Parent and child | S0 | 45 | 40.5% | 37.4% | 3.1% |
| Parent and child | S2 | 45 | 52.7% | 51.7% | 1.0% |
| Parent and child | S0 | 42.75 | 29.9% | 25.4% | 4.5% |
| Parent and child | S2 | 42.75 | 39.9% | 38.6% | 1.3% |
| Parent and child | S0 | 40.5 | 23.1% | 17.5% | 5.6% |
| Parent and child | S2 | 40.5 | 31.4% | 29.8% | 1.6% |

### 7.6. Reference curves (Section 4.3)

We refitted the static reference curve with four bin widths and four monotone methods. Three are non-parametric (cumulative maximum, isotonic regression and smoothed isotonic regression) and one is a logistic curve. Isotonic regression pools adjacent bins that violate monotonicity, weighted by the number of dwellings. The smoothed version first averages each bin median with its neighbors. The logistic curve is a non-decreasing parametric fit, estimated by bounded least squares because the unbounded fit did not converge. Support limits and inversion rules follow Section 5.

The two isotonic versions need one numerical rule. Isotonic regression produces flat segments on which neighboring values should be equal. After the weighted averages are calculated, these values can differ in their last decimal places. An exact comparison can then read the wrong end of a flat segment. We therefore treat FCI values within $10^{-12}$ of each other as equal, and read the first area at which the level is reached. The same tolerance applies at both ends of the support. An earlier calculation without this rule gave different results in 3 of the 48 rows of Table G. The cumulative maximum used for the main estimates, its intervals and the logistic curve were not affected.

**Table G.** Equivalent-area gain on observed plans under alternative reference curves. The conditional median covers identified positive gains only. The median across all pairs is 0 m² in every row. No single-commuter gain is identified under any choice. Both isotonic versions treat FCI values within $10^{-12}$ as equal and read the first area that reaches the level.

| Household | Curve | Bin width (m²) | Identified pairs | Conditional median (m²) | Mean lower bound, all pairs (m²) |
| :--- | :--- | ---: | ---: | ---: | ---: |
| Single remote worker | Cumulative maximum | 1 | 160 | 0.60 | 0.05 |
| Single remote worker | Cumulative maximum | 2 | 160 | 1.33 | 0.10 |
| Single remote worker | Cumulative maximum | 3 | 160 | 1.80 | 0.14 |
| Single remote worker | Cumulative maximum | 4 | 0 | — | 0.00 |
| Single remote worker | Isotonic | 1 | 160 | 2.57 | 0.21 |
| Single remote worker | Isotonic | 2 | 160 | 1.33 | 0.10 |
| Single remote worker | Isotonic | 3 | 160 | 1.80 | 0.14 |
| Single remote worker | Isotonic | 4 | 0 | — | 0.00 |
| Single remote worker | Isotonic, smoothed over three bins | 1 | 152 | 3.71 | 0.29 |
| Single remote worker | Isotonic, smoothed over three bins | 2 | 47 | 2.67 | 0.29 |
| Single remote worker | Isotonic, smoothed over three bins | 3 | 152 | 5.40 | 0.40 |
| Single remote worker | Isotonic, smoothed over three bins | 4 | 0 | — | 0.00 |
| Single remote worker | Non-decreasing logistic | 1 | 160 | 5.60 | 0.45 |
| Single remote worker | Non-decreasing logistic | 2 | 160 | 5.33 | 0.43 |
| Single remote worker | Non-decreasing logistic | 3 | 160 | 7.80 | 0.63 |
| Single remote worker | Non-decreasing logistic | 4 | 0 | — | 2.50 |
| Couple | Cumulative maximum | 1 | 448 | 5.73 | 1.57 |
| Couple | Cumulative maximum | 2 | 448 | 6.21 | 1.67 |
| Couple | Cumulative maximum | 3 | 448 | 6.43 | 1.84 |
| Couple | Cumulative maximum | 4 | 394 | 8.00 | 1.86 |
| Couple | Isotonic | 1 | 448 | 5.11 | 1.45 |
| Couple | Isotonic | 2 | 448 | 6.29 | 1.60 |
| Couple | Isotonic | 3 | 448 | 6.39 | 1.78 |
| Couple | Isotonic | 4 | 394 | 8.00 | 1.86 |
| Couple | Isotonic, smoothed over three bins | 1 | 447 | 5.33 | 1.57 |
| Couple | Isotonic, smoothed over three bins | 2 | 447 | 6.95 | 1.82 |
| Couple | Isotonic, smoothed over three bins | 3 | 440 | 7.95 | 2.13 |
| Couple | Isotonic, smoothed over three bins | 4 | 390 | 11.26 | 2.33 |
| Couple | Non-decreasing logistic | 1 | 248 | 10.26 | 3.34 |
| Couple | Non-decreasing logistic | 2 | 243 | 9.42 | 3.27 |
| Couple | Non-decreasing logistic | 3 | 249 | 10.25 | 3.27 |
| Couple | Non-decreasing logistic | 4 | 230 | 9.10 | 3.25 |
| Parent and child | Cumulative maximum | 1 | 728 | 6.00 | 2.77 |
| Parent and child | Cumulative maximum | 2 | 721 | 5.00 | 2.45 |
| Parent and child | Cumulative maximum | 3 | 728 | 6.00 | 2.38 |
| Parent and child | Cumulative maximum | 4 | 673 | 8.00 | 2.87 |
| Parent and child | Isotonic | 1 | 728 | 6.00 | 2.39 |
| Parent and child | Isotonic | 2 | 721 | 5.00 | 2.41 |
| Parent and child | Isotonic | 3 | 728 | 6.00 | 2.38 |
| Parent and child | Isotonic | 4 | 673 | 8.00 | 2.87 |
| Parent and child | Isotonic, smoothed over three bins | 1 | 721 | 6.00 | 2.58 |
| Parent and child | Isotonic, smoothed over three bins | 2 | 711 | 6.57 | 2.71 |
| Parent and child | Isotonic, smoothed over three bins | 3 | 714 | 7.50 | 2.95 |
| Parent and child | Isotonic, smoothed over three bins | 4 | 652 | 9.10 | 3.77 |
| Parent and child | Non-decreasing logistic | 1 | 253 | 7.79 | 4.64 |
| Parent and child | Non-decreasing logistic | 2 | 248 | 7.79 | 4.58 |
| Parent and child | Non-decreasing logistic | 3 | 260 | 7.93 | 4.39 |
| Parent and child | Non-decreasing logistic | 4 | 232 | 8.44 | 4.56 |

### 7.7. Search quality in the production runs (Section 4.1)

Three separate kinds of evidence bear on whether a layout has the highest capacity possible in the model. It may serve the full schedule (FCI = 1), it may reach the relaxed upper bound on capacity with no state changes, or the solver may certify the combined objective as optimal. The second describes the retained layout and does not imply that the search stopped early in every such run. A layout with none of the three may still be optimal. The gap is $|\text{bound} - \text{objective}| / \max(1, |\text{objective}|)$ from the last search that returned a layout with a bound. It refers to the solver's combined objective and not to a shortfall in FCI, and it is missing where no search returned both a layout and a bound. Some runs with a recorded gap also reached the capacity bound (739, 246 and 12 under S0, S1 and S2). Of the runs with none of the three kinds of evidence, 2,471 of 2,471, 1,435 of 1,436 and 767 of 1,285 have a recorded gap.

**Table H.** Search certificates and recorded solver gaps in the 31,428 production runs. The certificates overlap.

| Group | Strategy | Runs | Full capacity (FCI = 1) | At capacity bound with TB = 0 | CP-SAT status optimal | Any certificate of maximum capacity | Runs with a recorded gap | Median gap | 95th percentile gap |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | S0 | 10,476 | 71.3% | 72.1% | 4.6% | 76.4% | 3,665 | 0.0004 | 0.333 |
| All | S1 | 10,476 | 81.6% | 82.9% | 3.8% | 86.3% | 2,040 | 0.0055 | 0.333 |
| All | S2 | 10,476 | 83.8% | 82.9% | 2.8% | 87.7% | 1,118 | 0.0005 | 0.380 |
| Single commuter | S0 | 2,619 | 83.8% | 85.1% | 4.5% | 89.3% | 643 | 0.0001 | 0.189 |
| Single commuter | S1 | 2,619 | 92.0% | 93.9% | 3.7% | 96.9% | 262 | 0.0000 | 0.143 |
| Single commuter | S2 | 2,619 | 92.1% | 93.9% | 2.6% | 96.6% | 153 | 0.0000 | 0.154 |
| Single remote worker | S0 | 2,619 | 82.2% | 83.5% | 5.0% | 88.0% | 698 | 0.0002 | 0.131 |
| Single remote worker | S1 | 2,619 | 91.7% | 93.5% | 3.7% | 96.4% | 260 | 0.0000 | 0.084 |
| Single remote worker | S2 | 2,619 | 91.9% | 93.5% | 2.6% | 96.4% | 160 | 0.0000 | 0.182 |
| Couple | S0 | 2,619 | 64.7% | 64.9% | 4.8% | 69.6% | 976 | 0.0254 | 0.444 |
| Couple | S1 | 2,619 | 68.4% | 68.7% | 4.2% | 73.0% | 823 | 0.0306 | 0.443 |
| Couple | S2 | 2,619 | 75.4% | 68.7% | 3.1% | 78.7% | 347 | 0.0055 | 0.379 |
| Parent and child | S0 | 2,619 | 54.3% | 54.8% | 4.2% | 58.7% | 1,348 | 0.0245 | 0.347 |
| Parent and child | S1 | 2,619 | 74.5% | 75.3% | 3.7% | 78.9% | 695 | 0.0244 | 0.266 |
| Parent and child | S2 | 2,619 | 75.8% | 75.3% | 2.7% | 79.3% | 458 | 0.0244 | 0.404 |
| Observed plans | S0 | 8,436 | 78.4% | 79.0% | 1.7% | 80.5% | 2,399 | 0.0245 | 0.300 |
| Observed plans | S1 | 8,436 | 88.3% | 88.9% | 0.8% | 89.6% | 1,047 | 0.0341 | 0.420 |
| Observed plans | S2 | 8,436 | 90.4% | 88.9% | 0.3% | 91.3% | 301 | 0.0244 | 0.500 |
| Generated shells | S0 | 2,040 | 41.8% | 43.4% | 16.4% | 59.6% | 1,266 | 0.0000 | 0.360 |
| Generated shells | S1 | 2,040 | 54.1% | 58.0% | 16.4% | 72.7% | 993 | 0.0000 | 0.260 |
| Generated shells | S2 | 2,040 | 56.3% | 58.0% | 12.9% | 72.8% | 817 | 0.0000 | 0.343 |

The saved search records contain 51,371 intermediate layouts that the validator checked. It found at least one violation in 18,635 of them, and 39,773 led to a reachability correction; the two groups overlap. Repeated rounds of one search are not independent, and earlier development runs are not included, so these counts are not a rejection rate for the whole project. All 31,428 final layouts passed.

Section 7.13 describes the repeated searches with other seeds and longer time limits.

An earlier version of this check used 5 observed plans and 4 generated shells with limits of 5 and 15 s and two seeds. We report it for completeness. Its limits were shorter than the production limits of 30 and 120 s, so it measured the effect of stopping too early, not the variation of production runs. It also compared changes in the mean of five plans with intervals for the mean of 2,109. Section 7.12 describes the runs and Table L summarizes them. In that test, the largest change in the mean total effect of the five observed plans was 0.10 for the single commuter, 0.16 for the single remote worker, 0.33 for couples and 0.02 for parent-and-child households. No conclusion in this paper rests on these values.

### 7.8. Validator tests (Section 4.1)

**Table I.** Violations injected into valid layouts. Path widths of 0.55–0.59 m were rounded inward and cover the same raster cells, so they are one test repeated and do not show accuracy below the cell size. An item that cannot be reached is meant to lose its credit without invalidating the layout.

| Injected change | Size tested (m) | Flagged | Layout rejected |
| :--- | :--- | :--- | :--- |
| Clearance strip overlapped by another body | 0.10, 0.30, 0.50 | 3 of 3 | 3 of 3 |
| Two bodies overlap | 0.10, 0.30, 0.60, 0.90 | 4 of 4 | 4 of 4 |
| Body outside the legal zone | 0.90 | 1 of 1 | 1 of 1 |
| State not defined for the item | — | 1 of 1 | 1 of 1 |
| Entrance path narrower than 0.60 m | 0.00, 0.50, 0.55, 0.56, 0.57, 0.58, 0.59 | 7 of 7 | 7 of 7 |
| Control path of legal width | 0.60, 0.70 | 0 of 2 | 0 of 2 |
| Credited item cannot be reached | — | 1 of 1 | 0 of 1 |

We then tested final layouts of the study. From all validated production layouts we drew 96 at random with seed 20261105, one for each combination of sample type (observed or generated), area band (below 20, 20–30, 30–40 and 40–50 m²), household and strategy. Selection did not use scores. We validated each layout unchanged and then injected five defects, one at a time:

- a furniture body moved outside the legal zone;
- an anchor moved by half a grid cell;
- a furniture state that does not exist;
- a copy of an item placed at the same position under a new identifier;
- an activity assigned to an item that does not exist.

All 96 unchanged layouts passed. Each defect raised its intended error and led to rejection in 96 of 96 layouts, with no program errors. A test counted as passed only if the intended error appeared, because one defect can also raise others; further errors appeared in 46 to 95 of 96 layouts for the first four defects and in none for the fifth. The 480 tests share 96 layouts and are not independent samples. They show that the validator applies its written rules to real study layouts, not that the rules are right. Rerunning them from the public files gave the same results as the stored layouts.

The optimizer and the validator share one raster, so neither these defects nor the routine checks test the effect of rounding to cells. We therefore added a calculation that uses no raster. It imports no code from the optimizer, the validator or the raster step. It rebuilds each piece of furniture as an exact rectangle from the catalogue dimensions, in whole millimeters and without rounding up to cells, at its stored position and rotation. We applied it to the same 96 layouts in all 720 of their scheduled time slots. Many slots repeat the same arrangement, so they are not 720 independent samples.

- **Overlaps.** Across 4,152 uses of a furniture item in a slot, we compared 10,356 pairs of bodies and 24,813 pairs of a clearance strip and another item's body. None overlapped with a positive area.
- **Furnishable area.** The layouts contain 554 different combinations of layout, item and state. We compared each body with the polygons of the source plan after deducting walls. Storage furniture could also use storage-only areas. Five bodies extended beyond the permitted area, by at most 1.041 × 10⁻⁹ m². This is below the tolerance of 10⁻⁸ m² set before the calculation and is consistent with rounding in the polygon operations. No wall drawn as a line passed through a body.

This is again an internal check. It uses the same source conversion, catalogue and stored positions as the study. It does not test walkable routes, windows, door swings, contact with walls, the area in which a clearance lies, or the movement of furniture between states. It does not replace a rating by people. S1 Dataset recalculates the overlaps for all 720 slots and includes the measured areas outside the permitted zones. Measuring those areas again requires the source plans.

No independent expert has rated any layout. The 96 layouts could also serve for a future rating. Whether designers or residents would judge high-scoring layouts to be usable therefore remains untested.

### 7.9. Schedule, clearance and older-adult analyses (Section 4.4)

Section 7.14 describes the changes to the schedules, and Section 7.15 the within-dwelling scaling.

The older-adult schedule was run on the 189 distinct dwellings of the benchmark with 0.90 m walkways and clearances scaled by 1.2. In 85 dwellings the fixed services could not be reached without any furniture; these score 0. Mean FCI was 0.486, 0.497 and 0.498 under S0, S1 and S2 across all 189, and 0.884, 0.903 and 0.904 across the 104 that could be furnished.

### 7.10. Quality weights in the Hong Kong scenario (Section 4.6)

All 5,070 stored Hong Kong layouts were matched by checksum and reproduced their recorded FCI, $\text{FCI}_q$ and TB to within $10^{-8}$. We then rescored them without solving again. For dimension $j$ with quality factor $q_j$, the penalty is $1 - q_j$, and a weight $w_j$ multiplies it. Each served activity receives $\max(0, 1 - \max_j w_j(1 - q_j))$ over the dimensions of the items that serve it. We used equal weights ($w_j = 1$), each weight in turn at 0.5 and 1.5, and 100 draws from a flat Dirichlet distribution multiplied by six. The six penalized dimensions were single wall-bed width, double wall-bed width, desk width, desk depth, table width and table depth. Wardrobe frontage is not among them, because it changes storage capacity and carries no penalty. Because layouts were not optimized for each weighting, the results show the sensitivity of the scoring only. Recomputing the scores from the released table of individual demands reproduced all 1,469 combinations of household, strategy and weighting.

**Table J.** Sensitivity of Hong Kong contrasts to the quality weights. Positive values favor the second option named. Layouts are held fixed.

| Contrast | Weightings (number) | With a supported crossing | Reduction in $A_{\min}$: minimum / median / maximum (m²) | Weightings with a reduction | Change in adequate share: minimum / maximum (percentage points) |
| :--- | :--- | ---: | :--- | ---: | :--- |
| Couple: S1 to S2, standard catalogue | Equal (1) | 1 | 2.24 / 2.24 / 2.24 | 1 | 16.2 / 16.2 |
| Couple: S1 to S2, standard catalogue | One at a time, ±50% (12) | 12 | 2.24 / 2.24 / 2.31 | 12 | 15.1 / 17.2 |
| Couple: S1 to S2, standard catalogue | Random (100) | 100 | 2.23 / 2.32 / 2.47 | 100 | 14.4 / 19.0 |
| Couple: catalogue with extra search to larger kit | Equal (1) | 1 | 0.73 / 0.73 / 0.73 | 1 | 5.6 / 5.6 |
| Couple: catalogue with extra search to larger kit | One at a time, ±50% (12) | 12 | 0.19 / 0.73 / 1.70 | 12 | 1.5 / 12.6 |
| Couple: catalogue with extra search to larger kit | Random (100) | 100 | −0.95 / 0.19 / 2.15 | 90 | −7.2 / 15.4 |
| Single commuter: catalogue with extra search to compact kit | Equal (1) | 1 | −2.08 / −2.08 / −2.08 | 0 | −15.9 / −15.9 |
| Single commuter: catalogue with extra search to compact kit | One at a time, ±50% (12) | 12 | −3.03 / −2.08 / −1.98 | 0 | −23.1 / −15.1 |
| Single commuter: catalogue with extra search to compact kit | Random (100) | 100 | −3.10 / −2.08 / −1.23 | 0 | −23.6 / −9.2 |
| Single commuter: S0 to S2 | Equal (1) | 1 | 1.03 / 1.03 / 1.03 | 1 | 7.9 / 7.9 |
| Single commuter: S0 to S2 | One at a time, ±50% (12) | 12 | 1.03 / 1.03 / 1.03 | 12 | 7.9 / 7.9 |
| Single commuter: S0 to S2 | Random (100) | 100 | −1.27 / 1.03 / 1.03 | 91 | −9.7 / 7.9 |
| Parent and child: S0 to S2 | Equal (1) | 1 | 2.52 / 2.52 / 2.52 | 1 | 16.4 / 16.4 |
| Parent and child: S0 to S2 | One at a time, ±50% (12) | 12 | 1.84 / 2.52 / 2.52 | 12 | 11.5 / 16.4 |
| Parent and child: S0 to S2 | Random (100) | 96 | 1.84 / 2.52 / 3.10 | 96 | −4.4 / 20.8 |

With every penalty set to zero, $\text{FCI}_q$ equals the original FCI. We computed this case directly from the FCI of all 390 units per row; it is not an average of the random weightings. The adequate share for couples was 46.7% with the standard catalogue and 39.5% with the larger kit, and for the single commuter 63.1% with the catalogue and 50.3% with the compact kit.

### 7.11. Comparison with a published bedroom criterion (Sections 4.1 and 5.3)

We asked whether static capacity agrees with a criterion defined outside this study. Özer and Jacoby derived minimum bedroom dimensions from beds, bedside tables, wardrobes and dressing space (their Figures 2 and 3) [@ozer2022dwelling]. We used ResPlan, because its source files label bedrooms. The optimizer does not use these labels: it merges all furnishable rooms into one area and may place any activity in any of them. This exploratory check was specified after the main results were known, but before the bedroom labels were extracted and compared with the scores. It plays no part in the primary analysis.

All 873 retained ResPlan dwellings have at least one labeled bedroom, 1,029 bedroom polygons in total. For each polygon we took the sides of its axis-aligned envelope. A bedroom had to fill at least 40% of that envelope and lie within 0.10 m of a window. It counted as two bedspaces if its sides exceeded 2.6 × 3.1, 2.4 × 3.2 or 2.2 × 3.6 m, and otherwise as one if they exceeded 1.9 × 1.9 or 1.6 × 2.5 m. We summed bedspaces over bedrooms, so two single rooms also reach two. This adapts the published rule: it uses the source labels instead of the authors' room classifier, and the window distance is our own operational choice. It is not a test of compliance with London standards.

We compared dwellings with at least two bedspaces with the others, first over all dwellings and then within 2 m² area bands. The second comparison uses the 11 bands that contain both groups (867 dwellings) and weights each band by its number of dwellings. Intervals come from 2,000 resamples of dwellings within each group, or within each group and band (seed 20261105). Outcomes are the couple's FCI and the share of dwellings that serve the couple's night demand in full on both normal and guest days.

**Table K.** Couple capacity by potential bedspaces in ResPlan. Bedspaces follow dimensions adapted from Özer and Jacoby [@ozer2022dwelling]; "dimensions only" drops the window condition. "Within area bands" standardizes over the 2 m² bands that contain both groups. Differences are the group with at least two bedspaces minus the other. All entries are exploratory.

| Criterion | Comparison | Couple outcome | Dwellings, ≥2 bedspaces | Dwellings, <2 bedspaces | Mean, ≥2 | Mean, <2 | Difference [95% CI] |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| Dimensions and window | All | S0 | 616 | 257 | 0.9907 | 0.9752 | 0.0155 [0.0044, 0.0278] |
| Dimensions and window | All | S1 | 616 | 257 | 0.9956 | 0.9822 | 0.0133 [0.0044, 0.0245] |
| Dimensions and window | All | S2 | 616 | 257 | 0.9966 | 0.9870 | 0.0095 [0.0012, 0.0201] |
| Dimensions and window | All | S0, full night credit | 616 | 257 | 0.9789 | 0.9494 | 0.0295 [0.0019, 0.0590] |
| Dimensions and window | Within area bands | S0 | 611 | 256 | 0.9918 | 0.9767 | 0.0151 [0.0051, 0.0260] |
| Dimensions and window | Within area bands | S1 | 611 | 256 | 0.9964 | 0.9839 | 0.0125 [0.0041, 0.0225] |
| Dimensions and window | Within area bands | S2 | 611 | 256 | 0.9967 | 0.9882 | 0.0085 [0.0010, 0.0179] |
| Dimensions and window | Within area bands | S0, full night credit | 611 | 256 | 0.9821 | 0.9533 | 0.0288 [0.0038, 0.0556] |
| Dimensions only | All | S0 | 850 | 23 | 0.9875 | 0.9365 | 0.0510 [0.0111, 0.1001] |
| Dimensions only | All | S1 | 850 | 23 | 0.9930 | 0.9415 | 0.0515 [0.0118, 0.1016] |
| Dimensions only | All | S2 | 850 | 23 | 0.9945 | 0.9675 | 0.0270 [−0.0032, 0.0669] |
| Dimensions only | All | S0, full night credit | 850 | 23 | 0.9729 | 0.8696 | 0.1034 [−0.0247, 0.2667] |
| Dimensions only | Within area bands | S0 | 845 | 22 | 0.9877 | 0.9146 | 0.0731 [0.0307, 0.1174] |
| Dimensions only | Within area bands | S1 | 845 | 22 | 0.9932 | 0.9179 | 0.0753 [0.0341, 0.1176] |
| Dimensions only | Within area bands | S2 | 845 | 22 | 0.9942 | 0.9493 | 0.0449 [0.0037, 0.0861] |
| Dimensions only | Within area bands | S0, full night credit | 845 | 22 | 0.9741 | 0.8024 | 0.1717 [−0.0286, 0.3718] |

Dwellings with at least two bedspaces had higher static capacity in every version of the comparison. Within area bands, the difference in static FCI was 0.0151 [0.0051, 0.0260], and the share with full night credit was 2.9 percentage points higher [0.4, 5.6]. Without the window condition, the differences were larger but rest on only 23 dwellings in the smaller group; the intervals for full night credit then include zero, as does the unadjusted interval for S2.

We repeated the comparison with the window condition after leaving out the five plans that the provider marks as geometric variants (Section 1). This left 868 plans, 862 of them in bands that contain both groups. Within area bands, the difference in static FCI was 0.0122 [0.0035, 0.0215], and the difference in full night credit was 2.6 percentage points [0.1, 5.4]. The difference in switched FCI was 0.0055 [−0.0002, 0.0122], so its interval now includes zero. Without adjustment for area, the intervals for switched FCI and for full night credit also include zero. Five plans are thus enough to change some of these results.

All intervals within area bands in this section also depend on the original number of plans on each side of each band. The band of 28–30 m² has only two plans on each side. When these numbers could vary between draws, too few draws kept both sides in every band, so we give no such interval (Section 7.17). The adjusted intervals above therefore do not cover uncertainty about which bands can be compared.

This is limited evidence of convergence. Both measures derive from the same plan geometry, most scores are near the ceiling, and the comparison covers one household and one data source. It is not an expert or resident assessment. It says nothing about the form and time effects, transformation burden, equivalent-area gain, minimum adequate area or the quality-weighted index.

### 7.12. Early test with short time limits (Section 7.7)

This early stress test shows what happens when the search is stopped too soon. It is not the solver-variation analysis of the main text and does not measure the variation of production runs. We drew one dwelling at random from each available combination of source and area band (8–20, 20–30, 30–40 and 40–50 m²; bands include their lower limit). The draw was made among dwellings with example geometry on file. This gave nine dwellings: five observed plans and four generated shells, all at their original size. Each was solved for four households and three strategies, with limits of 5 and 15 s, seeds 20261105 and 20261106, and one solver thread. All 432 layouts passed the validator.

**Table L.** Early runs with time limits of 5 and 15 s. Each row covers 72 runs (9 dwellings × 4 households × 2 seeds). Mean FCI includes layouts that score zero. "Optimal status" means that the solver certified its combined objective. "Timeout with incumbent" is a status recorded by the study code, not a failure. It means that the search kept the valid layout it already had because no new solution replaced it. It does not count every run that reached the time limit. The remaining runs in each row returned a feasible layout without either status.

| Cap (s) | Strategy | Runs | Mean FCI | Zero FCI | Optimal status | Timeout with incumbent |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: |
| 5 | S0 | 72 | 0.4089 | 8 | 3 | 66 |
| 5 | S1 | 72 | 0.5722 | 8 | 3 | 67 |
| 5 | S2 | 72 | 0.5850 | 8 | 0 | 70 |
| 15 | S0 | 72 | 0.6925 | 0 | 8 | 34 |
| 15 | S1 | 72 | 0.7920 | 0 | 4 | 39 |
| 15 | S2 | 72 | 0.7963 | 0 | 2 | 55 |

At 5 s, 24 of 216 layouts scored zero; at 15 s, none did. Mean FCI was higher at 15 s under every strategy. Both limits are shorter than those of production (30 or 120 s), so the values are not comparable with the main results.

### 7.13. Repeated searches (Sections 3.10 and 4.4)

We re-solved 200 observed and 40 generated dwellings for all four households and three strategies. Within each combination of source and area band (8–20, 20–30, 30–40 and 40–50 m²; bands include their lower limit), dwellings were put in random order. One was then taken from each combination in turn until the total was reached. The two sparse observed combinations were taken in full: 18 Swiss Dwellings plans below 20 m² and 10 ResPlan plans of 20–30 m². The other five gave 34 or 35 plans each, and each band of generated shells gave 10. The sample therefore does not have the proportions of the corpus. Every dwelling was solved with three seeds at the production time limit. The first seed was also run at two and four times that limit.

Quantities that describe a whole population use the actual share of each combination in the 2,109 observed plans or 510 shells. These are the mean change from the production limit to two and four times that limit, its interval, and the mean between-seed standard deviation. The median and 95th percentile of the between-seed standard deviation, and the agreement with the production scores, describe the re-solved dwellings and weight them equally.

The combined interval comes from 2,000 draws. Each draw resamples the full population of production differences. It adds to every sampled dwelling a deviation from its three-seed mean, drawn at random from the re-solved dwellings of the same source and band. Deviations are multiplied by $\sqrt{3/2}$ to correct for estimating the mean from three seeds. The interval for the shift resamples re-solved dwellings within each combination. A contrast is interpreted only if the combined interval excludes zero and the absolute mean of the production differences exceeds the larger absolute endpoint of the interval for the fourfold time limit. In a second version, we resample building sites in Swiss Dwellings, dwellings in ResPlan and shape families in shells, and add the same deviations. Table 7 in the main text shows these intervals. This analysis does not decide which contrasts are interpreted.

The first seed is also the production seed, so these runs can be compared directly with the stored scores. Identical scores are not guaranteed. The limits are in elapsed time, small dwellings use four parallel threads, and the reruns used a different computing environment (Section 3.11 of the main text). The original runs solved at most 3 small dwellings (up to 20 m²) or 14 larger ones at the same time. The reruns allowed 16 and 64. Each solver kept four threads for small dwellings and one for larger ones. A difference can therefore arise without any change in the model. Conversely, agreement here would not show that every machine returns the same layout. The comparison between seeds uses only the reruns.

**Search criterion.** Table M gives the 24 contrasts. On observed plans, 8 of 12 passed. Those that failed were the total and form effects for couples and the time effects for both single-person households. On generated shells, 8 of 12 passed. Replacing dwelling draws with cluster draws changed none of the 24 decisions.

Two results need care. On observed plans, the couples' total effect was 0.0242, but it changed by −0.1487 (95% CI [−0.1923, −0.1083]) when the limit was four times as long. Neither this total nor the form effect of 0.0130 is therefore established, although the adjusted p value of the total is small. On generated shells, the time effects of the two single-person households passed only by calculation. None of the 40 re-solved shells had a positive time effect in the original runs or in any of the five main repeats. The variation between seeds and the shift were both zero as a result, which says nothing about whether such an effect can be reproduced. An additional run, described at the end of this section, found one positive case for the single commuter.

**Table M.** Search criterion for every contrast. Mean is the average over all production layouts (2,109 observed plans or 510 generated shells). The unit + seed interval resamples dwellings and adds variation between seeds. The shift is the change in the contrast from one to four times the production time limit, weighted to the corpus. A contrast passes if the unit + seed interval excludes zero and the absolute mean exceeds the larger absolute endpoint of the shift interval. The cluster + seed interval is the one shown in Table 7. All intervals are 95% percentile intervals from 2,000 draws, without adjustment for multiple comparisons.

| Sample | Household | Effect | Mean | Unit + seed 95% CI | 4× − 1× shift [95% CI] | Cluster + seed 95% CI | Pass |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| Observed | Commuter | Total | 0.0087 | [0.0069, 0.0105] | −0.0015 [−0.0059, 0.0032] | [0.0068, 0.0107] | Yes |
| Observed | Commuter | Form | 0.0085 | [0.0068, 0.0102] | −0.0008 [−0.0051, 0.0039] | [0.0068, 0.0104] | Yes |
| Observed | Commuter | Time | 0.00015 | [−0.00010, 0.00042] | −0.00074 [−0.00163, −0.00010] | [−0.00010, 0.00041] | No |
| Observed | Remote worker | Total | 0.0108 | [0.0090, 0.0127] | −0.0041 [−0.0106, 0.0026] | [0.0087, 0.0129] | Yes |
| Observed | Remote worker | Form | 0.0107 | [0.0089, 0.0127] | −0.0037 [−0.0100, 0.0030] | [0.0087, 0.0128] | Yes |
| Observed | Remote worker | Time | 0.00007 | [−0.00009, 0.00027] | −0.00044 [−0.00131, 0.00000] | [−0.00009, 0.00027] | No |
| Observed | Couple | Total | 0.0242 | [0.0190, 0.0298] | −0.1487 [−0.1923, −0.1083] | [0.0188, 0.0299] | No |
| Observed | Couple | Form | 0.0130 | [0.0079, 0.0181] | −0.1453 [−0.1878, −0.1045] | [0.0078, 0.0182] | No |
| Observed | Couple | Time | 0.0112 | [0.0094, 0.0129] | −0.0035 [−0.0066, −0.0012] | [0.0090, 0.0134] | Yes |
| Observed | Parent and child | Total | 0.0288 | [0.0264, 0.0312] | −0.0004 [−0.0055, 0.0051] | [0.0260, 0.0316] | Yes |
| Observed | Parent and child | Form | 0.0271 | [0.0247, 0.0294] | −0.0001 [−0.0047, 0.0053] | [0.0243, 0.0299] | Yes |
| Observed | Parent and child | Time | 0.0017 | [0.0013, 0.0023] | −0.0003 [−0.0009, 0.0001] | [0.0012, 0.0025] | Yes |
| Generated | Commuter | Total | 0.0303 | [0.0249, 0.0357] | 0.0152 [−0.0025, 0.0420] | [0.0235, 0.0373] | No |
| Generated | Commuter | Form | 0.0280 | [0.0229, 0.0333] | 0.0152 [−0.0025, 0.0423] | [0.0216, 0.0348] | No |
| Generated | Commuter | Time | 0.00233 | [0.00091, 0.00394] | 0.00000 [0.00000, 0.00000] | [0.00092, 0.00385] | Yes |
| Generated | Remote worker | Total | 0.0603 | [0.0516, 0.0692] | −0.0140 [−0.0412, 0.0045] | [0.0529, 0.0678] | Yes |
| Generated | Remote worker | Form | 0.0594 | [0.0510, 0.0680] | −0.0140 [−0.0412, 0.0050] | [0.0519, 0.0667] | Yes |
| Generated | Remote worker | Time | 0.00090 | [0.00030, 0.00166] | 0.00000 [0.00000, 0.00000] | [0.00038, 0.00166] | Yes |
| Generated | Couple | Total | 0.1081 | [0.0962, 0.1199] | −0.0752 [−0.0975, −0.0487] | [0.0982, 0.1178] | Yes |
| Generated | Couple | Form | 0.0709 | [0.0613, 0.0802] | −0.0684 [−0.0896, −0.0441] | [0.0628, 0.0788] | No |
| Generated | Couple | Time | 0.0372 | [0.0299, 0.0447] | −0.0068 [−0.0168, 0.0000] | [0.0283, 0.0463] | Yes |
| Generated | Parent and child | Total | 0.0647 | [0.0587, 0.0709] | 0.0050 [−0.0041, 0.0165] | [0.0578, 0.0716] | Yes |
| Generated | Parent and child | Form | 0.0595 | [0.0542, 0.0653] | 0.0125 [−0.0027, 0.0363] | [0.0525, 0.0666] | Yes |
| Generated | Parent and child | Time | 0.0052 | [0.0034, 0.0071] | −0.0074 [−0.0209, 0.0000] | [0.0029, 0.0076] | No |

**Variation between seeds.** Most dwellings returned the same contrast with all three seeds, so the median standard deviation was zero throughout (Table N). The variation was concentrated in a minority of dwellings. It was largest for couples on observed plans, where the total effect varied in 87 of 200 plans. Doubling the time limit already changed that effect by −0.1209.

**Table N.** Variation between three seeds at the production time limit, and the change at twice that limit. Varying pairs are re-solved dwellings (of 200 observed or 40 generated) whose contrast differed between seeds. SD is the standard deviation across the three seeds. Its mean is weighted to the corpus, and its median and 95th percentile weight the re-solved dwellings equally. The shift at twice the limit is weighted to the corpus. Holm P is the adjusted p value from the centered cluster + seed bootstrap and applies only to the four primary endpoints.

| Sample | Household | Effect | Varying pairs | Mean SD | Median SD | 95th percentile SD | 2× − 1× shift | Holm P |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Observed | Commuter | Total | 37 | 0.0062 | 0.0000 | 0.0808 | −0.0013 | 0.0020 |
| Observed | Commuter | Form | 38 | 0.0061 | 0.0000 | 0.0650 | −0.0009 | — |
| Observed | Commuter | Time | 4 | 0.0005 | 0.0000 | 0.0000 | −0.0004 | — |
| Observed | Remote worker | Total | 35 | 0.0053 | 0.0000 | 0.0588 | −0.0008 | 0.0020 |
| Observed | Remote worker | Form | 36 | 0.0056 | 0.0000 | 0.0588 | −0.0003 | — |
| Observed | Remote worker | Time | 1 | 0.0003 | 0.0000 | 0.0000 | −0.0004 | — |
| Observed | Couple | Total | 87 | 0.0468 | 0.0000 | 0.3523 | −0.1209 | 0.0020 |
| Observed | Couple | Form | 74 | 0.0464 | 0.0000 | 0.3523 | −0.1191 | — |
| Observed | Couple | Time | 28 | 0.0018 | 0.0000 | 0.0224 | −0.0018 | — |
| Observed | Parent and child | Total | 59 | 0.0067 | 0.0000 | 0.0550 | −0.0024 | 0.0020 |
| Observed | Parent and child | Form | 54 | 0.0065 | 0.0000 | 0.0419 | −0.0024 | — |
| Observed | Parent and child | Time | 8 | 0.0003 | 0.0000 | 0.0000 | −0.0001 | — |
| Generated | Commuter | Total | 4 | 0.0097 | 0.0000 | 0.0288 | −0.0110 | — |
| Generated | Commuter | Form | 4 | 0.0097 | 0.0000 | 0.0288 | −0.0110 | — |
| Generated | Commuter | Time | 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | — |
| Generated | Remote worker | Total | 5 | 0.0110 | 0.0000 | 0.0444 | −0.0210 | — |
| Generated | Remote worker | Form | 5 | 0.0110 | 0.0000 | 0.0444 | −0.0210 | — |
| Generated | Remote worker | Time | 0 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | — |
| Generated | Couple | Total | 17 | 0.0190 | 0.0000 | 0.0553 | −0.0588 | — |
| Generated | Couple | Form | 14 | 0.0188 | 0.0000 | 0.0899 | −0.0455 | — |
| Generated | Couple | Time | 6 | 0.0120 | 0.0000 | 0.0223 | −0.0132 | — |
| Generated | Parent and child | Total | 16 | 0.0118 | 0.0000 | 0.0366 | −0.0071 | — |
| Generated | Parent and child | Form | 16 | 0.0126 | 0.0000 | 0.0373 | −0.0008 | — |
| Generated | Parent and child | Time | 1 | 0.0012 | 0.0000 | 0.0000 | −0.0063 | — |

**Search status and gaps.** Table O reports three different things that should not be combined into one certificate. "Optimal status" refers to the solver's combined objective in its last search. The final layout can still change when unreachable items lose their credit or when a layout is shared between strategies. The status therefore does not prove that the final validated score is the highest possible. "At capacity bound" refers to the validated layout. The gap compares the solver's own objective with its bound. For larger dwellings under S2, none of the 2,508 runs at the production limit returned a gap. A missing gap means that it could not be calculated; it does not mean a gap of zero.

**Table O.** Solver status and gaps in the repeated searches, by strategy, time limit and solver threads. Rows with four threads are dwellings of at most 20 m². Runs at 1× cover three seeds; the others cover one. "At capacity bound, TB = 0" is the share of validated layouts that reach the upper bound on capacity without state changes. "With gap" is the number of runs whose last search returned both an objective and a bound. Gaps are relative to the solver's combined objective and are not shortfalls in FCI.

| Strategy | Budget | Cap (s) | Workers | Runs | Optimal status | At capacity bound, TB = 0 | With gap | Median gap [Q1, Q3] | 95th percentile gap |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S0 | 1× | 30 | 1 | 2,508 | 0.3% | 30.9% | 741 | 0.105 [0.024, 0.182] | 0.529 |
| S1 | 1× | 30 | 1 | 2,508 | 0.1% | 43.3% | 166 | 0.083 [0.024, 0.254] | 0.529 |
| S2 | 1× | 30 | 1 | 2,508 | 0.0% | 43.3% | 0 | — | — |
| S0 | 2× | 60 | 1 | 836 | 0.4% | 47.0% | 456 | 0.043 [0.00025, 0.125] | 0.444 |
| S1 | 2× | 60 | 1 | 836 | 0.4% | 60.3% | 140 | 0.050 [0.024, 0.119] | 0.449 |
| S2 | 2× | 60 | 1 | 836 | 0.0% | 60.3% | 2 | 0.372 [0.336, 0.408] | 0.437 |
| S0 | 4× | 120 | 1 | 836 | 1.3% | 57.8% | 477 | 0.024 [0.00014, 0.096] | 0.335 |
| S1 | 4× | 120 | 1 | 836 | 0.4% | 70.8% | 215 | 0.040 [0.006, 0.084] | 0.425 |
| S2 | 4× | 120 | 1 | 836 | 0.0% | 70.8% | 5 | 0.057 [0.041, 0.300] | 0.355 |
| S0 | 1× | 120 | 4 | 372 | 12.4% | 25.5% | 324 | 0.00015 [2.3e−08, 0.075] | 0.334 |
| S1 | 1× | 120 | 4 | 372 | 13.7% | 43.8% | 230 | 0.00017 [0.000, 0.067] | 0.333 |
| S2 | 1× | 120 | 4 | 372 | 9.7% | 43.8% | 131 | 2.8e−06 [0.000, 0.075] | 0.254 |
| S0 | 2× | 240 | 4 | 124 | 12.9% | 29.8% | 111 | 0.00018 [5.6e−08, 0.067] | 0.274 |
| S1 | 2× | 240 | 4 | 124 | 13.7% | 44.4% | 73 | 0.00019 [0.000, 0.056] | 0.167 |
| S2 | 2× | 240 | 4 | 124 | 10.5% | 44.4% | 50 | 0.008 [1.3e−08, 0.077] | 0.224 |
| S0 | 4× | 480 | 4 | 124 | 13.7% | 27.4% | 107 | 0.00017 [1.7e−08, 0.072] | 0.348 |
| S1 | 4× | 480 | 4 | 124 | 15.3% | 50.0% | 71 | 0.00013 [0.000, 0.046] | 0.312 |
| S2 | 4× | 480 | 4 | 124 | 12.1% | 50.0% | 47 | 5.5e−07 [0.000, 0.041] | 0.260 |

**Agreement with the original runs.** With the same seed and nominal time limit, the reruns did not reproduce the original scores (Table P). Mean scores were lower in the reruns for every household and strategy, most of all for static layouts of couples.

**Table P.** Agreement between the original production scores and the reruns with the same seed and nominal time limit. Signed differences are rerun minus original. All re-solved dwellings have equal weight.

| Sample | Household | Strategy | Pairs | Same FCI | Signed mean difference | Mean absolute difference | Maximum absolute difference |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| Observed | Commuter | S0 | 200 | 57.0% | −0.0477 | 0.0477 | 0.4233 |
| Observed | Commuter | S1 | 200 | 64.0% | −0.0387 | 0.0387 | 0.4233 |
| Observed | Commuter | S2 | 200 | 66.0% | −0.0374 | 0.0374 | 0.4233 |
| Observed | Remote worker | S0 | 200 | 52.5% | −0.0477 | 0.0477 | 0.3077 |
| Observed | Remote worker | S1 | 200 | 65.5% | −0.0294 | 0.0294 | 0.3077 |
| Observed | Remote worker | S2 | 200 | 66.0% | −0.0288 | 0.0288 | 0.3077 |
| Observed | Couple | S0 | 200 | 36.0% | −0.1197 | 0.1245 | 0.6923 |
| Observed | Couple | S1 | 200 | 42.0% | −0.0299 | 0.0303 | 0.3022 |
| Observed | Couple | S2 | 200 | 45.0% | −0.0244 | 0.0244 | 0.3022 |
| Observed | Parent and child | S0 | 200 | 61.5% | −0.0177 | 0.0190 | 0.1786 |
| Observed | Parent and child | S1 | 200 | 65.0% | −0.0177 | 0.0180 | 0.2857 |
| Observed | Parent and child | S2 | 200 | 63.0% | −0.0170 | 0.0177 | 0.2857 |
| Generated | Commuter | S0 | 40 | 42.5% | −0.0556 | 0.0556 | 0.1058 |
| Generated | Commuter | S1 | 40 | 45.0% | −0.0610 | 0.0610 | 0.3704 |
| Generated | Commuter | S2 | 40 | 45.0% | −0.0610 | 0.0610 | 0.3704 |
| Generated | Remote worker | S0 | 40 | 35.0% | −0.0663 | 0.0663 | 0.6923 |
| Generated | Remote worker | S1 | 40 | 40.0% | −0.0462 | 0.0558 | 0.3846 |
| Generated | Remote worker | S2 | 40 | 40.0% | −0.0462 | 0.0558 | 0.3846 |
| Generated | Couple | S0 | 40 | 17.5% | −0.3349 | 0.3368 | 0.6923 |
| Generated | Couple | S1 | 40 | 22.5% | −0.0356 | 0.0359 | 0.2445 |
| Generated | Couple | S2 | 40 | 30.0% | −0.0255 | 0.0255 | 0.0769 |
| Generated | Parent and child | S0 | 40 | 37.5% | −0.0327 | 0.0327 | 0.2143 |
| Generated | Parent and child | S1 | 40 | 40.0% | −0.0244 | 0.0286 | 0.2500 |
| Generated | Parent and child | S2 | 40 | 42.5% | −0.0122 | 0.0164 | 0.0833 |

We then compared the original runs and the reruns on identical plans. This comparison is exploratory and was added after the results were known. For couples on the 200 observed plans, we weighted the means to the source and area bands of all 2,109 plans. The mean total effect was 0.01915 in the original runs. With the first seed, it was 0.18627, 0.06537 and 0.03755 in the reruns at one, two and four times the limit. From one to four times the limit, mean static FCI rose by 0.16490 and mean switched FCI by 0.01618. The gap between strategies thus narrowed mainly because the static layouts improved.

The search records point the same way. We looked at the last search stage for the same 200 couple plans with the first seed. The records mark each search that kept the layout it already had because no new solution replaced it. That layout could come from the greedy start, the preceding strategy or an earlier stage. The mark is not a count of all searches that ran out of time, because a search can reach the time limit and still return a new solution.

With static furniture, 121 reruns at the production limit had this mark, and all of them reached the time limit. At four times the limit, 33 had it. Of these, 23 reached the time limit and 10 stopped earlier at the limit of 30 rounds. In the original runs, 34 had it, of which 33 reached the time limit and one stopped at 30 rounds. With switched furniture, the reruns had 156 and 99 at one and four times the limit, and all of these reached the time limit. We count a search as having reached the time limit if its elapsed time was no more than 0.1 s below the limit, as in the original code.

Several things differed between the two sets of runs: the hardware, the number of simultaneous jobs, and therefore the computing work done within the same elapsed time. The intervals in Tables 7 and M use deviations around the mean of the reruns, so they do not cover this systematic difference. We do not claim that the original scores are exactly reproducible.

**Additional run with fewer simultaneous jobs.** After seeing these results, we added one descriptive run. It repeated all 960 combinations of dwelling (200 observed and 40 generated), household and first seed at the original time limit. It used the same server and the same number of threads per job as the other reruns. The only intended change was the number of simultaneous jobs. At most 3 small or 14 larger dwellings were solved at once, as in the original runs, instead of 16 or 64. All 960 jobs finished successfully. They are separate from the 7,440 planned runs of the revision.

For couples on the observed plans, the weighted mean total effect was 0.02189, against 0.01915 in the original runs and 0.18627 in the rerun with more simultaneous jobs. Compared with that rerun, mean static FCI was higher by 0.18710 and mean switched FCI by 0.02272. The time effect was 0.00977 instead of 0.01284. In the last static search stage, 34 searches kept the layout they already had, instead of 121. Of these, 32 reached the time limit and two stopped at 30 rounds.

Other results did not return to their original values. For couples on generated shells, the weighted mean total effect was 0.09528 in the original runs, 0.23458 in the rerun with more simultaneous jobs and 0.14160 in the additional run. For the single commuter, one of the 40 shells now had a positive time effect (weighted mean 0.00062). For the single remote worker, none did.

The two settings were each run once. Other load on the server, the start times of jobs and the random course of the search could also differ. The comparison therefore cannot show that the number of jobs caused the differences, and agreement in one group does not show that the scores can be reproduced reliably. The additional run does not enter Tables 7 and M–P, and no interval or decision was changed. The scores for every household and contrast are in S1 Dataset (`matched_scores.csv` and `matched_status.csv`).

### 7.14. Changes to the schedules (Section 4.4)

The first 80 observed and 20 generated dwellings of the sample in Section 7.13 were re-optimized under changed schedules at production settings. The results are means over these dwellings with equal weights. They are not reweighted to the corpus.

- **Night.** The weight of the 8 h night slot was multiplied by 0.75 or 1.25, giving 6 or 10. The other slot weights were kept, so the weights sum to 22 or 26. Rescaling to 24 h multiplies every slot, the night included, by 24/22 or 24/26. The night then lasts 6.5 or 9.2 h. This common factor cancels in FCI, which is a ratio. The searches used the unscaled weights, and the validator confirmed equal scores with the rescaled ones.
- **Optional work.** Only the demand with a base weight of 0.3 was changed, to 0, 0.6 or 1.0. It occurs only in the single commuter's late-evening slot. Required work kept its weight of 1.
- **Guest days.** The couple's guest-day frequency was changed from 0.143 to 0 or 0.286.
- **Storage.** Required storage units were multiplied by 0.5 or 1.5.
- **Evening.** All demands in the slot from 17:00 to 19:00 were removed.

This gives 25 changed combinations of household and schedule, each solved for all 100 dwellings: eight for the single commuter, seven for the couple and five for each other household. Where a setting equals the base schedule, we use the repeated search with the production seed and time limit. Every change is measured against that same run.

**Numerical correction.** The integer model first expressed storage in tenths of a unit. For the parent and child, the two changed storage demands are 0.75 and 2.25 units, which cannot be written exactly in tenths. The optimizer and the validator then computed slightly different scores in some runs, and the study code refused to save them. This happened in 53 of the first 200 runs of these two conditions (9 with halved and 44 with raised storage). We discarded all 200 runs, including the 147 that had not been stopped, before calculating any results. We then repeated all of them from the start with steps of 0.05 units and the same dwellings, seed, time limits and search stages. All 1,200 layouts saved from the new runs passed the validator. The other 7,240 of the 7,440 revision runs were not affected. These runs are separate from the 31,428 layouts of the main study.

**Results.** Table Q compares every changed schedule with the reference schedule. On observed plans, the mean total effect stayed positive in every case. It changed by at most 0.008 for the single commuter, 0.020 for the single remote worker, 0.044 for couples and 0.019 for the parent and child. The largest changes in adequacy came from raising couples' storage demand by half. It lowered the adequate share by 41.2 percentage points under S1 and by 47.5 under S2 on observed plans, and by 70.0 and 65.0 on generated shells. On generated shells, the largest change in the total effect was −0.172, for couples with a longer night.

Some changes do not follow the change in demand. For example, both a shorter and a longer night reduced the total effect for couples. Every schedule was solved in a new time-limited search, so the table mixes the effect of demand with search variation, especially for couples. The changes should not be read as effects of the schedule alone.

**Table Q.** Capacity under changed schedules, on 80 observed and 20 generated dwellings with equal weights. S2 − S0 is the mean total effect in FCI, and the next column is its change from the reference schedule, also in FCI. In reference rows, the last three columns give the share of adequate layouts (FCI ≥ 0.95). In all other rows, they give the change in that share in percentage points. The reference is the repeated search with the production seed and time limit, not the original production run.

| Sample | Household | Schedule | S2 − S0 | Change in S2 − S0 | S0 | S1 | S2 |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| Observed | Commuter | Reference | 0.0188 | — | 58.8% | 68.8% | 71.2% |
| Observed | Commuter | Night × 0.75 | 0.0209 | 0.0021 | −11.3 | −7.5 | −10.0 |
| Observed | Commuter | Night × 1.25 | 0.0253 | 0.0065 | −7.5 | 0.0 | −2.5 |
| Observed | Commuter | Work weight 0 | 0.0167 | −0.0021 | −1.3 | −2.5 | −5.0 |
| Observed | Commuter | Work weight 0.6 | 0.0253 | 0.0065 | −16.3 | −6.2 | −8.8 |
| Observed | Commuter | Work weight 1 | 0.0268 | 0.0080 | 0.0 | +3.7 | +1.2 |
| Observed | Commuter | Storage × 0.5 | 0.0227 | 0.0039 | +2.5 | +3.7 | +1.2 |
| Observed | Commuter | Storage × 1.5 | 0.0233 | 0.0046 | −6.2 | −3.7 | −3.7 |
| Observed | Commuter | No evening demand | 0.0121 | −0.0067 | +11.2 | +11.3 | +8.8 |
| Observed | Remote worker | Reference | 0.0370 | — | 43.8% | 66.2% | 66.2% |
| Observed | Remote worker | Night × 0.75 | 0.0312 | −0.0058 | +2.5 | −2.5 | −2.5 |
| Observed | Remote worker | Night × 1.25 | 0.0339 | −0.0031 | +8.8 | +8.8 | +8.8 |
| Observed | Remote worker | Storage × 0.5 | 0.0322 | −0.0048 | +5.0 | 0.0 | 0.0 |
| Observed | Remote worker | Storage × 1.5 | 0.0372 | 0.0002 | −5.0 | −1.2 | −1.2 |
| Observed | Remote worker | No evening demand | 0.0172 | −0.0198 | +27.5 | +13.8 | +13.8 |
| Observed | Couple | Reference | 0.1531 | — | 28.7% | 62.5% | 82.5% |
| Observed | Couple | Night × 0.75 | 0.1122 | −0.0409 | +1.3 | 0.0 | −7.5 |
| Observed | Couple | Night × 1.25 | 0.1091 | −0.0440 | +6.2 | +3.7 | +3.8 |
| Observed | Couple | Guest days 0 | 0.1411 | −0.0119 | +3.8 | +10.0 | +1.3 |
| Observed | Couple | Guest days 0.286 | 0.1461 | −0.0069 | +5.0 | +3.7 | +2.5 |
| Observed | Couple | Storage × 0.5 | 0.1429 | −0.0101 | +3.8 | +1.2 | +3.8 |
| Observed | Couple | Storage × 1.5 | 0.1338 | −0.0193 | −10.0 | −41.2 | −47.5 |
| Observed | Couple | No evening demand | 0.1384 | −0.0146 | +2.5 | +7.5 | +6.2 |
| Observed | Parent and child | Reference | 0.0571 | — | 45.0% | 70.0% | 76.2% |
| Observed | Parent and child | Night × 0.75 | 0.0672 | 0.0100 | −3.8 | −1.2 | −5.0 |
| Observed | Parent and child | Night × 1.25 | 0.0762 | 0.0190 | −8.8 | +3.8 | +1.3 |
| Observed | Parent and child | Storage × 0.5 | 0.0655 | 0.0083 | −6.2 | +2.5 | −2.5 |
| Observed | Parent and child | Storage × 1.5 | 0.0607 | 0.0036 | −2.5 | −2.5 | −7.5 |
| Observed | Parent and child | No evening demand | 0.0406 | −0.0165 | +7.5 | 0.0 | −5.0 |
| Generated | Commuter | Reference | 0.0053 | — | 25.0% | 30.0% | 30.0% |
| Generated | Commuter | Night × 0.75 | 0.0115 | 0.0062 | −5.0 | 0.0 | 0.0 |
| Generated | Commuter | Night × 1.25 | 0.0000 | −0.0053 | +10.0 | +5.0 | +5.0 |
| Generated | Commuter | Work weight 0 | 0.0000 | −0.0053 | −5.0 | −10.0 | −10.0 |
| Generated | Commuter | Work weight 0.6 | 0.0146 | 0.0094 | −10.0 | 0.0 | 0.0 |
| Generated | Commuter | Work weight 1 | 0.0071 | 0.0019 | 0.0 | 0.0 | 0.0 |
| Generated | Commuter | Storage × 0.5 | 0.0024 | −0.0029 | +10.0 | +5.0 | +5.0 |
| Generated | Commuter | Storage × 1.5 | 0.0086 | 0.0033 | +5.0 | +5.0 | +5.0 |
| Generated | Commuter | No evening demand | 0.0139 | 0.0086 | 0.0 | +10.0 | +10.0 |
| Generated | Remote worker | Reference | 0.0212 | — | 15.0% | 25.0% | 25.0% |
| Generated | Remote worker | Night × 0.75 | 0.0187 | −0.0024 | +10.0 | +5.0 | +5.0 |
| Generated | Remote worker | Night × 1.25 | 0.0125 | −0.0087 | +15.0 | +5.0 | +5.0 |
| Generated | Remote worker | Storage × 0.5 | 0.0154 | −0.0058 | +10.0 | +5.0 | +5.0 |
| Generated | Remote worker | Storage × 1.5 | 0.0154 | −0.0058 | +10.0 | +5.0 | +5.0 |
| Generated | Remote worker | No evening demand | 0.0229 | 0.0018 | +10.0 | +5.0 | +5.0 |
| Generated | Couple | Reference | 0.4023 | — | 10.0% | 75.0% | 80.0% |
| Generated | Couple | Night × 0.75 | 0.3823 | −0.0200 | +5.0 | 0.0 | 0.0 |
| Generated | Couple | Night × 1.25 | 0.2305 | −0.1719 | +5.0 | 0.0 | 0.0 |
| Generated | Couple | Guest days 0 | 0.3990 | −0.0033 | +5.0 | 0.0 | 0.0 |
| Generated | Couple | Guest days 0.286 | 0.3787 | −0.0236 | +5.0 | 0.0 | 0.0 |
| Generated | Couple | Storage × 0.5 | 0.4110 | 0.0087 | 0.0 | −10.0 | −5.0 |
| Generated | Couple | Storage × 1.5 | 0.3898 | −0.0125 | −5.0 | −70.0 | −65.0 |
| Generated | Couple | No evening demand | 0.3757 | −0.0266 | +5.0 | −10.0 | 0.0 |
| Generated | Parent and child | Reference | 0.0661 | — | 50.0% | 65.0% | 75.0% |
| Generated | Parent and child | Night × 0.75 | 0.0535 | −0.0126 | −15.0 | +5.0 | −5.0 |
| Generated | Parent and child | Night × 1.25 | 0.0745 | 0.0084 | −10.0 | 0.0 | 0.0 |
| Generated | Parent and child | Storage × 0.5 | 0.0387 | −0.0274 | +15.0 | +15.0 | +10.0 |
| Generated | Parent and child | Storage × 1.5 | 0.0407 | −0.0254 | −5.0 | 0.0 | 0.0 |
| Generated | Parent and child | No evening demand | 0.0278 | −0.0383 | +10.0 | +5.0 | −5.0 |

### 7.15. Within-dwelling scaling (Sections 3.9 and 4.3)

We drew 60 couple and 60 parent-and-child pairs at random from the observed pairs with an identified positive gain. Each plan was enlarged uniformly in both directions, so that its area rose by 2, 4 and up to 20 m². At each step we searched for a static layout at production settings. The first area whose static score reached the dwelling's own switched production score was then narrowed by bisection to within 0.25 m². We report the upper end of that range. Pairs without a match at 20 m² are counted as unmatched and are not assigned a value of 20 m².

Static furniture matched the switched score in 40 of 60 couple plans and 55 of 60 parent-and-child plans (Table R; Figure S8). The other 20 and 5 plans had no match up to 20 m² of added area. All 40 matched couple plans come from Swiss Dwellings. Among matched plans, the index ranked the added areas only moderately for couples (Spearman ρ = 0.475) and weakly for the parent and child (0.241). The median difference, index minus added area, was −1.00 m² for both. Individual differences were much larger, with mean absolute errors of 3.49 and 4.89 m². Only 16 of 40 and 17 of 55 matched plans lay within 2 m².

These statistics describe matched plans only and would look worse if the unmatched plans could be included. The target is the switched score of the original run, whereas the enlarged plans were solved in the later runs. A match also depends on a time-limited search, so the added area is not a proven minimum. The index can compare groups on a common curve, but it does not predict the area that a single plan would need.

**Table R.** Curve-referenced gain compared with the area added to the same plan. The index is the equivalent-area gain, and the increment is the smallest added area at which the search found a static layout that matched the switched score. The median difference is index minus increment. Every column after "No match" uses matched plans only. "Within 2 m²" is a number of plans.

| Household | Matched | No match | Spearman ρ | Median index (m²) | Median increment (m²) | Median difference (m²) | Mean absolute error (m²) | Within 2 m² |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Couple | 40 | 20 | 0.475 | 6.30 | 6.62 | −1.00 | 3.49 | 16 |
| Parent and child | 55 | 5 | 0.241 | 5.00 | 5.75 | −1.00 | 4.89 | 17 |

### 7.16. Plans recovered by widening the entrance (Sections 4.1 and 7.2)

The five plans that passed the screen after their entrance was widened (Section 7.2) were solved for all four households and three strategies at production settings.

Table S gives the results. Between 2 and 4 of the five plans had adequate layouts, depending on household and strategy. We report their effect in two ways. Among plans that could be scored, adding the five to the 2,109 retained plans changed the adequate share by at most 0.12 percentage points. Among all 2,232 screened plans, counting only the other 118 as failures raised the lower bound by 0.09 to 0.18 percentage points in the 12 combinations.

The entrance was changed in 63 of the 123 excluded plans, and only five of them passed. We cannot tell how many of the other failures reflect real restrictions and how many reflect the way the plans were drawn. The check therefore narrows the possible bias very little and does not rule it out.

**Table S.** Effect of the five recovered plans on the share of adequate layouts (FCI ≥ 0.95). "Retained" covers the 2,109 observed plans of the main analysis, and "with repair (2,114)" adds the five. "All fail" counts all 123 excluded plans as inadequate among the 2,232 screened plans, and "with repair (2,232)" counts only the 118 that were not recovered as inadequate.

| Household | Strategy | Mean FCI of 5 | Adequate of 5 | Retained (2,109) | With repair (2,114) | All fail (2,232) | With repair (2,232) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Commuter | S0 | 0.949 | 3 | 92.8% | 92.8% | 87.7% | 87.9% |
| Commuter | S1 | 0.969 | 4 | 97.7% | 97.7% | 92.3% | 92.5% |
| Commuter | S2 | 0.979 | 4 | 97.8% | 97.8% | 92.4% | 92.6% |
| Remote worker | S0 | 0.923 | 2 | 89.9% | 89.7% | 84.9% | 85.0% |
| Remote worker | S1 | 0.985 | 4 | 97.2% | 97.2% | 91.8% | 92.0% |
| Remote worker | S2 | 0.985 | 4 | 97.3% | 97.3% | 91.9% | 92.1% |
| Couple | S0 | 0.827 | 2 | 83.2% | 83.1% | 78.6% | 78.7% |
| Couple | S1 | 0.913 | 3 | 89.4% | 89.4% | 84.5% | 84.6% |
| Couple | S2 | 0.922 | 4 | 94.4% | 94.4% | 89.2% | 89.4% |
| Parent and child | S0 | 0.840 | 2 | 75.3% | 75.3% | 71.2% | 71.3% |
| Parent and child | S1 | 0.898 | 3 | 91.1% | 91.0% | 86.1% | 86.2% |
| Parent and child | S2 | 0.898 | 3 | 91.7% | 91.6% | 86.6% | 86.8% |

### 7.17. Marked variants and similar plans in ResPlan (Sections 3.2, 3.10 and 4.1)

We repeated the main comparisons on observed plans without the five plans that the provider of ResPlan marks as geometric variants (Section 1). They were not replaced, which left 2,104 plans. This check was added after the main results were known, and the main analysis keeps all 2,109 plans. None of the seven eligible marked plans was among the plans drawn for the revision runs or the 96 layouts in Section 7.8. The 200 re-solved plans are therefore the same, and only their weights were recalculated from the remaining plans.

- **Mean contrasts.** None of the 12 contrasts changed by more than 0.00007. The total effects, with intervals that combine clusters and seeds, were 0.0087 [0.0069, 0.0105] for the single commuter, 0.0108 [0.0088, 0.0128] for the single remote worker, 0.0242 [0.0186, 0.0302] for couples and 0.0289 [0.0258, 0.0318] for the parent and child.
- **Decisions.** No contrast changed its decision under the search criterion, with either type of interval. The Holm-adjusted p value stayed at about 0.002 for each of the four total effects.
- **Area measures.** The median equivalent-area gain across all plans remained zero for every household. The medians among identified positive gains remained 1.33 m² for the single remote worker, 6.21 m² for couples and 5.00 m² for the parent and child; the single commuter has none. The same minimum adequate areas were supported at the 0.95 threshold. Their values changed by less than 0.04 m².

The comparison with a bedroom criterion was less stable (Section 7.11). Leaving out the five marked plans does not remove near duplicates or plans from the same development, which ResPlan does not identify.

We therefore also grouped plans by geometric similarity. The rules were set after the main results were known, but before comparing plans for this check. The check keeps all 873 retained ResPlan plans, including the five marked variants. The similarity threshold and the use of rotations and reflections follow the ResPlan paper (version 2, p. 10) [@abouagour2025resplan]. The raster method is our own, so the groups are not labels from the provider. Each plan was centered in a square at its original aspect ratio and scaled to fill it. We drew 14 types of labeled geometry, such as walls, doors and bedrooms, as separate layers and marked every cell whose center was covered. For each of the 380,628 pairs, we calculated the share of marked cells that agreed in position and label, as intersection over union. We took the highest value over the eight rotations and reflections. Pairs with a value of at least 0.90 were linked, and linked plans formed one group.

At 128 × 128 cells there were 34 links, and at 64 × 64 cells there were 35. Both versions gave 841 groups, with 61 plans in 29 groups of two or more. The members were not exactly the same. Two of the five marked variants were linked in each version. The provider marks variants but does not say which original each one comes from, and the originals may not be among the 873 plans. The share of related plans that the method misses can therefore not be estimated. We then repeated the 2,000 draws that combine clusters and seeds. Whole groups were resampled in ResPlan and building sites in Swiss Dwellings, as before. None of the 12 contrasts on observed plans changed its decision in this cluster check. The Holm-adjusted p value stayed at about 0.002 for each of the four total effects, and no interval endpoint moved by more than 0.00044. The main results and those without the five variants were not replaced.

The same groups could not support the bedroom comparison within area bands. Here we drew whole groups first and then divided the plans by bedspaces, with the original weights of the area bands. An interval required both sides to be present in every band in at least 1,600 of 2,000 draws. This held in only 1,360 draws at 128 cells and 1,341 at 64 cells. It held in only 1,353 when single plans were drawn in the same way, so the small bands are the main reason and not the grouping. We therefore report no adjusted interval from this check. Neither this check nor the omission of the marked variants shows that the adjusted intervals in Section 7.11 are robust. The comparisons without adjustment for area could still be estimated in all draws.

Similar geometry does not show that two plans come from the same address or development, and other repeated listings may remain. The result files are in S1 Dataset, including the links and counts, from which the groups and intervals can be recalculated. Measuring the similarities again requires the same version of the ResPlan archive (Section 8).

## 8. Data sources and terms of use

Swiss Dwellings v3.0.0 (https://doi.org/10.5281/zenodo.7788422), ResPlan (https://github.com/m-agour/ResPlan) and the Amazon Berkeley Objects listings (https://amazon-berkeley-objects.s3.amazonaws.com/index.html) are distributed under CC BY 4.0. The ResPlan grant covers the derived annotations and data that its authors can license, not the original images from property websites, and its code is under the MIT license. The version of ResPlan we checked, including its archive and the file that marks the geometric variants (`split.json`), is at https://github.com/m-agour/ResPlan/tree/e2b78fe069aee1ab1e1828a612743f308e3c32a7. We normalized geometry, screened and deduplicated plans, computed scores and summarized listing dimensions; these derivatives carry the same attribution requirements. Hong Kong census tables come from the Census and Statistics Department through DATA.GOV.HK, whose terms of use apply (https://data.gov.hk/en/terms-and-conditions). S1 Dataset contains no raw floor plans, property-website images or product images. Our code is released under the MIT license and our derived tables under CC BY 4.0 to the extent of our rights. Both are in S1 Dataset, and the full study code is in the project repository (https://github.com/Casey-sketch-cyber/research/tree/5099ad1d619d35eafec913fda651f3dc67dc414d). The code there produces the generated shells and Hong Kong model units from the specifications in Sections 1 and 6.5.

The README in S1 Dataset lists the required packages and commands. After installation, `python reproduce.py --out reproduced --cores 4` recomputes the reference curves and numerical results from case-level records. It writes Tables 6–10, the analysis tables in this text, Tables S1–S4, Figures 1–7 and Figures S1–S8. This step does not need the source plans or any file from outside S1 Dataset.

For Figure 3 and Figure S2, S1 Dataset includes 20 print-size views, 6 for Figure 3 and 14 for Figure S2. They were resized from the original Blender renders with a Lanczos filter. The code checks them and assembles the two figures; it does not run Blender again. The original renders of 2,400 × 1,800 pixels are in the repository folder `results/renders3d`. The optional `--views` setting rebuilds the print-size views from them. Repeating the optimization requires the public source plans.

We rebuilt the corpus from the two public source archives separately on two systems. Each rebuild was compared with our stored corpus of 64,340 records. Both used the same configuration and conversion code, with NumPy 2.2.6, pandas 3.1.2, Shapely 2.2.0 and GEOS 3.14.1. The Linux system ran Python 3.12.3 and the Windows system Python 3.12.10.

- **Linux.** All 64,340 records matched the stored ones in every compared field.
- **Windows.** 64,334 of 64,340 records matched. The six that differed were all Swiss Dwellings records. Four differed in net internal area, and all four had already been excluded. The other two differed in the geometry fingerprint. One of these two was in the selected sample. It passed the walkability screen and was not drawn for the timed reruns. None of the six changed its selection or exclusion status.

The two systems differed in operating system, Python version and underlying software builds at the same time. We therefore do not attribute the six differences to any single condition. Some stored records have no geometry fingerprint. For these, a match covers the other fields only and is not evidence of identical geometry.

On each system, we then rasterized the 2,742 selected dwellings from that system's own rebuild and repeated the walkability screen. The raster plans and the screening results matched the stored ones for all 2,742 dwellings on each system (1,348 from Swiss Dwellings, 884 from ResPlan and 510 generated shells). The same 112, 11 and 0 plans failed. This includes the dwelling with a different fingerprint under Windows. The result holds at the 0.10 m resolution of the study and not for finer grids. These are two separate comparisons with the stored corpus. They do not show that the two rebuilds are identical bit for bit.

Two further checks used the stored corpus and the Windows rebuild. All 2,742 selected dwellings in the stored corpus agreed with the frozen identifiers, areas and geometry fingerprints and repeated their screening result. The study scripts also reproduced, from the Windows rebuild alone, the full list of 7,440 planned runs for the revision analyses. This confirms the inputs and the allocation of runs. It is not a repeat of the optimization and does not show that repeated searches return the same FCI.