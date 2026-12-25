import httpx

from app.core.config import settings


def _embed(texts: list[str]) -> list[list[float]]:
    vectors = []
    for start in range(0, len(texts), settings.EMBED_BATCH_SIZE):
        response = httpx.post(
            f"{settings.OLLAMA_URL}/api/embed",
            json={
                "model": settings.EMBEDDING_MODEL,
                "input": texts[start : start + settings.EMBED_BATCH_SIZE],
            },
            timeout=300,
        )
        response.raise_for_status()
        vectors.extend(response.json()["embeddings"])
    return vectors


# nomic-embed-text expects these prefixes for documents and questions.
def embed_texts(texts: list[str]) -> list[list[float]]:
    return _embed([f"search_document: {t}" for t in texts])


def embed_query(question: str) -> list[float]:
    return _embed([f"search_query: {question}"])[0]