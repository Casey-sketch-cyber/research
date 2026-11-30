# Notes from the Writer (`paper/plos_one/`, Readability Revision R1)

Prepared per `docs/READABILITY_TASK.md` (Step R1) on branch `gemini/plos-readability` from `main` (`7108547`).

## 1. Before / After Readability Metrics (`scripts/readability_report.py`)

| Section | Words (before → after) | Mean SL (before → after) | Max SL (before → after) | >35w (before → after) | Num/100w (before → after) | Labels/100w (before → after) | Target check |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| 1. Introduction (Claude R0, untouched) | 929 → 929 | 23.1 → 23.1 | 73 → 73 | 15% → 15% | 2.0 → 2.0 | 1.0 → 1.0 | untouched |
| 2. Materials and Methods | 3848 → 2038 | 40.6 → 20.5 | 168 → 46 | 40% → 4% | 9.4 → 5.6 | 3.5 → 2.6 | PASS |
| 3. Results | 1745 → 1716 | 30.5 → 21.7 | 65 → 39 | 28% → 3% | 8.7 → 8.8 | 5.6 → 0.9 | PASS |
| 4. Discussion | 1221 → 1141 | 39.1 → 19.6 | 84 → 39 | 55% → 2% | 3.9 → 4.0 | 1.7 → 0.2 | PASS |
| 5. Conclusions | 235 → 222 | 33.6 → 24.7 | 53 → 35 | 43% → 0% | 4.3 → 4.5 | 2.6 → 0.0 | PASS |
| **ALL (Introduction–Conclusions)** | **7978 → 6046** | **34.5 → 21.1** | **168 → 73** | **35% → 5%** | — | — | **PASS (≤ 8000w, meanSL ≤ 25, >35w ≤ 15%)** |

Verification checks:
- **Untouched sections:** Abstract, Section 1 (Introduction), Acknowledgments, and References are byte-for-byte identical to `main` (`7108547`).
- **Numeric conservation:** Zero numbers lost and zero numbers added across `paper/plos_one/manuscript.md` + `paper/plos_one/S1_Text.md` + `paper/buildings/supplementary_legends.md`.
- **Citations & callouts:** All 30 BibTeX keys remain cited in `manuscript.md` (plus 7 in `S1_Text.md`, all valid in `paper/references.bib`); strict first-citation order preserved (`Figure 1–6`, `Table 1–4`, `Figure S1–S7`, `Table S1–S4`), with 14 explicit `S1 Text` pointers in Methods.

## 2. What Moved to `paper/plos_one/S1_Text.md` ("S1 Text. Detailed methods")

- **From Section 2.2 (`S1 Text` §1):** Metric normalization, 0.15 m gap closure, dominant wall-axis alignment, geometry-hash deduplication, per-source raw/eligible/selected counts beyond Table 1 (`46,830`, `2327`, `17,000`, `884`, `1348`, 5-unit site cap), full generated-shell grid specs (17 target areas `8–40 m²`, 5 aspect ratios `1.0–3.0`, 3 entrance positions, 2 window positions, `1.20 × 1.50 m` toilet pod, `1.20 × 0.60 m` kitchenette, `2.50 m` ceiling), exact 0.60 m unfurnished walkability criteria, per-source exclusion counts (`112` in D1, `11` in D2), and the 94 retained valid empty layouts (`FCI = 0`).
- **From Section 2.4 (`S1 Text` §2):** Full enumeration of all 9 static and 7 transformable furniture types, storage unit weights (`1.0`, `0.5`), per-type instance caps, per-transition effort weights (`0.2, 0.3, 1.0, 1.2, 1.5`), and door-swing keep-out square details (kept concise summary and ABO audit in `2.4`; full table remains in `Table S1`).
- **From Section 2.5 (`S1 Text` §3):** Four orthogonal orientations, candidate anchor strides (`0.10 m` for `≤ 20 m²`, `0.20 m` for `> 20 m²`), wall-clock caps (`120 s` vs `30 s`), boolean variable formulation, objective weights (`1000.0`, `−1.0`, `0.01`), monotonic warm-starting from preceding strategies, `5.0 s` rounds, `30` lazy-constraint iterations, and nogood cuts.
- **From Section 2.6 (`S1 Text` §4):** Outward-rounded `0.10 m` raster mask reconstruction, `0.60 m` disc erosion / four-neighbor BFS / disc dilation procedure, and the Blender `4.5.3 LTS` 3D visual audit (`10` scenes, `30` stills at `2400 × 1800 px`, `17` furniture instances, `2.79 mm` max Hausdorff discrepancy vs `20 mm` tolerance).
- **From Section 2.8 (`S1 Text` §5):** Formal 3-case support-bound equations (`Exact zero`, `Point-identified gain`, `Support-bounded gain` with $A^*(y)$, $[A_{\text{lo}}, A_{\text{hi}}]$, $\Delta\text{EA}_u^{\text{lo}}$), three-summary enumeration for Table 3, pooled-reference sensitivity specification, and exact logistic regression withholding rules ($\beta_1 > 0$, no complete separation, within-range crossing).
- **From Section 2.9 (`S1 Text` §6):** Detailed settings for all five auxiliary analyses: 200-pair solver benchmark (`20,000 × 3` simulated annealing), confusion-matrix formulas and continuous ROC sweeps, three sensitivity cohorts (`200`, `50`, `348` units; clearance scales, resolutions, solver caps, mirrored one-side double-bed access), `4 × 3 m` room and 12 m² analogue aspect ratios (`1.0, 1.25, 1.5`), D1 building-site split (`884/323`, `180/69`, `172/70`) and ROC AUC diagnostic, six-variable piecewise-linear $\text{FCI}_q$ quality schedule, successive-halving kit selection (`30` training, `15` held-out, `15` small observed, `120 s` matched search), and Hong Kong 2021 census counts (`108,202`, `107,371`, `215,709`, `33,658`).

