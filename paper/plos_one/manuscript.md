# Evaluating transformable furniture in compact housing: Schedule-aware equivalent floor area and implications for minimum space standards

**Short title:** Transformable furniture in compact housing

Feng He ¹, Dan Zhang ² and Zhantu Liang ³,*

¹ Faculty of Art and Design, Guangxi Polytechnic University, Nanning, Guangxi, China
² School of Art and Design, Guangzhou Polytechnic University, Guangzhou, Guangdong, China
³ Institute of Ultrasonic Technology, Shenzhen Polytechnic University, Shenzhen, Guangdong, China
\* Corresponding author. E-mail: liangzhantu@szpu.edu.cn (ZL)

## Abstract

Many cities regulate compact homes mainly by floor area, and transformable furniture such as wall beds and fold-down tables is widely promoted as a way to make small homes work. Yet existing area rules, single-room studies and layout generators cannot show how much floor area such furniture actually saves, or for whom. We furnished 2619 compact floor plans for four household types under three strategies: conventional static furniture, transformable furniture left in one position, and transformable furniture switched between day and night. For each case, constraint optimization found the best arrangement and an independent geometric check confirmed that it fits (31,428 verified layouts). We then expressed the benefit as equivalent floor area: how much larger a home with static furniture would need to be to work equally well. Most observed plans already served every scheduled activity with static furniture (61.0%–90.8%, depending on household type). Gains concentrated in two-person households in homes of intermediate size: where transformable furniture helped, the median gain was 6.21 m² for couples and 5.00 m² for parent-and-child households. For couples, both the furniture's compact form and daily switching mattered; for a parent and child, compact form did most of the work. With day–night switching, a 45 m² two-person benchmark proposed in housing research disagreed with our layout-based adequacy check in about half of observed two-person cases. Most disagreements involved homes smaller than 45 m² whose layouts still met the modeled daily needs. In Hong Kong model units, daily switching alone was worth 2.24 m² for couples. Transformable furniture therefore helps, but only for certain households and home sizes. This supports adding performance-based checks to floor-area rules and matching furniture dimensions to home size.

## 1. Introduction

Homes in dense cities are getting smaller, yet most housing rules still judge them by floor area alone. Hong Kong's Basic Housing Units Ordinance, for example, sets a minimum internal floor area of 8 m² for subdivided units, with most provisions in force from 1 March 2026 [@hksar2025basic]. Housing scholars writing on human flourishing propose much larger minimums: 30, 45 and 60 m² for one-, two- and three-person households [@ulrich2025minimum]. How much space a household needs also matters for the climate. In dense cities, using existing residential space more efficiently can cut more operational and embodied carbon than envelope retrofits in many buildings [@weber2024hypergraph]. Under this double pressure of affordability and decarbonization, architects and developers widely promote transformable furniture, such as wall beds, fold-down desks and drop-leaf tables, as a way to fit more living into the same floor area [@goessler2023adaptive; @daglio2023housing].

Yet no current method can say how much floor area this furniture actually saves. Area-only rules count square meters of net internal area (NIA). They do not test whether a bed, a table, storage and a clear walking path fit into a particular plan, and floor-plan studies show that area alone is an incomplete guide to how usable a home is [@ozer2022dwelling]. Functional space standards and layout audits go further and check rooms against furniture lists and dimensional rules [@pedro2009dwellings; @qaradaghi2022area; @freimane2022riga; @rakhmatillaeva2025spatial; @ulrich2025minimum]. But they assume static furniture in fixed, hand-drawn arrangements, and they ignore how a household shares space at different times of day. They therefore cannot assess furniture that changes state, let alone express its value in floor area.

Design studies of transformable interiors report large benefits, but only room by room. Prototype analyses, ergonomic models and user surveys report roughly 60% more free activity area in a 12 m² bedroom when a wall bed folds up [@bu2026compact], more open floor area in a modeled 35 m² apartment [@elmurodov2026efficiency], reduced room depth within ergonomic action zones [@zeng2026sbf], and flexibility valued by residents of compact homes [@ashkevari2023flexibility; @daglio2023housing]. These studies examine single rooms or case studies chosen by designers. Their results therefore mix the capability of the furniture with the skill of whoever drew the layout. Nor can they show, across a housing stock, where transformation relieves a real shortage of space, where static furniture already suffices, and where a room is too tight for transformation to work at all.

Computational layout methods place furniture automatically, but they do not measure the floor area it saves. Existing methods generate static or ergonomics-guided residential scenes [@merrell2011furniture; @yu2011makeithome; @sun2025layoutvlm; @li2026homeworld; @nieciecki2026comfortable; @xiang2026colayout] or design reconfigurable furniture and its transitions between states [@garg2016reconfigurables; @xiong2021motion; @fu2024magic; @liu2025diff; @zhang2025sceneexplorer; @xiong2026mafc]. Yet none ties furniture states to a household's 24-hour schedule, guarantees free clearances and a walkable route from the entrance at every time of day, and converts the result into floor area across thousands of plans. Across standards, design studies and layout tools, the root cause is the same. No existing method combines who uses a home and when, which furniture can change state in place, and whether every scheduled arrangement physically fits and can be reached, and none reports the answer in square meters, the unit of housing policy.

We address this gap by comparing each home with itself under three furniture strategies (Figure 1). The static strategy (S0) allows only conventional furniture. The one-position strategy (S1) adds transformable furniture, but each piece stays in a single state all day. The switched strategy (S2) keeps transformable furniture in place but lets it change state between times of day, for example a bed that folds away in the morning. Constraint optimization gives each strategy its best arrangement in the same home, so differences reflect the furniture rather than the designer. An independent geometric check then confirms that, at every time of day, nothing overlaps, operating clearances are free, and a walkable route at least 0.60 m wide reaches the items in use. From each verified layout we compute a functional capacity index (FCI): the share of the household's scheduled activity-hours that the layout can serve. We then translate the difference between the switched and static strategies into floor area. The equivalent-area gain is how much larger the home would need to be, with static furniture, to work as well. The minimum adequate area is the floor area at which half of homes serve at least 95% of their schedule. Comparing S1 with S0 isolates the effect of the furniture's compact form, and comparing S2 with S1 isolates the effect of switching over time.

We apply this framework to 2619 compact homes (2109 observed plans and 510 generated shells, which are simple model dwellings of controlled size and shape) and four household types, giving 31,428 verified layouts. We ask three questions:

- **RQ1:** How much floor area does transformable furniture save compared with the best static layout, for which households and home sizes, and how much of the saving comes from compact form rather than daily switching?
- **RQ2:** How well do fixed floor-area thresholds identify homes that work, when homes of the same size differ in layout?
- **RQ3:** In Hong Kong's smallest homes (8–20 m²), how do minimum-area rules, daily switching and furniture dimensions interact?

The study makes three contributions. First, it provides a measure of how well a home serves its household's daily schedule, checked independently and expressed in square meters. Second, it shows across thousands of plans where transformable furniture saves space, why the smallest and the largest compact homes gain little, and how single-room claims relate to whole homes. Third, it tests area-only housing standards and, in a Hong Kong scenario, shows that furniture dimensions should be chosen to suit the floor-area band.

## 2. Materials and Methods

### 2.1. Overview of the Framework

We compare each compact home with itself under three nested furniture strategies: the static strategy (S0), the one-position strategy (S1), and the switched strategy (S2) (Figure 1). For each dwelling and household, constraint optimization finds the best layout under each strategy. An independent validator then verifies every layout for collisions, operating clearances, and walkable access. This within-dwelling design isolates furniture capability from manual layout drawing.

The workflow proceeds in clear, modular stages. First, we normalize floor plans, measure net internal area (NIA), and screen unfurnished plans for walkability (Section 2.2). Next, we define four 24-hour household schedules (Section 2.3) and an audited catalogue of static and two-state transformable furniture (Section 2.4). We then optimize layouts with constraint programming (Section 2.5), verify every layout with independent code (Section 2.6), and score functional capacity (FCI) and daily transformation burden (TB) (Section 2.7). Finally, we translate capacity differences into equivalent-area gain ($\Delta\text{EA}$) and minimum adequate area ($A_{\min}$) (Section 2.8), run five validation and application analyses (Section 2.9), and compute paired bootstrap intervals (Section 2.10). Software versions and public code appear in Section 2.11, and full technical settings appear in S1 Text.

