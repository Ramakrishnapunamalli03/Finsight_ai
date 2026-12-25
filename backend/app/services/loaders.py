import csv
from pathlib import Path

import docx

from app.services.pdf_reader import read_pdf
from app.services.tables import extract_tables
from app.services.types import ExtractedDocument, PageText, TableBlock


def _to_markdown(rows: list[list[str]]) -> str:
    def line(cells):
        return "| " + " | ".join(c.replace("\n", " ") for c in cells) + " |"

    return "\n".join([line(rows[0]), line(["---"] * len(rows[0])), *map(line, rows[1:])])


def load(path: str) -> ExtractedDocument:
    ext = Path(path).suffix.lower()

    if ext == ".pdf":
        pages = read_pdf(path)
        scanned = any(p.method == "ocr" for p in pages)
        return ExtractedDocument(pages, extract_tables(path, use_ocr=scanned))

    if ext in (".txt", ".md"):
        text = Path(path).read_text(encoding="utf-8", errors="replace")
        return ExtractedDocument(pages=[PageText(None, text)])

    if ext == ".csv":
        with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
            rows = [row for row in csv.reader(f) if row]
        return ExtractedDocument(tables=[TableBlock(None, _to_markdown(rows))] if rows else [])

    if ext == ".docx":
        document = docx.Document(path)
        text = "\n\n".join(p.text for p in document.paragraphs if p.text.strip())
        tables = [
            TableBlock(None, _to_markdown([[c.text for c in r.cells] for r in t.rows]))
            for t in document.tables
            if t.rows
        ]
        return ExtractedDocument([PageText(None, text)], tables)

    raise ValueError(f"Unsupported file type: {ext}")