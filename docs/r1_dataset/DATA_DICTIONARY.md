# Data dictionary

Table paths below are relative to `results/`. The D1 door and window summary used by the generated-shell code is at `reports/schemas/D1_opening_dimensions.json` from the archive root. CSV files have headers. A missing numerical estimate is left empty. Flags and counts distinguish missing support, unavailable solver bounds, structural failures and measured zero effects.

## Keys, comparisons and units

- `unit_key` is an opaque dwelling or shell identifier. `group_id` is the site or template identifier when defined. D1 denotes Swiss Dwellings, D2 ResPlan and D3 generated shells. Observed plans combine D1 and D2. The separate Hong Kong template grid uses `shape` for clustering.
- `household` or `h` identifies the single commuter (H1), single remote worker (H2), couple (H3), parent and child (H4) or additional older-adult schedule (H5).
- `strategy` records S0 (static), S1 (transformable form with one state all day) or S2 (switching across slots). The total contrast is S2 minus S0. Form is S1 minus S0 and time is S2 minus S1.
- `nia_m2`, area increments, crossings and equivalent-area gains are in square metres. `area_m2` is the nominal model area or the center of a reference bin, depending on the file. Size bands include their lower limit. Generated areas are rounded to six decimals before binning.
- `fci_validator` or `score` gives the share of weighted scheduled demand served on the 0 to 1 scale. `tb` is the effort-weighted daily sum of changes, including the overnight transition. `fciq` is the Hong Kong quality-weighted score. `tau` is the comparison threshold. Proportions are fractions unless their names indicate percent.

## Individual observations

| Files | Content |
|---|---|
| corpus/corpus_units.csv, corpus/expA_sample.csv | Eligible, deduplicated roster and screening sample. The full source counts are in corpus/counts.csv. |
| expA_f1/solutions.csv | All 31,428 final validated scores with runtime, status and primary-bound flag. |
| expA_f1/analysis/layouts/showcase | Selected normalized geometries and final arrangements used for the three illustrative cases. |
| r1/conversion_platforms.csv, r1/conversion_exceptions.csv | Each system's agreement with the frozen source manifest, using the same source readers. The second file identifies discrepant records. Results are reported separately by system. |
| r1/rescreen.csv, r1/rescreen_archive.csv | The first screen used 2,741 exact public reconversion matches. The archive-backed screen covers all 2,742 selected units. |
| r1/archive_geometry.csv, r1/archive_counts.csv, r1/raster_checks.csv | Results and raster digests of the second comparison. Selected plans agree at the scoring resolution, including the single plan with different polygon fingerprints. |
| r1/production_diagnostics.csv.gz | Search statuses, objective, bound, relative gaps when defined, warm-start sharing and diagnostic event counts. |
| ablations/cases.csv | Matched controls and modifications. A structural failure in an altered geometry is scored zero and is flagged. |
| expB/algorithms.csv | Three standalone search methods on the benchmark pairs. Join the production scores using dwelling and schedule. |
| expC/predictions.csv, expC/metrics.csv | Prediction and evaluation records. Scores with only lower bounds have separate status flags. |
| expR/bridge.csv, expR/generalization.csv | Daytime body-free area differences and their relationship to the dwelling index. |
| g3_review/hong_kong/cases.csv, g3_review_k3/hk_kit_cases.csv | The 5,070 observations from 13 household and strategy combinations across 390 units. Extra-search S2 is labeled S2_kit in the source and S2_catalogue_optimized in the crossing files. |
| r1/m2_slots.csv.gz | Per-demand quality components enabling weight changes without re-solving. |
| r1/bedroom_dimensions.csv, r1/night_credit.csv | Room geometry measurements and the two day types' sleep credit in the bedroom comparison. |
| r1/sample_placements.json.gz, r1/sample_mutations.csv | Unaltered assignments and controlled validation tests on the 96-case stratified sample. The five defects within a case are dependent. |
| r1/allocation.csv, r1/trials2.csv.gz | Scheduled trials and solver outputs. H denotes seed and cap trials, C schedule changes, E static matches after rescaling, I repaired entrances. The id links to the allocation. Final marks the stage retained. Time is in seconds. |
| r1/storage_correction.csv | Records all 200 superseded C2 attempts by allocation id. Two initial scores are present when the consistency check halted an intermediate search. An empty pair marks a completed attempt also discarded under the correction rule. Never include either category as additional observations. |
| r1/storage_diagnostics.csv | Signed discrepancy ranges (model minus validator) among halted attempts. Compatibility means that a possible quantity of storage in the library accounts for the difference to within 1e−12. It does not establish the assignment that gave rise to the discrepancy. |
| r1/trials.csv | Historical 5 s and 15 s checks on nine dwellings. Only the 432 original-size runs (extra = 0) contribute. Use trials2 for the production-setting comparisons. |
| ablations/summary.csv, g3/area_summary.csv, g3_review_k3/hk_scenario_summary.csv | Selected historic reference values for internal numerical checks. The Hong Kong a_min column is the original maximum-likelihood fit. Use r1/crossings_precision.csv for the Firth results in the article. |

