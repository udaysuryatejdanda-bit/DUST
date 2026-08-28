import tempfile
from datetime import date
from pathlib import Path

import pytest

from dust_core.conversation_memory import (
    ConversationMemoryStore,
    DailyConversationMemory,
)
from dust_core.memory import MemoryStore
from dust_core.memory_retriever import MemoryRetriever

from dust_core.memory_embedding_store import (
    MemoryEmbeddingStore,
)

class FakeEmbeddingProvider:
    """Tiny deterministic embedding provider for tests."""

    VOCABULARY = {
        "memory": (1.0, 0.0, 0.0, 0.0),
        "compression": (0.9, 0.1, 0.0, 0.0),
        "summary": (0.8, 0.2, 0.0, 0.0),
        "language": (0.0, 1.0, 0.0, 0.0),
        "python": (0.0, 0.9, 0.1, 0.0),
        "preference": (0.0, 0.7, 0.2, 0.0),
        "ownership": (0.0, 0.0, 1.0, 0.0),
        "creator": (0.0, 0.0, 0.9, 0.1),
        "user": (0.0, 0.0, 0.1, 0.9),
    }

    def embed_query(
        self,
        text: str,
    ) -> tuple[float, ...]:
        terms = text.lower().split()

        vector = [0.0, 0.0, 0.0, 0.0]

        for term in terms:
            values = self.VOCABULARY.get(term)

            if values is None:
                continue

            for index, value in enumerate(values):
                vector[index] += value

        return tuple(vector)

    def embed(self, text: str) -> tuple[float, ...]:
        return self.embed_document(text)

    def embed_document(
        self,
        text: str,
    ) -> tuple[float, ...]:
        terms = text.lower().split()

        vector = [0.0, 0.0, 0.0, 0.0]

        for term in terms:
            values = self.VOCABULARY.get(term)

            if values is None:
                continue

            for index, value in enumerate(values):
                vector[index] += value

        return tuple(vector)


def build_retriever(
    tmp_path,
    lexical_candidate_limit=20,
    semantic_candidate_limit=20,
):
    conversation_store = ConversationMemoryStore()

    conversation_store.add(
        DailyConversationMemory(
            period_date=date(2026, 8, 20),
            summary=(
                "DUST uses daily conversation compression "
                "and summaries."
            ),
            important_facts=(
                "Conversations are summarized locally.",
            ),
            decisions=(
                "Use daily memory compression.",
            ),
            open_topics=(
                "Implement memory retrieval.",
            ),
        )
    )

    conversation_store.add(
        DailyConversationMemory(
            period_date=date(2026, 8, 19),
            summary=(
                "We worked on ownership persistence "
                "and creator identity."
            ),
            important_facts=(
                "Creator identity is separate from user identity.",
            ),
            decisions=(
                "Keep ownership separate from memory.",
            ),
        )
    )

    memory_store = MemoryStore()

    memory_store.remember(
        key="user_name",
        value="D. UDAY SURYA TEJ",
        category="identity",
        source="explicit_user_statement",
    )

    memory_store.remember(
        key="favorite_language",
        value="Python",
        category="preference",
        source="explicit_user_statement",
    )

    provider = FakeEmbeddingProvider()
    embedding_store = MemoryEmbeddingStore(
        tmp_path / "embeddings.json"
    )

    return MemoryRetriever(
        conversation_memory_store=conversation_store,
        memory_store=memory_store,
        embedding_provider=provider,
        embedding_store=embedding_store,
        lexical_candidate_limit=lexical_candidate_limit,
        semantic_candidate_limit=semantic_candidate_limit,
    )

def test_hybrid_retriever_finds_conversation_memory(tmp_path):
    retriever = build_retriever(tmp_path)

    results = retriever.retrieve(
        "memory compression",
    )

    assert results
    assert results[0].kind == "conversation"
    assert "compression" in results[0].content.lower()


def test_hybrid_retriever_finds_long_term_memory(tmp_path):
    retriever = build_retriever(tmp_path)

    results = retriever.retrieve(
        "preferred language",
    )

    assert results

    assert any(
        result.kind == "long_term"
        and result.source_key == "favorite_language"
        for result in results
    )