**Figure 1.** A schedule-aware, verified framework for translating furniture into floor area. (A) Inputs: 2619 compact homes (8–50 m² net internal area, NIA), four household schedules, and a furniture library of static and two-state transformable items (⇄). (B) The same 18 m² couple home under three strategies across night, workday, and dinner slots: static (S0), form only (S1), and form + time (S2). In S2, the double wall bed is deployed at night and stowed (hatched) by day. (C) A constraint programming–Boolean satisfiability (CP-SAT) optimizer finds the best layout per strategy, and an independent validator checks non-overlap, free clearances, and walkable access of at least 0.6 m, yielding 31,428 verified layouts. (D) The functional capacity index (FCI) measures the share of scheduled activity-hours served. Mapping paired S0 and S2 scores onto the static reference curve gives equivalent-area gain ($\Delta\text{EA}$), while capacity gain splits into form ($\text{S1} - \text{S0}$) and time ($\text{S2} - \text{S1}$) effects.

### 2.2. Dwelling Corpus and Net Internal Area

Comparing housing rules across different datasets requires one consistent definition of interior floor area. We gathered compact dwellings between 8 and 50 m² of NIA from two public repositories of observed plans: Swiss Dwellings v3.0.0 (D1) [@standfest2022swiss] and ResPlan (D2) [@abouagour2025resplan]. Neither repository contained eligible plans below 16.75 m² NIA. We therefore added 510 generated shells (D3), which are simple model dwellings of controlled size and shape spanning 8–40 m² NIA (Table 1; Figure S1).

We define NIA as the sum of four interior zone types: furnishable living rooms and bedrooms, storage rooms, walkable circulation and kitchen zones, and fixed wet-service rooms such as bathrooms. Structural walls, balconies, shafts, staircases, basements, and exterior areas are excluded. Every eligible dwelling had to be residential and include at least one habitable room, an entrance door, a window, sanitary provision, and kitchen provision. Cleaning, deduplication, site-capped sampling, and generated-shell specifications are detailed in S1 Text.

Before placing furniture, we rasterized all 2742 selected plans onto a 0.10 m grid and tested whether each empty plan was walkable. A plan passed only if a 0.60 m path connected the entrance to every fixed service and reached most of the furnishable floor area (S1 Text). Exactly 123 observed plans failed this unfurnished screen because of narrow or oblique doorway vectorizations and were excluded. The final corpus contains 2619 evaluable dwellings: 2109 observed plans (1236 in Swiss Dwellings and 873 in ResPlan) and 510 generated shells (Table 1; Figure S1). We evaluate observed plans and generated shells separately in the main analysis, and we retain valid empty layouts ($\text{FCI} = 0$) whenever no furniture fits to prevent survivor bias (S1 Text).

**Table 1.** Datasets and analysis coverage. Summary of floor-plan, product-dimension, and census sources, showing raw record counts, unique eligible compact residential plans (8–50 m² net internal area, NIA), units selected for the primary experiment, evaluable units passing the predeclared 0.10 m empty-geometry walkability screen, and NIA range statistics.

| ID | Dataset | Raw records | Unique eligible | Selected | Evaluable | NIA min / median / max (m²) | Role in study |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- | :--- |
| D1 | Swiss Dwellings | 46,830 | 2327 | 1348 | 1236 | 16.75 / 40.47 / 50.00 | Observed floor plans (normalized) |
| D2 | ResPlan | 17,000 | 884 | 884 | 873 | 25.56 / 45.48 / 49.96 | Observed floor plans (normalized) |
| D3 | Generated shells | 510 | 510 | 510 | 510 | 8.00 / 16.00 / 40.00 | Controlled parametric shell grid |
| D4 | Amazon Berkeley Objects | 147,702 | — | — | — | — | Furniture dimension audit (43,002 usable triples) |
| D5 | American Time Use Survey | — | — | — | — | — | Optional schedule calibration (omitted) |
| D6 | Hong Kong 2021 Census | 108,202 | — | — | — | — | Territory context (subdivided units) |

### 2.3. Household Activity Schedules

Static furniture checklists ignore how households use rooms differently across the day. We therefore divide daily domestic demand into six contiguous time slots summing to 24 h: night (8 h), morning (2 h), day (8 h), evening (2 h), dinner (1 h), and leisure (3 h; Table 2). We test every evaluable dwelling against four primary households (Table 2). The single commuter (1 person) is away during the day, needs single sleeping at night, two-person dining in morning and dinner, 1.0 storage unit, evening and leisure lounging, and optional leisure desk work (weight 0.3). The single remote worker (1 person) matches the single commuter, except for adding 8 h of daytime desk work and dropping optional leisure work. The couple (2 persons, one remote worker) needs double-occupancy sleeping at night, 2.0 storage units, daytime work, and two-person lounging; normal days (frequency 0.857) require two-person dining at dinner, while guest days (frequency 0.143) require four-person dining. The parent and child (2 persons) are away during the day, need two separate single sleeping surfaces at night, 1.5 storage units, simultaneous work and lounging in the evening, two-person dining, and two-person leisure lounging.

We also test a fifth schedule for an older adult at home by day with 0.90 m walkways and $1.2\times$ clearances in sensitivity analyses (Table 2). Fixed bathroom and kitchen zones serve hygiene and cooking, and their doorways constrain circulation in every slot. Within any slot, simultaneous non-storage activities require distinct, reachable furniture pieces. Storage receives proportional credit up to the household's required capacity.

**Table 2.** Household daily activity schedules. Twenty-four-hour slot partitions, day-variant frequencies, and furniture-supported capability demands for the four primary households and the older-adult sensitivity schedule. Fixed bathroom and kitchen spaces serve hygiene and cooking; storage is credited proportionally up to required capacity units.

