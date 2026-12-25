# Reproducing the corpus and method pilot

Use Python 3.11 and a project-local virtual environment. Keep temporary files,
caches and outputs inside the project or another explicitly selected workspace.
Install `requirements.txt`, then install this package with `pip install -e .`.
`requirements.lock.txt` records the versions used for the recorded run.

From the repository root:

```sh
python scripts/00_env_report.py --config config/project.yaml
python scripts/01_download.py --config config/project.yaml
python scripts/02_inspect_schemas.py --config config/project.yaml
python scripts/02_accept_data.py --config config/project.yaml
python scripts/03_build_corpus.py --config config/project.yaml
python scripts/03_accept_corpus.py --config config/project.yaml
python scripts/04_check_furniture.py --config config/project.yaml
python scripts/05_schedules.py --config config/project.yaml
python -m pytest -q
```

Each phase command supports `--dry-run`. Downloads use partial-file resume and
publisher checksums where available. The corpus keeps per-unit checkpoints in
`data/interim/corpus/`, keyed by configuration and conversion-code hashes, and
bypasses fully completed sources. If conversion code changes, a new cache is
used; old outputs are never silently reused under changed geometry logic.

Only the sources listed in `config/project.yaml` are permitted. Their exact
download URLs and the pinned D2 revision are in `config/downloads.yaml`.
Raw archives, extracted data and all interim checkpoints remain untracked.
The complete normalized geometry is in the untracked
`data/processed/corpus_units.parquet`; the public corpus CSV contains scalar
attributes for every unit and an explicit inclusion/exclusion flag.

D1 is attributed to Swiss Dwellings (DOI 10.5281/zenodo.7788422); D2 to ResPlan;
D4 to Amazon Berkeley Objects; and D6 to the Hong Kong Census and Statistics
Department. Dataset licensing and links are recorded in the project config and
schema reports. No source-frame coordinates, property addresses or personal
contact details are exported. Opaque identifiers preserve within-source groups.

Read `reports/phase_02_corpus.md` before interpreting area values: D1 gross area
is missing, D2 metric calibration is an explicit review-approved assumption, and D3
gross internal area includes its fixed toilet and kitchenette. NIA (8–50 m²) is the primary area measure. Complete-dwelling and scale filters
precede deduplication and the frozen experiment sample. All D3 shells remain
recorded; experiment flags are explicit. No FCI or FEA outcomes are produced in these preparation phases.

Furniture checks compare broad product cohorts only and do not validate moving
states or clearances. Table T3 preserves author schedules without optional ATUS
calibration. Raw data must be present for observed-source loader tests; the G1
recorded suite ran with all required data and no skips. The G1 review and Q-12 addendum authorize the corrections followed by
Phases 5–6, stopping at G2. Later gates still require their stated review.

## Corrected G2 method and frozen pilot

The G2 rerun preserves the 20 reviewed pilot keys and regenerates D3 with the same parameters. Kitchens are walkable with blocked fixtures; sanitary doors and kitchen areas have separate targets. Source gap repair changes circulation, not NIA. Rebuild the corrected full corpus before preparing the pilot.

```sh
python scripts/03_blocker_audit.py --config config/project.yaml
python scripts/05_candidates.py --config config/project.yaml
python scripts/06_revision.py --config config/project.yaml --prepare
python scripts/06_revision_pipeline.py --config config/project.yaml --rerun
python scripts/06_cut_comparison.py --config config/project.yaml
python scripts/06_revision_report.py --config config/project.yaml --export --render --run-tests
```

The six full 240-case arms compare 8-worker 0.10/0.20 m anchors, then 1/2/4 workers at 0.20 m, then a 30 s limit at the selected worker count. The 60 s arms are the time-limit reference. The selection rule is fixed in the pipeline; cases are independently revalidated and feasible incumbents are shared in both directions before comparisons. Invalid cases remain in FCI distributions at zero. Numeric libraries use one thread per process. CP-SAT concurrency is 1, 3, 7 or 14 for 8, 4, 2 or 1 search workers respectively.

The cut/restart comparison uses the same 20 units with H1/S2, holding geometry, greedy, anchors and limits fixed. It records both first positive incumbent time and first positive independently valid CP-search result.

