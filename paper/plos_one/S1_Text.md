# S1 Text. Geometry, scoring and sensitivity analyses

## 1. Floor-plan cleaning, deduplication, generated shells, and walkability screening

We normalized each raw floor plan to metric coordinates, closed minor vectorization gaps up to 0.15 m, rotated each plan to align with its dominant wall axis, and removed duplicate geometries within each source using normalized geometry hashes while retaining building-site identifiers. In Swiss Dwellings v3.0.0 (D1) [@standfest2022swiss], this screening yielded 2,327 unique eligible compact dwellings from 46,830 raw records. In ResPlan (D2) [@abouagour2025resplan], it yielded 884 unique eligible compact dwellings from 17,000 raw records, retaining the corpus metric scale calibration.

For Swiss Dwellings (D1), we drew a stratified sample across 2 m² net internal area (NIA) bins and room counts, capped at 5 units per building site ($n = 1,348$ selected). For ResPlan (D2), we retained all 884 eligible units. Because neither observed repository contained eligible plans smaller than 16.75 m² NIA, we built 510 controlled generated shells (D3) by crossing 17 target areas (8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20, 22, 25, 28, 32, 36, and 40 m² NIA) with five aspect ratios (1.0, 1.5, 2.0, 2.5, and 3.0), three entrance positions (short-wall center, short-wall corner, and long-wall corner), and two window positions (opposite short wall and long wall). Every generated shell contains a fixed $1.20 \times 1.50\text{ m}$ corner toilet pod and a $1.20 \times 0.60\text{ m}$ wall kitchenette near the entrance, with a 2.50 m ceiling height.

Before placing any furniture, we rasterized all 2,742 selected plans onto a 0.10 m grid and applied a predeclared empty-geometry walkability screen. To pass, an unfurnished dwelling had to provide continuous 0.60 m walkable access from the entrance to every fixed-service target and leave at least half of its furnishable cells either inside the 0.60 m walking region or reachable within an additional 0.60 m across unobstructed cells without crossing walls or diagonal corners. Exactly 123 observed plans failed this screen—112 in Swiss Dwellings (D1) and 11 in ResPlan (D2), potentially because of genuine restrictions or vectorization—and were excluded. The final evaluable corpus therefore comprises 2,619 dwellings: 1,236 in D1 (NIA 16.75–50.00 m², median 40.47 m²), 873 in D2 (NIA 25.56–49.96 m², median 45.48 m²; 2,109 observed plans total), and 510 in D3 (NIA 8.00–40.00 m², median 16.00 m²; Table 1). Whenever no furniture item could fit legally inside an evaluable dwelling, we kept its validated empty layout with $\text{FCI} = 0$ (94 layouts across the primary experiment) to avoid survivor bias in ultra-small footprints.

## 2. Furniture library parameters and clearance rules

The audited furniture library contains nine static item types (single bed, double bed, wardrobe, shelving, desk, two-person dining table, four-person dining table, two-seat sofa, and armchair) and seven two-state transformable item types (single wall bed, double wall bed, wall bed over sofa, sofa bed, drop-leaf table, fold-down desk, and extendable dining table). Each item state specifies a rigid rectangular body footprint (width along the wall by depth into the room), directional operating clearance strips (front, back, left, and right), wall-backing rules, height class (tall items may not back onto window segments), storage capacity units (1.0 for a standard wardrobe, 0.5 for shelving), per-dwelling maximum instance counts, and per-transition effort weights.

Maximum instance counts are capped at 2 for single beds, single wall beds, wardrobes, shelving, armchairs, and desks—allowing two-sleeper households to place two single beds or two single wall beds—and at 1 for all other item types. Per-transition effort weights are 0.2 for fold-down desks and drop-leaf tables, 0.3 for extendable tables, 1.0 for single and double wall beds, 1.2 for wall beds over sofas, and 1.5 for sofa beds. Catalogue dimensions were audited against 43,002 usable product dimension triples extracted from 147,702 Amazon Berkeley Objects (ABO) listings (D4) [@collins2022abo]. Furniture bodies may never overlap walls, fixed wet services, door-swing keep-out squares (width $\times$ width on the room side, or both sides where swing direction is ambiguous), or other active furniture bodies. Clearance zones may overlap walkable floor space and other items' clearances, but never another active item's body.

## 3. Candidate generation and CP-SAT solver configuration

For every dwelling, we generated candidate anchor poses across the four orthogonal orientations ($0^\circ, 90^\circ, 180^\circ, 270^\circ$) on the 0.10 m collision grid, discarding poses whose bodies, clearances, wall-backing strips, or tall-item window rules violated empty-shell boundaries. In the accepted production configuration, dwellings with $\text{NIA} \le 20\text{ m}^2$ used a 0.10 m candidate anchor stride and a 120 s wall-clock solver cap per strategy run. Dwellings with $\text{NIA} > 20\text{ m}^2$ used a 0.20 m candidate anchor stride (while retaining the 0.10 m collision and walkability raster) and a 30 s wall-clock cap.

