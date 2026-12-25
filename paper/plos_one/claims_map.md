# Claims-to-evidence map (`paper/plos_one/manuscript.md`)

One line per claim in the Abstract, Section 1 (Introduction), Section 5 (Discussion) and Section 6 (Conclusions).
Status: `supported`, `conditional` (true only with the stated condition).
Paths are relative to the repository root; `results/r1/` holds the revision analyses. `scripts/19_r1_summaries.py` writes the summaries in `results/r1/display/`, and `scripts/19_r1_tables.py` rebuilds Tables 6–10, including the search criterion in Table 7, and Tables A–L in S1 Text. `scripts/21_r1_timed.py` writes Tables M–S and Figure S8.

## Abstract

| Claim | Evidence | Status |
| :--- | :--- | :--- |
| Transformable furniture is rarely tested across many homes and full daily routines. | `goessler2023adaptive`, `daglio2023housing`; Section 2 | supported |
| 2,109 observed plans from two repositories, including five geometric variants, two-thirds of them 40–50 m², and 510 generated dwellings; four schedules; three strategies; every layout checked by a separately implemented validator. | `results/tables/g4/T1.md`; `results/r1/bands.csv` (1,373 of 2,109); `results/r1/d2_counts.csv`; `src/fea/validate.py` | supported (plan records, not independent homes) |
| On observed plans, static furniture served the full schedule in 61–91% of cases, depending on the household. | `results/tables/g4/T4.md` (90.8, 89.1, 72.7, 61.0%) | supported |
| Switched furniture raised mean modeled capacity by 0.01–0.03 on observed plans. | `results/r1/h2.csv` (0.0087, 0.0108, 0.0242, 0.0288) | supported (stored layouts, all 2,109 plans) |
| Repeated searches support form effects for single persons and for the parent and child, and a time effect for couples; the couples' total is not established. | `results/r1/h2.csv` | supported (search criterion; not optimality) |
| The parent and child's gain from daily switching also passes but is very small. | `results/r1/h2.csv` (0.0017) | supported (search criterion) |
| Couples' weighted mean total gain on the same 200 observed plans and at the same time limit: 0.186 in one repeat and 0.022 in another with fewer simultaneous jobs. Section 4.4 also gives 0.019 (original runs) and 0.038 (four times the limit). | `results/r1/display/matched_scores.csv` (0.01915, 0.18627, 0.02189, 0.03755; same seed, weighted by source and area band) | supported (not comparable by subtraction with 0.0242 on all plans) |
| Median gain 6.21 and 5.00 m² among the 21% and 34% of cases with an identifiable positive gain; zero across all cases. | `results/tables/g4/T4.md`; `results/r1/bootstrap.csv` | conditional |
| With switched furniture, the 45 m² cutoff and the layout check differ for about half of observed two-person cases. | `results/r1/agreement.csv` (55.7, 52.7%) | conditional (area basis, τ) |
| Only 18 observed plans are below 20 m², and none is below 16.75 m². | `results/r1/bands.csv`; `results/corpus/corpus_units.csv` (minimum 16.75 m²) | supported |
| All 390 Hong Kong model units of 8–20 m² are generated. | `results/r1/generated_grids.csv`; `results/r1/grid_overlap.csv` | supported |
| The check omits daylight, ventilation, privacy, acoustics, thermal comfort, crowding and health and cannot justify lower minima. | Definition of FCI, `src/fea/metrics.py`; `whohousing` | supported |

## Section 1. Introduction

