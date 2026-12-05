"""Compile both local Intermediate Algebra editions from their LaTeX sources."""

from build_pdfs import ROOT, build_book


def main():
    build_book(ROOT / "books" / "06-intermediate-algebra")


if __name__ == "__main__":
    main()
