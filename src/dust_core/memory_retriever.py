import hashlib
import math
import re
from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import Protocol
from zoneinfo import ZoneInfo

from .conversation_memory import ConversationMemoryStore
from .memory import MemoryRecord, MemoryStore
from .memory_embedding_store import MemoryEmbeddingStore

IST = ZoneInfo("Asia/Kolkata")
CONVERSATION_HALF_LIFE_DAYS = 30.0
TEMPORAL_WEIGHT = 0.20
DIVERSITY_SIMILARITY_THRESHOLD = 0.88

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
    reference_date: date | None = None


class MemoryRetriever:
    """Hybrid local memory retrieval using BM25 and embeddings."""

    RRF_K = 60
    DEFAULT_LEXICAL_CANDIDATE_LIMIT = 20
    DEFAULT_SEMANTIC_CANDIDATE_LIMIT = 20

    def __init__(
    self,
    conversation_memory_store: ConversationMemoryStore,
    memory_store: MemoryStore,
    embedding_provider: EmbeddingProvider,
    embedding_store: MemoryEmbeddingStore,
    lexical_candidate_limit: int = (
        DEFAULT_LEXICAL_CANDIDATE_LIMIT
    ),
    semantic_candidate_limit: int = (
        DEFAULT_SEMANTIC_CANDIDATE_LIMIT
    ),
):
        self._conversation_memory_store = (
            conversation_memory_store
        )
        self._memory_store = memory_store
        self._embedding_provider = embedding_provider
        self._embedding_store = embedding_store

        if lexical_candidate_limit <= 0:
            raise ValueError(
                "Lexical candidate limit must be positive."
            )

        if semantic_candidate_limit <= 0:
            raise ValueError(
                "Semantic candidate limit must be positive."
            )

        self._lexical_candidate_limit = (
            lexical_candidate_limit
        )
        self._semantic_candidate_limit = (
            semantic_candidate_limit
        )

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

        semantic_scores, document_embeddings = (
    self._semantic_scores(
        query,
        documents,
    )
)
        lexical_ranking = self._rank_scores(
            lexical_scores
        )[
            : self._lexical_candidate_limit
        ]

        semantic_ranking = self._rank_scores(
            semantic_scores
        )[
            : self._semantic_candidate_limit
        ]

        candidate_indices = tuple(
            sorted(
                set(lexical_ranking).union(
                    semantic_ranking
                )
            )
        )

        fused_scores = self._rrf_fusion(
            lexical_ranking,
            semantic_ranking,
            len(documents),
        )

        relevant_candidates = self._relevance_gate(
            lexical_ranking,
            semantic_ranking,
        )

        relevant_indices = tuple(
            index
            for index in candidate_indices
            if index in relevant_candidates
        )

        relevant_rrf_scores = tuple(
            fused_scores[index]
            for index in relevant_indices
        )

        normalized_rrf_scores = self._normalize_scores(
            relevant_rrf_scores
        )

        normalized_rrf_by_index = {
            index: normalized_score
            for index, normalized_score in zip(
                relevant_indices,
                normalized_rrf_scores,
            )
        }

        ranked = sorted(
            relevant_indices,
            key=lambda index: -(
                (
                    1.0 - TEMPORAL_WEIGHT
                )
                * normalized_rrf_by_index[index]
                + TEMPORAL_WEIGHT
                * self._recency_factor(
                    documents[index]
                )
            ),
        
        )
        ranked = self._apply_diversity_filter(
            tuple(ranked),
            document_embeddings,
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

    def _relevance_gate(
        self,
        lexical_ranking: tuple[int, ...],
        semantic_ranking: tuple[int, ...],
    ) -> set[int]:
        """Return candidates with strong lexical or semantic evidence."""
        lexical_top = set(
            lexical_ranking[
                : min(5, len(lexical_ranking))
            ]
        )

        semantic_top = set(
            semantic_ranking[
                : min(5, len(semantic_ranking))
            ]
        )

        lexical_candidates = set(
            lexical_ranking
        )
        semantic_candidates = set(
            semantic_ranking
        )

        return (
            lexical_top
            | semantic_top
            | (
                lexical_candidates
                & semantic_candidates
            )
        )

    def _documents(self) -> tuple[_MemoryDocument, ...]:
        """Build a unified retrieval corpus."""
        documents: list[_MemoryDocument] = []

        for memory in (
    self._conversation_memory_store.list_units()
):
         documents.append(
        _MemoryDocument(
            kind="conversation",
            source_key=(
                f"{memory.period_date.isoformat()}:"
                f"{memory.order}"
            ),
            content=memory.as_text(),
            reference_date=memory.period_date,
        )
    )

        for memory in self._memory_store.list_memories():
            reference_datetime = (
                memory.updated_at
                or memory.created_at
            )

            documents.append(
                _MemoryDocument(
                    kind="long_term",
                    source_key=memory.key,
                    content=self._format_long_term(memory),
                    reference_date=reference_datetime.astimezone(
                        IST
                    ).date(),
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

    @staticmethod
    def _normalize_scores(
        scores: tuple[float, ...],
    ) -> tuple[float, ...]:
        """Normalize scores to the 0.0-1.0 range."""
        if not scores:
            return ()

        minimum = min(scores)
        maximum = max(scores)

        if maximum == minimum:
            return tuple(
                1.0
                for _ in scores
            )

        return tuple(
            (
                score - minimum
            )
            / (maximum - minimum)
            for score in scores
        )
    
    @staticmethod
    def _recency_factor(
        document: _MemoryDocument,
        today: date | None = None,
    ) -> float:
        """Return a temporal relevance factor."""
        if document.kind == "long_term":
            return 1.0

        if document.reference_date is None:
            return 1.0

        if today is None:
            today = datetime.now(IST).date()

        age_days = max(
            0,
            (today - document.reference_date).days,
        )

        return math.exp(
            -age_days
            / CONVERSATION_HALF_LIFE_DAYS
        )

    @classmethod
    def _apply_diversity_filter(
        cls,
        ranked_indices: tuple[int, ...],
        document_embeddings: tuple[
            tuple[float, ...],
            ...,
        ],
    ) -> tuple[int, ...]:
        """Suppress near-duplicate memories from ranked candidates."""
        selected: list[int] = []

        for index in ranked_indices:
            candidate_embedding = document_embeddings[index]

            is_duplicate = any(
                cls._cosine_similarity(
                    candidate_embedding,
                    document_embeddings[selected_index],
                )
                >= DIVERSITY_SIMILARITY_THRESHOLD
                for selected_index in selected
            )

            if not is_duplicate:
                selected.append(index)

        return tuple(selected)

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

    @staticmethod
    def _content_hash(content: str) -> str:
        """Return a stable hash of the document content."""
        return hashlib.sha256(
            content.encode("utf-8")
        ).hexdigest()

    def _semantic_scores(
        self,
        query: str,
        documents: tuple[_MemoryDocument, ...],
    ) -> tuple[
        tuple[float, ...],
        tuple[tuple[float, ...], ...],
    ]:
        """Calculate semantic scores and retain document embeddings."""

        query_embedding = self._embedding_provider.embed_query(
            query
        )

        document_embeddings: list[tuple[float, ...]] = []
        model_name = self._embedding_model_name()

        for document in documents:
            content_hash = self._content_hash(
                document.content
            )

            record = self._embedding_store.get(
                kind=document.kind,
                source_key=document.source_key,
            )

            needs_embedding = (
                record is None
                or record.model_name != model_name
                or record.content_hash != content_hash
            )

            if needs_embedding:
                vector = (
                    self._embedding_provider.embed_document(
                        document.content
                    )
                )

                record = self._embedding_store.upsert(
                    kind=document.kind,
                    source_key=document.source_key,
                    model_name=model_name,
                    content_hash=content_hash,
                    vector=vector,
                )

                self._embedding_store.save()

            document_embeddings.append(
                record.vector
            )

        semantic_scores = tuple(
            self._cosine_similarity(
                query_embedding,
                embedding,
            )
            for embedding in document_embeddings
        )

        return (
            semantic_scores,
            tuple(document_embeddings),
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
        document_count: int,
    ) -> tuple[float, ...]:
        """Fuse lexical and semantic rankings using RRF."""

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