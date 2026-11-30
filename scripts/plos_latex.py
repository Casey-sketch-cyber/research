"""Build the PLOS ONE manuscript PDF, BibTeX output, and editable LaTeX archive."""

from __future__ import annotations

import argparse
from collections.abc import Callable
from functools import partial
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile


DEFAULT_BUILD_EPOCH = "1796054400"  # 30 November 2026
TABLE_PROFILES = {
    1: ((5.5, 14.5, 10, 10, 10, 10, 19, 21), {2, 3, 4, 5}),
    2: ((19.5, 7.2, 8.5, 10, 8, 15, 31.8), {1, 3}),
    3: ((12.8, 5, 5, 5.9, 10.75, 10.75, 8.2, 9.4, 9, 6.1, 7.8, 9.3), {1, 2, 3, 6, 8}),
    4: ((14, 9, 21, 10, 7, 6, 6, 6, 7, 14), {3, 4, 5, 6, 7, 8, 9}),
}
TABLE_PATTERN = re.compile(
    r"(?m)^\*\*Table (?P<number>[1-4])\.\*\* (?P<title>[^\n]+)\n\n"
    r"(?P<table>(?:\|[^\n]*\n)+)\n(?P<notes>[^\n]+)"
)
INTERVAL_PATTERN = re.compile(r"(\{\[\}(?:\\ensuremath\{-\})?\d+\.\d+, \d+\.\d+\{\]\})")
SYMBOLS = str.maketrans({
    "²": r"\textsuperscript{2}",
    "⇄": r"\ensuremath{\rightleftarrows}",
    "↑": r"\ensuremath{\uparrow}",
    "↓": r"\ensuremath{\downarrow}",
    "≥": r"\ensuremath{\geq}",
    "≤": r"\ensuremath{\leq}",
    "×": r"\ensuremath{\times}",
    "±": r"\ensuremath{\pm}",
    "−": r"\ensuremath{-}",
})


def pandoc_latex(markdown: str, *, pandoc: str, env: dict[str, str]) -> str:
    """Render Markdown using starred TeX headings and the existing manual numbering."""
    converted = subprocess.run(
        [pandoc, "-f", "markdown-smart+raw_tex+autolink_bare_uris", "-t", "latex",
         "--natbib", "--ascii", "--wrap=none", "--shift-heading-level-by=-1"],
        input=markdown, encoding="utf-8", stdout=subprocess.PIPE, env=env, check=True,
    ).stdout.strip()
    return re.sub(r"\\(section|subsection|subsubsection)(?=\{)", r"\\\1*", converted).translate(SYMBOLS)


