from pathlib import Path

from dust_core.memory import MemoryStore
from dust_core.memory_service import MemoryService


def test_memory_service_remembers(tmp_path: Path):
    store = MemoryStore.load_or_create(
        tmp_path / "memory.json"
    )
    service = MemoryService(store)

    record = service.remember(
        key="user_name",
        value="D. UDAY SURYA TEJ",
        category="identity",
        source="explicit_user_statement",
    )

    assert record.value == "D. UDAY SURYA TEJ"
    assert service.get("user_name") is not None


def test_memory_service_deletes_memory(tmp_path: Path):
    store = MemoryStore.load_or_create(
        tmp_path / "memory.json"
    )
    service = MemoryService(store)

    service.remember(
        key="user_name",
        value="Alex",
        category="identity",
        source="explicit_user_statement",
    )

    assert service.delete("user_name") is True
    assert service.get("user_name") is None


def test_memory_service_saves_memory(tmp_path: Path):
    path = tmp_path / "memory.json"

    store = MemoryStore.load_or_create(path)
    service = MemoryService(store)

    service.remember(
        key="user_name",
        value="Alex",
        category="identity",
        source="explicit_user_statement",
    )

    service.save()

    loaded = MemoryStore.load(path)

    assert loaded.get("user_name") is not None
    assert loaded.get("user_name").value == "Alex"