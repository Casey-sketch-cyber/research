# PLOS ONE readability revision review (R1 → R2)

**Reviewer:** Claude, 2026-11-30.

**Package:** PR #26 (`gemini/plos-readability`, 931704c), plus review edits 71bc958.

**Verdict: APPROVED, merged.** Codex can start R3 (`docs/READABILITY_TASK.md`).

## Metrics (`scripts/readability_report.py`, after review edits)

| Section | Mean sentence length (before → after) | Sentences > 35 words | Labels / 100 words | Words |
| --- | --- | --- | --- | --- |
| Introduction (R0) | 40.9 → 23.1 | 52% → 15% | 2.4 → 0.9 | 950 → 929 |
| 2. Methods | 40.6 → 20.5 | 40% → 4% | 3.5 → 2.4 | 3848 → 2038 (+ S1 Text) |
| 3. Results | 30.5 → 21.8 | 28% → 3% | 5.6 → 0.6 | 1745 → 1720 |
| 4. Discussion | 39.1 → 19.6 | 55% → 2% | 1.7 → 0.1 | 1221 → 1141 |
| 5. Conclusions | 33.6 → 24.8 | 43% → 0% | 2.6 → 0.0 | 235 → 223 |
| **All** | **37.4 → 21.2** | **41% → 5%** | — | **≈8,000 → ≈6,050** |

All targets are met. The longest sentence in Methods to Conclusions now has 46 words (it had 168).

## Integrity checks

- **Numbers.** No number is lost or added across the manuscript, `S1_Text.md` and the supplementary legends. The only new numerals are the S1 Text section numbers 6.1–6.5.
- **Citations.** All 30 keys are still cited, and the 7 keys used in S1 Text are all in the main list.
- **Figure and table callouts.** All callouts are kept, in first-citation order.
- **Unchanged sections.** The Abstract, the Introduction, the Acknowledgments and the References are byte-identical to `main`.

## Meaning check: full read of Results, Discussion and Conclusions, plus Methods 2.4, 2.7 and 2.8

The plain-language definitions are correct:
- one-position (S1) and switched (S2) strategies;
- FCI as the share of activity-hours served;
- gains "measured exactly" versus gains "known only as a lower bound";
- A_min as the area where half of dwellings serve ≥95% of their schedule.

### Review edits (71bc958)

1. **"Generated shells" versus "Hong Kong model units"** (writer's flag 2). Five Results sentences called the D3 generated shells "model units", which readers would confuse with the 390 Hong Kong model units. I restored "generated shells" for D3 (3.1 ×3, 3.2, 3.3, 3.4) and "analogue dwellings" for the 12 m² room analogues. "Model units" is now used only for Hong Kong. `readability_report.py` no longer counts "shells" as a label, because it is a defined term that matches the figures.
2. **Capacity unit** (flag 5). Added "on the 0–1 capacity scale" at the first effect size in 3.4.
3. **3.4 sensitivity verb.** "show that … does not depend on" → "indicate that … is not driven by", the approved strength.
4. **Drop-one result.** Removed "cutting … by $-0.0267$", which reads as a double negative; the values stay in parentheses.
5. **Conclusions "exact median gains"** (flag 3). Changed to "among observed plans that gain, median gains reach …" so it cannot be read as zero uncertainty. This matches the Abstract.

Writer's flags 1, 4 and 6 are fine as written.

## Notes for Codex (R3)

- Strategy names:
  - prose uses "one-position (S1)" and "switched (S2)";
  - figure captions and table headers keep "form only (S1)" and "form + time (S2)";
  - the S-labels link them. Keep both; do not edit captions.
- S1 Text cites 7 references: number them from the main reference list.