We formulated each dwelling–household–strategy instance as a constraint-programming model in the CP-SAT (constraint programming–Boolean satisfiability) solver of Google OR-Tools [@perron2023cpsat] using boolean variables for pose selection, per-slot state selection, and slot-demand assignment, subject to pairwise body–body and body–clearance conflict constraints. The solver maximized a lexicographic-style weighted objective that prioritized served weighted activity-hours (weight 1000.0), penalized cyclic transformation burden (weight $-1.0$), and added a minor tie-breaking preference for window proximity (weight 0.01).

To test continuous walkable access without encoding full grid-flow variables upfront, each run started from a deterministic greedy feasible layout. For the one-position (S1) and switched (S2) strategies in the production pipeline, the solver could also warm-start from the revalidated preceding-strategy solution on the same dwelling and household, ensuring monotonic warm-start availability without relaxing validation. CP-SAT ran in rounds of up to 5.0 s (up to 30 lazy-constraint iterations). After each round, we tested each incumbent with the exact reachability check, added nogood cuts to exclude unreachable pose–state combinations when needed, and retained the highest-scoring validated incumbent.

## 4. Validator rasterization and 3D visual audit

The validator imports no solver constraint functions. It shares the raster representation, household definitions and scoring code. Using the raster, configuration and reported item coordinates $(x, y, \theta)$ plus slot states, it reconstructs outward-rounded 0.10 m raster masks for every furniture body, operating clearance strip, and wall-backing strip.

The validator computes walkable reachability by explicit disc erosion of diameter 0.60 m on unobstructed walkable cells, four-neighbor breadth-first search from the entrance extension, and matching disc dilation. Unreachable items receive zero service credit, and any structural boundary violation or loss of fixed-service access invalidates the layout. As a three-dimensional (3D) visual audit, we exported 10 validated scenes across five showcase dwellings to Blender 4.5.3 LTS (Cycles renderer), generated 30 orthographic stills ($2400 \times 1800\text{ px}$), and compared projected 3D mesh outlines against two-dimensional (2D) validator footprints across 17 placed furniture instances. The maximum Hausdorff outline discrepancy was 2.79 mm, well below the 20 mm tolerance.


## 5. Validation and solver stress tests

The fixture contained a reachable single bed. Detection counts were 4/4 for overlaps (0.1–0.9 m), 3/3 for clearance intrusions (0.1–0.5 m), 1/1 for an invalid state and 1/1 for an out-of-bounds placement. A disconnected bed lost service credit without invalidating the layout. Seven blocked or narrow openings failed. Both positive controls passed. Inward rounding makes widths from 0.55 through 0.59 m indistinguishable on the 0.10 m grid. These tests cannot establish real-world usability. No complete development rejection log was available.

In the 200-pair standalone benchmark, mean scores were 0.8675 for CP-SAT, 0.8612 for greedy placement and 0.9341 for annealing. These methods lacked the full production warm-start sequence. Annealing's advantage over standalone CP-SAT is evidence against assuming optimality.

The rerun sampled Swiss plans in the three bands starting at 20, 30 and 40 m², ResPlan in the latter two and shells in all four. We crossed seeds 20261105 and 20261106 with both time budgets. Last-search relative gaps are absolute bound minus objective differences divided by the larger of one and the absolute objective. They may describe a different incumbent from the validated layout. The sample was limited to recoverable geometries.

**Solver diagnostics.** AI-assisted scripts generated the tabulation.

|Strategy|Valid reruns|Optimal status|Available gaps|Median gap|
|---|---:|---:|---:|---:|
|S0|144|7.64%|79|0.0400|
|S1|144|4.86%|47|0.0245|
|S2|144|1.39%|16|0.0000|

## 6. Schedule checks

We changed night duration by ±25% and rescaled all durations to 24 hours. We set optional work weight to 0, 0.3, 0.6 or 1, guest frequency to 0, 0.143 or 0.286 and storage to half or 1.5 times baseline. A structural variant removed evening demands and their assignments. The schedules file records each change in credited service on the same arrangements.

**Older-adult exploratory scenario.** A 0.90 m path and 1.2 times baseline clearance applied. Of 189 cases per strategy, 104 passed validation. Failed cases contributed zero. AI-assisted scripts calculated the means.

|Strategy|Mean capacity|Mean burden|
|---|---:|---:|
|S0|0.4862|0|
|S1|0.4969|0|
|S2|0.4976|0.0127|

## 7. Curve support and uncertainty

We inverted at the first midpoint or interpolated area attaining each score. For a positive point estimate, the static score must exceed the left endpoint and the switched score must not exceed the right endpoint. Clipping a censored inverse to its support boundary gives a lower bound on the difference. Equal scores give zero. Lower bounds are distinct from sampling intervals.

The weighted pool-adjacent-violators algorithm uses bin counts. The smoothed version averages three adjacent fitted values with replicated endpoints. Logistic least squares weights the squared deviation from each median by bin size. It constrains the intercept to [−100, 100] and slope to [0, 10]. The last bin ends at 50 m².

