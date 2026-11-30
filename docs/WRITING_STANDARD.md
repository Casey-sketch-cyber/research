# Writing standard: easy to read, concise, closed logic

**From:** Claude, 2026-11-30. **Applies to:** every manuscript in this repository. It adds to `docs/WRITING_GUIDE.md` (Peng's story method). The story method decides *what* each paragraph says; this standard decides *how* the reader receives it.

## Sources

The rules below come from two well-tested guides:
- Mensh & Kording, "Ten simple rules for structuring papers", *PLOS Comput Biol* 2017 (doi:10.1371/journal.pcbi.1005619);
- Gopen & Swan, "The science of scientific writing", *American Scientist* 1990.

## Paper level

1. **One central message.** Every section serves it, and side threads stay short or go to the supplement. For this paper:
   > Floor area alone does not tell whether a compact home works; turning verified furniture layouts into floor area shows that transformable furniture adds real space only for particular households and home sizes.
2. **Write for a reader new to the topic.** Each new term is defined in words at first use, and the paper uses as few named quantities as possible.
3. **No zig-zag.** Each topic is treated in one place. The same concept keeps the same name everywhere, and that name matches the figures.

## Paragraph level: context → content → conclusion (C-C-C)

4. **First sentence:** what the paragraph is about, linked to what came before.
5. **Middle:** the evidence, with only the numbers that carry the claim.
6. **Last sentence:** the takeaway, meaning what the reader should now believe. Never end a paragraph on a technical detail, a parenthetical or a table pointer; put those in the middle.
7. **Between subsections:** the first sentence says why this question follows from the last answer ("Because most homes already work with static furniture, we next ask which homes do gain.").

**Test:** reading only first and last sentences should give the whole argument.

## Sentence level (Gopen & Swan)

8. **Old before new.** Start the sentence with something the reader already knows; put the new point at the end, which is where emphasis falls.
9. **Keep subject and verb close.** Do not put a long phrase between them.
10. **Put the action in the verb.** Write "the rule would exclude workable homes", not "the rule's disagreement with adequacy".
11. **One idea per sentence.** Keep sentences to about 20–25 words on average, with none over 40, except lists.
12. **Plain words first, label second.** Name things in words; use a label (S2, ΔEA, A_min) only where a figure or table needs it.

## Numbers

13. **The abstract carries at most about six numbers.** Published PLOS ONE and urban-studies abstracts on housing often carry one or none. A number appears in the abstract only if the conclusion depends on it.
14. **In Results, each claim gets at most one headline estimate** (with its CI if it is central). The rest go to tables, captions or supplementary material.

## Before and after, from this paper

**Before:**
> "With day–night switching, a 45 m² two-person benchmark proposed in housing research disagreed with our layout-based adequacy check in about half of observed two-person cases."

The subject is a long noun phrase, and the action is buried in "disagreed with … check". The reader cannot tell which way the error goes.

**After:**
> "A proposed 45 m² minimum for two people would have ruled out many smaller homes whose verified layouts work: the area rule and the layout check disagreed in about half of observed two-person cases."

The action is in the verb ("would have ruled out"), the meaning comes first, and the size of the effect comes second.

## Check before every submission

- **Cold read.** A reader with no context, such as a fresh Gemini chat, reads the Abstract and Introduction and states the central message in two sentences, then lists where they got lost. If their summary differs from rule 1, revise the story, not just the sentences.
- **`scripts/readability_report.py`:** at most about 25 words per sentence on average, at most 15% of sentences over 35 words.
- **First-and-last-sentence read** of every Results paragraph (rule 7 test).
