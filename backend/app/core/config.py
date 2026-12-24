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

    # Used by the pgvector column on Chunk. Match your embedding model's output size.
    EMBEDDING_DIM: int = 1536


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
