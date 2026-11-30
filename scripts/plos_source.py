"""Prepare the approved PLOS ONE manuscript for the Word and LaTeX builds."""

from __future__ import annotations

from pathlib import Path
import re


_MAIN_CAPTION = re.compile(r"^\*\*(Figure [1-6]|Table [1-4])\.\*\* (.+)$")
_MAIN_CALLOUT = re.compile(r"\b(?:Figure [1-6]|Table [1-4])\b")
_SUPPORTING_CAPTION = re.compile(r"^\*\*(Figure|Table) (S[1-7]):\*\* (.+)$", re.MULTILINE)
_SUPPORTING_CALLOUT = re.compile(r"\b(Figure|Table) (S[1-7])\b")
_CITATION = re.compile(r"@([\w:-]+)(?=;|\])")
_SUPERSCRIPTS = {"¹": "1", "²": "2", "³": "3"}

_TABLE_3_HEADER = (
    r"| Sample / Household | Pairs | Full S0 | S2 > S0 | Form effect | Time effect "
    r"| Identified n | Median $\Delta\text{EA}$ | Bound-only n | Lower bound "
    r"| All-pair $\Delta\text{EA}$ | $\Delta A_{\min}$ |"
)
_TABLE_3_OLD_DIRECTION = " Higher values (↑) indicate greater capacity or floor-area savings."
_TABLE_3_KEY = (
    r" Sample / Household identifies the reference population and household schedule. "
    r"Pairs counts matched dwelling–household pairs. Full S0 is the percentage of pairs with "
    r"$\text{FCI} = 1$ under static furniture. S2 > S0 is the percentage with a higher FCI under "
    r"form + time than under static furniture. Form effect and Time effect are the mean paired FCI "
    r"differences for S1 minus S0 and S2 minus S1, respectively. Identified n counts pairs with "
    r"point-identified positive equivalent-area gains. Median $\Delta\text{EA}$ reports the median "
    r"among those gains (m²). Bound-only n counts improved pairs with support bounds only. Lower bound "
    r"is the support-valid lower bound on the median across all improved pairs (m²). All-pair "
    r"$\Delta\text{EA}$ gives the lower and upper bounds on the median across all pairs, including "
    r"unchanged pairs (m²). $\Delta A_{\min}$ is the reduction in minimum adequate area from S0 to S2 "
    r"at $\tau = 0.95$ (m²). Higher values (↑) indicate larger gains in functional capacity or "
    r"floor-area savings in the effect and area columns."
)
_EMPHASIS_NOTE = " Bold values are discussed in the text."
_TABLE_3_PLAIN_HEADINGS = (
    "Swiss Dwellings (D1)", "ResPlan (D2)", "Pooled sensitivity (D1 + D2 + D3)",
)
_BOLD_VALUES = {
    3: ("6.21 [4.20, 10.00]", "5.00 [4.20, 8.00]", "10.78 [9.15, 12.70]"),
    4: ("55.7%", "52.7%"),
}


def plos_labels(text: str) -> str:
    """Spell main and supporting-item callouts as used in PLOS ONE."""
    text = _SUPPORTING_CALLOUT.sub(
        lambda match: f"{match[2]} {'Fig' if match[1] == 'Figure' else 'Table'}", text
    )
    return re.sub(r"\bFigure (?=[1-6]\b)", "Fig ", text)


def _front_matter(front: str) -> list[str]:
    title, short_title, authors, *details = [line for line in front.splitlines() if line]
    *affiliations, contact = details
    authors = re.sub(
        r" ([¹²³])(,\*)?",
        lambda match: "^" + _SUPERSCRIPTS[match[1]] + (r"\*" if match[2] else "") + "^",
        authors,
    )
    numbered = [_SUPERSCRIPTS[line[0]] + line[1:] for line in affiliations]
    corresponding, email = contact.split(". E-mail: ", 1)
    return [title, short_title, authors, *numbered, corresponding, f"E-mail: {email}"]


def _replace_cell(table: str, before: str, after: str) -> str:
    original = f"| {before} |"
    if table.count(original) != 1:
        raise ValueError(f"Expected exactly one table cell containing {before!r}")
    return table.replace(original, f"| {after} |", 1)


