from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class DocumentOut(ORM):
    id: int
    filename: str
    content_type: str | None
    size_bytes: int
    status: str
    error: str | None
    num_chunks: int
    created_at: datetime


class Source(BaseModel):
    document_id: int
    filename: str
    chunk_id: int | None = None
    page: int | None = None
    text: str
    score: float | None = None


class MessageOut(ORM):
    id: int
    role: str
    content: str
    sources: list[Source] | None
    created_at: datetime


class ConversationOut(ORM):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime


class ConversationDetail(ConversationOut):
    messages: list[MessageOut]


class ConversationUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    conversation_id: int | None = None
    # Restrict retrieval to these documents; None/empty = search all ready documents.
    document_ids: list[int] | None = None


class ChatResponse(BaseModel):
    conversation_id: int
    user_message: MessageOut
    assistant_message: MessageOut