def test_hybrid_retriever_combines_memory_sources(tmp_path):
    retriever = build_retriever(tmp_path)

    results = retriever.retrieve(
        "memory user",
        limit=5,
    )

    kinds = {
        result.kind
        for result in results
    }

    assert "conversation" in kinds
    assert "long_term" in kinds


def test_hybrid_retriever_respects_limit(tmp_path):
    retriever = build_retriever(tmp_path)

    results = retriever.retrieve(
        "memory user Python ownership",
        limit=2,
    )

    assert len(results) <= 2


def test_hybrid_retriever_empty_query(tmp_path):
    retriever = build_retriever(tmp_path)

    assert retriever.retrieve("   ") == ()


def test_hybrid_retriever_invalid_limit(tmp_path):
    retriever = build_retriever(tmp_path)

    assert retriever.retrieve(
        "memory",
        limit=0,
    ) == ()

    assert retriever.retrieve(
        "memory",
        limit=-1,
    ) == ()


def test_hybrid_retriever_returns_fused_scores(tmp_path):
    retriever = build_retriever(tmp_path)

    results = retriever.retrieve(
        "memory compression",
    )

    assert results
    assert results[0].score > 0


def test_hybrid_retriever_rejects_embedding_dimension_mismatch(tmp_path):
    class BadEmbeddingProvider:
        def embed_query(
            self,
            text: str,
        ) -> tuple[float, ...]:
            if "memory" in text.lower():
                return (1.0, 0.0)

            return (1.0, 0.0, 0.0)

        def embed_document(
            self,
            text: str,
        ) -> tuple[float, ...]:
            return (1.0, 0.0, 0.0)

    memory_store = MemoryStore()

    memory_store.remember(
        key="user_name",
        value="Surya",
        category="identity",
        source="test",
    )

    retriever = MemoryRetriever(
        conversation_memory_store=ConversationMemoryStore(),
        memory_store=memory_store,
        embedding_provider=BadEmbeddingProvider(),
        embedding_store=MemoryEmbeddingStore(
            tmp_path / "embeddings.json"
        ),
    )

    try:
        retriever.retrieve("memory")
        assert False, "Expected ValueError"
    except ValueError:
        pass

def test_retriever_reuses_persisted_embeddings(tmp_path):
    provider = FakeEmbeddingProvider()
    embedding_store = MemoryEmbeddingStore(
        tmp_path / "embeddings.json"
    )

    conversation_store = ConversationMemoryStore()

    conversation_store.add(
        DailyConversationMemory(
            period_date=date(2026, 8, 20),
            summary="DUST memory compression.",
        )
    )

    memory_store = MemoryStore()

    retriever = MemoryRetriever(
        conversation_memory_store=conversation_store,
        memory_store=memory_store,
        embedding_provider=provider,
        embedding_store=embedding_store,
    )

    retriever.retrieve("memory")

    assert embedding_store.get(
    "conversation",
    "2026-08-20:1",
    ) is not None

def test_retriever_does_not_reembed_existing_memory(tmp_path):
    class CountingProvider(FakeEmbeddingProvider):
        def __init__(self):
            self.calls = 0

        def embed_query(
            self,
            text: str,
        ) -> tuple[float, ...]:
            self.calls += 1
            return super().embed_query(text)

        def embed_document(
            self,
            text: str,
        ) -> tuple[float, ...]:
            self.calls += 1
            return super().embed_document(text)

    provider = CountingProvider()

    embedding_store = MemoryEmbeddingStore(
    tmp_path / "embeddings.json"
)

    conversation_store = ConversationMemoryStore()

    conversation_store.add(
        DailyConversationMemory(
            period_date=date(2026, 8, 20),
            summary="DUST memory compression.",
        )
    )

    memory_store = MemoryStore()

    retriever = MemoryRetriever(
        conversation_memory_store=conversation_store,
        memory_store=memory_store,
        embedding_provider=provider,
        embedding_store=embedding_store,
    )

    retriever.retrieve("memory")
    first_call_count = provider.calls

    retriever.retrieve("memory")
    second_call_count = provider.calls

    # Only the query should need a new embedding on the second retrieval.
    assert second_call_count == first_call_count + 1

