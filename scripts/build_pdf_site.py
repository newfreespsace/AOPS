import argparse
from html import escape
from pathlib import Path
import re
from shutil import copyfile
from string import Template
from urllib.parse import quote


ROOT = Path(__file__).resolve().parents[1]
TITLE = re.compile(r"^[ \t]*\\title[ \t]*\{([^{}\n]+)\}", re.MULTILINE)


def book_title(slug):
    source = ROOT / "books" / slug / "main.tex"
    if source.is_file():
        match = TITLE.search(source.read_text(encoding="utf-8"))
        if match and match[1].strip():
            return match[1].strip()
    return (slug.partition("-")[2] or slug).replace("-", " ").title()


def main():
    parser = argparse.ArgumentParser(description="Build the static PDF catalog.")
    parser.add_argument("pdf_directory", type=Path)
    parser.add_argument("site_directory", type=Path)
    parser.add_argument("release_tag")
    parser.add_argument("release_url")
    args = parser.parse_args()

    pdfs = {
        pdf.stem: pdf for pdf in args.pdf_directory.glob("*.pdf") if pdf.is_file()
    }
    if not pdfs or not args.release_tag:
        parser.error("A published release tag and at least one PDF are required.")

    books = sorted(slug for slug in pdfs if not slug.endswith("-en"))
    orphaned = sorted(slug for slug in pdfs if slug.endswith("-en") and slug[:-3] not in pdfs)
    if orphaned:
        parser.error(f"Missing Chinese PDF for: {', '.join(orphaned)}")

    book_links = []
    pdf_directory = args.site_directory / "pdf"
    pdf_directory.mkdir(parents=True, exist_ok=True)
    for pdf in pdfs.values():
        copyfile(pdf, pdf_directory / pdf.name)

    for slug in books:
        title = escape(book_title(slug))
        links = []
        for edition, label, language in ((slug, "中文版", "zh-CN"), (f"{slug}-en", "English", "en")):
            if edition in pdfs:
                href = f"./pdf/{quote(pdfs[edition].name)}"
                links.append(
                    f'<a href="{href}" hreflang="{language}" '
                    f'aria-label="{title} · {label}">{label}</a>'
                )
        book_links.append(
            f'<li><span class="book-title">{title}</span>'
            f'<div class="book-actions">{"".join(links)}</div></li>'
        )

    template = Template((ROOT / "site" / "index.html").read_text(encoding="utf-8"))
    page = template.substitute(
        book_links="\n        ".join(book_links),
        release_tag=escape(args.release_tag),
        release_url=escape(args.release_url),
    )
    (args.site_directory / "index.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