| Claim | Evidence | Status |
| :--- | :--- | :--- |
| Hong Kong's 8 m² minimum for recognition as a basic housing unit; phase one commenced on 1 March 2026, with transitional arrangements; other standards apply besides area; Ulrich's 30 m² (single), 45 m² (couple) and 60 m² (three to four people). | `hksar2025basic`; `bhurecognition`; `ulrich2025minimum` | supported |
| Better use of residential space can cut more carbon than envelope retrofits in many buildings of dense cities. | `weber2024hypergraph` | supported |
| Area alone is an incomplete guide to usability; functional standards assume static furniture. | `ozer2022dwelling`; `pedro2009dwellings`; `qaradaghi2022area`; `freimane2022riga`; `rakhmatillaeva2025spatial` | supported |
| Single-room and case studies report large benefits (about 60% more free activity area in one 12 m² bedroom: 5.0–5.5 to 8.0 m²; not a saving in dwelling area). | `bu2026compact` (Table 2); `elmurodov2026efficiency` | supported (single source for 60%) |
| Layout tools treat the sequence of states as a design output. | `xiong2021motion`; `zhang2025sceneexplorer`; `xiong2026mafc` | supported |
| 31,428 layouts, each fixing position and state in six slots (twelve for the couple). | `results/expA_f1/solutions.csv`; `config/households.yaml` | supported |

## Section 5. Discussion

