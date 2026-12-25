# Interpretation of the repeated analyses

The observed and generated samples have different size distributions. A contrast that misses the search criterion remains a descriptive difference between stored layouts. Passing that criterion does not establish global optimality, behavioral adherence or a safe floor area.

## H2 · Stability of the three contrasts

Sample | Household | Total | Form | Time
---|---|---|---|---
observed | commuter | passes | passes | unresolved
observed | remote worker | passes | passes | unresolved
observed | couple | unresolved | unresolved | passes
observed | parent and child | passes | passes | passes
generated | commuter | unresolved | unresolved | passes
generated | remote worker | passes | passes | passes
generated | couple | passes | unresolved | passes
generated | parent and child | passes | passes | unresolved

Replacing unit draws with cluster draws while retaining the seed deviations changed 0 of the 24 decisions. The main rule uses the unit-plus-seed interval. The adjusted cluster tests cover the four observed totals. See `h2.csv`, `h2_seed.csv`, `h2_quality.csv` and `h2_agreement.csv`.

## Matching the same plans

The table follows the same 200 observed plans under the couple schedule with the project seed. The means use the source-by-area proportions of all 2,109 observed plans. They differ from the unweighted agreement measures and from the means measured directly on the full sample.

Run | S0 | S1 | S2 | Total | Form | Time
---|---:|---:|---:|---:|---:|---:
Archived 1× | 0.96909 | 0.97979 | 0.98824 | 0.01915 | 0.01070 | 0.00845
Repeat 1× | 0.77586 | 0.94929 | 0.96213 | 0.18627 | 0.17343 | 0.01284
Repeat 2× | 0.90772 | 0.96201 | 0.97309 | 0.06537 | 0.05429 | 0.01108
Repeat 4× | 0.94076 | 0.96891 | 0.97831 | 0.03755 | 0.02816 | 0.00939

The 4× minus 1× shift in the observed couple total (-0.14872) arises because S0 changed by +0.16490 while S2 changed by +0.01618. A narrow seed interval cannot account for that systematic change. Elapsed time is a resource limit and does not equalize work across machines or simultaneous jobs.

For both single-person schedules on generated shells, the full-sample time contrast passes the numerical rule. The 40 sampled shells showed no positive time contrast in the archive or in any of the five planned H2 repeats. The zero shift is therefore uninformative about the stability of a positive contrast. See `display/matched_scores.csv` and `display/matched_status.csv` for both stages. All the matched comparisons are exploratory.

Static searches for the couple schedule, counted without weights across the same 200 observed plans. All rows refer to the F1 search. A search at its cap may produce a new layout. Conversely the raw label `TIMEOUT_WITH_INCUMBENT` also occurs when the iteration limit is reached first.

Run | At clock limit, any status | Retained incumbent | Of these, at clock limit | Earlier 30th round | Other
---|---:|---:|---:|---:|---:
Archived 1× | 76 | 34 | 33 | 1 | 0
Repeat 1× | 164 | 121 | 121 | 0 | 0
Repeat 2× | 127 | 56 | 53 | 3 | 0
Repeat 4× | 92 | 33 | 23 | 10 | 0

Elapsed time within 0.1 s of the cap or above counts as reaching the clock limit. When the same run also reached the 30th round it is counted in the clock column only. See the diagnostic tables for each size class, including earlier search stages.

## C2 · Schedule changes

Among the 20 generated dwellings, extending the night by 25% gave the largest absolute change in the mean total contrast. For the couple schedule the mean went from 0.40233 to 0.23048 (-0.17185). The largest change in the adequate share occurred when storage demand rose by half. Under S1 for the couple schedule, the share went from 75.00% to 5.00% (-70.00 percentage points).

Among the 80 observed dwellings, extending the night by 25% gave the largest absolute change in the mean total contrast. For the couple schedule the mean went from 0.15306 to 0.10906 (-0.04400). The largest change in the adequate share occurred when storage demand rose by half. Under S2 for the couple schedule, the share went from 82.50% to 35.00% (-47.50 percentage points).

Sensitivity to stipulated demands cannot calibrate the prevalence of a routine. The full comparison, including unchanged schedules, is in `c2.csv`.

## E2 · Same-plan area increments

For the couple schedule, 40 of 60 cases reached the target. The search found no match for the other 20 with up to 20 m² of extra area. Among matches, the rank correlation was 0.475. The median difference between the tested increment and the curve estimate (increment minus estimate) was -1.00 m². The mean absolute difference was 3.49 m² and the median absolute difference was 2.64 m². Only 16 of the 40 matched estimates differed by 2 m² or less.

For the parent and child schedule, 55 of 60 cases reached the target. The search found no match for the other 5 with up to 20 m² of extra area. Among matches, the rank correlation was 0.241. The median difference between the tested increment and the curve estimate (increment minus estimate) was -1.00 m². The mean absolute difference was 4.89 m² and the median absolute difference was 3.23 m². Only 17 of the 55 matched estimates differed by 2 m² or less.

The check compares a population index with a new search on resized geometry. Even a high rank correlation would not establish equality in square meters. Failed searches remain censored. See `e2.csv` and `e2_pairs.csv`.

## I2 · Entrance sensitivity

Of 123 excluded plans, 63 had the entrance widened and 5 passed the new screen. Across the twelve schedule and strategy combinations, retaining the newly evaluable plans raised the adequate share by 0.09 to 0.18 percentage points relative to counting all exclusions as failures. Genuine restrictions and geometric coding effects remain indistinguishable in many plans. See `repair.csv` and `i2.csv`.

## M2 · Quality weights

For couples, switching lowered the fitted crossing in 100 of 100 supported Dirichlet comparisons, spanning 2.23 to 2.47 m². Against the extra catalogue search the larger couple kit lowered it in 90 of 100 supported settings, and the commuter kit lowered it in 0 of 100. The results depend on the component weights. They describe rescoring of the same assignments. See `m2_ranges.csv` and `display/m2_paired.csv`.

## Exploratory check of reused kit geometries

The reduced grid excludes the 30 units used to select kits and the 15 generated transfer units. Each size receives equal weight. Both series compare each kit with the catalogue given the same additional search budget. Positive differences favor the kit. The remaining units reuse template families. See `display/hk_kit_reuse.csv`.

Schedule | Area (m²) | Full n | Reduced n | Score difference, full | Reduced | Adequate share difference (pp), full | Reduced
---|---:|---:|---:|---:|---:|---:|---:
commuter | 8–20 | 390 | 345 | -0.03886 | -0.04729 | -15.90 | -17.95
commuter | 8–12 | 150 | 122 | -0.03328 | -0.04569 | -5.33 | -7.43
commuter | 13–16 | 120 | 103 | -0.06692 | -0.07880 | -32.50 | -36.54
commuter | 17–20 | 120 | 120 | -0.01777 | -0.01777 | -12.50 | -12.50
couple | 8–20 | 390 | 345 | -0.02283 | -0.02524 | +5.64 | +4.96
couple | 8–12 | 150 | 122 | -0.05138 | -0.05505 | +0.00 | +0.00
couple | 13–16 | 120 | 103 | -0.00233 | -0.00556 | +17.50 | +15.29
couple | 17–20 | 120 | 120 | -0.00766 | -0.00766 | +0.83 | +0.83

Adequate share differences are expressed in percentage points (pp). The larger couple kit has a lower mean score but a higher adequate share over the full 8–20 m² range under both selections.
