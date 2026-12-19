# Claim and evidence index

All paths relative to the repository root. Manuscript headings refer to the revision.

|Claim and location|Evidence and limit|
|---|---|
|Abstract, 1, 3.1 and 6. Source coverage, counts and NIA|results/corpus/corpus_units.csv, results/expA_f1/solutions.csv, results/r1/bands.csv, results/r1/selection.csv. Observed plans overlap only part of the generated grid.|
|Abstract, 1 and 2. Activities, constraints and literature|config/households.yaml, config/furniture.yaml, paper/references.bib, reports/R1_REFERENCE_CHECK.md. Scenarios are stipulated.|
|Abstract, 4.1 and 5.3. Selection and generalization|results/r1/overlap.csv, exclusion.csv and selection.csv in the same folder. One-room status is a proxy.|
|Abstract, 4.2, 5 and 6. Paired differences and stress rule|results/r1/effects.csv, uncertainty.csv, proof.csv, quality.csv and configuration.csv. Sampling and computational uncertainty are distinct.|
|4.3 and 5.3. Behavior and switching|results/r1/schedules.csv, older.csv, burden.csv and bands.csv. No household behavior data.|
|Abstract, 4.4 and 6. Conditional index and within-plan comparison|results/r1/curves.csv, bootstrap.csv, concordance.csv and scaling.csv, results/expA_f1/analysis_p1/area_gain_summary.csv. Conditional values are not predictions.|
|4.5. Area agreement and support|results/r1/agreement.csv and crossings.csv. No classification of regulations as correct or incorrect.|
|4.6 and Abstract. Model geometry and dimensional scores|results/g3_review_k3/hk_scenario_summary.csv, results/r1/weights.csv and weight_bounds.csv. Generated templates only.|
|5.1 and 6. Free floor versus service|reports/phase_09_R_results.md, results/expR, paper/references.bib. Areas exclude furniture bodies only.|
|Abstract, 5.2 and 6. Scope of minimum standards|reports/R1_REFERENCE_CHECK.md, src/fea/metrics.py, scripts/phase11_kit_validator.py. Health and environmental dimensions are absent.|
|5.3. Internal checks|results/r1/mutations.csv, tests/test_r1.py, src/fea/validate.py. Shared inputs and scoring prevent an external validation claim.|