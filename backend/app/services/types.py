from dataclasses import dataclass, field


@dataclass
class PageText:
    page: int | None
    text: str
    method: str = "text"  # "text" or "ocr"


@dataclass
class TableBlock:
    page: int | None
    markdown: str


@dataclass
class ExtractedDocument:
    pages: list[PageText] = field(default_factory=list)
    tables: list[TableBlock] = field(default_factory=list)


@dataclass
class ChunkData:
    text: str
    page: int | None
    meta: dict


@dataclass
class RetrievedSource:
    document_id: int
    filename: str
    text: str
    chunk_id: int | None = None
    page: int | None = None
    score: float | None = None


@dataclass
class RagAnswer:
    answer: str
    sources: list[RetrievedSource] = field(default_factory=list)