# Evaluating transformable furniture in compact housing

This repository compares furniture strategies for four stipulated household schedules in 2,109 observed floor plans and 510 generated dwellings. A separate Hong Kong scenario uses 30 shape templates at 13 sizes. The analysis asks how much of each schedule a dwelling can serve under each strategy. It does not test health, privacy or compliance with a minimum housing standard.

## Reproduce the revised study

| Goal | Start here |
|---|---|
| Follow the analysis from raw geometry or from validated scores | [Revision workflow](docs/REPRODUCING.md#revision-replay) |
| Identify the inputs to the numerical tables and plots | [Data dictionary](docs/r1_dataset/DATA_DICTIONARY.md) and [offline replay](docs/r1_dataset/README.md) |
| Inspect the sample and input matches | [Reconstruction audit](reports/R1_REBUILD.md), [site sampling](results/r1/display/site_cap.csv) and [replication allocation](results/r1/display/sample_allocation.csv) |
| Check the definitions and statistical decisions | [Analysis plan](reports/R1_ANALYSIS_PLAN.md) and [design amendments](reports/R1_DEVIATIONS.md) |
| Follow the revision results and limits | [Trial accounting](reports/R1_ANALYSIS_REPORT.md), [interpretation](reports/R1_INTERPRETATION.md) and [numerical index](results/r1/SUMMARY_FOR_WRITING.md) |
| Inspect results and figure inputs | [Numerical results](results/r1/) and [display tables](results/r1/display/) |
| Inspect the paper sources | [Article](paper/plos_one/manuscript.md), [methods supplement](paper/plos_one/S1_Text.md), [supporting legends](paper/plos_one/supplementary_legends.md) and [claims and evidence](paper/plos_one/claims_map.md) |
| Check rights and attribution | [Source terms](docs/r1_dataset/DATA_TERMS.md) and [software license](LICENSE) |

The current numerical records use the F1 comparisons and the P1 reference curves with explicit identification limits. The revised crossing analysis uses Firth fits. The revision repeats the timed searches on 240 dwellings and examines schedule changes, same-plan scaling and screening. The 5 s and 15 s trials are earlier exploratory checks.

The archived files under `paper/plos_one/submission/`, the earlier writing notes and `scripts/16_build_plos.py` refer to the previous six-figure article. For the revised seven-figure study, use the source links and the revision replay above. The archive preserves the earlier version for comparison.

## Original project records

These documents describe the development phases, initial experiments and internal acceptance checks. The workflow above describes the later statistical and reproducibility work.

| Document | For whom | What it is |
|---|---|---|
| [`docs/RESEARCH_PLAN.md`](docs/RESEARCH_PLAN.md) | Everyone | Research questions, hypotheses, metric definitions, data, method, experiments, schedule |
| [`docs/PROCEDURES.md`](docs/PROCEDURES.md) | Codex / engineer | Step-by-step operating procedures per phase, with acceptance checks |
| [`docs/DELIVERABLES.md`](docs/DELIVERABLES.md) | Codex and reviewer | What to push, file schemas, review gates G1–G4 |
| [`AGENTS.md`](AGENTS.md) | Codex | Working rules, integrity rules, conventions (Codex reads this automatically) |
| [`config/`](config/) | Codex | All parameters: project, furniture library, household schedules |
| [`data/README.md`](data/README.md) | Codex / author | Dataset sources and download paths (all open, no application needed) |

### Development and writing records

The original [paper brief](docs/PAPER_STORY.md), [writing guide](docs/WRITING_GUIDE.md) and [illustration specification](docs/FIGURE1_SPEC.md) document earlier drafts. The [G3 results report](reports/GATE_G3.md) and [G4 release report](reports/GATE_G4.md) describe the original computational package.

```
Codex: Phases 0–4  → push → GATE G1 (data & corpus)  → review in reviews/G1_review.md
Codex: Phases 5–6  → push → GATE G2 (method & pilot) → review
Codex: Phases 7–11 → push → GATE G3 (results)        → review
Codex: Phase 12    → push → GATE G4 (final package)  → review → author writes the paper
```

### Earlier results

The [2026-11-11 F1/F2/F3 review](reviews/phase07_review_F.md) approves corrected experiments and continuation to G3. Its P1 support-boundary reporting correction is now complete. Follow the [current implementation and evidence status](reports/phase_07_F1_F2_F3.md).

F1 has completed all 15,714 corrected H3/H4 solves in 18.498 hours. The combined 31,428-case evidence validates. F2 numerical analysis, both figures and all 33 original layout examples are accepted; see the [F1/F2 results report](reports/phase_07_F1_F2_results.md). F3 completed all 1,044 H3 cases over the same 348 small units in 8.398 hours; saved-layout checks, paired sensitivity analysis and figure review passed. See the [F3 results report](reports/phase_07_F3_results.md). The B benchmark independently validated all 600 outputs across 200 pairs and three algorithms. The D indicator analysis passed on 2,619 units and 10,476 unit–household pairs. See the [B results](reports/phase_08_B_results.md) and [D results](reports/phase_09_D_results.md). The R supporting analysis passed independent checks on 16 approximate reproduction cases and 10,476 main layouts. F11 has been visually checked. [R results](reports/phase_09_R_results.md).

The fixed-sample [ablations](reports/phase_09_ablation_results.md), grouped [surrogate evaluation](reports/phase_10_C_results.md), reduced H1/H3 [kit design](reports/phase_11b_K_results.md) and [Hong Kong shell scenario](reports/phase_11_HK_results.md) all passed their acceptance checks. The scenario covers 390 model units from 30 templates at 13 integer sizes.

The original plotting inputs are in the [P1 results](reports/phase_07_P1_results.md) and [analysis_p1](results/expA_f1/analysis_p1/). The identified gains and lower bounds supersede the earlier F2 area summaries. The revised intervals and threshold crossings are in [the numerical results](results/r1/).

Original A/A1 and fixed-left A2 remain historical records. Their H3/H4 results are superseded by F1, and the old FEA-minus-own-area saving metric is retired for all households. Their reports retain historical statements and hashes; do not use those statements as the current execution status. E1–E3 evidence and compatible H1/H2 scores remain available.

| Gate | Status |
|---|---|
| Task L literature | [Retrieved snapshot screened](reports/novelty_check.md#systematic-confirmation-task-l--g3); access gaps documented |
| G1 data & corpus | Reviewed; geometry refresh and E1 selection are documented |
| G2 method & pilot | Approved continuation; frozen production settings retained |
| G3 results | [K3 approved](reviews/G3_review_round3.md). |
| G4 final package | [Approved](reviews/G4_polish_review.md) |

The [execution budget](reports/COMPUTE_BUDGET.md) records measured times and the reduced K scope. The [second G3 review](reviews/G3_review_round2.md) accepts the revised solver comparison and Hong Kong rescoring. The [K3 report](reports/phase_11d_K3.md) records the subsequent fixed-kit comparison.

## License

The software uses the [MIT license](LICENSE). The [data terms](docs/r1_dataset/DATA_TERMS.md) describe the underlying sources, transformations and attribution.