| Household | Persons | Day variant | Frequency | Slot | Clock (duration) | Scheduled furniture demand |
| :--- | ---: | :--- | ---: | :--- | :--- | :--- |
| Single commuter | 1 | normal | 1.000 | night | 23:00–07:00 (8 h) | Single sleeping |
| Single commuter | 1 | normal | 1.000 | morning | 07:00–09:00 (2 h) | Storage (1.0 unit), two-person dining |
| Single commuter | 1 | normal | 1.000 | day | 09:00–17:00 (8 h) | Away |
| Single commuter | 1 | normal | 1.000 | evening | 17:00–19:00 (2 h) | One-person lounging |
| Single commuter | 1 | normal | 1.000 | dinner | 19:00–20:00 (1 h) | Two-person dining |
| Single commuter | 1 | normal | 1.000 | leisure | 20:00–23:00 (3 h) | One-person lounging, individual work (weight 0.3) |
| Single remote worker | 1 | normal | 1.000 | night | 23:00–07:00 (8 h) | Single sleeping |
| Single remote worker | 1 | normal | 1.000 | morning | 07:00–09:00 (2 h) | Storage (1.0 unit), two-person dining |
| Single remote worker | 1 | normal | 1.000 | day | 09:00–17:00 (8 h) | Individual work |
| Single remote worker | 1 | normal | 1.000 | evening | 17:00–19:00 (2 h) | One-person lounging |
| Single remote worker | 1 | normal | 1.000 | dinner | 19:00–20:00 (1 h) | Two-person dining |
| Single remote worker | 1 | normal | 1.000 | leisure | 20:00–23:00 (3 h) | One-person lounging |
| Couple | 2 | normal | 0.857 | night | 23:00–07:00 (8 h) | Double-occupancy sleeping |
| Couple | 2 | normal | 0.857 | morning | 07:00–09:00 (2 h) | Storage (2.0 units), two-person dining |
| Couple | 2 | normal | 0.857 | day | 09:00–17:00 (8 h) | Individual work |
| Couple | 2 | normal | 0.857 | evening | 17:00–19:00 (2 h) | Two-person lounging |
| Couple | 2 | normal | 0.857 | dinner | 19:00–20:00 (1 h) | Two-person dining |
| Couple | 2 | normal | 0.857 | leisure | 20:00–23:00 (3 h) | Two-person lounging |
| Couple | 2 | guests | 0.143 | night | 23:00–07:00 (8 h) | Double-occupancy sleeping |
| Couple | 2 | guests | 0.143 | morning | 07:00–09:00 (2 h) | Storage (2.0 units), two-person dining |
| Couple | 2 | guests | 0.143 | day | 09:00–17:00 (8 h) | Individual work |
| Couple | 2 | guests | 0.143 | evening | 17:00–19:00 (2 h) | Two-person lounging |
| Couple | 2 | guests | 0.143 | dinner | 19:00–20:00 (1 h) | Four-person dining |
| Couple | 2 | guests | 0.143 | leisure | 20:00–23:00 (3 h) | Two-person lounging |
| Parent and child | 2 | normal | 1.000 | night | 23:00–07:00 (8 h) | Two separate single sleeping surfaces |
| Parent and child | 2 | normal | 1.000 | morning | 07:00–09:00 (2 h) | Storage (1.5 units), two-person dining |
| Parent and child | 2 | normal | 1.000 | day | 09:00–17:00 (8 h) | Away |
| Parent and child | 2 | normal | 1.000 | evening | 17:00–19:00 (2 h) | Individual work, one-person lounging |
| Parent and child | 2 | normal | 1.000 | dinner | 19:00–20:00 (1 h) | Two-person dining |
| Parent and child | 2 | normal | 1.000 | leisure | 20:00–23:00 (3 h) | Two-person lounging |
| Older adult (sensitivity) | 1 | normal | 1.000 | night | 23:00–07:00 (8 h) | Single sleeping |
| Older adult (sensitivity) | 1 | normal | 1.000 | morning | 07:00–09:00 (2 h) | Storage (1.0 unit), two-person dining |
| Older adult (sensitivity) | 1 | normal | 1.000 | day | 09:00–17:00 (8 h) | One-person lounging |
| Older adult (sensitivity) | 1 | normal | 1.000 | evening | 17:00–19:00 (2 h) | One-person lounging |
| Older adult (sensitivity) | 1 | normal | 1.000 | dinner | 19:00–20:00 (1 h) | Two-person dining |
| Older adult (sensitivity) | 1 | normal | 1.000 | leisure | 20:00–23:00 (3 h) | One-person lounging |

### 2.4. Furniture Library, Clearances, and the Three Strategies

A fair test of transformability requires realistic furniture footprints and user clearances. Our library includes nine static item types and seven two-state transformable item types, such as wall beds, sofa beds, fold-down desks, and drop-leaf tables (Table S1). We audited item dimensions against 43,002 usable dimension triples from 147,702 Amazon Berkeley Objects (ABO) listings [@collins2022abo]. Each item state defines a rigid body footprint, directional clearance strips, wall-backing and window rules, storage capacity, instance caps, and a transition effort weight (full parameters in Table S1 and S1 Text). Furniture bodies may never overlap walls, fixed services, door swings, or other active bodies. Clearances may overlap walkways or other clearances, but never another active body.

To separate compact product form from daily state switching, we evaluate every dwelling–household pair under three nested strategies. The static strategy (S0) allows only the nine static furniture types in fixed positions. The one-position strategy (S1) adds transformable items, but each item stays in one constant state all day. The switched strategy (S2) keeps furniture anchored in place, but lets transformable items switch between stowed and deployed states across time slots and day variants.

Comparing S1 with S0 isolates the **form effect**, comparing S2 with S1 isolates the **time effect** (or **switching effect**), and comparing S2 with S0 measures the total gain. Across 2619 dwellings, four primary households, and three strategies, the pipeline produces 31,428 independently verified layouts.

### 2.5. Schedule-Constrained Layout Optimization

Hand-drawn furniture layouts can unintentionally favor one strategy over another, so we optimize every layout automatically. For each dwelling, household, and strategy, we generate feasible orthogonal candidate placements on the 0.10 m collision grid and solve a discrete constraint model with the CP-SAT (constraint programming–Boolean satisfiability) solver of Google OR-Tools [@perron2023cpsat]. The solver maximizes served scheduled activity-hours first and minimizes cyclic state switching second, while forbidding body overlaps and clearance collisions in every slot. Each run starts from a feasible greedy layout and iteratively checks walkable access, adding exclusion cuts whenever a candidate layout blocks a path until the best verified layout is found. Candidate strides, objective weights, warm starts, and wall-clock time limits are detailed in S1 Text.

### 2.6. Independent Geometric and Reachability Validator

Every layout reported in this paper passes an independent validator that shares no code or data structures with the optimizer. Reading only raw configuration files, item coordinates, and slot states, the validator rebuilds every footprint on an independent 0.10 m raster. It verifies strategy rules, item count limits, wall backing, and zero window overlap for tall items. It also confirms that all bodies and clearances stay inside legal zones, with zero body overlap and zero clearance–body collision in every slot. Finally, it checks that a continuous 0.60 m walkable path connects the entrance to every fixed service and every credited furniture item. Unreachable items earn zero credit, and any structural or service-access violation invalidates the layout. We also verified 10 showcase scenes visually in Blender 4.5.3 LTS against 2D validator footprints; raster procedures and 3D outline checks appear in S1 Text.

### 2.7. Functional Capacity Index and Transformation Burden

To compare different households on a common $[0, 1]$ scale, let $V$ denote a household's day variants with frequencies $p_v$ ($\sum_{v \in V} p_v = 1$), $S$ the six time slots with durations $h_s$, and $D_{v,s}$ the furniture-supported demands $d$ in variant $v$ and slot $s$ with weights $w_d$ ($w_d = 1.0$ unless noted). Given validator-verified credits $c_d \in [0, 1]$, the variant functional capacity index is

$$\text{FCI}_v = \frac{\sum_{s \in S} h_s \sum_{d \in D_{v,s}} w_d \, c_d}{\sum_{s \in S} h_s \sum_{d \in D_{v,s}} w_d}$$

and the household score is $\text{FCI} = \sum_{v \in V} p_v \, \text{FCI}_v$. By design, FCI measures physical fit and walkable reachability for scheduled activities. It does not measure privacy, daylight, thermal comfort, ceiling height, or subjective satisfaction.

Daily transformation burden (TB) sums effort-weighted state changes across all placed items $i \in I$ over the six daily slots, including the overnight wrap-around ($s_0 \equiv s_6$):

$$\text{TB} = \sum_{v \in V} p_v \sum_{i \in I} e_i \sum_{k=1}^{6} \mathbb{I}\!\left[\sigma_{i,v,s_k} \neq \sigma_{i,v,s_{k-1}}\right]$$

where $e_i$ is item $i$'s effort weight and $\sigma_{i,v,s_k}$ is its state in slot $s_k$.

### 2.8. Equivalent-Area Gain and Minimum Adequate Area

To express capacity gains in square meters, we build a static area–capacity reference curve for each household and dataset. We group dwellings into 2 m² NIA bins, take the median static score in each bin, enforce non-decreasing capacity via a cumulative maximum, and interpolate linearly to form $\hat{f}_0(A)$. For any dwelling, we map its static score and switched score onto $\hat{f}_0(A)$ and take the floor-area difference as the equivalent-area gain ($\Delta\text{EA}$).

We avoid extrapolating beyond observed floor areas. When static and switched scores are equal, the gain is exactly 0 m². When both scores fall inside the observed area range of $\hat{f}_0(A)$, the gain can be measured exactly. When a dwelling's static score sits at the smallest observed area—or its switched score exceeds the curve—the gain is known only as a lower bound. Formal boundary rules and pooled-curve checks appear in S1 Text.

We also estimate the minimum adequate area ($A_{\min}$), defined as the floor area where half of dwellings serve at least 95% of their daily schedule ($\text{FCI} \ge 0.95$). For each household, dataset, and strategy, we fit an unpenalized logistic regression of adequacy on NIA and read off the 50% crossing. We report crossings only when the fitted curve rises cleanly within the observed area range (S1 Text), and we also check thresholds of 0.90 and 1.00.

