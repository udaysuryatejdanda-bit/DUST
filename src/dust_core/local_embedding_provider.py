from typing import Any

from .memory_retriever import EmbeddingProvider


class MultilingualE5EmbeddingProvider(EmbeddingProvider):
    """Generate local multilingual E5 embeddings on CPU."""

    MODEL_NAME = "intfloat/multilingual-e5-small"

    def __init__(
        self,
        model: Any | None = None,
        device: str = "cpu",
    ) -> None:
        if model is None:
            from sentence_transformers import SentenceTransformer

            model = SentenceTransformer(
                self.MODEL_NAME,
                device=device,
            )

        self._model = model

    @property
    def model_name(self) -> str:
        """Return the embedding model identifier."""
        return self.MODEL_NAME

    def embed_query(
        self,
        text: str,
    ) -> tuple[float, ...]:
        """Embed a retrieval query."""
        if not text.strip():
            raise ValueError(
                "Cannot embed empty text."
            )

        embedding = self._model.encode(
            f"query: {text}",
            normalize_embeddings=True,
        )

        return tuple(
            float(value)
            for value in embedding
        )

    def embed_document(
        self,
        text: str,
    ) -> tuple[float, ...]:
        """Embed a stored memory document."""
        if not text.strip():
            raise ValueError(
                "Cannot embed empty text."
            )

        embedding = self._model.encode(
            f"passage: {text}",
            normalize_embeddings=True,
        )

        return tuple(
            float(value)
            for value in embedding
        )