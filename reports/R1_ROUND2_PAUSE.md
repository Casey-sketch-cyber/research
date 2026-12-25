# Historical checkpoint before corpus acceptance

Work resumed on 24 December 2026. For the current reconstruction and numerical workflow see the [audit](R1_REBUILD.md) and [replay instructions](../docs/REPRODUCING.md). The status and remaining steps below refer to the earlier checkpoint.

Owner-requested stop, 2026-12-19 local time. No active analysis or solve remains. This is a checkpoint, not a result release. No H2 decisions exist. Keep the earlier short-search results separate.

## Completed work and retained state

* The prospective protocol and production correction were committed before solves (7d987fc, 2c1eeca). The scripts reconstruct the original A triplet, corrected F1 incumbents for H3/H4, compatible sharing and validator scores. The new analysis and writing scripts are staged for resumption and have not passed an end-to-end run.
* Local Windows CPU, Core i9-13900HX, 24 cores / 32 logical processors, Python 3.12.10. D1 and D2 were downloaded with 01_download, reverified and matched to the SHA-256 values in reports/data_manifest.csv. Both schema inspections completed. The regenerated D1 opening summaries matched the frozen ones. Source-only D2 and D3 conversion finished (17,000 and 510 records). Preliminary key checks found all 17,000 and 510 keys, and all available geometry hashes agreed (892/892 and 510/510). These spot checks do not certify disposition, sample or production membership. **Overall and observed rebuild match rates remain unknown.** The formal comparison must run after the combined build.
* Local HK regeneration and checks against frozen shell and case records passed for 390/390 (100%) by key, NIA, size, shape and evaluability where present. See results/r1/match_hk.csv. No HK hash field is available in the shell manifest.
* Local pytest before final formatting and verification edits recorded 190 passed and 4 raw-data skips. Running tests/test_corpus.py from the isolated raw directory gave 6 passed, including the skipped cases. Logs are tests18.log and test-corpus.log under the private work directory.
* Stopped the local 03_build_corpus process during D1 normalization. The last progress display was 18,979/46,830, not a count of durable records. Keep the partial D1.jsonl and complete D2/D3 JSONL and done markers in redo/data/interim/corpus/a358ba5619fc_14bed0e5b73c. No combined parquet, verified sample, H2, C2, E2 or I2 output was accepted. None of those solves started.
* Stopped the offline Linux HK parent and its worker pool. Xeon Platinum 8481C, 224 logical CPUs, Python 3.12.3, OR-Tools 9.15.6755, nice 15, 24 concurrent four-worker jobs, CPU only. **M2 partial** with 27 atomic per-unit/household JSON checkpoints out of 1,170 jobs in ~/fea-r1/logs/hk2, no temporary JSON files. In-flight jobs require restart. No final weight estimates. These are reconstructed assignments, not archived layouts. Local process inventory showed no task Python processes. The remote working-directory inventory showed only the inspection shell and no solver parent or children.

## Resume commands

The Windows commands below start in the existing research checkout on codex/plos-r1-revision. Keep the same checkout byte conventions for the source cache signature. Do not run the combined builder in the public tree. Use the existing private work environment and preserve the frozen results.

```powershell
$r = (Get-Location).Path
$w = (Resolve-Path ..\plos_r1\work).Path
$env:TEMP = $env:TMP = $env:TMPDIR = $w
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:MPLCONFIGDIR = "$w\mpl"
$env:PYTHONPATH = "$w\science;$r\src;$r\scripts;$r\tests"
$py = "$w\env\Scripts\python.exe"
Set-Location "$w\redo"
& $py scripts/01_download.py --verify-only --datasets D1 D2
if ($LASTEXITCODE) { throw "Archive verification failed" }
& $py scripts/03_build_corpus.py *> "$w\build-resume.log"
if ($LASTEXITCODE) { throw "Inspect build-resume.log" }
Set-Location $r
& $py scripts/18_r1_verify.py "$w\redo" corpus
if ($LASTEXITCODE) { throw "Inspect verification" }
& $py scripts/18_r1_sample.py "$w\redo"
if ($LASTEXITCODE) { throw "Inspect allocation" }
```

