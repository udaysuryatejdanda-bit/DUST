from datetime import date, datetime, timezone

import pytest

from dust_core.conversation_memory import (
    ConversationMemoryStore,
    DailyConversationMemory,
)


def test_daily_conversation_memory():
    period = date(2026, 8, 20)

    memory = DailyConversationMemory(
        period_date=period,
        summary="Worked on DUST ownership and memory architecture.",
        important_facts=(
            "DUST's creator is D. UDAY SURYA TEJ.",
        ),
        decisions=(
            "Use daily conversation compression.",
        ),
        open_topics=(
            "Implement memory retrieval.",
        ),
    )

    assert memory.period_date == period
    assert (
        memory.summary
        == "Worked on DUST ownership and memory architecture."
    )

    text = memory.as_text()

    assert "DUST's creator is D. UDAY SURYA TEJ." in text
    assert "Use daily conversation compression." in text
    assert "Implement memory retrieval." in text


def test_conversation_memory_store():
    store = ConversationMemoryStore()

    first = DailyConversationMemory(
        period_date=date(2026, 8, 19),
        summary="First day.",
    )

    second = DailyConversationMemory(
        period_date=date(2026, 8, 20),
        summary="Second day.",
    )

    store.add(second)
    store.add(first)

    memories = store.list_memories()

    assert len(memories) == 2
    assert memories[0].period_date == date(2026, 8, 19)
    assert memories[1].period_date == date(2026, 8, 20)


def test_conversation_memory_store_get_and_delete():
    store = ConversationMemoryStore()

    memory = DailyConversationMemory(
        period_date=date(2026, 8, 20),
        summary="Test summary.",
    )

    store.add(memory)

    assert store.get(date(2026, 8, 20)) == memory

    assert store.delete(date(2026, 8, 20)) is True
    assert store.get(date(2026, 8, 20)) is None
    assert store.delete(date(2026, 8, 20)) is False


def test_conversation_memory_store_clear():
    store = ConversationMemoryStore()

    store.add(
        DailyConversationMemory(
            period_date=date(2026, 8, 20),
            summary="Test summary.",
        )
    )

    store.clear()

    assert store.list_memories() == ()


def test_daily_conversation_memory_uses_utc_creation_time():
    memory = DailyConversationMemory(
        period_date=date(2026, 8, 20),
        summary="Test summary.",
    )

    assert memory.created_at.tzinfo == timezone.utc
    assert isinstance(memory.created_at, datetime)

def test_conversation_memory_store_persists(tmp_path):
    path = tmp_path / "conversation_memories.json"

    store = ConversationMemoryStore.load_or_create(path)

    memory = DailyConversationMemory(
        period_date=date(2026, 8, 20),
        summary="Worked on DUST.",
        important_facts=("DUST creator is Surya.",),
        decisions=("Use daily compression.",),
        open_topics=("Memory retrieval.",),
    )

    store.add(memory)
    store.save()

    loaded = ConversationMemoryStore.load(path)

    assert loaded.get(date(2026, 8, 20)) == memory


def test_conversation_memory_store_rejects_bad_schema(tmp_path):
    path = tmp_path / "conversation_memories.json"

    path.write_text(
        '{"schema_version": 999, "memories": []}',
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        ConversationMemoryStore.load(path)


def test_conversation_memory_store_missing_file(tmp_path):
    path = tmp_path / "missing.json"

    with pytest.raises(FileNotFoundError):
        ConversationMemoryStore.load(path)