| Claim | Evidence | Status |
| :--- | :--- | :--- |
| Gains concentrate in two-person households in smaller homes; in most observed plans static furniture already covers the modeled schedule. | `results/r1/bands.csv`; `results/r1/effects.csv`; `results/r1/h2.csv` | conditional (stored layouts; couples' total and form effects fail the search criterion) |
| Scores from the time-limited search differed between computing conditions: with the original job limits, the couples' total was 0.022 on observed plans (original 0.019) but 0.142 on generated shells (original 0.095). | `results/r1/display/matched_scores.csv`; `results/r1/display/matched_status.csv`; `reports/R1_DEVIATIONS.md` | supported (descriptive; one run per setting; no causal claim) |
| Static layouts for couples kept improving with longer searches (total effect changes by −0.1487 at four times the limit). | `results/r1/h2.csv`; `results/r1/display/matched_scores.csv` | supported |
| The index does not predict the area needed by one plan (40 and 55 of 60 matched; ρ 0.475 and 0.241). | `results/r1/e2.csv`; `results/r1/e2_pairs.csv` | supported (matched pairs only) |
| Daytime body-free area 7.60 m² in the approximate bedroom under both strategies; median change zero across the corpus. | `results/expR/reproduction.csv`; `results/expR/generalization_summary.csv` | supported |
| Activity-based generated layouts report 30.3–45.7% less area than conventional benchmarks. Not ranked against the area index: different denominator. | `zeng2026sbf` (Section 4) | supported |
| London: 61% below minimum dwelling size, 88% miss at least one requirement (n = 2,283). | `ozer2022dwelling` | supported |
| England: estimates of homes below a floor-area standard range from 21% to 55%; the lower figure considers under-occupancy. | `morgan2014space` (abstract, range); `ozer2022dwelling` (under-occupancy) | supported |
| 58.9% of observed plans are below 45 m²; about half of all observed plans are below it and pass the layout check. | `results/expA_f1/solutions.csv`; `results/r1/agreement.csv` (54.5, 51.7%) | supported |
| No geometry-only model reached the prespecified target. | `results/expC/metrics.csv`; `results/tables/g4/T6.md` | supported |
| Floor area below 13 m² and severe anxiety, severe depression and poorer health-related quality of life among caregivers in subdivided units (n = 413). | `chan2024caregivers` | supported (association) |
| Area reductions give no basis for lower minima. | Scope of FCI | supported |
| Transformable furniture most worth testing at about 20–40 m² for two persons. | `results/r1/bands.csv`; `results/r1/display/bands_ci.csv` | conditional (observed plans) |
| At 0.90 m walkways, services unreachable in 37–49% of tested plans. | `results/ablations/cases.csv`; `results/r1/display/walkway.csv` | supported |
| Removing the drop-leaf table cost every household more capacity than removing any other single item. | `results/r1/display/sensitivity_arms.csv` | supported (200 benchmark pairs) |
| In the 29.97 m² example, the search found no layout with a double bed and none in which switching helped. | `results/expA_f1/analysis/layouts/showcase/D1_73d0620e7f6c6cfcb072_H3_S*.json` | supported (layouts found, not a proof of impossibility) |
| Six limitations, including the shared instance-limit error. | `reports/DECISIONS.md` (D-40); `results/r1/selection.csv`; `results/r1/overlap.csv` | supported |
| No expert or resident has rated the layouts. | `results/r1/expert_full.csv` is a sampling frame only; no ratings exist | supported |
| Static couple capacity agrees to a limited degree with a published bedroom criterion; the other indices have no such comparison. | `results/r1/bedroom_convergence.csv`; `scripts/19_r1_criterion.py`; protocol in `reports/R1_DEVIATIONS.md` | conditional (shared geometry, near-ceiling scores, 873 ResPlan dwellings) |
| Leaving out the five marked ResPlan variants changes no search decision; near duplicates and shared developments in ResPlan remain unidentified. | `results/r1/d2_contrasts.csv`; `results/r1/d2_area.csv`; `scripts/26_r1_provenance.py` | supported (post hoc) |
| Resampling groups of similar ResPlan plans changes no decision on the 12 capacity contrasts in the cluster check; similar geometry does not identify an address or development. | `results/r1/group_counts.csv`; `results/r1/group_contrasts.csv`; protocol in `reports/R1_DEVIATIONS.md` | supported (post hoc; geometric groups only) |
| The bedroom comparison within area bands is conditional on the original numbers of plans in each band. | `results/r1/group_criterion.csv` (1,360, 1,341 and 1,353 of 2,000 draws valid; 1,600 required) | supported (no adjusted interval reported) |
| Without the five variants, some comparisons with the bedroom criterion no longer exclude zero. | `results/r1/d2_criterion.csv` | supported (exploratory) |
| A calculation without a raster found no overlap in the 96 drawn layouts. | `results/r1/vector_summary.csv`; `results/r1/vector_slots.csv`; `results/r1/vector_zones.csv`; `scripts/25_r1_vector.py` | supported (internal; routes, windows and doors not tested) |
| The validator detects violations of the written rules, including on 96 randomly drawn study layouts. | `results/r1/mutations.csv`; `results/r1/sample_mutations_summary.csv`; `scripts/19_r1_perturb.py` | supported (internal rules only) |

## Section 6. Conclusions

| Claim | Evidence | Status |
| :--- | :--- | :--- |
| Static furniture served the full schedule in 61–91% of observed cases. | `results/tables/g4/T4.md` | supported |
| Conditional medians with their shares; zero across all cases. | `results/r1/bootstrap.csv` | conditional |
| Form effects for single persons and for the parent and child, and a time effect for couples; the couples' total and form effects remain open. | `results/r1/h2.csv` | supported (search criterion) |
| About half differ from the 45 m² cutoff; about a third when the cutoff is lowered by 10%. | `results/r1/agreement.csv`; `results/r1/display/agreement_area_basis.csv` (34.5, 31.4%) | supported |
| In generated Hong Kong units, daily switching helped mainly couples. With layouts held fixed, the effect kept its direction and ranged from 2.23 to 2.47 m² across 100 random quality weightings. | `results/r1/crossings_precision.csv`; `results/r1/m2_ranges.csv` | supported (generated geometry) |
| Which couple furniture set scores higher depends on unit size and on the quality weights. | `results/g3_review_k3/hk_h3_size_bands.csv`; `results/r1/m2.csv`; `results/r1/display/hk_kit_reuse.csv` | supported |
| Findings do not support lowering minimum areas. | Scope of FCI | supported |
| Swiss Dwellings selection: at most five plans per site over the whole sample; 1,348 is the most this allows (377 sites kept whole, 803 plans; 109 larger sites, five each). | `src/fea/corpus.py` (`freeze_sample`), `config/project.yaml`, `results/corpus/corpus_units.csv`, `results/corpus/expA_sample.csv` | supported |
| Early runs at 5 and 15 s (Table L). | `scripts/17_r1_trials.py`, `results/r1/trials.csv` (`extra` = 0) | supported; early stress test only |
| Production shortfall on the 200-pair benchmark (Table S2, Part B). | `results/r1/display/benchmark_pairs.csv` | supported |
