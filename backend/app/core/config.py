from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT_DIR / ".env", extra="ignore")

    APP_NAME: str = "FinSight AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    DATABASE_URL: str
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    UPLOAD_DIR: Path = ROOT_DIR / "data" / "uploads"
    MAX_UPLOAD_MB: int = 50
    ALLOWED_EXTENSIONS: list[str] = [".pdf", ".txt", ".md", ".csv", ".docx"]

    # API keys
    OPENAI_API_KEY: str | None = None
    ANTHROPIC_API_KEY: str | None = None

    # Embeddings. EMBEDDING_DIM must match the model's output size.
    EMBEDDING_MODEL: str = "nomic-embed-text"
    EMBEDDING_DIM: int = 768
    OLLAMA_URL: str = "http://localhost:11434"

    # Chunking (in characters; 2400 is roughly 600 tokens of English)
    CHUNK_SIZE: int = 2400
    CHUNK_OVERLAP: int = 300

    # Retrieval and generation
    TOP_K: int = 6
    HISTORY_MESSAGES: int = 10
    LLM_MODEL: str = "claude-opus-5-6"
    LLM_EFFORT: str = "medium"

        # OCR
    TESSERACT_CMD: str = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    OCR_LANG: str = "eng"
    OCR_DPI: int = 300
    MIN_TEXT_CHARS: int = 50  # a page with less text than this is treated as scanned

    # Search
    CANDIDATES: int = 20
    EMBED_BATCH_SIZE: int = 100

@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()