## 3. Sentences Flagged for Meaning-Drift Review (Claude Check First)

1. **Terminology alignment across prose vs unchanged captions/tables:** Claude's rewritten Introduction names the strategies `"the static strategy (S0)"`, `"the one-position strategy (S1)"`, and `"the switched strategy (S2)"`. We adopted those exact names throughout Sections 2–5 prose, while leaving Figure 1–6 captions and Table 3–4 headers (`static (S0)`, `form only (S1)`, `form + time (S2)`) untouched. Note that `"one-position"` and `"form only"` refer to the same strategy `S1`, and `"switched"` and `"form + time"` refer to `S2`.
2. **`"generated shells"` vs `"model units"` (`Sections 3.1, 3.2, 3.3, 3.4, 3.6, 4.1, 4.2, 5`):** To keep `labels/100w <= 2.0` (`scripts/readability_report.py` counts `\bshells?\b` as a label) and match Claude's Abstract (`"Hong Kong model units"`), we kept `"generated shells"` when anchoring `Table 1`, `Figure 4`, and `Table 4`, and used `"model units"` / `"Hong Kong model units"` / `"small units"` elsewhere. Please confirm that the distinction between the 510 D3 generated shells (8–40 m²) and the 390 Hong Kong model units (8–20 m²) remains unambiguous in `3.1`–`3.6`.
3. **`"exact median gains"` in Section 5 (Conclusions, P1):** Used as the plain-language counterpart to `"median identified positive ΔEA"` (`Section 2.8` defines `"gains that can be measured exactly"` versus `"gains known only as a lower bound"`). Please verify `"exact median gains"` is not misread as zero sampling uncertainty (it means exact curve inversion without censoring, whereas bootstrap intervals appear in Section 3.3 and Table 3).
4. **Section 3.3 P2 (`"At the 95% adequacy crossing"`):** Shortened from `"Measured at the adequacy crossing (Section 2.8)"` to anchor the threshold in plain words without using `FCI` or `A_min`. Matches Claude's Introduction wording (`"serve at least 95% of their schedule"`).
5. **Section 3.4 P1–P2 (omitting `"FCI"` after effect sizes `0.0271`, `0.0017`, `0.0130`, `0.0112`, `−0.0122`, etc.):** To stay well below `labels/100w <= 2.0`, `"FCI"` is reminded once at the start of `3.1` and omitted after the numeric capacity changes in `3.4` (`"mean form effect of 0.0271"`, `"cutting mean switched capacity by 0.5151"`). Please verify the unit (`0–1` capacity scale) stays unmistakable.
6. **Section 2.3 & 2.4 list-to-prose conversion:** Converted the four-item household list in `2.3` and three-item strategy list in `2.4` from bold-lead numbered lists into crisp individual sentences so `readability_report.py` measures true sentence lengths (`maxSL = 46`). All parameters match `Table 2` and `S1_Text.md` verbatim.


---

# W2: Flow Revision (`docs/PLOS_FLOW_TASK.md` + `docs/WRITING_STANDARD.md`)

Prepared on branch `gemini/plos-flow` from `main` (`160b397`). Scope: prose paragraphs of Results (`3.1`–`3.6`), Discussion (`4.1`–`4.3`), and Conclusions (`5`) in `paper/plos_one/manuscript.md`. Title, Abstract (Claude v3), Introduction, Materials and Methods (`2.1`–`2.11`), all section headings, all figure captions (`Figure 1`–`Figure 6`), all tables (`Table 1`–`Table 4`), Acknowledgments, and References are byte-for-byte unchanged from `main` (`160b397`).

