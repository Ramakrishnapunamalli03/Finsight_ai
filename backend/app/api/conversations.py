from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Conversation
from app.schemas import ConversationDetail, ConversationOut, ConversationUpdate

router = APIRouter(prefix="/conversations", tags=["conversations"])


def _get_or_404(db: Session, conversation_id: int) -> Conversation:
    conv = db.get(Conversation, conversation_id)
    if not conv:
        raise HTTPException(404, "Conversation not found")
    return conv


@router.get("", response_model=list[ConversationOut])
def list_conversations(db: Session = Depends(get_db)):
    return db.scalars(
        select(Conversation).order_by(Conversation.updated_at.desc())
    ).all()


@router.post("", response_model=ConversationOut, status_code=201)
def create_conversation(db: Session = Depends(get_db)):
    conv = Conversation()
    db.add(conv)
    db.commit()
    return conv


@router.get("/{conversation_id}", response_model=ConversationDetail)
def get_conversation(conversation_id: int, db: Session = Depends(get_db)):
    return _get_or_404(db, conversation_id)


@router.patch("/{conversation_id}", response_model=ConversationOut)
def rename_conversation(
    conversation_id: int, body: ConversationUpdate, db: Session = Depends(get_db)
):
    conv = _get_or_404(db, conversation_id)
    conv.title = body.title
    db.commit()
    return conv


@router.delete("/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: int, db: Session = Depends(get_db)):
    db.delete(_get_or_404(db, conversation_id))
    db.commit()