### 2.9. Auxiliary Benchmarks, Sensitivities, and the Hong Kong Scenario

Five targeted analyses test robustness and policy implications; full protocols appear in S1 Text. First, to verify search quality, we benchmarked our warm-started production solver against standalone CP-SAT, greedy wall-adjacent placement, and standalone simulated annealing on 200 stratified dwelling–household pairs.

Second, to test area-only housing rules, we computed within-bin FCI interquartile ranges (IQRs) and confusion matrices against Ulrich's normative cutoffs (30 m² for one person; 45 m² for two people) [@ulrich2025minimum] and Hong Kong's statutory 8 m² minimum [@hksar2025basic]. Third, we ran sensitivity tests varying clearance scale, single-item removals, walking width (0.60 m versus 0.90 m), grid resolution, solver time limits, and one-side double-bed access (S1 Text).

Fourth, we tested two broader questions. To connect with single-room literature, we built an approximate $4 \times 3\text{ m}$ bedroom envelope based on Bu and Che Mat [@bu2026compact] plus 12 m² analogues and compared daytime body-free floor area across all single-person layouts. To test whether machine learning can replace optimization, we trained linear, LightGBM, multilayer perceptron (MLP), and GraphSAGE models on building-site splits of Swiss Dwellings against a prespecified Spearman $\rho \ge 0.80$ target (S1 Text).

Fifth, we examined ultra-compact furniture sizing in a Hong Kong subdivided-unit scenario. We defined a quality-weighted capacity index ($\text{FCI}_q$) that discounts narrower beds, desks, tables, and wardrobes across six dimensional variables (S1 Text). We selected candidate furniture kits on 30 small training units, tested transfer to held-out units and small observed plans, and evaluated 390 Hong Kong model units spanning 8–20 m² integer NIA. Because Hong Kong's 2021 census tabulations omit the joint distribution of household size and unit area (Table 1; S1 Text), we report results directly on the 390 modeled templates rather than territory-wide totals.

### 2.10. Statistical Analysis

We computed all statistics in Python using fixed random seed 20261105. Because all strategies, solvers, and kits run on identical dwellings, every primary comparison is paired within physical units. We compute two-sided 95% confidence intervals (CIs) from 1000 non-parametric paired bootstrap resamples.

In Swiss Dwellings, ResPlan, and generated shells, we resample physical dwellings stratified by source. In the Hong Kong scenario, we resample the 30 geometric shape templates as clusters to preserve correlation across 8–20 m². Inside every bootstrap draw, we refit static reference curves, area inversions, and logistic crossings from scratch before taking the 2.5th and 97.5th percentiles. We report area CIs only when at least two distinct units contribute and at least 80% of bootstrap draws stay within observed area limits.

### 2.11. Software and Code Availability

We ran all analyses in Python 3.11.18 with Google OR-Tools CP-SAT 9.15.6755 [@perron2023cpsat], Shapely 2.2.0, and NetworkX 3.6.1. Numerical summaries, plotting, and surrogate baselines used NumPy 2.4.6, pandas 3.1.1, SciPy 1.17.1, scikit-learn 1.9.1, Matplotlib 3.11.2, LightGBM 4.7.0, and PyTorch 2.7.1. Three-dimensional visual checks used Blender 4.5.3 LTS (Cycles renderer). All original code, derived tables, showcase layouts, and verification manifests are publicly available at https://github.com/liangdagongjue-code/research.

## 3. Results

### 3.1. A Verified, Schedule-Aware Comparison of Furniture Strategies

Our walkability screen and layout pipeline produced a large, verified dataset spanning observed apartments and micro-scale generated shells (Section 2.2; Table 1; Figure S1). Of the 2742 selected dwellings, 2619 passed the unfurnished walkability check. The generated shells extend coverage below the smallest observed plan down to Hong Kong's 8 m² statutory minimum. Evaluating every home across four household schedules and three strategies yielded 31,428 verified layouts (Sections 2.3–2.6; Table 2; Table S1). Throughout the Results, functional capacity (FCI) denotes the share of scheduled activity-hours a verified layout can serve.

Individual homes show that interior geometry—not floor area alone—decides whether daily switching adds usable capacity (Figure 2; Figure S2). Consider a couple in an 18.00 m² generated shell. Neither the static strategy (S0) nor the one-position strategy (S1) can fit a double bed, daytime desk, lounging seats, and dining clearances at the same time without collision (Figure 2). Under the switched strategy (S2), a double wall bed opens at night and folds away by day. That single change reaches full capacity and delivers an equivalent-area gain of 3.48 m² (Figure 2). In a 10.00 m² generated shell, however, no double bed fits with valid clearance in any slot. Likewise, in a partitioned 29.97 m² Swiss Dwellings apartment, narrow rooms and doorway keep-outs block multi-state gains. In both of those homes, furniture stays in one state all day (exact scores in Figure 2 and Figure S2).

**Figure 2.** Validated couple layouts across daily slots and strategies in two-dimensional (2D) plan and three-dimensional (3D) orthographic views. (A) Validated 2D floor-plan arrangements for a couple on a normal day across Night, Workday, and Dinner slots under static (S0), form only (S1), and form + time (S2) strategies in three showcase dwellings: a 10.00 m² generated shell (top row), an 18.00 m² generated shell (middle row), and a 29.97 m² observed plan from Swiss Dwellings (bottom row). Furniture bodies are colored by activity function (sleep, work, dine, lounge, storage, fixed service); hatched polygons indicate stowed transformable states, and scale is held constant within each row. In the 10.00 m² shell, no double sleeping surface fits with valid clearance in any slot ($\text{FCI} = 0.577$ under S0; $\text{FCI} = 0.687$ under S1 and S2), and in both the 10.00 m² and 29.97 m² showcases S2 furniture states remain fixed across the day (transformation burden, $\text{TB} = 0.00$). (B) Matched Blender Cycles 3D orthographic renders of the 18.00 m² generated shell under S0 ($\text{FCI} = 0.937$, $\text{TB} = 0.00$) and S2 ($\text{FCI} = 1.000$, $\text{TB} = 3.00$) across Night, Workday, and Dinner with fixed camera, lighting, and scale. Deploying the double wall bed at night and stowing it by day unlocks full schedule coverage in the 18.00 m² shell. See also Figure S2 for 3D renders of the 10.00 m² and 29.97 m² showcases.

Solver benchmarks confirm that paired differences reflect furniture capability rather than weak search (Section 2.9; Figure S3; Table S2). All four search methods returned valid layouts on all 200 benchmark pairs, and our warm-started production solver reached the highest mean capacity (0.9428). It matched the best score found by any method on 189 of the 200 pairs (details in Figure S3 and Table S2).

### 3.2. Most Compact Plans Already Function with Static Furniture

Most observed compact homes already serve every scheduled daily activity using conventional static furniture alone (Figure 3; Table 3). On observed plans, the static strategy reaches full capacity in 90.8% of single-commuter cases and 89.1% of single-remote-worker cases. Static layouts still cover a clear majority of two-person schedules, reaching 72.7% for couples and 61.0% for parent-and-child households. Saturation is higher in the larger ResPlan apartments than in Swiss Dwellings (Table 3).

**Figure 3.** Functional capacity across net internal area (NIA) by household and furniture strategy. Median validated functional capacity index (FCI) per 2 m² NIA bin under static (S0, blue), form only (S1, orange), and form + time (S2, green) strategies for single commuter, single remote worker, couple, and parent-and-child schedules across observed plans ($\text{D1} + \text{D2}$, $n = 2109$ dwellings; top row) and generated shells (D3, $n = 510$ dwellings; bottom row). Dashed dark lines show the cumulative-maximum monotone static reference curve $\hat{f}_0(A)$ fitted to S0 bin medians for equivalent-area inversion; horizontal dotted lines mark the $\text{FCI} = 0.95$ adequacy threshold. Strategy separation is minimal for single-person schedules on observed plans and largest for two-person schedules across compact intermediate bins.