## Calculated estimates

The program rebuilds the within-population reference curves and all paired gain records under `expA_f1/analysis_p1/`. An equal score pair gives an exact zero. A positive difference outside the curve's support retains its lower bound and an unbounded upper endpoint. The lower and upper medians are identification bounds. They are distinct from the bootstrap intervals.

In `r1/`, `effects.csv` supplies paired contrasts, `curves.csv` and `bootstrap.csv` compare reference and interval choices, and `crossings_precision.csv` supplies Firth estimates. A rising in-range point is reported where supported. Intervals require at least 800 valid paired draws out of 1,000. `m2.csv` covers 113 weighting scenarios. `bedroom_convergence.csv` gives comparisons with and without area adjustment.

The `display/` subfolder contains the estimates used in tables and figures. `site_cap.csv` gives the Swiss selection counts. `sample_allocation.csv` gives the number in each source and area stratum and the share of its population. The balanced allocation and the full population have different compositions. `entrance_recovery.csv` keeps the evaluable and all-selected denominators separate. In `sensitivity_arms.csv`, each row is one household under one change. The paired crossing contrast requires four supported fits. The `matched_` prefix identifies the unmodified control. The `change_` prefix is the modified value minus that control. The `benchmark_summary.csv` shortfalls use all pairs and the below-best subset separately.

In `display/model_performance.csv`, each row summarizes a model, target, test population and household. The linear and tree predictions use double precision. The MLP and GraphSAGE predictions were originally emitted as single precision. Inference times are recorded measurements. A constant series has no rank correlation and a constant target has no coefficient of determination. The ROC area uses the 0.95 adequacy criterion for the two FCI targets. `display/training_transfer.csv` recomputes paired contrasts and their bootstrap intervals from the 990 training, transfer and Hong Kong kit comparisons.

H2 records contain multiple seeds at the production cap, paired cap shifts, combined intervals and the decision flag. C2 records use each rerun's own matched control. E2 retains unsuccessful searches through the 20 m² limit. I2 keeps the full screening denominator even after the entrance repair. The reported analyses are conditional on the stated schedules and furniture catalogue.

## Generated geometry

The 510 main shells and the 390-unit Hong Kong grid use the same 30 templates. Eleven areas are common to the two grids, giving 330 shared units. The models add two sizes at 17 and 19 m². `r1/generated_grids.csv` contains one row per distinct geometry. Its flags identify each grid and their intersection. `r1/grid_overlap.csv` summarizes membership by size. Join each generated JSON record by replacing the colon in its study key with an underscore. The full replay checks each main grid raster against the frozen digest and each scenario record against `scenario_hk/frozen_shells.csv`. Keep the two analyses separate.

## Reading the timed records

The allocation has one row per job. The trial table has one row per evaluated strategy and phase at a tested size. A job can have several such rows. Matching on `id`, `stage`, `strategy` and `extra` distinguishes trial records. Blank `extra` denotes an unscaled dwelling. The replay validates membership, order of the scaling tests, seeds, multipliers, caps, scores, validation flags and the choice of final phase against the allocation.

