# S1 Dataset | Furniture, schedules and dwelling area

The analysis unit is a plan crossed with a household schedule and a furniture strategy. The 31,428 accepted records give 10,476 complete within-dwelling comparisons across 2,619 dwellings. A day type or a time slot is part of a layout record. Five of the 2,109 plans from the source repositories carry provider labels for geometric augmentation. The full run also recomputes a comparison excluding these records from the source-plan sample.

## Rebuild the quantitative results

Extract the complete ZIP into a new directory. Use a Python 3.12 environment. From the extracted directory, run the following commands. Package installation needs access to a Python package index or a local wheel collection. The analysis itself runs offline on a CPU. The tested stack used Python 3.12.10, NumPy 2.2.6, pandas 3.1.2, SciPy 1.15.3, scikit-learn 1.10.0, Matplotlib 3.11.2, Pillow 13.0.0, Shapely 2.2.0 and OR-Tools 9.15.6755.

```text
python -m pip install -r requirements.txt -c tested-versions.txt
python reproduce.py --verify-only
python reproduce.py --out reproduced --cores 4
```

`tested-versions.txt` lists the direct dependencies in the tested environment. If a release is unavailable on another platform, use the minimum requirements without the constraints file, record the installed versions and inspect the numerical checks. Use a fresh output name for each run. The program checks the supplied SHA-256 digests, copies only analysis inputs and code to a new workspace and derives the tables and figures there. The main inputs are validated layout scores, experimental assignment records, household demands, measured room dimensions and the trial results. The program recomputes the reference curves and area mappings, paired and clustered intervals, Firth crossings, schedule and search sensitivity, quality-weight scenarios, bedroom comparison, benchmark and supporting estimates. Each regenerated scalar table is checked against the released version. The time-limited solver is not rerun during this step.

A shorter display-only run with `python reproduce.py --quick --out display` uses the supplied estimates and refits the primary area references. Use the full run for an independent check of the summaries. Use `--no-plots` to omit figure production. A missing font may change text metrics or pixel hashes. Plotting uses Arial, then Liberation Sans or DejaVu Sans.

The full replay also checks nominal furniture and clearance rectangles directly from the 96 sampled assignments. It uses the released per-body overhang measurements for the comparison with the original room polygons. The two input plan collections are required to regenerate those measurements. See the data dictionary for the distinction between repeated slots and distinct item states.

The replay also rebuilds the two groupings of similar ResPlan layouts from the supplied counts and links, then recalculates the intervals. Computing these links anew requires the original ResPlan geometry. The groupings are exploratory checks for repeated geometry, separate from the exclusion of provider-marked variants.

## What to inspect

- `reproduced/generated` contains one normalized JSON record per distinct generated geometry. The 510 main shells and 390 Hong Kong model units share 330 geometries. The latter add 60 units at 17 and 19 m². The full replay regenerates these units from the configuration and the D1 opening summaries. The separate scenarios do not supply independent samples.
- `reproduced/tables` contains the numerical bodies of main Tables 6–10 and Tables A–S in S1 Text and the two unnumbered comparisons of sampling and screening as Markdown. Split parts of Table 8 are distinct files. SC2 and SC3 contain the sampling and exclusion comparisons. SL records the early short-budget checks and SM–SS contain the production-setting sensitivity analyses. Seven UTF-8 CSV files contain the rows of S1–S4 Tables in publication order. S2 Table has two parts and S3 Table has three. Model error and ranking metrics are calculated from case-level predictions. The elapsed inference times and solver times are measurements taken during the original runs. Introductory descriptions, literature, rationale and study settings are given in the article and configuration files.
- `reproduced/figures` contains Figs 1–7 as RGB TIFF and PDF, along with their chart data and gray proofs. Fig 1 uses the archived coordinates of the 18 m² example.
- `reproduced/supporting` contains the figure plates for S1–S8 Figs and the supporting chart data. S2 and S4 Figs each have two pages.
- The archive includes 20 print-size orthographic views for Fig 3 and S2 Fig. The default run restores them, checks the RGB values and assembles both illustrations. Plotting code generates the plans, scores, annotations and page layouts. It does not run Blender. For an independent check starting with the full 2,400 × 1,800 source renders, run `python reproduce.py --out with_views --views /path/to/results/renders3d`. The optional folder contains `stills` and `polish`. The program checks the originals against `VIEW_CHECKSUMS.csv` and generates the print-size views from them.
- The 7,440 scheduled jobs are distinct from a supplementary set of 960 repeats on the same inputs with fewer simultaneous jobs. `matched_scores.csv` and `matched_status.csv` in the regenerated `display` directory compare the runs with the historical records. These data allow a check of search sensitivity without rerunning the optimizer. See the dictionary for the unit of counting and the two stages.
- `reproduced/analysis/results/r1` contains the regenerated machine-readable estimates. `reproduction.json` lists checked row counts, runtimes and output digests. Separate logs under `reproduced/analysis/logs` record each step.
- `DATA_DICTIONARY.md` maps the main inputs and estimates. `FILE_CHECKSUMS.csv` distinguishes inputs, analysis programs, estimates to reproduce and documentation. `DATA_TERMS.md` gives the public data sources and terms.

The full software and instructions for rebuilding the study geometry and running new searches are available in the [study repository](https://github.com/Casey-sketch-cyber/research). Repeating the optimization requires the public source datasets. The original input archives, product imagery and complete residential geometries are not redistributed in this compact file. New time-limited runs can give different incumbents.