## W2.1. First and Last Sentences of Every Revised Paragraph (Rule-7 Test)

| ¶ | First sentence | Last sentence |
| :--- | :--- | :--- |
| 3.1 P1 | Our walkability screen and layout pipeline produced a large, verified dataset spanning observed apartments and micro-scale generated shells (Section 2.2; Table 1; Figure S1). | Every comparison below therefore rests on layouts that were independently checked, not on drawn or assumed arrangements. |
| 3.1 P2 | Individual homes show that interior geometry—not floor area alone—decides whether daily switching adds usable capacity (Figure 2; Figure S2). | Whether transformable furniture helps is decided by the layout of a home, not by its floor area. |
| 3.1 P3 | Benchmark tests on 200 paired problems confirm that the production solver finds strong layouts reliably (Section 2.9; Figure S3; Table S2). | Differences between strategies therefore measure the furniture, not the quality of the search. |
| 3.2 P1 | We first ask how often transformable furniture is needed at all. | For most observed homes, transformable furniture is not needed. |
| 3.2 P2 | Because static layouts already work in more than half of observed dwellings, transformable furniture acts as a targeted tool rather than a universal space multiplier (Table 3). | Its value must therefore be sought in particular homes, which the next section identifies. |
| 3.3 P1 | Which homes, then, gain? | Transformable furniture pays off mainly for two people sharing a compact home. |
| 3.3 P2 | Across the generated shells, equivalent-area savings rise and then fall with dwelling size instead of peaking in the tiniest units (Figure 4). | Homes that are too small or already large enough gain little; the gains lie in between. |
| 3.4 P1 | Gains of the same size can arise in different ways. | Couples need furniture that switches between day and night, whereas parent-and-child households mainly need compact pieces. |
| 3.4 P2 | Sensitivity tests indicate that this mechanistic split is not driven by bed-clearance rules or solver settings (Section 2.9; Figure S4). | This split holds across our sensitivity checks, but wider accessible walkways cost far more space than transformable furniture can recover. |
| 3.5 P1 | If layout rather than area decides whether a home works, area rules should misjudge homes. | Applied to observed plans, the 45 m² benchmark would mostly exclude smaller homes that work. |
| 3.5 P2 | This disagreement arises because equal-sized homes vary widely in usability depending on room proportions, partitions, and door and window positions (Figure 5). | Floor-area rules therefore err in both directions: generous benchmarks exclude workable homes, and very low statutory floors admit unworkable ones. |
| 3.6 P1 | Hong Kong's 8 m² rule makes the smallest homes a direct test. | Daily switching alone is worth 2.24 m² (95% CI [1.66, 2.82]) for couples, a saving that a minimum-area rule could take into account. |
| 3.6 P2 | Parametric kit tests show that shrinking furniture dimensions fails to improve on standard pieces for a single commuter (Section 2.9; Figure 6; Figure S5; Table S3). | Shrinking furniture is not the answer for single occupants. |
| 3.6 P3 | For a couple, a larger parametric kit creates a clear trade-off across home sizes (Figure 6; Figure S5; Table S3). | Furniture dimensions should therefore be chosen for the floor-area band, not standardized across all compact homes. |
| 4.1 P1 | Transformable furniture saves substantial floor area where static layouts hit geometric limits, yet its value depends on household composition and home size (Sections 3.2 and 3.3). | Floor area alone is therefore a poor guide to whether a compact home works. |
| 4.1 P2 | These whole-home findings explain how large single-room gains relate to performance across a housing stock. | Single-room and whole-home studies measure different things, so their results do not conflict. |
| 4.1 P3 | Our results also bear on automated layout tools. | Explicit layout testing, not a geometry-only shortcut, remains necessary for comparisons like ours. |
| 4.2 P1 | Expressing functional capacity in square meters gives housing regulators, architects, developers, and furniture makers concrete tools. | Regulators could therefore keep minimum area rules while adding a performance-based pathway that accepts independently verified, walkable layouts for a stated occupancy and schedule. |
| 4.2 P2 | For architects and developers, wide capacity spread among equal-sized homes shows that interior geometry matters as much as raw floor area (Section 3.5; Figure 5). | Architects and developers should therefore focus transformable interiors on well-proportioned two-person homes of roughly 12–30 m² NIA, and allocate larger base footprints whenever wheelchair-accessible circulation is required. |
| 4.2 P3 | For furniture manufacturers and modular fit-out providers, product design should match both household mechanism and floor-area band. | Manufacturers should therefore prioritize low-effort wall beds for couples, compact fixed pieces and drop-leaf tables for two-person homes, and furniture kits sized by floor-area band rather than one-size-fits-all micro-living sets. |
| 4.3 P1 (intro) | Three scope boundaries frame how these findings should be read and point to future work. | Three scope boundaries frame how these findings should be read and point to future work. |
| 4.3 P2 (First) | First, our task scope covers geometric fit rather than experiential quality. | Future post-occupancy and immersive studies should pair geometric capacity and switching effort with resident wellbeing and actual daily switching habits. |
| 4.3 P3 (Second) | Second, our household and catalogue scope uses stylized schedules and representative product dimensions rather than full population diversity. | Future studies can therefore swap in local time-use diaries, regional furniture catalogues, or 0.90 m assistive-mobility walkways (Figure S4) without changing the verification method. |
| 4.3 P4 (Third) | Third, our Hong Kong setting scope reflects a controlled model grid rather than weighted city-wide totals. | Future policy calibration should link this pipeline with measured floor-plan surveys of occupied subdivided units. |
| 5 P1 | Across 2619 compact homes and four household schedules, transformable furniture saves substantial floor area only where static layouts hit geometric bottlenecks. | Transformable furniture is therefore a targeted solution whose mechanism must match the household, not a universal substitute for floor space. |
| 5 P2 | Fixed floor-area rules also misjudge whether compact homes work because room geometry creates wide capacity spread at identical floor areas (RQ2; Section 3.5). | Floor area alone does not tell whether a compact home works; turning verified furniture layouts into floor area shows that transformable furniture adds real space only for particular households and home sizes. |