Long case runs have project-local checkpoints. A resumed result is explicitly ineligible for throughput measurement. The pipeline preserves published/interrupted arms and gives a fresh rerun a numbered suffix; a clean clone does not treat a committed summary as a locally completed experiment. Multithreaded CP-SAT may return different incumbents despite a fixed seed.

After inspecting at least six current complete renders, including H1 S0/S2 at 8 and 12 m², update the paths, hashes and factual observations in `reports/pilot_visual_review.json`. Diagnose any structural failure in `reports/pilot_access_notes.json`. Then run:

```sh
python scripts/06_revision_report.py --config config/project.yaml --write-report
```

That command verifies the inspected image hashes. Every final layout and normal-day render is published with its hash. Historical pre-review results remain under `results/pilot/baseline_g2/` and at commit 67af2ee; `03_review_report.py` is the historical G1 report writer, and the old `06_pilot.py`, `06_report.py` and `06_gate.py` describe the pre-correction pilot workflow. Use the revision commands for the corrected method.

The export records selected solver parameters, calibrates source-specific runtime to measured parallel throughput, adds 15%, and applies only the review-approved caps if Exp. A still exceeds 36 h. It preserves the uncapped sample and all valid D3 shells at NIA ≤20 m². Geometry-conversion config hashes remain provenance; the analysis config hash identifies the selected solve. Exp. K's separate workload projection is not a measured K result. Formal experiments remain unstarted until the author-requested review.

Before publication, stage only intended public files and run:

```sh
python scripts/check_publication.py --staged
```

The publication process additionally checks session-private terms supplied in
memory through an environment variable; do not save such terms in a config,
report, command file or commit. Use a neutral, nonpersonal Git author and
committer identity with an address such as `research-automation@example.invalid`.
Do not guess a GitHub noreply address: it can associate the commit with an
unrelated account. Existing upstream history is not rewritten.

## Revision replay

Two independent routes are available. For numerical summaries start with the released scalar results. For a new search use a separate working directory for source conversion and keep the release checkout intact. The [reconstruction audit](../reports/R1_REBUILD.md) distinguishes public and historical inputs. Sampling and inference are specified in [the analysis plan](../reports/R1_ANALYSIS_PLAN.md) and [subsequent amendments](../reports/R1_DEVIATIONS.md).

The revised study has seven main figures. The original six-figure typesetting routine in `scripts/16_build_plos.py` and the old exports were used with the earlier text. Use the commands in this section for the revised data, tables and figures.

### Environment and input archives

Windows (Python 3.12.10) hosted the full public build and statistical analysis. The timed experiments ran on x86-64 Linux (Python 3.12.3). The additional conversion and screening comparison ran separately on both systems. Both environments used OR-Tools 9.15.6755, Shapely 2.2.0, NumPy 2.2.6, SciPy 1.15.3 and pandas 3.1.2. The full build used PyArrow 26.0.1 for parquet output. The manifest-only checks read the conversion cache directly. Figures used Matplotlib 3.11.2. Use an isolated environment with the project dependencies and set `PYTHONPATH` to the checkout's `src` and `scripts` directories. The production environment recorded previously is distinct. Set the temporary, cache and plotting directories to writable locations in your working area. Limit OpenBLAS, MKL, OMP and numexpr to one thread per process for these runs.