**Table 3.** Matched functional capacity effects, equivalent-area gains ($\Delta\text{EA}$), and minimum adequate area ($A_{\min}$) reductions ($\Delta A_{\min}$). Paired within-dwelling outcomes across observed plans ($\text{D1} + \text{D2}$), generated shells (D3), individual observed datasets, and the pooled sensitivity reference. Bracketed ranges indicate 95% unit-bootstrap confidence intervals (1000 resamples) where supported ($\ge 2$ contributing units and $\ge 80\%$ supported draws); ≥ denotes reference-curve support lower bounds; — indicates unavailable point identification or unsupported logistic crossings. Higher values (↑) indicate greater capacity or floor-area savings.

| Sample / Household | Pairs ($n$) | Full S0 ($\text{FCI}=1$) | S2 improves ($\text{S2}>\text{S0}$) | Mean form effect ($\text{S1}-\text{S0}$, FCI ↑) | Mean time effect ($\text{S2}-\text{S1}$, FCI ↑) | Identified positive $n$ | Median identified $\Delta\text{EA}$ (m² ↑) | Bound-only improved $n$ | Improved-group median lower bound (m² ↑) | All-pair median $\Delta\text{EA}$ bounds (m² ↑) | $\Delta A_{\min}$ at $\tau=0.95$ (m² ↑) |
| :--- | ---: | ---: | ---: | :--- | :--- | ---: | :--- | ---: | :--- | :--- | :--- |
| **Observed plans (D1 + D2)** | | | | | | | | | | | |
| Single commuter | 2109 | 90.8% | 7.5% | 0.0085 [0.0071, 0.0100] | 0.0002 [0.0000, 0.0003] | 0 | — | 159 | ≥2.00 | 0.00–0.00 | — |
| Single remote worker | 2109 | 89.1% | 8.7% | 0.0107 [0.0090, 0.0125] | 0.0001 [0.0000, 0.0002] | 160 | 1.33 [0.75, 3.11] | 24 | ≥1.33 | 0.00–0.00 | — |
| Couple | 2109 | 72.7% | 23.5% | 0.0130 [0.0112, 0.0148] | 0.0112 [0.0094, 0.0130] | 448 | 6.21 [4.20, 10.00] | 48 | ≥6.21 | 0.00–0.00 | — |
| Parent and child | 2109 | 61.0% | 35.9% | 0.0271 [0.0249, 0.0292] | 0.0017 [0.0013, 0.0022] | 721 | 5.00 [4.20, 8.00] | 36 | ≥5.00 | 0.00–0.00 | 10.78 [9.15, 12.70] |
| **Generated shells (D3)** | | | | | | | | | | | |
| Single commuter | 510 | 54.9% | 29.4% | 0.0280 [0.0234, 0.0328] | 0.0023 [0.0009, 0.0041] | 148 | 2.00 [0.95, 2.00] | 2 | ≥2.00 | 0.00–0.00 | 1.68 [1.12, 2.38] |
| Single remote worker | 510 | 53.9% | 37.8% | 0.0594 [0.0516, 0.0667] | 0.0009 [0.0003, 0.0017] | 180 | 2.29 [2.00, 2.33] | 13 | ≥2.00 | 0.00–0.00 | 3.63 [2.78, 4.77] |
| Couple | 510 | 31.6% | 59.2% | 0.0709 [0.0621, 0.0795] | 0.0372 [0.0303, 0.0447] | 286 | 3.34 [2.32, 4.07] | 16 | ≥2.81 | 1.34–1.34 | 5.53 [4.90, 6.12] |
| Parent and child | 510 | 26.7% | 65.7% | 0.0595 [0.0542, 0.0652] | 0.0052 [0.0034, 0.0071] | 322 | 1.79 [1.16, 2.44] | 13 | ≥1.73 | 0.83–0.86 | 6.45 [5.19, 7.75] |
| **Swiss Dwellings (D1)** | | | | | | | | | | | |
| Single commuter | 1236 | 88.5% | 10.1% | 0.0119 [0.0097, 0.0142] | 0.0000 [0.0000, 0.0001] | 0 | — | 125 | ≥2.00 | 0.00–0.00 | — |
| Single remote worker | 1236 | 85.9% | 12.7% | 0.0164 [0.0138, 0.0192] | 0.0001 [0.0000, 0.0002] | 133 | 1.33 [0.75, 3.06] | 24 | ≥1.33 | 0.00–0.00 | — |
| Couple | 1236 | 59.1% | 36.0% | 0.0182 [0.0157, 0.0209] | 0.0176 [0.0149, 0.0203] | 398 | 8.00 [4.36, 12.00] | 47 | ≥8.00 | 0.00–0.00 | — |
| Parent and child | 1236 | 43.2% | 51.9% | 0.0413 [0.0381, 0.0445] | 0.0027 [0.0020, 0.0035] | 606 | 7.00 [5.75, 10.00] | 35 | ≥6.00 | 0.91–2.00 | 12.63 [10.78, 15.16] |
| **ResPlan (D2)** | | | | | | | | | | | |
| Single commuter | 873 | 94.0% | 3.9% | 0.0037 [0.0024, 0.0051] | 0.0003 [0.0000, 0.0007] | 0 | — | 34 | ≥0.00 | 0.00–0.00 | — |
| Single remote worker | 873 | 93.6% | 3.1% | 0.0027 [0.0017, 0.0038] | 0.0001 [0.0000, 0.0003] | 0 | — | 27 | ≥0.00 | 0.00–0.00 | — |
| Couple | 873 | 92.1% | 5.8% | 0.0055 [0.0032, 0.0081] | 0.0021 [0.0010, 0.0035] | 35 | 0.68 [0.25, 6.23] | 16 | ≥1.95 | 0.00–0.00 | — |
| Parent and child | 873 | 86.3% | 13.3% | 0.0070 [0.0054, 0.0088] | 0.0004 [0.0001, 0.0009] | 82 | 0.50 | 34 | ≥0.50 | 0.00–0.00 | — |
| **Pooled sensitivity (D1 + D2 + D3)** | | | | | | | | | | | |
| Single commuter | 2619 | 83.8% | 11.8% | 0.0123 [0.0108, 0.0140] | 0.0006 [0.0003, 0.0009] | 306 | 2.10 [1.38, 2.40] | 3 | ≥2.00 | 0.00–0.00 | 1.01 [−0.44, 2.45] |
| Single remote worker | 2619 | 82.2% | 14.4% | 0.0202 [0.0179, 0.0226] | 0.0002 [0.0001, 0.0004] | 363 | 2.57 [2.29, 3.00] | 14 | ≥2.57 | 0.00–0.00 | 6.32 |
| Couple | 2619 | 64.7% | 30.5% | 0.0243 [0.0217, 0.0267] | 0.0162 [0.0143, 0.0181] | 782 | 6.29 [2.29, 9.37] | 16 | ≥6.29 | 0.00–0.00 | 10.77 [9.66, 11.94] |
| Parent and child | 2619 | 54.3% | 41.7% | 0.0334 [0.0312, 0.0356] | 0.0024 [0.0019, 0.0030] | 1079 | 5.00 [2.80, 12.00] | 13 | ≥4.41 | 0.00–0.00 | 10.16 [9.28, 11.06] |

Because static layouts already work in more than half of observed dwellings, transformable furniture acts as a targeted tool rather than a universal space multiplier (Table 3). Dwellings with equal static and switched scores have an exact zero area difference (Section 2.8). Across all observed plans, the overall median equivalent-area gain is therefore 0 m² for every household. Even in the smaller generated shells, static layouts still cover more than half of single-person cases with zero overall median gain. Only two-person households show positive overall medians there (Table 3).

### 3.3. Gains Concentrate in Two-Person Households at Intermediate Sizes