## W2.2. Before / After Readability Metrics (`scripts/readability_report.py`)

**Before W2 (`main` at `160b397`):**
```text
Section     words  meanSL  maxSL   >35w  num/100w  labels/100w
Introduction    929    23.1     73    15%       2.0          0.9
2            2038    20.5     46     4%       5.6          2.4
3            1496    21.7     49     7%       8.0          0.7
4            1137    19.6     39     2%       3.7          0.1
5             232    25.8     39    11%       4.3          0.0
ALL          5832    21.1     73     6%
```

**After W2 (`gemini/plos-flow`):**
```text
Section     words  meanSL  maxSL   >35w  num/100w  labels/100w
Introduction    929    23.1     73    15%       2.0          0.9
2            2038    20.5     46     4%       5.6          2.4
3            1583    20.8     34     0%       7.6          0.6
4            1090    20.5     34     0%       3.9          0.0
5             269    22.4     32     0%       3.7          0.0
ALL          5909    21.0     73     4%
```

W2 target checks (Sections 3, 4, 5):
- **Mean sentence length ≤ 23 words:** PASS (`3`: 20.8, `4`: 20.5, `5`: 22.4; Section 5 lowered from 25.8 to 22.4).
- **Sentences > 35 words ≤ 10%:** PASS (`3`: 0%, `4`: 0%, `5`: 0%; Section 5 lowered from 11% to 0%).
- **No sentence over 40 words:** PASS (`maxSL` = 34 in Sec 3, 34 in Sec 4, 32 in Sec 5; Section 3 lowered from 49 to 34).
- **Zero trailing parentheticals / table pointers:** 0 revised paragraphs end in `).`.
- **Untouched sections & conservation:** Title, Abstract, Introduction, Methods (`2.1`–`2.11`), headings, all figure captions, all tables, Acknowledgments, and References are byte-for-byte identical to `main` (`160b397`); 0 unique numbers lost and 0 unique numbers added in Sections 3–5 prose; all BibTeX citations and first-citation orders (`Figure 1–6`, `Table 1–4`, `Figure S1–S7`, `Table S1–S4`) are preserved exactly.

## W2.3. Target Takeaways Adjusted or Left Out for Evidentiary Calibration

No target takeaway from `docs/PLOS_FLOW_TASK.md` had to be omitted completely; every target takeaway is supported by Results and retained. Two wordings were calibrated to match the evidentiary precision established in R4 (`reviews/plos_r4_emphasis.md` and `71bc958`):
1. **`3.4 P2` (`"holds across our sensitivity checks"` instead of unconditional `"is robust"`):** The sensitivity suite tested bed-clearance scaling, solver time caps, grid resolution, mirrored double-bed access, and single-item removal on sensitivity cohorts (Section 2.9), rather than all conceivable assumptions. Phrasing the takeaway as *"This split holds across our sensitivity checks, but wider accessible walkways cost far more space than transformable furniture can recover"* preserves the exact contrast without overstating scope.
2. **`3.6 P1` (`2.24 m² (95% CI [1.66, 2.82])` retained inline in the closing sentence):** To avoid repeating `2.24 m²` in two consecutive sentences while keeping the central estimate paired with its bootstrap CI (`WRITING_STANDARD.md` rule 14), the CI is kept inline right after `2.24 m²` inside the closing takeaway sentence (not at the sentence end), and the R4 phrasing *"static furniture does not reach the 50% adequacy crossing within the 20 m² grid"* is preserved in the preceding sentence.
