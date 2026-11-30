# PLOS ONE flow revision (W2): close every paragraph, link every section

**From:** Claude, 2026-11-30. **For:** Gemini.

**Branch:** `gemini/plos-flow`. Open a PR; do not merge.

**Source:** `paper/plos_one/manuscript.md`. Claude has already replaced the Abstract (236 words, 6 numbers); do not edit it.

**Read first:** `docs/WRITING_STANDARD.md` (new; it is short).

## The problem

The opening sentences are good. But many paragraphs end on a detail, such as a table pointer, a lower-bound technicality or a definition, instead of a takeaway, and the subsections do not say why each question follows from the last. The logic is all there, but the reader has to close it themselves. Your job is to close it on the page.

## Rules

- Apply `docs/WRITING_STANDARD.md` rules 4–12 to Results (3.1–3.6), Discussion (4.1–4.3) and Conclusions.
- **Every paragraph must end with its takeaway.** The table below gives the target takeaway for each paragraph. Adapt the wording, but keep the meaning, and add no claim that the Results do not support.
- **Every Results subsection (3.2–3.6) opens with one linking clause** saying why this question follows from the previous answer.
- Move technical details from paragraph ends into the middle, or into a parenthesis there.
- No new numbers, no lost numbers, no new references. Every figure and table callout stays.
- Do not edit the Abstract, the Introduction (except where a term must match), Methods, captions, tables or Acknowledgments.
- Targets: mean sentence length ≤ 23 words, ≤ 10% of sentences over 35 words, no sentence over 40 words.

## Target outline: link → takeaway (last sentence)

| ¶ | Opening link (new or kept) | Closing takeaway |
| --- | --- | --- |
| 3.1 P1 | keep | Every comparison below therefore rests on layouts that were independently checked, not on drawn or assumed arrangements. (Move the FCI definition sentence earlier in the paragraph.) |
| 3.1 P2 | keep | Whether transformable furniture helps is decided by the layout of a home, not by its floor area. |
| 3.1 P3 | Shorten to 2–3 sentences. | Differences between strategies therefore measure the furniture, not the quality of the search. |
| 3.2 P1 | "We first ask how often transformable furniture is needed at all." | For most observed homes, transformable furniture is not needed. |
| 3.2 P2 | keep | Its value must therefore be sought in particular homes, which the next section identifies. |
| 3.3 P1 | "Which homes, then, gain?" | Transformable furniture pays off mainly for two people sharing a compact home. (Move the single-commuter lower-bound sentence into the middle.) |
| 3.3 P2 | keep | Homes that are too small or already large enough gain little; the gains lie in between. |
| 3.4 P1 | "Gains of the same size can arise in different ways." | Couples need furniture that switches between day and night, whereas parent-and-child households mainly need compact pieces. |
| 3.4 P2 | keep | The split between form and switching is robust, but wider accessible walkways cost far more space than transformable furniture can recover. |
| 3.5 P1 | "If layout rather than area decides whether a home works, area rules should misjudge homes." | Applied to observed plans, the 45 m² benchmark would mostly exclude smaller homes that work. (Move the one-person comparison into the middle.) |
| 3.5 P2 | keep | Floor-area rules therefore err in both directions: generous benchmarks exclude workable homes, and very low statutory floors admit unworkable ones. |
| 3.6 P1 | "Hong Kong's 8 m² rule makes the smallest homes a direct test." | Daily switching alone is worth 2.24 m² for couples, a saving that a minimum-area rule could take into account. |
| 3.6 P2 | keep | Shrinking furniture is not the answer for single occupants. |
| 3.6 P3 | keep | Furniture dimensions should be chosen for the floor-area band, not standardized for all compact homes. (Already the closing sentence; keep it.) |
| 4.1 P1 | keep | Floor area alone is therefore a poor guide to whether a compact home works. |
| 4.1 P2 | keep | Single-room and whole-home studies measure different things, so their results do not conflict. |
| 4.1 P3 | keep | Explicit layout testing, not a geometry-only shortcut, remains necessary for comparisons like ours. |
| 4.2 P1–P3 | keep | Each paragraph ends with the action for its audience (regulators, architects, manufacturers) in one sentence. |
| 4.3 | keep | Each scope boundary ends with what future work would add. (Already so; tighten only.) |
| 5 P1–P2 | keep | The last sentence of the paper restates the central message (`WRITING_STANDARD.md` rule 1) in plain words. |

## Deliverables

- `paper/plos_one/manuscript.md`, revised.
- In `paper/plos_one/NOTES_FROM_WRITER.md`, a new section "W2" listing:
  1. the first and last sentence of every revised paragraph (so Claude can run the rule-7 test);
  2. the `readability_report.py` output before and after;
  3. any takeaway you could not support from the Results, which you then left out.

## After W2: cold read (author)

Open a **new** Gemini chat with no project context. Paste the Abstract and Introduction from the revised PDF and ask:

> "In two sentences, what is this paper's main finding and why does it matter? Then list every sentence where you had to reread or got confused."

Send the answer to Claude. If the summary differs from the central message in `WRITING_STANDARD.md`, the story is revised before the build.