Transformable furniture improves capacity mainly in two-person households rather than single-occupant homes (Figure 3; Figure 4; Table 3). On observed plans, the switched strategy raises capacity in only 7.5% of single-commuter cases and 8.7% of single-remote-worker cases, but in 23.5% of couple cases and 35.9% of parent-and-child cases. Where the gain can be measured exactly (Section 2.8), it is also much larger for two-person households: the median equivalent-area gain is 6.21 m² (95% CI [4.20, 10.00]) for couples and 5.00 m² ([4.20, 8.00]) for parent-and-child households, against a small gain for the single remote worker (Table 3). For the single commuter, every improved observed plan lies at the small end of the observed size range, so only a lower bound is available (Table 3).

**Figure 4.** Equivalent-area gains ($\Delta\text{EA}$) from transformable form and daily state switching across dwelling sizes. All-pair median $\Delta\text{EA}$ between S2 and S0 per 2 m² NIA bin expressed in absolute floor area (m², top row) and percentage of dwelling NIA (%, bottom row) across the four primary households on observed plans ($n = 2109$, circles) and generated shells ($n = 510$, squares), including pairs with equal S0 and S2 scores. Solid lines mark lower support bounds, dotted lines and shaded bands indicate upper support bounds where finite, grey markers denote sparse bins with fewer than 10 unit–household pairs (the smallest observed-plan bin at 16–18 m² contains $n = 6$ pairs), and upward triangles indicate bins whose upper median bound is unbounded on the within-population static curve. Equivalent-area gains peak at intermediate compact sizes for two-person households rather than in the smallest shells; in the 8–10 m² generated-shell bin the all-pair medians are 0.75 m² for couples and 0.69 m² for parent-and-child households.

Across the generated shells, equivalent-area savings rise and then fall with dwelling size instead of peaking in the tiniest units (Figure 4). In the tightest 8–10 m² units, even stowed or deployed furniture leaves no room for its clearances beside wet-service access, so gains stay small. Gains peak at intermediate compact sizes—7.32 m² at 14–16 m² for couples and 6.00 m² at 18–20 m² for parent-and-child households—and fall to zero once static layouts fit (Figure 4). The same pattern appears in the minimum adequate area, the floor area at which half of homes serve at least 95% of their schedule (Section 2.8). On observed plans, the switched strategy lowers it by 10.78 m² for a parent and child, the one observed contrast with both crossings inside the observed size range. On generated shells, it falls for every household, and more for two-person households than for single occupants (Table 3).

### 3.4. Changing Form and Changing over Time Help Different Households

Splitting total gains into compact form and daily switching reveals that households benefit through distinct physical mechanisms (Section 2.4; Figure 3; Table 3). On observed plans, single-person gains come almost entirely from compact transformable form rather than switching between time slots (Table 3). Between the two-person households, however, the mechanisms split sharply. For a parent and child, compact footprints account for nearly the whole gain, with an observed mean form effect of 0.0271 versus a switching effect of 0.0017 on the 0–1 capacity scale (Table 3). For a couple, compact form (0.0130) and daily switching (0.0112) contribute almost equally on observed plans, and both stay large on generated shells (Table 3). Stowing a double wall bed during the day directly frees floor space for remote work, dining, and two-person lounging.

Sensitivity tests indicate that this mechanistic split is not driven by bed-clearance rules or solver settings (Section 2.9; Figure S4). Clearance scaling and solver time limits changed mean switched capacity only slightly. Two checks matter for interpretation. In single-item removal tests, dropping the drop-leaf table caused the largest loss for both two-person households. Widening required walkways from 0.60 m to 0.90 m had a far larger effect, cutting mean switched capacity by 0.5151 for the parent-and-child schedule (Figure S4). Accessibility-grade circulation therefore demands substantially larger dwellings than standard passage rules.

### 3.5. Floor Area Alone Misjudges Functional Adequacy

Fixed floor-area thresholds frequently misclassify whether compact homes actually work (Section 2.9; Figure 5; Table 4). We compared two classifications of each observed plan under the switched strategy: whether it meets Ulrich's [@ulrich2025minimum] normative 45 m² two-person benchmark, and whether its verified layout serves at least 95% of the schedule. The two disagree on 55.7% of couple cases and 52.7% of parent-and-child cases. Nearly all of these disagreements are false negatives: workable homes smaller than the cutoff that serve scheduled daily activities with verified clearances and walkable access. Disagreement is already large with static furniture and grows under the switched strategy as more compact plans become adequate. Ulrich's one-person benchmark disagrees far less often on observed single-occupant homes (full counts and static comparisons in Table 4).

**Figure 5.** Within-bin dispersion of functional capacity across equal-sized dwellings. Interquartile range (IQR; 75th minus 25th percentile) of validated FCI within each 2 m² NIA bin under static (S0, blue), form only (S1, orange), and form + time (S2, green) strategies across observed plans ($n = 2109$; top row) and generated shells ($n = 510$; bottom row) for the four primary households. Dwellings in the same narrow floor-area bin exhibit substantial spread in usable capacity (on observed plans, the static IQR reaches 0.205 for couples and 0.190 for parent-and-child households), explaining why area-only cutoffs misclassify individual plans.

**Table 4.** Classification disagreement between fixed floor-area cutoffs and modeled functional adequacy ($\text{FCI} \ge 0.95$). Confusion counts and disagreement shares ($(\text{FP} + \text{FN}) / \text{Cases}$, lower ↓ is better) comparing Ulrich's [@ulrich2025minimum] normative area cutoffs (30 m² for one person; 45 m² applied to two-person schedules) and Hong Kong's statutory 8 m² basic housing unit minimum [@hksar2025basic] against validated layout adequacy under static (S0) and form + time (S2) strategies across observed plans and generated shells. Positive prediction means $\text{NIA} \ge \text{cutoff}$; true positive (TP) means both $\text{NIA} \ge \text{cutoff}$ and $\text{FCI} \ge 0.95$; true negative (TN) means both $\text{NIA} < \text{cutoff}$ and $\text{FCI} < 0.95$; false negative (FN) means $\text{NIA} < \text{cutoff}$ while $\text{FCI} \ge 0.95$; false positive (FP) means $\text{NIA} \ge \text{cutoff}$ while $\text{FCI} < 0.95$.

