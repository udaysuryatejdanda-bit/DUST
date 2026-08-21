import tempfile
from datetime import date
from pathlib import Path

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


def build_retriever(tmp_path):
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
    embedding_store = MemoryEmbeddingStore(
        tmp_path / "embeddings.json"
   )

    return MemoryRetriever(
        conversation_memory_store=conversation_store,
        memory_store=memory_store,
        embedding_provider=FakeEmbeddingProvider(),
        embedding_store=embedding_store,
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
        "2026-08-20",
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