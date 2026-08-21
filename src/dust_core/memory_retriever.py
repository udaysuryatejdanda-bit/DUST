import math
import re
from dataclasses import dataclass
from typing import Protocol

from .conversation_memory import (
    ConversationMemoryStore,
    DailyConversationMemory,
)
from .memory import MemoryRecord, MemoryStore
from .memory_embedding_store import MemoryEmbeddingStore

class EmbeddingProvider(Protocol):
    """Interface for a local semantic embedding provider."""

    def embed_query(
        self,
        text: str,
    ) -> tuple[float, ...]:
        """Embed a user retrieval query."""
        ...

    def embed_document(
        self,
        text: str,
    ) -> tuple[float, ...]:
        """Embed a stored memory document."""
        ...


@dataclass(frozen=True)
class RetrievedMemory:
    """A memory selected as relevant to a query."""

    kind: str
    score: float
    content: str
    source_key: str


@dataclass(frozen=True)
class _MemoryDocument:
    """Internal normalized representation of a memory."""

    kind: str
    source_key: str
    content: str


class MemoryRetriever:
    """Hybrid local memory retrieval using BM25 and embeddings."""

    RRF_K = 60

    def __init__(
       self,
       conversation_memory_store: ConversationMemoryStore,
       memory_store: MemoryStore,
       embedding_provider: EmbeddingProvider,
       embedding_store: MemoryEmbeddingStore,
    ):
        self._conversation_memory_store = (
            conversation_memory_store
        )
        self._memory_store = memory_store
        self._embedding_provider = embedding_provider
        self._embedding_store = embedding_store

    def retrieve(
        self,
        query: str,
        limit: int = 5,
    ) -> tuple[RetrievedMemory, ...]:
        """Return the most relevant memories for a query."""
        if not query.strip():
            return ()

        if limit <= 0:
            return ()

        documents = self._documents()

        if not documents:
            return ()

        query_terms = self._tokenize(query)

        if not query_terms:
            return ()

        lexical_scores = self._bm25_scores(
            query_terms,
            documents,
        )

        semantic_scores = self._semantic_scores(
            query,
            documents,
        )

        lexical_ranking = self._rank_scores(
            lexical_scores
        )

        semantic_ranking = self._rank_scores(
            semantic_scores
        )

        fused_scores = self._rrf_fusion(
            lexical_ranking,
            semantic_ranking,
        )

        ranked = sorted(
            range(len(documents)),
            key=lambda index: (
                -fused_scores[index],
                index,
            ),
        )

        return tuple(
            RetrievedMemory(
                kind=documents[index].kind,
                score=fused_scores[index],
                content=documents[index].content,
                source_key=documents[index].source_key,
            )
            for index in ranked[:limit]
        )

    def _documents(self) -> tuple[_MemoryDocument, ...]:
        """Build a unified retrieval corpus."""
        documents: list[_MemoryDocument] = []

        for memory in (
            self._conversation_memory_store.list_memories()
        ):
            documents.append(
                _MemoryDocument(
                    kind="conversation",
                    source_key=memory.period_date.isoformat(),
                    content=memory.as_text(),
                )
            )

        for memory in self._memory_store.list_memories():
            documents.append(
                _MemoryDocument(
                    kind="long_term",
                    source_key=memory.key,
                    content=self._format_long_term(memory),
                )
            )

        return tuple(documents)

    def _format_long_term(
        self,
        memory: MemoryRecord,
    ) -> str:
        """Convert a structured memory into searchable text."""
        return " ".join(
            (
                memory.key,
                memory.value,
                memory.category,
                memory.source,
            )
        )

    def _bm25_scores(
        self,
        query_terms: set[str],
        documents: tuple[_MemoryDocument, ...],
    ) -> tuple[float, ...]:
        """Calculate BM25 relevance scores."""
        tokenized_documents = [
            self._tokenize(document.content)
            for document in documents
        ]

        document_count = len(tokenized_documents)

        if document_count == 0:
            return ()

        average_length = sum(
            len(tokens)
            for tokens in tokenized_documents
        ) / document_count

        if average_length == 0:
            return tuple(0.0 for _ in documents)

        document_frequency: dict[str, int] = {}

        for tokens in tokenized_documents:
            for term in tokens:
                document_frequency[term] = (
                    document_frequency.get(term, 0) + 1
                )

        k1 = 1.5
        b = 0.75

        scores: list[float] = []

        for tokens in tokenized_documents:
            document_length = len(tokens)
            score = 0.0

            term_counts: dict[str, int] = {}

            for term in tokens:
                term_counts[term] = (
                    term_counts.get(term, 0) + 1
                )

            for term in query_terms:
                frequency = term_counts.get(term, 0)

                if frequency == 0:
                    continue

                df = document_frequency.get(term, 0)

                idf = math.log(
                    1
                    + (
                        document_count
                        - df
                        + 0.5
                    )
                    / (
                        df
                        + 0.5
                    )
                )

                denominator = (
                    frequency
                    + k1
                    * (
                        1
                        - b
                        + b
                        * document_length
                        / average_length
                    )
                )

                score += (
                    idf
                    * (
                        frequency
                        * (k1 + 1)
                        / denominator
                    )
                )

            scores.append(score)

        return tuple(scores)

    def _semantic_scores(
        self,
        query: str,
        documents: tuple[_MemoryDocument, ...],
    ) -> tuple[float, ...]:
        """Calculate semantic relevance using persisted embeddings."""
        query_embedding = self._embedding_provider.embed_query(
            query
        )

        document_embeddings = []

        for document in documents:
            record = self._embedding_store.get(
                kind=document.kind,
                source_key=document.source_key,
            )

            if (
                record is None
                or record.model_name
                != self._embedding_model_name()
            ):
                record = self._embedding_store.upsert(
                    kind=document.kind,
                    source_key=document.source_key,
                    model_name=self._embedding_model_name(),
                    vector=self._embedding_provider.embed_document(
                      document.content
                    ),
                )

                self._embedding_store.save()

            document_embeddings.append(record.vector)

        return tuple(
            self._cosine_similarity(
                query_embedding,
                embedding,
            )
            for embedding in document_embeddings
        )
    
    def _embedding_model_name(self) -> str:
        """Return the identity of the active embedding model."""
        model_name = getattr(
            self._embedding_provider,
            "model_name",
            None,
        )

        if not isinstance(model_name, str) or not model_name.strip():
            return self._embedding_provider.__class__.__name__

        return model_name.strip()

    @staticmethod
    def _cosine_similarity(
        left: tuple[float, ...],
        right: tuple[float, ...],
    ) -> float:
        """Calculate cosine similarity between two vectors."""
        if len(left) != len(right):
            raise ValueError(
                "Embedding dimensions do not match."
            )

        left_norm = math.sqrt(
            sum(value * value for value in left)
        )

        right_norm = math.sqrt(
            sum(value * value for value in right)
        )

        if left_norm == 0 or right_norm == 0:
            return 0.0

        dot_product = sum(
            left_value * right_value
            for left_value, right_value in zip(
                left,
                right,
            )
        )

        return (
            dot_product
            / (left_norm * right_norm)
        )

    @staticmethod
    def _rank_scores(
        scores: tuple[float, ...],
    ) -> tuple[int, ...]:
        """Return document indexes ordered by descending score."""
        return tuple(
            sorted(
                range(len(scores)),
                key=lambda index: (
                    -scores[index],
                    index,
                ),
            )
        )

    def _rrf_fusion(
        self,
        lexical_ranking: tuple[int, ...],
        semantic_ranking: tuple[int, ...],
    ) -> tuple[float, ...]:
        """Fuse lexical and semantic rankings using RRF."""
        document_count = max(
            len(lexical_ranking),
            len(semantic_ranking),
        )

        scores = [0.0] * document_count

        for rank, index in enumerate(
            lexical_ranking,
            start=1,
        ):
            scores[index] += 1 / (
                self.RRF_K + rank
            )

        for rank, index in enumerate(
            semantic_ranking,
            start=1,
        ):
            scores[index] += 1 / (
                self.RRF_K + rank
            )

        return tuple(scores)

    @staticmethod
    def _tokenize(text: str) -> set[str]:
        """Normalize text into searchable terms."""
        return {
            token.lower()
            for token in re.findall(
                r"[A-Za-z0-9_]+",
                text,
            )
            if len(token) > 1
        }