- `stage` is the original search A or the corrected search F1. In the two-person schedules an A record can supply a revalidated incumbent to F1. For summary calculations keep `final = True`. In the single-person schedules this retains A. Search diagnostics describe the recorded search, including any inherited solution indicated by `shared_from_strategy`.
- `mult` is the multiplier of the production limit and `cap` is the limit in seconds. Base limits are 120 s for plans up to 20 m² and 30 s for larger plans. The worker count and stride also depend on size. For E the settings follow the **tested** size at each step.
- `storage_scale` gives the number of integer ticks per unit of storage supply or demand in a timed search. Tenths suffice except in the two parent-and-child C2 storage perturbations. These use twentieths to represent 0.75 and 2.25 exactly. The 200 affected jobs have 1,200 rows across the two stages and three strategies. Early attempts at these settings are excluded.
- `score` and `tb` describe the accepted, validated assignment. `objective` and `bound` give the solver's recorded objective and bound. Where both exist, `gap` equals their absolute difference divided by the larger of one and the absolute objective. A missing gap is left empty. `at_bound` requires the capacity bound and zero transformation burden. This flag is reported separately from an OPTIMAL solver status.
- `allocation_hash` identifies the frozen study settings for the design. `config_hash` in the trial table identifies the settings of the current run. The schedule label and seed accompany the settings. `display/sample_allocation.csv` gives the number sampled and the full-population weight per source and area band.
- H compares three seeds at the base limit and the project seed at twice and four times the limit. In `h2_seed.csv`, r0 through r2 are the three within-plan contrasts at the production limit. Shifts are the longer-search contrast minus the first seed's base contrast. `h2.csv` distinguishes the unit-plus-seed criterion (`interpret`) from the additional cluster-plus-seed check (`cluster_gate`). The four primary observed totals alone have a Holm-adjusted cluster-plus-seed probability. Agreement and gap panels use the repeated sample. Shift means and mean SD use full-population cell shares.
- C contains only changed schedules. The common production-seed control comes from H with `in_c = True`, `mult = 1` and the project seed. `c2.csv` also lists variants that leave the baseline unchanged. The mean and the adequate shares use equal weights within each of the two subsets. Differences in fractions become percentage-point changes on multiplication by 100.
- E keeps both successful and unsuccessful test increments. In `e2_pairs.csv`, `curve` is the reference index in m², `extra` is the successful upper endpoint in m² and `censored` denotes no match in the tested sequence. A censored record has no numerical endpoint. The agreement statistics in `e2.csv` use successful matches.
- I tests the recovered observed plans. `i2.csv` gives shares in retained plans and lower bounds in all selected observed plans. `display/entrance_recovery.csv` also gives the share among retained and newly evaluable plans together.

## Reuse of kit selection cases

`expK/active_shell_sets.csv` lists the 30 kit-selection units, the 15 generated transfer units and 15 observed transfer plans. The first two sets are disjoint subsets of the 390-unit scenario. In `r1/display/hk_kit_reuse.csv`, `full` uses all 390 and `omit_45` excludes both sets of generated units. Neither grid contains the observed transfer plans. Both use the stated quality penalties and the extra-search catalogue (`S2_kit`) for matched comparisons. The `q` columns give mean quality-weighted capacity. The `share` columns give the fraction reaching 0.95. Deltas are kit minus catalogue. Average the within-size means with equal weights across the integer areas in each row. The 8–20 m² row spans the other three bands. The two series retain common shape families.

## Weight scenarios and missing results

In `m2_slots.csv.gz` the six loss columns correspond to single and double wall-bed widths, desk width and deployed depth, and dining-table width and deployed depth. Multiplying the loss in each column by its weight gives the penalty for that dimension. For each credited demand the largest penalty is subtracted from one, floored at zero and multiplied by the demand credit. The sum over demands is the quality-weighted score of the existing layout. Wardrobe frontage affects storage capacity directly. Equal weights reproduce the original penalties. Setting all penalties to zero recovers the original capacity score. The twelve single-dimension perturbations and 100 six-component Dirichlet vectors are evaluated on the same saved layouts.

In `crossings_precision.csv` a row with `right = single` describes an individual strategy. For a pair, the point is the left crossing minus the right crossing. `point_unsupported` indicates that a crossing or contrast could not be estimated in range. `few_supported_draws` indicates a point supported in the observed data but fewer than 80% successful bootstrap draws. An interval is conditional on the supported draws. In `display/area_intervals.csv`, refit intervals include selection changes, fixed intervals hold the identified group and reference fixed, and the two all-pair medians are identification bounds.

## Illustration inputs

The `panels/index.csv` file links each of 20 projected views to its full-resolution source name, the packed file, the reference view if used, display dimensions in pixels and a digest of the decoded 8-bit RGB array. The SHA-256 digests in `VIEW_CHECKSUMS.csv` describe the original source files. They are separate from the projected RGB digests.

The full projection uses the entire 4:3 view and a Lanczos filter. Display dimensions are 1,260 × 945 pixels for the six Fig 3 views, 720 × 540 for twelve S2 Fig views and 912 × 684 for two S2 Fig details. To save space, night and dinner views use the corresponding daytime image with the same camera and furniture strategy. The `.delta` members contain PNG-encoded channel differences. Addition modulo 256 restores the exact projected bytes before plotting. The default run decodes and verifies every view in `analysis/results/renders3d`. The source records supply the plan coordinates and case scores used to assemble the plates.
