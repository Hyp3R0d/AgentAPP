from __future__ import annotations

from app.infrastructure.config.settings import get_settings

try:
    from langchain_openai import OpenAIEmbeddings
except Exception:  # pragma: no cover
    OpenAIEmbeddings = None


class BaseEmbeddingClient:
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError

    def embed_query(self, text: str) -> list[float]:
        raise NotImplementedError


class MockEmbeddingClient(BaseEmbeddingClient):
    """Deterministic lightweight embedding for local/offline execution."""

    def __init__(self, dimension: int = 128):
        self.dimension = dimension

    def _embed(self, text: str) -> list[float]:
        vec = [0.0 for _ in range(self.dimension)]
        if not text:
            return vec
        for idx, ch in enumerate(text):
            vec[idx % self.dimension] += (ord(ch) % 97) / 97.0
        norm = sum(abs(v) for v in vec) or 1.0
        return [v / norm for v in vec]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)


class OpenAIEmbeddingClient(BaseEmbeddingClient):
    def __init__(self, api_key: str, model: str):
        if OpenAIEmbeddings is None:
            raise RuntimeError("langchain-openai is not installed")
        self.client = OpenAIEmbeddings(api_key=api_key, model=model)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self.client.embed_documents(texts)

    def embed_query(self, text: str) -> list[float]:
        return self.client.embed_query(text)


def get_embedding_client() -> BaseEmbeddingClient:
    settings = get_settings()
    if settings.openai_api_key and not settings.is_mock_llm:
        return OpenAIEmbeddingClient(api_key=settings.openai_api_key, model=settings.openai_embedding_model)
    return MockEmbeddingClient(dimension=settings.embedding_dimension)
