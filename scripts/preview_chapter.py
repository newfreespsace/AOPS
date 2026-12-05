import argparse
import fcntl
import os
from pathlib import Path
import re


def start_page(book, destination):
    toc = book / "build" / "main.toc"
    try:
        contents = toc.read_text(encoding="utf-8")
    except FileNotFoundError:
        return 1

    # Hyperref puts the heading destination after the page number in the TOC.
    match = re.search(r"\}\{([0-9]+)\}\{" + re.escape(destination) + r"\}", contents)
    return int(match[1]) if match else 1


def main():
    parser = argparse.ArgumentParser(description="用项目模板编译单章或单节预览。")
    parser.add_argument("source", type=Path, help="章目录、节文件或本章插图文件")
    parser.add_argument("--section", action="store_true", help="仅预览选中的编号节文件")
    parser.add_argument("--watch", action="store_true", help="打开 PDF 并在预览依赖变化时重新编译")
    args = parser.parse_args()

    books = Path(__file__).resolve().parents[1] / "books"
    try:
        source = args.source.resolve().relative_to(books)
    except ValueError:
        parser.error("请选择 books/ 下的章目录、节文件或本章插图文件。")

    match = re.fullmatch(r"([^/]+)/(?:chapters/|figures/ch)([0-9]{2})(?:/.*)?", source.as_posix())
    if not match or not (books / source).exists():
        parser.error("请选择有效的章目录、节文件或本章插图文件。")

    book = books / match[1]
    chapter = match[2]
    chapter_file = f"chapters/{chapter}/chapter"
    if int(chapter) == 0 or not (book / f"{chapter_file}.tex").is_file():
        parser.error(f"找不到第 {chapter} 章的编译入口。")

    number = int(chapter)
    output = Path("build") / "preview" / chapter
    destination = f"chapter.{number}"
    label = f"第 {chapter} 章"
    section_setup = ""
    if args.section:
        section_source = source.relative_to(match[1])
        section_match = re.fullmatch(rf"chapters/{chapter}/([0-9]{{2}})\.tex", section_source.as_posix())
        if not section_match or section_match[1] == "00":
            parser.error("单节预览需要选择 chapters/NN/SS.tex 中的编号节文件。")
        section = section_match[1]
        output /= section
        destination = f"section.{number}.{int(section)}"
        label = f"第 {number}.{int(section)} 节"
        section_setup = rf"""\def\PreviewChapterDir{{chapters/{chapter}}}
\def\PreviewSectionFile{{{section_source.with_suffix('').as_posix()}}}
\input{{../../scripts/section-preview}}
"""

    build = book / output
    build.mkdir(parents=True, exist_ok=True)

    # Keep the lock while latexmk runs so two previews cannot write the same files.
    with (build / ".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.exit(message=f"{label}已在预览中。\n")

        page = start_page(book, destination)
        entry = build / "preview.tex"
        contents = rf"""\input{{../../shared/book-preamble}}
\begin{{document}}
\AlgebraChineseChapterNumbers
\mainmatter
\setcounter{{chapter}}{{{number - 1}}}
\setcounter{{page}}{{{page}}}
{section_setup}\input{{{chapter_file}}}
\end{{document}}
"""
        if not entry.exists() or entry.read_text(encoding="utf-8") != contents:
            entry.write_text(contents, encoding="utf-8")

        command = [
            "latexmk", "-r", "../../latexmkrc", "-xelatex", "-synctex=1",
            "-interaction=nonstopmode", "-file-line-error", "-halt-on-error",
            f"-outdir={output}",
        ]
        if args.watch:
            command.extend(["-pvc", "-view=pdf", "-new-viewer"])
        command.append(str(output / entry.name))

        print(f"{label}预览 PDF：{build / 'preview.pdf'}", flush=True)
        os.chdir(book)
        os.set_inheritable(lock.fileno(), True)
        os.execvp(command[0], command)


if __name__ == "__main__":
    main()
