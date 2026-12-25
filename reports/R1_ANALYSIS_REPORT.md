# Revision analysis record

## Which results to use

Start with the [analysis of search, schedule and area sensitivity](R1_INTERPRETATION.md). The [numerical index](../results/r1/SUMMARY_FOR_WRITING.md) gives the values, sample sizes and source table for each analysis. The first report, at revision `3398e71`, describes limited trials on nine units before the original archives were available.

The [initial plan](R1_ANALYSIS_PLAN.md) and [amendments](R1_DEVIATIONS.md) record the timing of the design choices. The primary family consists of the four observed mean S2 − S0 contrasts, designated during revision. The frozen validated values determine the point estimates. The additional experiments measure sensitivity to the search, schedules and geometry. The other contrasts and all minimum-area calculations are exploratory.

The [reconstruction audit](R1_REBUILD.md) gives input agreement, [reproduction instructions](../docs/REPRODUCING.md#revision-replay) give commands and hardware, and the [data dictionary](../docs/r1_dataset/DATA_DICTIONARY.md) identifies keys, denominators and missing values. The second pass supersedes the original small-sample checks wherever indicated below. All paths in the following table start at `results/r1/`.

| Question | Evidence for the revision | How to read it |
| --- | --- | --- |
| A, B · Size and source | `bands.csv`, `overlap.csv`, `grid_overlap.csv` | Present observed and generated results separately. The Hong Kong scenarios and main shells share 330 units. |
| C2 · Schedules | `allocation.csv`, `c2.csv` | Matched reruns on 80 observed and 20 generated plans. The unchanged cells reuse the matching baseline. Describe this balanced sample without extrapolating to population frequencies. |
| D · Equivalent area | `curves.csv`, `bootstrap.csv` | Report the identified fraction, conditional positive-gain median and all-pair bounds together. A new population curve and a fixed identified subset answer different uncertainty questions. Use the corrected first crossing for ties on isotonic plateaus. The initial comparison is in `curves_initial.csv`. |
| E2 · Static matches | `e2_pairs.csv`, `e2.csv` | Sixty identified cases per two-person schedule. The upper end of a successful bracket is a tested increment. Show cases with no match through +20 m² separately. |
| F · Threshold crossings | `crossings_precision.csv`, `agreement.csv` | Firth logistic results at 0.90, 0.95 and 1.00. Require both fitted crossings within range for a change. Intervals require at least 800 of 1,000 paired cluster draws and describe the supported draws. |
| G · Geometric checks | `mutations.csv`, `sample_mutations.csv`, `production_diagnostics.csv.gz` | In addition to the constructed checks, five defects were injected separately into each of 96 sampled layouts. All 480 triggered the target flag and rejection. All control layouts passed. The retained diagnostic traces cover intermediate checks, with repeat events possible. No complete history of development failures was recovered. |
| G · Nominal dimensions | `vector_zones.csv`, `vector_slots.csv`, `vector_summary.csv` | No collisions in 10,356 body pairs or 24,813 strip–other-body comparisons over 720 slots. Five of 554 distinct item states had positive overhangs, at most 1.041 × 10⁻⁹ m². None exceeded the 10⁻⁸ m² tolerance. No linear partition crossed a body interior. The same scheduled arrangements can recur across slots. This check omits paths. |
| H2 · Search variability | `h2.csv`, `h2_seed.csv`, `h2_quality.csv`, `h2_agreement.csv` | Apply the pre-specified rule separately by sample, schedule and contrast. Report raw objective gaps where a bound exists, keeping retained layout scores and capacity bounds distinct. |
| Matched searches | `matched_archive.csv.gz`, `display/matched_scores.csv`, `display/matched_status.csv` | Match the original A and applicable F1 stages against every repeat. Read the final scores separately from the status of the target solver. |
| I2 · Selection and screening | `selection.csv`, `exclusion.csv`, `repair.csv`, `i2.csv` | Repeat the screen for all 123 exclusions and search the five recoveries. Retain all selected homes in the denominator when comparing this scenario with the all-fail bound. |
| I · ResPlan provider labels | `d2_counts.csv`, `d2_contrasts.csv`, `d2_area.csv`, `d2_criterion.csv` | Five of the 2,109 source plans are marked as augmentations. Excluding them changed no search decision, although some secondary intervals in the bedroom comparison crossed zero. See the [provider labels](https://github.com/m-agour/ResPlan/blob/e2b78fe069aee1ab1e1828a612743f308e3c32a7/split.json). |
| I/J · Similar ResPlan geometry | `group_counts.csv`, `group_contrasts.csv`, `group_criterion.csv` | At both grid sizes 61 of 873 records belonged to 29 groups with multiple members. The 12 observed decisions did not change. The area-standardized bedroom comparison lost support in too many draws to give an interval when whole groups were sampled. |
| J · Clustering and multiplicity | `effects.csv`, `h2.csv` | Compare unit and site resampling. The four primary tests use Holm adjustment. The combined unit and seed criterion and the supplementary cluster and seed analysis have different purposes. |
| K · Switching effort | `burden.csv` | Show effort-weighted changes by schedule and area band, including the association with the curve index. The score assumes switching as specified. |
| L · Related criterion | `bedroom_cohort.csv`, `bedroom_convergence.csv`, `expert_full.csv` | The bedroom comparison uses a rule from published work on the same plans. The random sample supports future assessment. Neither source supplies observed ratings. |
| M2 · Component weights | `m2_verified.csv`, `m2_slots.csv.gz`, `m2_ranges.csv`, `display/m2_paired.csv` | Recovered 5,070 original assignments. Rescore under 113 choices of weights with placements and service held fixed. |
| N2 · Reproduction | `match_corpus.csv`, `archive_counts.csv`, `raster_checks.csv`, `allocation.csv` | Reconcile public conversion, archived inputs and solver masks separately. Compare all job settings before repeating the searches. The two system-specific manifest checks are in `conversion_platforms.csv` and `conversion_exceptions.csv`. |

### Similar records and resampling

The two ResPlan comparisons implement the [specified supplementary diagnostic](R1_DEVIATIONS.md). There were 34 linked pairs at 128 cells and 35 at 64 cells, with 29 pairs common to both lists. Each partition had 841 groups. Two of the five marked variants were linked at each resolution. At the two resolutions the largest absolute change to an endpoint of any observed cluster-plus-seed interval was 0.00024 and 0.00043 respectively. All four Holm-adjusted values for the total contrasts still rounded to 0.002. The groups indicate similar geometry. They do not establish that records represent the same home.

The window-based bedroom check for couples illustrates the effect of small cells. The 28–30 m² band had two plans on either side of the criterion. Drawing whole components, then comparing the groups at the original band weights, preserved both sides in all contributing bands in 1,360 of 2,000 draws at 128 cells and 1,341 at 64 cells. Even the singleton control had only 1,353 valid draws. All were below the 1,600 required for reporting these adjusted intervals. The unadjusted comparisons retained all draws. The main standardized intervals therefore describe uncertainty conditional on the original cell sizes, not uncertainty in which cells have support.

## Trial accounting

The allocation covers 7,440 jobs. H2 comprises 240 units, four schedules and five seed–budget combinations. C2 uses 2,500 jobs for changed schedules. E2 has 120 searches over area increments. I2 has 20 jobs. One job can include several strategies, the initial and corrected configurations and several scale factors. The `final` flag in `trials2.csv.gz` selects the retained configuration for a given strategy and step. H2 uses 14,400 such records. The 2,880 matched reference-setting comparisons use the project seed and 1× cap.

| Experiment | Jobs | Strategy records across stages | Retained stage |
| --- | ---: | ---: | ---: |
| H2, repeated searches | 4,800 | 21,600 | 14,400 |
| C2, altered schedules | 2,500 | 11,100 | 7,500 |
| E2, same-plan scaling | 120 | 1,792 | 896 |
| I2, entrance recovery | 20 | 90 | 60 |
| Scheduled total | 7,440 | 34,582 | 22,856 |

All assigned jobs have a validated result. In two C2 storage conditions for the parent and child, the original integer model rounded 0.75 to 0.8 and 2.25 to 2.2. The score check stopped 9 and 44 attempts, respectively. Under the [recorded correction](R1_DEVIATIONS.md#c2-storage-arithmetic-correction-before-reanalysis-24-december-2026-2122-utc), all 200 attempts in those two conditions were set aside, including the 147 that had completed. The repeated jobs represent storage in twentieths and supplied all 1,200 records for these settings. The other 7,240 job records are unchanged. See [attempts by job](../results/r1/storage_correction.csv) and [differences by condition](../results/r1/storage_diagnostics.csv).

## Interpreting search sensitivity

The search rule requires a combined interval excluding zero and an absolute frozen contrast strictly larger than **both** absolute endpoints of the 4× minus 1× interval. The shift uses the matched seed within each unit and the original population shares by source and area. Doubling the time limit is a separate sensitivity analysis. Failure of either condition leaves the contrast unresolved. This criterion cannot prove global optimality or predict residents' behavior.

Among the 12 contrasts on observed plans, the two effects of daily switching for single-person schedules and the total and form contrasts for couples failed the rule. Of 12 generated contrasts, eight passed. Two of these passes warrant particular caution. None of the 40 sampled shells showed a positive switching effect for either single-person schedule in the archive or the five scheduled searches. A zero estimated change in this subsample gives no evidence about reproducibility among shells with positive gains.

The [matched comparison](R1_INTERPRETATION.md#matching-the-same-plans) separates changes in layout scores across runs on the same dwellings from differences due to sample composition. The additional 960 jobs at the smaller historical job-pool limits are exploratory. They use the same 240 units and four schedules as H2, at the project seed and the original time budget. Their records are kept separate from the scheduled counts above. They do not change the primary results or any decision.

In the [comparison at equal nominal time limits](R1_INTERPRETATION.md#exploratory-comparison-at-equal-nominal-time-limits), the standardized mean total contrast for couples on the same 200 observed plans changed from 0.18627 to 0.02189 as the pool limits decreased. The archived mean on these plans was 0.01915. On the 40 generated shells the same comparison changed from 0.23458 to 0.14160, against an archived value of 0.09528. There was a positive switching gain on one shell for the commuter and none for the remote worker in this additional run. The separate runs also differed in host load and scheduling. These comparisons cannot identify the causal effect of concurrency.

## Historical checks retained for audit

The first pass began with plan `de87578`. The available example geometries yielded nine dwellings across five observed and four generated cells. The 432 original-size records in `trials.csv` provide the 5 s and 15 s stress test in the supplement. A discarded pilot exposed an inconsistent assignment after a schedule edit. The corrected score calculation removes the inapplicable demand for the structural variant. The historical `uncertainty.csv`, `schedules.csv` and early `scaling.csv` describe those restricted tests. Use H2, C2 and E2 for the production budgets.

The initial aggregate-weight envelope in `weight_bounds.csv` predates access to the slot records. The initial assessment list in `expert.csv` was restricted to illustrative images and has been replaced by the stratified draw in `expert_full.csv`. The first screen in `rescreen.csv` covered exact reconversion matches only. The archive and mask checks now cover the entire selected sample.

The parametric monotone sensitivity uses a bounded logistic least-squares fit after an unconstrained iteration failed. The intercept ranges from −100 to 100 and the slope from 0 to 10, with a limit of 5,000 evaluations. The synthetic path-width checks use an inward rounding rule, so widths from 0.55 to 0.59 m all test five cells. Effects below that spatial resolution remain untested.
