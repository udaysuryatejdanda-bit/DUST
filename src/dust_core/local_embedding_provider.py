from typing import Any

from .memory_retriever import EmbeddingProvider
import threading
from typing import Any


class MultilingualE5EmbeddingProvider(EmbeddingProvider):
    """Generate local multilingual E5 embeddings lazily on CPU."""

    MODEL_NAME = "intfloat/multilingual-e5-small"

    def __init__(
        self,
        model: Any | None = None,
        device: str = "cpu",
    ) -> None:
        self._model = model
        self._device = device
        self._model_lock = threading.Lock()

    @property
    def model_name(self) -> str:
        """Return the embedding model identifier."""
        return self.MODEL_NAME

    def _get_model(self) -> Any:
        """Load the embedding model once in a thread-safe manner."""
        if self._model is None:
            with self._model_lock:
                if self._model is None:
                    from sentence_transformers import SentenceTransformer

                    self._model = SentenceTransformer(
                        self.MODEL_NAME,
                        device=self._device,
                    )

        return self._model

    def warm_up(self) -> None:
      """Load the embedding model in advance."""
      self._get_model()

    def embed_query(
        self,
        text: str,
    ) -> tuple[float, ...]:
        """Embed a retrieval query."""
        if not text.strip():
            raise ValueError(
                "Cannot embed empty text."
            )

        embedding = self._get_model().encode(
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

        embedding = self._get_model().encode(
            f"passage: {text}",
            normalize_embeddings=True,
        )

        return tuple(
            float(value)
            for value in embedding
        )