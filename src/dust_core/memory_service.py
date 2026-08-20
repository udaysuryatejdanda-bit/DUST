from .memory import MemoryRecord, MemoryStore


class MemoryService:
    """Manage DUST's explicit long-term memories."""

    def __init__(self, store: MemoryStore):
        self._store = store

    @property
    def store(self) -> MemoryStore:
        """Return the underlying memory store."""
        return self._store

    def remember(
        self,
        key: str,
        value: str,
        category: str,
        source: str,
    ) -> MemoryRecord:
        """Create or update a persistent memory."""
        return self._store.remember(
            key=key,
            value=value,
            category=category,
            source=source,
        )

    def get(self, key: str) -> MemoryRecord | None:
        """Return a memory by key."""
        return self._store.get(key)

    def delete(self, key: str) -> bool:
        """Delete a memory by key."""
        return self._store.delete(key)

    def list_memories(self) -> tuple[MemoryRecord, ...]:
        """Return all stored memories."""
        return self._store.list_memories()

    def clear(self) -> None:
        """Clear all persistent memories."""
        self._store.clear()

    def save(self) -> None:
        """Persist current memories."""
        self._store.save()