| Study source | Provider | Archive SHA-256 |
| --- | --- | --- |
| D1 | [Swiss Dwellings 3.0.0](https://doi.org/10.5281/zenodo.7788422) | `382e528fae3220b7747f4e6bc7d79261fee1b5d4d7902f18c548c0e6f22ef80a` |
| D2 | [ResPlan](https://github.com/m-agour/ResPlan) | `f718de8865e51bbe93b49b584798e3c536ed6b4b8a5d32f01b56812f389aeb46` |

Obtain each archive from the provider under its terms. Use the supplied download command or supply the archives at `data/raw/swiss_dwellings/swiss-dwellings-v3.0.0.zip` and `data/raw/resplan/ResPlan.zip`. When the two archives are already in place, start with `--verify-only`. The downloader checks the study SHA-256 values on both paths before producing a manifest. A mismatch stops acquisition. Only continue with a successful verification in a fresh build directory. D3 and the Hong Kong grid use the generator and stored specification. No product photographs or meshes are needed.

### Public reconstruction

Let `ROOT` be the absolute checkout directory and `BUILD` a new absolute directory with copies of the same `config`, `scripts` and `src` trees. In a POSIX shell, beginning at the repository root, run the following commands after setting `BUILD`. Use the equivalent working directories on Windows.

```sh
ROOT="$PWD"
mkdir -p "$BUILD"
cp -R config scripts src "$BUILD/"
cd "$BUILD"
export PYTHONPATH="$BUILD/src:$BUILD/scripts"
python scripts/01_download.py --datasets D1 D2
python scripts/01_download.py --verify-only --datasets D1 D2
python scripts/02_inspect_schemas.py --datasets D1
python scripts/02_inspect_schemas.py --datasets D2
python scripts/03_build_corpus.py
cd "$ROOT"
export PYTHONPATH="$ROOT/src:$ROOT/scripts:$ROOT/tests"
python scripts/18_r1_verify.py "$BUILD" corpus
python scripts/18_r1_verify.py "$BUILD" hk
python scripts/18_r1_inputs.py "$BUILD" --cores 10
python scripts/18_r1_sample.py "$BUILD" --public
```

The staged conversion supports `--source-only D1`, `--source-only D2` and `--source-only D3` followed by a full invocation. An interrupted source can be resumed with the same command if configuration and reader signatures are unchanged. The working directory matters because `03_build_corpus.py` writes a new corpus manifest. Never run that step over frozen results. The two verification calls write comparison ledgers only under `results/r1`. The public-input check compares the fresh parquet records with the frozen mask digests. The last command reruns the entrance sensitivity, validates the exact allocation against `results/r1/allocation.csv` and places the verified and repaired inputs and `jobs.json` under `BUILD`. No original private archive is required for this route.

For the original audit only, the archived parquet subset was exported as one JSON object per line with its normalized geometry and manifest columns. `python scripts/18_r1_reconcile.py "$FORMAL" "$BUILD" "$ARCHIVE" --cores 10` compared it with both the original and regenerated records. The archive route used `python scripts/18_r1_sample.py "$FORMAL" --archive`. The public digest ledger was made with `python scripts/18_r1_inputs.py "$FORMAL" --record --cores 10`. Do not use the recording switch when verifying a fresh conversion.

### Comparing conversions across systems

An optional manifest check uses the same conversion, deduplication and selection stages as the full build. Start with a separate build on each system, verify the two archives as above, and run the following command in each build directory. The generator uses `reports/schemas/D1_opening_dimensions.json`, produced by schema inspection or supplied in the software release.

```sh
python scripts/03_build_corpus.py --manifest-only
```

For an additional check of the actual solver inputs, keep each build's completed conversion cache in place. On each machine set `ROOT` to the release with the frozen comparison tables and `BUILD` to the fresh conversion folder. Start the check from the unchanged release, using the same environment as for conversion.

```sh
cd "$ROOT"
export PYTHONPATH="$ROOT/src:$ROOT/scripts:$ROOT/tests"
python scripts/18_r1_inputs.py "$BUILD" --from-cache --cores 4
```

This option verifies the platform and library versions, source cache identifiers and complete source rosters before reading the selected plans. It repeats the empty screen and checks the walking coverage, all masks and the grid metadata against the same ledger used with the full build. It saves only the comparison in `results/corpus/cache_screens.csv` inside the new build. It cannot modify the reference ledger.

Bring `results/corpus/corpus_units.csv`, `results/corpus/conversion.json` and `results/corpus/cache_screens.csv` from each build to separate directories with the same relative paths. Return to the original release root, restore its Python path and run the comparison. `BUILD_A` and `BUILD_B` are the paths to the two builds. The command also accepts a single build.

```sh
export PYTHONPATH="$ROOT/src:$ROOT/scripts:$ROOT/tests"
python scripts/22_r1_portability.py "$BUILD_A" "$BUILD_B" --screens --out "$BUILD/check"
```

This check leaves the release roster untouched. It requires the same source conversion modules, configuration and exact key sets. It compares sampling, room counts, metadata, eligibility, area and available geometry fingerprints. Results for each environment are kept separate. For a manifest comparison alone omit `--screens` and the cache screen step. The full build is required to prepare the parquet inputs for subsequent optimization.

### Timed searches and diagnostics

On the revision host a 32-physical-core, 64-logical-CPU Intel Xeon Gold 6226R ran the CPU searches at reduced scheduling priority. No GPU was used. The driver runs at most 16 simultaneous four-worker small-dwelling jobs, then at most 64 one-worker jobs. Set a smaller core count on smaller hosts. Search limits are wall-clock limits, so a new run can differ even with the same seeds. Use a new build directory for an independent run. An interrupted run in the same directory reuses only completed jobs with matching identifiers and parameters.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 12 python scripts/18_r1_run.py "$BUILD" --cores 64 --workers 4 1 --kinds HCEI
python scripts/18_r1_inference.py "$BUILD"
```

There are 4,800 H2 jobs, 2,500 changed-schedule C2 jobs, 120 scaling searches and 20 recovered-unit jobs. A job may contain multiple strategies, the original and corrected passes and multiple area increments. H2 uses 240 dwellings × 4 households × 5 seed–budget settings. The C2 baseline is the matching H2 run for 100 dwellings, and unchanged schedule cells reuse that run. The scaling search takes the successful end of the first tested bracket to within 0.25 m², with unsuccessful cases censored at +20 m². The public table retains original and final phases, all tested areas and per-search diagnostics. `final` distinguishes the phase retained for statistical summaries.

The C2 storage changes require 0.75 or 2.25 units for the parent-and-child schedule. The current model uses integer twentieths for these two conditions and tenths elsewhere, including the unperturbed runs. A fresh invocation above runs each assigned job once at the appropriate precision. The earlier implementation rounded the two fractional requirements. Its scoring check caught a discrepancy during execution. The [correction protocol](../reports/R1_DEVIATIONS.md#c2-storage-arithmetic-correction-before-reanalysis-24-december-2026-2122-utc) excludes all 200 initial attempts for these conditions, including any completed ones. If a pre-correction cache is present, keep it separate. The current driver and inference script reject those entries.

### Supplementary run at the historical job-pool limits

Prepare a new, empty output from the verified geometry and the full job manifest. The staging command checks the manifest checksum and selects only the 960 original-seed H2 jobs at 1×. It copies no layouts or earlier solutions. Finish any other computation on this host before launching this comparison. The lower limit on simultaneous jobs is the only deliberate change from H2. It reproduces the historical concurrency limits, with independent solves in a pool of three four-worker jobs or fourteen one-worker jobs. Wall-clock load, the order of completions and machine differences remain uncontrolled.

```sh
python scripts/24_r1_concurrency.py --prepare "$BUILD" "$BUILD-pool14"
nice -n 12 python scripts/18_r1_run.py "$BUILD-pool14" --cores 14 --workers 4 1 --kinds H
python scripts/24_r1_concurrency.py --collect "$BUILD-pool14"
python scripts/23_r1_matched.py --pool
```

The diagnostic reads `matched_archive.csv.gz`, a projection of the archived A and F1 searches. If an original cache archive is available, `python scripts/23_r1_matched.py --archive "$ORIGINAL_LAYOUT_ARCHIVE" --pool` checks both stages against the frozen solution tables and extracts those scalar records again. The archive itself is unnecessary for any reported calculation in the compact release. The supplemental trials are kept separately. Do not pool them with the three 1× seeds or recompute the time-shift criterion from them.

### Repeat analyses without solving

Run from a writable copy of the release. Set `BUILD` to a writable absolute path outside that copy. Keep the numeric input tables intact. These commands recompute the original descriptive and curve analyses, the Firth crossings with cluster intervals, the fixed-layout quality sensitivity, and the trial summaries. Set `MPLBACKEND=Agg` for unattended plotting.

```sh
export PYTHONPATH="$PWD/src:$PWD/scripts:$PWD/tests"
export MPLBACKEND=Agg
python scripts/20_r1_geometry.py --geometry "$BUILD/generated" --cores 4
python scripts/20_r1_reference.py --out "$BUILD/reference" --verify-against results/expA_f1/analysis_p1
python scripts/17_r1_stats.py
python scripts/17_r1_mutate.py
python scripts/18_r1_precision.py --cores 4
python scripts/18_r1_weights.py . --summaries-only
python scripts/18_r1_inference.py . --summaries-only
python scripts/23_r1_matched.py --pool
```

The shell command regenerates the 570 distinct generated geometries in a new folder. It reads the D1 opening medians and the template settings, verifies all 510 D3 raster digests and compares the 390 Hong Kong cases with their roster. The two grids share 330 cases. The weights replay requires the public per-demand rows in `m2_slots.csv.gz`, not original layouts. The experimental replay requires `trials2.csv.gz`, the frozen solutions, the sample group identifiers and the exclusion and repair tables. The older short-cap trials and aggregate weight bounds document earlier sensitivity checks. They do not contribute to the revised decisions. Original trace extraction with `18_r1_archive.py` requires the historical caches and is distinct from the released scalar replay.

### Additional checks and display sources

```sh
python scripts/19_r1_criterion.py
python scripts/19_r1_perturb.py "$BUILD" --cores 8
python scripts/25_r1_vector.py --geometry "$BUILD/verified" --verify
python scripts/19_r1_summaries.py
python scripts/19_r1_supplement.py
python scripts/19_r1_tables.py --out "$BUILD/tables"
python scripts/20_r1_support.py --out "$BUILD/tables"
python scripts/19_r1_display.py --out "$BUILD/figures"
python scripts/19_r1_diagrams.py --out "$BUILD/figures"
python scripts/19_r1_plates.py --out "$BUILD/supporting"
python scripts/21_r1_timed.py --out "$BUILD/tables" --art "$BUILD/supporting"
python scripts/18_r1_writing.py
```

#### Source labels in ResPlan

The geometry archive matches Git object `24d12b8739bdb55e0accc60ddd4cb460bcc9886c` in [the provider release](https://github.com/m-agour/ResPlan/tree/e2b78fe069aee1ab1e1828a612743f308e3c32a7). Download that release's [partition metadata](https://raw.githubusercontent.com/m-agour/ResPlan/e2b78fe069aee1ab1e1828a612743f308e3c32a7/split.json) to `$BUILD/data/raw/resplan/split.json`. Its SHA-256 is `7761df4ad4c860d7e89d1ef9c7004737cd407615b66ed9cde676d7087108c9a7`. The provider describes transformations and possible near duplicates in the [dataset description](https://github.com/m-agour/ResPlan/blob/e2b78fe069aee1ab1e1828a612743f308e3c32a7/README.md).

After producing the scheduled, bedroom and reference results, run the following commands from the complete checkout.

```sh
python scripts/26_r1_provenance.py --split "$BUILD/data/raw/resplan/split.json"
python scripts/27_r1_groups.py --archive "$BUILD/data/raw/resplan/ResPlan.zip" --verify
python scripts/18_r1_writing.py
```

The first command checks all 17,000 membership keys against the full roster and retains only opaque keys for the 683 transformed plans. Exact geometric deduplication and the provider's augmentation flag answer different questions. The alternative estimates omit every flagged plan. The `--summaries-only` option uses those published flags and the eligible roster in S1 Dataset. Both routes first reproduce the unrestricted results and leave the scheduled analysis files unchanged.

The second command starts from the pinned ResPlan geometry. It recomputes label overlaps, groups and sensitivity results and compares them with the saved files. Omit `--verify` to write these five files in a new build. Use `--summaries-only` in place of `--archive PATH` to reconstruct the grouped results from the raster digests, counts and pairwise links without source polygons. See the [grouping rules](../reports/R1_DEVIATIONS.md) and [data dictionary](r1_dataset/DATA_DICTIONARY.md). The two grid sizes use all retained D2 records, including the marked variants. The grouping is a check of dependence on geometry and does not identify properties or sites.

#### Other diagnostics

The criterion calculation can start directly with the released `bedroom_dimensions.csv` and `night_credit.csv`. To extract the room measurements again, add `--source "$BUILD/data/raw/resplan/ResPlan.zip"`. The script checks the version digest and uses the existing limited geometry loader. It preserves only component dimensions, compactness, distance to a window and opaque study keys. The night flags are the two original H3 validator credits. Extraction with `--archive` requires the original cache. All 873 retained D2 units have at least one bedroom component, so the no-label sensitivity reuses the same estimates and draws. Each outcome uses the same sampled groups within a comparison.

The perturbation check takes `sample_placements.json.gz` from the release and the verified public geometry from the public reconstruction. It evaluates 96 unmodified controls and records each injected change, target code, rejection, exceptions and additional flags. The public-geometry replay and archive-geometry replay gave the same individual results. A rejection for a different reason alone does not count as a detection. These tests do not represent expert or resident ratings.

The separate vector check uses the same 96 layouts. It reconstructs nominal furniture rectangles and clearance strips in millimetres, including at dimensions between grid lines. It does not import the candidate library, grid, solver or validator. Body checks use normalized source polygons before filling any gaps. The command above compares each measurement with `vector_zones.csv` without replacing it. In a fresh checkout, omit `--verify` to regenerate all three vector tables. With only the compact dataset, `python scripts/25_r1_vector.py --summaries-only` reads the 554 saved per-state room comparisons and recomputes the body and clearance collisions for 720 slots from the placement records. Neither mode checks movement or provides independent human judgments.

The display reductions use the per-unit and per-demand results plus the registered bootstrap and Firth tables. The commands above put Markdown tables and seven CSV parts for the separate supporting tables in `$BUILD/tables`. Table 7 and Tables M–S use the final timed searches. S8 Fig plots successful within-plan increments separately from cases without a match through the last test. Figs 1–7 and S1–S8 Figs use the numerical records and, where applicable, the archived stills. S2 and S4 Figs each have two plates. Supporting captions appear in the article.

### Self-contained numerical replay

For a replay from the distributed S1 Dataset, extract the complete ZIP once, enter that directory and start with the installation command below. If creating the dataset from this repository, run these first three commands with an empty output location outside the checkout. `BUILD` should be an absolute path to an existing, writable parent folder. To reproduce the versioned distribution from the exact source revision, append `--source-commit <40-character commit ID>` to the first command. Use the commit recorded in `release.json` or in the comment of `code.zip`. This stamps the source link and release metadata. It does not retrieve a checkout or change any calculation.

```sh
python scripts/20_r1_release.py --out "$BUILD/S1_dataset.zip"
python -m zipfile -e "$BUILD/S1_dataset.zip" "$BUILD/replay"
cd "$BUILD/replay"
python -m pip install -r requirements.txt -c tested-versions.txt
python reproduce.py --verify-only
python reproduce.py --cores 4 --out run1
```

The analysis works offline once the Python environment is installed. The archive includes projected source tables, the software modules they need and reference outputs. Full replay verifies the manifest, copies only input and program files to a new working area, runs fresh calculations and compares the resulting scalar tables with the distributed ones. The script refuses to reuse an output folder. Use `--quick` for a display pass from the supplied estimates or `--no-plots` for a numerical pass. See [the archive guide](r1_dataset/README.md), [data dictionary](r1_dataset/DATA_DICTIONARY.md) and [source terms](r1_dataset/DATA_TERMS.md).

The compact version supplies the data and code for Tables 6–10, the numerical supporting tables, Figs 1–7 and S1–S8 Figs. The default run restores 20 print-size orthographic views and generates the two illustration plates from those inputs, the saved layouts and the case scores. It requires no original renders or Blender installation. To check this path against the 2,400 × 1,800 originals, the optional command below verifies the originals and repeats the Lanczos projection. Use the `results/renders3d` directory from this repository or the full derived-data archive.

```sh
python reproduce.py --cores 4 --views "$ROOT/results/renders3d" --out run2
```

The replay checks stored scores and analytical reductions. The separate public reconstruction is required to repeat the geometry conversion and to optimize new layouts. Short wall-clock limits, operating system scheduling and multithreaded CP-SAT can all change the incumbent selected during a new search.

### Preparing a separate assessment

The study includes an unscored random sample of 96 arrangements. The optional command below also requires ReportLab, the verified geometry, the released placements and a private output location. The resulting key links arrangements to the model results and must be kept separate from the sheets given to assessors.

```sh
cd "$ROOT"
python scripts/19_r1_assessment.py "$BUILD" --out "$BUILD/assessment"
```

The prospective analysis script `19_r1_rating_report.py` requires a linkage key followed by at least two separately completed rating files and a fresh `--out` folder. Blank forms cannot be analyzed as ratings. These tools generate no human observations on their own.
