# Input reconstruction and allocation replay

## Scope

This comparison starts with public D1 and D2 archives and with generated D3 geometry. The original processed geometry and solution cache provide a separate audit trail. They do not enter the numerator for public conversion agreement. The accepted configuration has SHA-256 `a358ba5619fc368359be0e05928c7114df40e06dd29c27a41f8ba1488ae71474`. See [the replay commands](../docs/REPRODUCING.md#revision-replay) and the [analysis protocol](R1_DEVIATIONS.md).

## Public conversion

The first conversion ran in an isolated Windows working tree using Python 3.12.10, Shapely 2.2.0 and PyArrow 26.0.1. Each source passed the file checksum check. That run reused completed D2 and generated caches and resumed D1. It then reran eligibility, deduplication and sampling. The table gives the comparison with the frozen manifest on Windows.

| Source | Unique input keys | Before deduplication, eligible | Unique eligible | Selected | All compared fields agree, entire corpus | All compared fields agree, selected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| D1, Swiss Dwellings | 46,830 | 3,533 | 2,327 | 1,348 | 46,824 (99.9872%) | 1,347 |
| D2, ResPlan | 17,000 | 892 | 884 | 884 | 17,000 (100%) | 884 |
| D3, generated | 510 | 510 | 510 | 510 | 510 (100%) | 510 |
| Combined | 64,340 | 4,935 | 3,721 | 2,742 | 64,334 (99.9907%) | 2,741 |

Keys, source and group, room count, inclusion and exclusion reasons matched in all three sources. We compared net internal area and furnishable area at an absolute tolerance of 0.000001 m². The comparison uses the geometry fingerprint where the original manifest provides one, covering 3,533 D1, 892 D2 and 510 D3 records. Blank fingerprints do not constitute an independent geometry check. Four Swiss records differed in net area and two others in polygon fingerprint. All four area discrepancies and one fingerprint discrepancy were outside the screened sample. Selection stayed the same. The selected fingerprint difference was D1:8a2591cd49ffa1bc0051. It passed the empty-plan screen and was not drawn for the timed experiments. All four affected areas belonged to units already excluded, one for an entrance failing to touch known spaces and three above the area limit. The differences were 5.0642, 3.2982, 0.0033 and 0.0033 m². The two fingerprint discrepancies had area differences below 0.000001 m².

The first public reconversion screened only the 2,741 complete manifest matches. Every repeated verdict matched. Three checks then addressed the remaining uncertainty.

1. All 2,742 archived selected records agreed with the frozen identifiers, metadata, areas and geometry fingerprints and repeated their original verdict and reachable share. The five nonsampled discrepancies were also reconciled to the archive. The formal allocation used these verified originals.
2. The two conversions gave identical grid origins, resolutions, cell labels, walls, openings, entrance extensions, kitchen masks and unordered service-target masks for every selected plan. The comparison was repeated using a published SHA-256 digest of the encoded layers. All 2,742 public masks and screens matched, including the unit with a different polygon fingerprint. This checks the inputs at the study resolution. It cannot establish equivalence of all continuous boundaries or finer grids.
3. The public rebuild alone reproduced the 123 entrance tests, five recoveries and the full 7,440-job allocation. Its JSON job list was byte-identical to the one issued for the formal runs on the same OS. SHA-256 was `1b07e467f33925d9835d1da359f948dc51ed593fdc83c74624518165ff31c0f9`. Across operating systems compare parsed records, because line endings may differ. Task identifiers for the last 20 jobs follow the original corpus ordering.

The 2,619 retained dwellings comprised 1,236 Swiss plans, 873 ResPlan plans and 510 generated shells. All retained IDs matched the released solution table with four households and three strategies each. Of 2,109 observed plans, 18 were below 20 m², with a minimum of 16.7496 m². A separate grid of 390 Hong Kong model units matched on identity, area, shape attributes and screen. The grid consists of 30 templates and 13 areas. These observations are generated scenarios.

## Fresh build from the distributed source

A second Windows run started with a clean output directory, the distributed code and configurations, and the two original ZIP archives. No extracted records, converted geometries, prepared plans or prior conversion caches were present. Both source files passed the checksum check. Repeating schema inspection, full conversion and sampling reproduced the comparison above, including all six discrepancies. The two D1 inspection summaries matched the archived descriptive fields and opening measurements exactly. The metadata record the historical configuration (`bf971820…`) and the revision configuration (`a358ba56…`) separately.

The next steps used the frozen identifiers and released audit tables as references. All five comparison tables, 2,741 exact-match rescreens, 576 control and defect checks, 123 entrance records and 7,440 allocation records agreed field by field with the first run. The 2,742 selected plans passed the raster check and the job list again matched the digest above. This exercise reproduces the inputs to the timed runs. It does not require new stochastic searches to return identical layouts.

## Checks in two operating environments

We repeated the public conversion from both source ZIPs in fresh directories. Windows used Python 3.12.10 and Linux used Python 3.12.3. Both used NumPy 2.2.6, pandas 3.1.2, Shapely 2.2.0 and GEOS 3.14.1. Source readers and conversion parameters were identical. The screen on each system generated its own masks and repeated the entire empty-plan screen using the same version of the evaluation code. Neither cache read any source geometry from the original solution archive. The subsequent check used the original screening roster and mask digests as references.

| System | All fields compared, D1 | D2 | D3 | Matched across all sources | Sampled keys | Matching raster digests | Matching exclusion decisions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Windows | 46,824/46,830 | 17,000/17,000 | 510/510 | 64,334/64,340 | 2,742/2,742 | 2,742/2,742 | 2,742/2,742 |
| Linux | 46,830/46,830 | 17,000/17,000 | 510/510 | 64,340/64,340 | 2,742/2,742 | 2,742/2,742 | 2,742/2,742 |

The Linux comparison matched the original on every compared field, including every available polygon fingerprint. The independent Windows check reproduced all six exceptions described above. The same 112 D1 and 11 D2 plans failed the empty screen on both platforms. The agreement in masks covers 2,742 selected plans at the production resolution and does not establish equality of all source polygons or of new timed solutions. The operating systems, Python versions and underlying builds vary together. These checks do not isolate the cause of a discrepancy. Each row is an independent comparison to the frozen roster.

See the [system and source counts](../results/r1/conversion_platforms.csv), [all manifest exceptions](../results/r1/conversion_exceptions.csv) and [cross-system commands](../docs/REPRODUCING.md#comparing-conversions-across-systems).

## Archived solutions and component checks

All 31,428 final production records matched the saved validator scores, burden, status and configuration and code identifiers. Search diagnostics refer to the last solution-bearing raw search even when the retained layout differs. All 5,070 Hong Kong layouts were matched by original file digest or the source digest for a rescored layout. The repeated evaluation recovered the original FCI, TB and quality score for every case. Each of the 13 schedule–strategy groups contains 390 units. The quality sensitivity uses those original assignments only. The released slot table independently reproduced all 1,469 strategy-by-weight summaries, 13 equal-weight checks and 39 range rows exactly. Earlier trial replacements are excluded.

## Evidence

- [Corpus](../results/r1/match_corpus.csv), [selected units](../results/r1/match_sample.csv), [screen membership](../results/r1/match_screen.csv), [analysis membership](../results/r1/match_production.csv) and [Hong Kong geometry](../results/r1/match_hk.csv).
- [First public rescreen](../results/r1/rescreen.csv), [archive and mask comparison](../results/r1/archive_geometry.csv), [counts](../results/r1/archive_counts.csv), [mask digests](../results/r1/raster_checks.csv), [entrance perturbation](../results/r1/repair.csv) and [allocation](../results/r1/allocation.csv).
- [Production diagnostics](../results/r1/production_quality.csv), [fixed-assignment checks](../results/r1/m2_verified.csv) and [quality-weight replay](../results/r1/m2_agreement.csv).

## Shared generated geometries

The main sample comprises 30 templates at 17 values of NIA. The Hong Kong grid takes the same templates at 13 consecutive integer areas, 8–20 m². Eleven sizes recur in both designs. The 330 shared units retain their identifiers. At 17 and 19 m² the scenario adds 60 units. The union contains 570 distinct generated geometries. The 390 model units are analyzed separately and must not be added to the 2,619-dwelling denominator or treated as an independent replication.

An additional reconstruction from the common generator and D1 opening summaries matched all main raster digests and the scenario identifiers, template attributes, areas and empty screens. The regenerated JSON objects also agreed with the saved inputs for all 510 main and 390 scenario records. See [membership by size](../results/r1/grid_overlap.csv) and [unit-level membership](../results/r1/generated_grids.csv). The compact replay repeats generation without the private inputs.
