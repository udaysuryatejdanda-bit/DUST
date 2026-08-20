from dust_core.memory import MemoryStore
from pathlib import Path

def test_memory_store_remembers():
    store = MemoryStore()

    record = store.remember(
        key="user_name",
        value="D. UDAY SURYA TEJ",
        category="identity",
        source="explicit_user_statement",
    )

    assert record.key == "user_name"
    assert record.value == "D. UDAY SURYA TEJ"
    assert record.category == "identity"
    assert record.source == "explicit_user_statement"

    stored = store.get("user_name")

    assert stored is not None
    assert stored.value == "D. UDAY SURYA TEJ"


def test_memory_store_updates_existing_memory():
    store = MemoryStore()

    first = store.remember(
        key="user_name",
        value="Alex",
        category="identity",
        source="explicit_user_statement",
    )

    second = store.remember(
        key="user_name",
        value="Sam",
        category="identity",
        source="explicit_user_statement",
    )

    assert second.created_at == first.created_at
    assert second.updated_at is not None
    assert store.get("user_name").value == "Sam"


def test_memory_store_delete():
    store = MemoryStore()

    store.remember(
        key="user_name",
        value="Alex",
        category="identity",
        source="explicit_user_statement",
    )

    assert store.delete("user_name") is True
    assert store.get("user_name") is None
    assert store.delete("user_name") is False


def test_memory_store_list():
    store = MemoryStore()

    store.remember(
        key="user_name",
        value="Alex",
        category="identity",
        source="explicit_user_statement",
    )

    store.remember(
        key="favorite_language",
        value="Python",
        category="preference",
        source="explicit_user_statement",
    )

    memories = store.list_memories()

    assert len(memories) == 2


def test_memory_store_clear():
    store = MemoryStore()

    store.remember(
        key="user_name",
        value="Alex",
        category="identity",
        source="explicit_user_statement",
    )

    store.clear()

    assert store.list_memories() == ()


def test_memory_store_rejects_empty_key():
    store = MemoryStore()

    try:
        store.remember(
            key=" ",
            value="Alex",
            category="identity",
            source="explicit_user_statement",
        )
        assert False
    except ValueError:
        pass

def test_memory_store_persists(tmp_path: Path):
    path = tmp_path / "memory" / "memories.json"

    store = MemoryStore.load_or_create(path)

    store.remember(
        key="user_name",
        value="D. UDAY SURYA TEJ",
        category="identity",
        source="explicit_user_statement",
    )

    store.save()

    loaded = MemoryStore.load(path)

    memory = loaded.get("user_name")

    assert memory is not None
    assert memory.value == "D. UDAY SURYA TEJ"
    assert memory.category == "identity"
    assert memory.source == "explicit_user_statement"


def test_memory_store_preserves_timestamps(tmp_path: Path):
    path = tmp_path / "memory.json"

    store = MemoryStore.load_or_create(path)

    original = store.remember(
        key="user_name",
        value="Alex",
        category="identity",
        source="explicit_user_statement",
    )

    store.save()

    loaded = MemoryStore.load(path)
    restored = loaded.get("user_name")

    assert restored is not None
    assert restored.created_at == original.created_at


def test_memory_store_rejects_unsupported_schema(tmp_path: Path):
    path = tmp_path / "memory.json"

    path.write_text(
        '{"schema_version": 999, "memories": []}',
        encoding="utf-8",
    )

    try:
        MemoryStore.load(path)
        assert False
    except ValueError:
        pass