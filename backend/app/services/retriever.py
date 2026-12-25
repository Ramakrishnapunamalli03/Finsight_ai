from sqlalchemy.orm import Session

from app.core.config import settings
from app.services import vector_store
from app.services.embeddings import embed_query
from app.services.types import RetrievedSource


def retrieve(db: Session, question: str, history: list[dict], document_ids=None):
    # Include the previous question so follow-ups like "and in 2023?" still work.
    previous = next((m["content"] for m in reversed(history) if m["role"] == "user"), "")
    query = f"{previous}\n{question}".strip()
    vector = embed_query(query)

    rankings = [
        vector_store.vector_search(db, vector, document_ids, settings.CANDIDATES),
        vector_store.keyword_search(db, query, vector, document_ids, settings.CANDIDATES),
    ]
    scores, rows = {}, {}
    for ranking in rankings:
        for rank, row in enumerate(ranking, start=1):
            scores[row.Chunk.id] = scores.get(row.Chunk.id, 0) + 1 / (60 + rank)
            rows[row.Chunk.id] = row

    best = sorted(scores, key=scores.get, reverse=True)[: settings.TOP_K]
    return [
        RetrievedSource(
            document_id=rows[i].Chunk.document_id,
            filename=rows[i].filename,
            text=rows[i].Chunk.text,
            chunk_id=i,
            page=rows[i].Chunk.page,
            score=round(1 - float(rows[i].distance), 4),
        )
        for i in best
    ]