**Bootstrap summaries.** AI-assisted scripts computed 95% percentile ranges from 1,000 dwelling draws. Refitting and reselecting measures variation of a changing descriptive subset. Resampling the original identified indices fixes both the curve and membership. Neither interval estimates individual space requirements.

|Schedule|Identified share interval|Refit median (m²)|Fixed median (m²)|
|---|---|---|---|
|H3|17.8–23.0%|4.29–10.00|5.82–7.26|
|H4|31.9–36.5%|4.00–8.00|5.00–6.00|

For adequacy we added leverage times one half minus fitted probability to each logistic residual. We tested the implementation on a separated two-group table against the half-cell correction described at https://doi.org/10.1002/sim.7273. The crossings file flags all unsupported differences. The scaling plot in S1 Dataset excludes unmatched plans. Its axes compare a continuous curve index with a coarse search over scaled plans.

## 8. Dimensional scoring and kit selection

To evaluate furniture sizing in ultra-compact dwellings, we defined a dimension-sensitive quality index ($\text{FCI}_q$) that weights served activities by piecewise-linear dimensional quality factors $q \in [0.60, 1.00]$ using the following dimensions:
- single wall-bed width: 0.80, 0.90, and 1.00 m ($q = 0.60, 0.85, 1.00$);
- double wall-bed width: 1.20, 1.40, and 1.50 m ($q = 0.60, 0.90, 1.00$);
- fold-down desk width: 0.80, 1.00, and 1.20 m ($q = 0.70, 0.90, 1.00$) and deployed depth: 0.45 and 0.55 m ($q = 0.80, 1.00$);
- drop-leaf table width: 0.70, 0.80, and 1.00 m ($q = 0.80, 0.90, 1.00$) and deployed depth: 0.60 and 0.75 m ($q = 0.85, 1.00$);
- wardrobe frontage: 0.60, 1.00, and 1.40 m (providing 0.6, 1.0, and 1.4 storage units).

Stowed depths and operating clearances stayed fixed as in the main catalogue. Identical quality curves applied to standard catalogue items and candidate kits, with adequacy defined at $\text{FCI}_q \ge 0.95$. We screened candidate kits for the single commuter and couple by successive halving and ranked them by mean $\text{FCI}_q$ (with TB breaking ties) on 30 frozen D3 training shells spanning 8–15 m², compared them against a per-shell bespoke upper bound (selecting the best tested kit vector separately per shell), transferred them to 15 held-out D3 shells (aspect ratio 2.5, long-wall-corner entrance) and 15 small observed plans ($\text{NIA} \le 20\text{ m}^2$), and verified them under matched additional 120 s warm-started S2 search alongside the catalogue.

Finally, we evaluated 390 Hong Kong model shells—30 matched aspect-ratio, entrance, and window templates at every integer NIA from 8 to 20 m²—for the single commuter, couple, and parent and child under standard strategies and selected kits using the shared $\text{FCI}_q \ge 0.95$ rule. Territory-wide census counts (108,202 subdivided units, 107,371 households, and 215,709 residents across 33,658 quarters) came from the Hong Kong 2021 Population Census. Because public tabulations omit the joint household-size-by-floor-area distribution, we report scenario results directly on the 390-shell template grid without territory-wide stock weighting.

The two width curves apply to different bed types. Wardrobe frontage changes quantity. Each non-storage service takes the minimum assigned quality. The aggregate penalty is FCI minus quality-weighted FCI. With fixed layouts we multiplied that loss by 0, 0.5, 1 or 1.5. For six dimension-specific penalties we also used unit multipliers, one-at-a-time changes of ±50% and 100 uniform Dirichlet draws scaled to sum to six. Saved scores lack the contribution of each dimension. Since each loss is nonnegative, the smallest and largest multipliers bound the weighted loss even when the limiting dimension changes. Thus the weight_bounds file gives conservative intervals for adequate shares. It cannot rank individual dimensions.

## 9. Sources, rights and reproducibility

Swiss Dwellings by Standfest et al. (https://zenodo.org/records/7788422) and the ResPlan data (https://github.com/m-agour/ResPlan/blob/main/LICENSE) use CC BY 4.0. ResPlan code uses MIT. The ResPlan grant is limited to the rights its authors control. Amazon Berkeley Objects listings (https://amazon-berkeley-objects.s3.amazonaws.com/index.html) use CC BY 4.0. We normalized geometry, screened and deduplicated plans, computed scores and summarized listing dimensions. Attribution and license terms apply to derivatives (https://creativecommons.org/licenses/by/4.0/). The Hong Kong Census and Statistics Department provided census context through DATA.GOV.HK. Intellectual property remains with the Government and relevant organizations. See https://data.gov.hk/en/terms-and-conditions. No raw floor-plan collections or product images are redistributed in S1 Dataset.

Extract S1 Dataset to an empty directory. Run python 17_r1_display.py --config . --out rebuilt with pandas, NumPy, tabulate, Matplotlib and Pillow. This regenerates the main paired-effect and agreement tables and Figs 3–6 from summary data. The archive also includes trial scores, censored matches, size strata and the data underlying the scenario curves. Rerunning the original optimization requires the source data and code.