Check match_corpus, match_sample, match_screen, match_production and rescreen before solving. Use only verified keys. Document the final rates in R1_REBUILD.md and the exact workflow in docs/REPRODUCING.md. The original staged commands in the isolated directory were 01_download.py --datasets D1 D2, 02_inspect_schemas.py --datasets D2, 03_build_corpus.py --source-only D2, 03_build_corpus.py --source-only D3 using the frozen D1 opening file, then 02_inspect_schemas.py --datasets D1 and the combined builder. The HK verification command from the checkout is `& $py scripts/18_r1_verify.py "$w\redo" hk`.

Local sequential fallback after verification (use one copy of each job only). The first four commands also work on a prepared CPU server using its Python, the checkout, and a private root containing jobs.json, verified/ and repaired/ if present. Copy the completed cache/ back to redo before inference. Limit concurrent solves to the allocated core count divided by workers, never exceeding the owner-approved CPU allocation.

```powershell
& $py scripts/18_r1_run.py "$w\redo" --cores 32 --kinds H
& $py scripts/18_r1_run.py "$w\redo" --cores 32 --kinds C
& $py scripts/18_r1_run.py "$w\redo" --cores 32 --kinds E
& $py scripts/18_r1_run.py "$w\redo" --cores 32 --kinds I
& $py scripts/18_r1_inference.py "$w\redo"
```

M2 only, on the original offline host or a copy of its private directory with a compatible Python environment. Preserve hk/, logs/hk2/, scripts/, src/, config/ and the frozen inputs under results/. The offline wheels and installed environment are in that directory. Do not run another pool against the same allocated cores.

```sh
cd ~/fea-r1
export TMPDIR=$PWD/tmp HOME=$PWD PYTHONPATH=src:scripts PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
nice -n 15 env/bin/python scripts/18_r1_hk.py --cores 96 >hk-resume.log 2>&1
```

Transfer the completed logs/hk2 directory into the private local redo/logs/ directory. From the Windows checkout run the following, preparing reports/R1_INTERPRETATION.md from verified, committed outputs before the writing command. Check all source rows, run tests and review the hand-off before release.

```powershell
& $py scripts/18_r1_weights.py "$w\redo"
& $py -m pytest -q --basetemp "$w\pytest-resume" -o cache_dir="$w\pytest-cache"
& $py scripts/18_r1_writing.py
```

## Remaining capacity planning

These are scheduling estimates only, not empirical findings or predicted results. Budget in allocated logical CPU-hours at the full time cap, excluding candidate generation, startup and transfer. Early termination can substantially reduce consumption. A large solve reserves 30 worker-seconds and a small solve 480. Counts remain conditional on verification. Use the job manifest to refine these before provisioning.

| Step | Remaining CPU-hours for planning | Basis |
|---|---:|---|
| H2 | 324 + 20.25 per small plan, up to about 1,094 with the frozen band counts | 240 plans × 18 searches across four households including A/F1 × (3 + 2 + 4) cap multiples. At most 18 observed below 20 and 20 generated in the first two bands under equal allocation, assuming no additional observed boundary cases. |
| C2 | 92.5 + 13.875 per small plan, about 481 at 28 small | 100 plans × 111 changed-schedule searches, sharing H2 baseline. Includes 8, 5, 7 and 5 changed variants respectively and both stages for H3/H4. |
| E2 | Up to 26 if all large, 416 if all small | At most 120 pairs × 13 grid and bisection points × two stages. Reclassify at scaled area. |
| I2 | 0 to 295.2 | Only recovered cases run. Add 0.15 per large or 2.4 per small plan, at most 123. |
| M2 | At most 988 before checkpoint credit, at most 974 after credit | 390 shells × up to 19 small solves per shell across households and kits. Each of 27 completed jobs avoids at least four budgeted solves. |
| N2 | Allow 1–2 CPU-hours | Remaining D1 conversion, finalization, rescreening, checks and tests. The local progress log showed about five minutes elapsed for the first 41% of D1 conversion. No CP-SAT replication included in this line. |

No manuscript, supplement, claims map, package or frozen analytical output was edited in this round.
