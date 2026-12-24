import logging
from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Conversation, Message
from app.schemas import ChatRequest, ChatResponse
from app.services import rag

log = logging.getLogger(__name__)
router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(body: ChatRequest, db: Session = Depends(get_db)):
    if body.conversation_id:
        conv = db.get(Conversation, body.conversation_id)
        if not conv:
            raise HTTPException(404, "Conversation not found")
    else:
        conv = Conversation(title=body.question[:60])
        db.add(conv)
        db.flush()

    history = [{"role": m.role, "content": m.content} for m in conv.messages]
    if not history and conv.title == "New chat":
        conv.title = body.question[:60]

    user_msg = Message(conversation_id=conv.id, role="user", content=body.question)
    db.add(user_msg)
    db.commit()

    try:
        result = rag.answer_question(db, body.question, history, body.document_ids)
    except Exception as exc:
        log.exception("RAG pipeline failed")
        raise HTTPException(502, f"RAG pipeline error: {exc}") from exc

    assistant_msg = Message(
        conversation_id=conv.id,
        role="assistant",
        content=result.answer,
        sources=[asdict(s) for s in result.sources] or None,
    )
    db.add(assistant_msg)
    conv.updated_at = func.now()  # bump list ordering
    db.commit()
    db.refresh(conv)

    return ChatResponse(
        conversation_id=conv.id,
        user_message=user_msg,
        assistant_message=assistant_msg,
    )
