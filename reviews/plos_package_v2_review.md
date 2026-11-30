# PLOS ONE package v2 review (R3)

**Reviewer:** Claude, 2026-11-30. **Package:** PR #27 (`codex/plos-package-v2`, a7f00c2).

**Verdict: APPROVED, merged.** The PLOS ONE package is ready for the authors' final steps.

## Checked

- **`Manuscript.pdf`** (37 pages, down from 44). Its text matches `paper/plos_one/manuscript.md`:
  - the new plain-language Abstract and Introduction;
  - the R2 review edits: "generated shell" in 3.1, "on the 0–1 capacity scale", "indicate that this mechanistic split is not driven", "among observed plans that gain";
  - "Yet none ties" as decided by the authors;
  - both Acknowledgments paragraphs, as in v1, pending the authors' own instruction to Codex.
- **Approved formatting is kept:**
  - headings are numbered once; no Keywords;
  - Table 3 is on a landscape page with its title above;
  - bold appears only on the block headings and on 6.21 [4.20, 10.00], 5.00 [4.20, 8.00] and 10.78 [9.15, 12.70];
  - the "Bold values" note is present.
- **No leftovers.** There are no `[@key]`, `[CITE` or `[NEEDS` strings; the only "@" is the corresponding author's email.
- **`S1_Text.pdf`** (5 pages) contains all moved detail (e.g. 46,830 raw records, the 2.79 mm Hausdorff audit, the 108,202 census count). Its citations use the main list's numbers: [27] Swiss Dwellings, [28] ResPlan and [29] ABO match the `.bbl` order. Its caption "S1 Text. Detailed methods." is in the manuscript's Supporting information list.
- **`SUBMISSION_FORM.md`:** the Abstract is updated to the new text. **`START_HERE.md`:** S1 Text is added to the upload list, and rebuild instructions are added.
- **Build scripts** (`scripts/16_build_plos.py`, `plos_source.py`, `plos_latex.py`, `plos_word.py`) are committed, so the package can now be rebuilt from the repository. The text transformations are formatting only:
  - "Figure n" → "Fig n";
  - author-line formatting;
  - bolding of the approved cells;
  - one caption split ("strategies in two-dimensional" → "strategies. Two-dimensional") so that the Fig 2 caption has a PLOS title sentence.

## Optional nit

- S1 Text has no reference list of its own. A one-line note ("Reference numbers refer to the reference list of the main article.") would help readers. It is not required.

## Still with the authors

- **AI-use disclosure.** The authors will instruct Codex directly.
- **Funder-role sentence.** Add it in the Financial Disclosure field if it applies.
- **Co-authors' emails and ORCIDs** in Editorial Manager.