def make_table(match: re.Match[str], render: Callable[[str], str]) -> str:
    """Keep Pandoc's cell content and use the approved widths, captions, and notes."""
    number = int(match["number"])
    table = match["table"]
    widths, right_aligned = TABLE_PROFILES[number]
    rows = [[cell.strip() for cell in row.strip("|").split("|")] for row in table.splitlines()]
    if any(len(row) != len(widths) for row in rows):
        raise ValueError(f"Table {number} has a different column count from its layout profile")
    rendered = render(table)
    data = rendered.partition(r"\endlastfoot")[2].partition(r"\end{longtable}")[0]
    if not data or data.count(r"\\") != len(rows) - 2:
        raise ValueError(f"Pandoc did not emit the expected data rows for Table {number}")

    landscape = number == 3
    if landscape:
        # Leave the space preceding each CI available as the only wrap point.
        data, count = INTERVAL_PATTERN.subn(r"\\mbox{\1}", data)
        if count != len(re.findall(r"\[−?\d+\.\d+, \d+\.\d+\]", table)):
            raise ValueError("Table 3 has a confidence-interval format that would wrap incorrectly")
    if number in (3, 4):
        data, groups = re.subn(
            rf"(?m)^(.+?)\s*(?:&\s*){{{len(widths) - 1}}}\\\\$",
            lambda block: rf"\addlinespace[2pt]\multicolumn{{{len(widths)}}}{{@{{}}l}}{{{block[1]}}} \\*",
            data,
        )
        if groups != (5 if landscape else 2):
            raise ValueError(f"Table {number} has an unexpected sample-group structure")
    if landscape:
        before_swiss = r"\addlinespace[2pt]\multicolumn{12}{@{}l}{Swiss Dwellings (D1)}"
        if data.count(before_swiss) != 1:
            raise ValueError("Table 3 is missing the group that starts its landscape continuation")
        data = data.replace(before_swiss, r"\pagebreak" + "\n" + before_swiss)

    available = rf"(\PlosTableWidth-{2 * (len(widths) - 1)}\tabcolsep)"
    columns = "".join(
        rf">{{\{'raggedleft' if i in right_aligned else 'raggedright'}\arraybackslash}}"
        rf"p{{{available}*\real{{{width / sum(widths):.8f}}}}}"
        for i, width in enumerate(widths)
    )
    # Wrapping at spaces allows long labels to occupy two lines without
    # splitting a word or explicit hyphen across adjacent cells.
    header_cells = []
    for index, label in enumerate(rows[0]):
        alignment = r"\centering " if landscape and index else ""
        header_cells.append(
            r"{\hyphenpenalty=10000\exhyphenpenalty=10000\bfseries "
            + alignment + render(label) + r"\par}"
        )
    header = "\n".join([r"\toprule", " & ".join(header_cells) + r" \\", r"\midrule"])
    note = (
        rf"\multicolumn{{{len(widths)}}}{{@{{}}p{{\PlosTableWidth}}@{{}}}}{{"
        r"\raggedright\fontsize{9}{10.6}\selectfont " + render(match["notes"]) + r"} \\"
    )
    opening, closing = [], []
    if landscape:
        opening = [
            r"\newgeometry{top=0.56in,bottom=0.58in,left=0.58in,right=0.56in,footskip=0.32in}",
            r"\begin{landscape}", r"\fancyfootoffset[L]{0pt}",
        ]
        closing = [r"\end{landscape}", r"\restoregeometry", r"\fancyfootoffset[L]{2.25in}"]
    elif number == 2:
        opening = closing = [r"\clearpage"]
    table_width = r"\linewidth" if landscape else "7.25in"
    return "\n".join([
        *opening, r"\begingroup", r"\singlespacing",
        r"\fontsize{9}{10.7}\selectfont" if landscape else r"\fontsize{9}{11.4}\selectfont",
        r"\setlength{\tabcolsep}{3.2pt}" if landscape else r"\setlength{\tabcolsep}{2.4pt}",
        rf"\setlength{{\PlosTableWidth}}{{{table_width}}}", r"\PlosAlignLongTableCaption",
        r"\setlength{\LTleft}{0pt}" if landscape else r"\setlength{\LTleft}{-2in}",
        r"\setlength{\LTright}{0pt}", r"\setlength{\LTcapwidth}{\PlosTableWidth}",
        r"\setlength{\LTpre}{7pt}", r"\setlength{\LTpost}{7pt}",
        r"\begin{longtable}{@{}" + columns + r"@{}}",
        rf"\caption{{{render(match['title'])}}}\label{{table:{number}}} \\",
        header, r"\endfirsthead", header, r"\endhead",
        r"\midrule", r"\endfoot",
        r"\bottomrule", r"\addlinespace[2pt]", note, r"\endlastfoot",
        data.strip(), r"\end{longtable}", r"\endgroup", *closing,
    ])


