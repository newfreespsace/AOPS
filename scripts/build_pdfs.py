"""Build the available book editions and collect the release PDFs."""

import argparse
from pathlib import Path
import re
from shutil import copyfile
import subprocess


ROOT = Path(__file__).resolve().parents[1]
CHINESE_ONLY_BOOKS = {"05-introduction-to-number-theory"}
BODY_FILE = re.compile(
    r"chapters/[0-9]{2}/(?:[0-9]{2}|00-introduction|chapter-end)(?:-en)?\.tex"
)


def body_files(book, edition):
    """Find populated body files actually read by XeLaTeX for this edition."""
    record = book / "build" / f"{edition}.fls"
    paths = set()
    for line in record.read_text(encoding="utf-8").splitlines():
        if line.startswith("INPUT "):
            path = Path(line.removeprefix("INPUT "))
            if path.is_absolute():
                if not path.is_relative_to(book):
                    continue
                path = path.relative_to(book)
            if BODY_FILE.fullmatch(path.as_posix()):
                paths.add(path)

    # Untranslated sections in the chapter skeleton contain only comments.
    return {
        path.as_posix().replace("-en.tex", ".tex")
        for path in paths
        if any(
            content.strip() and not content.lstrip().startswith("%")
            for content in (book / path).read_text(encoding="utf-8").splitlines()
        )
    }


def build_book(book):
    chinese_entry = book / "main.tex"
    if not chinese_entry.is_file():
        raise SystemExit(f"Missing Chinese entry for {book.name}: main.tex")

    entries = [chinese_entry]
    if (book / "main-en.tex").is_file():
        entries.append(book / "main-en.tex")
    elif book.name not in CHINESE_ONLY_BOOKS or any(book.glob("chapters/*/*-en.tex")):
        raise SystemExit(f"Missing English entry for {book.name}: main-en.tex")

    subprocess.run(
        [
            "latexmk", "-cd", "-xelatex", "-interaction=nonstopmode",
            "-file-line-error", "-halt-on-error", "-outdir=build", *entries,
        ],
        cwd=ROOT,
        check=True,
    )

    pdfs = {}
    for entry in entries:
        pdf = book / "build" / f"{entry.stem}.pdf"
        if not pdf.is_file() or not pdf.stat().st_size:
            raise SystemExit(f"Missing PDF for {book.name}: {pdf.name}")
        suffix = entry.stem.removeprefix("main")
        pdfs[f"{book.name}{suffix}.pdf"] = pdf

    if len(entries) == 2:
        chinese = body_files(book, "main")
        english = body_files(book, "main-en")
        if chinese != english:
            raise SystemExit(
                f"Body coverage differs for {book.name}.\n"
                f"Chinese only: {', '.join(sorted(chinese - english)) or 'none'}\n"
                f"English only: {', '.join(sorted(english - chinese)) or 'none'}"
            )
        if not chinese:
            raise SystemExit(f"No chapter body is ready to publish for {book.name}.")
        print(f"{book.name}: both editions cover {len(chinese)} body files.", flush=True)

    return pdfs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", type=Path, help="directory for the release PDFs")
    args = parser.parse_args()

    books = {
        entry.parent
        for name in ("main.tex", "main-en.tex")
        for entry in ROOT.glob(f"books/*/{name}")
    }
    if not books:
        parser.error("No LaTeX book entries found.")

    pdfs = {}
    for book in sorted(books):
        editions = build_book(book)
        if pdfs.keys() & editions.keys():
            raise SystemExit(f"Duplicate release filename for {book.name}.")
        pdfs.update(editions)

    args.dist.mkdir(parents=True, exist_ok=True)
    for filename, pdf in pdfs.items():
        copyfile(pdf, args.dist / filename)
        print(f"Packaged {filename}")


if __name__ == "__main__":
    main()
