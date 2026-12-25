from app.core.config import settings
from app.services.types import ChunkData, ExtractedDocument

SEPARATORS = ["\n\n", "\n", ". ", " "]


def _split(text: str, size: int, separators: list[str]) -> list[str]:
    if len(text) <= size:
        return [text]
    if not separators:
        return [text[i : i + size] for i in range(0, len(text), size)]
    sep, rest = separators[0], separators[1:]
    parts = text.split(sep)
    pieces = []
    for i, part in enumerate(parts):
        if i < len(parts) - 1:
            part += sep
        pieces.extend(_split(part, size, rest))
    return pieces


def split_text(text: str, size: int, overlap: int) -> list[str]:
    chunks, current = [], ""
    for piece in _split(text, size, SEPARATORS):
        if current and len(current) + len(piece) > size:
            chunks.append(current.strip())
            tail = current[-overlap:] if overlap else ""
            current = tail[tail.find(" ") + 1 :]
            if len(current) + len(piece) > size:
                current = ""
        current += piece
    chunks.append(current.strip())
    return [c for c in chunks if c]


def split_table(markdown: str, size: int) -> list[str]:
    lines = markdown.splitlines()
    header, rows = lines[:2], lines[2:]
    chunks, current = [], list(header)
    for row in rows:
        if len(current) > len(header) and len("\n".join([*current, row])) > size:
            chunks.append("\n".join(current))
            current = list(header)
        current.append(row)
    chunks.append("\n".join(current))
    return chunks


def chunk_document(document: ExtractedDocument) -> list[ChunkData]:
    chunks = []
    for page in document.pages:
        for text in split_text(page.text, settings.CHUNK_SIZE, settings.CHUNK_OVERLAP):
            chunks.append(ChunkData(text, page.page, {"kind": "text", "method": page.method}))
    for table in document.tables:
        for text in split_table(table.markdown, settings.CHUNK_SIZE):
            chunks.append(ChunkData(text, table.page, {"kind": "table"}))
    return chunks