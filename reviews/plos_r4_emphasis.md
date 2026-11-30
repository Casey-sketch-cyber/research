# PLOS ONE R4: meaning first, priority results (Issue #28)

**Editor:** Claude, 2026-11-30. **Request:** the authors' feedback, relayed by Codex in Issue #28.

**Change:** PR from `claude/plos-r4-emphasis`, editing `paper/plos_one/manuscript.md` and `paper/buildings/supplementary_legends.md`.

## 1. Lead with what each result means

- **Abstract, 45 m² sentence.** It now names the two classifications and the direction of disagreement:
  > "With day–night switching, a 45 m² two-person benchmark proposed in housing research disagreed with our layout-based adequacy check in about half of observed two-person cases. Most disagreements involved homes smaller than 45 m² whose layouts still met the modeled daily needs."

  The exact rates (55.7%, 52.7%) and the direction breakdown stay in Section 3.5 and Table 4.
- **3.5.** The section opens by stating the two classifications compared:
  - meeting Ulrich's *normative* 45 m² benchmark;
  - a verified layout serving ≥95% of the schedule.
- **4.2.** States explicitly that the area comparisons are classification tests, not models of a regulator's decision; that 45 m² is a normative benchmark from housing research, not a statutory rule; and that Hong Kong's 8 m² is statutory. The old phrase "reject more than half of observed two-person homes" was imprecise and is gone.
- **Conclusions, RQ2.** Same distinction: a "normative 45 m² benchmark" versus "Hong Kong's statutory 8 m² floor".
- **4.1, last paragraph (learned models).**
  - It now leads with the question: could a quick prediction from plan geometry replace layout testing for this study's comparisons? Answer: no; none of the four geometry-only models reached the prespecified ranking target on held-out Swiss Dwellings sites.
  - The ρ ≥ 0.80 target stays in Methods 2.9; the diagnostics stay in Figure S7 and Table S4.
  - The door, packing and route explanation is now marked as a likely reason that the comparison did not test directly.
  - The scope is limited to the four tested models.
- **Similar passages elsewhere:**
  - 3.3: the single-commuter lower-bound sentence is now plain, and the "unbounded smallest-bin" technicality is removed (Figure 4 shows it).
  - 3.4: the sensitivity paragraph now leads with the conclusion, then the two checks that matter for interpretation (drop-leaf table; 0.90 m walkways).
  - 3.6: "never reaches adequacy" is made precise ("does not reach the 50% adequacy crossing within the 20 m² grid").

## 2. Priority results in the text; detail in tables and captions

**Kept in the text:** the numbers that carry the argument:
- S0 full-function shares and improved shares;
- the two-person median gains with their CIs;
- the observed parent-and-child minimum-adequate-area reduction 10.78 m²;
- the generated-shell peaks (7.32 and 6.00 m²);
- 55.7% and 52.7%;
- the 8 m² two-person rates (40.4% and 49.6%);
- 0.5151 (walkway width);
- the Hong Kong 2.51 m² and 2.24 [1.66, 2.82] m²;
- the couple kit results (15.39 vs 16.12 m²; 51 vs 30 of 120);
- the showcase 3.48 m²;
- the single-room 7.60 m².

**Moved out of the prose.** Every moved number is still in the paper:

| Number(s) | Now in |
| --- | --- |
| benchmark +0.0087 and shortfall 0.0034 | S3 Fig legend |
| 100.0% valid | S3 Fig / Table S2 |
| remote-worker median 1.33 [0.75, 3.11] | Table 3 |
| generated-shell all-pair 1.34 | Table 3 |
| generated-shell ΔA_min 1.68 / 3.63 / 5.53 / 6.45 | Table 3 |
| 8–10 m² medians 0.75 / 0.69 | Fig 4 caption |
| sensitivity −0.0122 / −0.0160 / −0.0102 / −0.0267 / −0.0199 | S4 Fig legend |
| within-bin IQR 0.205 / 0.190 | Fig 5 caption |
| single-person 8 m² rates 30.0 / 27.3 | Table 4 |
| Hong Kong A_min endpoints (13.40→12.37, 19.58→17.07, 18.57→16.33) | Fig 6 caption |
| commuter kit 184 vs 246 | S5 Fig legend / Table S3 |
| 12 m² analogue range −0.52 to +1.38 | S6 Fig legend |

## Checks

- Across the manuscript, S1 Text and the supplementary legends, no number is lost or added. All citation keys are kept.
- The Abstract is 277 words (limit 300).
- Readability:
  - Results: 21.7 words per sentence, 7% of sentences over 35 words, 8.0 numbers per 100 words (was 8.9);
  - whole text: 21.1 words per sentence;
  - main text about 5,830 words.

## Next

Codex rebuilds the PLOS package with `scripts/16_build_plos.py`. The figure captions and the S3, S4 and S6 Fig legends changed.
