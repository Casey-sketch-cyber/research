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