| Sample / Household | Strategy | Area comparator | NIA cutoff (m²) | Cases ($n$) | TP | TN | FP | FN | Disagreement (↓) |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Observed plans (D1 + D2)** | | | | | | | | | |
| Single commuter | S0 | Ulrich normative comparator [@ulrich2025minimum] | 30 | 2109 | 1787 | 16 | 135 | 171 | 14.5% |
| Single commuter | S0 | Hong Kong basic housing unit minimum | 8 | 2109 | 1958 | 0 | 151 | 0 | 7.2% |
| Single commuter | S2 | Ulrich normative comparator [@ulrich2025minimum] | 30 | 2109 | 1883 | 7 | 39 | 180 | 10.4% |
| Single commuter | S2 | Hong Kong basic housing unit minimum | 8 | 2109 | 2063 | 0 | 46 | 0 | 2.2% |
| Single remote worker | S0 | Ulrich normative comparator [@ulrich2025minimum] | 30 | 2109 | 1736 | 28 | 186 | 159 | 16.4% |
| Single remote worker | S0 | Hong Kong basic housing unit minimum | 8 | 2109 | 1895 | 0 | 214 | 0 | 10.1% |
| Single remote worker | S2 | Ulrich normative comparator [@ulrich2025minimum] | 30 | 2109 | 1870 | 5 | 52 | 182 | 11.1% |
| Single remote worker | S2 | Hong Kong basic housing unit minimum | 8 | 2109 | 2052 | 0 | 57 | 0 | 2.7% |
| Couple | S0 | Ulrich normative comparator [@ulrich2025minimum] | 45 | 2109 | 814 | 303 | 52 | 940 | 47.0% |
| Couple | S0 | Hong Kong basic housing unit minimum | 8 | 2109 | 1754 | 0 | 355 | 0 | 16.8% |
| Couple | S2 | Ulrich normative comparator [@ulrich2025minimum] | 45 | 2109 | 841 | 93 | 25 | 1150 | 55.7% |
| Couple | S2 | Hong Kong basic housing unit minimum | 8 | 2109 | 1991 | 0 | 118 | 0 | 5.6% |
| Parent and child | S0 | Ulrich normative comparator [@ulrich2025minimum] | 45 | 2109 | 800 | 454 | 66 | 789 | 40.5% |
| Parent and child | S0 | Hong Kong basic housing unit minimum | 8 | 2109 | 1589 | 0 | 520 | 0 | 24.7% |
| Parent and child | S2 | Ulrich normative comparator [@ulrich2025minimum] | 45 | 2109 | 844 | 153 | 22 | 1090 | 52.7% |
| Parent and child | S2 | Hong Kong basic housing unit minimum | 8 | 2109 | 1934 | 0 | 175 | 0 | 8.3% |
| **Generated shells (D3)** | | | | | | | | | |
| Single commuter | S0 | Ulrich normative comparator [@ulrich2025minimum] | 30 | 510 | 77 | 177 | 13 | 243 | 50.2% |
| Single commuter | S0 | Hong Kong basic housing unit minimum | 8 | 510 | 320 | 0 | 190 | 0 | 37.3% |
| Single commuter | S2 | Ulrich normative comparator [@ulrich2025minimum] | 30 | 510 | 83 | 146 | 7 | 274 | 55.1% |
| Single commuter | S2 | Hong Kong basic housing unit minimum | 8 | 510 | 357 | 0 | 153 | 0 | 30.0% |
| Single remote worker | S0 | Ulrich normative comparator [@ulrich2025minimum] | 30 | 510 | 74 | 200 | 16 | 220 | 46.3% |
| Single remote worker | S0 | Hong Kong basic housing unit minimum | 8 | 510 | 294 | 0 | 216 | 0 | 42.4% |
| Single remote worker | S2 | Ulrich normative comparator [@ulrich2025minimum] | 30 | 510 | 85 | 134 | 5 | 286 | 57.1% |
| Single remote worker | S2 | Hong Kong basic housing unit minimum | 8 | 510 | 371 | 0 | 139 | 0 | 27.3% |
| Couple | S0 | Ulrich normative comparator [@ulrich2025minimum] | 45 | 510 | 0 | 313 | 0 | 197 | 38.6% |
| Couple | S0 | Hong Kong basic housing unit minimum | 8 | 510 | 197 | 0 | 313 | 0 | 61.4% |
| Couple | S2 | Ulrich normative comparator [@ulrich2025minimum] | 45 | 510 | 0 | 206 | 0 | 304 | 59.6% |
| Couple | S2 | Hong Kong basic housing unit minimum | 8 | 510 | 304 | 0 | 206 | 0 | 40.4% |
| Parent and child | S0 | Ulrich normative comparator [@ulrich2025minimum] | 45 | 510 | 0 | 337 | 0 | 173 | 33.9% |
| Parent and child | S0 | Hong Kong basic housing unit minimum | 8 | 510 | 173 | 0 | 337 | 0 | 66.1% |
| Parent and child | S2 | Ulrich normative comparator [@ulrich2025minimum] | 45 | 510 | 0 | 253 | 0 | 257 | 50.4% |
| Parent and child | S2 | Hong Kong basic housing unit minimum | 8 | 510 | 257 | 0 | 253 | 0 | 49.6% |

This disagreement arises because equal-sized homes vary widely in usability depending on room proportions, partitions, and door and window positions (Figure 5). That pattern matches Özer and Jacoby's [@ozer2022dwelling] static usability findings and extends them to scheduled and transformable layouts. At the opposite extreme, Hong Kong's statutory 8 m² minimum sits below every observed plan. On the generated shells, an 8 m² pass rule disagrees with switched adequacy most often for two-person households (40.4% for couples and 49.6% for parent and child), because it passes tiny units that cannot accommodate basic daily schedules (Table 4).

### 3.6. Implications for Hong Kong's Smallest Homes

In Hong Kong model units scored for dimensional quality (Section 2.9; Figure 6; Table S3), transformable furniture lowers the floor area each household needs, and daily switching accounts for a clear share of the saving for couples. Because public census tables omit the joint distribution of household size and unit area (Section 2.9; Table 1), these results describe the 390 modeled templates directly. With standard catalogue pieces, moving from the static to the switched strategy lowers the minimum adequate area modestly for a single commuter and by 2.51 m² for a parent and child (Figure 6). For a couple, static furniture does not reach the 50% adequacy crossing within the 20 m² grid, but switching alone, compared with the one-position strategy, lowers the minimum adequate area by 2.24 m² (95% CI [1.66, 2.82]; Figure 6).

**Figure 6.** Adequacy, daily state switching, and parametric furniture kit trade-offs in Hong Kong model shells. (A–C) Share of modeled shells achieving adequacy on the dimension-sensitive quality index ($\text{FCI}_q \ge 0.95$) at each integer NIA from 8 to 20 m² ($n = 30$ matched shape templates per integer m², 390 shells per household) for a single commuter, couple, and parent and child under S0, S1, S2, matched extra-search catalogue S2, the tested compact commuter kit, and the selected larger couple kit (top row; shaded band highlights 13–16 m² for the couple). (D–F) Couple quality-scored capacity and size-band trade-offs (bottom row): (D) mean $\text{FCI}_q$ by integer area comparing the larger couple kit against the optimized catalogue (shaded band highlights 8–12 m²); (E) modeled 50% adequate area crossings ($A_{\min}$) with 95% template-cluster bootstrap confidence intervals (1000 resamples of the 30 shape templates); with the standard catalogue, S0 to S2 lowers $A_{\min}$ from 13.40 to 12.37 m² for a single commuter and from 19.58 to 17.07 m² for a parent and child, and S1 to S2 lowers it from 18.57 to 16.33 m² for a couple; and (F) enumeration counts at 13–16 m² (51/120 versus 30/120 adequate shells) and mean $\text{FCI}_q$ at 8–12 m² (0.448 versus 0.500). Kit dimensions and training and transfer summaries are shown in Figure S5 and Table S3.

Parametric kit tests show that shrinking furniture dimensions fails to improve on standard pieces for a single commuter (Section 2.9; Figure 6; Figure S5; Table S3). The best compact commuter kit did not beat the standard catalogue on quality-weighted capacity and reached adequacy on fewer Hong Kong model units (Figure S5; Table S3). Smaller beds, desks, and tables incur quality penalties without unlocking enough ultra-small homes.

For a couple, a larger parametric kit creates a clear trade-off across home sizes (Figure 6; Figure S5; Table S3). On the training units under matched search, mean quality differences over the catalogue had confidence intervals spanning zero, though adequacy edged higher (Table S3). Across the Hong Kong model units, the larger kit lowered minimum adequate area to 15.39 m² versus 16.12 m² for the optimized catalogue. It raised adequacy across the 13–16 m² band (51 versus 30 of 120 units), yet achieved zero adequacy below 13 m² and lowered quality scores in the smallest units (full counts and intervals in Figure 6 and Table S3). Furniture dimensions should therefore be chosen to fit the floor-area band rather than standardized across all compact homes.

## 4. Discussion

### 4.1. Interpretation Against Prior Work

Transformable furniture saves substantial floor area where static layouts hit geometric limits, yet its value depends on household composition and home size (Sections 3.2 and 3.3). Most observed compact homes already serve every scheduled activity with static furniture (Table 3). Equivalent-area gains therefore concentrate in two-person households of intermediate compact size. Compact product form drives most gains for a parent and child, whereas compact form and daily switching contribute almost equally for a couple (Section 3.4). In the tiniest units, however, even stowed or deployed clearances cannot fit (Figure 2; Figure 4). At the same time, homes of identical floor area vary widely in verified capacity (Figure 5), so fixed area cutoffs misclassify about half of observed two-person cases (Section 3.5; Table 4). Floor area alone is therefore an unreliable proxy for whether a compact home works. Schedule-aware geometric verification shows where furniture can substitute for space and where physical footprint remains binding.