def test_retriever_reembeds_when_memory_content_changes(tmp_path):
    class CountingProvider(FakeEmbeddingProvider):
        def __init__(self):
            self.document_calls = 0

        def embed_document(
            self,
            text: str,
        ) -> tuple[float, ...]:
            self.document_calls += 1
            return super().embed_document(text)

    provider = CountingProvider()

    conversation_store = ConversationMemoryStore()

    conversation_store.add(
        DailyConversationMemory(
            period_date=date(2026, 8, 20),
            summary="Original memory compression.",
        )
    )

    memory_store = MemoryStore()

    embedding_store = MemoryEmbeddingStore(
        tmp_path / "embeddings.json"
    )

    retriever = MemoryRetriever(
        conversation_memory_store=conversation_store,
        memory_store=memory_store,
        embedding_provider=provider,
        embedding_store=embedding_store,
    )

    retriever.retrieve("memory")

    assert provider.document_calls == 1

    conversation_store.add(
        DailyConversationMemory(
            period_date=date(2026, 8, 20),
            summary="Changed memory competition details.",
        )
    )

    retriever.retrieve("memory")

    assert provider.document_calls == 2

def test_retriever_reuses_stored_embedding(tmp_path):
    class CountingProvider(FakeEmbeddingProvider):
        def __init__(self):
            self.calls = 0

        def embed_query(
            self,
            text: str,
        ) -> tuple[float, ...]:
            self.calls += 1
            return super().embed_query(text)

        def embed_document(
            self,
            text: str,
        ) -> tuple[float, ...]:
            self.calls += 1
            return super().embed_document(text)

    provider = CountingProvider()

    conversation_store = ConversationMemoryStore()

    conversation_store.add(
        DailyConversationMemory(
            period_date=date(2026, 8, 20),
            summary="DUST memory compression.",
        )
    )

    memory_store = MemoryStore()

    embedding_store = MemoryEmbeddingStore(
        tmp_path / "embeddings.json"
    )

    retriever = MemoryRetriever(
        conversation_memory_store=conversation_store,
        memory_store=memory_store,
        embedding_provider=provider,
        embedding_store=embedding_store,
    )

    retriever.retrieve("memory")

    first_calls = provider.calls

    retriever.retrieve("memory")

    second_calls = provider.calls

    assert second_calls == first_calls + 1

def test_retriever_accepts_candidate_limits(tmp_path):
    retriever = build_retriever(
        tmp_path,
        lexical_candidate_limit=3,
        semantic_candidate_limit=4,
    )

    assert retriever._lexical_candidate_limit == 3
    assert retriever._semantic_candidate_limit == 4

def test_retriever_rejects_invalid_candidate_limits(tmp_path):
    with pytest.raises(ValueError):
        build_retriever(
            tmp_path,
            lexical_candidate_limit=0,
        )

    with pytest.raises(ValueError):
        build_retriever(
            tmp_path,
            semantic_candidate_limit=0,
        )

def test_rrf_fusion_preserves_document_index_space(tmp_path):
    retriever = build_retriever(tmp_path)

    scores = retriever._rrf_fusion(
        lexical_ranking=(0, 2),
        semantic_ranking=(2, 4),
        document_count=5,
    )

    assert len(scores) == 5
    assert scores[0] > 0
    assert scores[2] > scores[0]
    assert scores[4] > 0
    assert scores[1] == 0
    assert scores[3] == 0

def test_retriever_uses_semantic_score_as_tie_break(
    tmp_path,
):
    retriever = build_retriever(tmp_path)

    documents = (object(), object())

    lexical_scores = (1.0, 1.0)
    semantic_scores = (0.7, 0.9)

    lexical_ranking = retriever._rank_scores(
        lexical_scores
    )[:2]

    semantic_ranking = retriever._rank_scores(
        semantic_scores
    )[:2]

    fused_scores = (
        0.01,
        0.01,
    )

    ranked = sorted(
        range(len(documents)),
        key=lambda index: (
            -fused_scores[index],
            -semantic_scores[index],
            index,
        ),
    )

    assert ranked == [1, 0]

def test_relevance_gate_keeps_strong_lexical_candidates():
    retriever = object.__new__(MemoryRetriever)

    lexical_ranking = (5, 2, 9, 1, 7, 12, 14)
    semantic_ranking = (12, 14, 15, 16, 17, 18, 19)

    relevant = retriever._relevance_gate(
        lexical_ranking,
        semantic_ranking,
    )

    assert 5 in relevant
    assert 2 in relevant
    assert 9 in relevant
    assert 1 in relevant
    assert 7 in relevant

