"""
==========================================================================
 YOUR RAG PIPELINE GOES HERE.

 The API, DB and frontend only talk to the two functions below, so you can
 build the whole pipeline (parsing, chunking, embeddings, retrieval,
 reranking, prompting, LLM call) behind them without touching anything else.

 Storage is ready for you:
   - `Chunk` rows (app/models/document.py) with a pgvector `embedding`
     column of size settings.EMBEDDING_DIM (change it in .env, then recreate
     the `chunks` table).
   - Add your own deps to the venv (LLM SDK, embedding model, PDF parser...).
==========================================================================
"""
from dataclasses import dataclass, field

from sqlalchemy.orm import Session

from app.models import Document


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


def ingest_document(db: Session, document: Document) -> int:
    """Parse -> chunk -> embed -> store Chunk rows for `document`.

    The file is at `document.stored_path`. Insert `Chunk(document_id=document.id,
    chunk_index=..., page=..., text=..., embedding=...)` rows and return how
    many you created. Raise an exception on failure; the API marks the document
    as `failed` and shows the error in the UI.
    """
    # TODO: implement ingestion
    return 0


def answer_question(
    db: Session,
    question: str,
    history: list[dict],
    document_ids: list[int] | None = None,
) -> RagAnswer:
    """Retrieve relevant chunks and generate a grounded answer.

    history: prior turns as [{"role": "user"|"assistant", "content": str}, ...]
    document_ids: restrict retrieval to these documents (None = all ready docs).
    Return the answer text plus the sources used (shown as citations in the UI).
    """
    # TODO: implement retrieval + generation
    return RagAnswer(
        answer=(
            "The RAG pipeline isn't implemented yet. "
            "Implement `answer_question` in backend/app/services/rag.py."
        )
    )