def manuscript_tex(source: str, template: str, render: Callable[[str], str]) -> str:
    """Combine the approved Markdown, table profiles, and official PLOS template."""
    front, abstract, main = source.partition("\n## Abstract\n")
    body, references, supporting = (abstract + main).partition("\n## References\n")
    if not abstract or not references or "\n## Supporting information" not in supporting:
        raise ValueError("Prepared manuscript is missing Abstract, References, or Supporting information")
    title = front.splitlines()[0].removeprefix("# ")
    short = re.search(r"(?m)^\*\*Short title:\*\* (.+)$", front)
    byline = re.search(r"(?m)^(.+?\^1\^.*\^2\^.*\^3\\\*\^)$", front)
    affiliations = re.findall(r"(?m)^[123] (.+)$", front)
    email = re.search(r"(?m)^E-mail: (\S+) \(([^)]+)\)$", front)
    if not short or not byline or not email or len(affiliations) != 3:
        raise ValueError("Prepared manuscript is missing the title-page metadata")
    if len(title) > 250 or len(short[1]) > 100:
        raise ValueError("Manuscript title or short title exceeds its PLOS limit")

    tables = list(TABLE_PATTERN.finditer(body))
    if [int(table["number"]) for table in tables] != list(TABLE_PROFILES):
        raise ValueError("Prepared Markdown must contain Tables 1–4 with a title above and a note below")
    markers = {table["number"]: f"PLOSTABLEPLACEHOLDER{table['number']}" for table in tables}
    content = render(TABLE_PATTERN.sub(lambda table: markers[table["number"]], body))
    for table in tables:
        marker = markers[table["number"]]
        if content.count(marker) != 1:
            raise ValueError(f"Expected one Pandoc placeholder for Table {table['number']}")
        content = content.replace(marker, make_table(table, render), 1)

    preamble, document_begin, _ = template.partition(r"\begin{document}")
    if not document_begin or r"\bibliographystyle{plos2025}" not in preamble:
        raise ValueError("Expected the official PLOS LaTeX template using plos2025.bst")
    preamble = preamble.replace(r"%\usepackage{setspace}", r"\usepackage{setspace}")
    preamble = preamble.replace(r"%\doublespacing", r"\doublespacing")
    preamble = re.sub(r"(?m)^\\DisableLigatures(.*)$", r"\\ifPDFTeX\\DisableLigatures\1\\fi", preamble)
    preamble = re.sub(r"(?m)^\\newcommand\{\\(?:lorem|ipsum)\}.*$\n", "", preamble)
    preamble += r"""
\usepackage{calc,longtable,booktabs,pdflscape}
\newlength{\PlosTableWidth}
\let\citep\cite
\let\citet\cite
\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}
\setlength{\emergencystretch}{1.5em}
\hypersetup{hidelinks}
\makeatletter
\newcommand{\PlosAlignLongTableCaption}{%
  \long\def\LT@makecaption##1##2##3{%
    \LT@mcol\LT@cols{@{}l@{}}{\parbox[t]{\dimexpr\PlosTableWidth-3.5pt\relax}{%
      \raggedright\fontsize{10}{12}\selectfont
      ##1{\textbf{##2.}\enspace}##3\par\vspace{2pt}}}}}
\renewcommand{\section}{\@startsection{section}{1}{0pt}
  {-2.5ex plus -0.7ex minus -0.2ex}{1.15ex plus 0.2ex}{\normalfont\Large\bfseries}}
\makeatother
"""
    author_tex = render(byline[1]).replace(r"\textsuperscript{3*}", r"\textsuperscript{3,*}")
    address, initials = email.groups()
    address_text = address.replace("_", r"\_")
    title_page = "\n".join([
        r"\begin{document}", r"\linenumbers", r"\vspace*{0.2in}", r"\begin{flushleft}",
        r"{\Large\textbf{" + render(title) + r"}}\par\vspace{1.2em}",
        author_tex + r"\par\medskip",
        *[rf"\textbf{{{i}}} {render(affiliation)}\par"
          for i, affiliation in enumerate(affiliations, 1)],
        r"\medskip * Corresponding author\par",
        rf"E-mail: \href{{mailto:{address}}}{{{address_text}}} ({initials})\par",
        r"\medskip\textbf{Short title:} " + render(short[1]), r"\end{flushleft}", r"\clearpage",
    ])
    # Keep individual references together to prevent split link annotations in the PDF.
    bibliography = r"\begingroup\interlinepenalty=10000\catcode`\_=12\relax\bibliography{references}\endgroup"
    return "\n\n".join((preamble, title_page, content, bibliography, render(supporting), r"\end{document}")) + "\n"