def _table_blocks(name: str, caption: str, table: str) -> list[str]:
    title, note = caption.split(". ", 1)
    table_num = int(name[-1])
    if table_num == 3:
        table = _TABLE_3_HEADER + "\n" + table.split("\n", 1)[1]
        for heading in _TABLE_3_PLAIN_HEADINGS:
            table = _replace_cell(table, f"**{heading}**", heading)
        if not note.endswith(_TABLE_3_OLD_DIRECTION):
            raise ValueError("Table 3 direction note does not match the approved source")
        note = note.removesuffix(_TABLE_3_OLD_DIRECTION) + _TABLE_3_KEY
    for value in _BOLD_VALUES.get(table_num, ()):
        table = _replace_cell(table, value, f"**{value}**")
    if table_num in _BOLD_VALUES:
        note += _EMPHASIS_NOTE
    return [f"**{name}.** {title}.", table, note]


def _place_main_items(blocks: list[str]) -> list[str]:
    items = {}
    retained = []
    pending = iter(blocks)
    for block in pending:
        match = _MAIN_CAPTION.fullmatch(block)
        if match is None:
            retained.append(block)
            continue
        name, caption = match.groups()
        if name in items:
            raise ValueError(f"Duplicate caption: {name}")
        if name.startswith("Table"):
            table = next(pending, "")
            if not table.startswith("| "):
                raise ValueError(f"Expected a Markdown table beneath {name}")
            items[name] = _table_blocks(name, caption, table)
        else:
            if name == "Figure 2":
                caption = caption.replace("strategies in two-dimensional", "strategies. Two-dimensional", 1)
            items[name] = [f"**{name}.** {caption}"]

    ordered = []
    placed = []
    for block in retained:
        ordered.append(block)
        for callout in _MAIN_CALLOUT.findall(block):
            if callout in items:
                ordered.extend(items.pop(callout))
                placed.append(callout)
    for label, count in (("Figure", 6), ("Table", 4)):
        if [item for item in placed if item.startswith(label)] != [
            f"{label} {index}" for index in range(1, count + 1)
        ]:
            raise ValueError(f"Unexpected {label.lower()} placement: {placed}")
    return ordered


def _supporting_captions(supplement: str) -> list[str]:
    matches = _SUPPORTING_CAPTION.findall(supplement)
    expected = [("Figure", f"S{i}") for i in range(1, 8)] + [
        ("Table", f"S{i}") for i in range(1, 5)
    ]
    if [(kind, number) for kind, number, _ in matches] != expected:
        raise ValueError("Supporting figure and table caption labels are missing or out of order")
    return [
        f"**{number} {'Fig' if kind == 'Figure' else 'Table'}.** {caption}"
        for kind, number, caption in matches
    ]


def prepare_manuscript(repo: Path) -> str:
    """Return PLOS ONE Markdown with the approved prose, figures, and table formatting."""
    manuscript = (repo / "paper/plos_one/manuscript.md").read_text(encoding="utf-8-sig")
    supplement = (repo / "paper/buildings/supplementary_legends.md").read_text(encoding="utf-8-sig")
    front, rest = manuscript.split("\n## Abstract\n", 1)
    body, references = rest.split("\n## References\n", 1)
    if re.sub(r"<!--.*?-->", "", references, flags=re.DOTALL).strip():
        raise ValueError("Expected to build references from citation keys, before supporting captions")
    body_blocks = _place_main_items(("## Abstract\n" + body).strip().split("\n\n"))
    blocks = [
        *_front_matter(front),
        *body_blocks,
        "## References",
        "## Supporting information",
        *_supporting_captions(supplement),
        "**S1 Dataset.** Data and code underlying the reported findings.",
        "**S1 Text.** Detailed methods.",
    ]
    result = "\n\n".join(plos_labels(block) for block in blocks) + "\n"
    before = list(dict.fromkeys(_CITATION.findall(manuscript)))
    after = list(dict.fromkeys(_CITATION.findall(result)))
    if len(before) != 30 or before != after:
        raise ValueError("The manuscript's 30 first-citation keys changed order")
    return result