These whole-home findings explain how large single-room gains relate to performance across a housing stock. Single-room design studies measure open floor space under a chosen room layout. Examples include Bu and Che Mat's [@bu2026compact] bedroom study showing roughly 60% more free activity area when a wall bed folds up, open-floor apartment comparisons [@elmurodov2026efficiency], and case-study projections of adaptive space efficiency [@goessler2023adaptive]. We tested an approximate $4 \times 3\text{ m}$ bedroom envelope and matched 12 m² analogue dwellings under single-person daily schedules (Section 2.9; Figure S6). In the approximate room, daytime body-free area stayed at 7.60 m² under both static and switched strategies because static furniture already met the full schedule without folding. Across the 12 m² analogues the change stayed small (Figure S6), and across all observed plans and generated shells the median change in daytime body-free area was 0 m² for both single-person schedules. Rather than contradicting single-room prototypes, this contrast reflects measure and scope. Maximizing open daytime space in one bedroom differs from fitting sleeping, work, dining, lounging, storage, cooking, and sanitary access across a whole home all day. Combining multi-state furniture, daily schedules, and independent access checks extends static space standards [@pedro2009dwellings; @ulrich2025minimum], empirical usability audits [@ozer2022dwelling; @freimane2022riga; @qaradaghi2022area; @rakhmatillaeva2025spatial], and ergonomic depth models [@zeng2026sbf]. It also complements Weber et al.'s [@weber2024hypergraph] carbon framework on effective space use.

Our results also bear on automated layout tools. Prior tools generate static or ergonomics-guided rooms [@merrell2011furniture; @yu2011makeithome; @sun2025layoutvlm; @li2026homeworld; @nieciecki2026comfortable; @xiang2026colayout] or design reconfigurable mechanisms and state transitions [@garg2016reconfigurables; @xiong2021motion; @fu2024magic; @liu2025diff; @zhang2025sceneexplorer; @xiong2026mafc]. Pairing optimization with a validator that shares no code with it made verified comparisons across time slots feasible for thousands of plans. We also asked whether a quick prediction from floor-plan geometry alone could replace layout testing for this study's comparisons (Section 2.9). It could not: on held-out Swiss Dwellings sites, none of the four geometry-only models we tested reached the prespecified ranking target (Figure S7; Table S4). The main comparisons therefore rely on explicit layout optimization and independent checks. A likely reason, which this comparison did not test directly, is that door swings, furniture packing and walking routes create sharp thresholds that summaries of plan geometry miss. Other learned models may perform differently.

### 4.2. Implications for Architectural Design and Housing Regulation

Expressing functional capacity in square meters gives housing regulators, architects, developers, and furniture makers concrete tools. Our area comparisons are classification tests, not models of any regulator's decision. The 45 m² two-person figure is a normative benchmark from housing research [@ulrich2025minimum], not a statutory rule. Applied to observed plans, it would exclude many homes whose layouts already serve two people's daily schedule (Section 3.5; Table 4). Hong Kong's statutory 8 m² minimum [@hksar2025basic] errs the other way: it passes many tiny units in which basic daily routines cannot fit. Rather than abandoning minimum area rules, regulators could add a performance-based compliance option. Compact homes near a statutory threshold could qualify by submitting an independently verified, collision-free, walkable layout for a stated occupancy and daily schedule. Reductions in minimum adequate area—such as the 2.24 m² couple switching saving in Hong Kong model units (Section 3.6)—indicate how much floor-area flexibility transformable interiors could justify.

For architects and developers, wide capacity spread among equal-sized homes shows that interior geometry matters as much as raw floor area (Section 3.5; Figure 5). As our partitioned Swiss Dwellings showcase demonstrates (Section 3.1; Figure 2), narrow rooms and poorly placed door swings can block both static and transformable layouts even in mid-sized compact apartments. Meanwhile, well-proportioned smaller units reach full couple adequacy with daily switching. Investment in transformable interiors is therefore best targeted at two-person compact homes of roughly 12–30 m² NIA, where static layouts hit bottlenecks and equivalent-area savings are large (Section 3.3). Single-person observed apartments rarely need it because static furniture already works, and ultra-small micro-units lack space for operating clearances. In addition, widening required walkways from 0.60 m to 0.90 m sharply lowers capacity (Section 3.4; Figure S4). Architects planning barrier-free or wheelchair-accessible compact homes must therefore allocate larger base footprints rather than relying on transformable furniture to absorb wider turning clearances.

For furniture manufacturers and modular fit-out providers, product design should match both household mechanism and floor-area band. Couples benefit almost equally from compact form and daily switching, so reliable, low-effort day–night wall beds matter most for them (Section 3.4). Parent-and-child households gain overwhelmingly from compact footprints without frequent switching. In single-item removal tests, dropping the drop-leaf table cost the most capacity for both two-person households (Figure S4). In ultra-compact markets, our Hong Kong kit tests show that dimensions should be chosen by floor-area band rather than sold as one-size-fits-all micro-living kits (Section 3.6). Larger couple furniture expands adequacy in the intermediate band while lowering quality in smaller units, whereas downsized commuter kits underperform standard catalogue pieces across the grid.

### 4.3. Limitations and Future Work

Three scope boundaries frame how these findings should be read and point to future work.

First, our task scope covers geometric fit rather than experiential quality. Functional capacity (FCI) measures furniture fit, clearances, and walkable reachability for scheduled activities. It does not measure acoustic or visual privacy, daylight, thermal comfort, ceiling-height perception, or resident satisfaction. Future post-occupancy surveys and immersive studies should pair geometric capacity and switching effort with resident wellbeing and real daily switching habits.

Second, our household and catalogue scope uses stylized schedules and representative product dimensions rather than full population diversity. Because plan rasterization, schedules, furniture libraries, optimization, and independent validation are decoupled in our open pipeline, future studies can swap in local time-use diaries, regional furniture catalogues, or 0.90 m assistive-mobility walkways (Figure S4) without changing the verification method.

Third, our Hong Kong setting scope reflects a controlled model grid rather than weighted city-wide totals. Hong Kong's 2021 Population Census documents widespread subdivided-unit living (Section 2.9; Table 1), but public tables omit the joint distribution of household size and unit area. Our Hong Kong findings therefore describe the controlled 8–20 m² template grid directly. Linking this pipeline with measured floor-plan surveys of occupied subdivided units is an immediate priority for policy calibration.

## 5. Conclusions

Across 2619 compact homes and four household schedules, transformable furniture saves substantial floor area where static layouts hit bottlenecks, yet its value depends on household type and home size. For RQ1 (Sections 3.2–3.4), most observed compact plans already work with static furniture, leaving the overall median equivalent-area gain at zero on observed plans. Savings concentrate in two-person homes of intermediate compact size, where, among observed plans that gain, median gains reach 6.21 m² for couples and 5.00 m² for parent-and-child households. Ultra-small units, by contrast, lack space even for transformable clearances. Couples benefit nearly equally from compact form and daily switching, whereas single-person and parent-and-child households gain mainly from compact form alone.

For RQ2 (Section 3.5), fixed floor-area cutoffs misjudge functional adequacy because room geometry creates wide capacity spread among equal-sized homes. A normative 45 m² two-person benchmark disagrees with the layout check on more than half of observed two-person cases, nearly always by excluding smaller homes whose layouts work, while Hong Kong's statutory 8 m² floor passes many unworkable micro-units. For RQ3 (Section 3.6), daily switching lowers couple minimum adequate area by 2.24 m² in Hong Kong model units, and furniture dimensions must be chosen by floor-area band rather than standardized across all compact homes. Together, these findings argue for supplementing statutory area minimums with independently verified, schedule-aware layout checks and focusing transformable design on two-person homes of intermediate compact size.

## Acknowledgments

During the preparation of this work the authors used GPT-6 in order to undertake the translation and polishing of part of the text. After using this tool, the authors have reviewed and edited the content as needed and take full responsibility for the content of the published article.

OpenAI Codex and Anthropic Claude were used to assist with research planning, development and review of computational scripts, and manuscript preparation. The reported results were computed with version-controlled scripts, and the layout results were evaluated using the independent geometric and reachability validator described in Materials and Methods.

## References

<!-- Stage 2 build note: Generate numbered ACS-style references in order of first citation from paper/references.bib using the official MDPI buildings LaTeX template (mdpi.bst) and Pandoc citation keys in this manuscript. -->
