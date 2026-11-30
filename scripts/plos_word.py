"""Build the reviewed PLOS ONE Word manuscript, proof, and methods supplement."""

from __future__ import annotations

import argparse
from importlib import import_module
from pathlib import Path
import re
import sys

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION_START
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Mm, Pt, RGBColor
from docx.text.paragraph import Paragraph
from pypdf import PdfReader

FIGURE = re.compile(r"^Fig [1-6]\. ")
TABLE = re.compile(r"^Table [1-4]\. ")
SUPPORTING = re.compile(r"^S[1-7] (?:Fig|Table|Dataset|Text)\. ")
MARKDOWN = "markdown-smart+autolink_bare_uris"


def layout(document, word, *, manuscript: bool) -> None:
    section = document.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.left_margin = section.right_margin = Mm(16 if manuscript else 23)
    section.top_margin = section.bottom_margin = Mm(21)
    section.footer_distance = Mm(10)
    if manuscript:
        word.line_numbers(section)
    word.number_pages(section)
    section.footer.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT

    for style in document.styles:
        if style.type == WD_STYLE_TYPE.PARAGRAPH:
            style.paragraph_format.line_spacing = 2.0 if manuscript else 1.25
            style.paragraph_format.widow_control = True
    for name in ("Normal", "Body Text", "First Paragraph", "Compact"):
        style = document.styles[name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(11)
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.space_before = Pt(0)

    for name, size in (("Title", 16), ("Heading 1", 13), ("Heading 2", 11), ("Heading 3", 11)):
        style = document.styles[name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.space_before = Pt(9)
        style.paragraph_format.space_after = Pt(3)
        for border in style.element.xpath("./w:pPr/w:pBdr"):
            border.getparent().remove(border)

    if not manuscript:
        return
    for name in ("Reference Entry", "Figure Caption", "Main Table Title", "Supporting Caption"):
        style = document.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        style.base_style = document.styles["Normal"]
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.space_before = Pt(1)
    document.styles["Supporting Caption"].paragraph_format.space_after = Pt(3)
    refs = document.styles["Reference Entry"].paragraph_format
    refs.left_indent = Mm(7)
    refs.first_line_indent = Mm(-7)


def landscape_table_three(document, word, table) -> None:
    """Place Table 3 and its note between linked portrait sections."""
    title = next(p for p in document.paragraphs if p.text.startswith("Table 3. "))
    note_xml = table._tbl.getnext()
    if title._p.getnext() is not table._tbl or note_xml.tag != qn("w:p"):
        raise ValueError("Table 3 must appear between its approved title and notes")
    note = Paragraph(note_xml, document._body)
    if not note.text.endswith("Bold values are discussed in the text."):
        raise ValueError("Table 3 is missing the full approved note")

    landscape = document.add_section(WD_SECTION_START.NEW_PAGE)
    title._p.addprevious(document.paragraphs[-1]._p)
    landscape.orientation = WD_ORIENT.LANDSCAPE
    landscape.page_width, landscape.page_height = Inches(11), Inches(8.5)
    word.line_numbers(landscape)

    portrait = document.add_section(WD_SECTION_START.NEW_PAGE)
    note_xml.addnext(document.paragraphs[-1]._p)
    portrait.orientation = WD_ORIENT.PORTRAIT
    portrait.page_width, portrait.page_height = Inches(8.5), Inches(11)
    word.line_numbers(portrait)

    widths = tuple(map(Mm, (30, 12, 14, 14, 24, 24, 18, 25, 20, 19, 22, 24)))
    for width, column in zip(widths, table.columns, strict=True):
        column.width = width
    for row in table.rows:
        for width, cell in zip(widths, row.cells, strict=True):
            cell.width = width
            for paragraph in cell.paragraphs:
                suppress = OxmlElement("w:suppressAutoHyphens")
                suppress.set(qn("w:val"), "true")
                paragraph._p.get_or_add_pPr().append(suppress)
                for size_node in paragraph._p.xpath(".//w:sz | .//w:szCs"):
                    size_node.set(qn("w:val"), "18")


def bibliography(args, conversion):
    keys, text = conversion.read_bibliography(args.bbl)
    text = re.sub(r"et(?:~|\s+)al\.\.", "et~al.", text)
    # Escape underscores in DOI display text. Keep the URL targets unchanged.
    text = re.sub(r"\{doi:[^{}]+\}", lambda match: re.sub(r"(?<!\\)_", r"\\_", match[0]), text)
    raw = args.scratch / "native-references.docx"
    conversion.convert(args.pandoc, text, raw, "latex-smart")
    refs = Document(raw)
    entries = [p for p in refs.paragraphs if p.text.strip()]
    return refs, dict(zip(keys, enumerate(entries, 1), strict=True))


def append_references(document, conversion, bibliography_doc, entries, *, before) -> None:
    for number, entry in entries:
        item = conversion.transplant(entry._p, bibliography_doc, document)
        before._p.addprevious(item)
        ref = Paragraph(item, document._body)
        ref.style = document.styles["Reference Entry"]
        marker = ref.add_run(f"{number}. ")
        first_piece = next(child for child in item if child.tag != qn("w:pPr"))
        first_piece.addprevious(marker._r)


def manuscript(args, word, conversion, bibliography_doc, entries) -> None:
    source = args.markdown.read_text(encoding="utf-8")
    formatted = conversion.number_citations(source, list(entries))
    raw = args.scratch / "native-main.docx"
    conversion.convert(args.pandoc, formatted, raw, MARKDOWN)
    native = Document(raw)
    layout(native, word, manuscript=True)
    atoms_before = conversion.atoms(native._body._element)
    equations = len(native._body._element.xpath(".//m:oMath"))
    first = native.paragraphs[0]
    first.style = native.styles["Title"]
    supporting_heading = None
    for paragraph in native.paragraphs[1:]:
        identifier = paragraph.style.style_id
        text = paragraph.text
        if identifier in {"Heading2", "Heading3", "Heading4"}:
            paragraph.style = native.styles[f"Heading {int(identifier[-1])-1}"]
            if text == "Abstract":
                paragraph.paragraph_format.page_break_before = True
            if text == "Supporting information":
                supporting_heading = paragraph
        elif FIGURE.match(text):
            paragraph.style = native.styles["Figure Caption"]
        elif TABLE.match(text):
            paragraph.style = native.styles["Main Table Title"]
            paragraph.paragraph_format.keep_with_next = True
        elif SUPPORTING.match(text):
            paragraph.style = native.styles["Supporting Caption"]

    if len(native.tables) != 4 or supporting_heading is None:
        raise ValueError("Expected four tables and a Supporting information section")
    grid = native.styles.add_style("Manuscript Table", WD_STYLE_TYPE.TABLE)
    table_styles = {"MDPItable": grid, "MDPI42tablebody": native.styles["Normal"]}
    for i, table in enumerate(native.tables):
        conversion.format_table(table, i, table_styles)
        if i == 2:
            landscape_table_three(native, word, table)
    if conversion.atoms(native._body._element) != atoms_before:
        raise ValueError("Table or section formatting changed the manuscript text")
    if len(native._body._element.xpath(".//m:oMath")) != equations:
        raise ValueError("Table or section formatting changed the number of native equations")
    if native.inline_shapes or native._body._element.xpath(".//w:footnoteReference"):
        raise ValueError("The manuscript must use separate figure files and omit footnotes")

    append_references(native, conversion, bibliography_doc, entries.values(), before=supporting_heading)
    conversion.scrub_core(native, first.text)
    output = args.out / "Manuscript.docx"
    proof = args.out / "Manuscript_Proof.pdf"
    native.save(output)
    word.export_word_pdf(output, proof)
    print(f"{len(PdfReader(proof).pages)} manuscript proof pages, {equations} native equations, {len(entries)} references")


def supplement(args, word, conversion, entries) -> None:
    source = (args.repo / "paper/plos_one/S1_Text.md").read_text(encoding="utf-8")
    cited = set()

    def numbers(match: re.Match) -> str:
        keys = re.findall(r"@([\w:-]+)", match[1])
        labels = sorted({entries[key][0] for key in keys})
        cited.update(keys)
        return "[" + ",".join(str(label) for label in labels) + "]"

    formatted = conversion.CITATION.sub(numbers, source)
    if len(cited) != 7 or re.search(r"\[@|NEEDS EVIDENCE", formatted):
        raise ValueError("Expected seven numbered main-manuscript references for S1 Text")
    raw = args.scratch / "S1_Text.docx"
    conversion.convert(args.pandoc, formatted, raw, MARKDOWN + "+lists_without_preceding_blankline")
    native = Document(raw)
    layout(native, word, manuscript=False)
    first = native.paragraphs[0]
    first.style = native.styles["Title"]
    for paragraph in native.paragraphs[1:]:
        identifier = paragraph.style.style_id
        if identifier in {"Heading2", "Heading3"}:
            paragraph.style = native.styles[f"Heading {int(identifier[-1])-1}"]

    conversion.scrub_core(native, first.text)
    native.save(raw)
    pdf = args.out / "S1_Text.pdf"
    word.export_word_pdf(raw, pdf)
    print(f"{len(PdfReader(pdf).pages)} detailed-methods pages, main reference numbers "
          f"{', '.join(str(entries[key][0]) for key in entries if key in cited)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--markdown", type=Path, required=True)
    parser.add_argument("--bbl", type=Path, required=True)
    parser.add_argument("--pandoc", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    args = parser.parse_args()
    for directory in (args.scratch, args.out):
        directory.mkdir(parents=True, exist_ok=True)

    sys.path.insert(0, str(args.repo.resolve() / "scripts"))
    word = import_module("13_submission_word")
    conversion = import_module("15_build_buildings_word")
    refs, entries = bibliography(args, conversion)
    manuscript(args, word, conversion, refs, entries)
    supplement(args, word, conversion, entries)


if __name__ == "__main__":
    main()
