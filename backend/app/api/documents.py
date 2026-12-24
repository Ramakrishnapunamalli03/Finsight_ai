import logging
import uuid
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import SessionLocal, get_db
from app.models import Document
from app.schemas import DocumentOut
from app.services import rag

log = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["documents"])


def _ingest_in_background(document_id: int) -> None:
    db = SessionLocal()
    try:
        doc = db.get(Document, document_id)
        if doc is None:
            return
        doc.status = "processing"
        db.commit()
        try:
            doc.num_chunks = rag.ingest_document(db, doc)
            doc.status = "ready"
            doc.error = None
        except Exception as exc:  # surface any pipeline error to the UI
            log.exception("Ingestion failed for document %s", document_id)
            db.rollback()
            doc = db.get(Document, document_id)
            doc.status = "failed"
            doc.error = str(exc)[:1000]
        db.commit()
    finally:
        db.close()


@router.post("", response_model=list[DocumentOut], status_code=201)
async def upload_documents(
    files: list[UploadFile],
    background: BackgroundTasks,
    db: Session = Depends(get_db),
):
    settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    created: list[Document] = []

    for f in files:
        name = Path(f.filename or "upload").name
        ext = Path(name).suffix.lower()
        if ext not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                415, f"{name}: unsupported type. Allowed: {', '.join(settings.ALLOWED_EXTENSIONS)}"
            )
        data = await f.read(max_bytes + 1)
        if len(data) > max_bytes:
            raise HTTPException(413, f"{name}: larger than {settings.MAX_UPLOAD_MB} MB")

        stored = settings.UPLOAD_DIR / f"{uuid.uuid4().hex}{ext}"
        stored.write_bytes(data)
        doc = Document(
            filename=name,
            stored_path=str(stored),
            content_type=f.content_type,
            size_bytes=len(data),
        )
        db.add(doc)
        created.append(doc)

    db.commit()
    for doc in created:
        background.add_task(_ingest_in_background, doc.id)
    return created


@router.get("", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db)):
    return db.scalars(select(Document).order_by(Document.id.desc())).all()


@router.get("/{document_id}", response_model=DocumentOut)
def get_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.get(Document, document_id)
    if not doc:
        raise HTTPException(404, "Document not found")
    return doc


@router.post("/{document_id}/reindex", response_model=DocumentOut)
def reindex_document(
    document_id: int, background: BackgroundTasks, db: Session = Depends(get_db)
):
    doc = db.get(Document, document_id)
    if not doc:
        raise HTTPException(404, "Document not found")
    doc.chunks.clear()
    doc.status, doc.error, doc.num_chunks = "uploaded", None, 0
    db.commit()
    background.add_task(_ingest_in_background, doc.id)
    return doc


@router.delete("/{document_id}", status_code=204)
def delete_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.get(Document, document_id)
    if not doc:
        raise HTTPException(404, "Document not found")
    Path(doc.stored_path).unlink(missing_ok=True)
    db.delete(doc)
    db.commit()
