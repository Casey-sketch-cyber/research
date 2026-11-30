# Readability revision for PLOS ONE

**From:** Claude, 2026-11-30.

**Source text:** `paper/plos_one/manuscript.md`. From now on this is the single editable source for the PLOS ONE submission. Claude has already rewritten the Abstract and the Introduction; use them as the model.

## Why

The science and the story are sound: Peng's structure holds, and almost every paragraph opens with its message. The problem is the sentences. Reviewers from architecture, housing and planning must be able to read the paper without decoding it.

`python scripts/readability_report.py paper/plos_one/manuscript.md`, prose only:

| Section | Mean sentence (words) | Sentences > 35 words | Technical labels / 100 words |
| --- | ---: | ---: | ---: |
| Introduction, before | 40.9 | 52% | 2.4 |
| Introduction, after Claude's rewrite | 23.1 | 15% | 1.0 |
| 2. Methods | 40.6 | 40% | 3.5 |
| 3. Results | 30.5 | 28% | 5.6 |
| 4. Discussion | 39.1 | 55% | 1.7 |
| 5. Conclusions | 33.6 | 43% | 2.6 |

Accurate scientific prose for a broad journal averages about 20–25 words per sentence.

## Targets (every section)

- Mean sentence length 25 words or fewer.
- At most 15% of sentences over 35 words.
- No sentence over 50 words, except list items with numbers.
- Technical labels at most 2 per 100 words in Results and Discussion. Labels are S0/S1/S2, ΔEA, A_min, FCI, FCI_q, TB, D1–D6, "identified", "bound-only" and "support".
- Main text (Introduction to Conclusions) about 8,000 words or fewer. Move detail to S1 Text (below) rather than cutting it.

## Style sheet

1. **One idea per sentence.** Split any sentence that carries a claim plus a qualifier plus a mechanism. Put the subject and verb early; avoid opening with long participle phrases ("Translating …, Decomposing …").
2. **Plain words first, label second.** Name a thing in words, and add the label only where a figure or table uses it:
   - "the static strategy (S0)", "the one-position strategy (S1)", "the switched strategy (S2)". Never use a bare "S2" in prose; write "the switched strategy" or "switched (S2)".
   - "equivalent-area gain" instead of ΔEA, and "minimum adequate area" instead of A_min, in Results, Discussion and Conclusions. Keep the symbols in Methods equations and tables.
   - "functional capacity (FCI)": keep FCI, as it is the core measure, but remind the reader in words at the start of Results ("the share of scheduled activity-hours served").
   - Dataset names instead of D-codes in prose: "Swiss Dwellings", "ResPlan", "generated shells", "observed plans". Keep D1–D3 in tables and in the Methods corpus paragraph.
   - "Generated shells" stays, because it matches Figure 4 and the tables. Define it once in Methods: "simple model dwellings of controlled size and shape".
   - "identified", "bound-only" and "support": explain them once in Methods 2.8 in plain words ("gains that could be measured exactly", "gains known only as a lower bound"). In Results, use the plain phrase or point to the table notes.
3. **No noun stacks.** At most three nouns in a row. Rewrite "dimension-sensitive quality index evaluation", "schedule-weighted functional capacity" and "multi-slot pedestrian reachability" as phrases with verbs or prepositions.
4. **Verbs over nominalizations.** "We compared …", not "A comparison was performed …". Prefer active voice in Methods too ("We rasterized each plan …").
5. **Numbers.** Keep the numbers-per-100-words levels reached in Stage 1b. Do not add numbers back. At most two numbers per sentence in Results.
6. **Paragraphs.** Keep "one message per paragraph" and the opening message sentence. A reader who reads only first sentences should get the whole story.
7. **Citations.** Keep every `[@key]` and its claim. Do not add references.

## What moves to S1 Text ("Detailed methods")

Create `paper/plos_one/S1_Text.md`, titled "S1 Text. Detailed methods". Move, verbatim or lightly edited, the material a reader does not need to follow the argument:
- Section 2.2: the cleaning and deduplication steps, and the per-source counts beyond Table 1.
- Section 2.4: the full furniture parameter detail already in S1 Table; keep a short summary in the main text.
- Section 2.5: solver internals (warm start, portfolio, time limits); keep one plain paragraph in the main text.
- Section 2.6: the validator's technical procedure (disc erosion, BFS, Hausdorff audit); keep what it checks, in words.
- Section 2.8: the formal support-case list (exact zero / point-identified / lower bound / upper bound); keep the definition and one sentence pointing to S1 Text.
- Section 2.9: the detailed settings of the five auxiliary analyses (ablations, benchmark, room analogue, surrogate, kit quality factors); keep one or two sentences per analysis in the main text.

**Every number moved from the main text must appear in S1 Text, a table, a caption or the supplement.** Cite "S1 Text" where the detail used to be. PLOS numbers S1 Text separately from S1 Fig and S1 Table, so nothing else is renumbered.

## Who does what

| Step | Who | What | Branch |
| --- | --- | --- | --- |
| R0 | Claude | Abstract and Introduction rewrite; `scripts/readability_report.py`; this brief | `main` (done) |
| R1 | Gemini | Methods (with S1 Text), then Results, then Discussion and Conclusions. Commit per section and run the report after each. | `gemini/plos-readability` |
| R2 | Claude | Review with the report plus a full read for meaning drift; edit lines directly where that is quicker; merge | — |
| R3 | Codex | Rebuild the PLOS package from `paper/plos_one/manuscript.md` and `S1_Text.md`, and commit the build script | `codex/plos-package-v2` |

### R1 rules for Gemini

- Change wording only. Every finding, number, citation, figure and table callout stays. No new claims; do not strengthen or weaken any claim.
- Do not edit the Abstract, the Introduction, the Acknowledgments or the references. If something there clashes with your terms, note it in `NOTES_FROM_WRITER.md`.
- Keep section numbers and headings. You may shorten a heading if it gets clearer; the Results headings must stay claims.
- After each section, paste the `readability_report.py` line for that section into the commit message.
- In `paper/plos_one/NOTES_FROM_WRITER.md`, list:
  - what moved to S1 Text;
  - the before/after metrics;
  - any sentence where simplifying risked changing the meaning (Claude checks these first).
- Update `paper/plos_one/claims_map.md` (copy from `paper/buildings/` and adjust).

### R3 rules for Codex (after Claude merges R1)

- Build from `paper/plos_one/manuscript.md`, `paper/plos_one/S1_Text.md` and `paper/buildings/supplementary_legends.md`. Commit the build script (e.g. `scripts/16_build_plos.py`), so the package is reproducible from the repository.
- Keep everything approved in PR #25: the PLOS template, headings without double numbers, no keywords, table layout and bold values, figures, SI files and the form.
- Add `S1_Text.pdf` to Supporting Information and its caption ("S1 Text. Detailed methods.") to the SI list.
- Update the Abstract in `SUBMISSION_FORM.md`.
- Do not change wording or numbers.
