# Data dictionary

All paths below are relative to `results/`. CSV files have headers. A missing numerical estimate is left empty. Flags and counts distinguish missing support, unavailable solver bounds, structural failures and measured zero effects.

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
| r1/trials.csv | Historical 5 s and 15 s checks on nine dwellings. Only the 432 original-size runs (extra = 0) contribute. Use trials2 for the production-setting comparisons. |
| ablations/summary.csv, g3/area_summary.csv, g3_review_k3/hk_scenario_summary.csv | Selected historic reference values for internal numerical checks. The Hong Kong a_min column is the original maximum-likelihood fit. Use r1/crossings_precision.csv for the Firth results in the article. |

## Calculated estimates

The program rebuilds the within-population reference curves and all paired gain records under `expA_f1/analysis_p1/`. An equal score pair gives an exact zero. A positive difference outside the curve's support retains its lower bound and an unbounded upper endpoint. The lower and upper medians are identification bounds. They are distinct from the bootstrap intervals.

In `r1/`, `effects.csv` supplies paired contrasts, `curves.csv` and `bootstrap.csv` compare reference and interval choices, and `crossings_precision.csv` supplies Firth estimates. A rising in-range point is reported where supported. Intervals require at least 800 valid paired draws out of 1,000. `m2.csv` covers 113 weighting scenarios. `bedroom_convergence.csv` gives comparisons with and without area adjustment.

The `display/` subfolder contains the estimates used in tables and figures. `site_cap.csv` gives the Swiss selection counts. `sample_allocation.csv` gives the number in each source and area stratum and the share of its population. The balanced allocation and the full population have different compositions. `entrance_recovery.csv` keeps the evaluable and all-selected denominators separate. In `sensitivity_arms.csv`, each row is one household under one change. The paired crossing contrast requires four supported fits. The `matched_` prefix identifies the unmodified control. The `change_` prefix is the modified value minus that control. The `benchmark_summary.csv` shortfalls use all pairs and the below-best subset separately.

In `display/model_performance.csv`, each row summarizes a model, target, test population and household. The linear and tree predictions use double precision. The MLP and GraphSAGE predictions were originally emitted as single precision. Inference times are recorded measurements. A constant series has no rank correlation and a constant target has no coefficient of determination. The ROC area uses the 0.95 adequacy criterion for the two FCI targets. `display/training_transfer.csv` recomputes paired contrasts and their bootstrap intervals from the 990 training, transfer and Hong Kong kit comparisons.

H2 records contain multiple seeds at the production cap, paired cap shifts, combined intervals and the decision flag. C2 records use each rerun's own matched control. E2 retains unsuccessful searches through the 20 m² limit. I2 keeps the full screening denominator even after the entrance repair. The reported analyses are conditional on the stated schedules and furniture catalogue.
