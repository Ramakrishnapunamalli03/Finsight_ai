from sqlalchemy import Text, cast, delete, func, literal_column, select, text
from sqlalchemy.dialects.postgresql import TSQUERY
from sqlalchemy.orm import Session

from app.models import Chunk, Document
from app.services.types import ChunkData


def save_chunks(db: Session, document_id: int, chunks: list[ChunkData], vectors) -> None:
    db.execute(delete(Chunk).where(Chunk.document_id == document_id))
    db.add_all(
        Chunk(document_id=document_id, chunk_index=i, page=c.page,
              text=c.text, meta=c.meta, embedding=v)
        for i, (c, v) in enumerate(zip(chunks, vectors, strict=True))
    )
    db.flush()


def _base_query(vector, document_ids):
    distance = Chunk.embedding.cosine_distance(vector).label("distance")
    query = (
        select(Chunk, Document.filename, distance)
        .join(Document, Chunk.document_id == Document.id)
        .where(Document.status == "ready")
    )
    if document_ids:
        query = query.where(Document.id.in_(document_ids))
    return query, distance


def vector_search(db: Session, vector, document_ids, limit: int):
    # Keeps results complete when filtering by document (pgvector 0.8+).
    db.execute(text("SET LOCAL hnsw.iterative_scan = strict_order"))
    query, distance = _base_query(vector, document_ids)
    return db.execute(query.order_by(distance).limit(limit)).all()


def keyword_search(db: Session, question: str, vector, document_ids, limit: int):
    english = literal_column("'english'")
    all_words = func.plainto_tsquery(english, question)
    any_word = cast(func.replace(cast(all_words, Text), "&", "|"), TSQUERY)
    document_vector = func.to_tsvector(english, Chunk.text)
    query, _ = _base_query(vector, document_ids)
    query = query.where(document_vector.bool_op("@@")(any_word))
    query = query.order_by(func.ts_rank_cd(document_vector, any_word).desc())
    return db.execute(query.limit(limit)).all()