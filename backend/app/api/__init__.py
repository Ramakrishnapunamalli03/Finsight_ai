from fastapi import APIRouter

from app.api import chat, conversations, documents

api_router = APIRouter(prefix="/api")
api_router.include_router(documents.router)
api_router.include_router(conversations.router)
api_router.include_router(chat.router)