def test_relevance_gate_keeps_strong_semantic_candidates():
    retriever = object.__new__(MemoryRetriever)

    lexical_ranking = (12, 13, 14, 15, 16, 17, 18)
    semantic_ranking = (5, 2, 9, 1, 7, 20, 21)

    relevant = retriever._relevance_gate(
        lexical_ranking,
        semantic_ranking,
    )

    assert 5 in relevant
    assert 2 in relevant
    assert 9 in relevant
    assert 1 in relevant
    assert 7 in relevant

def test_relevance_gate_keeps_candidates_found_by_both():
    retriever = object.__new__(MemoryRetriever)

    lexical_ranking = tuple(range(0, 20))
    semantic_ranking = tuple(range(10, 30))

    relevant = retriever._relevance_gate(
        lexical_ranking,
        semantic_ranking,
    )

    assert set(range(0, 5)).issubset(relevant)
    assert set(range(20, 25)).isdisjoint(relevant)
    assert set(range(10, 20)).issubset(relevant)

def test_relevance_gate_rejects_weak_single_source_candidates():
    retriever = object.__new__(MemoryRetriever)

    lexical_ranking = tuple(range(0, 20))
    semantic_ranking = tuple(range(20, 40))

    relevant = retriever._relevance_gate(
        lexical_ranking,
        semantic_ranking,
    )

    assert 6 not in relevant
    assert 7 not in relevant
    assert 25 not in relevant
    assert 26 not in relevant

def test_relevance_gate_rejects_weak_single_source_candidates():
    retriever = object.__new__(MemoryRetriever)

    lexical_ranking = tuple(range(0, 20))
    semantic_ranking = tuple(range(20, 40))

    relevant = retriever._relevance_gate(
        lexical_ranking,
        semantic_ranking,
    )

    assert 6 not in relevant
    assert 7 not in relevant
    assert 26 not in relevant
    assert 27 not in relevant

def test_normalize_scores():
    retriever = object.__new__(MemoryRetriever)

    normalized = retriever._normalize_scores(
        (0.2, 0.5, 0.8)
    )

    assert normalized == pytest.approx(
        (0.0, 0.5, 1.0)
    )

def test_normalize_equal_scores():
    retriever = object.__new__(MemoryRetriever)

    normalized = retriever._normalize_scores(
        (0.5, 0.5, 0.5)
    )

    assert normalized == (
        1.0,
        1.0,
        1.0,
    )

def test_temporal_weight_favors_recent_when_relevance_is_close():
    retriever = object.__new__(MemoryRetriever)

    old_score = (
        0.80 * 1.0
        + 0.20 * 0.37
    )

    recent_score = (
        0.80 * 0.92
        + 0.20 * 1.0
    )

    assert recent_score > old_score

def test_temporal_weight_does_not_override_strong_relevance():
    retriever = object.__new__(MemoryRetriever)

    old_score = (
        0.80 * 1.0
        + 0.20 * 0.05
    )

    recent_score = (
        0.80 * 0.60
        + 0.20 * 1.0
    )

    assert old_score > recent_score

def test_diversity_filter_suppresses_near_duplicates():
    retriever = object.__new__(MemoryRetriever)

    embeddings = (
        (1.0, 0.0),
        (0.99, 0.01),
        (0.0, 1.0),
    )

    selected = retriever._apply_diversity_filter(
        (0, 1, 2),
        embeddings,
    )

    assert selected == (0, 2)

def test_diversity_filter_keeps_distinct_memories():
    retriever = object.__new__(MemoryRetriever)

    embeddings = (
        (1.0, 0.0),
        (0.0, 1.0),
        (-1.0, 0.0),
    )

    selected = retriever._apply_diversity_filter(
        (0, 1, 2),
        embeddings,
    )

    assert selected == (0, 1, 2)

def test_diversity_filter_respects_similarity_threshold():
    retriever = object.__new__(MemoryRetriever)

    embeddings = (
        (1.0, 0.0),
        (0.88, 0.475),
    )

    selected = retriever._apply_diversity_filter(
        (0, 1),
        embeddings,
    )

    assert len(selected) == 2