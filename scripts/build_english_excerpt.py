"""Build the local, searchable English source edition of Intermediate Algebra."""

from concurrent.futures import ProcessPoolExecutor
from hashlib import file_digest
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from pypdf import PdfReader, PdfWriter, Transformation
import pypdfium2


ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "books" / "06-intermediate-algebra"
SOURCE = BOOK / "source" / "06-Intermediate Algebra.pdf"
WORK = BOOK / "build" / "english-source"
CHAPTERS = range(2, 13)
DPI = 240


def read_index():
    chapters = {}
    sections = {chapter: [] for chapter in CHAPTERS}
    index = SOURCE.with_name("PAGE_INDEX.md")
    for line in index.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 4:
            continue
        number, title, printed, pdf = cells
        if number.isdecimal() and int(number) in CHAPTERS:
            first, last = map(int, pdf.split("–"))
            chapters[int(number)] = (title, int(printed.split("–")[0]), first, last)
        elif "." in number:
            chapter, _, section = number.partition(".")
            if chapter.isdecimal() and int(chapter) in CHAPTERS:
                sections[int(chapter)].append((section, title, int(pdf)))
    return chapters, sections


def initialize_ocr_worker(source, cache):
    global document, ocr_cache
    document = pypdfium2.PdfDocument(source)
    ocr_cache = Path(cache)


def recognize(number):
    pdf = ocr_cache / f"{number}.pdf"
    transcript = pdf.with_suffix(".txt")
    if pdf.is_file() and transcript.is_file():
        return number

    with TemporaryDirectory(dir=ocr_cache) as directory:
        stem = Path(directory) / str(number)
        image = stem.with_suffix(".png")
        page = document[number - 1]
        bitmap = page.render(scale=DPI / 72, grayscale=True)
        bitmap.to_pil().save(image)
        bitmap.close()
        page.close()
        subprocess.run(
            ["tesseract", str(image), str(stem), "-l", "eng", "--dpi", str(DPI),
             "-c", "textonly_pdf=1", "pdf", "txt"],
            check=True, env={**os.environ, "OMP_THREAD_LIMIT": "1"},
        )
        raw_text = stem.with_suffix(".txt")
        if not raw_text.read_text(encoding="utf-8").strip():
            raise ValueError(f"No English text recognized on PDF page {number}.")
        stem.with_suffix(".pdf").replace(pdf)
        raw_text.replace(transcript)
    return number


def save_searchable_pages(source, pages, cache):
    original = PdfReader(source)
    writer = PdfWriter()
    for number in pages:
        page = writer.add_page(original.pages[number - 1])
        text_layer = PdfReader(cache / f"{number}.pdf").pages[0]
        transform = Transformation().scale(
            sx=float(page.mediabox.width / text_layer.mediabox.width),
            sy=float(page.mediabox.height / text_layer.mediabox.height),
        )
        page.merge_transformed_page(text_layer, transform)
    with (WORK / "pages.pdf").open("wb") as output:
        writer.write(output)


def save_transcripts(chapters, cache):
    archive = SOURCE.parent / "ocr"
    archive.mkdir(exist_ok=True)
    for chapter, (title, first_printed, first, last) in chapters.items():
        parts = [f"Chapter {chapter}: {title}\nLocal OCR transcription for reference.\n"]
        for number in range(first, last + 1):
            printed = first_printed + number - first
            raw_text = (cache / f"{number}.txt").read_text(encoding="utf-8").strip()
            parts.append(f"\n--- Printed page {printed} | Source PDF page {number} ---\n\n{raw_text}\n")
        (archive / f"{chapter:02}.txt").write_text("".join(parts), encoding="utf-8")


def save_contents(chapters, sections, start):
    entries = []
    for chapter, (title, _, first, _) in chapters.items():
        entries.append(f"{first - start + 1},chapter,0,{{{title}}},english-ch{chapter}")
        for section, title, page in sections[chapter]:
            title = title.replace("’", "'")
            if section.endswith("★"):
                section = section.rstrip("★")
                title += "*"
            entries.append(f"{page - start + 1},section,1,{{{title}}},english-sec{chapter}-{section}")
    options = ",\n  ".join(entries)
    (WORK / "contents.tex").write_text(
        "% Generated from source/PAGE_INDEX.md.\n"
        "\\includepdf[pages=-,fitpaper,pagecommand={\\thispagestyle{empty}},addtotoc={\n"
        f"  {options}\n"
        "}]{build/english-source/pages.pdf}\n",
        encoding="utf-8",
    )


def main():
    chapters, sections = read_index()
    start = chapters[CHAPTERS[0]][2]
    pages = range(start, chapters[CHAPTERS[-1]][3] + 1)
    with SOURCE.open("rb") as source:
        fingerprint = file_digest(source, "sha256").hexdigest()
    cache = WORK / f"ocr-{DPI}-{fingerprint}"
    cache.mkdir(parents=True, exist_ok=True)

    with ProcessPoolExecutor(max_workers=6, initializer=initialize_ocr_worker,
                             initargs=(SOURCE, cache)) as workers:
        for index, _ in enumerate(workers.map(recognize, pages), start=1):
            if index % 50 == 0 or index == len(pages):
                print(f"English OCR: {index}/{len(pages)} pages", flush=True)

    save_searchable_pages(SOURCE, pages, cache)
    save_transcripts(chapters, cache)
    save_contents(chapters, sections, start)
    subprocess.run(
        ["latexmk", "-cd", "-xelatex", "-interaction=nonstopmode", "-halt-on-error",
         "-outdir=build", str(BOOK / "main-en.tex")],
        cwd=ROOT, check=True,
    )


if __name__ == "__main__":
    main()
