"""Rebuild the PLOS ONE submission from the reviewed Markdown sources."""

import argparse
from io import BytesIO
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from docx import Document
from PIL import Image
from pypdf import PdfReader, PdfWriter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from plos_source import prepare_manuscript


def add_reading_figures(manuscript, figure_dir, reading):
    """Append the six submission figures to a copy for the authors."""
    buffer = BytesIO()
    plates = canvas.Canvas(buffer, pagesize=(612, 792))
    plates.setTitle("Main figures")
    for number in range(1, 7):
        with Image.open(figure_dir / f"Fig{number}.tif") as image:
            scale = min(540 / image.width, 694 / image.height)
            width, height = image.width * scale, image.height * scale
            plates.setFont("Helvetica-Bold", 13)
            plates.drawString(36, 754, f"Fig {number}")
            plates.drawImage(
                ImageReader(image), (612 - width) / 2, (778 - height) / 2,
                width=width, height=height,
            )
            plates.showPage()
    plates.save()
    buffer.seek(0)
    writer = PdfWriter()
    writer.append(manuscript)
    writer.append(buffer, import_outline=False)
    writer.add_metadata({"/Title": "PLOS ONE manuscript with figures for reading"})
    writer.write(reading)


def update_submission_notes(package, abstract):
    form = package / "Author_Reference" / "SUBMISSION_FORM.md"
    text, start, remainder = form.read_text(encoding="utf-8").partition("\n## Abstract\n\n")
    _, end, remainder = remainder.partition("\n\n## Authors\n")
    if not start or not end:
        raise ValueError("The submission form is missing its Abstract or Authors heading")
    form.write_text(text + start + abstract + end + remainder, encoding="utf-8", newline="\n")

    guide = package / "START_HERE.md"
    text = guide.read_text(encoding="utf-8")
    before = "S4_table.xlsx 及 S1_dataset.zip。"
    after = "S4_table.xlsx、S1_Text.pdf 及 S1_dataset.zip。"
    if before in text:
        text = text.replace(before, after, 1)
    elif after not in text:
        raise ValueError("The supporting file list is missing from START_HERE.md")
    guide.write_text(text, encoding="utf-8", newline="\n")


def check_submission(package, approved):
    manuscript = package / "01_Manuscript"
    proof = PdfReader(manuscript / "Manuscript.pdf")
    methods = PdfReader(package / "04_Supporting_Information" / "S1_Text.pdf")
    reading = PdfReader(package / "Author_Reference" / "Manuscript_Reading.pdf")
    word = Document(manuscript / "Manuscript.docx")
    if not len(methods.pages) or not len(proof.pages):
        raise ValueError("Empty manuscript or supporting information PDF")
    if len(reading.pages) != len(proof.pages) + 6 or len(word.tables) != 4 or word.inline_shapes:
        raise ValueError("Expected four native tables and six figures in the reading copy")
    for directory in ("02_Cover_Letter", "03_Figures", "05_Optional", "04_Supporting_Information"):
        for path in (approved / directory).iterdir():
            if path.is_file() and path.name != "S1_Text.pdf":
                if (package / directory / path.name).read_bytes() != path.read_bytes():
                    raise ValueError(f"Previously approved attachment changed: {path.name}")


def build(args):
    original = args.repo / "paper" / "plos_one" / "submission"
    if args.out.exists():
        raise FileExistsError(f"Choose a new output directory: {args.out}")
    if original in args.scratch.parents or args.scratch == original:
        raise ValueError("Choose a scratch directory outside the checked-in submission")
    args.scratch.mkdir(parents=True, exist_ok=True)
    os.environ.update({name: str(args.scratch) for name in ("TEMP", "TMP", "TMPDIR")})
    os.environ.setdefault("TECTONIC_CACHE_DIR", str(args.scratch / "tex-cache"))

    source = prepare_manuscript(args.repo)
    abstract = re.search(r"(?ms)^## Abstract\n\n(.+?)\n\n## 1\. Introduction\b", source)
    if not abstract:
        raise ValueError("The prepared manuscript has no Abstract section")

    with TemporaryDirectory(prefix="plos-build-", dir=args.scratch) as tmp:
        work = Path(tmp)
        markdown = work / "Manuscript.md"
        markdown.write_text(source, encoding="utf-8", newline="\n")
        shared = ["--repo", str(args.repo), "--markdown", str(markdown), "--pandoc", str(args.pandoc)]
        latex, word = work / "latex", work / "word"
        scripts = Path(__file__).resolve().parent
        subprocess.run(
            [sys.executable, str(scripts / "plos_latex.py"), *shared,
             "--template", str(args.template), "--tectonic", str(args.tectonic), "--out", str(latex)],
            check=True,
        )
        subprocess.run(
            [sys.executable, str(scripts / "plos_word.py"), *shared,
             "--bbl", str(latex / "Manuscript.bbl"), "--out", str(word),
             "--scratch", str(work / "word-work")],
            check=True,
        )

        package = work / "submission"
        shutil.copytree(original, package)
        manuscript = package / "01_Manuscript"
        shutil.copyfile(latex / "Manuscript.pdf", manuscript / "Manuscript.pdf")
        shutil.copyfile(word / "Manuscript.docx", manuscript / "Manuscript.docx")
        shutil.copyfile(word / "S1_Text.pdf", package / "04_Supporting_Information" / "S1_Text.pdf")
        shutil.copyfile(latex / "LaTeX_Source.zip", package / "Author_Reference" / "LaTeX_Source.zip")
        add_reading_figures(
            manuscript / "Manuscript.pdf", package / "03_Figures",
            package / "Author_Reference" / "Manuscript_Reading.pdf",
        )
        update_submission_notes(package, abstract[1].strip())
        check_submission(package, original)
        shutil.copytree(package, args.out)
    print(f"Built the PLOS ONE submission in {args.out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--template", type=Path, required=True, help="Official PLOS LaTeX template ZIP")
    parser.add_argument("--pandoc", type=Path, required=True, help="Pandoc executable")
    parser.add_argument("--tectonic", type=Path, required=True, help="Tectonic executable")
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="New submission directory")
    args = parser.parse_args()
    for key, path in vars(args).items():
        setattr(args, key, path.resolve())
    build(args)


if __name__ == "__main__":
    main()
