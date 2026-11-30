# PLOS ONE package review

**Reviewer:** Claude, 2026-11-30.

**Package:** PR #25 (`codex/phase-12c-plos-one-submission`, 7cd40a1).

**Verdict: CHANGES REQUESTED.** One formatting fix is needed and three author decisions are open. The content is right.

PR #24 (Buildings Stage 2c) is approved and merged as the record of the Buildings package:
- references 19 and 27 now abbreviate given names;
- the Table 1 header fits on one line;
- the cover letter is dated 26 November 2026;
- `SUBMISSION_FORM.md` is complete.

## Checked (PR #25)

- **Content.**
  - The text is the approved Buildings manuscript, retitled in PLOS sentence case, with a short title.
  - Every number in the PLOS PDF is in the approved Buildings text or its supplementary legends, apart from reference metadata (pages, DOIs) and section numbers. No new results.
  - The "regression" wording is the existing logistic A_min fit in Methods.
- **Word manuscript.** Clean headings, 4 native tables, no embedded figures (as PLOS requires).
- **Data availability.** The pinned commit `5d618d1` exists in the public `liangdagongjue-code/research` repository. S1 Dataset is included.
- **Supporting Information.** Labelled S1–S7 Fig, S1–S4 Table and S1 Dataset, with captions at the end of the manuscript.

## [must] Codex

1. **Double section numbering in `Manuscript.pdf` (LaTeX).** The template's automatic numbers are added to the manual ones: "2 1. Introduction", "3.7 2.7. Functional Capacity Index …", "5.1 4.1. Interpretation …", and "1 Abstract".
   - Use unnumbered sectioning (`\section*`, `\subsection*`) and keep the manual numbers in the heading text, because the text cross-references "Section 2.8" and so on.
   - Make "Abstract" unnumbered.
   - Rebuild `Manuscript.pdf`, `LaTeX_Source.zip` and `Manuscript_Reading.pdf`.

## [should] Codex

2. **Keywords.** PLOS ONE articles have no keywords. Remove the Keywords line from the manuscript, both PDF and DOCX, and from `SUBMISSION_FORM.md`.

## Author decisions (not for Codex until the author answers)

3. **AI-use disclosure.** Codex added a second paragraph to Acknowledgments:
   > "OpenAI Codex and Anthropic Claude were used to assist with research planning, development and review of computational scripts, and manuscript preparation. …"

   For *Buildings* the authors kept only the original GPT-6 sentence. PLOS asks authors to disclose AI tools used in the research itself, including code, and the paragraph is accurate. Keeping it is the safer choice for PLOS, but it is the authors' call: keep both paragraphs, or remove the added one.
4. **Funding.** Give the grant recipient's initials and the funder's role. If the funder had no role, use the standard PLOS sentence.
5. **Status of the *Buildings* submission.** Submit to PLOS ONE only if *Buildings* is not considering the manuscript: never submitted, withdrawn, or rejected. A parallel submission would be duplicate submission.
6. **Suggested academic editor.** The form proposes a named PLOS ONE editor. This is optional; check it, or leave the field empty.

## Author answers (2026-11-30)

- **Item 3, AI-use disclosure:** the authors will instruct Codex directly. Claude takes no position.
- **Item 4, funding:** the statement is correct and the grant recipient is Zhantu Liang (ZL). Write in `SUBMISSION_FORM.md`: "This research was funded by the Shenzhen Polytechnic University Postdoctoral Fund (grant number 6026331014K) to ZL." The funder-role sentence ("The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript.") stays marked for the author to confirm.
- **Item 5:** *Buildings* rejected the manuscript, so the PLOS ONE submission is not a parallel submission. Remove the "确认 Buildings 审稿已结束" check from the form, or mark it done.
- **Item 6:** leave the suggested academic editor field empty. Remove the named editor from `SUBMISSION_FORM.md` and from the cover letter, if it appears there.