def template_inputs(template_zip: Path) -> tuple[str, str]:
    """Read the two template inputs directly from the publisher's ZIP."""
    with ZipFile(template_zip) as archive:
        def read_template_member(filename: str) -> str:
            members = [info for info in archive.infolist()
                       if not info.is_dir() and PurePosixPath(info.filename).name == filename]
            if len(members) != 1:
                raise ValueError(f"Expected one {filename} in {template_zip.name}")
            return archive.read(members[0]).decode("utf-8-sig").replace("\r\n", "\n")

        template = read_template_member("plos_latex_template.tex")
        style = read_template_member("plos2025.bst")
    original = 'FUNCTION {output.nonnull.original}\n{ \'s :=\n  output.state mid.sentence =\n    { ". " * write$ }'
    corrected = original.replace('{ ". " * write$ }', '{ add.period$ " " * write$ }')
    if style.count(original) != 1:
        raise ValueError("The PLOS bibliography style no longer matches the reviewed punctuation fix")
    return template, style.replace(original, corrected, 1)


def build_latex(
    repo: Path, source: str, template_zip: Path, pandoc: str, tectonic: str, out: Path,
) -> None:
    """Compile the manuscript and write reproducible source and bibliography artifacts."""
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    template, style = template_inputs(template_zip)
    with TemporaryDirectory(prefix=".plos-latex-", dir=out) as folder:
        stage = Path(folder)
        env = os.environ | {name: folder for name in ("TEMP", "TMP", "TMPDIR")}
        env.setdefault("SOURCE_DATE_EPOCH", DEFAULT_BUILD_EPOCH)
        env.setdefault("TECTONIC_CACHE_DIR", str(out / "tex-cache"))
        Path(env["TECTONIC_CACHE_DIR"]).mkdir(parents=True, exist_ok=True)
        render = partial(pandoc_latex, pandoc=pandoc, env=env)
        tex = manuscript_tex(source, template, render)
        (stage / "Manuscript.tex").write_text(tex, encoding="utf-8", newline="\n")
        (stage / "plos2025.bst").write_text(style, encoding="utf-8", newline="\n")
        shutil.copyfile(repo / "paper/references.bib", stage / "references.bib")
        subprocess.run(
            [tectonic, "-X", "compile", "--keep-intermediates", "Manuscript.tex"],
            cwd=stage, env=env, check=True,
        )

        with ZipFile(stage / "LaTeX_Source.zip", "w", compression=ZIP_DEFLATED) as archive:
            for name in ("Manuscript.tex", "references.bib", "plos2025.bst", "Manuscript.bbl"):
                archive.writestr(name, (stage / name).read_bytes())
            archive.writestr(
                "README.txt",
                "PLOS ONE LaTeX source\n\n"
                "Extract this archive. From the extracted directory, run:\n"
                "  tectonic -X compile --keep-intermediates Manuscript.tex\n\n"
                f"Set SOURCE_DATE_EPOCH={env['SOURCE_DATE_EPOCH']} to reproduce the build metadata.\n"
                "The supplied PLOS bibliography style corrects punctuation after a quoted title.\n"
                "The figures are supplied separately.\n",
            )
        for name in ("Manuscript.pdf", "Manuscript.bbl", "LaTeX_Source.zip"):
            (stage / name).replace(out / name)


def main() -> None:
    """Read a prepared manuscript or build it with the shared source module."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--markdown", type=Path, help="prepared manuscript Markdown")
    parser.add_argument("--template", type=Path, required=True, help="official PLOS LaTeX ZIP")
    parser.add_argument("--pandoc", default="pandoc")
    parser.add_argument("--tectonic", default="tectonic")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    pandoc, tectonic = shutil.which(args.pandoc), shutil.which(args.tectonic)
    if not pandoc or not tectonic:
        parser.error("Provide installed Pandoc and Tectonic executables")
    if args.markdown:
        source = args.markdown.read_text(encoding="utf-8-sig")
    else:
        from plos_source import prepare_manuscript
        source = prepare_manuscript(args.repo)
    build_latex(args.repo, source, args.template, str(Path(pandoc).resolve()),
                str(Path(tectonic).resolve()), args.out)


if __name__ == "__main__":
    main()
